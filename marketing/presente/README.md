# Canção Pra Quem Você Ama (/presente)
Criativos do produto geral (não só caminhoneiro). Link do anúncio: https://frete.trilhanova.shop/presente/ com UTMs (`utm_source=meta&utm_medium=pago&utm_campaign=presente_dez&utm_content=<id>`). O domínio nunca aparece na arte.
- `imagens-2026-12-12/`: 3 imagens (mãe, casal, pai) em feed 4:5 e story 9:16. Fotos geradas no Grok; texto feito em `img.py`.
- Pesquisa de concorrentes (Biblioteca de Anúncios, 12/12/2026): ver `docs/musica.md`.

## Vídeos UGC (12/12/2026)
Cenas geradas no Muse (sem legenda, sem fone, 10 s) + legenda e tela final feitas por mim. Pasta `videos-2026-12-12/`: Presente-UGC-mae, -casal, -pai (13 s, 9:16). Áudio original do Muse; sem domínio na arte.

## Anúncio completo AD-V1 (12/12/2026, 27 s, 9:16)
`Presente-AD-V1.mp4`: gancho (reação do pai), problema ("todo Natal é igual"), solução, demonstração da página (4 telas), prova (reações em cortes), preço, chamada "saiba mais". Cenas do Muse (sem legenda, sem fone), voz ElevenLabs Arnold-Br, música aprovada "O Caminho de Volta" por trás (ducking), whoosh nos cortes, legenda por grupo de palavras. Código: `fonte/ad.py`. Texto falado diz "só até 24 de dezembro": trocar na virada.

## Anúncios AD-A, AD-B, AD-C (13/12/2026)
Motor de edição novo (`fonte/engine.py`): legenda palavra por palavra, cortes whip/flash/glitch, grade de cor por anúncio, selos animados, efeitos sonoros e música baixa quando a voz fala.
- **A – Mãe** (17 s): "Mãe que diz que não precisa de nada?", voz Leonardo, música gospel. CTA: "Faça a música da sua mãe".
- **B – Flores** (20 s): "Flores duram alguns dias", voz Márcio, sertanejo, selo "só até 24/12 R$ 14,90". Narração cita 24/12: tirar do ar depois.
- **C – Pra quem seria?** (20 s): pergunta com MÃE / PAI / SEU AMOR, voz Aline, música romântica. CTA: "Escolha quem vai chorar de emoção".
Sem fone, sem domínio na arte, só afirmações verdadeiras.

## Mais 5 anúncios (13/12/2026)
- **D – Pai** (16 s): "Seu pai nunca pede nada". Voz Leonardo, sertanejo.
- **E – Casal** (13 s): "Cansou de dar presente igual?". Voz Aline, romântica.
- **F – Passo a passo** (53 s): 3 passos com telas da página, voz Márcio, gospel.
- **G – Casados, 50+** (23 s): letra grande serifada, cortes suaves, voz Thiago.
- **H – Vovó e vovô, 50+** (19 s): "uma lembrança que seu neto vai guardar", selo 24/12.
G e H usam cenas novas de gente de 50+ (Muse). Motor: `fonte/kit.py` + `fonte/engine.py`.
B, F e H citam 24/12 na narração: tirar do ar depois.

## Regra de qualidade (13/12)
Antes de usar qualquer cena gerada por IA, olhar quadro a quadro (mãos, braços a mais, texto, lado do volante, espelhamento). Nunca espelhar cena de carro. Clipe O1 (velhinhos abraçados): usar só os primeiros 2,4 s (depois tem braço a mais).

## Versões sem falar o preço (13/12/2026)
B, F, H e V1 tinham o preço na voz e na tela. Foram refeitos sem preço (voz nova, sem selo, sem "R$ 14,90 / 24/12" no cartão final):
`Presente-AD-B-flores-sem-preco`, `F-passos-sem-preco` (58 s), `H-neto-sem-preco`, `V1-sem-preco`.
A, C, D, E e G nunca falaram preço. Assim os vídeos não perdem validade em 24/12.

## Vídeos +50 (13/12/2026), sem preço
I-pais, J-gaveta, K-ceia, e as versões 2 (I2, J2, K2: outra tipografia, cores, música, ordem e cortes). Mesmas cenas e vozes; O1 não é usado (braço extra).

## Campanha publicada (13/12/2026)
12 anúncios (vídeos A–F, I, J, V1 + 3 imagens) em 1 campanha, R$ 30/dia, e 6 anúncios +50 (G, H, K, I2, J2, K2) em outra campanha, R$ 20/dia. Todos começam 14/12 09:00. Detalhes: `docs/presente.md`.
