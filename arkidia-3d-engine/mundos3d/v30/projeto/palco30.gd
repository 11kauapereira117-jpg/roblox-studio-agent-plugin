extends "res://palco28.gd"
# V3.0: escola, festa, jardim a noite e rua de fim de tarde. V2.0 a V2.9 continuam iguais.
const ESC := {"giro": -32, "altura": 50, "luz": "FFE6BC", "forca": 2.2, "amb": "9ABCF0", "ambf": .62, "alto": "7AA8E0", "baixo": "D8C8A8", "nevoa": "E0D4BC", "expo": .96, "sat": 1.06, "cont": 1.09, "contra": .7, "frente": .55}
const FES := {"giro": 26, "altura": 50, "luz": "FFC8A0", "forca": 1.55, "amb": "8A72E0", "ambf": .74, "alto": "3A3080", "baixo": "8A5A9A", "nevoa": "5A4690", "expo": 1.04, "sat": 1.08, "cont": 1.08, "contra": 1.0, "frente": .85}
const NOI := {"giro": 34, "altura": 44, "luz": "A8BCFF", "forca": 1.25, "amb": "6A78D8", "ambf": .70, "alto": "1E2460", "baixo": "4A4A80", "nevoa": "3A3E80", "expo": 1.10, "sat": 1.06, "cont": 1.07, "contra": 1.0, "frente": .80}
func iniciar(libs: Array) -> void:
	MUNDOS.merge({"escola": mundo_(["S_25_escola", "S_25_tetoescola"], ESC, {}, .8, .10), "festa": mundo_(["S_25_festa", "S_25_tetofesta"], FES, {}, .2, .14), "jardim": mundo_(["S_30_jardim", "S_30_ceu"], NOI, {}, .15, .14),
		"tardinha": mundo_(["S_24_rua", "S_24_ceu", "S_25_predios"], DIA, {"giro": -52, "altura": 34, "luz": "FFC48A", "forca": 2.4, "amb": "A8A0EC", "ambf": .60, "alto": "7A94E0", "baixo": "FFD8B0", "nevoa": "FFD0B0", "frente": .55})})
	super.iniciar(libs)
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("30") or not FileAccess.file_exists(arq): continue
		var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq)); var dono: String = "S_30_jardim" if k == "jardim30" else "S_25_" + k.trim_suffix("30"); mapas[dono] = m
		for p in m.lampadas: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.light_energy = p[5]; l.set_meta("e", p[5]); l.set_meta("set", dono); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
	for k: String in sets: if k == "S_30_ceu": sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
