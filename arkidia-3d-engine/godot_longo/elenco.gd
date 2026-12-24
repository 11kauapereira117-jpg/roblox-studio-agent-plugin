extends "res://gente.gd"
# ELENCO E OBJETOS PERMANENTES do canal. Pessoas e rabiscos usam o mesmo esqueleto de gente.gd (todos os movimentos da biblioteca servem para todos).
# obj != "": desenha um objeto. des > 0: o mesmo objeto como desenho a lapis no papel. Origem no chao, 1 unidade = .0049 m.
const PAPEL := Color("fbf4e2"); const GR := Color("3a3f5c")
const O0 := {"esc": 1.0, "rot": 0.0, "rev": 1.0, "alfa": 1.0, "des": 0.0, "v": 0.0, "esp": 1.0, "agita": 0.0}
var obj := ""; var o := {}; var des := false; var par := {}
func bo() -> int: return int((t + semente) * 7) % 3                # traco que "ferve", como desenho animado a mao
func treme(q: PackedVector2Array, a: float, k: int) -> PackedVector2Array:
	var r := PackedVector2Array(); var n := q.size()
	for i in n: var u := TAU * i / n; r.append(q[i] + Vector2(sin(u * 5 + k * 2.1) + sin(u * 11 + k * 4.0) * .6, cos(u * 7 + k * 1.3) + cos(u * 13 + k * 3.1) * .5) * a)
	return r
func tosco(q: PackedVector2Array, x: Color, passo := 6.5, linha_ := Color("16204a")) -> void:    # papel + giz de cera + contorno tremido
	var k := bo(); var ch := hash(q) ^ (k * 977 + 5); var fe = memo.get(ch)
	if fe == null:
		var r := Rect2(q[0], Vector2.ZERO); for v in q: r = r.expand(v)
		fe = [treme(q, 1.1, k), treme(q, 1.5, k + 5), []]; var c := r.position; var w := r.size.x + r.size.y; var i := 0.0
		while i < w:
			for z in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([c + Vector2(i + sin(i * 3.1 + k) * 1.4, -2), c + Vector2(i - r.size.y * 1.05 + cos(i * 2.3 + k) * 2.0, r.size.y + 2)]), q): fe[2].append(z)
			i += passo
		for j in 2: fe[j].append(fe[j][0])
		memo[ch] = fe
	super.pinta(q, PAPEL.lerp(x, .42))
	for z in fe[2]: draw_polyline(z, Color(x, .88), passo * .62)
	draw_polyline(fe[0], linha_, 3.0); draw_polyline(fe[1], Color(linha_, .55), 1.5)
func vulto(q: PackedVector2Array, x: Color, s := 9.0) -> void:
	if des: tosco(q, x, 7.0, GR)
	else: super.vulto(q, x, s)

# ---------- pessoas ----------
func _cabeca3(tras: bool) -> void:
	if fig.get("tipo", "") == "rabisco": _cabeca_r(tras); return
	var c: String = fig.cabelo; var MX := Color(fig.mecha)
	if c in ["tufo", "viz"]: super._cabeca3(tras); return
	T(H()); var s := absf(sn); var ld := 1.0 if sn >= 0 else -1.0; var bx := -ld * 12 * s
	if c == "longo": vulto(cp([bx - 60, -96, bx, -120, bx + 60, -96, bx + 72, -50, bx + 66, -4, bx + 44, 12, bx, 6, bx - 44, 12, bx - 66, -4, bx - 72, -50]), MX, 10)
	elif c == "coque": vulto(bola(Vector2(bx * 1.6, -122), Vector2(27, 24), 30), MX, 7); vulto(cp([bx - 62, -92, bx, -116, bx + 62, -92, bx + 66, -46, bx + 40, -20, bx - 40, -20, bx - 66, -46]), MX, 8)
	elif c == "cachos":
		for i in 9: var a := PI + PI * i / 8.0; vulto(bola(Vector2(cos(a) * 58 + bx * .4, -58 + sin(a) * 52), Vector2(19, 18), 22), MX, 5)
	fig.cabelo = "liso"; super._cabeca3(tras); fig.cabelo = c; T(H()); var k := 15 * sn
	if tras:
		vulto(cp([-62, -60, -50, -104, 0, -116, 50, -104, 62, -60, 48, -14 if c == "longo" else -34, 0, -4 if c == "longo" else -26, -48, -14 if c == "longo" else -34]), MX, 10); T(Transform2D.IDENTITY); return
	if c == "longo": vulto(cp([-61, -56, -56, -90, -30, -112, 4, -116, 38, -107, 58, -84, 61, -54, 50, -66, 40 + k, -82, 16 + k, -92, -8 + k, -82, -34 + k, -72, -52, -58]), MX, 6); fio([-30, -100, -4, -107, 22, -103], Color(1, 1, 1, .18), 4)
	elif c == "coque": vulto(cp([-60, -62, -54, -92, -24, -112, 20, -112, 54, -90, 60, -62, 40, -80, 0 + k, -88, -40, -80]), MX, 6)
	elif c == "cachos": for i in 5: vulto(bola(Vector2(-40 + i * 20 + k * .5, -99 - 6 * sin(PI * i / 4.0)), Vector2(15, 13), 20), MX, 4)
	elif c == "curto": vulto(cp([-61, -58, -60, -92, -30, -114, 10, -118, 46, -104, 62, -74, 58, -60, 44, -82, 14 + k, -88, -10 + k, -80, -36 + k, -88, -50, -74]), MX, 6)
	if fig.get("oculos", false):
		var f := Vector2(0, -52) + V(e.rosto) + Vector2(33 * sn, 0); var es := 19.0 * (1 - .30 * s)
		for i in [-1, 1]: var z := bola(f + Vector2(es * i, 1), Vector2(16.5, 16.5), 30); z.append(z[0]); draw_polyline(z, Color("8a2f3c"), 3.2)
		draw_line(f + Vector2(-4, -1), f + Vector2(4, -1), Color("8a2f3c"), 3.2)
	T(Transform2D.IDENTITY)
func _tronco(tras: bool) -> void:
	if fig.get("tipo", "") != "rabisco": super._tronco(tras); return
	T(U()); var k: float = lerpf(1.0, .84, absf(sn)); tosco(cp([-22 * k, -106, 0, -112, 22 * k, -106, 30 * k, -70, 33 * k, -28, 24 * k, 2, 0, 8, -24 * k, 2, -33 * k, -28, -30 * k, -70]), Color(fig.camisa), 6.0)
	if not tras: var x := 13 * sn; for i in 3: fio([x - 5, -78 + i * 22, x + 5, -73 + i * 22], M, 2.4); fio([x + 5, -78 + i * 22, x - 5, -73 + i * 22], M, 2.4)
