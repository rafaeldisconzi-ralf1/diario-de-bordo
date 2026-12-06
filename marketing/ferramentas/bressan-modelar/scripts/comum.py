"""Funções usadas por todos os scripts: chave da KIE, chamadas da API, ffmpeg, transcrição grátis e fonte."""
import json, mimetypes, os, re, shutil, subprocess, sys, time, urllib.request, uuid
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
FONTE = str(SKILL / 'assets' / 'fonts' / 'Montserrat.ttf')
CONFIG = SKILL / 'config' / 'config.env'
API = 'https://api.kie.ai/api/v1'
UPLOAD = 'https://kieai.redpandaai.co/api/file-stream-upload'
CREDITO_USD = 0.005          # 1 crédito da KIE ~ US$ 0,005 (pacote de 1000 créditos por US$ 5)


# ---------- chave ----------
def chave():
    """Lê a KIE_API_KEY da variável de ambiente ou do config/config.env da skill. Nunca imprime a chave."""
    k = os.environ.get('KIE_API_KEY', '').strip()
    if not k and CONFIG.exists():
        for linha in CONFIG.read_text(encoding='utf-8').splitlines():
            if linha.strip().startswith('KIE_API_KEY='):
                k = linha.split('=', 1)[1].strip().strip('"').strip("'")
    if not k or 'COLE_SUA_CHAVE' in k:
        sys.exit('Falta a chave da KIE. Rode o chaves.py (abre o arquivo pra colar a chave) e tente de novo.')
    return k


def _h(json_=True):
    h = {'Authorization': 'Bearer ' + chave(), 'User-Agent': 'Mozilla/5.0'}
    if json_: h['Content-Type'] = 'application/json'
    return h


# ---------- KIE ----------
def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=_h())
    return json.load(urllib.request.urlopen(req, timeout=120))


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=_h()), timeout=60))


def saldo():
    """Créditos restantes na conta da KIE (None se a API não responder)."""
    try:
        r = get(f'{API}/chat/credit')
        return r.get('data') if r.get('code') == 200 else None
    except Exception:
        return None


def subir(arquivo):
    """Sobe um arquivo local pra KIE e devolve a URL (as gerações precisam de URL)."""
    b = uuid.uuid4().hex; dados = Path(arquivo).read_bytes()
    corpo = (f'--{b}\r\nContent-Disposition: form-data; name="uploadPath"\r\n\r\nimages\r\n'
             f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{Path(arquivo).name}"\r\n'
             f'Content-Type: {mimetypes.guess_type(str(arquivo))[0] or "application/octet-stream"}\r\n\r\n').encode() + dados + f'\r\n--{b}--\r\n'.encode()
    h = _h(False); h['Content-Type'] = f'multipart/form-data; boundary={b}'
    return json.load(urllib.request.urlopen(urllib.request.Request(UPLOAD, data=corpo, headers=h), timeout=300))['data']['downloadUrl']


def criar(model, inp, tentativas=4):
    """Cria a tarefa. Se a KIE responder 'muitas tarefas' (429), espera e tenta de novo."""
    for t in range(tentativas):
        try:
            r = post(f'{API}/jobs/createTask', {'model': model, 'input': inp})
        except urllib.error.HTTPError as e:
            r = {'code': e.code, 'msg': str(e)}
        if r.get('code') == 200: return r['data']['taskId']
        if r.get('code') in (429, 500, 502, 503) and t < tentativas - 1:
            time.sleep(20 * (t + 1)); continue
        raise RuntimeError(f'KIE recusou a tarefa ({model}): {r.get("code")} {r.get("msg")}')


def esperar(tid, limite=1800):
    t0 = time.time()
    while time.time() - t0 < limite:
        try:
            d = get(f'{API}/jobs/recordInfo?taskId={tid}')['data']
        except Exception:
            time.sleep(10); continue
        if d['state'] == 'success':
            rj = json.loads(d.get('resultJson') or '{}')
            if rj.get('resultUrls'): return rj['resultUrls']
            faixas = (d.get('response') or rj).get('data') or []          # música (Suno): data.response.data[].audio_url
            return [x['audio_url'] for x in faixas if x.get('audio_url')]
        if d['state'] == 'fail': raise RuntimeError(f"a geração falhou: {d.get('failCode')} {d.get('failMsg')}")
        time.sleep(6)
    raise RuntimeError('a geração demorou demais (passou de 30 min)')


