extends Node2D
# Pessoa 2.0: proporcao adulta (cabeca : corpo perto de 1 : 3), olhos de tinta, sombra macia, membros de uma peca so. Origem nos pes. Substitui boneco.gd quando a proposta for aprovada.
const TINTA := Color("2a1f38")
var ficha = {}; var p = {}; var c = {}; var so_cabeca = false; var esp := 2.7

func cor(k: String) -> Color: return Color(ficha.get(k, "ffffff"))
func bola(o: Vector2, r: Vector2, n := 40) -> PackedVector2Array:
	var q := PackedVector2Array()
	for i in n: q.append(o + Vector2(cos(TAU * i / n) * r.x, sin(TAU * i / n) * r.y))
	return q
func curva(q: Array, k := 8) -> PackedVector2Array:              # Catmull-Rom fechada
	var r := PackedVector2Array(); var n := q.size()
	for i in n:
		for j in k: r.append((q[i] as Vector2).cubic_interpolate(q[(i + 1) % n], q[(i - 1 + n) % n], q[(i + 2) % n], float(j) / k))
	return r
func fita(a: Vector2, j: Vector2, b: Vector2, wa: float, wj: float, wb: float) -> PackedVector2Array:   # membro inteiro, junta arredondada
	var e := PackedVector2Array(); var d := PackedVector2Array(); var ps := []; var n := 18
	var j1 := j.lerp(a, .30); var j2 := j.lerp(b, .30)
	for i in n + 1:
		var u := float(i) / n
		if u < .36: ps.append(a.lerp(j1, u / .36))
		elif u > .64: ps.append(j2.lerp(b, (u - .64) / .36))
		else:
			var v := (u - .36) / .28; ps.append(j1.lerp(j, v).lerp(j.lerp(j2, v), v))
	for i in n + 1:
		var u := float(i) / n; var t: Vector2 = (ps[mini(i + 1, n)] - ps[maxi(i - 1, 0)]).normalized(); var m := Vector2(-t.y, t.x)
		var w := lerpf(wa, wj, u * 2) if u < .5 else lerpf(wj, wb, u * 2 - 1)
		e.append(ps[i] + m * w); d.append(ps[i] - m * w)
	d.reverse(); e.append_array(d); return junta([e, bola(a, Vector2(wa, wa), 20), bola(b, Vector2(wb, wb), 20)])
func junta(l: Array) -> PackedVector2Array:
	var r: PackedVector2Array = l[0]
	for i in range(1, l.size()):
		var m := Geometry2D.merge_polygons(r, l[i]); r = m[0]
		for x in m: if x.size() > r.size(): r = x
	var s := PackedVector2Array()                                  # pontos colados fazem o contorno espetar
	for x in r: if s.is_empty() or s[-1].distance_to(x) > 1.3: s.append(x)
	return s
func pinta(q: PackedVector2Array, x: Color) -> void:
	if q.size() > 2 and not Geometry2D.triangulate_polygon(q).is_empty(): draw_colored_polygon(q, x)
func linha(q: PackedVector2Array, x: Color, w: float) -> void:
	draw_polyline(q, x, w, true); draw_circle(q[0], w / 2, x); draw_circle(q[-1], w / 2, x)
func forma(q: PackedVector2Array, x: Color, som := Vector2(13, -5), e := -1.0) -> void:
	var f := q.duplicate(); f.append(q[0]); f.append(q[1])
	draw_polyline(f, TINTA, (esp if e < 0 else e) * 2)
	pinta(q, x)
	for k in 5:                                                    # sombra em cinco veus: degrade sem textura
		if som != Vector2.ZERO:
			for s in Geometry2D.clip_polygons(q, Transform2D(0, som * (k + 1) / 5.0) * q): pinta(s, Color(.20, .10, .32, .085))
	if som != Vector2.ZERO:
		for s in Geometry2D.clip_polygons(q, Transform2D(0, Vector2(-2.2, 1.8)) * q): pinta(s, Color(1, .93, .8, .26))
func dobra(h: Vector2, f: Vector2, l: float, lado: float) -> Vector2:
	var d := clampf(h.distance_to(f), 1.0, l * 2 - .5)
	return h + Vector2.from_angle((f - h).angle() + acos(d / (2 * l)) * lado) * l

