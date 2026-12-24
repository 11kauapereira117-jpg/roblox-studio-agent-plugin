extends "res://palco.gd"
# EP02 - O mundo das baterias. Um plano por acontecimento da fala.
const CORTES := [0.0, 3.5, 5.25, 6.25, 7.33, 9.08, 10.05, 11.48, 12.68, 13.65, 14.5, 16.45, 17.66, 18.62, 20.2, 21.58, 23.25, 24.5, 25.9, 27.4, 28.35, 29.5, 30.62, 32.5, 33.88, 35.25, 36.45, 37.9, 39.48, 41.18, 42.78, 44.12, 44.95, 46.7, 47.98, 49.02, 51.25, 52.68, 54.3, 55.42, 56.6, 57.98, 59.18, 60.28, 61.58, 63.2, 64.6, 65.74, 67.26, 68.62, 70.14, 71.1, 72.62, 74.3, 76.54, 78.0, 79.82, 81.9, 83.26, 84.38, 86.54, 88.62, 89.68, 90.78, 93.02, 94.9, 96.28, 999.0]
const FIM := 97.4
func _ready() -> void:
	iniciar(["elenco", "pecas", "gente", "objetos", "avenida", "salas"])
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); cena(["A"]); pl = 0
	while t >= CORTES[pl + 1] - .001: pl += 1
	var i: float = CORTES[pl]
	call("p%d" % pl, t, t - i, clampf((t - i) / (minf(CORTES[pl + 1], FIM) - i), 0, 1))
	fechar(t)
func rua(t: float, n := 12, s := 1.0, z0 := -26.0, z1 := 20.0) -> void:     # vida normal nas calcadas
	for i in n:
		var l := -1.0 if i % 2 else 1.0
		var g := 0.0 if i % 3 else PI
		npc(TP[(i * 3 + int(s)) % 7], Vector3(l * (4.7 + 1.0 * h(i, s)), .2, lerpf(z0, z1, (i + .5) / n) + cos(g) * 1.1 * (t - CORTES[pl])), g, ["andar", "conversar", "andar", "acenar"][i % 4] if i % 4 != 1 else "conversar", t, ["feliz", "calmo"][i % 2])
# ---------- A: a regra do mundo
func p0(t: float, s: float, _u: float) -> void:
	var z := 4.6 + 1.5 * minf(s, .55)
	var b := npc("ENTREGA", Vector3(-.15, .06, z), 0, "andar" if s < .55 else "parado", t, "feliz" if s < .3 else "susto", maxf(0, 3 - floorf(s / .17)))
	if s > .55: b.desliga((s - .55) / .30)
	for k in 40:
		var f := .5 + .5 * h(k, 9); var x := (-1.0 if k % 2 else 1.0) * (1.1 + 4.6 * h(k, 1)); var zz := 6.0 - k * .82 - h(k, 2); var g := PI * (k % 3 / 2) + .5 * (h(k, 3) - .5); var ac: String = ["andar", "conversar", "andar", "acenar", "conversar"][k % 5]
		if k % 5 in [0, 2]: zz += cos(g) * 1.0 * s * f
		var q := -2.0
		if k in [2, 5, 11, 16]: q = maxf(0, 2 - floorf((s - 1.35 - .32 * [2, 5, 11, 16].find(k)) / .2))
		var c := npc(TP[(k * 3 + k / 7) % 7], Vector3(x, .06 if absf(x) < 3.95 else .2, zz), g, ac, t, ["feliz", "calmo", "riso"][k % 3], q)
		if q == 0: c.desliga((s - 1.75 - .32 * [2, 5, 11, 16].find(k)) / .3)
		elif k < 4 and s > .7 and s < 2: c.cara("susto", t); c.raiz.rotation.y = atan2(-.15 - x, 5.4 - zz)
	ob("carro1", Vector3(-2.0, .06, -31), Vector3.ZERO); ob("carro3", Vector3(2.1, .06, -36), Vector3(0, PI, 0))
	var w := suave((s - 1.15) / 2.1); var q2 := suave((s - .5) / .4) * (1 - w)
	cam_c(Vector3(.75, 1.45 - .55 * q2, 8.3).lerp(Vector3(3.0, 8.6, 15.5), w), Vector3(-.1, 1.62 - .75 * q2, 5.0).lerp(Vector3(0, .8, -5), w), lerpf(50, 58, w), .02)
func p1(t: float, s: float, u: float) -> void:                             # o numero cai na cabeca dela
	var b := npc("DONA", Vector3(-5.0, .2, 2), .75, "conversar", t, "feliz" if s < .8 else "susto", maxf(0, 4 - floorf(s / .285))); b.r("cabeca", -.20 * float(s > .6), .1); b.topo = .72
	npc("AVO", Vector3(-5.6, .2, .7), .6, "conversar", t, "riso", 61); rua(t, 8, 2, -22, -3)
	cam_c(Vector3(-3.5, 1.65, 4.45 - .6 * u), Vector3(-4.95, 1.62, 2), 40)
func p2(t: float, s: float, _u: float) -> void:                            # garcom equilibrando a bandeja
	var b := npc("CHEF", Vector3(4.8, .2, 1), -.55, "bandeja", t, "riso", 1 if s < .55 else 0); if s > .55: b.desliga((s - .55) / .3)
	var y := 1.20 if s < .55 else maxf(.25, 1.20 - 7 * pow(s - .55, 2)); ob("bandeja", Vector3(4.55, y, 1.45 + .5 * maxf(0, s - .55)), Vector3(1.4 * maxf(0, s - .6), 0, .8 * maxf(0, s - .6)))
	npc("RICO", Vector3(5.6, .2, 2.4), -2.2, "susto" if s > .6 else "acenar", t, "susto" if s > .6 else "feliz", 88); rua(t, 6, 5, -22, -5)
	cam_c(Vector3(3.2, 1.0, 4.4), Vector3(4.8, 1.15, 1), 52, -.05)
func p3(t: float, s: float, u: float) -> void:                             # domino de gente desligando
	for k in 7:
		var x := -2.7 + .9 * k; var q := (s - .08 - .11 * k)
		var b := npc(TP[k], Vector3(x, .06, 3 - .1 * k), .1, "comemorar" if q < 0 else "parado", t, "riso", 1 if q < 0 else 0); if q >= 0: b.desliga(q / .26)
	rua(t, 8, 3, -26, -4); cam_c(Vector3(-2.9 + 3.6 * u, .75, 7.6), Vector3(-.6 + 1.6 * u, .85, 2.5), 56, .05)
func ricos(t: float) -> void:
	cena(["S_rico"])
	for k in 4: var x: float = [-4.0, 1.8, 7.0, 11.8][k]; ob("ultra", Vector3(x, 0, -1.2 + .4 * (k % 2))); var b := npc(["DONA", "RICO", "AVO", "RICO"][k], Vector3(x, .0, -1.2 + .4 * (k % 2)), 0, "rei", t, "riso", 100); b.topo = .70
	ob("carro2", Vector3(-9 + 3 * fposmod(t, 9), .06, 4), Vector3(0, PI / 2, 0), 1.15)
func p4(t: float, _s: float, u: float) -> void:                            # bairro rico visto de cima
	ricos(t); npc("CHEF", Vector3(4.6, 0, .9), -.6, "bandeja", t, "calmo", 97); item(pool["nCHEF"][0], "bandeja", Vector3(.2, .02, .16), Vector3(1.4, 0, 0)); npc("MAE", Vector3(-1.4, 0, 1.6), .5, "acenar", t, "riso", 100)
	cam_c(Vector3(-9 + 10.5 * u, 6.2 - 3.6 * u, 11.5 - 5.2 * u), Vector3(-1.5 + 3.4 * u, 1.75, -3), 60, -.03, 80)
