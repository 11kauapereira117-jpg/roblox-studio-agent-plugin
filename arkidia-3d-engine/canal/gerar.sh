#!/bin/bash
# Refaz thumbnail, foto de perfil e banner com os personagens oficiais. Uso: canal/gerar.sh PASTA_VAZIA /caminho/Godot  (imagem docker arkidia:godot e Chromium com Playwright)
set -e
M=$(cd "$(dirname "$0")/.." && pwd); T=$(realpath "$1"); G=$(realpath "$2"); mkdir -p "$T/r"
cp -r "$M/godot_longo" "$T/proj"; cp "$M/godot2d/traco.gd" "$T/proj/"; cp "$M"/canal/fonte/* "$M"/fontes/*.ttf "$T/"
python3 - "$T" <<'P'
import json,sys                                                     # e1 e e2: dinossauro sem o lapis na mao (so na copia)
t=sys.argv[1]; p=t+"/proj/elenco.gd"; s=open(p).read().split("func _dino()"); s[1]=s[1].replace('_objeto("lapis"); ','',1); open(p+".sem","w").write("func _dino()".join(s))
l=json.load(open(t+"/recortes.json"))
for n,f in (("com",lambda r:r["arq"] not in("e1","e2")),("sem",lambda r:r["arq"] in("e1","e2"))): json.dump([r for r in l if f(r)],open(f"{t}/{n}.json","w"))
P
for n in com sem; do
  [ $n = sem ] && cp "$T/proj/elenco.gd.sem" "$T/proj/elenco.gd"
  docker run --rm --init --entrypoint "" -e HOME=/tmp -v "$T:$T" -v "$(dirname "$G"):$(dirname "$G"):ro" arkidia:godot xvfb-run -a -s "-screen 0 640x360x24" "$G" --path "$T/proj" res://recorte.tscn --rendering-driver opengl3 --display-driver x11 --audio-driver Dummy -- --lista "$T/$n.json" --saida "$T/r" > "$T/log_$n" 2>&1
  ! grep "SCRIPT ERROR" "$T/log_$n"
done
ffmpeg -loglevel error -y -i "$T/r/ab.png" -vf crop=1080:320:60:1070 "$T/r/ab2.png"; ffmpeg -loglevel error -y -i "$T/r/no.png" -vf crop=780:400:210:980 "$T/r/no2.png"
cd "$T"; node foto.js "$T/thumb.html" 1280 720 "$T/thumbnail.jpg"; node foto.js "$T/perfil.html" 1000 1000 "$T/p.png"; node foto.js "$T/banner.html" 2560 1440 "$T/banner_youtube.jpg"
ffmpeg -loglevel error -y -i p.png -vf scale=800:800:flags=lanczos foto_perfil.png
