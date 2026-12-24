extends "res://palco12.gd"
# As tres amostras da V1.2 (--teste 1, 2 ou 3) e a ficha dos atores (--teste 0). Cada uma mostra como escrever uma cena: papeis em _ready, cameras em pose.
var n := 1
var T: Ator
var M: Ator
var C: Ator
var D: Ator
const DUR := {0: 2.0, 1: 8.0, 2: 8.0, 3: 8.0}
func _ready() -> void:
	iniciar(["pecas", "objetos", "avenida", "pecas12", "elenco"]); n = int(a.get("teste", "1"))
	call("papel%d" % n)
	for x in atores.values(): x.pronto(DUR[n], .86 if x.nome in ["MENINA", "CACHOS"] else 1.0)
	if a.has("passos"):                                                     # a trilha sonora sabe sozinha onde cada pe pisou
		var r := []
		for k in atores: for q in atores[k].sons_de_passo(): r.append([q[0], q[1], k, q[2], q[3]])
		var f := FileAccess.open(a.passos, FileAccess.WRITE); f.store_string(JSON.stringify(r)); f.close()
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); cena(["A"]); pl = 0; call("cena%d" % n, t); fechar(t)
func povo(t: float, q := 7, z0 := -24.0, z1 := -9.0, s := 1.0) -> void:      # vida ao fundo com os moradores leves
	for i in q:
		var l := -1.0 if i % 2 else 1.0; var g := 0.0 if i % 3 else PI
		super_npc(["FEIRA", "AVO", "ENTREGA", "FEIRA", "AVO", "ENTREGA"][(i + int(s)) % 6], Vector3(l * (4.9 + .9 * h(i, s)), .2, lerpf(z0, z1, (i + .5) / q) + cos(g) * 1.1 * t), g, "conversar" if i % 4 == 1 else "andar", t)
func super_npc(tipo: String, p: Vector3, g: float, ac: String, t: float) -> void: npc(tipo, p, g, ac, t, "feliz", -1.0)
func fala(x: Ator) -> Callable: return func(_t): return x.cabeca_no_mundo()

# ---------- 0: ficha
func papel0() -> void:
	var i := 0
	for k in sup12:
		var x := ator(k, k, i * 1.3); x.caminho([[0, Vector3(-1.5 + i, .062, 2)]]); x.vira([[0, 0.0]]); x.faz([[0, ["solto", "indignado", "que_isso", "vergonha", "espanto"][i % 5]]]); x.sente([[0, "feliz"], [.13, "susto", .05], [.6, "indignado", .05], [1.0, "amarelo", .05], [1.4, "vergonha", .05]]); i += 1
func cena0(t: float) -> void:                                               # quadro = ator + 4 * vista (corpo, rosto, costas...) + 12 * expressao
	var q := int(round(t * 30)); var L := atores.values(); var x: Ator = L[(q % 4) % L.size()]; x.viver(t); var v := (q / 4) % 3
	if v == 0: filma(olho(x.lugar(0) + Vector3(0, .82, 0), 2.1, 24, 4, 32), t, 0)
	elif v == 1: filma(olho(x.cabeca_no_mundo(), .78, 18, 2, 30), t, 0)
	else: filma(olho(x.lugar(0) + Vector3(0, 1.0, 0), 1.7, 215, 8, 32), t, 0)

