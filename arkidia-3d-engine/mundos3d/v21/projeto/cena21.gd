extends "res://base21.gd"
# DIRETOR V2.1: tudo da V2.0 + contato de verdade. No plano: "contato" [{tipo: "abraco", a, b, t, ate}]. Por pessoa: "carrega", "reage", "peso", "continua". Formato em v21/LEIA.md
func _pessoa(P: Dictionary, k: String) -> Dictionary: return P.gente[k]
func _vol(g: Dictionary) -> Dictionary: return Ator.volume_de(g.q, sup12[g.q])
func _chaves(q) -> Array: return q if q is Array and not q.is_empty() and q[0] is Array else [[0, q]]
func prepara(i: int) -> void:                                              # acerta o papel antes de criar o ator; sempre da o mesmo resultado, em qualquer ordem de desenho
	var P: Dictionary = C.planos[i]
	if P.has("_p") or not P.has("gente"): return
	P._p = true
	for k in P.gente:
		var g: Dictionary = P.gente[k]
		if not g.get("continua", false) or i == 0: continue
		prepara(i - 1); var o: Dictionary = C.planos[i - 1].get("gente", {}).get(k, {}); var d: float = P.t - C.planos[i - 1].t
		if o.is_empty(): continue
		for c in ["em", "giro", "faz", "sente", "olha", "reage", "carrega", "esc", "data", "vira", "q"]:   # corpo segue de onde estava: mesma posicao, gesto no meio, balanco no meio
			if not o.has(c): continue
			if c in ["esc", "q", "vira"]:
				if not g.has(c): g[c] = o[c]
				continue
			if c == "carrega":
				if not g.has(c):
					var r: Dictionary = o[c].duplicate(); r.erase("_onde"); r.t = r.get("t", -9.0) - d; if r.has("ate"): r.ate -= d
					g[c] = r
				continue
			var velho: Array = ([[0, o.em[0], o.em[1]]] if c == "em" and not o.em[0] is Array else _chaves(o[c])).map(func(q): var z: Array = q.duplicate(); z[0] = z[0] - d; return z)
			var novo: Array = [] if not g.has(c) else ([[0, g.em[0], g.em[1]]] if c == "em" and not g.em[0] is Array else _chaves(g[c]))
			var corte: float = novo[0][0] if novo.size() else 99.0; g[c] = velho.filter(func(q): return q[0] < corte) + novo
	for c in P.get("contato", []):
		if c.tipo != "abraco": continue
		var A: Dictionary = P.gente[c.a]; var B: Dictionary = P.gente[c.b]; var va := _vol(A); var vb := _vol(B); var ea: float = A.get("esc", 1.0); var eb: float = B.get("esc", 1.0)
		var ka: Array = A.em if A.em[0] is Array else [[0, A.em[0], A.em[1]]]; var kb: Array = B.em if B.em[0] is Array else [[0, B.em[0], B.em[1]]]
		var pb := Vector3(kb[-1][1], 0, kb[-1][2]); var de := Vector3(ka[0][1], 0, ka[0][2]); var d := (pb - de).normalized()
		var dist: float = ((va.torso[0].z + va.torso[1].z) * ea + (vb.torso[0].z + vb.torso[1].z) * eb) * .96
		var largo: float = (va.cabeca[1].x * ea + vb.cabeca[1].x * eb) * .92; var lado: float = maxf(0.0, largo - .20 * (ea + eb) * .5) if c.get("cabecas", true) else 0.0
		var x_ := Vector3.UP.cross(d); var fim := pb - d * dist + x_ * minf(lado, .34 * (ea + eb) * .5); var gi := rad_to_deg(atan2(d.x, d.z)); var t: float = c.get("t", .4)
		ka = ka.filter(func(q): return q[0] < t - .05)
		if ka.is_empty(): ka = [[t - .5, de.x, de.z]]
		ka.append([t, fim.x, fim.z, "chega"]); A.em = ka; A.giro = (_chaves(A.giro) if A.has("giro") else []).filter(func(q): return q[0] < t - .3) + [[t - .3, gi]]; B.giro = (_chaves(B.giro) if B.has("giro") else []).filter(func(q): return q[0] < t - .45) + [[maxf(0.0, t - .45), gi + 180]]
