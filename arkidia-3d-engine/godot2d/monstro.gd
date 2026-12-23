extends "res://traco.gd"
# Gorvo: fera peluda de chifres espiralados, dancarino. Coluna, bracos e pernas por juntas; pes sempre apoiados no chao.
var e = {}
const P := Color("8b2c4f"); const PC := Color("c4506a"); const BAR := Color("f0c9a0"); const OSSO := Color("efe2c0"); const GARRA := Color("2b2233")

func _draw() -> void:
	if e.is_empty(): return
	var q: Vector2 = e.quadril; var a1: float = e.coluna[0]; var a2: float = e.coluna[1]; var b: float = e.vento
	var u1 = Vector2(sin(a1), -cos(a1)); var u2 = Vector2(sin(a2), -cos(a2))
	var meio = q + u1 * 190; var peito = meio + u2 * 210
	var l1 = Vector2(-u1.y, u1.x); var l2 = Vector2(-u2.y, u2.x)
	# cauda
	var r0 = q + Vector2(60, 20)
	var ang: float = 1.05 + e.cauda * .3
	for i in 9:
		var r1 = r0 + Vector2(cos(-ang + 1.9), sin(-ang + 1.9)) * 46
		forma(pelo([r0 + Vector2(-34 + i * 2, -14), r0 + Vector2(20, -34 + i * 2), r1 + Vector2(26 - i, 0), r1 + Vector2(-20, 28 - i)], 14, 16, i + 3, b), P.darkened(.3) if i < 7 else BAR, 0, Vector2.ZERO, 0)
		r0 = r1; ang += .18 + e.cauda * .12
	for i in 2: _perna(q + l1 * (-112 + 224 * i) + Vector2(0, 10), e.pes[i], -1.0 if i == 0 else 1.0)
	var om = [peito - l2 * 205 - u2 * 6, peito + l2 * 205 - u2 * 6]
	for i in 2:
		if e.atras[i]: _braco(om[i], e.bracos[i], -1.0 if i == 0 else 1.0, i)
	# tronco unico da bacia ao ombro
	var tr = [q - l1 * 165 + Vector2(0, 62), q - l1 * 205 + u1 * 60, meio - l1 * 222, peito - l2 * 232 - u2 * 40, peito - l2 * 196 + u2 * 62, peito + u2 * 104, peito + l2 * 196 + u2 * 62, peito + l2 * 232 - u2 * 40, meio + l1 * 222, q + l1 * 205 + u1 * 60, q + l1 * 165 + Vector2(0, 62), q + Vector2(0, 96)]
	forma(pelo(tr, 26, 34, 5, b), P, 5, Vector2(46, -16), 11)
	var ba = [q + Vector2(0, 52), q - l1 * 122 + u1 * 40, meio - l1 * 142, peito - l2 * 104, peito + u2 * 20, peito + l2 * 104, meio + l1 * 142, q + l1 * 122 + u1 * 40]
	forma(pelo(ba, 13, 24, 8, b), BAR, 0, Vector2(30, -10), 0)
	for i in 4:                                              # dobras da barriga acompanham a coluna
		var c = q.lerp(meio, .25 + i * .32) if i < 3 else meio.lerp(peito, .3)
		var w = 92.0 - absf(i - 1.4) * 14
		draw_polyline(PackedVector2Array([c - l1 * w, c - l1 * w * .4 - u1 * 13, c + l1 * w * .4 - u1 * 13, c + l1 * w]), BAR.darkened(.26), 6)
	var g = RandomNumberGenerator.new(); g.seed = 4         # tufos internos
	for i in 34:
		var t = g.randf(); var lado = -1.0 if i % 2 == 0 else 1.0
		var o = q.lerp(meio, t * 2) if t < .5 else meio.lerp(peito, t * 2 - 1)
		o += l1 * lado * g.randf_range(150, 196)
		draw_colored_polygon(PackedVector2Array([o + Vector2(-9, 0), o + Vector2(9, -2), o + Vector2(b * 6, 28)]), P.darkened(.22) if i % 3 else PC)
	# colar de corrente
	for i in 11:
		var t = i / 10.0
		var o = peito - l2 * lerpf(-120, 120, t) - u2 * (10 + 74 * sin(PI * t))
		draw_circle(o, 13, INK); draw_circle(o, 9.5, Color("e8b23a")); draw_circle(o + Vector2(2, -3), 3.5, Color("fff0b8"))
	var me = peito - u2 * 104
	draw_circle(me, 39, INK); draw_circle(me, 34, Color("e8b23a")); draw_circle(me + Vector2(4, -5), 25, Color("ffd76a")); draw_colored_polygon(PackedVector2Array([me + Vector2(4, -22), me + Vector2(-12, 4), me + Vector2(0, 4), me + Vector2(-5, 21), me + Vector2(13, -5), me + Vector2(1, -5)]), Color("8a4a12"))
	_cabeca(peito + u2 * 66, a2 + e.cabeca, b)
	for i in 2:
		if not e.atras[i]: _braco(om[i], e.bracos[i], -1.0 if i == 0 else 1.0, i)

