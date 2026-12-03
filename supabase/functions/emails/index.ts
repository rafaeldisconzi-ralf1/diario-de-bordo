// E-mails automáticos de compra: "pagamento confirmado" e "seu Pix venceu".
// Chamada pelo banco (pg_cron) a cada 5 minutos, com o cabeçalho x-cron. Não mexe no fluxo de pagamento.
// Segredo necessário: SMTP_PASS (o mesmo do relatório). Nunca no código.
import { createClient } from "jsr:@supabase/supabase-js@2";
import nodemailer from "npm:nodemailer@6.9.16";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const DE = "nao-responda@trilhanova.shop";
const APP = "https://frete.trilhanova.shop/nuvem/";
const PAGINA = "https://frete.trilhanova.shop/assinar/";
const BF_FIM = Date.parse("2026-12-01T03:00:00Z");
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));
const brl = (v: number) => "R$ " + Number(v).toFixed(2).replace(".", ",");
const caixa = (corpo: string) => `<div style="font-family:Arial,sans-serif;font-size:17px;line-height:1.5;color:#1d1f22;max-width:520px">${corpo}
<p style="color:#666;font-size:13px;margin-top:24px">Diário de Bordo. Este e-mail é automático, não precisa responder.</p></div>`;
const botao = (href: string, texto: string) =>
  `<p><a href="${href}" style="display:inline-block;background:#f2b705;color:#16181b;text-decoration:none;font-weight:bold;padding:14px 24px;border-radius:10px">${texto}</a></p>`;

