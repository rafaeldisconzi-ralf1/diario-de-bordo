# /// script
# requires-python = ">=3.10,<3.13"
# ///
"""Cena em que OUTRA pessoa fala de fora da câmera (ex.: a pergunta do entrevistador no gancho) e a pessoa do vídeo
só ouve. O vídeo da IA sempre põe a fala na boca de quem está na imagem; aqui a imagem sai sem fala (ela ouvindo,
pensativa) e a voz de fora é gerada à parte (ElevenLabs na KIE), depois as duas são juntadas na cena.

Uso: uv run voz_de_fora.py <pasta> <número_da_cena> [--voz Chris] [--so-voz] [--sem-eco] [--sim]
  --so-voz: refaz só a voz (reaproveita o vídeo dela ouvindo; ~1 crédito).
  A voz sai com eco de sala, mais baixa e abafada (alguém perguntando do mesmo cômodo, fora da cena); --sem-eco tira.
A fala é a da cena no cenas/cenas.json. A cena antiga fica guardada como cNN_antes.mp4.
Vozes: Sarah, Laura, Jessica, Alice, Lily, Matilda (mulher) | Liam, Chris, Brian, Daniel, Roger, George, Will (homem).
Custo: vídeo 6 s 720p ~27 créditos + voz ~1 crédito. Pergunta de entrevistador: prefira voz de homem se o original for."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

VOZES = {'Sarah': 'EXAVITQu4vr4xnSDxMaL', 'Laura': 'FGY2WhTYpPnrIDTdsKH5', 'Jessica': 'cgSgspJ2msm6clMCkdW9', 'Alice': 'Xb7hH8MSUJpSbSDYk0k2',
         'Lily': 'pFZP5JQG7iQjIQuC4Bku', 'Matilda': 'XrExE9yKIg1WjnnlVkGX', 'Liam': 'TX3LPaxmHKxFdv7VOQHJ', 'Chris': 'iP95p4xoKVk53GoZ742B',
         'Brian': 'nPczCjzI2devNBz1zQrb', 'Daniel': 'onwK4e9ZLuTAKqWW03F9', 'Roger': 'CwhRBWXzGAHq8TQ4Fs17', 'George': 'JBFqnCBsd6RMkjVDRZzb',
         'Will': 'bIHbv24MWmeRgasZH58o'}
argv = sys.argv[1:]
voz = argv[argv.index('--voz') + 1] if '--voz' in argv else 'Chris'
SO_VOZ = '--so-voz' in argv; ECO = '--sem-eco' not in argv
args = [a for a in argv if not a.startswith('--') and a != voz]
SIM = '--sim' in argv
pasta, n = Path(args[0]), int(args[1])
P = comum.projeto(pasta); C = pasta / 'cenas'
cenas = json.loads((C / 'cenas.json').read_text(encoding='utf-8')); x = cenas[n - 1]
fala = x['fala'] if isinstance(x, dict) else x
foto = pasta / ((x.get('foto') if isinstance(x, dict) else None) or P['foto'])
cen = (x.get('cenario') if isinstance(x, dict) else None) or P.get('cenario', 'the same background')
print(f'Cena {n}: voz de fora ({voz}) dizendo: {fala}')
comum.confirmar_gasto(1 if SO_VOZ else 28, SIM)

audio = comum.tarefa('elevenlabs/text-to-speech-multilingual-v2', {'text': fala, 'voice': VOZES.get(voz, voz), 'stability': 0.5,
                                                                   'similarity_boost': 0.75, 'speed': 1.0})[0]
comum.baixar(audio, C / f'c{n:02d}_voz.mp3')
mudo = C / f'c{n:02d}_ouvindo.mp4'
if not (SO_VOZ and mudo.exists()):
    pr = (f'Keep the exact same room and background as in the image: {cen}. Fixed camera, same framing and lighting. '
          'The person does NOT speak at all, mouth closed the whole time: listening to a question from someone off-camera, '
          'looking up and to the side, thinking, small natural head movement, then a slight nod as if about to answer. '
          'Realistic skin, no beauty filter. Silence, no speech, no music, no subtitles.')
    video = comum.tarefa('grok-imagine/image-to-video', {'image_urls': [comum.subir(foto)], 'prompt': pr, 'mode': 'normal', 'duration': '6',
                                                         'resolution': P.get('resolucao', '720p'), 'aspect_ratio': '9:16'})[0]
    comum.baixar(video, mudo)
alvo = C / f'c{n:02d}.mp4'
if alvo.exists() and not (C / f'c{n:02d}_antes.mp4').exists(): alvo.rename(C / f'c{n:02d}_antes.mp4')
D = comum.duracao(mudo)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mudo), '-i', str(C / f'c{n:02d}_voz.mp3'), '-filter_complex',
                f'[1:a]aresample=48000,' + ('highpass=f=180,lowpass=f=5500,aecho=0.85:0.75:45|95|160:0.35|0.22|0.12,volume=0.8,' if ECO else '')
                + f'adelay=400|400,apad,atrim=0:{D:.3f}[a]', '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', str(alvo)], check=True)
for j in pasta.glob(f'montagem_*/c{n:02d}.json'): j.unlink()      # a montagem transcreve de novo essa cena
print(f'\nPronto: {alvo.name} (pessoa ouvindo + voz de fora). Olhe se a boca ficou fechada e monte de novo.')
