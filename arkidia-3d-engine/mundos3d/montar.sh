#!/bin/bash
# montar.sh SAIDA QUADROS som.wav final.mp4 : junta as partes do desenhar.sh (tira os 2 quadros de aquecimento), confere e poe o som
set -e; O=$1; N=$2; P=$(ls $O/parte_*.avi | wc -l); E=""; F=""; C=""
for i in $(seq 0 $((P-1))); do q=$((N*(i+1)/P-N*i/P)); E="$E -i $O/parte_$i.avi"; F="$F[$i:v]select='gte(n,2)*lt(n,2+$q)',setpts=N/30/TB[v$i];"; C="$C[v$i]"; done
ffmpeg -v error -y $E -i $3 -filter_complex "$F${C}concat=n=$P,format=yuv420p[v]" -map "[v]" -map $P:a -r 30 -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 192k -movflags +faststart $4
q=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $4); [ "$q" = "$N" ] || { echo "ERRO: $q quadros, esperados $N"; exit 1; }; echo "OK $q quadros"