# ---------- 1: andar, correr, levar susto, bater a mao
func papel1() -> void:
	var y := .062
	T = ator("TEL", "TEL", .4); M = ator("MENINA", "MENINA", 2.2); var Z := 4.4
	T.caminho([[0, Vector3(.1, y, -5.0)], [2.35, Vector3(.1, y, -2.3), "reto"], [2.75, Vector3(.08, y, -1.45), "reto"], [4.05, Vector3(0, y, 3.0), "reto"], [4.5, Vector3(0, y, Z - .05), "chega"], [4.62, Vector3(0, y, Z - .05)], [4.98, Vector3(-.05, y, Z - .50), "chega"], [5.9, Vector3(-.05, y, Z - .50)], [6.3, Vector3(.0, y, Z - .27)]])
	T.vira([[4.4, 0.0]]); T.pula([[4.60, .30, .24]])
	T.faz([[0, "solto"], [1.45, "acenar", .30], [2.3, "solto", .25], [4.56, "espanto", .14], [5.55, "solto", .35], [6.05, "toca_aqui", .24], [6.72, "bate_mao", .10], [7.15, "gargalhada", .35]])
	T.sente([[0, "calmo"], [1.35, "riso", .2], [2.4, "feliz", .2], [4.54, "grito", .08], [5.2, "desconfia", .25], [5.75, "riso", .25], [6.75, "gargalhada", .12]])
	var alem := Vector3(2.0, 1.5, 9.0); T.olha([[0, Vector3(-3.0, 3.0, 1.0)], [1.25, alem, .22], [4.4, fala(M), .08]])
	M.caminho([[0, Vector3(2.7, y, Z + 1.5)], [4.12, Vector3(2.7, y, Z + 1.5)], [4.55, Vector3(.05, y, Z + .75), "chega"], [5.9, Vector3(.05, y, Z + .75)], [6.3, Vector3(-.12, y, Z + .50)]])
	M.vira([[0, -2.2], [4.35, PI]]); M.pula([[4.36, .22, .20], [6.70, .30, .30]])
	M.faz([[0, "solto"], [4.30, "esticar", .12], [4.95, "gargalhada", .25], [6.15, "toca_aqui", .25], [6.74, "bate_mao", .10], [7.2, "gargalhada", .35]])
	M.sente([[0, "riso"], [4.3, "grito", .1], [4.9, "gargalhada", .15], [6.2, "riso"], [6.95, "gargalhada"]]); M.olha([[0, null], [4.3, fala(T), .1]])
	var palma := Vector3(-.14, 1.57, Z + .13); T.toca([[6.84, 6.98, "D", palma + Vector3(0, 0, -.035)]]); M.toca([[6.84, 6.98, "D", palma + Vector3(0, 0, .035)]])
func cena1(t: float) -> void:
	T.viver(t); em_cena = [T.nome] if t < 4.3 or t > 4.72 and t < 5.5 else [T.nome, M.nome]
	if t > 3.9: M.viver(t)
	povo(t, 8, -26, -10, 1); ob("carro1", Vector3(-2.3, .06, -17), Vector3.ZERO); ob("carro3", Vector3(2.3, .06, -23 + t), Vector3(0, PI, 0))
	var p := atras_de(T, t)
	if t < 1.30: filma(entre(olho(p + Vector3(0, -.12, .1), 2.75, 34, 2, 34, .02), olho(p + Vector3(0, .0, .1), 2.2, 24, 3, 34, .02), vai(0, 1.3, t)), t)          # 3/4 acompanhando
	elif t < 2.40: filma(entre(olho(p + Vector3(.06, .22, 0), 1.45, 30, 1, 32, .04), olho(p + Vector3(.06, .24, 0), 1.2, 24, 1, 32, .04), vai(1.3, 2.4, t)), t)          # viu a amiga
	elif t < 3.45: filma(olho(p + Vector3(0, -.32, .35), 2.35, 78, -3, 44, -.02, -.05), t, .03)                                                                   # corre, lente quase no chao
	elif t < 4.32: filma(olho(p + Vector3(0, -.18, .3), 2.1, 14, -5, 48, .02, .04), t, .035)                                                                      # vem para cima da lente
	elif t < 4.72: filma(pancada(junta_todos([T.cabeca_no_mundo(), M.cabeca_no_mundo(), Vector3(0, .45, 4.75)], 74, 2, .38, 38), t, 4.55, .05), t)                                                          # o susto de lado
	elif t < 5.50: filma(zoom_comico(olho(T.cabeca_no_mundo() + Vector3(0, -.10, 0), 1.35, 44, 2, 34, .04), t, 4.80, .72), t)                                    # cara do Tel
	else: filma(pancada(entre(olho(Vector3(0, 1.0, 4.52), 2.75, 64, 2, 36, .03), olho(Vector3(0, 1.18, 4.52), 2.45, 76, 0, 36, .03), vai(5.5, 6.8, t)), t, 6.86, .05), t)
	if t > 6.86 and t < 7.0: faiscas(Vector3(-.10, 1.68, 4.53), t, 4, .16, .10)

