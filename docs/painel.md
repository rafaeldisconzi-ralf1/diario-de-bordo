# Painel de tracking (Cloudflare Worker + D1)

Código no branch `painel`, pasta `painel/` (Cloudflare publica sozinho). URL: https://painel-tracking.rafaeldisconzi.workers.dev
Entrada do painel: `?k=<PANEL_KEY>` (sem chave = 404). Chaves só nos Secrets do Cloudflare.

## Fase 1 (feita em 08/12/2026)
- Worker: `/s.js` (script da página: Pixel + API de Conversões, mesmo event_id), `/api/ev`, `/api/mp` (webhook), cron 15 min.
- Site: `/musica` e `/assinar` carregam `/s.js`; InitiateCheckout passa pelo painel com valor.
- Pagamentos: `supabase/functions/musica` e `pix` mandam `metadata` (vid, fbc, fbp, utm_*) ao Mercado Pago e avisam o painel (`painel()`), sem nunca travar a venda.
- Secrets do Supabase (Rafael cria): `PAINEL_URL` e `PAINEL_KEY` (= `WEBHOOK_KEY` do Cloudflare). Sem eles, nada é enviado.
- Feito em 08/12 à noite: Secrets `PAINEL_URL` e `PAINEL_KEY` no Supabase; funções `pix` e `musica` publicadas com o aviso ao painel;
  `META_CAPI_TOKEN` (token do conjunto de dados, Secret) no Cloudflare para a API de Conversões.
- Os 8 anúncios da música já têm UTM por nome (`utm_source=meta&utm_medium=pago&utm_campaign=musica_dez&utm_content=M01`…),
  então `utm_content` NÃO é número de anúncio. Falta: o painel ligar o nome (M01, R1…) ao anúncio pelo nome em `meta_entities`
  (hoje `idDeAnuncio` só aceita número).
- Falta: `META_TOKEN` (ler gastos). O Meta exige um app no portfólio para gerar token de usuário do sistema:
  criar app grátis, adicioná-lo ao portfólio, dar à conta de anúncios acesso de leitura ao usuário do sistema e gerar token (ads_read).
- Ainda não testado com compra real depois da publicação das funções.
## Fase 2 (feita em 08/12/2026 à noite, branch `painel`, `src/painel.js`)
- Abas: Geral (frase do copiloto, KPIs, caminho do cliente), Ofertas, Tráfego (por anúncio + veredito), Financeiro, Tracking, Testes, Config.
- Períodos: Hoje, Ontem, 7 dias, 30 dias (horário de Brasília). Abrir: `https://painel-tracking.rafaeldisconzi.workers.dev/?k=<PANEL_KEY>` (1ª vez; depois o cookie vale 1 ano).
- O rótulo do link (M01, R1…) é ligado ao anúncio pelo nome em `meta_entities` (precisa do META_TOKEN); sem ele, aparece o próprio rótulo/número.
- Ainda não visto com dados reais (só teste local com dados inventados).
- Fase 3 (alertas, regras automáticas, mapa de calor, jornada do cliente): não iniciada.
