// Painel (HTML feito no servidor). Tudo em reais; dia = horário de Brasília (UTC-3).
import { now, getSetting } from "./util.js";

const BRT = 3 * 3600;
const inicioDoDia = (t) => Math.floor((t - BRT) / 86400) * 86400 + BRT;
const PERIODOS = { hoje: "Hoje", ontem: "Ontem", "7d": "7 dias", "30d": "30 dias" };
const ABAS = { geral: "Geral", ofertas: "Ofertas", trafego: "Tráfego", financeiro: "Financeiro", tracking: "Tracking", testes: "Testes", config: "Config" };

const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const R = (n) => "R$ " + (Number(n) || 0).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const N = (n) => (Number(n) || 0).toLocaleString("pt-BR");
const P = (a, b) => (b > 0 ? Math.round((a / b) * 1000) / 10 + "%" : "—");
const hora = (t) => (t ? new Date((t - BRT) * 1000).toISOString().slice(5, 16).replace("T", " ") : "—");

function janela(p) {
  const hoje = inicioDoDia(now());
  if (p === "ontem") return [hoje - 86400, hoje];
  if (p === "7d") return [hoje - 6 * 86400, hoje + 86400];
  if (p === "30d") return [hoje - 29 * 86400, hoje + 86400];
  return [hoje, hoje + 86400];
}
const diaStr = (t) => new Date((t - BRT) * 1000).toISOString().slice(0, 10);

const produtoNome = (p) => (p === "musica" ? "Canção da Estrada" : String(p || "").startsWith("app_") ? "Diário de Bordo (" + String(p).slice(4) + ")" : p || "—");
const ofertaDe = (p) => (p === "musica" ? "Canção da Estrada" : String(p || "").startsWith("app_") ? "Diário de Bordo" : "Outros");

// Liga o rótulo do link (M01, R3…) ao anúncio pelo nome; número vira o próprio id.
function mapaAnuncios(ents) {
  const ads = ents.filter((e) => e.level === "ad");
  const porId = new Map(ads.map((a) => [a.id, a]));
  const resolve = (v) => {
    if (!v) return null;
    if (porId.has(v)) return porId.get(v);
    const k = String(v).toLowerCase();
    return ads.find((a) => { const n = String(a.name || "").toLowerCase(); return n === k || n.startsWith(k + " ") || n.startsWith(k + "-") || n.startsWith(k + " -"); }) || null;
  };
  return resolve;
}

async function dados(env, ini, fim) {
  const q = async (sql, ...b) => (await env.DB.prepare(sql).bind(...b).all()).results || [];
  const pedidos = await q("SELECT * FROM orders WHERE ts>=? AND ts<?", ini, fim);
  const visitas = await q("SELECT vid,first_ts,utm_content,ad_id,bot FROM visits WHERE first_ts>=? AND first_ts<?", ini, fim);
  const ic = await q("SELECT DISTINCT e.vid vid, v.utm_content utm_content, v.ad_id ad_id FROM events e LEFT JOIN visits v ON v.vid=e.vid WHERE e.name='InitiateCheckout' AND e.bot=0 AND e.ts>=? AND e.ts<?", ini, fim);
  const gasto = await q("SELECT ad_id, SUM(spend) spend, SUM(impressions) imp, SUM(link_clicks) cliques, SUM(lpv) lpv FROM meta_daily WHERE day>=? AND day<=? GROUP BY ad_id", diaStr(ini), diaStr(fim - 1));
  const ents = await q("SELECT * FROM meta_entities");
  return { pedidos, visitas, ic, gasto, ents };
}

