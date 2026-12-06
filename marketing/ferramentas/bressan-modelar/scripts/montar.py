# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["faster-whisper", "numpy", "pillow"]
# ///
"""Passo 6: monta o anúncio no estilo do original (sem custo). Tudo é configurado no "montagem" e "brolls" do projeto.json.
  - corta as pausas de cada cena (nenhum silêncio >= 0,25 s) e alterna o zoom a cada corte
  - gancho opcional em tela dividida (b-roll em cima, pessoa embaixo)
  - b-rolls nas mesmas falas do original, legenda, cronômetro, textos (preço), prints/imagens e chamada final
Uso: uv run montar.py <pasta> <gerado|original>
  gerado   = b-rolls feitos por IA (pasta brolls/)
  original = b-rolls recortados do próprio anúncio de referência (só pra estudo/teste)
Sai em <pasta>/final/: final_<modo>.mp4 e leve_<modo>.mp4 (versão leve pra mandar no celular)."""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

pasta, MODO = Path(sys.argv[1]), sys.argv[2]
P = comum.projeto(pasta); M = P.get('montagem', {})
T = pasta / f'montagem_{MODO}'; T.mkdir(exist_ok=True); OUT = pasta / 'final'; OUT.mkdir(exist_ok=True)
ORIG = next(pasta.glob('original.*'), None)
W, H, FPS = 1080, 1920, 30
PAUSA = max(M.get('pausa_max', 0.25), 0.25)
FOLGA_ANTES, FOLGA_DEPOIS = M.get('folga_corte', [0.08, 0.14])   # respiro de cada lado do trecho: fim de palavra baixinho ("s", "e") não some
run, fonte = comum.run, comum.fonte


def fr(x): return round(round(x * FPS) / FPS, 4)       # tempo no quadro exato: a boca não escorrega


FALAS = json.loads((pasta / 'cenas' / 'cenas.json').read_text(encoding='utf-8')) if (pasta / 'cenas' / 'cenas.json').exists() else []


def pelo_roteiro(ws, fala):
    """a legenda usa a grafia do roteiro quando a transcrição ouviu parecido (ex.: "André" -> "Andrea", nome de marca)"""
    import difflib
    rot = fala.split(); a = [''.join(comum.normalizar(w['w'])) for w in ws]; b = [''.join(comum.normalizar(x)) for x in rot]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'replace' and i2 - i1 == j2 - j1:
            for i, j in zip(range(i1, i2), range(j1, j2)):
                if difflib.SequenceMatcher(None, a[i], b[j]).ratio() >= 0.6: ws[i]['w'] = rot[j]
    # a IA às vezes continua "falando" depois do roteiro (repete pedaços, inventa palavras): tudo depois da última
    # palavra do roteiro sai da cena
    fim = None                       # 1ª vez que as últimas palavras do roteiro aparecem (a repetição inventada vem depois)
    for k in (3, 2):
        cauda = b[-k:]
        # só procura perto do fim do roteiro: a cauda pode aparecer antes na mesma cena (ex.: o nome do produto dito duas vezes)
        ini = max(0, len(b) - k - 6)
        fim = next((i + k - 1 for i in range(ini, len(a) - k + 1) if a[i:i + k] == cauda), None)
        if fim is not None: break
    if fim is not None and fim < len(ws) - 1:
        print(f'  fala a mais depois do roteiro cortada ({len(ws) - 1 - fim} palavras)', flush=True)
        ws = ws[:fim + 1]
    return ws


def palavras(f):
    j = T / (Path(f).stem + '.json')
    if not j.exists(): comum.salvar_json(comum.transcrever(f, P.get('idioma'))[0], j)
    ws = json.loads(j.read_text(encoding='utf-8')); k = int(Path(f).stem[1:]) - 1
    if 0 <= k < len(FALAS):
        fala = FALAS[k]['fala'] if isinstance(FALAS[k], dict) else FALAS[k]
        ws = pelo_roteiro(ws, fala)
    return ws


