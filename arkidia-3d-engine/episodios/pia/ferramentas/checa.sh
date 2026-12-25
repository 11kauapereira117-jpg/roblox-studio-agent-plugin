# compila sem desenhar: lista os erros de escrita
O=$S/ep3/chk; rm -rf "${O:?}"; bash $(dirname $0)/monta.sh $O >/dev/null 2>&1
for f in pia_palco cena; do timeout 25 $GODOT --headless --path $O --check-only --script res://$f.gd 2>&1 | grep -E -A1 "Parse Error|Compile Error" | head -30; done
