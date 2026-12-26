extends "res://cena25.gd"
# DIRETOR V2.6: tudo da V2.5 + corpo vivo no ar. Quem esta em "livre" chuta, torce e balanca sozinho; "luta" (0 a 1.5) regula. Maos em "toca" ficam presas.
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var G := super.elenco(P, dur)
	for k in G:
		if G[k].has("livre") and gente.has(P.nome + k): gente[P.nome + k].set_meta("g26", G[k])
	return G
func validade(x: Ator, L: Array, s: float, t: float) -> void:
	if x.has_meta("g26"): no_ar(x, x.get_meta("g26"), s, t)
	super.validade(x, L, s, t)
func no_ar(x: Ator, g: Dictionary, s: float, t: float) -> void:
	var fo: float = g.get("luta", 1.0); if fo <= 0 or s < g.livre[0][0]: return
	var c0 := curva(g.livre, s); var y: float = c0[1]; var w: float = smoothstep(.88, 1.22, y); if w < .01: return
	var c1 := curva(g.livre, s + .08); var vy: float = clampf((c1[1] - y) / .08, -4.0, 4.0)
	var f: float = 4.0 + 3.4 * minf(fo, 1.4); var a := t * f + x.sem * 3.0; var forte: float = .42 * fo + .05 * absf(vy)
	var pega := {"E": 0.0, "D": 0.0}
	for q in x.k_toca: pega[q[2]] = maxf(pega[q[2]], x.macio(q[0] - .16, q[0], s) * (1 - x.macio(q[1], q[1] + .22, s)))
	torce(x, "torso", Vector3(.10 * sin(a * .5) + .05 * vy, .20 * sin(a * .5 + .8), .13 * sin(a * .37 + 1.0)) * w * minf(1.0, fo + .25))
	torce(x, "cabeca", Vector3(-.06 * sin(a * .5), -.12 * sin(a * .5 + .5), -.12 * sin(a * .37 + .7)) * w * minf(1.0, fo + .2))
	for l in ["E", "D"]:
		var la := 1.0 if l == "E" else -1.0; var o := a + (0.0 if l == "E" else PI)
		var co := Quaternion.from_euler(Vector3(-.42 - forte * sin(o) - .05 * vy, 0, la * (.13 + .10 * sin(o * .5)))); var ca := Quaternion.from_euler(Vector3(.62 + forte * 1.1 * sin(o - 1.1), 0, 0)); var pe_ := Quaternion.from_euler(Vector3(.38 + .16 * sin(o - 2.0), 0, 0))
		x.p["coxa" + l].quaternion = x.p["coxa" + l].quaternion.slerp(co, w); x.p["canela" + l].quaternion = x.p["canela" + l].quaternion.slerp(ca, w); x.p["pe" + l].quaternion = x.p["pe" + l].quaternion.slerp(pe_, w)
		if pega[l] < .5 and not g.has("segura"):
			torce(x, "uarm" + l, Vector3(.55 * forte * sin(o + 1.4) + .06 * vy, 0, la * (.10 + .55 * forte * absf(sin(o * .5)))) * w); torce(x, "farm" + l, Vector3(-.28 * absf(sin(o + .4)) * fo, 0, 0) * w)
	for q in x.k_toca:
		var m: float = x.macio(q[0] - .16, q[0], s) * (1 - x.macio(q[1], q[1] + .22, s))
		if m > 0: x.braco(q[2], q[3].call(s) if q[3] is Callable else q[3], m)
	x.vestir(.02 * sin(t * 5.0))
