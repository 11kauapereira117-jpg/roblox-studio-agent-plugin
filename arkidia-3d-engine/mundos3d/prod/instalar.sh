# instalar.sh : maquina limpa -> pronta para produzir (programas conferidos por sha256 + todos os cenarios). Pode repetir: so faz o que falta. So downloads oficiais e gratuitos
set -u; A=$(cd "$(dirname "$0")"; pwd); M=$A/..; R=$(cd "$A/../.."; pwd); F=${ARKIDIA_FER:-/opt/arkidia}; T=$(cd "$R/.."; pwd)/.trab; t0=$(date +%s); mkdir -p $F/lib $F/casa $F/log $T; cd $F
baixa() { curl -fsSL --retry 3 -o "$2.p" "$1" && echo "$3  $2.p" | sha256sum -c - >/dev/null && mv "$2.p" "$2"; }
diz() { echo "$1 $(( $(date +%s) - t0 )) s"; }
blender() { [ -x blender/blender ] || { baixa https://download.blender.org/release/Blender5.0/blender-5.0.1-linux-x64.tar.xz b.tar.xz 8019580ee1b7262e505f4196a00237ccf743c88d205b38d34201510676e60b09 && mkdir -p blender.n && tar xJf b.tar.xz -C blender.n --strip-components 1 && rm b.tar.xz && mv blender.n blender; } && diz "ok blender" || diz "FALHOU blender"; }
godot() { [ -x Godot ] || { curl -fsSL --retry 3 -o g.zip https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_linux.x86_64.zip && python3 -c "import zipfile;open('Godot.n','wb').write(zipfile.ZipFile('g.zip').read('Godot_v4.8-stable_linux.x86_64'))" && echo "282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a  Godot.n" | sha256sum -c - >/dev/null && chmod +x Godot.n && mv Godot.n Godot; rm -f g.zip; }; [ -x Godot ] && diz "ok godot" || diz "FALHOU godot"; }
py() { [ -x py/bin/python ] && py/bin/python -c "import cv2,scipy,soundfile,sherpa_onnx,PIL,fontTools,skimage,fast_simplification" 2>/dev/null || { rm -rf py; python3 -m venv py && py/bin/pip install -q --disable-pip-version-check numpy==2.5.5 opencv-python-headless==5.1.0.95 scipy==1.18.1 soundfile==0.14.0 pillow==13.0.0 sherpa-onnx==2.0.4 fonttools==4.69.1 scikit-image==0.26.0 fast-simplification==0.2.0 >log/pip.log 2>&1; }; py/bin/python -c "import cv2,scipy,soundfile,sherpa_onnx,PIL,fontTools,skimage,fast_simplification" 2>/dev/null && diz "ok python" || diz "FALHOU python"; }
ouvido() { mkdir -p ouvido; H=https://huggingface.co/csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8/resolve/47ae16ffe8296c615b38407145d645adf5f9e8c0      # revisao aprovada; a do GitHub foi trocada em 25/12/2026
while read h n; do [ -s ouvido/$n ] || baixa $H/$n ouvido/$n $h; done <<P
269c3819b33395c9a85b68afa6378d76cb52ccb2f38cb9e657285c23e0a1ebe8 encoder.int8.onnx
0222a86147299d4dee90edf95b6d13827edb42ad8b7c9cf0b2582f030937c0b5 decoder.int8.onnx
cbd02f3696e9944970111fb439d9c3fd365a80374565f13f2b9c7007d253fc98 joiner.int8.onnx
d58544679ea4bc6ac563d1f545eb7d474bd6cfa467f0a6e2c1dc1c7d37e3c35d tokens.txt
P
[ $(ls ouvido/*.onnx ouvido/tokens.txt 2>/dev/null | wc -l) = 4 ] && diz "ok ouvido" || diz "FALHOU ouvido (liberar us.aws.cdn.hf.co no ambiente)"; }
imagem() { docker ps >/dev/null 2>&1 || { p=$(cat /var/run/docker.pid 2>/dev/null); [ -n "$p" ] && [ ! -e /proc/$p ] && rm -f /var/run/docker.pid; (setsid nohup dockerd >$F/log/dockerd.log 2>&1 &); for i in $(seq 40); do sleep 1; docker ps >/dev/null 2>&1 && break; done; }
docker image inspect arkidia:prod34 >/dev/null 2>&1 || docker build -q --network host --build-arg http_proxy --build-arg https_proxy -t arkidia:prod34 - <$R/producao/Dockerfile >log/imagem.log 2>&1; docker image inspect arkidia:prod34 >/dev/null 2>&1 && diz "ok imagem" || diz "FALHOU imagem"; }
blender & godot & py & ouvido & imagem & wait
export BLENDER=$F/blender/blender PY=$F/py/bin/python O=$F/lib M F; P=$R/fontes; export P
um() { v=$1; q=$2; f=$P/Anton-Regular.ttf; case $v in 25|26|27) f=$P/FredokaPredios.ttf;; esac; case $v in 18) s=$M/v18/kit_cidade18.py; q=;; 20g) s=$M/v20/gigante20.py; q=;; 22c) $PY $M/v22/caes22.py $O >$F/log/caes.log 2>&1 || echo "FALHOU caes"; return;; *) s=$M/v$v/kit$v.py;; esac; FONTE24=$f $BLENDER -b --factory-startup --python-exit-code 1 -P $s -- $O $q >$F/log/$1-$2.log 2>&1 || echo "FALHOU cenario $1 $2"; }; export -f um
if ! (cd lib && sha256sum --quiet -c $A/biblioteca.sha256 >/dev/null 2>&1); then
for x in "18 cidade" "20g gigante" "22c TODOS" 20\ {casa,aula,mercado,lixo,gelo,mesa,soltas} 22\ {adocao,lar,bairro,parque,canil,arena,soltas} 23\ {vale,floresta,muralha,ceu,soltas} 24\ {rua,soltas} "26 predios" "25 soltas" 27\ {estadio,vestiario,grama,torso,peito,pernas,pe,cabeca,oficina,soltas} 30\ {escola,festa,jardim,soltas}; do echo $x; done | xargs -P 4 -L 1 bash -c 'um $0 $1'
$PY $M/v20/arte20.py lib; cp $P/Anton-Regular.ttf lib/Anton.ttf; tar xJf $A/cenarios_fixos.tar.xz -C lib; fi; diz "cenarios"
# padrao 3.5: elenco quadrado pronto (modelos e ossos) e kits de casa e festa
( cd $F && sha256sum --quiet -c $A/padrao35.sha256 >/dev/null 2>&1 ) || tar xJf $A/padrao35.tar.xz -C $F; diz "padrao 3.5: $(cd $F && sha256sum -c $A/padrao35.sha256 2>/dev/null | grep -c ': OK') de $(wc -l <$A/padrao35.sha256) pecas identicas"
python3 - <<P
import json
F="$F"; json.dump(dict(caixa="$A/caixa.sh",casa=F+"/casa",godot=F+"/Godot",blender=F+"/blender/blender",py=F+"/py/bin/python",ouvido=F+"/ouvido",lib=F+"/lib",trab="$T",fonte="$P/FredokaForte.ttf",imagem="arkidia:prod34",episodios=[]),open("$A/local.json","w"),indent=1)
P
(cd lib && sha256sum -c $A/biblioteca.sha256 2>/dev/null | grep -v ": OK" | head -5; echo "$(sha256sum -c $A/biblioteca.sha256 2>/dev/null | grep -c ': OK') de $(wc -l <$A/biblioteca.sha256) pecas identicas a V3.4 aprovada"); diz "TOTAL"
