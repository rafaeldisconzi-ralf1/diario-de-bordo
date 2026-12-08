#!/usr/bin/env python3
"""Monta a imagem final 1080x1920 de um criativo da Canção da Estrada.

Uso: python3 criativo.py fundo.png saida.png M01
O fundo é a imagem SEM TEXTO gerada no ChatGPT. Os textos de cada criativo ficam em TEXTOS abaixo.
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GF = '/usr/share/fonts/truetype/google-fonts/'
ANTON = GF + 'ofl/anton/Anton-Regular.ttf'
MONT = GF + 'ofl/montserrat/Montserrat[wght].ttf'
POPB = GF + 'Poppins-Bold.ttf'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

AMARELO = (255, 196, 37)
BRANCO = (255, 255, 255)
VERMELHO = (200, 22, 30)
ESCURO = (25, 18, 12)

TEXTOS = {
    'M01': dict(l1='SUA HISTÓRIA', l2='NA ESTRADA', l3='VIROU MÚSICA',
                faixa='MÚSICA PERSONALIZADA PARA CAMINHONEIRO'),
    'M02': dict(l1='ELE RODA', l2='O BRASIL', l3='MANDE UMA MÚSICA PARA ELE',
                faixa='MÚSICA PERSONALIZADA PARA O PAI CAMINHONEIRO'),
    'M03': dict(l1='PARA QUEM', l2='ESPERA EM CASA', l3='E PARA QUEM ESTÁ NA ESTRADA',
                faixa='MÚSICA PERSONALIZADA PARA CAMINHONEIRO'),
}

W, H = 1080, 1920


def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def fit(draw, text, path, max_w, start, wght=None):
    s = start
    while s > 10:
        f = font(path, s, wght)
        if draw.textlength(text, font=f) <= max_w:
            return f
        s -= 2
    return font(path, 10, wght)


def gradient(img, y0, y1, a0, a1):
    """Escurece de y0 a y1 indo da opacidade a0 para a1."""
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0 - 1))
        d.line([(0, y), (W, y)], fill=(10, 6, 2, int(a0 + (a1 - a0) * t)))
    return Image.alpha_composite(img, ov)


def text_shadow(img, xy, text, f, fill, anchor='mm', blur=8, off=4, stroke=0, stroke_fill=None):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + off, xy[1] + off), text, font=f, fill=(0, 0, 0, 200), anchor=anchor,
                            stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    img = Image.alpha_composite(img, sh)
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke,
                             stroke_fill=stroke_fill)
    return img


def notas(img, pts):
    d = ImageDraw.Draw(img)
    for (x, y, s, ch, a) in pts:
        d.text((x, y), ch, font=font(DEJAVU, s), fill=(255, 220, 120, a), anchor='mm')
    return img


def main(bg_path, out_path, cid):
    t = TEXTOS[cid]
    bg = Image.open(bg_path).convert('RGB')
    sc = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
    x0, y0 = (bg.width - W) // 2, (bg.height - H) // 2
    img = bg.crop((x0, y0, x0 + W, y0 + H)).convert('RGBA')

    img = gradient(img, 0, 640, 200, 0)
    img = gradient(img, 1300, H, 0, 235)

    # ---- topo: título em 2 cores
    d = ImageDraw.Draw(img)
    f1 = fit(d, t['l1'], ANTON, 900, 150)
    img = text_shadow(img, (W // 2, 140), t['l1'], f1, BRANCO)
    f2 = fit(d, t['l2'], ANTON, 960, 170)
    img = text_shadow(img, (W // 2, 300), t['l2'], f2, AMARELO)
    f3 = fit(d, t['l3'], ANTON, 940, 110)
    img = text_shadow(img, (W // 2, 445), t['l3'], f3, BRANCO)

    # faixa vermelha inclinada de leve
    ff = fit(d, t['faixa'], MONT, 880, 40, 800)
    tw = d.textlength(t['faixa'], font=ff)
    band = Image.new('RGBA', (int(tw) + 90, 84), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle([0, 0, band.width - 1, band.height - 1], radius=14, fill=VERMELHO + (240,))
    bd.text((band.width // 2, band.height // 2), t['faixa'], font=ff, fill=BRANCO, anchor='mm')
    band = band.rotate(1.5, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(band, ((W - band.width) // 2, 535))

    pts = [(60, 700, 50, '♫', 170), (1015, 720, 56, '♪', 170)]
    if ImageDraw.Draw(img).textlength(t['l2'], font=f2) < 800:
        pts += [(90, 360, 70, '♪', 210), (995, 330, 80, '♫', 210)]
    img = notas(img, pts)

    # ---- base: selo de preço, prévia grátis e botão
    d = ImageDraw.Draw(img)
    # pílula "PRÉVIA GRÁTIS"
    fp = font(MONT, 46, 800)
    pill_txt = 'OUÇA A PRÉVIA GRÁTIS'
    pw = d.textlength(pill_txt, font=fp)
    px0, py0 = 60, 1500
    pill = [px0, py0, px0 + pw + 120, py0 + 96]
    d.rounded_rectangle(pill, radius=48, fill=(255, 255, 255, 245))
    d.ellipse([px0 + 14, py0 + 14, px0 + 82, py0 + 82], fill=VERMELHO)
    d.polygon([(px0 + 40, py0 + 31), (px0 + 40, py0 + 65), (px0 + 66, py0 + 48)], fill=BRANCO)
    d.text((px0 + 100, py0 + 48), pill_txt, font=fp, fill=ESCURO, anchor='lm')
    fs = font(MONT, 34, 600)
    d.text((px0 + 10, py0 + 135), 'Só paga se gostar.', font=fs, fill=BRANCO, anchor='lm')

    # selo redondo
    cx, cy, r = 880, 1420, 150
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - r + 8, cy - r + 12, cx + r + 8, cy + r + 12], fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VERMELHO, outline=AMARELO, width=8)
    d.text((cx, cy - 72), 'MÚSICA COMPLETA', font=font(MONT, 22, 800), fill=BRANCO, anchor='mm')
    fr, fn = font(ANTON, 44), font(ANTON, 96)
    wr, wn = d.textlength('R$', font=fr), d.textlength('14,90', font=fn)
    sx = cx - (wr + 8 + wn) / 2
    d.text((sx, cy + 30), 'R$', font=fr, fill=AMARELO, anchor='ls')
    d.text((sx + wr + 8, cy + 48), '14,90', font=fn, fill=BRANCO, anchor='ls')
    d.text((cx, cy + 92), 'PIX OU CARTÃO', font=font(MONT, 24, 800), fill=AMARELO, anchor='mm')

    # botão
    bx0, by0, bx1, by1 = 120, 1700, 960, 1830
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([bx0 + 6, by0 + 10, bx1 + 6, by1 + 10], radius=65, fill=(0, 0, 0, 180))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=65, fill=AMARELO)
    fb = font(ANTON, 84)
    fn2 = font(DEJAVU, 64)
    wt, wi = d.textlength('FAÇA A SUA', font=fb), d.textlength('♫', font=fn2)
    sx = (bx0 + bx1) / 2 - (wi + 24 + wt) / 2
    d.text((sx, (by0 + by1) // 2), '♫', font=fn2, fill=ESCURO, anchor='lm')
    d.text((sx + wi + 24, (by0 + by1) // 2 - 2), 'FAÇA A SUA', font=fb, fill=ESCURO, anchor='lm')

    img.convert('RGB').save(out_path, optimize=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
