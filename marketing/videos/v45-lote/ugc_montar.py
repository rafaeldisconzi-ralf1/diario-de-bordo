# V48/V49 — UGC cozinha (2 clipes): pessoa do Grok + voz do ElevenLabs (Voice Changer, Arnold - Br) + cards e legenda
# uso: python3 ugc_montar.py cad|dia
import subprocess, pathlib, numpy as np, wave, sys
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).parent.resolve()
FPS = 30; END = 1.85; SR = 44100
K = sys.argv[1]
OUT = pathlib.Path(f'/tmp/ugc_{K}'); OUT.mkdir(exist_ok=True)

Y = lambda s: f'<span class="y">{s}</span>'; G = lambda s: f'<span class="g">{s}</span>'; R = lambda s: f'<span class="r">{s}</span>'
def pill(t, bg, fg='#111', top=960, fs=118): return f'<div class="pill" style="top:{top}px;background:{bg};color:{fg};font-size:{fs}px">{t}</div>'
def card(lab, big, sub='', col='#f2b705', top=950, bc='rgba(242,183,5,.55)', fs=168):
    return (f'<div class="card" style="top:{top}px;border-color:{bc};text-align:center"><div class="lab" style="color:{col}">{lab}</div>'
            f'<div class="big" style="color:{col if col!="#f2b705" else "#f4f3ee"};font-size:{fs}px">{big}</div>' + (f'<div class="sub">{sub}</div>' if sub else '') + '</div>')
YP = '#f2b705'; GP = '#5fd39a'; RP = '#ff6b5e'

