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

# ---------- universos: a cara do mundo muda por historia (regra tirada das referencias do Gelo); personagem, motor e materiais sao os mesmos
# giro/altura/luz/forca = sol ou lua; amb/ambf = preenchimento; alto/baixo = ceu; nevoa; expo/sat/cont = acabamento; cid = [saturacao, tinta] da cidade;
# manto = [cor, quanto] sobre tudo que olha para cima (neve, areia, farinha...); corpo = [fosco, brilho] do material dos moradores; noite = 0..1 acende janelas; cai = particulas
const UNIVERSOS := {
	"nublado": {"giro": -34, "altura": 46, "luz": "F4F1EA", "forca": .92, "amb": "C6CEDA", "ambf": .66, "alto": "AEB9C6", "baixo": "DDE1E4", "nevoa": "CBD2D9", "expo": 1.14, "sat": 1.12, "cont": 1.08, "cid": [.42, "FFFFFF"]},
	"tarde": {"giro": -26, "altura": 30, "luz": "FFC98E", "forca": 1.22, "amb": "AFA6CF", "ambf": .50, "alto": "8E9CCB", "baixo": "F4C79C", "nevoa": "E9C3A8", "expo": 1.18, "sat": 1.14, "cont": 1.08, "cid": [.70, "FFF4E8"]},
	"noite": {"giro": 38, "altura": 48, "luz": "8FA9E8", "forca": .50, "amb": "4C5F96", "ambf": .52, "alto": "0C1430", "baixo": "26345C", "nevoa": "1C2848", "expo": 1.24, "sat": 1.16, "cont": 1.10, "cid": [.62, "DDE6FF"], "noite": 1.0, "quente": .95},
	"neve": {"giro": -40, "altura": 34, "luz": "FFF3E2", "forca": .86, "amb": "B9C8E4", "ambf": .64, "alto": "9FB2CE", "baixo": "E6ECF4", "nevoa": "D5DEEA", "expo": 1.06, "sat": 1.12, "cont": 1.10, "cid": [.55, "F0F5FF"], "manto": ["EEF3FA", .96], "cai": 1.0},
	"brinquedo": {"giro": -30, "altura": 50, "luz": "FFFFFF", "forca": 1.10, "amb": "CBD6EE", "ambf": .60, "alto": "5FA7E6", "baixo": "CFE6F7", "nevoa": "CFE2F2", "expo": 1.08, "sat": 1.30, "cont": 1.06, "cid": [1.15, "FFFFFF"], "corpo": [.42, 2.4]},
}
var uni := {}
var lamp := OmniLight3D.new()
var flocos := MultiMeshInstance3D.new()
func iniciar(libs: Array) -> void:
	super.iniciar(libs); lamp.shadow_enabled = false; lamp.omni_range = 9; lamp.light_energy = 0; lamp.visible = false; add_child(lamp)
	var e := SphereMesh.new(); e.radius = .022; e.height = .044; e.radial_segments = 6; e.rings = 3; e.material = shader("shader_type spatial; render_mode unshaded; void fragment(){ ALBEDO = vec3(.96,.98,1.); }")
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = e; mm.instance_count = 420; flocos.multimesh = mm; flocos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; flocos.extra_cull_margin = 60; flocos.visible = false; add_child(flocos)
# cenarios trazidos do motor Blender (cenario15.py): textura pintada x cor do vertice, com sombra de contato, manto e cor do universo
const KIT := "shader_type spatial; RENDER uniform sampler2D tex : repeat_enable, filter_linear_mipmap, hint_default_white; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; uniform vec4 marca[40]; uniform int n_marca = 0; uniform float csat = 1.; uniform vec3 ctin = vec3(1.); uniform vec3 cman = vec3(1.); uniform float cqto = 0.; varying vec3 w; varying vec3 nn; void vertex(){ w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; nn = (MODEL_MATRIX*vec4(NORMAL,0.)).xyz; } void fragment(){ vec4 x = texture(tex, UV); if (x.a < .5) discard; vec3 c = x.rgb*COLOR.rgb; float so = 1.; if (nn.y > .6 && w.y < .5) for (int i=0;i<n_marca;i++){ float d = length(w.xz-marca[i].xy)/marca[i].z; if (d<1.) so *= 1.-marca[i].w*smoothstep(1.,.30,d); } float v = texture(ruido, w.xz*.05+w.y*.03).r; c = pow(c, vec3(1.22))*(.84+.18*v); c = mix(vec3(dot(c,vec3(.3,.59,.11))), c, csat)*ctin; c = mix(c, cman*(.90+.14*v), clamp(cqto*smoothstep(.30,.75,normalize(nn).y)*smoothstep(-.10,.30,v+cqto-.6),0.,1.)); ALBEDO = c*so; ROUGHNESS = .86; SPECULAR = .20; EXTRA }"
var kits := []
func carregar(arq: String, vivo := false) -> void:
	if not arq.begins_with("S_"): super.carregar(arq, vivo); return
	var d := GLTFDocument.new(); var e := GLTFState.new(); d.append_from_file(a.lib + "/" + arq + ".glb", e); var c := d.generate_scene(e)
	for o in c.find_children("*", "MeshInstance3D", true, false):
		for i in o.mesh.get_surface_count():
			var m: Material = o.mesh.surface_get_material(i); var n := "K_" + m.resource_name.split(".")[0]
			if not mats.has(n):
				var dupla: bool = ["Leaves", "Vine", "Cloth", "Banner", "folhas", "Grass", "Plant", "Flower"].any(func(q): return q in n)
				mats[n] = shader(KIT.replace("RENDER", "render_mode cull_disabled;" if dupla else "").replace("EXTRA", "EMISSION = c*.9;" if "aceso" in n or "_luz" in n else "")); kits.append(mats[n])
				if m is BaseMaterial3D and m.albedo_texture: mats[n].set_shader_parameter("tex", m.albedo_texture)
			o.mesh.surface_set_material(i, mats[n])
		o.position.y += .062; moldes[String(o.name)] = o
