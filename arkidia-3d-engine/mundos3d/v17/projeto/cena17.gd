extends "res://palco17.gd"
# DIRETOR V1.7: le UM arquivo de cenas (--cenas ARQ.json) e monta o video. Video novo = outro json. Formato em v17/LEIA.md
var C := {}
var gente := {}
func _ready() -> void:
	ler(); C = JSON.parse_string(FileAccess.get_file_as_string(a.cenas)); iniciar(C.kits)
func v3(q) -> Vector3: return Vector3(q[0], q[1], q[2])
func _altura(x: Ator, onde: String) -> float: return {"cabeca": 1.40, "testa": 1.50, "peito": .98, "corpo": .82, "pe": .05}[onde] * x.e_corpo
func alvo_de(q, P: Dictionary, s: float) -> Vector3:
	if q is String:
		var k: PackedStringArray = q.split("."); var x: Ator = gente[P.nome + k[0]]; return x.lugar(s) + Vector3(0, _altura(x, k[1] if k.size() > 1 else "cabeca"), 0)
	return v3(q)
func _mira(q: Array, P: Dictionary) -> Array:
	var r := q.duplicate()
	if q[1] is Array: r[1] = v3(q[1])
	elif q[1] is String: r[1] = (func(_t): return camera_de) if q[1] == "lente" else (func(z): return alvo_de(q[1], P, z))
	return r
func _um(L: Array, n: int, r: int) -> Variant: return L[int(h(n, r) * 97) % L.size()]
func elenco(P: Dictionary, dur: float) -> Dictionary:                         # atores do plano + povo sorteado sempre igual
	if P.has("_g"): return P._g
	var G: Dictionary = P.get("gente", {}).duplicate(); var j := 0
	for m in P.get("povo", []):
		var postos: Array = m.get("longe_de", []).map(func(q): return Vector2(q[0], q[1])); var i := 0; var tenta := 0
		while i < int(m.n) and tenta < 400:
			tenta += 1; var p := Vector2(lerpf(m.area[0], m.area[1], h(tenta + j * 50, 3)), lerpf(m.area[2], m.area[3], h(tenta + j * 50, 4)))
			if postos.any(func(q): return q.distance_to(p) < m.get("folga", 1.25)): continue
			postos.append(p); var g: Dictionary = {"q": m.q[(i + j) % m.q.size()], "em": [p.x, p.y], "faz": _um(m.faz, i + j * 9, 7), "sente": _um(m.sente, i + j * 9, 8), "data": [[0, 1 + i % 3]], "esc": m.get("esc", 1.0)}
			if m.has("vira"): g.vira = m.vira
			else: g.giro = h(i, 9 + j) * 360
			if m.has("olha"): g.olha = m.olha
			if m.has("onda"): var o := Vector2(m.onda[1], m.onda[2]); var q: float = m.onda[0] + p.distance_to(o) / m.onda[3]; g.data.append([q, 0]); g.sente = [[0, g.sente], [q + .05, "susto", .08]]; g.faz = [[0, g.faz], [q + .08, _um(["espanto", "maoscabeca12", "medo", "protege"], i + j * 9, 12), .14]]
			if m.has("data"): g.data = m.data
			G["p%d_%d" % [j, i]] = g; i += 1
		j += 1
	for k in G:
		var g: Dictionary = G[k]; var x := ator(P.nome + k, g.q, absf(k.hash() % 97) * .13); gente[P.nome + k] = x; var y: float = .062 + g.get("y", 0.0); var e: float = g.get("esc", 1.0)
		var cam_: Array = g.em if g.em[0] is Array else [[0, g.em[0], g.em[1]]]; x.caminho(cam_.map(func(q): var r := [q[0], Vector3(q[1], y, q[2])]; r.append_array(q.slice(3)); return r))
		if g.has("vira"): var p0 := v3([cam_[0][1], 0, cam_[0][2]]); var d := v3([g.vira[0], 0, g.vira[1]]) - p0; x.vira([[0, atan2(d.x, d.z)]])
		elif g.has("giro"): x.vira(g.giro.map(func(q): return [q[0], deg_to_rad(q[1])]) if g.giro is Array else [[0, deg_to_rad(g.giro)]])
		var lista := func(q): return q if q is Array else [[0, q]]
		x.faz(lista.call(g.get("faz", "solto"))); x.sente(lista.call(g.get("sente", "calmo"))); x.pula(g.get("pula", []))
		x.olha(g.get("olha", [[0, null]]).map(func(q): return _mira(q, P))); x.pronto(dur + .8, e)
	P._g = G; return G
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); agora16 = t; em_cena = []; var i := 0
	while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; P.nome = "P%d_" % i; var s: float = t - P.t; var dur: float = (C.planos[i + 1].t if i < C.planos.size() - 1 else C.dur) - P.t
	var U: Dictionary = FRIO.duplicate(); U.merge(P.get("luz", {}), true); cena(P.get("cenario", C.cenario)); universo(U); reflexo = "neve"; cinema(P.get("cinema", .85), {"reflexo": "neve", "separa": P.get("separa", .8)})
	var G := elenco(P, dur); var q: Dictionary = P.camera.duplicate(); q.alvo = alvo_de(q.alvo, P, s); if q.has("alvo2"): q.alvo2 = alvo_de(q.alvo2, P, s)
	var c := camera17(q, s, dur); camera_de = c[0]
	if P.has("fachadas"): fachadas(s, t, P.fachadas[0], P.fachadas[1], v3(P.fachadas[2])); letreiros()
	for k in G:
		var x: Ator = gente[P.nome + k]; var g: Dictionary = G[k]; x.viver(s)
		if g.has("amassa"): var z: float = s - g.amassa[0]; if z > 0: var am: float = g.amassa[1] * exp(-z * 9) * cos(z * 26); x.raiz.scale = Vector3(1 + am * .5, 1 - am, 1 + am * .5) * x.e_corpo
		validade(x, g.get("data", []), s, t); if g.get("foco", false): em_cena.append(P.nome + k)
	for o in P.get("coisas", []): assenta(ob(o[0], v3([o[1], o[2], o[3]]), Vector3(0, o[4] if o.size() > 4 else 0.0, 0), o[5] if o.size() > 5 else 1.0), .062, .5)
	for f in P.get("fx", []): call("fx_" + f.nome, f, P, s, t)
	filma(c, t, P.get("mao", .010), P.get("desfoque", 1.7), P.get("faixa", -1.0))
	if P.has("frente"): borda(P.nome, P.frente, camera17(_no_meio(P, dur), dur * .5, dur)); camera17(q, s, dur)
	if P.get("vapor", 1.0) > 0: vapor(t, 12, .20 * P.get("vapor", 1.0))
	fechar17(t, P.get("nevoa", 1.0))
