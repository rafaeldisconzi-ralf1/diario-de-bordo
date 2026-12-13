# Canção Pra Quem Você Ama (/presente) — campanha e criativos

Produto geral (não só caminhoneiro), irmão da Canção da Estrada. Página: /presente. Preço R$ 14,90 até 24/12/2026, depois R$ 24,90.
Criativos e código dos vídeos: `marketing/presente/`. Manual de Meta Ads: `docs/meta-ads.md`.

## Campanha no ar (publicada 13/12/2026, começa 14/12/2026 às 09:00)
- **Campanha:** "Presente - Canção Pra Quem Você Ama - dez/26". Objetivo Vendas, Advantage+ campaign budget **R$ 30/dia**, sem data de término. Status "Programado".
- **Conjunto único:** "Amplo Brasil 25+ - Advantage+". Site, pixel "Diário de Bordo - Site", evento **Iniciar finalização da compra**, atribuição padrão (7 dias clique), público Brasil Advantage+, posicionamentos Advantage+. Sem limite de gastos.
- **Por que 1 conjunto só:** conselho do Muse (IA da Meta, 13/12). Com R$ 30/dia dois conjuntos (25–49 e 50+) dividiriam demais. A divisão por idade fica por conta dos vídeos.
- **4 anúncios iniciais** (todos sem preço no vídeo; texto fala R$ 14,90): 
  - P01 Mãe chora (A) · P02 Flores (B) · P03 Pais tem tudo (I, 50+) · P04 Gaveta (J, 50+)
  - Link: https://frete.trilhanova.shop/presente/ com `utm_source=meta&utm_medium=pago&utm_campaign=presente_dez&utm_content=P01..P04`.
  - Texto: "O presente de Natal que ninguém esquece 🎁 / Uma música com o nome dela e a história de vocês. / 🎧 Responda algumas perguntas e ouça uma prévia grátis, sem cartão. / 💛 Gostou? A música completa sai por R$ 14,90 (Pix ou cartão) e chega na hora, pra baixar e mandar no WhatsApp. / Sertanejo, pop, gospel, MPB, pagode... você escolhe o estilo."
  - Título "Uma música com a história de quem você ama"; descrição "Prévia grátis. Só paga se gostar."; botão "Saiba mais".
  - Todos os aprimoramentos da Meta (retoques, música, textos, imagens de IA) desligados. Sem linha "criado com IA" no texto.
- **Reserva para rodar a cada 3–4 dias** (não subidos): C, D, E, F, G, H, V1 (todos sem preço), K, I2, J2, K2.

## Como subir vídeo no Gerenciador (truque que funciona)
O Chrome do Rafael não abre o seletor de arquivos nativo. Solução: no `javascript_tool` trocar `HTMLInputElement.prototype.click` para anexar o input na página (id `__fi`), clicar em "Carregar", achar o input com `find` e usar `file_upload` (limite 3,8 MB por arquivo; por isso versões 720x1280 em `/home/claude/pv/up/`). Ao duplicar anúncio, apagar a mídia (lixeira) e adicionar o vídeo de novo: se não, a Meta deixa junto um recorte automático 4:5 do vídeo antigo.

## Para fazer
- Dia 14/12 depois das 9h: ver se os 4 anúncios saíram da análise, se gastou e se o saldo da conta cobre.
- Em 3–4 dias: trocar os anúncios que não gastam ou não geram finalização por reservas.
- **24/12:** trocar o texto dos anúncios para R$ 24,90.
- Conferir "Erro no pagamento" antigo na conta.
