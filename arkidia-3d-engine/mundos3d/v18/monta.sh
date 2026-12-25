# monta.sh PASTA CENA.gd : projeto V1.8 = V1.7 inteira (intocada) + porta, gigante, materiais e diretor novo
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v17/monta.sh $1 $2 && cp $A/projeto/{palco18,materiais18}.gd $1/ && sed 's#res://palco17.gd#res://palco18.gd#' $A/../v17/projeto/cena17.gd > $1/base18.gd