function resumo(d) {
  const pagos = d.pedidos.filter((o) => o.status === "aprovada");
  const bruto = pagos.reduce((s, o) => s + (o.gross || 0), 0);
  const liquido = pagos.reduce((s, o) => s + (o.net != null ? o.net : o.gross || 0), 0);
  const taxas = bruto - liquido;
  const gasto = d.gasto.reduce((s, g) => s + (g.spend || 0), 0);
  const humanos = d.visitas.filter((v) => !v.bot);
  return { pagos, bruto, liquido, taxas, gasto, sobrou: liquido - gasto, visitas: humanos.length, robos: d.visitas.length - humanos.length,
    ic: d.ic.length, pedidos: d.pedidos.length, pend: d.pedidos.filter((o) => o.status === "pendente").length,
    roas: gasto > 0 ? bruto / gasto : null, cpa: pagos.length && gasto > 0 ? gasto / pagos.length : null };
}

function porAnuncio(d) {
  const res = mapaAnuncios(d.ents);
  const linhas = new Map();
  const pega = (chave, nome, ent) => { if (!linhas.has(chave)) linhas.set(chave, { chave, nome, thumb: ent && ent.thumb, status: ent && ent.status, visitas: 0, ic: 0, vendas: 0, receita: 0, gasto: 0, imp: 0, cliques: 0 }); return linhas.get(chave); };
  const chaveDe = (utm, adId) => {
    const ent = res(adId) || res(utm);
    if (ent) return [ent.id, ent.name, ent];
    if (utm) return ["utm:" + utm, utm, null];
    return ["sem", "Sem origem / orgânico", null];
  };
  for (const v of d.visitas) if (!v.bot) { const [c, n, e] = chaveDe(v.utm_content, v.ad_id); pega(c, n, e).visitas++; }
  for (const i of d.ic) { const [c, n, e] = chaveDe(i.utm_content, i.ad_id); pega(c, n, e).ic++; }
  for (const o of d.pedidos) if (o.status === "aprovada") { const [c, n, e] = chaveDe(o.utm_content, o.ad_id); const l = pega(c, n, e); l.vendas++; l.receita += o.gross || 0; }
  for (const g of d.gasto) { const e = d.ents.find((x) => x.id === g.ad_id); const l = pega(g.ad_id, e ? e.name : "Anúncio " + g.ad_id, e); l.gasto += g.spend || 0; l.imp += g.imp || 0; l.cliques += g.cliques || 0; }
  return [...linhas.values()].sort((a, b) => b.gasto - a.gasto || b.receita - a.receita || b.visitas - a.visitas);
}

function veredito(l) {
  if (l.chave === "sem") return ["—", "cinza"];
  if (l.gasto >= 40 && l.vendas === 0) return ["Pausar?", "verm"];
  if (l.gasto > 0 && l.receita / l.gasto >= 2 && l.vendas >= 2) return ["Escalar", "verde"];
  if (l.gasto > 0 && l.receita > l.gasto) return ["Está pagando", "verde"];
  if (l.gasto > 0) return ["Aguardar dados", "amarelo"];
  return ["Sem gasto", "cinza"];
}

function frase(r, linhas, per) {
  const nome = PERIODOS[per].toLowerCase();
  if (!r.pagos.length && !r.gasto) return `Em ${nome}: ainda sem vendas e sem gasto registrado. ${r.visitas ? N(r.visitas) + " visitas chegaram." : "Nenhuma visita ainda."}`;
  let t = `Em ${nome}: ${r.pagos.length} venda${r.pagos.length === 1 ? "" : "s"}, ${R(r.bruto)} vendidos`;
  if (r.gasto) t += `, ${R(r.gasto)} gastos em anúncios`;
  t += `. Sobraram ${R(r.sobrou)}${r.gasto ? "" : " (sem custo de anúncio ainda)"}.`;
  const melhor = linhas.filter((l) => l.vendas > 0 && l.chave !== "sem").sort((a, b) => b.receita - a.receita)[0];
  if (melhor) t += ` Melhor anúncio: ${melhor.nome} (${melhor.vendas} venda${melhor.vendas === 1 ? "" : "s"}).`;
  const ruim = linhas.filter((l) => l.gasto >= 40 && l.vendas === 0)[0];
  if (ruim) t += ` Atenção: ${ruim.nome} já gastou ${R(ruim.gasto)} sem vender.`;
  return t;
}

