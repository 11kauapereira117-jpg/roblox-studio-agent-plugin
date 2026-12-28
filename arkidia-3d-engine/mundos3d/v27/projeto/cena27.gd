extends "res://cena26.gd"
# DIRETOR V2.7: futebol. Por pessoa: "chute": {"D"|"E": [[t, coxa, canela, pe, abre], ...]} em graus (coxa + = perna para a frente, canela + = joelho dobrado), "tronco": [[t, inclina, gira, tomba], ...] em graus. Por plano: "rede": {"t": s, "em": [x, y]} estufa a rede.
# Torcida de gigantes: mesma multidao, com corpo arredondado (bloquinho fica so para a gente pequena)
var bloco_: Array = []
var redondo_: Array = []
static func ovo(st: SurfaceTool, c: Vector3, h_: Vector3, parte: int, memb: int, n: int, m: int, corta := -1.0) -> void:
	var P := func(i: int, j: int) -> Vector3: var a := TAU * i / n; var b := lerpf(asin(corta), PI / 2, float(j) / m) if corta > -1 else lerpf(-PI / 2, PI / 2, float(j) / m); var k := pow(maxf(cos(b), 0.0), .80); return Vector3(sin(a) * k, sin(b), cos(a) * k)
	for i in n:
		for j in m:
			for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var v: Vector3 = P.call(i + q[0], j + q[1]); st.set_uv2(Vector2(5 if parte == 0 and memb == 5 and cos(TAU * (i + .5) / n) > .1 else parte, mini(memb, 5))); st.set_uv(Vector2(v.x, v.y) * .5); st.set_normal((v / h_).normalized()); st.add_vertex(c + v * h_)
static func fofo(n: int) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var m := maxi(4, n - 3); var p := maxi(5, n - 4); var r := maxi(3, n - 6)
	ovo(st, Vector3(0, .82, 0), Vector3(.35, .36, .25), 1, 0, n, m); ovo(st, Vector3(0, 1.46, 0), Vector3(.36, .37, .33), 0, 5, n + 2, m + 1); ovo(st, Vector3(0, 1.50, -.045), Vector3(.39, .38, .345), 3, 5, n, 3, .42); ovo(st, Vector3(0, 1.41, .33), Vector3(.055, .05, .05), 0, 6, 5, 3)
	for s: float in [1.0, -1.0]:
		var b := 1 if s > 0 else 2; var c := 3 if s > 0 else 4
		ovo(st, Vector3(.18 * s, .34, 0), Vector3(.135, .32, .145), 2, c, p, r); ovo(st, Vector3(.18 * s, .07, .07), Vector3(.13, .08, .22), 4, c, p, 3); ovo(st, Vector3(.43 * s, .84, 0), Vector3(.115, .27, .125), 1, b, p, r); ovo(st, Vector3(.44 * s, .53, 0), Vector3(.10, .11, .10), 0, b, p, 3); ovo(st, Vector3(.365 * s, 1.44, 0), Vector3(.04, .08, .06), 0, 6, 5, 3)
	return st.commit()
func torcida27(mundo: String) -> void:
	if not multidao: return
	if bloco_.is_empty(): bloco_ = [multidao.mm_longe.multimesh.mesh, multidao.mm_perto.multimesh.mesh]; redondo_ = [fofo(8), fofo(18)]
	var L: Array = redondo_ if mundo in ["estadio", "tarde", "tunel"] else bloco_
	if multidao.mm_longe.multimesh.mesh != L[0]: multidao.mm_longe.multimesh.mesh = L[0]; multidao.mm_perto.multimesh.mesh = L[1]
func elenco(P: Dictionary, dur: float) -> Dictionary:
	torcida27(P.get("mundo", "")); var G := super.elenco(P, dur)
	for k in G:
		if gente.has(P.nome + k): gente[P.nome + k].set_meta("g27", G[k] if G[k].has("chute") or G[k].has("tronco") else {})
	var m = mats.get("m27_rede")
	if m != null:
		var v := Vector4(0, 1, 0, 0)
		if P.has("rede"): var z: float = agora16 - float(P.t) - float(P.rede.t); if z > 0: v = Vector4(P.rede.em[0], P.rede.em[1], .85 * minf(1, z * 9) * (.42 + .58 * exp(-z * 2.6)) * (1 + .22 * sin(z * 13) * exp(-z * 3)), .9 * minf(1, z * 12) * exp(-z * 2.2))
		m.set_shader_parameter("puxa", v)
	return G
func validade(x: Ator, L: Array, s: float, t: float) -> void:
	super.validade(x, L, s, t)
	var g: Dictionary = x.get_meta("g27", {}); if g.is_empty(): return
	if g.has("tronco"): var c := curva(g.tronco, s); torce(x, "torso", Vector3(deg_to_rad(c[0]), deg_to_rad(c[1]), deg_to_rad(c[2]))); torce(x, "cabeca", Vector3(deg_to_rad(-c[0] * .5), deg_to_rad(-c[1] * .4), deg_to_rad(-c[2] * .4)))
	for l in g.get("chute", {}):
		var K: Array = g.chute[l]; var w: float = x.macio(K[0][0], K[0][0] + .10, s) * (1 - x.macio(K[-1][0], K[-1][0] + .16, s)); if w <= 0: continue
		var c := curva(K, s); var la := 1.0 if l == "E" else -1.0
		x.p["coxa" + l].quaternion = x.p["coxa" + l].quaternion.slerp(Quaternion.from_euler(Vector3(deg_to_rad(-c[0]), 0, la * deg_to_rad(c[3]))), w); x.p["canela" + l].quaternion = x.p["canela" + l].quaternion.slerp(Quaternion.from_euler(Vector3(deg_to_rad(c[1]), 0, 0)), w); x.p["pe" + l].quaternion = x.p["pe" + l].quaternion.slerp(Quaternion.from_euler(Vector3(deg_to_rad(c[2]), 0, 0)), w)
	x.vestir()
