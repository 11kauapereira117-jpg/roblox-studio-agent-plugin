# biblioteca.sh SAIDA [NOME...] : monta do zero os cenarios e objetos aprovados do Mundo do Teo + o elenco (NOME... = pessoas do gente34.py). BLENDER e PY definidos; 4 por vez
A=$(cd "$(dirname "$0")/.."; pwd); O=$1; shift; mkdir -p $O; export A O BLENDER; export FONTE24=$A/../fontes/Anton-Regular.ttf      # letra das placas; os lugares 25/26 usam a FredokaPredios
G=${*:-TEO CAMILA DUDU BRUNA JULIA NAMORADO PORTEIRO TEO_J CAMILA_J BRUNA_J DUDU_J PROF_J ALTO CARTEIRO FEIRANTE}
um() { v=$1; q=$2; if [ $v = gente ]; then set -- $A/v34/gente34.py -- $O/at_$q $q; else case $v in 25|26) FONTE24=$A/../fontes/FredokaPredios.ttf;; esac; set -- $A/v$v/kit$v.py -- $O $q; fi; "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$@" > $O/$v-$q.log 2>&1 || echo "FALHOU $v $q"; }; export -f um
{ echo "20 aula
20 soltas
22 soltas
23 soltas
24 rua
24 soltas
26 predios
25 soltas
30 escola
30 festa
30 jardim
30 soltas"; for n in $G; do echo "gente $n"; done; } | xargs -P 4 -L 1 bash -c 'um $0 $1'
$PY $A/v13/junta_atores.py $O $(for n in $G; do echo $O/at_$n; done) && rm -rf $O/at_*
$PY $A/v20/arte20.py $O; cp $A/../fontes/Anton-Regular.ttf $O/Anton.ttf
