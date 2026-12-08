# Painel de tracking (Cloudflare Worker + D1)
Ramo `painel`. Não fica no site (Hostinger publica só a `main`).
- `src/` código do Worker; `schema.sql` tabelas (o Worker cria sozinho); `test/simular.mjs` teste local.
- Segredos só na Cloudflare (Variables and Secrets): `PANEL_KEY`, `WEBHOOK_KEY`, `META_TOKEN`.
- Local: `npm i && npx wrangler dev --local --port 8799` e `node test/simular.mjs`.
