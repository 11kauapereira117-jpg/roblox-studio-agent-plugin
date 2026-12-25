# monta.sh PASTA CENA.gd : projeto V1.7 = V1.6 inteira (intocada) + materiais, cameras com nome e diretor de um arquivo so
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v16/monta.sh $1 $2 && python3 $A/materiais17.py $1 && cp $A/projeto/{palco17,materiais17}.gd $1/
