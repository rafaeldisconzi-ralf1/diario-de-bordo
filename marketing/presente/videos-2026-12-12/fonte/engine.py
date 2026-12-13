import cv2, numpy as np, subprocess, re, math, os, random, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
GF = '/usr/share/fonts/truetype/google-fonts/'
def sh(c): subprocess.run(c, shell=True, check=True)
def font(name, size, var=None):
    f = ImageFont.truetype(GF + name, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
def ease_out_back(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def smooth(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- voice timing
def syll(w):
    n = len(re.findall(r'[aeiouáéíóúâêôãõà]+', w.lower()))
    return max(1, n) + (1.6 if w[-1] in '.?,:!' else 0)
def voice_segments(path):
    out = subprocess.run(f"ffmpeg -i {path} -af silencedetect=n=-33dB:d=0.12 -f null - 2>&1", shell=True, capture_output=True, text=True).stdout
    dur = float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {path}", shell=True, capture_output=True, text=True).stdout)
    st = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', out)]
    en = [float(x) for x in re.findall(r'silence_end: (-?[\d.]+)', out)]
    segs = []; cur = 0.0
    for s, e in zip(st, en + [dur] * len(st)):
        if s > cur + 0.03: segs.append((cur, max(s, cur)))
        cur = e
    if cur < dur - 0.05: segs.append((cur, dur))
    segs = [(a, b) for a, b in segs if b - a > 0.04]
    return segs, dur
def word_times(vo, spoken, groups):
    """groups: list of (display, nwords, sentence_idx). returns list of dict(word times) + group times"""
    segs, dur = voice_segments(vo)
    words = spoken.split()
    w = [syll(x) for x in words]
    tot = sum(b - a for a, b in segs); Wt = sum(w)
    def real(t):
        for a, b in segs:
            if t <= b - a: return a + t
            t -= b - a
        return segs[-1][1]
    cum = 0; wt = []
    for x in w:
        wt.append((real(cum / Wt * tot), real((cum + x) / Wt * tot))); cum += x
    assert sum(g[1] for g in groups) == len(words), (sum(g[1] for g in groups), len(words))
    out = []; i = 0
    for disp, n, si in groups:
        ws = wt[i:i + n]
        out.append(dict(text=disp, n=n, sent=si, t0=ws[0][0], t1=ws[-1][1], words=ws)); i += n
    return out, segs[-1][1], dur

# ---------------------------------------------------------------- source clips
class Clip:
    def __init__(self, path):
        self.path = path
        cap = cv2.VideoCapture(path)
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 24
        fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.imencode('.jpg', f, [cv2.IMWRITE_JPEG_QUALITY, 94])[1])
        cap.release()
        self.frames = fr; self.n = len(fr)
        d0 = cv2.imdecode(fr[0], 1); self.h, self.w = d0.shape[:2]
    def at(self, t):
        i = int(round(t * self.fps)); i = min(max(i, 0), self.n - 1)
        return cv2.imdecode(self.frames[i], 1)
_clips = {}
def clip(path):
    if path not in _clips:
        if len(_clips) > 8: _clips.pop(next(iter(_clips)))
        _clips[path] = Clip(path)
    return _clips[path]

# ---------------------------------------------------------------- grading
class Grade:
    def __init__(self, warm=0.0, contrast=1.08, sat=1.1, lift=(0, 0, 0), vig=0.35, grain=5, tint=None):
        x = np.arange(256) / 255.0
        y = 0.5 + (x - 0.5) * contrast; y = np.clip(y, 0, 1)
        y = y * 0.97 + 0.015
        self.lut = []
        gains = [1 - warm * 0.5, 1.0, 1 + warm]  # B,G,R
        for c in range(3):
            yy = np.clip(y * gains[c] + lift[c] / 255.0, 0, 1)
            self.lut.append((yy * 255).astype(np.uint8))
        self.lut = np.stack(self.lut, axis=1).reshape(256, 1, 3)
        self.sat = sat
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        m = 1 - vig * np.clip(d - 0.35, 0, 1) ** 1.6
        self.vig = np.repeat((np.clip(m, 0, 1) * 255).astype(np.uint8)[:, :, None], 3, axis=2)
        rng = np.random.RandomState(7)
        self.grain = [rng.randint(0, grain * 2 + 1, (H, W, 1), dtype=np.uint8).repeat(3, axis=2) for _ in range(6)]
        self.goff = np.full((H, W, 3), grain, np.uint8)
    def __call__(self, img, fi):
        img = cv2.LUT(img, self.lut)
        if abs(self.sat - 1) > 0.01:
            g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            g3 = cv2.merge([g, g, g])
            img = cv2.addWeighted(img, self.sat, g3, 1 - self.sat, 0)
        img = cv2.multiply(img, self.vig, scale=1 / 255.0)
        img = cv2.subtract(cv2.add(img, self.grain[fi % 6]), self.goff)
        return img

# ---------------------------------------------------------------- shots
class Shot:
    def __init__(self, src, ss, t0, t1, move='push', speed=1.0, zoom=0.14, pan=0.0, tr='whip', kind='clip', src2=None, ss2=0, label=None, bw=0.0, bright=1.0, flip=False):
        self.__dict__.update(locals()); del self.__dict__['self']
def render_clip_frame(sh, t, extra_zoom=1.0):
    c = clip(sh.src)
    d = max(0.001, sh.t1 - sh.t0)
    p = min(1, max(0, (t - sh.t0) / d))
    st = sh.ss + (t - sh.t0) * sh.speed
    fr = c.at(max(0, st))
    if sh.flip: fr = fr[:, ::-1]
    if sh.move == 'push': z = 1 + sh.zoom * smooth(p)
    elif sh.move == 'pull': z = 1 + sh.zoom * (1 - smooth(p))
    elif sh.move == 'punch': z = 1 + 0.07 * (1 - ease_out(min(1, (t - sh.t0) / 0.25))) + sh.zoom * p
    else: z = 1 + sh.zoom * 0.3
    z *= extra_zoom
    k = (W / c.w) * z
    k = max(k, H / c.h * z)
    dx = sh.pan * W * (p - 0.5)
    tx = W / 2 - k * c.w / 2 + dx; ty = H / 2 - k * c.h / 2
    M = np.float32([[k, 0, tx], [0, k, ty]])
    out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if sh.bw > 0:
        g = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY); g3 = cv2.merge([g, g, g])
        out = cv2.addWeighted(out, 1 - sh.bw, g3, sh.bw, 0)
    if sh.bright != 1.0: out = cv2.convertScaleAbs(out, alpha=sh.bright, beta=0)
    return out
def render_split(sh, t):
    # two clips stacked, each cropped to 1080x(H/2)
    outs = []
    for src, ss in ((sh.src, sh.ss), (sh.src2, sh.ss2)):
        c = clip(src)
        p = min(1, max(0, (t - sh.t0) / max(0.001, sh.t1 - sh.t0)))
        fr = c.at(max(0, ss + (t - sh.t0) * sh.speed))
        k = max(W / c.w, (H / 2) / c.h) * (1 + 0.08 * p)
        M = np.float32([[k, 0, W / 2 - k * c.w / 2], [0, k, H / 4 - k * c.h / 2]])
        outs.append(cv2.warpAffine(fr, M, (W, H // 2), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))
    img = np.vstack(outs)
    cv2.rectangle(img, (0, H // 2 - 4), (W, H // 2 + 4), (255, 255, 255), -1)
    return img
def render_image(sh, t):
    im = cv2.imread(sh.src)
    d = max(0.001, sh.t1 - sh.t0); p = min(1, max(0, (t - sh.t0) / d))
    z = 1 + sh.zoom * smooth(p)
    if sh.move == 'pull': z = 1 + sh.zoom * (1 - smooth(p))
    M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
_imgcache = {}
def shot_frame(sh, t, extra_zoom=1.0):
    if sh.kind == 'clip': return render_clip_frame(sh, t, extra_zoom)
    if sh.kind == 'split': return render_split(sh, t)
    if sh.kind == 'image':
        if sh.src not in _imgcache: _imgcache[sh.src] = cv2.imread(sh.src)
        im = _imgcache[sh.src]
        d = max(0.001, sh.t1 - sh.t0); p = min(1, max(0, (t - sh.t0) / d))
        z = (1 + sh.zoom * (smooth(p) if sh.move != 'pull' else 1 - smooth(p))) * extra_zoom
        M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
        return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)

def transition(a, b, p, kind):
    """a: outgoing frame, b: incoming frame, p 0..1"""
    if kind == 'whip':
        za = 1 + 0.35 * p * p; zb = 1.35 - 0.35 * smooth(p)
        def zoom(img, z):
            M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
            return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
        A = zoom(a, za); B = zoom(b, zb)
        s = int(3 + 40 * math.sin(math.pi * p)) | 1
        A = cv2.GaussianBlur(A, (1, s), 0); B = cv2.GaussianBlur(B, (1, s), 0)
        a_ = smooth((p - 0.3) / 0.4)
        out = cv2.addWeighted(A, 1 - a_, B, a_, 0)
        f = 0.35 * math.sin(math.pi * p)
        return cv2.addWeighted(out, 1 - f, np.full_like(out, 255), f, 0)
    if kind == 'dissolve':
        return cv2.addWeighted(a, 1 - smooth(p), b, smooth(p), 0)
    if kind == 'flash':
        f = math.sin(math.pi * p)
        base = a if p < 0.5 else b
        return cv2.addWeighted(base, 1 - 0.8 * f, np.full_like(base, 255), 0.8 * f, 0)
    if kind == 'glitch':
        base = a if p < 0.5 else b
        o = base.copy(); sh_ = int(28 * math.sin(math.pi * p))
        o[:, :, 2] = np.roll(base[:, :, 2], sh_, axis=1); o[:, :, 0] = np.roll(base[:, :, 0], -sh_, axis=1)
        y0 = int(H * (0.2 + 0.5 * p)); o[y0:y0 + 90] = np.roll(o[y0:y0 + 90], 60, axis=1)
        return o
    return b

# ---------------------------------------------------------------- text layers
_tl = {}
def text_layer(parts, fnt, stroke=8, shadow=True, maxw=960, gap=22, line_gap=10, align='center'):
    """parts: list of (text, (r,g,b), scale) -> RGBA image"""
    key = (tuple((p[0], p[1], p[2] if len(p) > 2 else 1) for p in parts), id(fnt), stroke, maxw)
    if key in _tl: return _tl[key]
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    items = []
    for p in parts:
        txt, col = p[0], p[1]; sc = p[2] if len(p) > 2 else 1.0
        f = fnt if sc == 1 else fnt.font_variant(size=int(fnt.size * sc))
        w = d0.textlength(txt, font=f); items.append((txt, col, f, w))
    lines = [[]]; cw = 0
    for it in items:
        if lines[-1] and cw + it[3] > maxw:
            lines.append([]); cw = 0
        lines[-1].append(it); cw += it[3] + gap
    lh = int(fnt.size * 1.18)
    pad = stroke + 24
    width = int(max(sum(i[3] for i in ln) + gap * (len(ln) - 1) for ln in lines)) + pad * 2
    height = lh * len(lines) + pad * 2
    im = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        lw = sum(i[3] for i in ln) + gap * (len(ln) - 1)
        x = (width - lw) / 2; y = pad + li * lh
        for txt, col, f, w in ln:
            d.text((x, y), txt, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
            x += w + gap
    if shadow:
        sh_ = Image.new('RGBA', im.size, (0, 0, 0, 0))
        a = im.split()[3].filter(ImageFilter.GaussianBlur(10))
        sh_.putalpha(a.point(lambda v: int(v * 0.6)))
        sh_ = Image.composite(Image.new('RGBA', im.size, (0, 0, 0, 255)), sh_, a.point(lambda v: int(v * 0.6)))
        sh_.putalpha(a.point(lambda v: int(v * 0.6)))
        base = Image.new('RGBA', im.size, (0, 0, 0, 0)); base.alpha_composite(sh_, (0, 6)); base.alpha_composite(im)
        im = base
    _tl[key] = im
    return im
def paste_center(canvas, layer, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale != 1.0 or rot:
        sz = (max(1, int(layer.width * scale)), max(1, int(layer.height * scale)))
        layer = layer.resize(sz, Image.BILINEAR)
        if rot: layer = layer.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1.0:
        a = layer.split()[3].point(lambda v: int(v * alpha)); layer = layer.copy(); layer.putalpha(a)
    canvas.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

# ---------------------------------------------------------------- overlays
class Captions:
    def __init__(self, groups, fnt, hi=(255, 214, 90), base=(255, 255, 255), y=1330, skip_sent=(), ydict=None, stroke=9, upper=True):
        self.g = groups; self.f = fnt; self.hi = hi; self.base = base; self.y = y; self.skip = set(skip_sent); self.ydict = ydict or {}; self.stroke = stroke
    def draw(self, cv, t):
        for k, g in enumerate(self.g):
            if g['sent'] in self.skip: continue
            nxt = self.g[k + 1]['t0'] if k + 1 < len(self.g) else g['t1'] + 0.3
            if k + 1 < len(self.g) and self.g[k + 1]['sent'] != g['sent']: nxt = min(nxt, g['t1'] + 0.35)
            a0, a1 = g['t0'] - 0.04, nxt - 0.045
            if not (a0 <= t < a1): continue
            ai = 0
            for i, (w0, w1) in enumerate(g['words']):
                if t >= w0: ai = i
            ws = g['text'].split()
            if len(ws) != g['n']: ws = [g['text']] * 1
            parts = []
            if len(ws) == len(g['words']):
                for i, w in enumerate(ws):
                    parts.append((w, self.hi if i == ai else self.base, 1.0))
            else:
                parts = [(g['text'], self.hi, 1.0)]
            layer = text_layer(parts, self.f, stroke=self.stroke)
            e = ease_out_back((t - a0) / 0.16)
            sc = 0.8 + 0.2 * e
            wp = g['words'][ai][0]
            sc *= 1 + 0.06 * max(0, 1 - (t - wp) / 0.12)
            y = self.ydict.get(g['sent'], self.y)
            paste_center(cv, layer, W / 2, y, sc, alpha=min(1, (t - a0) / 0.05))
class Pill:
    def __init__(self, text, t0, t1, fnt, y=230, bg=(255, 154, 168), fg=(42, 16, 32)):
        self.t = text; self.t0 = t0; self.t1 = t1; self.f = fnt; self.y = y; self.bg = bg; self.fg = fg
    def draw(self, cv, t):
        if not (self.t0 <= t < self.t1): return
        d0 = ImageDraw.Draw(Image.new('RGBA', (5, 5)))
        w = d0.textlength(self.t, font=self.f)
        pw, ph = int(w + 90), int(self.f.size * 1.9)
        im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=self.bg + (255,))
        d.text((pw / 2, ph / 2), self.t, font=self.f, fill=self.fg + (255,), anchor='mm')
        e_in = ease_out_back((t - self.t0) / 0.3); e_out = smooth((self.t1 - t) / 0.2)
        paste_center(cv, im, W / 2, self.y - 60 * (1 - e_in), 0.85 + 0.15 * e_in, alpha=min(1, e_out))
class Progress:
    def __init__(self, end, col=(255, 154, 168)): self.end = end; self.c = col
    def draw(self, cv, t):
        d = ImageDraw.Draw(cv)
        d.rectangle((0, 0, W, 10), fill=(255, 255, 255, 60))
        d.rectangle((0, 0, int(W * min(1, t / self.end)), 10), fill=self.c + (255,))
class Bullets:
    def __init__(self, items, fnt, y0=1250, col=(255, 255, 255), chk=(120, 235, 160), gap=118):
        self.items = items; self.f = fnt; self.y0 = y0; self.col = col; self.chk = chk; self.gap = gap
    def draw(self, cv, t):
        d0 = ImageDraw.Draw(cv)
        for i, (txt, ta, tb) in enumerate(self.items):
            if not (ta <= t < tb): continue
            e = ease_out_back((t - ta) / 0.3)
            w = d0.textlength(txt, font=self.f)
            bw, bh = int(w + 170), 100
            im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, bw - 1, bh - 1), 50, fill=(20, 14, 24, 215), outline=(255, 255, 255, 60), width=2)
            d.ellipse((14, 14, 86, 86), fill=self.chk + (255,))
            d.line([(32, 52), (46, 66), (70, 34)], fill=(20, 40, 28, 255), width=9, joint='curve')
            d.text((104, bh / 2), txt, font=self.f, fill=self.col + (255,), anchor='lm')
            paste_center(cv, im, W / 2 + (1 - e) * 160, self.y0 + i * self.gap, 0.9 + 0.1 * e, alpha=min(1, e * 1.5))
class Badge:
    def __init__(self, lines, t0, t1, fnt, x=820, y=520, bg=(255, 214, 90), fg=(40, 20, 10), rot=-8, d=330):
        self.l = lines; self.t0 = t0; self.t1 = t1; self.f = fnt; self.x = x; self.y = y; self.bg = bg; self.fg = fg; self.rot = rot; self.d = d
    def draw(self, cv, t):
        if not (self.t0 <= t < self.t1): return
        im = Image.new('RGBA', (self.d, self.d), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((0, 0, self.d - 1, self.d - 1), fill=self.bg + (255,))
        d.ellipse((10, 10, self.d - 11, self.d - 11), outline=self.fg + (255,), width=4)
        n = len(self.l)
        for i, (tx, sz) in enumerate(self.l):
            f = self.f.font_variant(size=sz)
            d.text((self.d / 2, self.d / 2 + (i - (n - 1) / 2) * (sz + 8)), tx, font=f, fill=self.fg + (255,), anchor='mm')
        e = ease_out_back((t - self.t0) / 0.4)
        pulse = 1 + 0.04 * math.sin((t - self.t0) * 6)
        paste_center(cv, im, self.x, self.y, e * pulse, rot=self.rot + 4 * math.sin((t - self.t0) * 4))
class BigText:
    """animated big words that pop in (for non-voice emphasis)"""
    def __init__(self, parts_t, fnt, y, hi, stroke=10):
        self.p = parts_t; self.f = fnt; self.y = y; self.hi = hi; self.s = stroke
    def draw(self, cv, t):
        for txt, ta, tb, col in self.p:
            if not (ta <= t < tb): continue
            e = ease_out_back((t - ta) / 0.25)
            layer = text_layer([(txt, col, 1.0)], self.f, stroke=self.s)
            paste_center(cv, layer, W / 2, self.y, 0.7 + 0.3 * e, alpha=min(1, smooth((tb - t) / 0.12)) * min(1, (t - ta) / 0.05))
class EndCard:
    def __init__(self, t0, t1, brand, head, sub, cta, fonts, pal):
        self.t0 = t0; self.t1 = t1; self.brand = brand; self.head = head; self.sub = sub; self.cta = cta; self.f = fonts; self.p = pal
        yy = np.linspace(0, 1, H)[:, None, None]
        c1 = np.array(pal['bg1'], np.float32); c2 = np.array(pal['bg2'], np.float32)
        self.bg = (c1 * (1 - yy) + c2 * yy) * np.ones((H, W, 3), np.float32)
        self.bg = self.bg.astype(np.uint8)[:, :, ::-1].copy()
        rng = random.Random(3); self.sp = [(rng.random() * W, rng.random() * H, rng.random() * 6.28, 0.5 + rng.random()) for _ in range(26)]
    def frame(self, t):
        return self.bg.copy()
    def draw(self, cv, t):
        if t < self.t0: return
        p = self.p; tt = t - self.t0
        d = ImageDraw.Draw(cv)
        for x, y, ph, s in self.sp:
            a = 0.5 + 0.5 * math.sin(tt * 2 + ph); r = 3 + 5 * a * s
            yy = (y - tt * 40 * s) % H
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=p['acc'] + (int(160 * a),))
        L = text_layer([(self.brand, p['acc'], 1.0)], self.f['brand'], stroke=0, shadow=False)
        paste_center(cv, L, W / 2, 330, 1.0, alpha=smooth(tt / 0.3))
        for i, ln in enumerate(self.head):
            e = ease_out_back((tt - 0.15 - i * 0.14) / 0.35)
            L = text_layer([(ln, p['fg'], 1.0)], self.f['head'], stroke=0, shadow=False)
            paste_center(cv, L, W / 2, 560 + i * 118 + (1 - e) * 70, 0.85 + 0.15 * e, alpha=min(1, e * 2))
        for i, ln in enumerate(self.sub):
            e = smooth((tt - 0.75 - i * 0.18) / 0.3)
            L = text_layer([(ln, p['acc'], 1.0)], self.f['sub'], stroke=0, shadow=False)
            paste_center(cv, L, W / 2, 1010 + i * 78 + (1 - e) * 30, 1.0, alpha=e)
        e = ease_out_back((tt - 1.0) / 0.4); pulse = 1 + 0.045 * math.sin(tt * 7)
        bw, bh = 700, 150
        im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, bw - 1, bh - 1), 75, fill=p['acc'] + (255,))
        dd.text((bw / 2, bh / 2 - 3), self.cta, font=self.f['cta'], fill=p['btn_fg'] + (255,), anchor='mm')
        paste_center(cv, im, W / 2, 1330, e * pulse)
        # animated pointer arrow
        ya = 1480 + 14 * math.sin(tt * 6)
        d.polygon([(W / 2 - 26, ya), (W / 2 + 26, ya), (W / 2, ya + 40)], fill=p['fg'] + (int(255 * smooth((tt - 1.3) / 0.3)),))

# ---------------------------------------------------------------- render
def render(shots, overlays, END, grade, out, endcard=None, trans_dur=0.2, fps=FPS, start=0, stop=None, stills=None):
    n = int(END * fps)
    # transition list
    tcs = []
    for i in range(len(shots) - 1):
        tcs.append((shots[i + 1].t0, shots[i + 1].tr))
    p = None if stills else subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {fps} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}",
                         shell=True, stdin=subprocess.PIPE)
    for fi in (range(n) if not stills else [int(x * fps) for x in stills]):
        t = fi / fps
        # find shot
        idx = 0
        for i, s in enumerate(shots):
            if s.t0 <= t + 1e-6: idx = i
        s = shots[idx]
        def base(sx, tt):
            if sx.kind == 'endcard': return endcard.frame(tt)
            return shot_frame(sx, tt)
        fr = None
        if idx + 1 < len(shots):
            tc = shots[idx + 1].t0; kind = shots[idx + 1].tr
            if kind and t > tc - trans_dur / 2:
                pr = (t - (tc - trans_dur / 2)) / trans_dur
                fr = transition(base(s, t), base(shots[idx + 1], t), pr, kind)
        if fr is None and idx > 0:
            tc = s.t0; kind = s.tr
            if kind and t < tc + trans_dur / 2:
                pr = (t - (tc - trans_dur / 2)) / trans_dur
                fr = transition(base(shots[idx - 1], t), base(s, t), pr, kind)
        if fr is None: fr = base(s, t)
        fr = grade(fr, fi)
        cv = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA')
        for ov in overlays: ov.draw(cv, t)
        if stills:
            cv.convert('RGB').save(f'{out}_{t:.1f}.png'); continue
        p.stdin.write(cv2.cvtColor(np.array(cv.convert('RGB')), cv2.COLOR_RGB2BGR).tobytes())
    if p: p.stdin.close(); p.wait()

