extends "res://traco.gd"
# Leo em 2D. e = pose completa do quadro; o palco calcula, aqui so se desenha.
var e = {}
const PELE := Color("a86f48"); const CASACO := Color("2c67b8"); const ORLA := Color("f08a24"); const CALCA := Color("2d2f45"); const BOTA := Color("7a4426"); const CAB := Color("4b2a86")

func _draw() -> void:
	if e.is_empty(): return
	var d: float = e.lado
	var q: Vector2 = e.quadril
	var inc: float = e.inclina
	var up = Vector2(sin(inc), -cos(inc))
	var pescoco = q + up * 112.0
	var lat = Vector2(cos(inc), sin(inc))
	var omb = [q + up * 97 - lat * 31 * d, q + up * 97 + lat * 31 * d]
	var qua = [q - Vector2(14 * d, 0), q + Vector2(14 * d, 0)]
	_braco(omb[0], e.braco_t, d, true)
	for i in 2: _perna(qua[i], e.pes[i], e.ponta[i], d, i == 0)
	# casaco: tronco + abas que atrasam em relacao ao corpo
	var s: float = e.aba
	var hem = q + Vector2(s, 66)
	forma(curva([q + up * 104 - lat * 20, q + up * 100 - lat * 40, q + up * 52 - lat * 33, q - lat * 34, hem + Vector2(-54, 2), hem + Vector2(-20, 9), hem + Vector2(22, 9), hem + Vector2(54, 0), q + lat * 34, q + up * 52 + lat * 33, q + up * 100 + lat * 40, q + up * 104 + lat * 20], 4), CASACO, 3, Vector2(13, -4), 4)
	var ab = 9.0 * d
	cheio(PackedVector2Array([q + up * 104 + lat * (ab - 15), q + up * 104 + lat * (ab + 15), q + up * 4 + lat * (ab + 11), hem + Vector2(ab + 15, 6), hem + Vector2(ab - 11, 6), q + up * 4 + lat * (ab - 10)]), Color("e9e2d2"))
	cheio(PackedVector2Array([q + lat * (ab - 11), q + lat * (ab + 12), hem + Vector2(ab + 16, 7), hem + Vector2(ab - 12, 7)]), CALCA)
	cheio(PackedVector2Array([q + up * 100 + lat * (ab - 5), q + up * 100 + lat * (ab + 5), q + up * 30 + lat * (ab + 6), q + up * 20 + lat * ab, q + up * 30 + lat * (ab - 6)]), Color("c8342e"))
	draw_line(q + up * 3 + lat * (ab - 12), q + up * 3 + lat * (ab + 13), Color("5b3a22"), 9); draw_rect(Rect2(q + up * 7 + lat * (ab - 4), Vector2(9, 9)), Color("f3c74a"))
	for k in [-1.0, 1.0]:
		cheio(PackedVector2Array([q + up * 108 + lat * (ab + 13 * k), q + up * 101 + lat * (ab + 27 * k), q + up * 66 + lat * (ab + 22 * k), q + up * 44 + lat * (ab + 11 * k)]), ORLA)
		draw_line(q + up * 40 + lat * (ab + 12 * k), hem + Vector2(ab + 14 * k, 6), ORLA, 4)
	for i in 7:                                              # barra com ziguezague
		var x0 = lerpf(-50, 50, i / 7.0)
		if absf(x0 + 7 - ab) > 18: draw_polyline(PackedVector2Array([hem + Vector2(x0, 1), hem + Vector2(x0 + 7, -7), hem + Vector2(x0 + 14, 1)]), ORLA, 3)
	draw_line(q + up * 58 - lat * 30 * d, q + up * 40 - lat * 22 * d, ORLA, 4)
	forma(capsula(pescoco - up * 10, pescoco + up * 14, 12, 12), PELE.darkened(.22), 2.5, Vector2.ZERO, 0)
	_cabeca(pescoco + up * 8, inc + e.cabeca, d)
	_braco(omb[1], e.braco_f, d, false)

func _perna(h: Vector2, f: Vector2, pt: float, d: float, tras: bool) -> void:
	var torn = f + Vector2(-6 * d, -15).rotated(pt * d)
	var j = dobra(h, torn, 80, 82, -d)
	var c = CALCA.darkened(.25) if tras else CALCA
	forma(capsula(h, j, 21, 16), c, 3, Vector2(7, -2), 0 if tras else 2.5)
	forma(capsula(j, torn, 16, 12), c, 3, Vector2(6, -2), 0 if tras else 2.5)
	draw_circle(j, 14, c)
	var T = Transform2D(pt * d, f)
	var b = BOTA.darkened(.25) if tras else BOTA
	forma(T * curva([Vector2(-18 * d, -46), Vector2(8 * d, -46), Vector2(11 * d, -24), Vector2(32 * d, -15), Vector2(36 * d, -3), Vector2(-19 * d, -3)], 4), b, 3, Vector2(6, -3), 2)
	draw_colored_polygon(T * PackedVector2Array([Vector2(-21 * d, -6), Vector2(38 * d, -6), Vector2(38 * d, 1), Vector2(-21 * d, 1)]), Color("d9c7a4"))
	for i in 3: draw_line(T * Vector2(-6 * d, -40 + i * 8), T * Vector2(9 * d, -38 + i * 8), Color("e8d8b8"), 2.5)

