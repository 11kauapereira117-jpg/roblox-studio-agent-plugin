extends "res://palco14.gd"
# V1.5: o rosto e as juntas de cada boneco vem do arquivo dele.
func abrir_atores(arq := "atores") -> void:
	super.abrir_atores(arq)
	for n in sup12:
		if not geral.has(n) or not geral[n].has("rosto"): continue
		for s in sup12[n]:
			if s[2] == "rosto5":
				var g: Dictionary = geral[n]; var m: ShaderMaterial = s[1].duplicate(); s[1] = m; s[2] = "rosto"; var k: Array = g.rosto
				for c in ["iris", "sobr", "pele"]: m.set_shader_parameter(c, Vector3(g[c][0], g[c][1], g[c][2]))
				m.set_shader_parameter("esc", g.k); m.set_shader_parameter("modo", k[0]); m.set_shader_parameter("jan", k[1]); m.set_shader_parameter("bor", k[2]); m.set_shader_parameter("rug", k[3]); m.set_shader_parameter("alt", k[4])
func sombra_chao(n: String) -> void:                                            # sombra de contato pintada no chao de material n
	var L := PackedVector4Array()
	for x in atores.values():
		if not x.raiz.visible: continue
		L.append(Vector4(x.raiz.position.x, x.raiz.position.z, .62, .34))
		for l in ["E", "D"]: var p: Vector3 = x.ponto("pe" + l, Vector3(0, 0, .02)); L.append(Vector4(p.x, p.z, .24, .62))
	var q := L.size(); L.resize(40); material(n).set_shader_parameter("marca", L); material(n).set_shader_parameter("n_marca", q)
