# Marketing

## Página de vendas (`/assinar/`)
Visual asfalto + amarelo (fontes Barlow / Barlow Condensed), texto simples para quem lê pouco, efeitos que
respeitam "reduzir movimento". Garantia de 7 dias. Bloco "Pagamento seguro pelo Mercado Pago".
Faixa amarela: "Feito para facilitar sua vida".
Depoimentos (10/11/2026): seção "O que os motoristas estão dizendo" com 4 prints de WhatsApp (Marcos, Cláudio, Juninho,
Nando) em `assinar/img/depoimento-N.webp/.jpg`, entre a faixa amarela e os preços. O Rafael confirmou que são
conversas reais. No celular os prints passam sozinhos a cada 4,5 s (param 9 s quando a pessoa
mexe; não andam com "reduzir movimento"), com bolinhas indicando qual está na tela. Antes de publicar novos, confirmar que são reais e que a pessoa topou aparecer.

## Vídeos prontos (9:16, ~30 s, voz "Arnold - Br" da ElevenLabs do Rafael)
| Vídeo | Gancho | Final |
|---|---|---|
| V1 propaganda | "Caminhoneiro, você sabe quanto sobrou da sua última viagem?" | Menos de R$ 1 por dia · Toque no link |
| V2 caderninho | "Ainda anota frete e diesel no caderninho?" | Toque no link · Comece hoje mesmo |
| V3 garantia | "Fechou o mês e não sabe se ganhou ou perdeu dinheiro?" | 7 dias de garantia |
| V4 diárias | "Ficou parado esperando descarga e perdeu a conta das diárias?" | Menos de R$ 1 por dia |
| V5 imagine (kit) | "Imagine que você rodou mil e cem quilômetros…" | Enquete: caderninho (A) ou celular (B)? |
| V6 3 sinais (kit) | "Três sinais de que você está perdendo dinheiro na estrada" | Toque no link |
| V7 conversa (sem voz) | Texto: "Um caminhoneiro sabe quanto sobrou. O outro não." + conversa de mensagens entre Zé e Carlos | "E você, sabe quanto sobrou?" · Toque no link · e faça igual ao Carlos |
| V8 nota da viagem (sem voz) | "Quanto sobra de um frete de R$ 9.040?" · nota impressa linha a linha, contador caindo até "SOBROU R$ 3.146,90" | "Lance sua primeira viagem hoje" · Toque no link |
| V11 custo por km (sem voz, 22 s, fundo verde pontilhado + hodômetro; pasta v19-custo-km) | "Quanto custa cada km do seu caminhão?" · diesel+pneu+manutenção+pedágio = R$ 3,53/km | "Saiba o seu custo por km" · Comenta APP |
| V14 diesel (COM voz Arnold-Br e legenda palavra por palavra, 33 s, fundo verde-escuro; pasta v23-diesel-voz) | "O diesel está a R$ 7,30 o litro" · ANP: R$ 6,07 há um ano, +20% | "Comenta DONO" e "Comenta APP" |
| V13 piso do frete (NÃO USAR, texto errado para empregado; sem voz, 22 s, fundo vinho com faixas; pasta v22-piso-frete) | "Já te pagaram frete abaixo do piso mínimo?" · Lei 13.703/2018 | "Veja quanto sobrou de cada viagem" · Comenta APP |
| V12 meta de sobra (sem voz, 22 s, fundo marrom com visor âmbar; pasta v21-meta-sobra) | "Quer sobrar R$ 5.000 por mês?" · faturar R$ 40.300 = R$ 4,03 por km | "Descubra o seu número" · Comenta APP |
| Zé Parte 7 (voz, 24 s, cenas desenhadas; pasta v20-ze-parte7) | O Zé ajuda o colega; frete de volta x jantar com a filha | "Comenta A ou B" |
| V10 frete bom/ruim (sem voz, 22 s, fundo azul quadriculado; pasta v17-frete-bom-ruim) | "Esse frete paga R$ 9.000. Mas sobra quanto?" · fretes A 1.100 km x B 700 km, descontos caindo, B sobra mais | "Não é o frete que paga. É o que sobra." · Comenta APP |
| V9 10 segundos (sem voz, 10 s, fundo amarelo listrado) | "Uma viagem inteira em 10 segundos" · Abasteceu? Gastou? Parou? Chegou? com as telas do app | "Saiba quanto sobrou de cada viagem" · Toque no link |

Arquivos no PC do Rafael: `Desktop/Diário de Bordo/Vídeos`. **Atenção:** as cópias com número no fim (`propaganda1`, `caderninho11`, `garantia22`, `diarias33`) mostram nome e placa reais no app ("Olá, Ademir"); não publicar. Usar as versões sem número (motorista Carlos).

