# monta.sh PASTA [CENA.gd] : projeto V1.3 = V1.2 inteira + acabamento e movimento novos por cima
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v12/monta.sh $1 $2; cp $A/projeto/{materiais,ator,palco13}.gd $1/
