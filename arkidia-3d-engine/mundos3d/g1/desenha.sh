#!/bin/bash
# desenha.sh CENA.py PASTA q0 q1 [escala] [amostras] : 4 frentes, pula os prontos
cd "$(dirname "$0")"; mkdir -p $2; a=$(date +%s)
for j in 0 1 2 3; do nice -n 5 /opt/arkidia/blender/blender -b --python-exit-code 1 -P $1 -- $2 "$(($3+j))-$4:4" ${5:-.6667} ${6:-5} >$2/l$j.log 2>&1 & done; wait
echo "DESENHO $(( $(date +%s)-a )) s"; grep -hE "Error|FILMOU" $2/l?.log | grep -v CUEW
