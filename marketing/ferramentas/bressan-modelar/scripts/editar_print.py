# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "pillow"]
# ///
"""Edita um print (conversa, depoimento, tela): recorta, apaga a legenda gravada por cima, tapa textos e escreve novos.
Uso: uv run editar_print.py <pasta> <edicao.json>
Formato do JSON (coordenadas em pixels do quadro RECORTADO, antes de ampliar):
{
 "entrada": "prints/q1.png", "recorte": [x0, y0, x1, y1], "saida": "prints/print1.png",
 "apagar_legenda": [[x0, y0, x1, y1]],                     <- área da legenda amarela/branca gravada por cima
 "edicoes": [
   {"tapar": [x0, y0, x1, y1], "cor": "auto"},             <- cobre um texto com a cor do fundo ("auto" pega a cor do canto)
   {"texto": "Ayer", "pos": [x, y], "tamanho": 16, "cor": [200, 200, 200], "ancora": "mm"},
   {"balao": ["linha 1", "linha 2"], "pos": [x, y], "tamanho": 21, "cor": [38, 38, 38], "direita": false}
 ]
}"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

K = 2                         # trabalha ampliado 2x pro texto novo sair nítido
SISTEMA = ['/System/Library/Fonts/HelveticaNeue.ttc', '/System/Library/Fonts/Helvetica.ttc',
           'C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']


def fnt(t, negrito=False):
    for f in SISTEMA:
        if Path(f).exists():
            try:
                if negrito and f.endswith('segoeui.ttf') and Path('C:/Windows/Fonts/segoeuib.ttf').exists(): f = 'C:/Windows/Fonts/segoeuib.ttf'
                return ImageFont.truetype(f, int(t * K), index=1 if (negrito and f.endswith('.ttc')) else 0)
            except Exception: pass
    return comum.fonte(t * K, 'Bold' if negrito else 'Medium')


def apaga_legenda(im, box):
    """espalha a cor dos vizinhos por dentro das letras da legenda e suaviza a área"""
    x0, y0, x1, y1 = [v * K for v in box]; a = np.asarray(im).astype(np.float32); r = a[y0:y1, x0:x1].copy()
    R, G, B = r[..., 0], r[..., 1], r[..., 2]
    m = ((R > 150) & (G > 130) & (B < 140)) | ((R > 200) & (G > 200) & (B > 200)) | ((R + G + B) < 90)
    for _ in range(4 * K): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    fix = r.copy(); fix[m] = np.nan
    with np.errstate(all='ignore'):
        for _ in range(400):
            vazio = np.isnan(fix[..., 0])
            if not vazio.any(): break
            p = np.pad(fix, ((1, 1), (1, 1), (0, 0)), mode='edge')
            med = np.nanmean(np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]), 0); fix[vazio] = med[vazio]
    a[y0:y1, x0:x1] = np.nan_to_num(fix); out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    out.paste(out.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(3 * K)), (x0, y0)); return out


pasta = Path(sys.argv[1]); E = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
im = Image.open(pasta / E['entrada']).convert('RGB')
if E.get('recorte'): im = im.crop(E['recorte'])
im = im.resize((im.width * K, im.height * K), Image.LANCZOS)
for box in E.get('apagar_legenda', []): im = apaga_legenda(im, box)
d = ImageDraw.Draw(im)
for e in E.get('edicoes', []):
    if 'tapar' in e:
        x0, y0, x1, y1 = e['tapar']; cor = e.get('cor', 'auto')
        if cor == 'auto': cor = im.getpixel((max(0, x0 * K - 3), y0 * K + 2))
        d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=tuple(cor))
    elif 'texto' in e:
        x, y = e['pos']; d.text((x * K, y * K), e['texto'], font=fnt(e.get('tamanho', 20), e.get('negrito')), fill=tuple(e.get('cor', [255, 255, 255])),
                                anchor=e.get('ancora', 'la'))
    elif 'balao' in e:
        tam = e.get('tamanho', 21); F = fnt(tam); x, y = e['pos']; pad = (13, 9)
        w = max(d.textlength(l, font=F) for l in e['balao']) / K + 2 * pad[0]; h = len(e['balao']) * tam * 1.25 + 2 * pad[1]
        if e.get('direita'): x -= w
        d.rounded_rectangle([x * K, y * K, (x + w) * K, (y + h) * K], e.get('raio', 18) * K, fill=tuple(e.get('cor', [38, 38, 38])))
        for j, l in enumerate(e['balao']):
            d.text(((x + pad[0]) * K, (y + pad[1] + j * tam * 1.25) * K), l, font=F, fill=tuple(e.get('cor_texto', [255, 255, 255])))
saida = pasta / E['saida']; saida.parent.mkdir(parents=True, exist_ok=True); im.save(saida)
print('salvo', saida)
