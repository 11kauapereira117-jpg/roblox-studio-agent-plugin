extends "res://cena21.gd"
# DIRETOR V2.2: tudo da V2.1 + "caes", "guias" e, por pessoa, "coleira", "puxado", "leva_cao". Formato em v22/LEIA.md
func _lista(q) -> Array: return q if q is Array else [[0, q]]
func alvo_de(q, P: Dictionary, s: float) -> Vector3:
	if q is String:
		var k: PackedStringArray = q.split("."); var o: String = k[1] if k.size() > 1 else "cabeca"
		if P.get("caes", {}).has(k[0]):
			var c: Dictionary = P.caes[k[0]]; var x: Cao = caes[P.nome + k[0]]; var sobe := 0.0
			if o == "rosto": o = "cabeca"; sobe = .5
			if c.has("colo") or c.has("preso"): return x.cabeca0 if x.cabeca0 != Vector3.ZERO else alvo_de(c.colo.quem + ".cabeca", P, s) if c.has("colo") else Vector3(0, 1, 0)
			var y: float = {"cabeca": x.J.cabeca.y + x.f.centro_cab[1], "corpo": x.J.peito.y, "pe": .05}[o] * x.e; y += sobe * clampf(1.25 - y, 0, 1); return x.lugar(s) + Vector3(0, y, 0) + (Basis(Vector3.UP, x.no("g", s)) * Vector3(0, 0, x.J.cabeca.z * x.e) if o == "cabeca" else Vector3.ZERO)
		if P.get("gente", {}).has(k[0]) and not gente.has(P.nome + k[0]):          # a pessoa ainda nao entrou em cena (primeiro quadro): usa o lugar escrito
			var e: Array = P.gente[k[0]].get("em", [0, 0]); if e[0] is Array: e = [e[0][1], e[0][2]]
			return Vector3(e[0], 1.45, e[1])
	return super.alvo_de(q, P, s)
func ponto_de(q, P: Dictionary, s: float) -> Vector3:                        # aceita tambem {cao, osso|"boca"|"argola"|"nariz", de}
	if q is Dictionary and q.has("cao"):
		var x: Cao = caes[P.nome + q.cao]; if x.ultimo != s: vive_cao(P, q.cao, s)
		var d := v3(q.get("de", [0, 0, 0])); var o: String = q.get("osso", "cabeca"); return x.boca_() if o == "boca" else (x.argola() if o == "argola" else (x.de_repouso("cabeca", x.f.nariz) if o == "nariz" else x.ponto(o, d)))
	if q is Dictionary and q.has("quem") and not gente.has(P.nome + q.quem): return alvo_de(q.quem + ".cabeca", P, s)
	return super.ponto_de(q, P, s)
func cria_caes(P: Dictionary, dur: float) -> void:
	for k in P.get("caes", {}):
		var g: Dictionary = P.caes[k]; var x := cao(P.nome + k, g.r, g.get("veste", ["coleira:D8413A"]), absf(k.hash() % 97) * .13); var y: float = .062 + g.get("y", 0.0)
		var em: Array = g.get("em", [0, 0]); em = em if em[0] is Array else [[0, em[0], em[1]]]; x.K_cam = em.map(func(q): var r := [q[0], Vector3(q[1], y, q[2])]; r.append_array(q.slice(3)); return r)
		if g.has("giro"): x.K_vira = _lista(g.giro).map(func(q): return [q[0], deg_to_rad(q[1])] + q.slice(2))
		x.K_faz = _lista(g.get("faz", "em_pe")); x.K_sente = _lista(g.get("sente", "calmo")); x.K_late = g.get("late", []); x.K_pula = g.get("pula", []); x.K_lambe = g.get("lambe", []); x.K_olha = _lista(g.get("olha", [[0, null]])).map(func(q): return _mira(q, P)); x.desliza = g.get("desliza", false)
		x.K_apoio = g.get("apoio", []).map(func(q): return [q[0], q[1], q[2], func(z): return ponto_de(q[3], P, z)]); x.pronto(dur + .8, g.get("esc", 1.0), g.get("marcha", "auto"))