def tarefa(model, inp, tentativas=2):
    """Cria, espera e devolve as URLs do resultado. Tenta de novo uma vez se a geração falhar."""
    for t in range(tentativas):
        try:
            return esperar(criar(model, inp))
        except RuntimeError as e:
            if t == tentativas - 1: raise
            print('  tentando de novo:', e, flush=True)


def baixar(url, arquivo):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=600) as r, open(arquivo, 'wb') as f: shutil.copyfileobj(r, f)
    print('  salvo', Path(arquivo).name, flush=True)


# ---------- projeto ----------
def projeto(pasta):
    p = Path(pasta) / 'projeto.json'
    if not p.exists(): sys.exit(f'Não achei {p}. Copie o modelo referencias/projeto_exemplo.json pra pasta do projeto e preencha.')
    return json.loads(p.read_text(encoding='utf-8'))


def salvar_json(obj, arquivo):
    Path(arquivo).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding='utf-8')


def confirmar_gasto(creditos, sim):
    print(f'Custo estimado: ~{creditos:.0f} créditos (~US$ {creditos * CREDITO_USD:.2f}).', flush=True)
    s = saldo()
    if s is not None: print(f'Saldo na KIE: {s} créditos.', flush=True)
    if not sim:
        print('Nada foi gerado. Mostre o custo pra pessoa e, com o ok dela, rode de novo com --sim.')
        sys.exit(0)
    if s is not None and s < creditos: sys.exit('Saldo insuficiente na KIE. Coloque créditos e rode de novo.')


# ---------- ffmpeg ----------
def run(cmd):
    subprocess.run([str(x) for x in cmd], check=True)


def duracao(f):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def dur_stream(f, s):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', f'{s}:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', str(f)],
                         capture_output=True, text=True).stdout.strip()
    return float(out) if out and out != 'N/A' else duracao(f)


def opcao_filtro_arquivo():
    """ffmpeg 7+ lê o filtro de arquivo com -/filter_complex; versões antigas usam -filter_complex_script."""
    v = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout
    m = re.search(r'version n?(\d+)', v)
    return '-/filter_complex' if m and int(m.group(1)) >= 7 else '-filter_complex_script'


def caminho_concat(p):
    """Caminho dentro de lista do ffmpeg (concat): barras normais e aspa simples escapada, funciona no Windows e no Mac."""
    return Path(p).resolve().as_posix().replace("'", "'\\''")


def cortes_de_cena(video, limiar=0.25):
    """Instantes (s) em que a imagem troca de cena."""
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(video), '-vf', f"select='gt(scene,{limiar})',showinfo", '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='ignore').stderr
    return sorted(float(x) for x in re.findall(r'pts_time:([0-9.]+)', r))


# ---------- transcrição (grátis, roda no computador) ----------
_MODELO = None


def audio_16k(arquivo):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(arquivo), '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def transcrever(arquivo, idioma=None, prompt=None):
    """Palavras com tempo: [{'w','s','e'}]. Usa o Whisper 'small' local (sem custo). idioma=None detecta sozinho."""
    global _MODELO
    from faster_whisper import WhisperModel
    if _MODELO is None: _MODELO = WhisperModel('small', device='cpu', compute_type='int8')
    seg, info = _MODELO.transcribe(audio_16k(arquivo), language=idioma, word_timestamps=True, initial_prompt=prompt)
    pal = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in seg for w in s.words]
    return pal, info.language


def normalizar(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s.lower())
    return ''.join(c for c in s if c.isalnum() or c == ' ').split()


# ---------- fonte ----------
def fonte(tam, peso='ExtraBold'):
    from PIL import ImageFont
    f = ImageFont.truetype(FONTE, int(tam))
    try: f.set_variation_by_name(peso)       # a Montserrat é variável: sem isso sai fininha
    except Exception: pass
    return f
