---
name: bressan-modelar
description: Modela um anúncio em vídeo que já funciona (criativo de referência) recriando-o com uma pessoa nova gerada por IA, falando o mesmo roteiro (ou traduzido) num cenário parecido, com a mesma edição (cortes, legenda, b-rolls, gancho, preço, chamada final). Usa créditos da KIE (foto no GPT Image 2.6, vídeo no MiniMax H3, ~US$ 4-5 por criativo de 90 s; Grok mais barato, Seedance mais caro), transcrição grátis no computador e, se quiser, o ElevenLabs no fim pra trocar a voz por uma clonada. Funciona no Mac e no Windows. Use sempre que a pessoa mandar um anúncio/criativo/vídeo de referência e pedir pra "modelar", "copiar o estilo", "recriar com outra pessoa", "fazer um igual", "traduzir esse criativo com outro ator", "criar avatar falando esse roteiro", ou falar em modelagem de criativos, mesmo sem dizer "skill".
---

# Modelar criativo

Você recria um anúncio de referência com uma pessoa nova (gerada por IA) dizendo o mesmo roteiro, no mesmo
estilo de edição. Quem usa costuma não ser técnico: fale português simples, frases curtas, sem colar código, JSON
ou caminhos longos na conversa. Diga o que está fazendo em palavras do dia a dia.

`<SKILL>` é a pasta deste arquivo. Todo script roda com o `uv`, que instala sozinho o que cada um precisa:

    uv run "<SKILL>/scripts/<script>.py" <argumentos>

`<PASTA>` é a pasta do projeto (uma por criativo), ex.: `~/Criativos/meu-anuncio`. Use caminhos absolutos e
sempre entre aspas (no Windows também).

## Regras que não mudam

1. **Dinheiro só com ok.** Todo script que gera algo na KIE (ou gasta o plano do ElevenLabs) mostra o custo e não gasta nada sem `--sim`. Mostre o
   custo pra pessoa e espere o "pode" antes de rodar com `--sim`. Nunca peça de novo o que ela já autorizou.
2. **Chaves nunca aparecem na conversa.** Pra colar ou trocar chave, rode `uv run "<SKILL>/scripts/chaves.py"`: ele
   abre o arquivo das chaves no editor de texto, a pessoa cola, salva e avisa. Se ela colar a chave no chat, não
   repita e sugira trocar a chave depois.
3. **Pessoa nova de verdade.** O rosto gerado não pode ser cópia do apresentador original nem de alguém famoso
   ou conhecido. O roteiro pode ser o mesmo; a pessoa, não.
4. **Prova social é da pessoa.** Prints, depoimentos e resultados do anúncio original não são dela. Pra estudo ou
   teste dá pra adaptar os do original (marque como exemplo); pra rodar anúncio de verdade, use prints reais dela.
   Avise isso uma vez.
5. **Confira antes de entregar.** Só entregue depois do `conferir.py` dizer PASSOU e de você olhar a folha de
   quadros. Diga o que conferiu e o que não conferiu (você não ouve o áudio).

## Passo a passo

