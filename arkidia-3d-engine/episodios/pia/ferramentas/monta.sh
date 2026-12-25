# monta.sh PASTA : projeto do episodio
R=$(cd "$(dirname "$0")/../../.."; pwd); bash $R/mundos3d/v15/monta.sh $1 $R/episodios/pia/projeto/cena.gd; cp $R/episodios/pia/projeto/pia_palco.gd $1/