Regras: **sem a estrada com faixas correndo no fundo** (usada até o V7; o Rafael pediu para trocar em 10/11). Variar o fundo a cada vídeo. **Nunca falar nem mostrar o domínio** no vídeo; nunca dados reais (placa, nome do pai).
"Caderninho" soou infantil para o Rafael como nome; nos vídeos pode trocar por "anotar no papel" se ele pedir.

## Como refazer / fazer vídeos novos
Atalho: skill **video-diario-de-bordo** (criada em 10/11/2026). Basta pedir "faz vídeo novo com o gancho X";
ela segue o passo a passo abaixo: roteiro para aprovar → voz (só com ok) → montagem → legendas → render → conferir → registrar aqui.

Fontes em `marketing/videos/`:
- `v1-a-v4/` — HyperFrames (kit "herk-edit-kit"). `base.html` é o V1; `gerar.py` monta V2–V4 trocando gancho e final
  e reaproveitando o meio da narração. Telas do app capturadas com dados inventados.
- `v7-conversa/` — estilo conversa de mensagens, **sem narração** (custo zero). `index.html` tem a função `render(t)`; `render.py` (Playwright + ffmpeg) grava quadro a quadro; `audio.py` gera batida, "plim" de mensagem e digitação com numpy. Para outra conversa, trocar a lista `M` no `index.html` e os tempos em `audio.py`.
- `v8-nota/` — estilo nota impressa + contador, fundo escuro liso com luz quente. Mesmo esquema do V7 (`index.html` com `render(t)`, `render.py`, `audio.py`).
- `v5-v6-kit/` — kit "série animada" (zip do Rafael): `build.py` (cenas), `mix.py` (voz + música + efeitos), `head.html`.
- Narração: gerar na ElevenLabs pelo navegador do Rafael (o ambiente do Claude não alcança a API). Para trazer o
  áudio: capturar o `<audio>` da página com MediaRecorder, copiar como base64 e passar por um arquivo temporário
  no GitHub (apagar logo depois).
- Legendas: whisper.cpp local (modelo medium) para os tempos das palavras.
- Render: `npx hyperframes render` com `HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome` e GSAP local (CDN bloqueado).

## Instagram (@appdiariodebordo)
Criado em 10/11/2026, perfil vazio. Arquivos em `marketing/instagram/` (`perfil.md` tem nome, bio, link e categoria).
- No ar (10/11): foto B (caminhão + "DIÁRIO DE BORDO"), nome "Diário de Bordo Caminhoneiro", bio de 4 linhas.
- Nome só pode mudar 2 vezes em 14 dias (Central de Contas da Meta).
- Link `/assinar/` e foto C colocados pelo Rafael no celular (10/11). Postar é sempre pelo celular dele (Claude não consegue enviar arquivos).
- Foto C (`foto-perfil-c.png`): versão maior da B, ocupa mais o círculo. O Chrome do Claude não consegue enviar arquivo; troca é pelo celular.
- Post 01 (`post-01/`), publicado em 10/11 (instagram.com/p/Dfj89wyIEuO): carrossel 5 slides 1080x1350 (gancho "quanto sobrou", o que sai, tela início, tela sobrou, preço + garantia) e `legenda.txt`. Refazer: `python3 gerar.py` dentro da pasta (precisa das fontes e das telas `01-inicio.png`/`07-sobrou.png` de `videos/v1-a-v4/` ao lado).
- Respostas automáticas (textos prontos em `respostas-automaticas.md`): conta virou Comercial em 10/11, Página do Facebook criada em 10/11; a ligação com o Instagram falhou ("não disponível no momento"), tentar de novo. Grátis no Meta Business Suite (computador) com conta profissional: resposta instantânea na 1ª mensagem, ausência, perguntas frequentes (até 4), palavras-chave (até 5, letra maiúscula conta, espera 15 min), comentário→direct. Ferramentas pagas (ManyChat etc.) fazem mais. Ainda não ativado.
- Como trabalhamos: Claude prepara, Rafael aprova, só então posta pelo Chrome dele.
- Próximo: postar os vídeos V1–V6 como Reels e montar os primeiros posts fixados.

## Ideias e próximos passos
- Postar um vídeo por dia nos grupos/Status e ver qual gancho traz mais visitas.
- Gravar o pai usando o app na boleia; colocar o link do YouTube na página.
- Mais depoimentos: pedir no app/WhatsApp (sempre reais e com autorização).
- WhatsApp com IA para tirar dúvidas e mandar o link de pagamento.
- Retenção: lembrete de vencimento já existe por notificação; falta por e-mail; resumo mensal "quanto sobrou".

