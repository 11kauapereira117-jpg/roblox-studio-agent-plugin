#!/bin/bash
# monta.sh CENA.json PASTA_AMBIENTE PASTA_SAIDA [processos]: desenha em blocos de 24 quadros, em paralelo. Bloco pronto nao e refeito (retoma de onde parou).
C=$1; AMB=$2; O=$3; W=${4:-4}; P=$(cd "$(dirname "$0")" && pwd)/projeto; mkdir -p "$O"
[ -d "$P/.godot" ] || timeout 60 "$GODOT" --headless --path "$P" --import >/dev/null 2>&1
N=$(python3 -c "import json,sys;print(len(json.load(open(sys.argv[1]))['quadros']))" "$C")
bloco(){ a=$1; b=$((a+24)); [ $b -gt $N ] && b=$N; f=$(printf "$O/b%05d" $a); [ -f "$f.mp4" ] && return; mkdir -p "$f"
  LP_NUM_THREADS=1 xvfb-run -a "$GODOT" --path "$P" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 1920x1080 -- --cena "$C" --amb "$AMB" --ini $a --fim $b --saida "$f/%05d.png" >"$f.log" 2>&1
  [ $(ls "$f"/*.png 2>/dev/null | wc -l) = $((b-a)) ] || { echo "FALHOU $a"; tail -3 "$f.log"; return 1; }
  ffmpeg -v error -y -threads 1 -framerate 24 -start_number $a -i "$f/%05d.png" -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p "$f.tmp.mp4" </dev/null && mv "$f.tmp.mp4" "$f.mp4" && rm -r "$f"; }
export -f bloco; export C AMB O P N GODOT; T=$(date +%s); seq 0 24 $((N-1)) | xargs -P $W -I{} bash -c 'bloco {}'; ls "$O"/b*.mp4 | sed "s/.*/file '&'/" >"$O/lista.txt"; echo "BLOCOS $(wc -l <"$O/lista.txt") QUADROS $N TEMPO $(( $(date +%s)-T )) s"
