# V44 — UGC cozinha: pessoa do Grok (cenas) + voz do ElevenLabs (Voice Changer, Arnold - Br) + cards, legenda, B-roll e tela final
import subprocess, pathlib, numpy as np, wave, sys
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).parent.resolve()
OUT = pathlib.Path('/tmp/v44'); OUT.mkdir(exist_ok=True)
FPS = 30
# ---- cortes (segundos dentro de cada clipe) ----
CUT = [(0.50, 10.04), (0.0, 7.40), (0.0, 8.04)]
dur = [b - a for a, b in CUT]
off = [0, dur[0], dur[0] + dur[1]]          # início de cada clipe na linha do tempo
TALK = off[2] + dur[2]                       # fim da fala = 24.98
END = 1.85
TOT = round(TALK + END, 2)
def g(c, t): return round(off[c - 1] + t - CUT[c - 1][0], 2)   # tempo do clipe -> tempo global

# ---- 1) vídeo base: 3 clipes, corte seco, 1080x1920 ----
def base():
    ins = []; fc = []
    for i, (a, b) in enumerate(CUT):
        ins += ['-i', str(here / f'fontes/clip{i+1}.mp4')]
        fc.append(f'[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:-2:flags=lanczos,crop=1080:1920:0:50,setsar=1,fps={FPS},eq=contrast=1.04:saturation=1.05,unsharp=5:5:0.6[v{i}]')
        ins += ['-i', str(here / f'fontes/voz{i+1}.mp3')]
        fc.append(f'[{2*i+1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100,pan=mono|c0=c0[a{i}]')
    fc.append('[v0][v1][v2]concat=n=3:v=1:a=0[v]'); fc.append('[a0][a1][a2]concat=n=3:v=0:a=1[a]')
    # reordena entradas: v usa índices 0,2,4 ; a usa 1,3,5
    fc2 = []
    for i, (a, b) in enumerate(CUT):
        fc2.append(f'[{2*i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:-2:flags=lanczos,crop=1080:1920:0:50,setsar=1,fps={FPS},eq=contrast=1.04:saturation=1.05,unsharp=5:5:0.6[v{i}]')
        fc2.append(f'[{2*i+1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100,pan=mono|c0=c0[a{i}]')
    fc2 += ['[v0][v1][v2]concat=n=3:v=1:a=0[v]', '[a0][a1][a2]concat=n=3:v=0:a=1[a]']
    subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fc2),'-map','[v]','-c:v','libx264','-crf','16','-preset','veryfast',str(OUT/'base.mp4'),'-map','[a]','-c:a','pcm_s16le',str(OUT/'voz.wav')],check=True)

# ---- 2) camadas (HTML -> PNG transparente) ----
CSS = """
@font-face{font-family:BC;font-weight:800;src:url(fonts/barlow-condensed-latin-800-normal.woff2)}
@font-face{font-family:B;font-weight:700;src:url(fonts/barlow-latin-700-normal.woff2)}
@font-face{font-family:B;font-weight:800;src:url(fonts/barlow-latin-800-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
.abs{position:absolute;left:0;width:1080px;text-align:center}
.cap{font:800 104px/1.02 BC;text-transform:uppercase;color:#f4f3ee;text-shadow:0 0 6px #000,0 4px 0 #000,0 -3px 0 #000,3px 0 0 #000,-3px 0 0 #000,0 6px 18px rgba(0,0,0,.7);padding:0 50px;letter-spacing:.5px}
.y{color:#f2b705}.g{color:#5fd39a}.r{color:#ff6b5e}
.card{position:absolute;left:90px;width:900px;background:rgba(22,24,27,.93);border-radius:34px;padding:34px 44px;border:3px solid rgba(242,183,5,.55);box-shadow:0 14px 40px rgba(0,0,0,.45)}
.lab{font:800 44px BC;letter-spacing:3px;color:#f2b705;text-transform:uppercase}
.big{font:800 168px/1 BC;color:#f4f3ee}
.row{display:flex;justify-content:space-between;align-items:baseline}
.sub{font:700 40px B;color:#d9d8d2;margin-top:8px}
.pill{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;border-radius:60px;padding:20px 56px;font:800 118px/1 BC;text-transform:uppercase;box-shadow:0 12px 36px rgba(0,0,0,.5);border:4px solid #000}
.ft{position:absolute;left:0;width:1080px;text-align:center;bottom:64px;font:700 34px B;color:rgba(244,243,238,.82);letter-spacing:3px;text-shadow:0 2px 8px #000;text-transform:uppercase}
"""
def page(body, bg='transparent'):
    return f'<html><head><meta charset="utf-8"><style>{CSS} html,body{{background:{bg}}}</style></head><body>{body}</body></html>'

