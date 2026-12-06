# Custos de referência

Preços de quando a skill foi feita; confira em kie.ai antes (podem mudar). 1 crédito da KIE ≈ US$ 0,005
(pacote de 1000 créditos ≈ US$ 5).

| O quê | Modelo na KIE | Custo |
|---|---|---|
| Foto da pessoa (por imagem) | gpt-image-2-6/flare-image-to-image (padrão) | ~7,5 créditos |
| Foto da pessoa, alternativa | seedream/5-5-image-to-image | ~7,7 créditos |
| Cenas falando (padrão) | minimax-h3/image-to-video, 768P | ~8 créditos por segundo |
| Cenas falando, mais barato | grok-imagine/image-to-video, 720p | ~4,5 créditos por segundo |
| Cenas falando, mais caro | bytedance/seedance-2, 720p | ~41 créditos por segundo |
| B-roll gerado (imagem + vídeo 6 s 480p) | text-to-image + image-to-video | ~18-21 créditos |
| Música de fundo (2 versões) | Suno | ~12 créditos |
| Transcrição | Whisper no seu computador | grátis |

Exemplo real (anúncio de 80 s em português, MiniMax): 3 opções de pessoa (~22) + foto da cena no sofá (~15)
+ 9 cenas, ~100 s de vídeo (~800) + música (~12) = ~850 créditos ≈ US$ 4,25. Com Grok sairia ~US$ 2,50;
com Seedance, ~US$ 20. Refazer cenas aumenta o custo; por isso o checar.py vem antes.

## ElevenLabs (opcional, passo 10)
Trocar a voz gasta caracteres do plano do ElevenLabs (~1.000 por minuto de áudio; ~1.300 num vídeo de 80 s),
mais a limpeza do áudio de referência. Clonar voz precisa de plano pago (Starter ou acima). Nada na KIE.
