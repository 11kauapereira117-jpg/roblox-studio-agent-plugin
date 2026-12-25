# folha.sh LIB SAIDA LARGxALT CENA.gd "ARGS" quadro,quadro... : quadros soltos em 4 processos (dentro da caixa, GODOT definido)
A=$(cd "$(dirname "$0")"; pwd); L=$1; O=$2; T=$3; C=$4; X=$5; mkdir -p $O; rm -f $O/q_*.png $O/l?.log; bash $A/monta.sh $O/proj $C >/dev/null 2>&1; sed -i "s/viewport_width=720/viewport_width=${T%x*}/; s/viewport_height=1280/viewport_height=${T#*x}/" $O/proj/project.godot
IFS=, read -ra Q <<< "$6"
for i in 0 1 2 3; do G=(); for ((j=i;j<${#Q[@]};j+=4)); do G+=(${Q[j]}); done; [ ${#G[@]} = 0 ] && continue; ( W=$O/w$i; rm -rf "${W:?}"; cp -r $O/proj $W; g=$(IFS=,; echo "${G[*]}"); u=${G[-1]}
LP_NUM_THREADS=1 timeout ${LIM:-100} xvfb-run -a $GODOT --path $W --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $W/f.png --fixed-fps 30 -- --lib $L --med $O/m$i.json $X --lista "$g,$u" > $O/l$i.log 2>&1
k=2; for q in ${G[@]}; do mv $W/$(printf f%08d.png $k) $O/q_$(printf %04d $q).png 2>/dev/null; k=$((k+1)); done; rm -rf "${W:?}" ) & done
while [ -n "$(jobs -r)" ]; do grep -qs "Parse Error\|SCRIPT ERROR" $O/l?.log && { sleep .5; pkill -P $$ ; pkill Godot; break; }; sleep .4; done; wait 2>/dev/null
grep -hs -A2 "SCRIPT ERROR\|Parse Error\|SHADER ERR\|MAO LONGE" $O/l?.log | sort | uniq -c | sort -rn | head -${ERR:-14}
