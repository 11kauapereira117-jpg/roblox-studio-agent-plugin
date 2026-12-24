extends "res://estudos/sofa.gd"
# Cenarios do perfil oficial: sala (aprovada), rua e praca. montar(nome); mirar(camera); modo(0 com sol, 1 sem sol, 2 mapa de profundidade).
var astro: DirectionalLight3D; var qf: MeshInstance3D; var qp: MeshInstance3D; var forte := .92; var nome := ""
const GIRO_SOL := Vector3(-.46, .62, 0)
func _ready() -> void: pass
# horario: angulo do sol, cor, forca, cor nos atores, cor final da imagem
const HORAS := {"dia": [Vector3(-.46, .62, 0), Color("ffdcaa"), 1.0, Color.WHITE, Vector3.ONE], "tarde": [Vector3(-.30, .95, 0), Color("ff9d58"), 1.05, Color(1.0, .90, .80), Vector3(1.06, .95, .86)], "noite": [Vector3(-.80, .35, 0), Color("c3cdf5"), .50, Color(.86, .90, 1.0), Vector3(.56, .64, .88)]}
func montar(q: String, hora := "dia") -> void:
	nome = q; g.seed = 12; ver(Vector3(.1, 1, 3), Vector3.ZERO, 38); call("_" + q)
	for n in get_children(): if n is DirectionalLight3D: astro = n
	if hora != "dia": astro.rotation = HORAS[hora][0]; astro.light_color = HORAS[hora][1]; astro.light_energy *= HORAS[hora][2]
	forte = astro.light_energy; _foco()
	for n in get_children(): if n is MeshInstance3D and n.extra_cull_margin == 100: qf = n
	if q != "sala": qf.material_override.set_shader_parameter("fundo", .10)
	var m := QuadMesh.new(); m.size = Vector2(2, 2); var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled; uniform sampler2D z: hint_depth_texture, filter_nearest; void vertex(){POSITION=vec4(VERTEX.xy,1.,1.);} vec3 inv(vec3 c){return mix(pow((c+.055)/1.055,vec3(2.4)),c/12.92,lessThan(c,vec3(.04045)));} void fragment(){vec4 w=INV_PROJECTION_MATRIX*vec4(vec3(SCREEN_UV,texture(z,SCREEN_UV).r)*2.-1.,1.);float d=clamp(-w.z/w.w/40.,0.,.99999)*255.;float a=floor(d);float b=floor(fract(d)*256.);ALBEDO=vec3(a,b,128.)/255.;ALPHA=1.;}"
	var s := ShaderMaterial.new(); s.shader = sh; s.render_priority = 100; qp = peca(m, Vector3(0, .8, 0), s); qp.extra_cull_margin = 101; qp.cast_shadow = 0; qp.visible = false
func mirar(p: Vector3, a: Vector3, fv: float) -> void: cam.look_at_from_position(p, a); cam.fov = fv; qf.material_override.set_shader_parameter("ini", p.distance_to(a) + (.95 if nome == "sala" else 1.6))
func modo(x: int) -> void: astro.light_energy = forte if x == 0 else 0.0001; qp.visible = x == 2; qf.visible = x < 2

# --- pecas de bairro ---
func _ceu() -> void:
	var s := SphereMesh.new(); s.radius = 38; s.height = 76; var m := ShaderMaterial.new(); var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled; varying vec3 v; float h(vec2 x){return fract(sin(dot(x,vec2(127.1,311.7)))*43758.5453);} float r(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} void vertex(){v=normalize(VERTEX);} void fragment(){float y=clamp(v.y*1.9,0.,1.);vec3 c=mix(vec3(.93,.80,.62),vec3(.60,.76,.82),smoothstep(0.,.32,y));c=mix(c,vec3(.50,.68,.80),smoothstep(.25,1.,y));vec2 u=vec2(atan(v.z,v.x)*3.,v.y*9.);float n=r(u)*.55+r(u*2.3)*.28+r(u*5.)*.17;c=mix(c,vec3(1.,.97,.92),smoothstep(.54,.70,n)*smoothstep(.05,.22,v.y)*.85);ALBEDO=pow(c,vec3(2.2));}"
	m.shader = sh; peca(s, Vector3(6, -2, 0), m).cast_shadow = 0