### 0. Preparar (uma vez, logo depois de instalar)
Se a pessoa mandou o `.zip` da skill pedindo pra instalar: descompacte em `~/.claude/skills/` (no Windows,
`%USERPROFILE%\.claude\skills\`), de forma que fique `.../skills/bressan-modelar/SKILL.md`. Depois, sem esperar
ela pedir:
1. Rode `uv run "<SKILL>/scripts/verificar.py"`. Se faltar o uv ou o ffmpeg, instale com o ok dela (comandos no
   `COMO-INSTALAR.md`: Mac com brew, Windows com winget, Linux com apt).
2. Peça as chaves já: rode `uv run "<SKILL>/scripts/chaves.py"` (abre o arquivo) e diga em 3 linhas: "cola a chave
   da KIE na primeira linha (obrigatória), a do ElevenLabs na segunda se tiver (opcional, só pra trocar a voz no
   fim), salva e me avisa".
3. Quando ela avisar, rode o `verificar.py` de novo e mostre o saldo.
4. Diga: "Pronto. Abra uma conversa nova, arraste o anúncio e escreva: /bressan-modelar modela esse anúncio."
Em qualquer uso, se faltar a chave da KIE, faça o passo 2 antes de tudo.

### 1. Estudar o anúncio (grátis)
Se a pessoa só disse "modela esse anúncio", pergunte numa mensagem só (com sugestão em cada uma): em que idioma,
duração (igual ao original ou versão curta), que pessoa (homem/mulher, idade, de onde) e se usa os b-rolls do original
(só pra teste) ou gerados por IA. "Decide você" = use o seu palpite e siga.
`uv run "<SKILL>/scripts/analisar.py" "<PASTA>" "<anuncio.mp4>"`
Leia `analise/transcricao.txt` e `analise/cortes.txt` e olhe `analise/grade.jpg` (1 quadro por segundo) e
`analise/cenas.jpg`. Anote: duração, gancho (o que aparece nos primeiros 3-6 s), cada troca de imagem e em que
fala ela acontece (b-roll, print, tela), legenda (cor, tamanho, posição, quantas palavras), elementos fixos
(cronômetro, selo), preço, chamada final, e os gestos marcantes da pessoa (dedo pra cima, aponta pra baixo, se senta, tira o fone) com o tempo de cada um: eles viram o `acao` das cenas. Mostre um resumo de 5 a 8 linhas pra pessoa.

### 2. Roteiro e projeto
Copie `<SKILL>/referencias/projeto_exemplo.json` pra `<PASTA>/projeto.json` e preencha (os campos com `_`
explicam o resto). O roteiro (`roteiro`) é a fala do original frase por frase, no idioma pedido:
- tradução com o mesmo sentido, natural pra quem fala aquela língua, sem gírias regionais se não pedirem;
- dinheiro na moeda do público (ex.: "47 dólares"), números como são falados;
- `idioma` (código: pt, es, en) e `idioma_fala` (ex.: "Brazilian Portuguese", "Latin American Spanish");
- `palavras_por_segundo`: português 2,9 (3,3 no MiniMax, que fala mais rápido) | espanhol 3,1 | inglês 2,7.
Mostre o roteiro pra pessoa antes de gerar se ela quiser revisar; se não, siga.

### 3. A pessoa nova (realismo é o mais importante)
A foto sai de um **quadro real do original** com troca de identidade (gerar do zero fica artificial). Escolha em
`analise/quadros/` (ou tire com `quadro.py`) um quadro da pessoa original falando, de frente, olhando pra câmera,
bem iluminado. Preencha no projeto:
- `pessoa.aparencia`: o que vale pras 3 opções, pensando no público do anúncio (ex.: `"clearly BRAZILIAN, like an
  ordinary woman from São Paulo or Rio, around 40, mixed Brazilian ancestry, warm tan skin"`). Sem isso a IA tende a
  fazer gente com cara de americana/europeia;
- `pessoa.opcoes`: 3 pessoas bem diferentes entre si (cabelo, tom de pele, traços), ex.: cacheada, morena de cabelo
  liso, com luzes;
- `pessoa.roupa` (opcional) e `cenario` (o cômodo novo, do mesmo tipo do original).
Rode `uv run "<SKILL>/scripts/pessoa.py" "<PASTA>" "<quadro>.png"` (mostra o custo, ~22 créditos) e, com ok, com `--sim`.
O padrão é o **GPT Image 2.6** (o mais real nos testes, olha pra câmera). Pra comparar, `--modelo seedream`
(Seedream 5.5, cores mais vivas, ~23 créditos). Mostre `pessoa/opcoes.jpg` e deixe a pessoa escolher.
O prompt (em `pessoa.py`) troca rosto, cabelo, roupa, acessórios e o cômodo, mantém pose e enquadramento e pede pele
real, luz imperfeita e olhar direto na lente. Por padrão o cômodo também muda (modelar sem copiar); `"manter_cenario":
true` mantém o do original.
Leia `referencias/realismo.md` antes de avaliar: recuse imagem com pele de plástico, olhos fora da câmera, dentes
perfeitos, luz de estúdio, dedos errados, texto, ou rosto parecido com o original. Se a escolhida ainda parecer IA:
`pessoa.py "<PASTA>" --refinar "<escolhida>.png" --sim`. Grave a escolhida em `foto` no projeto.
**Cena do original em outra pose** (ex.: ela começa deitada no sofá de fone, depois se senta): tire um quadro dessa
cena e rode `pessoa.py "<PASTA>" --outro-cenario "<escolhida>.png" "<quadro_da_cena>.png" --sim` com `pessoa.acao2`
descrevendo a pose. Sai a mesma pessoa, no cômodo dela, naquela pose. Use essa foto no marcador da cena (passo 4).

**Mais de uma pessoa ou outro cenário** (entrevista, programa de TV, podcast, troca de cenário na chamada final):
- descreva cada pessoa em `pessoas: {"convidado": {...}, "apresentadora": {...}}` (campos `opcoes`, `roupa`,
  `cenario`, `acao`) e rode `pessoa.py ... --quem <nome>` com um quadro de cada uma;
- se não for vídeo de celular, ponha `camera` no projeto (ex.: "a real TV talk show broadcast"): muda o realismo
  da foto e das cenas (câmera parada, luz do estúdio);
- a mesma pessoa em outro cenário do original: `pessoa.py "<PASTA>" --quem <nome> --outro-cenario <escolhida.png>
  <quadro_do_outro_cenario.png> --sim` (usa `cenario2`, `roupa2`, `acao2`);
- quem só aparece reagindo (sem falar) vira b-roll com `gerar.foto` = a foto dela e `resolucao` 720p;
- nunca deixe nenhuma das pessoas parecida com as do original (famosos aparecem muito nesses anúncios).

### 4. Cenas falando
`uv run "<SKILL>/scripts/cenas.py" "<PASTA>"` mostra as cenas, a duração e o custo. Com ok: `--sim`. Leva uns 5-10 min.
**Motor do vídeo** (`modelo_video` no projeto ou `--modelo`). Sempre mostre as 3 opções com o custo do anúncio dela:
- `minimax` (**padrão**, MiniMax H3): o mais natural nos testes (gestos, boca, pele). ~8 créditos/s: 90 s de anúncio ≈ 800 créditos (~US$ 4);
- `grok` (Grok Imagine 720p): pra gastar menos, ~4,5 créditos/s (~US$ 2,30), menos natural;
- `seedance` (Seedance 2.0): pra gastar mais, muito bom, ~41 créditos/s (90 s ≈ 4.000 créditos, ~US$ 20).
Todas as cenas saem da mesma foto, com o cenário travado no prompt (o fundo não muda entre cenas).
**Gestos iguais aos do original:** olhe a `grade.jpg` e, antes de cada trecho com gesto marcante, ponha no `roteiro`
um marcador `{"acao": "..."}` descrevendo o gesto na palavra certa (ex.: `"on the word 'repetir' she raises both index
fingers beside her face"`, `"when she says 'clicar no botão' she points down to the bottom of the screen"`). O marcador
também troca `foto`/`cenario`/`voz` (veja o topo do `cenas.py`). Cena com ação sem fala (ela se senta e tira o fone):
`"inteira": true` no marcador, senão o corte de pausas tira a ação. Às vezes a KIE devolve uma cena deitada (16:9):
o montar recorta o meio sozinho; se o rosto ficar pequeno, refaça a cena.
O tom da voz muda um pouco de uma cena pra outra (a voz nasce com cada vídeo). Se incomodar, o passo 10 resolve.

**Fala de outra pessoa fora da câmera** (ex.: o entrevistador pergunta no gancho): o vídeo da IA põe a fala na boca
de quem aparece. Depois de gerar as cenas, rode `voz_de_fora.py "<PASTA>" <número_da_cena> --voz Sarah --sim`
(~28 créditos): a pessoa aparece só ouvindo e a pergunta vem numa voz diferente.

### 5. Conferir as cenas (grátis)
`uv run "<SKILL>/scripts/checar.py" "<PASTA>"`: compara a fala com o roteiro, vê se a última palavra foi
cortada, se a voz mudou e se o fundo mudou. Olhe `cenas/conferencia.jpg`. Se alguma cena precisar ser refeita,
diga qual, por quê e o custo, e com ok rode `cenas.py "<PASTA>" --sim <números>`.

### 6. B-rolls
Duas formas (pode fazer as duas versões e comparar):
- **gerados por IA:** descreva em `brolls[].gerar` uma cena parecida com a do original (sem copiar pessoa real)
  e rode `brolls.py` (~21 créditos cada; imagem no Seedream 4.5). Confira se a imagem combina com a fala e se o rosto está centralizado.
- **do próprio original** (só pra estudo/teste): `brolls[].original.inicio` = segundo em que o b-roll começa no
  original (veja `cortes.txt`). O script nunca passa do corte de cena seguinte; se o trecho for mais longo que o
  b-roll, desacelera um pouco e segura o último quadro. Legenda/cronômetro gravados no original: `borrar_original`.
`de`/`ate` de cada b-roll são as palavras da fala nova em que ele entra e sai (as mesmas falas do original).
Cuidado com palavra que se repete na fala ("nos", "andar", "caminho"): use `ocorrencia` (a contagem do `ate` começa
depois do `de`). Depois de montar, confira na lista de janelas/folha se cada b-roll entrou na fala certa.

Campos úteis do b-roll: `arquivo` (reaproveita o vídeo de outro b-roll em outro momento), `a_partir` (começa
nesse segundo do vídeo), `gerar.referencias` (imagens do projeto que a imagem deve seguir, ex.: um quadro do plano
aberto do original + a pessoa escolhida; usa o Nano Banana Pro). Logo/nome de programa: sempre inventado.

**Plano em que quem fala aparece de outro jeito** (plano aberto do estúdio, outro ângulo): depois do 1º `montar.py`,
rode `lipsync.py "<PASTA>" gerado <nome_do_broll> --sim` (mostra o custo, ~10 créditos/s) e monte de novo. Sem
isso a boca mexe à toa nesse plano.

### 7. Prints / imagens (opcional)
Se o original mostra prints (conversas, depoimentos, resultados): use os prints reais da pessoa. Pra exemplo,
dá pra pegar os do original (`quadro.py "<PASTA>" <segundo> prints/q1.png`) e traduzir com `editar_print.py`
(apaga a legenda gravada por cima e reescreve os balões; formato no topo do script). Liste em `montagem.imagens`.
Conversa de celular (mensagens trocadas): `conversa.py "<PASTA>" conversa.json` desenha a tela, uma imagem por
mensagem nova (grátis). Cada entrada de `imagens` tem `de`/`ate` próprios, `largura` e `fundo` (cor atrás do celular).
Legenda estilo karaokê (palavra falada numa caixa colorida): `legenda.destaque` = cor, `linhas` 2, `palavras` 4.

### 7b. Música de fundo
Quase todo anúncio tem uma trilha baixinha. Gere uma instrumental com `musica.py "<PASTA>" "<estilo em inglês>"`
(~12 créditos, 2 versões, sem direito autoral de terceiros) ou use uma música da pessoa, e ponha em
`montagem.trilha` = `{"arquivo": "musica/trilha_1.mp3", "abaixo_da_voz": 22}` (22 dB abaixo da voz).
Peça pra pessoa ouvir as duas versões (você não ouve).

### 8. Montar e conferir (grátis)
`uv run "<SKILL>/scripts/montar.py" "<PASTA>" gerado` (ou `original`). Leva alguns minutos; rode em segundo plano.
Olhe `montagem_<modo>/previa_brolls.jpg` (4 quadros por segundo de cada b-roll): no modo original, se o apresentador
original aparecer em qualquer quadro (às vezes o "b-roll" é ele com uma figurinha por cima), tire o `original` desse
b-roll e monte de novo. Depois `uv run "<SKILL>/scripts/conferir.py" "<PASTA>" gerado`. Ele confere a boca quadro a quadro, as durações e
o volume, e gera `final/folha_<modo>.jpg`. Olhe a folha: b-roll enquadrado, nada do apresentador original
aparecendo, textos legíveis e dentro da tela, preço e chamada certos. Se reprovar, conserte e monte de novo.

### 9. Entregar
Arquivos em `<PASTA>/final/`: `final_<modo>.mp4` (pra subir no anúncio) e `leve_<modo>.mp4` (pra ver no
celular). Conte em poucas linhas: o que foi feito, o custo real, o que foi conferido e qualquer limite.
No fim, ofereça o passo 10 (trocar a voz por uma clonada no ElevenLabs).

### 10. Trocar a voz (opcional, ElevenLabs)
Deixa a voz igual do começo ao fim e com o jeito que a pessoa quer. Precisa de conta no ElevenLabs com clonagem de
voz e da chave na segunda linha do arquivo das chaves (se faltar, rode `chaves.py`). Peça um áudio de
30 s a 2 min de UMA pessoa falando (a música de fundo sai sozinha) e lembre: só clonar voz de quem autorizou.
`uv run "<SKILL>/scripts/trocar_voz.py" "<PASTA>" <modo> "<voz.mp3>"` mostra quanto do plano vai gastar (~1.000
caracteres por minuto; nada na KIE); com ok, `--sim`. Ele limpa e clona a voz, passa a voz do vídeo no Voice Changer
(a boca continua batendo), põe a trilha de volta e gera `final/final_<modo>_voz.mp4`. No fim transcreve e lista as
palavras que mudaram: peça pra pessoa ouvir esses pontos. Palavra embolada perto do fim:
`trocar_voz.py "<PASTA>" <modo> --refazer-de <segundo> --sim` (refaz dali até o fim, mais estável). Voz que ela não
gostou: rode de novo com outro áudio (clona uma voz nova; a antiga dá pra apagar no site do ElevenLabs).

## O que aprendemos testando (não repita esses erros)
- Duração pedida ("no máximo 1:30") é aproximada: mire nela no roteiro, mas ±10 s no final está ok. Não remonte nem
  acelere só pra ganhar 1-2 s; diga a duração final e siga.
- Fundo mudando entre cenas: o prompt das cenas trava o cenário; descreva bem o `cenario`.
- Boca fora de sincronia: nunca sobreponha listas de imagens direto no filtro final do ffmpeg, nem divida a base
  com `split` (o ffmpeg descarta quadros). O `montar.py` já resolve; o `conferir.py` pega se acontecer.
- Render travado com 0% de CPU: muitas entradas abertas no ffmpeg. O `montar.py` corta cada trecho num arquivo.
- B-roll do original mostrando o apresentador original no fim: o script respeita o corte de cena.
- KIE recusando com 429: são tarefas demais de uma vez; os scripts mandam 3 por vez e tentam de novo.
- Fala cortada no fim da cena: a duração já leva 1 s de folga; se acontecer, refaça a cena.
- Silêncio antes de cada fala / vídeo lento: o corte é feito pela onda do som (não pelos tempos da transcrição, que
  esticam a palavra por cima do silêncio). Pra deixar mais rápido: `montagem.velocidade` 1.1 (10% mais rápido, mesmo
  tom de voz). Depois de montar, transcreva o final e compare com o roteiro: nenhuma palavra pode sumir.
- Troca de cena estranha: cada b-roll/print entra no começo de uma palavra (`antes` 0.05) e a sequência tem que fazer
  sentido com a fala (ex.: o celular aparece quando ele diz a mensagem; a resposta aparece no "hola").
- Pessoa aparecendo um instante entre duas telas: o montar gruda telas com menos de 0,5 s entre elas
  (`montagem.colar_telas`). Confira a sequência a 10 quadros/s nos trechos com prints.
- Voz uma oitava mais grave e embolada no vídeo final: era emenda de áudio com formatos diferentes (uma cena mono,
  outra estéreo). O montar.py padroniza tudo e o conferir.py compara o tom das cenas com o do vídeo final. Antes de
  refazer cenas por causa da voz, confira se o tom das cenas (checar.py) bate com o do final (conferir.py).
- Voz ruim nas próprias cenas (rouca, robótica): a voz nasce junto com o vídeo; o único conserto é gerar a cena de novo. Descreva
  bem a `voz` (idade, tom médio, "clear, not raspy, crisp clean audio") antes de gerar.
- A IA às vezes continua falando depois do roteiro (repete pedaços ou inventa palavras): o montar.py corta tudo depois
  da última palavra do roteiro. Use `montagem.velocidade` "auto" (só acelera fala lenta).
- Conversa de celular: o padrão é WhatsApp (`conversa.py`, `"estilo": "whatsapp"`, `"contato"`, `"horas"`).
- Palavra com pedaço cortado: o corte de pausas deixa folga dos dois lados (`montagem.folga_corte`, padrão
  [0.08, 0.14] s) e nunca termina antes do fim da última palavra. Se ainda cortar, aumente a folga.
- B-roll do original com legenda em outra língua gravada: `borrar_original: [[x, y, largura, altura]]` borra a faixa
  e a legenda nova entra por cima (ponha `legenda.y` na mesma altura).
- B-roll entrando na cena errada: a palavra do `de` aparece antes na fala (ex.: "quando" 3 vezes). Use `ocorrencia`
  e confira a lista de janelas depois de montar.
- Imagem gerada do zero (texto pra imagem) ficou artificial em todos os modelos: sempre parta de um quadro real.
- Nano Banana deixou a pessoa com cara de "IA bonita"; Seedream 4.5/5.0 mantinham o rosto original. GPT 2.6 e
  Seedream 5.5 foram os únicos que trocaram a identidade de verdade.
- Vídeo: testamos 14 motores na mesma cena. MiniMax H3 e Seedance 2.0 foram os mais naturais; o Seedance custa 5x.
  Veo põe legenda dentro do vídeo; LTX muda o rosto.

## Referências
- `referencias/realismo.md`: como avaliar e melhorar a foto da pessoa.
- `referencias/projeto_exemplo.json`: projeto completo de um anúncio de 90 s (espanhol).
- `referencias/custos.md`: preços de referência da KIE e do ElevenLabs.
