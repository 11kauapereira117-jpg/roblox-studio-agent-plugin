# caixa.sh COMANDO... : roda dentro da imagem de desenho, enxergando o motor, os programas e a pasta de trabalho nos mesmos caminhos
A=$(cd "$(dirname "$0")"; pwd); R=$(cd "$A/../.."; pwd); F=${ARKIDIA_FER:-/opt/arkidia}; T=$(cd "$R/.."; pwd)/.trab
docker run --rm --init -e LP_NUM_THREADS -v $R:$R -v $F:$F -v $T:$T --entrypoint "" arkidia:prod34 "$@"
