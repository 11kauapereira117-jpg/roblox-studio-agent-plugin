# kits40.sh PASTA : gera rua24.glb + predios25.glb (rua do Teo com terreno vazio, no mundo "tardinha") e ceu40.glb (piscina gigante, onda) em PASTA; depois por "ceu40" em `kits`
set -eu; A=$(cd "$(dirname "$0")"; pwd); export V35=$A/../../v35 FONTE24=$A/../../../fontes/FredokaForte.ttf FONTE25=$A/../../../fontes/FredokaForte.ttf; T=$(mktemp -d); mkdir -p "$1"; p=
for k in ${2:-rua pecas}; do ${ARKIDIA_FER:-/opt/arkidia}/blender/blender -b --factory-startup --python-exit-code 1 -P $A/kit_ceu40.py -- $T $k >$T/$k.log 2>&1 & p="$p $!"; done
for i in $p; do wait $i || { grep -iE "error|line [0-9]" $T/*.log | tail -6; exit 1; }; done
for f in $T/*.glb; do cp --remove-destination $f "$1/"; done; rm -rf $T; echo "KITS 40 OK"