Deno.serve(async (req) => {
  try {
    const { data: c } = await sb.from("config_privada").select("valor").eq("chave", "cron_key").maybeSingle();
    const chave = req.headers.get("x-cron");
    if (!chave || !c?.valor || chave !== c.valor) return new Response(JSON.stringify({ erro: "não autorizado" }), { status: 401 });
    const pass = Deno.env.get("SMTP_PASS");
    if (!pass) return new Response(JSON.stringify({ erro: "sem SMTP_PASS" }), { status: 503 });
    const t = nodemailer.createTransport({ host: "smtp.hostinger.com", port: 465, secure: true, auth: { user: DE, pass } });
    const agora = Date.now();
    const iso = (min: number) => new Date(agora - min * 60_000).toISOString();
    let confirmados = 0, venceram = 0;
    const brt = new Date(agora - 3 * 3600_000), hora = brt.getUTCHours();

    // 0) rede de segurança: se o aviso do Mercado Pago se perdeu e a pessoa fechou a página,
    //    confere de novo os pagamentos pendentes das últimas 48 h (a função 'pix' busca no Mercado Pago e libera).
    let conferidos = 0;
    const { data: pend } = await sb.from("pagamentos").select("id")
      .in("status", ["pending", "in_process", "authorized"]).lt("criado_em", iso(3)).gte("criado_em", iso(48 * 60))
      .order("criado_em", { ascending: false }).limit(15);
    for (const p of pend || []) {
      try {
        await fetch(`${Deno.env.get("SUPABASE_URL")}/functions/v1/pix`, {
          method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ acao: "status", id: p.id }),
        });
        conferidos++;
      } catch (e) { console.error("conferir", p.id, e); }
    }
    // pagamento aprovado que não foi somado, mas a conta já existe: soma agora
    const { data: soltos } = await sb.from("pagamentos").select("email").eq("status", "approved").eq("aplicado", false);
    for (const e of new Set((soltos || []).map((p) => p.email.toLowerCase()))) {
      const { data: tem } = await sb.from("perfis").select("id").ilike("email", e).limit(1);
      if (tem?.length) await sb.rpc("aplicar_pagamentos", { alvo_email: e });
    }

    // 1) pagamento confirmado (reserva a linha antes de mandar, para não mandar duas vezes)
    const { data: pagos } = await sb.from("pagamentos").update({ email_confirmacao: true })
      .eq("status", "approved").eq("email_confirmacao", false).gte("aprovado_em", iso(10 * 24 * 60))
      .select("id,email,plano,valor,dias");
    for (const p of pagos || []) {
      try {
        const plano = p.plano === "anual" ? "anual" : "mensal";
        await t.sendMail({
          from: `"Diário de Bordo" <${DE}>`, to: p.email,
          subject: "Pagamento confirmado - Diário de Bordo",
          text: `Pagamento confirmado!\n\nSeu plano ${plano} (${brl(p.valor)}) está liberado por ${p.dias} dias.\n\nPara entrar:\n1. Abra ${APP}\n2. Digite este e-mail: ${p.email}\n3. Toque para receber o código de 6 dígitos (chega neste e-mail) e digite no app.\n\nPode usar pelo celular. Se precisar de ajuda, é só chamar.\n\nDiário de Bordo`,
          html: caixa(`<p style="font-size:22px;font-weight:bold">Pagamento confirmado! ✅</p>
<p>Seu plano <b>${plano}</b> (${brl(p.valor)}) está liberado por <b>${p.dias} dias</b>.</p>
<p><b>Para entrar:</b></p>
<ol><li>Toque no botão abaixo.</li><li>Digite este e-mail: <b>${esc(p.email)}</b></li><li>Peça o código de 6 dígitos. Ele chega neste e-mail. Digite no app.</li></ol>
${botao(APP, "Abrir o Diário de Bordo")}
<p>Dica: depois de entrar, adicione o app na tela inicial do celular.</p>`),
        });
        confirmados++;
      } catch (e) {
        console.error("confirmacao", p.id, e);
        await sb.from("pagamentos").update({ email_confirmacao: false }).eq("id", p.id);
      }
    }

    // 2) Pix que venceu sem pagar (1 e-mail por pessoa; só quem não tem pagamento aprovado e não tentou de novo há pouco)
    const { data: cand } = await sb.from("pagamentos").select("id,email,plano")
      .neq("status", "approved").eq("email_venceu", false).lt("criado_em", iso(60)).gte("criado_em", iso(8 * 60));
    const porEmail = new Map<string, string[]>();
    for (const p of cand || []) {
      const k = p.email.toLowerCase();
      porEmail.set(k, [...(porEmail.get(k) || []), p.id]);
    }
    for (const [email, ids] of porEmail) {
      const { data: outros } = await sb.from("pagamentos").select("id,status,criado_em").ilike("email", email);
      const temPago = (outros || []).some((o) => o.status === "approved");
      const recente = (outros || []).some((o) => o.status !== "approved" && Date.parse(o.criado_em) > agora - 60 * 60_000);
      const { data: reserva } = await sb.from("pagamentos").update({ email_venceu: true }).in("id", ids).eq("email_venceu", false).select("id");
      if (temPago || recente || !reserva?.length) continue;
      try {
        const bf = agora < BF_FIM;
        const oferta = bf ? "Hoje ainda vale o preço da Black Friday: R$ 19,90 no mensal (até segunda, 30/11)." : "Mensal R$ 19,90 ou anual R$ 179,90.";
        await t.sendMail({
          from: `"Diário de Bordo" <${DE}>`, to: email,
          subject: "Seu Pix venceu. Quer gerar outro?",
          text: `Seu Pix do Diário de Bordo venceu sem ser pago. Sem problema!\n\n${oferta}\nTem 7 dias de garantia: se não gostar, devolvemos.\n\nPara gerar outro Pix: ${PAGINA}\n\nDiário de Bordo`,
          html: caixa(`<p style="font-size:20px;font-weight:bold">Seu Pix venceu sem ser pago</p>
<p>Sem problema, é só gerar outro. ${esc(oferta)}</p>
<p>E tem <b>7 dias de garantia</b>: se não gostar, devolvemos.</p>
${botao(PAGINA, "Gerar outro Pix")}`),
        });
        venceram++;
      } catch (e) {
        console.error("venceu", email, e);
      }
    }
    // 3) teste grátis: e-mail 2 dias antes, no último dia e no dia seguinte (das 9h às 20h de Brasília, 1 vez cada)
    let testes = 0;
    if (hora >= 9 && hora < 20) {
      const dia = (n: number) => { const x = new Date(brt); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };
      const hojeS = dia(0);
      const msgs: Record<string, { tipo: string; assunto: string; titulo: string; texto: string }> = {
        [dia(2)]: { tipo: "email_teste2", assunto: "Faltam 2 dias do seu teste grátis", titulo: "Faltam 2 dias do seu teste grátis",
          texto: "Gostou de ver quanto sobrou de cada viagem? Assine por R$ 19,90 por mês e continue usando. Assinando agora, você não perde os dias que faltam do teste. E ainda libera a IA: lançar falando e perguntar se o frete compensa." },
        [dia(0)]: { tipo: "email_teste0", assunto: "Seu teste grátis acaba hoje", titulo: "Seu teste grátis acaba hoje",
          texto: "Amanhã o app pede a assinatura. Seus lançamentos ficam guardados. Assine por R$ 19,90 por mês para continuar sem parar e liberar a IA." },
        [dia(-1)]: { tipo: "email_testefim", assunto: "Seu teste acabou. Seus lançamentos estão guardados.", titulo: "Seu teste grátis acabou",
          texto: "Tudo o que você lançou continua guardado. Assine por R$ 19,90 por mês e continue de onde parou. Tem 7 dias de garantia." },
      };
      const { data: emTeste } = await sb.from("perfis").select("id,email,teste_ate,pago_ate,admin")
        .in("teste_ate", Object.keys(msgs)).eq("admin", false);
      for (const p of emTeste || []) {
        if (!p.email || (p.pago_ate && p.pago_ate >= p.teste_ate)) continue; // já pagou
        const m = msgs[p.teste_ate];
        const { error } = await sb.from("avisos_enviados").insert({ user_id: p.id, tipo: m.tipo, dia: hojeS });
        if (error) continue; // já mandado hoje
        const link = `${PAGINA}?email=${encodeURIComponent(p.email)}#preco`;
        try {
          await t.sendMail({
            from: `"Diário de Bordo" <${DE}>`, to: p.email, subject: m.assunto,
            text: `${m.titulo}\n\n${m.texto}\n\nAssinar: ${link}\n\nDiário de Bordo`,
            html: caixa(`<p style="font-size:20px;font-weight:bold">${esc(m.titulo)}</p><p>${esc(m.texto)}</p>${botao(link, "Assinar por R$ 19,90")}`),
          });
          testes++;
        } catch (e) {
          console.error("teste", p.email, e);
          await sb.from("avisos_enviados").delete().eq("user_id", p.id).eq("tipo", m.tipo).eq("dia", hojeS);
        }
      }
    }
    // 4) pagou e ainda não entrou no app: lembrete 2 h depois e de novo 3 dias depois (das 9h às 20h de Brasília)
    let lembretes = 0;
    if (hora >= 9 && hora < 20) {
      const { data: semConta } = await sb.from("pagamentos").select("id,email,lembrete_entrar,aprovado_em")
        .eq("status", "approved").eq("aplicado", false).lt("lembrete_entrar", 2).lt("aprovado_em", iso(120));
      for (const p of semConta || []) {
        if (p.lembrete_entrar === 1 && Date.parse(p.aprovado_em) > agora - 3 * 24 * 3600_000) continue;
        const { data: tem } = await sb.from("perfis").select("id").ilike("email", p.email).limit(1);
        if (tem?.length) continue; // já entrou (a soma acontece acima)
        const { data: reserva } = await sb.from("pagamentos").update({ lembrete_entrar: p.lembrete_entrar + 1 })
          .eq("id", p.id).eq("lembrete_entrar", p.lembrete_entrar).select("id");
        if (!reserva?.length) continue;
        const link = `${APP}?email=${encodeURIComponent(p.email)}`;
        try {
          await t.sendMail({
            from: `"Diário de Bordo" <${DE}>`, to: p.email,
            subject: "Seu pagamento está confirmado. Falta só entrar no app",
            text: `Seu pagamento do Diário de Bordo está confirmado, mas você ainda não entrou no app.\n\nOs seus dias só começam a contar quando você entrar. Não perdeu nada.\n\nPara entrar:\n1. Abra ${link}\n2. Confira o e-mail: ${p.email}\n3. Toque em Receber código. O código de 6 dígitos chega neste e-mail (olhe também o spam).\n4. Digite o código no app.\n\nDiário de Bordo`,
            html: caixa(`<p style="font-size:20px;font-weight:bold">Falta só entrar no app</p>
<p>Seu pagamento está confirmado, mas você ainda não entrou. <b>Os seus dias só começam a contar quando você entrar.</b> Não perdeu nada.</p>
<ol><li>Toque no botão abaixo.</li><li>Confira o e-mail: <b>${esc(p.email)}</b></li><li>Toque em <b>Receber código</b>. Ele chega neste e-mail (olhe também o spam).</li><li>Digite o código no app.</li></ol>
${botao(link, "Entrar no Diário de Bordo")}`),
          });
          lembretes++;
        } catch (e) {
          console.error("lembrete", p.id, e);
          await sb.from("pagamentos").update({ lembrete_entrar: p.lembrete_entrar }).eq("id", p.id);
        }
      }
    }
    return new Response(JSON.stringify({ ok: true, conferidos, confirmados, venceram, testes, lembretes }), { headers: { "Content-Type": "application/json" } });
  } catch (e) {
    console.error(e);
    return new Response(JSON.stringify({ erro: "falhou" }), { status: 500 });
  }
});
