# /// script
# requires-python = ">=3.10"
# ///
"""Tira um quadro do anúncio original em tamanho cheio. Uso: uv run quadro.py <pasta> <segundo> <saida.png>"""
import subprocess, sys
from pathlib import Path
pasta = Path(sys.argv[1]); orig = next(pasta.glob('original.*'))
saida = pasta / sys.argv[3]; saida.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', sys.argv[2], '-i', str(orig), '-frames:v', '1', str(saida)], check=True)
print('salvo', saida)
