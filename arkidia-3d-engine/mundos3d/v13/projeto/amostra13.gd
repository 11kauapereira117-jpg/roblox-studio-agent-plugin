extends "res://palco13.gd"
# Amostra unica da V1.3 (7,2 s): anda, ve a amiga, corre e freia do lado dela.
var T: Ator
var M: Ator
const FIM := 7.4
const INI := .5                                                             # entra ja andando
func _ready() -> void:
	iniciar(["pecas", "objetos", "avenida", "pecas12", "elenco"]); var y := .062
	T = ator("TEL", "TEL", .9); M = ator("MENINA", "MENINA", 2.2)
	T.caminho([[0, Vector3(-.75, y, -9.2)], [2.15, Vector3(-.75, y, -6.45), "reto"], [2.45, Vector3(-.75, y, -6.25), "chega"], [3.25, Vector3(-.75, y, -6.25)], [3.75, Vector3(-.72, y, -5.45), "sai"], [5.30, Vector3(-.50, y, .10), "reto"], [5.80, Vector3(-.46, y, .85), "chega"]])
	T.vira([[5.62, .85]]); T.faz([[0, "solto"], [2.50, "espanto", .12], [3.12, "solto", .2], [6.15, "gargalhada", .22]])
	T.sente([[0, "feliz"], [2.42, "susto", .08], [2.98, "riso", .14], [5.5, "gargalhada", .2]]); T.olha([[0, null], [1.2, Vector3(1.5, 1.3, -7), .3], [2.35, func(t): return M.cabeca_no_mundo(), .12], [3.3, null, .2], [5.4, func(t): return M.cabeca_no_mundo(), .2]])
	M.caminho([[0, Vector3(.56, y, .98)]]); M.vira([[0, -2.0], [5.15, -.50]]); M.faz([[0, "acenar"], [5.55, "espanto", .14], [6.25, "gargalhada", .22]])
	M.sente([[0, "feliz"], [5.5, "susto", .1], [6.1, "gargalhada", .16]]); M.olha([[0, func(t): return T.cabeca_no_mundo()]])
	T.pronto(FIM); M.pronto(FIM, .88)
	if a.has("passos"):
		var r := []
		for q in T.sons_de_passo(): r.append([q[0] - INI, q[1], "TEL", q[2], q[3]])
		var f := FileAccess.open(a.passos, FileAccess.WRITE); f.store_string(JSON.stringify(r)); f.close()
func pose(t: float) -> void:
	t += INI
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0 + INI
	limpar(); cena(["A"]); luz_quente(); pl = 0; T.viver(t); em_cena = ["TEL"] if t < 4.9 else ["TEL", "MENINA"]
	if t > 3.2: M.viver(t)
	ob("carro1", Vector3(-2.6, .06, -15), Vector3.ZERO); ob("carro3", Vector3(2.6, .06, -20), Vector3(0, PI, 0)); var p := atras_de(T, t)
	if t < 2.33: filma(entre(olho(p + Vector3(.05, -.12, 0), 2.55, 58, 1, 32, .0), olho(p + Vector3(.05, -.10, 0), 2.15, 38, 2, 32, .0), vai(0, 2.3, t)), t)
	elif t < 3.30: filma(zoom_comico(olho(T.cabeca_no_mundo() + Vector3(0, -.07, 0), 1.12, 24, 1, 32, .02), t, 2.46, .88), t)
	elif t < 4.90: filma(entre(olho(p + Vector3(0, -.16, .25), 2.5, 78, -1, 38, .0), olho(p + Vector3(0, -.14, .30), 2.75, 46, -3, 42, .0), vai(3.3, 4.9, t)), t, .022)
	else: filma(entre(junta_todos([T.cabeca_no_mundo(), M.cabeca_no_mundo(), Vector3(0, .30, .9)], 10, 2, .32, 36), junta_todos([T.cabeca_no_mundo(), M.cabeca_no_mundo(), Vector3(0, .58, .9)], 2, 2, .26, 36), vai(5.6, 7.2, t)), t)
	fechar(t)
