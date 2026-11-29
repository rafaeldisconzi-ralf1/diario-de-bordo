# V33 — UGC 30 s (3 clipes do Grok juntos) e B refeito (28–29/11/2026)

## Vídeo de 30 s (`ugc-30s-720p.mp4`, versão 720p de 3,4 MB; o original 1080p tem 16 MB e fica fora do repositório)
Mesmo ator nos 3 clipes (~45 anos, careca, barba grisalha, camiseta verde-escura, mochila, Volvo FH azul-escura num posto). Cada clipe = 10 s no Grok a partir da mesma imagem; cortes secos com `ffmpeg` (9,3 s + 9,5 s + 10 s + 1,2 s de quadro parado para o cartão final). `runM30.py` monta legenda, telas, efeitos, música (`music30.wav` = música própria emendada 3x com crossfade) e cartão. `edit.py` agora aceita `dur=` (duração) no `build`.
| Parte | Fala exata |
|---|---|
| 1 problema | "Rodou o mês inteiro e não sabe quanto sobrou? Diesel, pedágio, diária, comida... quando vê, o dinheiro do frete já foi." |
| 2 solução | "Esse app resolve. Abasteceu, aperta o microfone e fala o valor. Ele anota sozinho e já mostra quanto sobrou da viagem." |
| 3 oferta | "É menos de um real por dia, e tem sete dias de garantia. Toca em saiba mais e comece hoje." |
Regra nova (28/11): **o ator não fala "Diário de Bordo"** (a voz de IA pronunciou "bOrdo" errado e o Rafael reprovou). Fala "esse app"; o nome aparece só na legenda e no cartão final.

## B refeito (`ugc-b3-pagou-pra-trabalhar.mp4`, 10 s)
O B antigo (ator idoso) foi reprovado: "a fala ficou ruim, a voz é muito usada pelos vídeos de IA". Dois ajustes: ator novo e voz descrita no prompt (barítono rouco e relaxado, "não locutor"); e depois o gancho/final trocados ("Rodou o mês inteiro e não sabe quanto sobrou?" … "São 7 dias de garantia. Toca em saiba mais."), sem o ator dizer o nome do app. Ainda sem aprovação do Rafael sobre a voz.

## Dicas do Grok (aprendidas)
- Prompt de vídeo: "EXACTLY these words and nothing else" + "Do not say any app name" + parágrafo VOICE (natural, rouco, "not an announcer, not theatrical, no radio voice").
- Dizer "finishing the last word at about X seconds" evita a fala estourar os 10 s.
- Baixar: abrir o vídeo no chat do Grok e clicar na seta de download (canto superior direito). Pegar o `.mp4` novo em Downloads (às vezes aparece como `.tmp`).
