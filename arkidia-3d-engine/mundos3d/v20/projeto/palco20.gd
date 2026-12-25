extends "res://palco18.gd"
# V2.0: varios mundos no mesmo motor (cada um com luz, reflexo e neblina proprios), etiquetas impressas, material de neve/gelo/filme. V1.5 a V1.8 continuam iguais.
const M20 := preload("res://materiais20.gd")
const CID18 := ["S_18_a", "S_18_b", "S_18_c", "S_18_d", "S_18_e", "S_18_f", "S_18_g", "S_18_h", "S_18_i", "S_18_j", "S_18_k", "S_18_l", "S_18_m", "S_18_n", "S_18_rua", "S_18_piso", "S_18_casca", "S_18_teto", "S_18_fundo"]
const MUNDOS := {
	"geladeira": {"cenario": CID18},
	"casa": {"cenario": ["S_20_casa", "S_20_tetocasa"], "dia": .5, "luz": {"giro": -28, "altura": 47, "luz": "FFD7A0", "forca": 2.1, "amb": "7C7AD0", "ambf": .62, "alto": "3A3A80", "baixo": "6A5A9A", "nevoa": "8A6A8A", "expo": 1.0, "sat": 1.10, "cont": 1.05, "contra": .5, "frente": .34}, "ref": ["5A3A34", "C8B0C8", "FFE0A8", Vector3(-.45, .55, .70), "FFD0A0"], "nevoa": .12},
	"aula": {"cenario": ["S_20_aula", "S_20_tetoaula"], "dia": .5, "luz": {"giro": 34, "altura": 46, "luz": "FFE9C0", "forca": 2.1, "amb": "86A8E0", "ambf": .66, "alto": "6A8AC0", "baixo": "C0B080", "nevoa": "C8B890", "expo": 1.0, "sat": 1.10, "cont": 1.05, "contra": .4, "frente": .32}, "ref": ["5A5040", "D8E4F0", "FFF0D0", Vector3(-.60, .50, .60), "FFE8C0"], "nevoa": .10},
	"mercado": {"cenario": ["S_20_mercado"], "dia": 0.0, "luz": {"giro": 24, "altura": 58, "luz": "B8A0FF", "forca": 1.9, "amb": "8A72D8", "ambf": .95, "alto": "2A1F66", "baixo": "3A2F7A", "nevoa": "2E2468", "expo": 1.05, "sat": 1.14, "cont": 1.06, "contra": .9, "frente": 1.6}, "ref": ["2A1E48", "5A4AA8", "FFB060", Vector3(-.40, .50, .70), "FFA8C8"], "nevoa": .55},
	"lixo": {"cenario": ["S_20_lixo"], "dia": .6, "luz": {"giro": -30, "altura": 72, "luz": "FFE0A8", "forca": 1.7, "amb": "4A8A94", "ambf": .60, "alto": "FFD9A0", "baixo": "2F6A68", "nevoa": "3A7A78", "expo": 1.0, "sat": 1.10, "cont": 1.06, "contra": .5, "frente": .3}, "ref": ["2A4A48", "BFD8D0", "FFE8B8", Vector3(-.10, .90, .30), "FFE0B0"], "nevoa": .15},
	"gelo": {"cenario": ["S_20_gelo", "S_20_ceu", "S_20_iglu0"], "dia": .25, "luz": {"giro": -36, "altura": 40, "luz": "FFF1E0", "forca": 2.0, "amb": "9CB0F0", "ambf": .66, "alto": "24308A", "baixo": "5A7AD8", "nevoa": "6E92E8", "expo": 1.0, "sat": 1.12, "cont": 1.07, "contra": .7, "frente": .28}, "ref": ["7A92D0", "BFD8FF", "FFFFFF", Vector3(-.50, .60, .60), "BFE0FF"], "nevoa": .50},
	"mesa": {"cenario": ["S_20_mesa", "S_20_cozinha"], "dia": 1.0, "luz": {"giro": -46, "altura": 44, "luz": "FFE0AC", "forca": 2.9, "amb": "8FB0F0", "ambf": .62, "alto": "F0C890", "baixo": "D8A878", "nevoa": "F0C090", "expo": 1.0, "sat": 1.08, "cont": 1.05, "contra": .5, "frente": .28}, "ref": ["8A5A3A", "E0E8F4", "FFF0CC", Vector3(-.55, .50, .65), "FFE8C0"], "nevoa": .18}}
