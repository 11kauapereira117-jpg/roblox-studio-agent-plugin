extends "res://cena22.gd"
# DIRETOR V2.3: tudo da V2.2 + "colosso" (gigante de pessoas), "plateia" (gente pelo chao), "monstro". Formato em v23/LEIA.md
var novo23 := true; var visiveis := []
func cv(q, s: float) -> Array: return (curva(q, s) if q[0] is Array else q) if q is Array else [float(q)]      # aceita numero, lista parada ou chaves [[t, ...]]
func vv(q: Dictionary, k: String, s: float, pad: Array) -> Array: return cv(q[k], s) if q.has(k) else pad
func alvo_de(q, P: Dictionary, s: float) -> Vector3: 
	if q is Dictionary: return ponto_de(q, P, s)
	if q is String and P.get("gente", {}).get(q.split(".")[0], {}).has("preso"):
		var g: Dictionary = P.gente[q.split(".")[0]]; var o: String = q.split(".")[1] if "." in q else "cabeca"; if movidos.has(g.preso.em): return movidos[g.preso.em] * v3(g.preso.de) + movidos[g.preso.em].basis.orthonormalized().y * ({"cabeca": 1.40, "peito": .98, "corpo": .82, "pe": .05}[o] * float(g.get("esc", 1.0)))
	return super.alvo_de(q, P, s)
func andado(K: Array, s: float) -> float:                                    # metros ja andados pela rota (para o pe nao escorregar)
	var d := 0.0; var a0 := curva(K, 0.0); var n := maxi(1, int(s * 30)); for i in n: var b := curva(K, s * (i + 1) / n); d += Vector2(b[0] - a0[0], b[1] - a0[1]).length(); a0 = b
	return d
func corpo(q: Dictionary, s: float, cao_: bool) -> Dictionary:
	var o := {"t": s}; for k in ["agacha", "anda", "corre", "passo", "pontaE", "pontaD", "abano", "alegre"]: if q.has(k): o[k] = (curva(q[k], s)[0] if q[k] is Array else q[k])
	for k in ["torso", "cabeca", "peE", "peD", "patafE", "patafD", "patatE", "patatD"]: if q.has(k): o[k] = v3(curva(q[k], s) if q[k][0] is Array else q[k])
	for k in ["bracoE", "bracoD", "cauda"]: if q.has(k): o[k] = curva(q[k], s) if q[k][0] is Array else q[k]
	if q.has("ritmo"): o.fase = q.get("fase0", 0.0) + s * q.ritmo
	elif q.has("_rota"): o.fase = q.get("fase0", 0.0) + andado(q._rota, s) / ((4.0 * float(o.get("passo", 7.0)) * 1.4) if not cao_ else 52.0)
	else: o.fase = q.get("fase0", 0.0)
	return o