func torce(x: Ator, o: String, ang: Vector3) -> void: x.p[o].quaternion = x.p[o].quaternion * Quaternion(Vector3.UP, ang.y) * Quaternion(Vector3.RIGHT, ang.x) * Quaternion(Vector3(0, 0, 1), ang.z)
func volta(z: float, f := 9.0, m := 4.0) -> float: return exp(-z * m) * sin(z * f) if z > 0 else 0.0      # balanco que morre
func abraca(P: Dictionary, c: Dictionary) -> void:
	var t: float = c.get("t", .4); var ate: float = c.get("ate", 99.0); var par := [gente[P.nome + c.a], gente[P.nome + c.b]]
	for i in 2:
		var x: Ator = par[i]; var y: Ator = par[1 - i]; var f: float = c.get("forca", 1.0); var re: float = y.e_corpo / x.e_corpo
		x.corpo21.append(func(z: float):
			var w: float = x.macio(t - .22, t + .22, z) * (1 - x.macio(ate, ate + .35, z)); x.cotovelo = w; var b := volta(z - t) * f
			torce(x, "torso", Vector3((.05 if i == 0 else .02) + (.10 if i == 0 else -.13) * b + .22 * clampf(1 - re, -.4, .6) * -1.0, 0, -.13 + .025 * sin(z * 2.2)) * w)
			torce(x, "cabeca", Vector3(.10, -.10, -.10) * w); x.quadril.position.z -= .05 * b * (1 if i == 1 else -1); x.desce21 += .02 * w + .03 * maxf(0, b))
		for q in [["E", -1.0, .80, -.12], ["D", 1.0, -.30, -.08]]:
			var onde := func(_z): return y.alcanca(x, q[0], q[1], clampf(q[2] / re + (1 / re - 1) * .8, -.6, .92), .072 * x.e_corpo)
			x.k_toca.append([t + q[3], ate, q[0], func(z): return onde.call(z)[0]]); x.palmas.append([t + q[3], ate, q[0], func(z): var r: Array = onde.call(z); return [r[2], r[1]]])
		x.vizinhos.append(y)
func carrega(P: Dictionary, k: String, x: Ator, L: Dictionary) -> void:    # {peca, tam: [largura, altura, fundo], esc, t, de, ate, para, peso 0 a 1}
	var o_ := ob(L.peca, Vector3(0, -99, 0)); var cx: AABB = o_.mesh.get_aabb(); var es_: float = L.get("esc", 1.0); L._centro = -cx.get_center() * es_     # medida da propria peca
	if not L.has("tam"): L.tam = [cx.size.x * es_, cx.size.y * es_, cx.size.z * es_]
	var t: float = L.get("t", -9.0); var ate: float = L.get("ate", 999.0); var peso: float = L.get("peso", .3); var m: Array = L.tam; var e := x.e_corpo
	var mao := func(z: float) -> float: return (x.macio(t, t + .50, z) if L.has("de") else 1.0) * (1 - (x.macio(ate, ate + .50, z) if L.has("para") else 0.0))      # 0 no chao, 1 no peito
	var onde := func(z: float) -> Transform3D:
		var T := x.osso("torso"); var v: Array = x.vol.torso; var w: float = mao.call(z); var alto := Transform3D(T.basis.orthonormalized(), T * Vector3(0, minf(v[0].y - .02 - .10 * peso, v[0].y + v[1].y - .10 - m[1] * .5 / e), v[0].z + v[1].z + m[2] * .5 / e))
		if w >= 1.0: return alto
		var q: Array = L.de if z < t + .6 and L.has("de") else L.para; var chao := Transform3D(Basis(Vector3.UP, x.raiz.rotation.y), v3(q) + Vector3(0, m[1] * .5, 0)); var r := chao.interpolate_with(alto, w); r.origin.y += .06 * sin(PI * w); return r
	L._onde = onde
	x.corpo21.append(func(z: float):
		var w: float = mao.call(z); var perto: float = x.macio(t - .45, t - .02, z) if L.has("de") else 1.0; perto *= 1 - (x.macio(ate + .5, ate + .85, z) if L.has("para") else 0.0); var baixa: float = (1 - w) * perto; var anda: float = clampf(x.no("v", z), 0, 1.5)
		torce(x, "torso", Vector3(.98 * baixa - (.05 + .20 * peso) * w * perto + .05 * peso * anda * sin(x.no("f", z) * TAU * 2), 0, .07 * peso * anda * sin(x.no("f", z) * TAU) * w)); torce(x, "cabeca", Vector3(-.30 * baixa + .10 * peso * w, 0, 0)); x.desce21 += .22 * baixa + .045 * peso * w * perto + .05 * peso * absf(volta(z - t - .45, 10, 5)); x.quadril.position.z += .06 * peso * w * perto - .10 * baixa)
	for l in ["E", "D"]: x.k_toca.append([t if L.has("de") else -1.0, ate + (.5 if L.has("para") else 0.0), l, func(z): return (onde.call(z) as Transform3D) * Vector3((m[0] * .5 + .03 * e) * (1 if l == "E" else -1), -m[1] * .12, -m[2] * .30)])
