extends "res://cenario.gd"
# Um quadro de episodio por estilo, no mesmo motor (cenario 3D + figura 2D). Uso: -- A|B|C arquivo.png
var cam: Camera3D; var g := RandomNumberGenerator.new(); var tex_nota: Texture2D
func mt(c, rough := .95, metal := 0.0) -> StandardMaterial3D: var m := mat(Color(c)); m.roughness = rough; m.metallic = metal; return m
func figura(q: String, o: Vector3, alt: float, tom := "ffffff", h := 470.0) -> void:    # alt: metros por 100 unidades
	var v := SubViewport.new(); v.size = Vector2i(2000, 2000); v.transparent_bg = true; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(v)
	var f = load("res://figuras.gd").new(); f.quem = q; f.scale = Vector2(4, 4); f.position = Vector2(1000, 1900); v.add_child(f)
	var s := Sprite3D.new(); s.texture = v.get_texture(); s.pixel_size = alt / 400.0; s.shaded = false; s.modulate = Color(tom); s.alpha_cut = SpriteBase3D.ALPHA_CUT_OPAQUE_PREPASS; s.position = o + Vector3(0, 900 * s.pixel_size, 0); s.rotation.y = atan2(cam.position.x - o.x, cam.position.z - o.z); add_child(s)
	mancha(o + Vector3(0, .012, 0), Vector2(alt * 1.5, alt * .8), .75)
func mancha(o: Vector3, s: Vector2, a: float, c := Color(.05, .03, .09)) -> void:
	var q := PlaneMesh.new(); q.size = s * 1.6; var t := GradientTexture2D.new(); t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(.5, .5); t.fill_to = Vector2(1, .5); t.gradient = Gradient.new(); t.gradient.colors = PackedColorArray([Color(c, a), Color(c, 0)])
	var m := StandardMaterial3D.new(); m.albedo_texture = t; m.transparency = 1; m.shading_mode = 0; peca(q, o, m)
func nota3(o: Vector3, r: Vector3, k := 1.0) -> void:
	var b := BoxMesh.new(); b.size = Vector3(.17, .003, .078) * k; var m := StandardMaterial3D.new(); m.albedo_texture = tex_nota; m.uv1_scale = Vector3(3, 2, 1); m.roughness = 1; peca(b, o, m, r)
func maco(o: Vector3, ry: float) -> void:
	caixa(o, Vector3(.17, .05, .08), ["8fae84", "a3bd95", "7c9c74"][g.randi() % 3], Vector3(0, ry, 0)); caixa(o, Vector3(.04, .054, .084), "e0cfa0", Vector3(0, ry, 0))
func vidro(o: Vector3, s: Vector3, c: Color, r := Vector3.ZERO) -> void:
	var n := caixa(o, s, "ffffff", r); var m := StandardMaterial3D.new(); m.albedo_color = c; m.transparency = 1; m.shading_mode = 0; m.cull_mode = 2; n.material_override = m; n.cast_shadow = 0
func texto(t: String, o: Vector3, k: float, c: String, ry := 0.0) -> void:
	var l := Label3D.new(); l.text = t; l.font = load("res://f.ttf"); l.font_size = 96; l.pixel_size = k / 96; l.modulate = Color(c); l.outline_size = 0; l.position = o; l.rotation.y = ry; add_child(l)
func sol(r: Vector3, c: String, e: float) -> void: var s := DirectionalLight3D.new(); s.rotation = r; s.light_color = Color(c); s.light_energy = e; s.shadow_enabled = true; s.shadow_blur = 1.6; s.directional_shadow_max_distance = 14; add_child(s)
func ver(p: Vector3, a: Vector3, f: float) -> void: cam = Camera3D.new(); add_child(cam); cam.position = p; cam.look_at_from_position(p, a); cam.fov = f; cam.current = true