func colosso(c: Dictionary, s: float, cam: Vector3, so_osso := false) -> void:
	var em: Array = c.get("em", [0, 0, 0]); var K: Array = em if em[0] is Array else [[0] + em]; var p := curva(K, s); var to: Array = cv(c.tomba, s) if c.has("tomba") else [0.0, 0.0, 0.0]; var tr: Array = cv(c.treme, s) if c.has("treme") else [0.0]
	var B := Basis(Vector3.UP, deg_to_rad(p[2])) * Basis(Vector3.RIGHT, deg_to_rad(to[0])) * Basis(Vector3(0, 0, 1), deg_to_rad(to[2] if to.size() > 2 else 0.0)); var raiz := Transform3D(B, Vector3(p[0], to[1] + tr[0] * .5 * sin(s * 47), p[1]) + Vector3(tr[0] * .4 * sin(s * 61), 0, 0)); var o: Dictionary = {"t": s + c.get("t0", 0.0), "raiz": raiz, "cam": cam}
	for k in ["forma", "olho", "agita", "sobr"]: if c.has(k): o[k] = cv(c[k], s)[0] if c[k] is Array else float(c[k])
	for k in ["ato", "ato_de", "some_nucleo", "perto", "some", "cabelo_claro"]: if c.has(k): o[k] = c[k]
	if c.has("some_em"): for q in c.some_em: if s >= q[0] and s < q[1]: o.some = o.get("some", []) + q[2]
	if c.has("mira"): var m := cv(c.mira, s); o.mira = Vector2(m[0], m[1])
	if c.has("boca"): o.boca = curva(c.boca, s) if c.boca[0] is Array else c.boca
	if c.has("voa"): var w: Dictionary = c.voa.duplicate(); w.z = s - float(w.t); w.dir = v3(w.get("dir", [0, 3, 26])); o.voa = w
	for z in ["H", "D"]:
		if c.has(z) or z == "H": var q: Dictionary = c.get(z, {}).duplicate(); q._rota = K; o[z] = corpo(q, s, z == "D")
	o.vis = [] if so_osso else visiveis
	multidao.desenha(o, so_osso); for k in multidao.now: movidos["G_" + k] = multidao.now[k]
	if so_osso: return
	for k in ["E", "D"]: if multidao.now.has("pe" + k): var w: Vector3 = multidao.now["pe" + k] * Vector3(3.6 * 1.4 * (1 if k == "E" else -1), 0, 2.4); if w.y < 14: mancha(Vector3(w.x, w.y, w.z), 5.4, .5)
func plateia(q: Dictionary, i0: int, s: float, cam: Vector3) -> void:         # {n, area:[x0,x1,z0,z1], y, ato, olha:[x,z], sem, corre:[vx,vz], cores, livre:[[x,z,r]]}
	var H := func(i: int, k: int) -> float: return fposmod(sin((i + i0 * 977 + q.get("sem", 0) * 131) * 12.9898 + k * 78.233) * 43758.5453, 1.0)
	var L: Array = q.get("livre", []); var A: Array = q.area; var ve: Array = q.get("corre", [0, 0]); var ats: Array = q.ato if q.ato is Array else [q.ato]; var cs: Array = q.get("cores", [])
	for i in int(q.n):
		var x := lerpf(A[0], A[1], H.call(i, 1)); var z := lerpf(A[2], A[3], H.call(i, 2)); if L.any(func(w): return Vector2(x - w[0], z - w[1]).length() < w[2]): continue
		var v: float = .8 + .4 * H.call(i, 3); var vo: Array = q.get("voo", []); x += ve[0] * s * v; z += ve[1] * s * v; var g: float = atan2(ve[0], ve[1]) if ve[0] or ve[1] else (atan2(q.olha[0] - x, q.olha[1] - z) if q.has("olha") else H.call(i, 4) * TAU); g += (H.call(i, 5) - .5) * .5; var y: float = q.get("y", .06); var ato: float = ats[int(H.call(i, 6) * 97) % ats.size()]; if ato == 3: y += absf(sin(s * (5 + 2 * H.call(i, 7)) + H.call(i, 8) * 6)) * .35
		if ato == 4: y -= .42
		var gb := Basis(Vector3.UP, g)
		if vo: var z_: float = maxf(0, s - vo[3] - vo[4] * H.call(i, 14)); x += (vo[0] + (H.call(i, 15) - .5) * vo[5]) * z_; z += (vo[2] + (H.call(i, 16) - .5) * vo[5]) * z_; y = maxf(.4, y + H.call(i, 17) * q.get("alto", 0.0) + (vo[1] + (H.call(i, 18) - .5) * vo[5] * .6) * z_ - 4.9 * z_ * z_); gb = Basis(Vector3(H.call(i, 19) - .5, .3, H.call(i, 20) - .5).normalized(), z_ * 5 + i) * gb      # voo: [vx, vy, vz, quando, espalha no tempo, espalha no rumo]
		var e: float = (.88 + .22 * H.call(i, 9)) * q.get("esc", 1.0); var c: Color = Color(cs[int(H.call(i, 10) * 97) % cs.size()]).srgb_to_linear() if cs else Color.from_hsv(H.call(i, 10), .45 + .3 * H.call(i, 11), .45 + .4 * H.call(i, 12)).srgb_to_linear(); multidao.poe(Transform3D(gb * Basis.from_scale(Vector3.ONE * e), Vector3(x, y, z)), c, H.call(i, 13), ato, 0, 1, cam, q.get("perto", 26.0))
		if i < 14 and q.get("sombra", false): mancha(Vector3(x, y, z), .5, .5)