## Série do Zé (animada) — Parte 1 (11/11/2026)
- Fontes em `marketing/videos/v10-ze-parte1/` (build.py → index.html, audio.py, render.py, ze_svg.py). Vídeo final `ze-parte1.mp4` (6 MB).
- Premissa: Zé, autônomo, 2 propostas de frete (A R$ 8.000 volta vazia; B R$ 6.000+3.000, espera de 2 dias). Fim: "Comenta A ou B". Números são EXEMPLO (só o diesel ≈ R$ 7 é real, ANP).
- Parte 2 (conta): diesel R$ 7/L, 2,2 km/l cheio, 3 km/l vazio, pedágio R$ 1.200, diária R$ 300 → A sobra ~R$ 1.280; B ~R$ 840. Pedir ao pai para conferir consumo e diária antes de postar.
- Voz: transferir áudio com captureStream+MediaRecorder, colar em branch nova no GitHub, buscar com `git fetch origin refs/heads/<branch>:refs/remotes/origin/x`, apagar a branch pela tela do GitHub.
- Armadilha: id "cap" do SVG do Zé conflita; legenda usa `#subs`.

## Série do Zé — Parte 2 (13/11/2026)
- Fontes em `marketing/videos/v11-ze-parte2/` (build.py → index.html, audio.py, render.py). Vídeo `ze-parte2.mp4` (10,5 MB, 59,6 s) fica fora do repo.
- Estilo novo inspirado na @redcardi.app (Argentina): uma cena a cada 2–3 s, legenda pequena no alto com palavra-chave em caixa amarela, câmera que mexe, fim com o app.
- Votos da Parte 1 (23 h): A 11, B 1. Rafael pediu para NÃO falar o número no vídeo ("a maioria votou A").
- Conta (exemplo): A 8.000 − diesel 5.520 − pedágio 1.200 = 1.280; B 9.000 − 6.360 − 1.200 − 600 (2 dias) = 840. Consumo carreta 1,8–2,5 km/l (tabela cidesp); vazio 3 km/l e R$ 300/dia parado são exemplo.
- Alinhamento das palavras: words.py com programação dinâmica (frases → trechos de fala), sem modelo de voz.

## Vídeo 3D "O caderninho" (13/11/2026)
- v1 (blocos, "lego") reprovada pelo Rafael; v2 em `marketing/videos/v13-3d-caderno-v2/` (scene.js: Zé arredondado, caminhão detalhado, cenário com cercas/postes/nuvens, luz ACES, ~1 quadro/s). Fontes v1 em `marketing/videos/v12-3d-caderno/` (build.py → index.html com Three.js, render.py com WebGL swiftshader, ~3 quadros/s). Vídeo `caderno-3d.mp4` (14,8 MB, 47,6 s) fora do repo.
- Estilo maquete 3D inspirado no @madrazzo3d: Zé de blocos, posto, pedágio, borracharia, oficina; pilha de dinheiro diminui em cada parada. Caderno e celular em HTML por cima.
- Números de exemplo: frete 8.000, diesel 5.520, pedágio 1.200, manutenção 700 (pneu 300, óleo/filtro 200, freio/revisão 200) → sobra 580.
- Áudio grande (>1 MB em base64) travou o editor do GitHub: mandar em 4 pedaços na mesma branch temporária e juntar com `git show`.

## Série do Zé — Parte 3 (13/11/2026)
- Tema "Fixo ou comissão?" (motorista empregado: A salário fixo R$ 4.500 x B R$ 2.700 + 6% de cada frete). Texto, pesquisa e conta da Parte 4 em `marketing/ideias/ze-parte3-fixo-ou-comissao.md`.
- Fontes em `marketing/videos/v14-ze-parte3/` (words.py → words.json, build.py → index.html, audio.py, render.py). Vídeo `ze-parte3.mp4` (3,5 MB, 20,6 s).
- Cartões A e B com os valores na tela desde o 1º segundo, destaque no cartão que a voz cita, "no mês: R$ ?" piscando na pergunta.
- Rafael vetou terra x asfalto; temas devem ser reais e de interesse atual (pesquisar no Instagram, vagas, fóruns, notícias).
- Transferir voz: o `<audio>` do ElevenLabs já tem o MP3 em `data:` (currentSrc). Copiar com textarea + ctrl+c e colar no editor do GitHub (nova branch). Não precisa MediaRecorder. `window.name` não passa entre sites.

- Chamada final nos vídeos novos: **Comenta APP** (link em legenda de Reel não abre). Automação testada em 17/11.

