extends "res://palco12.gd"
# Encena o plano do roteiro12.py (--plano cena.json). Nada de historia aqui dentro: quem, onde, quando e de que lado vem do plano.
var P := {}
func _ready() -> void:
	iniciar(["pecas", "objetos", "avenida", "pecas12", "elenco"]); P = JSON.parse_string(FileAccess.get_file_as_string(a.plano))
	for k: String in P.atores:
		var d: Dictionary = P.atores[k]; var x := ator(k, d.modelo, k.hash() % 97 * .13); var c := int(d.cena); var C := []
		for q in d.caminho: C.append([q[0], Vector3(q[1][0], .062 if absf(q[1][0]) < 3.95 else .2, q[1][1])])
		x.caminho(C); x.vira(d.vira); x.faz(d.faz); x.sente(d.sente); x.pula(d.pula); var O := []
		for q in d.olha: O.append([q[0], alvo_de(q[1], k, c), q[2] if q.size() > 2 else .16])
		x.olha(O); x.pronto(P.cenas[c].t1 - P.cenas[c].t0 + .5, d.escala)
	if a.has("passos"):
		var r := []
		for k: String in P.atores:
			var c: Dictionary = P.cenas[int(P.atores[k].cena)]
			for q in atores[k].sons_de_passo():
				if q[0] < c.t1 - c.t0: r.append([q[0] + c.t0, q[1], k, q[2], q[3]])
		var f := FileAccess.open(a.passos, FileAccess.WRITE); f.store_string(JSON.stringify(r)); f.close()
func alvo_de(q, eu: String, c: int) -> Variant:
	if q == null: return null
	if P.atores.has("%s@%d" % [q, c]): return func(_t): return atores["%s@%d" % [q, c]].cabeca_no_mundo()
	if P.coisas.has(q): return func(t): return onde(q, t + P.cenas[c].t0)[0] + Vector3(0, P.coisas[q].alt * onde(q, t + P.cenas[c].t0)[1] * .4, 0)
	match q:
		"ceu": return func(t): return atores[eu].lugar(t) + Vector3(.6, 6, 2.2)
		"chao": return func(t): return atores[eu].lugar(t) + Vector3(sin(atores[eu].no("g", t)), .2, cos(atores[eu].no("g", t)))
	return func(_t): return cam.global_position
func onde(q: String, t: float) -> Array:                                    # [lugar, escala]
	var o: Dictionary = P.coisas[q]
	if o.has("mao") and t >= o.mao[0]:
		for k: String in atores:
			if k.begins_with(o.mao[1] + "@") and atores[k].raiz.visible: return [atores[k].ponto("maoD", Vector3(0, -.10, .03)) - Vector3(0, P.coisas[q].alt * o.mao[2] * .25, 0), o.mao[2]]
	var K: Array = o.chaves; var i := 0
	while i + 1 < K.size() and t >= K[i + 1][0]: i += 1
	var x: Array = K[i]; var y: Array = K[mini(i + 1, K.size() - 1)]; var u := 0.0 if y[0] <= x[0] else clampf((t - x[0]) / (y[0] - x[0]), 0, 1); u = u * u if y[5] == "cai" else (u if y[5] == "reto" else smoothstep(0, 1, u))
	return [Vector3(x[1], x[2], x[3]).lerp(Vector3(y[1], y[2], y[3]), u), lerpf(x[4], y[4], u)]
