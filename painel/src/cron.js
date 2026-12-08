// Roda a cada 15 minutos: puxa Meta, dólar e limpa dados velhos.
import { now, setSetting, getSetting } from "./util.js";

const G = "https://graph.facebook.com/v21.0";

async function pega(url) {
  const r = await fetch(url);
  const t = await r.text();
  if (!r.ok) throw new Error(t.replace(/access_token=[^&"\s]+/g, "").slice(0, 300));
  return JSON.parse(t);
}
async function todas(url) { // segue a paginação
  const out = [];
  for (let i = 0; i < 20 && url; i++) { const j = await pega(url); out.push(...(j.data || [])); url = j.paging && j.paging.next; }
  return out;
}
const acao = (lista, ...nomes) => { for (const n of nomes) { const a = (lista || []).find((x) => x.action_type === n); if (a) return Number(a.value) || 0; } return 0; };
const dia = (d) => d.toISOString().slice(0, 10);

export async function meta(env) {
  if (!env.META_TOKEN || !env.META_ACCOUNT) { await setSetting(env, "meta_erro", "Falta o token do Meta"); return; }
  const conta = `act_${env.META_ACCOUNT}`, tok = `access_token=${encodeURIComponent(env.META_TOKEN)}`;
  try {
    // Quantos dias puxar: 30 na primeira vez, 7 depois.
    const primeira = !(await getSetting(env, "meta_ok"));
    const ini = new Date(Date.now() - (primeira ? 30 : 7) * 86400000), fim = new Date();
    const campos = "ad_id,spend,impressions,inline_link_clicks,actions";
    const ins = await todas(`${G}/${conta}/insights?level=ad&time_increment=1&limit=500&fields=${campos}&time_range=${encodeURIComponent(JSON.stringify({ since: dia(ini), until: dia(fim) }))}&${tok}`);
    const stmts = ins.map((r) => env.DB.prepare(
      `INSERT INTO meta_daily(day,ad_id,spend,impressions,link_clicks,lpv,ic,purchases) VALUES(?,?,?,?,?,?,?,?)
       ON CONFLICT(day,ad_id) DO UPDATE SET spend=excluded.spend,impressions=excluded.impressions,link_clicks=excluded.link_clicks,lpv=excluded.lpv,ic=excluded.ic,purchases=excluded.purchases`
    ).bind(r.date_start, r.ad_id, Number(r.spend || 0), Number(r.impressions || 0), Number(r.inline_link_clicks || 0),
      acao(r.actions, "landing_page_view"), acao(r.actions, "initiate_checkout", "offsite_conversion.fb_pixel_initiate_checkout"),
      acao(r.actions, "purchase", "offsite_conversion.fb_pixel_purchase")));
    for (let i = 0; i < stmts.length; i += 50) await env.DB.batch(stmts.slice(i, i + 50));

    // Nomes, status, miniatura e orçamento
    const camp = await todas(`${G}/${conta}/campaigns?limit=200&fields=id,name,effective_status,daily_budget&${tok}`);
    const conj = await todas(`${G}/${conta}/adsets?limit=200&fields=id,name,effective_status,campaign_id,daily_budget&${tok}`);
    const ads = await todas(`${G}/${conta}/ads?limit=200&fields=id,name,effective_status,adset_id,campaign_id,creative{thumbnail_url}&${tok}`);
    const ent = [
      ...camp.map((e) => ["campaign", e, null, null, null]),
      ...conj.map((e) => ["adset", e, e.campaign_id, null, null]),
      ...ads.map((e) => ["ad", e, e.campaign_id, e.adset_id, e.creative && e.creative.thumbnail_url]),
    ].map(([nivel, e, c, a, th]) => env.DB.prepare(
      `INSERT INTO meta_entities(id,level,name,status,campaign_id,adset_id,thumb,budget) VALUES(?,?,?,?,?,?,?,?)
       ON CONFLICT(id) DO UPDATE SET name=excluded.name,status=excluded.status,campaign_id=excluded.campaign_id,adset_id=excluded.adset_id,thumb=excluded.thumb,budget=excluded.budget`
    ).bind(e.id, nivel, e.name, e.effective_status, c, a, th || null, e.daily_budget ? Number(e.daily_budget) / 100 : null));
    for (let i = 0; i < ent.length; i += 50) await env.DB.batch(ent.slice(i, i + 50));

    await setSetting(env, "meta_ok", now());
    await setSetting(env, "meta_erro", "");
  } catch (e) {
    await setSetting(env, "meta_erro", String(e && e.message || e).slice(0, 300));
  }
}

// Dólar: Yahoo → PTAX do Banco Central → AwesomeAPI. Guarda a fonte e a hora.
export async function dolar(env) {
  const tenta = [
    ["Yahoo", async () => (await pega("https://query1.finance.yahoo.com/v8/finance/chart/BRL=X?interval=1d&range=1d")).chart.result[0].meta.regularMarketPrice],
    ["PTAX (Banco Central)", async () => {
      for (let i = 0; i < 6; i++) {
        const d = new Date(Date.now() - i * 86400000), s = `${String(d.getUTCMonth() + 1).padStart(2, "0")}-${String(d.getUTCDate()).padStart(2, "0")}-${d.getUTCFullYear()}`;
        const j = await pega(`https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@d)?@d='${s}'&$top=1&$format=json`);
        if (j.value && j.value[0]) return j.value[0].cotacaoVenda;
      }
      throw new Error("sem PTAX");
    }],
    ["AwesomeAPI", async () => Number((await pega("https://economia.awesomeapi.com.br/json/last/USD-BRL")).USDBRL.bid)],
  ];
  for (const [fonte, f] of tenta) {
    try { const r = Number(await f()); if (r > 1 && r < 50) { await env.DB.prepare("INSERT INTO fx(ts,rate,source) VALUES(?,?,?)").bind(now(), r, fonte).run(); return; } } catch {}
  }
}

export async function limpar(env) {
  const t = now();
  await env.DB.prepare("UPDATE orders SET phone=NULL, name=NULL, purge_at=NULL WHERE purge_at IS NOT NULL AND purge_at<?").bind(t).run();
  await env.DB.prepare("DELETE FROM events WHERE ts<?").bind(t - 60 * 86400).run();
  await env.DB.prepare("DELETE FROM visits WHERE last_ts<?").bind(t - 120 * 86400).run();
  await env.DB.prepare("DELETE FROM meta_daily WHERE day<?").bind(dia(new Date(Date.now() - 400 * 86400000))).run();
  await env.DB.prepare("DELETE FROM fx WHERE ts<?").bind(t - 30 * 86400).run();
}

export async function rodar(env) {
  await meta(env); await dolar(env); await limpar(env);
}
