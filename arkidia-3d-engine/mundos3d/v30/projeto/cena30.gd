extends "res://cena28.gd"
# DIRETOR V3.0: numero flutuante sobre a cabeca. Por pessoa: "num": "27" ou [[t, 1043], [t, 2086, dur]] (conta ate o valor e da um pulo); "num_cor": "HEX"; "num_esc"; "num_y". Sempre de frente para a camera, acompanha a cabeca.
# "danca": forca -> maquina de lavar com defeito: tronco gira, quadril rebate, bracos fora do tempo, trava e volta.
var nums30 := {}
var fonte30: Font
func milhar(v: int) -> String: var q := str(v); return q if v < 1000 else q.left(q.length() - 3) + "." + q.right(3)
func pose(t: float) -> void:
	for k in nums30: nums30[k].visible = false
	super.pose(t)
	var i := 0; while i < C.planos.size() - 1 and agora16 >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; var s: float = agora16 - float(P.t)
	for k in P.get("gente", {}):
		var g: Dictionary = P.gente[k]; if not g.has("num") or not gente.has(P.nome + k): continue
		var tx := ""; var pulo := 0.0
		if g.num is Array:
			var ant := 0.0
			for q in g.num:
				if s < q[0]: break
				var d: float = q[2] if q.size() > 2 else .0; var u: float = 1.0 if d <= 0 else 1 - pow(1 - clampf((s - q[0]) / d, 0, 1), 3); tx = milhar(int(round(lerpf(ant, q[1], u)))); ant = q[1]; var z: float = s - q[0] - d; pulo = (.34 * exp(-z * 7) * cos(z * 20)) if z > 0 else .16 * u
		else: tx = String(g.num)
		if tx == "": continue
		var l: Label3D = nums30.get(P.nome + k)
		if l == null:
			l = Label3D.new(); if fonte30 == null: fonte30 = load("res://fonte30.ttf") if ResourceLoader.exists("res://fonte30.ttf") else null
			if fonte30 == null and FileAccess.file_exists("res://fonte30.ttf"): var ff := FontFile.new(); ff.data = FileAccess.get_file_as_bytes("res://fonte30.ttf"); fonte30 = ff
			if fonte30 != null: l.font = fonte30
			l.font_size = 150; l.outline_size = 44; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.shaded = false; l.double_sided = true; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.outline_modulate = Color("181428"); l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; add_child(l); nums30[P.nome + k] = l
		var x: Ator = gente[P.nome + k]; var e: float = g.get("num_esc", 1.0) * x.e_corpo; l.visible = true; l.text = tx; l.modulate = Color(g.get("num_cor", "FFF8EA")); l.pixel_size = .0023 * e * (1 + pulo); l.position = x.ponto("cabeca", Vector3(0, 0, 0)) + Vector3(0, (g.get("num_y", .84) + .018 * sin(agora16 * 2.6 + float(k.hash() % 7))) * x.e_corpo, 0)
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var novo := not P.has("_g"); var G := super.elenco(P, dur)
	if novo: for k in G: if G[k].has("danca"): _danca30(gente[P.nome + k], float(G[k].danca))
	return G
func _danca30(x: Ator, f: float) -> void:
	x.corpo21.append(func(z: float):
		var b := z * 1.80; var c := fposmod(b, 8.0); var trava := 1.0 if c < 6.2 else .12; var g := sin(b * PI) * trava; var h := absf(sin(b * PI)) * trava; var tr := (sin(z * 46) * .055 if c > 6.2 and c < 7.4 else 0.0)
		x.quadril.position.x += .085 * g * f; x.quadril.position.y -= .055 * h * f; torce(x, "torso", Vector3(.10 * h, .62 * g + tr, .13 * g + tr) * f); torce(x, "cabeca", Vector3(.12 * h, -.30 * g, -.16 * g + tr) * f)
		torce(x, "uarmE", Vector3(-.95 - .55 * g, 0, .55 + .30 * h) * f); torce(x, "uarmD", Vector3(-.95 + .55 * g, 0, -.55 - .30 * h) * f); torce(x, "farmE", Vector3(-1.15 - .5 * sin(b * PI + .9) * trava, 0, 0) * f); torce(x, "farmD", Vector3(-1.15 + .5 * sin(b * PI + .9) * trava, 0, 0) * f))
func torcida27(mundo: String) -> void: super.torcida27("estadio" if mundo in ["escola", "festa", "jardim", "tardinha", "rua25", "praca"] else mundo)   # figurante redondo tambem fora do estadio