func _sol(e: float) -> void: var s := DirectionalLight3D.new(); s.rotation = GIRO_SOL; s.light_color = Color("ffdcaa"); s.light_energy = e; s.shadow_enabled = true; s.shadow_blur = 1.3; s.directional_shadow_max_distance = 24; s.directional_shadow_mode = 0; add_child(s)
func moita(o: Vector3, r: float, a := "6d9a4e", b := "3c6b3c", ach := .82) -> void:
	var s := SphereMesh.new(); s.radius = r; s.height = r * 2; s.radial_segments = 40; s.rings = 22; var ar := s.get_mesh_arrays(); var Q: PackedVector3Array = ar[0]; var N: PackedVector3Array = ar[1]; var no := FastNoiseLite.new(); no.frequency = 1.9 / r; no.seed = g.randi() % 999; var no2 := FastNoiseLite.new(); no2.frequency = 5.5 / r
	for i in Q.size(): var p := Q[i]; var k := no.get_noise_3dv(p) * .34 + no2.get_noise_3dv(p) * .13; Q[i] = p * (1 + k) * Vector3(1, ach, 1); N[i] = (N[i] + Vector3(no2.get_noise_3dv(p + Vector3(r, 0, 0)), no2.get_noise_3dv(p + Vector3(0, r, 0)), no2.get_noise_3dv(p + Vector3(0, 0, r))) * .9).normalized()
	ar[0] = Q; ar[1] = N; ar[2] = null; ar[3] = null; ar[4] = null; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); peca(me, o, tx(10, a, b), Vector3(0, g.randf() * 6, 0))
func arvore(o: Vector3, k := 1.0, flor := false) -> void:
	var c := CylinderMesh.new(); c.top_radius = .08 * k; c.bottom_radius = .15 * k; c.height = 1.9 * k; peca(c, o + Vector3(0, .95, 0) * k, tx(0, "8a6446", "5d4230")); for s in [-1, 1]: tubo(o + Vector3(s * .22, 1.85, 0) * k, .04 * k, .06 * k, .8 * k, "6d4e38", Vector3(0, 0, -s * .7))
	var a := "e0a23a" if flor else "7aa653"; var b := "b06a2a" if flor else "3f7040"
	for q in [[0, 2.65, 0, .95], [-.62, 2.25, .15, .66], [.66, 2.3, -.1, .70], [.12, 2.2, .45, .58], [-.2, 3.15, -.1, .6]]: moita(o + Vector3(q[0], q[1], q[2]) * k, q[3] * k, a, b)
func janela(o: Vector3, s: Vector2, c: String) -> void:
	var b := tx(0, "f4ecdb", "e2d6c0"); cx(o, Vector3(s.x + .14, s.y + .14, .08), b); var v := cx(o + Vector3(0, 0, .03), Vector3(s.x, s.y, .04), mat(Color("5f8ea3"), .12)); v.cast_shadow = 0
	cx(o + Vector3(0, 0, .05), Vector3(.045, s.y, .03), b); cx(o + Vector3(0, s.y * .12, .05), Vector3(s.x, .045, .03), b); cx(o + Vector3(0, -s.y / 2 - .08, .07), Vector3(s.x + .24, .07, .18), b); var ve := tx(0, c, c)
	for i in [-1, 1]:
		cx(o + Vector3(i * (s.x * .75 + .10), 0, .05), Vector3(s.x * .5, s.y + .06, .05), ve); for k in 7: cx(o + Vector3(i * (s.x * .75 + .10), -s.y * .42 + k * s.y * .14, .085), Vector3(s.x * .40, s.y * .055, .03), ve, Vector3(.5, 0, 0))
