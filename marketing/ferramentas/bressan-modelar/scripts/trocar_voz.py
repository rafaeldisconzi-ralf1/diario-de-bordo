# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["faster-whisper", "numpy"]
# ///
"""Opcional, depois do vídeo pronto: troca a voz da IA por uma voz clonada no ElevenLabs (Voice Changer).
A voz que nasce com o vídeo da IA muda um pouco de tom entre as cenas e às vezes não tem o jeito que a pessoa quer;
o Voice Changer refala tudo na voz clonada, no mesmo tempo (a boca continua batendo). Imagem, cortes e legenda não mudam.

Precisa de conta no ElevenLabs (plano com clonagem de voz) e da chave no config.env (chaves.py abre o arquivo).
Só clone a voz de quem autorizou (a própria pessoa, ou alguém que deu permissão).

Uso: uv run trocar_voz.py <pasta> <modo> <audio_da_voz.mp3> [--sim]
       a voz de referência: 30 s a 2 min de uma pessoa só falando (música de fundo sai sozinha).
       Clona a voz uma vez (fica guardada em <pasta>/voz_clonada/voz.json e na sua conta do ElevenLabs).
     uv run trocar_voz.py <pasta> <modo> --refazer-de <segundo> [--sim]
       refaz só do segundo indicado até o fim com a voz mais estável (quando uma palavra sai embolada).
Saída: final/final_<modo>_voz.mp4 (e leve_<modo>_voz.mp4). Ao final transcreve e mostra as palavras que mudaram.
Custo: créditos do ElevenLabs (~1.000 caracteres do plano por minuto de áudio). Nada na KIE."""
import difflib, json, os, sys, urllib.request, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

API = 'https://api.elevenlabs.io/v1'
argv = sys.argv[1:]
SIM = '--sim' in argv
REFAZER = float(argv[argv.index('--refazer-de') + 1]) if '--refazer-de' in argv else None
args = [a for i, a in enumerate(argv) if not a.startswith('--') and (i == 0 or argv[i - 1] != '--refazer-de')]
pasta, MODO = Path(args[0]), args[1]
REF = Path(args[2]) if len(args) > 2 else None
P = comum.projeto(pasta); M = P.get('montagem', {})
T = pasta / f'montagem_{MODO}'; V = pasta / 'voz_clonada'; V.mkdir(exist_ok=True); OUT = pasta / 'final'
if not (T / 'base.mov').exists(): sys.exit(f'Monte o vídeo primeiro (montar.py {pasta} {MODO}).')


def chave():
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not k and comum.CONFIG.exists():
        for linha in comum.CONFIG.read_text(encoding='utf-8').splitlines():
            if linha.strip().startswith('ELEVENLABS_API_KEY='): k = linha.split('=', 1)[1].strip().strip('"').strip("'")
    if not k or 'COLE_SUA' in k: sys.exit('Falta a chave do ElevenLabs. Rode o chaves.py (abre o arquivo pra colar a chave) e tente de novo.')
    return k


def eleven(caminho, campos, arquivos, saida=None):
    """POST multipart no ElevenLabs. Com saida grava o áudio; sem, devolve o JSON."""
    b = uuid.uuid4().hex; corpo = b''
    for n, v in campos.items(): corpo += f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    for n, f in arquivos.items():
        corpo += (f'--{b}\r\nContent-Disposition: form-data; name="{n}"; filename="{Path(f).name}"\r\n'
                  'Content-Type: application/octet-stream\r\n\r\n').encode() + Path(f).read_bytes() + b'\r\n'
    corpo += f'--{b}--\r\n'.encode()
    req = urllib.request.Request(API + caminho, data=corpo, headers={'xi-api-key': chave(), 'Content-Type': f'multipart/form-data; boundary={b}'})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            if saida: Path(saida).write_bytes(r.read()); return saida
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'O ElevenLabs recusou ({e.code}): {e.read().decode(errors="ignore")[:300]}')


def trocar(entrada, saida, estabilidade):
    vs = json.dumps({'stability': estabilidade, 'similarity_boost': 0.85, 'style': 0, 'use_speaker_boost': True})
    return eleven(f'/speech-to-speech/{voz_id}?output_format=mp3_44100_192', {'model_id': 'eleven_multilingual_sts_v2', 'voice_settings': vs,
                  'remove_background_noise': 'false'}, {'audio': entrada}, saida)


voz_ia = V / f'voz_ia_{MODO}.wav'
comum.run(['ffmpeg', '-v', 'error', '-y', '-i', T / 'base.mov', '-vn', '-ac', 1, '-ar', 44100, '-c:a', 'pcm_s16le', voz_ia])
D = comum.duracao(voz_ia)
trecho = D - REFAZER if REFAZER is not None else D
print(f'Áudio a converter: {trecho:.0f} s (~{trecho / 60 * 1000:.0f} caracteres do plano do ElevenLabs). Nada na KIE.')
if not SIM: sys.exit('Nada foi feito. Mostre isso pra pessoa e, com o ok dela, rode de novo com --sim.')

