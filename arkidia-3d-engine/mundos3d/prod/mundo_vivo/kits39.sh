# kits39.sh PASTA [placas.json] : gera temporal39.glb e cidade39.glb (cenarios da tempestade) em PASTA; depois por "temporal39" / "cidade39" em `kits`
set -eu; A=$(cd "$(dirname "$0")"; pwd); export V35=$A/../../v35 FONTE24=$A/../../../fontes/FredokaForte.ttf FONTE25=$A/../../../fontes/FredokaForte.ttf; [ -n "${2:-}" ] && export PLACAS39=$2; T=$(mktemp -d); mkdir -p "$1"; p=
for k in tempestade cidade39; do ${ARKIDIA_FER:-/opt/arkidia}/blender/blender -b --factory-startup --python-exit-code 1 -P $A/kit_$k.py -- $T >$T/$k.log 2>&1 & p="$p $!"; done
for i in $p; do wait $i || { grep -iE "error|line [0-9]" $T/*.log | tail -5; exit 1; }; done
for n in temporal39 cidade39; do cp --remove-destination $T/$n.glb "$1/"; done; rm -rf $T; echo "KITS 39 OK"
