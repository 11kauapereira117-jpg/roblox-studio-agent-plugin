extends "res://traco.gd"
# Cenario em camadas: cada camada desenha uma vez e so se move (parallax).
var camada = ""
var acesas: Array = []       # janelas que reagem a musica
var fonte: Font

func grad(r: Rect2, a: Color, b: Color) -> void:
	draw_polygon(PackedVector2Array([r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)]), PackedColorArray([a, a, b, b]))

func _draw() -> void:
	var g = RandomNumberGenerator.new(); g.seed = hash(camada)
	match camada:
		"ceu": _ceu(g)
		"longe": _longe(g)
		"meio": _meio(g)
		"avenida": _avenida(g)
		"perto": _perto(g)
		"chao": _chao(g)
		"frente": _frente(g)

func _ceu(g) -> void:
	grad(Rect2(-900, -2300, 1800, 1500), Color("0d1030"), Color("2b2461")); grad(Rect2(-900, -800, 1800, 900), Color("2b2461"), Color("c2557f"))
	for i in 130:
		var p = Vector2(g.randf_range(-800, 800), g.randf_range(-1900, -520)); draw_circle(p, g.randf_range(.8, 2.6), Color(1, 1, 1, g.randf_range(.25, .9)))
	var l = Vector2(-190, -1020)
	for i in 9: draw_circle(l, 150 + (9 - i) * 22, Color(.75, .85, 1, .028))
	draw_circle(l, 150, Color("e9edff"))
	for c in [[-50, -40, 30], [30, 20, 42], [60, -60, 18], [-30, 70, 22], [-90, 20, 14], [88, 46, 16]]: draw_circle(l + Vector2(c[0], c[1]), c[2], Color("c6cdef"))
	for k in 7:
		var y = -1250.0 + k * 135; var x = g.randf_range(-600, 300); var w = g.randf_range(260, 520)
		var P = [Vector2(x, y + 14)]
		for i in 7: P.append(Vector2(x + w * (i + .5) / 7, y - g.randf_range(8, 46)))
		P.append(Vector2(x + w, y + 14)); P.append(Vector2(x + w * .5, y + 26))
		cheio(curva(P, 4), Color(.42 + k * .05, .32 + k * .02, .62, .38))

func _longe(g) -> void:
	for n in 2:
		var x = -900.0
		while x < 900:
			var w: float = g.randf_range(70, 150); var h: float = g.randf_range(330, 760) - n * 170
			var c = Color("4a3a78") if n == 0 else Color("3a2e66")
			grad(Rect2(x, -h, w, h + 60), c, c.lerp(Color("a34d7c"), .55))
			if g.randf() < .5: draw_rect(Rect2(x + w * .3, -h - 34, w * .3, 34), c)
			if g.randf() < .4: draw_line(Vector2(x + w * .5, -h), Vector2(x + w * .5, -h - 90), c, 4)
			for i in int(w / 17):
				for j in int(h / 26):
					if g.randf() < .30: draw_rect(Rect2(x + 7 + i * 17, -h + 12 + j * 26, 8, 12), Color(1, .82, .5, g.randf_range(.25, .7)))
			x += w + g.randf_range(-6, 14)

