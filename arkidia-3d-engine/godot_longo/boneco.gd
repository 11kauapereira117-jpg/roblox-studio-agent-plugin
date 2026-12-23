extends "res://traco.gd"
# Pessoa articulada em 2D: cabeca redonda, rosto desenhado, roupa e cabelo do elenco.json. Origem nos pes, y para cima e negativo. Recebe pose e cara prontas.
var ficha = {}; var p = {}; var c = {}; var t = 0.0; var solta = 0.0; var camada = "corpo"
const OMBRO := Vector2(43, -222)

func cor(k: String) -> Color: return Color(ficha.get(k, "ffffff"))
func bola(o: Vector2, r: Vector2, n := 28) -> PackedVector2Array:
	var q := PackedVector2Array()
	for i in n: q.append(o + Vector2(cos(TAU * i / n) * r.x, sin(TAU * i / n) * r.y))
	return q
func traco(q: PackedVector2Array, k: Color, w: float) -> void:
	draw_polyline(q, k, w); draw_circle(q[0], w / 2, k); draw_circle(q[-1], w / 2, k)

func _draw() -> void:
	if p.is_empty(): return
	var quad := Vector2(0, -112 + p.agacha + sin(t * 2.2) * 1.2)
	var tr := Transform2D(p.tronco, Vector2.ONE, 0, quad) * Transform2D(0, -quad)
	draw_set_transform(Vector2(0, -p.pulo))
	if camada == "corpo":
		_pernas(quad); _tronco(tr); _cabeca(tr)
	else:
		_braco(tr, -1, p.e, p.maoe); _braco(tr, 1, p.d, p.maod)

func _pernas(q: Vector2) -> void:
	for i in [-1, 1]:
		var a := q + Vector2(i * 20, 4); var pe := Vector2(i * (24 + p.abre), -12 - (p.passo * i if p.passo * i > 0 else 0.0))
		var j := dobra(a, pe, 50, 50, -i)
		forma(capsula(j, pe, 17, 15), cor("calca"), 3.4, Vector2(6, -2), 0)
		forma(capsula(a, j, 21, 17), cor("calca"), 3.4, Vector2(6, -2), 0)
		cheio(capsula(a, j, 19, 15), cor("calca"))
		forma(curva([pe + Vector2(-17, -8), pe + Vector2(14, -9), pe + Vector2(18 + 12 * signf(p.vira + i * .3), 4), pe + Vector2(16, 12), pe + Vector2(-19, 12)]), cor("tenis"), 3.4, Vector2(4, -4), 0)
		traco(PackedVector2Array([pe + Vector2(-17, 9), pe + Vector2(17, 9)]), Color.WHITE, 5)

func _tronco(tr: Transform2D) -> void:
	var v: float = p.vira * 7
	forma(tr * curva([Vector2(-44, -232), Vector2(-14, -246), Vector2(14, -246), Vector2(44, -232), Vector2(50, -170), Vector2(46, -108), Vector2(0, -101), Vector2(-46, -108), Vector2(-50, -170)]), cor("casaco"), 3.6, Vector2(12, -4), 3)
	cheio(tr * PackedVector2Array([Vector2(-17 + v, -246), Vector2(17 + v, -246), Vector2(9 + v, -106), Vector2(-9 + v, -106)]), cor("camisa"))
	for i in [-1, 1]:
		traco(tr * PackedVector2Array([Vector2(i * 17 + v, -245), Vector2(i * 9 + v, -106)]), INK, 3)
		traco(tr * PackedVector2Array([Vector2(i * 26 + v, -140), Vector2(i * 38 + v * .6, -150)]), INK, 3)
	traco(tr * PackedVector2Array([Vector2(-45, -112), Vector2(0, -105), Vector2(45, -112)]), cor("faixa"), 9)
	if ficha.get("simbolo", "") != "": _interroga(tr, Vector2(29 + v, -196), .34, cor("faixa"), 5)
	forma(tr * curva([Vector2(-30, -240), Vector2(0, -252), Vector2(30, -240), Vector2(22, -230), Vector2(0, -226), Vector2(-22, -230)]), cor("faixa"), 3, Vector2.ZERO, 0)

func _interroga(tr: Transform2D, o: Vector2, k: float, x: Color, w: float) -> void:
	var q := PackedVector2Array()
	for a in range(-170, 71, 16): q.append(tr * (o + Vector2(cos(deg_to_rad(a)) * 20, sin(deg_to_rad(a)) * 20 - 20) * k * 2))
	q.append(tr * (o + Vector2(0, 16) * k * 2))
	traco(q, x, w); draw_circle(tr * (o + Vector2(0, 34) * k * 2), w * .7, x)