def cap(txt): return f'<div class="abs cap" style="top:1440px">{txt}</div>'
FT = '<div class="ft">Números de exemplo</div>'
GRAD = '<div style="position:absolute;left:0;top:1180px;width:1080px;height:740px;background:linear-gradient(to bottom,rgba(0,0,0,0),rgba(0,0,0,.62))"></div>'

APP = '''<div style="position:absolute;left:124px;top:70px;width:640px;height:1010px;transform:scale(1.3);transform-origin:0 0;border-radius:64px;background:#0d0e10;border:10px solid #2c2f35;box-shadow:0 30px 80px rgba(0,0,0,.6);overflow:hidden">
<div style="background:#16181b;padding:34px 30px 60px"><div style="font:800 26px B;letter-spacing:3px;color:#b58900">SCANIA R 450 · ABC 1D23</div><div style="font:800 54px BC;color:#cfcfca;margin-top:6px">DIÁRIO DE BORDO</div></div>
<div style="background:#fff;margin-top:-34px;border-radius:40px 40px 0 0;padding:30px 28px;height:900px">
<div style="font:800 42px/1.1 B;color:#1a1a1a">PORTO ALEGRE → SÃO PAULO</div>
<div style="font:700 25px B;color:#1a1a1a;margin-top:14px">Carlos · Scania R 450 · ABC 1D23</div>
<div style="font:600 22px B;color:#777;margin-top:8px">1.000 km rodados</div>
<div style="border:2px solid #d8d6cf;border-radius:26px;margin-top:26px;padding:6px 22px">
<div class="row" style="padding:22px 0;border-bottom:2px solid #e2e0da;font:600 28px B;color:#222"><span>Frete (1.000 km)</span><b style="font-weight:800">R$ 6.000,00</b></div>
<div class="row" style="padding:22px 0;border-bottom:2px solid #e2e0da;font:600 28px B;color:#222"><span>Diesel (400 L)</span><b style="font-weight:800;color:#c0392b">− R$ 2.480,00</b></div>
<div class="row" style="padding:26px 0;font:800 30px B;color:#111"><span>Sobra</span><b style="font-weight:800;color:#1e8a55;font-size:36px">R$ 3.520,00</b></div></div>
<div style="font:700 23px B;color:#777;margin-top:18px;text-align:center">antes dos outros gastos</div></div></div>'''

