# Canção da Estrada — música personalizada com IA (página /musica)

Produto novo, separado do app. Mesma estrutura do funil Heartnote do Rafael (quiz → prévia grátis → paga → música completa por e-mail),
feito para caminhoneiro e família. **No ar desde 08/12/2026** em frete.trilhanova.shop/musica.

## Decisões (08/12/2026)
- Quem compra e para quem: o quiz pergunta (esposa, filhos, mãe, pai caminhoneiro, marido caminhoneiro, amigo, "para mim").
- Endereço, pagamento e servidor: o Rafael não respondeu; o Claude assumiu (dá para mudar):
  - endereço **frete.trilhanova.shop/musica** (pasta `musica/` deste repositório);
  - pagamento **Mercado Pago** (Pix e cartão até 3x), igual ao app, pagamento único;
  - servidor: **função nova `musica`** no Supabase do Diário de Bordo. O Heartnote não foi mexido.
- Nome "Canção da Estrada" e preço **R$ 14,90** (decidido pelo Rafael em 08/12/2026; nome ainda provisório).

## Arquivos
| Arquivo | O que é |
|---|---|
| `musica/index.html` | página + quiz de 8 passos (para quem, ocasião, estilo, voz, sentimento, nome, história, e-mail) |
| `musica/musica.js` | quiz, janela de espera, prévia de 60 s, Pix (QR + copia e cola), cartão, volta do cartão, link do e-mail (`?id=`) |
| `musica/estilo.css` | visual do app (asfalto + amarelo de placa, letra grande) |
| `musica/termos.html`, `musica/privacidade.html` | falta o **e-mail de contato** (marcado `<!-- CONTATO -->`) |
| `supabase/functions/musica/index.ts` | servidor: letra (Claude), música (fal.ai), corte da prévia, Pix/cartão, entrega por e-mail |
| `supabase/migrations/20261208_musica.sql` | tabela `musicas` + bucket `musicas` (não mexe nas tabelas do app) |
| `sw.js` | 1 linha: o modo sem sinal do app ignora `/musica` (CACHE `bordo-v5`) |

## Como funciona
1. Quiz → `POST musica/quiz` grava a linha em `musicas` e, em segundo plano, o Claude escreve a letra e o fal.ai (MiniMax; se falhar, ACE-Step) grava a música.
2. A tela pergunta `status` a cada 2–4 s. Quando o fal.ai avisa (`falhook`), a função baixa o áudio, guarda a **completa** com nome aleatório
   e uma **prévia de 60 s** cortada no servidor (a completa nunca vai para o navegador antes de pagar). Manda e-mail com o link da prévia.
3. Prévia toca na própria janela. Pix ou cartão (`pagar`). `external_reference = musica|<id>`; aviso do MP em `musica/mp`.
4. Pagamento aprovado (aviso do MP ou a tela conferindo, o que chegar primeiro; trava para entregar **uma vez só**):
   e-mail com o link da música completa + letra para o cliente, e aviso "VENDA" para o Rafael.
5. Se algo falha (letra, música, limite do dia), o pedido vai para a **fila**: o cliente vê "mandamos por e-mail" e o Rafael recebe um aviso.

## Gasto (nada é gerado sem as chaves que o Rafael põe)
- Cada prévia gasta 1 letra no Claude + 1 música no fal.ai, **mesmo que a pessoa não compre**.
- Travas: no máximo **20 músicas automáticas por dia** (`MUSICA_LIMITE_DIA`), 3 por e-mail por dia, **20 quizzes por IP por hora**
  (era 5; em 08/12 bloqueou a esposa do Rafael no mesmo Wi-Fi depois dos testes — casa e 4G dividem o mesmo IP).
  Passou disso → fila + aviso.
- Supabase grátis: 1 GB de arquivos (~200 a 300 músicas). Olhar de vez em quando.

## Para ligar (falta o Rafael)
1. Aprovar o branch `musica` (vira `main` → Hostinger publica /musica).
2. ~~SQL, função `musica` e chaves~~ (feito em 08/12/2026). Ao mudar o código da função, publicar de novo pelo editor do painel.
   `MP_ACCESS_TOKEN` e `SMTP_PASS` já existem. Opcionais: `MUSICA_PRECO`, `MUSICA_LIMITE_DIA`, `MUSICA_AVISO`.