func _braco(o: Vector2, a: Array, d: float, tras: bool) -> void:
	var v1 = Vector2(sin(a[0]) * d, cos(a[0]))
	var v2 = Vector2(sin(a[0] + a[1]) * d, cos(a[0] + a[1]))
	var c = o + v1 * 58; var m = c + v2 * 50
	var cor = CASACO.darkened(.22) if tras else CASACO
	forma(_mao(m, v2, a[2] if a.size() > 2 else 0.4, d), PELE, 3, Vector2(4, -2), 2)
	forma(capsula(o, c, 19, 15), cor, 3, Vector2(7, -3), 3)
	forma(capsula(c, m, 15, 17), cor, 3, Vector2(6, -3), 3)
	draw_circle(c, 13, cor)
	var n = Vector2(-v2.y, v2.x)
	draw_line(m - n * 16 - v2 * 4, m + n * 16 - v2 * 4, ORLA, 9)
	if not tras: draw_colored_polygon(PackedVector2Array([c + Vector2(-8, -7), c + Vector2(8, -9), c + Vector2(9, 7), c + Vector2(-7, 9)]), ORLA.darkened(.12))

func _mao(m: Vector2, v: Vector2, abre: float, d: float) -> PackedVector2Array:
	var n = Vector2(-v.y, v.x) * d
	var P = [m - n * 10, m + v * 10 - n * 13]
	for i in 4:
		var x = lerpf(-10, 9, i / 3.0)
		var dir = (v + n * (i - 1.5) * .22 * abre).normalized()
		P.append(m + v * 14 + n * (x - 2.5) + dir * (8 + 14 * abre)); P.append(m + v * 14 + n * (x + 2.5) + dir * (8 + 13 * abre)); P.append(m + v * (14 + 2 * abre) + n * (x + 3.2))
	P.append(m + v * 11 + n * (15 + 9 * abre)); P.append(m + v * 5 + n * (16 + 8 * abre)); P.append(m + n * 11)
	return PackedVector2Array(P)