# ---------- 2: a coxinha gigante
const CX := Vector3(0, .05, -14.5)
func papel2() -> void:
	var y := .062; T = ator("TEL", "TEL", .9)
	T.caminho([[0, Vector3(.55, y, -7.4)], [1.0, Vector3(.35, y, -6.3), "chega"], [5.75, Vector3(.35, y, -6.3)], [6.45, Vector3(.25, y, -9.80), "liso"], [6.98, Vector3(.25, y, -9.80)], [7.30, Vector3(.3, y, -8.4), "sai"], [8.2, Vector3(.5, y, -4.0), "reto"]])
	T.vira([[1.35, 2.75, 5.75], [5.75, PI, 7.0]]); T.pula([[2.58, .42, .42]])
	T.faz([[0, "solto"], [1.02, "que_isso", .3], [1.55, "olha_cima", .3], [2.45, "protege", .10], [3.25, "olha_cima", .5], [5.35, "comemorar_leve", .2], [5.75, "solto", .2], [6.35, "aponta", .2], [6.98, "espanto", .1], [7.2, "maoscabeca12", .16]])
	T.sente([[0, "feliz"], [.95, "desconfia", .2], [1.6, "susto", .25], [2.4, "medo", .1], [3.3, "susto", .3], [4.95, "riso", .30], [6.3, "riso", .2], [6.95, "grito", .08]])
	var alto := Vector3(0, 12.0, -14.5); T.olha([[0, null], [.95, Vector3(.2, 0, -5.4), .15], [1.45, Vector3(0, 16, -11), .35], [2.5, null, .1], [3.2, alto, .5], [4.95, Vector3(.5, 1.5, -11.0), .25], [5.75, Vector3(0, 2.0, -14), .2], [6.7, alto, .2], [7.1, null, .15]])
	T.toca([[6.55, 6.80, "D", Vector3(.02, 1.20, -10.08)]])
