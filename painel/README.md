# Painel de tracking (Cloudflare Worker + D1)
Ramo `painel`. Não fica no site (Hostinger publica só a `main`).
- `src/` código do Worker; `schema.sql` tabelas (o Worker cria sozinho); `test/simular.mjs` teste local.
- Segredos só na Cloudflare (Variables and Secrets): `PANEL_KEY`, `WEBHOOK_KEY`, `META_CAPI_TOKEN` (API de Conversões, do conjunto de dados) e `META_TOKEN` (ler gastos dos anúncios).
- Local: `npm i && npx wrangler dev --local --port 8799` e `node test/simular.mjs`.
