#!/bin/bash
# juntar.sh SAIDA comprimir                        : comprime cada bloco pronto e apaga o bruto, ate aparecer FIM
# (cada bloco sai com o numero exato de quadros e sem a trilha muda do Godot: senao a emenda desalinha)
# juntar.sh SAIDA final LEGENDA.ass MIX.wav "FILTRO DE VOLUME" SEGUNDOS FINAL.mp4 : legenda por bloco em paralelo, une sem recomprimir, poe o som
set -e; O=$1; export O M=$(cd $(dirname $0)/..; pwd)
if [ "$2" = comprimir ]; then while :; do f=$(ls $O/*.avi 2>/dev/null | head -1 || true); if [ -n "$f" ]; then q=$(python3 -c "import json;print(json.load(open('${f%.avi}.json'))['quadros']+1)"); ffmpeg -v error -y -threads 1 -i $f -an -vf "select='gte(n,2)',setpts=N/30/TB" -frames:v $q -r 30 -c:v libx264 -preset ultrafast -crf 14 -pix_fmt yuv420p ${f%.avi}.mp4; rm $f; elif [ -f $O/FIM ]; then exit 0; else sleep 1; fi; done; fi
export A=$3; mkdir -p $O/l
um(){ a=$((10#$1)); T=$(python3 -c "print($a/30)"); ffmpeg -v error -y -threads 1 -i $O/$1.mp4 -vf "setpts=N/30/TB+$T/TB,ass=$A:fontsdir=$M/fontes,setpts=N/30/TB" -r 30 -c:v libx264 -threads 1 -preset fast -crf 19 -profile:v high -pix_fmt yuv420p $O/l/$1.mp4; }
export -f um; ls $O/[0-9]*.mp4 | xargs -n1 basename -s .mp4 | xargs -P4 -I{} bash -c 'um {}'
ls $O/[0-9]*.mp4 | sed "s#$O/\(.*\)#file '$O/l/\1'#" > $O/lista.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/lista.txt -i $4 -map 0:v -map 1:a -c:v copy -af "$5" -ar 48000 -c:a aac -b:a 192k -metadata:s:a:0 language=por -movflags +faststart -t $6 $7
