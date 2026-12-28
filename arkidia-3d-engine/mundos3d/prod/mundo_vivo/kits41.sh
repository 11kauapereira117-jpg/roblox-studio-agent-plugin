# kits41.sh PASTA ["aula pecas"] : gera aula20.glb (sala com janelao aberto, no mundo "aula39") e gigantes41.glb (objetos gigantes) em PASTA; depois por "gigantes41" em `kits`
set -eu; A=$(cd "$(dirname "$0")"; pwd); export V35=$A/../../v35 FONTE24=$A/../../../fontes/FredokaForte.ttf FONTE25=$A/../../../fontes/FredokaForte.ttf; T=$(mktemp -d); mkdir -p "$1"; p=
for k in ${2:-aula pecas}; do ${ARKIDIA_FER:-/opt/arkidia}/blender/blender -b --factory-startup --python-exit-code 1 -P $A/kit_gigantes41.py -- $T $k >$T/$k.log 2>&1 & p="$p $!"; done
for i in $p; do wait $i || { grep -iE "error|line [0-9]" $T/*.log | tail -6; exit 1; }; done
for f in $T/*.glb $T/*.json; do [ -e $f ] || continue; cp --remove-destination $f "$1/"; done; rm -rf $T; echo "KITS 41 OK"