# 1) corte: só os trechos com fala de cada cena. A transcrição marca o começo da palavra até 0,3 s antes da voz,
# então o ponto de corte é acertado pela onda do som (senão fica um silêncio antes de cada fala).
VEL = M.get('velocidade', 1.0)          # 1.1 = fala 10% mais rápida (mesmo tom de voz). "auto": só acelera fala lenta
segs, PAL, t, CORTES_BASE = [], [], 0.0, []
cenas = sorted((pasta / 'cenas').glob('c[0-9][0-9].mp4'))
if not cenas: sys.exit('Nenhuma cena em cenas/. Rode o cenas.py antes.')
print('Lendo as falas das cenas...', flush=True)


def trechos_de_voz(f, Wd, D):
    """onde tem voz de verdade, pela onda (volume a cada 10 ms). Silêncio maior que PAUSA sai, mesmo no meio da frase."""
    a = comum.audio_16k(f); n = len(a) // 160
    rms = np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1))
    rms = np.convolve(rms, np.ones(3) / 3, 'same')
    lim = max(0.005, float(np.percentile(rms, 90)) * 0.06)       # ~24 dB abaixo da fala: respiro e ruído contam como silêncio
    voz = rms > lim
    lo, hi = max(0, Wd[0]['s'] - 0.3), min(D, Wd[-1]['e'] + 0.5)  # nada antes da 1ª palavra nem depois da última
    tr, ini = [], None
    for k, v in enumerate(voz):
        t_ = k / 100
        if v and ini is None and lo <= t_ <= hi: ini = t_
        if ini is not None and (not v or t_ > hi):
            tr.append([ini, t_]); ini = None
    if ini is not None: tr.append([ini, min(hi, n / 100)])
    tr = [x for x in tr if x[1] - x[0] >= 0.06]                    # estalos soltos
    for w in Wd:                    # palavra dita baixinho nunca some (a transcrição às vezes estica a palavra por cima do silêncio:
        if not any(x0 < w['e'] and w['s'] < x1 for x0, x1 in tr): tr.append([w['s'], w['e']])   # só entra se não tiver voz nenhuma)
    tr.sort(); junta = []
    for x in tr:
        if junta and x[0] - junta[-1][1] < PAUSA: junta[-1][1] = max(junta[-1][1], x[1])
        else: junta.append(x)
    # nunca termina antes do fim da última palavra do trecho (a onda cai antes do fim da sílaba fraca)
    for k, x in enumerate(junta):
        fim_pal = max([w['e'] for w in Wd if x[0] - 0.05 < w['s'] < x[1]] or [x[1]])
        prox = junta[k + 1][0] if k + 1 < len(junta) else D
        x[1] = min(max(x[1], fim_pal + 0.04), prox - FOLGA_ANTES - FOLGA_DEPOIS)
    return [(max(0, x0 - FOLGA_ANTES), min(D, x1 + FOLGA_DEPOIS)) for x0, x1 in junta]


if VEL == 'auto':     # acelera só fala lenta: mira ~3,3 palavras/s (ritmo de Reels), nunca mais que 15%
    nw = sum(len(palavras(f)) for f in cenas); dur_fala = sum(palavras(f)[-1]['e'] - palavras(f)[0]['s'] for f in cenas if palavras(f))
    VEL = round(min(1.15, max(1.0, M.get('ritmo_alvo', 3.3) / (nw / max(dur_fala, 1)))), 3)
    print(f'  ritmo da fala: {nw / max(dur_fala, 1):.1f} palavras/s -> velocidade {VEL}x', flush=True)
