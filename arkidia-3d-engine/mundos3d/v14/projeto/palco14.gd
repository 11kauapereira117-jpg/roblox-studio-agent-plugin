extends "res://palco13.gd"
# V1.4: cada boneco simples traz as proprias juntas; o resto do motor nao muda.
const ACAB := {"MODELO_A": [0.0, .20, .16, .40, 1.135], "MODELO_B": [1.0, .0, .2, .78, 1.125], "MODELO_C": [2.0, .26, .07, .22, 1.0]}      # modo do olho, reflexo, borda, rugosidade, altura do rosto
var geral := {}
func abrir_atores(arq := "atores") -> void:
	super.abrir_atores(arq); geral = JSON.parse_string(FileAccess.get_file_as_string(a.lib + "/%s.json" % arq)).gente
	for n in sup12:
		if not geral.has(n): continue
		for s in sup12[n]:
			if s[2] == "rosto4":
				var g: Dictionary = geral[n]; var m: ShaderMaterial = s[1].duplicate(); s[1] = m; s[2] = "rosto"; var k: Array = ACAB[n]
				for c in ["iris", "sobr", "pele"]: m.set_shader_parameter(c, Vector3(g[c][0], g[c][1], g[c][2]))
				m.set_shader_parameter("esc", g.k); m.set_shader_parameter("modo", k[0]); m.set_shader_parameter("jan", k[1]); m.set_shader_parameter("bor", k[2]); m.set_shader_parameter("rug", k[3]); m.set_shader_parameter("alt", k[4])
func ator(chave: String, tipo: String, semente := 0.0) -> Ator:
	if not atores.has(chave) and geral.has(tipo) and geral[tipo].has("junta"):
		var j: Dictionary = ix.duplicate(); j.junta = geral[tipo].junta
		var x := Ator.new(j, tipo, sup12[tipo], mats, semente); cid.add_child(x.raiz); atores[chave] = x
	return super.ator(chave, tipo, semente)
