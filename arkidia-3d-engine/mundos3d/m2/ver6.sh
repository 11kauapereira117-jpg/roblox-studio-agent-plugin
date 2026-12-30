#!/bin/bash
# ver6.sh CENA PASTA QUADROS [escala .45] [amostras 1]: folha rapida por lugar. QUADROS = "meio" (1 por plano), "tres" (3 por plano), "seis" ou lista ; BLOCOS="0 1 2" escolhe os lugares (cada um em ate 2 metades). Sai PASTA/folhaN.jpg
set -u; cd "$(dirname "$0")"; mkdir -p "$2"; export MODO=macio AMOSTRAS=${5:-1} QSM="$3"; B=${BLOCOS:-0 1 2 3 4 5 6 7 8 9 10 11 12 13}; D=${DIV:-1}
for b in $B; do for i in $(seq 0 $((D-1))); do echo "$b $i"; done; done | xargs -P 4 -L1 sh -c 'BL=$1 PARTE="$2 '$D'" QS=auto /opt/arkidia/blender/blender -b -t 1 --python-exit-code 1 -P anima3.py -- '"$1 $2"'/b$1 0 99999 1 '"${4:-.4}"' 1 >'"$2"'/l$1_$2.log 2>&1 || { echo "BLOCO $1"; grep -B3 -E "^[A-Za-z]*Error" '"$2"'/l$1_$2.log | tail -5 | cut -c1-300; }' _
for b in $B; do n=$(ls $2/b$b/*.png 2>/dev/null | wc -l); [ $n -gt 0 ] && montage $2/b$b/*.png -resize 300x -tile ${COL:-6}x -geometry +3+3 $2/folha$b.jpg; done; true
