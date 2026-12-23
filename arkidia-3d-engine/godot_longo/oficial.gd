extends "res://pessoa.gd"
# IDENTIDADE OFICIAL do ARKIDIA_YOUTUBE_LONG (aprovada em estudos/quadros/D_protagonista_sofa.jpg): protagonista e caramelo articulados.
# Unidade: cabeca = 120. Origem no quadril dele; luz vem da direita, no alto. Cores, proporcoes e contorno: nao mudar sem aprovacao.
const M := Color("16204a"); const PELE := Color("f6ead3"); const MO := Color("138a64"); const CAL := Color("4a4e5c"); const MA := Color("202849")
const CA := Color("d08d47"); const CE := Color("96582b"); const CR := Color("f5dfb9"); const AZ := Color("2f8fbd")
var L := 1.25; var t := 0.0; var memo := {}
var e := {}                                                        # estado dele   (ver PADRAO)
var d := {}                                                        # estado do cachorro
const PADRAO := {"incl": 0.0, "cab": [0, 0, -.07], "rosto": [-18, 3], "palp": .42, "sob": [-17, .06, -26, -.35], "boca": "deboche", "abre": .0, "me": [-108, -64], "md": [-73, -62], "ge": 0.0, "gd": 0.0, "te": "aberta", "td": "aberta", "pe": [0, 0], "ombro": 0.0, "ad": 0.0, "ae": 0.0}
const PADRAO_CAO := {"pos": [-127, 0], "rot": 0.0, "alt": 1.0, "cab": [0, 0, .06], "olhar": [-.9, -.5], "vira": 0.0, "palp": 1.0, "sob": 1.0, "rabo": 0.0, "abana": 0.0, "orelha": 0.0, "patas": [0, 0], "lingua": 0.0, "chinelo": "nao"}

func pl(a: Array) -> PackedVector2Array:
	var r := PackedVector2Array()
	for i in range(0, a.size(), 2): r.append(Vector2(a[i], a[i + 1]))
	return r
func cp(a: Array, k := 9) -> PackedVector2Array: return curva(Array(pl(a)), k)
func fio(a: Array, x: Color, w: float) -> void:
	var p2 := pl(a); var r := PackedVector2Array(); var n := p2.size()
	for i in n - 1:
		for j in 8: r.append(p2[i].cubic_interpolate(p2[i + 1], p2[maxi(i - 1, 0)], p2[mini(i + 2, n - 1)], j / 8.0))
	r.append(p2[-1]); linha(r, x, w)
func vulto(q: PackedVector2Array, x: Color, s := 9.0) -> void:     # cor chapada + sombra macia do lado oposto a luz; o recorte fica guardado
	var k := hash(q) ^ hash(s); var fe = memo.get(k)
	if fe == null:
		fe = [[], []]
		for i in 9:
			for z in Geometry2D.clip_polygons(q, Transform2D(0, Vector2(s, -s * .55) * (i + 1) / 9.0) * q): if z.size() > 2 and not Geometry2D.triangulate_polygon(z).is_empty(): fe[0].append(z)
		for i in 5:
			for z in Geometry2D.clip_polygons(q, Transform2D(0, Vector2(-s * .5, s * .32) * (i + 1) / 5.0) * q): if z.size() > 2 and not Geometry2D.triangulate_polygon(z).is_empty(): fe[1].append(z)
		memo[k] = fe
	var f := q.duplicate(); f.append(q[0]); f.append(q[1]); draw_polyline(f, M, L * 2); pinta(q, x)
	for z in fe[0]: draw_colored_polygon(z, Color(.12, .10, .36, .050))
	for z in fe[1]: draw_colored_polygon(z, Color(1, .86, .58, .075))
	draw_polyline(f, M, L * 1.1)
func dentro(q: PackedVector2Array, r: PackedVector2Array, x: Color) -> void:
	for z in Geometry2D.intersect_polygons(q, r): pinta(z, x)