func janela(r: Rect2, g, parede: Color, viva := .5) -> void:
	draw_rect(r.grow(7), parede.darkened(.45)); draw_rect(Rect2(r.position - Vector2(11, -r.size.y - 5), Vector2(r.size.x + 22, 11)), parede.lightened(.16))
	var on: bool = g.randf() < viva
	var c = Color("ffca6e") if on else Color("26284e")
	grad(r, c.lightened(.12) if on else c.lightened(.1), c.darkened(.2) if on else c)
	if on and g.randf() < .6:
		draw_colored_polygon(PackedVector2Array([r.position, r.position + Vector2(r.size.x * .3, 0), r.position + Vector2(r.size.x * .16, r.size.y)  , r.position + Vector2(0, r.size.y)]), Color("b4543f"))
		draw_colored_polygon(PackedVector2Array([r.position + Vector2(r.size.x, 0), r.position + Vector2(r.size.x * .7, 0), r.position + Vector2(r.size.x * .84, r.size.y), r.end]), Color("b4543f"))
	elif not on: draw_colored_polygon(PackedVector2Array([r.position + Vector2(4, r.size.y * .7), r.position + Vector2(r.size.x * .7, 0), r.position + Vector2(r.size.x * .9, 0), r.position + Vector2(4, r.size.y)]), Color(1, 1, 1, .07))
	draw_line(r.position + Vector2(r.size.x / 2, 0), r.position + Vector2(r.size.x / 2, r.size.y), parede.darkened(.55), 4); draw_line(r.position + Vector2(0, r.size.y * .45), r.position + Vector2(r.size.x, r.size.y * .45), parede.darkened(.55), 4)
	acesas.append(r)

func predio(x: float, w: float, h: float, c: Color, g, base := 60.0) -> void:
	grad(Rect2(x, -h, w, h + base), c, c.darkened(.45))
	for i in int(w * h / 5200):                              # tijolos aparentes
		var p = Vector2(x + g.randf_range(6, w - 40), -g.randf_range(20, h - 10)); p.y = snappedf(p.y, 13)
		draw_rect(Rect2(p, Vector2(26, 10)), c.lightened(.10) if g.randf() < .5 else c.darkened(.18))
	draw_rect(Rect2(x - 12, -h - 26, w + 24, 26), c.darkened(.3)); draw_rect(Rect2(x - 18, -h - 38, w + 36, 14), c.lightened(.18))
	var nx = maxi(1, int(w / 116)); var y = -h + 60
	while y < -230:
		for i in nx: janela(Rect2(x + w * (i + .5) / nx - 27, y, 54, 84), g, c)
		draw_rect(Rect2(x, y + 124, w, 7), c.darkened(.25)); y += 168
	grad(Rect2(x, -h, 16, h), Color(.62, .82, 1, .22), Color(.62, .82, 1, 0))

func _meio(g) -> void:
	for d in [[-760, 250, 960], [-500, 190, 740], [-330, 120, 560], [215, 130, 610], [335, 200, 830], [540, 260, 1010]]:
		predio(d[0], d[1], d[2], Color("5b3f7e").lerp(Color("7c4070"), g.randf()), g)
	for x in [-420.0, 430.0]:                                # caixas-dagua
		var y = -774.0 if x < 0 else -864.0
		for k in [-34, 34]: draw_line(Vector2(x + k, y), Vector2(x + k * .8, y - 62), Color("2a1f45"), 9)
		grad(Rect2(x - 48, y - 160, 96, 100), Color("7a4a5e"), Color("4a2d4c")); draw_colored_polygon(PackedVector2Array([Vector2(x - 58, y - 158), Vector2(x, y - 212), Vector2(x + 58, y - 158)]), Color("38264f"))

func _avenida(g) -> void:
	draw_polygon(PackedVector2Array([Vector2(-150, -150), Vector2(150, -150), Vector2(520, 60), Vector2(520, 500), Vector2(-520, 500), Vector2(-520, 60)]), PackedColorArray([Color("8d4a78"), Color("8d4a78"), Color("41345f"), Color("2c2547"), Color("2c2547"), Color("41345f")]))
	for i in 7:
		var t = pow(i / 7.0, 2); var y = lerpf(-148, 60, t)
		draw_colored_polygon(PackedVector2Array([Vector2(-5 - t * 12, y), Vector2(5 + t * 12, y), Vector2(6 + t * 15, y + 6 + t * 22), Vector2(-6 - t * 15, y + 6 + t * 22)]), Color(1, .85, .6, .5))
	for i in 9: draw_polyline(PackedVector2Array([Vector2(g.randf_range(-260, 260), -20 + i * 9), Vector2(g.randf_range(-300, 300), 4 + i * 9), Vector2(g.randf_range(-320, 320), 18 + i * 9)]), Color("241d3d"), 4)

