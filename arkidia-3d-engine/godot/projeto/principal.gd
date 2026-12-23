extends Node3D
# Le a cena exportada do Blender e a reproduz quadro a quadro para o Movie Maker Mode.
# godot --path projeto --write-movie /abs/v.avi -- --cena /abs/cena --saida /abs/medida.json [--inicio 1 --fim 120 --aquecer 30 --perfil alto]

var a := {"cena": "", "saida": "", "inicio": "1", "fim": "120", "aquecer": "30", "perfil": "alto", "ganho": "1.0", "passo": "1", "nevoa": "0.5", "contraste": "1.4", "vies": "0.03"}
var d: Dictionary
var cam := Camera3D.new()
var foco := CameraAttributesPractical.new()
var luzes: Array[Light3D] = []
var rostos := {}
var copias := {}
var materiais: Dictionary
var shaders := {}
var por_nome := {}               # materiais que mudam no tempo (lampada que pisca)
var fumaca: Array[MeshInstance3D] = []
var sombras: Array[MeshInstance3D] = []
var magia: Array[MultiMeshInstance3D] = []
const LUZ_MAGIA := """shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
varying flat vec4 c; varying flat vec4 d;
void vertex() { c = COLOR; d = INSTANCE_CUSTOM; }
float r1(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float ru(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(r1(i), r1(i + vec2(1, 0)), f.x), mix(r1(i + vec2(0, 1)), r1(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	// a = quanto brilha; o = quanto cobre o fundo (sem isso a magia some no ceu claro)
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float a = 0.0, o = 0.0; vec3 k = c.rgb;
	int q = int(d.x + .5);
	if (q == 0) { a = pow(max(0.0, 1.0 - r), 2.2); o = a * .5; }
	else if (q == 1) { float s = max(0.0, 1.0 - r); a = s * s * .5 + smoothstep(.10, 0.0, abs(p.x * p.y) * 6.0) * s * s * 1.4; o = a * .4; }
	else if (q == 2) {
		float g = atan(p.y, p.x), b = r * 1.35;
		vec2 w = vec2(cos(g + b * 5.0 - d.z * 2.0), sin(g + b * 5.0 - d.z * 2.0)) * (1.5 + b * 1.4);
		float n = ru(w * 2.2 + d.y) * .6 + ru(w * 5.0 - d.z) * .4;
		float dentro = smoothstep(1.0, .93, b), meio = pow(max(0.0, 1.0 - b), 2.4);
		float nucleo = exp(-pow((b - .97 - .06 * (n - .5)) / .030, 2.0)), halo = exp(-pow((b - .97) / .11, 2.0));
		a = nucleo * 2.6 + halo * 1.1 + dentro * (.10 + 1.15 * smoothstep(.42, .85, n) * smoothstep(.0, .7, b) + 1.5 * meio);
		k = mix(k, vec3(1.0), clamp(nucleo * .55 + dentro * meio * .8, 0.0, .85));
		o = max(dentro * .88, halo * .75);
	} else if (q == 3) {
		float g = atan(p.y, p.x) + 3.4 * log(r + .04) - d.z * .6;
		float b = pow(.5 + .5 * cos(g * 2.0), 2.0), n = ru(vec2(cos(g), sin(g)) * 3.0 + r * 7.0) * .6 + ru(p * 9.0) * .4;
		float borda = smoothstep(1.0, .25, r);
		a = borda * (b * n * 1.9 + .10) + exp(-r * r * 34.0) * 2.4 + step(.986, r1(floor(p * 90.0))) * borda * 1.5;
		k = mix(mix(k, vec3(.10, .55, 1.0), smoothstep(.2, .9, r)), vec3(1.0, .92, .8), exp(-r * r * 16.0));
		o = borda * .7;
	} else if (q == 4) { a = exp(-pow((r - .86) / .05, 2.0)) * 1.3 + smoothstep(1.0, .5, r) * .25 + exp(-pow((r - .62) / .02, 2.0)) * .7 * step(1.5, d.y); o = min(.6, a * .6); }
	else if (q == 6) {
		// fita de agua: corpo colorido, veios que correm e as bordas brancas
		float n = ru(vec2(p.x * 3.0, (d.y + 1.0 - UV.y) * .55 - d.z * 5.0)) * .6 + ru(vec2(p.x * 8.0, (d.y + 1.0 - UV.y) * 1.3 - d.z * 9.0)) * .4;
		float l = smoothstep(1.0, .86, abs(p.x) + .22 * (n - .4)), e = smoothstep(.55, .92, abs(p.x) + .22 * (n - .4));
		a = l * (.42 + .5 * n + 1.1 * e); k = mix(k, vec3(1.0), clamp(e * .75 + smoothstep(.62, .8, n) * .6, 0.0, 1.0)); o = l * .86;
	} else if (q == 7) {
		// bola de fogo e fumaca: d.w e a opacidade, a cor ja vem pronta
		float n = ru(p * 2.6 + d.y * 7.3) * .6 + ru(p * 6.0 + d.y * 3.1) * .4;
		o = smoothstep(1.0, .55, r + .55 * (n - .45)); a = o * (.62 + .75 * n - .30 * p.y);
	} else { a = pow(max(0.0, 1.0 - abs(p.x)), 2.0) * smoothstep(1.0, .55, abs(p.y)); o = a * .6; }
	ALBEDO = k * a * c.a * d.w;
	ALPHA = clamp(o * min(1.0, d.w), 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
}"""
var ambiente: Environment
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
	abrir("cenario.glb", true)
	var cena := abrir("cena.glb")
	anim = cena.find_children("*", "AnimationPlayer", true, false)[0]
	juntar_animacoes()
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	anim.play(nome_anim)
	for r in abrir("rosto.glb").find_children("rosto_*", "MeshInstance3D", true, false):
		var n := int(String(r.name).substr(6, 4))
		rostos[n] = r
		r.visible = false
	add_child(cam)
	cam.current = true
	cam.near = 0.05
	cam.far = float(d.ajustes.get("longe", 60))
	cam.attributes = foco
	criar_luzes()
	criar_ambiente()
	aliviar()
	if a.has("linear"):
		comparar_linear()
	var antes := -1
	var pedidos: Array = range(int(a.inicio), int(a.fim) + 1, int(a.passo))
	if a.has("lista"):                                             # --lista 12,80,300: quadros avulsos, para previas
		pedidos = Array(String(a.lista).split(",")).map(func(x): return int(x))
	for f in pedidos:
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


