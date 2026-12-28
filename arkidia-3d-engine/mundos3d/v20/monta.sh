# monta.sh PASTA CENA.gd : projeto V2.0 = V1.8 inteira (intocada) + mundos, etiquetas, contato e boca pela narracao
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v18/monta.sh $1 $2 && cp $A/projeto/{palco20,materiais20}.gd $1/ && sed -i 's#res://palco18.gd#res://palco20.gd#' $1/base18.gd && cp $A/../v18/projeto/cena18.gd $1/base20.gd && python3 $A/ator20.py $1/ator.gd
