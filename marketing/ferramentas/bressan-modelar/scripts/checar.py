# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["faster-whisper", "numpy", "pillow"]
# ///
"""Passo 4: confere as cenas geradas antes de montar (sem custo).
  - a fala bate com o roteiro? (transcreve e compara)
  - a última palavra não foi cortada?
  - a voz é a mesma em todas? (tom médio da voz)
  - o fundo é o mesmo em todas? (compara as bordas do quadro com a cena 1)
Uso: uv run checar.py <pasta>     -> imprime o relatório e salva cenas/conferencia.jpg"""
import difflib, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
import numpy as np
from PIL import Image, ImageDraw

pasta = Path(sys.argv[1]); P = comum.projeto(pasta); C = pasta / 'cenas'
cenas = json.loads((C / 'cenas.json').read_text(encoding='utf-8'))
grupo = [c.get('foto', '') if isinstance(c, dict) else '' for c in cenas]     # cenas da mesma foto = mesmo fundo
cenas = [c['fala'] if isinstance(c, dict) else c for c in cenas]
arqs = sorted(C.glob('c[0-9][0-9].mp4'))
if not arqs: sys.exit('Nenhuma cena em ' + str(C))


def tom(a, sr=16000):
    """tom médio da voz (Hz) pelos trechos com som"""
    f0 = []
    for i in range(0, len(a) - 1024, 800):
        x = a[i:i + 1024]
        if np.sqrt((x ** 2).mean()) < 0.02: continue
        x = x - x.mean(); ac = np.correlate(x, x, 'full')[1023:]
        lo, hi = sr // 400, sr // 70
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.3 * ac[0]: f0.append(sr / k)
    return float(np.median(f0)) if f0 else 0


def bordas(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0.5', '-i', str(f), '-frames:v', '1', '-vf', 'scale=90:160,format=rgb24', '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    im = np.frombuffer(raw, np.uint8).reshape(160, 90, 3).astype(np.float32)
    return np.concatenate([im[:40, :18].ravel(), im[:40, -18:].ravel()])       # cantos de cima: só fundo


ref_b, tons, rel = {}, [], []
for f in arqs:
    i = int(f.stem[1:]); pal, _ = comum.transcrever(f, P.get('idioma'))
    fala = ' '.join(w['w'] for w in pal)
    rot = comum.normalizar(cenas[i - 1]); ouv = comum.normalizar(fala); extra = 0
    for k in (3, 2):        # fala inventada depois do roteiro: o montar.py corta, então não conta como erro
        pos = next((j + k for j in range(len(ouv) - k + 1) if ouv[j:j + k] == rot[-k:]), None)
        if pos: extra = len(ouv) - pos; ouv = ouv[:pos]; break
    r = difflib.SequenceMatcher(None, rot, ouv).ratio()
    fim = pal[-1]['e'] if pal else 0; D = comum.duracao(f)
    t = tom(comum.audio_16k(f)); tons.append(t)
    b = bordas(f); g = grupo[i - 1]; ref_b.setdefault(g, b)
    fundo = float(np.abs(b - ref_b[g]).mean())
    rel.append((f.name, r, fim, D, t, fundo, fala + (f'  [+{extra} palavras inventadas no fim: o montar corta]' if extra > 2 else '')))
med = float(np.median([t for t in tons if t])) if any(tons) else 0
ruins = []
print('cena      fala   fim/dur    voz   fundo')
for nome, r, fim, D, t, fundo, fala in rel:
    av = []
    if r < 0.85: av.append('FALA DIFERENTE do roteiro')
    if D - fim < 0.15: av.append('última palavra pode ter sido CORTADA')
    if med and t and abs(t - med) / med > 0.18 and not (C / nome.replace('.mp4', '_voz.mp3')).exists():
        av.append('VOZ diferente das outras')       # (cena com voz_de_fora.py é outra pessoa falando: não conta)
    if fundo > 28: av.append('FUNDO mudou (olhe a folha: às vezes é só a luz)')
    wh = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0',
                         str(C / nome)], capture_output=True, text=True).stdout.split(',')
    if len(wh) == 2 and int(wh[0]) > int(wh[1]): av.append('saiu DEITADA (16:9): refaça')
    print(f'{nome}  {r:5.2f}  {fim:5.1f}/{D:4.1f}  {t:5.0f}Hz  {fundo:5.1f}  {"; ".join(av) or "ok"}')
    if av: ruins.append(nome)
    if r < 0.85: print('        ouviu:', fala[:160])
# folha com o 1º quadro de cada cena (pra ver o fundo e a pessoa)
ims = []
for f in arqs:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1', '-i', str(f), '-frames:v', '1', '-vf', 'scale=216:384,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (216, 384), raw); ImageDraw.Draw(im).text((6, 6), f.stem, font=comum.fonte(22, 'Bold'), fill='yellow'); ims.append(im)
folha = Image.new('RGB', (216 * len(ims), 384)); [folha.paste(im, (216 * k, 0)) for k, im in enumerate(ims)]
folha.save(C / 'conferencia.jpg', quality=85)
print('\nFolha das cenas:', C / 'conferencia.jpg')
if ruins:
    nums = ' '.join(str(int(n[1:3])) for n in ruins)
    print(f'Refazer (com o ok da pessoa): cenas.py {pasta} --sim {nums}')
    print('Obs.: "FALA DIFERENTE" com nota acima de 0,80 às vezes é só a transcrição que ouviu errado. Olhe o texto antes de refazer.')
else:
    print('Todas as cenas ok.')