func _ready() -> void:
	var a = OS.get_cmdline_user_args(); g.seed = 7
	var v := SubViewport.new(); v.size = Vector2i(340, 156); v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(v)
	var n := Node2D.new(); v.add_child(n); tex_nota = v.get_texture()
	n.draw.connect(func():
		n.draw_rect(Rect2(0, 0, 340, 156), Color("a9c39a")); n.draw_rect(Rect2(14, 14, 312, 128), Color("55765a"), false, 7); n.draw_circle(Vector2(170, 78), 36, Color("55765a")); n.draw_string(load("res://f.ttf"), Vector2(28, 58), "100", 0, -1, 40, Color("3f5c45")); n.draw_string(load("res://f.ttf"), Vector2(238, 132), "100", 0, -1, 40, Color("3f5c45")))
	call("cena" + a[0]); var cl := CanvasLayer.new(); add_child(cl); var r := ColorRect.new(); r.set_anchors_preset(15); var sm := ShaderMaterial.new(); var sh := Shader.new()
	sh.code = "shader_type canvas_item; uniform sampler2D t: hint_screen_texture, filter_linear; void fragment(){ vec3 c=texture(t,SCREEN_UV).rgb; vec3 g=vec3(0.); for(int i=0;i<24;i++){ float a=float(i)*2.4; float r=.004*sqrt(float(i)+1.); g+=max(texture(t,SCREEN_UV+vec2(cos(a),sin(a)*1.77)*r).rgb-.75,0.); } c+=g*.022; c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.80); vec2 d=UV-.5; c*=1.-dot(d,d)*.75; c=mix(c,c*c*(3.-2.*c),.22); COLOR=vec4(c,1.);}"
	sm.shader = sh; r.material = sm; cl.add_child(r)
	for i in 5: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(1920, 1080, Image.INTERPOLATE_LANCZOS); im.save_png(a[1]); get_tree().quit()

func cenaA() -> void:                                              # quitinete: chuva de dinheiro
	ver(Vector3(-.62, .66, 2.75), Vector3(-.10, 1.08, 0), 40); ambiente("b9aeb4", .62); sol(Vector3(-.62, -.75, 0), "ffdcae", 1.05)
	for i in 16: caixa(Vector3(-3.2 + i * .42, -.03, .5), Vector3(.41, .06, 6), ["7d5f4b", "755846", "84664f"][i % 3])
	caixa(Vector3(0, 1.5, -1.7), Vector3(7, 5, .1), "7f8f8b"); caixa(Vector3(0, .07, -1.63), Vector3(7, .14, .05), "d9cfbd"); caixa(Vector3(2.6, 1.5, 0), Vector3(.1, 5, 5), "6f7f7c")
	caixa(Vector3(1.45, 1.55, -1.66), Vector3(1.3, 1.25, .06), "d9cfbd"); caixa(Vector3(1.45, 1.55, -1.63), Vector3(1.16, 1.1, .05), "f3d9a4", Vector3.ZERO, .55)
	for i in 11: caixa(Vector3(1.45, 1.04 + i * .1, -1.58), Vector3(1.18, .05, .03), "c9bfae", Vector3(.6, 0, 0))
	for i in 7: vidro(Vector3(-.95, 1.06 + i * .13, -1.64), Vector3(1.25, .055, .005), Color(1, .86, .6, .20), Vector3(0, 0, -.10))
	caixa(Vector3(-1.55, .30, -1.1), Vector3(1.7, .34, .75), "3f5a5c"); caixa(Vector3(-1.55, .66, -1.42), Vector3(1.7, .6, .22), "38504f"); for x in [-2.42, -.68]: caixa(Vector3(x, .42, -1.1), Vector3(.2, .56, .8), "334948")
	caixa(Vector3(-1.95, .56, -1.12), Vector3(.42, .34, .14), "c98a4a", Vector3(-.3, .2, .1)); quadro(Vector3(-1.75, 1.62, -1.63), Vector2(.5, .62), "b9583f"); quadro(Vector3(-1.1, 1.7, -1.63), Vector2(.36, .46), "d8b872"); folhagem(Vector3(2.15, 0, -1.2), 2.1)
	mesa(Vector3(0, 0, .15), Vector3(1.5, .42, .75), "a87650"); caixa(Vector3(.1, .435, .2), Vector3(.62, .02, .42), "f2ead9", Vector3(0, .12, 0)); caixa(Vector3(.1, .428, .2), Vector3(.66, .015, .46), "2f3240", Vector3(0, .12, 0))
	figura("A", Vector3(.05, .45, .30), .30); mancha(Vector3(.10, .455, .34), Vector2(.3, .16), .7)
	for i in 420:                                                  # monte em volta da mesa
		var an := g.randf() * TAU; var ra := .5 + g.randf() * 1.15; var h := maxf(0, .34 - ra * .22) * g.randf(); var o := Vector3(cos(an) * ra * 1.25, .02 + h, .15 + sin(an) * ra * .8)
		if g.randf() < .35: maco(o + Vector3(0, .02, 0), g.randf() * 6)
		else: nota3(o, Vector3(g.randf_range(-.4, .4), g.randf() * 6, g.randf_range(-.4, .4)))
	for i in 60:
		var o := Vector3(g.randf_range(-1.7, 1.7), g.randf_range(.8, 2.2), g.randf_range(-1.2, 1.1))
		if absf(o.x - .05 + o.z * .2) < .62: continue                    # nada voa na frente do personagem
		nota3(o, Vector3(g.randf() * 6, g.randf() * 6, g.randf() * 6), 1.1)
	for q in [[-1.05, .72, 2.1], [-.05, .30, 2.35], [-1.28, .40, 2.2]]: nota3(Vector3(q[0], q[1], q[2]), Vector3(1.1, g.randf() * 6, .5), 1.2)
	lampada(Vector3(.3, .75, .9), "ffd9a0", .5, 2.2)

