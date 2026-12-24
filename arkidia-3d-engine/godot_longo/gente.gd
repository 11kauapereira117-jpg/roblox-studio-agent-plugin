extends "res://oficial.gd"
# ELENCO OFICIAL DE CORPO INTEIRO: mesmo traco, proporcao e cor da identidade aprovada. Origem no chao; esqueleto em 3D (frente, alto, lado) projetado conforme "ang".
# ang: 0 de frente, 90 de lado para a direita, -90 para a esquerda, 180 de costas. Os pes nao deslizam: o passo sai da distancia percorrida.
const F0 := {"pele": "f6ead3", "camisa": "138a64", "calca": "4a4e5c", "cabelo": "tufo", "mecha": "202849", "larg": 1.0, "manga": "longa", "pes": ["tenis", "tenis"], "sola": "138a64"}
const E0 := {"ang": 0.0, "hip": 129.0, "incl": 0.0, "gira": 0.0, "pe_e": [0, 0, 21, 0], "pe_d": [0, 0, 21, 0], "mao_e": [8, -32, 45], "mao_d": [8, -32, 45], "am": 1.0, "te": "solta", "td": "solta", "passo": "anda", "cab": [0, 0, 0], "rosto": [0, 3],
	"palp": .8, "sob": [-22, .05, -22, .05], "boca": "reta", "abre": 0.0, "olhos": "normal", "ombro": 0.0, "suor": 0.0, "treme": 0.0, "poeira": 0.0, "por_cima": 0, "segura": "", "segura_e": "", "alvo_e": null, "alvo_d": null, "pega": 1.0, "senta": 0.0, "atras": 0.0, "vida": 1.0}
const D0 := {"modo": "senta", "esp": 1, "alto": 0.0, "pos": [0, -9], "rot": 0.0, "alt": 1.0, "cab": [0, 0, .06], "olhar": [0, 0], "vira": 0.0, "palp": 1.0, "sob": 1.0, "rabo": 0.0, "abana": 0.0, "orelha": 0.0, "patas": [0, 0], "lingua": 0.0, "chinelo": "nao"}
var semente := 0.0; var fig := F0; var bicho := false; var fase := 0.0; var vel := 0.0; var so := 0; var B := Transform2D.IDENTITY; var sn := 0.0; var cs := 1.0
func T(m: Transform2D) -> void: draw_set_transform_matrix(B * m)
func pj(v: Vector3) -> Vector2: return Vector2(v.z * cs + v.x * sn, -v.y + (v.x * cs - v.z * sn) * .15)
func meio(a: Vector3, b: Vector3, l: float, dir: Vector3) -> Vector3:
	var u := b - a; var h := u.length(); var n := (dir - u * dir.dot(u) / maxf(h * h, 1.0)).normalized(); return (a + b) / 2 + n * sqrt(maxf(l * l - h * h / 4, 0))
func vv() -> float: return float(e.get("vida", 1.0)) * (1 - W) * (1 - smoothstep(0, .3, absf(e.gira)))   # vida em repouso: respiracao, peso e olhar
func U() -> Transform2D: var r: float = 1 + .013 * sin((t + semente) * 2.6) * (1 + 1.4 * e.suor); return Transform2D(e.incl * sn, Vector2(2 - r, r * (1 - .20 * absf(e.incl) * absf(cs))), 0, Vector2.ZERO)
func H() -> Transform2D: var k := 1.0 if sn >= 0 else -1.0; return U() * Transform2D(e.cab[2] * (k if absf(sn) > .3 else 1.0) + .022 * sin((t + semente) * 1.3) * vv() + .045 * W * sin(TAU * fase), Vector2(e.cab[0] + 7 * sn + 1.6 * sin((t + semente) * .9) * vv(), -112 + e.cab[1] - 1.3 * sin((t + semente) * 2.6 - .7) * vv() + 2.2 * W * sin(TAU * 2 * fase - .9)))