func casa(x: float, w: float, h: float, z: float, c: Array, tipo := 0) -> void:
	cx(Vector3(x, h / 2, z - 1.5), Vector3(w, h, 3), tx(3, c[0], c[1])); cx(Vector3(x, .30, z + .012), Vector3(w + .02, .60, .05), tx(3, c[2], c[2])); cx(Vector3(x, h - .05, z + .05), Vector3(w + .10, .14, .16), tx(3, "f4ecdb", "e2d6c0"))
	for i in [-1, 1]: cx(Vector3(x + i * (w / 2 - .07), h / 2, z + .02), Vector3(.14, h, .06), tx(3, "f4ecdb", "e2d6c0"))
	cx(Vector3(x, h + .42, z - .72), Vector3(w + .5, .09, 2.1), tx(9, "c9683f", "a94f30"), Vector3(.46, 0, 0))
	var pt := tx(0, c[3], c[3]); var px: float = x - w * .27 if tipo % 2 == 0 else x + w * .27; cx(Vector3(px, 1.05, z + .02), Vector3(1.0, 2.14, .08), tx(0, "f4ecdb", "e2d6c0")); cx(Vector3(px, 1.0, z + .05), Vector3(.84, 2.0, .06), pt); for y in [.55, 1.45]: cx(Vector3(px, y, z + .085), Vector3(.60, .66, .02), tx(0, c[1], c[1]))
	bola(Vector3(px + .33, 1.0, z + .11), .035, "e8b93e"); janela(Vector3(2 * x - px, 1.45, z + .02), Vector2(.92, .95), c[3])
	if h > 3.6: for i in [-1, 1]: janela(Vector3(x + i * w * .25, 3.35, z + .02), Vector2(.72, .85), c[3])
	if tipo % 3 == 0:
		var t := CylinderMesh.new(); t.top_radius = .52; t.bottom_radius = .42; t.height = .62; peca(t, Vector3(x + w * .22, h + 1.05, z - 1.9), tx(3, "3f86b4", "35729c")); tubo(Vector3(x + w * .22, h + 1.40, z - 1.9), .30, .56, .12, "3f86b4")
	if tipo % 2: bola(Vector3(px, 2.38, z + .14), .07, "fff0c0", .9)
func muro(x1: float, x2: float, z: float, c: Array) -> void: var w := x2 - x1; cx(Vector3(x1 + w / 2, .34, z), Vector3(w, .68, .14), tx(3, c[0], c[1])); cx(Vector3(x1 + w / 2, .70, z), Vector3(w + .04, .06, .22), tx(3, "f4ecdb", "e2d6c0"))
func poste(o: Vector3, fio := true) -> void:
	var c := CylinderMesh.new(); c.top_radius = .07; c.bottom_radius = .11; c.height = 5.6; peca(c, o + Vector3(0, 2.8, 0), tx(3, "a59b8d", "8b8276")); cx(o + Vector3(0, 5.1, 0), Vector3(.09, .09, 1.3), tx(0, "6d4e38", "5d4230")); cx(o + Vector3(.16, 4.2, 0), Vector3(.24, .42, .24), tx(3, "7d8792", "6a737e"))
	if fio:
		for z in [-.55, 0, .55]: for i in 14: var u := i / 14.0; var u2 := (i + 1) / 14.0; var y1 := 5.18 - sin(u * PI) * .35; var y2 := 5.18 - sin(u2 * PI) * .35; cx(o + Vector3((u + u2) * 4, (y1 + y2) / 2, z), Vector3(8.0 / 14 + .01, .018, .018), mat(Color("2b2a35")), Vector3(0, 0, atan2(y2 - y1, 8.0 / 14)))
func vaso(o: Vector3, a := "d9574a") -> void:
	tubo(o + Vector3(0, .16, 0), .19, .13, .32, "b9623f"); moita(o + Vector3(0, .46, 0), .25); for i in 9: bola(o + Vector3(cos(i * 2.4) * .19, .50 + .05 * (i % 3), sin(i * 2.4) * .19), .038, a)
const CORES := [["e3b04e", "d29a3c", "a9713a", "2f6f6a"], ["7fb3b0", "6ca19f", "4a7d80", "8a4a34"], ["d98a68", "c97a59", "9c5440", "3f5f86"], ["ead9b4", "dcc79c", "b59a6c", "3c6b52"], ["93a9cf", "8197c0", "5f749d", "b0603c"], ["c9798a", "b96a7b", "8f4c5e", "35586b"]]

