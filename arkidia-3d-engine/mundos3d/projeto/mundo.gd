extends Node3D
# Base reutilizavel de qualquer mundo: carrega modelos, materiais, luz, camera e desenha quadro a quadro.
var a := {"ini": "0", "fim": "299", "passo": "1", "lib": "", "med": "", "msaa": "0", "sombra": "2048"}
var moldes := {}
var mats := {}
var cam := Camera3D.new()
var sol := DirectionalLight3D.new()
var amb := Environment.new()
var quadro := 0
var espera := 3
var tempos: Array[float] = []
var ult := 0

func ler() -> void:
	var g := OS.get_cmdline_user_args()
	for i in range(0, g.size() - 1, 2):
		a[g[i].trim_prefix("--")] = g[i + 1]
	quadro = int(a.ini)

func compat() -> bool:
	return RenderingServer.get_current_rendering_method() == "gl_compatibility"

func shader(cod: String, par := {}) -> ShaderMaterial:
	var s := Shader.new()
	s.code = cod if compat() else cod.replace("COLOR.rgb", "pow(COLOR.rgb, vec3(2.1))")
	var m := ShaderMaterial.new()
	m.shader = s
	var n := NoiseTexture2D.new()
	n.width = 256; n.height = 256; n.seamless = true
	var f := FastNoiseLite.new()
	f.frequency = .02; f.fractal_octaves = 4
	n.noise = f
	m.set_shader_parameter("ruido", n)
	for k in par:
		m.set_shader_parameter(k, par[k])
	return m

func material(n: String) -> Material:
	if mats.has(n):
		return mats[n]
	var m: Material
	if n == "madeira":
		m = shader("shader_type spatial; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; varying vec3 w; void vertex(){ w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; } void fragment(){ vec2 q = vec2(w.x*.055, w.z*.0045+w.y*.01); float t = floor(w.x/9.7); float v = texture(ruido, q*vec2(1.,1.)+vec2(0.,t*.37)).r; float fi = texture(ruido, q*vec2(7.,2.)).r; float j = smoothstep(.0,.02,abs(fract(w.x/9.7)-.5)*-1.+.5); ALBEDO = COLOR.rgb*mix(vec3(.80,.72,.66),vec3(1.06,1.03,1.0),v)*(.88+.2*fi)*mix(.45,1.,j); ROUGHNESS=.42; SPECULAR=.4; }")
	elif n in ["parede", "pedra", "piso", "telha"]:
		# materiais gastos calculados na hora: tijolo, pedra, paralelepipedo e telha, uma leitura de ruido cada
		var corpo: String = {"parede": "vec2 b = vec2(q.x/.62+.5*mod(floor(q.y/.24),2.), q.y/.24); vec2 f = abs(fract(b)-.5); float j = smoothstep(.5,.455,f.x)*smoothstep(.5,.40,f.y); float r = fract(sin(dot(floor(b),vec2(12.9,78.2)))*437.5); k = mix(.72,.90+.20*r,mix(1.,j,perto)); k *= mix(.72,1.,smoothstep(0.,2.6,w.y));",
			"pedra": "k = 1.;",
			"piso": "vec2 b = vec2(w.x/.46+.5*mod(floor(w.z/.62),2.), w.z/.62); vec2 f = abs(fract(b)-.5); float j = smoothstep(.5,.43,f.x)*smoothstep(.5,.44,f.y); float r = fract(sin(dot(floor(b),vec2(12.9,78.2)))*437.5); k = mix(.70,.86+.26*r,mix(1.,j,perto));",
			"telha": "float a = fract(w.y/.30); float b = fract((abs(nn.x)>abs(nn.z)?w.z:w.x)/.42+.5*mod(floor(w.y/.30),2.)); k = mix(1.,(.70+.42*a)*(.82+.18*smoothstep(0.,.12,b)),perto);"}[n]
		m = shader("shader_type spatial; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; varying vec3 w; varying vec3 nn; void vertex(){ w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; nn = NORMAL; } void fragment(){ vec2 q = abs(nn.y)>.7 ? w.xz : (abs(nn.x)>abs(nn.z) ? w.zy : w.xy); float perto = smoothstep(75.,22.,-VERTEX.z); float k; " + corpo + " float v = texture(ruido, q*.11).r; ALBEDO = COLOR.rgb*k*(.74+.46*v); ROUGHNESS=.88; SPECULAR=.25; }")
	elif n == "pelao":
		m = shader("shader_type spatial; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; varying vec3 o; void vertex(){ o = VERTEX; } void fragment(){ float v = texture(ruido, o.xy*.07+o.z*.05).r; float p = texture(ruido, o.xz*.55+o.y*.31).r; ALBEDO = pow(COLOR.rgb,vec3(.72,.80,.80))*mix(vec3(.88,.83,.80),vec3(1.04,1.03,1.0),v)*(.88+.22*p); ROUGHNESS=.68; SPECULAR=.35; }")
	elif n == "pao":
		m = shader("shader_type spatial; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; varying vec3 o; void vertex(){ o = VERTEX; } void fragment(){ float v = texture(ruido, o.xy*.13+o.z*.05).r; float g = texture(ruido, o.zy*.55+o.x*.2).r; ALBEDO = COLOR.rgb*mix(vec3(.66,.54,.42),vec3(1.06,1.04,1.0),smoothstep(.2,.8,v))*(.76+.36*g); ROUGHNESS=.92; SPECULAR=.2; }")
	else:
		var s := StandardMaterial3D.new()
		s.vertex_color_use_as_albedo = true
		s.vertex_color_is_srgb = not compat()
		s.roughness = {"liso": .22, "metal": .28, "olho": .12, "cabelo": .55, "pele": .60}.get(n, .85)
		s.metallic_specular = {"liso": .6, "olho": .7, "cabelo": .5, "metal": .8}.get(n, .3)
		if n == "metal":
			s.metallic = .45
		if n in ["pele", "cabelo", "fosco"]:
			s.rim_enabled = true; s.rim = {"pele": .22, "cabelo": .35}.get(n, .12); s.rim_tint = .6
		if n == "pele":
			s.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
		if n == "luz":
			s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		if n == "dupla":
			s.cull_mode = BaseMaterial3D.CULL_DISABLED
		m = s
	mats[n] = m
	return m