func risco(P: Array, w: float, c: Color) -> void:
	var r := PackedVector2Array(); var k := bo(); var n := P.size()
	for i in n - 1:
		for j in 6: var u := j / 6.0; r.append((P[i] as Vector2).lerp(P[i + 1], u) + Vector2(sin((i * 6 + j) * 1.9 + k * 2), cos((i * 6 + j) * 2.3 + k)) * 1.1)
	r.append(P[-1])
	for q in [[M, w], [c, w * .5]]:                                # um trecho por vez: cotovelo dobrado nao vira ponta
		for i in n - 1: draw_polyline(r.slice(i * 6, i * 6 + 7), q[0], q[1])
		for i in range(1, n - 1): draw_circle(r[i * 6], q[1] * .5, q[0])
func _perna3(i: int) -> void:
	if fig.get("tipo", "") != "rabisco": super._perna3(i); return
	T(Transform2D.IDENTITY); var p: Array = pes[i]; var h3 := Vector3(0, -2, i * 15); var a3 := Vector3(p[0], p[1] + 14 - hip, i * p[2] * .9); var h := pj(h3); var a := pj(a3); var k := pj(meio(h3, a3, 58, Vector3(1, .12, i * .22)).lerp(Vector3(46, -1, i * 42), e.senta)); risco([h, k, a], 10, Color(fig.camisa))
	var ld := 1.0 if (sn > .2 or (absf(sn) <= .2 and i > 0)) else -1.0; T(Transform2D(p[3] * ld * maxf(absf(sn), .25), a)); tosco(cp([-14 * ld, -5, 2 * ld, -10, 20 * ld, -3, 28 * ld, 8, 16 * ld, 14, -10 * ld, 14, -17 * ld, 6]), Color(fig.calca), 5)
func _membro(i: int) -> void:
	var s: String = e.segura if i > 0 else e.get("segura_e", ""); var tem: bool = s != "" and s != "chinelo"; var fr := s in ["caderno", "bilhete", "retrato", "caderno_velho", "caixa", "album", "sacola"]
	if tem and not fr: _na_mao(i, s)
	if fig.get("tipo", "") != "rabisco": super._membro(i)
	else:
		T(Transform2D.IDENTITY); var a := U() * (pj(omb(i)) * Vector2(.72, 1) + Vector2(0, 6)); var w := pul(i); var j := cotv(i); risco([a, j, w], 9, Color(fig.camisa)); var v := (w - j).normalized(); T(Transform2D(v.angle(), w))
		for k in 3: risco([Vector2(8, (k - 1) * 4), Vector2(23, (k - 1) * 11)], 6, Color(fig.camisa))
		tosco(bola(Vector2(5, 0), Vector2(10, 9.5), 20), Color(fig.camisa), 5); T(Transform2D.IDENTITY)
	if tem and fr: _na_mao(i, s)
func _na_mao(i: int, s: String) -> void:
	var w := pul(i); var v := (w - cotv(i)).normalized(); var k: float = {"lapis": .85, "lapis_ouro": .85, "borracha": .8, "caderno": .62, "caderno_velho": .62, "bilhete": .55, "retrato": .55, "controle": .7, "vassoura": 1.0, "sacola": .8, "caixa": .7, "album": .6, "maca": .8, "coxinha": .8, "nota": .7}.get(s, .7)
	var an := v.angle() + (1.1 if v.x > 0 else 2.0) if s in ["lapis", "lapis_ouro"] else 0.0; draw_set_transform_matrix(B * Transform2D(an, Vector2(k, k), 0, w + v * 15 + Vector2(0, 0.0 if s in ["lapis", "lapis_ouro", "sacola", "vassoura"] else 34 * k))); var q = memo; par = {}; _objeto(s); memo = q; T(Transform2D.IDENTITY)
func _cabeca_r(tras: bool) -> void:
	T(H()); var c := Vector2(0, -54); var f: String = fig.get("forma", "batata"); var X := Color(fig.camisa); var g: float = sin(t * 5 + semente) * 2 - W * 8 * signf(sn + .01); var pt := PackedVector2Array(); for i in 34: var a := i * .42; pt.append(Vector2(g * i / 34.0 + 2 + cos(a) * (3 + i * .55), -122 - i * .35 + sin(a) * (3 + i * .55)))
	pt.insert(0, Vector2(0, -104)); draw_polyline(pt, M, 5.5); draw_polyline(pt, Color(fig.mecha), 2.8)
	var q := cp([-58, -62, -44, -98, -6, -110, 38, -104, 62, -70, 60, -28, 34, -2, -8, 4, -46, -8, -62, -34])
	match f:
		"quadrada": q = cp([-60, -104, 0, -108, 60, -104, 64, -54, 60, 0, 0, 4, -60, 0, -64, -54])
		"triangulo": q = cp([0, -126, 30, -74, 66, -6, 40, 4, 0, 4, -40, 4, -66, -6, -30, -74])
		"nuvem": q = cp([-64, -40, -58, -76, -30, -80, -14, -108, 18, -106, 32, -82, 60, -76, 66, -38, 46, -4, 0, 2, -46, -4])
		"alta": q = cp([-42, -120, 0, -132, 42, -120, 50, -60, 42, 0, 0, 5, -42, 0, -50, -60])
	tosco(q, X, 6.5)
	if tras: T(Transform2D.IDENTITY); return
	var gz := Vector2.ZERO if vv() < .5 else Vector2([0, 0, 3, 0, -3][int((t + semente) / .8) % 5], 0); var fa := c + Vector2(26 * sn, 2) + V(e.rosto) * .8; var pis: float = 0.0 if fmod(t + semente, 2.9) < .11 and e.palp > .3 else e.palp
	for i in [-1, 1]:
		var p := fa + Vector2(i * 24 * (1 - .25 * absf(sn)), -6 if i > 0 else -2); var R := 24.0 if i > 0 else 20.0
		if e.olhos == "feliz": fio([p.x - 15, p.y + 6, p.x, p.y - 10, p.x + 15, p.y + 6], M, 4.6); continue
		if pis < .12: fio([p.x - 16, p.y, p.x, p.y + 6, p.x + 16, p.y], M, 4.2); continue
		var ol := treme(bola(p, Vector2(R, R), 30), .7, bo()); super.pinta(ol, Color("fffdf6")); var pu := 5.0 if e.olhos == "medo" else 9.5; var pp := p + gz * 1.6 + Vector2(sn * 7 + e.rosto[0] * .5, 1 + e.rosto[1] * .35); draw_circle(pp, pu, M); if e.olhos != "medo": draw_circle(pp + Vector2(3, -3.5), 3.0, Color.WHITE)
		if pis < .85: dentro(ol, pl([p.x - 40, p.y - 40, p.x + 40, p.y - 40, p.x + 40, p.y + R - pis * 2 * R, p.x - 40, p.y + R - pis * 2 * R]), X)
		ol.append(ol[0]); draw_polyline(ol, M, 3.2)
	for i in [-1, 1]: var y: float = fa.y - 14 + e.sob[0 if i < 0 else 2] * .8; var a: float = e.sob[1 if i < 0 else 3] * i; var p := Vector2(fa.x + i * 25, y); var v := Vector2(cos(a), sin(a)) * 11; fio([p.x - v.x, p.y - v.y, p.x, p.y - 3, p.x + v.x, p.y + v.y], M, 4.4)
	var b := fa + Vector2(2, 31)
	match e.boca:
		"feliz", "sorriso", "deboche":
			var z := cp([b.x - 20, b.y - 6, b.x, b.y - 1, b.x + 20, b.y - 7, b.x + 13, b.y + 8, b.x, b.y + 13, b.x - 13, b.y + 8]) if e.boca == "feliz" else PackedVector2Array()
			if z.size() > 0: super.pinta(z, M); dentro(z, pl([b.x - 7, b.y - 9, b.x + 5, b.y - 9, b.x + 5, b.y + 4, b.x - 7, b.y + 4]), Color("fffaf0"))
			else: fio([b.x - 18, b.y - 6, b.x - 8, b.y + 4, b.x + 8, b.y + 4, b.x + 18, b.y - 7], M, 4.2); super.pinta(pl([b.x - 5, b.y + 4, b.x + 4, b.y + 4, b.x + 3, b.y + 11, b.x - 4, b.y + 11]), Color("fffaf0")); fio([b.x - 5, b.y + 4, b.x - 4, b.y + 11, b.x + 3, b.y + 11, b.x + 4, b.y + 4], M, 1.8)
		"o", "bico": super.pinta(bola(b, Vector2(6.5, 8), 22), M)
		"grito": super.pinta(bola(b + Vector2(0, 2), Vector2(12, 7 + 9 * e.abre), 28), M); dentro(bola(b + Vector2(0, 2), Vector2(12, 7 + 9 * e.abre), 28), bola(b + Vector2(0, 14), Vector2(9, 8), 20), Color("e0705f"))
		"dentes", "tensa": fio([b.x - 14, b.y, b.x - 7, b.y - 5, b.x, b.y, b.x + 7, b.y - 5, b.x + 14, b.y], M, 4)
		"brava": fio([b.x - 13, b.y + 4, b.x, b.y - 3, b.x + 13, b.y + 4], M, 4.2)
		_: fio([b.x - 10, b.y, b.x + 10, b.y - 1], M, 4)
	if e.suor > .05: for i in 2: var u := fposmod(t * .9 + i * .5, 1.0); super.vulto(bola(Vector2(-58 + i * 116, -80 + u * 34), Vector2(3.4, 5.4) * float(e.suor), 14), Color("a9dcf0"), 1)
	T(Transform2D.IDENTITY)