func passo(i: int) -> Dictionary:                                  # pe, mao e quadril do ciclo de andar ou correr
	var co: bool = e.passo == "corre"; var st := .34 if co else .6; var A := 56.0 if co else 46.0; var ph := fposmod(fase + (.5 if i > 0 else 0.0), 1.0); var r := {}
	if ph < st: var u := ph / st; r.pe = [lerpf(A, -A, u), 0.0, 9.0 if co else 13.0, (-.30 * (1 - smoothstep(0, .2, u))) + (.55 * smoothstep(.7, 1, u))]
	else: var u := (ph - st) / (1 - st); r.pe = [lerpf(-A, A, u * u * (3 - 2 * u)), (66.0 * sin(PI * pow(u, .66)) if co else 25.0 * sin(PI * pow(u, .80))), 9.0 if co else 13.0, lerpf(1.15 if co else .62, -.30, smoothstep(.1, .9, u))]
	var a := sin(TAU * fase + (0.0 if i > 0 else PI)) * (1.02 if co else .52) - (.16 if co else -.04); var b: float = (1.62 + .22 * sin(TAU * fase + (0.0 if i > 0 else PI))) if co else .30 + .22 * maxf(0, sin(TAU * fase + (0.0 if i > 0 else PI))); r.mao = [66 * sin(a) + 66 * sin(a + b), 97 - 66 * cos(a) - 66 * cos(a + b), 38.0 if co else 43.0]
	r.hip = (121.0 + 11 * sin(TAU * 2 * fase - 1.1)) if co else (125.5 + 3.8 * sin(TAU * 2 * fase - .35)); return r
var W := 0.0; var pes := {}; var maos := {}; var hip := 129.0
func mede() -> void:
	sn = sin(deg_to_rad(e.ang)); cs = cos(deg_to_rad(e.ang)); W = clampf(vel / 60.0, 0, 1) if e.passo != "nao" else 0.0; W = W * W * (3 - 2 * W); hip = e.hip
	for i in [-1, 1]:
		var p: Array = e.pe_e if i < 0 else e.pe_d; var m: Array = e.mao_e if i < 0 else e.mao_d; var q := passo(i); var r := []; for k in 4: r.append(lerpf(p[k], q.pe[k], W))
		var w: float = W * e.am; var h := []; for k in 3: h.append(lerpf(m[k], q.mao[k], w))
		pes[i] = r; maos[i] = h; hip = lerpf(hip, q.hip, W * .5) if i < 0 else lerpf(e.hip, q.hip, W)
	var tr: float = e.treme * 1.8; B = Transform2D(e.gira * (1.0 if sn >= 0 else -1.0), Vector2(sin(t * 47) * tr, -hip))
func omb(i: int) -> Vector3: return Vector3(W * (10.0 if e.passo == "corre" else 6.0) * sin(TAU * fase + (0.0 if i > 0 else PI)), 97 + e.ombro + 1.4 * sin((t + semente) * 2.6) * vv(), i * 33 * fig.larg)
func mao3(i: int) -> Vector3: var m: Array = maos[i]; return Vector3(m[0] + 1.8 * sin((t + semente) * 1.1 + i) * vv(), m[1] + 2.0 * sin((t + semente) * 2.6 - .5 + i * .3) * vv(), i * m[2] * (fig.larg if absf(m[2]) > 25 else 1.0))
func pul(i: int) -> Vector2:                                       # mao na tela (ja no espaco do quadril), com alvo do mundo quando existe
	var w := U() * pj(mao3(i)); var al = e.alvo_e if i < 0 else e.alvo_d
	if al != null: w = w.lerp(B.affine_inverse() * (al as Vector2), e.pega)
	var o := U() * pj(omb(i)); return o + (w - o).limit_length(140)
