# Painel de tracking (Cloudflare Worker + D1)

Código no branch `painel`, pasta `painel/` (Cloudflare publica sozinho). URL: https://painel-tracking.rafaeldisconzi.workers.dev
Entrada do painel: `?k=<PANEL_KEY>` (sem chave = 404). Chaves só nos Secrets do Cloudflare.

## Fase 1 (feita em 08/12/2026)
- Worker: `/s.js` (script da página: Pixel + API de Conversões, mesmo event_id), `/api/ev`, `/api/mp` (webhook), cron 15 min.
- Site: `/musica` e `/assinar` carregam `/s.js`; InitiateCheckout passa pelo painel com valor.
- Pagamentos: `supabase/functions/musica` e `pix` mandam `metadata` (vid, fbc, fbp, utm_*) ao Mercado Pago e avisam o painel (`painel()`), sem nunca travar a venda.
- Secrets do Supabase (Rafael cria): `PAINEL_URL` e `PAINEL_KEY` (= `WEBHOOK_KEY` do Cloudflare). Sem eles, nada é enviado.
- Falta: publicar as 2 funções no editor do Supabase; criar `META_TOKEN` (ads_read, ads_management); UTMs nos anúncios
  (`utm_source=meta&utm_campaign={{campaign.id}}&utm_medium={{adset.id}}&utm_content={{ad.id}}`).
- Fases 2 (painel/abas) e 3 (alertas, regras, mapa de calor, jornada): não iniciadas.
