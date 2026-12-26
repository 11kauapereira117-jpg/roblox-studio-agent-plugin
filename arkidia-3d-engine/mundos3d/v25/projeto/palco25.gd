extends "res://palco24.gd"
# V2.5: sombras vivas, elo com a pessoa e cinco lugares (sala, escritorio, apto, academia, praca). V2.0 a V2.4 continuam iguais.
const M25 := preload("res://materiais25.gd")
const RD := ["6A5A4A", "FFE8C8", "FFF0D0", Vector3(-.45, .60, .66), "FFE8C8"]
const MUNDOS25 := {
	"rua25": {"cenario": ["S_24_rua", "S_24_ceu", "S_25_predios"], "dia": 1.0, "luz": {"giro": -40, "altura": 56, "luz": "FFEAC0", "forca": 2.65, "amb": "8FB8FF", "ambf": .60, "alto": "4AA4F4", "baixo": "FFE2B4", "nevoa": "C4E2FA", "expo": 1.0, "sat": 1.15, "cont": 1.07, "contra": .5, "frente": .30}, "ref": ["7A7060", "BFE0FF", "FFF4D8", Vector3(-.50, .60, .60), "FFF0D0"], "nevoa": .20},
	"praca": {"cenario": ["S_25_praca", "S_24_ceu"], "dia": 1.0, "luz": {"giro": 36, "altura": 54, "luz": "FFEAC0", "forca": 2.65, "amb": "8FB8FF", "ambf": .60, "alto": "4AA4F4", "baixo": "FFE2B4", "nevoa": "C4E2FA", "expo": 1.0, "sat": 1.15, "cont": 1.07, "contra": .5, "frente": .30}, "ref": ["7A7060", "BFE0FF", "FFF4D8", Vector3(-.50, .60, .60), "FFF0D0"], "nevoa": .20},
	"sala": {"cenario": ["S_25_sala", "S_25_tetosala"], "dia": .6, "luz": {"giro": -30, "altura": 50, "luz": "FFE2B0", "forca": 2.2, "amb": "9AB0E8", "ambf": .66, "alto": "6A8AC0", "baixo": "D8A878", "nevoa": "D8B890", "expo": 1.0, "sat": 1.12, "cont": 1.06, "contra": .5, "frente": .6}, "ref": RD, "nevoa": .12},
	"escritorio": {"cenario": ["S_25_escritorio", "S_25_tetoescritorio"], "dia": .8, "luz": {"giro": 32, "altura": 52, "luz": "FFF0D0", "forca": 2.2, "amb": "9ABCF0", "ambf": .68, "alto": "7AA8E0", "baixo": "D8C8A8", "nevoa": "C8D8E8", "expo": 1.0, "sat": 1.12, "cont": 1.06, "contra": .5, "frente": .6}, "ref": RD, "nevoa": .12},
	"apto": {"cenario": ["S_25_apto", "S_25_tetoapto"], "dia": .2, "luz": {"giro": -28, "altura": 48, "luz": "FFC890", "forca": 1.9, "amb": "8A80E0", "ambf": .74, "alto": "3A3A80", "baixo": "7A5A9A", "nevoa": "6A5A9A", "expo": 1.05, "sat": 1.14, "cont": 1.06, "contra": .9, "frente": .9}, "ref": RD, "nevoa": .12},
	"academia": {"cenario": ["S_25_academia", "S_25_tetoacademia"], "dia": .8, "luz": {"giro": -34, "altura": 52, "luz": "FFEBC4", "forca": 2.2, "amb": "90B0F0", "ambf": .66, "alto": "6A9AE0", "baixo": "D8B080", "nevoa": "E0C8A0", "expo": 1.0, "sat": 1.12, "cont": 1.07, "contra": .7, "frente": .6}, "ref": RD, "nevoa": .12}}

func iniciar(libs: Array) -> void:
	MUNDOS.merge(MUNDOS25); super.iniciar(libs)
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("25") or not FileAccess.file_exists(arq): continue
		var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq)); var dono: String = "S_25_" + k.trim_suffix("25"); mapas[dono] = m
		for p in m.lampadas: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.light_energy = p[5]; l.set_meta("e", p[5]); l.set_meta("set", dono); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M25.COD.has(q[0]):
		var x := shader(M25.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		mats[n] = x; return x
	return super.material(n)
var beira25: ShaderMaterial
func veste_sombra(x) -> void:                                               # beirada clara: a silhueta le em qualquer fundo
	if x.has_meta("s25"): return
	if beira25 == null: beira25 = shader(M25.BEIRA)
	x.set_meta("s25", true)
	for o in x.malhas: o.material_overlay = beira25
