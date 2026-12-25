class_name Bicho
extends Node3D
# Cachorro do motor longo V2.1: anatomia propria (coluna, pescoco, focinho, quatro patas com jarrete, orelhas e rabo soltos). Recebe as juntas prontas de cao.py; e = escala.
var f := {}; var t := Traco3.new(); var ms := []; var mf := ShaderMaterial.new(); var k := 1.0
const CARAMELO := {"pelo": "e09a4c", "dorso": "c47c36", "claro": "fbe6c2", "orelha": "93552a", "nariz": "2a1a30", "coleira": "d8433b", "medalha": "f2b93b", "lingua": "f0828c", "boca": "6a1f33"}
func cor(c: String) -> Color: return Color(f[c])
func criar(q) -> Bicho:
	f = CARAMELO.duplicate()
	if q is Dictionary: f.merge(q, true)
	var m := Traco3.par(); t.material_override = m; ms = [m, m.next_pass]; mf = m; add_to_group("rosto"); add_child(t); return self
func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])
func liso(p: Array, r: Array, c: Color, n := 12, sub := 3) -> void:     # tubo com curva suave pelos pontos
	var q := []; var w := []; var u := p.size() - 1
	for i in u * sub + 1: var x := float(i) / sub; var a := mini(int(x), u - 1); var y := x - a; q.append((p[a] as Vector3).cubic_interpolate(p[a + 1], p[maxi(a - 1, 0)], p[mini(a + 2, u)], y)); w.append(lerpf(r[a], r[a + 1], y) * k)
	t.tubo(q, w, c, n)
func tronco(es: Array, rx: Array, ry: Array) -> void:                    # aneis com barriga clara e dorso escuro pintados na propria pele
	var n := es.size() - 1; var K := 28; var pr := true; var S := 4; var tot := n * S
	for z in range(-3, tot + 4):
		var x := clampf(float(z) / S, 0, n); var a := mini(int(x), n - 1); var y := x - a; var A: Transform3D = es[a]; var B: Transform3D = es[a + 1]; var o := A.origin.lerp(B.origin, y); var X := A.basis.x.lerp(B.basis.x, y).normalized(); var Y := A.basis.y.lerp(B.basis.y, y).normalized(); var Z := A.basis.z.lerp(B.basis.z, y).normalized()
		var fe := 1.0; var av := 0.0
		if z < 0: var g := -z / 3.0 * 1.55; fe = cos(g); av = -sin(g) * .085 * k
		if z > tot: var g := (z - tot) / 3.0 * 1.55; fe = cos(g); av = sin(g) * .070 * k
		var w: float = lerpf(rx[a], rx[a + 1], y) * k * fe; var h: float = lerpf(ry[a], ry[a + 1], y) * k * fe; o += Z * av; var b := t.P.size()
		for i in K + 1:
			var g := TAU * i / K; var d := X * cos(g) * w + Y * sin(g) * h; t.P.append(o + d); t.N.append((X * cos(g) * h + Y * sin(g) * w + Z * (av / k * 1.6 * maxf(w, h) / .1)).normalized()); var s := sin(g); t.C.append(cor("claro") if s < -.62 else (cor("dorso") if s > .72 else cor("pelo")))
		if not pr:
			var q := b - K - 1
			for i in K: t.I.append_array([q + i, b + i, b + i + 1, q + i, b + i + 1, q + i + 1])
		pr = false
