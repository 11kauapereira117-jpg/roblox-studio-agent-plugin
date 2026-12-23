extends Node2D
# Palco 2D: le tempo.json (planos medidos na voz) e dirige pose, camera, luz e efeitos quadro a quadro. Sem relogio: o mesmo quadro sai sempre igual.
var A = {"tempo": "", "saida": "", "fonte": "", "inicio": "0", "fim": "0", "passo": "1"}
const FPS := 24.0
const BAT := 60.0 / 124.0
var P = []; var f = 0; var fim = 0; var cam = {}; var leo: Node2D; var mon: Node2D; var luzes: Node2D; var fx: Node2D
var tremores = []; var dan = 0.0; var t = 0.0; var pl = {}; var u = 0.0; var lt = 0.0; var passos = {}
const LAY := [["ceu", .06], ["longe", .2], ["meio", .45], ["avenida", .72], ["monstro", .72], ["perto", .9], ["chao", 1.0], ["leo", 1.0], ["luz", 1.0], ["frente", 1.45]]

func _ready() -> void:
	var v = OS.get_cmdline_user_args()
	for i in range(0, v.size() - 1, 2): A[v[i].trim_prefix("--")] = v[i + 1]
	var T = JSON.parse_string(FileAccess.get_file_as_string(A.tempo))
	P = T.planos; f = int(A.inicio); fim = int(A.fim) if int(A.fim) > 0 else int(T.total)
	var ft = FontFile.new(); ft.load_dynamic_font(A.fonte)
	for l in LAY:
		var n: Node2D
		match l[0]:
			"monstro": n = preload("res://monstro.gd").new(); mon = n; n.luz = Color("8ff0ff")
			"leo": n = preload("res://leo.gd").new(); leo = n
			"luz": n = Node2D.new(); luzes = n; n.draw.connect(_luz)
			_: n = preload("res://rua.gd").new(); n.camada = l[0]; n.fonte = ft
		n.name = l[0]; add_child(n); cam[l[0]] = l[1]
	var m = CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; luzes.material = m
	fx = Node2D.new(); add_child(fx); fx.draw.connect(_fx)
	var r = ColorRect.new(); r.size = Vector2(1080, 1920); r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh = Shader.new(); sh.code = "shader_type canvas_item; uniform sampler2D tela: hint_screen_texture, filter_linear; uniform float clarao=0.; uniform float dano=0.; void fragment(){ vec2 d=UV-.5; vec3 c=vec3(texture(tela,SCREEN_UV+d*dano).r,texture(tela,SCREEN_UV).g,texture(tela,SCREEN_UV-d*dano).b); c=mix(c,c*c*(3.-2.*c),.30); c*=1.-dot(d,d)*.62; c+=clarao*vec3(.85,.95,1.); COLOR=vec4(c,1.);}"
	var sm = ShaderMaterial.new(); sm.shader = sh; r.material = sm; r.name = "pos"; add_child(r)
	tremores = [.12, _ini("a") + 1.0, _ini("a") + 1.9, _ini("c") + .04, _ini("c") + .42]
	_quadro()

func _ini(id: String) -> float:
	for q in P: if q.id == id: return q.inicio
	return 0.0

func _process(_d) -> void:
	f += int(A.passo)
	if f >= fim:
		if A.saida != "": FileAccess.open(A.saida, FileAccess.WRITE).store_string(JSON.stringify(passos))
		get_tree().quit(); return
	_quadro()

func mola(x: float, k := 9.0, z := 5.0) -> float:            # chega, passa um pouco e assenta
	return 0.0 if x <= 0 else 1.0 - exp(-z * x) * cos(k * x)
func sv(x: float) -> float: x = clampf(x, 0, 1); return x * x * (3 - 2 * x)

func _quadro() -> void:
	t = f / FPS
	for q in P:
		if t >= q.inicio - .001: pl = q
	lt = t - pl.inicio; u = lt / (pl.quadros / FPS)
	dan = (t - _ini("d") + .35) / BAT
	_monstro(); _leo(); _camera()
	for n in [leo, mon, luzes, fx]: n.queue_redraw()

func mistura(a, b, k: float):
	if a is Array:
		var r = []
		for i in a.size(): r.append(mistura(a[i], b[i], k))
		return r
	return lerpf(a, b, k)