func p5(t: float, s: float, u: float) -> void:                             # 5% a 100% num piscar
	ricos(t); usa.clear(); for k in pool: for x in pool[k]: (x if x is Node3D else x.raiz).visible = false
	cont = 0; ob("ultra", Vector3(1.8, 0, -1)); var q := clampf((s - .12) / .5, 0, 1); var b := npc("RICO", Vector3(1.8, 0, -1), 0, "sentado" if q < 1 else "rei", t, "calmo" if q < 1 else "riso", 5 + 95 * q); b.topo = .70
	if q > 0 and q < 1: faiscas(Vector3(1.8, 1.6, -.8), t, 5, .7, .30)
	cam_c(Vector3(2.9 - .3 * u, 1.35, 2.5 - .4 * u), Vector3(1.8, 1.25, -1), 48)
func p6(t: float, s: float, u: float) -> void:                             # fila dos pobres na tomada
	for k in 15: npc(TP[(k * 2 + k / 7) % 7], Vector3(-4.9 + .25 * sin(k * 2.0), .2, -5.2 + k * .95), PI + .3 * sin(k * 1.7), ["cruzar", "cintura", "parado", "testa"][k % 4], t, ["bravo", "triste", "calmo"][k % 3], floorf(3 + 13 * h(k, 4)))
	ob("plugue", Vector3(-5.35, 1.35, -5.78), Vector3(0, PI / 2 + PI, 0), 1.4)
	cam_c(Vector3(-2.9 + .5 * u, 1.6 + .5 * u, -9.6 + 1.6 * u), Vector3(-5.0, 1.15, -3.0 + 2 * u), 58, .02)
func p7(t: float, s: float, u: float) -> void:                             # cabo de guerra pelo mesmo fio
	var c := .35 * sin(s * 7)
	for k in 3:
		var x := npc(["FEIRA", "CACHOS", "DONA"][k], Vector3(-1.1 - .85 * k + c, .06, 1.5 + .12 * k), PI / 2, "puxar", t, "forca", [4, 7, 2][k]); x.pct += 0
		var y := npc(["ENTREGA", "AVO", "MENINA"][k], Vector3(1.1 + .85 * k + c, .06, 1.5 - .12 * k), -PI / 2, "puxar", t, "forca", [3, 6, 5][k]); y.pct += 0
	cabo(Vector3(-3.4 + c, 1.0, 1.75), Vector3(3.4 + c, 1.0, 1.7), -.0, 3); ob("plugue", Vector3(c, 1.0, 1.75), Vector3(0, 0, 0), 2.6)
	rua(t, 6, 4, -24, -6); cam_c(Vector3(-.5 + 1.0 * u, .85, 8.0), Vector3(0, 1.45, 1.4), 60, .06 * sin(s * 7))
func p8(t: float, s: float, u: float) -> void:                             # pendurado no poste, roubando luz
	var b := npc("CACHOS", Vector3(4.5, 1.75 + .06 * sin(t * 8), 7.35), PI, "abraco", t, "riso", 9 + 14 * u, 1.0); b.dois(-1.45, .02, -.35); b.r("coxaE", -1.0, 0, .3); b.r("coxaD", -1.0, 0, -.3); b.r("canelaE", 1.2); b.r("canelaD", 1.2); b.raiz.rotation.y = PI; b.r("cabeca", -.2, -.9)
	b.raiz.position = Vector3(4.5, 2.0 + .06 * sin(t * 8), 6.95 - .0); npc("AVO", Vector3(3.3, .06, 7.6), .8, "acenar", t, "bravo", 5); npc("FEIRA", Vector3(5.6, .2, 7.7), -.7, "apontar", t, "susto", 4); npc("MENINA", Vector3(2.4, .06, 6.6), .6, "pular", t, "riso", 8)
	cabo(Vector3(3.75, 4.75, 7.05), b.raiz.position + Vector3(-.1, 1.6, .1), .2, 6); rua(t, 6, 6, -20, 0)
	cam_c(Vector3(2.6 + .5 * u, .75, 11.6), Vector3(4.2, 2.75, 7), 58, -.05)
# ---------- B: escola
func classe(t: float, ac: String, cr: String, card := false, baixo := 0.0) -> void:
	cena(["S_escola", "S_fundo"]); interno("7E8E84")
	for k in 9:
		var p := Vector3(-2.6 + 2.0 * (k % 3), 0, -1.4 + 1.75 * (k / 3)); ob("carteira", p, Vector3(0, PI, 0))
		var tp: String = ["CACHOS", "MENINA", "MENINA", "MENINA", "CACHOS", "MENINA", "CACHOS", "MENINA", "CACHOS"][k]
		var real := [82, 64, 91, 73, 97, 58, 88, 69, 76][k] as float
		var b := npc(tp, p + Vector3(0, .02, .06), PI, ac, t, cr, real if not card else -1.0, .82)
		if card:
			var c := junta(b, "cabeca") * Vector3(0, .74, .0) - Vector3(0, baixo, 0)
			medidor_falso(c, k)
func medidor_falso(c: Vector3, k: int) -> void:                            # papelzinho 0% tapando a bateria de verdade
	ob("folha", c, Vector3(0, .1 * sin(k), PI / 2 + .1 * sin(k * 2.0)), 1.15); texto("0%", c + Vector3(0, 0, -.012), PI + .1 * sin(k), .0058, Color("B8241C"), 0, 0)
func p9(t: float, s: float, u: float) -> void:
	classe(t, "prova", "calmo"); sets.S_fundo.visible = false; npc("PROF", Vector3(1.7, 0, -3.6), -.2, "conversar", t, "fala", 100); texto("PROVA HOJE", Vector3(-.4, 2.05, -4.52), 0, .0125, Color("E8E4D4")); texto("SEM CHORO", Vector3(-.4, 1.40, -4.52), 0, .0065, Color("E8C85A"))
	cam_c(Vector3(-2.6 + 1.2 * u, 2.9 - .3 * u, 5.6 - .8 * u), Vector3(-.2, 1.1, -2.4), 58)
func p10(t: float, s: float, u: float) -> void:                            # proibido carregador
	cena(["S_escola"]); interno("7E8E84"); texto("PROIBIDO", Vector3(-.50, 2.22, -4.52), 0, .0082, Color("E8E4D4")); texto("CARREGADOR", Vector3(-.50, 1.62, -4.52), 0, .0082, Color("F0705E"))
	var b := npc("PROF", Vector3(1.55, 0, -2.4), -.35, "cintura", t, "fala_bravo", 100); b.r("uarmD", -2.0 + .2 * sin(t * 8), 0, -.1); b.r("farmD", -.5); item(b, "plugue", Vector3(0, -.12, .03), Vector3(1.5, 0, 0), "maoD", 1.5); cabo(mao(b), mao(b) + Vector3(-.25, -.75, .1), .05, 5)
	cam_c(Vector3(.4 + .3 * u, 1.35, 3.4 - .5 * u), Vector3(.62, 1.6, -3.2), 58, .03)
