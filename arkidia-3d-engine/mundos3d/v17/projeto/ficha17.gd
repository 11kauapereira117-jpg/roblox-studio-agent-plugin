extends "res://palco17.gd"
# Ficha: 0 frente, 1 tres quartos, 2 lado, 3 costas, 10 a 17 = 8 expressoes de perto. --quem NOME
const E8 := ["feliz", "susto", "medo", "bravo", "triste", "desconfia", "pensando", "orgulhoso"]
const G8 := ["comemorar_leve", "espanto", "medo", "indignado", "solto", "solto", "pensa", "peito"]
func _ready() -> void:
	iniciar([])
	for s in sup12.FUNDO: var o := MeshInstance3D.new(); s[0].custom_aabb = AABB(Vector3(-30, -10, -20), Vector3(60, 40, 40)); o.mesh = s[0]; o.material_override = s[1]; add_child(o)
	for i in 9: var x := ator("x%d" % i, a.get("quem", "BETO"), .4 + i); x.caminho([[0, Vector3.ZERO]]); x.vira([[0, 0.0]]); x.faz([[0, G8[i] if i < 8 else a.get("faz", "solto")]]); x.sente([[0, E8[i] if i < 8 else "feliz"]]); x.olha([[0, null]]); x.pronto(4.0, 1.0)
func pose(_t: float) -> void:
	var q := int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]); limpar()
	luz_quente(-34, 42, 1.0); sol.light_color = Color("FFF6EA"); sol.light_energy = 1.02; amb.ambient_light_color = Color("BFD4EE"); amb.ambient_light_energy = .50; amb.tonemap_exposure = 1.0; amb.adjustment_contrast = 1.08; amb.adjustment_saturation = 1.18; contra.light_color = Color("CFE6FF"); contra.light_energy = .6
	var x: Ator = atores["x%d" % (q - 10 if q >= 10 else 8)]; x.viver(1.4); var az: float = [0, -35, -90, 180][q] if q < 10 else [0, 12, -10, 14, 0, -14, 10, -12][q - 10]; x.raiz.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(az))) * x.raiz.transform
	validade(x, [[0, int(a.data)]] if a.has("data") else [], 5.0, 0.0); x.pele.set_shader_parameter("aceso", .10 if a.has("data") else 0.0)
	if q >= 10: filma(olho(x.cabeca_no_mundo() + Vector3(0, .02, 0), 1.05, 0, 1, 26), 0, 0)
	else: filma(olho(Vector3(0, .93, 0), 2.25, 0, 3, 26), 0, 0)
	camera_de = cam.position; super.fechar(0); amb.fog_density = 0.0; sombra_chao("fundo15"); lente.set_shader_parameter("chico", Vector2.ZERO)