func cotv(i: int) -> Vector2:
	var o := U() * pj(omb(i)); var w := pul(i); var al = e.alvo_e if i < 0 else e.alvo_d
	if al != null or absf(o.distance_to(w) - (pj(omb(i)) - pj(mao3(i))).length()) > 12: var l := (-1.0 if sn < 0 else 1.0) if absf(sn) > .3 else -float(i); return dobra(o, w, 71, l)
	var c := U() * pj(meio(omb(i), mao3(i), 71, Vector3(-1.0, -.25, i * .75))); return c

func _draw() -> void:
	if bicho: _draw_cao(); return
	mede(); var perto := -1 if sn > 0 else 1; var lado := absf(sn) > .35; var tras := cs < -.5
	if so != 0: _membro(so); T(Transform2D.IDENTITY); return
	if e.poeira > .02:
		draw_set_transform_matrix(Transform2D.IDENTITY)
		for i in 7: var a: float = e.poeira; var u := 1 - a; draw_circle(Vector2((i - 3) * (18 + 34 * u) - sn * 40 * u, -8 - (i % 3) * 12 * u - 8), (6 + (i * 5) % 9) * (.5 + u), Color(.93, .87, .76, .55 * a))
	if lado and e.atras < .5:
		if e.por_cima != -perto: _membro(-perto)
	elif tras or e.atras > .5: _membro(-1); _membro(1)
	for i in ([-perto, perto] if lado else [1, -1]): _perna3(i)
	_tronco(tras)
	_cabeca3(tras)
	if lado and e.atras < .5:
		if e.por_cima != perto: _membro(perto)
	elif not tras and e.atras < .5:
		for i in [1, -1]: if e.por_cima != i: _membro(i)
	draw_set_transform_matrix(Transform2D.IDENTITY)

func _tronco(tras: bool) -> void:
	T(U()); var k: float = lerpf(1.0, .80, absf(sn)) * fig.larg; var MC := Color(fig.camisa); var q := cp([-34 * k, -114, 0, -119, 34 * k, -114, 43 * k, -92, 43 * k, -40, 43 * k, -4, 0, 5, -43 * k, -4, -43 * k, -40, -43 * k, -92]); var de := sn * 15
	if fig.manga == "curta":
		q = cp([-36 * k, -112, 0, -115, 36 * k, -112, 45 * k, -88, 49 * k, -40, 45 * k, -2, 0, 7, -45 * k, -2, -49 * k, -40, -45 * k, -88]); vulto(q, MC, 13); fio([-20 * k + de, -113, de, -98 if not tras else -106, 20 * k + de, -113], Color(fig.pele), 9); fio([-24 * k + de, -112, de, -94 if not tras else -102, 24 * k + de, -112], Color(M, .8), 1.8)
		if not tras: fio([-13 + de, -26, de, -22, 14 + de, -27], Color(M, .30), 1.6); fio([-30 * k, -8, 0, -1, 30 * k, -8], Color(M, .45), 1.6)
		return
	vulto(cp([-50 * k - de * .5, -112, -36 * k - de * .5, -132, 36 * k - de * .5, -132, 50 * k - de * .5, -112, 40 * k, -92, -40 * k, -92]), MC.darkened(.10), 8); vulto(q, MC, 13); fio([-41 * k, -11, 0, -4, 41 * k, -11], Color(M, .8), 1.7)
	if tras: vulto(cp([-40 * k, -120, 0, -126, 40 * k, -120, 34 * k, -84, 0, -66, -34 * k, -84]), MC.lightened(.05), 8); return
	var z := lerpf(1.0, .72, absf(sn)); fio([-25 * z + de, -13, -17 * z + de, -38, 19 * z + de, -38, 27 * z + de, -13], Color(M, .8), 1.7)
	vulto(cp([-39 * k + de * .4, -118, -14 * z + de, -108, de, -98, 16 * z + de, -108, 40 * k + de * .4, -118, 36 * k + de * .4, -104, 10 * z + de, -90, -10 * z + de, -90, -36 * k + de * .4, -104], 7), MC.lightened(.05), 5)
	for i in [-1, 1]:
		var b: float = sin(t * 5 + i) * 1.2 - e.incl * 14 * sn + W * sin(TAU * 2 * fase) * 3
		for w in [[M, 4.8], [Color("f3e6c8"), 2.8]]: fio([i * 9 * z + de, -95, i * 12 * z + de + b * .5, -83, i * 9 * z + de + b, -72], w[0], w[1])