func pelos(q: PackedVector2Array, n: int, sem: int, x: Color, dir: Vector2) -> void:                  # pelo preso a forma parada: nao cintila
	var k := hash(q) ^ (sem * 7919); var fe = memo.get(k)
	if fe == null:
		fe = []; var g := RandomNumberGenerator.new(); g.seed = sem; var r := Rect2(q[0], Vector2.ZERO)
		for v in q: r = r.expand(v)
		for i in n:
			var o := r.position + Vector2(g.randf(), g.randf()) * r.size; var u := dir.rotated(g.randf_range(-.5, .5)) * g.randf_range(4, 8)
			if Geometry2D.is_point_in_polygon(o, q) and Geometry2D.is_point_in_polygon(o + u, q): fe.append(PackedVector2Array([o, o + u * .5 + Vector2(-u.y, u.x) * .12, o + u]))
		memo[k] = fe
	for z in fe: draw_polyline(z, x, .8)
func pelos_fita(a: Vector2, j: Vector2, b: Vector2, w: float, n: int, sem: int) -> void:              # pelo de membro que dobra
	var g := RandomNumberGenerator.new(); g.seed = sem
	for i in n:
		var u := g.randf_range(.12, .92); var l := g.randf_range(-.75, .75); var c := a.lerp(j, u * 2) if u < .5 else j.lerp(b, u * 2 - 1); var v := ((j - a) if u < .5 else (b - j)).normalized(); var o := c + Vector2(-v.y, v.x) * l * w; draw_line(o, o + v.rotated(g.randf_range(-.4, .4)) * g.randf_range(4, 7), CE, .8)
func V(a) -> Vector2: return Vector2(a[0], a[1])

# --- referenciais ---
func U() -> Transform2D: var r := 1 + .006 * sin(t * 2.4); return Transform2D(e.incl, Vector2(2 - r, r), 0, Vector2.ZERO)
func H() -> Transform2D: return U() * Transform2D(e.cab[2] + .01 * sin(t * 1.7), Vector2(e.cab[0], -112 + e.cab[1]))
func C() -> Transform2D: var r: float = d.alt + .008 * sin(t * 3.1 + 1); return Transform2D(d.rot, Vector2(1 / sqrt(r), r), 0, V(d.pos))
func K() -> Transform2D: return C() * Transform2D(d.cab[2] + .012 * sin(t * 2.3), Vector2(d.cab[0], -112 + d.cab[1]))
func pulso(lado: int) -> Vector2:                                  # mao presa no cachorro acompanha o corpo dele; e nunca passa do alcance do braco
	var livre := V(e.me if lado < 0 else e.md); var presa := C() * Vector2(14, -64) if lado < 0 else C() * Vector2(54, -62)
	var o := ombro(lado); return o + (livre.lerp(presa, e.ge if lado < 0 else e.gd) - o).limit_length(137)
func ombro(lado: int) -> Vector2: return U() * Vector2(33 * lado, -97 - e.ombro)

func _draw() -> void:
	_rabo()
	draw_set_transform_matrix(U()); vulto(cp([-50, -112, -36, -132, 36, -132, 50, -112, 40, -92, -40, -92]), MO.darkened(.10), 8)
	vulto(cp([-34, -114, 0, -119, 34, -114, 43, -92, 43, -40, 44, -2, 0, 6, -44, -2, -43, -40, -43, -92]), MO, 13)
	fio([-42, -9, 0, -2, 42, -9], Color(M, .8), 1.7); fio([-25, -11, -17, -38, 19, -38, 27, -11], Color(M, .8), 1.7)
	vulto(cp([-39, -118, -14, -108, 0, -98, 16, -108, 40, -118, 36, -104, 10, -90, -10, -90, -36, -104], 7), MO.lightened(.05), 5)
	for i in [-1, 1]:
		var b: float = sin(t * 5 + i) * 1.2 - e.incl * 14
		for w in [[M, 4.8], [Color("f3e6c8"), 2.8]]: fio([i * 10, -95, i * 13 + b * .5, -83, i * 10 + b, -72], w[0], w[1])
	draw_set_transform_matrix(Transform2D.IDENTITY)
	var frente: bool = e.ge < .5
	if not frente: _braco_of(-1)
	for i in [1, -1]: _perna_of(i)
	_cabeca_dele(); _cao()
	if d.chinelo == "mao": _chinelo(pulso(1) + _mao_dir(1) * 62, -_mao_dir(1), 1.0, 0)
	if frente: _braco_of(-1); _mao_of(-1)
	else:
		draw_set_transform_matrix(C())
		for k in 3: vulto(fita(Vector2(-28, -79 + k * 9.5), Vector2(-20, -81 + k * 9.5), Vector2(-13 + (k % 2) * 2, -80 + k * 9.5), 4.6, 5.0, 4.7), PELE, 3)
	_braco_of(1)
	if d.chinelo == "metade" and e.td == "punho": _chinelo(pulso(1) + _mao_dir(1) * 64, -_mao_dir(1), 1.0, 1)
	if e.gd > .5:
		draw_set_transform_matrix(C()); vulto(bola(Vector2(38, -69), Vector2(12, 14), 28), PELE, 4)
		for k in 3: vulto(fita(Vector2(34, -77 + k * 9.5), Vector2(25, -80 + k * 9.5), Vector2(16 + absf(k - 1) * 2.5, -79 + k * 9.5), 5.0, 5.2, 4.8), PELE, 3)
		vulto(fita(Vector2(38, -80), Vector2(33, -87), Vector2(30, -94), 5.4, 5.2, 4.8), PELE, 3)
	else: _mao_of(1)
	draw_set_transform_matrix(Transform2D.IDENTITY)