CFG = {
 'cad': dict(
   clips=[('cad1', 0.0, 7.5), ('cad2', 0.0, 8.04)],
   caps=[('CAMINHONEIRO,', 1, .23, 1.05), (f'O CADERNINHO {Y("MOLHA,")}', 1, 1.08, 2.25), (R('RASGA'), 1, 2.55, 3.2), (f'E {R("SOME.")}', 1, 3.34, 4.2),
         ('NO FIM DO MÊS,', 1, 5.05, 5.9), ('VOCÊ NÃO SABE', 1, 5.9, 6.6), (Y('QUANTO SOBROU.'), 1, 6.6, 7.5),
         (f'EU LANÇO {Y("FRETE,")}', 2, .05, 1.2), (f'{Y("DIESEL")} E {Y("DIÁRIA")}', 2, 1.2, 2.0), ('NO CELULAR.', 2, 2.0, 2.8),
         (f'FICA {G("SALVO")} NA HORA.', 2, 3.26, 4.4), (f'TESTA {Y("7 DIAS GRÁTIS.")}', 2, 4.63, 6.3), (f'COMENTA {Y("APP.")}', 2, 6.58, 8.04)],
   lay=[('molha', pill('Molha', RP, '#fff'), 1, 1.55, 2.5), ('rasga', pill('Rasga', RP, '#fff'), 1, 2.55, 3.3), ('some', pill('Some', RP, '#fff'), 1, 3.34, 4.4),
        ('fim', card('Fim do mês', 'R$ ?', 'quanto sobrou?', RP, 950, 'rgba(255,107,94,.7)', 190), 1, 5.05, 7.5),
        ('p_frete', pill('Frete', YP), 2, .15, 1.2), ('p_die', pill('Diesel', YP), 2, 1.2, 1.95), ('p_dia', pill('Diária', YP), 2, 1.95, 2.9),
        ('salvo', pill('Salvo na hora', GP, '#0b2b1c', 960, 112), 2, 3.26, 4.5),
        ('p7', pill('7 dias grátis', YP), 2, 4.63, 6.5), ('pcm', pill('Comenta APP', YP, '#111', 940, 150), 2, 6.58, 8.04)],
   ev=[('whoosh', 1, 1.55), ('pop', 1, 2.55), ('pop', 1, 3.34), ('whoosh', 1, 5.05), ('whoosh', 2, .15), ('pop', 2, 1.2), ('pop', 2, 1.95), ('ding', 2, 3.3), ('whoosh', 2, 4.63), ('whoosh', 2, 6.58)]),
 'dia': dict(
   clips=[('dia1', 0.0, 7.55), ('dia2', 0.0, 8.04)],
   caps=[(f'FICOU {Y("2 DIAS PARADO")}', 1, .66, 1.9), (f'ESPERANDO {Y("DESCARGA?")}', 1, 1.9, 3.15), (f'ISSO É {G("DINHEIRO")}', 1, 3.42, 4.9), (f'PRA {G("RECEBER.")}', 1, 5.93, 7.4),
         (f'LANÇA A {Y("DIÁRIA")} NO APP', 2, .56, 1.9), ('E ELA SOMA', 2, 1.9, 2.5), (f'NO {G("SOBROU")} NA HORA.', 2, 2.5, 3.6),
         (f'TESTA {Y("7 DIAS GRÁTIS,")}', 2, 3.84, 5.2), (f'SEM {Y("CARTÃO.")}', 2, 5.2, 6.3), (f'COMENTA {Y("APP.")}', 2, 6.6, 8.04)],
   lay=[('parado', pill('2 dias parado', RP, '#fff', 960, 110), 1, .66, 3.2),
        ('diaria', card('Diária', '+ R$ 600', '2 dias parado × R$ 300', GP, 950, 'rgba(95,211,154,.8)', 180), 1, 3.42, 7.55),
        ('d2', pill('Diária + R$ 600', YP, '#111', 960, 100), 2, .56, 2.0),
        ('sobrou', card('Sobrou', 'R$ 4.120', 'com a diária de 2 dias', GP, 950, 'rgba(95,211,154,.8)', 180), 2, 2.0, 3.75),
        ('p7', pill('7 dias grátis', YP), 2, 3.84, 5.2), ('psc', pill('Sem cartão', '#f4f3ee'), 2, 5.2, 6.5), ('pcm', pill('Comenta APP', YP, '#111', 940, 150), 2, 6.6, 8.04)],
   ev=[('whoosh', 1, .66), ('whoosh', 1, 3.42), ('ding', 1, 3.5), ('whoosh', 2, .56), ('whoosh', 2, 2.0), ('ding', 2, 2.1), ('whoosh', 2, 3.84), ('pop', 2, 5.2), ('whoosh', 2, 6.6)]),
}[K]
CUT = [(a, b) for _, a, b in CFG['clips']]; dur = [b - a for a, b in CUT]
off = [0, dur[0]]; TALK = sum(dur); TOT = round(TALK + END, 2)
def g(c, t): return round(off[c - 1] + t - CUT[c - 1][0], 2)

def base():
    ins = []; fc = []
    for i, (n, a, b) in enumerate(CFG['clips']):
        ins += ['-i', str(here / f'fontes/{n}.mp4'), '-i', str(here / f'fontes/voz_{n}.mp3')]
        fc.append(f'[{2*i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:-2:flags=lanczos,crop=1080:1920:0:50,setsar=1,fps={FPS},eq=contrast=1.04:saturation=1.05,unsharp=5:5:0.6[v{i}]')
        fc.append(f'[{2*i+1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100,pan=mono|c0=c0[a{i}]')
    fc += ['[v0][v1]concat=n=2:v=1:a=0[v]', '[a0][a1]concat=n=2:v=0:a=1[a]']
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', str(OUT / 'base.mp4'),
                    '-map', '[a]', '-c:a', 'pcm_s16le', str(OUT / 'voz.wav')], check=True)

