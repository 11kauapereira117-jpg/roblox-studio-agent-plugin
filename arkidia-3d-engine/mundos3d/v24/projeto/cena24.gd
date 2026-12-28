extends "res://cena23.gd"
# DIRETOR V2.4: tudo da V2.3 + "furo", "magia" (giz que vira objeto), "onibus", "filhos" e, por pessoa, "agacha". Formato em v24/LEIA.md
var pronto24 := -1.0; var DES := {}
func nasce24(u: float) -> float: return 0.0 if u <= 0 else (1.0 if u >= 1 else 1 + 2.4 * pow(u - 1, 3) + 1.4 * pow(u - 1, 2))
func poe24(n: String, T: Transform3D, sombra := true, chao := .062) -> MeshInstance3D:
	var o := ob(n, Vector3.ZERO); o.transform = T
	if sombra: assenta(o, chao, .5)
	return o
func T6(c: Array) -> Transform3D: return Transform3D(eu([c[3], c[4], c[5]]), Vector3(c[0], c[1], c[2]))
func pose(t: float) -> void: pronto24 = -1.0; super.pose(t)
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var s := agora16 - float(P.t)
	if pronto24 != agora16: pronto24 = agora16; monta24(P, s)
	var G := super.elenco(P, dur)
	if not P.has("_a24"):
		P._a24 = true
		for k in G:
			var g: Dictionary = P.gente[k]; var x: Ator = gente[P.nome + k]; if not g.has("agacha"): continue
			var q: Array = g.agacha; x.corpo21.append(func(z: float): var w: float = x.macio(q[0], q[0] + .25, z) * (1 - x.macio(q[1], q[1] + .3, z)); x.desce21 += (q[2] if q.size() > 2 else .34) * w; x.quadril.position.z -= .16 * w; torce(x, "torso", Vector3((q[3] if q.size() > 3 else .55) * w, 0, 0)); torce(x, "cabeca", Vector3(-.30 * w, 0, 0)))
	return G
func monta24(P: Dictionary, s: float) -> void:
	if DES.is_empty(): DES = C.get("desenhos", {})
	for f in P.get("furo", []):                                              # {em:[x,z], r: numero|[[t,r],...], fundo}
		var r: float = cv(f.r, s)[0]; if r < .02: continue
		furos.append(Vector4(f.em[0], f.em[1], r, 0)); var y: float = clampf(r / f.get("cheio", 2.8), .05, 1); var o := ob("poco24", Vector3.ZERO); o.transform = Transform3D(Basis.from_scale(Vector3(r, y, r)), Vector3(f.em[0], 0, f.em[1])); o = ob("borda24", Vector3.ZERO); o.transform = Transform3D(Basis.from_scale(Vector3(r, 1.0, r)), Vector3(f.em[0], .012, f.em[1]))
	var B: Array = [] if not P.has("onibus") else (P.onibus if P.onibus is Array else [P.onibus])
	for i in B.size(): onibus(B[i], s, "bus" if i == 0 else "bus%d" % i)
	var M: Dictionary = P.get("magia", {})
	for k in M: magia(P, k, M[k], s)
	for f in P.get("filhos", []):                                            # [peca, em, [x,y,z], [giro,incl,rola], [eixo, voltas por segundo] ou nulo, tamanho]
		if not movidos.has(f[1]): continue
		var b := eu(f[3]); if f.size() > 4 and f[4]: b = Basis({"x": Vector3.RIGHT, "y": Vector3.UP, "z": Vector3.BACK}[f[4][0]], (cv(f[4][1], s)[0] if f[4][1] is Array else s * f[4][1]) * TAU) * b
		poe24(f[0], movidos[f[1]] * Transform3D(b * Basis.from_scale(Vector3.ONE * (f[5] if f.size() > 5 else 1.0)), v3(f[2])), false)