func cenaB() -> void:                                              # agencia: um milhao e uma carteira de bolso
	ver(Vector3(.30, 1.24, 4.5), Vector3(.20, 1.13, 0), 34.5); ambiente("cfc7bd", .72); sol(Vector3(-.9, .45, 0), "fff0d8", .7)
	caixa(Vector3(0, -.03, 0), Vector3(12, .06, 9), "c9bba3"); for i in 9: caixa(Vector3(-4 + i, .002, 0), Vector3(.012, .004, 9), "b3a58d")
	caixa(Vector3(0, 1.6, -1.7), Vector3(12, 3.4, .1), "b86a50"); caixa(Vector3(0, .5, -1.63), Vector3(12, 1.0, .05), "20404c"); caixa(Vector3(0, 1.02, -1.61), Vector3(12, .05, .06), "efe3c8")
	caixa(Vector3(1.55, .52, -.35), Vector3(1.7, 1.04, .6), "20404c"); caixa(Vector3(1.55, 1.07, -.32), Vector3(1.8, .06, .72), "efe3c8"); caixa(Vector3(1.55, .3, -.04), Vector3(1.7, .05, .02), "e2b13c")
	figura("caixa_moca", Vector3(1.50, .92, -.50), .43); vidro(Vector3(1.55, 1.68, -.10), Vector3(1.7, 1.15, .01), Color(.85, .95, .95, .05)); for x in [.70, 2.40]: caixa(Vector3(x, 1.72, -.1), Vector3(.04, 1.4, .04), "efe3c8")
	vidro(Vector3(1.0, 1.7, -.08), Vector3(.10, 1.25, .01), Color(1, 1, 1, .12), Vector3(0, 0, -.35))
	caixa(Vector3(1.55, 2.40, -.1), Vector3(1.74, .24, .08), "1b1822"); texto("CAIXA RÁPIDO", Vector3(1.55, 2.40, -.05), .15, "f0b93c")
	caixa(Vector3(-1.35, 2.12, -1.6), Vector3(1.05, .5, .08), "1b1822"); texto("SENHA 0001", Vector3(-1.35, 2.21, -1.55), .13, "efe3c8"); texto("espera: 4 h", Vector3(-1.35, 2.02, -1.55), .11, "f0b93c")
	caixa(Vector3(-1.5, .10, .1), Vector3(1.25, .07, .85), "8a6a48"); for x in [-1.95, -1.05]: caixa(Vector3(x, .035, .1), Vector3(.12, .07, .85), "6f5439")
	for y in 13:
		for x in 6:
			for z in [0, 4, 5]: if not (y == 12 and x in [0, 3]): maco(Vector3(-1.97 + x * .19 + g.randf_range(-.008, .008), .165 + y * .053, -.2 + z * .13 + (.03 if y % 2 else 0.0)), g.randf_range(-.05, .05))
	for i in 7: maco(Vector3(-1.9 + g.randf() * 1.1, .02 + .02, .75 + g.randf() * .35), g.randf() * 6)
	figura("B", Vector3(.05, 0, .55), .40)
	for x in [-2.75, 2.75]: tubo(Vector3(x, .5, .9), .025, .025, 1.0, "e2b13c"); tubo(Vector3(x, .02, .9), .16, .16, .04, "1b1822")
	folhagem(Vector3(-2.45, 0, -1.1), 2.3)