CSS = """
@font-face{font-family:BC;font-weight:800;src:url(fonts/barlow-condensed-latin-800-normal.woff2)}
@font-face{font-family:B;font-weight:700;src:url(fonts/barlow-latin-700-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
.abs{position:absolute;left:0;width:1080px;text-align:center}
.cap{font:800 104px/1.02 BC;text-transform:uppercase;color:#f4f3ee;text-shadow:0 0 6px #000,0 4px 0 #000,0 -3px 0 #000,3px 0 0 #000,-3px 0 0 #000,0 6px 18px rgba(0,0,0,.7);padding:0 50px;letter-spacing:.5px}
.y{color:#f2b705}.g{color:#5fd39a}.r{color:#ff6b5e}
.card{position:absolute;left:90px;width:900px;background:rgba(22,24,27,.93);border-radius:34px;padding:34px 44px;border:3px solid rgba(242,183,5,.55);box-shadow:0 14px 40px rgba(0,0,0,.45)}
.lab{font:800 44px BC;letter-spacing:3px;color:#f2b705;text-transform:uppercase}
.big{font:800 168px/1 BC;color:#f4f3ee}
.sub{font:700 40px B;color:#d9d8d2;margin-top:8px}
.pill{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;border-radius:60px;padding:20px 56px;font:800 118px/1 BC;text-transform:uppercase;box-shadow:0 12px 36px rgba(0,0,0,.5);border:4px solid #000}
.ft{position:absolute;left:0;width:1080px;text-align:center;bottom:64px;font:700 34px B;color:rgba(244,243,238,.82);letter-spacing:3px;text-shadow:0 2px 8px #000;text-transform:uppercase}
"""
def page(body, bg='transparent'): return f'<html><head><meta charset="utf-8"><style>{CSS} html,body{{background:{bg}}}</style></head><body>{body}</body></html>'
FT = '<div class="ft">Números de exemplo</div>'
GRAD = '<div style="position:absolute;left:0;top:1180px;width:1080px;height:740px;background:linear-gradient(to bottom,rgba(0,0,0,0),rgba(0,0,0,.62))"></div>'

def layers():
    L = [('grad', GRAD, 0, TALK, 'transparent')]
    for n, h, c, a, b in CFG['lay']: L.append((n, h, g(c, a), g(c, b), 'transparent'))
    for i, (t, c, a, b) in enumerate(CFG['caps']): L.append((f'cap{i}', f'<div class="abs cap" style="top:1440px">{t}</div>', max(0, g(c, a) - .05), g(c, b) + .10, 'transparent'))
    L.append(('ft', FT, 0, TALK, 'transparent'))
    ic = (here / 'icon-512.png').as_uri()
    L.append(('end', f'<div style="position:absolute;inset:0;background:#16181b"></div><img src="{ic}" style="position:absolute;left:390px;top:330px;width:300px;height:300px;border-radius:64px"><div class="abs" style="top:690px;font:800 150px/1 BC;color:#f4f3ee">TESTE 7 DIAS</div><div class="abs" style="top:830px;font:800 190px/1 BC;color:#f2b705">GRÁTIS</div><div class="pill" style="top:1110px;background:#f2b705;color:#111;font-size:130px;padding:24px 70px">Comenta APP</div><div class="abs" style="top:1390px;font:700 54px B;color:#f4f3ee">Sem cartão · R$ 19,90 por mês</div>' + FT, TALK, TOT, '#16181b'))
    return L

def render_layers():
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for name, html, a, bb, bg in layers():
            f = here / f'_l_{K}_{name}.html'; f.write_text(page(html, 'transparent' if bg == 'transparent' else bg))
            pg.goto(f.as_uri()); pg.wait_for_timeout(250)
            png = OUT / f'{name}.png'; pg.screenshot(path=str(png), omit_background=(bg == 'transparent')); out.append((png, a, bb, name)); f.unlink()
        b.close()
    return out