func abrir(nome: String, junto := false) -> Node:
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
				mats[o.resource_name] = traduzido(o, junto)
			m.mesh.surface_set_material(s, mats[o.resource_name])
	return n


func traduzido(o: Material, junto: bool) -> Material:
	if not materiais.has(o.resource_name):
		return pintado(o)
	var t: Dictionary = materiais[o.resource_name]
	if not shaders.has(t.shader):
		var s := Shader.new()
		s.code = FileAccess.get_file_as_string(a.cena + "/shaders/" + t.shader + ".gdshader")
		shaders[t.shader] = s
	var m := ShaderMaterial.new()
	m.shader = shaders[t.shader]
	m.set_shader_parameter("tabela", tabela)
	m.set_shader_parameter("junto", junto)
	por_nome[o.resource_name] = por_nome.get(o.resource_name, []) + [m]
	for k in t.valores:
		var v = t.valores[k]
		m.set_shader_parameter(k, Vector3(v[0], v[1], v[2]) if v is Array else v)
	return m


func pintado(o: Material) -> Material:
	# textura pintada: mipmap para nao cintilar de longe, e folha recortada em vez de transparente
	if o is StandardMaterial3D and o.albedo_texture != null:
		var im: Image = o.albedo_texture.get_image()
		if im != null and not im.has_mipmaps():
			if im.is_compressed():
				im.decompress()
			im.generate_mipmaps()
			o.albedo_texture = ImageTexture.create_from_image(im)
			if o.emission_enabled and o.emission_texture != null:
				o.emission_texture = o.albedo_texture
		o.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		if o.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			o.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			o.alpha_scissor_threshold = 0.35
			o.cull_mode = BaseMaterial3D.CULL_DISABLED
	return o


func criar_luzes() -> void:
	for l in d.luzes:
		var o: Light3D
		if l.tipo == "AREA":
			o = AreaLight3D.new()
			o.area_size = Vector2(l.tamanho[0], l.tamanho[1])
			o.area_normalize_energy = true
			o.area_attenuation = 2.0
			o.area_range = 14.0
		elif l.tipo == "SPOT":
			o = SpotLight3D.new()
			o.spot_range = 14.0
			o.spot_attenuation = 2.0
			o.spot_angle = l.abertura
			o.light_size = l.tamanho[0]
		elif l.tipo == "SUN":
			o = DirectionalLight3D.new()
			o.light_angular_distance = l.tamanho[0]
			o.directional_shadow_max_distance = float(d.ajustes.get("sombra", 32.0))
			o.directional_shadow_blend_splits = true
		else:
			o = OmniLight3D.new()
			o.omni_range = 14.0
			o.omni_attenuation = 2.0
			o.light_size = l.tamanho[0]
		o.light_color = Color(l.cor[0], l.cor[1], l.cor[2]).linear_to_srgb()
		o.shadow_enabled = l.sombra
		o.shadow_bias = float(a.vies)
		if l.tipo == "SUN":
			o.shadow_bias = 0.08
			o.shadow_normal_bias = 1.6
		o.light_volumetric_fog_energy = float(a.nevoa)
		add_child(o)
		luzes.append(o)