func _rua() -> void:
	ambiente("b6b4dc", .44); _ceu(); _sol(.98); cx(Vector3(8, -.03, 0), Vector3(60, .06, 2.4), tx(7, "d9cbb3", "bcab92")); cx(Vector3(8, -.05, 1.28), Vector3(60, .12, .18), tx(3, "c9bda9", "ab9f8c")); cx(Vector3(8, -.15, 5.4), Vector3(60, .06, 8.2), tx(12, "6d6a78", "5b5868")); cx(Vector3(8, -.04, -6), Vector3(60, .06, 9.7), tx(8, "8db05a", "5f8a45"))
	for i in 16: cx(Vector3(-20 + i * 3.4, -.115, 4.9), Vector3(1.6, .01, .13), tx(3, "e8dcc0", "d8caa8"))
	for i in 9:
		var x := -13.5 + i * 5.2; var c = CORES[i % 6]; casa(x, 4.3, [3.0, 4.7, 3.1, 4.6, 2.95][i % 5], -2.9, c, i); muro(x - 2.35, x - 1.62 if i % 2 == 0 else x + .62, -1.35, c); muro(x - .62 if i % 2 == 0 else x + 1.62, x + 2.35, -1.35, c)
		cx(Vector3(x - 1.12 if i % 2 == 0 else x + 1.12, .01, -2.1), Vector3(.95, .03, 1.6), tx(7, "cdb99c", "b19c80"))
		for k in 3: moita(Vector3(x + (.3 if i % 2 == 0 else -1.9) + k * .62, .42, -1.85 - .2 * (k % 2)), .33); 
		if i % 2 == 0: arvore(Vector3(x + 2.6, 0, -1.9), .95, i % 4 == 0)
		else: vaso(Vector3(x + .35, 0, -1.02), ["d9574a", "e8b93e"][i % 4 / 2])
	for i in 4: poste(Vector3(-12 + i * 8.0, 0, -1.12))
	pedra(Vector3(12.0, 0, .12))
	for q in [[1.6, "3f7a62"], [14.4, "c8573c"]]: tubo(Vector3(q[0], .30, -.95), .19, .15, .60, q[1]); tubo(Vector3(q[0], .62, -.95), .21, .21, .05, "2b2a35")
	for q in [[-26, 5], [-22, 7], [36, 6]]: moita(Vector3(q[0], 1, -6), q[1], "7aa653", "4f7f4a", .6)
	for i in 5: casa(-13 + i * 8.5, 6.5, 4.6, -12, CORES[(i + 2) % 6], i)
func pedra(o: Vector3) -> void:
	var a := "a29a94"; var s := SphereMesh.new(); s.radius = .18; s.height = .36; s.radial_segments = 9; s.rings = 5; peca(s, o + Vector3(0, .07, 0), tx(3, a, "7f7873"), Vector3(.3, .4, .1)).scale = Vector3(1.25, .85, 1)