func _cabeca(base: Vector2, r: float, d: float) -> void:
	draw_set_transform_matrix(Transform2D(r, base))
	var v: float = e.vento; var y0 = -52.0
	# nuca do cabelo
	var tras = []
	for i in 11:
		var a = lerpf(PI * .84, PI * 2.16, i / 10.0)
		tras.append(Vector2(cos(a) * 46, y0 - 8 + sin(a) * 50)); tras.append(Vector2(cos(a + .1) * (66 + 9 * (i % 3)) + v * (3 + i % 4), y0 - 10 + sin(a + .1) * (68 + 8 * ((i + 1) % 3))))
	forma(PackedVector2Array(tras), CAB.darkened(.25), 3, Vector2.ZERO, 3)
	forma(capsula(Vector2(-39 * d, y0 + 6), Vector2(-39 * d, y0 + 14), 9, 7), PELE.darkened(.1), 3, Vector2.ZERO, 0)
	var q: float = e.boca[0] * 6
	forma(curva([Vector2(-38, y0 - 26), Vector2(0, y0 - 44), Vector2(38, y0 - 26), Vector2(39, y0 + 12), Vector2(25 + 3 * d, y0 + 38 + q * .6), Vector2(5 * d, y0 + 51 + q), Vector2(-25 + 3 * d, y0 + 38 + q * .6), Vector2(-39, y0 + 12)], 5), PELE, 3, Vector2(12 * 1.0, -5), 3)
	var cx = 7.0 * d + e.olhar.x * 3; var ey = y0 + 3.0
	for k in [-1.0, 1.0]:
		var w = 13.5 if k == d else 15.0
		var c = Vector2(cx + k * 18, ey)
		var ab: float = e.olho
		if ab < .12:
			draw_polyline(PackedVector2Array([c + Vector2(-w, 0), c + Vector2(0, 5), c + Vector2(w, 0)]), INK, 4.5)
		else:
			var p = PackedVector2Array()
			for i in 17:
				var a = TAU * i / 16
				p.append(c + Vector2(cos(a) * w * (.92 + .08 * ab), sin(a) * 17 * (ab if sin(a) < 0 else lerpf(1, ab, .35))))
			draw_colored_polygon(p.slice(0, 16), Color("f7f3ea"))
			var ic = c + Vector2(e.olhar.x * 5.5, e.olhar.y * 7)
			var ri: float = e.iris
			for s in Geometry2D.intersect_polygons(p.slice(0, 16), move(capsula(Vector2(-.1, 0), Vector2(.1, 0), ri, ri), ic)): cheio(s, Color("d98a1e"))
			for s in Geometry2D.intersect_polygons(p.slice(0, 16), move(capsula(Vector2(-.1, 0), Vector2(.1, 0), ri * .55, ri * .55), ic)): cheio(s, INK)
			if ab > .4: draw_circle(ic + Vector2(ri * .35, -ri * .4), 2.6, Color.WHITE)
			draw_polyline(p.slice(8, 17), INK, 5); draw_polyline(p.slice(1, 8), Color(INK, .45), 1.8)
		var b: Array = e.sobr
		var sy: float = ey - 23 - b[0] * 9 - (b[2] * 9 if k == d else 0.0)
		draw_polyline(PackedVector2Array([Vector2(c.x - k * 13, sy + b[1] * 7), Vector2(c.x, sy - 3), Vector2(c.x + k * 15, sy + 3 - b[1] * 4)]), CAB.darkened(.35), 6.5)
	draw_polyline(PackedVector2Array([Vector2(cx + 2 * d, ey + 12), Vector2(cx + 7 * d, ey + 20), Vector2(cx + 1 * d, ey + 22)]), PELE.darkened(.42), 3)
	var bo: Array = e.boca; var bc = Vector2(cx * .85, y0 + 34 + bo[0] * 2)          # [abertura, sorriso, largura]
	var lw: float = 11.0 * bo[2]
	if bo[0] < .1:
		draw_polyline(PackedVector2Array([bc + Vector2(-lw, -bo[1] * 5), bc + Vector2(-lw * .4, bo[1] * 2), bc + Vector2(lw * .4, bo[1] * 2), bc + Vector2(lw, -bo[1] * 5)]), INK, 4)
	else:
		var bp = curva([bc + Vector2(-lw, -bo[1] * 5), bc + Vector2(0, -3 - 3 * bo[0]), bc + Vector2(lw, -bo[1] * 5), bc + Vector2(lw * .7, 11 * bo[0]), bc + Vector2(0, 15 * bo[0]), bc + Vector2(-lw * .7, 11 * bo[0])], 4)
		forma(bp, Color("4a1320"), 2.4, Vector2.ZERO, 0)
		for s in Geometry2D.intersect_polygons(bp, move(capsula(Vector2(-5, 0), Vector2(5, 0), 7, 7), bc + Vector2(0, 17 * bo[0]))): cheio(s, Color("c9525a"))
		for s in Geometry2D.intersect_polygons(bp, PackedVector2Array([bc + Vector2(-lw, -12), bc + Vector2(lw, -12), bc + Vector2(lw, -1), bc + Vector2(-lw, -1)])): cheio(s, Color("f4efe2"))
	if e.suor > 0:
		forma(curva([Vector2(-33 * d, y0 - 14 + e.suor * 26), Vector2(-29 * d, y0 - 4 + e.suor * 26), Vector2(-33 * d, y0 + e.suor * 26), Vector2(-37 * d, y0 - 4 + e.suor * 26)], 4), Color("a5dcf5"), 1.6, Vector2.ZERO, 0)
	# franja: mechas que balancam com atraso
	var fr = PackedVector2Array([Vector2(-47, y0 - 4)])
	var pts = [[-44, 10], [-24, -12], [-4, -6], [16, -14], [34, -10], [47, 6]]
	for i in 6:
		fr.append(Vector2(pts[i][0] + v * (1.5 + i * .3) + 5 * d, y0 + pts[i][1] - 2)); fr.append(Vector2(pts[i][0] + 10, y0 - 26 - (i % 2) * 5))
	fr.append(Vector2(50, y0 - 18))
	for i in 7:
		var a = lerpf(-.12, -PI + .12, i / 6.0)
		fr.append(Vector2(cos(a + .16) * 48, y0 - 16 + sin(a + .16) * 46)); fr.append(Vector2(cos(a) * (62 + 8 * (i % 2)) + v * 4, y0 - 18 + sin(a) * (62 + 12 * ((i + 1) % 2))))
	forma(fr, CAB, 3, Vector2(10, -6), 3.5)
	for m in [[-30, -22, -14, -60], [-8, -24, 6, -66], [14, -28, 24, -58], [34, -20, 38, -46]]:
		var a = Vector2(m[0] + v, y0 + m[1]); var b = Vector2(m[2], y0 + m[3])
		draw_colored_polygon(PackedVector2Array([a, b + Vector2(-4, 0), b + Vector2(-1, -9), b + Vector2(4, 2)]), ORLA)
	draw_set_transform_matrix(Transform2D.IDENTITY)
