extends Node3D
# Le a cena exportada do Blender e a reproduz quadro a quadro para o Movie Maker Mode.
# godot --path projeto --write-movie /abs/v.avi -- --cena /abs/cena --saida /abs/medida.json [--inicio 1 --fim 120 --aquecer 30 --perfil alto]

var a := {"cena": "", "saida": "", "inicio": "1", "fim": "120", "aquecer": "30", "perfil": "alto", "ganho": "1.0", "passo": "1", "nevoa": "0.5", "contraste": "1.4", "vies": "0.03"}
var d: Dictionary
var cam := Camera3D.new()
var foco := CameraAttributesPractical.new()
var luzes: Array[Light3D] = []
var rostos := {}
var materiais: Dictionary
var shaders := {}
var tabela := ImageTexture3D.new()
var anim: AnimationPlayer
var nome_anim := ""
var ordem: Array[int] = []       # quadro da cena mostrado em cada quadro do filme
var valido: Array[bool] = []
var i := 0
var marca := 0
var tempos: Array[float] = []


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	for k in range(0, args.size() - 1, 2):
		a[args[k].trim_prefix("--")] = args[k + 1]
	d = JSON.parse_string(FileAccess.get_file_as_string(a.cena + "/cena.json"))
	var t0 := Time.get_ticks_msec()
	materiais = JSON.parse_string(FileAccess.get_file_as_string(a.cena + "/materiais.json"))
	var bruto := FileAccess.get_file_as_bytes(a.cena + "/ruido.bin")
	var lado := 128
	var fatias: Array[Image] = []
	for z in lado:
		fatias.append(Image.create_from_data(lado, lado, false, Image.FORMAT_RH, bruto.slice(z * lado * lado * 2, (z + 1) * lado * lado * 2)))
	tabela.create(Image.FORMAT_RH, lado, lado, lado, false, fatias)
	var cena := abrir("cena.glb")
	anim = cena.find_children("*", "AnimationPlayer", true, false)[0]
	juntar_animacoes()
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	anim.play(nome_anim)
	for r in abrir("rosto.glb").find_children("rosto_*", "MeshInstance3D", true, false):
		var n := int(String(r.name).substr(6, 4))
		rostos[n] = rostos.get(n, []) + [r]
		r.visible = false
	add_child(cam)
	cam.current = true
	cam.near = 0.05
	cam.far = 60
	cam.attributes = foco
	criar_luzes()
	criar_ambiente()
	if a.has("linear"):
		comparar_linear()
	var antes := -1
	for f in range(int(a.inicio), int(a.fim) + 1, int(a.passo)):
		var plano := int(quadro(f).plano)
		# luz indireta e nevoa acumulam entre quadros: aquece no comeco e um pouco a cada corte
		for k in (int(a.aquecer) if antes < 0 else (int(a.aquecer) / 4 if plano != antes else 0)):
			ordem.append(f)
			valido.append(false)
		ordem.append(f)
		valido.append(true)
		antes = plano
	print("[ARKIDIA] placa: ", RenderingServer.get_video_adapter_name(), " | ", RenderingServer.get_current_rendering_driver_name(), " ", RenderingServer.get_current_rendering_method(), " | montagem ", Time.get_ticks_msec() - t0, " ms")
	mostrar(ordem[0])


func juntar_animacoes() -> void:
	# o glTF traz uma animacao por personagem: todas tocam ao mesmo tempo
	var tudo := Animation.new()
	for n in anim.get_animation_list():
		var x := anim.get_animation(n)
		tudo.length = maxf(tudo.length, x.length)
		for t in x.get_track_count():
			x.copy_track(t, tudo)
	var lib := AnimationLibrary.new()
	lib.add_animation("tudo", tudo)
	anim.add_animation_library("arkidia", lib)
	nome_anim = "arkidia/tudo"


func quadro(f: int) -> Dictionary:
	return d.quadros[f - int(d.quadros[0].f)]


