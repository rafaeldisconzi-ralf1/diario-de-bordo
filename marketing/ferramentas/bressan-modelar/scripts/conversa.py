# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["pillow", "numpy"]
# ///
"""Desenha uma tela de celular com uma conversa (pra quando o anúncio original mostra mensagens trocadas).
Sem custo. Gera um PNG por etapa da conversa (a 1ª só com a 1ª mensagem, a 2ª com as duas, ...), pra usar em
"montagem.imagens" entrando cada uma na fala certa.

Uso: uv run conversa.py <pasta> <conversa.json>
conversa.json:
  {"nome": "chat", "mensagens": [{"lado": "eu", "texto": "Te extraño"},
                                 {"lado": "outro", "texto": "Hola, espero que estés bien..."}],
   "tamanho_letra": 46, "estilo": "whatsapp", "contato": "Andrea", "horas": ["21:12", "21:47"]}
"eu" = quem mandou, "outro" = a resposta. "estilo": "whatsapp" (padrão) ou "imessage" (balões azul e cinza). Sai em <pasta>/prints/<nome>_1.png, _2.png..."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
from PIL import Image, ImageDraw, ImageFont

SISTEMA = ['/System/Library/Fonts/HelveticaNeue.ttc', '/System/Library/Fonts/Helvetica.ttc',
           'C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']


def fnt(t):
    for f in SISTEMA:
        if Path(f).exists():
            try: return ImageFont.truetype(f, int(t))
            except Exception: pass
    return comum.fonte(t, 'Medium')


pasta = Path(sys.argv[1]); C = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
S = 2; LW, LH = 760 * S, 1500 * S; BORDA = 22 * S
F = fnt(C.get('tamanho_letra', 46) * S); ESP = int(F.size * 1.22)
CORES = {'eu': ((198, 228, 255), (20, 20, 20)), 'outro': ((214, 214, 219), (20, 20, 20))}


def quebra(d, texto, larg):
    linhas, cur = [], ''
    for w in texto.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=F) > larg and cur: linhas.append(cur); cur = w
        else: cur = t
    return linhas + [cur]


def check(d, x, y, cor):
    for dx in (0, 7 * S):
        d.line([(x + dx, y + 8 * S), (x + dx + 5 * S, y + 13 * S), (x + dx + 14 * S, y + 2 * S)], fill=cor, width=2 * S)


def tela_whatsapp(msgs):
    im = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, LW - 1, LH - 1), 110 * S, fill=(18, 18, 20))
    tela_m = Image.new('L', (LW, LH), 0); ImageDraw.Draw(tela_m).rounded_rectangle((BORDA, BORDA, LW - BORDA, LH - BORDA), 92 * S, fill=255)
    fundo = Image.new('RGBA', (LW, LH), (239, 234, 226, 255)); df = ImageDraw.Draw(fundo)
    for yy in range(0, LH, 46 * S):                                   # textura leve do papel de parede do WhatsApp
        for xx in range((yy // (46 * S)) % 2 * 23 * S, LW, 46 * S): df.ellipse((xx, yy, xx + 5 * S, yy + 5 * S), fill=(228, 221, 210, 255))
    TOPO = 250 * S
    df.rectangle((0, 0, LW, TOPO), fill=(255, 255, 255, 255)); df.line([(0, TOPO), (LW, TOPO)], fill=(222, 222, 222, 255), width=2 * S)
    fp, fn, fh = fnt(30 * S), fnt(40 * S), fnt(26 * S)
    df.text((95 * S, 72 * S), C.get('hora_celular', '21:48'), font=fp, fill=(20, 20, 20), anchor='lm')
    df.line([(70 * S, 170 * S), (88 * S, 152 * S), (70 * S, 170 * S), (88 * S, 188 * S)], fill=(20, 20, 20), width=5 * S)   # voltar
    df.ellipse((110 * S, 128 * S, 194 * S, 212 * S), fill=(201, 207, 212, 255))
    nome = C.get('contato', 'Contato'); df.text((152 * S, 170 * S), nome[:1].upper(), font=fn, fill='white', anchor='mm')
    df.text((215 * S, 152 * S), nome, font=fn, fill=(17, 27, 33), anchor='lm'); df.text((215 * S, 195 * S), C.get('status', 'en línea'), font=fh, fill=(102, 119, 129), anchor='lm')
    BAIXO = LH - 175 * S
    df.rounded_rectangle((60 * S, BAIXO, LW - 170 * S, BAIXO + 84 * S), 42 * S, fill=(255, 255, 255, 255))
    df.text((105 * S, BAIXO + 42 * S), C.get('placeholder', 'Mensaje'), font=fh, fill=(140, 150, 155), anchor='lm')
    df.ellipse((LW - 150 * S, BAIXO, LW - 66 * S, BAIXO + 84 * S), fill=(0, 168, 132, 255))
    mx, my = LW - 108 * S, BAIXO + 42 * S                              # microfone
    df.rounded_rectangle((mx - 9 * S, my - 22 * S, mx + 9 * S, my + 6 * S), 9 * S, fill='white')
    df.arc((mx - 16 * S, my - 12 * S, mx + 16 * S, my + 14 * S), 0, 180, fill='white', width=3 * S)
    df.line([(mx, my + 14 * S), (mx, my + 22 * S)], fill='white', width=3 * S)
    y = TOPO + 40 * S; larg_max = LW - 260 * S; horas = C.get('horas', [])
    for k, m in enumerate(msgs):
        eu = m.get('lado') == 'eu'; ls = quebra(df, m['texto'], larg_max - 50 * S); hora = horas[k] if k < len(horas) else '21:12'
        bw = max(max(df.textlength(l, font=F) for l in ls) + 50 * S, df.textlength(ls[-1], font=F) + 190 * S if len(ls) == 1 else 0)
        bh = len(ls) * ESP + 70 * S; x0 = LW - 70 * S - bw if eu else 70 * S
        df.rounded_rectangle((x0, y, x0 + bw, y + bh), 22 * S, fill=(217, 253, 211, 255) if eu else (255, 255, 255, 255))
        for j, l in enumerate(ls): df.text((x0 + 25 * S, y + 16 * S + j * ESP), l, font=F, fill=(17, 27, 33))
        hx = x0 + bw - (85 * S if eu else 25 * S); df.text((hx, y + bh - 14 * S), hora, font=fh, fill=(102, 119, 129), anchor='rb')
        if eu: check(df, x0 + bw - 66 * S, y + bh - 32 * S, (83, 189, 235))
        y += bh + 22 * S
    im.paste(fundo, (0, 0), tela_m); d = ImageDraw.Draw(im)
    d.rounded_rectangle((LW / 2 - 110 * S, BORDA + 18 * S, LW / 2 + 110 * S, BORDA + 66 * S), 24 * S, fill=(18, 18, 20))
    return im.resize((LW // S, LH // S), Image.LANCZOS)


def tela(msgs):
    if C.get('estilo', 'whatsapp') == 'whatsapp': return tela_whatsapp(msgs)
    im = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, LW - 1, LH - 1), 110 * S, fill=(18, 18, 20))                         # corpo
    d.rounded_rectangle((BORDA, BORDA, LW - BORDA, LH - BORDA), 92 * S, fill='white')              # tela
    d.rounded_rectangle((LW / 2 - 110 * S, BORDA + 18 * S, LW / 2 + 110 * S, BORDA + 66 * S), 24 * S, fill=(18, 18, 20))  # câmera
    y = 150 * S; x0 = 70 * S; larg_max = LW - 2 * x0 - 120 * S
    for m in msgs:
        fundo, cor = CORES.get(m.get('lado', 'outro'), CORES['outro'])
        ls = quebra(d, m['texto'], larg_max - 60 * S)
        bw = max(d.textlength(l, font=F) for l in ls) + 60 * S; bh = len(ls) * ESP + 44 * S
        d.rounded_rectangle((x0, y, x0 + bw, y + bh), 40 * S, fill=fundo)
        for k, l in enumerate(ls): d.text((x0 + 30 * S, y + 22 * S + k * ESP), l, font=F, fill=cor)
        y += bh + 34 * S
    return im.resize((LW // S, LH // S), Image.LANCZOS)


SAI = pasta / 'prints'; SAI.mkdir(exist_ok=True)
for k in range(1, len(C['mensagens']) + 1):
    f = SAI / f"{C.get('nome', 'conversa')}_{k}.png"; tela(C['mensagens'][:k]).save(f); print('salvo', f)