func cena2(t: float) -> void:
	em_cena = [] if t > 3.0 and t < 5.05 else ["TEL"]; T.viver(t); var cai := 2.55; var y := CX.y + (0.0 if t > cai else 60.0 * pow(cai - t, 1.6)); var x := t - cai; var am := 0.0 if x < 0 else exp(-3.2 * x) * sin(x * 13) * .13
	var tomba := .34 * pow(clampf((t - 6.75) / 1.25, 0, 1), 1.7) + (.012 * sin((t - 6.62) * 30) * exp(-(t - 6.62) * 6) if t > 6.62 else 0.0)
	var o := ob("coxinha", Vector3(CX.x, y, CX.z), Vector3(tomba, .5, 0)); o.scale = Vector3(1 + am * .6, 1 - am, 1 + am * .6)
	if t < cai + .1: mancha(Vector3(0, .062, CX.z + 1), 2.0 + 5.2 * macio01(1.0, 2.5, t), .75 * macio01(.8, 2.4, t))
	else: mancha(Vector3(0, .062, CX.z), 7.0, .72)
	poeira(CX, x, 24, 7.4, 1.7); poeira(CX + Vector3(0, 0, 3.6), x - .05, 9, 3.6, .9)
	povo(t, 8, -34, -24, 3); var pulo := maxf(0, sin(clampf(x / .40, 0, 1) * PI)) * .55
	ob("carro1", Vector3(-2.6, .06 + pulo, -3.0), Vector3(0, .1, .16 * pulo)); ob("carro3", Vector3(2.7, .06 + pulo * .8, 1.5), Vector3(0, PI, -.14 * pulo))
	var p := atras_de(T, t); var escuro := macio01(.75, 1.25, t) * (1 - macio01(2.45, 2.6, t)); sol.light_energy *= 1 - .45 * escuro
	if t < 1.42: filma(entre(olho(p + Vector3(0, -.15, 0), 2.5, 22, -3, 36, .02), olho(p + Vector3(0, .02, 0), 1.8, 14, 9, 36, .04), vai(.3, 1.4, t)), t)                                                          # passeio; a sombra chega
	elif t < 2.12: filma(entre(olho(T.cabeca_no_mundo() + Vector3(0, -.10, 0), 1.25, 146, 26, 32, .02), olho(T.cabeca_no_mundo() + Vector3(0, -.05, 0), .92, 150, 32, 32, .02), vai(1.42, 2.1, t)), t)                  # olhos subindo
	elif t < 3.02: filma(pancada(olho(Vector3(-.2, 3.6, -9.5), 12.5, 3, -14, 62, -.02), t, cai, .75), t, .01, .6, 6)                                                                                       # rente ao chao: ela cai
	elif t < 4.05: filma(entre(olho(CX + Vector3(0, 6.2, 1), 25, 6, 16, 52), olho(CX + Vector3(0, 6.6, 1), 20.5, 2, 10, 52), vai(3.0, 4.1, t)), t, .006, .5, 8)                                                 # plano geral
	elif t < 5.05: filma(entre(olho(Vector3(.35, .75, -6.5), 2.3, 8, -4, 58, .0), olho(Vector3(.2, 8.2, -9.5), 9.5, 8, -30, 62), vai(4.10, 5.0, t)), t, .01, .55, 5)                                               # revelacao: do pe a ponta
	elif t < 5.80: filma(zoom_comico(olho(T.cabeca_no_mundo() + Vector3(0, -.08, 0), 1.3, 158, 2, 34, .04), t, 5.18, .74), t)                                                                             # cara de fome
	elif t < 6.98: filma(entre(olho(Vector3(p.x, 1.05, p.z - .22), 3.3, 74, 2, 38, .02), olho(Vector3(0, 1.14, -9.90), 2.05, 84, 1, 38, .02), vai(5.8, 6.6, t)), t)                                                  # cutuca
	else: filma(pancada(olho(p + Vector3(0, .35, .2), 3.4, 6, -6, 60, -.10, .05), t, 7.0, .16), t, .03, .45, 3)                                                                                          # corre para a lente
	if t > 6.6 and t < 7.9:
		for i in 9: ob("grao", Vector3(.1 + 1.2 * (h(i, 2) - .5), 3.4 + h(i, 1) - 4.9 * pow(maxf(0, t - 6.6 - .06 * i), 2), -9.6 + .6 * h(i, 3)), Vector3(t * 9, i, 0), 1.6 if 3.4 - 4.9 * pow(maxf(0, t - 6.6 - .06 * i), 2) > -.9 else .001)
func macio01(x: float, y: float, t: float) -> float: return smoothstep(x, y, t)