func _draw() -> void:
	if so_cabeca: _cabeca(Vector2(0, 0)); return
	var q := Vector2(0, -150)
	for i in [-1, 1]:
		var pe := Vector2(p.pes[0 if i < 0 else 1], -9); var o := q + Vector2(i * 14, 0)
		forma(fita(o, dobra(o, pe + Vector2(0, -6), 69, -i if p.get("joelho", 0) == 0 else p.joelho), pe + Vector2(0, -4), 17, 13.5, 11.5), cor("calca"))
		var s := float(p.get("ponta", i))
		forma(curva([pe + Vector2(-12, -7), pe + Vector2(10 * s, -8), pe + Vector2(26 * s if s > 0 else 13, 1 if s > 0 else -4), pe + Vector2(27 if s > 0 else 13, 9), pe + Vector2(-13 if s > 0 else -27, 9), pe + Vector2(-13 if s > 0 else -26, 0)]), cor("tenis"), Vector2(5, -3))
		linha(PackedVector2Array([pe + Vector2(-11 if s > 0 else -25, 7), pe + Vector2(25 if s > 0 else 11, 7)]), Color("efe7dc"), 4)
	if p.get("atras", 0) != 0: _braco(p.atras)
	var L: float = ficha.get("largo", 1.0)
	forma(PackedVector2Array([Vector2(-10, -262), Vector2(10, -262), Vector2(11, -238), Vector2(-11, -238)]), cor("pele").darkened(.14), Vector2.ZERO)
	forma(curva([Vector2(-19, -248), Vector2(19, -248), Vector2(41 * L, -236), Vector2(43 * L, -200), Vector2(37 * L, -160), Vector2(36 * L, -138), Vector2(0, -133), Vector2(-36 * L, -138), Vector2(-37 * L, -160), Vector2(-43 * L, -200), Vector2(-41 * L, -236)]), cor("roupa"), Vector2(20, -5))
	_roupa(L)
	for i in [-1, 1]: if p.get("atras", 0) != i: _braco(i)
	_cabeca(Vector2(0, -256))

func _roupa(L: float) -> void:
	var r := cor("roupa").darkened(.28)
	if ficha.corte == "aberta":                                     # sobrecamisa sobre camiseta lisa
		forma(PackedVector2Array([Vector2(-13, -247), Vector2(13, -247), Vector2(15, -136), Vector2(-9, -135)]), cor("camisa"), Vector2(6, 0), 1.6)
		for i in [-1, 1]: forma(PackedVector2Array([Vector2(i * 9, -251), Vector2(i * 25, -245), Vector2(i * 21, -224), Vector2(i * 12, -234)]), cor("roupa").lightened(.07), Vector2.ZERO, 1.6)
	elif ficha.corte == "ziper":                                    # jaqueta curta, gola alta
		forma(curva([Vector2(-21, -254), Vector2(0, -249), Vector2(21, -254), Vector2(24, -238), Vector2(0, -231), Vector2(-24, -238)], 5), cor("roupa").darkened(.12), Vector2.ZERO, 1.8)
		linha(PackedVector2Array([Vector2(0, -231), Vector2(1, -140)]), TINTA, 2.4); linha(PackedVector2Array([Vector2(1, -226), Vector2(3, -214)]), cor("detalhe"), 4)
		linha(PackedVector2Array([Vector2(-35 * L, -146), Vector2(0, -140), Vector2(35 * L, -146)]), r, 3)
	else:                                                          # tricô de gola redonda, faixa unica
		linha(PackedVector2Array([Vector2(-17, -246), Vector2(-8, -238), Vector2(8, -238), Vector2(17, -246)]), r, 5)
		var t := Geometry2D.intersect_polygons(curva([Vector2(-41 * L, -236), Vector2(41 * L, -236), Vector2(43 * L, -200), Vector2(37 * L, -160), Vector2(-37 * L, -160), Vector2(-43 * L, -200)]), PackedVector2Array([Vector2(-60, -204), Vector2(60, -204), Vector2(60, -186), Vector2(-60, -186)]))
		for x in t: pinta(x, cor("detalhe"))