func letreiro(p: Vector2, t: String, c: Color, tam: int) -> void:
	var w = fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	draw_rect(Rect2(p.x - 18, p.y - tam * 1.02, w + 36, tam * 1.42), INK); draw_rect(Rect2(p.x - 13, p.y - tam * .96, w + 26, tam * 1.3), c.darkened(.78)); draw_rect(Rect2(p.x - 9, p.y - tam * .90, w + 18, tam * 1.18), c, false, 4)
	draw_string_outline(fonte, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 14, Color(c, .35)); draw_string(fonte, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, c.lightened(.55))

func _perto(g) -> void:
	predio(-1010, 640, 1460, Color("6b3b52"), g, 40); predio(372, 640, 1320, Color("3f4a78"), g, 40)
	for s in [-1, 1]:                                        # escada de incendio
		var x0 = -560.0 if s < 0 else 420.0
		for k in 4:
			var y = -1240.0 + k * 250
			draw_rect(Rect2(x0, y, 160, 8), Color("1d1830")); draw_line(Vector2(x0 + 8, y + 4), Vector2(x0 + 150, y + 250), Color("1d1830"), 7); draw_rect(Rect2(x0, y - 52, 160, 5), Color("1d1830"))
			for i in 9: draw_line(Vector2(x0 + i * 20, y), Vector2(x0 + i * 20, y - 52), Color("1d1830"), 4)
	for l in [[-1000, 610, Color("e2603f"), "FLIPERAMA", Color("ff4fa0")], [392, 600, Color("2f9c8a"), "LAMEN 24H", Color("4fe8ff")]]:
		var x: float = l[0]; var w: float = l[1]                   # loja no terreo
		draw_rect(Rect2(x, -214, w, 214), Color("1c1730")); grad(Rect2(x + 26, -176, w - 210, 146), Color("ffd98a"), Color("d9774a"))
		for i in 6:
			var b = Vector2(x + 50 + i * (w - 250) / 6, -30); var h: float = g.randf_range(50, 108)
			draw_rect(Rect2(b.x, b.y - h, 40, h), Color("5a2c4a")); draw_rect(Rect2(b.x + 5, b.y - h + 8, 30, 26), l[4].darkened(.1))
		draw_rect(Rect2(x + w - 150, -178, 104, 178), Color("6a3a2c")); draw_rect(Rect2(x + w - 138, -166, 80, 92), Color("ffc46a")); draw_circle(Vector2(x + w - 62, -58), 6, Color("f3c74a"))
		for i in 12:
			var a = x - 6 + i * (w + 12) / 12.0; var b = (w + 12) / 12.0
			draw_colored_polygon(PackedVector2Array([Vector2(a + 6, -244), Vector2(a + b + 6 * 0, -244), Vector2(a + b, -186), Vector2(a + b / 2, -170), Vector2(a, -186)]), l[2] if i % 2 == 0 else Color("efe3cf"))
		letreiro(Vector2(x + (190 if x < 0 else 40), -290), l[3], l[4], 62)

