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
	if q not in ["sala", "quarto", "aula", "mansao", "papel"]: qf.material_override.set_shader_parameter("fundo", .10)
	var m := QuadMesh.new(); m.size = Vector2(2, 2); var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled; uniform sampler2D z: hint_depth_texture, filter_nearest; void vertex(){POSITION=vec4(VERTEX.xy,1.,1.);} vec3 inv(vec3 c){vec3 l=pow((c+.055)/1.055,vec3(2.4));vec3 x=c+.01;for(int i=0;i<7;i++){x-=(x*(x*(x*.305306011+.682171111)+.012522878)-l)/(x*(x*.915918033+1.364342222)+.012522878);}return x;} void fragment(){vec4 w=INV_PROJECTION_MATRIX*vec4(vec3(SCREEN_UV,texture(z,SCREEN_UV).r)*2.-1.,1.);float d=clamp(-w.z/w.w/40.,0.,.99999)*255.;float a=floor(d);float b=floor(fract(d)*256.);ALBEDO=inv(vec3(a,b,128.)/255.);ALPHA=1.;}"
	var s := ShaderMaterial.new(); s.shader = sh; s.render_priority = 100; qp = peca(m, Vector3(0, .8, 0), s); qp.extra_cull_margin = 101; qp.cast_shadow = 0; qp.visible = false
func mirar(p: Vector3, a: Vector3, fv: float) -> void: cam.look_at_from_position(p, a); cam.fov = fv; qf.material_override.set_shader_parameter("ini", p.distance_to(a) + (.95 if nome in ["sala", "quarto", "aula", "mansao"] else 1.6))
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
var letra_: FontFile
func _letra() -> Font:
	if letra_ == null: letra_ = FontFile.new(); letra_.data = FileAccess.get_file_as_bytes("res://Poppins.ttf")
	return letra_

# --- EPISODIO 01: quarto, sala de aula, terreno, mansao, parque, cidade flutuante e a folha do caderno ---
func _luz_janela() -> void:                                        # sol com a grade da janela, como na sala
	var s := DirectionalLight3D.new(); s.rotation = GIRO_SOL; s.light_color = Color("ffd49a"); s.light_energy = .92; s.shadow_enabled = true; s.shadow_blur = 1.4; s.directional_shadow_max_distance = 9; s.directional_shadow_mode = 0; add_child(s)
	var ori := Node3D.new(); add_child(ori); ori.rotation = s.rotation; var cen := Vector3(.1, .95, -.3) + ori.basis.z * 2.9
	for q in [[0, 2.3, 20, 1.6], [0, -2.35, 20, 2.0], [-6.1, 0, 9, 3.2], [6.1, 0, 9, 3.2], [-.55, 0, .07, 3.2], [.75, 0, .07, 3.2], [0, .28, 4, .06]]:
		var n := cx(cen + ori.basis.x * q[0] + ori.basis.y * q[1], Vector3(q[2], q[3], .03), mat(Color.WHITE), s.rotation); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
func _janelao(x: float, y: float, w: float, h: float, z := -1.445) -> void:
	var ceu := tela(256, 256, func(n):
		for i in 64: n.draw_rect(Rect2(0, i * 4, 256, 5), Color("8fc4dd").lerp(Color("fbd9a0"), i / 63.0))
		for i in 7: n.draw_circle(Vector2(20 + i * 38, 236 + (i % 3) * 9), 34, Color("7fae68").lerp(Color("5f8f5a"), (i % 2) * .8)))
	var qd := QuadMesh.new(); qd.size = Vector2(w, h); var jm := StandardMaterial3D.new(); jm.albedo_texture = ceu; jm.shading_mode = 0; peca(qd, Vector3(x, y, z), jm); var b := tx(0, "f2ead9", "ddd0b8")
	for i in [-1, 0, 1]: cx(Vector3(x + i * w / 2, y, z + .035), Vector3(.05, h + .06, .07), b)
	for i in [-1, 0, 1]: cx(Vector3(x, y + i * h / 2, z + .035), Vector3(w + .08, .05, .07), b)
	cx(Vector3(x, y - h / 2 - .05, z + .09), Vector3(w + .2, .035, .18), b)