# ---------- 3: o vacuo duplo
func papel3() -> void:
	var y := .062; var z := 3.0
	T = ator("TEL", "TEL", .2); C = ator("CHEF", "CHEF", 1.1); D = ator("DONA", "DONA", 3.0); M = ator("MENINA", "MENINA", 2.4)
	T.caminho([[0, Vector3(-.55, y, z)], [5.6, Vector3(-.55, y, z)], [6.05, Vector3(-.25, y, z + .05)]]); T.vira([[0, 1.25], [3.30, .55], [5.35, 1.05], [7.12, .25]])
	T.faz([[0, "solto"], [.42, "toca_aqui", .22], [3.95, "poupa", .60], [4.75, "coca", .30], [5.75, "toca_aqui", .22], [6.62, "bate_mao", .10], [7.12, "que_isso", .20]])
	T.sente([[0, "feliz"], [.40, "riso", .15], [2.55, "susto", .2], [3.32, "amarelo", .22], [4.72, "vergonha", .25], [5.70, "riso", .18], [6.72, "susto", .10], [7.14, "indignado", .16]])
	var lente_ := func(_t): return cam.global_position
	T.olha([[0, fala(C)], [2.7, fala(C), .15], [3.45, Vector3(1.2, 1.3, 7.0), .2], [3.85, Vector3(-3, 1.2, 6.0), .12], [4.25, lente_, .12], [4.8, Vector3(1.4, .1, 5.0), .25], [5.45, fala(M), .15], [7.16, lente_, .12]])
	C.caminho([[0, Vector3(1.55, y, z)], [1.15, Vector3(.95, y, z - .02), "reto"], [1.55, Vector3(.55, y, z - .30), "reto"], [2.65, Vector3(-1.35, y, z - .85), "reto"], [3.02, Vector3(-1.78, y, z - .80), "chega"]])
	C.faz([[0, "acenar"], [2.35, "esticar_abraco", .25], [2.95, "abraco", .2]]); C.sente([[0, "riso"], [2.4, "gargalhada"]]); C.vira([[2.8, -PI / 2]])
	var longe := Vector3(-3.0, 1.4, z - .8); C.olha([[0, longe]])
	D.caminho([[0, Vector3(-2.28, y, z - .80)]]); D.vira([[0, PI / 2]]); D.faz([[0, "acenar"], [2.35, "esticar_abraco", .25], [2.98, "abraco", .2]]); D.sente([[0, "riso"], [2.5, "gargalhada"]]); D.olha([[0, fala(C)]])
	M.caminho([[0, Vector3(.66, y, z - .05)], [5.2, Vector3(.66, y, z - .05)], [5.7, Vector3(.42, y, z + .10), "chega"]]); M.vira([[0, -1.25], [5.2, -1.15], [7.0, -.4]])
	M.faz([[0, "come"], [5.55, "toca_aqui", .22], [6.52, "ajeita", .16], [7.05, "come", .25]]); M.sente([[0, "desconfia"], [5.5, "feliz", .2], [6.55, "orgulho", .15]]); M.olha([[0, fala(T)], [6.55, Vector3(3, 1.6, 6), .15]])
func cena3(t: float) -> void:
	for x in [T, C, D]: x.viver(t)
	if t > 3.2:
		M.viver(t); var b := ob("pipoca", M.ponto("maoE", Vector3(0, -.09, 0)) + Vector3(0, -.10, 0) + Basis(Vector3.UP, M.raiz.rotation.y) * Vector3(-.05, 0, .06)); b.scale = Vector3.ONE * .68
	povo(t, 8, -26, -8, 2); ob("carro1", Vector3(2.4, .06, -9), Vector3.ZERO); ob("carro3", Vector3(-2.4, .06, -15 + t), Vector3(0, 0, 0))
	if t < 1.25: em_cena = ["TEL", "CHEF"]; filma(junta_todos([T.cabeca_no_mundo(), C.cabeca_no_mundo(), T.ponto("maoD"), Vector3(-.3, .80, 3)], 20, 2, .34, 40), t)
	elif t < 2.02: em_cena = ["TEL"]; filma(olho(T.cabeca_no_mundo() + Vector3(.02, .02, 0), 1.5, 60, 2, 32, .0), t)
	elif t < 3.22: em_cena = ["CHEF"] if t > 2.6 else []; filma(entre(olho(Vector3(-.75, 1.05, 2.7), 2.6, 30, 3, 40, .02), olho(Vector3(-1.75, 1.08, 2.4), 2.45, 24, 3, 40, .02), vai(2.0, 2.95, t)), t, .018)
	elif t < 4.70: em_cena = ["TEL"]; filma(zoom_comico(olho(T.cabeca_no_mundo() + Vector3(-.02, -.02, 0), 1.4, 48, 1, 32, .03), t, 4.22, .66), t, .006)
	elif t < 5.42: em_cena = ["TEL", "MENINA"]; filma(junta_todos([T.cabeca_no_mundo(), M.cabeca_no_mundo(), Vector3(.05, .80, 3)], 18, 2, .30, 38), t)
	elif t < 6.98: em_cena = ["TEL", "MENINA"]; filma(pancada(entre(olho(Vector3(.06, 1.08, 3.05), 2.35, 38, 1, 36, .02), olho(Vector3(.06, 1.14, 3.05), 2.05, 8, 0, 36, .02), vai(6.25, 6.85, t)), t, 6.72, .02), t)
	else: em_cena = ["TEL"]; filma(zoom_comico(olho(T.cabeca_no_mundo() + Vector3(.0, -.10, 0), 1.35, 16, 1, 32, .04), t, 7.22, .74), t)
