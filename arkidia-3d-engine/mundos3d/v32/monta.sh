# monta.sh PASTA [CENA.gd] : V3.2 = V3.1 + olho simples
A=$(cd "$(dirname "$0")"; pwd); C=${2:-$A/../v30/projeto/cena30.gd}; bash $A/../v31/monta.sh $1 $C && python3 $A/ator32.py $1/materiais.gd || echo "SCRIPT ERROR: V3.1 nao encaixou"
