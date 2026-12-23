extends Node3D
# ARKIDIA_YOUTUBE_LONG: boneco 2D articulado dentro de cenario 3D. Le roteiro.json ("dir" de cada plano), tempo.json e as bibliotecas. O mesmo quadro sai sempre igual.
var A = {"tempo": "", "saida": "", "fonte": "", "roteiro": "", "inicio": "0", "fim": "0", "passo": "1", "lista": ""}
var lista = []; var giro = 0; var acabou = false
const FPS := 24.0
var P = []; var D = {}; var B = {}; var f = 0; var fim = 0; var t = 0.0; var lt = 0.0; var pl = {}; var passos = {}
var cam: Camera3D; var set_: Node3D; var pag; var folha: SubViewport; var antes = []; var at = {}; var fx: Node2D; var sm: ShaderMaterial

func _json(x): return JSON.parse_string(FileAccess.get_file_as_string(x))
func _ready() -> void:
	var v = OS.get_cmdline_user_args()
	for i in range(0, v.size() - 1, 2): A[v[i].trim_prefix("--")] = v[i + 1]
	var T = _json(A.tempo); P = T.planos; f = int(A.inicio); fim = int(A.fim) if int(A.fim) > 0 else int(T.total)
	if A.lista != "":
		lista = Array(A.lista.split(",")); f = int(lista.pop_front())
	for p in _json(A.roteiro).planos: D[p.id] = p
	for n in ["elenco", "gestos", "rostos"]: B[n] = _json("res://biblioteca/%s.json" % n)
	var vp := SubViewport.new(); vp.size = Vector2i(880, 600); add_child(vp); folha = vp
	pag = load("res://pagina.gd").new(); vp.add_child(pag)
	set_ = load("res://cenario.gd").new(); set_.folha = vp.get_texture(); add_child(set_); set_.montar(P[0].cena)
	cam = Camera3D.new(); cam.near = .02; add_child(cam)
	for p in D.values():
		for n in p.dir.get("atores", {}): if not at.has(n): _ator(n)
	var cl := CanvasLayer.new(); add_child(cl)
	var r := ColorRect.new(); r.size = Vector2(1920, 1080); sm = ShaderMaterial.new(); var sh := Shader.new()
	sh.code = "shader_type canvas_item; uniform sampler2D tela: hint_screen_texture, filter_linear; uniform float clarao=0.; void fragment(){ vec3 c=texture(tela,SCREEN_UV).rgb; vec2 d=UV-.5; vec3 g=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; vec3 s=texture(tela,SCREEN_UV+vec2(cos(a)*.009,sin(a)*.016)).rgb; g+=max(s-.86,0.); } c+=g*.10; c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.88); c=mix(c,c*c*(3.-2.*c),.22); c*=1.-dot(d,d)*.55; c+=clarao*vec3(1.,.93,.75); COLOR=vec4(c,1.); }"
	sm.shader = sh; r.material = sm; cl.add_child(r)
	fx = Node2D.new(); fx.set_script(load("res://boneco.gd")); fx.draw.connect(_fx); cl.add_child(fx)
	_quadro()

func _ator(n: String) -> void:
	var fi = B.elenco[n]; var a = {"ficha": fi, "vp": [], "sp": [], "des": []}
	for k in (2 if fi.tipo == "pessoa" else 1):
		var vp := SubViewport.new(); vp.size = Vector2i(1400, 1400); vp.transparent_bg = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
		var d = load("res://%s.gd" % ("boneco" if fi.tipo == "pessoa" else fi.tipo)).new(); d.ficha = fi; d.camada = ["corpo", "bracos"][k]; d.luz = Color("ffd9a0"); vp.add_child(d)
		var s := Sprite3D.new(); s.texture = vp.get_texture(); s.shaded = false; s.modulate = Color("fff3ea")
		if fi.tipo == "pessoa" and k == 0: s.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS
		else: s.no_depth_test = true; s.render_priority = 2 + (0 if fi.tipo == "pessoa" else 3)
		add_child(s); a.vp.append(vp); a.sp.append(s); a.des.append(d)
	var so := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2.ONE; so.mesh = q
	var g := GradientTexture2D.new(); g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(1, .5); g.gradient = Gradient.new(); g.gradient.colors = PackedColorArray([Color(.1, .05, .2, .62), Color(.1, .05, .2, 0)])
	var m := StandardMaterial3D.new(); m.albedo_texture = g; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; so.material_override = m; add_child(so); a.sombra = so
	at[n] = a

func _process(_d) -> void:
	giro += 1
	if giro < 2: _quadro(); return                                # o primeiro quadro gravado e o "inicio"
	if acabou: get_tree().quit(); return
	if A.lista != "":
		if lista.is_empty(): f = fim
		else: f = int(lista.pop_front())
	else: f += int(A.passo)
	if f >= fim:
		if A.saida != "": FileAccess.open(A.saida, FileAccess.WRITE).store_string(JSON.stringify(passos))
		acabou = true; return                                     # mais um giro: o ultimo quadro precisa ser gravado
	_quadro()