func por(e: Dictionary) -> void:
	k = e.esc; t.zera(); var es := []; for q in e.esp: es.append(Boneco.tf(q))
	Traco3.contato(ms, e, Transform3D.IDENTITY, k); var P := cor("pelo"); var CL := cor("claro")
	tronco(es, [.118, .116, .128, .146, .142], [.120, .112, .124, .148, .150])
	# patas
	for i in 4:
		var p: Array = e.patas[i]; var q := []; for x in p.slice(0, -1): q.append(v3(x))
		if i < 2: liso(q, [.074, .058, .044, .042], P, 14)
		else: liso(q, [.106, .080, .044, .042], P, 14)
		var F := Boneco.tf(p[-1]); var L: Vector3 = q[-1]; liso([L.lerp(q[-2], .30), L.lerp(q[-2], .05)], [.046, .046], CL, 12, 1)
		t.bola(F * Transform3D(Basis.IDENTITY, Vector3(0, .034, .026)), Vector3(.054, .036, .072), CL, 16, 9); for s in [-1, 1]: t.tubo([F * Vector3(s * .018, .050, .082), F * Vector3(s * .019, .026, .096)], [.0045 * k, .0045 * k], cor("orelha"), 6)
	# pescoco, coleira e peito claro
	var H := Boneco.tf(e.cab); var c: Transform3D = es[4]; var a0 := c * Vector3(0, .02, .02); var a1 := H * Vector3(0, -.02, -.05); liso([a0, a0.lerp(a1, .5) - c.basis.z * .012, a1], [.122, .102, .098], P, 18, 3)
	t.bola(c * Transform3D(Basis.from_euler(Vector3(.5, 0, 0)), Vector3(0, -.015, .075)), Vector3(.088, .110, .062), CL, 18, 10)
	var ax := (a1 - a0).normalized(); var ce := a0.lerp(a1, .52); var sx := c.basis.x.normalized(); var sz := sx.cross(ax).normalized(); var ce2 := []; var r := []
	for i in 21: var g := TAU * i / 20.0; ce2.append(ce + (sx * cos(g) + sz * sin(g)) * .106 * k); r.append(.017 * k)
	t.tubo(ce2, r, cor("coleira"), 10, 1.0, Vector3.ZERO, false); var fr := 1.0 if sz.dot(c.basis.z) > 0 else -1.0; t.bola(Transform3D(Basis(sx, ax, sz) * k, ce + sz * fr * .118 * k - ax * .022 * k), Vector3(.024, .026, .009), cor("medalha"), 14, 8)
	# rabo
	var ra := []; for q in e.rabo: ra.append(v3(q))
	liso(ra, [.042, .040, .036, .026], P, 12, 4); liso([ra[2].lerp(ra[3], .35), ra[3]], [.034, .024], CL, 12, 2)
	_cabeca(H, e); t.fecha()
