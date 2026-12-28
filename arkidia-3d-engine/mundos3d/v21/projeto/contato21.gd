extends "res://cena21.gd"
# Medidor: em cada quadro, quanto (cm) mao e cabeca de cada pessoa em foco entram nela mesma e nos outros, e quanto o pe apoiado anda. Linhas "K {json}" no log.
var pes := {}
func _cabeca(x: Ator, y: Ator) -> float:
	var m := 0.0; var c: Array = x.vol.cabeca; var T := x.osso("cabeca")
	for i in 60: var u := Vector3(h(i, 1) * 2 - 1, h(i, 2) * 2 - 1, h(i, 3) * 2 - 1).normalized(); m = maxf(m, y.dentro(T * (c[0] + c[1] * u), 0.0))
	return m
func pose(t: float) -> void:
	super.pose(t); var i := 0; var r := agora16
	while i < C.planos.size() - 1 and r >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; var F: Array = P._g.keys().filter(func(k): return P._g[k].get("foco", false)); var R := {"t": snappedf(r, .001), "plano": i}
	for k in F:
		var x: Ator = gente[P.nome + k]; var s: float = r - P.t
		for l in ["E", "D"]:
			var m := x.ponto("mao" + l, Vector3(0, -.05, 0)); R["%s.mao%s.propria" % [k, l]] = snappedf(x.dentro(m, 0.0) * 100, .1)
			for j in F: if j != k: R["%s.mao%s.%s" % [k, l, j]] = snappedf(gente[P.nome + j].dentro(m, 0.0) * 100, .1)
			var p_: Vector3 = x.ponto("pe" + l); var ch: String = P.nome + k + l; if x.pe(l, s)[3] and pes.has(ch) and pes[ch][1]: R["%s.pe%s" % [k, l]] = snappedf(Vector2(p_.x - pes[ch][0].x, p_.z - pes[ch][0].z).length() * 100, .1)
			pes[ch] = [p_, x.pe(l, s)[3]]
		for q in x.k_toca: if s > q[0] + .1 and s < q[1]: R["%s.alcance%s" % [k, q[2]]] = snappedf(x.ponto("mao" + q[2]).distance_to(q[3].call(s) if q[3] is Callable else q[3]) * 100, .1)
		for j in F: if j != k: R["%s.cabeca.%s" % [k, j]] = snappedf(_cabeca(x, gente[P.nome + j]) * 100, .1)
	print("K ", JSON.stringify(R))