def layers():
    L = []   # (nome, html, a, b, bg)
    # legenda (tempo global)
    caps = [
      ('ANTES DE ACEITAR <span class="y">ESSE FRETE,</span>', g(1,0.68), g(1,2.12)),
      ('VÊ SE <span class="y">COMPENSA.</span>', g(1,2.38), g(1,3.22)),
      ('FRETE DE <span class="y">R$ 6.000,</span>', g(1,3.87), g(1,5.40)),
      ('<span class="y">1.000 KM.</span>', g(1,5.40), g(1,6.55)),
      ('SÓ DE <span class="y">DIESEL</span> SÃO', g(1,7.02), g(1,7.99)),
      ('<span class="r">R$ 2.480.</span>', g(1,7.99), g(1,9.95)),
      ('<span class="g">SOBRA R$ 3.520</span>', g(2,0.17), g(2,2.76)),
      ('ANTES DOS OUTROS GASTOS.', g(2,2.84), g(2,3.95)),
      ('NO <span class="y">APP,</span>', g(2,4.74), g(2,5.42)),
      ('A CONTA FECHA <span class="g">SOZINHA.</span>', g(2,5.73), g(2,7.10)),
      ('TESTA <span class="y">7 DIAS GRÁTIS,</span>', g(3,0.02), g(3,2.02)),
      ('SEM <span class="y">CARTÃO.</span>', g(3,2.10), g(3,2.97)),
      ('R$ 19,90 <span class="g">POR MÊS.</span>', g(3,3.37), g(3,5.72)),
      ('COMENTA <span class="y">APP.</span>', g(3,6.30), TALK),
    ]
    L.append(('grad', GRAD, 0, TALK, 'transparent'))
    CAPL = [(f'cap{i}', cap(t), max(0, a - 0.05), b + 0.10, 'transparent') for i, (t, a, b) in enumerate(caps)]
    # cards
    L.append(('frete1', '<div class="card" style="top:980px"><div class="lab">Frete</div><div class="big">R$ 6.000</div></div>', g(1,3.37), g(1,5.40), 'transparent'))
    L.append(('frete2', '<div class="card" style="top:950px"><div class="lab">Frete</div><div class="big">R$ 6.000</div><div class="sub" style="font-size:52px;color:#f2b705;margin-top:10px">1.000 km</div></div>', g(1,5.40), g(1,6.70), 'transparent'))
    L.append(('diesel', '<div class="card" style="top:960px;border-color:rgba(255,107,94,.7)"><div class="lab" style="color:#ff6b5e">Diesel</div><div class="big r">− R$ 2.480</div><div class="sub">1.000 km ÷ 2,5 = 400 L × R$ 6,20</div></div>', g(1,7.40), g(1,10.04), 'transparent'))
    L.append(('sobra', '<div class="card" style="top:950px;border-color:rgba(95,211,154,.8);text-align:center"><div class="lab" style="color:#5fd39a">Sobra</div><div class="big g" style="font-size:190px">R$ 3.520</div><div class="sub" style="font-size:44px">antes dos outros gastos</div></div>', g(2,0.20), g(2,3.95), 'transparent'))
    L.append(('app', '<div style="position:absolute;inset:0;background:#16181b"></div>' + APP + GRAD, g(2,4.55), g(2,7.40), '#16181b'))
    L += CAPL
    # CTA
    L.append(('p7', '<div class="pill" style="top:960px;background:#f2b705;color:#111">7 dias grátis</div>', g(3,0.0), g(3,2.07), 'transparent'))
    L.append(('psc', '<div class="pill" style="top:960px;background:#f4f3ee;color:#111">Sem cartão</div>', g(3,2.07), g(3,3.30), 'transparent'))
    L.append(('ppr', '<div class="pill" style="top:960px;background:#5fd39a;color:#0b2b1c">R$ 19,90 por mês</div>', g(3,3.30), g(3,6.20), 'transparent'))
    L.append(('pcm', '<div class="pill" style="top:940px;background:#f2b705;color:#111;font-size:150px;padding:26px 70px">Comenta APP</div>', g(3,6.20), TALK, 'transparent'))
    # rodapé do tempo todo
    L.append(('ft', FT, 0, TALK, 'transparent'))
    # tela final
    ic = (here / 'icon-512.png').as_uri()
    L.append(('end', f'<div style="position:absolute;inset:0;background:#16181b"></div><img src="{ic}" style="position:absolute;left:390px;top:330px;width:300px;height:300px;border-radius:64px"><div class="abs" style="top:690px;font:800 150px/1 BC;color:#f4f3ee">TESTE 7 DIAS</div><div class="abs" style="top:830px;font:800 190px/1 BC;color:#f2b705">GRÁTIS</div><div class="pill" style="top:1110px;background:#f2b705;color:#111;font-size:130px;padding:24px 70px">Comenta APP</div><div class="abs" style="top:1390px;font:700 54px B;color:#f4f3ee">Sem cartão · R$ 19,90 por mês</div>' + FT, TALK, TOT, '#16181b'))
    return L

def render_layers():
    L = layers(); out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for name, html, a, bb, bg in L:
            f = here / f'_l_{name}.html'; f.write_text(page(html, 'transparent' if bg == 'transparent' else bg))
            pg.goto(f.as_uri()); pg.wait_for_timeout(250)
            png = OUT / f'{name}.png'; pg.screenshot(path=str(png), omit_background=(bg == 'transparent')); out.append((png, a, bb, name))
            f.unlink()
        b.close()
    return out