func mola(x: float, k := 13.0, z := 8.0) -> float: return 0.0 if x <= 0 else 1.0 - exp(-z * x) * cos(k * x)
func sv(x: float) -> float: x = clampf(x, 0, 1); return x * x * (3 - 2 * x)
func mistura(a, b, k: float):
	if a is Array:
		var r = []
		for i in a.size(): r.append(mistura(a[i], b[i], k))
		return r
	if a is Dictionary:
		var r = {}
		for i in b: r[i] = mistura(a[i], b[i], k) if a.has(i) else b[i]
		return r
	if a is String: return b if k > .35 else a
	return lerpf(a, b, k)
func ficha_(bib: String, x) -> Dictionary:                    # nome da biblioteca, ou [nome, {ajustes}]
	var r = B[bib].base.duplicate(true); var n = x[0] if x is Array else x
	r.merge(B[bib][n], true)
	if x is Array: r.merge(x[1], true)
	return r
func chave(ks: Array, x: float, bib := "", duro := false):        # valor nas chaves [t, valor], chegando com mola (ou suave)
	var i := 0
	for j in ks.size(): if x >= ks[j][0]: i = j
	var b = ficha_(bib, ks[i][1]) if bib != "" else ks[i][1]
	if i == 0: return b
	var a = ficha_(bib, ks[i - 1][1]) if bib != "" else ks[i - 1][1]
	return mistura(a, b, sv((x - ks[i][0]) / .3) if duro else mola(x - ks[i][0]))
func linha(ks: Array, x: float):                                 # valor continuo entre chaves (camera, progresso)
	if x <= ks[0][0]: return ks[0][1]
	for i in range(1, ks.size()):
		if x < ks[i][0]: return mistura(ks[i - 1][1], ks[i][1], sv((x - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])))
	return ks[-1][1]
func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])

func _quadro() -> void:
	t = f / FPS
	for q in P: if t >= q.inicio - .001: pl = q
	lt = t - pl.inicio; var d = D[pl.id].dir
	var c = linha(d.camera, lt); cam.fov = c[2]
	var tr := Vector3.ZERO
	for x in d.get("tremor", []): if lt >= x[0]: tr += Vector3(sin(lt * 71), cos(lt * 83), 0) * x[1] * exp(-7 * (lt - x[0]))
	cam.position = v3(c[0]) + tr + Vector3(sin(t * .9), sin(t * 1.3), 0) * .004
	cam.look_at(v3(c[1]) + tr * .5, Vector3(0, 0, -1) if absf(c[0][0] - c[1][0]) + absf(c[0][2] - c[1][2]) < .05 else Vector3.UP)
	pag.feito = linha(d.get("desenho", [[0, 0.0]]), lt); pag.brilho = linha(d.get("brilho", [[0, 0.0]]), lt); pag.vazio = linha(d.get("vazio", [[0, 0.0]]), lt)
	if antes != [pag.feito, pag.brilho, pag.vazio]: antes = [pag.feito, pag.brilho, pag.vazio]; pag.queue_redraw(); folha.render_target_update_mode = SubViewport.UPDATE_ONCE
	var cl := 0.0
	for x in d.get("clarao", []): if lt >= x[0]: cl += x[1] * exp(-9 * (lt - x[0]))
	sm.set_shader_parameter("clarao", cl)
	for n in at: _mover(n, d.get("atores", {}).get(n))
	fx.queue_redraw()

func _mover(n: String, e) -> void:
	var a = at[n]; var ver: bool = e != null and lt >= e.get("entra", 0.0)
	for s in a.sp: s.visible = ver
	a.sombra.visible = ver
	for v in a.vp: v.render_target_update_mode = SubViewport.UPDATE_ALWAYS if ver else SubViewport.UPDATE_DISABLED
	if not ver: return
	var p = chave(e.pose, lt, "gestos"); var c = chave(e.rosto, lt, "rostos", true); var o := v3(linha(e.lugar, lt)); var ant = chave(e.pose, lt - .09, "gestos")
	if p.rabisca > 0: p.e = [p.e[0] + sin(t * 17) * 9 * p.rabisca, p.e[1] + cos(t * 23) * 4 * p.rabisca, p.e[2]]
	if p.treme > 0: p.tronco += sin(t * 75) * .02 * p.treme; p.cabeca += sin(t * 68) * .03 * p.treme
	if p.pula > 0: var q: float = absf(sin(PI * lt * 3.1)); p.pulo += q * 26 * p.pula; p.amassa += (.16 * (1 - q) - .05) * p.pula; p.passo = 9 * sin(PI * 3.1 * lt)
	if e.has("nasce"):                                             # sai da folha: cresce, sobe num arco e amassa ao pousar
		var u: float = (lt - e.nasce) / .42; o.y += .34 * sin(PI * clampf(u, 0, 1)) ; p.amassa += .34 * exp(-8 * (lt - e.nasce - .42)) * cos(22 * (lt - e.nasce - .42)) if u > 1 else -.14 * u
	var zo: float = e.get("zoom", 1.6); var px: float = a.ficha.metro; var ce: float = e.get("centro", a.ficha.centro)
	var yaw := atan2(cam.position.x - o.x, cam.position.z - o.z); var esc: float = clampf(mola(lt - e.nasce, 15, 9), .05, 1.4) if e.has("nasce") else 1.0
	for k in a.sp.size():
		var des = a.des[k]; des.p = p; des.c = c; des.t = t; des.solta = clampf((ant.cabeca + ant.tronco - p.cabeca - p.tronco) * 1.6 + (ant.pulo - p.pulo) * .006, -.5, .5) + sin(t * 2.6) * .03
		des.scale = Vector2.ONE * zo; des.position = Vector2(700, 700 - ce * zo); des.queue_redraw()
		var s = a.sp[k]; s.pixel_size = px / zo * esc; s.position = o + Vector3(0, -ce * px * esc, 0); s.rotation = Vector3(0, yaw, 0)
	a.sombra.position = Vector3(o.x, linha(e.lugar, lt)[1] + .018, o.z); a.sombra.scale = Vector3.ONE * a.ficha.sombra

