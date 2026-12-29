#!/bin/bash
# Final em 4 frentes, retoma de onde parou: M2=DADOS bash roda3.sh CENA PASTA QUADROS [ESCALA AMOSTRAS]  (deixar em segundo plano; no fim escreve ACABOU em PASTA/log.txt)
cd "$(dirname "$0")"; mkdir -p "$2"; S=$2; N=$3
seq 0 40 $((N-1)) | xargs -P4 -I{} bash -c 'f=$(({}+39)); [ $f -ge '$N' ] && f='$((N-1))'; QS="$(seq -s " " {} $f)" /opt/arkidia/blender/blender -b -t 1 --python-exit-code 1 -P anima3.py -- '"$1 $S 0 $N 1 ${4:-.75} ${5:-4}"' 2>&1 | grep -E "FILMOU|Error" | grep -v CUEW' > "$S/log.txt"; echo ACABOU >> "$S/log.txt"
