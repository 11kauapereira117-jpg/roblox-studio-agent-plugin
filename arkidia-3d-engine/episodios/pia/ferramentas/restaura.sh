# restaura.sh BLENDER PASTA : refaz do zero a biblioteca da versao aprovada (V1.5) e do episodio da pia. Cerca de 1 min, 4 nucleos.
B=$1; L=$2; R=$(cd "$(dirname "$0")/../../.."; pwd); mkdir -p $L $L.t; b(){ $B -b --factory-startup --python-exit-code 1 -P "$@" > $L.t/$(basename $1).$BASHPID.log 2>&1 || echo "FALHOU: $*"; }
b $R/mundos3d/exportar.py -- $L pecas & b $R/episodios/baterias/mundo.py -- $L objetos & b $R/mundos3d/v12/pecas12.py -- $L & b $R/episodios/pia/pia.py -- $L & wait
N="AMIGO BASE FORTE FUNDO GERALDO GERALDO2 MOR1 MOR2 MOR3 MOR4 MOR5 PREFEITO RICA RICO VIZ1 VIZ2 VIZ3 VIZ4 VIZ5"; export -f b; export B L R
echo $N | xargs -n1 -P4 bash -c 'b $R/mundos3d/v15/gente15.py -- $L.t/a_$0 $0'; python3 $R/mundos3d/v13/junta_atores.py $L $(for n in $N; do echo $L.t/a_$n; done); cp $R/fontes/Anton-Regular.ttf $L/Anton.ttf; ls -la $L