func criar_ambiente() -> void:
	var e := Environment.new()
	var aj: Dictionary = d.ajustes
	ambiente = e
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("05090A")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("05090A")
	if d.get("ceu") != null:
		criar_ceu(e, d.ceu)
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = pow(2.0, aj.exposicao)
	e.tonemap_agx_contrast = float(a.contraste)
	e.adjustment_enabled = true
	var tab := "res://cor_%s.json" % String(d.trecho).get_slice("_", 0)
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
	if d.trecho.begins_with("rua") or d.ajustes.get("aberto", false):
		# ao ar livre a luz do ceu basta: mais estavel e mais rapido que SDFGI. O calor vem do sol rebatido nas fachadas.
		e.sdfgi_enabled = false
		e.ambient_light_color = Color(d.ajustes.get("rebate", "E8B98C"))
		e.ambient_light_sky_contribution = 0.55
		e.ambient_light_energy = float(d.ajustes.get("ambiente", 0.5))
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


func leve(x: String) -> bool:
	# perfil visual leve (ajustes.leve): cada item caro pode ser desligado sozinho, para medir. --corta ssr,ssil,...
	return d.ajustes.get("leve", false) or ("," + String(a.get("corta", "")) + ",").contains("," + x + ",")


func aliviar() -> void:
	var e := ambiente
	if d.ajustes.get("leve", false):
		# cor chapada e viva: curva neutra, sem tabela calibrada para o visual realista
		e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
		e.tonemap_white = 2.2
		e.tonemap_exposure = float(a.get("expo", "1.0")) * pow(2.0, d.ajustes.exposicao)
		e.adjustment_color_correction = null
		e.adjustment_saturation = float(a.get("sat", "1.20"))
		e.glow_intensity *= 0.5
		if not d.ajustes.get("aberto", false):                    # comodo: a luz rebatida vira uma cor de ambiente
			var noite := String(d.trecho).ends_with("_noite")
			e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
			e.ambient_light_color = Color("8FA0D8" if noite else "FFF0DC")
			e.ambient_light_energy = float(a.get("amb", "0.30" if noite else "0.55"))
	if leve("ssr"):
		e.ssr_enabled = false
	if leve("ssil"):
		e.ssil_enabled = false
	if leve("sdfgi"):
		e.sdfgi_enabled = false
	if leve("ssao") and not a.has("ssao"):
		e.ssao_enabled = false
	if leve("nevoa"):
		e.volumetric_fog_enabled = false
	if leve("foco"):
		cam.attributes = null
	if leve("sombra"):
		RenderingServer.directional_shadow_atlas_set_size(4096, true)
		RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
		RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
		get_viewport().positional_shadow_atlas_size = 2048
		for o in luzes:
			if o is DirectionalLight3D:
				o.light_angular_distance = 0.0
				o.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
				o.directional_shadow_blend_splits = false
			else:
				o.shadow_enabled = a.has("sombra") and int(a.sombra) == luzes.find(o)
	if a.has("escala3d"):
		get_viewport().scaling_3d_scale = float(a.escala3d)


