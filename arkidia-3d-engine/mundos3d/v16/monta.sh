# monta.sh PASTA CENA.gd : projeto V1.6 = V1.5 inteira (intocada) + luz de cinema, materiais por universo e fisica. A cena comeca com extends "res://palco16.gd"
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v15/monta.sh $1 $2; cp $A/projeto/{palco16,materiais16}.gd $1/