func abrir(nome: String) -> Node:
	var doc := GLTFDocument.new()
	var est := GLTFState.new()
	var e := doc.append_from_file(a.cena + "/" + nome, est)
	if e != OK:
		push_error("Nao abriu " + nome)
		get_tree().quit(1)
	var n := doc.generate_scene(est, d.fps, false, false)
	add_child(n)
	var mats := {}
	for m in n.find_children("*", "MeshInstance3D", true, false):
		m.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC if m.skin != null or nome == "rosto.glb" else GeometryInstance3D.GI_MODE_STATIC
		for s in m.mesh.get_surface_count():
			var o: Material = m.mesh.surface_get_material(s)
			if o == null or o is ShaderMaterial:        # malha repetida, ja convertida
				continue
			if not mats.has(o.resource_name):
				mats[o.resource_name] = traduzido(o)
			m.mesh.surface_set_material(s, mats[o.resource_name])
	return n


func traduzido(o: Material) -> Material:
	if not materiais.has(o.resource_name):
		return o
	var t: Dictionary = materiais[o.resource_name]
	if not shaders.has(t.shader):
		var s := Shader.new()
		s.code = FileAccess.get_file_as_string(a.cena + "/shaders/" + t.shader + ".gdshader")
		shaders[t.shader] = s
	var m := ShaderMaterial.new()
	m.shader = shaders[t.shader]
	m.set_shader_parameter("tabela", tabela)
	for k in t.valores:
		var v = t.valores[k]
		m.set_shader_parameter(k, Vector3(v[0], v[1], v[2]) if v is Array else v)
	return m


func criar_luzes() -> void:
	for l in d.luzes:
		var o: Light3D
		var w: float = l.watts * float(a.ganho)
		if l.tipo == "AREA":
			o = AreaLight3D.new()
			o.area_size = Vector2(l.tamanho[0], l.tamanho[1])
			o.area_normalize_energy = true
			o.area_attenuation = 2.0
			o.area_range = 14.0
			o.light_energy = w / (PI * PI)              # conferido luz a luz contra o Blender
		elif l.tipo == "SPOT":
			o = SpotLight3D.new()
			o.spot_range = 14.0
			o.spot_attenuation = 2.0
			o.light_energy = w / (4.0 * PI * PI)
		else:
			o = OmniLight3D.new()
			o.omni_range = 14.0
			o.omni_attenuation = 2.0
			o.light_energy = w / (4.0 * PI * PI)
		o.light_color = Color(l.cor[0], l.cor[1], l.cor[2]).linear_to_srgb()
		o.shadow_enabled = true
		o.shadow_bias = float(a.vies)
		o.light_volumetric_fog_energy = float(a.nevoa)
		add_child(o)
		o.visible = not a.has("so") or int(a.so) == luzes.size()       # --so N: diagnostico de uma luz
		luzes.append(o)


func criar_ambiente() -> void:
	var e := Environment.new()
	var aj: Dictionary = d.ajustes
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("05090A")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("05090A")
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = pow(2.0, aj.exposicao)
	e.tonemap_agx_contrast = float(a.contraste)
	e.adjustment_enabled = true
	var tab := "res://cor.json"
	if FileAccess.file_exists(tab) and not a.has("semcor"):
		e.adjustment_color_correction = tabela_de_cor(tab)      # calibrar_cor.py
	e.glow_enabled = true
	e.glow_intensity = aj.acab.brilho * 4.0
	e.glow_hdr_threshold = aj.acab.limiar
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	var alto: bool = a.perfil != "leve"
	e.sdfgi_enabled = alto
	e.sdfgi_cascades = 2
	e.sdfgi_min_cell_size = 0.08
	e.sdfgi_use_occlusion = true
	e.sdfgi_bounce_feedback = 0.5
	e.sdfgi_read_sky_light = false
	e.ssr_enabled = alto
	e.ssao_enabled = true
	e.ssao_radius = 0.35
	e.ssil_enabled = alto
	if d.nevoa != null:
		e.volumetric_fog_enabled = true
		e.volumetric_fog_density = d.nevoa.densidade
		e.volumetric_fog_albedo = Color(d.nevoa.cor[0], d.nevoa.cor[1], d.nevoa.cor[2]).linear_to_srgb()
		e.volumetric_fog_anisotropy = d.nevoa.anisotropia
		e.volumetric_fog_length = 16.0
	var w := WorldEnvironment.new()
	w.environment = e
	add_child(w)
	var cl := CanvasLayer.new()
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	var s := Shader.new()
	s.code = "shader_type canvas_item; uniform float v; void fragment() { vec2 p = UV * 2.0 - 1.0; COLOR = vec4(0, 0, 0, 1.0 - pow(1.0 - v * pow(clamp(p.x * p.x * .55 + p.y * p.y * .75, 0.0, 1.3), 1.4), .6)); }"
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("v", aj.acab.vinheta)
	r.material = m
	cl.add_child(r)
	add_child(cl)


