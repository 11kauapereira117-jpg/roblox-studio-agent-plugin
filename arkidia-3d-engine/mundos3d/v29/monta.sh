# monta.sh PASTA [CENA.gd] : projeto V2.9 = V2.8 inteira (intocada) + peso no corpo parado e olho mais limpo. O elenco novo vem de gente29.py
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v28/monta.sh $1 ${2:-$A/../v28/projeto/cena28.gd} && python3 $A/ator29.py $1/ator.gd $1/materiais.gd || echo "SCRIPT ERROR: V2.8 nao encaixou"