func _perna_of(i: int) -> void:                                       # coxa e canela numa forma so, com uma dobra suave no joelho
	var fp := V(e.pe) if i < 0 else Vector2.ZERO; var k := Vector2(i * 43 + 2, 5) + fp * .25; var pe := Vector2(i * 41 + 2, 84) + fp
	vulto(junta([fita(k + Vector2(0, 1), k.lerp(pe, .45) + Vector2(i * 1.5, 0), pe + Vector2(0, -7), 18.2, 15.5, 14), fita(Vector2(i * 20, -12), Vector2(i * 32, -7), k, 16, 18, 18.6)]), CAL, 9)
	fio([k.x - i * 17, k.y + 15, k.x - i * 5, k.y + 19, k.x + i * 7, k.y + 17], Color(M, .55), 1.5); fio([k.x - i * 19, k.y - 1, k.x - i * 24, k.y + 5], Color(M, .4), 1.3)
	vulto(cp([pe.x - 14, pe.y - 14, pe.x, pe.y - 17, pe.x + 14, pe.y - 14, pe.x + 18 + i * 3, pe.y - 2, pe.x + 21 + i * 4, pe.y + 9, pe.x + 12 + i * 4, pe.y + 14, pe.x - 12 + i * 4, pe.y + 14, pe.x - 21 + i * 4, pe.y + 9, pe.x - 18 + i * 3, pe.y - 2]), Color("f1ece2"), 6)
	fio([pe.x - 18 + i * 4, pe.y + 10.5, pe.x, pe.y + 11.5, pe.x + 18 + i * 4, pe.y + 10.5], MO, 4.6); fio([pe.x - 20 + i * 4, pe.y + 7, pe.x + 20 + i * 4, pe.y + 7], M, 1.5)
	for z in 2: fio([pe.x - 7 + i * 2, pe.y - 9 + z * 6, pe.x + 7 + i * 2, pe.y - 9 + z * 6], M, 1.8)
	fio([pe.x - 14, pe.y - 14, pe.x, pe.y - 12, pe.x + 14, pe.y - 14], M, 1.6)

func _cot(l: int) -> Vector2: return dobra(ombro(l), pulso(l), 70, -1 if pulso(l).x < ombro(l).x else 1)
func _mao_dir(l: int) -> Vector2: return (pulso(l) - _cot(l)).normalized().rotated(e.ad if l > 0 else e.ae)
func _braco_of(l: int) -> void:
	draw_set_transform_matrix(Transform2D.IDENTITY); var o := ombro(l); var j := _cot(l); var w := pulso(l); var v := _mao_dir(l)
	vulto(fita(o, j, w, 18.5, 17.2, 14.6), MO, 9); vulto(fita(w - v * 7, w - v * 2, w + v * 3, 15.4, 15.4, 15.2), MO.darkened(.07), 5)
	var n := Vector2(-v.y, v.x); var c := j + (w - j) * .12; fio([c.x - n.x * 8, c.y - n.y * 8, c.x + v.x * 4, c.y + v.y * 4, c.x + n.x * 5, c.y + n.y * 5], Color(M, .45), 1.4)
