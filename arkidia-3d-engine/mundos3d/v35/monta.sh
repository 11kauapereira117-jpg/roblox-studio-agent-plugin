# monta.sh PASTA [CENA.gd] : V3.5 (candidata) = V3.4 intacta + corpo35.py
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v34/monta.sh $1 $2 && python3 $A/corpo35.py $1 || echo "SCRIPT ERROR: V3.5 nao encaixou"
[ -f $A/agua38.py ] && { python3 $A/agua38.py $1 || echo "SCRIPT ERROR: agua38 nao encaixou"; } || true
[ -f $A/tempestade39.py ] && { python3 $A/tempestade39.py $1 || echo "SCRIPT ERROR: tempestade39 nao encaixou"; } || true
