extends "res://boneco.gd"
# Desenho que ganhou vida: a rosquinha. O furo e a boca. Usa os mesmos campos de rosto do boneco.
const RX := 74.0
func _draw() -> void:
	if p.is_empty() or camada != "corpo": return
	var s: float = p.amassa
	draw_set_transform(Vector2(0, -p.pulo), p.tronco, Vector2(1 + s * .5, 1 - s))
	var o := Vector2(0, -104)
	for i in [-1, 1]:
		var pe := Vector2(i * (22 + p.abre), -6 - maxf(0, p.passo * i)); var q := Vector2(i * 20, -50)
		forma(capsula(q, pe, 7, 7), Color("8a4b2a"), 3, Vector2.ZERO, 0); forma(capsula(pe + Vector2(-5, 0), pe + Vector2(9, 0), 8, 7), Color("ff5f8f"), 3, Vector2.ZERO, 0)
	forma(bola(o, Vector2(RX, 66), 40), Color("e2a45c"), 4, Vector2(12, -8), 0)
	var g := []
	for i in 22: g.append(o + Vector2(0, -3) + Vector2(cos(TAU * i / 22), sin(TAU * i / 22)) * (Vector2(66, 57) + Vector2.ONE * (4.5 if i % 2 else -3.5)))
	forma(curva(g, 5), Color("ff8fb8"), 3, Vector2(9, -7), 5)
	var r := RandomNumberGenerator.new(); r.seed = 5
	for i in 26:
		var a := TAU * i / 26 + r.randf() * .2; var d := r.randf_range(.70, .90); var q := o + Vector2(cos(a) * 64 * d, sin(a) * 56 * d)
		if q.y < o.y - 8 and absf(q.x) < 48: continue
		var k := Vector2.from_angle(r.randf() * PI) * 5
		draw_line(q - k, q + k, INK, 8); draw_line(q - k, q + k, [Color("fff27a"), Color("7ae0ff"), Color("ffffff"), Color("9dff9a")][i % 4], 5)
	var B := o + Vector2(p.vira * 6, 16); var bw: float = 17 * c.boca[0]; var bh: float = 11 + 13 * c.boca[1]
	forma(bola(B, Vector2(bw + 5, bh + 5), 24), Color("c97f3f"), 2.6, Vector2.ZERO, 0); cheio(bola(B, Vector2(bw, bh), 24), Color("4b1226"))
	if c.boca[1] > .3: cheio(bola(B + Vector2(0, bh * .55), Vector2(bw * .6, bh * .35), 16), Color("ff6f86"))
	for i in [-1, 1]:
		var e := o + Vector2(i * 23 + p.vira * 11, -29); var ab: float = maxf(.1, c.olho); var R := Vector2(17, 20 * ab); var ol := bola(e, R, 22)
		if ab < .2: traco(PackedVector2Array([e + Vector2(-13, 0), e + Vector2(0, 5), e + Vector2(13, 0)]), INK, 5)
		else:
			forma(ol, Color.WHITE, 3, Vector2(0, 5), 0)
			var ip := e + Vector2(c.olhar[0] * 7, c.olhar[1] * 9 * ab)
			for z in Geometry2D.intersect_polygons(bola(ip, Vector2(9, 11) * c.pupila, 18), ol): cheio(z, INK)
			draw_circle(ip + Vector2(3, -4), 3.2 * c.pupila, Color.WHITE)
		var sb: Array = c.se if i < 0 else c.sd; var y: float = -25 - sb[0] * 12
		traco(PackedVector2Array([e + Vector2(-16 * i, y + sb[1] * 12), e + Vector2(15 * i, y - sb[1] * 6)]), INK, 7)
	for i in [-1, 1]:
		var a: Array = p.e if i < 0 else p.d; var h := o + Vector2(i * 64, 14); var m := h + Vector2(a[0], a[1]); var j := dobra(h, m, 30, 30, a[2]); var mao: String = p.maoe if i < 0 else p.maod
		forma(capsula(j, m, 6, 6), Color("8a4b2a"), 3, Vector2.ZERO, 0); forma(capsula(h, j, 6, 6), Color("8a4b2a"), 3, Vector2.ZERO, 0)
		var d := (m - j).normalized().rotated(p.punho)
		if mao == "lapis": lapis(m - d * 14, m + d * 46, 1.15)
		if mao == "espada": _espada(m, d, p.espada)
		forma(bola(m, Vector2(12, 12), 16), Color("fff4e6"), 3, Vector2(3, -2), 0)
func _espada(m: Vector2, d: Vector2, k: float) -> void:
	var n := Vector2(-d.y, d.x); var L := 128.0 * k
	var q := PackedVector2Array([m + d * 14 - n * 10, m + d * L - n * 9, m + d * (L + 22), m + d * L + n * 9, m + d * 14 + n * 10])
	forma(q, Color("dff4ff"), 3.4, Vector2.ZERO, 0)
	cheio(PackedVector2Array([m + d * 14, m + d * L, m + d * (L + 20), m + d * L + n * 8, m + d * 14 + n * 9]), Color("8fb9e6"))
	forma(capsula(m + d * 14 - n * 24, m + d * 14 + n * 24, 6, 6), Color("ffc93c"), 3, Vector2.ZERO, 0); forma(capsula(m - d * 18, m + d * 12, 6, 6), Color("7a3cc2"), 3, Vector2.ZERO, 0)
