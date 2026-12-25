extends "res://base18.gd"
# DIRETOR V1.8: mesmo arquivo de cenas da V1.7 + "porta" (no video todo), "gigante", "mao" e "leva" (por plano). Formato em v18/LEIA.md
var maos := {}
static func curva(K: Array, s: float) -> Array:                              # chaves [[s, a, b, ...]] com velocidade continua (sem tranco); parada so onde a chave repete
	if s <= K[0][0]: return K[0].slice(1)
	if s >= K[-1][0]: return K[-1].slice(1)
	var i := 0
	while s > K[i + 1][0]: i += 1
	var r := []; var d: float = K[i + 1][0] - K[i][0]; var u: float = (s - K[i][0]) / d
	for j in range(1, K[i].size()):
		var m := [0.0, 0.0]
		for z in 2:
			var k := i + z
			if k > 0 and k < K.size() - 1: var a0: float = (K[k][j] - K[k - 1][j]) / (K[k][0] - K[k - 1][0]); var a1: float = (K[k + 1][j] - K[k][j]) / (K[k + 1][0] - K[k][0]); m[z] = 0.0 if a0 * a1 <= 0 else 2 * a0 * a1 / (a0 + a1)
		var u2 := u * u; var u3 := u2 * u; r.append((2 * u3 - 3 * u2 + 1) * K[i][j] + (u3 - 2 * u2 + u) * d * m[0] + (3 * u2 - 2 * u3) * K[i + 1][j] + (u3 - u2) * d * m[1])
	return r
static func passo(K: Array, s: float) -> Variant:                            # troca seca: ultima chave que ja passou
	var r: Variant = K[0][1]
	for q in K: if s >= q[0]: r = q[1]
	return r
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); agora16 = t; em_cena = []; var i := 0
	while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; P.nome = "P%d_" % i; var s: float = t - P.t; var dur: float = (C.planos[i + 1].t if i < C.planos.size() - 1 else C.dur) - P.t
	reflexo = "neve"; cena(P.get("cenario", C.cenario)); porta(curva(P.get("porta", C.porta), t)[0], P.get("luz", {})); cinema(P.get("cinema", .7), {"reflexo": "neve", "separa": P.get("separa", .35)}); feixe(P.get("feixe", .0065)); ob("luz18", Vector3(0, 19.35, 5.0)) if dia > .08 else null
	var G := elenco(P, dur); var q: Dictionary = P.camera.duplicate(); q.alvo = alvo_de(q.alvo, P, s); if q.has("alvo2"): q.alvo2 = alvo_de(q.alvo2, P, s)
	var c := camera17(q, s, dur); camera_de = c[0]; fachadas(s, t, 99); letreiros()
	var pin := Vector3.ZERO; var quer := {}
	if P.has("mao"): var m: Dictionary = P.mao; var k := curva(m.chaves, s); pin = Vector3(k[0], k[1], k[2]); mao18(pin, k[3], k[4], k[5], k[6], v3(m.get("ombro", [-7, 13, 34])), m.get("esc", 1.0)); quer = m.get("leva", {})
	if P.has("gigante"): var g: Dictionary = P.gigante; var k := curva(g.chaves, s); var o := curva(g.olha, s); gigante(Vector3(k[0], k[1], k[2]), k[3], k[4], k[5], Vector3(o[0], o[1], o[2]), curva(g.get("pisca", [[0, .9]]), s)[0], passo(g.get("boca", [[0, "riso"]]), s), curva(g.get("sobr", [[0, 0.0]]), s)[0], g.get("esc", 1.0))
	for k in G:
		var x: Ator = gente[P.nome + k]; var g: Dictionary = G[k]; var antes := marcas.size(); x.viver(s)
		if g.has("amassa"): var z: float = s - g.amassa[0]; if z > 0: var am: float = g.amassa[1] * exp(-z * 9) * cos(z * 26); x.raiz.scale = Vector3(1 + am * .5, 1 - am, 1 + am * .5) * x.e_corpo
		if quer.get("quem", "") == k and s >= quer.t:                        # pendurado na pinca: balanca, estica um pouco na arrancada
			var z: float = s - quer.t; var b := Basis(Vector3.RIGHT, .22 * sin(z * 7.0) * exp(-z * .8) + quer.get("tomba", 0.0)) * Basis(Vector3(0, 0, 1), .30 * sin(z * 9.0 + .6) * exp(-z * .5)) * Basis(Vector3.UP, x.no("g", s) + quer.get("roda", 0.0) * z)
			var es := 1 + .14 * exp(-z * 6) * sin(minf(z * 16, PI)); b = b * Basis.from_scale(Vector3(1 / sqrt(es), es, 1 / sqrt(es)) * x.e_corpo); x.raiz.transform = Transform3D(b, pin - b * Vector3(0, quer.get("alto", 1.92), quer.get("frente", 0.0)))
			if pin.y - 1.9 * x.e_corpo > .35: marcas.resize(antes); alturas16.resize(mini(alturas16.size(), antes))
		validade(x, g.get("data", []), s, t); if g.get("foco", false): em_cena.append(P.nome + k)
	for o in P.get("coisas", []): assenta(ob(o[0], v3([o[1], o[2], o[3]]), Vector3(0, o[4] if o.size() > 4 else 0.0, 0), o[5] if o.size() > 5 else 1.0), .062, .5)
	for f in P.get("fx", []): call("fx_" + f.nome, f, P, s, t)
	filma(c, t, P.get("mao_camera", .010), P.get("desfoque", 1.6), P.get("faixa", -1.0))
	if P.has("frente"): borda(P.nome, P.frente, camera17(_no_meio(P, dur), dur * .5, dur)); camera17(q, s, dur)
	fechar18(t)
func fx_poeirinha(f: Dictionary, _P: Dictionary, _s: float, t: float) -> void:   # poeira dourada boiando dentro da luz da porta
	for i in int(f.get("n", 60)):
		var p := Vector3(lerpf(f.x[0], f.x[1], h(i, 1)) + .5 * sin(t * .7 + i), lerpf(f.y[0], f.y[1], h(i, 2)) + .35 * sin(t * .9 + i * 2.1), lerpf(f.z[0], f.z[1], h(i, 3)) + .4 * cos(t * .6 + i))
		var o := ob("graozinho", p, Vector3.ZERO, (.010 + .022 * pow(h(i, 4), 3)) * f.get("e", 1.0) * dia); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