# ---------- objetos ----------
func _draw() -> void:
	des = o.get("des", 0.0) > .5 if obj != "" else false
	if obj == "": super._draw(); return
	var ag: float = o.agita; draw_set_transform_matrix(Transform2D(o.rot + sin(t * 23) * .05 * ag, Vector2(sin(t * 31) * 3, -absf(sin(t * 17)) * 7) * ag)); BO = Transform2D(o.rot + sin(t * 23) * .05 * ag, Vector2(sin(t * 31) * 3, -absf(sin(t * 17)) * 7) * ag); _objeto(obj); draw_set_transform_matrix(Transform2D.IDENTITY)
var BO := Transform2D.IDENTITY
func rr(x: float, y: float, w: float, h: float, k := 6.0) -> PackedVector2Array:          # retangulo de cantos redondos: canto de cima a esquerda
	var r := PackedVector2Array(); k = minf(k, minf(w, h) * .49)
	for q in [[x + w - k, y + k, -PI / 2], [x + w - k, y + h - k, 0.0], [x + k, y + h - k, PI / 2], [x + k, y + k, PI]]: for i in 5: var a: float = q[2] + PI / 2 * i / 4.0; r.append(Vector2(q[0] + cos(a) * k, q[1] + sin(a) * k))
	return r
func cc(x: float, y: float, w: float, h: float, c: String, k := 6.0, s := 6.0) -> void: vulto(rr(x, y, w, h, k), Color(c), s)
func ci(x: float, y: float, r: float, c: String, s := 5.0) -> void: vulto(bola(Vector2(x, y), Vector2(r, r), 34), Color(c), s)
func fo(a: Array, c: String, s := 7.0) -> void: vulto(cp(a), Color(c), s)
func re(a: Array, c: String, s := 6.0) -> void: vulto(pl(a), Color(c), s)
func rosto_obj(x: float, y: float, k: float, humor := "bravo") -> void:
	for i in [-1, 1]:
		super.pinta(bola(Vector2(x + i * 15 * k, y), Vector2(11, 13) * k, 26), Color("fffdf6")); var z := bola(Vector2(x + i * 15 * k, y), Vector2(11, 13) * k, 26); z.append(z[0]); draw_polyline(z, M, 2.6 * k); draw_circle(Vector2(x + i * 15 * k + sin(t * 1.7) * 3 * k, y + 2 * k), 5 * k, M)
		if humor == "bravo": fio([x + i * 28 * k, y - 22 * k, x + i * 5 * k, y - 12 * k], M, 5 * k)
	if humor == "bravo": fio([x - 14 * k, y + 28 * k, x, y + 20 * k, x + 14 * k, y + 28 * k], M, 4.4 * k)
	else: fio([x - 13 * k, y + 18 * k, x, y + 27 * k, x + 13 * k, y + 18 * k], M, 4 * k)
func nota_(x: float, y: float, k: float, r: float) -> void:
	draw_set_transform_matrix(BO * Transform2D(r, Vector2(k, k), 0, Vector2(x, y))); cc(-46, -22, 92, 44, "7fc08a", 4, 4); if not des: super.pinta(rr(-39, -16, 78, 32, 3), Color("a8dcae"))
	ci(0, 0, 11, "5f9f6c", 2); fio([4, -5, -3, -5, -3, 0, 4, 0, 4, 5, -4, 5], Color("fffdf0"), 2.2); fio([0, -8, 0, 8], Color("fffdf0"), 1.8); draw_set_transform_matrix(BO)
