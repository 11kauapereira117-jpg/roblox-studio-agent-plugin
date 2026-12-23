extends "res://pessoa.gd"
# Tres linguagens de desenho. A: forma minima e exagero. B: recorte editorial, sem contorno. C: silhueta chapada, sombra dura e luz de recorte.
var quem = "A"
const N := Color("1b1822")
func chapa(q: PackedVector2Array, x: Color, e := 0.0) -> void:
	if e > 0:
		var f := q.duplicate(); f.append(q[0]); f.append(q[1]); draw_polyline(f, N, e * 2)
	pinta(q, x)
func corte(q: PackedVector2Array, r: PackedVector2Array, x: Color) -> void:
	for s in Geometry2D.intersect_polygons(q, r): pinta(s, x)
func poli(a: Array) -> PackedVector2Array:
	var r := PackedVector2Array()
	for i in range(0, a.size(), 2): r.append(Vector2(a[i], a[i + 1]))
	return r
func cv(a: Array, k := 7) -> PackedVector2Array: return curva(Array(poli(a)), k)
func risco(a: Array, x: Color, w: float) -> void: linha(poli(a), x, w)
func arco(a: Array, x: Color, w: float) -> void:                 # curva aberta suave por pontos
	var p := poli(a); var r := PackedVector2Array(); var n := p.size()
	for i in n - 1:
		for j in 8: r.append(p[i].cubic_interpolate(p[i + 1], p[maxi(i - 1, 0)], p[mini(i + 2, n - 1)], j / 8.0))
	r.append(p[-1]); linha(r, x, w)
func nota(o: Vector2, a: float, k := 1.0) -> void:
	var t := Transform2D(a, Vector2(k, k), 0, o); chapa(t * poli([-24, -11, 24, -11, 24, 11, -24, 11]), Color("a9c39a"), 1.8 * k)
	var f := t * poli([-19, -7, 19, -7, 19, 7, -19, 7, -19, -7]); draw_polyline(f, Color("55765a"), 1.5 * k); draw_circle(o, 4.6 * k, Color("55765a"))
func _draw() -> void: call(quem)

func A() -> void:                                                 # GIL: cabeca enorme, corpo de graveto dentro de um casaco inflado
	var pele := Color("e9a877"); var cas := Color("d9563b"); var e := 3.4
	for i in [-1, 1]:
		var o := Vector2(i * 13, -112); var pe := Vector2(i * 34, -40 if i < 0 else -10)
		chapa(fita(o, Vector2(i * 46, -72 if i < 0 else -58), pe, 6.5, 6, 5.5), Color("2b2a35"), e)
		chapa(cv([pe.x - 15 + i * 6, pe.y - 9, pe.x + 10 + i * 8, pe.y - 11, pe.x + 22 + i * 8, pe.y + 2, pe.x + 21 + i * 8, pe.y + 13, pe.x - 22 + i * 8, pe.y + 13, pe.x - 23 + i * 6, pe.y]), Color("f3eee4"), e)
		risco([pe.x - 18 + i * 7, pe.y + 6, pe.x + 17 + i * 8, pe.y + 6], cas, 4)
	for i in [-1, 1]:                                               # mangas em gomos, bracos para cima agarrando dinheiro
		var a := Vector2(i * 34, -186); var m := Vector2(i * 104, -262); var g := []
		for k in 5: g.append(bola(a.lerp(m, k / 4.1) + Vector2(i * 9 * sin(k * .78), 12 * sin(k * .78)), Vector2(20 - k * 1.4, 18 - k * 1.2), 24))
		var pu := Vector2(i * 98, -254); nota(pu + Vector2(i * 14, -38), i * .5, .95); nota(pu + Vector2(i * 30, -26), i * 1.1, .95)
		chapa(junta([fita(pu, pu + Vector2(i * 6, -8), pu + Vector2(i * 11, -17), 6, 6, 6), bola(pu + Vector2(i * 13, -23), Vector2(12, 11), 20)]), pele, e)
		for k in 3: risco([pu.x + i * (6 + k * 7), pu.y - 30 + k * 2, pu.x + i * (8 + k * 7), pu.y - 22 + k * 2], N, 2.4)
		chapa(junta(g), cas, e)
		for k in [1, 2, 3, 4]: 
			var o: Vector2 = a.lerp(m, (k - .5) / 4.1) + Vector2(i * 9, 12) * sin((k - .5) * .78); risco([o.x - 9, o.y - 9 * i, o.x + 9, o.y + 9 * i], N, 2.4)
	var g2 := []
	for k in 4: g2.append(bola(Vector2(0, -196 + k * 27), Vector2([44, 53, 53, 45][k], 20), 34))
	chapa(junta(g2), cas, e)
	for k in 3: arco([-44, -184 + k * 27, 0, -178 + k * 27, 44, -184 + k * 27], N, 2.6)
	risco([0, -206, 0, -98], N, 3); chapa(poli([14, -170, 32, -172, 32, -158, 14, -156]), Color("f3eee4"))
	draw_set_transform(Vector2(0, -206), -.10)
	var c0 := Vector2(0, -66); var cab := bola(c0, Vector2(78, 74), 60)
	chapa(bola(c0 + Vector2(12, -92), Vector2(19, 17), 26), N, e); chapa(cab, pele, e)
	corte(cab, cv([-90, -150, 90, -150, 88, -88, 40, -112, 0, -116, -40, -112, -88, -88]), N)
	risco([1, -127, 5, -138], Color("d9563b"), 9)
	chapa(cv([-40, -62, 0, -70, 44, -64, 52, -40, 34, -6, 2, 2, -30, -8, -48, -40]), Color("5a1426"), e)        # boca do tamanho da ganancia
	var bo := cv([-40, -62, 0, -70, 44, -64, 52, -40, 34, -6, 2, 2, -30, -8, -48, -40])
	corte(bo, poli([-60, -90, 60, -90, 60, -50, -60, -49]), Color("f7f1e6")); corte(bo, bola(Vector2(4, 4), Vector2(30, 22)), Color("d9626e"))
	for x in [-16, 4, 24]: risco([x, -66, x, -51], Color(N, .35), 1.6)
	for i in [-1, 1]:                                               # olhos so de tinta; um arregala, o outro aperta
		chapa(bola(Vector2(i * 27 + 2, -87), Vector2(8, 14 if i > 0 else 10), 24), N); draw_circle(Vector2(i * 27 + 4, -92 if i > 0 else -90), 2.8, Color.WHITE)
	chapa(cv([-10, 0, 4, 3, 16, -1, 10, 13, 2, 17, -5, 12], 5), N); risco([-52, -36, -46, -26], Color(N, .8), 3)
	arco([-46, -101, -30, -109, -12, -99], N, 7); arco([14, -114, 32, -124, 50, -110], N, 7)
	draw_set_transform(Vector2.ZERO)