func pega_no_colo(x: Cao, h_: Ator, c: Dictionary, s: float) -> Transform3D:  # onde o cachorro fica no corpo da pessoa. modo: bracos (deitado no peito) | abraco (de frente, cabeca no ombro) | mochila (nas costas) | alto (erguido na frente)
	var T := h_.osso("torso"); var B := T.basis.orthonormalized(); var v: Array = h_.vol.torso; var e: float = x.e; var fr: float = v[0].z + v[1].z; var y0: float = v[0].y; var m: String = c.get("modo", "bracos"); var c_ := v3(c.get("de", [0, 0, 0])); var D: Transform3D; var larg: float = x.f.larg * e; var q := 1.0 if c.get("lado", "E") == "E" else -1.0; var meio: Vector3 = x.J.lombo * e
	match m:
		"bracos": var b := Basis(Vector3.UP, q * 1.30) * Basis(Vector3.RIGHT, -.10); D = Transform3D(b, Vector3(0, y0 + .03, fr + larg * .92) - b * meio)
		"abraco": var b := Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, -1.02); D = Transform3D(b, Vector3(q * .10, y0 + .06, fr + x.f.H * .30 * e) - b * meio)
		"mochila": var b := Basis(Vector3.RIGHT, -.95); D = Transform3D(b, Vector3(0, y0 + .10, v[0].z - v[1].z - .17) - b * meio)
		"alto": var b := Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, -.55); D = Transform3D(b, Vector3(0, y0 + .20, fr + .30) - b * meio)
	D.origin += c_; var bal := .035 * sin(s * 9.0) * smoothstep(1.0, 3.0, h_.no("v", s)); return Transform3D(B * D.basis * Basis(Vector3.RIGHT, bal * 2) * Basis.from_scale(Vector3.ONE * e), T * D.origin + Vector3(0, bal, 0))
func fixo_de(P: Dictionary, k: String, s: float) -> Variant:
	var g: Dictionary = P.caes[k]; var x: Cao = caes[P.nome + k]
	if g.has("colo") and s >= g.colo.get("t", -9.0) and s < g.colo.get("ate", 999.0):
		var F := pega_no_colo(x, gente[P.nome + g.colo.quem], g.colo, s); if not g.colo.has("t"): return F
		var w := smoothstep(0.0, g.colo.get("dur", .35), s - g.colo.t); if w >= 1: return F
		var de := Transform3D(Basis(Vector3.UP, x.no("g", s)) * Basis.from_scale(Vector3.ONE * x.e), x.lugar(s)); if g.colo.has("vem"): de.origin = v3(g.colo.vem)
		var r := de.orthonormalized().interpolate_with(F.orthonormalized(), w); r.origin.y += .16 * sin(PI * w); return Transform3D(r.basis * Basis.from_scale(Vector3.ONE * x.e), r.origin)
	if g.has("preso"): var T: Transform3D = movidos[g.preso.em]; return Transform3D(T.basis.orthonormalized() * eu(g.preso.get("rot", [0, 0, 0])) * Basis.from_scale(Vector3.ONE * x.e), T * v3(g.preso.de))
	return null
func vive_cao(P: Dictionary, k: String, s: float) -> void: var x: Cao = caes[P.nome + k]; x.fixo = fixo_de(P, k, s); x.viver(s)
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var novo := not P.has("_g"); if novo: cria_caes(P, dur)
	for k in P.get("caes", {}): var g: Dictionary = P.caes[k]; if not g.has("colo") and not g.has("preso"): caes[P.nome + k].fixo = null; caes[P.nome + k].viver(agora16 - P.t)
	var G := super.elenco(P, dur)
	if novo:
		for k in G:
			var g: Dictionary = G[k]; var x: Ator = gente[P.nome + k]
			if g.has("puxado"): puxa(P, x, g.puxado)
			if g.has("senta"): var se: Array = g.senta; x.corpo21.append(func(z: float): var w: float = x.macio(se[0], se[0] + .22, z) * (1 - x.macio(se[1], se[1] + .3, z)); x.desce21 += (.36 + .05 * volta(z - se[0] - .2, 16, 8)) * w; x.quadril.position.z -= .20 * w; torce(x, "torso", Vector3(.10 * w, 0, 0)))      # senta no chao: quadril desce e recua, joelhos sobem
			for q in P.get("caes", {}): if P.caes[q].has("colo") and P.caes[q].colo.quem == k: segura_cao(P, k, x, q)
		P._sg = agora16
	return G