func maco(x: float, y: float) -> void: cc(x - 34, y - 20, 68, 20, "7fc08a", 3, 4); cc(x - 9, y - 20, 18, 20, "f2ead0", 1, 2); for i in 2: fio([x - 33, y - 7 - i * 6, x - 10, y - 7 - i * 6], Color(M, .35), 1.2)
func _objeto(n: String) -> void:
	var x: float = o.get("v", 0.0)
	match n:
		"coxinha":
			fo([0, -92, 9, -72, 27, -44, 33, -20, 20, -2, 0, 2, -20, -2, -33, -20, -27, -44, -9, -72], "d98a36", 10); if not des: vapor(0, -100)
			for i in 16: draw_circle(Vector2(cos(i * 2.4) * 4.6 * sqrt(i), -26 + sin(i * 2.4) * 5.2 * sqrt(i)), 1.6, Color("f0b866"))
		"batata": fo([-20, -52, 14, -58, 36, -40, 38, -16, 14, 0, -20, 0, -40, -18, -36, -40], "c98f4a", 8); rosto_obj(0, -30, .7, "triste")
		"nota": nota_(0, -22, 1, 0)
		"notas":
			for i in int(par.get("n", 7)): var u := fposmod(t * .42 + i * .377, 1.0); nota_(sin(i * 2.7) * 150 + sin(t * 3 + i) * 16, -330 * (1 - u) + 20, .62, sin(t * 4 + i * 2) * .7)
		"pilha":
			for j in 5: for i in 3 - j / 2: maco((i - (2 - j / 2) / 2.0) * 72 + (j % 2) * 5, -j * 20)
		"monte":
			var g := RandomNumberGenerator.new(); g.seed = 7 + int(semente * 10); fo([-210, 4, -170, -60, -90, -128, 0, -170, 80, -140, 160, -70, 214, 4, 100, 10, -100, 10], "6fae7a", 16)
			for i in 34: var a := g.randf_range(-1, 1); var h := g.randf(); nota_(a * 175 * (1 - h * .78), -10 - h * 142, .62, g.randf_range(-.8, .8))
			for i in 5: maco(-150 + i * 75, 6)
		"videogame": cc(-52, -30, 104, 30, "f1ece2", 7); cc(-40, -20, 44, 6, "2b2a35", 2, 2); ci(34, -15, 6, "3aa06f", 2); fio([52, -10, 80, 6, 96, -8], M, 4); fo([84, -26, 110, -30, 138, -26, 148, -4, 134, -2, 122, -12, 100, -12, 88, -2, 74, -4], "d9574a", 5); ci(126, -20, 3.5, "f2c33f", 1); fio([92, -20, 102, -20], M, 3); fio([97, -25, 97, -15], M, 3)
		"tv":
			cc(-150, -196, 300, 172, "2b2a35", 8, 9); re([-60, -4, -30, -26, 30, -26, 60, -4], "3a3a48", 4); if not des: super.pinta(rr(-141, -187, 282, 152, 4), Color("5fb3d9").lerp(Color("f2a65a"), .5 + .5 * sin(t * 2.2)))
			if not des: dentro(rr(-141, -187, 282, 152, 4), cp([-141, -60, -80, -120, -20, -80, 50, -130, 141, -70, 141, -20, -141, -20]), Color("3f7a62")); draw_circle(Vector2(80, -150), 17, Color("fff0b0"))
		"pc":
			cc(-60, -150, 120, 150, "24232c", 8, 10); for i in 17: cc(-46 + (i % 5) * 19, -136 + (i / 5) * 24, 13, 8, "9aa2b5", 1, 1)
			fio([-40, -32, 40, -32], Color("4a4957"), 3); ci(0, -18, 6, "d9574a", 2)
		"carro_sem": _carro("d9574a", false)
		"carro": _carro(par.get("c", "d9574a"), true)
		"pizza":
			cc(-62, -66, 124, 66, "e0a048", 5, 7); if not des: super.pinta(rr(-53, -58, 106, 50, 3), Color("f3c95f"))
			for q in [[-34, -44], [2, -30], [34, -46], [-18, -20], [38, -18]]: ci(q[0], q[1], 9, "c9483c", 3)
		"cadeira3", "cadeira":
			for q in ([[-38, 0], [30, 0], [44, -14]] if n == "cadeira3" else [[-38, 0], [38, 0], [-28, -14], [46, -14]]): vulto(fita(Vector2(q[0] * .9, -78), Vector2(q[0], (q[1] - 78) / 2.0), Vector2(q[0], q[1]), 6, 5, 4), Color("a4693c"), 3)
			cc(-50, -90, 104, 16, "c98a50", 5); for i in 3: cc(-44 + i * 37, -176, 12, 90, "a4693c", 3, 3)
			cc(-52, -188, 108, 24, "c98a50", 7)
		"caderno", "caderno_velho":
			var a := "2f77b8" if n == "caderno" else "8a5a38"; cc(-62, -156, 124, 156, a, 7, 9); cc(-54, -150, 8, 144, "1f4f80" if n == "caderno" else "5d3a24", 2, 2); cc(-30, -122, 74, 36, "fbf4e2", 3, 3); fio([-20, -108, 34, -108], M, 2.4); fio([-20, -98, 20, -98], M, 2.4)
			for i in 9: fio([-68, -144 + i * 16.5, -56, -144 + i * 16.5], Color("dfe3ea") if n == "caderno" else Color("c9a040"), 3.4)
			if n == "caderno_velho": fo([22, -30, 40, -44, 54, -30, 48, -12, 28, -10], "a9784e", 2)
		"aberto": re([-74, 0, 74, 0, 56, -40, -56, -40], "2f77b8", 3); re([-70, -3, -1, -3, -1, -40, -53, -40], "fbf4e2", 2); re([1, -3, 70, -3, 53, -40, 1, -40], "fbf4e2", 2); _riscos()
		"lapis", "lapis_ouro":
			var c := "f2b62f" if n == "lapis" else "ffd75a"; re([-9, -18, 9, -18, 9, -128, -9, -128], c, 5); fio([-3, -20, -3, -126], Color(M, .35), 1.6); fio([4, -20, 4, -126], Color(M, .35), 1.6); re([-9, -128, 9, -128, 9, -140, -9, -140], "b9c0cc", 2); cc(-9, -156, 18, 17, "e58a94", 5, 3); re([-9, -18, 9, -18, 0, 6], "f0d8ad", 2); super.pinta(pl([-3.4, -3, 3.4, -3, 0, 6]), M)
			if n == "lapis_ouro": luzes(0, -70, 60, 6)
		"borracha": re([-40, 0, 26, 0, 40, -16, 40, -42, -26, -42, -40, -26], "e58a94", 6); re([-40, 0, -6, 0, 8, -16, 8, -42, -26, -42, -40, -26], "4f86c4", 4)
		"controle":
			cc(-17, -86, 34, 86, "2b2a35", 8, 5); for i in 9: ci(-9 + (i % 3) * 9, -20 - (i / 3) * 14, 3.4, "d9574a" if i == 8 else "e8e2d2", 1)
		"bilhete":
			re([-54, 0, 50, 4, 54, -78, -50, -82], "fff3c4", 5); if not des: for i in 4: fio([-38, -64 + i * 15, 30 - (i % 2) * 18, -62 + i * 15], Color("5b4a9a"), 2.8)
		"retrato": re([-66, 0, 66, 0, 66, -160, -66, -160], "fbf4e2", 6); _miniatura("ele", Vector2(0, -14), .40)
		"desenho_rabisco": _miniatura("rab", Vector2(0, 0), 1.0)
		"desenho_ele": _miniatura("ele", Vector2(0, 0), 1.0)
		"maca", "maca_viva":
			fo([0, -52, 18, -60, 36, -46, 34, -18, 14, 0, 0, -3, -14, 0, -34, -18, -36, -46, -18, -60], "d9483c", 8); fio([0, -52, 3, -68], Color("6d4428"), 5); fo([4, -64, 18, -78, 30, -70, 18, -60], "6fae4a", 3)
			if n == "maca_viva": rosto_obj(0, -34, .8, "feliz"); for i in [-1, 1]: risco([Vector2(i * 34, -30), Vector2(i * 50, -38 - 8 * sin(t * 9 + i))], 6, Color("d9483c")); risco([Vector2(i * 10, -2), Vector2(i * 12, 14 + 4 * sin(t * 12 + i * 2))], 6, Color("d9483c"))
		"caixa": re([-70, 0, 70, 0, 70, -78, -70, -78], "b98a5a", 8); re([-70, -78, 70, -78, 92, -104, -46, -104], "d0a372", 4); fio([-20, -40, 20, -40], M, 3); fio([-20, -30, 10, -30], M, 3)
		"album": cc(-60, -92, 120, 92, "8a3f4c", 5, 6); cc(-34, -66, 68, 40, "f2ead0", 3, 3); _miniatura("ele", Vector2(0, -28), .10)
		"papeis":
			for i in 6: draw_set_transform_matrix(BO * Transform2D(sin(i * 2.1) * .5, Vector2(sin(i * 1.7) * 62, -8 - (i % 3) * 9))); re([-34, 6, 34, 6, 34, -40, -34, -40], "fbf4e2", 3); for k in 3: fio([-22, -30 + k * 10, 20, -30 + k * 10], Color(M, .5), 1.6)
		"foto": re([-38, 0, 38, 0, 38, -88, -38, -88], "fffdf6", 5); super.pinta(rr(-30, -80, 60, 54, 2), Color("8fc4dd")); _miniatura(par.get("quem", "ele"), Vector2(0, -28), .15)
		"escada":
			for i in [-1, 1]: re([i * 34 - 5, 0, i * 34 + 5, 0, i * 24 + 5, -300, i * 24 - 5, -300], "c98a50", 4)
			for i in 8: cc(-34 + i, -30 - i * 35, 68 - i * 2, 10, "dba468", 3, 3)
		"sacola": fio([-16, -4, -12, -26, 12, -26, 16, -4], M, 4); re([-38, 64, 38, 64, 34, -6, -34, -6], par.get("c", "e8955a"), 7); ci(0, 28, 13, "fbf4e2", 3)
		"sacolas":
			for i in 4: var h := 62 + (i * 23) % 40; re([-90 + i * 48, 0, -44 + i * 48, 0, -46 + i * 48, -h, -88 + i * 48, -h], ["e8955a", "7f9fd6", "d9738a", "8fbf6a"][i], 6)
		"vassoura":
			vulto(fita(Vector2(0, -190), Vector2(0, -60), Vector2(0, 60), 5, 5, 5), Color("c98a50"), 3); fo([-14, 56, 14, 56, 34, 118, 0, 122, -34, 118], "e8c05a", 6); for i in 5: fio([-20 + i * 10, 76, -26 + i * 13, 116], Color(M, .5), 1.6)
		"bolo":
			cc(-60, -46, 120, 46, "f0c9a0", 8, 7); cc(-60, -60, 120, 22, "e58a94", 8, 4); for i in 5: ci(-44 + i * 22, -66, 8, "d9483c", 3)
		"hamburguer": fo([-56, -40, -40, -78, 0, -90, 40, -78, 56, -40], "dd9a4a", 8); fo([-60, -36, 0, -30, 60, -36, 50, -24, 0, -20, -50, -24], "7fbf4a", 3); cc(-54, -26, 108, 14, "7a4428", 6, 4); cc(-54, -14, 108, 14, "dd9a4a", 6, 4)
		"sofa":
			cc(-130, -70, 260, 60, "d9738a", 16, 10); cc(-130, -130, 260, 76, "c9607a", 22, 10); for i in [-1, 1]: cc(i * 130 - 24, -92, 48, 84, "d9738a", 18, 8)
		"cama": cc(-140, -96, 18, 96, "a4693c", 5); cc(-130, -50, 270, 36, "c98a50", 6); cc(-128, -76, 262, 36, "f1ece2", 14, 7); cc(-40, -80, 176, 44, "7f9fd6", 14, 7); cc(-116, -96, 66, 28, "ffffff", 12, 4)
		"casa":
			re([-90, 0, 90, 0, 90, -110, -90, -110], par.get("c", "f0c46a"), 9); re([-112, -106, 112, -106, 0, -190], "c9573c", 9); cc(-20, -66, 40, 66, "7a4428", 4, 4); for i in [-1, 1]: cc(i * 55 - 17, -84, 34, 34, "a9dcf0", 3, 3)
		"mansao":
			re([-230, 0, 230, 0, 230, -90, -230, -90], "f6efe0", 8); re([-170, -90, 170, -90, 170, -170, -170, -170], "f1e6d0", 8); re([-100, -170, 100, -170, 100, -240, -100, -240], "f6efe0", 8); re([-116, -238, 116, -238, 0, -300], "c9573c", 7); cc(-24, -66, 48, 66, "7a4428", 4)
			for i in 5: cc(-150 + i * 66, -146, 34, 36, "a9dcf0", 3, 3)
			for i in 3: cc(-80 + i * 62, -222, 34, 34, "a9dcf0", 3, 3)
			for i in 2: cc(70 + i * 76, -60, 66, 60, "9aa2b5", 3, 3); fo([-210 + i * 70, -20, -190 + i * 70, -50, -170 + i * 70, -20], "6fae4a", 3)
		"castelo":
			for q in [[-120, 150], [120, 150], [-56, 210], [56, 210]]: re([q[0] - 30, 0, q[0] + 30, 0, q[0] + 30, -q[1], q[0] - 30, -q[1]], "cdb8e8", 7); re([q[0] - 40, -q[1], q[0] + 40, -q[1], q[0], -q[1] - 66], "7f62c8", 5); cc(q[0] - 9, -q[1] + 26, 18, 30, "4b3f7a", 8, 2)
			re([-100, 0, 100, 0, 100, -104, -100, -104], "dccdf2", 8); cc(-26, -64, 52, 64, "6d4428", 20, 5)
		"arvore": vulto(fita(Vector2(0, 0), Vector2(2, -50), Vector2(0, -100), 12, 10, 8), Color("8a5a38"), 4); fo([-60, -90, -66, -140, -30, -180, 20, -186, 62, -150, 62, -100, 20, -84, -20, -80], par.get("c", "7fbf4a"), 10)
		"bicicleta":
			for i in [-1, 1]: var z := bola(Vector2(i * 56, -34), Vector2(32, 32), 30); z.append(z[0]); draw_polyline(z, M, 8); draw_polyline(z, Color("9aa2b5"), 3); for k in 4: draw_line(Vector2(i * 56, -34), Vector2(i * 56, -34) + Vector2.from_angle(t * 6 + k * PI / 2) * 30, M, 1.6)
			for q in [[-56, -34, -20, -84, 36, -84, 4, -34, -56, -34], [36, -84, 56, -34], [-20, -84, 4, -34], [36, -84, 32, -104, 48, -108], [-20, -84, -24, -98]]: linha(pl(q), M, 9); linha(pl(q), Color("d9574a"), 5)
		"geladeira", "geladeira_voa":
			if n == "geladeira_voa": fio([0, -254, 0, -276], M, 7); var w := 74 * absf(cos(t * 34)) + 8; fo([-w, -276, 0, -284, w, -276, 0, -268], "9aa2b5", 3)
			cc(-58, -250, 116, 250, "e6eef2", 14, 13); fio([-56, -158, 56, -158], M, 3); cc(38, -232, 8, 50, "9aa2b5", 3, 2); cc(38, -144, 8, 60, "9aa2b5", 3, 2)
			if n == "geladeira_voa": rosto_obj(-6, -112, 1.25); re([-22, -76, 14, -76, 8, -64, 2, -74, -4, -62, -10, -74, -16, -64], "fffdf6", 1); cc(-46, 0, 24, 12, "2b2a35", 4, 2); cc(22, 0, 24, 12, "2b2a35", 4, 2)
			else: nota_(-24, -200, .3, .1); ci(-30, -120, 6, "d9574a", 2); ci(-14, -100, 6, "f2c33f", 2)
		"helicoptero": fo([-70, -40, -40, -84, 30, -88, 60, -50, 30, -18, -40, -18], "f2b62f", 9); fo([-60, -46, -36, -76, -8, -78, -8, -46], "a9dcf0", 4); re([56, -62, 150, -76, 150, -64, 56, -40], "f2b62f", 4); fio([0, -88, 0, -108], M, 6); fio([-110, -110, 110, -106], M, 6); fio([-50, -4, 40, -4], M, 6)
		"carrinho":
			for j in 3:
				var dx := j * 150.0; fo([dx - 66, -10, dx - 70, -60, dx - 40, -56, dx + 30, -56, dx + 64, -74, dx + 66, -10], ["d9574a", "f2b62f", "4f86c4"][j], 9); for i in [-1, 1]: ci(dx + i * 38, -4, 13, "2b2a35", 3)
				if j < 2: fio([dx + 66, -24, dx + 84, -24], M, 7)
		"trilho":
			fio([-900, 14, 900, 14], M, 13); fio([-900, 14, 900, 14], Color("e8955a"), 7); for i in 26: fio([-890 + i * 72, 8, -890 + i * 72, 34], M, 7)
		"piscina":
			fo([-240, 0, -200, -52, 0, -70, 200, -52, 240, 0, 170, 34, 0, 44, -170, 34], "e6dcc8", 6); fo([-206, -4, -170, -42, 0, -56, 170, -42, 206, -4, 146, 22, 0, 30, -146, 22], "7a3a20", 8); for i in 22: var u := fposmod(t * .8 + i * .271, 1.0); draw_circle(Vector2(sin(i * 2.4) * 170, -6 - u * 46 + cos(i) * 12), 5 * (1 - u) + 2, Color(1, .86, .66, .75 * (1 - u)))
		"gato", "bicho": _bichinho(n)
		"gatos":
			var g := RandomNumberGenerator.new(); g.seed = 3 + int(par.get("s", 1)); var k: int = par.get("n", 12)
			for i in k: var gx: float = g.randf_range(-1, 1) * float(par.get("w", 420.0)); var gy := -g.randf() * 26.0; var s := .72 + g.randf() * .3; draw_set_transform_matrix(Transform2D(0, Vector2(s * (1 if i % 2 else -1), s), 0, Vector2(gx, gy - absf(sin(t * 6 + i * 1.7)) * 16 * float(i % 3 == 0)))); _gato_senta(["e8955a", "8b8f9c", "f0e2c6", "4a4654", "c98f5a"][i % 5], i)
			draw_set_transform_matrix(BO)
		"dino": _dino()
		"asas": var u := sin(t * 9) * .35; for i in 2: draw_set_transform_matrix(B * Transform2D(-.25 - u + i * .25, Vector2(1, 1), 0, Vector2(i * 16, 0))); fo([0, 6, 30, -70, 90, -130, 104, -86, 150, -78, 128, -44, 150, -10, 104, -14, 70, 10], ["f08a4b", "d9574a"][i], 5)
		"nuvem": fo([-150, 0, -160, -40, -110, -66, -70, -110, 0, -116, 50, -88, 100, -96, 150, -50, 150, 0], "ffffff", 12)
		"fumaca":
			for i in 11: var u := clampf(x * 1.15 - (i % 4) * .05, 0, 1); var a := i * 2.4; draw_circle(Vector2(cos(a), sin(a) * .8 - .35) * (30 + 150 * u) * (.5 + (i % 3) * .25) + Vector2(0, -90), (20 + (i * 7) % 26) * sin(PI * minf(1, u * 1.02)), Color(.98, .95, .86, .85 * (1 - u)))
		"brilho": luzes(0, -90, 40 + 190 * x, 16)
		"aura":
			for i in 14: draw_line(Vector2.from_angle(i * TAU / 14 + t * .5) * 70 + Vector2(0, -90), Vector2.from_angle(i * TAU / 14 + t * .5) * (150 + 40 * sin(t * 5 + i * 2)) + Vector2(0, -90), Color(1, .88, .45, .55), 9)
		"farelo":
			for i in 26: var a := i * 2.4; var u := clampf(x, 0, 1); draw_circle(Vector2(cos(a) * (12 + 6 * i) * (.4 + u), -80 + sin(a) * (6 + 5 * i) * (.4 + u) + 130 * u * u), 4.5 * (1 - u) + 1.4, Color("e58a94") if i % 3 else Color("8d93a8"))
		"risada":
			for i in 3: fio([-50 + i * 44, -30 - i * 16, -40 + i * 44, -52 - i * 16, -26 + i * 44, -30 - i * 16], M, 6)
		"interroga", "exclama":
			var y := -6 * sin(t * 4)
			if n == "interroga": for w in [[M, 25], [Color("f2c33f"), 15]]: fio([-24, -84 + y, -14, -112 + y, 14, -114 + y, 24, -88 + y, 4, -64 + y, 0, -40 + y], w[0], w[1])
			else: for w in [[M, 27], [Color("d9574a"), 17]]: fio([0, -116 + y, 0, -44 + y], w[0], w[1])
			ci(0, -12 + y, 11, "f2c33f" if n == "interroga" else "d9574a", 2)
		"zzz":
			for i in 3: var u := fposmod(t * .4 + i / 3.0, 1.0); var k := 8 + 16 * u; var p := Vector2(30 * sin(u * 5) + 40 * u, -110 * u); for w in [[M, 9.0 * (1 - u * .4)], [Color("fbf4e2"), 5.0 * (1 - u * .4)]]: linha(pl([p.x - k, p.y - k, p.x + k, p.y - k, p.x - k, p.y + k, p.x + k, p.y + k]), Color(w[0], 1 - u), w[1])
		"cifrao":
			for w in [[M, 22], [Color("f2c33f"), 13]]: fio([28, -100, 0, -112, -26, -96, -18, -74, 18, -60, 26, -38, 0, -22, -28, -34], w[0], w[1]); fio([0, -128, 0, -8], w[0], w[1] * .7)
		"balao": fo([-150, -150, -60, -190, 60, -190, 150, -150, 156, -80, 90, -40, 20, -34, -10, 0, -20, -36, -100, -44, -156, -90], "fffdf6", 7)
		"carta": re([-190, 0, 184, 6, 190, -230, -184, -236], "fff3c4", 7); _escreve(par.get("t", []), -158, -178, 27, Color("5b4a9a"), 44)
		"placa": re([-250, 0, 250, 0, 250, -120, -250, -120], par.get("c", "f2b62f"), 8); _escreve(par.get("t", []), -500 / 2.0, -120.0 + 74 - 21 * (par.get("t", []).size() - 1), par.get("f", 40), M, 46, 500)
		"moldura": var w: float = par.get("w", 300); var h: float = par.get("h", 169); linha(pl([-w, -h, w, -h, w, h, -w, h, -w, -h]), M, 16); linha(pl([-w, -h, w, -h, w, h, -w, h, -w, -h]), Color("f2b62f"), 9)
		"x":
			for w in [[M, 34], [Color("d9483c"), 22]]: linha(pl([-60, -130, 60, -10]), w[0], w[1]); linha(pl([60, -130, -60, -10]), w[0], w[1])
		"mao_lapis":
			var k: String = par.get("com", "lapis")
			if k == "lapis": draw_set_transform_matrix(BO * Transform2D(.62, Vector2.ZERO)); var d0 := des; des = false; _objeto("lapis"); des = d0
			else: draw_set_transform_matrix(BO * Transform2D(.35, Vector2(4, 14))); _objeto("borracha")
			draw_set_transform_matrix(BO); var P := Color(FP.get(par.get("de", "ele"))[0]); var MG := Color(FP.get(par.get("de", "ele"))[1]); vulto(fita(Vector2(92, -46), Vector2(180, 20), Vector2(300, 120), 30, 36, 44), MG, 12); vulto(fita(Vector2(84, -50), Vector2(92, -44), Vector2(100, -38), 28, 28, 28), MG.darkened(.08), 5); vulto(bola(Vector2(62, -62), Vector2(27, 24), 30), P, 6)
			for q in [[48, -40, 40, -34, 30, -36], [44, -54, 32, -50, 22, -46], [52, -78, 38, -76, 28, -62]]: vulto(fita(Vector2(q[0], q[1]), Vector2(q[2], q[3]), Vector2(q[4], q[5]), 9, 8.6, 7.6), P, 4)
		_: push_error("objeto desconhecido: " + n)