func _braco(i: int) -> void:
	var a: Array = p.e if i < 0 else p.d; var L: float = ficha.get("largo", 1.0)
	var o := Vector2(i * 34 * L, -226); var m := o + Vector2(a[0], a[1]); var j := dobra(o, m, 48, a[2]); var d := (m - j).normalized()
	if a[3] == "bolso":
		forma(fita(o, j, m, 13.5, 11.5, 10.5), cor("manga" if ficha.has("manga") else "roupa"), Vector2(7, -3))
		linha(PackedVector2Array([m + Vector2(-13, -4), m + Vector2(13, 3)]), TINTA, 4); return
	_mao(m + d * 9, d.rotated(a[4] if a.size() > 4 else 0.0), -i, a[3])
	forma(fita(o, j, m, 13.5, 11.5, 11), cor("manga" if ficha.has("manga") else "roupa"), Vector2(7, -3))
	var n := Vector2(-d.y, d.x); linha(PackedVector2Array([m - n * 9 - d * 5, m + n * 9 - d * 5]), Color(TINTA, .5), 2)
	pinta(bola(o + Vector2(-i * (2 if ficha.corte == "aberta" else 9), 5), Vector2(11.5 if ficha.corte == "aberta" else 15.0, 12), 22), cor("manga" if ficha.has("manga") else "roupa"))

func _mao(o: Vector2, d: Vector2, lado: float, tipo: String) -> void:
	var n := Vector2(-d.y, d.x) * lado; var s := cor("pele"); var l := [bola(o, Vector2(9.5, 9.5), 18)]
	if tipo == "lapis": _lapis(o - n * 16 + d * 3, o + n * 40 + d * 6)
	if tipo == "aberta":
		for k in 3:
			var v := d.rotated((k - 1) * .30 * lado); l.append(fita(o, o + v * 14, o + v * 25, 4.8, 4.5, 3.9))
		l.append(fita(o, o + n * 9 + d * 2, o + n * 17 + d * 9, 4.8, 4.4, 3.8))
	elif tipo == "aponta":
		l.append(fita(o, o + d * 13, o + d * 26, 5, 4.4, 3.4)); l.append(fita(o, o + n * 7 - d * 2, o + n * 9 + d * 6, 5, 5, 4))
	else:
		l.append(bola(o + d * 4, Vector2(11, 9.5), 18)); l.append(fita(o - d * 2, o + n * 8, o + n * 8 + d * 9, 5, 4.6, 4))
	forma(junta(l), s, Vector2(4, -2), 2.3)
	if tipo != "aberta": for k in 2: linha(PackedVector2Array([o + d * 13 - n * (k * 6 - 1), o + d * 7 - n * (k * 6 - 1)]), TINTA, 1.8)
func _lapis(a: Vector2, b: Vector2) -> void:
	var d := (b - a).normalized(); var n := Vector2(-d.y, d.x) * 3.6
	forma(PackedVector2Array([a - n, b - d * 9 - n, b, b - d * 9 + n, a + n]), Color("e0a83a"), Vector2.ZERO, 2)
	pinta(PackedVector2Array([b - d * 9 - n, b, b - d * 9 + n]), Color("f0dcc0")); draw_circle(b - d * 1.5, 1.7, TINTA)
	pinta(PackedVector2Array([a - n, a + d * 7 - n, a + d * 7 + n, a + n]), Color("c9665e"))

func _cabeca(base: Vector2) -> void:
	draw_set_transform(base, p.get("cabeca", 0.0)); var v: float = p.get("vira", 0.0)
	var R := Vector2(ficha.rosto[0], ficha.rosto[1]); var o := Vector2(v * 3, -R.y + 5); var q := PackedVector2Array(); var N: float = ficha.rosto[2]
	for i in 48:                                                   # caveira arredondada que afina no queixo
		var a := TAU * i / 48; var x := signf(cos(a)) * pow(absf(cos(a)), 2 / N); var y := signf(sin(a)) * pow(absf(sin(a)), 2 / N)
		q.append(o + Vector2(x * R.x * (1 - ficha.rosto[3] * maxf(0, y)), y * R.y))
	if ficha.cabelo_tipo == "cachos": _cachos(o, R, v, false)
	for i in [-1, 1]:
		if i * v <= .25: forma(bola(o + Vector2(i * (R.x - 1) + v * 5, 7), Vector2(7.5, 10), 18), cor("pele"), Vector2(3, -2), 2.4)
	forma(q, cor("pele"), Vector2(17, -8))
	_face(o + Vector2(v * 15, 7), v, R)
	if ficha.cabelo_tipo == "onda": _onda(o, R, v)
	elif ficha.cabelo_tipo == "gorro": _gorro(o, R, v)
	else: _cachos(o, R, v, true)
	draw_set_transform(Vector2.ZERO)

