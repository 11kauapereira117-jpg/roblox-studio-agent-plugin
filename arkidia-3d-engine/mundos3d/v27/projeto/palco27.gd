extends "res://palco26.gd"
# V2.7: estadio, gramado visto do chao, jogador por dentro (5 andares), oficina e vestiario. V2.0 a V2.6 continuam iguais.
const M27 := preload("res://materiais27.gd")
const RD27 := ["6A5A4A", "FFE8C8", "FFF0D0", Vector3(-.45, .60, .66), "FFE8C8"]
const DIA := {"giro": -38, "altura": 38, "luz": "FFE2B4", "forca": 2.45, "amb": "8CA8EC", "ambf": .46, "alto": "8CC6F2", "baixo": "EEF4F6", "nevoa": "CFE2F4", "expo": .90, "sat": 1.07, "cont": 1.12, "contra": .80, "frente": .40}
const DENTRO := {"giro": 24, "altura": 46, "luz": "FFE0A8", "forca": 1.75, "amb": "9A84D8", "ambf": .40, "alto": "4A4488", "baixo": "8A6A9A", "nevoa": "8A6A78", "expo": .90, "sat": 1.08, "cont": 1.13, "contra": .7, "frente": .75}
func mundo_(cs: Array, luz: Dictionary, mais := {}, dia := 1.0, nev := .20) -> Dictionary:
	var l := luz.duplicate(); l.merge(mais, true); return {"cenario": cs, "dia": dia, "luz": l, "ref": ["7A7060", "BFE0FF", "FFF4D8", Vector3(-.50, .60, .60), "FFF0D0"] if dia > .9 else RD27, "nevoa": nev}
func iniciar(libs: Array) -> void:
	MUNDOS.merge({"estadio": mundo_(["S_27_estadio", "S_27_ceu"], DIA), "tarde": mundo_(["S_27_estadio", "S_27_ceu"], DIA, {"giro": -58, "altura": 30, "luz": "FFC078", "forca": 2.5, "amb": "A8A8EC", "alto": "8AA8E8", "baixo": "FFE0B8", "nevoa": "FFDCB8"}), "grama": mundo_(["S_27_grama", "S_27_ceu"], DIA, {}, 1.0, .5),
		"tunel": mundo_(["S_27_estadio", "S_27_ceu"], DIA, {"ambf": .95, "frente": .8}),
		"torso": mundo_(["S_27_torso", "S_27_fundo_torso"], DENTRO, {}, .3, .06), "peito": mundo_(["S_27_peito", "S_27_fundo_peito"], DENTRO, {}, .3, .06), "cabeca": mundo_(["S_27_cabeca", "S_27_fundo_cabeca"], DENTRO, {"forca": 1.7}, .4, .06), "pernas": mundo_(["S_27_pernas", "S_27_fundo_pernas"], DENTRO, {}, .3, .06), "pe": mundo_(["S_27_pe", "S_27_fundo_pe"], DENTRO, {"forca": 1.35}, .3, .06),
		"oficina": mundo_(["S_27_oficina"], DIA, {"giro": 30, "luz": "FFDCA0", "forca": 1.8, "amb": "A8A0E0", "alto": "7A8AC8", "baixo": "D8A878", "nevoa": "D8B898"}, .7, .15), "vestiario": mundo_(["S_27_vestiario", "S_27_tetovest"], DIA, {"giro": 26, "forca": 1.9, "ambf": .74, "nevoa": "E8DCC8"}, .8, .1)})
	super.iniciar(libs)
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("27") or not FileAccess.file_exists(arq): continue
		var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq)); var dono: String = "S_27_" + k.trim_suffix("27"); mapas[dono] = m
		for p in m.lampadas: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.light_energy = p[5]; l.set_meta("e", p[5]); l.set_meta("set", dono); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M27.COD.has(q[0]): var x := shader(M27.COD[q[0]]); mats[n] = x; return x
	return super.material(n)
func fechar20(t: float) -> void:
	super.fechar20(t); if mats.has("m27_rede"): mats["m27_rede"].set_shader_parameter("tt", t)