func _quarto() -> void:
	ambiente("a9a6cf", .52); var md := tx(0, "8a5a38", "5d3a24"); var mc := tx(0, "c99a66", "a87444"); var pa := tx(3, "7fa8a4", "6b9591")
	cx(Vector3(0, -.03, .5), Vector3(16, .06, 7), tx(1, "b07a4c", "7d4f2f")); faixa(1.05, 2.1, -1.5, .1, pa); cx(Vector3(0, 2.8, -1.5), Vector3(16, 1.4, .1), pa); _porta(); faixa(.09, .18, -1.41, .06, tx(0, "efe5d2", "ddd0b8")); faixa(1.0, .05, -1.43, .04, tx(0, "efe5d2", "ddd0b8"))
	fofo(Vector3(.1, .012, .85), Vector3(2.6, .024, 1.5), .01, tx(6, "3f6f7a", "e0b04e"))
	# cama
	cx(Vector3(1.75, .20, -.72), Vector3(1.95, .26, 1.05), md); cx(Vector3(2.76, .52, -.72), Vector3(.08, .95, 1.10), mc); fofo(Vector3(1.75, .41, -.72), Vector3(1.9, .20, 1.0), .08, tx(2, "f1ece2", "ddd4c2")); fofo(Vector3(1.48, .47, -.70), Vector3(1.35, .16, 1.08), .07, tx(6, "46608c", "7fa0d6"), Vector3.ZERO, .02); fofo(Vector3(2.45, .58, -.72), Vector3(.42, .18, .72), .08, tx(2, "fbf4e2", "e6dcc6"), Vector3(0, 0, .12), .03); mancha(Vector3(1.75, .01, -.4), Vector2(2.3, 1.2), .8)
	# escrivaninha e estante
	cx(Vector3(-.55, .735, -1.14), Vector3(1.35, .045, .56), mc); for x in [-1.15, .05]: cx(Vector3(x, .36, -1.14), Vector3(.05, .72, .50), md)
	cx(Vector3(-.18, .50, -1.14), Vector3(.42, .36, .46), md); for y in [.42, .59]: bola(Vector3(-.18, y, -.90), .016, "e8b93e")
	tubo(Vector3(-1.02, .85, -1.22), .012, .012, .22, "2b2a35"); tubo(Vector3(-.96, .98, -1.18), .05, .10, .12, "d9574a", Vector3(0, 0, .5)); tubo(Vector3(-.14, .80, -1.20), .045, .04, .11, "e8b93e"); for i in 4: tubo(Vector3(-.17 + i * .02, .88, -1.20 + .01 * (i % 2)), .006, .006, .16, ["d9574a", "3f7a62", "2f77b8", "f2b62f"][i], Vector3(0, 0, .18 - i * .11))
	livros(Vector3(-.62, .76, -1.24), .30, 6)
	cx(Vector3(-.15, 1.62, -1.36), Vector3(1.15, .035, .22), mc); livros(Vector3(-.62, 1.64, -1.36), .40, 9); bola(Vector3(.10, 1.72, -1.34), .075, "2f77b8"); tubo(Vector3(.30, 1.69, -1.34), .05, .035, .09, "b9623f"); bola(Vector3(.30, 1.78, -1.34), .075, "6d9a4e")
	_janelao(1.35, 1.62, 1.05, 1.0); var ct := tx(2, "d98a5a", "c47848")
	for s in [-1, 1]: for i in 5: var t := CylinderMesh.new(); t.top_radius = .030; t.bottom_radius = .044; t.height = 1.3; peca(t, Vector3(1.35 + s * (.58 + i * .052), 1.56, -1.34 + .02 * (i % 2)), ct)
	tubo(Vector3(1.35, 2.22, -1.33), .016, .016, 1.75, "5d3a24", Vector3(0, 0, PI / 2))
	var ps := tela(300, 400, func(n):
		n.draw_rect(Rect2(0, 0, 300, 400), Color("2b3560")); n.draw_circle(Vector2(150, 170), 90, Color("f2b62f")); n.draw_colored_polygon(PackedVector2Array([Vector2(150, 60), Vector2(200, 220), Vector2(150, 190), Vector2(100, 220)]), Color("f6efe0")); n.draw_circle(Vector2(150, 140), 17, Color("4f86c4")); for i in 20: n.draw_circle(Vector2((i * 97) % 300, (i * 61) % 400), 2.4, Color("fff6da")))
	arte(Vector3(-1.62, 1.62, -1.44), Vector2(.46, .62), ps, md); arte(Vector3(2.55, 1.66, -1.44), Vector2(.36, .48), ps, mc)
	# guarda-roupa da direita
	cx(Vector3(3.75, 1.05, -1.10), Vector3(1.2, 2.1, .62), md); for s in [-1, 1]: cx(Vector3(3.75 + s * .29, 1.08, -.78), Vector3(.55, 1.92, .03), mc); bola(Vector3(3.75 + s * .06, 1.05, -.75), .022, "e8b93e")
	mancha(Vector3(-.55, .01, -1.0), Vector2(1.5, .5), .7); mancha(Vector3(3.75, .01, -.8), Vector2(1.4, .4), .7); lampada(Vector3(-.95, 1.0, -.9), "ffc27a", .8, 1.6); lampada(Vector3(-1.5, 1.6, 1.8), "9fb0ff", .35, 4.0); _luz_janela()