for f in cenas:
    Wd = palavras(f); D = comum.duracao(f)
    if not Wd: continue
    x_ = FALAS[cenas.index(f)] if cenas.index(f) < len(FALAS) and isinstance(FALAS[cenas.index(f)], dict) else {}
    if x_.get('inteira'):      # cena com ação sem fala: entra inteira, sem corte de pausa
        # a ação costuma vir DEPOIS da última palavra (ela tira o fone): só corta no fim da fala se a IA falou a mais
        falou_a_mais = len(json.loads((T / (f.stem + '.json')).read_text(encoding='utf-8'))) > len(Wd)
        TR = [(0, min(D, Wd[-1]['e'] + FOLGA_DEPOIS) if falou_a_mais else D - 0.05)]
    else: TR = trechos_de_voz(f, Wd, D)
    dono = {}                                   # cada palavra fica no trecho de voz com que mais se sobrepõe
    for w in Wd:
        sob = [min(w['e'], x1) - max(w['s'], x0) for x0, x1 in TR]
        if max(sob) > -0.05: dono.setdefault(int(np.argmax(sob)), []).append(w)
    for k, (x0, x1) in enumerate(TR):
        ws = dono.get(k)
        if not ws: continue                     # som sem palavra (respiro, ruído): fora
        a = fr(x0); b = round(a + fr((x1 - a) / VEL) * VEL, 4)    # duração final em quadros inteiros: imagem e voz não escorregam
        segs.append((f, a, b)); CORTES_BASE.append(round(t, 4))
        for w in ws:
            s0 = min(max(0, w['s'] - a), b - a - 0.05); e0 = min(b - a, max(s0 + 0.05, w['e'] - a))
            PAL.append({'w': w['w'], 's': round(s0 / VEL + t, 3), 'e': round(e0 / VEL + t, 3)})
        t += (b - a) / VEL
TOTAL = round(t, 3)


def limpa(s): return ''.join(comum.normalizar(s))


def momento(ref, depois=0.0, fim=False):
    """{"palavra": "toca", "antes": 0.1} -> segundos no vídeo montado. {"seg": 12.5} = tempo fixo. 'fim' usa o fim da palavra."""
    if ref is None: return None
    if isinstance(ref, (int, float)): return float(ref)
    if 'seg' in ref: return float(ref['seg'])
    # palavra inteira ("toca" não pega "tocarla"); com * no fim aceita o começo da palavra ("conquist*")
    alvo = limpa(ref['palavra'].rstrip('*')); n = ref.get('ocorrencia', 1); prefixo = ref['palavra'].endswith('*')
    achou = [w for w in PAL if w['s'] >= depois and (limpa(w['w']).startswith(alvo) if prefixo else limpa(w['w']) == alvo)]
    if len(achou) < n:
        perto = ' '.join(w['w'] for w in PAL if w['s'] >= depois)[:200]
        sys.exit(f'Não achei a palavra "{ref["palavra"]}" depois de {depois:.1f} s. Fala a partir dali: {perto}')
    w = achou[n - 1]
    return round((w['e'] + ref.get('depois', 0.1)) if fim else (w['s'] - ref.get('antes', 0.1)), 3)


G = M.get('gancho')
FIM_GANCHO = momento(G['ate'], fim=True) if G else 0.0

# 2) gráficos
def anel(seg, inicio, R, esp, tam, saida):
    # tela sempre do tamanho do anel grande: se o tamanho da imagem mudar no meio da lista, o ffmpeg perde quadros
    # e o cronômetro corre mais rápido que o vídeo
    S = 4; im = Image.new('RGBA', ((2 * 150 + 40) * S,) * 2, (0, 0, 0, 0)); c = im.width // 2
    cores = [(64, 140, 255), (150, 80, 240), (240, 60, 140), (255, 140, 60)]
    n = max(1, int(360 * seg / inicio)); d = ImageDraw.Draw(im)
    for k in range(n):
        p = k / 359 * (len(cores) - 1); i = min(int(p), len(cores) - 2); u = p - i
        cor = tuple(int(cores[i][j] * (1 - u) + cores[i + 1][j] * u) for j in range(3))
        d.arc((c - R * S, c - R * S, c + R * S, c + R * S), -90 + k, -90 + k + 1.6, fill=cor, width=esp * S)
    F = fonte(tam * S, 'Bold'); s = f'{seg // 60}:{seg % 60:02d}'
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((c, c), s, font=F, anchor='mm', fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6 * S)))
    ImageDraw.Draw(im).text((c, c), s, font=F, anchor='mm', fill='white')
    im.resize((im.width // S, im.height // S), Image.LANCZOS).save(saida)


def lista_para_video(itens, saida):
    """[(png, duração)] -> vídeo com transparência. (Sobrepor a lista de imagens direto no filtro final fazia o
    ffmpeg descartar quadros da pessoa e a boca saía segundos fora do áudio; virando vídeo antes, não acontece.)"""
    lst = T / (saida.stem + '.txt')
    linhas = [x for p, d in itens for x in (f"file '{comum.caminho_concat(p)}'", f'duration {d:.4f}')]
    lst.write_text('\n'.join(linhas + [linhas[-2]]), encoding='utf-8')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', f'fps={FPS},format=argb,setpts=PTS-STARTPTS',
         '-t', TOTAL, '-c:v', 'qtrle', saida])
    if abs(comum.duracao(saida) - TOTAL) > 0.2:
        sys.exit(f'{saida.name} saiu com {comum.duracao(saida):.1f} s em vez de {TOTAL:.1f} s (imagens de tamanhos diferentes na lista?)')
    return saida