func _braco(tr: Transform2D, i: int, alvo: Array, mao: String) -> void:
	var o: Vector2 = tr * Vector2(OMBRO.x * i, OMBRO.y); var m: Vector2 = tr * (Vector2(OMBRO.x * i, OMBRO.y) + Vector2(alvo[0], alvo[1]))
	var d := m - o
	if d.length() > 118: m = o + d.normalized() * 118
	var j := dobra(o, m, 60, 60, alvo[2])
	forma(capsula(j, m, 17, 15), cor("manga"), 3.6, Vector2(6, -3), 2)
	forma(capsula(o, j, 21, 17), cor("manga"), 3.6, Vector2(7, -3), 2)
	cheio(capsula(o + (j - o) * .3, j, 17, 14.5), cor("manga")); cheio(capsula(j, m, 14.5, 12), cor("manga"))
	var dir := (m - j).normalized(); var n := Vector2(-dir.y, dir.x)
	traco(PackedVector2Array([m - n * 12 - dir * 4, m + n * 12 - dir * 4]), INK, 12); traco(PackedVector2Array([m - n * 12 - dir * 4, m + n * 12 - dir * 4]), cor("faixa"), 7)
	_mao(m + dir * 13, dir, n * -i, mao)

func _mao(o: Vector2, d: Vector2, n: Vector2, tipo: String) -> void:
	var s := cor("pele")
	if tipo == "lapis":
		lapis(o - d * 4, o + Vector2(d.x * 20, 34).normalized() * 38, 1.0)
	if tipo == "aberta":
		for k in 3:
			var a := d.rotated((k - 1) * .42)
			forma(capsula(o + a * 8, o + a * 27, 7.5, 6.5), s, 3, Vector2.ZERO, 0)
		forma(capsula(o + n * 8, o + n * 23 + d * 6, 7, 6), s, 3, Vector2.ZERO, 0)
		forma(bola(o, Vector2(15, 15), 18), s, 3, Vector2.ZERO, 0)
		for k in 3: cheio(capsula(o, o + d.rotated((k - 1) * .42) * 20, 7, 6), s)
		cheio(capsula(o, o + n * 18 + d * 4, 7, 5.5), s)
	else:
		forma(bola(o, Vector2(17, 15), 18), s, 3, Vector2(4, -3), 0)
		for k in 2: traco(PackedVector2Array([o + d * 13 + n * (k * 9 - 4), o + d * 5 + n * (k * 9 - 4)]), INK, 2.4)
		forma(capsula(o + n * 8 - d * 2, o + n * 12 + d * 9, 6, 5.5), s, 2.6, Vector2.ZERO, 0)

func lapis(a: Vector2, b: Vector2, k: float) -> void:            # b e a ponta
	var d := (b - a).normalized(); var n := Vector2(-d.y, d.x) * 5.5 * k; var z := b - d * 13 * k; var g := a - d * 30 * k
	var q := PackedVector2Array([g - n, z - n, b, z + n, g + n])
	forma(q, Color("ffc93c"), 2.6, Vector2.ZERO, 0)
	cheio(PackedVector2Array([z - n, b, z + n]), Color("ffe6c2")); draw_circle(b - d * 2, 2.6 * k, INK)
	cheio(PackedVector2Array([g - n, g + d * 9 * k - n, g + d * 9 * k + n, g + n]), Color("ff7d95"))

func _cabeca(tr: Transform2D) -> void:
	var o: Vector2 = tr * Vector2(0, -250); var H := Transform2D(p.tronco * .4 + p.cabeca, o)
	var v: float = p.vira; var b: float = p.baixa
	var ce := Vector2(v * 5, -66 + b * .35); var R := Vector2(77, 74)
	# cabelo de tras e topete em forma de interrogacao: a marca do protagonista
	var cab := cor("cabelo")
	if ficha.get("penteado", "") == "interroga":
		var q := PackedVector2Array(); var base := ce + Vector2(-v * 8, -66)
		var L := Transform2D(solta * 1.0, base)
		for a in range(-200, 66, 12): q.append(L * (Vector2(cos(deg_to_rad(a)) * 25, sin(deg_to_rad(a)) * 24 - 52) + Vector2(0, 0)))
		q.append(L * Vector2(1, -24)); q.append(L * Vector2(0, 4))
		var K: PackedVector2Array = H * q
		traco(K, INK, 24); traco(K, cab, 17); traco(H * (Transform2D(0, Vector2(-4, -3)) * q).slice(4, 15), cab.lightened(.3), 4)
	for i in [-1, 1]:
		var ox: float = ce.x + i * 74 + v * 13
		if absf(v) < .5 or i * v < 0: forma(H * bola(Vector2(ox, ce.y + 6), Vector2(14, 17), 16), cor("pele"), 3.4, Vector2(3, -2), 0)
	forma(H * bola(ce, R, 40), cor("pele"), 3.8, Vector2(9, -7), 3)
	var f := PackedVector2Array([ce + Vector2(-120, 4), ce + Vector2(-120, -160), ce + Vector2(120, -160), ce + Vector2(120, 4), ce + Vector2(69 + v * 9, 2)])
	for i in 9:                                                          # franja em pontas, cortada na curva da cabeca
		var x := 1.0 - i / 4.0
		f.append(ce + Vector2(x * 64 + v * 10, -36 - 13 * (1 - x * x) + (10 if i % 2 else -5)))
	f.append(ce + Vector2(-69 + v * 9, 2))
	for q in Geometry2D.intersect_polygons(bola(ce, R * 1.05, 40), f): forma(H * q, cab, 3.4, Vector2(7, -6), 2)
	_rosto(H, ce + Vector2(v * 25, 8 + b * .55), v)