func _fx() -> void:
	var d = D[pl.id].dir
	if d.get("mao", false):                                      # plano de cima: mao grande com o lapis na ponta do traco
		var q: Vector2 = pag.ponta(); var w := cam.unproject_position(Vector3((q.x / 880 - .5) * .44, .576, .33 + (q.y / 600 - .5) * .30)); var sai := linha([[0, 0.0]] if not d.has("mao_sai") else [[d.mao_sai, 0.0], [d.mao_sai + .25, 1.0]], lt) as float
		w += Vector2(500, 420) * sai
		fx.ficha = B.elenco.milo; var k := Vector2(.62, .78)
		fx.forma(fx.capsula(w + Vector2(330, 420), w + Vector2(1100, 1390), 112, 150), fx.cor("manga"), 9, Vector2(30, -10), 6)
		fx.forma(fx.capsula(w + Vector2(300, 385), w + Vector2(345, 440), 112, 116), fx.cor("faixa"), 9, Vector2.ZERO, 0)
		fx.lapis(w - k * -330, w, 5.6)
		for i in 3: fx.forma(fx.capsula(w + Vector2(250 + i * 26, 250 + i * 62), w + Vector2(118 + i * 34, 186 + i * 60), 42, 34), fx.cor("pele"), 8, Vector2(10, -6), 0)
		fx.forma(fx.bola(w + Vector2(268, 318), Vector2(112, 104), 30), fx.cor("pele"), 8, Vector2(24, -14), 0)
		fx.cheio(fx.capsula(w + Vector2(240, 262), w + Vector2(190, 225), 34, 30), fx.cor("pele"))
		fx.forma(fx.capsula(w + Vector2(214, 330), w + Vector2(132, 214), 42, 36), fx.cor("pele"), 8, Vector2(10, -8), 0)
	for e in d.get("estouro", []):                               # [t, [x,y,z], forca, cor]
		var u: float = (lt - e[0]) / .55
		if u < 0 or u > 1: continue
		var o := cam.unproject_position(v3(e[1])); var g := RandomNumberGenerator.new(); g.seed = 11; var s: float = 1 - pow(1 - u, 3)
		for i in 16:
			var a := TAU * i / 16 + g.randf() * .3; var r: float = g.randf_range(230, 430) * e[2]; var dir := Vector2.from_angle(a); var n := Vector2(-dir.y, dir.x)
			if i % 2 == 0: fx.draw_colored_polygon(PackedVector2Array([o + dir * r * s * .55 - n * 11 * (1 - u), o + dir * r * s * 1.12, o + dir * r * s * .55 + n * 11 * (1 - u) + dir]), Color("fff1b0"))
			else:
				var q := PackedVector2Array(); var k: float = 26.0 * e[2] * (1 - u) + .5
				for j in 10: q.append(o + dir * r * s + Vector2.from_angle(TAU * j / 10 + u * 3) * (k if j % 2 == 0 else k * .45))
				fx.forma(q, Color(e[3]), 3, Vector2.ZERO, 0)
	for x in d.get("riscos", []):                                # linhas de impacto nas bordas: [inicio, fim]
		if lt < x[0] or lt > x[1]: continue
		var g := RandomNumberGenerator.new(); g.seed = int(t * 12)
		for i in 34:
			var a := TAU * i / 34 + g.randf() * .12; var dir := Vector2.from_angle(a) * Vector2(1.25, .8); var n := Vector2(-dir.y, dir.x).normalized() * g.randf_range(4, 13)
			var c0 := Vector2(960, 540); fx.draw_colored_polygon(PackedVector2Array([c0 + dir * g.randf_range(640, 800), c0 + dir * 1300 - n, c0 + dir * 1300 + n]), Color(1, 1, 1, .85))