func _no_meio(P: Dictionary, dur: float) -> Dictionary:
	var q: Dictionary = P.camera.duplicate(); q.alvo = alvo_de(q.alvo, P, dur * .5)
	if q.has("alvo2"): q.alvo2 = alvo_de(q.alvo2, P, dur * .5)
	return q
# ---------- efeitos chamados pelo nome no arquivo de cenas
func fx_carimba(f: Dictionary, P: Dictionary, s: float, _t: float) -> void:     # carimbo gigante bate na testa: {em, t: [batidas], esc}
	var x: Ator = gente[P.nome + f.em]; var e: float = f.get("esc", 1.0) * x.e_corpo; var b: float = -9.0
	for q in f.t: if s > q - .42 and s < q + .75: b = q
	if b < -5: return
	var g: float = x.no("g", s); var testa := x.ponto("cabeca", Vector3(0, .285, .188)); var n := Vector3(sin(g), .34, cos(g)).normalized(); var z := s - b; var d := 0.0
	if z < 0: d = 1.9 * pow(-z / .42, 1.5)
	elif z > .08: d = 2.6 * pow((z - .08) / .67, 1.25)
	var de_lado := Vector3(cos(g), 0, -sin(g)); var o := ob("carimbao", testa + n * d * e + Vector3(0, d * d * .28, 0) * e + de_lado * maxf(0, z - .08) * f.get("lado", 1.2) * e); o.basis = Basis(de_lado, n, de_lado.cross(n)) * Basis(Vector3.UP, -.087) * Basis.from_scale(Vector3.ONE * e * 1.02)
	bate("queda", s, b, .3)
func fx_tinta(f: Dictionary, P: Dictionary, s: float, _t: float) -> void:       # respingo de tinta na hora da batida
	var z: float = s - f.t; var x: Ator = gente[P.nome + f.em]; var g: float = x.no("g", s); var p := x.ponto("cabeca", Vector3(0, .285, .20)); var fr := Vector3(sin(g), 0, cos(g)); var la := Vector3(cos(g), 0, -sin(g))
	if z < 0 or z > .9: return
	for i in int(f.get("n", 26)):
		var an := TAU * h(i, 21); var v := (la * cos(an) + Vector3.UP * (.55 + sin(an))) * (.7 + 1.5 * h(i, 22)) + fr * (.35 + .9 * h(i, 23)); var q := p + v * z + Vector3(0, -4.6 * z * z, 0) + fr * .03
		var o := ob("tinta", q, Vector3.ZERO, (.005 + .013 * pow(h(i, 24), 2)) * x.e_corpo * f.get("e", 1.0) * (1 - .5 * z)); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func fx_po(f: Dictionary, _P: Dictionary, s: float, _t: float) -> void: poeira(v3(f.em), s - f.t, f.get("n", 10), f.get("r", 1.2), f.get("e", .3), Color(.88, .95, 1.0), f.get("vida", 1.1))
func fx_olho(f: Dictionary, P: Dictionary, s: float, t: float) -> void: var p := v3(f.em) + Vector3(0, .10 * absf(sin(t * 7)), 0); var d := camera_de - p; assenta(ob("azeitona", p, Vector3(0, atan2(d.x, d.z) + .3 * sin(t * 2), .08 * sin(t * 7)), f.get("esc", 1.0)))