func criar_ceu(e: Environment, c: Dictionary) -> void:
	# mesmo degrade e mesmas nuvens de pecas.ceu; claro = brilho que ilumina, forca = brilho visto pela camera
	var s := Shader.new()
	var cod := "shader_type sky;\nuniform sampler3D tabela : filter_linear, repeat_enable;\nuniform float forca; uniform float claro; uniform vec3 lua; uniform float estrelas;\n"
	cod += "float ruido(vec3 p) { float s = 0.0, a = 1.0, t = 0.0; for (int i = 0; i < 8; i++) { s += textureLod(tabela, p / 16.0, 0.0).r * a; t += a; a *= .5; p *= 2.0; } return .5 * s / t + .5; }\n"
	cod += "float acaso(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 45.164))) * 43758.5453); }\nvoid sky() {\n\tvec3 dir = vec3(EYEDIR.x, -EYEDIR.z, EYEDIR.y);\n"
	var p: Array = c.paradas
	cod += "\tvec3 c = vec3(%f, %f, %f);\n" % [p[0][1], p[0][2], p[0][3]]
	for k in range(1, p.size()):
		cod += "\tc = mix(c, vec3(%f, %f, %f), clamp((dir.z - %f) / %f, 0.0, 1.0));\n" % [p[k][1], p[k][2], p[k][3], p[k - 1][0], maxf(1e-4, p[k][0] - p[k - 1][0])]
	cod += "\tif (estrelas > 0.0 && dir.z > 0.0) { vec3 g = floor(dir * 90.0); vec3 q = fract(dir * 90.0) - .5; c += estrelas * step(.985, acaso(g)) * smoothstep(.22, .0, length(q)) * smoothstep(.05, .3, dir.z); }\n"
	if c.nuvens != null:
		cod += "\tif (dir.z > -.1) { vec3 q = dir / (dir.z + .16) * vec3(1.0, 1.5, 0.0) * 1.5; c = mix(c, vec3(%f, %f, %f), clamp((ruido(q) - .5) / .1, 0.0, 1.0)); }\n" % [c.nuvens[0], c.nuvens[1], c.nuvens[2]]
	cod += "\tif (length(lua) > .5) { float a = distance(dir, normalize(lua)); c += vec3(1.0, .95, .82) * (3.0 * smoothstep(.075, .070, a) * (.82 + .3 * ruido(dir * 14.0)) + .10 * exp(-a * 7.0)); }\n"
	cod += "\tCOLOR = c * (AT_CUBEMAP_PASS ? claro : forca);\n}\n"
	s.code = cod
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("tabela", tabela)
	m.set_shader_parameter("forca", c.forca)
	m.set_shader_parameter("claro", c.claro)
	m.set_shader_parameter("estrelas", c.get("estrelas", 0.0))
	var l: Array = c.get("lua", [0, 0, 0])
	m.set_shader_parameter("lua", Vector3(l[0], l[1], l[2]))
	var y := Sky.new()
	y.sky_material = m
	y.process_mode = Sky.PROCESS_MODE_QUALITY
	e.sky = y
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_sky_contribution = 1.0
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY


func soltar_fumaca(lista: Array) -> void:
	# bolas macias de poeira: [x, y, z, raio, opacidade]
	while fumaca.size() < lista.size():
		var m := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(2, 2)
		var s := Shader.new()
		s.code = "shader_type spatial; render_mode cull_disabled, shadows_disabled, depth_draw_never; uniform float f; uniform float z; void vertex() { float r = length(MODEL_MATRIX[0].xyz); MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * r, INV_VIEW_MATRIX[1] * r, INV_VIEW_MATRIX[2] * r, MODEL_MATRIX[3]); } void fragment() { vec2 p = UV * 2.0 - 1.0; float a = length(p * (1.0 + .16 * sin(atan(p.y, p.x) * 5.0 + z))); ALBEDO = vec3(.42, .38, .34); ROUGHNESS = 1.0; SPECULAR = 0.0; ALPHA = f * smoothstep(1.0, .1, a); }"
		var t := ShaderMaterial.new()
		t.shader = s
		t.set_shader_parameter("z", fumaca.size() * 1.7)
		q.material = t
		m.mesh = q
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		fumaca.append(m)
	for k in fumaca.size():
		fumaca[k].visible = k < lista.size()
		if k < lista.size():
			var v: Array = lista[k]
			fumaca[k].global_transform = Transform3D(Basis().scaled(Vector3.ONE * v[3]), Vector3(v[0], v[2], -v[1]))
			fumaca[k].mesh.material.set_shader_parameter("f", v[4])


func soltar_sombras(lista: Array) -> void:
	# disco macio no chao debaixo de cada pessoa: [x, y, z, raio]
	while sombras.size() < lista.size():
		var m := MeshInstance3D.new()
		var q := PlaneMesh.new()
		q.size = Vector2(2, 2)
		var s := Shader.new()
		s.code = "shader_type spatial; render_mode unshaded, shadows_disabled, depth_draw_never; void fragment() { ALBEDO = vec3(.05, .03, .06); ALPHA = .50 * smoothstep(1.0, .15, length(UV * 2.0 - 1.0)); }"
		var t := ShaderMaterial.new()
		t.shader = s
		q.material = t
		m.mesh = q
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		sombras.append(m)
	for k in sombras.size():
		sombras[k].visible = k < lista.size()
		if k < lista.size():
			var v: Array = lista[k]
			sombras[k].global_transform = Transform3D(Basis().scaled(Vector3.ONE * v[3]), Vector3(v[0], v[2], -v[1]))


