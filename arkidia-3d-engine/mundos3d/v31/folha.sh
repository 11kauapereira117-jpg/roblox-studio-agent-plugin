# folha.sh LIB SAIDA LARGxALT CENAS.json quadro,quadro... : quadros soltos em 4 processos (dentro da caixa, GODOT definido)
A=$(cd "$(dirname "$0")"; pwd); mkdir -p $2; sed "s#^A=.*; pwd); L=#A=$A; L=#" $A/../v20/folha.sh > $2/f22.sh; bash $2/f22.sh $1 $2 $3 $A/../v30/projeto/cena30.gd "--cenas $4" $5