func _cabeca(H: Transform3D, e: Dictionary) -> void:
	var P := cor("pelo"); var CL := cor("claro"); var bo: float = e.boca; var es: Transform3D = H
	t.bola(H, Vector3(.152, .140, .142), P, 32, 20)                                              # cranio
	for s in [-1, 1]: t.bola(H * Transform3D(Basis.IDENTITY, Vector3(s * .072, -.056, .070)), Vector3(.078, .068, .074), P, 18, 10)      # bochechas
	# mandibula e boca
	var M := H * Transform3D(Basis.from_euler(Vector3(.10 + bo * .55, 0, 0)), Vector3(0, -.070, .070)); t.bola(M * Transform3D(Basis.IDENTITY, Vector3(0, -.014, .062)), Vector3(.054, .028, .082), CL, 18, 10)
	if bo > .08:
		t.bola(M * Transform3D(Basis.IDENTITY, Vector3(0, .006, .058)), Vector3(.046, .016, .074), cor("boca"), 16, 8); var li: float = e.get("lingua", 0.0)
		t.tubo([M * Vector3(0, .016, .040), M * Vector3(0, .024, .095), M * Vector3(li * .010, .016 - li * .010, .140), M * Vector3(li * .016, .006 - li * .060, .150)], [.012 * k, .012 * k, .012 * k, .010 * k], cor("lingua"), 12, 2.6, H.basis.x)
	# focinho, nariz, risco da boca
	t.bola(H * Transform3D(Basis.from_euler(Vector3(.10, 0, 0)), Vector3(0, -.040, .138)), Vector3(.076, .058, .092), CL, 24, 14); t.bola(H * Transform3D(Basis.IDENTITY, Vector3(0, .040, .125)), Vector3(.030, .075, .036), CL, 14, 10)
	t.bola(H * Transform3D(Basis.IDENTITY, Vector3(0, -.008, .222)), Vector3(.034, .024, .022), cor("nariz"), 16, 9); t.bola(H * Transform3D(Basis.IDENTITY, Vector3(-.010, .006, .238)), Vector3(.009, .005, .005), Color("b9a4c4"), 8, 5)
	var so: float = e.get("sorri", .4); for s in [-1, 1]: t.tubo([H * Vector3(0, -.058, .226), H * Vector3(s * .024, -.070, .216), H * Vector3(s * .055, -.066 + so * .012, .180), H * Vector3(s * .076, -.056 + so * .030, .135)], [.0050 * k, .0055 * k, .0055 * k, .0035 * k], cor("nariz"), 6)
	# olhos em tinta, com brilho; feliz vira arco e piscar vira risco
	var ol: Array = e.olhos
	for i in 2:
		var s := -1.0 if i == 0 else 1.0; var ab: float = ol[i]; var d := Vector3(s * .47 + ol[2] * .06, .20 + ol[3] * .06, .86).normalized(); var ce := H * (d * Vector3(.152, .140, .142)); var Z := (H.basis * d).normalized(); var X := (H.basis.y.normalized().cross(Z)).normalized(); var Y := Z.cross(X); var B := Transform3D(Basis(X, Y, Z) * k, ce)
		if e.get("feliz", 0.0) > .5: t.tubo([B * Vector3(-.030, -.012, .006), B * Vector3(-.016, .012, .010), B * Vector3(.016, .012, .010), B * Vector3(.030, -.012, .006)], [.0075 * k, .0085 * k, .0085 * k, .0075 * k], cor("nariz"), 8)
		elif ab < .18: t.tubo([B * Vector3(-.030, .002, .004), B * Vector3(0, -.010, .010), B * Vector3(.030, .002, .004)], [.0065 * k, .0075 * k, .0065 * k], cor("nariz"), 8)
		else:
			t.bola(B, Vector3(.029, .040 * ab, .014), cor("nariz"), 18, 10); t.bola(B * Transform3D(Basis.IDENTITY, Vector3(-.009, .014 * ab, .013)), Vector3(.0095, .011 * ab, .004), Color.WHITE, 10, 6); t.bola(B * Transform3D(Basis.IDENTITY, Vector3(.009, -.014 * ab, .012)), Vector3(.0045, .005 * ab, .003), Color("b9b0e8"), 8, 5)
		var so2: Array = [e.sob[0] + e.get("feliz", 0.0) * .5, e.sob[1]]; var an: float = so2[1] * s; t.tubo([B * Vector3(-.026, .062 + so2[0] * .03 - an * .026, .000), B * Vector3(0, .070 + so2[0] * .03, .004), B * Vector3(.026, .062 + so2[0] * .03 + an * .026, .000)], [.0060 * k, .0085 * k, .0060 * k], cor("orelha"), 8)
	# orelhas caidas: base no alto da cabeca, meio dobrado, ponta solta (pontos ja com balanco)
	for i in 2:
		var o := []; for q in e.orelhas[i]: o.append(v3(q))
		var q := []; var w := []; var rr := [.034, .058, .066, .030]
		for j in 10: var x := j / 3.0; var a := mini(int(x), 2); var y := x - a; q.append((o[a] as Vector3).cubic_interpolate(o[a + 1], o[maxi(a - 1, 0)], o[mini(a + 2, 3)], y)); w.append(lerpf(rr[a], rr[a + 1], y) * .30 * k)
		t.tubo(q, w, cor("orelha"), 16, 3.3, H.basis.z)
