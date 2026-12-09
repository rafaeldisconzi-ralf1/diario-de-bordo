// Coleta: webhook do Mercado Pago, eventos da página (/api/ev) e script (/s.js).
import { now, sha256, igual, json, limpa, fbclidDoFbc, idDeAnuncio, BOTS_UA, ASN_META } from "./util.js";

const STATUS = {
  approved: "aprovada", authorized: "pendente", pending: "pendente", in_process: "pendente", in_mediation: "pendente",
  rejected: "recusada", cancelled: "recusada", refunded: "reembolso", charged_back: "reembolso",
};
const SETE_DIAS = 7 * 86400;

// ---------- Webhook ----------
// Recebe { p: <pagamento do Mercado Pago>, extra: { product, vid, fbc, fbp, fbclid, utm_* } }
// enviado pelas funções do Supabase. Nunca recebe CPF nem endereço (e se vier, é ignorado).
export async function webhook(req, env) {
  const url = new URL(req.url);
  const chave = req.headers.get("x-webhook-key") || url.searchParams.get("k");
  if (!igual(chave, env.WEBHOOK_KEY)) return null; // 404
  let corpo;
  try { corpo = await req.json(); } catch { return json({ erro: "json" }, 400); }
  const p = corpo.p || {}, x = corpo.extra || {};
  if (!p.id) return json({ erro: "sem id" }, 400);

  const id = String(p.id);
  const status = STATUS[p.status] || "pendente";
  const bruto = Number(p.transaction_amount || 0);
  const liq = p.transaction_details && p.transaction_details.net_received_amount != null ? Number(p.transaction_details.net_received_amount) : null;
  const taxa = status === "aprovada" && liq != null ? Math.max(0, +(bruto - liq).toFixed(2)) : 0;
  const metodo = p.payment_type_id === "credit_card" || p.payment_type_id === "debit_card" ? "cartao"
    : (p.payment_method_id === "pix" || p.payment_type_id === "bank_transfer" ? "pix" : String(p.payment_type_id || "outro"));
  const email = limpa(p.payer && p.payer.email, 120);
  const t = now();

  const ja = await env.DB.prepare("SELECT status, upd FROM orders WHERE id=?").bind(id).first();
  if (ja && ja.status === status) return json({ ok: true, repetido: true }); // aviso repetido

  // Origem: UTM do pedido > visita (vid, fbclid, fbp) > pedido anterior do mesmo e-mail
  let o = {
    utm_source: limpa(x.utm_source), utm_medium: limpa(x.utm_medium), utm_campaign: limpa(x.utm_campaign),
    utm_content: limpa(x.utm_content), utm_term: limpa(x.utm_term),
    fbclid: limpa(x.fbclid) || fbclidDoFbc(x.fbc), fbc: limpa(x.fbc, 300), fbp: limpa(x.fbp, 100), vid: limpa(x.vid, 60),
  };
  let origem = o.utm_content || o.utm_campaign ? "direto" : "sem origem";
  if (origem === "sem origem") {
    let v = null;
    if (o.vid) v = await env.DB.prepare("SELECT * FROM visits WHERE vid=?").bind(o.vid).first();
    if (!v && o.fbclid) v = await env.DB.prepare("SELECT * FROM visits WHERE fbclid=? ORDER BY first_ts DESC LIMIT 1").bind(o.fbclid).first();
    if (!v && o.fbp) v = await env.DB.prepare("SELECT * FROM visits WHERE fbp=? ORDER BY first_ts DESC LIMIT 1").bind(o.fbp).first();
    if (v && (v.utm_content || v.utm_campaign || v.fbclid)) {
      for (const c of ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "fbclid", "fbc", "fbp"]) o[c] = o[c] || v[c];
      o.vid = o.vid || v.vid;
      origem = "recuperada pela visita";
    }
  }
  if (origem === "sem origem" && email) {
    const a = await env.DB.prepare("SELECT * FROM orders WHERE email=? AND id<>? AND origin<>'sem origem' ORDER BY ts DESC LIMIT 1").bind(email, id).first();
    if (a) {
      for (const c of ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "fbclid", "fbc", "fbp", "vid"]) o[c] = o[c] || a[c];
      origem = "herdada";
    }
  }
  const ad = idDeAnuncio(o.utm_content);

  // Nome e telefone só ficam em pedido não pago (recuperar Pix) e somem em 7 dias.
  const naoPago = status === "pendente" || status === "recusada";
  const nome = naoPago ? limpa(((p.payer && p.payer.first_name) || "") + " " + ((p.payer && p.payer.last_name) || ""), 80).trim() || null : null;
  const fone = naoPago && p.payer && p.payer.phone ? limpa((p.payer.phone.area_code || "") + (p.payer.phone.number || ""), 20) : null;

  await env.DB.prepare(
    `INSERT INTO orders(id,ts,upd,status,method,gross,net,fee,product,is_bump,offer,email,phone,name,purge_at,
       utm_source,utm_medium,utm_campaign,utm_content,utm_term,ad_id,fbclid,fbc,fbp,vid,origin)
     VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
     ON CONFLICT(id) DO UPDATE SET upd=excluded.upd,status=excluded.status,net=excluded.net,fee=excluded.fee,
       method=excluded.method,phone=excluded.phone,name=excluded.name,purge_at=excluded.purge_at,
       origin=CASE WHEN orders.origin='sem origem' THEN excluded.origin ELSE orders.origin END`
  ).bind(
    id, ja ? (await env.DB.prepare("SELECT ts FROM orders WHERE id=?").bind(id).first()).ts : t, t, status, metodo,
    bruto, liq, taxa, limpa(x.product, 40) || "produto", x.is_bump ? 1 : 0, null, email, fone, nome, naoPago ? t + SETE_DIAS : null,
    o.utm_source, o.utm_medium, o.utm_campaign, o.utm_content, o.utm_term, ad, o.fbclid, o.fbc, o.fbp, o.vid, origem
  ).run();
  return json({ ok: true, origem });
}