func _rosto(H: Transform2D, o: Vector2, v: float) -> void:
	var pisca := 1.0
	var z := fmod(t + 1.1, 2.7)
	if z < .13 and c.olho > .5 and c.olho < 1.1: pisca = absf(z - .065) / .065
	var ab: float = c.olho * pisca
	for i in [-1, 1]:
		var lar: float = 15.5 * (1.0 - .24 * maxf(0, v * i)); var e := o + Vector2(i * 27 * (1 - absf(v) * .14), 0)
		if ab < .16:
			traco(H * PackedVector2Array([e + Vector2(-13, -1), e + Vector2(-5, 4), e + Vector2(5, 4), e + Vector2(13, -1)]), INK, 5.5)
		else:
			var r := Vector2(lar, 21 * minf(ab, 1.25)); var olho := bola(e, r, 24)
			forma(H * olho, Color.WHITE, 2.8, Vector2(0, 5), 0)
			var ip := e + Vector2(clampf(c.olhar[0] + (-i * c.vesgo), -1, 1) * (r.x - 7.5), clampf(c.olhar[1], -1, 1) * (r.y - 9) * .8)
			for s in Geometry2D.intersect_polygons(H * bola(ip, Vector2(9.5, 12) * c.pupila, 18), H * olho): cheio(s, INK)
			draw_circle(H * (ip + Vector2(3.4, -4.5) * c.pupila), 3.4 * c.pupila, Color.WHITE)
		var s: Array = c.se if i < 0 else c.sd
		var y: float = -33 - s[0] * 13
		traco(H * PackedVector2Array([e + Vector2(-17 * i, y - 4 * -s[1] * -1 + s[1] * 9), e + Vector2(0, y - 4), e + Vector2(16 * i, y - s[1] * 5 + 2)]), cor("cabelo"), 7.5)
	if c.rubor > 0:
		for i in [-1, 1]: cheio(H * bola(o + Vector2(i * 47, 25), Vector2(11, 6), 14), Color(1, .35, .35, .42 * c.rubor))
	var m := o + Vector2(v * 5, 39); var w: float = 19 * c.boca[0]; var a: float = 30 * c.boca[1]; var k: float = 9 * c.boca[2]
	var cima := PackedVector2Array(); var baixo := PackedVector2Array()
	for j in 13:
		var x := j / 6.0 - 1
		cima.append(m + Vector2(x * w, -k * x * x + k * .5)); baixo.append(m + Vector2(-x * w, -k * x * x + k * .5 + a * sqrt(maxf(0, 1 - x * x))))
	if a > 4:
		var bo := cima.duplicate(); bo.append_array(baixo)
		forma(H * bo, Color("6b1836"), 3, Vector2.ZERO, 0)
		for s in Geometry2D.intersect_polygons(H * bo, H * bola(m + Vector2(0, a * .95 + k * .4), Vector2(w * .7, a * .42), 16)): cheio(s, Color("ff6f86"))
		if c.boca[1] > .45:
			for s in Geometry2D.intersect_polygons(H * bo, H * PackedVector2Array([m + Vector2(-w, -14), m + Vector2(w, -14), m + Vector2(w, k * .5 + 5), m + Vector2(-w, k * .5 + 5)])): cheio(s, Color.WHITE)
	else: traco(H * cima, INK, 4.6)
	if c.lingua > .3: forma(H * capsula(m + Vector2(9, 3), m + Vector2(12, 12), 6, 6), Color("ff6f86"), 2.6, Vector2.ZERO, 0)
	if c.baba > .2:
		var y: float = 18 + 16 * c.baba * (1 + .2 * sin(t * 9))
		forma(H * capsula(m + Vector2(w * .7, a * .5), m + Vector2(w * .7, a * .5 + y), 2.5, 5.5), Color("bfeaff"), 2.4, Vector2.ZERO, 0)
	if c.suor > .2:
		for j in 2:
			var u := fmod(t * 1.7 + j * .5, 1.0); var g := o + Vector2(-62 + j * 118, -34 + u * 46)
			forma(H * curva([g + Vector2(0, -12), g + Vector2(6, 2), g + Vector2(0, 8), g + Vector2(-6, 2)], 4), Color("bfeaff"), 2.4, Vector2.ZERO, 0)
