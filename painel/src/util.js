// Funções pequenas usadas em todo o Worker.
export const now = () => Math.floor(Date.now() / 1000);

export async function sha256(txt) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(String(txt).trim().toLowerCase()));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// Comparação sem vazar tempo (para chaves).
export function igual(a, b) {
  a = String(a || ""); b = String(b || "");
  if (!a || !b || a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

export function cookie(req, nome) {
  const m = (req.headers.get("cookie") || "").match(new RegExp("(?:^|; )" + nome + "=([^;]*)"));
  return m ? decodeURIComponent(m[1]) : "";
}

export const json = (o, status = 200, extra = {}) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store", ...extra } });

export const naoAchou = () => new Response("Not found", { status: 404, headers: { "cache-control": "no-store" } });

export const limpa = (v, n = 200) => (v == null ? null : String(v).slice(0, n));

// fbc tem a forma fb.1.<tempo>.<fbclid>
export const fbclidDoFbc = (fbc) => { const p = String(fbc || "").split("."); return p.length >= 4 ? p.slice(3).join(".") : null; };

export const idDeAnuncio = (v) => (/^\d{6,}$/.test(String(v || "")) ? String(v) : null);

export const BOTS_UA = /bot|crawl|spider|facebookexternalhit|facebot|meta-external|headless|lighthouse|pagespeed|preview|python-requests|curl\/|wget|go-http|java\//i;
export const ASN_META = new Set([32934, 63293, 54115]);

export async function getSetting(env, k, def = null) {
  const r = await env.DB.prepare("SELECT v FROM settings WHERE k=?").bind(k).first();
  return r ? r.v : def;
}
export async function setSetting(env, k, v) {
  await env.DB.prepare("INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v").bind(k, String(v)).run();
}