func _perna(h: Vector2, f: Vector2, s: float) -> void:
	var t = f + Vector2(0, -46); var j = dobra(h, t, 170, 160, -s)
	forma(pelo(Array(capsula(h, j, 96, 78)).filter(func(_x): return true), 16, 30, 21, e.vento), P.darkened(.12), 5, Vector2(24, -6), 7)
	forma(pelo(Array(capsula(j, t, 76, 62)), 16, 28, 22, e.vento), P.darkened(.06), 5, Vector2(20, -6), 7)
	forma(curva([f + Vector2(-88, -8), f + Vector2(-70, -62), f + Vector2(0, -82), f + Vector2(70, -62), f + Vector2(88, -8), f + Vector2(0, 4)], 5), PC.darkened(.2), 5, Vector2(18, -8), 6)
	for k in 3:
		var c = f + Vector2(-54 + k * 54, -14)
		forma(curva([c + Vector2(-19, -6), c + Vector2(0, -26), c + Vector2(19, -6), c + Vector2(4, 24)], 4), GARRA, 3, Vector2.ZERO, 4)

func _braco(o: Vector2, a: Array, s: float, i: int) -> void:
	var v1 = Vector2(sin(a[0]) * s, cos(a[0])); var v2 = Vector2(sin(a[0] + a[1]) * s, cos(a[0] + a[1]))
	var c = o + v1 * 235; var m = c + v2 * 225
	var n = Vector2(-v2.y, v2.x)
	# mao com quatro dedos de duas falanges
	for k in 4:
		var t = k / 3.0 * 2 - 1
		var d1 = (v2 + n * t * (.45 + .3 * a[2])).normalized(); var b0 = m + v2 * 44 + n * t * 40
		var b1 = b0 + d1 * 46; var d2 = d1.rotated((1.0 - a[2]) * 1.1 * s)
		var b2 = b1 + d2 * 34
		forma(capsula(b0, b1, 21, 18), PC.darkened(.16), 4, Vector2(6, -3), 3)
		forma(capsula(b1, b2, 18, 15), PC.darkened(.1), 4, Vector2(6, -3), 3)
		forma(PackedVector2Array([b2 - Vector2(-d2.y, d2.x) * 12 + d2 * 5, b2 + d2 * 46, b2 + Vector2(-d2.y, d2.x) * 12 + d2 * 5]), GARRA, 2.5, Vector2.ZERO, 3)
	forma(curva([m - n * 50 + v2 * 2, m - n * 56 + v2 * 46, m + v2 * 72, m + n * 56 + v2 * 46, m + n * 50 + v2 * 2], 5), PC.darkened(.16), 5, Vector2(14, -6), 5)
	forma(pelo(Array(capsula(o, c, 86, 62)), 18, 28, 31 + i, e.vento), P.lightened(.03), 5, Vector2(24, -8), 9)
	forma(pelo(Array(capsula(c, m, 64, 66)), 24, 28, 41 + i, e.vento), P.lightened(.05), 5, Vector2(22, -8), 9)
	for k in 2:
		var w = m - v2 * (16 + k * 26)
		draw_line(w - n * 66, w + n * 66, INK, 24); draw_line(w - n * 62, w + n * 62, Color("e8b23a") if k == 0 else Color("3bb6a8"), 16)

func _chifre(s: float) -> void:
	var c = Vector2(s * 128, -196); var a = -PI / 2 + s * .95; var r = 46.0
	var L = PackedVector2Array(); var R = PackedVector2Array(); var an = []
	for i in 15:
		var n = Vector2(-sin(a), cos(a))
		L.append(c - n * r); R.append(c + n * r); an.append([c, n, r])
		c += Vector2.from_angle(a) * 27; a -= s * .155; r *= .885
	R.reverse(); L.append(c); L.append_array(R)
	forma(L, OSSO, 5, Vector2(12, -6), 5)
	for i in range(1, 13): draw_line(an[i][0] - an[i][1] * an[i][2] * .92, an[i][0] + an[i][1] * an[i][2] * .92, Color("a58a5e"), 5)

