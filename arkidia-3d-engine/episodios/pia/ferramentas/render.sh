# render.sh SAIDA INI-FIM ... : blocos finais 1080x1920, 4 por vez (dentro da caixa)
export LUZ="curves=master='0/0.03 0.10/0.150 0.36/0.430 0.78/0.800 1/0.955':blue='0/0.02 0.5/0.505 1/0.985',eq=saturation=1.08"
export AQUI=$(cd "$(dirname "$0")"; pwd) O=$1 LP_NUM_THREADS=1; shift; mkdir -p $O
um(){ n=$(printf %04d $1); [ -s $O/$n.json ] && [ -s $O/$n.mp4 ] && return; W=$O/p$n; rm -rf "${W:?}"; bash $AQUI/monta.sh $W >/dev/null 2>&1; sed -i "s/viewport_width=720/viewport_width=1080/; s/viewport_height=1280/viewport_height=1920/" $W/project.godot
xvfb-run -a $GODOT --path $W --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $W/v.avi --fixed-fps 30 -- --lib ${LIB:-$S/v16/lib} --med $O/$n.json --ini $1 --fim $2 > $O/$n.log 2>&1
grep -q "SCRIPT ERROR" $O/$n.log && echo $n >> $O/ERRO; [ -s $O/$n.json ] && q=$(grep -o '"quadros":[0-9]*' $O/$n.json | cut -d: -f2) && ffmpeg -v error -y -i $W/v.avi -vf "select='gte(n,2)',setpts=N/30/TB,$LUZ,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -frames:v $((q+1)) -r 30 -an -c:v libx264 -preset fast -crf 17 -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $O/$n.mp4 && rm -rf "${W:?}"; }
export -f um; for r in "$@"; do echo "${r%-*} ${r#*-}"; done | xargs -P${NP:-4} -L1 bash -c 'um $0 $1'; touch $O/FIM_${NP:-4}_$$