func comparar_linear() -> void:
	# sem efeitos nem curva de cor, para medir so a luz direta contra o Blender
	var e: Environment = find_children("*", "WorldEnvironment", true, false)[0].environment
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.tonemap_exposure = 1.0
	for p in ["adjustment_enabled", "glow_enabled", "ssao_enabled", "ssil_enabled", "ssr_enabled", "sdfgi_enabled", "volumetric_fog_enabled"]:
		e.set(p, false)
	e.ambient_light_energy = 0.0
	find_children("*", "CanvasLayer", true, false)[0].visible = false


func tabela_de_cor(arq: String) -> ImageTexture3D:
	var t: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq))
	var n := int(t.lado)
	var fatias: Array[Image] = []
	for b in n:
		var im := Image.create(n, n, false, Image.FORMAT_RGB8)
		for g in n:
			for r in n:
				var k := (b * n * n + g * n + r) * 3
				im.set_pixel(r, g, Color(t.rgb[k], t.rgb[k + 1], t.rgb[k + 2]))
		fatias.append(im)
	var x := ImageTexture3D.new()
	x.create(Image.FORMAT_RGB8, n, n, n, false, fatias)
	return x


func matriz(v: Array) -> Transform3D:
	return Transform3D(Vector3(v[0], v[1], v[2]), Vector3(v[3], v[4], v[5]), Vector3(v[6], v[7], v[8]), Vector3(v[9], v[10], v[11]))


func mostrar(f: int) -> void:
	var q := quadro(f)
	anim.seek((f - int(d.quadros[0].f)) / float(d.fps), true)
	for n in rostos:
		for r in rostos[n]:
			r.visible = n == f
	cam.global_transform = matriz(q.camera)
	cam.fov = q.fov
	for k in luzes.size():
		luzes[k].global_transform = matriz(q.luzes[k])
	# profundidade de campo: distancias em que o circulo de confusao cresce como na lente do Blender
	var s: float = q.foco
	var c: float = pow(q.lente / 1000.0, 2.0) / q.abertura
	foco.dof_blur_far_enabled = true
	foco.dof_blur_far_distance = s * 1.12
	foco.dof_blur_far_transition = s * 2.5
	foco.dof_blur_near_enabled = true
	foco.dof_blur_near_distance = s * 0.75
	foco.dof_blur_near_transition = s * 0.5
	foco.dof_blur_amount = clampf(c / s / 0.024 * 14.0, 0.0, 0.3)


func _process(_dt: float) -> void:
	var agora := Time.get_ticks_usec()
	if marca > 0 and i > 0 and valido[i - 1]:
		tempos.append((agora - marca) / 1e6)
	marca = agora
	if a.has("detalhe"):
		print("[ARKIDIA] ", i, " em ", Time.get_ticks_msec(), " ms")
	if i >= ordem.size():
		terminar()
		return
	mostrar(ordem[i])
	i += 1


func terminar() -> void:
	set_process(false)
	var ord := tempos.duplicate()
	ord.sort()
	var soma := 0.0
	for t in tempos:
		soma += t
	var r := {"placa": RenderingServer.get_video_adapter_name(), "perfil": a.perfil, "quadros": tempos.size(), "segundos_por_quadro": soma / tempos.size(),
		"mediana": ord[ord.size() / 2], "pior": ord[-1], "quadros_por_segundo": tempos.size() / soma, "resolucao": [get_window().size.x, get_window().size.y],
		"memoria_mb": OS.get_static_memory_usage() / 1e6, "video_mb": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6,
		"chamadas": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), "valido": valido}
	FileAccess.open(a.saida, FileAccess.WRITE).store_string(JSON.stringify(r))
	r.erase("valido")
	print("[ARKIDIA] medida ", JSON.stringify(r))
	get_tree().quit()
