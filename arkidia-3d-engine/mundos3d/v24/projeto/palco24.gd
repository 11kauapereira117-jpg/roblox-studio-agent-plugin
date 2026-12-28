extends "res://palco23.gd"
# V2.4: rua brasileira, buraco no asfalto, desenho de giz que vira objeto. V2.0 a V2.3 continuam iguais.
const M24 := preload("res://materiais24.gd")
const MUNDOS24 := {
	"rua": {"cenario": ["S_24_rua", "S_24_ceu"], "dia": 1.0, "luz": {"giro": -40, "altura": 56, "luz": "FFEAC0", "forca": 2.65, "amb": "8FB8FF", "ambf": .60, "alto": "4AA4F4", "baixo": "FFE2B4", "nevoa": "C4E2FA", "expo": 1.0, "sat": 1.15, "cont": 1.07, "contra": .5, "frente": .30}, "ref": ["7A7060", "BFE0FF", "FFF4D8", Vector3(-.50, .60, .60), "FFF0D0"], "nevoa": .20}}
var furos := []
var tracos := []
var traco_n := 0
var cascas := []
var casca_n := 0

func iniciar(libs: Array) -> void:
	MUNDOS.merge(MUNDOS24); super.iniciar(libs)
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("24") or not FileAccess.file_exists(arq): continue
		var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq)); var dono: String = "S_24_" + k.trim_suffix("24"); mapas[dono] = m
		for p in m.lampadas: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.light_energy = p[5]; l.set_meta("e", p[5]); l.set_meta("set", dono); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
	for k: String in sets: if k.begins_with("S_24_ceu"): sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M24.COD.has(q[0]):
		var x := shader(M24.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		mats[n] = x; return x
	return super.material(n)
func limpar() -> void:
	super.limpar(); furos = []; traco_n = 0; casca_n = 0
	for o in cascas: if is_instance_valid(o[0]): o[0].material_overlay = null
	for g in tracos: g.visible = false
func veste_giz(o: MeshInstance3D, quanto: float) -> void:                        # veste o objeto de giz (1 = todo riscado, 0 = de verdade)
	if quanto <= .01: return
	if casca_n >= cascas.size(): cascas.append([o, shader(M24.CASCA)])
	var c: Array = cascas[casca_n]; casca_n += 1; c[0] = o; c[1].set_shader_parameter("quanto", quanto); o.material_overlay = c[1]
# ---------- risco: fita de giz desenhada ate a fracao u. L = lista de [cor, grossura, [[x,y],...]] no plano do desenho; T leva para o mundo (z do desenho = para fora da superficie). Devolve a ponta
func risco(L: Array, T: Transform3D, u: float, luz: float, t: float, some := 0.0) -> Vector3:
	var tot := 0.0
	for l in L:
		var d := 0.0
		for i in range(1, l[2].size()): d += Vector2(l[2][i][0] - l[2][i - 1][0], l[2][i][1] - l[2][i - 1][1]).length()
		tot += d
	if traco_n >= tracos.size(): var n := MeshInstance3D.new(); n.mesh = ImmediateMesh.new(); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 20; cid.add_child(n); tracos.append(n)
	var g: MeshInstance3D = tracos[traco_n]; traco_n += 1; g.visible = u > .002; var im: ImmediateMesh = g.mesh; im.clear_surfaces(); var falta := tot * u; var corta := tot * some; var ponta := T * Vector3(L[0][2][0][0], L[0][2][0][1], 0)
	if u <= .002: return ponta
	g.material_override = material("m24_gizluz" if luz > .5 else "m24_giz"); im.surface_begin(Mesh.PRIMITIVE_TRIANGLES); var N := T.basis.z.normalized(); var j := 0; var pos := false
	for l in L:
		var cor := Color(l[0]).srgb_to_linear(); var P: Array = l[2]; var seg := 0
		for i in range(1, P.size()):
			if falta <= 0: break
			var a_ := Vector2(P[i - 1][0], P[i - 1][1]); var b_ := Vector2(P[i][0], P[i][1]); var d := a_.distance_to(b_); var f := minf(1, falta / maxf(d, 1e-5)); falta -= d; b_ = a_.lerp(b_, f); var antes := corta; corta -= d; seg += 1
			ponta = T * Vector3(b_.x, b_.y, 0)
			if antes >= d * f or d < 1e-5: continue
			var dir := (b_ - a_).normalized(); var la := Vector2(-dir.y, dir.x); var w0: float = l[1] * (.85 + .3 * h(seg + j * 17, 3)); var w1: float = l[1] * (.85 + .3 * h(seg + 1 + j * 17, 3)); var z := .012 + .002 * j
			a_ -= dir * l[1] * .3; var q := [a_ + la * w0, a_ - la * w0, b_ - la * w1, b_ + la * w1]
			for k in [0, 1, 2, 0, 2, 3]: im.surface_set_normal(N); im.surface_set_color(cor); im.surface_set_uv(Vector2.ZERO); im.surface_add_vertex(T * Vector3(q[k].x, q[k].y, 0) + N * z); pos = true
			for k in [0, 2, 1, 0, 3, 2]: im.surface_set_normal(N); im.surface_set_color(cor); im.surface_set_uv(Vector2.ZERO); im.surface_add_vertex(T * Vector3(q[k].x, q[k].y, 0) + N * z)
		j += 1
	if not pos: im.surface_set_normal(N); im.surface_add_vertex(ponta); im.surface_add_vertex(ponta); im.surface_add_vertex(ponta)
	im.surface_end(); return ponta
func fechar20(t: float) -> void:
	super.fechar20(t); var F := PackedVector4Array(); for i in 3: F.append(furos[i] if i < furos.size() else Vector4.ZERO)
	var R: Array = MUNDOS[mundo].get("ref", ["8D6C4C", "BFD0E8", "FFF0D0", Vector3(-.45, .55, .70), "FFE0B0"]); var L := PackedVector4Array(marcas); L.resize(40); var Y := PackedFloat32Array(alturas16); Y.resize(40)
	if MUNDOS24.has(mundo): amb.fog_density = MUNDOS[mundo].nevoa; amb.fog_depth_begin = foco * 1.6 + 8; amb.fog_depth_end = 150; sol.directional_shadow_max_distance = clampf(foco * 3.2, 22, 70)
	for n: String in mats:
		if not n.begins_with("m24_"): continue
		var m: ShaderMaterial = mats[n]; m.set_shader_parameter("furo", F); m.set_shader_parameter("r_chao", _v(Color(R[0]))); m.set_shader_parameter("r_ceu", _v(Color(R[1]))); m.set_shader_parameter("r_luz", _v(Color(R[2]))); m.set_shader_parameter("r_dir", R[3]); m.set_shader_parameter("dia", dia); m.set_shader_parameter("tt", t); m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L); m.set_shader_parameter("marca_y", Y)
