#!/bin/bash
# faz6.sh CENA PASTA [escala .75 = 540x960] : desenha a cena feita em planos (Palco), um lugar por processo, 4 de cada vez; retoma de onde parou. BLOCOS="0 1" escolhe lugares ; DIV = partes por lugar
set -u; cd "$(dirname "$0")"; mkdir -p "$2"; export MODO=macio AMOSTRAS=${AMOSTRAS:-2} QSM=todos; D=${DIV:-4}
for b in ${BLOCOS:-0 1 2 3 4 5 6 7 8 9 10 11 12 13}; do for i in $(seq 0 $((D-1))); do echo "$b $i"; done; done | xargs -P 4 -L1 sh -c 'BL=$1 PARTE="$2 '$D'" QS=auto nice /opt/arkidia/blender/blender -b -t 1 --python-exit-code 1 -P anima3.py -- '"$1 $2"' 0 99999 1 '"${3:-.75}"' 1 >'"$2"'/l$1_$2.log 2>&1 || echo "FALHOU bloco $1 parte $2"' _
echo "PRONTO $(ls $2/[0-9]*.png | grep -v _ | wc -l) quadros"