def audio():
    N = int(SR * (TOT + 0.3)); rng = np.random.default_rng(5); t = np.arange(N) / SR
    def add(buf, s, t0, gn=1.0):
        i = int(t0 * SR); j = min(N, i + len(s))
        if 0 <= i < N: buf[i:j] += gn * s[:j - i]
    def lp(x, k=8): return np.convolve(x, np.ones(k) / k, 'same')
    def whoosh(d=.32): n = int(d * SR); return lp(rng.standard_normal(n), 6) * np.sin(np.pi * np.arange(n) / n) ** 2
    def pop(): tt = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (700 - 400 * tt / .12) * tt) * np.exp(-tt * 35)
    def ding(): tt = np.arange(int(1.0 * SR)) / SR; return (np.sin(2 * np.pi * 1318 * tt) + .5 * np.sin(2 * np.pi * 1975 * tt)) * np.exp(-tt * 5) / 1.5
    def thud(): tt = np.arange(int(.4 * SR)) / SR; return np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 8)
    fn = dict(whoosh=whoosh, pop=pop, ding=ding, thud=thud)
    ev = [(k, g(c, tt_)) for k, c, tt_ in CFG['ev']] + [('thud', TALK), ('ding', TALK + .1)]
    fx = np.zeros(N)
    for k, tt_ in ev: add(fx, fn[k](), tt_ - (0.12 if k == 'whoosh' else 0), {'whoosh': .5, 'pop': .5, 'ding': .45, 'thud': .8}[k])
    mus = np.zeros(N); beat = .6
    prog = [[196, 246.9, 293.7], [174.6, 220, 261.6], [164.8, 207.7, 246.9], [174.6, 220, 261.6]]; bass = [49, 43.65, 41.2, 43.65]
    for bt in range(int(TOT / beat) + 2):
        tb = bt * beat; ch = prog[(bt // 4) % 4]; kt = np.arange(int(.4 * SR)) / SR
        if bt % 2 == 0: add(mus, np.sin(2 * np.pi * (45 + 100 * np.exp(-kt / .03)) * kt) * np.exp(-kt / .14), tb, .5)
        for s in range(2):
            tt = np.arange(int(.3 * SR)) / SR; add(mus, np.sin(2 * np.pi * ch[(bt * 2 + s) % 3] * tt) * np.exp(-tt / .12), tb + s * beat / 2, .06)
        bb = np.arange(int(.5 * SR)) / SR; add(mus, np.sin(2 * np.pi * bass[(bt // 4) % 4] * bb) * np.exp(-bb / .3), tb, .2)
    mus *= np.where(t < TALK, 1.0, 1.6) * np.clip(np.minimum(t / 0.5, (TOT + 0.3 - t) / 0.8), 0, 1)
    def w(path, x):
        x = x / max(1e-9, np.abs(x).max()) * 0.9
        f = wave.open(path, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes()); f.close()
    w(str(OUT / 'mus.wav'), mus); w(str(OUT / 'fx.wav'), fx)

def compose(lays, out):
    ins = ['-i', str(OUT / 'base.mp4'), '-i', str(OUT / 'voz.wav'), '-i', str(OUT / 'mus.wav'), '-i', str(OUT / 'fx.wav')]
    chain = [f'[0:v]tpad=stop_mode=clone:stop_duration={END + 0.3},setsar=1[b]']; prev = 'b'
    for i, (png, a, bb, name) in enumerate(lays):
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', str(TOT), '-i', str(png)]
        chain.append(f'[{4+i}:v]format=rgba,fade=t=in:st={round(a,2)}:d=0.10:alpha=1[o{i}]')
        chain.append(f"[{prev}][o{i}]overlay=0:0:enable='between(t,{a},{bb})'[v{i}]"); prev = f'v{i}'
    af = ('[1:a]highpass=f=70,acompressor=threshold=0.05:ratio=3:attack=5:release=120,apad,asplit=2[vo][vo2];'
          '[2:a]volume=0.30,lowpass=f=4500[m];[m][vo]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[md];'
          f'[3:a]volume=0.40[fx];[vo2][md][fx]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5,atrim=0:{TOT}[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(chain) + ';' + af, '-map', f'[{prev}]', '-map', '[a]', '-t', str(TOT),
                    '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(out)], check=True)

if __name__ == '__main__':
    base(); lays = render_layers(); audio()
    (here / 'out').mkdir(exist_ok=True)
    compose(lays, here / 'out' / f'ugc-{K}.mp4'); print('ok', K, TOT)
