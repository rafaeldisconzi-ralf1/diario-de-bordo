# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["faster-whisper", "numpy", "pillow"]
# ///
"""Passo 1: estuda o anúncio de referência (sem custo).
Uso: uv run analisar.py <pasta_do_projeto> <anuncio.mp4>
Gera em <pasta>/analise/: transcricao.txt (frases com tempo), palavras.json, cortes.txt (trocas de cena),
grade.jpg (1 quadro por segundo com o tempo), cenas.jpg (primeiro quadro de cada cena) e quadros/ (pra escolher a referência)."""
import json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
from PIL import Image, ImageDraw

pasta, video = Path(sys.argv[1]), Path(sys.argv[2])
A = pasta / 'analise'; Q = A / 'quadros'; Q.mkdir(parents=True, exist_ok=True)
orig = pasta / ('original' + video.suffix.lower())
if not orig.exists(): shutil.copy(video, orig)
D = comum.duracao(orig)
info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(orig)],
                      capture_output=True, text=True).stdout.strip()
print(f'Anúncio: {D:.1f} s, {info}', flush=True)

# transcrição
print('Transcrevendo (grátis, no seu computador; leva ~1/3 da duração)...', flush=True)
pal, idioma = comum.transcrever(orig)
comum.salvar_json({'idioma': idioma, 'palavras': pal}, A / 'palavras.json')
linhas, cur = [], []
for w in pal:
    cur.append(w)
    if w['w'][-1:] in '.?!' or len(cur) >= 18:
        linhas.append(f"[{cur[0]['s']:6.2f} - {cur[-1]['e']:6.2f}] " + ' '.join(x['w'] for x in cur)); cur = []
if cur: linhas.append(f"[{cur[0]['s']:6.2f} - {cur[-1]['e']:6.2f}] " + ' '.join(x['w'] for x in cur))
(A / 'transcricao.txt').write_text(f'idioma detectado: {idioma}\n\n' + '\n'.join(linhas), encoding='utf-8')

# trocas de cena
cortes = comum.cortes_de_cena(orig)
limpos = [c for i, c in enumerate(cortes) if i == 0 or c - cortes[i - 1] > 0.2]
blocos = [0.0] + limpos + [D]
txt = [f'cena {i + 1:02d}: {blocos[i]:6.2f} -> {blocos[i + 1]:6.2f}  ({blocos[i + 1] - blocos[i]:.2f} s)' for i in range(len(blocos) - 1)]
(A / 'cortes.txt').write_text('\n'.join(txt), encoding='utf-8')


def quadro(t, saida, larg=None):
    vf = ['-vf', f'scale={larg}:-2'] if larg else []
    for tt in (min(t, D - 0.3), max(0, D - 1.0)):        # bem no fim do vídeo às vezes não tem quadro: recua um pouco
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, tt):.3f}', '-i', str(orig), '-frames:v', '1'] + vf + [str(saida)])
        if r.returncode == 0 and Path(saida).exists(): return
    raise RuntimeError(f'não consegui tirar o quadro de {t:.1f} s')


def grade(tempos, saida, larg=180, colunas=10):
    ims = []
    for t in tempos:
        f = Q / f'_g_{t:07.2f}.jpg'
        if not f.exists(): quadro(t, f, larg)
        im = Image.open(f).convert('RGB'); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 70, 24), fill='black'); d.text((4, 4), f'{t:.1f}s', font=comum.fonte(16, 'Bold'), fill='yellow')
        ims.append(im)
    w, h = ims[0].size; lin = (len(ims) + colunas - 1) // colunas
    g = Image.new('RGB', (w * colunas, h * lin), 'black')
    for i, im in enumerate(ims): g.paste(im, ((i % colunas) * w, (i // colunas) * h))
    g.save(saida, quality=85)


print('Montando as grades de quadros...', flush=True)
grade([t + 0.5 for t in range(int(D))], A / 'grade.jpg')
grade([(blocos[i] + blocos[i + 1]) / 2 for i in range(len(blocos) - 1)], A / 'cenas.jpg')
# quadros em tamanho cheio do meio das cenas mais longas (candidatos a referência da pessoa/cenário)
for i in sorted(range(len(blocos) - 1), key=lambda i: blocos[i] - blocos[i + 1])[:6]:
    quadro((blocos[i] + blocos[i + 1]) / 2, Q / f'ref_cena{i + 1:02d}.png')
for f in Q.glob('_g_*.jpg'): f.unlink()
print(f'\nPronto. Idioma: {idioma}. {len(blocos) - 1} cenas. Veja em {A}:')
print('  transcricao.txt, cortes.txt, grade.jpg (1 quadro/s), cenas.jpg, quadros/ref_cena*.png')
