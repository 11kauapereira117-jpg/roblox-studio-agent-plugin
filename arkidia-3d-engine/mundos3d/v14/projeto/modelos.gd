extends "res://palco14.gd"
# Ficha parada dos tres modelos. --lista q,q: 0 grupo; 1..3 corpo inteiro; 4..6 rosto; 7..9 costas; 10..12 outra expressao
const N := ["MODELO_A", "MODELO_B", "MODELO_C"]
func _ready() -> void:
	iniciar([])
	for s in sup12.ESTUDIO:
		var o := MeshInstance3D.new(); s[0].custom_aabb = AABB(Vector3(-30, -10, -20), Vector3(60, 40, 40)); o.mesh = s[0]; o.material_override = s[1]; add_child(o)
	for i in 3:
		var x := ator(N[i], N[i], i * 1.3 + .4); x.caminho([[0, Vector3((i - 1) * .98, 0, 0)]]); x.vira([[0, [.16, .0, -.16][i]], [3.2, PI - .5]])
		x.faz([[0, ["acenar", "solto", "que_isso"][i]]]); x.sente([[0, ["feliz", "feliz", "riso"][i]], [2.0, "susto", .05]]); x.olha([[0, null]]); x.pronto(4.0, 1.0)
func pose(_t: float) -> void:
	var q := int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]); limpar(); var t := 3.95 if q > 6 and q < 10 else 1.55 if q < 10 else 2.42
	luz_quente(-38, 40, .92); sol.light_color = Color("FFE2C0"); amb.ambient_light_energy = .34; amb.tonemap_exposure = 1.12; amb.adjustment_contrast = 1.12; amb.adjustment_saturation = 1.22; contra.light_energy = .8; amb.fog_density = 0.0
	for i in 3:
		if q == 0 or (q - 1) % 3 == i: atores[N[i]].viver(t)
	if q == 0: filma(olho(Vector3(0, .98, 0), float(a.get("vista", "4.7")), 0, 5, 26, -.03), 0, 0)
	else:
		var x: Ator = atores[N[(q - 1) % 3]]; var v := (q - 1) / 3
		if v == 0: filma(olho(x.lugar(0) + Vector3(0, .86, 0), 2.35, 16, 3, 28, -.02), 0, 0)
		elif v == 2: filma(olho(x.lugar(0) + Vector3(0, .86, 0), 2.35, 16, 3, 28, -.02), 0, 0)
		else: filma(olho(x.cabeca_no_mundo(), 1.05, 14, 2, 28), 0, 0)
	fechar(0)
func fechar(t: float) -> void:
	super.fechar(t); amb.fog_density = 0.0; var L := PackedVector4Array()
	for x in atores.values():
		if not x.raiz.visible: continue
		L.append(Vector4(x.raiz.position.x, x.raiz.position.z, .55, .38))
		for l in ["E", "D"]: var p: Vector3 = x.ponto("pe" + l, Vector3(0, 0, .04)); L.append(Vector4(p.x, p.z, .19, .60))
	var n := L.size(); L.resize(40); material("mesa").set_shader_parameter("marca", L); material("mesa").set_shader_parameter("n_marca", n)
