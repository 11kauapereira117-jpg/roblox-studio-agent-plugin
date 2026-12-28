# amostra.sh LIB SAIDA TESTE LxA COLxLIN ESCALA quadro... : folha com os quadros pedidos (dentro da caixa, 3 processos)
A=$(cd "$(dirname "$0")"; pwd); LIB=$1; O=$2; N=$3; T=$4; shift 6; export LP_NUM_THREADS=2; rm -rf $O; mkdir -p $O; L=($@)
for i in 0 1 2; do W=$O/w$i; mkdir -p $W; bash $A/monta.sh $W/p; q=""; for ((j=i;j<${#L[@]};j+=3)); do q="$q,${L[j]}"; done; [ -z "$q" ] && continue
sed -i "s/viewport_width=720/viewport_width=${T%x*}/; s/viewport_height=1280/viewport_height=${T#*x}/" $W/p/project.godot
xvfb-run -a $GODOT --path $W/p --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $W/v.avi --fixed-fps 30 -- --lib $LIB --med $W/m.json --teste $N --lista "${q#,}" $EXTRA > $W/log 2>&1 & done
while [ -n "$(jobs -r)" ]; do grep -qs "SCRIPT ERROR\|Parse Error\|SHADER ERROR" $O/w*/log && { sleep 1; grep -h -A3 "SCRIPT ERROR\|Parse Error\|SHADER ERROR" $O/w*/log | sort | uniq -c | sort -rn | head -24; kill $(jobs -p); exit 1; }; sleep .3; done; cat $O/w*/m.json | grep -o '"media":[0-9.]*\|"triangulos":[0-9]*' | tr '\n' ' '