func cena(v: Array) -> void:                                                 # "A" = avenida; "S_nome" = cenario inteiro, vindo em muitas malhas S_nome__0, 1, 2...
	for k: String in sets: sets[k].visible = (k.begins_with("A_") and "A" in v) or k.split("__")[0] in v
func piso_de(x: float, _c: int) -> float: return .062 if absf(x) < 3.95 else .2
func material(n: String) -> Material:
	var novo := not mats.has(n); var m := super.material(n)
	if novo and m is ShaderMaterial:
		var c: String = m.shader.code
		if n in ["piso", "pedra", "parede", "telha"]:                          # cidade: saturacao, tinta e manto do universo
			c = c.replace("pow(1.-d,1.5)", "smoothstep(1.,.30,d)").replace("void fragment(){", "uniform float csat = 1.; uniform vec3 ctin = vec3(1.); uniform vec3 cman = vec3(1.); uniform float cqto = 0.; void fragment(){ ")
			var i := c.find("; ROUGHNESS"); c = c.insert(i, "; ALBEDO = mix(vec3(dot(ALBEDO,vec3(.3,.59,.11))), ALBEDO, csat)*ctin; { float cz = cqto*smoothstep(.30,.75,normalize(nn).y)*smoothstep(-.10,.30,texture(ruido,w.xz*.05).r+cqto-.6); ALBEDO = mix(ALBEDO, cman*(.90+.14*v)*" + ("so" if "float so = 1." in c else "1.") + ", clamp(cz,0.,1.)); }")
			m.shader.code = c
		elif n.ends_with("15") or n.begins_with("casaco_"):                  # moradores: do pano fosco ao brinquedo de plastico
			if "ROUGHNESS = " in c and n != "fundo15": m.shader.code = c.replace("void fragment(){", "uniform float fosco = 1.; uniform float brilho = 1.; void fragment(){").replace(" EMISSION = contorno", " ROUGHNESS *= fosco; SPECULAR = min(1., SPECULAR*brilho); EMISSION = contorno")
	return m