// ---------- Eventos da página ----------
export async function evento(req, env, ctx) {
  const origin = req.headers.get("origin") || "";
  const permitidas = String(env.SITE_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
  const cors = permitidas.includes(origin) ? { "access-control-allow-origin": origin, "access-control-allow-credentials": "true", vary: "origin" } : {};
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors, "access-control-allow-methods": "POST", "access-control-allow-headers": "content-type" } });
  if (!permitidas.includes(origin)) return json({ ok: false }, 403);
  let b;
  try { b = JSON.parse(await req.text()); } catch { return json({ ok: false }, 400, cors); }

  const vid = limpa(b.vid, 60), nome = limpa(b.ev, 40), eid = limpa(b.eid, 80);
  if (!vid || !/^(PageView|InitiateCheckout)$/.test(nome || "")) return json({ ok: false }, 400, cors);

  const ua = limpa(req.headers.get("user-agent"), 300) || "";
  const ip = req.headers.get("cf-connecting-ip") || "";
  const cf = req.cf || {};
  const asn = Number(cf.asn || 0), pais = limpa(cf.country, 2), regiao = limpa(cf.regionCode || cf.region, 10);
  const t = now();
  const fbc = limpa(b.fbc, 300), fbp = limpa(b.fbp, 100);
  const fbclid = limpa(b.fbclid, 200) || fbclidDoFbc(fbc);
  const ad = idDeAnuncio(b.utm_content);

  // ---- Filtro de robôs ----
  let bot = 0, why = null;
  if (ASN_META.has(asn)) { bot = 1; why = "rede do Meta"; }
  else if (BOTS_UA.test(ua)) { bot = 1; why = "user agent de robô"; }
  const existente = await env.DB.prepare("SELECT vid, bot FROM visits WHERE vid=?").bind(vid).first();
  if (!bot && !existente && ad) {
    const r = await env.DB.prepare("SELECT COUNT(*) n FROM visits WHERE ad_id=? AND first_ts>=? AND bot=0").bind(ad, t - 60).first();
    if (r && r.n >= 8) { bot = 1; why = "rajada de visitas"; }
  }

  if (existente) {
    await env.DB.prepare("UPDATE visits SET last_ts=?, hits=hits+1, fbc=COALESCE(fbc,?), fbp=COALESCE(fbp,?), fbclid=COALESCE(fbclid,?), bot=MAX(bot,?), bot_why=COALESCE(bot_why,?) WHERE vid=?")
      .bind(t, fbc, fbp, fbclid, bot, why, vid).run();
    if (existente.bot) bot = 1;
  } else {
    await env.DB.prepare(
      `INSERT INTO visits(vid,first_ts,last_ts,country,region,asn,ua,fbclid,fbc,fbp,utm_source,utm_medium,utm_campaign,utm_content,utm_term,ad_id,page,bot,bot_why)
       VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`
    ).bind(vid, t, t, pais, regiao, asn, ua, fbclid, fbc, fbp, limpa(b.utm_source), limpa(b.utm_medium), limpa(b.utm_campaign),
      limpa(b.utm_content), limpa(b.utm_term), ad, limpa(b.path, 200), bot, why).run();
  }
  const ins = await env.DB.prepare("INSERT INTO events(ts,vid,name,event_id,page,bot) VALUES(?,?,?,?,?,?)")
    .bind(t, vid, nome, eid, limpa(b.path, 200), bot).run();

  // Robô: não manda ao Meta (a página abre normal para ele).
  if (!bot) ctx.waitUntil(enviarCapi(env, { nome, eid, vid, ua, ip, fbc, fbp, pais, regiao, url: limpa(b.url, 500), t, rowid: ins.meta && ins.meta.last_row_id, valor: Number(b.value) > 0 && Number(b.value) < 100000 ? Number(b.value) : null }));
  return json({ ok: true, bot: !!bot }, 200, cors);
}