func onibus(q: Dictionary, s: float, nome: String) -> void:                  # {chaves:[[t,x,y,z,giro,incl,rola]], mola:[[t,sobe,incl,rola]], freio:[[t,graus]], roda:[[t,voltas]] (senao gira sozinha), cai:[[t,quanto a roda da frente pende]]}
	var T := T6(curva(q.chaves, s)); var m: Array = cv(q.mola, s) if q.has("mola") else [.012 * sin(s * 31), .10 * sin(s * 23), .15 * sin(s * 19)]
	var B := T * Transform3D(eu([0, m[1], m[2]]), Vector3(0, m[0], 0)); movidos[nome] = B; movidos[nome + "_eixo"] = T; poe24("onibus24", B, false); var gira_: float = cv(q.roda, s)[0] if q.has("roda") else andado(q.chaves.map(func(c): return [c[0], c[1], c[3]]), s) / 3.27; var pende: float = cv(q.cai, s)[0] if q.has("cai") else 0.0
	for z in [0.0, 4.62]: for x in [1.08, -1.08]: poe24("rodabus24", T * Transform3D(Basis(Vector3.RIGHT, (gira_ if z == 0.0 else gira_ + (s * q.get("solta", 0.0))) * TAU), Vector3(x, .52 - (pende if z else 0.0), z)), false)
	poe24("freio24", B * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(cv(q.freio, s)[0] if q.has("freio") else 38.0)), Vector3(.14, .74, 4.75)), false)
	for z in [-1.0, .8, 2.4, 4.2, 5.6]: var p := T * Vector3(0, 0, z); if p.y > -.3 and p.y < 2.5: mancha(Vector3(p.x, .062, p.z), 1.7, .50 * (1 - p.y / 2.6))
# giz que vira objeto. {giz: nome do desenho, peca (uma ou lista), em:[x,y,z], giro, esc, risca:[t0,t1], nasce:[t,dur], levanta:[t,dur], anda:[[t,x,y,z,giro,incl,rola]] (soma), apaga:[t,dur], sopra, giz_sai:t, gz (tamanho do desenho), chao, deitado}
func magia(P: Dictionary, k: String, q: Dictionary, s: float) -> void:
	var L: Array = DES[q.giz]; var e: float = q.get("esc", 1.0); var ee: float = q.get("gz", e); var p := v3(q.em); var pared: float = q.get("parede", -90.0); var TD := Transform3D(eu([q.get("giro", 0), pared, 0]) * Basis.from_scale(Vector3(ee, ee, 1)), p); var r: Array = q.get("risca", [-9, -8]); var u: float = clampf((s - r[0]) / maxf(.01, r[1] - r[0]), 0, 1); var n: Array = q.get("nasce", [999, 1]); var brilho: float = 1.0 if s > r[1] and s < n[0] + n[1] * .45 else 0.0; var sai: float = q.get("giz_sai", n[0] + n[1] * .9); var some: float = clampf((s - sai) / .35, 0, 1); if q.has("esfrega"): some = clampf((s - q.esfrega[0]) / (q.esfrega[1] - q.esfrega[0]), 0, 1); brilho = 0
	var pt := TD.origin
	if some < 1: pt = risco(L, TD, u, brilho, s, some)
	if q.has("esfrega") and some > 0 and some < 1: pt = ponta_de(L, TD, some); po_giz(pt, s, 16, .55, 1.0)
	movidos["ponta_" + k] = Transform3D(Basis(), pt)
	if u > .02 and u < 1: po_giz(pt, s, 10, .32, 1.0)
	if q.has("peca") and s > n[0]:
		var w: float = (s - n[0]) / n[1]; var cresce: float = nasce24(w); var lv: Array = q.get("levanta", [n[0], n[1]]); var l: float = 0.0 if q.get("deitado", false) else nasce24((s - lv[0]) / lv[1]); var ap: Array = q.get("apaga", [999, 1]); var z: float = clampf((s - ap[0]) / ap[1], 0, 1); var a_: Array = curva(q.anda, s) if q.has("anda") else [0, 0, 0, 0, 0, 0]
		var B := eu([q.get("giro", 0) + a_[3], 0, 0]) * eu([0, a_[4], a_[5]]) * Basis(Vector3.RIGHT, deg_to_rad(pared) * (1 - l)); var ez := maxf(.02, cresce); var enc: float = 1 - z * z; var T := Transform3D(B * Basis.from_scale(Vector3(e * lerpf(.94, 1, minf(cresce, 1)) * enc, e * lerpf(.94, 1, minf(cresce, 1)) * enc, e * ez * enc)) * Basis(Vector3.UP, deg_to_rad(q.get("vira", 0.0))), p + Vector3(a_[0], a_[1], a_[2]) + Vector3(0, q.get("sobe", 0.0) * l, 0)); movidos[k] = T
		for pc in (q.peca if q.peca is Array else [q.peca]) if z < 1 else []: veste_giz(poe24(pc, T, q.get("sombra", true), q.get("chao", .062)), maxf(1 - smoothstep(.35, 1.25, w), smoothstep(0, .35, z)))
		if w < 1.6: anel_giz(p, s - n[0], e * q.get("raio", .8))
		if z > 0 and z < 1.0 or s - ap[0] - ap[1] < .5 and s > ap[0]: anel_giz(T.origin + Vector3(0, q.get("raio", .8) * e * .5, 0), s - ap[0], e * q.get("raio", .8))
	else: movidos[k] = Transform3D(Basis.from_scale(Vector3.ONE * .001), p)