func _aula() -> void:
	ambiente("b0add4", .56); var mc := tx(0, "d0a06a", "b07f4c"); var pa := tx(3, "e2d2a8", "d3c193"); cx(Vector3(0, -.03, .5), Vector3(18, .06, 8), tx(7, "cdbfa8", "a9997f")); cx(Vector3(0, 1.75, -1.5), Vector3(18, 3.5, .1), pa); cx(Vector3(0, .50, -1.44), Vector3(18, 1.0, .03), tx(3, "6f9a94", "5f8983")); cx(Vector3(0, 1.02, -1.42), Vector3(18, .06, .07), tx(0, "f4ecdb", "e2d6c0"))
	var q := tela(1024, 420, func(n):
		n.draw_rect(Rect2(0, 0, 1024, 420), Color("2f5d4e")); for i in 40: n.draw_line(Vector2((i * 131) % 1024, (i * 71) % 420), Vector2((i * 131) % 1024 + 160, (i * 71) % 420 + 14), Color(1, 1, 1, .025), 20)
		var L := _letra(); var b := Color("f4f1e4"); n.draw_string(L, Vector2(50, 90), "MATEMATICA", 0, -1, 54, Color("f7dd8c")); n.draw_string(L, Vector2(50, 180), "x² + 7x − 18 = 0", 0, -1, 60, b); n.draw_string(L, Vector2(50, 266), "Δ = b² − 4ac", 0, -1, 54, b); n.draw_string(L, Vector2(50, 352), "x = (−b ± √Δ) ÷ 2a", 0, -1, 50, Color("f2a9a0"))
		n.draw_polyline(PackedVector2Array([Vector2(680, 330), Vector2(960, 330), Vector2(680, 90), Vector2(680, 330)]), b, 5); n.draw_string(L, Vector2(640, 220), "a", 0, -1, 40, b); n.draw_string(L, Vector2(800, 376), "b", 0, -1, 40, b); n.draw_string(L, Vector2(840, 200), "c", 0, -1, 40, b))
	arte(Vector3(.15, 1.78, -1.44), Vector2(3.1, 1.27), q, tx(0, "8a5a38", "6d4428")); cx(Vector3(.15, 1.11, -1.38), Vector3(3.1, .03, .12), tx(0, "8a5a38", "6d4428")); for i in 3: cx(Vector3(-.5 + i * .3, 1.14, -1.36), Vector3(.07, .018, .018), mat(Color(["ffffff", "f7dd8c", "f2a9a0"][i])))
	_janelao(-2.85, 1.72, 1.3, 1.25); _janelao(-4.7, 1.72, 1.3, 1.25); var re := tela(200, 200, func(n): n.draw_circle(Vector2(100, 100), 98, Color("2b2a35")); n.draw_circle(Vector2(100, 100), 86, Color("fbf6ea")); for u in 12: n.draw_line(Vector2(100, 100) + Vector2.from_angle(u * PI / 6) * 70, Vector2(100, 100) + Vector2.from_angle(u * PI / 6) * 82, Color("2b2a35"), 5); n.draw_line(Vector2(100, 100), Vector2(100, 48), Color("2b2a35"), 6); n.draw_line(Vector2(100, 100), Vector2(140, 116), Color("2b2a35"), 7))
	arte(Vector3(2.35, 2.25, -1.44), Vector2(.36, .36), re, tx(0, "8a5a38", "6d4428")); var mp2 := tela(320, 220, func(n): n.draw_rect(Rect2(0, 0, 320, 220), Color("a9d3e0")); for q2 in [[70, 80, 44], [92, 150, 30], [170, 70, 32], [182, 130, 36], [240, 72, 48], [272, 160, 22]]: n.draw_circle(Vector2(q2[0], q2[1]), q2[2], [Color("8fbf6a"), Color("e8b93e"), Color("d98a68")][int(q2[2]) % 3])); arte(Vector3(3.2, 1.75, -1.44), Vector2(1.0, .68), mp2, mc)
	cx(Vector3(2.55, .74, -.92), Vector3(1.25, .05, .55), mc); cx(Vector3(2.55, .37, -.92), Vector3(1.15, .70, .42), tx(0, "8a5a38", "5d3a24")); livros(Vector3(2.2, .77, -.95), .30, 5); bola(Vector3(2.86, .83, -.85), .055, "d9483c")
	for c in [[-.4, .55], [1.15, .55], [-1.95, .55], [2.7, .55]]: _carteira(c[0], c[1])
	var s := DirectionalLight3D.new(); s.rotation = Vector3(-.62, -.72, 0); s.light_color = Color("ffe0b0"); s.light_energy = .72; s.shadow_enabled = true; s.shadow_blur = 1.6; s.directional_shadow_max_distance = 10; s.directional_shadow_mode = 0; add_child(s); lampada(Vector3(0, 2.6, 1.0), "fff0d0", .7, 5.0)
