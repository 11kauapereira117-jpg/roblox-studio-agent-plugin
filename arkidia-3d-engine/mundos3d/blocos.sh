#!/bin/bash
# blocos.sh PROJETO LIB SAIDA INI-FIM [INI-FIM ...] : episodio longo em blocos de ~96 quadros, 4 por vez, 1080x1920. Rodar DENTRO da caixa.
# Cada bloco copia o PROJETO na hora de comecar: conserto de um plano entra nos blocos que faltam, e refazer um plano = pedir so o bloco dele.
# Fora da caixa, ao mesmo tempo: juntar.sh SAIDA comprimir (apaga cada bruto depois de comprimir; o disco nao enche)
export PROJ=$1 LIB=$2 O=$3 LP_NUM_THREADS=1; shift 3; mkdir -p $O; rm -f $O/FIM
um(){ n=$(printf %04d $1); W=$O/p$n; rm -rf $W; cp -r $PROJ $W; sed -i "s/viewport_width=720/viewport_width=1080/; s/viewport_height=1280/viewport_height=1920/" $W/project.godot
xvfb-run -a ${GODOT:-godot} --path $W --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $W/v.avi --fixed-fps 30 -- --lib $LIB --med $O/$n.json --ini $1 --fim $2 > $O/$n.log 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do grep -qs "SCRIPT ERROR" $O/$n.log && { pkill -P $P; kill $P; echo "ERRO no bloco $n"; exit 1; }; sleep .5; done; mv $W/v.avi $O/$n.avi; rm -rf $W; }
export -f um; for r in "$@"; do echo "${r%-*} ${r#*-}"; done | xargs -P4 -L1 bash -c 'um $0 $1'; touch $O/FIM