func curva(K: Array, t: float) -> float:
	if K.is_empty() or t <= K[0][0]: return 0.0 if K.is_empty() else K[0][1]
	for i in range(1, K.size()):
		if t < K[i][0]: return lerpf(K[i - 1][1], K[i][1], smoothstep(K[i - 1][0], K[i][0], t))
	return K[-1][1]
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); cena(["A"]); pl = 0
	while pl + 1 < P.cortes.size() and t >= P.cortes[pl + 1].t0 - .001: pl += 1
	var k: Dictionary = P.cortes[pl]; var c := int(k.cena); var C: Dictionary = P.cenas[c]; var s: float = t - C.t0; var suf := "@%d" % c
	sol.shadow_blur = 1.1; sol.shadow_opacity = .86; var esc := curva(P.escuro, t); sol.light_energy *= 1 - .62 * esc; amb.ambient_light_energy *= 1 - .34 * esc                                     # sombra projetada com borda firme
	for x: String in P.atores: if x.ends_with(suf): atores[x].viver(s)
	for i in 8:                                                               # vida ao fundo
		var l := -1.0 if i % 2 else 1.0; var g := 0.0 if i % 3 else PI; var corre: bool = C.povo != "andar"
		npc(["FEIRA", "AVO", "ENTREGA"][(i + c) % 3], Vector3(l * (4.9 + .9 * h(i, c)), .2, lerpf(-26, -9, (i + .5) / 8) + (cos(g) if not corre else 1.0) * (1.1 if not corre else 2.6) * fposmod(s, 9)), g if not corre else 0.0, "panico" if corre else ("conversar" if i % 4 == 1 else "andar"), t, "feliz" if not corre else "susto", -1.0)
	ob("carro1", Vector3(-2.5, .06, -19), Vector3.ZERO); ob("carro3", Vector3(2.5, .06, -26), Vector3(0, PI, 0))
	for q: String in P.coisas:
		var o: Dictionary = P.coisas[q]
		if t < o.ini or t > o.fim: continue
		var w := onde(q, t); var e: float = w[1]; var am := 0.0
		if o.raio > 1:
			for i in range(1, o.chaves.size()):
				var x: float = t - o.chaves[i][0]
				if o.chaves[i][5] == "cai" and x >= 0 and x < 1.4: am = exp(-3.2 * x) * sin(x * 13) * .13                                 # peso: achata no impacto
		var m := ob(o.peca, w[0], Vector3(0, .5, 0)); m.scale = Vector3(1 + am * .6, 1 - am, 1 + am * .6) * e
		if o.raio * e > .5 and w[0].y > 2: mancha(Vector3(w[0].x, .062, w[0].z), o.raio * e * .92, .72)                                   # no ar: miolo escuro, da para ler o circulo do alvo
		if o.raio * e > .5: mancha(Vector3(w[0].x, .062, w[0].z), o.raio * e * 1.25, .85 * clampf(1 - (w[0].y - .1) / 44.0, 0, 1))
	for q in P.poeira: poeira(Vector3(q[1], .05, q[2]), t - q[0], 24, q[3], q[3] * .23)
	camera(k, t, s, suf)
	for q in k.foco: if atores.has(q + suf) and k.plano != "geral" and k.plano != "macro": em_cena.append(q + suf)
	fechar(t)