# 1. a voz clonada (uma vez por projeto)
cfg = V / 'voz.json'
if REF:
    limpo = V / 'referencia_limpa.mp3'
    print('Limpando a música/ruído da voz de referência...', flush=True)
    eleven('/audio-isolation', {}, {'audio': REF}, limpo)
    print('Clonando a voz...', flush=True)
    r = eleven('/voices/add', {'name': f'Voz {pasta.name}', 'remove_background_noise': 'false'}, {'files': limpo})
    comum.salvar_json({'voice_id': r['voice_id'], 'referencia': str(REF)}, cfg)
if not cfg.exists(): sys.exit('Passe o áudio da voz de referência (mp3/wav) pra clonar.')
voz_id = json.loads(cfg.read_text())['voice_id']

# 2. Voice Changer
nova = V / f'voz_nova_{MODO}.mp3'
if REFAZER is not None and not nova.exists(): sys.exit('Rode primeiro a troca completa (sem --refazer-de).')
if REFAZER is None:
    print('Trocando a voz (leva 1-2 min)...', flush=True)
    trocar(voz_ia, nova, 0.5)
else:   # corta num silêncio entre palavras antes do segundo pedido e refaz dali até o fim, mais estável
    W, _ = comum.transcrever(voz_ia, P.get('idioma'))
    gaps = [((a['e'] + b['s']) / 2, b['s'] - a['e']) for a, b in zip(W, W[1:]) if REFAZER - 4 <= b['s'] <= REFAZER + 0.3]
    corte = max(gaps, key=lambda g: g[1])[0] if gaps else REFAZER
    cauda = V / 'cauda_ia.wav'; cauda_nova = V / 'cauda_nova.mp3'
    comum.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{corte:.3f}', '-i', voz_ia, '-c:a', 'pcm_s16le', cauda])
    print(f'Refazendo a partir de {corte:.1f} s...', flush=True)
    trocar(cauda, cauda_nova, 0.65)
    junta = V / f'voz_nova_{MODO}_junta.wav'
    comum.run(['ffmpeg', '-v', 'error', '-y', '-i', nova, '-i', cauda_nova, '-filter_complex',
               f'[0:a]atrim=0:{corte + 0.02:.3f},asetpts=N/SR/TB[a];[1:a]asetpts=N/SR/TB[b];[a][b]acrossfade=d=0.04[o]',
               '-map', '[o]', '-c:a', 'pcm_s16le', junta])
    nova = junta

# 3. junta com a imagem e a trilha (mesma mistura do montar.py)
mudo = T / 'mudo.mp4'; TOTAL = comum.duracao(mudo); final = OUT / f'final_{MODO}_voz.mp4'
TR = M.get('trilha')
if TR:
    db = TR.get('abaixo_da_voz', 22)
    af = (f'[1:a]highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[voz];'
          f'[2:a]loudnorm=I={-14 - db}:TP=-9,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={max(0, TOTAL - 1.5):.2f}:d=1.5[mus];'
          f'[voz][mus]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]')
    comum.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', nova, '-stream_loop', '-1', '-i', pasta / TR['arquivo'], '-filter_complex', af,
               '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', TOTAL, '-movflags', '+faststart', final])
else:
    comum.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', nova, '-map', '0:v', '-map', '1:a', '-af', 'highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000',
               '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', TOTAL, '-movflags', '+faststart', final])
comum.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', 'scale=720:-2', '-c:v', 'libx264', '-crf', 26, '-preset', 'veryfast',
           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', OUT / f'leve_{MODO}_voz.mp4'])

# 4. confere: transcreve a voz da IA e a nova e mostra o que mudou (palavra embolada pelo Voice Changer)
print('Conferindo as palavras...', flush=True)
A, _ = comum.transcrever(voz_ia, P.get('idioma')); B, _ = comum.transcrever(nova, P.get('idioma'))
na = [comum.normalizar(w['w']) for w in A]; nb = [comum.normalizar(w['w']) for w in B]
dif = [(A[i1]['s'] if i1 < len(A) else D, ' '.join(w['w'] for w in A[i1:i2]), ' '.join(w['w'] for w in B[j1:j2]))
       for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, na, nb).get_opcodes() if op != 'equal']
print(f'\nPronto: {final}')
if dif:
    print('Palavras que a transcrição ouviu diferente (ouça esses pontos; pode ser só erro da transcrição):')
    for t, a, b in dif: print(f'  {int(t // 60):02d}:{t % 60:04.1f}  "{a}" -> "{b}"')
    print('Se uma palavra perto do fim saiu embolada: trocar_voz.py ... --refazer-de <segundo> --sim')
else:
    print('Todas as palavras batem com a voz da IA.')