func carregar(arq: String, vivo := false) -> void:
	var d := GLTFDocument.new()
	var e := GLTFState.new()
	d.append_from_file(a.lib + "/" + arq + ".glb", e)
	var c := d.generate_scene(e)
	for o in c.find_children("*", "MeshInstance3D", true, false):
		for i in o.mesh.get_surface_count():
			o.mesh.surface_set_material(i, material(o.mesh.surface_get_material(i).resource_name))
		moldes[String(o.name)] = o
	if vivo:
		add_child(c)

func peca(n: String, pai: Node = self) -> MeshInstance3D:
	var o := MeshInstance3D.new()
	o.mesh = moldes[n].mesh
	pai.add_child(o)
	return o

func luz(cor_sol := Color(1, .87, .68), forca := 1.45, giro := Vector3(-36, -48, 0)) -> void:
	sol.light_color = cor_sol; sol.light_energy = forca; sol.rotation_degrees = giro
	sol.shadow_enabled = a.sombra != "0"
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.shadow_blur = 1.4; sol.shadow_opacity = .80; sol.shadow_bias = .06; sol.shadow_normal_bias = 1.2
	add_child(sol)
	amb.background_mode = Environment.BG_COLOR
	amb.background_color = Color("7A7A7C")
	amb.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.ambient_light_color = Color("9FB4D2"); amb.ambient_light_energy = .62
	amb.tonemap_mode = Environment.TONE_MAPPER_AGX; amb.tonemap_exposure = 1.38
	amb.adjustment_enabled = true; amb.adjustment_saturation = 1.30; amb.adjustment_contrast = 1.05
	amb.fog_enabled = true; amb.fog_mode = Environment.FOG_MODE_DEPTH; amb.fog_light_color = Color("8E97A2"); amb.fog_sky_affect = 0
	var w := WorldEnvironment.new()
	w.environment = amb
	add_child(w)
	add_child(cam)
	RenderingServer.directional_shadow_atlas_set_size(maxi(int(a.sombra), 256), true)
	get_viewport().msaa_3d = int(a.msaa) as Viewport.MSAA

func mirar(de: Vector3, para: Vector3, fov: float, sombra := 40.0, nevoa := Vector2(40, 260), dens := .5, rola := 0.0) -> void:
	cam.look_at_from_position(de, para, Vector3.UP.rotated((para - de).normalized(), rola))
	cam.fov = fov; cam.keep_aspect = Camera3D.KEEP_HEIGHT; cam.near = .12; cam.far = 700
	sol.directional_shadow_max_distance = sombra
	amb.fog_depth_begin = nevoa.x; amb.fog_depth_end = nevoa.y; amb.fog_density = dens

func pose(_t: float) -> void:
	pass

func _process(_d: float) -> void:
	var g := Time.get_ticks_usec()
	if espera > 0:
		espera -= 1
	else:
		if ult:
			tempos.append((g - ult) / 1e6)
		ult = g
		if quadro > int(a.fim):
			tempos.sort()
			var f := FileAccess.open(a.med, FileAccess.WRITE)
			f.store_string(JSON.stringify({"mediana": tempos[tempos.size() / 2], "media": tempos.reduce(func(x, y): return x + y) / tempos.size(), "pior": tempos[-1], "quadros": tempos.size(), "placa": RenderingServer.get_video_adapter_name(), "chamadas": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), "triangulos": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)}))
			f.close()
			get_tree().quit()
			return
	pose(quadro / 30.0)
	if espera == 0:
		quadro += int(a.passo)