func p11(t: float, s: float, u: float) -> void:                            # aluno prepara o papel de 0%
	cena(["S_escola", "S_fundo"]); interno("7E8E84"); for k in 5: ob("carteira", Vector3(-2.0 + 1.9 * (k % 3), 0, .4 + 1.9 * (k / 3)), Vector3(0, PI, 0))
	var q := suave((s - .35) / .35)
	var b := npc("CACHOS", Vector3(-.1, .02, .46), PI, "cartaz" if s > .3 else "prova", t, "riso", 97 if q < .9 else -1, .82); b.topo = .72; b.r("cabeca", .05, .7 * sin(s * 5) * (1 - q)); b.cara("riso", t, Vector2(.9 * sin(s * 5), 0))
	var c := junta(b, "cabeca") * Vector3(0, .74, .0); if s > .25: medidor_falso(c - Vector3(0, .75 * (1 - q), .42), 1)
	npc("MENINA", Vector3(-2.0, .02, .46), PI, "prova", t, "riso", 64, .82).r("cabeca", .1, -.9); npc("MENINA", Vector3(1.8, .02, .46), PI, "prova", t, "calmo", 91, .82)
	cam_c(Vector3(.55 - .2 * u, 1.25, -2.4), Vector3(-.1, 1.12, .4), 50)
func p12(t: float, s: float, u: float) -> void:                            # a turma toda "sem bateria"
	classe(t, "prova" if s < .22 else "mesa", "riso" if s < .22 else "dorme", true, -.22); npc("PROF", Vector3(.6, 0, -3.5), 0, "susto", t, "susto", 100)
	cam_c(Vector3(-1.9 + 2.2 * u, 2.7, -4.2), Vector3(-.4, .55, 1.2), 64, .04)
func p13(t: float, s: float, u: float) -> void:                            # a prova passa, eles espiam
	classe(t, "mesa", "dorme", true, -.22); var b := npc("PROF", Vector3(-1.6, 0, -.3 + 1.0 * s), .0, "andar", t, "triste", 100); item(b, "folha", Vector3(.02, -.2, .05), Vector3(.2, .4, 0), "maoE")
	for k in 9:
		var c: B = pool["n" + ["CACHOS", "MENINA"][0 if k % 2 == 0 and k != 2 else 1]][0]; if s > .45: c.p.olhos.scale.y = .8
	var d: B = pool["nCACHOS"][0]; if s > .4: d.cara("riso", t, Vector2(.9, 0)); d.r("cabeca", .15, -.45)
	cam_c(Vector3(-1.9 + .3 * u, 1.45, -4.3 + .3 * u), Vector3(-1.75, .95, -.6), 60, -.04)
# ---------- C: Tel com 3%
func p14(t: float, s: float, u: float) -> void:                            # acorda no susto
	cena(["S_quarto"]); interno("6A7E8E")
	var q := suave((s - .30) / .22); var b := tel(Vector3(-1.6, .50, .1 - .75 * q), 0, "parado", t, "dorme" if q < .3 else "grito", 3); b.quadril.rotation.x = lerpf(-1.50, 0, q); b.quadril.position = Vector3(0, .15, 0); for l in ["E", "D"]: b.r("coxa" + l, lerpf(0, -1.52, q)); b.r("canela" + l, .05)
	if q > .3: b.dois(-1.9, .7, -1.7, -.4)
	b.topo = lerpf(.62, .84, q); cam_c(Vector3(1.2 - .4 * u, 1.75, 3.4 - .9 * u), Vector3(-1.4, 1.05, -.9), 52, .05)
func p15(t: float, s: float, u: float) -> void:                            # so 3%: o carregador estava fora da tomada
	cena(["S_quarto"]); interno("6A7E8E"); var b := tel(Vector3(-1.0, .0, -.3), .35, "cabeca", t, "susto", 3); b.topo = .74; b.cara("susto", t, Vector2(0, .9)); b.r("cabeca", -.18, .06 * sin(t * 20))
	ob("plugue", Vector3(.25, .07, 1.25), Vector3(0, 2.2, 0), 2.0); cabo(Vector3(.35, .06, 1.15), Vector3(2.2, .06, .2), 0, 5)
	cam_c(Vector3(-.15, 1.25, 2.6 - 1.0 * suave(u * 1.3)), Vector3(-.98, 1.48, -.3), 46, -.04)
func p16(t: float, s: float, u: float) -> void:                            # a mae manda correr
	cena(["S_quarto"]); interno("6A7E8E"); var m := npc("MAE", Vector3(1.75, 0, -.7), -.55, "cintura", t, "fala_bravo", 92); m.r("uarmD", -1.50 + .10 * sin(t * 12), 0, -.75); m.r("farmD", -.05); tel(Vector3(-.1, 0, .5), 1.7, "rendido", t, "susto", 3)
	cam_c(Vector3(.4 - .3 * u, 1.35, 5.0 - .5 * u), Vector3(.8, 1.3, -.3), 54, .02)
func p17(t: float, s: float, u: float) -> void:                            # sai de casa em disparada
	sol.rotation_degrees.y = 42; rua(t, 10, 4, -20, 26); var x := -6.3 + 5.2 * s
	tel(Vector3(minf(x, -.6), .12, 11 - 1.2 * s), PI / 2 - .5 * u, "correr", t, "grito", 3); npc("MAE", Vector3(-6.2, .2, 12.0), 1.3, "apontar", t, "fala_bravo", 92)
	cam_c(Vector3(.9 + .6 * u, .85, 14.2), Vector3(minf(x, -.6) + .3, 1.35, 10.6), 62, .05)
func corre(t: float, z: float, p: float, ac := "correr", cr := "grito", k := 1.0) -> B:
	return tel(Vector3(-.4, .06, z), 0, ac, t * k, cr, p)
func p18(t: float, s: float, u: float) -> void:                            # correr gasta
	sol.rotation_degrees.y = 42; var z := -14 + 6.5 * s; corre(t, z, 3 if s < .8 else 2); rua(t, 12, 5, -24, 10); ob("carro0", Vector3(-2.6, .06, -16 + 4 * s))
	cam_c(Vector3(2.6, 1.0, z + 3.0), Vector3(-.4, 1.35, z + .1), 54, -.04)
func p19(t: float, s: float, u: float) -> void:                            # congela para economizar
	var b := corre(CORTES[19], -4 + .5 * suave(s * 4), 2 if s < .5 else 1, "congelado", "susto"); b.r("cabeca", -.15); b.cara("susto", t, Vector2(.9 * sin(s * 9), .7)); rua(t, 10, 5, -24, 4); npc("AVO", Vector3(1.0, .06, -5.6 + 1.0 * s), 0, "andar", t, "riso", 34)
	cam_c(Vector3(.45, 1.15, .1 - .5 * u), Vector3(-.35, 1.42, -3.7), 44, .03)
func bus(p: Vector3, t: float, chefe := 40.0, dorme := 0.0, tel_ := true) -> void:
	pil_e = .72; ob("onibus", p)
	var m := npc("MOTORISTA", p + Vector3(.65, .62, 2.86), 0, "volante", t, "calmo", chefe); m.topo = .66
	if dorme > 0: m.cara("dorme", t); m.r("torso", .62 * dorme); m.r("cabeca", .55 * dorme, .2); m.dois(-.75, .1, -.4)
	for k in 7:
		if k == 1 and tel_: var b := tel(p + Vector3(-.78, .62, 1.24), 0, "sentado", t, "feliz" if dorme == 0 else "susto", 1); b.topo = .66; continue
		var b2 := npc(["DONA", "ENTREGA", "AVO", "FEIRA", "MENINA", "CHEF", "CACHOS"][k], p + Vector3(.78 if k % 2 == 0 else -.78, .62, 1.24 - 1.2 * (k / 2)), 0, "sentado", t, "calmo" if dorme == 0 else "susto"); b2.topo = .66
