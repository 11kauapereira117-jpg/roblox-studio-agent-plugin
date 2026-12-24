# monta.sh PASTA [CENA.gd] : projeto V1.4 = V1.3 inteira + bonecos simples, materiais de brinquedo e estudio
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v13/monta.sh $1 $2; python3 $A/gera_materiais.py $A/../v13/projeto/materiais.gd $1/materiais.gd; cp $A/projeto/palco14.gd $1/
