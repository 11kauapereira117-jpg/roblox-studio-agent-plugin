# render18.sh LIB CENAS.json SAIDA LARGxALT [NP] : corta o video em blocos nas trocas de plano, renderiza NP por vez e guarda um mp4 por bloco. Rodar de novo so refaz o que falta. (dentro da caixa, GODOT definido)
export AQUI=$(cd "$(dirname "$0")"; pwd) L=$1 C=$2 O=$3 T=$4 LP_NUM_THREADS=1; NP=${5:-4}; mkdir -p $O; rm -f $O/ERRO
export LUZ="curves=master='0/0.01 0.10/0.115 0.36/0.385 0.78/0.800 1/0.975',eq=saturation=1.06"
bash $AQUI/monta.sh $O/proj $AQUI/projeto/cena18.gd >/dev/null 2>&1; sed -i "s/viewport_width=720/viewport_width=${T%x*}/; s/viewport_height=1280/viewport_height=${T#*x}/" $O/proj/project.godot
um(){ n=$(printf %05d $1); [ -s $O/$n.mp4 ] && return; W=$O/p$n; rm -rf "${W:?}"; cp -r $O/proj $W
xvfb-run -a $GODOT --path $W --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $W/v.avi --fixed-fps 30 -- --lib $L --cenas $C --med $O/$n.json --ini $1 --fim $2 > $O/$n.log 2>&1
grep -q "SCRIPT ERROR" $O/$n.log && echo $n >> $O/ERRO; ffmpeg -v error -y -i $W/v.avi -vf "select='gte(n,2)',setpts=N/30/TB,$LUZ,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -frames:v $(($2-$1+1)) -r 30 -an -c:v libx264 -preset fast -crf 17 -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $W/ok.mp4 && mv $W/ok.mp4 $O/$n.mp4 && rm -rf "${W:?}"; }
export -f um
python3 - $C <<'P' | xargs -P$NP -L1 bash -c 'um $0 $1'
import json, sys, math
c = json.load(open(sys.argv[1])); t = [round(p["t"] * 30) for p in c["planos"]] + [round(c["dur"] * 30)]; B = []
for a, b in zip(t, t[1:]):
    n = max(1, math.ceil((b - a) / 48)); B += [(a + (b - a) * i // n, a + (b - a) * (i + 1) // n - 1) for i in range(n)]
for a, b in sorted(B, key=lambda q: q[0] - q[1]): print(a, b)                # maiores primeiro: as maquinas terminam juntas
P