func _escreve(l: Array, x: float, y: float, tam: int, c: Color, salto := 46.0, w := -1.0) -> void:
	if not memo.has("letra"): var f := FontFile.new(); f.data = FileAccess.get_file_as_bytes("res://Poppins.ttf"); memo["letra"] = f
	for i in l.size(): draw_string(memo["letra"], Vector2(x, y + i * salto), str(l[i]), 1 if w > 0 else 0, w, tam, c)
const FP := {"ele": ["f6ead3", "138a64"], "rab": ["b79af0", "8f6bd8"], "mae": ["f3d3b4", "d96f5e"]}
func _riscos() -> void:
	for i in 4: fio([-60 + i * 4, -9 - i * 8, -8, -9 - i * 8], Color("a9c4e0"), 1.6); fio([8, -9 - i * 8, 60 - i * 4, -9 - i * 8], Color("a9c4e0"), 1.6)
	fio([0, -2, 0, -40], M, 2)
func vapor(x: float, y: float) -> void: for i in 3: var a := t * 3 + i * 2; fio([x - 16 + i * 16, y, x - 16 + i * 16 + 7 * sin(a), y - 16, x - 16 + i * 16 - 6 * sin(a), y - 34], Color(1, 1, 1, .75), 4)
func luzes(x: float, y: float, r: float, n: int) -> void:
	for i in n:
		var u := fposmod(t * 1.1 + i * .618, 1.0); var a := i * 2.4 + t * .3; var p := Vector2(x, y) + Vector2(cos(a), sin(a)) * r * (.35 + .75 * u); var k := 15 * sin(PI * u) + 2; var q := PackedVector2Array(); for j in 8: q.append(p + Vector2.from_angle(j * PI / 4) * (k if j % 2 == 0 else k * .30))
		super.pinta(q, Color("ffe27a") if i % 3 else Color("fffdf0")); q.append(q[0]); draw_polyline(q, Color("c98a1c"), 1.2)