func reage(x: Ator, L: Array) -> void:                                     # [[t, dx, dz, forca]]: percebe, leva o golpe, a cabeca chega atrasada, os joelhos seguram, volta
	x.corpo21.append(func(z: float):
		for q in L:
			var u: float = z - q[0]; if u < -.16 or u > 1.6: continue
			var d := Basis(Vector3.UP, -float(x.no("g", z))) * Vector3(q[1], 0, q[2]).normalized(); var f: float = q[3] if q.size() > 3 else 1.0
			var antes: float = sin(PI * clampf((u + .16) / .20, 0, 1)) if u < .04 else 0.0; var g: float = (1 - exp(-u * 26)) * exp(-u * 4.2) * (1 + .5 * sin(u * 11)) if u > 0 else 0.0; var c: float = (1 - exp(-(u - .05) * 26)) * exp(-(u - .05) * 5) if u > .05 else 0.0
			var k: float = f * (g - .16 * antes); torce(x, "torso", Vector3(d.z, 0, -d.x) * .46 * k); torce(x, "cabeca", Vector3(d.z, 0, -d.x) * f * (.40 * c - .30 * g)); x.quadril.position += Vector3(d.x, 0, d.z) * .085 * k; x.desce21 += .07 * f * absf(g) + .02 * antes)
func pesa(x: Ator, L: Array) -> void:                                      # [[t, lado]] -1 a 1: o quadril vai para cima de um pe e o ombro compensa
	x.corpo21.append(func(z: float): var w: float = curva(L, z)[0] * (1 - clampf(x.no("v", z), 0, 1)); x.quadril.position.x += .055 * w; torce(x, "torso", Vector3(0, 0, .085 * w)); torce(x, "cabeca", Vector3(0, 0, -.05 * w)); x.desce21 += .008 * absf(w))
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var novo := not P.has("_g")
	if novo: prepara(int(P.nome.trim_prefix("P")))
	var G := super.elenco(P, dur)
	if novo:
		P._antes = []
		for k in G:
			var g: Dictionary = G[k]; var x: Ator = gente[P.nome + k]; x.firme = g.get("firme", true)
			if g.has("peso"): pesa(x, _chaves(g.peso))
			if g.has("reage"): reage(x, g.reage)
			if g.has("carrega"): carrega(P, k, x, g.carrega); P._antes.append(k)
			for q in g.get("toca", []): if q[3] is Dictionary and q[3].has("quem") and not q[3].quem in P._antes: P._antes.append(q[3].quem)
		for c in P.get("contato", []):
			if c.tipo == "abraco": abraca(P, c); P._antes.append_array([c.a, c.b, c.a])
	var s: float = agora16 - P.t
	for k in P._antes: gente[P.nome + k].viver(s)                          # quem e tocado ja esta na pose DESTE quadro quando a mao procura
	for k in G: if G[k].has("carrega"): var L: Dictionary = G[k].carrega; var o := ob(L.peca, Vector3.ZERO); var T: Transform3D = L._onde.call(s); o.transform = T * Transform3D(Basis.from_scale(Vector3.ONE * L.get("esc", 1.0)), L._centro)
	return G

# ---------- GIGANTE DO ELENCO: sai da neblina e ganha luz no rosto (so ele e grande o bastante para receber)
var luz_g: OmniLight3D
func pose(t: float) -> void:
	super.pose(t); var i := 0; var maior: Ator = null; var e := 6.0
	while i < C.planos.size() - 1 and agora16 >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]
	for k in P.get("_g", {}):
		if P._g[k].get("esc", 1.0) > e: e = P._g[k].esc; maior = gente[P.nome + k]
	if luz_g == null: luz_g = OmniLight3D.new(); luz_g.shadow_enabled = false; luz_g.omni_attenuation = .8; luz_g.light_color = Color(1, .86, .70); add_child(luz_g)
	luz_g.visible = maior != null
	if maior != null:
		var T := maior.osso("cabeca"); var o := T.basis.orthonormalized()
		luz_g.position = T.origin + o * Vector3(-.42, .55, 1.0) * e; luz_g.omni_range = 1.7 * e; luz_g.light_energy = P.get("luz_gigante", 3.2)
		amb.fog_depth_end = maxf(amb.fog_depth_end, foco * 1.3 + 48 + e * 9)
