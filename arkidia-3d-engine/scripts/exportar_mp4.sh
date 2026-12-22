#!/usr/bin/env bash
# Confere os 120 frames e exporta o MP4. Uso: exportar_mp4.sh /abs/frames /abs/video.mp4 [frames] [LxA] [filtro]
set -euo pipefail
frames=$1; mp4=$2; total=${3:-120}; tam=${4:-540x960}; filtro=${5:-null}
[[ $frames = /* && $mp4 = /* ]] || { echo "Use caminhos absolutos" >&2; exit 1; }
for ((i = 1; i <= total; i++)); do
  f=$(printf '%s/frame_%04d.png' "$frames" "$i")
  [[ -s $f ]] || { echo "Frame ausente ou vazio: $f" >&2; exit 1; }
done
qtd=$(find "$frames" -name 'frame_*.png' | wc -l)
[[ $qtd -eq $total ]] || { echo "Esperados $total frames, ha $qtd" >&2; exit 1; }
ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i "$frames/frame_%04d.png" -frames:v "$total" \
  -vf "$filtro" -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart "$mp4"
info=$(ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 "$mp4")
[[ $info = "${tam/x/,},24/1,$total" ]] || { echo "MP4 fora do padrao: $info" >&2; exit 1; }
echo "[ARKIDIA] MP4 ok: $info"