func _miniatura(q: String, p: Vector2, k: float) -> void:                # personagem dentro de um desenho ou foto
	var g0 := fig; var e0 := e; var t0 := t; var so0 := so; var v0 := vel; var m0 := memo; var d0 := des; fig = F0.duplicate(); if q != "ele": fig.merge(load("res://historia.gd").FIG[q], true)
	e = E0.duplicate(true); e.boca = "sorriso"; e.ang = 0.0; vel = 0; so = 0; var K := Transform2D(0, Vector2(k, k), 0, p); mede(); B = BO * K * B; if d0: L = 1.0
	for i in [1, -1]: _perna3(i)
	_tronco(false); _cabeca3(false); for i in [1, -1]: _membro(i)
	B = Transform2D.IDENTITY; draw_set_transform_matrix(BO); fig = g0; e = e0; t = t0; so = so0; vel = v0; memo = m0; des = d0
func _carro(c: String, portas: bool) -> void:
	var g: float = fase * 9
	fo([-190, -26, -186, -58, -130, -70, -70, -108, 20, -112, 80, -76, 160, -64, 192, -44, 190, -22, 100, -14, -100, -14], c, 13)
	if portas: fo([-84, -72, -60, -98, -14, -100, -14, -72], "a9dcf0", 4); fo([0, -72, 0, -101, 22, -101, 62, -73], "a9dcf0", 4); fio([-7, -100, -5, -24], Color(M, .8), 2.4); fio([-30, -58, -14, -58], M, 4)
	else: re([-84, -20, -60, -100, 22, -102, 62, -72, 60, -20], "4a3a44", 5); fo([-40, -22, -44, -70, -20, -72, -14, -40, 14, -36, 14, -22], "c98a50", 4)
	ci(170, -48, 9, "fff0b0", 2)
	for i in [-1, 1]: ci(i * 112, -20, 30, "2b2a35", 5); ci(i * 112, -20, 16, "c8ced8", 3); for k in 5: draw_line(Vector2(i * 112, -20), Vector2(i * 112, -20) + Vector2.from_angle(g + k * TAU / 5) * 14, M, 2)