# poses de danca: [braco esquerdo, braco direito] = [ombro, cotovelo, mao aberta]; tronco, cabeca, quadril lateral
const DANCA := [[[1.0, 1.75, .2], [2.62, .22, .3], .13, -.12, 70.0], [[2.62, .22, .3], [1.0, 1.75, .2], -.13, .12, -70.0],
	[[2.0, 1.0, 1.0], [2.0, 1.0, 1.0], .10, .10, 55.0], [[2.35, .7, 1.0], [2.35, .7, 1.0], -.10, -.10, -55.0]]

func _danca(b: float) -> Array:
	var i = int(floor(b)); var k = mola((b - i) * BAT, 13, 11)
	var ordem = [0, 1, 0, 1, 2, 3, 2, 3]
	return mistura(DANCA[ordem[posmod(i - 1, 8)]], DANCA[ordem[posmod(i, 8)]], k)

func _monstro() -> void:
	var e = {"vento": sin(t * 1.7) * .8, "cauda": sin(t * 2.0), "atras": [false, false], "olhar": Vector2(0, .55), "olho": .85, "sobr": [0.0, .8], "boca": [0.0, -.5]}
	var dance: bool = pl.id in ["d", "e", "f"]
	if dance:
		var b = maxf(dan, 0.0); var z = _danca(b); var fr: float = b - floorf(b)
		var salto = absf(sin(PI * b)); var lado = -1.0 if int(floor(b)) % 2 == 0 else 1.0
		e.quadril = Vector2(z[4], -318 + 34 * (1 - salto) - 12 * salto)
		e.coluna = [-z[2] * 1.3, z[2]]; e.cabeca = z[3] + .05 * sin(TAU * b); e.bracos = [z[0], z[1]]
		var sob = sin(PI * fr) * 74
		e.pes = [Vector2(-165, -(sob if lado < 0 else 0.0)), Vector2(165, -(sob if lado > 0 else 0.0))]
		e.vento = -cos(PI * b) * 1.5; e.cauda = sin(PI * b) * 1.4
		var fechado = int(floor(b / 2)) % 2 == 0
		e.olho = .05 if fechado and pl.id == "d" else 1.0; e.olhar = Vector2(-.3 if pl.id != "f" else -.5, .5)
		e.sobr = [.7 + .3 * salto, -.55]; e.boca = [.45 + .5 * salto, .95]
	else:
		var c: bool = pl.id == "c"; var x: float = lt if c else 0.0
		var sb = sv((x - .05) / .37) if c else 1.0
		e.quadril = Vector2(-26 + 26 * sb, -300 + 10 * sin(t * 2.4) + (26 * exp(-7 * maxf(x - .42, 0)) if x > .42 else 0.0))
		e.pes = [Vector2(-165, 0), Vector2(165, -110 * sin(PI * sv(x / .42)) if c and x < .42 else 0.0)]
		var ru = sv((x - .30) / .25) * (1 - sv((x - 1.05) / .2)) if c else 0.0
		e.coluna = [.03, -.05 + .10 * (1 - ru)]; e.cabeca = .02 + ru * .05 * sin(t * 60) - .03
		var ar = .42 + .75 * ru + .04 * sin(t * 2.4)
		e.bracos = [[ar, .35 + .5 * ru, .3 + .7 * ru], [ar, .35 + .5 * ru, .3 + .7 * ru]]
		e.boca = [ru * 1.15, -.6]; e.olho = .9 if not (c and x > 1.3 and x < 1.42) else 0.0; e.sobr = [.1, .95]
		if c and x > 1.2: e.sobr = [.5, .1]; e.boca = [0.0, .3]
	mon.e = e