func _carteira(x: float, z: float) -> void:                        # cadeira atras (z) e tampo na frente (z+.42)
	var mc := tx(0, "d9a86c", "bd8a50"); var az := mat(Color("46608c")); fofo(Vector3(x, .42, z - .14), Vector3(.44, .04, .42), .02, mc); fofo(Vector3(x, .80, z - .36), Vector3(.44, .26, .03), .014, mc); for i in [-1, 1]: tubo(Vector3(x + i * .19, .21, z + .17), .014, .014, .42, "46608c"); tubo(Vector3(x + i * .19, .47, z - .35), .014, .014, .94, "46608c")
	cx(Vector3(x, .72, z + .46), Vector3(.78, .035, .46), mc); cx(Vector3(x, .63, z + .46), Vector3(.70, .02, .38), az); for i in [-1, 1]: for j in [-1, 1]: tubo(Vector3(x + i * .34, .35, z + .46 + j * .18), .015, .015, .70, "46608c")
	mancha(Vector3(x, .01, z + .2), Vector2(.8, .8), .5)
func _gramado(cor := true) -> void:
	ambiente("b6b4dc", .46); _ceu(); _sol(.98); cx(Vector3(0, -.05, -8), Vector3(70, .1, 36), tx(8, "8db05a", "5f8a45")); if cor: cx(Vector3(0, .005, 2.2), Vector3(70, .02, 2.2), tx(7, "dccdb2", "c0ae94"))
	for q in [[-24, 7], [-14, 5], [16, 6], [27, 8]]: moita(Vector3(q[0], .5, -20), q[1], "7aa653", "4f7f4a", .5)
	for i in 30: var p := Vector3(-14 + g.randf() * 28, .04, -4.5 + g.randf() * 5.2); if absf(p.x) > 1.2: bola(p, .035, ["f4ecdb", "f2c33f", "e88aa0"][i % 3])
func _terreno() -> void:
	_gramado(); for q in [[-7.5, -5, 1.25], [7.6, -5.4, 1.35], [11, -3.6, 1.1], [-11.5, -4, 1.2]]: arvore(Vector3(q[0], 0, q[1]), q[2], q[2] > 1.3)
	for i in 23: var x := -13.2 + i * 1.2; cx(Vector3(x, .45, -7.2), Vector3(.10, .9, .10), tx(0, "c9a878", "a88858")); cx(Vector3(x + .6, .66, -7.2), Vector3(1.2, .08, .04), tx(0, "d8b888", "b89868")); cx(Vector3(x + .6, .36, -7.2), Vector3(1.2, .08, .04), tx(0, "d8b888", "b89868"))
	for q in [[-4.2, .3], [4.6, .34], [-5.2, .24]]: pedra(Vector3(q[0], .05, -1.4 - q[1])); moita(Vector3(q[0] * 1.3, .18, -2.2), q[1])
	tubo(Vector3(2.9, .6, -1.6), .04, .04, 1.2, "8a5a38"); var pl2 := tela(400, 240, func(n): n.draw_rect(Rect2(0, 0, 400, 240), Color("f6efe0")); n.draw_string(_letra(), Vector2(42, 104), "TERRENO", 0, -1, 66, Color("b5402f")); n.draw_string(_letra(), Vector2(86, 186), "VAZIO", 0, -1, 66, Color("3a3f5c"))); arte(Vector3(2.9, 1.25, -1.55), Vector2(.82, .50), pl2, tx(0, "8a5a38", "6d4428"))
