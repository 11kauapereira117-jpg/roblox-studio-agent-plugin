extends "res://palco15.gd"
# --anda LARGURA : teste interno de passo (0-7 anda, 8-15 corre), camera de lado.
# Ficha parada em fundo neutro. --lista: 0 frente, 1 tres quartos, 2 lado, 3 costas, 4 rosto neutro, 5 rosto surpreso, 6 corpo surpreso, 7 rosto 3/4 neutro
var X: Ator
const GE := ["espanto", "olha_cima", "toca_aqui", "coca", "vergonha", "indignado", "que_isso", "medo", "gargalhada", "abraco", "aponta", "come", "protege", "comemorar_leve", "esticar_abraco", "ajeita", "poupa", "maoscabeca12", "acenar", "solto"]
func _ready() -> void:
	iniciar([])
	for s in sup12.FUNDO:
		var o := MeshInstance3D.new(); s[0].custom_aabb = AABB(Vector3(-30, -10, -20), Vector3(60, 40, 40)); o.mesh = s[0]; o.material_override = s[1]; add_child(o)
	X = ator("X", a.get("quem", "BASE"), .4); 
	if a.has("gestos"):                                                       # --gestos 1: quadro q < 40 = gesto q (corpo), q >= 40 = expressao q-40 (rosto)
		for i in GE.size(): var y := ator("g%d" % i, a.get("quem", "BASE"), .4); y.caminho([[0, Vector3.ZERO]]); y.vira([[0, -.35]]); y.faz([[0, "solto"], [.6, GE[i], .2]]); y.sente([[0, "neutro"], [.6, "surpreso" if i < 1 else "riso", .1]]); y.olha([[0, null]]); y.pronto(3.0, 1.0)
		var j := 0
		for k in Ator.CARAS: var y := ator("c%d" % j, a.get("quem", "BASE"), .4); y.caminho([[0, Vector3.ZERO]]); y.faz([[0, "solto"]]); y.sente([[0, k]]); y.olha([[0, null]]); y.pronto(3.0, 1.0); j += 1
		return
	if a.has("anda"): X.caminho([[0, Vector3(-3, 0, 0)], [3.0, Vector3(1, 0, 0)], [5.0, Vector3(8, 0, 0)]]); X.faz([[0, "solto"]]); X.sente([[0, "neutro"]]); X.olha([[0, null]]); X.pronto(6.0, 1.0); return
	X.caminho([[0, Vector3.ZERO]]); X.vira([[0, 0.0]])
	X.faz([[0, "solto"], [2.0, "espanto", .12]]); X.sente([[0, "neutro"], [2.0, "surpreso", .05]]); X.olha([[0, null]]); X.pronto(4.0, 1.0)
func pose(_t: float) -> void:
	var q := int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]); limpar()
	luz_quente(-34, 42, 1.0); sol.light_color = Color("FFF1E0"); sol.light_energy = .98; amb.ambient_light_color = Color("C9D2E6"); amb.ambient_light_energy = .46; amb.tonemap_exposure = .98; amb.adjustment_contrast = 1.08; amb.adjustment_saturation = 1.16; contra.light_energy = .55; frente.light_energy = .12
	if a.has("gestos"):
		var y: Ator = atores["g%d" % q] if q < 40 else atores["c%d" % (q - 40)]; y.viver(1.9)
		if q < 40: filma(olho(Vector3(0, .84, 0), 2.35, 0, 3, 24), 0, 0)
		else: filma(olho(y.cabeca_no_mundo() + Vector3(0, -.06, 0), .74, 0, 0, 24), 0, 0)
		super.fechar(0); amb.fog_density = 0.0; sombra_chao("fundo15"); return
	if a.has("anda"):
		var u := (1.2 if q < 8 else 3.6) + (q % 8) * (.09 if q < 8 else .06); X.viver(u); filma(olho(X.raiz.position + Vector3(0, .82, 0), 2.3, 0, 3, 24), 0, 0); super.fechar(0); amb.fog_density = 0.0; sombra_chao("fundo15"); return
	X.viver(2.55 if q in [5, 6] else 1.0); var az: float = [0, -35, -90, 180, 0, 0, -12, -34][q]; X.raiz.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(az))) * X.raiz.transform      # gira o boneco, nao a camera: a luz fica igual em todas as vistas
	if q in [4, 5]: filma(olho(X.cabeca_no_mundo() + Vector3(0, -.06, 0), .80, 0, 0, 24), 0, 0)
	elif q == 7: filma(olho(X.cabeca_no_mundo() + Vector3(0, -.06, 0), .80, 0, 2, 24), 0, 0)
	else: filma(olho(Vector3(0, .82, 0), float(a.get("vista", "2.30")) * 1.10 if q == 6 else float(a.get("vista", "2.30")), 0, 3, 24), 0, 0)
	super.fechar(0); amb.fog_density = 0.0; sombra_chao("fundo15")
