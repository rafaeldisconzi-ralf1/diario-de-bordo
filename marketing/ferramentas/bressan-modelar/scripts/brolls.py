# /// script
# requires-python = ">=3.10,<3.13"
# ///
"""Passo 5 (opcional): gera os b-rolls por IA, imitando os do anúncio original (texto -> imagem -> vídeo de 6 s).
Lê a lista "brolls" do projeto.json (campo "gerar" de cada um).
Campos de "gerar": "imagem" (descrição) e "movimento"; opcionais:
  "foto": imagem já pronta do projeto (ex.: a outra pessoa do anúncio reagindo) - pula a geração da imagem;
  "referencias": imagens do projeto pra imagem seguir (ex.: um quadro do original + a pessoa escolhida) - usa o Nano Banana Pro;
  "segundos" (6) e "resolucao" ("480p"; use "720p" quando o b-roll aparece junto das cenas da pessoa).
Uso: uv run brolls.py <pasta> [--sim] [nome ...]
Custo: ~21 créditos por b-roll simples (imagem Seedream ~6,5 + vídeo 480p 6 s ~14)."""
import concurrent.futures as cf, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

args = [a for a in sys.argv[1:] if not a.startswith('--')]
SIM = '--sim' in sys.argv
pasta = Path(args[0]); P = comum.projeto(pasta); so = args[1:]
B = pasta / 'brolls'; B.mkdir(exist_ok=True)
lista = [b for b in P.get('brolls', []) if b.get('gerar') and (not so or b['nome'] in so)]
if not lista: sys.exit('Nenhum b-roll com "gerar" no projeto.json.')
# b-roll é outra cena: NÃO herda a "camera" da pessoa (senão aparece tripé, celular e o cenário dela dentro do b-roll)
REAL = ('Realistic real-life footage, like a high-quality stock video clip, no tripods, no phones or cameras in the scene unless described, '
        + 'natural skin texture, true-to-life colors, natural light, '
        'no CGI look, no plastic skin, no subtitles, no watermark.')
for b in lista: print(f"{b['nome']}: {b['gerar']['imagem'][:90]}")
PRECO = {'480p': 2.4, '720p': 4.5, '1080p': 8.0}
def custo(g):
    img = 0 if g.get('foto') else 18 if g.get('referencias') else 6.5
    return img + PRECO[g.get('resolucao', '480p')] * g.get('segundos', 6)
comum.confirmar_gasto(sum(custo(b['gerar']) for b in lista), SIM)


def gera(b):
    g = b['gerar']
    try:
        if g.get('foto'):
            u = comum.subir(pasta / g['foto'])
        else:
            if g.get('referencias'):
                refs = [comum.subir(pasta / r) for r in g['referencias']]
                u = comum.tarefa('nano-banana-pro', {'prompt': f"{g['imagem']}. {REAL}", 'image_input': refs, 'aspect_ratio': '9:16',
                                                     'resolution': '1K', 'output_format': 'png'})[0]
            else:
                u = comum.tarefa('seedream/4.5-text-to-image', {'prompt': f"{g['imagem']}. {REAL}", 'aspect_ratio': '9:16', 'quality': 'basic'})[0]
            comum.baixar(u, B / f"{b['nome']}.png")
        v = comum.tarefa('grok-imagine/image-to-video', {'image_urls': [u], 'prompt': f"{g['movimento']}. No speech, no music, no text.",
                                                          'mode': 'normal', 'duration': str(g.get('segundos', 6)), 'resolution': g.get('resolucao', '480p'), 'aspect_ratio': '9:16'})[0]
        comum.baixar(v, B / f"{b['nome']}.mp4")
    except RuntimeError as e:
        print(b['nome'], 'falhou:', e)


with cf.ThreadPoolExecutor(3) as ex: list(ex.map(gera, lista))
print('\nB-rolls em', B, '- confira se a imagem combina com a fala e se está bem enquadrada antes de montar.')
