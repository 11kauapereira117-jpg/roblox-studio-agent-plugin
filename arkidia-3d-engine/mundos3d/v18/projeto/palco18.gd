extends "res://palco17.gd"
# V1.8 (experimental): porta que abre e deixa a luz entrar, gigante de fora com mao articulada, luz quente de vitrine. V1.5 a V1.7 continuam iguais.
const M18 := preload("res://materiais18.gd")
const NOITE18 := {"base": "nublado", "giro": -12.4, "altura": 23.7, "luz": "FFD08A", "forca": 3.7, "amb": "4A52C0", "ambf": .50, "alto": "2B2F7A", "baixo": "3B4FA8", "nevoa": "2E3C86", "expo": 1.0, "sat": 1.12, "cont": 1.06, "contra": .55, "frente": .30}
const DIA18 := {"amb": "7FA6F0", "ambf": .62, "nevoa": "D89A6A", "expo": 1.0, "contra": .35, "frente": .26}
const REF_N := ["2A2A58", "5B6FC8", "FFC070", Vector3(-.50, .66, .55), "FFC68A"]
const REF_D := ["5A5470", "BFD6F6", "FFE2A8", Vector3(-.35, .55, .75), "FFE0A8"]
const PORTA := Vector3(11.3, 0, 13.6)
var dia := 0.0
var luzes := []
var casca := Node3D.new()

func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M18.COD.has(q[0]):
		var x := shader(M18.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		mats[n] = x; return x
	return super.material(n)
func iniciar(libs: Array) -> void:
	super.iniciar(libs)
	amb.tonemap_mode = Environment.TONE_MAPPER_FILMIC; amb.tonemap_white = 5.5; amb.glow_enabled = true; amb.glow_intensity = .55; amb.glow_bloom = .03; amb.glow_hdr_threshold = .92; amb.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var c := lente.shader.code; var x := "vec2 v = u-.5; "; assert(x in c)
	for q in M18.FOCO: assert(q[0] in c); c = c.replace(q[0], q[1])
	lente.shader.code = c.replace("void fragment(){", M18.AR + "void fragment(){").replace(x, M18.AR2 + x)
	for q in [[-60, 60, 20, 80], [-60, 60, -40, -.6], [-60, -11.3, -1, 21], [11.3, 60, -1, 21]]:                           # moldura que so faz sombra: a luz entra pela boca da porta
		var o := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(q[1] - q[0], q[3] - q[2], .4); o.mesh = b; o.position = Vector3((q[0] + q[1]) / 2.0, (q[2] + q[3]) / 2.0, 13.8); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; casca.add_child(o)
	add_child(casca); var gr := SphereMesh.new(); gr.radius = 1; gr.height = 2; gr.radial_segments = 6; gr.rings = 3; molde("graozinho", gr, "m18_led:FFD79A")
	for k: String in sets: if k in ["S_18_casca", "S_18_teto", "S_18_fora"]: sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if FileAccess.file_exists(a.lib + "/cidade18_mapa.json"): mapa = JSON.parse_string(FileAccess.get_file_as_string(a.lib + "/cidade18_mapa.json"))
	for p in mapa.get("placas", []):
		var o := MeshInstance3D.new(); var g := QuadMesh.new(); g.size = Vector2(p[4], p[4] * .427); o.mesh = g; o.material_override = shader(M17.PLACA, {"folha": folha}); o.position = Vector3(p[0], p[1], p[2]) + Vector3(sin(p[3]), 0, cos(p[3])) * .06; o.rotation.y = p[3]; o.visible = false; cid.add_child(o); placas.append(o)
	for p in mapa.get("lampadas", []):                                       # vitrines e postes: luz quente de verdade, sem sombra
		var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.set_meta("e", p[5]); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
# ---------- porta. graus: 0 fechada; a dobradica fica a direita de quem olha para fora
func porta(graus: float, extra := {}) -> void:
	var th := deg_to_rad(graus); dia = smoothstep(4.0, 62.0, graus); var o := ob("porta18", PORTA, Vector3(0, th, 0)); o.extra_cull_margin = 30
	lente.set_shader_parameter("aberto", th); var U: Dictionary = NOITE18.duplicate(); var D: Dictionary = DIA18
	for k in D: U[k] = Color(U[k]).lerp(Color(D[k]), dia) if D[k] is String else lerpf(U[k], D[k], dia)
	for k in U: if U[k] is Color: U[k] = (U[k] as Color).to_html(false)
	U.merge(extra, true); universo(U)
	for l in luzes: l.light_energy = l.get_meta("e") * lerpf(.72, .40, dia)
func feixe(f: float) -> void: lente.set_shader_parameter("feixe", f)
func fechar18(t: float) -> void:
	super.fechar17(t, 1.0); amb.fog_density = lerpf(.62, .22, dia); amb.fog_depth_begin = foco * 1.3 + 5; amb.fog_depth_end = foco * 1.3 + 70
	sol.shadow_normal_bias = 2.6; sol.directional_shadow_max_distance = clampf(foco * 4.2, 20, 58); sol.shadow_opacity = .96; sol.shadow_blur = 1.5
	var R: Array = REF_N.duplicate(); for i in 5: R[i] = (REF_N[i] as Vector3).lerp(REF_D[i], dia) if i == 3 else Color(REF_N[i]).lerp(Color(REF_D[i]), dia)
	for n: String in mats: if n.begins_with("m16_") or n.begins_with("m18_"): var m: ShaderMaterial = mats[n]; m.set_shader_parameter("r_chao", _v(R[0])); m.set_shader_parameter("r_ceu", _v(R[1])); m.set_shader_parameter("r_luz", _v(R[2])); m.set_shader_parameter("r_dir", R[3]); m.set_shader_parameter("dia", dia); m.set_shader_parameter("tt", t)
	var L := PackedVector4Array(marcas); L.resize(40); var Y := PackedFloat32Array(alturas16); Y.resize(40)
	for n: String in mats: if n.begins_with("m18_"): var m: ShaderMaterial = mats[n]; m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L); m.set_shader_parameter("marca_y", Y)
	recorte.light_color = R[4]
	if "ssao_enabled" in amb: amb.ssao_enabled = false