func p20(t: float, s: float, u: float) -> void:                            # o onibus chega
	var z := 1.5 + 7.0 * suave(minf(1, s / .75)) - 7.0; bus(Vector3(1.7, .06, z), t, 1, 0, false); pil_e = .8; tel(Vector3(-1.15 + .25 * u, .06, 5.4 - .3 * u), .9 if s < .7 else 1.6, "acenar" if s < .7 else "andar", t, "riso", 1); rua(t, 8, 7, -26, 0)
	cam_c(Vector3(-2.6, 1.15, 9.8 - .5 * u), Vector3(.7, 1.55, 3), 58, -.03)
func interior(t: float) -> void:
	for k in sets: sets[k].position.z = moldes[k].position.z - 5.5 * (t - CORTES[21])
	sets.A_chao.position = moldes.A_chao.position + Vector3(0, 0, -5.5 * (t - CORTES[21]))
func p21(t: float, s: float, u: float) -> void:                            # alivio no banco
	bus(Vector3(1.7, .06, .03 * sin(t * 13)), t, 2 if s < .6 else 1); cid_anda(-6.0 * s)
	cam_c(Vector3(1.55, 2.02, 3.3), Vector3(1.05 , 1.55, .6), 62, .03 * sin(t * 3))
func cid_anda(z: float) -> void:
	for k in sets: sets[k].position.z = moldes[k].position.z + z
func p22(t: float, s: float, u: float) -> void:                            # motorista apaga no volante
	var q := suave((s - .58) / .22); cid_anda(-6.0 * 1.12 - 6.0 * minf(s, .8) + 2.4 * pow(minf(s, .8), 2)); bus(Vector3(1.7, .06, 0), t, 1 if s < .55 else 0, maxf(.001, q) if s > .5 else 0.0); pil_e = .85
	cam_c(Vector3(1.75, 1.95, 6.9 - .9 * suave(u * 1.6)), Vector3(2.1, 1.68, 2.6), 46, .07 * q)
func p23(t: float, s: float, u: float) -> void:                            # todos descem
	ob("onibus", Vector3(1.7, .06, -3)); var m := npc("MOTORISTA", Vector3(2.35, .68, -.14), 0, "volante", t, "dorme", 0); m.topo = .62; m.r("torso", .62); m.r("cabeca", .55, .2)
	for k in 6: var q := s * 1.5 - k * .28; npc(["CHEF", "FEIRA", "DONA", "CACHOS", "AVO", "MENINA"][k], Vector3(.2 - 1.0 * clampf(q, 0, 1.6) - .25 * k * float(q > 1), .06 + .5 * clampf(1 - q * 1.6, 0, 1), .25 - clampf(q - .9, 0, 9) * 1.6), -PI / 2 if q < 1 else PI, "correr" if q < 1.7 else "comemorar", t, "forca")
	tel(Vector3(-1.9, .06, 1.6), .5, "ideia", t, "riso", 1); cam_c(Vector3(-3.4 + .5 * u, 1.45, 5.6), Vector3(.2, 1.35, -.6), 58, .03)
func empurra(t: float, z: float, n := 7) -> void:
	ob("onibus", Vector3(0, .06, z)); var m := npc("MOTORISTA", Vector3(.65, .68, z + 2.86), 0, "volante", t, "dorme", 0); m.topo = .62; m.r("torso", .62); m.r("cabeca", .55, .2)
	for k in n: npc(["CHEF", "FEIRA", "TEL", "DONA", "ENTREGA", "AVO", "MENINA"][k], Vector3(-1.35 + .45 * k if k < 7 else 0, .06, z - 4.95 - .28 * (k % 2)), 0, "empurrar", t, "forca", 1 if k == 2 else floorf(12 + 40 * h(k, 3)))
func p24(t: float, s: float, u: float) -> void:                            # empurra!
	sol.rotation_degrees = Vector3(-35, 150, 0); var z := 2 + 1.5 * s; empurra(t, z); rua(t, 6, 3, -20, 12); cam_c(Vector3(3.3, .55, z - 7.6), Vector3(-.1, 1.15, z - 3.6), 58, -.07)
func p25(t: float, s: float, u: float) -> void:                            # chega na estacao
	var z := 20.5 + 1.6 * s; empurra(t, z); letreiro(); for k in 5: npc(TP[k + 1], Vector3(-4.8 + 9.4 * (k % 2) + .3 * k, .1, 28.5 + 1.0 * k), PI, "comemorar", t, "riso")
	cam_c(Vector3(-3.3 + .8 * u, 2.9 + .5 * u, 9.0 + 1.6 * s), Vector3(-.2, 3.6, 29), 60, .03)
func letreiro() -> void:
	sol.rotation_degrees = Vector3(-32, 160, 0); amb.ambient_light_energy = .95
	texto("RECARGA", Vector3(0, 6.42, 30.74), PI, .0165, Color("F2F0E4")); texto("R$ 100", Vector3(0, 2.62, 37.6), PI, .0155, Color("F2C33A"))
func p26(t: float, s: float, u: float) -> void:                            # cheguei!
	letreiro(); npc("CHEF", Vector3(0, .06, 37.0), PI, "acenar", t, "feliz", 100); tel(Vector3(.1, .06, 32.0 + 2.2 * minf(s, 1.1)), .0 if s < 1.1 else 0.0, "correr" if s < 1.1 else "esticar", t * .8, "riso", 1); for k in 4: npc(TP[(k * 2) % 7], Vector3([-4.7, 4.7, -4.6, 4.5][k], .16, 33.2 + 3.6 * (k / 2) - 1.0), .3 * k, "parado", t, "feliz", 40 + 50 * fposmod(t * .5 + k * .3, 1))
	cam_c(Vector3(-1.9 + .5 * u, 1.35, 28.6 + 1.0 * u), Vector3(.1, 1.75, 36), 58)
func p27(t: float, s: float, u: float) -> void:                            # atendente mostra a tabela
	letreiro(); var c := npc("CHEF", Vector3(.95, .06, 37.0), PI + .25, "apontar", t, "fala", 100); c.r("cabeca", 0, .2); var b := tel(Vector3(-1.05, .06, 34.75), .25, "parado", t, "susto", 1); b.r("cabeca", -.25)
	cam_c(Vector3(-1.4 + .5 * u, 1.75, 30.6), Vector3(.0, 1.85, 37), 50, .02)
func p28(t: float, s: float, u: float) -> void:                            # cem reais!
	letreiro(); var b := tel(Vector3(0, .06, 34.3), PI, "maoscab", t, "grito", -1); b.dois(-2.35, .75, -1.9, -.5); b.r("cabeca", -.1, .15 * sin(t * 18))
	var w := suave((s - .35) / .3); cam_c(Vector3(.1, 1.8, 31.4), Vector3(0, 1.75, 37.6), lerpf(60, 42, suave(u * 1.4)), .05 * w)
func p29(t: float, s: float, u: float) -> void:                            # so tinha dois
	letreiro(); var b := tel(Vector3(-.1, .06, 34.6), PI - .15, "mostrar", t, "triste", 1); b.topo = .78; b.r("farmD", -.95); b.cara("triste", t, Vector2(0, -.9)); var m := mao(b); for k in 2: ob("moeda", m + Vector3(-.05 + .13 * k, .10 + .05 * k, -.06), Vector3(-.5, .3 - .5 * k, 0), .75)
	npc("CHEF", Vector3(.9, .06, 37.0), PI + .2, "cruzar", t, "bravo", 100); cam_c(Vector3(-.45, 1.35, 31.9 + .3 * u), Vector3(-.1, 1.42, 34.6), 50, -.03)
# ---------- D: o vendedor clandestino
func viela() -> void:
	cena(["S_beco"]); noite(.40, 999); amb.background_color = Color("2A3340"); amb.ambient_light_energy = 1.05; sol.rotation_degrees = Vector3(-58, 25, 0); sol.light_energy = .9