func _perna3(i: int) -> void:
	T(Transform2D.IDENTITY); var p: Array = pes[i]; var h3 := Vector3(0, -9, i * 19 * fig.larg); var a3 := Vector3(p[0], p[1] + 15 - hip, i * p[2] * fig.larg); var gi := absf(e.gira) > .01
	var h := pj(h3); var a := pj(a3); var k := pj(meio(h3, a3, 54.5, Vector3(1, .12, i * .22)).lerp(Vector3(46, -1, i * 42), e.senta)); var K: float = fig.larg; var c := Color(fig.calca); var curta: bool = fig.manga == "curta"
	if curta:
		vulto(fita(h.lerp(k, .7), k.lerp(a, .15), a, 14, 13.5, 10.5), Color(fig.pele), 7); vulto(fita(h, h.lerp(k, .55) + Vector2(0, .1), k.lerp(a, .10), 18.5 * K, 18 * K, 17.5 * K), c, 9)
	else:
		vulto(fita(h, k, a + Vector2(0, -2), 18.4, lerpf(16.0, 18.4, e.senta), 13.6), c, 9); var v := (a - h).normalized(); var n := Vector2(-v.y, v.x); fio([k.x - n.x * 10, k.y - n.y * 10, k.x + v.x * 3, k.y + v.y * 3, k.x + n.x * 7, k.y + n.y * 7], Color(M, .45), 1.4)
	var s := absf(sn); var ld := 1.0 if (sn > .2 or (s <= .2 and i > 0)) else -1.0; T(Transform2D(p[3] * ld * maxf(s, .25), a) * Transform2D(0, Vector2(ld, 1), 0, Vector2.ZERO)); var tp: String = fig.pes[0 if i < 0 else 1]; var toe := lerpf(22, 36, s); var cal := lerpf(20, 17, s)
	if tp == "tenis":
		vulto(cp([-13, -13, 0, -16, 12, -13, lerpf(18, 21, s), -5, toe - 3, 2, toe, 10, toe - 6, 15, -cal + 6, 15, -cal, 10, -cal + 2, -2]), Color("f1ece2"), 6); fio([-cal + 3, 11.5, 4, 12.5, toe - 3, 11.5], Color(fig.sola), 4.6); fio([-cal + 1, 8, 4, 8.6, toe - 1, 8], M, 1.5)
		for z in 2: fio([lerpf(-6, 5, s) + z * 5 * s, -9 + z * 6, lerpf(8, 16, s) + z * 5 * s, -9 + z * 5], M, 1.8)
		fio([-13, -13, 0, -11, 13, -13], M, 1.6)
	else:
		if tp == "chinelo": vulto(cp([-cal - 2, 9, 0, 8, toe + 2, 9, toe + 1, 16, 0, 16.5, -cal - 2, 16]), AZ, 3)
		var y := -3.0 if tp == "chinelo" else 0.0; vulto(cp([-10, -13, 0, -14, 11, -12, 18, -3 + y, toe - 5, 3 + y, toe - 1, 9 + y, toe - 7, 14 + y, -cal + 6, 14 + y, -cal + 1, 8 + y, -cal + 3, -2]), Color(fig.pele), 5)
		for z in 4: var x: float = (toe - 13 + z * 4.2) if s > .5 else (-11.0 + z * 8.5); fio([x, 8 + y, x + .6, 13 + y], Color(M, .8), 1.5)
		if tp == "chinelo": for w in [[M, 6.6], [AZ, 4.4]]: fio([-6, 11, 3, 0, toe - 13, 5], w[0], w[1])