func puxa(P: Dictionary, x: Ator, q: Dictionary) -> void:                    # {cao, osso, forca, t, ate, trancos:[s,...]}: o tronco cede para onde a guia puxa, a cabeca chega antes e o quadril resiste atras
	x.corpo21.append(func(z: float):
		var w: float = x.macio(q.get("t", -1.0), q.get("t", -1.0) + .25, z) * (1 - x.macio(q.get("ate", 99.0), q.get("ate", 99.0) + .3, z)) * q.get("forca", 1.0); if w <= 0: return
		var al := ponto_de({"cao": q.cao, "osso": q.get("osso", "boca")}, P, z); var d := Basis(Vector3.UP, -float(x.no("g", z))) * (al - x.lugar(z)); d.y = 0; d = d.normalized(); var k: float = .50 + .07 * sin(z * 13.0); for t in q.get("trancos", []): k += .42 * volta(z - t, 14, 6)
		torce(x, "torso", Vector3(d.z, 0, -d.x) * k * w); torce(x, "cabeca", Vector3(d.z * -.30, 0, -d.x * .22) * w * (.8 + k * .5)); x.quadril.position += Vector3(-d.x, 0, -d.z) * .15 * w; x.desce21 += .055 * w)
func segura_cao(P: Dictionary, k: String, x: Ator, q: String) -> void:       # as duas maos apoiam o cachorro: uma no peito, outra na anca; seguem o corpo dele
	var c: Dictionary = P.caes[q].colo; var m: String = c.get("modo", "bracos"); if m == "mochila" or c.get("maos", true) == false: return
	var y: Cao = caes[P.nome + q]; var t: float = c.get("t", -1.0); var ate: float = c.get("ate", 999.0); var s_ := 1.0 if c.get("lado", "E") == "E" else -1.0
	for l in ["E", "D"]:
		var lado := 1.0 if l == "E" else -1.0
		var onde := func(z: float) -> Array:
			var T := pega_no_colo(y, x, c, z); var J: Dictionary = y.J; var L: float = y.f.larg; var p: Vector3; var n: Vector3
			if m == "bracos": p = (J.peito if lado == s_ else J.pelve) + Vector3(0, -y.f.H * .16, 0); n = Vector3(-s_ * .75, -.65, 0); p = p + Vector3(-s_ * L * .72, -y.f.H * .10, 0)
			elif m == "abraco": p = (J.lombo if lado == s_ else J.pelve) + Vector3(0, y.f.H * (.13 if lado == s_ else -.02), 0); n = Vector3(0, .8, -.6) if lado == s_ else Vector3(0, -.2, -1); p += n * L * .35
			else: p = J.peito + Vector3(-lado * L * .95, -y.f.H * .10, 0); n = Vector3(-lado, -.1, 0)
			return [T * p + (T.basis.orthonormalized() * n.normalized()) * .040 * x.e_corpo, T.basis.orthonormalized() * n.normalized()]
		x.k_toca.append([t, ate, l, func(z): return onde.call(z)[0]]); x.palmas.append([t, ate, l, func(z): var r: Array = onde.call(z); var B := x.osso("torso").basis.orthonormalized(); return [r[1], B * Vector3(-lado, .35, .2)]])
