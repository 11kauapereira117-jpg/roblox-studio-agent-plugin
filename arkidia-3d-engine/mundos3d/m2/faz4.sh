#!/bin/bash
# faz4.sh previa  CENA PASTA "quadros"      folha unica em PASTA/f.jpg (rapida)
# faz4.sh confere CENA DURACAO              ninguem atravessa + pe no piso, todos os quadros
# faz4.sh final   CENA PASTA SAIDA.mp4 DURACAO [VOZ.wav]   desenho em 4 frentes (retoma de onde parou; plano corrigido = apagar so os quadros dele) + som e legenda
# MODO: macio (padrao desde o PACOTE 6: 540x960, desfoque, contorno quente, 12 amostras; AMOSTRAS=n muda), rapido (opcao 2 aprovada em 30/12/2026: 540x960 sem borrao, ~29 a 34 min por minuto) ou antigo (720x1280 com borrao, ~66 min): MODO=antigo ./faz4.sh final ...
set -u; cd "$(dirname "$0")"; : "${M2:?rodar antes: ./instala.sh PASTA e export M2=PASTA}"; B="/opt/arkidia/blender/blender -b -t 1 --python-exit-code 1"; PY=/opt/arkidia/py/bin/python; Q=$1; C=$2; export MODO=${MODO:-macio}; case $MODO in rapido|macio) ES=.75;; antigo) ES=1;; *) echo 'MODO: macio, rapido ou antigo'; exit 1;; esac
case $Q in
previa) mkdir -p "$3"; A=($4); for j in 0 1 2 3; do q=""; for ((k=j;k<${#A[@]};k+=4)); do q="$q ${A[k]}"; done; [ -n "$q" ] && { QS="$q" $B -P anima3.py -- $C "$3" 0 99999 1 .45 1 >"$3/l$j.log" 2>&1 || grep Error "$3/l$j.log" | tail -2; } & done; wait
 $PY - "$3" <<'P'
import sys, glob, numpy as np, cor2; from PIL import Image, ImageDraw
A = sorted(glob.glob(sys.argv[1] + "/0*.png")); n = min(8, max(1, len(A))); w = min(300, 1960 // n); h = w * 16 // 9; W = Image.new("RGB", (w * n, h * -(-len(A) // n)))
for i, a in enumerate(A): m = Image.fromarray((cor2.fecha(np.asarray(Image.open(a).convert("RGB")).astype(np.float32) / 255) * 255).astype("uint8")).resize((w, h)); ImageDraw.Draw(m).text((3, 3), a[-9:-4], fill="yellow", stroke_width=1, stroke_fill="black"); W.paste(m, (i % n * w, i // n * h))
W.save(sys.argv[1] + "/f.jpg", quality=88); print("folha com", len(A), "quadros")
P
;;
confere) N=$(python3 -c "print(int(round($3*24))-1)"); T=$(mktemp -d); for j in 0 1; do QS="$(seq -s' ' $j 2 $N)" $B -P toca3.py -- $C >$T/t$j 2>&1 & QS="$(seq -s' ' $((j*2)) 4 $((N-1)))" $B -P pisa4.py -- $C >$T/p$j 2>&1 & done; wait
 grep -h -A9 CONFERIDO $T/t? | grep -v "Blender\|cycles\|^$\|^--" | cut -c1-140; grep -h "Error:" $T/* | sort -u | head -3; cat $T/p? | awk '/^PISO desliza/{n++; if($7+0>1.5)print} /^PISO/&&!/desliza/{n++; if($5+0<-1||$7+0>8)print} END{print n" medidas de pe; as linhas acima (se houver) sao defeito"}';;
final) mkdir -p "$3"; [ "$(cat "$3/modo" 2>/dev/null || { ls "$3"/0*.png >/dev/null 2>&1 && echo outro || echo $MODO; })" = $MODO ] || { echo "PASTA ja tem quadros de outro modo: usar pasta nova"; exit 1; }; echo $MODO >"$3/modo"; a=$(date +%s); N=$(python3 -c "print(int(round($5*24)))"); for j in 0 1 2 3; do QS="$(seq -s' ' $j 4 $((N-1)))" $B -P anima3.py -- $C "$3" 0 $N 1 $ES 1 >"$3/l$j.log" 2>&1 & done; wait; echo "desenho $(( $(date +%s)-a )) s"; grep -h "Error:" "$3"/l?.log | head -2; $PY fecha4.py $C "$3" "$4" ${6:-} 2>&1 | tail -2;;
esac
