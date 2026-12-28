# blocos15.sh (o mesmo render em blocos, montando a V1.5; CENA = projeto/cena15.gd, ARGS "--plano PASTA/cena.json"): LIB SAIDA CENA.gd|- "ARGS" INI-FIM... : render 1080x1920 em blocos, 4 de cada vez (dentro da caixa, GODOT definido). ARGS vai para a cena (ex.: "--teste 1")
export A=$(cd "$(dirname "$0")"; pwd) LIB=$1 O=$2 CENA=$3 ARGS=$4 LP_NUM_THREADS=1; shift 4; mkdir -p $O; rm -f $O/FIM $O/ERRO; [ "$CENA" = - ] && CENA=; export CENA
um(){ n=$(printf %04d $1); W=$O/p$n; bash $A/monta.sh $W $CENA; sed -i "s/viewport_width=720/viewport_width=1080/; s/viewport_height=1280/viewport_height=1920/" $W/project.godot
xvfb-run -a $GODOT --path $W --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --write-movie $W/v.avi --fixed-fps 30 -- --lib $LIB --med $O/$n.json --ini $1 --fim $2 $ARGS > $O/$n.log 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do grep -qs "SCRIPT ERROR" $O/$n.log && { pkill -P $P; kill $P; echo $n >> $O/ERRO; exit 1; }; sleep .5; done
[ -s $O/$n.json ] || { echo $n >> $O/ERRO; exit 1; }; mv $W/v.avi $O/$n.avi; rm -rf $W; }
export -f um; for r in "$@"; do echo "${r%-*} ${r#*-}"; done | xargs -P4 -L1 bash -c 'um $0 $1'; touch $O/FIM
