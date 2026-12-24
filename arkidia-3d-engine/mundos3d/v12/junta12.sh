# junta12.sh SAIDA VIDEO.mp4 : cada bloco com o numero exato de quadros (os 2 primeiros do Godot sao aquecimento), acabamento de luz e emenda
# ACABAMENTO: abre as sombras e clareia o meio (alvo medido na referencia: p5 .11-.20, p50 .45-.57, p95 .75-.82)
cd $1; [ -s ERRO ] && { echo "blocos com erro: $(cat ERRO)"; exit 1; }
export LUZ=${LUZ:-"curves=master='0/0.085 0.10/0.205 0.36/0.485 0.78/0.825 1/0.96':blue='0/0.02 0.5/0.505 1/0.985',eq=saturation=1.06"}
um(){ q=$(python3 -c "import json;print(json.load(open('$1.json'))['quadros']+1)"); ffmpeg -v error -y -i $1.avi -vf "select='gte(n,2)',setpts=N/30/TB,$LUZ,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -frames:v $q -r 30 -an -c:v libx264 -preset medium -crf 17 -threads 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $1.mp4 && rm $1.avi; }
export -f um; ls ????.avi | sed 's/.avi//' | xargs -P2 -I{} bash -c 'um {}'
ls ????.mp4 | sed "s/.*/file '&'/" > l.txt; ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy -movflags +faststart $2