func _mao_of(l: int) -> void:
	var w := pulso(l); var v := _mao_dir(l); var s := -1.0 if (l > 0) == (v.x < 0) else 1.0; var x: String = e.te if l < 0 else e.td
	draw_set_transform_matrix(Transform2D(v.angle(), w) * Transform2D(0, Vector2(1, -s if v.x < 0 else s), 0, Vector2.ZERO)); var P := PELE
	if x == "punho":
		vulto(bola(Vector2(15, 0), Vector2(12.5, 14), 28), P, 4)
		for k in 3: vulto(fita(Vector2(15, -9 + k * 9.0), Vector2(20, -9.5 + k * 9.0), Vector2(25 - absf(k - 1) * 1.5, -9 + k * 9.0), 4.9, 5.1, 4.8), P, 3)
		vulto(fita(Vector2(9, -11), Vector2(14, -14), Vector2(20, -13), 5.2, 5.0, 4.6), P, 3)
	else:
		for k in 3:
			var ap: bool = x == "aponta" and k > 0; vulto(fita(Vector2(17, -7.5 + k * 7.5), Vector2(25, -9 + k * 9.0), Vector2((24 if ap else 35 + (3 if k == 1 else 0)), -11 + k * 11.0 if not ap else -5 + k * 8.0), 5.0, 5.1, 4.7), P, 3)
		vulto(bola(Vector2(13, 0), Vector2(12.5, 13), 28), P, 4); vulto(fita(Vector2(9, -8), Vector2(13, -16), Vector2(19, -22), 5.2, 5.0, 4.6), P, 3)
	draw_set_transform_matrix(Transform2D.IDENTITY)

func _cabeca_dele() -> void:
	draw_set_transform_matrix(H()); var o := Vector2(0, -52); vulto(bola(o, Vector2(60, 59), 72), PELE, 15)
	var g: float = sin(t * 3.3) * .8 - e.incl * 10; vulto(cp([20, -107, 2, -103, -16, -106, -30, -113, -36 + g, -124, -27, -120, -18, -120, -25 + g, -129, -22 + g * 2, -138, -13, -129, 2, -127, 16, -121], 8), MA, 4); fio([-20, -115, -6, -117, 8, -114], Color("5563a0"), 2)
	var f := o + V(e.rosto); var pis: float = 0.0 if fmod(t + .55, 2.7) < .10 and e.palp > .3 else e.palp; var perto := 1 if f.x <= 0 else -1
	for i in [-1, 1]:
		var c := f + Vector2(19 * i, 0); var w := 9.2 if i == perto else 7.6; var h := 14.5
		if pis > .9: w *= 1.0 + (pis - .9) * 1.5; h *= 1.0 + (pis - .9) * 1.5
		if pis < .12: fio([c.x - w - 3, c.y + 2, c.x, c.y + 6, c.x + w + 3, c.y + 2], M, 3.8); continue
		var y := c.y + 1 + h - pis * 2 * h if pis < .9 else c.y - 90; var ol := bola(c + Vector2(-1.5 * signf(-f.x), 1), Vector2(w, h), 34)
		dentro(ol, pl([c.x - 40, y, c.x + 40, y, c.x + 40, y + 200, c.x - 40, y + 200]), M)
		if pis < .9: linha(pl([c.x - w - 5, y, c.x + w + 4, y]), M, 3.8)
		draw_circle(Vector2(c.x + 4 * signf(f.x), maxf(y + 5.9, c.y - 5)), 2.2 if pis < .9 else 3.3, Color("fff8ea"))
	for i in [-1, 1]:
		var y: float = f.y + e.sob[0 if i < 0 else 2]; var a: float = e.sob[1 if i < 0 else 3] * i; var c := Vector2(f.x + 19.5 * i, y); var v := Vector2(cos(a), sin(a)) * 11.5; var arco := 5.0 if i > 0 else 2.5; fio([c.x - v.x, c.y - v.y + arco * .4, c.x - 1, c.y - arco * .6, c.x + v.x, c.y + v.y + arco * .4], M, 5.2)
	var b := f + Vector2(0, 26); var s := 1.0 if f.x <= 0 else -1.0; var ab: float = e.abre
	match e.boca:
		"deboche": fio([b.x - 9 * s, b.y + 1, b.x - 1 * s, b.y + 2.5, b.x + 6 * s, b.y - 1, b.x + 9 * s, b.y - 5.5], M, 3.6); fio([b.x + 7 * s, b.y - 8, b.x + 11.5 * s, b.y - 5], M, 2.2)
		"reta": fio([b.x - 8, b.y, b.x + 8, b.y - .5], M, 3.6)
		"sorriso": fio([b.x - 9, b.y - 3, b.x, b.y + 2, b.x + 9, b.y - 3], M, 3.6)
		"tensa": fio([b.x - 10, b.y + 1, b.x - 5, b.y - 2, b.x, b.y + 1.5, b.x + 5, b.y - 2, b.x + 10, b.y + 1], M, 3.6)
		"o": pinta(bola(b, Vector2(5, 6), 24), M)
		"grito": var q := bola(b + Vector2(0, 2), Vector2(8.5, 5 + 6 * ab), 30); pinta(q, M); dentro(q, bola(b + Vector2(0, 11 + 6 * ab), Vector2(8, 8), 24), Color("d9675c"))
	draw_set_transform_matrix(Transform2D.IDENTITY)

