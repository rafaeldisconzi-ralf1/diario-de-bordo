# /// script
# requires-python = ">=3.10"
# ///
"""Abre o arquivo das chaves (config/config.env) no editor de texto pra pessoa colar e salvar.
KIE obrigatória; ElevenLabs opcional (só pra trocar a voz no fim). As chaves ficam só no computador dela e nunca
passam pela conversa. Uso: uv run chaves.py"""
import os, shutil, subprocess, sys
from pathlib import Path
PASTA = Path(__file__).resolve().parent.parent / 'config'
CONFIG = PASTA / 'config.env'
if not CONFIG.exists(): shutil.copy(PASTA / 'config.env.exemplo', CONFIG)
if sys.platform == 'darwin': subprocess.run(['open', '-e', str(CONFIG)])
elif os.name == 'nt': subprocess.Popen(['notepad', str(CONFIG)])
else: subprocess.run(['xdg-open', str(CONFIG)])
print('Abri o arquivo das chaves:', CONFIG)
print('1. Troque COLE_SUA_CHAVE_AQUI da primeira linha pela chave da KIE (kie.ai -> API Key). Obrigatória.')
print('2. Se tiver ElevenLabs, troque também a da segunda linha (elevenlabs.io -> Developers -> API Keys). Opcional.')
print('3. Salve (Cmd+S no Mac, Ctrl+S no Windows), feche e avise o Claude.')