## O que funcionou até 23/11/2026 (análise)
- Instagram (views): Zé Parte 3 "Fixo ou comissão?" 2.093 (13 coment.); Zé Parte 4 "A conta, A ou B" 1.694 (11 coment.); caderninho 3D (manutenção) 1.278; Zé Parte 5 (descarga x aniversário) 344. Vídeos de propaganda/demonstração do app (V1, V2, V3, V7, V9, V10, V11, V12) e Zé 6/7 ficaram entre 74 e 188.
- Conclusão: o que mais puxa alcance é o Zé com dilema de DINHEIRO e "Comenta A ou B". Dilema emocional (filha, ajudar colega) não gerou votos.
- Anúncios (21–23/11, R$ 104): imagens venderam mais que vídeos (5 x 1 inícios de compra). Nos vídeos, o Meta gastou quase tudo no vid4 com voz ("quanto sobrou"); os sem voz quase não rodaram. Nas imagens, a que mais rodou foi img2 (papel/caderninho), e a mais barata por resultado foi img6 (depoimento).
- Próximo formato sugerido: Zé com voz, dilema de dinheiro (A ou B), resposta mostrada no app. Versão orgânica termina em "Comenta A ou B"; versão anúncio termina em "Toque em Saiba mais".

| V15 Zé comissão (23/11, voz+legenda; pasta v24-ze-comissao) | "O Zé ganha 10% de comissão. Qual frete paga mais?" A R$ 7 mil/600 km/2 dias x B R$ 10 mil/1.600 km/5 dias | Instagram: Comenta A ou B (resposta amanhã) · Anúncio: A dá R$ 350/dia x B R$ 200/dia, Toque em Saiba mais |
| V16 Rodando de graça (24/11, voz+legenda; pasta v25-desafio-quiz) | "Tem dono de caminhão rodando de graça e nem sabe." (polêmico) | Metade do que parecia · "Você faz essa conta toda viagem?" · Comenta APP |
| V17 Zé a resposta (24/11, voz+legenda; pasta v26-ze-resposta) | "Ontem o Zé perguntou: qual frete paga mais? Hora da conta." | A R$ 350/dia x B R$ 200/dia · B paga mais no total, A rende mais por dia · Comenta APP |

## Desmontar vídeo viral: ferramenta rea-video (26/11/2026)
- Ferramenta grátis e aberta (github.com/JuneYaooo/rea-video, Apache-2.0), vista no reel do @igao.ia. Aprovada pelo Rafael em 26/11.
- Desmonta um vídeo cena por cena: como cada cena foi feita (gravada, IA, 3D, código, tela gravada), legendas, voz, música, efeitos sonoros, cortes e o papel de cada parte na história. Gera report.html e VIDEO.md.
- Instalar no ambiente do Claude (não no PC): venv + `pip install ".[ocr]"` do repo clonado; na 1ª vez baixa ~200 MB de modelos de áudio. Sem chave: o Claude faz a revisão olhando os quadros (`review` → preencher `review_answers.json` → `apply-review`). Sem revisão ela erra (no teste chamou nosso V17 de "3D"; depois da revisão: 100% código, 10 cenas, 23 efeitos sonoros).
- Português não existe no `--lang`/`--ocr-lang`: usar `--lang en --ocr-lang en` e responder ao Rafael em português.
- Uso no Diário de Bordo: Rafael manda um Reels de caminhoneiro que viralizou → desmontar → refazer a mesma estrutura e ritmo com o Zé e o app em código (HTML + render.py), sem custo. Não usar ChatCut nem gerador de vídeo pago sem perguntar.
- Para baixar o vídeo do Instagram, só pelo Chrome do Rafael (o arquivo é blob); pedir o arquivo ou baixar pelo celular se não der.
- Jeito que funcionou (26/11): no Chrome, `performance.getEntriesByType('resource')` dá as URLs .mp4 (vídeo m367, áudio m78); `fetch` sem bytestart/byteend baixa o arquivo inteiro. Para LER o vídeo não precisa transferir: montar folhas de quadros (1 por segundo) num canvas na própria página e tirar print. O áudio (~400 KB) vai pela branch temporária do GitHub. A transcrição automática (rea-video/whisper) não funciona aqui: os modelos são bloqueados; ler as legendas queimadas nos quadros.
- 26/11: desmontado o reel do @ofelipemart (MiroFish, "Comenta SIMULA", 957 comentários em 5 h). Estrutura "existe um X que… / só tem 3 passos / aviso honesto / manda pro amigo / comenta PALAVRA". Rafael (27/11): NÃO quer vídeo igual; queria saber se o MiroFish serve para nós. Avaliação: não instalar agora (precisa de chave de IA paga + Zep, consome muito, sem prova de acerto; nosso público real já responde barato no Instagram e nos anúncios). Se quiser, o Claude faz uma mini-simulação de caminhoneiros aqui mesmo, sem custo, só para achar objeções e ângulos. Notas em `marketing/ideias/2026-11-26-reel-simula-mirofish.md`.