# ---- 3) áudio: voz + música + efeitos ----
SR = 44100
def audio(events):
    N = int(SR * (TOT + 0.3)); rng = np.random.default_rng(5); t = np.arange(N) / SR
    def add(buf, s, t0, gn=1.0):
        i = int(t0 * SR); j = min(N, i + len(s))
        if 0 <= i < N: buf[i:j] += gn * s[:j - i]
    def lp(x, k=8): return np.convolve(x, np.ones(k) / k, 'same')
    def whoosh(d=.32):
        n = int(d * SR); return lp(rng.standard_normal(n), 6) * np.sin(np.pi * np.arange(n) / n) ** 2
    def pop():
        tt = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (700 - 400 * tt / .12) * tt) * np.exp(-tt * 35)
    def ding():
        tt = np.arange(int(1.0 * SR)) / SR; return (np.sin(2 * np.pi * 1318 * tt) + .5 * np.sin(2 * np.pi * 1975 * tt)) * np.exp(-tt * 5) / 1.5
    def thud():
        tt = np.arange(int(.4 * SR)) / SR; return np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 8)
    fn = dict(whoosh=whoosh, pop=pop, ding=ding, thud=thud)
    fx = np.zeros(N)
    for k, tt_ in events: add(fx, fn[k](), tt_ - (0.12 if k == 'whoosh' else 0), {'whoosh': .5, 'pop': .5, 'ding': .45, 'thud': .8}[k])
    mus = np.zeros(N); bpm = 100; beat = 60 / bpm
    prog = [[196, 246.9, 293.7], [174.6, 220, 261.6], [164.8, 207.7, 246.9], [174.6, 220, 261.6]]; bass = [49, 43.65, 41.2, 43.65]
    for bt in range(int(TOT / beat) + 2):
        tb = bt * beat; ch = prog[(bt // 4) % 4]
        kt = np.arange(int(.4 * SR)) / SR
        if bt % 2 == 0: add(mus, np.sin(2 * np.pi * (45 + 100 * np.exp(-kt / .03)) * kt) * np.exp(-kt / .14), tb, .5)
        for s in range(2):
            nn = int(.3 * SR); tt = np.arange(nn) / SR
            add(mus, np.sin(2 * np.pi * ch[(bt * 2 + s) % 3] * tt) * np.exp(-tt / .12), tb + s * beat / 2, .06)
        bb = np.arange(int(.5 * SR)) / SR; add(mus, np.sin(2 * np.pi * bass[(bt // 4) % 4] * bb) * np.exp(-bb / .3), tb, .2)
    mus *= np.where(t < TALK, 1.0, 1.6) * np.clip(np.minimum(t / 0.5, (TOT + 0.3 - t) / 0.8), 0, 1)
    def w(path, x):
        x = x / max(1e-9, np.abs(x).max()) * 0.9
        f = wave.open(path, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes()); f.close()
    w(str(OUT / 'mus.wav'), mus); w(str(OUT / 'fx.wav'), fx)

def compose(lays, out):
    ins = ['-i', str(OUT / 'base.mp4'), '-i', str(OUT / 'voz.wav'), '-i', str(OUT / 'mus.wav'), '-i', str(OUT / 'fx.wav')]
    # congela o último quadro para a tela final
    chain = [f'[0:v]tpad=stop_mode=clone:stop_duration={END + 0.3},setsar=1[b]']; prev = 'b'
    for i, (png, a, bb, name) in enumerate(lays):
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', str(TOT), '-i', str(png)]
        k = 4 + i
        fade = 'fade=t=in:st=%s:d=0.10:alpha=1' % round(a, 2)
        chain.append(f'[{k}:v]format=rgba,{fade}[o{i}]')
        chain.append(f"[{prev}][o{i}]overlay=0:0:enable='between(t,{a},{bb})'[v{i}]"); prev = f'v{i}'
    af = (f'[1:a]highpass=f=70,acompressor=threshold=0.05:ratio=3:attack=5:release=120,apad,asplit=2[vo][vo2];'
          f'[2:a]volume=0.30,lowpass=f=4500[m];[m][vo]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[md];'
          f'[3:a]volume=0.40[fx];[vo2][md][fx]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5,atrim=0:{TOT}[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(chain) + ';' + af, '-map', f'[{prev}]', '-map', '[a]', '-t', str(TOT),
                    '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(out)], check=True)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode in ('all', 'base'): base()
    lays = render_layers()
    ev = [('whoosh', g(1,3.37)), ('whoosh', g(1,5.40)), ('whoosh', g(1,7.40)), ('whoosh', g(2,0.20)), ('ding', g(2,0.30)),
          ('whoosh', g(2,4.55)), ('whoosh', g(3,0.0)), ('pop', g(3,2.07)), ('pop', g(3,3.30)), ('whoosh', g(3,6.20)), ('pop', g(3,6.25)), ('thud', TALK), ('ding', TALK + 0.1)]
    audio(ev)
    compose(lays, OUT / 'ugc-cozinha.mp4')
    print('ok', TOT)