func p30(t: float, s: float, u: float) -> void:                            # psiu
	viela(); var v := npc("VENDEDOR", Vector3(.9, 0, -2.5), .1 + .0 * s, "conversar", t, "calmo", 77); v.r("uarmD", -1.5 + .3 * sin(t * 9), 0, -.1); v.r("farmD", -.9 + .5 * sin(t * 9)); tel(Vector3(-.75, 0, 1.2 - .5 * s), PI - .55, "andar" if s < .8 else "parado", t * .6, "susto", 1)
	cam_c(Vector3(-1.5 + .3 * u, 1.55, 4.6 - .6 * u), Vector3(.5, 1.55, -2.5), 54, .06)
func vende(t: float, z := -2.5) -> B:
	var v := npc("VENDEDOR", Vector3(.2, 0, z), 0, "casaco", t, "fala", 77)
	for l in ["E", "D"]: var g := 1.0 if l == "E" else -1.0; ob("aba" + l, Vector3(.2 + g * .16, .32, z + .16), Vector3(0, -g * .22, 0), 1.0)
	return v
func p31(t: float, s: float, u: float) -> void:                            # abre o casaco
	viela(); var q := suave(s / .3); vende(t); for l in ["E", "D"]: pool["oaba" + l][0].scale.x = maxf(.12, q)
	cam_c(Vector3(-.1, 1.05, 1.0 - .7 * u), Vector3(.2, 1.12, -2.5), 50, -.03)
func p32(t: float, s: float, u: float) -> void:                            # detalhe dos carregadores
	viela(); vende(t); var b := tel(Vector3(-1.15, 0, -1.2), PI - .85, "ideia", t, "riso", 1); b.r("cabeca", 0, -.1)
	cam_c(Vector3(1.75 - 1.0 * u, 1.18, -.15), Vector3(.05, 1.25, -2.45), 52, .05)
func p33(t: float, s: float, u: float) -> void:                            # negocio fechado
	viela(); var v := npc("VENDEDOR", Vector3(.65, 0, -2.5), -PI / 2 + .35, "aperto", t * .3, "riso", 77); var b := tel(Vector3(-.65, 0, -2.4), PI / 2 - .25, "aperto", t * .3, "riso", 1); item(v, "pirata", Vector3(0, -.10, .08), Vector3(1.5, 0, 0), "maoD", 1.25); b.r("uarmE", -1.0); b.r("farmE", -.7); item(b, "moeda", Vector3(0, -.13, .02), Vector3.ZERO, "maoE")
	cam_c(Vector3(.1, 1.25, 1.9 - .4 * u), Vector3(0, 1.3, -2.45), 54)
func pluga(b: B, pct: float) -> void:                                      # carregador ligado na bateria da cabeca
	var m: Vector3 = junta(b, "cabeca") * Vector3(.40, b.topo, 0); ob("pirata", m + Vector3(.12, 0, 0), Vector3(0, 0, PI / 2), .9)
func p34(t: float, s: float, u: float) -> void:                            # liga e treme
	viela(); var b := tel(Vector3(0, 0, -1.6), .05, "tremer", t, "forca", floorf(1 + 62 * u)); pluga(b, 0); faiscas(Vector3(0, 1.5, -1.5), t, 7, .8, .30); npc("VENDEDOR", Vector3(1.4, 0, -3.2), -.5, "susto", t, "susto", 77)
	cam_c(Vector3(-.5 + .3 * u, 1.05, 1.6) + treme(t, .015), Vector3(.05, 1.4, -1.6), 50, .05 * sin(s * 20))
func p35(t: float, s: float, u: float) -> void:                            # 100%!
	viela(); var q := clampf(s / .95, 0, 1); var b := tel(Vector3(0, 0, -1.6), 0, "tremer" if q < 1 else "comemorar", t, "forca" if q < 1 else "riso", floorf(63 + 37 * q)); if q < 1: pluga(b, 0)
	faiscas(Vector3(0, 1.6, -1.5), t, 3 if q < 1 else 8, .9, .30); npc("VENDEDOR", Vector3(1.4, 0, -3.2), -.5, "comemorar", t, "riso", 77)
	cam_c(Vector3(.5 - .8 * u, .75, 2.0 - .3 * u), Vector3(0, 1.45, -1.6), 52, -.05)
func p36(t: float, s: float, u: float) -> void:                            # olha para cima: continua subindo
	rua(t, 10, 8, -24, -2); var b := tel(Vector3(0, .06, 2), .1, "parado", t, "riso" if s < .5 else "susto", floorf(100 + 24 * maxf(0, u - .25))); b.topo = .74; b.r("cabeca", -.22 * suave((s - .4) / .2), 0); b.cara("riso" if s < .5 else "susto", t, Vector2(0, .9 * suave((s - .4) / .2)))
	cam_c(Vector3(.4, 1.25, 4.55 - .3 * u), Vector3(0, 1.48, 2), 44)
func sobe(t: float, s: float, pct: float, e: float, f: float) -> B:        # a bateria incha
	var b := tel(Vector3(0, .06, 2), 0, "tremer", t, "grito", -1); medidor_grande(b, pct, e, t); faiscas(Vector3(0, 1.8, 2), t, int(5 + 7 * f), .8 + .7 * f, .3 + .25 * f); return b
var grande := []
func medidor_grande(b: B, pct: float, e: float, t: float) -> void:
	grande = [b.raiz.position + Vector3(0, 1.13 + .62 + .26 * e, 0), pct, e, t]
func p37(t: float, s: float, u: float) -> void:
	rua(t, 10, 8, -24, -2); sobe(t, s, floorf(125 + 70 * u), 1.2 + .3 * u, .2); cam_c(Vector3(-.7 + .5 * u, .85, 5.2), Vector3(0, 1.62, 2), 50, .05 * sin(s * 11)); medidor(grande[0], grande[1], grande[2], t)
func p38(t: float, s: float, u: float) -> void:
	rua(t, 10, 8, -24, -2); sobe(t, s, floorf(200 + 90 * u), 1.7 + .2 * u, .5); npc("AVO", Vector3(-1.9, .06, 1.1), .9, "susto", t, "susto", 42); npc("DONA", Vector3(1.9, .06, .9), -.9, "susto", t, "susto", 55)
	cam_c(Vector3(.6, .7, 6.6 - .8 * suave(s * 4)) + treme(t, .02), Vector3(0, 1.75, 2), 50, -.05); medidor(grande[0], grande[1], grande[2], t)
func p39(t: float, s: float, u: float) -> void:
	sobe(t, s, floorf(500 + 220 * u), 2.4 + .4 * u, .9); for k in 8: npc(TP[k % 7], Vector3((-1 if k % 2 else 1) * (2.0 + .45 * k), .06, .8 - .6 * k + 0), (-1 if k % 2 else 1) * 1.7, "panico" if k > 1 else "susto", t, "grito", -2)
	cam_c(Vector3(-1.2 + .6 * u, .5, 6.9) + treme(t, .035), Vector3(0, 2.15, 2), 56, .07 * sin(s * 13)); medidor(grande[0], grande[1], grande[2], t)