func _onda(o: Vector2, R: Vector2, v: float) -> void:              # uma massa so, jogada para o lado
	forma(curva([o + Vector2(-R.x - 3, 1), o + Vector2(-R.x - 5, -26), o + Vector2(-R.x + 6, -R.y - 6), o + Vector2(-8, -R.y - 19), o + Vector2(32, -R.y - 20), o + Vector2(R.x + 13, -R.y + 1), o + Vector2(R.x + 1, -31), o + Vector2(R.x - 8, -27),
		o + Vector2(18 + v * 8, -R.y + 23), o + Vector2(-16 + v * 8, -R.y + 26), o + Vector2(-R.x + 13 + v * 5, -22), o + Vector2(-R.x + 6, -1)]), cor("cabelo"), Vector2(9, -8))
	linha(PackedVector2Array([o + Vector2(-16, -R.y - 3), o + Vector2(8, -R.y - 9), o + Vector2(34, -R.y - 8)]), cor("cabelo").lightened(.24), 3.4)
func _gorro(o: Vector2, R: Vector2, v: float) -> void:
	for i in [-1, 1]: forma(curva([o + Vector2(i * (R.x + 1), -22), o + Vector2(i * (R.x + 3), -4), o + Vector2(i * (R.x - 5), 4), o + Vector2(i * (R.x - 9), -20)], 5), cor("cabelo"), Vector2.ZERO, 2.2)
	forma(curva([o + Vector2(-R.x - 3, -24), o + Vector2(-R.x + 2, -R.y - 4), o + Vector2(-14, -R.y - 24), o + Vector2(20, -R.y - 23), o + Vector2(R.x + 1, -R.y - 2), o + Vector2(R.x + 3, -24), o + Vector2(0, -20)]), cor("gorro"), Vector2(15, -7))
	forma(curva([o + Vector2(-R.x - 6, -34), o + Vector2(0, -42), o + Vector2(R.x + 6, -34), o + Vector2(R.x + 5, -17), o + Vector2(0, -24), o + Vector2(-R.x - 5, -17)]), cor("gorro").lightened(.08), Vector2(10, -4))
	forma(PackedVector2Array([o + Vector2(18 + v * 9, -38), o + Vector2(32 + v * 7, -36), o + Vector2(32 + v * 7, -24), o + Vector2(18 + v * 9, -25)]), cor("detalhe"), Vector2.ZERO, 1.6)
func _cachos(o: Vector2, R: Vector2, v: float, frente: bool) -> void:
	var l := []
	if not frente:
		for i in 13:
			var a := PI + PI * (i - 1.0) / 10.0; l.append(bola(o + Vector2(cos(a) * (R.x + 7), sin(a) * (R.y + 7) - 5), Vector2(19, 19), 20))
		l.append(bola(o + Vector2(0, -18), R, 30)); forma(junta(l), cor("cabelo"), Vector2(12, -8))
	else:
		for i in 6: l.append(bola(o + Vector2(-37 + i * 15 + v * 5, -R.y + 9 + 5 * absf(i - 2.5)), Vector2(13, 13), 18))
		l.append(bola(o + Vector2(0, -R.y - 2), Vector2(R.x, 17), 30)); l.append(bola(o + Vector2(-R.x + 3, -R.y + 24), Vector2(12, 16), 20)); l.append(bola(o + Vector2(R.x - 3, -R.y + 24), Vector2(12, 16), 20)); var u := junta(l)
		pinta(u, cor("cabelo")); 
		for i in 5: draw_arc(o + Vector2(-30 + i * 15, -R.y - 6 + 3 * absf(i - 2)), 7, PI * 1.1, PI * 1.75, 8, cor("cabelo").lightened(.22), 2.8, true)