func _leo() -> void:
	var e = {"lado": 1.0, "inclina": .03, "cabeca": 0.0, "vento": sin(t * 2.1) * 1.4, "aba": 0.0, "olho": 1.0, "olhar": Vector2(.4, 0), "iris": 9.0, "sobr": [0.0, 0.0, 0.0], "boca": [0.0, .3, 1.0], "suor": 0.0,
		"braco_t": [-.1, .25, .3], "braco_f": [.1, .25, .3]}
	var resp = sin(t * 2.6) * 1.8
	var pis = fposmod(t + .9, 2.6); if pis < .13: e.olho = .05
	const L := 104.0; const DU := .62
	var tp = 1.62                                           # anda, sente o tremor e trava
	var s = -L * 2.78 + 178.0 * (t if t < tp - .3 else tp - .3 + .15 * (1 - pow(1 - clampf((t - tp + .3) / .3, 0, 1), 2)))
	var x = s; var pes = []; var pts = []
	for i in 2:
		var ph = s / (2 * L) + i * .5; var n = floorf(ph); var fr = ph - n
		var xn = (n + DU / 2 - i * .5) * 2 * L
		if fr < DU: pes.append(Vector2(xn, 0)); pts.append(sv((fr - DU + .16) / .16) * .5 if t < tp else 0.0)
		else:
			var k = (fr - DU) / (1 - DU); pes.append(Vector2(xn + 2 * L * sv(k), -30 * sin(PI * k))); pts.append(lerpf(.5, -.28, k) if t < tp else 0.0)
	if t >= tp: for i in 2: pes[i].y = 0.0
	var ph = s / (2 * L) * TAU
	if pl.id == "a" and t < tp:
		e.quadril = Vector2(x, -156 + 5 * cos(2 * ph)); e.inclina = .06
		e.braco_f = [-.55 * cos(ph - .75), .45, .2]; e.braco_t = [.55 * cos(ph - .75), .45, .2]; e.aba = -7 - 4 * sin(2 * ph); e.cabeca = -.02 + .02 * cos(2 * ph); e.boca = [0.0, .7, .8]; e.vento -= 2
		for i in 2: if pes[i].y == 0 and int(f) > 0: _pisou(i, pes[i].x)
	else:
		var k = mola(t - tp, 12, 7)
		e.quadril = Vector2(x, -150 + resp - 6 * (1 - k)); e.inclina = -.05 * k
		e.braco_f = [.35 * k, .5 + .5 * k, 1.0]; e.braco_t = [-.35 * k, .4 + .4 * k, 1.0]
		e.cabeca = .02 - .10 * sv((t - tp - .25) / .3); e.olhar = Vector2(.5, lerpf(.6, -.8, sv((t - tp - .2) / .25))); e.iris = 7.0
		e.sobr = [1.0, -.5, 0.0]; e.boca = [.25, -.2, .8]; e.aba = 9 * exp(-5 * (t - tp)) * cos(9 * (t - tp))
	if pl.id == "b":
		var tr = sin(t * 47) * .9
		e.quadril.x += tr; e.cabeca = -.13 - .05 * u; e.olhar = Vector2(.35, -.95); e.iris = lerpf(8, 5.2, sv(u * 2)); e.olho = 1.12 if not (lt > .95 and lt < 1.07) else .05
		e.sobr = [1.7, -1.0, 0.0]; e.boca = [.35 + .5 * sv((lt - .5) / .3), -.4, .85]; e.suor = .1 + fposmod(lt * .7, 1.0)
		e.braco_f = [.75, 1.75 + .02 * sin(t * 40), .9]; e.braco_t = [.6, 1.7, .9]; e.vento = 3 + sin(t * 9) * 2
	elif pl.id in ["c", "d"]:
		e.cabeca = -.12; e.olhar = Vector2(.4, -.9); e.boca = [.6, -.2, .8]; e.sobr = [1.5, -.8, 0.0]
		if pl.id == "d":
			var q = sv((lt - 1.0) / .3); e.braco_f = mistura([.75, 1.6, .9], [.12, .25, .3], q); e.braco_t = mistura([.6, 1.5, .9], [-.1, .2, .3], q); e.inclina = -.05 + .05 * q
	elif pl.id == "e":
		e.inclina = .02; e.cabeca = .03; e.olho = .55 if not (lt > .2 and lt < .32) else .05; e.olhar = Vector2(lerpf(.9, -.1, sv((lt - .34) / .1)), lerpf(-.6, .05, sv((lt - .34) / .1))); e.iris = 9.5
		e.sobr = [-.2, .1, 1.5 * mola(lt - .42, 14, 10)]; e.boca = [0.0, -.35, .75]; e.braco_f = [.1, .2, .3]; e.braco_t = [-.1, .2, .3]
	elif pl.id == "f":
		var z = _danca(dan); var sl = absf(sin(PI * dan))
		e.quadril = Vector2(x + z[4] * .22, -150 + 9 * (1 - sl)); e.inclina = z[2] * .9; e.cabeca = -z[2] * 1.1
		e.braco_t = z[0].duplicate(); e.braco_f = z[1].duplicate(); e.braco_t[0] = -z[0][0]; e.braco_t[1] = -z[0][1]
		e.olho = .05 if int(dan) % 2 == 0 else 1.0; e.olhar = Vector2(.2, 0); e.sobr = [.9, -.2, 0.0]; e.boca = [.75, 1.0, 1.15]; e.aba = -z[4] * .16; e.vento = cos(PI * dan) * 4
	e.pes = pes; e.ponta = pts; leo.e = e

