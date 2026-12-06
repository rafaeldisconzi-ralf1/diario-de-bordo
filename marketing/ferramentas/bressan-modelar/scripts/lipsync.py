# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["pillow"]
# ///
"""Faz a boca de um b-roll falar o áudio exato daquele momento (InfiniteTalk na KIE).
Pra planos em que quem está falando aparece (plano aberto do estúdio, outro ângulo): sem isso a boca mexe à toa.
Precisa do montar.py rodado antes (usa os tempos e o áudio da montagem). Depois rode o montar.py de novo.

Uso: uv run lipsync.py <pasta> <modo> <nome_do_broll> [mais nomes] [--sim]
A imagem é brolls/<arquivo>.png (a do próprio b-roll). Sai em brolls/<nome>_fala.mp4 e o projeto.json passa a usá-lo.
Usa o Kling AI Avatar (720p, ~10 créditos por segundo); se ele falhar, tenta o InfiniteTalk (~12/s).
Cada trecho leva 0,4 s de folga de cada lado."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

args = [a for a in sys.argv[1:] if not a.startswith('--')]
SIM = '--sim' in sys.argv
pasta, MODO, nomes = Path(args[0]), args[1], args[2:]
P = comum.projeto(pasta); T = pasta / f'montagem_{MODO}'; B = pasta / 'brolls'
J = json.loads((T / 'janelas.json').read_text(encoding='utf-8'))
jan = {Path(f).stem[3:]: (a, z) for f, a, z in J['brolls']}          # br_<nome>.mp4 -> (início, fim)
FOLGA = 0.4
alvos = []
for b in P['brolls']:
    if b['nome'] not in nomes: continue
    if b['nome'] not in jan: sys.exit(f"O b-roll {b['nome']} não apareceu na última montagem. Rode o montar.py antes.")
    base = b.get('arquivo', b['nome']).removesuffix('_fala')
    img = B / f'{base}.png'
    if not img.exists(): sys.exit(f'Falta a imagem {img} (o lipsync parte de uma foto).')
    a, z = jan[b['nome']]; a0 = max(0, a - FOLGA)
    alvos.append((b, img, a0, z + FOLGA))
seg = sum(z - a for _, _, a, z in alvos)
for b, _, a, z in alvos: print(f"{b['nome']}: {z - a:.1f} s")
comum.confirmar_gasto(12 * max(seg, 3 * len(alvos)), SIM)

for b, img, a, z in alvos:
    wav = B / f"{b['nome']}_fala.wav"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{z - a:.3f}', '-i', str(T / 'base.mov'),
                    '-vn', '-ac', '1', '-ar', '24000', str(wav)], check=True)
    pr = (f"{P.get('pessoas', {}) and 'The guest on the sofa' or 'The person'} talks naturally, lips perfectly synced with the speech, "
          'small natural head and hand movements, fixed camera, the background never changes.')
    ui, ua = comum.subir(img), comum.subir(wav); u = None
    for modelo, inp in [('kling/ai-avatar-standard', {'image_url': ui, 'audio_url': ua, 'prompt': pr}),
                        ('infinitalk/from-audio', {'image_url': ui, 'audio_url': ua, 'prompt': pr, 'resolution': '720p'})]:
        try:
            u = comum.tarefa(modelo, inp, tentativas=1)[0]; break
        except RuntimeError as e:
            print(f"{b['nome']} ({modelo}) falhou: {e}")
    if not u: continue
    comum.baixar(u, B / f"{b['nome']}_fala.mp4")
    b['arquivo'] = f"{b['nome']}_fala"; b['a_partir'] = round(jan[b['nome']][0] - a, 3)
comum.salvar_json(P, pasta / 'projeto.json')
print('\nPronto. Rode o montar.py de novo pra usar os b-rolls com a boca sincronizada.')