func ponta_de(L: Array, T: Transform3D, u: float) -> Vector3:
	var tot := 0.0
	for l in L:
		for i in range(1, l[2].size()): tot += Vector2(l[2][i][0] - l[2][i - 1][0], l[2][i][1] - l[2][i - 1][1]).length()
	var f := tot * u
	for l in L:
		for i in range(1, l[2].size()):
			var a_ := Vector2(l[2][i - 1][0], l[2][i - 1][1]); var b_ := Vector2(l[2][i][0], l[2][i][1]); var d := a_.distance_to(b_)
			if f <= d: var q := a_.lerp(b_, f / maxf(d, 1e-5)); return T * Vector3(q.x, q.y, 0)
			f -= d
	return T.origin
func po_giz(p: Vector3, s: float, n: int, r: float, f: float) -> void:       # po fino que sobe da ponta do giz
	for i in n: var u := fposmod(s * 2.6 + h(i, 81), 1.0); var a_ := h(i, 82) * TAU; var o := ob("grao24", p + Vector3(cos(a_) * r * u, .02 + .34 * f * u * (1.2 - u) * (.5 + h(i, 83)), sin(a_) * r * u), Vector3.ZERO, .022 * (1 - u) * (.6 + h(i, 84))); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func anel_giz(p: Vector3, z: float, r: float) -> void:                       # onda de po quando o desenho ganha corpo ou some
	if z < 0 or z > 1.0: return
	for i in 46: var a_ := i * TAU / 46 + h(i, 85); var v := .5 + h(i, 86); var q := r * (.55 + 1.0 * v * (1 - exp(-z * 4.5))); var o := ob("grao24", p + Vector3(cos(a_) * q, .06 + (1.1 * z * v - 1.3 * z * z) * minf(1.6, r) + .05, sin(a_) * q), Vector3.ZERO, .055 * (1 - z) * (.5 + h(i, 87)) * minf(1.6, .6 + r * .4)); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func fx_gizpo(f: Dictionary, P: Dictionary, s: float, t: float) -> void: if s > f.t and s < f.get("ate", 99.0): po_giz(ponto_de(f.em, P, s), t, int(f.get("n", 12)), f.get("r", .35), 1.0)
func fx_anelgiz(f: Dictionary, P: Dictionary, s: float, _t: float) -> void: anel_giz(ponto_de(f.em, P, s), s - f.t, f.get("r", 1.0))
func _mira(q: Array, P: Dictionary) -> Array:                                # olha tambem aceita {move, de} e {quem, osso}: segue o objeto
	if not q[1] is Dictionary: return super._mira(q, P)
	var r: Array = q.duplicate(); r[1] = (func(z): return ponto_de(q[1], P, z))
	return r