func _fachada(z: float) -> void:
	var br := tx(3, "f8f1e2", "e9dfcb"); var am := tx(3, "efd9a4", "e0c78c"); var az := tx(0, "46708c", "3a5f7a"); var W2 := 15.0
	cx(Vector3(0, 1.6, z - 2), Vector3(W2, 3.2, 4), br); cx(Vector3(0, 4.6, z - 2.3), Vector3(W2 * .76, 2.9, 3.6), am); cx(Vector3(0, 7.3, z - 2.6), Vector3(W2 * .48, 2.6, 3.2), br)
	for q in [[3.2, W2 + .5], [6.1, W2 * .76 + .5], [8.62, W2 * .48 + .5]]: cx(Vector3(0, q[0], z - 2.1), Vector3(q[1], .16, 4.5), tx(3, "ffffff", "e9dfcb"))
	for q in [[8.9, W2 * .48 + .9]]: for s in [-1, 1]: cx(Vector3(s * q[1] * .24, q[0] + .75, z - 2.4), Vector3(q[1] * .56, .12, 4.3), tx(9, "c9683f", "a94f30"), Vector3(0, 0, -s * .42))
	for s in [-1, 1]: for i in 2: tubo(Vector3(s * (.95 + i * .62), 1.6, z + .75), .14, .17, 3.1, "fffaf0")
	cx(Vector3(0, 3.2, z + .5), Vector3(4.2, .22, 1.6), br); cx(Vector3(0, .08, z + .8), Vector3(4.6, .16, 2.0), tx(7, "e8dcc6", "cfc1a8")); cx(Vector3(0, 1.25, z + .02), Vector3(1.5, 2.5, .08), tx(0, "8a5a38", "5d3a24")); cx(Vector3(0, 1.25, z + .07), Vector3(.03, 2.4, .03), mat(Color("3a2418"))); for s in [-1, 1]: bola(Vector3(s * .12, 1.2, z + .12), .05, "e8b93e")
	for s in [-1, 1]:
		for i in 2: janela(Vector3(s * (3.0 + i * 1.9), 1.75, z + .03), Vector2(.85, 1.2), "46708c")
		for i in 2: janela(Vector3(s * (1.5 + i * 2.4), 4.6, z - .47), Vector2(.85, 1.2), "46708c")
		janela(Vector3(s * 1.8, 7.3, z - .97), Vector2(.8, 1.0), "46708c"); cx(Vector3(s * 6.5, 1.15, z + .03), Vector3(1.6, 2.2, .06), tx(4, "c9ced6", "aab2be"))
	janela(Vector3(0, 4.6, z - .47), Vector2(1.0, 1.5), "46708c")
func _mansao_fora() -> void:
	_gramado(); _fachada(-7.0); cx(Vector3(0, .01, -2.6), Vector3(2.4, .03, 7.6), tx(7, "e8dcc6", "cfc1a8"))
	for s in [-1, 1]:
		arvore(Vector3(s * 9.8, 0, -5.5), 1.35, s > 0)
		for i in 4: moita(Vector3(s * 1.75, .3, -.6 - i * 1.5), .42)
		for i in 3: vaso(Vector3(s * 2.5, 0, .3 - i * 2.4), "e8b93e")
	tubo(Vector3(5.2, .06, -2.3), 1.7, 1.75, .14, "f1e6d0"); tubo(Vector3(5.2, .12, -2.3), 1.5, 1.5, .06, "5fc0dc")
func _mansao() -> void:                                            # salao enorme e vazio, com escada
	ambiente("b0add4", .55); var br := tx(3, "f6ecd6", "e8dabc"); cx(Vector3(0, -.03, 0), Vector3(24, .06, 12), tx(11, "f4ead6", "c9b48a")); cx(Vector3(0, 2.6, -3.4), Vector3(24, 5.2, .1), br); cx(Vector3(0, .12, -3.32), Vector3(24, .24, .08), tx(0, "ffffff", "e9dfcb")); cx(Vector3(0, 3.0, -3.33), Vector3(24, .12, .10), tx(0, "ffffff", "e9dfcb"))
	for x in [-6.6, -3.9, 5.6, 8.2]: _janelao(x, 1.8, 1.3, 1.8, -3.345)
	for x in [-5.25, -2.4, 4.3, 6.9]: tubo(Vector3(x, 1.5, -3.1), .15, .18, 3.0, "fffaf0"); cx(Vector3(x, 3.0, -3.1), Vector3(.5, .14, .5), br)
	for i in 13: cx(Vector3(1.0 + i * .21, .10 + i * .20, -2.75), Vector3(.24, .20 + i * .40, 1.1), tx(7, "f1e6d0", "d8caa8")); cx(Vector3(1.0 + i * .21, .215 + i * .20 + i * .2 - i * .2 + (.10 + i * .20) - .10, -2.75), Vector3(.24, .02, .7), mat(Color("b5433c"))); tubo(Vector3(1.0 + i * .21, .62 + i * .40, -2.22), .018, .018, .75, "c9a040")
	tubo(Vector3(2.26, 3.38, -2.22), .03, .03, 5.4, "8a5a38", Vector3(0, 0, -.485)); tubo(Vector3(0, 4.3, -1.0), .02, .02, 1.6, "c9a040"); for i in 8: var a := i * PI / 4; bola(Vector3(cos(a) * .55, 3.5, -1.0 + sin(a) * .55), .075, "fff0c0", .9); tubo(Vector3(cos(a) * .28, 3.45, -1.0 + sin(a) * .28), .012, .012, .56, "c9a040", Vector3(0, -a, PI / 2))
	lampada(Vector3(0, 3.2, 0), "ffe0a8", 1.0, 7.0); lampada(Vector3(-4, 1.6, 2), "9fb0ff", .3, 5.0); var qa := tela(300, 240, func(n): n.draw_rect(Rect2(0, 0, 300, 240), Color("f3cf96")); n.draw_circle(Vector2(210, 80), 34, Color("e8744a")); n.draw_colored_polygon(PackedVector2Array([Vector2(0, 240), Vector2(90, 100), Vector2(170, 240)]), Color("3e5f5a"))); arte(Vector3(-1.1, 1.9, -3.34), Vector2(1.1, .86), qa, tx(0, "c9a040", "a88430"))
	var s := DirectionalLight3D.new(); s.rotation = GIRO_SOL; s.light_color = Color("ffdcaa"); s.light_energy = .8; s.shadow_enabled = true; s.shadow_blur = 1.4; s.directional_shadow_max_distance = 14; s.directional_shadow_mode = 0; add_child(s)