func _raiz() -> Vector2: return C() * Vector2(-8, -20)
func _rabo() -> void:
	var o := _raiz(); var an: float = d.rabo + d.abana * sin(t * 21) * .32
	draw_set_transform_matrix(Transform2D(an, o) * Transform2D(0, Vector2(128, 20))); var q := cp([-128, -14, -152, -14, -172, -28, -176, -48, -166, -58, -162, -46, -160, -34, -148, -28, -128, -32]); vulto(q, CA, 5); pelos(q, 50, 3, CE, Vector2(-.7, -.7)); dentro(q, cp([-180, -46, -176, -62, -162, -62, -160, -46, -168, -42]), CR); draw_set_transform_matrix(Transform2D.IDENTITY)

func _chinelo(o: Vector2, v: Vector2, est: float, parte: int) -> void:   # parte 0 inteiro, -1 metade da tira, 1 metade do calcanhar; est: borracha esticada
	var bo := cp([-66, 0, -60, -13, -44, -15, -20, -11, 16, -11, 40, -12, 51, -5, 45, 0, 50, 5, 42, 13, 16, 11, -20, 12, -44, 15, -60, 13], 6); var de := cp([-62, 0, -57, -9, -44, -11, -20, -7, 16, -7, 38, -8, 45, -4, 40, 0, 44, 4, 38, 9, 16, 7, -20, 8, -44, 11, -57, 9], 6)
	var cor_ := pl([-90, -40, 2, -40, 7, -8, -1, -3, 6, 2, -2, 7, 4, 40, -90, 40]) if parte < 0 else pl([3, -40, 90, -40, 90, 40, 5, 40, -1, 7, 7, 2, 0, -3, 8, -8])
	if parte != 0: bo = Geometry2D.intersect_polygons(bo, cor_)[0]; de = Geometry2D.intersect_polygons(de, cor_)[0]
	var ds := bo.duplicate(); var di := de.duplicate()
	for q in [ds, di]: for i in q.size(): var x: float = q[i].x; q[i] = Vector2(x * est if x > 0 else x, q[i].y / lerpf(1.0, sqrt(est), smoothstep(-10, 14, x)))
	draw_set_transform_matrix(Transform2D(v.angle(), o)); vulto(ds, AZ, 4); pinta(di, Color("f1ead8"))
	if parte <= 0:
		for w in [[M, 7.4], [AZ, 5.0]]: fio([-54, 0, -42, -5, -26, -11], w[0], w[1]); fio([-54, 0, -42, 6, -26, 11], w[0], w[1])
		draw_circle(Vector2(-54, 0), 3.4, Color("f2c33f"))
	draw_set_transform_matrix(Transform2D.IDENTITY)

