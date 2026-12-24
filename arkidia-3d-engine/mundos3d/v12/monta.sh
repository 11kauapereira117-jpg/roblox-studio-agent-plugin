# monta.sh PASTA [CENA.gd] : projeto V1.2 completo (motor V1.1 intacto + acoes dos episodios + V1.2 por cima)
B=$(cd "$(dirname "$0")/../.."; pwd); rm -rf $1; mkdir -p $1; cp $B/mundos3d/projeto/{boneco,mundo}.gd $B/mundos3d/projeto/project.godot $B/episodios/panetone/projeto/atos.gd $B/episodios/baterias/projeto/{atos2,palco}.gd $B/mundos3d/v12/projeto/* $1/
[ -n "$2" ] && cp "$2" $1/ && sed -i "s#res://testes.gd#res://$(basename "$2")#" $1/principal.tscn; true
