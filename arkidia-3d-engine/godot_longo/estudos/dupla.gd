extends "res://pessoa.gd"
# Protagonista + cachorro caramelo. Unidade: cabeca = 120. Origem no quadril; luz vem da direita, no alto.
const M := Color("16204a")                                         # contorno azul-marinho
var L := 1.25                                                      # meia espessura: ~2% da cabeca
func cp(a: Array, k := 9) -> PackedVector2Array: return curva(Array(pl(a)), k)
func pl(a: Array) -> PackedVector2Array:
	var r := PackedVector2Array()
	for i in range(0, a.size(), 2): r.append(Vector2(a[i], a[i + 1]))
	return r
func fio(a: Array, x: Color, w: float) -> void:
	var p := pl(a); var r := PackedVector2Array(); var n := p.size()
	for i in n - 1:
		for j in 8: r.append(p[i].cubic_interpolate(p[i + 1], p[maxi(i - 1, 0)], p[mini(i + 2, n - 1)], j / 8.0))
	r.append(p[-1]); linha(r, x, w)
func vulto(q: PackedVector2Array, x: Color, s := 9.0, borda := true) -> void:     # cor chapada + uma sombra macia na borda oposta a luz
	if borda: var f := q.duplicate(); f.append(q[0]); f.append(q[1]); draw_polyline(f, M, L * 2)
	pinta(q, x)
	for k in 9:
		for z in Geometry2D.clip_polygons(q, Transform2D(0, Vector2(s, -s * .55) * (k + 1) / 9.0) * q): pinta(z, Color(.12, .10, .36, .050))
	for k in 5:
		for z in Geometry2D.clip_polygons(q, Transform2D(0, Vector2(-s * .5, s * .32) * (k + 1) / 5.0) * q): pinta(z, Color(1, .86, .58, .075))
	if borda: var f := q.duplicate(); f.append(q[0]); f.append(q[1]); draw_polyline(f, M, L * 1.1)
func dentro(q: PackedVector2Array, r: PackedVector2Array, x: Color) -> void:
	for z in Geometry2D.intersect_polygons(q, r): pinta(z, x)
func dedo(a: Vector2, b: Vector2, r: float) -> void: vulto(fita(a, (a + b) / 2 + Vector2(0, -1), b, r, r, r), Color("f6ead3"), 3)
func pelos(q: PackedVector2Array, n: int, sem: int, x: Color, dir: Vector2, w := .8) -> void:
	var g := RandomNumberGenerator.new(); g.seed = sem; var r := Rect2(q[0], Vector2.ZERO)
	for v in q: r = r.expand(v)
	for i in n:
		var o := r.position + Vector2(g.randf(), g.randf()) * r.size; var d := dir.rotated(g.randf_range(-.5, .5)) * g.randf_range(4, 8)
		if Geometry2D.is_point_in_polygon(o, q) and Geometry2D.is_point_in_polygon(o + d, q): draw_polyline(PackedVector2Array([o, o + d * .5 + Vector2(-d.y, d.x) * .12, o + d]), x, w, true)