func _cabeca(o: Vector2, r: float, b: float) -> void:
	draw_set_transform_matrix(Transform2D(r, o))
	for s in [-1.0, 1.0]:
		var oa: float = e.cauda * .12 * s
		forma(Transform2D(oa, Vector2(s * 176, -112)) * pelo([Vector2(0, -26), Vector2(s * 70, -24), Vector2(s * 132, 26), Vector2(s * 60, 34), Vector2(0, 26)], 12, 20, 9, b), P.darkened(.1), 4, Vector2(14, -6), 5)
		draw_arc(Vector2(s * 262, -76), 19, 0, TAU, 20, INK, 13); draw_arc(Vector2(s * 262, -76), 19, 0, TAU, 20, Color("e8b23a"), 7)
		_chifre(s)
	var q: float = e.boca[0]
	forma(pelo([Vector2(-190, -90), Vector2(-150, -218), Vector2(0, -268), Vector2(150, -218), Vector2(190, -90), Vector2(178, 40 + q * 30), Vector2(90, 118 + q * 62), Vector2(0, 136 + q * 66), Vector2(-90, 118 + q * 62), Vector2(-178, 40 + q * 30)], 26, 30, 12, b), P.lightened(.04), 5, Vector2(40, -14), 11)
	forma(pelo([Vector2(-140, -8), Vector2(-60, -52), Vector2(0, -36), Vector2(60, -52), Vector2(140, -8), Vector2(118, 72 + q * 40), Vector2(0, 108 + q * 62), Vector2(-118, 72 + q * 40)], 11, 22, 13, b), BAR, 0, Vector2(26, -8), 0)
	for i in 5:                                              # topete
		var x = -80.0 + i * 40
		forma(PackedVector2Array([Vector2(x - 26, -232), Vector2(x + b * 14 + (i - 2) * 10, -330 + absf(i - 2) * 20), Vector2(x + 26, -232), Vector2(x, -208)]), PC, 4, Vector2(8, -2), 4)
	for s in [-1.0, 1.0]:
		var c = Vector2(s * 78, -104); var ab: float = e.olho
		draw_colored_polygon(capsula(c + Vector2(-s * 4, 0), c + Vector2(s * 4, 0), 64, 64), P.darkened(.5))
		if ab < .1:
			draw_arc(c + Vector2(0, -14), 46, .35, PI - .35, 16, Color("ffd76a"), 9)
		else:
			var g = PackedVector2Array()
			for i in 24:
				var a = TAU * i / 24
				g.append(c + Vector2(cos(a) * 52, sin(a) * 50 * (ab if sin(a) < 0 else lerpf(1, ab, .3))))
			forma(g, Color("ffcf3f"), 5, Vector2.ZERO, 0)
			var ic = c + Vector2(e.olhar.x * 17, e.olhar.y * 18)
			for p in Geometry2D.intersect_polygons(g, move(capsula(Vector2(0, -1), Vector2(0, 1), 30, 30), ic)): cheio(p, Color("ff8a1f"))
			for p in Geometry2D.intersect_polygons(g, move(capsula(Vector2(0, -12), Vector2(0, 12), 13, 13), ic)): cheio(p, INK)
			draw_circle(ic + Vector2(11, -15), 8, Color("fffbe0"))
		var y: float = -172 - e.sobr[0] * 24
		forma(curva([Vector2(s * 16, y + 30 * e.sobr[1] + 10), Vector2(s * 74, y - 14), Vector2(s * 148, y + 8 - 18 * e.sobr[1]), Vector2(s * 142, y + 32 - 18 * e.sobr[1]), Vector2(s * 74, y + 14), Vector2(s * 20, y + 36 + 30 * e.sobr[1])], 4), P.darkened(.45), 3, Vector2.ZERO, 0)
	forma(curva([Vector2(-34, -44), Vector2(0, -58), Vector2(34, -44), Vector2(20, -20), Vector2(0, -12), Vector2(-20, -20)], 5), Color("3a2030"), 4, Vector2.ZERO, 5)
	var s1: float = e.boca[1] * 26
	var bp = curva([Vector2(-104, 22 - s1), Vector2(-50, 30), Vector2(0, 26), Vector2(50, 30), Vector2(104, 22 - s1), Vector2(74, 46 + q * 52), Vector2(0, 52 + q * 82), Vector2(-74, 46 + q * 52)], 6)
	forma(bp, Color("4a0f22"), 5, Vector2.ZERO, 0)
	for p in Geometry2D.intersect_polygons(bp, move(capsula(Vector2(-30, 0), Vector2(30, 0), 34, 34), Vector2(0, 62 + q * 74))): cheio(p, Color("e0607a"))
	for i in 6:
		var x = -75.0 + i * 30
		for p in Geometry2D.intersect_polygons(bp, PackedVector2Array([Vector2(x - 14, 8), Vector2(x + 14, 8), Vector2(x, 50 + (i % 2) * 6)])): cheio(p, OSSO)
	for s in [-1.0, 1.0]:
		forma(curva([Vector2(s * 84, 56 + q * 26), Vector2(s * 112, 46 + q * 26), Vector2(s * 122, -22 + q * 20), Vector2(s * 100, 14 + q * 22)], 4), OSSO, 4, Vector2(4, -3), 3)
	draw_set_transform_matrix(Transform2D.IDENTITY)