func _cao() -> void:
	var Q := C(); draw_set_transform_matrix(Q)
	for i in [-1, 1]:
		var c := cp([i * 8, -34, i * 30, -34, i * 38, -16, i * 33, 0, i * 12, 2, i * 6, -14]); vulto(c, CA.darkened(.04), 7); pelos(c, 60, 8 + i, CE, Vector2(i * .3, 1))
		var p1 := cp([i * 10, -6, i * 26, -9, i * 39, -2, i * 40, 7, i * 24, 10, i * 9, 7]); vulto(p1, CR, 4); for k in 2: fio([i * (22 + k * 8), 1, i * (23 + k * 8), 8], M, 1.6)
	var co := cp([-20, -112, 20, -112, 28, -88, 26, -56, 30, -26, 16, -8, -16, -8, -30, -26, -26, -56, -28, -88]); vulto(co, CA, 11); pelos(co, 210, 4, CE, Vector2(0, 1)); pelos(co, 120, 5, Color("eab978"), Vector2(.1, 1))
	var ba := pl([-15, -108, 15, -108, 19, -92, 14, -88, 18, -78, 13, -72, 17, -60, 12, -54, 16, -40, 13, -24, 6, -12, 0, -16, -6, -12, -13, -24, -16, -40, -12, -54, -17, -60, -13, -72, -18, -78, -14, -88, -19, -92]); dentro(co, ba, CR); pelos(ba, 110, 6, Color("d3ae7c"), Vector2(0, 1))
	fio([-4, -30, 0, -28, 4, -30], Color(CE, .8), 1.2)
	for i in [-1, 1]:
		var g: float = d.patas[0 if i < 0 else 1] + sin(t * 2.9 + i) * 1.2; var a := Vector2(i * 17, -96); var j := Vector2(i * 40, -101 - g * .5); var b := Vector2(i * 47, -76 - g); vulto(fita(a, j, b, 9.5, 8.5, 7.5), CA, 5); pelos_fita(a, j, b, 7.5, 26, 20 + i)
		var m := cp([i * 38, -80 - g, i * 47, -84 - g, i * 56, -78 - g, i * 57, -66 - g, i * 47, -61 - g, i * 38, -67 - g]); vulto(m, CR, 4); for k in 2: fio([i * (44 + k * 6), -69 - g, i * (44 + k * 6), -63 - g], M, 1.5)
	vulto(cp([-25, -116, 0, -107, 25, -116, 25, -107, 0, -98, -25, -107]), Color("e8b93e"), 4); vulto(bola(Vector2(sin(t * 4) * .8, -95), Vector2(6, 6.5), 22), Color("f0d27a"), 3); fio([-2, -96, 2, -94], M, 1.2)
	_cao_cabeca()