func coleira(x: Ator, cor: String, s: float, q := "") -> Array:                       # aro no pescoco com plaquinha; devolve [argola da frente, argola de tras]
	var T := x.osso("torso"); var y: Vector3 = x.base.cabeca; var o: MeshInstance3D = pega("aro22", func(): var o_ := MeshInstance3D.new(); var m := TorusMesh.new(); m.inner_radius = .84; m.outer_radius = 1.0; m.rings = 40; m.ring_segments = 14; o_.mesh = m; cid.add_child(o_); return o_); var c: Dictionary = x.get_meta("col") if x.has_meta("col") else ({"r": .232, "y": .035, "z": .02} if q.begins_with("BETO") else {"r": .198, "y": .02, "z": .0})
	o.visible = true; o.material_override = material("m22_couro:" + cor); var k: Transform3D = T * Transform3D(Basis(Vector3.RIGHT, .10), y + Vector3(0, c.y, c.z)); o.transform = k * Transform3D(Basis.from_scale(Vector3(c.r, .24, c.r * 1.02)), Vector3.ZERO)
	var f := k * Vector3(0, -.012, c.r * 1.05); var gx: float = x.no("g", s); var b := Basis(Vector3.UP, gx) * Basis(Vector3(0, 0, 1), .12 * sin(s * 5 + x.sem)); for z_ in [[-.022, -.028], [.022, -.028], [-.022, -.052], [.022, -.052]]: disco(f + b * Vector3(z_[0], z_[1], .012), .0175, "F2C84A", b)
	disco(f + b * Vector3(0, -.040, .012), .026, "F2C84A", b); return [f, k * Vector3(0, .0, -c.r * 1.05)]
func disco(p: Vector3, r: float, cor: String, b: Basis) -> void: var o: MeshInstance3D = pega("disco22", func(): var q := MeshInstance3D.new(); q.mesh = bola22; cid.add_child(q); return q); o.visible = true; o.material_override = material("m16_metal:" + cor); o.transform = Transform3D(b * Basis.from_scale(Vector3(r, r, r * .35)), p)
func filma(c: Array, t := 0.0, mao := .010, desf := 1.6, faixa := -1.0) -> void:      # depois das pessoas e antes de fechar o quadro: colo, coleiras e guias
	var i := 0; while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; var s: float = t - P.t; var arg := {}
	for k in P.get("caes", {}):
		var g: Dictionary = P.caes[k]; var x: Cao = caes[P.nome + k]
		if g.has("colo") or g.has("preso") or g.has("apoio"): vive_cao(P, k, s)     # depois das pessoas: a pata encosta onde elas estao agora
		if x.fixo == null:                                                   # sombra de contato: uma por pata dos importantes, uma pelo corpo nos outros
			if g.get("foco", false): for l in Cao.PERNAS: var p := x.osso(l).origin; mancha(Vector3(p.x, p.y - .10 * x.H * x.e, p.z), .12 * x.H * x.e + .03, .55, .062 + g.get("y", 0.0))
			mancha(x.lugar(s), .42 * x.LL * x.e, .42, .062 + g.get("y", 0.0))
	for k in P.get("caes", {}):                                              # "boca": [[peca, esc, [giro,inclina,rola], de, ate, [x,y,z]]] = o que o cachorro leva nos dentes
		for e in P.caes[k].get("boca", []):
			if s < (e[3] if e.size() > 3 else -1.0) or s > (e[4] if e.size() > 4 else 999.0): continue
			var x: Cao = caes[P.nome + k]; var o := ob(e[0], Vector3.ZERO); var b := x.osso("cabeca").basis.orthonormalized(); o.transform = Transform3D(b * eu(e[2]) * Basis.from_scale(Vector3.ONE * e[1]), x.boca_() + b * v3(e[5] if e.size() > 5 else [0, 0, 0]))
	for k in P.get("_g", {}): var g: Dictionary = P._g[k]; if g.has("coleira"): arg[k] = coleira(gente[P.nome + k], g.coleira, s, g.q)
	for q in P.get("guias", []):                                             # {de: ponto, para: pessoa, tras: true, comp, cor, t, ate}
		if s < q.get("t", -1.0) or s > q.get("ate", 999.0): continue
		var b: Vector3 = arg[q.para][1 if q.get("tras", false) else 0] if q.para is String else ponto_de(q.para, P, s); guia(ponto_de(q.de, P, s), b, q.get("comp", 1.6), q.get("cor", "D8413A"), t, q.get("grossa", maxf(.013, .0056 * float(P.camera.vista))))
	super.filma(c, t, mao, desf, faixa)