const CSS = `*{box-sizing:border-box}body{margin:0;font:16px/1.4 system-ui,sans-serif;background:#0f1419;color:#e8edf2}
a{color:inherit;text-decoration:none}header{padding:14px 16px 6px}h1{font-size:18px;margin:0 0 8px}
nav{display:flex;gap:6px;overflow-x:auto;padding:0 12px 8px}nav a{padding:10px 14px;border-radius:10px;background:#1a222c;white-space:nowrap;font-size:15px}
nav a.on{background:#2f6fed;color:#fff}.per{display:flex;gap:6px;padding:4px 12px 10px}.per a{padding:8px 12px;border-radius:8px;border:1px solid #2a3542;font-size:14px}.per a.on{background:#e8edf2;color:#0f1419}
main{padding:0 12px 40px;max-width:980px;margin:auto}.card{background:#1a222c;border-radius:14px;padding:14px;margin:10px 0}
.frase{font-size:18px;background:#16324f}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}@media(min-width:700px){.grid{grid-template-columns:repeat(4,1fr)}}
.k{background:#1a222c;border-radius:12px;padding:12px}.k b{display:block;font-size:22px}.k span{color:#93a1b1;font-size:13px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:8px 6px;text-align:right;border-bottom:1px solid #26313d}th:first-child,td:first-child{text-align:left;min-width:120px}td{white-space:nowrap}td:first-child{white-space:normal}th{color:#93a1b1;font-weight:500}
.t{overflow-x:auto}.tag{padding:3px 8px;border-radius:8px;font-size:12px;color:#0f1419}.verde{background:#4ade80}.verm{background:#f87171}.amarelo{background:#fbbf24}.cinza{background:#93a1b1}
.bar{height:22px;background:#2f6fed;border-radius:6px;margin:4px 0;min-width:2px}.mut{color:#93a1b1;font-size:13px}h2{font-size:16px;margin:0 0 8px}
.ok{color:#4ade80}.ruim{color:#f87171}.btn{display:inline-block;padding:10px 14px;background:#2f6fed;color:#fff;border-radius:10px;margin:4px 6px 4px 0}`;

function funil(r) {
  const passos = [["Visitas", r.visitas], ["Foram ao pagamento", r.ic], ["Pedidos criados", r.pedidos], ["Pagaram", r.pagos.length]];
  const topo = Math.max(1, ...passos.map((p) => p[1]));
  return passos.map(([n, v], i) => `<div>${esc(n)}: <b>${N(v)}</b> <span class="mut">${i && v <= passos[i - 1][1] ? P(v, passos[i - 1][1]) + " do passo anterior" : ""}</span><div class="bar" style="width:${Math.max(1, (v / topo) * 100)}%"></div></div>`).join("");
}

