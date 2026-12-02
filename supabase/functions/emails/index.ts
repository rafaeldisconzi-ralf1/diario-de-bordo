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
    return new Response(JSON.stringify({ ok: true, confirmados, venceram }), { headers: { "Content-Type": "application/json" } });
  } catch (e) {
    console.error(e);
    return new Response(JSON.stringify({ erro: "falhou" }), { status: 500 });
  }
});