# ---------------------------------------------------------------- sound design
SR = 44100
def _add(buf, t, snd, gain=1.0):
    s = int(t * SR)
    if s < 0 or s >= len(buf): return
    e = min(len(buf), s + len(snd)); buf[s:e] += snd[:e - s] * gain
def snd_whoosh(L=0.4, seed=0):
    from scipy.signal import butter, sosfilt
    rng = np.random.RandomState(seed); n = rng.randn(int(L * SR))
    t = np.linspace(0, 1, len(n))
    out = np.zeros_like(n)
    chunks = 24
    for i in range(chunks):
        a, b = int(i * len(n) / chunks), int((i + 1) * len(n) / chunks)
        fc = 300 + 5200 * (i / chunks)
        sos = butter(2, [fc * 0.7, min(fc * 1.4, 18000)], btype='band', fs=SR, output='sos')
        out[a:b] = sosfilt(sos, n[a:b])
    env = np.sin(np.pi * t) ** 1.5
    return out * env * 0.9
def snd_impact(L=0.9):
    t = np.arange(int(L * SR)) / SR
    f = 110 * np.exp(-t * 6) + 38
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 4.5)
    rng = np.random.RandomState(1); nz = rng.randn(len(t)) * np.exp(-t * 25) * 0.5
    return (body + nz) * 1.2
