# mix.py <chave> [voz.mp3]  → junta música + efeitos (+ voz, se houver) no vídeo /tmp/video<chave>.mp4 → out/<chave>.mp4
import numpy as np, wave, re, sys, subprocess, pathlib
here = pathlib.Path(__file__).parent
src = (here / 'gerar.py').read_text(encoding='utf-8').split('def build')[0]
ns = {'__file__': str(here / 'gerar.py')}; exec(src, ns); V = ns['V']
SR = 44100
k = sys.argv[1]; voz = sys.argv[2] if len(sys.argv) > 2 else None
s = V[k]; TOT = s['TOT']; N = int(SR * (TOT + 0.3)); rng = np.random.default_rng(5); t = np.arange(N) / SR
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += g * x[:j - i]
def lp(x, n=8): return np.convolve(x, np.ones(n) / n, 'same')
def whoosh(d=.32):
    n = int(d * SR); return lp(rng.standard_normal(n), 6) * np.sin(np.pi * np.arange(n) / n) ** 2
def pop():
    tt = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (700 - 400 * tt / .12) * tt) * np.exp(-tt * 35)
def ding():
    tt = np.arange(int(1.0 * SR)) / SR; return (np.sin(2 * np.pi * 1318 * tt) + .5 * np.sin(2 * np.pi * 1975 * tt)) * np.exp(-tt * 5) / 1.5
def thud():
    tt = np.arange(int(.4 * SR)) / SR; return np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 8)
fx = np.zeros(N)
ts = sorted(set(float(x) for x in re.findall(r"(?:pop|slide)\('#[\w]+',([\d.]+)", s['anim'])))
prev = -9
for x in ts:
    if x - prev > .8: add(fx, whoosh(), max(0, x - .12), .5)
    else: add(fx, pop(), x, .5)
    prev = x
add(fx, thud(), 0.05, .8); add(fx, whoosh(), s['end']['a'] - .12, .5); add(fx, ding(), s['end']['a'] + .25, .45)
mus = np.zeros(N); bpm = 100; beat = 60 / bpm
prog = [[196, 246.9, 293.7], [174.6, 220, 261.6], [164.8, 207.7, 246.9], [174.6, 220, 261.6]]; bass = [49, 43.65, 41.2, 43.65]
for bt in range(int(TOT / beat) + 2):
    tb = bt * beat; ch = prog[(bt // 4) % 4]; kt = np.arange(int(.4 * SR)) / SR
    if bt % 2 == 0: add(mus, np.sin(2 * np.pi * (45 + 100 * np.exp(-kt / .03)) * kt) * np.exp(-kt / .14), tb, .5)
    for q in range(2):
        tt = np.arange(int(.3 * SR)) / SR
        add(mus, np.sin(2 * np.pi * ch[(bt * 2 + q) % 3] * tt) * np.exp(-tt / .12), tb + q * beat / 2, .06)
    bb = np.arange(int(.5 * SR)) / SR; add(mus, np.sin(2 * np.pi * bass[(bt // 4) % 4] * bb) * np.exp(-bb / .3), tb, .2)
mus *= np.clip(np.minimum(t / .5, (TOT + .3 - t) / .8), 0, 1)
def w(p, x):
    x = x / max(1e-9, np.abs(x).max()) * .9
    f = wave.open(p, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes()); f.close()
w(f'/tmp/mus_{k}.wav', mus); w(f'/tmp/fx_{k}.wav', fx)
(here / 'out').mkdir(exist_ok=True)
if voz:
    af = ('[1:a]highpass=f=70,acompressor=threshold=0.05:ratio=3:attack=5:release=120,apad,asplit=2[vo][vo2];'
          '[2:a]volume=0.30,lowpass=f=4500[m];[m][vo]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[md];'
          f'[3:a]volume=0.40[fx];[vo2][md][fx]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5,atrim=0:{TOT}[a]')
    ins = ['-i', f'/tmp/video{k}.mp4', '-i', voz, '-i', f'/tmp/mus_{k}.wav', '-i', f'/tmp/fx_{k}.wav']
else:
    af = ('[1:a]volume=0.55,lowpass=f=4500[m];[2:a]volume=0.45[fx];[m][fx]amix=inputs=2:normalize=0:duration=longest,'
          f'loudnorm=I=-16:TP=-1.5,atrim=0:{TOT}[a]')
    ins = ['-i', f'/tmp/video{k}.mp4', '-i', f'/tmp/mus_{k}.wav', '-i', f'/tmp/fx_{k}.wav']
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', af, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', str(TOT), str(here / 'out' / f'{k}.mp4')], check=True)
print(k, 'ok')
