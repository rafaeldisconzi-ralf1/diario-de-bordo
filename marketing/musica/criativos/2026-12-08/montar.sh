#!/usr/bin/env bash
# Monta o vídeo 9:16 de um criativo: imagem parada com zoom lento + trecho de música com fade.
# Uso: ./montar.sh IMAGEM.png MUSICA.mp3 SAIDA.mp4 [INICIO_SEGUNDOS] [DURACAO_SEGUNDOS]
# Ex.:  ./montar.sh M01.png previa-m01.mp3 M01.mp4 25 15
# Para trocar a música: gere a prévia nova no funil, baixe o mp3 e rode de novo com o novo arquivo.
set -euo pipefail
IMG="$1"; MUS="$2"; OUT="$3"; INI="${4:-25}"; DUR="${5:-15}"
FPS=25
FRAMES=$(( DUR * FPS ))
FADE_OUT=$(awk "BEGIN{print $DUR-1.2}")
ffmpeg -y -v error \
  -loop 1 -framerate $FPS -i "$IMG" \
  -ss "$INI" -t "$DUR" -i "$MUS" \
  -filter_complex "[0:v]scale=2160:3840,zoompan=z='min(1+0.00013*on,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${FRAMES}:s=1080x1920:fps=${FPS},format=yuv420p[v];[1:a]afade=t=in:st=0:d=0.8,afade=t=out:st=${FADE_OUT}:d=1.2[a]" \
  -map "[v]" -map "[a]" -t "$DUR" \
  -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r $FPS \
  -c:a aac -b:a 160k -movflags +faststart "$OUT"
echo "ok: $OUT"