# ---------- gigante. mao: ponto = onde a pinca fecha; q 0 aberta..1 pinca; giro/inclina/rola em graus
const PINCA := Vector3(-1.95, -4.35, -4.12)
func mao18(ponto_: Vector3, q: float, giro := 0.0, inclina := 0.0, rola := 0.0, ombro := Vector3(-5, 9, 30), e := 1.0) -> Vector3:
	var k := clampf(q, 0, 1) * 12.0; var o := ob("mao_%d" % int(roundf(k)), Vector3.ZERO); var b := Basis.from_euler(Vector3(deg_to_rad(inclina), deg_to_rad(giro), deg_to_rad(rola))) * Basis.from_scale(Vector3.ONE * e)
	var pul := ponto_ - b * PINCA; o.transform = Transform3D(b, pul); o.extra_cull_margin = 5
	var ini := pul + b * Vector3(0, .1, .9); var z := (ombro - ini).normalized(); var x := Vector3.UP.cross(z).normalized(); var m := ob("manga", Vector3.ZERO); m.transform = Transform3D(Basis(x, z.cross(x), z) * Basis.from_scale(Vector3.ONE * e), ini); m.extra_cull_margin = 40; return pul
func gigante(p: Vector3, giro := 0.0, inclina := 0.0, rola := 0.0, olha := Vector3.ZERO, pisca := .22, boca := "riso", sobr := 0.0, e := 1.0) -> void:
	var b := Basis.from_euler(Vector3(deg_to_rad(inclina), deg_to_rad(giro), deg_to_rad(rola))) * Basis.from_scale(Vector3.ONE * e); var K := Transform3D(b, p)
	for n in ["g_cabeca", "g_boca_" + boca]: var o := ob(n, Vector3.ZERO); o.transform = K; o.extra_cull_margin = 5; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sb := ob("g_sobr", Vector3.ZERO); sb.transform = K * Transform3D(Basis(), Vector3(0, sobr, 0)); sb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var c := ob("g_corpo", Vector3.ZERO); c.transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(inclina * .3), deg_to_rad(giro * .4), 0)) * Basis.from_scale(Vector3.ONE * e), p); c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for s in [-1.0, 1.0]:
		var ce := Vector3(s * 2.45, .55, -4.35); var d := (K.affine_inverse() * olha - ce).normalized(); var ax := clampf(asin(clampf(d.y, -1, 1)), -.55, .5); var ay := clampf(atan2(-d.x, -d.z), -.55, .55)
		var ol := ob("g_olho", Vector3.ZERO); ol.transform = K * Transform3D(Basis.from_euler(Vector3(ax, ay, 0)), ce); ol.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var br := ob("g_brilho", Vector3.ZERO); br.transform = K * Transform3D(Basis.from_euler(Vector3(ax, ay, 0) * .45), ce); br.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var pa := ob("g_palpebra", Vector3.ZERO); pa.transform = K * Transform3D(Basis.from_euler(Vector3(lerpf(-.45, 1.05, pisca), 0, 0)), ce); pa.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pa.visible = true
