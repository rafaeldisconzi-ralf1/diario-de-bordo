# /// script
# requires-python = ">=3.10,<3.13"
# ///
"""Passo 4: gera os vídeos da pessoa nova falando o roteiro (voz e boca juntos, na KIE).
"modelo_video" no projeto (ou --modelo):
  "minimax"  (padrão) MiniMax H3: o que ficou mais natural nos testes (gestos, boca, pele). ~8 créditos/s, cenas de até 15 s.
  "grok"     Grok Imagine 720p: o mais barato (~4,5 créditos/s), menos natural.
  "seedance" Seedance 2.0 720p: muito bom e bem mais caro (~41 créditos/s, cenas de até 15 s).
Os gestos vêm do "acao" de cada marcador do roteiro: descreva o gesto do original naquele trecho
(ex.: "on the word 'repetir' she raises both index fingers"), que a cena imita.
O roteiro é dividido em cenas de até ~40 palavras; todas saem da MESMA foto e com o cenário travado no prompt,
pra o fundo não mudar de uma cena pra outra.

Mais de uma pessoa ou cenário (entrevista, programa de TV, troca de cenário no fim): no meio do "roteiro" ponha um
marcador {"foto": "...", "cenario": "...", "acao": "...", "voz": "..."}; ele vale pras frases seguintes e nenhuma cena
junta frases de antes e depois dele. "inteira": true no marcador = a cena entra sem nenhum corte de pausa na montagem
(cena com ação sem fala, ex.: ela se senta e tira o fone); vale só pra primeira cena depois do marcador.

Uso: uv run cenas.py <pasta> [--sim] [n1 n2 ...]
  sem números = todas as cenas; com números = só essas (pra refazer uma que saiu errada).
Custo por segundo: MiniMax ~8 | Grok 720p ~4,5 | Seedance ~41."""
import concurrent.futures as cf, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

args = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith('--') and sys.argv[i] != '--modelo']
SIM = '--sim' in sys.argv
pasta = Path(args[0]); P = comum.projeto(pasta); so = [int(x) for x in args[1:]]
C = pasta / 'cenas'; C.mkdir(exist_ok=True)
PPS = P.get('palavras_por_segundo', 2.9)      # ritmo da fala: espanhol ~3,1 | português ~2,9 | inglês ~2,7
MAXW = P.get('max_palavras_cena', 40)
RES = P.get('resolucao', '720p')
MODELO = sys.argv[sys.argv.index('--modelo') + 1] if '--modelo' in sys.argv else P.get('modelo_video', 'minimax')
PRECO = {'minimax': 8.0, 'seedance': 41.0}.get(MODELO) or {'480p': 2.4, '720p': 4.5, '1080p': 8.0}[RES]

ctx = {'foto': P.get('foto'), 'cenario': P.get('cenario'), 'acao': None, 'voz': P.get('voz'), 'inteira': False}
cenas, cur, ctx_cenas = [], [], []
for f in P['roteiro']:
    if isinstance(f, dict):                    # marcador: troca pessoa/cenário a partir daqui
        if cur: cenas.append(cur); ctx_cenas.append(dict(ctx)); cur = []
        ctx['inteira'] = False; ctx.update({k: v for k, v in f.items() if not k.startswith('_')}); continue
    if cur and sum(len(x.split()) for x in cur) + len(f.split()) > MAXW: cenas.append(cur); ctx_cenas.append(dict(ctx)); cur = []; ctx['inteira'] = False
    cur.append(f)
if cur: cenas.append(cur); ctx_cenas.append(dict(ctx))
cenas = [' '.join(c) for c in cenas]
comum.salvar_json([{'fala': c, **x} for c, x in zip(cenas, ctx_cenas)], C / 'cenas.json')
CAMERA = P.get('camera')


def dur(c):     # folga pra não cortar a última palavra (cena longa: a IA fala mais devagar)
    n = len(c.split()); return min(30 if MODELO == 'grok' else 15, max(6, math.ceil(n / PPS) + (2 if n > 30 else 1)))


def prompt(c, x):
    if CAMERA:      # gravação "de verdade" que não é celular (programa de TV, podcast...): câmera parada no tripé
        filme = (f'Real footage from {CAMERA}, camera fixed on a tripod. This person {x.get("acao") or "talks to the camera"}, '
                 f'{P.get("estilo", "natural and confident")}, natural hand gestures, small natural head movements, real skin texture, no beauty filter. '
                 'Only this person speaks; nobody else talks. ')
    else:
        filme = (f'Real smartphone front-camera video of this person talking straight to the camera, {P.get("estilo", "casual, confident and friendly")}, '
                 f'{x.get("acao") or "natural expressive hand gestures in front of the chest"}, small natural head movements, '
                 'slight handheld camera shake, realistic skin, no beauty filter. Only this person speaks. ')
    return (f'Keep the exact same room and background as in the image: {x.get("cenario") or "the same background"}. '
            'Nothing else appears in the background, the background never changes, fixed camera position and framing, same lighting. '
            + filme +
            f'The person speaks in {P.get("idioma_fala", "Brazilian Portuguese")}, at a natural conversational pace, lips perfectly synced with every word, '
            f'saying exactly: "{c}" '
            f'Voice: {x.get("voz") or "warm and confident"}, the same voice throughout. No music, no subtitles, no text on screen.')


alvo = so or list(range(1, len(cenas) + 1))
tot = sum(dur(cenas[i - 1]) for i in alvo)
for i in alvo: print(f'cena {i:02d}: {dur(cenas[i - 1]):2d} s | {cenas[i - 1][:90]}')
print(f'{len(alvo)} cena(s), {tot} s de vídeo no {MODELO}.')
comum.confirmar_gasto(tot * PRECO, SIM)
urls = {}
def url_foto(f):
    if f not in urls: urls[f] = comum.subir(pasta / f)
    return urls[f]


def gera(i):
    c, x = cenas[i - 1], ctx_cenas[i - 1]
    try:
        if MODELO == 'minimax':
            u = comum.tarefa('minimax-h3/image-to-video', {'first_frame_url': url_foto(x['foto']), 'prompt': prompt(c, x),
                                                           'duration': dur(c), 'resolution': '768P'})[0]
        elif MODELO == 'seedance':
            u = comum.tarefa('bytedance/seedance-2', {'first_frame_url': url_foto(x['foto']), 'prompt': prompt(c, x), 'duration': dur(c),
                                                      'resolution': '720p', 'aspect_ratio': '9:16', 'generate_audio': True})[0]
        else:
            u = comum.tarefa('grok-imagine/image-to-video', {'image_urls': [url_foto(x['foto'])], 'prompt': prompt(c, x), 'mode': 'normal',
                                                             'duration': str(dur(c)), 'resolution': RES, 'aspect_ratio': '9:16'})[0]
        comum.baixar(u, C / f'c{i:02d}.mp4')
    except RuntimeError as e:
        print(f'cena {i} falhou: {e}. Rode de novo só ela: cenas.py {pasta} --sim {i}')


with cf.ThreadPoolExecutor(3) as ex: list(ex.map(gera, alvo))     # 3 por vez: mais que isso a KIE recusa
print('\nPronto. Agora confira com: checar.py', pasta)