func _draw() -> void:
	var pele := Color("f6ead3"); var mo := Color("138a64"); var cal := Color("4a4e5c"); var ma := Color("202849")
	_rabo()
	# capuz atras, bracos e tronco
	vulto(cp([-50, -112, -36, -132, 36, -132, 50, -112, 40, -92, -40, -92]), mo.darkened(.10), 8)
	var tr := cp([-34, -114, 0, -119, 34, -114, 43, -92, 43, -40, 44, -2, 0, 6, -44, -2, -43, -40, -43, -92]); vulto(tr, mo, 13)
	fio([-42, -9, 0, -2, 42, -9], Color(M, .8), 1.7); fio([-25, -11, -17, -38, 19, -38, 27, -11], Color(M, .8), 1.7)
	vulto(cp([-39, -118, -14, -108, 0, -98, 16, -108, 40, -118, 36, -104, 10, -90, -10, -90, -36, -104], 7), mo.lightened(.05), 5)
	for i in [-1, 1]: fio([i * 10, -95, i * 13, -83, i * 10, -72], M, 4.8); fio([i * 10, -95, i * 13, -83, i * 10, -72], Color("f3e6c8"), 2.8)
	vulto(fita(Vector2(-33, -98), Vector2(-66, -52), Vector2(-108, -64), 18, 17, 15), mo, 8)
	for i in [1, -1]:                                               # sentado: coxa vem para a camera, joelho na beirada
		var k := Vector2(i * 43 + 2, 4); var pe := Vector2(i * 41 + 2, 84)
		vulto(fita(k + Vector2(0, 2), k + Vector2(0, 40), pe + Vector2(0, -5), 17, 15.5, 14.5), cal.darkened(.10), 9)
		var tq := cp([pe.x - 14, pe.y - 14, pe.x, pe.y - 17, pe.x + 14, pe.y - 14, pe.x + 18 + i * 3, pe.y - 2, pe.x + 21 + i * 4, pe.y + 9, pe.x + 12 + i * 4, pe.y + 14, pe.x - 12 + i * 4, pe.y + 14, pe.x - 21 + i * 4, pe.y + 9, pe.x - 18 + i * 3, pe.y - 2]); vulto(tq, Color("f1ece2"), 6)
		dentro(tq, pl([pe.x - 40, pe.y + 7, pe.x + 40, pe.y + 7, pe.x + 40, pe.y + 30, pe.x - 40, pe.y + 30]), Color("138a64")); fio([pe.x - 20 + i * 4, pe.y + 7, pe.x + 20 + i * 4, pe.y + 7], M, 1.5)
		for z in 2: fio([pe.x - 7 + i * 2, pe.y - 9 + z * 6, pe.x + 7 + i * 2, pe.y - 9 + z * 6], M, 1.8)
		fio([pe.x - 14, pe.y - 14, pe.x, pe.y - 12, pe.x + 14, pe.y - 14], M, 1.6)
		vulto(fita(Vector2(i * 20, -13), Vector2(i * 32, -7), k, 16, 18, 19.5), cal, 8); fio([k.x - i * 22, k.y + 9, k.x - i * 14, k.y + 5, k.x - i * 12, k.y - 3], Color(M, .5), 1.4)
	_cabeca2(pele, ma)
	_cao()
	for k in 3: dedo(Vector2(-155, -79 + k * 9.5), Vector2(-140 + (k % 2), -81 + k * 9.5), 4.9)
	# braco da frente, por cima de tudo
	var br := fita(Vector2(33, -96), Vector2(0, -38), Vector2(-73, -62), 18.5, 17.5, 15); vulto(br, mo, 10)
	fio([-12, -45, -5, -41, 2, -43], Color(M, .6), 1.5); fio([-8, -37, 1, -33], Color(M, .45), 1.4); vulto(fita(Vector2(-66, -63), Vector2(-71, -65), Vector2(-76, -66), 15.5, 15.5, 15.5), mo.darkened(.07), 5)
	vulto(bola(Vector2(-90, -69), Vector2(11, 14), 26), pele, 4)
	for k in 3: dedo(Vector2(-93, -77 + k * 9.5), Vector2(-111 + absf(k - 1) * 2, -80 + k * 9.5), 5.1)
	dedo(Vector2(-88, -80), Vector2(-97, -93), 5.2)

func _cabeca2(pele: Color, ma: Color) -> void:
	draw_set_transform(Vector2(0, -112), -.07); var o := Vector2(0, -52); var h := bola(o, Vector2(60, 59), 72)
	vulto(h, pele, 15)
	# mecha: uma virgula de duas pontas
	vulto(cp([20, -107, 2, -103, -16, -106, -30, -113, -36, -124, -27, -120, -18, -120, -25, -129, -22, -138, -13, -129, 2, -127, 16, -121], 8), ma, 4); fio([-20, -115, -6, -117, 8, -114], Color("5563a0"), 2)
	var f := o + Vector2(-18, 3)                                     # grupo de tracos desliza para o lado do cachorro
	for i in [-1, 1]:
		var e := f + Vector2(-19 if i < 0 else 19, 0); var w := 7.6 if i < 0 else 9.2; var ol := bola(e + Vector2(-1.5, 1), Vector2(w, 14.5), 34); var y := e.y - 2.5
		dentro(ol, pl([e.x - 30, y, e.x + 30, y, e.x + 30, y + 40, e.x - 30, y + 40]), M); linha(pl([e.x - w - 5, y, e.x + w + 4, y]), M, 3.8); draw_circle(e + Vector2(-4, 3.4), 2.2, Color("fff8ea"))
	fio([f.x - 31, f.y - 17, f.x - 19, f.y - 19, f.x - 9, f.y - 16], M, 5.2); fio([f.x + 7, f.y - 22, f.x + 18, f.y - 31, f.x + 32, f.y - 26], M, 5.2)
	fio([f.x - 9, f.y + 27, f.x - 1, f.y + 28.5, f.x + 6, f.y + 25, f.x + 9, f.y + 20.5], M, 3.6); fio([f.x + 7, f.y + 18, f.x + 11.5, f.y + 21], M, 2.2)
	draw_set_transform(Vector2.ZERO)