func _cao_cabeca() -> void:
	var R := K(); var vi: float = d.vira * 6
	for i in [-1, 1]:                                               # orelhas balancam a partir da raiz
		draw_set_transform_matrix(R * Transform2D(-i * d.orelha + sin(t * 2.6 + i) * .02, Vector2(i * 28, -56)) * Transform2D(0, Vector2(-i * 28, 56)))
		var o2 := cp([-24, -58, -44, -64, -60, -46, -62, -20, -52, -6, -43, -14, -36, -34]) if i < 0 else cp([24, -58, 45, -68, 62, -52, 63, -30, 57, -24, 53, -30, 47, -22, 38, -38]); vulto(o2, CE, 6); pelos(o2, 80, 11 + maxi(i, 0), Color("6d3d1e"), Vector2(i * .3, 1))
	draw_set_transform_matrix(R)
	var ca := cp([-28, -62, 0, -68, 28, -62, 39, -42, 42, -26, 48, -18, 41, -15, 43, -7, 33, -6, 22, 2, 0, 6, -22, 2, -33, -6, -43, -7, -41, -15, -48, -18, -42, -26, -39, -42], 6); vulto(ca, CA, 11); pelos(ca, 170, 13, CE, Vector2(0, -1)); pelos(ca, 90, 14, Color("eab978"), Vector2(0, -1))
	dentro(ca, cp([-6 + vi * .5, -70, 6 + vi * .5, -70, 9 + vi, -48, 16 + vi, -34, 27 + vi, -20, 27 + vi, -2, 0 + vi, 8, -27 + vi, -2, -27 + vi, -20, -16 + vi, -34, -9 + vi, -48]), CR); fio([-7 + vi, -60, -3 + vi, -56, 3 + vi, -56, 7 + vi, -60], Color(CE, .9), 1.5)
	var pis: float = 0.0 if fmod(t + 1.3, 3.1) < .10 else d.palp
	for i in [-1, 1]:
		var c := Vector2(i * 17.5 + vi, -35); var ol := bola(c, Vector2(11, 12.5), 34); vulto(ol, Color("fffaf0"), 3); var ir := c + Vector2(d.olhar[0] * 4.6, d.olhar[1] * 5)
		draw_circle(ir, 6.9, M); draw_circle(ir, 5.9, Color("6b3f22")); draw_circle(ir + Vector2(0, .6), 4.1, Color("1a1430")); draw_circle(ir + Vector2(2.4, -2.8), 2.2, Color.WHITE); draw_circle(ir + Vector2(-2.2, 2.6), 1.1, Color(1, 1, 1, .8))
		if pis < .98: var y := c.y - 13 + (1 - pis) * 26; dentro(bola(c, Vector2(11.4, 12.9), 34), pl([c.x - 20, c.y - 30, c.x + 20, c.y - 30, c.x + 20, y, c.x - 20, y]), CA.darkened(.05)); var hw := 11.2 * sqrt(maxf(.05, 1 - pow((y - c.y) / 13.0, 2))); linha(pl([c.x - hw, y, c.x + hw, y]), M, 2.4)
		fio([c.x - 9, c.y + 14.5, c.x, c.y + 17, c.x + 8, c.y + 15], Color(CE, .8), 1.4); var sb: float = (1 - d.sob) * 7; vulto(cp([i * 9 + vi, -57 + sb * 1.5, i * 17 + vi, -58 + sb * .6, i * 28 + vi, -50 - sb * .5, i * 27 + vi, -47 - sb * .5, i * 17 + vi, -53 + sb * .6, i * 10 + vi, -52 + sb * 1.5], 5), CR, 2)
	if d.lingua > .02: var li: float = d.lingua; vulto(cp([-9 + vi, -3, 9 + vi, -3, 9 + vi, 5 + 5 * li, vi, 9 + 6 * li, -9 + vi, 5 + 5 * li]), Color("5a2338"), 2); vulto(cp([-6 + vi, 1, 6 + vi, 1, 6.5 + vi, 8 + 11 * li, vi, 12 + 13 * li + sin(t * 17) * 1.5, -6.5 + vi, 8 + 11 * li]), Color("e98a8a"), 3); fio([vi, 3, vi, 7 + 9 * li], Color("b95a66"), 1.3)
	var bc := R * Vector2(vi, 0)
	if d.chinelo == "boca": _chinelo(bc, R.x.normalized(), 1.0, 0)
	elif d.chinelo == "metade": _chinelo(bc, R.x.normalized(), 1.0, -1)
	elif d.chinelo == "puxa": var fim := pulso(1) + _mao_dir(1) * 24; _chinelo(bc, (fim - bc).normalized(), clampf(fim.distance_to(bc) / 46.0, .8, 3.0), 0)
	draw_set_transform_matrix(R)
	for i in [-1, 1]: vulto(cp([vi, -20, i * 12 + vi, -21, i * 21 + vi, -12, i * 19 + vi, 0, i * 9 + vi, 4, vi, -4]), CR, 4); for k in 3: draw_circle(Vector2(i * (9 + k * 3.6) + vi, -9 + (k % 2) * 4), .95, CE)
	for i in [-1, 1]: for k in 2: draw_polyline(pl([i * 19 + vi, -8 + k * 4, i * 33 + vi, -11 + k * 6]), Color(M, .7), .8)
	vulto(cp([-10 + vi, -27, vi, -29, 10 + vi, -27, 8 + vi, -19, vi, -14, -8 + vi, -19]), Color("2b2440"), 3); draw_circle(Vector2(3.4 + vi, -24.6), 2, Color(1, 1, 1, .75)); fio([vi, -15, vi, -7], M, 1.7); draw_set_transform_matrix(Transform2D.IDENTITY)