func camera(k: Dictionary, t: float, s: float, suf: String) -> void:
	var u: float = (t - k.t0) / (k.t1 - k.t0); var v: float = k.vista; var el: float = k.el; var az: float = k.az; var pts := []; var z := vai(0, 1, u); var sobe := .03
	match k.move:
		"aproxima": v *= lerpf(1.13, .90, z)
		"afasta": v *= lerpf(.86, 1.12, z)
		"parado": v *= lerpf(1.02, .985, u)
	for q in k.foco:
		if atores.has(q + suf):
			var x: Ator = atores[q + suf]
			if k.detalhe is String: pts.append(x.ponto(k.detalhe, Vector3(0, -.06, .03)) if k.detalhe != "topo" else x.cabeca_no_mundo() + Vector3(0, .16, 0))
			elif k.plano == "close": pts.append(atras_de(x, s, 1.33).lerp(x.cabeca_no_mundo(), .75))
			elif k.plano == "medio": pts.append(atras_de(x, s, 1.12).lerp(x.cabeca_no_mundo() - Vector3(0, .22, 0), .5))
			elif k.plano == "aberto": pts.append(atras_de(x, s, .92))
			else: pts.append(atras_de(x, s, 1.33) if k.plano == "macro" else atras_de(x, s, 2.0))
		else:
			var w := onde(q, t); var o: Dictionary = P.coisas[q]; var alto: float = o.alt * w[1]; pts.append(w[0] + Vector3(0, alto * (.47 if k.move != "sobe" else lerpf(.10, .72, z)), 0) + (Vector3(k.detalhe[0], k.detalhe[1], k.detalhe[2]) if k.detalhe is Array else Vector3.ZERO))
	var p := Vector3.ZERO
	for q in pts: p += q / pts.size()
	if k.move == "sobe" and k.vista > 5: v *= lerpf(.55, .80, z); el = lerpf(-4, -24, z)
	if k.misto:
		var w := onde(k.foco.filter(func(q): return P.coisas.has(q))[0], t); p.y = (w[0].y + P.coisas[k.foco.filter(func(q): return P.coisas.has(q))[0]].alt * w[1]) * .5
	if k.altura == "baixa" and k.vista > 5 and k.move != "sobe":              # contra-plongee de verdade: a lente fica rente ao chao
		el = -rad_to_deg(asin(clampf((p.y - .7) / (v * .5 / tan(deg_to_rad(k.fov * .5))), 0, .9)))
	var c: Array = olho(p, v, az, el, k.fov, sobe)
	if k.misto and k.altura != "alta":                                          # pessoa e gigante: lente colada na pessoa, olhando para cima; o tamanho vem da perspectiva
		var g: String = k.foco.filter(func(q): return P.coisas.has(q))[0]; var x: Ator = atores[k.foco.filter(func(q): return not P.coisas.has(q))[0] + suf]; var w := onde(g, t); var pe_ := atras_de(x, s, 0.0); var d := lerpf(4.0, 5.2, z if k.move == "afasta" else 1 - z)
		var de := pe_ + Vector3(sin(deg_to_rad(az)), 0, cos(deg_to_rad(az))) * d + Vector3(0, .75, 0); var h_ := Vector2(w[0].x - de.x, w[0].z - de.z).length(); var b0 := atan(-1.1 / d); var b1 := atan((w[0].y + P.coisas[g].alt * w[1] - .75) / h_)
		var fv := clampf(rad_to_deg(b1 - b0) * 1.12, 40, 84); var m := (b0 + b1) * .5; var rumo := (Vector3(w[0].x, 0, w[0].z).lerp(pe_, .5) - de); rumo.y = 0; rumo = rumo.normalized(); c = [de, de + (rumo * cos(m) + Vector3(0, sin(m), 0)) * d, fv, 0.0, d]
	elif k.altura == "baixa" and k.plano == "geral" and k.foco.size() == 1 and P.coisas.has(k.foco[0]) and onde(k.foco[0], t)[0].y > 4:   # gigante no ar: lente no meio da rua, com os predios em volta para dar o tamanho
		var w := onde(k.foco[0], t); var d := lerpf(23, 20, z); var de: Vector3 = Vector3(w[0].x, 0, w[0].z) + Vector3(sin(deg_to_rad(az)), 0, cos(deg_to_rad(az))) * d + Vector3(0, 1, 0); var b0 := deg_to_rad(9); var b1 := atan((w[0].y + P.coisas[k.foco[0]].alt * w[1] - 1) / d) * 1.06
		var m := (b0 + b1) * .5; var ru := Vector3(w[0].x - de.x, 0, w[0].z - de.z).normalized(); c = [de, de + (ru * cos(m) + Vector3(0, sin(m), 0)) * d, rad_to_deg(b1 - b0), 0.0, d]
	if k.move == "zoom": c = zoom_comico(c, t, k.golpe + k.t0 if k.golpe != null else lerpf(k.t0, k.t1, .45), .70)
	elif k.golpe != null: c = pancada(c, t, k.t0 + k.golpe, k.forca * (1.0 if k.vista < 5 else 4.0))
	filma(c, t, .012 if k.move != "segue" else .025, 1.0 if k.vista < 6 else .55)