func _pisou(i: int, x: float) -> void:
	var k = str(i) + ":" + str(int(round(x)))
	if not passos.has(pl.id): passos[pl.id] = {}
	if not passos[pl.id].has(k): passos[pl.id][k] = int(round(lt * FPS))

func _camera() -> void:
	var c = Vector2.ZERO; var z = 1.0; var lx: float = leo.e.quadril.x
	match pl.id:
		"a": c = Vector2(lerpf(lx + 70, lx + 25, sv(u)), lerpf(-470, -300, sv(u * 1.1))); z = lerpf(.80, 1.02, sv(u))
		"b": c = Vector2(lx + 10, lerpf(-268, -300, sv(u))); z = lerpf(1.75, 2.35, sv(u))
		"c": var k = sv((lt - .12) / .62); c = Vector2(lerpf(-60, 10, k), lerpf(-180, -820, k)); z = lerpf(1.0, .86, k) * (1 + .10 * sv((lt - .35) / .9))
		"d": var k = mola(lt, 5, 6); c = Vector2(-10, lerpf(-640, -455, k)); z = lerpf(.72, .53, k) * (1 + .10 * sv((lt - .7) / 1.5))
		"e": c = Vector2(lx + 4, -304); z = 2.05 + .22 * sv((lt - .38) / .12)
		"f": c = Vector2(lx * .55, lerpf(-430, -400, u)); z = lerpf(.70, .62, sv(u))
	if pl.id in ["d", "f"]: z *= 1 + .022 * exp(-9 * (dan - floor(dan)) * BAT)
	var am = 0.0
	for q in tremores: if t >= q: am += exp(-5.5 * (t - q)) * (13.0 if q < _ini("c") else 26.0)
	if pl.id == "c": am += 7 * sv((lt - .3) / .2) * (1 - sv((lt - 1.0) / .2))
	c += Vector2(sin(t * 71) + .5 * sin(t * 113), cos(t * 83) + .5 * sin(t * 97)) * am / z * .5
	for l in LAY:
		var k: float = l[1]; var n: Node2D = get_node(l[0]); var kv = 1 - (1 - k) * .45
		var zz = pow(z, .35 + .65 * minf(k, 1.0)) if k < .5 else z
		n.transform = Transform2D(0, Vector2(zz, zz) * (1.74 if l[0] == "monstro" else 2.0), 0, Vector2(540, 960) - Vector2(c.x * k, c.y * kv) * zz * 2 + (Vector2(60, 0) if l[0] == "monstro" else Vector2.ZERO) * zz)
	mon.visible = pl.id != "a" and pl.id != "b"
	fx.transform = leo.transform
	var tom = Color.WHITE
	if pl.id == "b": tom = Color.WHITE.lerp(Color(.50, .50, .78), sv((lt - .1) / .5))
	leo.modulate = tom; get_node("chao").modulate = tom; get_node("perto").modulate = tom
	var m: ShaderMaterial = get_node("pos").material
	m.set_shader_parameter("clarao", (.45 if pl.id == "c" else .2) * exp(-9 * lt) if pl.id in ["c", "d"] else 0.0); m.set_shader_parameter("dano", minf(.016, am * .0006))

func brilho(n: Node2D, p: Vector2, r: float, c: Color) -> void:
	var a = PackedVector2Array([p]); var k = PackedColorArray([c]); var ix = PackedInt32Array()
	for i in 24:
		a.append(p + Vector2.from_angle(TAU * i / 24) * r); k.append(Color(c.r, c.g, c.b, 0)); ix.append_array([0, i + 1, (i + 1) % 24 + 1])
	RenderingServer.canvas_item_add_triangle_array(n.get_canvas_item(), ix, a, k)