const CA := Color("d08d47"); const CE := Color("96582b"); const CR := Color("f5dfb9")
func _rabo() -> void:
	draw_set_transform(Vector2(-9, 0)); var q := cp([-134, -16, -152, -14, -172, -28, -176, -48, -166, -58, -162, -46, -160, -34, -148, -28, -134, -32]); vulto(q, CA, 5); pelos(q, 50, 3, CE, Vector2(-.7, -.7)); dentro(q, cp([-180, -46, -176, -62, -162, -62, -160, -46, -168, -42]), CR); draw_set_transform(Vector2.ZERO)
func _cao() -> void:
	var X := -127.0; draw_set_transform(Vector2(X, 0))
	for i in [-1, 1]:                                               # patas traseiras apoiadas no assento
		var c := cp([i * 8, -34, i * 30, -34, i * 38, -16, i * 33, 0, i * 12, 2, i * 6, -14]); vulto(c, CA.darkened(.04), 7); pelos(c, 60, 8 + i, CE, Vector2(i * .3, 1))
		var p := cp([i * 10, -6, i * 26, -9, i * 39, -2, i * 40, 7, i * 24, 10, i * 9, 7]); vulto(p, CR, 4); for k in 2: fio([i * (22 + k * 8), 1, i * (23 + k * 8), 8], M, 1.6)
	var co := cp([-20, -112, 20, -112, 28, -88, 26, -56, 30, -26, 16, -8, -16, -8, -30, -26, -26, -56, -28, -88]); vulto(co, CA, 11)
	pelos(co, 210, 4, CE, Vector2(0, 1)); pelos(co, 120, 5, Color("eab978"), Vector2(.1, 1))
	var ba := pl([-15, -108, 15, -108, 19, -92, 14, -88, 18, -78, 13, -72, 17, -60, 12, -54, 16, -40, 13, -24, 6, -12, 0, -16, -6, -12, -13, -24, -16, -40, -12, -54, -17, -60, -13, -72, -18, -78, -14, -88, -19, -92]); dentro(co, ba, CR); pelos(ba, 110, 6, Color("d3ae7c"), Vector2(0, 1))
	fio([-4, -30, 0, -28, 4, -30], Color(CE, .8), 1.2)
	for i in [-1, 1]:                                               # patas da frente, moles, por cima da mao
		var b := fita(Vector2(i * 17, -96), Vector2(i * 40, -101), Vector2(i * 47, -76), 9.5, 8.5, 7.5); vulto(b, CA, 5); pelos(b, 46, 20 + i, CE, Vector2(i * .5, .8)); var m := cp([i * 38, -80, i * 47, -84, i * 56, -78, i * 57, -66, i * 47, -61, i * 38, -67]); vulto(m, CR, 4); for k in 2: fio([i * (44 + k * 6), -69, i * (44 + k * 6), -63], M, 1.5)
	# coleira
	vulto(cp([-25, -116, 0, -107, 25, -116, 25, -107, 0, -98, -25, -107]), Color("e8b93e"), 4); vulto(bola(Vector2(0, -95), Vector2(6, 6.5), 22), Color("f0d27a"), 3); fio([-2, -96, 2, -94], M, 1.2)
	draw_set_transform(Vector2(X, -112), .06)
	var or1 := cp([-24, -58, -44, -64, -60, -46, -62, -20, -52, -6, -43, -14, -36, -34]); vulto(or1, CE, 6); pelos(or1, 80, 11, Color("6d3d1e"), Vector2(-.2, 1))
	var or2 := cp([24, -58, 45, -68, 62, -52, 63, -30, 57, -24, 53, -30, 47, -22, 38, -38]); vulto(or2, CE, 6); pelos(or2, 80, 12, Color("6d3d1e"), Vector2(.4, 1))
	var ca := PackedVector2Array(); ca = cp([-28, -62, 0, -68, 28, -62, 39, -42, 42, -26, 48, -18, 41, -15, 43, -7, 33, -6, 22, 2, 0, 6, -22, 2, -33, -6, -43, -7, -41, -15, -48, -18, -42, -26, -39, -42], 6); vulto(ca, CA, 11)
	pelos(ca, 170, 13, CE, Vector2(0, -1)); pelos(ca, 90, 14, Color("eab978"), Vector2(0, -1))
	dentro(ca, cp([-6, -70, 6, -70, 9, -48, 16, -34, 27, -20, 27, -2, 0, 8, -27, -2, -27, -20, -16, -34, -9, -48]), CR); fio([-7, -60, -3, -56, 3, -56, 7, -60], Color(CE, .9), 1.5); fio([-6, -54, 0, -51, 6, -54], Color(CE, .7), 1.3)
	for i in [-1, 1]:                                               # olhar de quem nao fez nada
		var e := Vector2(i * 17.5, -35); vulto(bola(e, Vector2(11, 12.5), 34), Color("fffaf0"), 3); var ir := e + Vector2(-4.2, -2.5); draw_circle(ir, 7.4, M); draw_circle(ir, 6.3, Color("6b3f22")); draw_circle(ir + Vector2(0, .6), 4.3, Color("1a1430")); draw_circle(ir + Vector2(2.4, -2.8), 2.3, Color.WHITE); draw_circle(ir + Vector2(-2.2, 2.6), 1.1, Color(1, 1, 1, .8))
		fio([e.x - 9, e.y + 14.5, e.x, e.y + 17, e.x + 8, e.y + 15], Color(CE, .8), 1.4); vulto(cp([i * 9, -57, i * 17, -58, i * 28, -50, i * 27, -47, i * 17, -53, i * 10, -52], 5), CR, 2)
	# chinelo mastigado, preso na boca
	var ch := cp([-66, 0, -60, -13, -44, -15, -20, -11, 16, -11, 40, -12, 51, -5, 45, 0, 50, 5, 42, 13, 16, 11, -20, 12, -44, 15, -60, 13]); vulto(ch, Color("2f8fbd"), 4); dentro(ch, cp([-62, 0, -57, -9, -44, -11, -20, -7, 16, -7, 38, -8, 45, -4, 40, 0, 44, 4, 38, 9, 16, 7, -20, 8, -44, 11, -57, 9]), Color("f1ead8"))
	for w in [[M, 7.4], [Color("2f8fbd"), 5.0]]: fio([-54, 0, -42, -5, -26, -11], w[0], w[1]); fio([-54, 0, -42, 6, -26, 11], w[0], w[1])
	draw_circle(Vector2(-54, 0), 3.4, Color("f2c33f"))
	for i in [-1, 1]: vulto(cp([0, -20, i * 12, -21, i * 21, -12, i * 19, 0, i * 9, 4, 0, -4]), CR, 4); for k in 3: draw_circle(Vector2(i * (9 + k * 3.6), -9 + (k % 2) * 4), .95, CE)
	for i in [-1, 1]: for k in 2: draw_polyline(pl([i * 19, -8 + k * 4, i * 33, -11 + k * 6]), Color(M, .7), .8, true)
	vulto(cp([-10, -27, 0, -29, 10, -27, 8, -19, 0, -14, -8, -19]), Color("2b2440"), 3); draw_circle(Vector2(3.4, -24.6), 2, Color(1, 1, 1, .75)); fio([0, -15, 0, -7], M, 1.7)
	draw_set_transform(Vector2.ZERO)
