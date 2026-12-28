# confere_lib.sh : a biblioteca comum continua igual a aprovada? Rodar antes de desenhar e antes de entregar. Falhou: rodar instalar.sh de novo
A=$(cd "$(dirname "$0")"; pwd); L=$(python3 -c "import json;print(json.load(open('$A/local.json'))['lib'])")
( cd "$L/.." && sha256sum --quiet -c "$A/padrao35.sha256" ) 2>&1 && ( cd "$L" && sha256sum --quiet -c "$A/biblioteca.sha256" ) 2>&1 && echo "biblioteca OK" || { echo "BIBLIOTECA MUDOU: rodar instalar.sh e desenhar de novo"; exit 1; }