func _luz() -> void:
	var pisca = .45 if mon.visible else 1.0
	for q in tremores: if t > q and t - q < .35: pisca = .35 + .65 * float(int((t - q) * 24) % 3 != 0)
	brilho(luzes, Vector2(-158, -574), 230, Color(1, .8, .45, .5 * pisca)); 
	luzes.draw_polygon(PackedVector2Array([Vector2(-190, -572), Vector2(-126, -572), Vector2(60, 60), Vector2(-380, 60)]), PackedColorArray([Color(1, .82, .5, .30 * pisca), Color(1, .82, .5, .30 * pisca), Color(1, .7, .4, 0), Color(1, .7, .4, 0)]))
	brilho(luzes, Vector2(-600, -250), 420, Color(1, .3, .6, .22)); brilho(luzes, Vector2(620, -250), 420, Color(.3, .85, 1, .22))
	if pl.id in ["d", "e", "f"]:                                  # a rua vira pista: feixes trocam de cor na batida
		var cores = [Color("ff4fa0"), Color("4fe8ff"), Color("ffd23f"), Color("8a5cff")]; var b = int(floor(dan)); var fo = exp(-3.0 * (dan - b) * BAT)
		for i in 4:
			var c: Color = cores[(b + i) % 4]; var o = Vector2(-460 + i * 307, -1500); var a = .35 * sin(dan * PI * .5 + i * 1.7)
			var d = Vector2(sin(a), cos(a)) * 1750; var w = Vector2(150, 0); var al = .16 + .20 * fo
			luzes.draw_polygon(PackedVector2Array([o - w * .1, o + w * .1, o + d + w, o + d - w]), PackedColorArray([Color(c, al), Color(c, al), Color(c, 0), Color(c, 0)]))
			brilho(luzes, Vector2(-420 + i * 280, 150 + 60 * (i % 2)), 210, Color(c, .30 * fo + .10))

func _fx() -> void:
	var g = RandomNumberGenerator.new()
	for n in tremores.size():                                    # poeira e lascas a cada pancada
		var a: float = t - tremores[n]
		if a < 0 or a > 1.5: continue
		g.seed = 70 + n
		var forte = 1.0 if n < 3 else 1.7
		for i in 34:
			var x: float = leo.e.quadril.x + g.randf_range(-430, 430); var y0 = g.randf_range(-980, -560); var vy = g.randf_range(60, 200); var tam: float = g.randf_range(2.5, 7) * forte
			var p = Vector2(x + sin(a * 3 + i) * 8, y0 + vy * a + 560 * a * a)
			if p.y < 20: fx.draw_colored_polygon(Transform2D(a * 6 + i, p) * PackedVector2Array([Vector2(-tam, -tam * .6), Vector2(tam * .8, -tam), Vector2(tam, tam * .7), Vector2(-tam * .5, tam)]), Color("b9a6c9") if i % 3 else Color("6d5b86"))
		for i in 16:
			var x = g.randf_range(-430, 430); var k = 1 - pow(1 - a / 1.5, 3)
			fx.draw_circle(Vector2(x + signf(x) * 60 * k, 8 - 60 * k * g.randf_range(.3, 1)), (14 + 46 * k) * forte, Color(.78, .68, .86, .16 * (1 - a / 1.5)))
	if pl.id in ["d", "f"]:                                      # papel picado leve + notas da pista
		g.seed = 5
		var a = t - _ini("d"); var cs = [Color("ff4fa0"), Color("4fe8ff"), Color("ffd23f"), Color("f4efe2")]
		for i in 46:
			var y = fposmod(g.randf_range(0, 1300) + a * g.randf_range(150, 260), 1300) - 1150; var x = g.randf_range(-520, 520) + 26 * sin(a * 3 + i)
			var l = 7 * absf(cos(a * 5 + i)) + 1.5
			if a > .1: fx.draw_colored_polygon(Transform2D(i + a * 2, Vector2(x, y)) * PackedVector2Array([Vector2(-6, -l), Vector2(6, -l), Vector2(6, l), Vector2(-6, l)]), cs[i % 4])
	if pl.id == "c" and lt > .28 and lt < 1.15:                   # linhas de impacto no urro
		g.seed = f
		var o = fx.transform.affine_inverse() * Vector2(560, 760)
		for i in 22:
			var an = g.randf_range(0, TAU); var d = Vector2.from_angle(an); var n = Vector2(-d.y, d.x) * g.randf_range(3, 9)
			fx.draw_colored_polygon(PackedVector2Array([o + d * g.randf_range(430, 520), o + d * 1100 + n, o + d * 1100 - n]), Color(1, 1, 1, .5))