var mundo := "geladeira"
var mapas := {}                                                             # um mapa de letreiros, luzes e etiquetas por cenario
var etiq_n := []
var folha20: ImageTexture
var mat_etq := {}

func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M20.COD.has(q[0]):
		var c: String = M20.COD[q[0]]; if q[0] == "m20_tampo": c = c.replace("void vertex(){", M20.AN + "void vertex(){")
		var x := shader(c); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		if q[0] == "m20_filme": x.render_priority = 110
		mats[n] = x; return x
	return super.material(n)
func iniciar(libs: Array) -> void:
	super.iniciar(libs)
	for l in luzes: l.set_meta("set", "S_18_rua")
	for p in placas: var c: String = p.material_override.shader.code; if "/4.)" in c: p.material_override.shader.code = c.replace("/4.)", "/8.)")
	var kw: ShaderMaterial = material("m18_kiwi"); kw.shader.code = kw.shader.code.replace("vec3(.74,.76,.42)", "vec3(.50,.60,.27)")       # miolo do kiwi estourava em volta do heroi
	var im := Image.load_from_file(a.lib + "/etiquetas.png"); im.generate_mipmaps(); folha20 = ImageTexture.create_from_image(im)
	mapas["S_18_rua"] = mapa
	for k: String in libs:
		var arq: String = a.lib + "/" + k + "_mapa.json"; if not k.ends_with("20") or not FileAccess.file_exists(arq): continue
		var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq)); var dono: String = "S_20_" + k.trim_suffix("20"); mapas[dono] = m
		for p in m.lampadas: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(p[3]); l.omni_range = p[4]; l.light_energy = p[5]; l.set_meta("e", p[5]); l.set_meta("set", dono); l.omni_attenuation = 1.4; l.shadow_enabled = false; l.light_specular = .5; add_child(l); luzes.append(l)
		for p in m.etiquetas: var o := etiqueta(int(p[0]), p[5]); o.position = Vector3(p[1], p[2], p[3]); o.rotation = Vector3(0, p[4], p[6]); o.set_meta("set", p[7]); o.visible = false; cid.add_child(o); etiq_n.append(o)
	for i in 16: molde_etq(i)
	for k: String in sets: if k.begins_with("S_20_teto") or k.begins_with("S_20_ceu") or k.begins_with("S_20_cozinha"): sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func malha_etq(w: float, curva_ := 0.0) -> ArrayMesh:                        # quadro com leve curva, para colar na testa ou pendurar
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var h_ := w * .625; var n := 8
	for i in n:
		for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
			var u: float = (i + q[0]) / float(n); var v: float = q[1]; var x := (u - .5) * w; var z := -curva_ * x * x
			st.set_uv(Vector2(u, v)); st.set_normal(Vector3(2 * curva_ * x, 0, 1).normalized()); st.add_vertex(Vector3(x, (.5 - v) * h_, z))
	return st.commit()
func mat_de(i: int) -> ShaderMaterial:
	if not mat_etq.has(i): mat_etq[i] = shader(M20.ETIQUETA, {"folha": folha20, "qual": float(i)})
	return mat_etq[i]