func cenaC() -> void:                                              # rua de madrugada: tentando ser discreta
	ver(Vector3(-.85, .46, 3.5), Vector3(.10, 1.0, 0), 42); ambiente("7f92c8", .62); var we: WorldEnvironment = get_children().filter(func(x): return x is WorldEnvironment)[0]; var e := we.environment
	e.background_color = Color("1c2a4a"); e.fog_enabled = true; e.fog_light_color = Color("2b4270"); e.fog_density = .055; e.fog_sky_affect = 0; sol(Vector3(-.8, 2.6, 0), "7f9be0", .35)
	caixa(Vector3(0, -.05, -8), Vector3(9, .1, 26), "27324a"); for x in [-3.6, 3.6]: caixa(Vector3(x, .03, -8), Vector3(2.4, .16, 26), "3a455e")
	for i in 7: caixa(Vector3(0, .003, 1.5 - i * 2.6), Vector3(.14, .01, 1.2), "a9a48f")
	for l in [-1, 1]:
		for k in 6:
			var h := 3.4 + (k * 37 % 5) * .8; var x: float = l * 5.6; var z := 1.0 - k * 3.1; caixa(Vector3(x, h / 2, z), Vector3(2.4, h, 2.9), ["2c3a5e", "3b3654", "2a4358"][(k + (1 if l > 0 else 0)) % 3])
			for w in int(h / .75): for j in 3: if g.randf() < .85: caixa(Vector3(x - l * 1.21, .75 + w * .75, z - .9 + j * .9), Vector3(.03, .42, .42), "ffc978" if g.randf() < .42 else "1b2540", Vector3.ZERO, 1.0 if g.randf() < .8 else .0)
			caixa(Vector3(x - l * 1.35, .62, z), Vector3(.35, .05, 1.6), ["8c3b3b", "3d6a62", "8a6a3a"][k % 3], Vector3(0, 0, l * .3))
	for z in [.1, -5.2, -10.5]:
		var x := 1.75 if z > -1 else (-2.3 if z > -6 else 2.3); tubo(Vector3(x, 1.6, z - .3), .035, .05, 3.2, "141a2a"); caixa(Vector3(x - signf(x) * .3, 3.18, z - .3), Vector3(.7, .06, .12), "141a2a"); var lx := x - signf(x) * .55
		caixa(Vector3(lx, 3.13, z - .3), Vector3(.26, .05, .14), "ffe2a0", Vector3.ZERO, 3.0); lampada(Vector3(lx, 2.95, z - .1), "ffcf85", 4.0, 5.2, z > -1)
		for k in 7: 
			var c := CylinderMesh.new(); c.top_radius = .06; c.bottom_radius = 1.25 - k * .14; c.height = 3.1; c.cap_bottom = false; var m := StandardMaterial3D.new(); m.albedo_color = Color(1, .82, .5, .022); m.transparency = 1; m.shading_mode = 0; peca(c, Vector3(lx, 1.56, z - .3), m).cast_shadow = 0
		mancha(Vector3(lx, .012, z - .1), Vector2(1.9, 1.5), .42, Color("ffc56e"))
	for q in [[-.9, -2.2, .5], [.9, -4, .7], [-1.6, 1.3, .8], [.5, 2.2, .5]]: mancha(Vector3(q[0], .008, q[1]), Vector2(q[2] * 1.6, q[2]), .55, Color("6f8fd0")); mancha(Vector3(q[0] + .1, .010, q[1]), Vector2(q[2] * .7, q[2] * .4), .5, Color("ffc56e"))
	figura("C", Vector3(.35, 0, .2), .40, "f4ecff")
	var mo := Vector3(1.02, 0, .32); caixa(mo + Vector3(0, .32, 0), Vector3(.52, .50, .24), "a85a48", Vector3(0, -.2, .04)); caixa(mo + Vector3(0, .32, .02), Vector3(.05, .52, .25), "3d211f", Vector3(0, -.2, .04)); caixa(mo + Vector3(.02, .62, -.03), Vector3(.52, .07, .24), "b86c58", Vector3(-.35, -.2, .16)); for x in [-.18, .18]: tubo(mo + Vector3(x, .04, .06), .04, .04, .05, "141a2a", Vector3(PI / 2, 0, 0))
	for i in 26: nota3(mo + Vector3(g.randf_range(-.24, .24), .58 + g.randf() * .09, g.randf_range(-.08, .14)), Vector3(g.randf_range(.3, 1.3), g.randf() * 6, g.randf()), 1.0)
	for i in 34: var u := g.randf(); nota3(Vector3(1.05 + sin(u * 5) * .5 + g.randf_range(-.2, .2), .02 if g.randf() < .7 else g.randf_range(.1, 1.1), .1 - u * 7), Vector3(g.randf_range(-.3, .3), g.randf() * 6, g.randf_range(-.3, .3)), 1.15)
	figura("cachorro", Vector3(-1.02, 0, -.55), .40, "dcd6f0")
	for q in [[-1.55, .75, 2.2], [-.35, .10, 2.7]]: nota3(Vector3(q[0], q[1], q[2]), Vector3(1.0, .7, .4), 1.2)

func folhagem(o: Vector3, k := 1.0) -> void:
	tubo(o + Vector3(0, .1, 0) * k, .10 * k, .07 * k, .2 * k, "b5694a")
	for i in 13:
		var b := Basis(Vector3.UP, i * 2.4) * Basis(Vector3.RIGHT, .18 + .06 * (i % 6)); var c := .22 + .03 * (i % 4); var n := bola(o + (Vector3(0, .18, 0) + b * Vector3(0, c, 0)) * k, .05 * k, ["4d7a5c", "3f6850", "5f8a66"][i % 3]); n.basis = b * Basis.from_scale(Vector3(.75, c * 20, .12))