func _chao(g) -> void:
	grad(Rect2(-1400, -8, 2800, 74), Color("8a7fa6"), Color("6c628c"))
	for i in 24: draw_line(Vector2(-1400 + i * 120, -8), Vector2(-1416 + i * 124, 66), Color("4c446b"), 4)
	draw_rect(Rect2(-1400, 28, 2800, 4), Color("57507a")); draw_rect(Rect2(-1400, 66, 2800, 26), Color("b3a9c8")); draw_rect(Rect2(-1400, 88, 2800, 20), Color("40395c"))
	grad(Rect2(-1400, 106, 2800, 800), Color("332c4d"), Color("17132a"))
	for i in 90: draw_circle(Vector2(g.randf_range(-1300, 1300), g.randf_range(120, 620)), g.randf_range(1.5, 4), Color(.5, .46, .68, .35))
	for i in 12: draw_colored_polygon(PackedVector2Array([Vector2(-1300 + i * 230, 250), Vector2(-1180 + i * 230, 250), Vector2(-1194 + i * 230, 274), Vector2(-1318 + i * 230, 274)]), Color("d9b56a"))
	for p in [[-150, 176, 190], [230, 330, 240], [-420, 380, 170]]:    # pocas com reflexo do neon
		cheio(curva([Vector2(p[0] - p[2], p[1]), Vector2(p[0] - p[2] * .4, p[1] - 22), Vector2(p[0] + p[2] * .5, p[1] - 18), Vector2(p[0] + p[2], p[1] + 4), Vector2(p[0] + p[2] * .3, p[1] + 24), Vector2(p[0] - p[2] * .6, p[1] + 20)], 5), Color("5a4b93"))
		for i in 5: draw_rect(Rect2(p[0] - p[2] * .5 + i * 34, p[1] - 8 + (i % 3) * 7, 46, 4), Color(1, .5, .75, .55) if i % 2 else Color(.5, .92, 1, .55))
	# poste
	var x = -262.0
	draw_rect(Rect2(x - 20, -44, 40, 48), INK); draw_rect(Rect2(x - 9, -560, 18, 540), Color("231c38")); draw_rect(Rect2(x - 5, -560, 5, 540), Color("6c6496"))
	draw_polyline(PackedVector2Array([Vector2(x, -552), Vector2(x + 14, -596), Vector2(x + 60, -612), Vector2(x + 104, -604)]), Color("231c38"), 13); cheio(PackedVector2Array([Vector2(x + 82, -612), Vector2(x + 126, -612), Vector2(x + 142, -580), Vector2(x + 66, -580)]), INK); draw_rect(Rect2(x + 74, -582, 60, 10), Color("fff0b8"))
	# hidrante, lixeira, caixas
	forma(curva([Vector2(276, 6), Vector2(276, -58), Vector2(298, -82), Vector2(320, -58), Vector2(320, 6)], 4), Color("d8432c"), 4, Vector2(9, -3), 3); draw_rect(Rect2(266, -48, 64, 13), Color("a92f20")); draw_circle(Vector2(298, -30), 9, Color("f3c74a"))
	forma(PackedVector2Array([Vector2(356, 6), Vector2(348, -112), Vector2(446, -112), Vector2(438, 6)]), Color("3f6f6a"), 4, Vector2(16, 0), 4); draw_rect(Rect2(340, -128, 114, 18), INK); draw_rect(Rect2(344, -124, 106, 10), Color("5f9b92"))
	for i in 3: draw_line(Vector2(370 + i * 27, -96), Vector2(373 + i * 25, -8), Color("2b4d4c"), 6)
	forma(PackedVector2Array([Vector2(-470, 6), Vector2(-470, -84), Vector2(-366, -84), Vector2(-366, 6)]), Color("a8743f"), 4, Vector2(18, -8), 4); draw_rect(Rect2(-428, -84, 20, 90), Color("d9b56a"))

func _frente(g) -> void:
	var c = Color("0b0817")
	for s in [-1.0, 1.0]:
		for i in 13:
			var o = Vector2(s * (520 + (i % 4) * 26), 470); var a: float = -PI / 2 - s * (.15 + g.randf() * .75); var l: float = g.randf_range(150, 330)
			draw_colored_polygon(PackedVector2Array([o + Vector2(-15, 0), o + Vector2.from_angle(a) * l * .6 + Vector2(-12, 0), o + Vector2.from_angle(a - s * .16) * l, o + Vector2.from_angle(a) * l * .6 + Vector2(12, 0), o + Vector2(15, 0)]), c)