func p40(t: float, s: float, u: float) -> void:                            # mil por cento: onda de choque
	var w := clampf((s - .1) / .7, 0, 1); var b := tel(Vector3(0, .06 + .5 * suave(s * 3), 2), 0, "esticar", t, "grito", -1); medidor_grande(b, 1000, 3.4, t); faiscas(Vector3(0, 2.4, 2), t, 22, 2.2, .7)
	for k in 12:
		var g := k * .5236 + .3; var r := 2.2 + 3.4 * w; var c := npc(TP[k % 7], Vector3(sin(g) * r, .1 + 1.5 * sin(PI * minf(1, w * 1.1)), 2 + cos(g) * r * .8 - 1.5), g, "cair" if w < 1 else "apagado", t, "grito", -2); if w < 1: c.quadril.rotation.x = -1.0 * w
	for k in 14: var g := k * .4488; ob("poeira", Vector3(sin(g) * (1 + 7 * w), .25, 2 + cos(g) * (1 + 7 * w)), Vector3.ZERO, .55 * (1 - w) + .01).material_override = po()
	cam_c(Vector3(.8, 1.3 + 1.6 * u, 10.2 + 1.2 * u) + treme(t, .06 * (1 - u)), Vector3(0, 2.3, 1.5), 58, -.04); medidor(grande[0], grande[1], grande[2], t)
var _po: StandardMaterial3D
func po() -> Material:
	if _po == null: _po = StandardMaterial3D.new(); _po.albedo_color = Color(.72, .88, .92, .35); _po.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _po.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _po
# ---------- E: poderes
func raio_tel(t: float, z: float) -> void:
	corre(t, z, 1000, "correr", "riso", 1.7); faiscas(Vector3(-.4, 1.0, z - .9), t, 6, .7, .32); for k in 7: ob("poeira", Vector3(-.4 + .5 * sin(k * 3.0), .15 + .06 * k, z - .8 - k * .55), Vector3.ZERO, .10 + .05 * k).material_override = po()
func p41(t: float, s: float, u: float) -> void:                            # passa os carros
	sol.rotation_degrees.y = 42; var z := -24 + 16 * s; raio_tel(t, z); for k in 3: ob("carro%d" % k, Vector3(-2.35, .06, -17 + 7 * s + 6.5 * k), Vector3.ZERO)
	rua(t, 10, 2, -24, 14); cam_c(Vector3(2.9, .95, z + 2.6), Vector3(-.9, 1.25, z), 58, -.05)
func p42(t: float, s: float, u: float) -> void:                            # de frente, carros ficando para tras
	var z := -8 + 13 * s; raio_tel(t, z); ob("carro0", Vector3(-2.3, .06, z - 1.5 - 7 * s)); ob("carro3", Vector3(1.8, .06, z - 2.4 - 6 * s)); npc("GUARDA", Vector3(3.0, .06, z + .6 - 8 * s), -.9, "susto", t, "susto", 71); rua(t, 8, 2, -20, 20)
	cam_c(Vector3(.3, .5, z + 4.2), Vector3(-.3, 1.35, z), 62, .06 * sin(s * 9))
func p43(t: float, s: float, u: float) -> void:                            # levanta um caminhao
	var y := .06 + 1.02 * suave(s / .35) + .05 * sin(t * 9) * float(s > .4); ob("caminhao", Vector3(.4, y, 0), Vector3(.02 * sin(t * 5), PI / 2, .03 * sin(t * 7)))
	var b := tel(Vector3(0, .06, .55), .05, "segurateto", t, "riso", -1); b.dois(-2.95, .16, -.15); medidor_grande(b, 1000, 1.3, t); grande[0] = Vector3(1.25, .98, 1.7); npc("MOTORISTA", Vector3(-3.0, .06, 2.4), 1.9, "rendido", t, "grito", 45); npc("MENINA", Vector3(2.9, .06, 2.2), -2.2, "pular", t, "riso", 66); npc("CACHOS", Vector3(3.7, .06, 1.6), -2.0, "comemorar", t, "riso", 38); rua(t, 6, 3, -24, -6)
	cam_c(Vector3(-1.0 + .8 * u, .6, 7.6 + 2.6 * u), Vector3(.1, 1.45 + .4 * u, 0), 58, -.04); medidor(grande[0], 1000, 1.15, t)
func aperta(t: float, tp: String, x: float, z: float, p: float) -> void:
	npc(tp, Vector3(x + .62, .06, z), -PI / 2 + .12, "aperto", t, "riso" if p > 40 else "triste", p)
func p44(t: float, s: float, u: float) -> void:                            # aperto de mao que carrega
	var b := tel(Vector3(-.60, .06, 2), PI / 2 - .12, "aperto", t, "riso", 1000); b.sem = 0; var v := npc("AVO", Vector3(.60, .06, 2.08), -PI / 2 + .12, "aperto", t, "triste" if s < .5 else "riso", floorf(4 + 96 * suave((s - .3) / .6)))
	v.topo = .84; if s > .25: faiscas(Vector3(0, 1.0, 2.1), t, 6, .30, .24)
	rua(t, 8, 3, -24, -4); cam_c(Vector3(.15, 1.05, 7.2 - .8 * u), Vector3(0, 1.38, 2), 52, .04)
func p45(t: float, s: float, u: float) -> void:                            # um atras do outro
	var x := -3.4 + 4.6 * s; var b := tel(Vector3(x, .06, 3.2), PI - .5, "aperto", t, "riso", 1000); b.r("coxaE", -.5 * sin(t * 12)); b.r("coxaD", .5 * sin(t * 12))
	for k in 7: var q := clampf((x + .6 + 3.0 - k * 1.05) / .6, 0, 1); npc(TP[k], Vector3(-3.0 + 1.05 * k, .06, 1.9), 0, "aperto" if q > .1 and q < .9 else ("comemorar" if q >= .9 else "parado"), t, "riso" if q > .5 else "triste", floorf(5 + k + (95 - k) * q))
	faiscas(Vector3(x - .1, 1.05, 2.5), t, 5, .3, .22); rua(t, 6, 3, -24, -6); cam_c(Vector3(x + 1.0, 1.5, 8.6), Vector3(x + .45, 1.2, 1.9), 56, .03)
func p46(t: float, s: float, u: float) -> void:                            # a noticia corre: todos correndo
	for k in 26: npc(TP[(k * 3 + k / 7) % 7], Vector3(-3.4 + 6.8 * fposmod(k * .618, 1.0), .06, -13 + k * .75 + 5.5 * s), 0, ["correr", "correr", "comemorar"][k % 3] if k % 3 < 2 else "panico", t, ["riso", "feliz"][k % 2], floorf(2 + 9 * h(k, 5)))
	cam_c(Vector3(-1.0 + .4 * u, 2.6 - .5 * u, 14.6 + 1.5 * u), Vector3(0, 1.3, 2 + 3 * u), 58, .03)
func fila(t: float, n := 54) -> void:
	for k in n:
		var f := k / 18; var z := 9.2 - (k % 18) * .95 if f != 1 else -6.9 + (k % 18) * .95; var x := -3.0 + 2.9 * f + .22 * sin(k * 2.1); if k < 4: x = -4.7 + .45 * k
		npc(TP[(k * 2 + k / 7) % 7], Vector3(x, .2 if absf(x) > 3.95 else .06, z), PI if f == 1 else 0.0, ["parado", "cintura", "conversar", "cruzar"][k % 4], t, ["calmo", "feliz"][k % 2], floorf(2 + 12 * h(k, 5)))
func banca(t: float, ac := "aperto", cr := "riso") -> B:
	sol.rotation_degrees.y = 42
	ob("mesa", Vector3(-4.75, .2, 11.0), Vector3(0, PI, 0)); ob("placa", Vector3(-6.35, .2, 12.6), Vector3(0, .55, 0), 1.15)
	texto("RECARGA", Vector3(-6.35, .2, 12.6) + Vector3(0, 1.72, .052).rotated(Vector3.UP, .55), .55, .0062, Color("E8E4D4")); texto("R$ 1", Vector3(-6.35, .2, 12.6) + Vector3(0, 1.32, .052).rotated(Vector3.UP, .55), .55, .0072, Color("F2C33A"))
	return tel(Vector3(-4.75, .2, 11.75), PI, ac, t, cr, 1000)