func _face(o: Vector2, v: float, R: Vector2) -> void:
	for i in [-1, 1]:
		var e := o + Vector2(i * 19 * (1 - absf(v) * .10), 0); var k := 1.0 - .20 * maxf(0, v * i); var ab: float = c.olho; var s: Array = c.se if i < 0 else c.sd
		var ip := e + Vector2(c.olhar[0] * 3.5, c.olhar[1] * 3)
		if c.get("ri", 0) > 0:                                     # olho fechado de riso
			linha(PackedVector2Array([e + Vector2(-10, 4), e + Vector2(-5, -2), e + Vector2(0, -4), e + Vector2(5, -2), e + Vector2(10, 4)]), TINTA, 4.4)
		elif c.get("branco", 0) > 0:                               # choque: o branco so aparece aqui
			forma(bola(e, Vector2(13.5 * k, 16 * ab), 26), Color("fbf4ea"), Vector2(0, 4), 2.3); draw_circle(ip, 4.6 * c.get("pupila", 1.0), TINTA)
		else:
			var ol := bola(ip, Vector2(7.6 * k, 13.5 * minf(ab, 1.0)), 24)
			if c.get("tampa", 0) > 0:                              # palpebra reta: ironia, tedio, raiva
				var y: float = ip.y - 13 * ab + 22 * c.tampa; var g: float = c.get("corte", 0.0) * i
				for x in Geometry2D.clip_polygons(ol, PackedVector2Array([Vector2(e.x - 20, -400), Vector2(e.x + 20, -400), Vector2(e.x + 20, y - g * 20), Vector2(e.x - 20, y + g * 20)])): pinta(x, TINTA)
				linha(PackedVector2Array([Vector2(e.x - 11, y + g * 11), Vector2(e.x + 11, y - g * 11)]), TINTA, 3.6)
			else: pinta(ol, TINTA)
			if ab > .5: draw_circle(ip + Vector2(2.4, -5 + 12 * c.get("tampa", 0)), 2.3, Color("fbf4ea"))
		var b := e + Vector2(0, -23 - s[0] * 8); var g2: float = s[1] * i
		linha(PackedVector2Array([b + Vector2(-13, g2 * 13 + 1.5), b + Vector2(0, -1.5), b + Vector2(13, -g2 * 13 + 1.5)]), cor("sobrancelha" if ficha.has("sobrancelha") else "cabelo"), 6.2)
	if ficha.get("nariz", false): linha(PackedVector2Array([o + Vector2(v * 7 + 1, 8), o + Vector2(v * 7 + 4, 14), o + Vector2(v * 7 - 1, 15)]), Color(TINTA, .75), 2.4)
	var m := o + Vector2(v * 4 + c.get("lado", 0.0), 22); var w: float = 15 * c.boca[0]; var a: float = 20 * c.boca[1]; var h: float = 7 * c.boca[2]; var z: float = c.get("torta", 0.0) * 6
	var cima := PackedVector2Array(); var baixo := PackedVector2Array()
	for j in 17:
		var x := j / 8.0 - 1; cima.append(m + Vector2(x * w, -h * x * x + h * .5 - z * x)); baixo.append(m + Vector2(-x * w, -h * x * x + h * .5 + z * x + a * sqrt(maxf(0, 1 - x * x))))
	if a > 3:
		var bo := cima.duplicate(); bo.append_array(baixo.slice(1, -1))
		if c.get("redonda", 0) > 0: bo = bola(m + Vector2(0, a * .5), Vector2(w, a * .62), 26)
		forma(bo, Color("571a35"), Vector2.ZERO, 2.2)
		for x in Geometry2D.intersect_polygons(bo, bola(m + Vector2(0, a + h * .3), Vector2(w * .62, a * .42), 18)): pinta(x, Color("d8707a"))
		if c.get("dentes", 0) > 0:
			for x in Geometry2D.intersect_polygons(bo, Transform2D(0, Vector2(0, 0)) * PackedVector2Array([m + Vector2(-w, -14), m + Vector2(w, -14), m + Vector2(w, h * .5 + a * c.dentes), m + Vector2(-w, h * .5 + a * c.dentes)])): pinta(x, Color("fbf4ea"))
	else: linha(cima, TINTA, 3.8)
	if c.get("suor", 0) > 0:
		var g := Vector2(R.x - 12, -8) + o; forma(curva([g + Vector2(0, -9), g + Vector2(5, 2), g + Vector2(0, 7), g + Vector2(-5, 2)], 5), Color("b9dcea"), Vector2.ZERO, 1.8)