func _trilhos(z: float, x0: float, x1: float, y: float, alt: float, c: String) -> void:
	var n := int((x1 - x0) / .45); var P2 := []; for i in n + 1: var x := x0 + (x1 - x0) * i / n; P2.append(Vector3(x, y + alt * (sin(x * .72) + .55 * sin(x * 1.31 + 1.0)), z))
	for i in n:
		var a: Vector3 = P2[i]; var b: Vector3 = P2[i + 1]; var an := atan2(b.y - a.y, b.x - a.x); for s in [-.22, .22]: cx((a + b) / 2 + Vector3(0, 0, s), Vector3(a.distance_to(b) + .03, .07, .07), mat(Color(c)), Vector3(0, 0, an))
		cx(a, Vector3(.07, .05, .6), tx(0, "8a5a38", "6d4428"), Vector3(0, 0, an)); if i % 3 == 0: cx(Vector3(a.x, a.y / 2, z), Vector3(.08, maxf(a.y, .1), .08), mat(Color("f4ecdb")))
func _parque() -> void:
	_gramado(); _trilhos(-7.5, -13, 13, 3.4, 1.35, "d9574a"); var c := Vector3(-5.2, 3.4, -5.2)
	for i in 12: var a := i * PI / 6; cx(c + Vector3(cos(a), sin(a), 0) * 1.35, Vector3(2.7, .05, .05), mat(Color("f4ecdb")), Vector3(0, 0, a)); cx(c + Vector3(cos(a + PI / 12), sin(a + PI / 12), 0) * 2.62, Vector3(1.42, .07, .07), mat(Color("4f86c4")), Vector3(0, 0, a + PI / 12 + PI / 2)); fofo(c + Vector3(cos(a), sin(a), 0) * 2.7 + Vector3(0, -.24, .12), Vector3(.44, .36, .36), .08, mat(Color(["d9574a", "f2b62f", "3aa06f", "b79af0"][i % 4])))
	for s in [-1, 1]: cx(c + Vector3(s * .75, -1.7, .2), Vector3(.12, 3.6, .12), mat(Color("f4ecdb")), Vector3(0, 0, s * .42))
	tubo(Vector3(5.0, .2, -4.4), 1.5, 1.6, .3, "f1e6d0"); tubo(Vector3(5.0, 1.2, -4.4), .08, .08, 2.0, "e8b93e"); var co := CylinderMesh.new(); co.top_radius = .05; co.bottom_radius = 1.75; co.height = .9; peca(co, Vector3(5.0, 2.55, -4.4), tx(4, "d9574a", "f6efe0")); for i in 6: var a := i * PI / 3; tubo(Vector3(5.0 + cos(a) * 1.15, 1.2, -4.4 + sin(a) * 1.15), .025, .025, 1.9, "e8b93e"); fofo(Vector3(5.0 + cos(a) * 1.15, .85, -4.4 + sin(a) * 1.15), Vector3(.5, .32, .2), .09, mat(Color(["ffffff", "b79af0", "f2a9a0"][i % 3])))
	for i in 12: moita(Vector3(-9 + i * 1.6, .2, -3.3), .30)
	for x in [-2.6, 2.6]: poste(Vector3(x, 0, -2.6), false); for i in 9: bola(Vector3(-2.6 + i * .65, 3.9 - sin(i / 8.0 * PI) * .5, -2.6), .07, ["f2b62f", "d9574a", "4f86c4", "3aa06f"][i % 4], .6)