## Novidades para anunciar (26/11/2026)
- IA no app e lançamento por voz **no ar para todos**. Tudo o que pode e não pode dizer, respostas reais e ideias de peças: `marketing/briefings/2026-11-25-novidades-ia.md`.
| Pack 26/11 (voz+legenda; pasta v29-pack-27-11, gerador único base.html + gerar.py + mix.py) | V19 "3 jeitos de sobrar mais no frete" (anúncio, 42 s) · R1 "o que o dono esquece" (32 s) · Zé "qual posto?" (30 s, A ou B) · Zé "mão suja" (IA, 19 s) · Zé "frete compensa?" parte 1 (A ou B) e resposta com o chat real (IA) | Toque em Saiba mais (V19) · Comenta APP · Comenta A ou B |
| V30 IA anúncio (26/11, voz+legenda; pasta v30-ia-anuncio) | "Perguntei pro app: esse frete compensa?" R$ 6 mil/1.000 km/volta vazia → perderia R$ 1.060; depois "Lançar falando" | A IA que só entende de caminhão · Toque em Saiba mais |
| V31 ganchos fortes (26/11, voz+legenda; pasta v31-ganchos) | "Pagou pra trabalhar" (−R$ 400 no mês) · "Para! Não aceita esse frete" (IA: −R$ 1.060) · "Frete bonito é armadilha" (R$ 10 mil sobra menos que R$ 7 mil) | Toque em Saiba mais |
| V30 UGC Grok (26/11; pasta v30-ugc-grok) | Apresentador de IA: "esse app faz a conta do frete pra você" | Toque em Saiba mais |
| V32 UGC 3 ângulos (28/11; pasta v32-ugc-angulos; Grok + edit.py) | A depoimento real (lê print real) · B "pagou pra trabalhar" · C demonstração (abastecer falando) | 7 dias de garantia · Toque em Saiba mais |
| V33 UGC 30 s (28/11; pasta v33-ugc-30s; 3 clipes do Grok juntos) | "Rodou o mês inteiro e não sabe quanto sobrou?" · diesel, pedágio, diária, comida | "É menos de um real por dia, 7 dias de garantia. Toca em saiba mais" · ator não fala o nome do app |
| V34 Jornalista (02/12; pasta v34-jornalista; 3 clipes do Grok + faixa vermelha, selo "Plantão da Boleia" inventado) | "Plantão! Rodou 30 dias, faturou 32 mil... e saiu devendo 400 reais" · "frete bonito, bolso vazio" | "7 dias de garantia. Toca em saiba mais" · jornalista não fala o nome do app; "números de exemplo" na tela |
- Versões de anúncio (26/11): r1ad, r2ad, r3bad em v29-pack-27-11/out (gerar.py cria a partir de r1/r2/r3b; final "Toque em Saiba mais").
- Telas da IA (26/11): prints reais do app no Playwright com Supabase/IA falsos e dados inventados, em `marketing/videos/v29-pack-27-11/telas/` (shots.py refaz). Respostas batem com os dados (custo R$ 3,53/km).
- Gancho "o único app com IA pro caminhoneiro": NÃO usar "único" (não dá para provar; há apps com IA no exterior e o Meta pode reprovar). Usar "o app do caminhoneiro que tem IA" / "IA que só entende de caminhão".

## Página de vendas: seção da IA (27/11/2026)
- Seção "Novidade · Agora o app escuta e responde" (`#ia`), logo depois de "É só tocar no botão": cartão "Lançar falando" (fala → formulário preenchido) e cartão "Pergunte ao Diário" (conversa com a resposta real do teste de frete). Nota: pode errar, confira; já vem na assinatura.
- Item "Fala e o app anota." em "Fácil de verdade" e pergunta "Como funciona a IA?" nas Dúvidas (precisa de internet).
- Para anúncio, dá para mandar direto para a seção: link da página com `#ia` no fim.