func p47(t: float, s: float, u: float) -> void:                            # fila gigantesca, de cima
	fila(t); banca(t); cam_c(Vector3(1.6 - .8 * u, 11.0 - 3.0 * u, 21 - 2 * u), Vector3(-1.0, 0, 2.5), 58, -.05, 80)
func p48(t: float, s: float, u: float) -> void:                            # na porta de casa
	fila(t, 17); banca(t, "aperto"); npc("MAE", Vector3(-6.3, .2, 10.6), 1.4, "cintura", t, "susto", 88); cam_c(Vector3(1.4 - .5 * u, 2.1, 17.6 - .4 * u), Vector3(-4.6, 2.3, 8.6), 58, .02)
func p49(t: float, s: float, u: float) -> void:                            # atendendo, um real cada
	fila(t, 9); banca(t); var c := npc("FEIRA", Vector3(-4.65, .2, 10.35), 0, "aperto", t, "riso", floorf(4 + 96 * suave((s - .2) / .7))); c.pct += 0; faiscas(Vector3(-4.7, 1.25, 11.05), t, 4, .22, .20)
	cam_c(Vector3(-2.2 - .4 * u, 1.55, 13.6 - .3 * u), Vector3(-5.1, 1.35, 11.2), 54, -.03)
func p50(t: float, s: float, u: float) -> void:                            # as moedas caem
	banca(t, "comemorar"); for k in 26:
		var q := s - k * .028; var y := .98 + (0.05 + .012 * (k / 4)); if q > 0: ob("moeda", Vector3(-4.75 + .42 * (h(k, 1) - .5) * 2, maxf(y, 2.9 - 6 * q * q), 11.0 - .22 * (h(k, 2) - .5) * 2), Vector3(-PI / 2 if 2.9 - 6 * q * q < y else q * 14, k, 0), .95)
	cam_c(Vector3(-3.7, 1.6, 8.5 + .3 * u), Vector3(-4.72, 1.4, 11.5), 52, .03)
func p51(t: float, s: float, u: float) -> void:                            # rico
	ob("monte", Vector3(-1, .02, 6), Vector3.ZERO, 1.15); for k in 4: ob("saco", Vector3(-1 + [-2.9, 2.8, -2.2, 3.4][k], .05, 6 + [1.2, 1.0, 2.0, 2.0][k]), Vector3(0, k, 0), 1.1)
	var b := tel(Vector3(-1, 1.30, 6.45), .05, "rei", t, "riso", 1000); b.r("coxaE", -1.25, 0, .15); b.r("coxaD", -1.35, 0, -.25); b.r("canelaE", .5); b.r("canelaD", .3); b.quadril.position.y = .25
	for k in 14: ob("moeda", Vector3(-3.6 + 5.2 * h(k, 1), .1 + fposmod(4.5 * h(k, 2) - 4 * t, 4.5), 5 + 3 * h(k, 3)), Vector3(t * 9 + k, k, 0), 1.0)
	npc("RICO", Vector3(2.4, .06, 4.6), -.7, "susto", t, "susto", 99); rua(t, 6, 3, -24, 0); cam_c(Vector3(-2.2 + 1.6 * u, .8, 11.4 - .8 * u), Vector3(-1, 1.9, 6), 54, -.04)
# ---------- F: o prefeito
func p52(t: float, s: float, u: float) -> void:                            # a multidao abre caminho
	var z := -3 + 2.4 * s; npc("PREFEITO", Vector3(0, .06, z), 0, "andar", t, "bravo", 23, 1.08); for k in 14: var l := -1.0 if k % 2 else 1.0; npc(TP[k % 7], Vector3(l * (1.05 + .7 * suave(s * 1.4) + .5 * h(k, 1)), .06, 3.5 - k * .8), -l * 1.3, "susto" if k % 3 == 0 else "parado", t, "susto", -2)
	for k in 4: npc("GUARDA", Vector3(-1.2 + .8 * k, .06, z - 1.8 - .4 * (k % 2)), 0, "marchar", t, "bravo", 60 + 7 * k)
	cam_c(Vector3(.35, 1.1, 6.6 - .2 * u), Vector3(0, 1.5, -2), 56, .02)
func p53(t: float, s: float, u: float) -> void:                            # tropa marchando, camera no chao
	var z := -4 + 2.4 * s; for k in 9: npc("GUARDA", Vector3(-1.7 + 1.7 * (k % 3), .06, z - 1.6 * (k / 3)), 0, "marchar", t, "bravo", floorf(50 + 5 * k))
	npc("PREFEITO", Vector3(.85, .06, z + 1.4), 0, "andar", t, "bravo", 23, 1.08); rua(t, 6, 3, -24, 6); cam_c(Vector3(-2.3 + 1.0 * u, .38, z + 5.2), Vector3(.15, 1.45, z - .2), 66, -.06)
func roda(t: float, ac := "cruzar", cr := "bravo") -> void:
	for k in 6: var g := -1.35 + .54 * k; npc("GUARDA", Vector3(-2 + sin(g) * 2.7, .06, 5 - cos(g) * 2.5), -g + .0, ac if k % 2 else "cintura", t, cr, floorf(50 + 6 * k))
func p54(t: float, s: float, u: float) -> void:                            # maos para cima
	roda(t); var b := tel(Vector3(-2, .06, 5), .1, "rendido", t, "grito", 1000); b.cara("susto", t, Vector2(.9 * sin(s * 7), 0)); cam_c(Vector3(-1.6, 1.25, 9.1 - .8 * u), Vector3(-2, 1.45, 5), 50, .04 * sin(s * 6))
func p55(t: float, s: float, u: float) -> void:                            # esconde a placa atras das costas
	roda(t); var b := tel(Vector3(-2, .06, 5), .25, "esconder", t, "riso", 1000); b.cara("riso", t, Vector2(.9 * sin(s * 5), 0)); var g := Vector3(0, .75, -.30).rotated(Vector3.UP, .25); ob("quadro", Vector3(-2, .06, 5) + g, Vector3(0, .25, .06 * sin(t * 9)), .78); texto("RECARGA R$ 1", Vector3(-2, .06, 5) + g + Vector3(0, .60, .04).rotated(Vector3.UP, .25), .25, .0042, Color("F2C33A"))
	cam_c(Vector3(-1.0 - .4 * u, 1.05, 8.7), Vector3(-1.95, 1.25, 5), 48, -.03)
func p56(t: float, s: float, u: float) -> void:                            # proposta
	roda(t, "parado", "feliz"); var q := suave(s / .5); var v := npc("PREFEITO", Vector3(-.75, .06, 5.35), -1.15, "mostrar", t, "bravo" if q < .5 else "riso", 21, 1.08); var o := item(v, "folha", Vector3(0, -.12, .14), Vector3(.25, 0, 0), "maoD", .85); o.rotation = Vector3(-.1, .2, .05); texto("CONTRATO", o.position + Vector3(.0, .15, .02).rotated(Vector3.UP, .2), .2, .0011, Color("2A2A2E"), -.1)
	tel(Vector3(-2.15, .06, 5.3), 1.0, "parado", t, "susto", 1000); cam_c(Vector3(-1.2, 1.4, 10.2 - 1.0 * u), Vector3(-1.4, 1.5, 5.3), 54)