func _ilha(o: Vector3, r: float) -> void: tubo(o + Vector3(0, -.12, 0), r, r * .97, .24, "8dbf62"); var c := CylinderMesh.new(); c.top_radius = r * .97; c.bottom_radius = r * .12; c.height = r * .95; c.radial_segments = 11; peca(c, o + Vector3(0, -.24 - r * .475, 0), tx(3, "b98a5a", "8a5f3c"))
func _castelo(o: Vector3, k: float) -> void:
	var li := tx(3, "d9c8f2", "c3aee6"); var ro := mat(Color("7f62c8")); cx(o + Vector3(0, 1.1, 0) * k, Vector3(3.2, 2.2, 1.8) * k, li); for i in 7: cx(o + Vector3(-1.44 + i * .48, 2.32, .78) * k, Vector3(.26, .26, .2) * k, li)
	for q in [[-1.8, 3.2, .5], [1.8, 3.2, .5], [-.75, 4.3, .42], [.75, 4.8, .46]]: var t := CylinderMesh.new(); t.top_radius = q[2] * k; t.bottom_radius = q[2] * k * 1.05; t.height = q[1] * k; peca(t, o + Vector3(q[0], q[1] / 2, .3) * k, li); var c := CylinderMesh.new(); c.top_radius = .01; c.bottom_radius = q[2] * k * 1.35; c.height = 1.2 * k; peca(c, o + Vector3(q[0], q[1] + .6, .3) * k, ro); cx(o + Vector3(q[0] + .16, q[1] + 1.32, .3) * k, Vector3(.34, .2, .02) * k, mat(Color("f2b62f"))); cx(o + Vector3(q[0], q[1] * .72, .3 + q[2]) * k, Vector3(.2, .4, .05) * k, mat(Color("ffe9a8"), .5))
	cx(o + Vector3(0, .62, .91) * k, Vector3(.9, 1.25, .06) * k, tx(0, "8a5a38", "5d3a24"))
func _cidade() -> void:
	ambiente("c2b8e4", .50); _ceu(); _sol(.98); cx(Vector3(0, -.06, -1.0), Vector3(17, .12, 7.4), tx(8, "a5cf78", "7bab56")); cx(Vector3(0, .005, .7), Vector3(17, .02, 2.2), tx(11, "f7e6b8", "f2a9b8")); cx(Vector3(0, -.9, -1.0), Vector3(16.6, 1.6, 7.0), tx(3, "b98a5a", "8a5f3c"))
	_castelo(Vector3(0, 0, -4.0), 1.05); var C2 := ["f29a4a", "6fc7a0", "f08fb0", "7fb8f0", "f2d24a", "b79af0"]
	for i in 6: var x: float = [-7.0, -5.0, -3.2, 3.3, 5.2, 7.1][i]; var h := 1.25 + .35 * (i % 3); var z := -2.5 - .4 * (i % 2); cx(Vector3(x, h / 2, z), Vector3(1.35, h, 1.1), tx(2, C2[i], C2[i]), Vector3(0, 0, [.04, -.05, .03, -.04, .05, -.03][i])); var pr := PrismMesh.new(); pr.size = Vector3(1.75, .85, 1.35); peca(pr, Vector3(x, h + .38, z), tx(4, C2[(i + 2) % 6], C2[(i + 3) % 6]), Vector3(0, 0, [.05, -.06, .04, -.05, .06, -.04][i])); cx(Vector3(x - .25, .42, z + .57), Vector3(.38, .82, .05), tx(0, "8a5a38", "6d4428")); cx(Vector3(x + .32, .78, z + .57), Vector3(.34, .34, .05), mat(Color("ffe9a8"), .4))
	for q in [[-6.0, "f08fb0"], [-4.1, "f2d24a"], [4.25, "7fb8f0"], [6.1, "f29a4a"]]: tubo(Vector3(q[0], .5, -1.35), .05, .08, 1.0, "8a5a38"); bola(Vector3(q[0], 1.3, -1.35), .46, q[1]); bola(Vector3(q[0] + .3, 1.1, -1.25), .28, q[1])
	for q in [[-10.5, 3.6, -13, 2.4], [10.8, 4.6, -14, 2.8], [4.8, 7.6, -20, 2.2], [-5.5, 8.2, -22, 2.6]]: _ilha(Vector3(q[0], q[1], q[2]), q[3]); cx(Vector3(q[0], q[1] + .5, q[2]), Vector3(1.0, 1.0, .9), mat(Color(C2[int(q[3] * 10) % 6]))); var pr := PrismMesh.new(); pr.size = Vector3(1.4, .8, 1.2); peca(pr, Vector3(q[0], q[1] + 1.4, q[2]), mat(Color("c9573c"))); bola(Vector3(q[0] + 1.2, q[1] + .6, q[2]), .6, "7fbf4a")
	for q in [[-8.6, -2.2, 1.6, .9], [8.8, -2.0, 1.2, 1.0], [0, -3.2, 5.0, 1.6], [-4, -3.4, 4.4, 1.3], [5, -3.4, 4.6, 1.4]]: for i in 4: var n := bola(Vector3(q[0] - .9 + i * .62, q[1] + .2 * (i % 2), q[2]), q[3] * (.55 + .15 * (i % 2)), "ffffff"); n.cast_shadow = 0