func soltar_magia(luz: Array, solidos: Array, t: float) -> void:
	# efeitos de arkidia/magias.py: todos os brilhos em uma chamada e todos os pedacos em outra
	if magia.is_empty() and luz.is_empty() and solidos.is_empty():
		return
	if magia.is_empty():
		for k in 2:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = k == 0
			if k == 0:
				var q := QuadMesh.new()
				q.size = Vector2(2, 2)
				var s := Shader.new()
				s.code = LUZ_MAGIA
				var m := ShaderMaterial.new()
				m.shader = s
				q.material = m
				mm.mesh = q
			else:
				var q := BoxMesh.new()
				var m := StandardMaterial3D.new()
				m.vertex_color_use_as_albedo = true
				m.roughness = .85
				q.material = m
				mm.mesh = q
			var o := MultiMeshInstance3D.new()
			o.multimesh = mm
			o.custom_aabb = AABB(Vector3.ONE * -400, Vector3.ONE * 800)
			if k == 0:
				o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(o)
			magia.append(o)
	for k in 2:
		var lista := luz if k == 0 else solidos
		var mm := magia[k].multimesh
		magia[k].visible = not lista.is_empty()
		if mm.instance_count < lista.size():
			mm.instance_count = lista.size() + 64
		mm.visible_instance_count = lista.size()
		for j in lista.size():
			var v: Array = lista[j]
			if k == 1:
				var b := Basis.from_euler(Vector3(deg_to_rad(v[6]), deg_to_rad(v[7]), deg_to_rad(v[8]))) * Basis.from_scale(Vector3(v[3], v[5], v[4]))
				mm.set_instance_transform(j, Transform3D(b, Vector3(v[0], v[2], -v[1])))
				mm.set_instance_color(j, Color(v[9], v[10], v[11]))
				continue
			var p := Vector3(v[2], v[4], -v[3])
			var b: Basis
			if v.size() == 12:
				b = cam.global_transform.basis.orthonormalized() * Basis(Vector3.BACK, v[11]) * Basis.from_scale(Vector3(v[9], v[10], 1))
			elif v.size() == 13:
				var dir := Vector3(v[9], v[11], -v[10]) * .5
				p += dir
				var lado := dir.cross(cam.global_position - p)
				lado = lado.normalized() if lado.length() > 1e-6 else Vector3.RIGHT
				b = Basis(lado * v[12], dir, Vector3.BACK)
			else:
				b = Basis(Vector3(v[9], v[11], -v[10]), Vector3(v[12], v[14], -v[13]), Vector3.BACK)
			mm.set_instance_transform(j, Transform3D(b, p))
			mm.set_instance_color(j, Color(v[5], v[6], v[7], 1.0))
			mm.set_instance_custom_data(j, Color(v[0], v[1], t, v[8]))


func potencia(tipo: String, w: float) -> float:
	# area conferida luz a luz contra o Blender; sol em W/m2
	return w if tipo == "SUN" else w / (PI * PI) if tipo == "AREA" else w / (4.0 * PI * PI)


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
		rostos[n].visible = false
	for k in copias:
		copias[k].visible = false
	var vez := {}
	for r in q.rostos:                                # clones com a mesma cara no mesmo quadro: uma copia da malha para cada
		var i := int(r[0])
		vez[i] = vez.get(i, 0) + 1
		var no: MeshInstance3D = rostos[i]
		if vez[i] > 1:
			var k := "%d_%d" % [i, vez[i]]
			if not copias.has(k):
				copias[k] = no.duplicate()
				no.get_parent().add_child(copias[k])
			no = copias[k]
		no.visible = true
		no.global_transform = matriz(r[1])
	for n in q.get("pulso", {}):
		for m in por_nome.get(n, []):
			m.set_shader_parameter("pulso", q.pulso[n])
	soltar_fumaca(q.get("poeira", []))
	soltar_sombras(q.get("pes", []))
	cam.global_transform = matriz(q.camera)
	cam.fov = q.fov
	soltar_magia(q.get("luzes_magia", []), q.get("solidos", []), ordem[mini(i, ordem.size() - 1)] / float(d.fps))
	for k in luzes.size():
		luzes[k].global_transform = matriz(q.luzes[k])
		luzes[k].light_energy = potencia(d.luzes[k].tipo, q.watts[k]) * float(a.ganho)
		luzes[k].visible = q.watts[k] > 0.0 and (not a.has("so") or int(a.so) == k)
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