def snd_riser(L=1.4):
    rng = np.random.RandomState(2); n = rng.randn(int(L * SR)); t = np.linspace(0, 1, len(n))
    from scipy.signal import butter, sosfilt
    out = np.zeros_like(n); ch = 30
    for i in range(ch):
        a, b = int(i * len(n) / ch), int((i + 1) * len(n) / ch)
        fc = 400 + 7000 * (i / ch) ** 2
        sos = butter(2, [fc * 0.6, min(fc * 1.5, 18000)], btype='band', fs=SR, output='sos'); out[a:b] = sosfilt(sos, n[a:b])
    return out * (t ** 2.2) * 0.8
def snd_pop(f=900, L=0.18):
    t = np.arange(int(L * SR)) / SR
    return np.sin(2 * np.pi * f * t * (1 + 0.4 * np.exp(-t * 40))) * np.exp(-t * 22) * 0.7
def snd_ding(f=1320, L=0.7):
    t = np.arange(int(L * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 6) * 0.5
def sfx_track(END, events):
    buf = np.zeros(int(END * SR) + SR)
    for kind, t, g in events:
        if kind == 'whoosh': _add(buf, t - 0.18, snd_whoosh(seed=int(t * 10)), g)
        elif kind == 'impact': _add(buf, t, snd_impact(), g)
        elif kind == 'riser': _add(buf, t - 1.4, snd_riser(), g)
        elif kind == 'pop': _add(buf, t, snd_pop(), g)
        elif kind == 'ding': _add(buf, t, snd_ding(), g)
    buf = np.clip(buf, -1, 1)
    with wave.open('sfx_tmp.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((buf * 32767).astype(np.int16).tobytes())
    return 'sfx_tmp.wav'
def mix_audio(vo, music, mstart, mdur, sfx, END, out, mvol=0.34):
    sh(f"""ffmpeg -v error -y -i {vo} -i {music} -i {sfx} -filter_complex "
[0:a]aresample=44100,highpass=f=90,equalizer=f=3000:width_type=q:w=1.2:g=2.5,acompressor=threshold=-19dB:ratio=3.2:attack=5:release=90,volume=1.3,apad,asplit=2[v][v2];
[1:a]atrim={mstart}:{mstart + mdur},asetpts=PTS-STARTPTS,aloop=loop=4:size={int(mdur * SR)},atrim=0:{END},volume={mvol},afade=t=in:d=0.5,afade=t=out:st={END - 1.3}:d=1.3[m];
[m][v2]sidechaincompress=threshold=0.03:ratio=8:attack=10:release=300[md];
[2:a]volume=0.8[s];
[v][md][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{END},loudnorm=I=-14:TP=-1.5:LRA=8[a]" -map "[a]" -c:a pcm_s16le {out}""")