async function enviarCapi(env, d) {
  const tokenCapi = env.META_CAPI_TOKEN || env.META_TOKEN;
  if (!tokenCapi || !env.PIXEL_ID) return;
  let ok = 0, err = null;
  try {
    const user = { client_ip_address: d.ip || undefined, client_user_agent: d.ua, fbc: d.fbc || undefined, fbp: d.fbp || undefined, external_id: [await sha256(d.vid)] };
    if (d.pais) user.country = [await sha256(d.pais)];
    if (d.regiao) user.st = [await sha256(d.regiao)];
    const r = await fetch(`https://graph.facebook.com/v21.0/${env.PIXEL_ID}/events?access_token=${encodeURIComponent(tokenCapi)}`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ data: [{ event_name: d.nome, event_time: d.t, event_id: d.eid, event_source_url: d.url, action_source: "website", user_data: user, ...(d.valor ? { custom_data: { value: d.valor, currency: "BRL" } } : {}) }] }),
    });
    ok = r.ok ? 1 : 0;
    if (!r.ok) err = String(await r.text()).replace(/access_token=[^&"\s]+/g, "").slice(0, 300);
  } catch (e) { err = String(e && e.message || e).slice(0, 200); }
  if (d.rowid) await env.DB.prepare("UPDATE events SET capi_ok=?, capi_err=? WHERE id=?").bind(ok, err, d.rowid).run();
}

// ---------- Script da página (/s.js) ----------
export function script(env) {
  const js = `(function(){
try{
var PIX=${JSON.stringify(env.PIXEL_ID || "")},EV=${JSON.stringify("__WORKER__")}+"/api/ev";
function rd(n){var m=document.cookie.match(new RegExp("(?:^|; )"+n+"=([^;]*)"));return m?decodeURIComponent(m[1]):""}
function wr(n,v){document.cookie=n+"="+encodeURIComponent(v)+";max-age=31536000;path=/;SameSite=Lax"+(location.protocol==="https:"?";Secure":"")}
function rid(){var a=new Uint8Array(12);crypto.getRandomValues(a);return Array.prototype.map.call(a,function(b){return("0"+b.toString(16)).slice(-2)}).join("")}
var q=new URLSearchParams(location.search);
if(q.get("preview")==="1"){window.__trk={preview:1};return}
var vid=rd("_dvid");if(!vid){vid=rid();wr("_dvid",vid)}
var fbclid=q.get("fbclid");
if(fbclid&&!/^fb\\.1\\./.test(rd("_fbc")))wr("_fbc","fb.1."+Date.now()+"."+fbclid);
var utm={};["utm_source","utm_medium","utm_campaign","utm_content","utm_term"].forEach(function(k){var v=q.get(k)||rd("_"+k);if(v){utm[k]=v;if(q.get(k))wr("_"+k,v)}});
// Pixel do Meta com external_id
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");
fbq("init",PIX,{external_id:vid});
function send(ev,val){
 var eid=rid();
 var cd=val>0?{value:val,currency:"BRL"}:{};
 try{fbq("track",ev,cd,{eventID:eid})}catch(e){}
 var b=JSON.stringify({vid:vid,ev:ev,eid:eid,value:val>0?val:0,url:location.href.split("#")[0],path:location.pathname,fbc:rd("_fbc"),fbp:rd("_fbp"),fbclid:fbclid||"",
  utm_source:utm.utm_source,utm_medium:utm.utm_medium,utm_campaign:utm.utm_campaign,utm_content:utm.utm_content,utm_term:utm.utm_term});
 try{fetch(EV,{method:"POST",body:b,keepalive:true,credentials:"omit",headers:{"content-type":"text/plain"}}).catch(function(){})}catch(e){}
}
window.__trk={vid:vid,send:send,get:function(){return{vid:vid,fbc:rd("_fbc"),fbp:rd("_fbp"),fbclid:fbclid||"",utm_source:utm.utm_source||"",utm_medium:utm.utm_medium||"",utm_campaign:utm.utm_campaign||"",utm_content:utm.utm_content||"",utm_term:utm.utm_term||""}}};
// o _fbp é criado pelo pixel um instante depois do primeiro fbq
setTimeout(function(){send("PageView")},400);
}catch(e){}
})();`;
  return js;
}
