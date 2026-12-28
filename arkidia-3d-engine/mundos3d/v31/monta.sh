# monta.sh PASTA [CENA.gd] : projeto V3.1 = V3.0 inteira (intocada) + tecido liso, cabelo fosco e andar com peso
A=$(cd "$(dirname "$0")"; pwd); C=${2:-$A/../v30/projeto/cena30.gd}; bash $A/../v30/monta.sh $1 $C && python3 $A/ator31.py $1/ator.gd $1/materiais.gd $1/materiais16.gd || echo "SCRIPT ERROR: V3.0 nao encaixou"
