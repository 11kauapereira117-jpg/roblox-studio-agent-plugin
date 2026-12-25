extends "res://palco21.gd"
# V2.2: o palco ganha cachorros (caes_RACA.bin/json), coleira de gente, guia com tensao e os mundos dos cachorros. V2.0 e V2.1 continuam iguais.
const M22 := preload("res://materiais22.gd")
const Cao := preload("res://cao22.gd")
const MUNDOS22 := {
	"adocao": {"cenario": ["S_22_adocao", "S_22_tetoadocao"], "dia": .5, "luz": {"giro": -30, "altura": 48, "luz": "FFE6BE", "forca": 1.98, "amb": "9AB4F0", "ambf": .64, "alto": "8AA8E8", "baixo": "E0C090", "nevoa": "BFD0E8", "expo": 1.0, "sat": 1.12, "cont": 1.06, "contra": .5, "frente": .32}, "ref": ["6A5A48", "D8E8FA", "FFF0D0", Vector3(-.50, .55, .65), "FFE8C8"], "nevoa": .12},
	"lar": {"cenario": ["S_22_lar", "S_22_tetolar"], "dia": .5, "luz": {"giro": -34, "altura": 44, "luz": "FFD59A", "forca": 2.16, "amb": "8C8CE0", "ambf": .62, "alto": "5A5AB0", "baixo": "C08A6A", "nevoa": "C89888", "expo": 1.0, "sat": 1.12, "cont": 1.06, "contra": .5, "frente": .32}, "ref": ["6A4030", "D8C8E8", "FFE4B0", Vector3(-.45, .55, .70), "FFD8A8"], "nevoa": .10},
	"bairro": {"cenario": ["S_22_bairro", "S_22_ceu"], "dia": 1.0, "luz": {"giro": -42, "altura": 46, "luz": "FFEBC2", "forca": 2.55, "amb": "8FB8FF", "ambf": .60, "alto": "4FA8F4", "baixo": "FFE0B0", "nevoa": "BFE0FA", "expo": 1.0, "sat": 1.14, "cont": 1.06, "contra": .5, "frente": .28}, "ref": ["7A7060", "BFE0FF", "FFF4D8", Vector3(-.50, .60, .60), "FFF0D0"], "nevoa": .16},
	"parque": {"cenario": ["S_22_parque", "S_22_ceu"], "dia": 1.0, "luz": {"giro": 38, "altura": 50, "luz": "FFF0C4", "forca": 2.8, "amb": "8FC4F8", "ambf": .62, "alto": "58B4F8", "baixo": "E8F0B0", "nevoa": "CFEAF0", "expo": 1.0, "sat": 1.14, "cont": 1.05, "contra": .5, "frente": .28}, "ref": ["5A7A3A", "CFEAFF", "FFF6D8", Vector3(-.55, .55, .60), "FFF4D0"], "nevoa": .18},
	"canil": {"cenario": ["S_22_canil", "S_22_tetocanil"], "dia": .1, "luz": {"giro": 30, "altura": 52, "luz": "A8C0FF", "forca": 1.7, "amb": "6A78D8", "ambf": .80, "alto": "24306A", "baixo": "3A3A6A", "nevoa": "2E3A70", "expo": 1.05, "sat": 1.12, "cont": 1.07, "contra": .9, "frente": 1.0}, "ref": ["2A2A48", "6A80C8", "FFC880", Vector3(-.40, .55, .70), "BFD0FF"], "nevoa": .35},
	"arena": {"cenario": ["S_22_arena", "S_22_ceu"], "dia": 1.0, "luz": {"giro": -50, "altura": 38, "luz": "FFD898", "forca": 3.0, "amb": "9AA8F8", "ambf": .60, "alto": "5A9CF0", "baixo": "FFD0A0", "nevoa": "F4D8C0", "expo": 1.0, "sat": 1.16, "cont": 1.06, "contra": .6, "frente": .28}, "ref": ["7A6A3A", "CFE0FF", "FFE8B8", Vector3(-.55, .45, .70), "FFE0B0"], "nevoa": .18}}
var racas := {}
var caes := {}
var guias := []
var guia_n := 0
var bola22: SphereMesh