func _gato_senta(c: String, i: int) -> void:
	var a := sin(t * 4 + i) * 9; fio([26, -6, 46, -10, 48 + a, -34, 40 + a, -48], M, 12); fio([26, -6, 46, -10, 48 + a, -34, 40 + a, -48], Color(c), 8); tosco(cp([-20, -52, 0, -58, 20, -52, 30, -18, 26, 2, 0, 5, -26, 2, -30, -18]), Color(c), 6); _cara_gato(0, -72, c)
func _cara_gato(x: float, y: float, c: String) -> void:
	tosco(cp([x - 27, y + 4, x - 30, y - 20, x - 27, y - 40, x - 12, y - 25, x + 12, y - 25, x + 27, y - 40, x + 30, y - 20, x + 27, y + 4, x + 10, y + 17, x - 10, y + 17]), Color(c), 6)
	for s in [-1, 1]: super.pinta(bola(Vector2(x + s * 12, y - 5), Vector2(8.5, 9.5), 20), Color("fffdf6")); draw_circle(Vector2(x + s * 12 + sin(t * 2) * 2, y - 4), 4.6, M); for k in 2: draw_line(Vector2(x + s * 16, y + 6 + k * 3), Vector2(x + s * 36, y + 3 + k * 7), M, 1.6)
	fio([x - 7, y + 8, x - 3, y + 11, x, y + 7, x + 3, y + 11, x + 7, y + 8], M, 2.6)
