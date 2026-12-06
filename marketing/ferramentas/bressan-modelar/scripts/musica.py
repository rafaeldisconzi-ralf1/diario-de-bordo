# /// script
# requires-python = ">=3.10,<3.13"
# ///
"""Gera a música de fundo (instrumental, sem letra) com a Suno na KIE. Música feita pra você: sem problema de
direito autoral de terceiros. Prefira descrever o clima do original (ex.: "soft emotional piano, light pads, slow").
Uso: uv run musica.py <pasta> "<estilo em inglês>" [--sim]
Sai em <pasta>/musica/trilha_1.mp3 e trilha_2.mp3 (2 versões). Escolha uma e ponha em "montagem.trilha".
Custo: ~12 créditos (US$ 0,06) por pedido."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

args = [a for a in sys.argv[1:] if not a.startswith('--')]
SIM = '--sim' in sys.argv
pasta, estilo = Path(args[0]), args[1]
SAI = pasta / 'musica'; SAI.mkdir(exist_ok=True)
comum.confirmar_gasto(12, SIM)
urls = comum.tarefa('ai-music-api/generate', {'custom_mode': True, 'instrumental': True, 'model': 'V6', 'title': 'Trilha',
                                               'style': f'{estilo}, instrumental background music for a talking video, '
                                                        'no vocals, steady, not distracting'})
for k, u in enumerate(urls[:2]): comum.baixar(u, SAI / f'trilha_{k + 1}.mp3')
print('\nOuça as duas e escolha. Depois: "montagem": {"trilha": {"arquivo": "musica/trilha_1.mp3"}}')