5. Pôr o e-mail de contato em termos e privacidade.
6. Fazer 1 música de teste e 1 compra real por Pix.

## Testes (08/12/2026)
- Servidor rodado no Deno com Supabase, Claude, fal.ai, Mercado Pago e e-mail falsos: 37 conferências ok
  (prévia cortada, link da completa não vaza, entrega uma vez só, pagamento de outro pedido não libera, valor menor não libera,
  limite do dia manda para a fila, pagamento do app é ignorado).
- Telas no Playwright (celular 390 px e computador): quiz, correção de e-mail, espera, prévia, Pix, aprovado, volta do cartão, cartão recusado. Sem erros no console.
- **Teste real 08/12/2026** (função `musica` no ar no Supabase, Verify JWT desligado; tabela e bucket criados; chaves coladas pelo Rafael):
  pedido de teste (Carlos/Ana, modão) ficou pronto em 2 min 40 s, título "Boa Noite às Nove", prévia de 60 s;
  Pix real de R$ 14,90 gerado (não pago). Falta: pagar um Pix de verdade para testar a entrega por e-mail.

## Ideias do imperialmelody.com (08/12/2026, pedido do Rafael)
Site de outro funil de música que o Rafael também criou. Aproveitado, em versão verdadeira:
- **Faixa de oferta com contagem regressiva**: "Oferta de Natal R$ 14,90 (depois R$ 24,90), termina em…". A data é real:
  `MUSICA_PROMO_ATE` (padrão 24/12 23:59 Brasília). Depois disso o servidor cobra `MUSICA_PRECO_DEPOIS` (padrão 24,90) sozinho;
  quem fez o quiz antes mantém o preço gravado no pedido. Rota `oferta`. "Somente hoje" todo dia **não** (propaganda enganosa / regra da Meta).