func B() -> void:                                                 # NESTOR: cabeca pequena de perfil, ombro largo, camisa aberta. Recorte de papel
	var pele := Color("b9744a"); var sp := Color("93542f"); var cam := Color("efe3c8"); var cal := Color("1f3a4a")
	chapa(poli([-34, -196, 24, -196, 36, -120, 40, -10, 18, -10, 8, -116, -4, -140, -26, -112, -46, -10, -68, -10, -56, -120]), cal)
	chapa(poli([-10, -168, -4, -140, 8, -116, 18, -10, 28, -10, 24, -120, 8, -170]), Color("152936"))
	chapa(poli([-70, -12, -44, -12, -26, -2, -22, 4, -72, 4]), N); chapa(poli([16, -12, 42, -12, 60, -2, 64, 4, 14, 4]), N)
	chapa(poli([-58, -318, -12, -340, 32, -334, 58, -312, 48, -250, 34, -186, -42, -186, -50, -250]), cam)
	var tr := poli([-58, -318, -12, -340, 32, -334, 58, -312, 48, -250, 34, -186, -42, -186, -50, -250])
	for q in [[-40, -290, .4], [-28, -236, -.5], [-44, -205, .9], [44, -286, -.7], [38, -236, .5], [28, -202, -.2]]:      # estampa de folhas
		var t := Transform2D(q[2], Vector2(q[0], q[1])); corte(tr, t * cv([0, -20, 9, -4, 0, 18, -9, -4], 5), Color("c7432f")); corte(tr, t * poli([-1, -16, 1, -16, 1, 24, -1, 24]), Color("1f3a4a"))
	chapa(poli([-4, -340, 24, -336, 20, -290, 10, -232]), pele); chapa(poli([-4, -340, 8, -338, 12, -262, 10, -232]), sp)
	chapa(poli([-14, -344, -2, -340, 2, -300, -20, -322]), cam.darkened(.12)); chapa(poli([22, -338, 38, -334, 38, -318, 21, -302]), cam.darkened(.12))
	arco([0, -312, 10, -298, 20, -312], Color("e2b13c"), 3)
	chapa(poli([-8, -372, 18, -368, 20, -330, 6, -320, -6, -334]), sp)
	# cabeca: um bloco com nariz
	chapa(poli([-24, -426, -10, -442, 18, -444, 34, -430, 36, -412, 66, -390, 60, -380, 38, -380, 40, -364, 30, -352, 4, -350, -16, -364, -26, -392]), pele)
	chapa(poli([-26, -392, -16, -364, 4, -350, 12, -350, 2, -370, -8, -396]), sp); chapa(poli([66, -390, 60, -380, 38, -380, 44, -388]), sp)
	chapa(poli([-32, -402, -34, -436, -14, -458, 24, -460, 46, -446, 38, -430, 12, -432, -6, -424, -10, -398, -20, -392]), N)
	chapa(cv([-18, -404, -6, -404, -6, -386, -16, -384], 5), pele); arco([-13, -399, -9, -396, -12, -390], sp, 2.6)
	chapa(poli([30, -379, 56, -378, 62, -368, 44, -370, 30, -364, 22, -368]), N)                         # bigode
	risco([30, -359, 40, -361], Color("5a2418"), 3)
	chapa(poli([6, -414, 32, -414, 31, -402, 24, -397, 10, -399]), Color("f7f1e6")); chapa(poli([4, -417, 35, -416, 34, -409, 6, -409]), sp); draw_circle(Vector2(25, -405), 4, N)
	chapa(poli([2, -426, 38, -421, 38, -414, 4, -419]), N)
	# braco de tras abraca o maco, braco da frente mostra a carteirinha
	for k in 4:
		var y := -246 - k * 17; chapa(poli([-116, y - 6, -44, y - 14, -40, y, -112, y + 8]), Color("8fae84") if k % 2 else Color("a9c39a")); chapa(poli([-88, y - 9, -72, y - 11, -68, y + 3, -84, y + 5]), Color("e2b13c"))
	chapa(poli([-58, -318, -34, -314, -62, -262, -76, -258, -84, -272]), cam.darkened(.10)); chapa(poli([-84, -272, -66, -262, -74, -232, -98, -226, -106, -238, -90, -246]), pele)
	chapa(poli([58, -312, 36, -306, 60, -262, 78, -268]), cam.darkened(.06)); chapa(poli([60, -262, 78, -268, 112, -296, 118, -308, 104, -312, 98, -302, 72, -286]), pele)
	chapa(poli([100, -338, 130, -334, 127, -312, 98, -316]), Color("6b3524")); chapa(poli([100, -338, 130, -334, 129, -328, 99, -332]), Color("8a4a33")); chapa(poli([106, -314, 112, -326, 118, -324, 115, -310]), pele)