- UGC no Grok (28/11): fluxo = imagem 9:16 (prompt com cabine/caminhão real, sem texto) → vídeo 10 s com a fala exata no prompt → baixar pelo Chrome → `edit.py` (legenda, telas, música, efeitos, cartão final). Rafael aprovou: sem aviso de IA; pode juntar clipes de 10 s para vídeo maior. Ator nunca finge ser cliente. Rotação de ângulos em `marketing/videos/v32-ugc-angulos/roteiro.md`.
- Vídeo longo no Grok (28/11): o Grok só faz 10 s, então fazer 3 clipes (mesma imagem do ator, fala dividida em problema / solução / oferta) e juntar com cortes secos. `edit.py` aceita `dur=`. Nunca pôr "Diário de Bordo" na fala do ator (voz de IA erra "Bordo"); usar "esse app" e mostrar o nome na tela. Detalhes em `v33-ugc-30s/roteiro.md`.
- Anúncio estilo notícia (02/12): imagem da âncora 9:16 no Grok → 3 vídeos de 10 s (mesma imagem, fala exata no prompt) → `v34-jornalista/run34.py` (junta, faixa vermelha por clipe, selo do canal inventado, legendas, tela do app, cartão final). Faixa e selo são feitos no editor, não no Grok. Regras Meta: canal inventado (não imita emissora real), sem promessa de lucro, sem falar da situação pessoal de quem vê, "números de exemplo" visível. Fala termina em ~9,3 s de cada clipe. Versão orgânica: trocar o final por "Comenta APP".
| V35 teste grátis (03/12; voz Arnold-Br + legenda palavra por palavra, 32 s; pasta v35-teste-gratis) | "Caminhoneiro, para um minuto! Você sabe quanto sobrou da sua última viagem?" · fundo troca de cor, carimbos SEM CARTÃO/SEM PIX/SÓ O E-MAIL, calendário de 7 dias, chips de frete/diesel/pedágio/diária, SOBROU/FALTOU | "Gostou? R$ 19,90. Não gostou? Não paga nada. O app não cobra sozinho." · Toque no link. NÃO fala da IA (pedido do Rafael). Voz: 409 caracteres. |
| V36 cronômetro (03/12; voz Arnold-Br + legenda, 24 s; pasta v36-cronometro) | "Eu te desafio! Em 1 minuto você descobre quanto sobrou da última viagem" · cronômetro + 4 passos | Teste 7 dias grátis, sem cartão · R$ 19,90 · Toque no link |
| V37 caderninho x celular (03/12; voz Arnold-Br + legenda, 23 s; pasta v37-caderno) | "Caderninho ou celular? Vamos fazer o teste de sete dias" · caderno molha/rasga/some x app | Gostou? R$ 19,90 · Não gostou? Não paga nada · Toque no link |
| V38 Zé pneu (05/12; voz Arnold-Br, só cards, 28 s; pasta v38-ze-dilemas) | "O Zé precisa trocar o pneu. Novo ou recapado? Faz a conta antes de votar." A novo R$ 3.200/80 mil km x B recapado R$ 1.400/45 mil km, Zé roda 12 mil km/mês | "Comenta A ou B. Amanhã eu mostro a conta." (números de exemplo) |
| V39 Zé prazo (05/12; voz Arnold-Br, só cards, 23 s; pasta v38-ze-dilemas) | "Dois fretes pro Zé." A R$ 6.000 na hora x B R$ 6.600 em 30 dias; parcela e diesel esta semana | "Comenta A ou B. Amanhã eu mostro a conta." (números de exemplo) |

- 05/12/2026: Rafael pediu 2 vídeos novos com voz. Olhei os números no Business Suite: vídeos de propaganda do teste grátis ficaram entre 13 e 139 views; Zé com dilema de dinheiro e A ou B já fez 1.700 a 2.100. Por isso V38 e V39 são dilemas do Zé (sem legenda palavra a palavra, só cards); o teste grátis vai na legenda. Respostas (a conta no app, com "Comenta APP") ficam para 06/12. Gerador em `marketing/videos/v38-ze-dilemas/` (gerar.py, mix.py, render.py; `python3 gerar.py && python3 render.py pneu && python3 mix.py pneu`).
- Voz pela ElevenLabs: o `<audio>` é blob e o fetch/XHR é bloqueado; gravar com `captureStream` + `MediaRecorder` (toca em tempo real) e passar pelo GitHub em 2 branches temporárias (uma por arquivo, ~600 KB de base64 cada, colou bem).

## Ferramenta: bressan-modelar (06/12/2026)
Pacote que o Rafael mandou. Fica em `marketing/ferramentas/bressan-modelar/` (SKILL.md + scripts). Recria um anúncio que já funciona com uma pessoa nova de IA falando o mesmo roteiro, com a mesma edição.
- **Não está ativa.** Gasta crédito da KIE (~US$ 4–5 por 90 s; Grok ~US$ 2,30; Seedance ~US$ 20) e precisa da chave da KIE (só o Rafael cola, no arquivo `config/config.env`, nunca no chat). Nada roda sem o ok dele.
- O servidor do Claude **não alcança** `api.kie.ai` nem o Hugging Face (modelo de transcrição). Para rodar de verdade: no computador do Rafael (app do Claude, aba Code) ou liberando esses endereços.
- Revisão de segurança: scripts só falam com KIE e ElevenLabs; chave só local. Sem nada suspeito.
- O que aproveitar já (sem pagar): checar a fala contra o roteiro; cortar pausas pela onda do som; deixar folga de 0,08 s antes e 0,14 s depois da palavra; conferir mudança de fundo e de tom de voz entre cenas; foto a partir de quadro real; mandar o fundo/cenário travado no prompt; legenda por palavra.
- Regras deles que já são nossas: pessoa nova (nunca parecida com famoso), prova social só com prints reais, conferir antes de entregar.