- **Exemplos para ouvir** (seção #exemplos + botão "Ouvir exemplos" no topo): lista `EXEMPLOS` em `musica.js`. Hoje usa as 4 prévias de teste
  de 08/12 (feitas antes do ajuste de pronúncia) — **trocar** pelas novas quando o Rafael aprovar.
- **Atividade recente** (canto da tela): rota `recentes`, só pedidos reais prontos nas últimas 48 h, sem nome/e-mail (para quem + estilo + há quanto tempo).
  Pedidos com `utm_source` começando por "teste" não aparecem. Sem número inventado de "+10.000 clientes".
- **Ver meu pedido** no topo (pedido salvo no celular) e **Dúvidas** (FAQ).
- Não copiado: depoimentos (não temos reais ainda), contador de clientes, nomes inventados.

## Download na página (08/12/2026)
Ideia do Rafael (ele pagou um Pix real com e-mail inventado e a música foi para o e-mail errado): depois de pago, a própria página
mostra a música completa com **Baixar a música**, **Mandar no WhatsApp** (link da página) e a letra. `ouvir` só devolve o link da
completa quando `pago_em` está preenchido. O e-mail da completa também leva o link da página.
Primeira venda real (teste do Rafael): 08/12/2026, R$ 14,90, entregue 2 s após o Pix.

## Pronúncia (08/12/2026)
O Rafael notou palavras mal pronunciadas. A IA de música lê o texto ao pé da letra. Ajustes:
- o prompt da letra pede números por extenso, nada de siglas/letras soltas, marcas escritas como se fala ("Scânia"), sem palavras estrangeiras ou símbolos, palavras comuns;
- `paraCantar()` converte antes de mandar ao fal.ai: números → por extenso, `km` → quilômetros, siglas → letras faladas (BR → bê-érre, R → érre). A letra do e-mail continua a original;
- estilo pede "native Brazilian singer, Brazilian accent, clear diction".
- Se uma palavra específica continuar errada, acrescentar em `PRONUNCIA` (como escrever para soar certo) e publicar a função.
- 08/12 (2ª rodada, Rafael ouviu): letra mostrava números por extenso e a IA ainda cantava número errado; falou "bolêia" e "churasco".
  Mudança: a letra **não usa número nenhum** nem código/sigla (fica natural para o cliente ler); dicionário `PRONUNCIA` só na versão cantada
  (boleia→boléia, ideia→idéia, churrasco→churrásco, Scania→Scânia…). Pedido de teste pode forçar o modelo (`teste_provedor`: minimax|ace)
  para comparar. Comparação MiniMax x ACE: pendente (bateu na trava de 5 pedidos por hora por IP).
- Ideia em aberto: testar o ACE-Step (`MUSICA_PROVEDOR=ace`, recebe `vocal_language: pt`) contra o MiniMax em português.

- 08/12 (3ª rodada): `PROIBIDAS` (boleia, churrasco…) e `riscosDaLetra()`: se a letra vier com número, sigla ou palavra proibida,
  o servidor pede de novo à IA (até 3 vezes). O pedido à IA não sugere mais "boleia" nem "BR".

- 08/12 (regra do Rafael): "boleia" (e churrasco) **só se o cliente escrever na história** (`proibidasPara()`); senão a letra é refeita.
- 08/12: os 4 exemplos antigos tinham palavras erradas (BR 116, bolêia…) → **tirados da página**. `EXEMPLOS` em `musica.js` fica vazio
  (seção e botão "Ouvir exemplos" escondidos) até o Rafael aprovar músicas novas de ouvido (`musica/ouvir-testes.html`).
- 08/12 12h41: Rafael aprovou as 3 músicas do pack v2 → viraram os exemplos da página. **Pixel do Meta** (2259208501675823, o mesmo do app)
  colocado em /musica: PageView, Lead (quiz enviado), InitiateCheckout (tocou em pagar), Purchase (aprovado, R$ 14,90).

## "Ouvido" da IA (08/12/2026, pedido do Rafael: "pesquise algo para você poder OUVIR")
- Sem skill pronta; os sites dos modelos (Hugging Face, OpenAI) são bloqueados no servidor do Claude.
- Solução: a função `musica` manda a prévia para o **Whisper large-v3 da Groq** (plano grátis, mesma `GROQ_API_KEY` do app),
  **sem** a letra como dica, e compara o que ouviu com a letra (`compararLetra`): nota 0–100 e lista de palavras que não deu para entender.
- Roda sozinho quando a música fica pronta (guarda em `meta.ouvido`). Rota `POST musica/ouvir-ia {id, refazer?}`.
- Atenção: com instrumento por baixo, o Whisper erra um pouco até quando a voz está boa. Serve para **comparar** versões e achar palavras-problema.
- Primeira rodada (08/12): o ouvido **confirmou o que o Rafael ouviu** nas antigas ("Boa Noite às Nove" 66, errou boleia/números;
  "Pedrinha pra Luísa" 92, errou "érre cento e dezesseis"). Novas: A1 97, A2 59, B1 89 (1º verso embolado; Rafael achou ruim),
  B2 73, C1 100, C2 86. **Versão 1 = MiniMax ganhou nas três** → MiniMax continua o padrão.

## Pendências / ideias
- Nome definitivo e preço. Promoção de Natal?
- E-mail de contato para suporte e reembolso.
- Painel para refazer pedido da fila (hoje: pedir ao Claude).
- Ler os termos de uso comercial do fal.ai (pendente desde o Heartnote).
- Anúncio/vídeo: música de exemplo (com dados inventados) para a página.

## /presente — "Canção Pra Quem Você Ama" (12/12/2026)
Produto paralelo, público geral (casal, pais, filhos, amigos). Mesma estrutura da /musica, outro endereço.
- Página: `presente/` (frete.trilhanova.shop/presente/). Preço R$ 14,90 (mesma promo até 24/12). Paleta vinho + rosa.
- Usa a mesma função `musica` do Supabase. O quiz manda `produto: "presente"`; a função troca a letra (geral, não caminhoneiro), o nome da marca no e-mail/Mercado Pago e o site de retorno.
- Sem exemplos de áudio por enquanto (seção escondida). Falta gerar exemplos gerais e o Rafael aprovar.
- Painel: vendas entram como produto `presente`.
- Limite diário de músicas (`MUSICA_LIMITE_DIA`, padrão 20) é dividido entre os dois produtos. Subir quando os anúncios rodarem.
- Função com a mudança: **publicada no Supabase em 12/12/2026** (teste: `/recentes?produto=presente` responde lista vazia; `/recentes` segue com as músicas dos caminhoneiros).
