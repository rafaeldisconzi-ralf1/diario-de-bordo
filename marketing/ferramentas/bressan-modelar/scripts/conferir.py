# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "pillow"]
# ///
"""Passo 7: confere o vídeo pronto antes de entregar (sem custo).
  - imagem e áudio com a mesma duração
  - BOCA SINCRONIZADA: compara quadro a quadro o vídeo final com a fala original, em todos os trechos em que a pessoa aparece
  - volume perto de -14 LUFS (padrão de Reels/anúncio)
  - folha de quadros a cada 3 s pra olhar (b-rolls enquadrados, textos no lugar, nada do anúncio original sobrando)
Uso: uv run conferir.py <pasta> <gerado|original>"""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
import numpy as np
from PIL import Image, ImageDraw

pasta, MODO = Path(sys.argv[1]), sys.argv[2]
T = pasta / f'montagem_{MODO}'; final = pasta / 'final' / f'final_{MODO}.mp4'
J = json.loads((T / 'janelas.json').read_text(encoding='utf-8'))
problemas = []

dv, da = comum.dur_stream(final, 'v'), comum.dur_stream(final, 'a')
print(f'Duração: imagem {dv:.2f} s | áudio {da:.2f} s')
if abs(dv - da) > 0.15: problemas.append(f'imagem e áudio com durações diferentes ({dv:.2f} x {da:.2f})')


def quadros(v):
    # região do rosto (longe de legenda, cronômetro, preço e chamada), bem pequena: compara só o conteúdo
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(v), '-vf', 'fps=30,crop=700:420:190:350,scale=35:21,format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 21, 35).astype(np.float32)


print('Conferindo a sincronia da boca quadro a quadro...', flush=True)
B, F = quadros(T / 'base.mov'), quadros(final)
cobertos = [(0, J['gancho'])] + [(a, z) for _, a, z in J['brolls']] + [tuple(x) for x in J['imagens']]
def livre(t): return all(not (a - 0.3 <= t <= z + 0.3) for a, z in cobertos)
testes, ruins = 0, []
for t in np.arange(1.0, J['total'] - 1.0, 1.0):
    if not livre(t): continue
    i = int(t * 30)
    if i >= len(F) or i >= len(B): break
    lag = min(range(-45, 46), key=lambda L: np.abs(F[i] - B[min(max(i + L, 0), len(B) - 1)]).mean())
    err0 = np.abs(F[i] - B[i]).mean(); testes += 1
    if abs(lag) > 1 and err0 > 3: ruins.append((round(float(t), 1), lag))
if ruins:
    problemas.append(f'BOCA FORA DE SINCRONIA em {len(ruins)} de {testes} pontos (ex.: {ruins[:4]}: segundo, quadros de atraso)')
else:
    print(f'  ok: imagem e voz batem nos {testes} pontos conferidos')

# troca de tela que pisca: duas trocas de imagem a 1-2 quadros uma da outra (ex.: a pessoa aparecendo de relance
# entre dois b-rolls, ou um zoom diferente por 1 quadro antes do b-roll). Usa os tempos da própria montagem.
cob = sorted([(a, z) for a, z in cobertos[1:]] + ([(0, J['gancho'])] if J['gancho'] else []))
def coberto(t): return any(a - 0.01 <= t <= z + 0.01 for a, z in cob)
trocas = sorted({round(x, 3) for a, z in cob for x in (a, z)} | {round(c, 3) for c in J.get('cortes_base', []) if not coberto(c)})
piscas = [round(x, 2) for x, y in zip(trocas, trocas[1:]) if 0.001 < y - x <= 2.5 / 30 and 0.3 < x < J['total'] - 0.3]
if piscas: problemas.append(f'TELA PISCANDO (1-2 quadros de outra imagem) em {piscas[:6]} s')
else: print(f'  ok: {len(trocas)} trocas de imagem, nenhuma piscando')

# a voz no vídeo final tem que ter o mesmo tom das cenas (emenda errada deixa a voz uma oitava mais grave)
def tom_de(arq, ss=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{ss:.2f}'] + (['-t', f'{dur:.2f}'] if dur else []) + ['-i', str(arq), '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(np.float32) / 32768; f0 = []
    for i in range(0, len(a) - 1024, 400):
        x = a[i:i + 1024]
        if np.sqrt((x ** 2).mean()) < 0.03: continue
        x = x - x.mean(); ac = np.correlate(x, x, 'full')[1023:]; k = 45 + int(np.argmax(ac[45:266]))
        if ac[k] > 0.4 * ac[0]: f0.append(16000 / k)
    return float(np.median(f0)) if f0 else 0
cenas_f = sorted((pasta / 'cenas').glob('c[0-9][0-9].mp4'))
t_cenas = np.median([t for t in (tom_de(c) for c in cenas_f) if t]); t_final = tom_de(final, J['gancho'] + 0.5)
print(f'Tom da voz: cenas {t_cenas:.0f} Hz | vídeo final {t_final:.0f} Hz')
if t_cenas and t_final and abs(t_final - t_cenas) / t_cenas > 0.2:
    problemas.append(f'VOZ COM TOM ERRADO no vídeo final ({t_final:.0f} Hz, nas cenas é {t_cenas:.0f} Hz): áudio emendado errado')

r = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(final), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True,
                   encoding='utf-8', errors='ignore').stderr
m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)
if m:
    lufs = float(m[-1]); print(f'Volume: {lufs:.1f} LUFS')
    if abs(lufs + 14) > 2: problemas.append(f'volume fora do padrão ({lufs:.1f} LUFS, o certo é perto de -14)')

# folha de quadros a cada 3 s
ims = []
for t in np.arange(0.5, J['total'], 3.0):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', str(final), '-frames:v', '1', '-vf', 'scale=180:320,format=rgb24',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    if len(raw) < 180 * 320 * 3: continue
    im = Image.frombytes('RGB', (180, 320), raw); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 60, 22), fill='black'); d.text((4, 3), f'{t:.0f}s', font=comum.fonte(16, 'Bold'), fill='yellow'); ims.append(im)
col = 10; lin = (len(ims) + col - 1) // col
folha = Image.new('RGB', (180 * col, 320 * lin)); [folha.paste(im, ((k % col) * 180, (k // col) * 320)) for k, im in enumerate(ims)]
fs = pasta / 'final' / f'folha_{MODO}.jpg'; folha.save(fs, quality=85)
print('Folha de quadros:', fs)
print('\n' + ('PROBLEMAS:\n- ' + '\n- '.join(problemas) if problemas else 'PASSOU. Olhe a folha de quadros antes de entregar.'))
sys.exit(1 if problemas else 0)
