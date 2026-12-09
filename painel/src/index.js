import { naoAchou, json, igual, cookie } from "./util.js";
import { webhook, evento, script } from "./collect.js";
import { rodar } from "./cron.js";
import { pagina } from "./painel.js";
import { SCHEMA } from "./schema.js";

let pronto = false;
async function garantirBanco(env) {
  if (pronto) return;
  const partes = SCHEMA.split(";").map((s) => s.trim()).filter(Boolean);
  await env.DB.batch(partes.map((q) => env.DB.prepare(q)));
  pronto = true;
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const p = url.pathname;
    try {
      if (p !== "/s.js") await garantirBanco(env);
      if (p === "/s.js") {
        const base = url.origin;
        return new Response(script(env).replace('"__WORKER__"', JSON.stringify(base)), {
          headers: { "content-type": "application/javascript; charset=utf-8", "cache-control": "public, max-age=300", "access-control-allow-origin": "*" },
        });
      }
      if (p === "/api/ev") return await evento(req, env, ctx);
      if (p === "/api/mp" && req.method === "POST") return (await webhook(req, env)) || naoAchou();

      // Painel (fase 2): sem a chave, 404.
      // A chave pode ter & ou outros símbolos: lê tudo depois de "k=" sem quebrar em "&".
      let k = null;
      const i = url.search.indexOf("k=");
      if (i >= 0 && (i === 1 || url.search[i - 1] === "&")) { try { k = decodeURIComponent(url.search.slice(i + 2)); } catch { k = url.search.slice(i + 2); } }
      const logado = igual(cookie(req, "pk"), env.PANEL_KEY);
      if (!logado && !igual(k, env.PANEL_KEY)) return naoAchou();
      if (!logado) {
        return new Response(null, { status: 302, headers: {
          location: url.pathname, "cache-control": "no-store",
          "set-cookie": `pk=${encodeURIComponent(env.PANEL_KEY)}; Max-Age=31536000; Path=/; HttpOnly; Secure; SameSite=Lax`,
        } });
      }
      if (p === "/api/rodar") { await rodar(env); return new Response(null, { status: 302, headers: { location: "/?a=testes", "cache-control": "no-store" } }); }
      if (p === "/") return await pagina(env, url);
      return naoAchou();
    } catch (e) {
      return json({ erro: String(e && e.message || e).slice(0, 200) }, 500);
    }
  },
  async scheduled(_ev, env, ctx) { ctx.waitUntil(garantirBanco(env).then(() => rodar(env))); },
};