func _praca() -> void:
	ambiente("b6b4dc", .44); _ceu(); _sol(.98); cx(Vector3(0, -.03, 1), Vector3(40, .06, 6.4), tx(11, "f0e8d8", "4c4a58")); cx(Vector3(0, -.05, -10), Vector3(60, .06, 16), tx(8, "8db05a", "5f8a45")); cx(Vector3(0, .03, -2.22), Vector3(40, .12, .14), tx(3, "e8dcc6", "cfc1a8"))
	cx(Vector3(-1.2, .0, -6), Vector3(1.7, .04, 7.8), tx(7, "dccdb2", "c0ae94"))
	for q in [[-6.2, -3.6, 1.15, true], [2.6, -4.2, 1.2, false], [6.4, -3.3, 1.05, true], [-9.6, -4.6, 1.3, false], [10.4, -4.8, 1.3, false], [-3.6, -8, 1.2, false]]: arvore(Vector3(q[0], 0, q[1]), q[2], q[3])
	for i in 15: moita(Vector3(-9.5 + i * 1.32, .24, -2.75 - .16 * (i % 3)), .36 + .05 * (i % 3)); 
	for i in 26: bola(Vector3(-9 + g.randf() * 18, .52 + g.randf() * .1, -2.46 - g.randf() * .3), .045, ["e8553f", "f2c33f", "f4ecdb"][i % 3])
	# igrejinha
	var br := tx(3, "f6efe0", "e6dcc8"); var az := tx(3, "4a7fa8", "3d6e95"); cx(Vector3(-1.2, 1.9, -12), Vector3(4.2, 3.8, 4), br); cx(Vector3(-1.2, 3.0, -10.4), Vector3(1.7, 6.0, 1.6), br); for x in [-3.26, -2.06, -.34, .86]: cx(Vector3(x, 1.9 if x < -3 or x > .5 else 3.0, -9.95 if x < -3 or x > .5 else -9.58), Vector3(.16, 3.8 if x < -3 or x > .5 else 6.0, .12), az)
	var cone := CylinderMesh.new(); cone.top_radius = .02; cone.bottom_radius = 1.25; cone.height = 1.7; cone.radial_segments = 4; peca(cone, Vector3(-1.2, 6.85, -10.4), tx(9, "c9683f", "a94f30"), Vector3(0, PI / 4, 0)); cx(Vector3(-1.2, 8.0, -10.4), Vector3(.08, .8, .08), az); cx(Vector3(-1.2, 8.1, -10.4), Vector3(.42, .08, .08), az)
	cx(Vector3(-1.2, 1.1, -9.56), Vector3(1.0, 2.2, .06), tx(0, "8a5a38", "6d4428")); bola(Vector3(-1.2, 4.7, -9.62), .38, "2b4a66", 0, Vector3(1, 1, .15)); cx(Vector3(-1.2, 3.4, -9.56), Vector3(.5, .9, .06), az)
	for q in [[-10.5, 0], [-6.2, 1], [4.4, 3], [9.0, 4], [13.6, 2]]: casa(q[0], 4.1, 3.0 + 1.6 * (q[1] % 2), -10.6, CORES[q[1]], q[1])
	# banco, poste antigo, orelhao e barraca de pastel
	for x in [-4.9, 3.2]:
		for i in 4: cx(Vector3(x, .44, -1.62 + i * .115), Vector3(1.7, .04, .095), tx(0, "b9834f", "94643a")); cx(Vector3(x, .62 + i * .105, -1.70 - i * .02), Vector3(1.7, .085, .035), tx(0, "b9834f", "94643a"), Vector3(-.15, 0, 0))
		for s in [-.7, .7]: cx(Vector3(x + s, .22, -1.45), Vector3(.07, .44, .42), mat(Color("33404a"))); cx(Vector3(x + s, .70, -1.73), Vector3(.07, .56, .06), mat(Color("33404a")), Vector3(-.15, 0, 0))
	for x in [-3.2, 5.3]: tubo(Vector3(x, 1.5, -1.9), .035, .06, 3.0, "2f4a44"); tubo(Vector3(x, .12, -1.9), .11, .16, .24, "2f4a44"); bola(Vector3(x, 3.12, -1.9), .19, "fff0cc", .7); tubo(Vector3(x, 3.33, -1.9), .02, .16, .10, "2f4a44")
	var or_ := Vector3(-2.15, 0, -1.75); tubo(or_ + Vector3(0, .9, -.1), .05, .06, 1.8, "6d7680"); var cu := SphereMesh.new(); cu.radius = .46; cu.height = .92; var pl_ := StandardMaterial3D.new(); pl_.albedo_color = Color("2f77b8"); pl_.cull_mode = 2; pl_.roughness = .5; var ca := peca(cu, or_ + Vector3(0, 1.72, 0), pl_); ca.scale = Vector3(.92, 1.08, .9); bola(or_ + Vector3(0, 1.62, .13), .40, "1d3f66", 0, Vector3(.9, 1.05, .82)); cx(or_ + Vector3(0, 1.55, .40), Vector3(.26, .40, .14), tx(3, "e8dcc6", "cfc1a8")); cx(or_ + Vector3(0, 1.62, .48), Vector3(.15, .12, .02), mat(Color("33404a"))); tubo(or_ + Vector3(-.17, 1.55, .46), .025, .025, .30, "2b2a35")
	var k := Vector3(8.2, 0, -1.7); cx(k + Vector3(0, .5, 0), Vector3(1.9, 1.0, .9), tx(4, "d9574a", "c0483c")); cx(k + Vector3(0, 1.03, .03), Vector3(2.05, .06, 1.05), tx(0, "efe5d2", "ddd0b8")); for x in [-.95, .95]: tubo(k + Vector3(x, 1.5, .4), .025, .025, 1.1, "efe5d2")
	for i in 9: cx(k + Vector3(-1.0 + i * .25, 2.12, .1), Vector3(.25, .05, 1.3), tx(3, "d9574a" if i % 2 == 0 else "f6efe0", "c0483c" if i % 2 == 0 else "e6dcc8"), Vector3(.25, 0, 0))
	var pl2 := tela(512, 128, func(n): n.draw_rect(Rect2(0, 0, 512, 128), Color("f6efe0")); n.draw_string(_letra(), Vector2(70, 98), "PASTEL", 0, -1, 96, Color("b5402f"))); arte(k + Vector3(0, 2.52, .42), Vector2(1.3, .32), pl2, tx(0, "8a5a38", "6d4428"))
func _letra() -> Font: var f := FontFile.new(); f.data = FileAccess.get_file_as_bytes("res://Poppins.ttf"); return f