func caixa_moca() -> void:                                          # atendente: so paciencia acabada
	var pele := Color("7d4a35"); chapa(poli([-52, -120, -30, -166, 30, -166, 52, -120, 58, 0, -58, 0]), Color("d9a441")); chapa(poli([-10, -180, 12, -180, 14, -150, 0, -138, -12, -150]), pele.darkened(.2))
	chapa(poli([-52, -196, -48, -262, -16, -292, 22, -290, 50, -260, 54, -196, 34, -186, -34, -186]), N)
	chapa(poli([-30, -250, 28, -250, 30, -200, 14, -176, -14, -176, -30, -200]), pele); chapa(poli([-34, -252, -20, -272, 34, -262, 32, -238, 4, -250, -30, -232]), N)
	for i in [-1, 1]:
		chapa(poli([i * 16 - 14, -230, i * 16 + 14, -230, i * 16 + 11, -210, i * 16 - 11, -210]), Color("f7f1e6")); chapa(poli([i * 16 - 14, -231, i * 16 + 14, -231, i * 16 + 13, -219, i * 16 - 13, -219]), pele.darkened(.25)); draw_circle(Vector2(i * 16 - 5, -215), 3.4, N)
		draw_polyline(poli([i * 16 - 15, -232, i * 16 + 15, -232, i * 16 + 12, -208, i * 16 - 12, -208, i * 16 - 15, -232]), Color("c7432f"), 4)
	risco([-9, -190, 9, -190], N, 3.4)
	chapa(poli([20, -122, 50, -118, 44, -150, 36, -176, 24, -180, 20, -168, 30, -160]), pele)

func C() -> void:
	draw_set_transform(Vector2.ZERO, 0, Vector2(.98, 1.30))
	_corpoC(); draw_set_transform(Vector2(0, -296), .05, Vector2(.84, .84)); _cabecaC(); draw_set_transform(Vector2.ZERO)