func monstro(m: Dictionary, s: float) -> void:                                # {em:[[t,x,z,giro]], ritmo, boca, olho, mira:[x,y], bracoE/D:[frente,abre,cot], inclina, agacha}
	var p := curva(m.em if m.em[0] is Array else [[0] + m.em], s); var e: float = m.get("esc", 5.0); var f: float = s * m.get("ritmo", 0.0); var an: float = m.get("anda", 1.0 if m.has("ritmo") else 0.0); var inc: Array = vv(m, "inclina", s, [0.0, 0.0]); var ag: float = vv(m, "agacha", s, [0.0])[0]; var res := 1 + .012 * sin(s * 3.2)
	var R := Transform3D(Basis(Vector3.UP, deg_to_rad(p[2])) * Basis.from_scale(Vector3.ONE * e), Vector3(p[0], 0, p[1])); var C0 := R * Transform3D(rot3(inc[0], 5 * sin(f * TAU) * an, (inc[1] if inc.size() > 1 else 0.0) + 5 * sin(f * TAU) * an) * Basis.from_scale(Vector3(1 / res, res, 1 / res)), Vector3(0, 1.55 + .16 * absf(sin(f * TAU)) * an - ag, 0))
	var usa_ := func(n: String, T: Transform3D) -> void: var o := ob(n, Vector3.ZERO); o.transform = T
	usa_.call("mon_corpo", C0); var bo: float = vv(m, "boca", s, [.15])[0]; usa_.call("mon_queixo", C0 * Transform3D(Basis(Vector3.RIGHT, bo * .85), Vector3(0, 1.62, .35)))
	var mi: Array = vv(m, "mira", s, [0.0, 0.0]); var ol: float = vv(m, "olho", s, [.8])[0]
	for l in [["E", 1.0, 0.0], ["D", -1.0, .5]]:
		var sg: float = l[1]; var oc := C0 * Transform3D(Basis(), Vector3(.92 * sg, 4.62, 1.02)); usa_.call("mon_olho", oc * Transform3D(rot3(-mi[1], mi[0], 0), Vector3.ZERO)); usa_.call("mon_palpebra", oc * Transform3D(rot3(lerpf(62, -38, ol), 0, -14 * sg), Vector3.ZERO))
		var fz := sin((f + l[2]) * TAU) * an; var al := maxf(0, cos((f + l[2]) * TAU)) * an; usa_.call("mon_perna", R * Transform3D(rot3(-fz * 26, 0, 0), Vector3(1.05 * sg, 1.35 + al * .38 - .0, fz * .15)))
		var b: Array = vv(m, "braco" + l[0], s, [0, 0, 0]); var om := C0 * Transform3D(Basis(Vector3(0, 0, 1), deg_to_rad(sg * (16 + b[1]))) * Basis(Vector3.RIGHT, deg_to_rad(-b[0] + fz * 34)), Vector3(2.05 * sg, 2.75, .1)); usa_.call("mon_braco", om); usa_.call("mon_mao", om * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-b[2] - 14)), Vector3(0, -1.75, 0)))
	movidos["M_cabeca"] = C0; mancha(Vector3(p[0], .06, p[1]), 2.6 * e, .55)
