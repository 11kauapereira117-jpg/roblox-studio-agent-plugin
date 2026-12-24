#!/bin/bash
# desenhar.sh BIBLIOTECA SAIDA QUADROS [LARGURAxALTURA] [PROCESSOS] : dentro da caixa. Desenha em paralelo e deixa SAIDA/parte_N.avi (2 quadros de aquecimento no comeco de cada)
L=$1; O=$2; N=$3; T=${4:-1080x1920}; P=${5:-4}; A=$(cd "$(dirname "$0")"; pwd); G=${GODOT:-Godot}; mkdir -p $O; rm -f $O/parte_*; export LP_NUM_THREADS=$(( $(nproc) / P )); [ $LP_NUM_THREADS -lt 1 ] && export LP_NUM_THREADS=1
for i in $(seq 0 $((P-1))); do
 W=$O/p$i; rm -rf $W; cp -r $A/projeto $W; sed -i "s/viewport_width=720/viewport_width=${T%x*}/; s/viewport_height=1280/viewport_height=${T#*x}/" $W/project.godot
 xvfb-run -a $G --path $W --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $O/parte_$i.avi --fixed-fps 30 -- --lib $L --med $O/parte_$i.json --ini $((N*i/P)) --fim $((N*(i+1)/P-1)) > $O/parte_$i.log 2>&1 &
done
# vigia: erro de codigo gravaria ceu vazio para sempre; parar na hora
while [ -n "$(jobs -r)" ]; do grep -qs "SCRIPT ERROR\|Parse Error" $O/parte_*.log && { grep -h -A1 "SCRIPT ERROR" $O/parte_*.log | head -4; kill $(jobs -p); rm -f $O/parte_*.avi; exit 1; }; sleep .3; done
grep -h "SCRIPT ERROR\|Parse Error" $O/parte_*.log && exit 1; rm -rf $O/p[0-9]*; ls $O/parte_*.avi | wc -l