func iniciar(libs: Array) -> void:
	MUNDOS.merge(MUNDOS22); var L := []; for k: String in libs: if not k.ends_with("22"): L.append(k)
	bola22 = SphereMesh.new(); bola22.radius = 1; bola22.height = 2; bola22.radial_segments = 32; bola22.rings = 20; super.iniciar(libs)
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("22") or not FileAccess.file_exists(arq): continue
		var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq)); var dono: String = "S_22_" + k.trim_suffix("22"); mapas[dono] = m
		for p in m.lampadas: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.light_energy = p[5]; l.set_meta("e", p[5]); l.set_meta("set", p[6] if p.size() > 6 else dono); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
	for k: String in sets: if k.begins_with("S_22_teto") or k.begins_with("S_22_ceu"): sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M22.COD.has(q[0]):
		var x := shader(M22.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		mats[n] = x; return x
	return super.material(n)
func raca(r: String) -> Dictionary:                                         # abre a raca na primeira vez que ela aparece
	if racas.has(r): return racas[r]
	var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a.lib + "/caes_%s.json" % r)); var b := FileAccess.get_file_as_bytes(a.lib + "/caes_%s.bin" % r); f.malhas = []
	for s in f.sup:
		var q := int(s.n); var A := []; A.resize(Mesh.ARRAY_MAX); var v3_ := func(o): return b.slice(int(o), int(o) + q * 12).to_vector3_array()
		A[Mesh.ARRAY_VERTEX] = v3_.call(s.v); A[Mesh.ARRAY_NORMAL] = v3_.call(s.no); A[Mesh.ARRAY_COLOR] = b.slice(int(s.c), int(s.c) + q * 16).to_color_array(); A[Mesh.ARRAY_TEX_UV] = b.slice(int(s.uv), int(s.uv) + q * 8).to_vector2_array(); A[Mesh.ARRAY_TEX_UV2] = b.slice(int(s.uv2), int(s.uv2) + q * 8).to_vector2_array()
		A[Mesh.ARRAY_BONES] = b.slice(int(s.b), int(s.b) + q * 16).to_int32_array(); A[Mesh.ARRAY_WEIGHTS] = b.slice(int(s.w), int(s.w) + q * 16).to_float32_array(); A[Mesh.ARRAY_INDEX] = b.slice(int(s.ix), int(s.ix) + int(s.i) * 4).to_int32_array()
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); m.custom_aabb = AABB(Vector3(-1, -.6, -1.6) * f.H * 1.8, Vector3(2, 3, 3.2) * f.H * 1.8); f.malhas.append([m, s.mat, s.tag])
	f.bola = bola22; f.olho = shader(M22.OLHO, {"iris": Vector3(f.iris[0], f.iris[1], f.iris[2]), "pele": Vector3(f.palpebra[0], f.palpebra[1], f.palpebra[2])}); var so := CapsuleMesh.new(); so.radius = .17; so.height = 1.25; so.radial_segments = 12; so.rings = 4; var am := ArrayMesh.new(); var ar := so.get_mesh_arrays(); var V: PackedVector3Array = ar[0]; var N: PackedVector3Array = ar[1]
	for i in V.size(): var p := V[i]; V[i] = Vector3(-p.y, p.x - .28 * p.y * p.y, p.z * .7); N[i] = Vector3(-N[i].y, N[i].x, N[i].z)                          # capsula deitada e arqueada
	ar[0] = V; ar[1] = N; am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); f.sobrancelha = am; racas[r] = f; return f
func cao(chave: String, r: String, veste: Array, semente := 0.0) -> Cao:
	if not caes.has(chave): var x := Cao.new(raca(r), veste, material, semente); cid.add_child(x.raiz); caes[chave] = x
	return caes[chave]
func limpar() -> void:
	super.limpar(); guia_n = 0
	for x: Cao in caes.values(): x.raiz.visible = false
	for g in guias: g.visible = false
# ---------- guia: fita entre dois pontos. comp = comprimento dela; sobra vira barriga, falta vira linha reta. treme quando esticada
func guia(p: Vector3, q: Vector3, comp: float, cor: String, t: float, grossa := .013, chao := .075) -> void:
	if guia_n >= guias.size(): var n := MeshInstance3D.new(); n.mesh = ImmediateMesh.new(); n.extra_cull_margin = 4; cid.add_child(n); guias.append(n)
	var g: MeshInstance3D = guias[guia_n]; guia_n += 1; g.visible = true; g.material_override = material("m22_couro:" + cor); var d := p.distance_to(q); var fo := maxf(0.0, comp - d); var bar := sqrt(fo * (comp + d)) * .55; var es := 1.0 - smoothstep(0.0, .10, fo); var im: ImmediateMesh = g.mesh; im.clear_surfaces(); im.surface_begin(Mesh.PRIMITIVE_TRIANGLES); im.surface_set_color(Color.WHITE)
	var N := 18; var K := 7; var P := []; var la := (q - p).cross(Vector3.UP); la = la.normalized() if la.length() > .01 else Vector3.RIGHT
	for i in N + 1: var u := i / float(N); var y := p.lerp(q, u) + Vector3.DOWN * bar * 4 * u * (1 - u) + (la * .006 + Vector3.UP * .008) * es * sin(t * 55 + u * 9) * sin(PI * u); y.y = maxf(y.y, minf(chao, minf(p.y, q.y))); P.append(y)
	for i in N:
		for j in K:
			for z in [[0, 0], [1, 1], [0, 1], [0, 0], [1, 0], [1, 1]]:
				var c: int = i + z[0]; var tg: Vector3 = (P[mini(c + 1, N)] - P[maxi(c - 1, 0)]).normalized(); var x := tg.cross(Vector3.UP); x = x.normalized() if x.length() > .02 else la; var y := x.cross(tg); var an: float = TAU * (j + z[1]) / K; var n := x * cos(an) + y * sin(an); im.surface_set_normal(n); im.surface_set_uv(Vector2(c * .1, an)); im.surface_set_uv2(Vector2(u_(c, N), 0)); im.surface_add_vertex(P[c] + (x * cos(an) * 1.5 + y * sin(an) * .7) * grossa)
	im.surface_end()
func u_(c: int, n: int) -> float: return c / float(n)
func fechar20(t: float) -> void:
	super.fechar20(t); var R: Array = MUNDOS[mundo].get("ref", ["8D6C4C", "BFD0E8", "FFF0D0", Vector3(-.45, .55, .70), "FFE0B0"]); var L := PackedVector4Array(marcas); L.resize(40); var Y := PackedFloat32Array(alturas16); Y.resize(40)
	for n: String in mats:
		if not n.begins_with("m22_"): continue
		var m: ShaderMaterial = mats[n]; m.set_shader_parameter("r_chao", _v(Color(R[0]))); m.set_shader_parameter("r_ceu", _v(Color(R[1]))); m.set_shader_parameter("r_luz", _v(Color(R[2]))); m.set_shader_parameter("r_dir", R[3]); m.set_shader_parameter("dia", dia); m.set_shader_parameter("tt", t); m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L); m.set_shader_parameter("marca_y", Y)
