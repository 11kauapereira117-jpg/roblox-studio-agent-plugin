extends "res://palco22.gd"
# V2.3: mundos em escala de gigante (vale, floresta, muralha) e a multidao que forma o corpo. V2.0 a V2.2 continuam iguais.
const M23 := preload("res://materiais23.gd")
const Multidao := preload("res://multidao23.gd")
const MUNDOS23 := {
	"vale": {"cenario": ["S_23_vale", "S_23_ceu"], "dia": 1.0, "luz": {"giro": -46, "altura": 42, "luz": "FFE9BC", "forca": 2.75, "amb": "8FB4FF", "ambf": .60, "alto": "3F9CF0", "baixo": "FFE3B4", "nevoa": "BFDCF6", "expo": 1.0, "sat": 1.15, "cont": 1.06, "contra": .5, "frente": .28}, "ref": ["7A7060", "BFE0FF", "FFF4D8", Vector3(-.50, .60, .60), "FFF0D0"], "nevoa": .42},
	"floresta": {"cenario": ["S_23_floresta", "S_23_ceu"], "dia": 1.0, "luz": {"giro": 36, "altura": 48, "luz": "FFEDB4", "forca": 2.7, "amb": "7FC0D8", "ambf": .60, "alto": "58B0E8", "baixo": "DCEBB0", "nevoa": "A9D6C0", "expo": 1.0, "sat": 1.14, "cont": 1.07, "contra": .6, "frente": .28}, "ref": ["5A7A3A", "CFEAFF", "FFF6D8", Vector3(-.55, .55, .60), "FFF4D0"], "nevoa": .55},
	"muralha": {"cenario": ["S_23_muralha", "S_23_ceu"], "dia": 1.0, "luz": {"giro": -38, "altura": 44, "luz": "FFDFA2", "forca": 2.8, "amb": "98AEFA", "ambf": .60, "alto": "4FA0EC", "baixo": "FFD8A4", "nevoa": "F2DCC0", "expo": 1.0, "sat": 1.15, "cont": 1.06, "contra": .6, "frente": .30}, "ref": ["7A6A4A", "CFE0FF", "FFEEC8", Vector3(-.55, .50, .65), "FFE8C0"], "nevoa": .35}}
var multidao: RefCounted

func iniciar(libs: Array) -> void:
	MUNDOS.merge(MUNDOS23); super.iniciar(libs)
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("23") or not FileAccess.file_exists(arq): continue
		mapas["S_23_" + k.trim_suffix("23")] = JSON.parse_string(FileAccess.get_file_as_string(arq))
	for k: String in sets: if k.begins_with("S_23_ceu"): sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	multidao = Multidao.new(ruido21); cid.add_child(multidao.no)
func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M23.COD.has(q[0]):
		var x := shader(M23.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		mats[n] = x; return x
	return super.material(n)
func fechar20(t: float) -> void:
	super.fechar20(t); if not MUNDOS23.has(mundo): return
	var R: Array = MUNDOS[mundo].ref; var L := PackedVector4Array(marcas); L.resize(40); var Y := PackedFloat32Array(alturas16); Y.resize(40); amb.fog_density = MUNDOS[mundo].nevoa; amb.fog_depth_begin = foco * 1.4 + 10; amb.fog_depth_end = foco * 1.4 + 420; sol.directional_shadow_max_distance = clampf(foco * 2.6, 24, 330)
	for n: String in mats:
		if not n.begins_with("m23_"): continue
		var m: ShaderMaterial = mats[n]; m.set_shader_parameter("r_chao", _v(Color(R[0]))); m.set_shader_parameter("r_ceu", _v(Color(R[1]))); m.set_shader_parameter("r_luz", _v(Color(R[2]))); m.set_shader_parameter("r_dir", R[3]); m.set_shader_parameter("dia", dia); m.set_shader_parameter("tt", t); m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L); m.set_shader_parameter("marca_y", Y)