func p57(t: float, s: float, u: float) -> void:                            # apagao, quadra por quadra
	noite(1.0, 75 * (1 - suave(s / 1.05)) + .01, Vector2(0, 30)); rua(t, 14, 3, -20, 22); turba(10, -3, 3, -10, 20, ["susto", "cabeca", "parado"], t, ["susto"], 99, 0, 4)
	cam_c(Vector3(-2 + 2 * u, 15 + 1.5 * u, 34), Vector3(0, 3.0, -8), 58, .03)
func p58(t: float, s: float, u: float) -> void:                            # gente desligando no escuro
	noite(1.0, .01); for k in 9: var q := s - .1 * k; var b := npc(TP[k % 7], Vector3(-2.6 + .68 * k, .06, 3 + .6 * sin(k * 2.0)), .1 * sin(k), "parado", t, "susto", 1 if q < .1 else 0); if q >= .1: b.desliga((q - .1) / .3)
	cam_c(Vector3(-1.4 + 1.6 * u, .8, 8.2), Vector3(0, .95, 3), 56, -.04)
func p59(t: float, s: float, u: float) -> void:                            # a cadeira vazia da usina
	cena(["S_usina"]); interno("2A323C", -55, 20); sol.light_energy = .9; amb.ambient_light_energy = .6; npc("PREFEITO", Vector3(-2.2, 0, 2.4), PI - .3, "apontar", t, "fala", 19, 1.08); tel(Vector3(-1.0, 0, 3.0), PI + .1, "parado", t, "susto", 1000); texto("USINA", Vector3(0, 8.7, -9.1), 0, .024, Color("F2C33A"))
	cam_c(Vector3(-3.6 + 1.4 * u, 1.5 + 1.2 * u, 8.6 - .8 * u), Vector3(.2, 2.7, -2), 60, .03)
func trono(t: float, ac := "rei", cr := "riso") -> B:
	cena(["S_usina"]); interno("2A323C", -55, 20); sol.light_energy = .95; amb.ambient_light_energy = .68; texto("USINA", Vector3(0, 8.7, -9.1), 0, .024, Color("F2C33A"))
	faiscas(Vector3(-4.2, 5.8, -1.5), t, 4, .7, .55); faiscas(Vector3(4.2, 5.8, -1.5), t + 3, 4, .7, .55); return tel(Vector3(0, .50, .06), 0, ac, t, cr, 1000)
func p60(t: float, s: float, u: float) -> void:                            # salario
	trono(t, "sentado"); var v := npc("PREFEITO", Vector3(1.75, .3, 1.2), -1.0, "segurar", t, "riso", 100, 1.08); var m := (mao(v, "D") + mao(v, "E")) * .5 - Vector3(0, .38, 0); ob("saco", m + Vector3(0, -.12, 0), Vector3(0, .2, 0), .95); texto("R$ 10 MIL", m + Vector3(-.05, .22, .45), .0, .0036, Color("F6EBD0"), 0, 14)
	for k in 5: ob("saco", Vector3(-1.5 - .7 * (k % 2), .32 + .0 * k, 1.0 - .7 * (k / 2)), Vector3(0, k, 0), 1.0)
	cam_c(Vector3(-.3 + .6 * u, 1.55, 7.0 - .5 * u), Vector3(.62, 1.55, .2), 56, .02)
func p61(t: float, s: float, u: float) -> void:                            # so ficar sentado
	var b := trono(t, "rei"); b.r("canelaE", .5); b.r("canelaD", .75); npc("CHEF", Vector3(-1.9, .3, .9), 1.0, "bandeja", t, "calmo", 100); cam_c(Vector3(-1.7 + .5 * u, 1.0, 4.4), Vector3(-.1, 1.55, 0), 52, -.05)
func p62(t: float, s: float, u: float) -> void:                            # close, folgado
	var b := trono(t, "rei"); b.topo = .74; cam_c(Vector3(.5, 1.75, 3.0 - .6 * u), Vector3(0, 1.75, 0), 44, .03)
func p63(t: float, s: float, u: float) -> void:                            # a cidade inteira acende
	noite(1.0, 85 * suave((s - .15) / 1.3) + .01, Vector2(0, 34)); turba(20, -3.4, 3.4, -16, 24, ["comemorar", "pular", "acenar"], t, ["riso"], 0, 0, 4); rua(t, 10, 3, -20, 22)
	cam_c(Vector3(2.5 - 3 * u, 3.5 + 14 * suave(u), 28 + 7 * u), Vector3(0, 3.4, -4), 60, -.03)
# ---------- G: a mae
func p64(t: float, s: float, u: float) -> void:                            # ela descobriu
	cena(["S_cozinha"]); interno("A8906C"); var m := npc("MAE", Vector3(.3, 0, -.3), .05, "ideia" if s > .9 else "testa", t, "riso" if s > .9 else "calmo", 86); m.cara("riso" if s > .9 else "calmo", t, Vector2(.9 * sin(s * 3), 0)); item(m, "plugue", Vector3(0, -.12, .03), Vector3(1.5, 0, 0), "maoE", 1.6)
	cam_c(Vector3(-.25, 1.35, 3.2 - .9 * u), Vector3(.25, 1.38, -.3), 48, .03)
func ligado(t: float) -> B:
	cena(["S_cozinha"]); interno("A8906C"); var b := tel(Vector3(.1, 0, -.2), 0, "sentado", t, "triste", 1000); ob("carteira", Vector3(.1, -.0, -.2), Vector3(0, PI, 0), 1.0).visible = false; ob("caixote_", Vector3.ZERO) if moldes.has("caixote_") else null
	b.quadril.position.y = .13; for l in ["E", "D"]: b.r("coxa" + l, -1.45, 0, .22 if l == "E" else -.22); b.r("canela" + l, .15)
	for q in [[Vector3(-3.0, .9, -2.2), "E"], [Vector3(-1.9, .5, -2.3), "E"], [Vector3(1.6, 1.0, -2.75), "D"], [Vector3(3.1, 1.1, -2.5), "D"], [Vector3(3.3, .2, -.9), "D"]]: cabo(q[0], junta(b, "farm" + q[1]) * Vector3(0, -.12, 0), .45, 8)
	faiscas(Vector3(.1, 1.0, -.1), t, 3, .7, .20); return b
func p65(t: float, s: float, u: float) -> void:                            # a casa toda ligada no Tel
	ligado(t).cara("susto", t); npc("MAE", Vector3(-1.0, 0, -.4), .7, "comemorar", t, "riso", 100); cam_c(Vector3(-1.4 + .9 * u, 2.1 - .3 * u, 5.4 - .4 * u), Vector3(-.15, 1.1, -1.0), 60, -.03)
func p66(t: float, s: float, u: float) -> void:                            # conta de luz: zero
	var b := ligado(t); b.cara("bravo", t, Vector2(-.8, .5)); b.r("cabeca", 0, -.25); var m := npc("MAE", Vector3(-.95, 0, .35), .35, "mostrar", t, "riso", 100); m.r("uarmD", -1.45, 0, .1); m.r("farmD", -.75); var o := item(m, "folha", Vector3(0, -.12, .12), Vector3.ZERO, "maoD", 1.25); o.rotation = Vector3(0, .12, .03 * sin(t * 6)); o.position += Vector3(.18, -.42, .14)
	texto("CONTA DE LUZ", o.position + Vector3(.0, .20, .015).rotated(Vector3.UP, .12), .12, .0015, Color("26282C")); texto("R$ 0", o.position + Vector3(0, -.02, .015).rotated(Vector3.UP, .12), .12, .0040, Color("2E8A48"))
	cam_c(Vector3(-.4 + .1 * u, 1.35, 4.3 - .7 * u), Vector3(-.38, 1.2, 0), 54, .02)