func _membro(i: int) -> void:
	T(Transform2D.IDENTITY); var o := U() * pj(omb(i)); var w := pul(i); var j := cotv(i); var v := (w - j).normalized(); var MC := Color(fig.camisa); var x: String = e.te if i < 0 else e.td
	if fig.manga == "curta": vulto(fita(o, j, w, 17.5, 16.0, 12.5), Color(fig.pele), 8); vulto(fita(o + Vector2(0, -1), o.lerp(j, .3), o.lerp(j, .55), 21, 20.5, 20), MC, 7)
	else:
		if (j - o).normalized().dot((w - j).normalized()) < -.35:       # braco muito dobrado: antebraco por cima do braco, cotovelo redondo
			vulto(fita(o, o.lerp(j, .5), j, 18.5, 18.0, 17.0), MC, 9); vulto(bola(j, Vector2(16.5, 16.5), 28), MC, 5); vulto(fita(j, j.lerp(w, .5), w, 16.5, 15.8, 14.6), MC, 7); draw_circle(j, 13.0, MC)
		else: vulto(fita(o, j, w, 18.5, 17.2, 14.6), MC, 9)
		vulto(fita(w - v * 7, w - v * 2, w + v * 3, 15.4, 15.4, 15.2), MC.darkened(.07), 5); var n := Vector2(-v.y, v.x); var c := j + (w - j) * .12; fio([c.x - n.x * 8, c.y - n.y * 8, c.x + v.x * 4, c.y + v.y * 4, c.x + n.x * 5, c.y + n.y * 5], Color(M, .45), 1.4)
	if e.segura == "chinelo" and i > 0: draw_set_transform_matrix(Transform2D.IDENTITY); _chinelo(B * (w + v * 20), (B.basis_xform(v)).rotated(-1.2), .9, 0)
	var g := 1.0 if v.x >= 0 else -1.0; var P := Color(fig.pele); if absf(v.x) < .5: g = float(-i) if absf(sn) < .35 else signf(sn)
	T(Transform2D(v.angle(), w) * Transform2D(0, Vector2(1, g), 0, Vector2.ZERO) * Transform2D(0, Vector2.ONE * (1.12 if fig.larg > 1.1 else 1.0), 0, Vector2.ZERO))
	if x == "punho" or x == "solta":
		var ab := 4.0 if x == "solta" else 0.0; vulto(bola(Vector2(15, 0), Vector2(12.5 + ab * .5, 13.5), 28), P, 4)
		for k in 3: vulto(fita(Vector2(15 + ab, -9 + k * 9.0), Vector2(20 + ab * 1.4, -9.5 + k * 9.0), Vector2(25 + ab * 1.8 - absf(k - 1) * 1.5, -8 + k * 8.2), 4.9, 5.1, 4.8), P, 3)
		vulto(fita(Vector2(9, -11), Vector2(14, -14), Vector2(20 + ab, -13), 5.2, 5.0, 4.6), P, 3)
	else:
		for k in 3: var ap: bool = x == "aponta" and k > 0; vulto(fita(Vector2(17, -7.5 + k * 7.5), Vector2(25, -9 + k * 9.0), Vector2((24 if ap else 35 + (3 if k == 1 else 0)), -11 + k * 11.0 if not ap else -5 + k * 8.0), 5.0, 5.1, 4.7), P, 3)
		vulto(bola(Vector2(13, 0), Vector2(12.5, 13), 28), P, 4); vulto(fita(Vector2(9, -8), Vector2(13, -16), Vector2(19, -22), 5.2, 5.0, 4.6), P, 3)
	T(Transform2D.IDENTITY)