func universo(q, t := 0.0) -> void:                                          # chamar em pose(), depois de cena(). q = nome da tabela ou dicionario com o que mudar ("base" = de onde parte)
	var d: Dictionary = UNIVERSOS[q].duplicate() if q is String else UNIVERSOS[q.get("base", "nublado")].duplicate()
	if q is Dictionary: d.merge(q, true)
	uni = d; noite(float(d.get("noite", 0.0)), 0.0 if d.get("noite", 0.0) > 0 else 0.0)
	sol.rotation_degrees = Vector3(-d.altura, d.giro, 0); sol.light_color = Color(d.luz); sol.light_energy = d.forca; amb.ambient_light_color = Color(d.amb); amb.ambient_light_energy = d.ambf
	amb.background_color = Color(d.baixo); amb.fog_light_color = Color(d.nevoa); ceu12.set_shader_parameter("alto", _v(Color(d.alto))); ceu12.set_shader_parameter("baixo", _v(Color(d.baixo)))
	amb.tonemap_exposure = d.expo; amb.adjustment_saturation = d.sat; amb.adjustment_contrast = d.cont; contra.light_color = Color("DCE6FF"); contra.light_energy = d.get("contra", .50); frente.light_color = Color("FFF0E0"); frente.light_energy = d.get("frente", .14)
	var man: Array = d.get("manto", ["FFFFFF", 0.0]); var co: Array = d.get("corpo", [1.0, 1.0])
	for m: ShaderMaterial in kits + ["piso", "pedra", "parede", "telha"].map(func(n): return material(n)): m.set_shader_parameter("csat", d.cid[0]); m.set_shader_parameter("ctin", _v(Color(d.cid[1]))); m.set_shader_parameter("cman", _v(Color(man[0]))); m.set_shader_parameter("cqto", man[1])
	for n in ["casaco_t", "casaco_b", "calca15", "pele15", "sapato15", "bone15", "aba15"]: var m: ShaderMaterial = material(n); m.set_shader_parameter("fosco", co[0]); m.set_shader_parameter("brilho", co[1])
	var nm: ShaderMaterial = nuvens.multimesh.mesh.material; nm.set_shader_parameter("luz", _v(Color(d.baixo).lerp(Color.WHITE, .55))); nm.set_shader_parameter("sombra", _v(Color(d.alto).lerp(Color(d.baixo), .5)))
	lamp.visible = d.get("quente", 0.0) > 0; lamp.light_color = Color("FFB56A"); lamp.light_energy = d.get("quente", 0.0) * 2.6
	flocos.visible = d.get("cai", 0.0) > 0
	if flocos.visible:
		for i in 420:
			var f := fposmod(h(i, 3) - t * (.055 + .03 * h(i, 5)), 1.0); flocos.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (.6 + .9 * h(i, 6))), Vector3((h(i, 1) - .5) * 16 + .5 * sin(t * .9 + i), f * 9, (h(i, 2) - .5) * 20 + .4 * cos(t * .7 + i))))
func mancha(p: Vector3, r: float, f := .5, chao := .062) -> void:            # o sapato em bloco cobria a sombra feita para o pe antigo: ela cresce ate aparecer em volta da sola
	if r < .56: r *= 1.55; f = minf(.78, f * 1.40)
	super.mancha(p, r, f, chao)
func fechar(t: float) -> void:
	super.fechar(t)
	var L := PackedVector4Array(marcas); L.resize(40)
	for m: ShaderMaterial in kits + [material("piso"), material("pedra")]: m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L)
	if lamp.visible: var fr := -cam.global_basis.z; lamp.position = cam.global_position + fr * foco + Vector3(cam.global_basis.x.x * 1.9, 2.1, cam.global_basis.x.z * 1.9)      # luz de poste do lado de quem esta em foco
	if flocos.visible: flocos.position = Vector3(cam.global_position.x, 0, cam.global_position.z) - Vector3(cam.global_basis.z.x, 0, cam.global_basis.z.z) * 7