## Anúncios V40–V43 (06/12/2026) — estudados e decididos com o Muse
Pasta `marketing/videos/v40-anuncios/` (roteiros, `gerar.py`, vozes, `out/*.mp4`, legendas). Voz Arnold-Br, só cards, "Números de exemplo".
| Vídeo | Gancho | Final |
|---|---|---|
| V40 | Antes de aceitar esse frete, vê se compensa (R$ 6.000, 1.000 km, diesel R$ 2.480, sobra R$ 3.520) | Teste 7 dias grátis · Comenta APP |
| V41 | Ficou parado? Isso é dinheiro (diária de 2 dias) | idem |
| V42 | Qual posto sai mais barato? (R$ 300 em 1.000 litros) | idem |
| V43 | Caderninho ou celular? | idem |
| V44 UGC cozinha (06/12; pasta v44-ugc-cozinha; 26,8 s) | Pessoa do Grok na cozinha, voz do ElevenLabs: "Antes de aceitar esse frete, vê se compensa" (1.000 km, diesel R$ 2.480, sobra R$ 3.520) | Teste 7 dias grátis · Comenta APP · Sem cartão · R$ 19,90 por mês |
| V45 cards (06/12; pasta v45-lote; só cards + música, sem voz, 22,6 s) | Frete de R$ 5.000: quanto sobra? (800 km, diesel R$ 1.984, pedágio R$ 220, comida R$ 150 → sobra R$ 2.646) | Teste 7 dias grátis · Comenta APP |
| V46 Zé faturou x sobrou (06/12; voz Arnold-Br, 23,8 s) | Faturou mais, sobrou menos? Outubro R$ 42.000/sobrou R$ 4.800 x novembro R$ 36.000/sobrou R$ 7.600 | idem |
| V47 Zé diesel +20 centavos (06/12; voz Arnold-Br, 24,7 s) | Diesel subiu 20 centavos: 400 L x 0,20 = R$ 80 por viagem; 5 viagens = R$ 400 | idem |
| V48 UGC caderninho — REPROVADO pelo Rafael, não postar (06/12; mesmo homem da cozinha, Voice Changer, 17,4 s) | "O caderninho molha, rasga e some. No fim do mês, você não sabe quanto sobrou" | Testa 7 dias grátis · Comenta APP |
| V49 UGC diária — REPROVADO pelo Rafael, não postar (06/12; mesmo homem da cozinha, Voice Changer, 17,4 s) | "Ficou dois dias parado esperando descarga? Isso é dinheiro pra receber" (diária + R$ 600 → sobrou R$ 4.120) | Testa 7 dias grátis, sem cartão · Comenta APP |
| V50 caminhão parado (10/12; só cards + música, sem voz, 22,6 s; pasta v50-lote) | Caminhão parado custa quanto? Parcela 8.400 + seguro 1.350 + IPVA 300 + rastreador 150 = R$ 10.200 ÷ 30 = R$ 340/dia; 3 dias = R$ 1.020 · "Parou? Lança a diária" | idem |
| V51 Zé correr a 90 (10/12; voz Arnold-Br, 29,3 s; para postar 11/12) | 1.000 km: 90 km/h a 2,3 km/l = 435 L x 80 km/h a 2,6 km/l = 385 L; 50 L x R$ 6,20 = R$ 310 para ganhar 1 h 20 · "Vale a pena?" | idem |
| V52 gastos pequenos (10/12; só cards + música, sem voz, 22,6 s; para postar 12/12) | O que não entra no caderninho: chapa R$ 80 + borracharia R$ 60 + estacionamento R$ 40 = R$ 180/viagem x 8 = R$ 1.440/mês · "Lançou na hora? Nada some" | idem |
| V53 pneu parcelado (23/12; só cards + música, 22,6 s; pasta v53-lote; postado 23/12) | Pneu de R$ 12.000 em 10x: lançar tudo de uma vez faz a conta mentir; parcelado vira R$ 1.200 por mês (recurso novo "gasto parcelado") · "Teste 7 dias grátis" | idem |
| V54 consumo caiu (23/12; voz Arnold-Br, 25 s; para postar 24/12) | Consumo do Zé caiu de 2,5 para 2,3 km/l: 35 L a mais em 1.000 km x R$ 6,20 = R$ 217/viagem x 5 = R$ 1.085/mês · "Nem percebeu" | idem |
| V55 Natal (23/12; só cards + música, 15,4 s; para postar 25/12) | Feliz Natal: quem roda hoje merece voltar com a conta feita | idem |
| V56 meta 2027 (23/12; só cards + música, 22,6 s; para postar 26/12) | Sobrar R$ 6.000/mês = 4 viagens de R$ 1.500; com 3 viagens faltam R$ 1.500 · "Veja isso antes do fim do mês" | idem |
| V57 fechou 2026 (23/12; voz Arnold-Br, 21,3 s; para postar 27/12) | Fechou 2026 sabendo quanto sobrou? Diesel, diária, frete que valeu mais · "Em 2027: cada viagem lançada" | idem |
- Muse pesquisou 15 anúncios do nicho; a Biblioteca de Anúncios da Meta deu 403, então tempo rodando NÃO foi verificado. Padrão que se repete: pergunta com número nos 3 primeiros segundos, veredito antes de aceitar, conta fechando na tela, teste e preço só no fim.
- Ficaram guardados: "Mão suja de graxa" (voz só na assinatura) e "Dois fretes" (já postado).
- Skill `bressan-modelar` segue desligada (gasta crédito da KIE). Muse não manda DM para quem nunca escreveu (regra da Meta); só responde quem fala com a gente, com texto aprovado.