func _cabeca3(tras: bool) -> void:
	T(H()); var o := Vector2(0, -52); var MX := Color(fig.mecha); var s := absf(sn); var ld := 1.0 if sn >= 0 else -1.0; var gz := Vector2.ZERO if vv() < .5 else Vector2([0, 0, 3.0, 0, -2.6, 0, 1.6][int(floorf((t + semente) / .85)) % 7], [0, .8, 0, 0, -.8, 0, 0][int(floorf((t + semente) / .85)) % 7]); var f := o + V(e.rosto) + gz + Vector2(33 * sn, 0); var P := Color(fig.pele)
	if fig.cabelo == "viz" and not tras: vulto(bola(o + Vector2(-ld * 56 * s, 6) if s > .35 else o + Vector2(0, 6), Vector2(11 if s > .35 else 66, 13), 30), P, 4)
	vulto(bola(o, Vector2(60, 59), 72), P, 15); var g: float = sin(t * 3.3) * .8 - e.incl * 10 * ld - W * 6 * ld
	if fig.cabelo == "tufo": vulto(cp([20, -107, 2, -103, -16, -106, -30, -113, -36 + g, -124, -27, -120, -18, -120, -25 + g, -129, -22 + g * 2, -138, -13, -129, 2, -127, 16, -121], 8), MX, 4); fio([-20, -115, -6, -117, 8, -114], Color("5563a0"), 2)
	elif fig.cabelo == "viz":                                      # vizinho: careca com cabelo so nos lados
		for i in [-1, 1]:
			if s > .35 and i == int(ld): continue
			var x: float = i * 52.0; vulto(cp([x + i * 3, -92, x + i * 13, -74, x + i * 11, -50, x + i * 1, -40, x - i * 5, -54, x - i * 4, -78]), MX, 4)
		fio([-14 - 8 * ld, -99, -2 - 8 * ld, -103, 12 - 8 * ld, -101], Color(1, 1, 1, .5), 3)
	if tras: return
	var ab: float = e.abre; var pis: float = 0.0 if (fmod(t + .55 + semente, 2.7) < .10 or fmod(t + .30 + semente, 8.1) < .09) and e.palp > .3 else e.palp; var perto := 1 if f.x <= 0 else -1; var es := 19.0 * (1 - .30 * s)
	for i in [-1, 1]:
		var c := f + Vector2(es * i, 0); var w := 9.2 if i == perto else 7.6; var h := 14.5
		if e.olhos == "feliz": fio([c.x - w - 2, c.y + 5, c.x - w * .5, c.y - 3, c.x, c.y - 6, c.x + w * .5, c.y - 3, c.x + w + 2, c.y + 5], M, 4.2); continue
		if e.olhos == "medo":                                       # olho branco arregalado, pupila pequena tremendo
			vulto(bola(c, Vector2(w + 5.5, h + 3.5), 36), Color("fffaf0"), 3); draw_circle(c + Vector2(sn * 3 + sin(t * 39 + i) * .9, 1 + cos(t * 33) * .7), 4.6, M); continue
		if pis > .9: w *= 1.0 + (pis - .9) * 1.5; h *= 1.0 + (pis - .9) * 1.5
		if pis < .12: fio([c.x - w - 3, c.y + 2, c.x, c.y + 6, c.x + w + 3, c.y + 2], M, 3.8); continue
		var y := c.y + 1 + h - pis * 2 * h if pis < .9 else c.y - 90; var ol := bola(c + Vector2(1.5 * signf(f.x), 1), Vector2(w, h), 34)
		dentro(ol, pl([c.x - 40, y, c.x + 40, y, c.x + 40, y + 200, c.x - 40, y + 200]), M)
		if pis < .9: linha(pl([c.x - w - 5, y, c.x + w + 4, y]), M, 3.8)
		draw_circle(Vector2(c.x + 4 * signf(f.x + .01), maxf(y + 5.9, c.y - 5)), 2.2 if pis < .9 else 3.3, Color("fff8ea"))
	var gr := 7.6 if fig.cabelo == "viz" else 5.2
	for i in [-1, 1]:
		var y: float = f.y + e.sob[0 if i < 0 else 2] - (4 if e.olhos == "medo" else 0); var a: float = e.sob[1 if i < 0 else 3] * i; var c := Vector2(f.x + (es + .5) * i, y); var v := Vector2(cos(a), sin(a)) * 11.5; var arco := 5.0 if i > 0 else 2.5; fio([c.x - v.x, c.y - v.y + arco * .4, c.x - 1, c.y - arco * .6, c.x + v.x, c.y + v.y + arco * .4], M if gr < 6 else MX, gr)
	var b := f + Vector2(sn * 3, 26); var z := -ld if absf(f.x) > 1 else 1.0
	if fig.cabelo == "viz": b.y += 3
	match e.boca:
		"deboche": fio([b.x - 9 * z, b.y + 1, b.x - 1 * z, b.y + 2.5, b.x + 6 * z, b.y - 1, b.x + 9 * z, b.y - 5.5], M, 3.6); fio([b.x + 7 * z, b.y - 8, b.x + 11.5 * z, b.y - 5], M, 2.2)
		"reta": fio([b.x - 8, b.y, b.x + 8, b.y - .5], M, 3.6)
		"brava": fio([b.x - 10, b.y + 3, b.x, b.y - 2, b.x + 10, b.y + 3], M, 3.8)
		"sorriso": fio([b.x - 9, b.y - 3, b.x, b.y + 2, b.x + 9, b.y - 3], M, 3.6)
		"tensa": fio([b.x - 10, b.y + 1, b.x - 5, b.y - 2, b.x, b.y + 1.5, b.x + 5, b.y - 2, b.x + 10, b.y + 1], M, 3.6)
		"bico": pinta(bola(b, Vector2(3.6, 4), 20), M); fio([b.x + 7, b.y - 3, b.x + 9, b.y, b.x + 7, b.y + 3], M, 1.6)
		"o": pinta(bola(b + Vector2(0, 1), Vector2(6, 8), 28), M)
		"dentes": var q := cp([b.x - 13, b.y - 4, b.x, b.y - 6, b.x + 13, b.y - 4, b.x + 12, b.y + 7, b.x, b.y + 9, b.x - 12, b.y + 7]); vulto(q, Color("fffaf0"), 2); fio([b.x - 12, b.y + 1.5, b.x, b.y + 2, b.x + 12, b.y + 1.5], M, 1.7); for k in 3: fio([b.x - 6 + k * 6, b.y - 5, b.x - 6 + k * 6, b.y + 8], M, 1.4)
		"feliz": var q := cp([b.x - 15, b.y - 5, b.x, b.y - 3, b.x + 15, b.y - 5, b.x + 10, b.y + 8, b.x, b.y + 13, b.x - 10, b.y + 8]); pinta(q, M); dentro(q, bola(b + Vector2(0, 14), Vector2(9, 8), 24), Color("d9675c")); dentro(q, pl([b.x - 20, b.y - 12, b.x + 20, b.y - 12, b.x + 20, b.y - .5, b.x - 20, b.y - .5]), Color("fffaf0"))
		"grito": var q := bola(b + Vector2(0, 2 + ab * 2), Vector2(9.5, 5 + 8 * ab), 30); pinta(q, M); dentro(q, bola(b + Vector2(0, 11 + 9 * ab), Vector2(8, 8), 24), Color("d9675c"))
	if fig.cabelo == "viz": vulto(cp([b.x - 22, b.y - 3, b.x - 15, b.y - 13, b.x, b.y - 11, b.x + 15, b.y - 13, b.x + 22, b.y - 3, b.x + 11, b.y - 5, b.x, b.y - 4, b.x - 11, b.y - 5]), MX, 3)
	if e.suor > .05: for i in 3: var u := fposmod(t * .9 + i * .37, 1.0); var c := o + Vector2([-50, 46, 57][i] if s < .35 else -ld * [40.0, 56.0, 50.0][i], -26 + u * 34 + i * 5); var r: float = 4.2 * e.suor * (1 - u * .4); vulto(cp([c.x, c.y - r * 2.1, c.x + r, c.y, c.x, c.y + r, c.x - r, c.y]), Color("a9dcf0"), 1)
	T(Transform2D.IDENTITY)

