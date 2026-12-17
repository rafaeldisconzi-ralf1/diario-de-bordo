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
- **Mais 8 anúncios subidos em 13/12** (campanha R$ 30/dia agora tem 12): P05 Pergunta (C) · P06 Pai (D) · P07 Casal (E) · P08 Passos sem preço (F) · P09 Caminhoneiro sem preço (V1). Imagens (feed 1:1): P10 Mãe · P11 Casal · P12 Pai.
- **Campanha separada +50 (13/12/2026):** "Presente +50 - Canção Pra Quem Você Ama - dez/26", Vendas, Advantage+ **R$ 20/dia**, sem término, começa 14/12 09:00, status "Programado". Conjunto "Amplo Brasil 50+ - Advantage+" (idade mínima 18, **sugestão de público 50–65+**). Mesmo pixel e evento. 6 anúncios: P13 Casados (G) · P14 Neto sem preço (H) · P15 Ceia (K) · P16 Pais (I2) · P17 Gaveta (J2) · P18 Ceia 2 (K2). Link com `utm_campaign=presente_dez_50&utm_content=P13..P18`. Mesmo texto, título, descrição e botão. Aprimoramentos desligados.
- **Gasto total do /presente: R$ 50/dia** (R$ 30 geral + R$ 20 +50). Música (/musica) segue com R$ 20/dia.
- **Pendente do Meta:** o anúncio "M02 - Ele roda o Brasil" da campanha de música tem uma edição de criativo não publicada (não é desta tarefa; não publicar sem o Rafael ver).
- **Reserva** (ainda não subidos): nenhum vídeo; todos foram usados.
- **Em 24/12:** trocar o texto para R$ 24,90 nos 18 anúncios do /presente e tirar do ar B, F, H (citam 24/12 na narração; as versões sem preço de B, F, H já estão no ar).

## Como subir vídeo no Gerenciador (truque que funciona)
O Chrome do Rafael não abre o seletor de arquivos nativo. Solução: no `javascript_tool` trocar `HTMLInputElement.prototype.click` para anexar o input na página (id `__fi`), clicar em "Carregar", achar o input com `find` e usar `file_upload` (limite 3,8 MB por arquivo; por isso versões 720x1280 em `/home/claude/pv/up/`). Ao duplicar anúncio, apagar a mídia (lixeira) e adicionar o vídeo de novo: se não, a Meta deixa junto um recorte automático 4:5 do vídeo antigo.

## Para fazer
- Dia 14/12 depois das 9h: ver se os 4 anúncios saíram da análise, se gastou e se o saldo da conta cobre.
- Em 3–4 dias: trocar os anúncios que não gastam ou não geram finalização por reservas.
- **24/12:** trocar o texto dos anúncios para R$ 24,90.
- Conferir "Erro no pagamento" antigo na conta.

## 17/12/2026 — idade dos anúncios (45+)
- Problema: nas campanhas Advantage+ a idade é só sugestão. Os anúncios chegavam a 18–34 anos (cerca de 90% do alcance no conjunto 25+).
- Advantage+ só trava idade mínima (máx. 25). Idade máxima não trava.
- Feito: idade mínima 25 nos conjuntos "25+" e "50+" (já publicado).
- Criada e publicada 17/12 ~07:20: campanha "Presente 45+ manual" (R$ 30/dia), conjunto "Manual 45-65+ Brasil" com idade 45–65+ TRAVADA (opção "Limitar mais o alcance" + "Usar como sugestão" desmarcado), 12 anúncios P01–P12 copiados.
- Campanha "Presente" (25+, R$ 30/dia) PAUSADA em 17/12. "Presente +50" (R$ 20/dia) segue ativa.
- Conferir em 18/12: detalhamento por idade da campanha 45+ manual (não deve ter ninguém abaixo de 45).