func rot3(x: float, y: float, z: float) -> Basis: return Basis.from_euler(Vector3(deg_to_rad(x), deg_to_rad(y), deg_to_rad(z)))
func pose(t: float) -> void: novo23 = true; super.pose(t)
func elenco(P: Dictionary, dur: float) -> Dictionary:                         # o corpo gigante vem antes das pessoas: elas podem estar presas nele ("preso": {"em": "G_cabeca", "de": [x,y,z do gigante de pe]})
	var s := agora16 - float(P.t)
	if multidao and novo23: 
		novo23 = false; multidao.comeca(agora16); var cs = P.get("colosso", []); var pr := camera_perto(P, s, dur)
		visiveis = []
		for k in P.get("gente", {}):
			var g: Dictionary = P.gente[k]; if not g.has("preso") or not movidos.has(g.preso.em) or g.get("esconde", false): continue
			var e_: float = g.get("esc", 1.0); var T: Transform3D = movidos[g.preso.em]; visiveis.append([T * v3(g.preso.de) + T.basis.orthonormalized() * eu(g.preso.get("rot", [0, 0, 0])) * Vector3(0, .95 * e_, 0), g.get("abre", 1.25) * e_, .75 * e_])
		for q in P.get("abre", []): visiveis.append([ponto_de(q[0], P, s), q[1], q[2]])     # abre a multidao num ponto: [ponto, raio, fundo]
		for c in (cs if cs is Array else [cs]): colosso(c, s, pr)
		var i := 1; for q in P.get("plateia", []): plateia(q, i, s, pr); i += 1
		multidao.termina()
		for q in P.get("presas", []):                                            # [peca, osso do gigante, [x,y,z do gigante de pe], [giro,inclina,rola], tamanho, de, ate]
			if s < (q[5] if q.size() > 5 else -1.0) or s > (q[6] if q.size() > 6 else 999.0) or not movidos.has("G_" + q[1]): continue
			var o := ob(q[0], Vector3.ZERO); o.transform = movidos["G_" + q[1]] * Transform3D(eu(q[3]) * Basis.from_scale(Vector3.ONE * q[4]), v3(q[2]))
		for m in ([P.monstro] if P.has("monstro") else []): monstro(m, s)
		P._mv = movidos.duplicate()
	elif multidao and P.has("_mv"): movidos.merge(P._mv)                       # a mesma hora desenhada de novo: o corpo gigante ja esta pronto
	return super.elenco(P, dur)
func camera_perto(P: Dictionary, s: float, dur: float) -> Vector3:            # onde a camera vai estar: primeiro so o esqueleto, depois o alvo preso nele
	var cs = P.get("colosso", []); for c in (cs if cs is Array else [cs]): colosso(c, s, Vector3.ZERO, true)
	if not P.has("colosso") and not P.has("plateia"): return Vector3.ZERO
	var q: Dictionary = P.camera.duplicate(); q.alvo = alvo_de(q.alvo, P, s)
	if q.has("alvo2"): q.alvo2 = alvo_de(q.alvo2, P, s)
	return camera17(q, s, dur)[0]
func fx_poeirao(f: Dictionary, _P: Dictionary, s: float, _t: float) -> void: poeira(v3(f.em), s - f.t, f.get("n", 16), f.get("r", 9.0), f.get("e", 3.0), Color(f.get("cor", "D8C09A")), f.get("vida", 1.6))
func fx_polen(f: Dictionary, P: Dictionary, s: float, t: float) -> void:      # graos flutuando em volta de um ponto e indo devagar para outro: {em, para, n, r, e}
	var a0 := ponto_de(f.em, P, s); var b0 := ponto_de(f.get("para", f.em), P, s)
	for i in int(f.get("n", 30)): var u := fposmod(h(i, 71) + t * .16 * (.6 + h(i, 72)), 1.0); var r_: float = f.get("r", 2.0) * lerpf(1.0, f.get("fecha", 1.0), u); var q := a0.lerp(b0, u) + Vector3((h(i, 73) - .5) * 2 * r_ + .15 * sin(t * 2 + i), (h(i, 74) - .5) * 2 * r_ + .15 * cos(t * 1.7 + i * 2), (h(i, 75) - .5) * 2 * r_); var o := ob("polen", q, Vector3(t + i, i, 0), f.get("e", .10) * (.5 + h(i, 76))); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