# --- caramelo de quatro patas ---
func C() -> Transform2D: return super() if d.get("modo", "senta") == "senta" else Transform2D(d.rot + .09 * sin(TAU * fase) * W, Vector2(0, -66 + 7 * sin(TAU * fase + 1.2) * W))
func K() -> Transform2D: return super() if d.get("modo", "senta") == "senta" else C() * Transform2D(d.cab[2] - .06 * sin(TAU * fase) * W, Vector2(54 + d.cab[0], -18 + d.cab[1]))
func _raiz() -> Vector2: return super() if d.get("modo", "senta") == "senta" else C() * Vector2(-50, -10)
func _draw_cao() -> void:
	W = clampf(vel / 60.0, 0, 1)
	_rabo()
	if d.modo == "senta": _cao(); return
	var co := vel > 330; var ord := [[1, 1], [1, -1], [0, 0], [-1, -1], [-1, 1]]
	for q in [[-1, 1], [1, 1], [0, 0], [-1, -1], [1, -1]]:            # traseira e dianteira de tras, corpo, e as da frente
		if q[0] == 0: _corpo4(); continue
		var ph := fposmod(fase + (.5 if q[0] > 0 else 0.0) + (.09 if q[1] > 0 else 0.0), 1.0) if co else fposmod(fase + (.5 if q[0] * q[1] > 0 else 0.0), 1.0); var st := .36 if co else .6; var A := 36.0 if co else 24.0; var pe := Vector2.ZERO
		if ph < st: pe.x = lerpf(A, -A, ph / st)
		else: var u := (ph - st) / (1 - st); pe = Vector2(lerpf(-A, A, u * u * (3 - 2 * u)), -(26 if co else 12) * sin(PI * u))
		var o := C() * Vector2(q[0] * 37, 8); var f := Vector2(q[0] * 39 + q[1] * 4 + pe.x * W, -9 + pe.y * W); var j := dobra(o, f, 30, 1.0 if q[0] < 0 else -1.0) if q[0] < 0 else dobra(o, f, 30, 1.0)
		var c := CA if q[1] < 0 else CA.darkened(.13); draw_set_transform_matrix(Transform2D.IDENTITY); vulto(fita(o, j, f, 14.5 if q[0] < 0 else 11.5, 9.5, 7.5), c, 5); pelos_fita(o, j, f, 9, 18, 30 + q[0]); vulto(cp([f.x - 9, f.y - 5, f.x, f.y - 8, f.x + 10, f.y - 5, f.x + 16, f.y + 3, f.x + 12, f.y + 9, f.x - 8, f.y + 9, f.x - 11, f.y + 2]), CR.darkened(0.0 if q[1] < 0 else .1), 4)
	_cao_cabeca()

func _corpo4() -> void:
	draw_set_transform_matrix(C()); var q := cp([-56, -14, -40, -27, 0, -24, 38, -30, 56, -18, 57, 6, 42, 20, 0, 17, -34, 18, -54, 8]); vulto(q, CA, 11); pelos(q, 260, 41, CE, Vector2(-1, .1)); pelos(q, 120, 42, Color("eab978"), Vector2(-1, .1)); var ba := cp([62, -8, 48, 4, 36, 10, 0, 9, -30, 12, -30, 26, 40, 28, 64, 14]); dentro(q, ba, CR)
	vulto(cp([36, -34, 52, -30, 68, -14, 66, -4, 50, -16, 36, -24]), Color("e8b93e"), 4)