def caixa_texto(linhas, saida, tam=96, fundo=True):
    F = fonte(tam, 'Black'); d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    lw = max(d0.textlength(s, font=F) for s, _ in linhas); h = len(linhas) * int(tam * 1.12) + 50
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if fundo: d.rounded_rectangle(((W - lw) / 2 - 36, 6, (W + lw) / 2 + 36, h - 6), 28, fill=(0, 0, 0, 235))
    y = 25
    for s, cor in linhas:
        d.text((W / 2, y), s, font=F, anchor='ma', fill=tuple(cor) if isinstance(cor, list) else cor,
               stroke_width=0 if fundo else 6, stroke_fill='black'); y += int(tam * 1.12)
    im.save(saida)


def seta(saida):
    S = 4; r = 70 * S; im = Image.new('RGBA', (2 * r + 8, 2 * r + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 4
    d.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=(40, 190, 70), outline='white', width=6 * S)
    d.rectangle((c - 12 * S, c - 38 * S, c + 12 * S, c + 10 * S), fill='white')
    d.polygon([(c - 34 * S, c + 2 * S), (c + 34 * S, c + 2 * S), (c, c + 40 * S)], fill='white')
    im.resize((im.width // S, im.height // S), Image.LANCZOS).save(saida)


camadas = []          # (arquivo .mov/.png, x, y, inicio, fim)

CR = M.get('cronometro')
if CR:
    ini = int(CR.get('de', 60)); passo = TOTAL / ini; itens = []
    for k in range(ini + 1):
        seg = ini - k; grande = bool(G) and k * passo < FIM_GANCHO
        png = T / f'cron_{"g" if grande else "p"}_{seg:03d}.png'
        if not png.exists(): anel(seg, ini, 150 if grande else 70, 9 if grande else 5, 70 if grande else 34, png)
        itens.append((png, passo))
    camadas.append(('cron', lista_para_video(itens, T / 'cron.mov')))

LG = M.get('legenda')
if LG:
    F = fonte(LG.get('tamanho', 48), LG.get('peso', 'ExtraBold')); npal = LG.get('palavras', 3)
    l_ini = FIM_GANCHO if G else 0.0; l_fim = momento(LG.get('ate')) or TOTAL
    blocos, cur = [], []
    for w in PAL:
        cur.append(w)
        if len(cur) == npal or w['w'][-1:] in '.,?!': blocos.append(cur); cur = []
    if cur: blocos.append(cur)
    vazio = T / 'leg_vazio.png'
    Image.new('RGBA', (W, 160 + int(F.size * 1.18) * (LG.get('linhas', 1) - 1)), (0, 0, 0, 0)).save(vazio)
    itens, t0 = [], 0.0
    COR = tuple(LG.get('cor', [255, 222, 0])); DEST = LG.get('destaque'); LINHAS = LG.get('linhas', 1)

    def caixa(s): return s.lower() if LG.get('minuscula', True) else s.upper() if LG.get('maiuscula') else s

    CHAVE = LG.get('palavra_chave')        # cor da palavra mais forte do trecho (a mais longa), como nos anúncios americanos

    def desenha(bl, ativa, p, chave=-1):
        """um bloco da legenda; com "destaque" a palavra falada ganha uma caixa colorida (estilo karaokê)"""
        ws = [caixa(x['w'].strip(' .,')) for x in bl]
        por = -(-len(ws) // LINHAS); lin = [ws[k:k + por] for k in range(0, len(ws), por)]
        alt = int(F.size * 1.18); im = Image.new('RGBA', (W, 160 + alt * (LINHAS - 1)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        esp = d.textlength(' ', font=F); k = 0
        for j, ln in enumerate(lin):
            larg = sum(d.textlength(w, font=F) for w in ln) + esp * (len(ln) - 1); x = (W - larg) / 2; y = 80 + j * alt
            for w in ln:
                tw = d.textlength(w, font=F)
                if DEST and k == ativa:
                    d.rectangle((x - 8, y - F.size * 0.52, x + tw + 8, y + F.size * 0.5), fill=tuple(DEST))
                d.text((x, y), w, font=F, anchor='lm', fill=tuple(CHAVE) if k == chave else COR, stroke_width=LG.get('contorno', 4),
                       stroke_fill='black')
                x += tw + esp; k += 1
        im.save(p)

    for i, bl in enumerate(blocos):
        a = bl[0]['s']; b = blocos[i + 1][0]['s'] if i + 1 < len(blocos) else TOTAL
        if a > t0: itens.append((vazio, a - t0))
        if CHAVE and not DEST:
            longas = [k for k, w in enumerate(bl) if len(''.join(comum.normalizar(w['w']))) >= 5]
            ch = max(longas, key=lambda k: len(bl[k]['w'])) if longas else -1
            p = T / f'leg_{i:03d}.png'; desenha(bl, -1, p, ch); itens.append((p, b - a))
        elif DEST:
            for k, w in enumerate(bl):
                fim_w = bl[k + 1]['s'] if k + 1 < len(bl) else b
                p = T / f'leg_{i:03d}_{k}.png'; desenha(bl, k, p); itens.append((p, fim_w - max(w['s'], a) if k else fim_w - a))
        else:
            s = ' '.join(x['w'] for x in bl).strip(' .,'); s = caixa(s)
            im = Image.new('RGBA', (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            if LG.get('caixa'):
                tw = d.textlength(s, font=F); d.rounded_rectangle(((W - tw) / 2 - 24, 30, (W + tw) / 2 + 24, 130), 18, fill=tuple(LG['caixa']))
            d.text((W / 2, 80), s, font=F, anchor='mm', fill=COR, stroke_width=LG.get('contorno', 4), stroke_fill='black')
            p = T / f'leg_{i:03d}.png'; im.save(p); itens.append((p, b - a))
        t0 = b
    camadas.append(('leg', lista_para_video(itens, T / 'leg.mov'), l_ini, l_fim))

# 3) b-rolls
if MODO == 'original' and not ORIG: sys.exit('Modo original precisa do anúncio de referência na pasta (rode o analisar.py).')
CORTES = comum.cortes_de_cena(ORIG) if MODO == 'original' else []
BORRA = P.get('borrar_original', [])


def fim_da_cena(ini): return next((c for c in CORTES if c > ini + 0.3), 1e9) - 0.05


def pre_broll(b, d, metade, saida):
    """Recorta o b-roll na duração exata. No original, nunca passa do corte de cena seguinte (senão aparece o
    apresentador original): se faltar tempo, desacelera até 25% e segura o último quadro."""
    if MODO == 'original':
        o = b['original']; src, of = ORIG, float(o.get('inicio', 0))
        if o.get('varias_cenas'): tem = float(o['ate']) - of        # trecho com vários cortes seguidos SEM o apresentador (confira!)
        else: tem = min(fim_da_cena(of), float(o['ate'])) - of if 'ate' in o else fim_da_cena(of) - of
        borra = BORRA + o.get('borrar', [])
    else:
        # "arquivo": usa o vídeo de outro b-roll (ex.: a mesma reação em dois momentos); "a_partir": começa nesse segundo dele
        src, of = pasta / 'brolls' / f"{b.get('arquivo', b['nome'])}.mp4", float(b.get('a_partir', 0))
        tem = comum.duracao(src) - of; borra = []
    vel = min(d / tem, 1.25) if tem < d else 1.0
    if vel > 1: print(f"  b-roll {b['nome']}: tem {tem:.2f} s, precisa {d:.2f} s -> desacelera {vel:.2f}x", flush=True)
    v = (f'[0:v]trim={of:.3f}:{of + min(tem, d):.3f},setpts=(PTS-STARTPTS)*{vel:.4f},fps={FPS},'
         f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1')
    for k, (x, y, w, h) in enumerate(borra):
        v += f',split[a{k}][b{k}];[b{k}]crop={w}:{h}:{x}:{y},boxblur=30:4[c{k}];[a{k}][c{k}]overlay={x}:{y}'
    if metade:
        v += f',crop={W}:{H // 2}:0:0' if b.get('original', {}).get('metade_de_cima') and MODO == 'original' \
            else f',crop={W}:{H // 2}:0:(ih-{H // 2})*{b.get("enquadrar_y", 0.26)}'      # rosto no centro da metade de cima
    v += f',tpad=stop_mode=clone:stop_duration={d:.3f},trim=0:{d:.3f},format=yuv420p[o]'
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', v, '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', 16,
         '-preset', 'veryfast', '-t', f'{d:.3f}', saida])
    return saida


print('Recortando b-rolls...', flush=True)
gancho_broll, janelas, cobre = None, [], []
for b in P.get('brolls', []):
    if (MODO == 'original' and 'original' not in b) or (MODO == 'gerado' and not (pasta / 'brolls' / f"{b.get('arquivo', b['nome'])}.mp4").exists()):
        print(f"  (pulando b-roll {b['nome']}: não tem versão {MODO})"); continue
    if b.get('gancho'):
        if G: gancho_broll = pre_broll(b, FIM_GANCHO, True, T / f"br_{b['nome']}.mp4")
        continue
    a = momento(b['de']); z = momento(b['ate'], depois=a, fim=True)
    cobre.append(['broll', b, a, z])
for img in M.get('imagens', []):
    a = momento(img['de']); cobre.append(['img', img, a, momento(img['ate'], depois=a, fim=True)])
# telas em sequência grudam uma na outra: um buraco curto entre duas mostraria a pessoa por um instante (fica "piscando")
cobre.sort(key=lambda c: c[2])
# corte da fala (troca de zoom) a poucos quadros de uma tela: a tela começa/termina no próprio corte (senão pisca 1-3 quadros)
for c in cobre:
    for b_ in CORTES_BASE:
        if c[2] - 4 / FPS <= b_ < c[2]: c[2] = b_
        if c[3] < b_ <= c[3] + 4 / FPS: c[3] = b_
for c, prox in zip(cobre, cobre[1:]):
    if prox[2] - c[3] < M.get('colar_telas', 0.5): c[3] = prox[2]      # também corta a sobreposição
for c in cobre: c[2], c[3] = fr(c[2]), fr(c[3])     # trocas no quadro exato: entre dois quadros nenhuma tela aparece
for tipo, b, a, z in cobre:
    if tipo == 'broll': janelas.append((pre_broll(b, z - a + 2 / FPS, False, T / f"br_{b['nome']}.mp4"), a, z))   # 2 quadros a mais: sem buraco no fim
IMGS = [(img, a, z) for tipo, img, a, z in cobre if tipo == 'img']
if janelas:     # prévia de cada b-roll (uma linha por b-roll): confira se não aparece o apresentador original nem texto sobrando
    linhas = []
    for arq, a, z in janelas:
        lp = T / f'prev_{Path(arq).stem}.png'
        run(['ffmpeg', '-v', 'error', '-y', '-i', arq, '-vf', 'fps=4,scale=90:160,tile=16x1', '-frames:v', 1, lp]); linhas.append(lp)
    prev = Image.new('RGB', (1440, 160 * len(linhas)))
    for k, lp in enumerate(linhas): prev.paste(Image.open(lp), (0, 160 * k))
    prev.save(T / 'previa_brolls.jpg', quality=85)

# 4) base: a pessoa falando, sem pausas, zoom alternando. Cada pedaço num arquivo e depois emendados
# (com dezenas de entradas abertas ao mesmo tempo o ffmpeg trava esperando quadro).
print(f'Cortando {len(segs)} trechos de fala...', flush=True)
ZOOM = M.get('zoom_alternado', [1.0, 1.1]); EY = M.get('enquadramento_y', 0.3)
pedacos = []
for velho in T.glob('seg_*.mov'): velho.unlink()      # pedaços de uma montagem anterior não podem sobrar
# todo pedaço sai com o MESMO formato de áudio (mono, 48 kHz): se um pedaço for estéreo e outro mono, a emenda lê o
# áudio errado e a voz sai na metade da velocidade (uma oitava mais grave e embolada)
for k, (f, a, b) in enumerate(segs):
    z = ZOOM[k % len(ZOOM)]; w = int(W * z) // 2 * 2; h = int(H * z) // 2 * 2
    pk = T / f'seg_{k:03d}.mov'; pedacos.append(pk)
    run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-filter_complex',
         f'[0:v]trim={a:.4f}:{b:.4f},setpts=(PTS-STARTPTS)/{VEL},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,'
         f'crop={W}:{H}:(iw-{W})/2:(ih-{H})*{EY},setsar=1,format=yuv420p[v];'
         f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,atempo={VEL},aresample=48000,aformat=sample_fmts=s16:channel_layouts=mono,apad,'
         f'atrim=0:{(b - a) / VEL:.4f}[a]', '-ac', 1, '-ar', 48000, '-t', f'{(b - a) / VEL:.4f}', '-map', '[v]', '-map', '[a]',
         '-c:v', 'libx264', '-crf', 14, '-preset', 'veryfast', '-c:a', 'pcm_s16le', pk])
(T / 'segs.txt').write_text('\n'.join(f"file '{comum.caminho_concat(p)}'" for p in pedacos), encoding='utf-8')
BASE = T / 'base.mov'
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', T / 'segs.txt', '-c', 'copy', BASE])
GR = M.get('granulado', 5)
gr = f',noise=alls={GR}:allf=t' if GR else ''          # granulação leve: tira o "liso" de vídeo de IA

ent, fc = ['-i', BASE], [f'[0:v]fps={FPS},setpts=PTS-STARTPTS{gr}[s0]']
ult, n = 's0', 1


def sobrepor(arquivo, x, y, ini=None, fim=None, imagem=False, desloca=False):
    """adiciona uma camada por cima. imagem=True: png parado; desloca=True: o vídeo começa no instante ini."""
    global ult, n
    if imagem: ent.extend(['-loop', '1', '-t', TOTAL, '-i', arquivo])
    else: ent.extend(['-i', arquivo])
    pre = f'[{n}:v]fps={FPS},setpts=PTS-STARTPTS' + (f'+{ini:.3f}/TB' if desloca else '') + ',format=rgba'
    en = f":enable='between(t,{ini - 0.4 / FPS:.4f},{fim + 0.4 / FPS:.4f})'" if ini is not None and fim is not None else ''
    fc.append(f'{pre}[i{n}];[{ult}][i{n}]overlay={x}:{y}:eof_action=pass{en}[s{n}]'); ult = f's{n}'; n += 1


# gancho: pré-montado à parte (b-roll em cima, pessoa embaixo). Montá-lo dentro do filtro principal fazia o ffmpeg
# descartar quadros da base e a boca saía segundos fora do áudio.
if G and gancho_broll:
    run(['ffmpeg', '-v', 'error', '-y', '-i', gancho_broll, '-i', BASE, '-filter_complex',
         f'[0:v]fps={FPS},setpts=PTS-STARTPTS,setsar=1[t];[1:v]fps={FPS},trim=0:{FIM_GANCHO:.4f},setpts=PTS-STARTPTS,'
         f'crop={W}:{H // 2}:0:{int(H * G.get("rosto_y", 0.12))}{gr},setsar=1[e];[t][e]vstack,format=yuv420p[o]',
         '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', 16, '-preset', 'veryfast', '-t', f'{FIM_GANCHO:.4f}', T / 'gancho.mp4'])
    sobrepor(T / 'gancho.mp4', 0, 0)
for arq, a, z in janelas: sobrepor(arq, 0, 0, a, z, desloca=True)

for img, a, z in IMGS:                  # prints / depoimentos / telas: divididos igualmente na janela
    fs = img['arquivos']; passo = (z - a) / len(fs)
    for k, f in enumerate(fs):
        p = Image.open(pasta / f).convert('RGBA'); lw = img.get('largura', 820); p = p.resize((lw, int(p.height * lw / p.width)))
        c = Image.new('RGBA', (W, H), tuple(img.get('fundo', [17, 17, 17])) + (255,)); c.alpha_composite(p, ((W - p.width) // 2, (H - p.height) // 2))
        c.save(T / f'img_{k}_{Path(f).stem}.png')
        sobrepor(T / f'img_{k}_{Path(f).stem}.png', 0, 0, a + k * passo, a + (k + 1) * passo, imagem=True)

for c in camadas:
    if c[0] == 'cron':
        x = f"if(lt(t,{FIM_GANCHO:.3f}),(W-w)/2,{W - 190}-w/2)"; y = f"if(lt(t,{FIM_GANCHO:.3f}),{H // 2}-h/2,150-h/2)"
        sobrepor(c[1], f"'{x}'", f"'{y}'")
    else:
        sobrepor(c[1], 0, f"{LG.get('y', 1090)}-80", c[2], c[3])

for k, tx in enumerate(M.get('textos', [])):          # ex.: o preço grande na hora em que é falado
    a = momento(tx['de']); z = momento(tx['ate'], depois=a, fim=True) if tx.get('ate') else a + tx.get('dur', 1.8)
    caixa_texto([(tx['texto'], tx.get('cor', 'white'))], T / f'texto_{k}.png', tx.get('tamanho', 150), tx.get('fundo', False))
    sobrepor(T / f'texto_{k}.png', 0, tx.get('y', 880), a, z, imagem=True)

CTA = M.get('cta')
if CTA:
    a = momento(CTA['de']); caixa_texto(CTA['linhas'], T / 'cta.png', CTA.get('tamanho', 86))
    sobrepor(T / 'cta.png', 0, CTA.get('y', 830), a, TOTAL + 1, imagem=True)
    if CTA.get('seta', True):
        seta(T / 'seta.png'); sobrepor(T / 'seta.png', '(W-w)/2', f"'{CTA.get('y', 830) + 250}+10*sin(2*PI*2*t)'", a + 0.3, TOTAL + 1, imagem=True)

fc.append(f'[{ult}]format=yuv420p[v]')
(T / 'filtro.txt').write_text(';'.join(fc), encoding='utf-8')
final = OUT / f'final_{MODO}.mp4'; mudo = T / 'mudo.mp4'
print(f'Renderizando ({TOTAL:.1f} s)... leva alguns minutos.', flush=True)
# imagem e voz em passes separados: no filtro grande o ffmpeg chegou a perder pedaços do áudio
run(['ffmpeg', '-v', 'error', '-stats', '-y'] + ent + [comum.opcao_filtro_arquivo(), T / 'filtro.txt', '-map', '[v]', '-an', '-t', TOTAL,
     '-c:v', 'libx264', '-crf', 21, '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium', '-pix_fmt', 'yuv420p', mudo])
TR = M.get('trilha')        # música de fundo: {"arquivo": "musica/trilha_1.mp3", "abaixo_da_voz": 22}
if TR:
    mus = pasta / TR['arquivo']; db = TR.get('abaixo_da_voz', 22)
    af = (f'[1:a]highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[voz];'
          f'[2:a]loudnorm=I={-14 - db}:TP=-9,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={max(0, TOTAL - 1.5):.2f}:d=1.5[mus];'
          f'[voz][mus]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]')
    run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', BASE, '-stream_loop', '-1', '-i', mus, '-filter_complex', af,
         '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', TOTAL, '-movflags', '+faststart', final])
else:
    run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', BASE, '-map', '0:v', '-map', '1:a',
         '-af', 'highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', TOTAL, '-movflags', '+faststart', final])
run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', 'scale=720:-2', '-c:v', 'libx264', '-crf', 26, '-maxrate', '1.2M', '-bufsize', '2.4M',
     '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT / f'leve_{MODO}.mp4'])
comum.salvar_json({'total': TOTAL, 'gancho': FIM_GANCHO, 'brolls': [(str(a_), b_, c_) for a_, b_, c_ in janelas],
                   'imagens': [(a, z) for _, a, z in IMGS], 'cortes_base': CORTES_BASE},
                  T / 'janelas.json')
print('\nPronto:', final)
print('Agora rode a conferência: conferir.py', pasta, MODO)
