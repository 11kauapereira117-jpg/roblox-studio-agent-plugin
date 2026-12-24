extends "res://principal.gd"
# Bonecos originais (desenho intacto) como planos dentro do cenario 3D: profundidade real, luz da cena, sombra projetada e de contato, objetos 3D nas maos.
var planos: Array[MeshInstance3D] = []
var vultos: Array[MeshInstance3D] = []
var objetos := {}
var por_f := {}
var pronto := false
var sh := Shader.new()
var sv := Shader.new()


func quadro(f: int) -> Dictionary:
	if por_f.is_empty():
		for q in d.quadros:
			por_f[int(q.f)] = q
	return por_f[f]


func tinta(cor: Color, brilho := 0.0, contorno := .006) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = .7
	if brilho > 0.0:
		m.emission_enabled = true
		m.emission = cor
		m.emission_energy_multiplier = brilho
	var c := StandardMaterial3D.new()               # contorno da mesma tinta dos bonecos
	c.albedo_color = Color("262234")
	c.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	c.cull_mode = BaseMaterial3D.CULL_FRONT
	c.grow = true
	c.grow_amount = contorno
	m.next_pass = c
	return m


func peca(pai: Node3D, malha: Mesh, em: Vector3, m: Material) -> MeshInstance3D:
	var o := MeshInstance3D.new()
	o.mesh = malha
	o.position = em
	o.material_override = m
	pai.add_child(o)
	return o


func cil(a_: float, b: float, h: float) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = a_
	c.bottom_radius = b
	c.height = h
	c.radial_segments = 24
	return c


func lanterna() -> Node3D:
	# origem na alca (onde a mao segura)
	var n := Node3D.new()
	var ferro := tinta(Color("3C6E74"))
	var arco := TorusMesh.new()
	arco.inner_radius = .040
	arco.outer_radius = .050
	peca(n, arco, Vector3(0, -.035, 0), ferro).rotation_degrees = Vector3(90, 0, 0)
	peca(n, cil(.018, .062, .045), Vector3(0, -.105, 0), ferro)
	peca(n, cil(.050, .050, .115), Vector3(0, -.185, 0), tinta(Color("FFC04A"), 2.2, .004))
	peca(n, cil(.066, .072, .035), Vector3(0, -.258, 0), ferro)
	for k in 4:
		var g := k * PI / 2 + PI / 4
		peca(n, cil(.005, .005, .12), Vector3(cos(g) * .055, -.185, sin(g) * .055), tinta(Color("2A4E54"), 0, .002))
	var l := OmniLight3D.new()
	l.light_color = Color("FFB45A")
	l.light_energy = .8
	l.omni_range = 1.6
	l.position = Vector3(0, -.18, .12)
	n.add_child(l)
	return n


func caixote(em: Array) -> void:
	var h := float(em[1])
	var n := Node3D.new()
	n.position = Vector3(em[0], 0, em[2])
	add_child(n)
	var b := BoxMesh.new()
	b.size = Vector3(.42, h - .03, .40)
	peca(n, b, Vector3(0, h / 2, 0), tinta(Color("A9743F")))
	for y in [.06, h - .05]:
		var r := BoxMesh.new()
		r.size = Vector3(.46, .075, .44)
		peca(n, r, Vector3(0, y, 0), tinta(Color("C08A50")))
	for x in [-.19, .19]:
		var r := BoxMesh.new()
		r.size = Vector3(.06, h - .1, .44)
		peca(n, r, Vector3(x, h / 2, 0), tinta(Color("B57F47")))


func _ready() -> void:
	sh.code = """shader_type spatial;
render_mode cull_disabled, specular_disabled, diffuse_lambert_wrap, ambient_light_disabled, depth_prepass_alpha;
uniform sampler2D t : source_color, filter_linear_mipmap, repeat_disable; uniform vec3 tom; uniform float luz = .10; uniform float propria = 1.50; uniform float viva = 1.12; uniform float cor = 1.28; uniform float opaco = 1.0;
void fragment() {
	vec4 c = texture(t, UV);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, .2, 1.0, 0.0)).xyz);
	ALBEDO = c.rgb * luz;
	vec3 e = pow(c.rgb, vec3(viva)) * tom * propria;
	EMISSION = max(mix(vec3(dot(e, vec3(.2126, .7152, .0722))), e, cor), vec3(0.0));      // devolve a cor que a curva de cinema da cena lava
	ROUGHNESS = 1.0;
	ALPHA = c.a * opaco;
}"""
	sv.code = """shader_type spatial;
render_mode cull_disabled, unshaded;
uniform sampler2D t : source_color, filter_linear, repeat_disable;
void fragment() { ALBEDO = vec3(0.0); ALPHA = texture(t, UV).a; ALPHA_SCISSOR_THRESHOLD = .5; }"""
	super()
	anim.get_parent().visible = d.palco.get("exportados", false)                       # as pessoas da cena exportada nao aparecem
	if d.palco.has("caixote"):
		caixote(d.palco.caixote)
		objetos["lanterna"] = lanterna()
		add_child(objetos["lanterna"])
	pronto = true
	mostrar(ordem[0])


func novo(lista: Array[MeshInstance3D], s: Shader, sombra: int) -> MeshInstance3D:
	var o := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	o.mesh = q
	var m := ShaderMaterial.new()
	m.shader = s
	o.material_override = m
	o.cast_shadow = sombra
	o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(o)
	lista.append(o)
	return o


func mostrar(f: int) -> void:
	super(f)
	if not pronto:
		return
	var q := quadro(f)
	while planos.size() < q.quads.size():
		novo(planos, sh, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		novo(vultos, sv, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	var tons: Array = q.get("tom", d.palco.get("tom", [1, 1, 1]))
	var giro := atan2(d.palco.sol[0], d.palco.sol[1])         # a silhueta que faz sombra fica de frente para o sol
	for k in planos.size():
		planos[k].visible = k < q.quads.size()
		vultos[k].visible = planos[k].visible
		if not planos[k].visible:
			continue
		var p: Dictionary = q.quads[k]
		var im := Image.load_from_file(a.cena + "/" + String(p.arq))
		im.generate_mipmaps()
		var tx := ImageTexture.create_from_image(im)
		var tam := Vector3(p.x1 - p.x0, p.y1 - p.y0, 1)
		var meio := Vector3((p.x0 + p.x1) / 2, (p.y0 + p.y1) / 2, p.z)
		var eixo := Vector3(p.eixo, 0, p.z)
		var vira := Transform3D(Basis(Vector3.UP, float(p.get("vira", 0.0))), eixo)
		planos[k].transform = vira * Transform3D(Basis.from_scale(tam), meio - eixo)
		planos[k].material_override.set_shader_parameter("t", tx)
		planos[k].material_override.set_shader_parameter("tom", Vector3(tons[0], tons[1], tons[2]))
		vultos[k].transform = Transform3D(Basis(Vector3.UP, giro), eixo) * Transform3D(Basis.from_scale(tam), meio - eixo)
		vultos[k].material_override.set_shader_parameter("t", tx)
	for k in planos.size():
		planos[k].material_override.set_shader_parameter("luz", float(q.get("luz2d", .10)))
	for n in objetos:
		var o: Dictionary = q.objetos[n]
		objetos[n].position = Vector3(o.x, o.y, o.z)
		objetos[n].rotation = Vector3(0, .5, -deg_to_rad(o.giro))