func etiqueta(i: int, w: float) -> MeshInstance3D: var o := MeshInstance3D.new(); o.mesh = malha_etq(w, .12); o.material_override = mat_de(i); return o
func molde_etq(i: int) -> void: var o := MeshInstance3D.new(); o.mesh = malha_etq(.36, 1.55); o.mesh.surface_set_material(0, mat_de(i)); moldes["etq%d" % i] = o
func abrir_atores(arq := "atores") -> void:
	super.abrir_atores(arq)
	for n in sup12:
		for s in sup12[n]: if s[2] == "rosto" and "-k.y)/4.)" in s[1].shader.code: s[1].shader.code = s[1].shader.code.replace("-k.y)/4.)", "-k.y)/8.)")
# ---------- troca de mundo: luz, reflexo, neblina, lampadas e etiquetas do lugar
func entra(nome: String, v: Array, graus: float, extra: Dictionary, vazamento: float) -> void:
	mundo = nome; cena(v); casca.visible = nome == "geladeira"
	if nome == "geladeira": porta(graus, extra); feixe(vazamento); ob("luz18", Vector3(0, 19.35, 5.0)) if dia > .08 else null
	else:
		var U: Dictionary = NOITE18.duplicate(); U.merge(MUNDOS[nome].luz, true); U.merge(extra, true); dia = MUNDOS[nome].dia; feixe(0.0); lente.set_shader_parameter("aberto", 0.0); universo(U)
		for l in luzes: l.light_energy = l.get_meta("e")
	for l in luzes: l.visible = l.get_meta("set") in v or (l.get_meta("set") == "S_18_rua" and "S_18_rua" in v)
	for o in etiq_n: o.visible = o.get_meta("set") in v
	for p in placas: p.visible = false
func letreiros() -> void:
	for d in mapas:
		if not sets_a_vista(d): continue
		for q in mapas[d].get("letreiros", []): if q.size() < 8 or sets_a_vista(q[7]): texto(q[0], Vector3(q[1], q[2], q[3]) + Vector3(sin(q[4]), 0, cos(q[4])) * .05, q[4], q[5], Color(q[6]))
func sets_a_vista(d: String) -> bool:
	for k: String in sets: if k.split("__")[0] == d: return sets[k].visible
	return false
func fechar20(t: float) -> void:
	fechar18(t); var R: Array = MUNDOS[mundo].get("ref", [])
	if R: amb.fog_density = MUNDOS[mundo].nevoa; amb.fog_depth_begin = foco * 1.3 + 4; amb.fog_depth_end = foco * 1.3 + 48; recorte.light_color = Color(R[4])
	if mundo == "mesa": sol.directional_shadow_max_distance = clampf(foco * 4.2, 24, 110); amb.fog_depth_end = 260
	var L := PackedVector4Array(marcas); L.resize(40); var Y := PackedFloat32Array(alturas16); Y.resize(40)
	for n: String in mats:
		var m20: bool = n.begins_with("m20_"); if not (m20 or n.begins_with("m16_") or n.begins_with("m18_")): continue
		var m: ShaderMaterial = mats[n]
		if R: m.set_shader_parameter("r_chao", _v(Color(R[0]))); m.set_shader_parameter("r_ceu", _v(Color(R[1]))); m.set_shader_parameter("r_luz", _v(Color(R[2]))); m.set_shader_parameter("r_dir", R[3])
		if m20: m.set_shader_parameter("tt", t); m.set_shader_parameter("dia", dia); m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L); m.set_shader_parameter("marca_y", Y)
func gigante20(base: float, p: Vector3, giro: float, inclina: float, rola: float, olha_: Vector3, pisca: float, boca: String, sobr: float, e: float) -> void:   # base = para que lado o corpo inteiro esta virado
	var R := Transform3D(Basis(Vector3.UP, deg_to_rad(base)), Vector3.ZERO); var V := Transform3D(Basis(), p) * R * Transform3D(Basis(), -p); gigante(p, giro, inclina, rola, V.affine_inverse() * olha_, pisca, boca, sobr, e)
	if base == 0: return
	for n: String in pool: if n.begins_with("og_"): for i in int(usa.get(n, 0)): pool[n][i].transform = V * pool[n][i].transform