func _corpoC() -> void:                                                 # LIA: massa de cabelo e casaco; sombra dura, luz do poste
	var cas := Color("d8a53a"); var es := Color("8a5b3a"); var cab := Color("17151f"); var pele := Color("c98d6b"); var luz := Color("ffe2a0")
	for i in [-1, 1]:
		var o := Vector2(i * 17, -96); var pe := Vector2(i * 34 + (10 if i > 0 else -14), -12)
		pinta(fita(o, Vector2(i * 30, -54), pe, 9, 8, 7), cab); pinta(poli([pe.x - 12, pe.y - 22, pe.x + 10, pe.y - 22, pe.x + 13, pe.y, pe.x + 30, pe.y + 6, pe.x + 30, pe.y + 14, pe.x - 13, pe.y + 14]), Color("8c2f2f"))
	var c0 := cv([-34, -232, 0, -240, 34, -232, 50, -170, 76, -84, 60, -76, 0, -70, -66, -78, -82, -88, -52, -170], 9)
	pinta(c0, cas)
	for s in Geometry2D.clip_polygons(c0, Transform2D(0, Vector2(46, -6)) * c0): pinta(s, es)
	corte(c0, poli([-4, -240, 2, -240, 6, -60, 0, -60]), Color(N, .75))
	for y in [-196, -164, -132]: draw_circle(Vector2(12, y), 4, N)
	pinta(fita(Vector2(34, -214), Vector2(76, -176), Vector2(104, -138), 16, 14, 12), cas); pinta(fita(Vector2(30, -206), Vector2(70, -168), Vector2(98, -132), 7, 6, 5), es); pinta(bola(Vector2(110, -130), Vector2(11, 10), 20), pele)
	pinta(fita(Vector2(-34, -212), Vector2(-66, -178), Vector2(-26, -160), 15, 13, 11), es); pinta(bola(Vector2(-16, -156), Vector2(10, 9), 20), pele.darkened(.25)); nota(Vector2(-4, -166), -.5, .8)
	for s in Geometry2D.clip_polygons(c0, Transform2D(0, Vector2(-5, 1)) * c0): pinta(s, luz)
func _cabecaC() -> void:
	var pele := Color("c98d6b"); var cab := Color("231d2c"); var luz := Color("ffe2a0")
	var h := cv([-36, -122, 6, -136, 62, -118, 88, -62, 104, -2, 118, 22, 62, 20, 40, 6, -34, 6, -60, 24, -122, 26, -100, -8, -84, -62, -66, -104], 9)
	pinta(h, cab)
	for s in Geometry2D.clip_polygons(h, Transform2D(0, Vector2(-7, 3)) * h): pinta(s, luz)
	var ro := bola(Vector2(6, -46), Vector2(54, 47), 44); pinta(ro, pele)
	for s in Geometry2D.clip_polygons(ro, Transform2D(0, Vector2(26, -6)) * ro): pinta(s, pele.darkened(.38))
	pinta(cv([-64, -44, -60, -96, 0, -110, 64, -92, 68, -44, 52, -66, 24, -84, 4, -72, -30, -70, -52, -58], 7), cab)
	for q in [[24, -84, 40, -104, 34, -122], [44, -72, 66, -80, 74, -60], [-34, -72, -52, -92, -44, -108], [-74, -40, -86, -10, -98, 10], [80, -40, 92, -8, 102, 10]]: arco(q, Color("4b4058"), 3.4)
	for i in [-1, 1]:
		var e := Vector2(8 + i * 24, -44); pinta(bola(e, Vector2(15, 17), 26), Color("fdf6e8")); pinta(poli([e.x - 18, e.y - 20, e.x + 18, e.y - 20, e.x + 18, e.y - 6 - i * 2, e.x - 18, e.y - 6 + i * 2]), pele if i > 0 else pele.darkened(.2)); risco([e.x - 16, e.y - 6 + i * 2, e.x + 16, e.y - 6 - i * 2], N, 4); draw_circle(e + Vector2(-8, 3), 5.6, N)
	arco([-32, -66, -16, -69, 0, -62], N, 5.5); arco([18, -72, 34, -78, 48, -70], N, 5.5)
	arco([0, -16, 7, -20, 14, -15, 21, -19, 28, -15], N, 4)

func cachorro() -> void:                                            # caramelo, socio nao convidado
	var k := Color("c4843f"); var s := Color("7e4f2b"); var luz := Color("ffe2a0")
	for x in [-44, -28, 30, 46]: pinta(poli([x - 6, -52, x + 7, -52, x + 5, 0, x + 12, 4, x - 6, 4]), s if x in [-28, 30] else k)
	arco([-52, -76, -76, -92, -72, -116], k, 10); var c0 := cv([-56, -84, 0, -88, 46, -96, 62, -74, 50, -46, 0, -48, -50, -44], 7); pinta(c0, k)
	for q in Geometry2D.clip_polygons(c0, Transform2D(0, Vector2(8, -16)) * c0): pinta(q, s)
	var h := cv([34, -124, 58, -136, 84, -126, 116, -106, 116, -94, 88, -88, 58, -84, 38, -98], 7); pinta(h, k)
	pinta(cv([40, -128, 30, -112, 32, -92, 44, -88, 54, -112], 5), s); nota(Vector2(118, -86), .3, .8); draw_circle(Vector2(118, -105), 6, N); draw_circle(Vector2(78, -114), 4.4, N); risco([68, -124, 82, -126], N, 4)
	for q in Geometry2D.clip_polygons(h, Transform2D(0, Vector2(-1, 5)) * h): pinta(q, luz)
