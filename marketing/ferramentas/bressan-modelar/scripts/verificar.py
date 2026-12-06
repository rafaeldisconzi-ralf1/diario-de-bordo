# /// script
# requires-python = ">=3.10,<3.13"
# ///
"""Confere se está tudo pronto: ffmpeg, chave da KIE e saldo. Uso: uv run verificar.py"""
import shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum
ok = True
for prog in ('ffmpeg', 'ffprobe'):
    if shutil.which(prog):
        print(f'[ok] {prog}:', subprocess.run([prog, '-version'], capture_output=True, text=True).stdout.split('\n')[0][:60])
    else:
        ok = False; print(f'[FALTA] {prog}. Mac: brew install ffmpeg | Windows: winget install Gyan.FFmpeg (depois feche e abra o terminal)')
try:
    comum.chave(); print('[ok] chave da KIE encontrada')
    s = comum.saldo()
    print(f'[ok] saldo na KIE: {s} créditos (~US$ {s * comum.CREDITO_USD:.2f})' if s is not None else '[aviso] não consegui ler o saldo (a chave pode estar errada)')
    if s is not None and s < 600: print('[aviso] um criativo de ~1 min 30 gasta uns 500-600 créditos: coloque mais créditos antes de gerar.')
except SystemExit as e:
    ok = False; print('[FALTA]', e)
el = next((l.split('=', 1)[1].strip() for l in (comum.CONFIG.read_text(encoding='utf-8').splitlines() if comum.CONFIG.exists() else [])
           if l.startswith('ELEVENLABS_API_KEY=')), '')
print('[ok] chave do ElevenLabs encontrada (troca de voz liberada)' if el and 'COLE_SUA' not in el else '[opcional] sem chave do ElevenLabs: tudo funciona, só não dá pra trocar a voz no fim')
print('\nTudo pronto!' if ok else '\nArrume o que está marcado como FALTA e rode de novo.')
