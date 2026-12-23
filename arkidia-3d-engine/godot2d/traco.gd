extends Node2D
# Base do desenho articulado: toda peca nasce de junta a junta, por isso membro nunca se solta. Contorno, sombra e luz de recorte saem da propria forma.
const INK := Color("15101f")
var luz := Color("9fd8ff")

func curva(P: Array, n := 6) -> PackedVector2Array:
	var r := PackedVector2Array()
	var m := P.size()
	for i in m:
		var a: Vector2 = P[(i - 1 + m) % m]; var b: Vector2 = P[i]; var c: Vector2 = P[(i + 1) % m]; var d: Vector2 = P[(i + 2) % m]
		for j in n:
			r.append(b.cubic_interpolate(c, a, d, float(j) / n))
	return r

func capsula(a: Vector2, b: Vector2, ra: float, rb: float) -> PackedVector2Array:
	var r := PackedVector2Array()
	var t := (b - a).angle()
	for i in 9: r.append(a + Vector2.from_angle(t + PI / 2 + PI * i / 8) * ra)
	for i in 9: r.append(b + Vector2.from_angle(t - PI / 2 + PI * i / 8) * rb)
	return r

func cheio(p: PackedVector2Array, c: Color) -> void:
	if p.size() > 2 and not Geometry2D.triangulate_polygon(p).is_empty():
		draw_colored_polygon(p, c)

func move(p: PackedVector2Array, v: Vector2) -> PackedVector2Array:
	return Transform2D(0, v) * p

func forma(p: PackedVector2Array, c: Color, esp := 3.0, som := Vector2(9, -5), rim := 3.0) -> void:
	if esp > 0:
		var q := p.duplicate(); q.append(p[0]); q.append(p[1])
		draw_polyline(q, INK, esp * 2)
	cheio(p, c)
	if som != Vector2.ZERO:
		for s in Geometry2D.clip_polygons(p, move(p, som)): cheio(s, c.darkened(.34).lerp(Color("2a1f55"), .16))
	if rim > 0:
		for s in Geometry2D.clip_polygons(p, move(p, Vector2(-rim, rim * .8))): cheio(s, c.lerp(luz, .55))

func dobra(h: Vector2, f: Vector2, l1: float, l2: float, lado: float) -> Vector2:
	var d := maxf(h.distance_to(f), 1.0)
	var k := maxf(1.0, d / (l1 + l2) * 1.002)      # estica um nada em vez de soltar
	l1 *= k; l2 *= k
	var a := acos(clampf((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
	return h + Vector2.from_angle((f - h).angle() + a * lado) * l1

func pelo(P: Array, tam: float, passo := 26.0, sem := 1, balanco := 0.0) -> PackedVector2Array:
	# contorno com tufos: cada ponta segue a normal e cai com o peso
	var c := curva(P, 8); c.append(c[0])
	var r := PackedVector2Array()
	var g := RandomNumberGenerator.new(); g.seed = sem
	var cen := Vector2.ZERO
	for q in c: cen += q / c.size()
	var ac := 0.0
	for i in c.size() - 1:
		ac += c[i].distance_to(c[i + 1])
		if ac < passo: continue
		ac = 0
		var t := (c[i + 1] - c[i]).normalized()
		var n := Vector2(t.y, -t.x)
		if n.dot(c[i] - cen) < 0: n = -n
		var k := tam * g.randf_range(.6, 1.25)
		r.append(c[i])
		r.append(c[i] + t * passo * .62 + n * k + Vector2(balanco * k * .3, k * .45))
	return r