- UGC com voz do ElevenLabs (06/12): cabine de caminhão no Grok saiu errada (vidro traseiro, cara de carro) e o Rafael reprovou; usar cenário simples (cadeira, cozinha). Voz: áudio do clipe → ElevenLabs Voice Changer (Arnold - Br, Multilingual v2) → "Download with original name" → Downloads (pasta liberada pelo Rafael). Detalhes e `montar.py` em `marketing/videos/v44-ugc-cozinha/`.
- Lote de 06/12 (V45–V49, pasta `marketing/videos/v45-lote/`): `gerar.py` + `render.py` + `mix.py <chave> [voz.mp3]` fazem cards e Zé (com ou sem voz); `ugc_montar.py cad|dia` faz o UGC de 2 clipes. Voz do Zé: ElevenLabs Texto→Fala (Arnold - Br) baixada como .tmp em Downloads (o .tmp já é o mp3 completo). Legenda do UGC usa pausas do áudio, sem transcrição: o Rafael precisa ouvir V44/V48/V49 para conferir as palavras. Grok gera 8 s por clipe, 4 clipes em cerca de 3 min no mesmo chat da cozinha.
- Lição do UGC (06/12): o Grok erra a fala em português (V48: "fim da mês", "a caderninha"; V49 também com vários erros). O Voice Changer do ElevenLabs só troca o timbre e mantém as palavras e a boca do ator, então não corrige nada. Não refazer V48/V49 (pedido do Rafael). Antes de novo UGC falado, trocar a abordagem (ex.: frases curtíssimas, ou sem pessoa falando) e só mostrar ao Rafael depois de ele aprovar o áudio. V44 também precisa ser ouvido.

## Análise da página de vendas (07/12/2026)
- Documento: https://claude.ai/artifact/8utC45mU11trxSDJNTwfkQ · prompt para repetir: `marketing/prompts/analise-pagina-vendas.md`.
- Notas: página 7,3 · estrutura 7,1 · oferta 7,0 · Meta Ads 7,0 · geral 7,1. Sem vídeo de vendas.
- Funil 10/11–07/12: 636 visitas (583 de anúncio) → 60 viram o preço (9%) → 41 tocaram em Assinar → 11 tentaram pagar → 3 pagaram. Teste grátis ainda sem tráfego (3 visitas desde 03/12).
- 3 mudanças FEITAS em 07/12 (ok do Rafael): tela "Comece seu teste grátis" no lugar de "Entrar" (`/nuvem/?novo=1`); topo sem prometer a IA no teste; bloco com a conta do frete ruim (−R$ 1.060) contra R$ 19,90.
- Feito em 07/12: botões "Testar" levam a `/nuvem/?novo=1` (tela "Comece seu teste grátis" / "Começar meu teste"); selos do topo agora "Botões grandes", "Funciona sem internet", "Fala e IA na assinatura"; etiqueta da seção da IA "Vem na assinatura"; bloco novo "Frete bonito pode dar prejuízo" (R$ 6.000 / 1.000 km, volta vazia, R$ 3,53/km → −R$ 1.060, "Números de exemplo") logo depois do topo; barra de baixo sem transparência.
- Medir: tocaram em Testar (painel) x contas novas. O painel ainda não mostra "Testar" separado; ver `eventos` tipo `teste`.