function tabela(cols, linhas) {
  return `<div class="t"><table><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr>${linhas.map((l) => `<tr>${l.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("") || `<tr><td colspan="${cols.length}" class="mut">Nada ainda neste período.</td></tr>`}</table></div>`;
}

async function abaTracking(env, ini, fim) {
  const q = async (sql, ...b) => (await env.DB.prepare(sql).bind(...b).first()) || {};
  const ev = await q("SELECT COUNT(*) n, SUM(CASE WHEN capi_ok=1 THEN 1 ELSE 0 END) ok, SUM(CASE WHEN capi_ok=0 THEN 1 ELSE 0 END) falha, SUM(bot) bots FROM events WHERE ts>=? AND ts<?", ini, fim);
  const ped = await q("SELECT COUNT(*) n, SUM(CASE WHEN origin='sem origem' THEN 1 ELSE 0 END) sem, SUM(CASE WHEN origin='direto' THEN 1 ELSE 0 END) direto FROM orders WHERE status='aprovada' AND ts>=? AND ts<?", ini, fim);
  const ultErro = await env.DB.prepare("SELECT capi_err, ts FROM events WHERE capi_ok=0 AND capi_err IS NOT NULL ORDER BY id DESC LIMIT 1").first();
  const metaOk = await getSetting(env, "meta_ok"), metaErro = await getSetting(env, "meta_erro", "");
  const fx = await env.DB.prepare("SELECT rate, source, ts FROM fx ORDER BY ts DESC LIMIT 1").first();
  const sim = (c) => (c ? '<span class="ok">ligado</span>' : '<span class="ruim">faltando</span>');
  const nCapi = (ev.ok || 0) + (ev.falha || 0);
  return `<div class="card"><h2>Estado do rastreio</h2>${tabela(["Item", "Estado"], [
    ["Pixel (ID)", env.PIXEL_ID ? sim(true) + " " + esc(env.PIXEL_ID) : sim(false)],
    ["Token da API de Conversões", sim(env.META_CAPI_TOKEN || env.META_TOKEN)],
    ["Token para ler gastos (META_TOKEN)", sim(env.META_TOKEN)],
    ["Aviso das vendas (webhook)", sim(env.WEBHOOK_KEY)],
    ["Eventos no período", N(ev.n)],
    ["Enviados à API de Conversões", nCapi ? `${N(ev.ok)} ok · ${N(ev.falha)} com erro (${P(ev.ok || 0, nCapi)} ok)` : "nenhum ainda"],
    ["Robôs filtrados", N(ev.bots)],
    ["Vendas com origem conhecida", ped.n ? `${N((ped.n || 0) - (ped.sem || 0))} de ${N(ped.n)} (${P((ped.n || 0) - (ped.sem || 0), ped.n)})` : "sem vendas"],
    ["Última leitura do Meta", metaOk ? hora(Number(metaOk)) : "nunca" + (metaErro ? " — " + esc(metaErro) : "")],
    ["Dólar", fx ? `${(+fx.rate).toFixed(2)} (${esc(fx.source)}, ${hora(fx.ts)})` : "usando " + esc(env.FX_FALLBACK || "5.5")],
  ])}</div>${ultErro ? `<div class="card"><h2>Último erro da API de Conversões</h2><div class="mut">${hora(ultErro.ts)} · ${esc(ultErro.capi_err)}</div></div>` : ""}`;
}

async function abaTestes(env) {
  const ev = (await env.DB.prepare("SELECT ts,name,page,bot,capi_ok,capi_err FROM events ORDER BY id DESC LIMIT 15").all()).results || [];
  const pe = (await env.DB.prepare("SELECT ts,id,product,status,gross,origin,utm_content FROM orders ORDER BY ts DESC LIMIT 10").all()).results || [];
  return `<div class="card"><h2>Como testar</h2>
  <p>1) Abra a página com um link de teste e depois volte aqui:</p>
  <a class="btn" href="https://frete.trilhanova.shop/musica/?utm_source=meta&utm_medium=pago&utm_campaign=teste&utm_content=TESTE&fbclid=teste123" target="_blank" rel="noopener">Abrir /musica de teste</a>
  <p class="mut">A visita deve aparecer abaixo em até 1 minuto. Em "API de Conversões" deve ficar ✓ (se o token estiver certo).</p>
  <a class="btn" href="/api/rodar">Rodar a leitura do Meta agora</a></div>
  <div class="card"><h2>Últimos eventos</h2>${tabela(["Hora", "Evento", "Página", "Robô", "API"], ev.map((e) => [hora(e.ts), esc(e.name), esc(e.page), e.bot ? "sim" : "não", e.bot ? "—" : e.capi_ok === 1 ? '<span class="ok">✓</span>' : e.capi_ok === 0 ? `<span class="ruim" title="${esc(e.capi_err)}">erro</span>` : "…"]))}</div>
  <div class="card"><h2>Últimos pedidos</h2>${tabela(["Hora", "Produto", "Estado", "Valor", "Origem"], pe.map((o) => [hora(o.ts), esc(produtoNome(o.product)), esc(o.status), R(o.gross), esc(o.origin) + (o.utm_content ? " · " + esc(o.utm_content) : "")]))}</div>`;
}

export async function pagina(env, url) {
  const per = PERIODOS[url.searchParams.get("p")] ? url.searchParams.get("p") : "hoje";
  const aba = ABAS[url.searchParams.get("a")] ? url.searchParams.get("a") : "geral";
  const [ini, fim] = janela(per);
  const d = await dados(env, ini, fim);
  const r = resumo(d), linhas = porAnuncio(d);
  const link = (a, p) => `?a=${a}&p=${p}`;
  let corpo = "";

  if (aba === "geral") {
    corpo = `<div class="card frase">${esc(frase(r, linhas, per))}</div>
    <div class="grid"><div class="k"><span>Vendido</span><b>${R(r.bruto)}</b></div><div class="k"><span>Gasto em anúncios</span><b>${R(r.gasto)}</b></div>
    <div class="k"><span>Sobrou</span><b>${R(r.sobrou)}</b></div><div class="k"><span>Vendas</span><b>${N(r.pagos.length)}</b></div>
    <div class="k"><span>Retorno (ROAS)</span><b>${r.roas == null ? "—" : r.roas.toFixed(2) + "x"}</b></div><div class="k"><span>Custo por venda</span><b>${r.cpa == null ? "—" : R(r.cpa)}</b></div>
    <div class="k"><span>Visitas (sem robôs)</span><b>${N(r.visitas)}</b></div><div class="k"><span>Pix esperando</span><b>${N(r.pend)}</b></div></div>
    <div class="card"><h2>Caminho do cliente</h2>${funil(r)}</div>`;
  } else if (aba === "ofertas") {
    const por = new Map();
    for (const o of d.pedidos) { const k = ofertaDe(o.product); if (!por.has(k)) por.set(k, { n: 0, pagos: 0, bruto: 0, liq: 0, pend: 0 }); const x = por.get(k); x.n++; if (o.status === "aprovada") { x.pagos++; x.bruto += o.gross || 0; x.liq += o.net != null ? o.net : o.gross || 0; } if (o.status === "pendente") x.pend++; }
    corpo = `<div class="card"><h2>Por oferta</h2>${tabela(["Oferta", "Pedidos", "Pagos", "Conversão", "Vendido", "Líquido", "Ticket"], [...por.entries()].map(([k, x]) => [esc(k), N(x.n), N(x.pagos), P(x.pagos, x.n), R(x.bruto), R(x.liq), x.pagos ? R(x.bruto / x.pagos) : "—"]))}</div>
    <div class="card"><h2>Por produto</h2>${tabela(["Produto", "Pagos", "Vendido"], Object.entries(d.pedidos.filter((o) => o.status === "aprovada").reduce((a, o) => { const k = produtoNome(o.product); a[k] = a[k] || [0, 0]; a[k][0]++; a[k][1] += o.gross || 0; return a; }, {})).map(([k, v]) => [esc(k), N(v[0]), R(v[1])]))}</div>`;
  } else if (aba === "trafego") {
    corpo = `<div class="card"><h2>Por anúncio</h2><div class="mut">Gasto vem do Meta (precisa do META_TOKEN). Visitas e vendas vêm do seu site.</div>${tabela(["Anúncio", "Gasto", "Cliques", "Visitas", "Pagamento", "Vendas", "Receita", "ROAS", "Veredito"],
      linhas.map((l) => { const [v, c] = veredito(l); return [esc(l.nome), R(l.gasto), N(l.cliques), N(l.visitas), N(l.ic), N(l.vendas), R(l.receita), l.gasto ? (l.receita / l.gasto).toFixed(2) + "x" : "—", `<span class="tag ${c}">${v}</span>`]; }))}</div>
    <div class="card"><h2>Origem das vendas</h2>${tabela(["Origem", "Vendas"], Object.entries(r.pagos.reduce((a, o) => { a[o.origin || "—"] = (a[o.origin || "—"] || 0) + 1; return a; }, {})).map(([k, v]) => [esc(k), N(v)]))}</div>`;
  } else if (aba === "financeiro") {
    const fx = await env.DB.prepare("SELECT rate, source, ts FROM fx ORDER BY ts DESC LIMIT 1").first();
    const pix = r.pagos.filter((o) => o.method === "pix"), cartao = r.pagos.filter((o) => o.method === "cartao");
    const soma = (l, c) => l.reduce((s, o) => s + (o[c] || 0), 0);
    corpo = `<div class="card"><h2>Quanto sobrou</h2>${tabela(["Item", "Valor"], [
      ["Vendido (bruto)", R(r.bruto)], ["Taxas do Mercado Pago", "− " + R(r.taxas)], ["Recebido (líquido)", R(r.liquido)], ["Gasto em anúncios", "− " + R(r.gasto)], ["<b>Sobrou</b>", `<b>${R(r.sobrou)}</b>`],
    ])}</div>
    <div class="card"><h2>Por forma de pagamento</h2>${tabela(["Forma", "Vendas", "Bruto", "Taxas", "Taxa média"], [
      ["Pix", N(pix.length), R(soma(pix, "gross")), R(soma(pix, "fee")), P(soma(pix, "fee"), soma(pix, "gross"))],
      ["Cartão", N(cartao.length), R(soma(cartao, "gross")), R(soma(cartao, "fee")), P(soma(cartao, "fee"), soma(cartao, "gross"))],
    ])}</div>
    <div class="card"><h2>Dólar</h2><div class="mut">${fx ? `${(+fx.rate).toFixed(2)} (${esc(fx.source)}, ${hora(fx.ts)})` : "Sem cotação ainda; usando " + esc(env.FX_FALLBACK || "5.5")}. A conta de anúncios do Meta está em reais, então o dólar só serve de referência.</div></div>
    <div class="card mut">Imposto (MEI) e custo da música (IA) ainda não entram na conta.</div>`;
  } else if (aba === "tracking") {
    corpo = await abaTracking(env, ini, fim);
  } else if (aba === "testes") {
    corpo = await abaTestes(env);
  } else {
    const ofs = (await env.DB.prepare("SELECT * FROM offers").all()).results || [];
    corpo = `<div class="card"><h2>Configuração</h2>${tabela(["Item", "Valor"], [
      ["Site liberado", esc(env.SITE_ORIGINS)], ["Pixel", esc(env.PIXEL_ID)], ["Conta de anúncios", esc(env.META_ACCOUNT)], ["Dólar reserva", esc(env.FX_FALLBACK)],
      ["Ofertas cadastradas", N(ofs.length) + " (hoje: Canção da Estrada e Diário de Bordo, por produto)"],
    ])}<p class="mut">Chaves e tokens ficam só no Cloudflare e nunca aparecem aqui.</p></div>`;
  }

  const html = `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Painel</title><style>${CSS}</style></head><body>
<header><h1>Painel · ${esc(ABAS[aba])} · ${esc(PERIODOS[per])}</h1></header>
<nav>${Object.entries(ABAS).map(([k, v]) => `<a class="${k === aba ? "on" : ""}" href="${link(k, per)}">${v}</a>`).join("")}</nav>
<div class="per">${Object.entries(PERIODOS).map(([k, v]) => `<a class="${k === per ? "on" : ""}" href="${link(aba, k)}">${v}</a>`).join("")}</div>
<main>${corpo}<p class="mut">Atualiza a cada 15 min. Agora: ${hora(now())} (Brasília)</p></main></body></html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" } });
}