func _bichinho(n: String) -> void:                                 # quadrupede rabiscado que anda; par.c cor, par.tipo gato|cao
	var c: String = par.get("c", "f0b04a"); var w := clampf(vel / 60.0, 0, 1); var K := Color(c); var y := -62 + 5 * sin(TAU * fase * 2) * w; var ta := sin(t * 14) * 9
	risco([Vector2(-46, y - 6), Vector2(-66, y - 26), Vector2(-70 + ta, y - 48)], 10, K)
	for i in 4: var fx := -34.0 + (i / 2) * 68 + (i % 2) * 8; var ph := fposmod(fase + [0.0, .5, .5, 0.0][i], 1.0); risco([Vector2(fx, y + 14), Vector2(fx + 5 * w, y + 36), Vector2(fx + cos(TAU * ph) * 24 * w, -2 - maxf(0, sin(TAU * ph)) * 16 * w)], 10, K)
	tosco(cp([-52, y - 6, -30, y - 24, 20, y - 24, 46, y - 14, 48, y + 10, 20, y + 20, -30, y + 20, -52, y + 12]), K, 6)
	if par.get("tipo", "cao") == "gato": _cara_gato(56, y - 24, c); return
	var hx := 56.0; var hy := y - 30; for s in [-1, 1]: tosco(cp([hx + s * 20, hy - 26, hx + s * 42, hy - 20, hx + s * 40, hy + 14, hx + s * 26, hy + 10]), K.darkened(.3), 5)
	tosco(cp([hx - 28, hy - 6, hx - 18, hy - 32, hx + 18, hy - 32, hx + 28, hy - 6, hx + 20, hy + 18, hx - 20, hy + 18]), K, 6)
	for s in [-1, 1]: var R := 10.0 if s > 0 else 8.0; super.pinta(bola(Vector2(hx + s * 11, hy - 10), Vector2(R, R + 1), 20), Color("fffdf6")); draw_circle(Vector2(hx + s * 11 + 1, hy - 9), 4.6, M)
	super.pinta(bola(Vector2(hx, hy + 3), Vector2(6, 4.6), 18), M); fio([hx - 9, hy + 9, hx, hy + 13, hx + 9, hy + 9], M, 2.8); super.pinta(cp([hx - 4, hy + 13, hx + 5, hy + 13, hx + 4, hy + 24, hx - 2, hy + 24]), Color("e98a8a"))
func _dino() -> void:                                              # olha para a direita; v = boca aberta
	var v: float = o.v; var w := clampf(vel / 60.0, 0, 1); var y := -330 + 16 * sin(TAU * fase * 2) * w; var G := "5fae6a"; var S := sin(t * 4) * 16
	fo([-60, y + 10, -190, y + 44, -330, y + 20 + S, -430, y - 34 + S * 2, -330, y - 26 + S, -190, y - 40, -40, y - 80], G, 18)
	for i in [-1, 1]:
		var ph := fposmod(fase + (.5 if i > 0 else 0.0), 1.0); var pe := Vector2(10 + i * 26 + cos(TAU * ph) * 100 * w, -12 - maxf(0, sin(TAU * ph)) * 74 * w); var h := Vector2(-10 + i * 14, y + 60); var c := Color(G).darkened(.16) if i < 0 else Color(G)
		vulto(fita(h, h.lerp(pe, .5) + Vector2(44, -10), pe + Vector2(-10, -16), 70, 40, 24), c, 14); vulto(cp([pe.x - 34, pe.y - 22, pe.x + 10, pe.y - 30, pe.x + 66, pe.y - 6, pe.x + 70, pe.y + 12, pe.x - 32, pe.y + 12]), c, 8); for k in 3: vulto(cp([pe.x + 34 + k * 14, pe.y + 2, pe.x + 48 + k * 14, pe.y - 1, pe.x + 52 + k * 14, pe.y + 13, pe.x + 36 + k * 14, pe.y + 13]), Color("fbf4e2"), 2)
		if i < 0: fo([-100, y + 40, -90, y - 60, 0, y - 130, 90, y - 150, 140, y - 90, 120, y + 10, 60, y + 96, -30, y + 110], G, 22); dentro(cp([-100, y + 40, -90, y - 60, 0, y - 130, 90, y - 150, 140, y - 90, 120, y + 10, 60, y + 96, -30, y + 110]), cp([60, y - 90, 150, y - 90, 130, y + 20, 60, y + 110, -10, y + 110, 40, y + 10]), Color("e6e0a8"))
	for i in 6: var a := i / 5.0; var p := Vector2(-150 + 190 * a, y - 44 - 82 * a); re([p.x - 22, p.y + 10, p.x + 20, p.y - 4, p.x - 12, p.y - 36], "e8955a", 4)
	fo([60, y - 60, 40, y - 170, 80, y - 220, 140, y - 200, 150, y - 90], G, 14); var J := Vector2(120, y - 190); var ab := .42 * v
	draw_set_transform_matrix(BO * Transform2D(ab, J)); fo([-10, 6, 60, 10, 170, 14, 176, 34, 120, 52, 20, 50, -22, 30], G, 8); for i in 6: re([30 + i * 22, 14, 44 + i * 22, 14, 37 + i * 22, -4], "fffdf6", 1)
	draw_set_transform_matrix(BO * Transform2D(-ab * .5, J)); if v > .1: super.pinta(pl([10, 0, 150, 0, 120, 34 * v, 10, 20 * v]), Color("8a2f3c"))
	fo([-56, 10, -60, -50, -20, -86, 50, -84, 90, -58, 170, -46, 196, -20, 186, 8, 60, 12, -10, 22], G, 15); for i in 7: re([44 + i * 20, 8, 60 + i * 20, 7, 52 + i * 20, 26], "fffdf6", 1)
	super.vulto(bola(Vector2(34, -52), Vector2(19, 20), 28), Color("fffdf6"), 4); draw_circle(Vector2(41, -50), 8, M); fio([8, -84, 34, -78, 58, -62], M, 8); draw_circle(Vector2(170, -32), 5, M)
	draw_set_transform_matrix(BO); var m := Vector2(196, y - 26 + 6 * sin(t * 9)); vulto(fita(Vector2(112, y - 46), Vector2(150, y - 8), m, 17, 13, 11), Color(G), 6)
	draw_set_transform_matrix(BO * Transform2D(-.7, Vector2(1.5, 1.5), 0, m + Vector2(-34, 90))); _objeto("lapis"); draw_set_transform_matrix(BO); vulto(bola(m, Vector2(16, 15), 22), Color(G), 4)