func _voando() -> void:                                            # a cidade vista de longe, por cima do bairro
	_gramado(); _ilha(Vector3(0, 6.2, -20), 4.6); _castelo(Vector3(0, 6.2, -20), 1.15); for q in [[-5.8, 5.0, -21, 1.7], [6.0, 7.2, -23, 2.0], [8.2, 4.6, -20, 1.2]]: _ilha(Vector3(q[0], q[1], q[2]), q[3]); cx(Vector3(q[0], q[1] + .45, q[2]), Vector3(.9, .9, .8), mat(Color("f29a4a"))); var pr := PrismMesh.new(); pr.size = Vector3(1.3, .7, 1.0); peca(pr, Vector3(q[0], q[1] + 1.25, q[2]), mat(Color("7f62c8")))
	for q in [[-2.8, 4.4], [2.4, 4.0], [0, 3.6], [-6.4, 3.8], [7.4, 3.4]]: for i in 3: bola(Vector3(q[0] - .8 + i * .8, q[1] + .22 * (i % 2), -19.6), .75 + .2 * (i % 2), "ffffff").cast_shadow = 0
	for i in 5: casa(-13 + i * 6.4, 4.6, 3.0 + (i % 2) * 1.2, -10.5, CORES[i], i)
func _papel() -> void:                                             # folha do caderno vista de cima: plano XY, camera de frente
	ambiente("b8b4d8", .50); var f := tela(1200, 800, func(n):
		n.draw_rect(Rect2(0, 0, 1200, 800), Color("fbf6e6")); for i in 17: n.draw_line(Vector2(0, 70 + i * 44), Vector2(1200, 70 + i * 44), Color("a9c4e0"), 2.4)
		n.draw_line(Vector2(112, 0), Vector2(112, 800), Color("e58a94"), 3.4); for i in 60: n.draw_line(Vector2((i * 211) % 1200, (i * 97) % 800), Vector2((i * 211) % 1200 + 60, (i * 97) % 800 + 8), Color(.6, .5, .3, .05), 14))
	cx(Vector3(0, 0, -.12), Vector3(8, 6, .1), tx(0, "b9824c", "96643a")); cx(Vector3(.03, -.03, -.05), Vector3(2.16, 1.48, .03), mat(Color("2f77b8"))); for i in 3: cx(Vector3(.012 * i, -.008 * i, -.025 + i * .003), Vector3(2.08, 1.40, .004), mat(Color("efe8d4")))
	var q := QuadMesh.new(); q.size = Vector2(2.06, 1.38); var m := StandardMaterial3D.new(); m.albedo_texture = f; m.roughness = .95; peca(q, Vector3(0, 0, -.008), m); for i in 17: var t := TorusMesh.new(); t.inner_radius = .020; t.outer_radius = .030; peca(t, Vector3(-1.03, -.62 + i * .0775, .0), mat(Color("c8ced8")), Vector3(0, 0, .15)).scale = Vector3(1.6, 1, 1)
	tubo(Vector3(1.32, .30, .0), .022, .022, .9, "3aa06f", Vector3(0, 0, .25)); tubo(Vector3(1.42, -.28, .0), .022, .022, .7, "d9574a", Vector3(0, 0, -.35)); fofo(Vector3(-1.36, .42, .0), Vector3(.24, .15, .08), .03, mat(Color("e58a94")), Vector3(0, 0, .4))
	var s := DirectionalLight3D.new(); s.rotation = Vector3(-.75, .62, 0); s.light_color = Color("ffe0b0"); s.light_energy = .72; s.shadow_enabled = true; s.shadow_blur = 1.6; s.directional_shadow_max_distance = 10; s.directional_shadow_mode = 0; add_child(s)
