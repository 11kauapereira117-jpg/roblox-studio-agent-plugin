#!/bin/bash
# confere.sh CENA.py q0 q1 passo : contato e atravessamento, em 4 frentes
cd "$(dirname "$0")"; T=$(mktemp -d); for j in 0 1 2 3; do /opt/arkidia/blender/blender -b -t 1 -P $1 -- confere "$(($2+j*$4))-$3:$((4*$4))" >$T/$j 2>&1 & done; wait
grep -hE "^CONF [0-9]" $T/* | sort -k2n; grep -hE "Error|TOTAL|line " $T/* | grep -v CUEW; rm -r $T
