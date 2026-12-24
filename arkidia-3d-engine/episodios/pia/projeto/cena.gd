extends "res://pia_palco.gd"
# A CIDADE DENTRO DA PIA: cada plano comeca na palavra que ele mostra. [segundo, nome]
const PL := [[0.0, "gota"], [1.15, "susto"], [1.85, "revela"], [2.72, "jorro"], [4.0, "pia"], [5.38, "antes"], [7.46, "ralo"], [9.25, "ideia"], [11.55, "cai"], [13.65, "melhor"], [16.26, "foge"], [17.75, "sobe"], [18.75, "surfe"], [19.87, "ricos"], [21.75, "barcos"], [23.45, "cima"], [24.91, "corre"], [26.30, "controle"], [28.11, "boia"], [30.45, "olhar"], [31.25, "amarelo"], [32.03, "mergulha"], [34.0, "tampa"], [36.51, "plano"], [38.25, "topam"], [39.81, "reune"], [41.25, "amarra"], [42.35, "estica"], [43.49, "um"], [44.05, "dois"], [44.93, "tres"], [45.89, "nada"], [46.77, "desiste"], [48.80, "nadando"], [50.29, "chega"], [52.40, "cinto"], [55.17, "olhou"], [57.01, "burros"], [58.62, "reacao"], [59.30, "aponta"], [60.55, "voo"], [62.05, "saida"], [63.81, "cabelo"], [66.21, "alto"], [68.61, "faisca"], [70.29, "empurra"], [71.45, "tomba"], [72.75, "ponte"], [73.73, "cruza"], [75.30, "corrente"], [76.25, "escorrega"], [77.35, "agarra"], [78.65, "maos"], [79.61, "pendura"], [81.05, "agua"], [82.01, "alicate"], [83.55, "morde"], [84.95, "puxa"], [86.65, "forca"], [88.22, "solta"], [89.30, "vaza"], [90.49, "baixa"], [91.69, "denovo"], [92.95, "abre"], [94.09, "redemo"], [95.0, "salva"], [95.87, "posse"], [98.0, "demole"], [100.11, "loja"], [102.62, "rico"], [104.2, "fim"]]
var pn := ""
var dur := 1.0
var s := 0.0
const AN := Vector3(-5.55, .72, .2)
const P0 := Vector3(-7.4, 5.22, 5.12)
func linha(x: float) -> Vector3: var u := (-7.4 - x) / 6.5; return Vector3(x, 5.22 + .16 * u, 5.12 + .55 * u)
func _ready() -> void: iniciar(["pecas", "objetos", "pecas12", "pia"])
func at(ch: String, tipo: String, p, giro, fz, st, o := {}) -> Ator:
	var k := pn + ch; var novo := not atores.has(k); var x := ator(k, tipo, k.hash() % 97 * .13)
	if novo:
		x.caminho(p if p is Array else [[0.0, p]]); if giro != null: x.vira(giro if giro is Array else [[0.0, giro]])
		x.faz(fz if fz is Array else [[0.0, fz]]); x.sente(st if st is Array else [[0.0, st]]); x.olha(o.get("olha", [[0.0, null]])); x.pula(o.get("pula", [])); x.toca(o.get("toca", [])); x.pronto(dur + .8, ALT.get(tipo, 1.0))
	x.viver(s); if o.get("foco", false): em_cena.append(k)
	return x
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); sub = false; var i := 0
	while i < PL.size() - 2 and t >= PL[i + 1][0] - .001: i += 1
	pn = PL[i][1]; s = t - PL[i][0]; dur = PL[i + 1][0] - PL[i][0]; call("q_" + pn, t); fechar(t)
func u01(a_: float, b_: float) -> float: return vai(a_, b_, s)
# ================= gancho
func q_gota(t: float) -> void:
	mundo(t, {"jato": 0.0, "boia": false}); var B := .30; var c0 := v(.55, .062, 7.2)
	var bate := s - B; var p := c0
	if bate > 0: p = c0 + v(1.45 * (1 - exp(-4.2 * bate)), maxf(0, 3.1 * bate - 6.2 * bate * bate), .5 * (1 - exp(-4 * bate)))
	var k := ob("carro3", p, Vector3(.0, .35 + .95 * (1 - exp(-3.6 * maxf(0, bate))), -.42 * exp(-2.5 * maxf(0, bate)) * sin(maxf(0, bate) * 9))); k.scale = Vector3(1 + .16 * exp(-6 * maxf(0, bate)) * float(bate > 0), 1 - .38 * exp(-5 * maxf(0, bate)) * float(bate > 0), 1.0); mancha(p, 1.6, .55)
	if bate < .04: var g := ob("gotona", c0 + v(-.35, 1.9 - 8.5 * minf(bate, 0.0) - maxf(bate, 0) * 9, .1)); g.scale = Vector3(1.25, 1.25, 1.25)
	else: gotas(c0 + v(-.3, .7, .3), bate, 42, 7.4, .34); gotas(c0 + v(-.3, .5, .6), bate, 26, 4.6, .22, false, 1.8, 40.0)
	gotas(v(-2.2, .1, 5.0), s - .75, 14, 4.0, .2, false, 1.0, 9.0)
	at("H", "BASE", [[0.0, v(-1.05, .062, 8.9)], [.34, v(-.95, .062, 8.8), "reto"], [.42, v(-.95, .062, 8.8)], [.80, v(-1.30, .062, 9.1), "chega"]], [[0.0, .9], [.30, 1.6]], [[0.0, "solto"], [.33, "protege", .12], [.86, "olha_cima", .2]], [[0.0, "neutro"], [.33, "susto", .07]], {"olha": [[0.0, c0], [.82, v(-.4, 12, -6), .16]], "pula": [[.36, .30, .22]], "foco": true})
	filma(pancada(entre(olho(v(-.15, 1.35, 8.0), 4.4, 8, 3, 46, .02), olho(v(-.42, 1.3, 8.3), 4.7, 2, 3, 46), u01(.25, 1.0)), s, B, .26), t, .010, 1.0, 2.8)
func q_susto(t: float) -> void:
	mundo(t, {"jato": 0.0, "boia": false}); var H := at("H", "BASE", v(-1.30, .062, 9.1), .35, [[0.0, "olha_cima"], [.38, "que_isso", .16]], [[0.0, "surpreso"], [.36, "medo", .1]], {"olha": [[0.0, v(1, 6, 14)], [.22, v(1.2, 13, 12), .18]], "foco": true})
	gotas(v(-.9, 1.6, 9.6), fposmod(s, .5), 7, 2.4, .10); carro_batido(); gotas(v(.6, .1, 6.6), s - .1, 18, 4.6, .24)
	filma(entre(olho(H.lugar(s) + v(0, 1.28, 0), 1.75, 14, 13, 34), olho(H.lugar(s) + v(0, 1.34, 0), 1.30, 9, 16, 34), u01(0, .7)), t, .012)
func carro_batido() -> void: ob("carro3", v(2.0, .062, 7.7), Vector3(0, 1.28, 0)); mancha(v(2.0, .06, 7.7), 1.6, .5)
func q_revela(t: float) -> void:
	mundo(t, {"boia": false, "jato": smoothstep(.0, .35, s)}); carro_batido()
	at("H", "BASE", v(-.25, .062, 10.6), PI, [[0.0, "olha_cima"], [.3, "maoscabeca12", .2]], "susto", {"olha": [[0.0, v(0, 18, -12)]]})
	at("M", "MOR1", [[0.0, v(2.6, .062, 5.0)], [1.0, v(3.0, .062, 8.6), "reto"]], null, "correr", "medo")
	at("N", "MOR3", [[0.0, v(-2.7, .062, 3.0)], [1.0, v(-2.6, .062, 6.4), "reto"]], null, "correr", "grito")
	lente_em(v(.75, .75, 14.4).lerp(v(.45, .95, 13.7), u01(0, .87)), v(-.1, 7.0, -4).lerp(v(0, 16.0, -13), u01(0, .5)), 78, t, .28, .10, .3)
func q_jorro(t: float) -> void:
	mundo(t, {"boia": false}); carro_batido(); gotas(v(0, .2, -12), t, 26, 8.0, .40, true, 1.4, 60.0); poeira(v(0, .4, -12), fposmod(s, 1.3) + .15, 12, 5.0, 1.5, Color(.86, .93, .95), 1.7)
	at("A", "MOR5", [[0.0, v(1.0, .062, -8.0)], [1.6, v(2.6, .062, -3.0), "reto"]], null, "correr", "grito"); at("B", "MOR2", [[0.0, v(-1.2, .062, -7.4)], [1.6, v(-3.4, .062, -2.2), "reto"]], null, "correr", "medo")
	lente_em(v(9.5, 25, 6).lerp(v(8.0, 14, 1.5), u01(-.3, 1.28)), v(0, 21, -13).lerp(v(-.3, 1.5, -10.5), u01(-.2, .95)), 58, t, .55, .22, .45)
func q_pia(t: float) -> void:
	mundo(t, {"boia": false}); carro_batido()
	lente_em(v(-20, 27, 33).lerp(v(-30, 42, 58), u01(-.4, 1.5)), v(0, 6, -4).lerp(v(0, 13, -8), u01(-.4, 1.5)), 58, t, -1, 0, .15)
# ================= o universo
func passeio(k: int) -> void:
	for q in [["a", "MOR1", v(-5.8, .062, 3.6), v(-1.0, .062, 5.0)], ["b", "MOR4", v(5.6, .062, 3.8), v(3.6, .062, 4.2)], ["c", "RICO", v(3.4, .062, 7.5), v(4.6, .062, 4.8)], ["d", "MOR5", v(-6.2, .062, -2.6), v(-5.0, .062, 1.0)]].slice(0, k): at(q[0], q[1], [[0.0, q[2]], [2.4, q[3], "reto"]], null, "solto", "feliz")
func q_antes(t: float) -> void:
	mundo(t, {"seco": true, "poca": true, "redemo": .8, "jato": .0, "boia": false, "agito": .3}); parados(); passeio(4)
	at("H", "BASE", [[0.0, v(2.6, .062, 5.9)], [2.2, v(1.5, .062, 3.9), "chega"]], null, "solto", "calmo", {"olha": [[0.0, v(0, 0, -1)]]})
	for i in 5: gotas(v(-1.6 + i * .9, .3, -5.4), t + i * .3, 4, 1.6, .16, true, .7, i * 7.0)
	filma(entre(olho(v(0, 1.2, 1.0), 10.5, 24, 24, 42), olho(v(0, .8, .2), 8.2, 8, 31, 42), u01(0, 2.1)), t, .008, .6, 6)
func q_ralo(t: float) -> void:
	mundo(t, {"seco": true, "poca": true, "redemo": 1.0, "jato": .0, "boia": false, "agito": .3}); passeio(2)
	at("H", "BASE", v(1.35, .062, 3.75), PI + .3, [[0.0, "olha_cima"], [.5, "aponta", .2]], "feliz", {"olha": [[0.0, v(0, 0, -1)]]}); at("K", "MOR3", v(-.4, .062, 3.95), PI, [[0.0, "solto"], [.7, "comemorar_leve", .2]], "feliz", {"olha": [[0.0, v(0, 0, -1)]]})
	filma(entre(olho(v(.2, .5, 1.6), 8.2, 12, 34, 44), olho(v(.1, .2, .9), 7.0, -10, 52, 44), u01(0, 1.7)), t, .006, .5, 5)
func prefeito_obra() -> void: at("R", "RICO", v(1.75, .062, 4.6), -2.0, "palma" if false else "comemorar_leve", "feliz", {"olha": [[0.0, v(-.2, 1.4, 4.4)]]})
func q_ideia(t: float) -> void:
	mundo(t, {"seco": true, "poca": true, "redemo": .9, "jato": .0, "boia": false, "agito": .3})
	at("P", "PREFEITO", [[0.0, v(-1.5, .062, 4.0)], [.85, v(-.15, .062, 4.35), "chega"]], [[.8, .12]], [[0.0, "solto"], [.95, "discurso", .25], [1.75, "mostrar", .2]], [[0.0, "orgulho"], [1.0, "fala_feliz"]], {"foco": true})
	prefeito_obra(); at("H", "BASE", v(-1.95, .062, 5.3), 1.9, [[0.0, "cintura"], [1.3, "que_isso", .25]], [[0.0, "desconfia"]], {"olha": [[0.0, v(-.15, 1.4, 4.35)]]})
	filma(entre(olho(v(-.25, 1.05, 4.5), 3.1, -16, 5, 38), olho(v(-.1, 1.15, 4.4), 2.35, -4, 6, 38), u01(.2, 2.1)), t, .012)
func q_cai(t: float) -> void:
	var B := .62; var y := .86 + maxf(0, 13.5 * (1 - pow(clampf(s / B, 0, 1), 2))); var am := exp(-6 * maxf(0, s - B)) * float(s > B)
	mundo(t, {"shop": v(0, y, -1), "tampa": v(0, y - .86, -1), "jato": .0, "boia": false, "shopr": Vector3(.03 * am * sin(s * 30), 0, .04 * am * cos(s * 26))})
	poeira(v(0, .3, 1.8), s - B, 22, 7.0, 1.2); gotas(v(0, .3, 3.2), s - B, 24, 5.0, .22, false, 1.6)
	at("P", "PREFEITO", v(1.55, .062, 9.2), PI - .5, [[0.0, "mostrar"], [B, "comemorar", .16]], "orgulho", {"olha": [[0.0, v(0, 8, -1)], [B, v(0, 3, -1), .12]]}); at("H", "BASE", v(-1.6, .062, 8.6), PI + .4, [[0.0, "olha_cima"], [B - .05, "protege", .1], [1.4, "maoscabeca12", .2]], "susto", {"olha": [[0.0, v(0, 12, -1)], [B, v(0, 3, -1), .1]], "pula": [[B, .26, .16]]})
	lente_em(v(.7, 1.0, 13.6), v(0, 4.6, 0).lerp(v(0, 3.6, 0), u01(.1, .8)), 56, t, B, .34, .5)
func q_melhor(t: float) -> void:
	mundo(t, {"jato": .0, "boia": false}); var T := s
	for i in 16: var u := fposmod(T * .42 + h(i, 3), 1.0); ob("nota", v(-2.2 + 4.4 * h(i, 1) + .3 * sin(T * 3 + i), 4.6 - 4.2 * u, 4.2 + 2.0 * h(i, 2)), Vector3(T * 2.3 + i, i * 1.3, T * 1.7 + i))
	at("P", "PREFEITO", v(0, .062, 5.3), .1, [[0.0, "comemorar"], [.75, "cintura", .22], [1.45, "gargalhada", .2]], [[0.0, "fala_feliz"], [.75, "orgulho", .15], [1.45, "gargalhada", .12]], {"foco": true})
	at("R", "RICA", v(1.45, .062, 4.7), -.35, "comemorar_leve", "feliz"); at("S", "RICO", v(-1.45, .062, 4.75), .35, "bate_mao" if false else "comemorar_leve", "feliz")
	filma(entre(olho(v(0, 1.35, 5.2), 4.2, 12, -2, 44, .05), olho(v(0, 1.28, 5.3), 1.9, 3, 3, 38), u01(.35, 2.2)), t, .010)
# ================= a cheia
func q_foge(t: float) -> void:
	mundo(t); var F := 1.6
	for q in [["a", "MOR1", -.5, 2.6, 3.4], ["b", "MOR2", 1.4, .2, 3.6], ["c", "MOR3", -1.7, .8, 3.8], ["d", "MOR5", .6, 4.0, 3.2]]: var x := at(q[0], q[1], [[0.0, v(q[2], .062, q[3] + 1.4)], [2.0, v(q[2] * 1.1, .062, q[3] + 1.4 + q[4] * 2.0), "reto"]], null, "correr", ["grito", "medo", "susto", "grito"][int(q[2] + 2) % 4]); onda(x.raiz.position, .5, .9); gotas(x.raiz.position + v(0, L, .1), s + q[2], 7, 3.0, .16, true, 1.2, q[3])
	gotas(v(0, L, 1.5), t, 26, 5.0, .34, true, 2.4, 80.0); at("H", "BASE", [[0.0, v(-1.0, .062, 5.8)], [2.0, v(-.4, .062, 12.6), "reto"]], null, "correr", "susto", {"foco": true})
	var z := 5.8 + 3.4 * s; lente_em(v(1.0, .85 + L * .5, z + 5.6), v(-.2, 1.5, z - 1.5), 50, t, -1, 0, .8, .02)
func q_sobe(t: float) -> void:
	mundo(t); var top := v(-11, LA, 5.4)
	at("a", "MOR4", top + v(2.2, 0, 1.2), .6, "rendido", "medo", {"olha": [[0.0, v(-5, 1, 9)]]}); at("b", "MOR1", [[0.0, top + v(.2, 0, .8)], [1.2, top + v(1.2, 0, 1.6), "chega"]], null, [[0.0, "carro"], [.7, "acenar", .15]], "grito"); at("c", "MOR2", top + v(3.2, 0, .3), .9, "empurrar", "forca")
	var N := at("n", "MOR5", [[0.0, v(-4.4, .4, 10.0)], [1.2, v(-6.0, .4, 8.6), "reto"]], null, "solto", "susto"); nadando(N, s); onda(N.raiz.position, .7)
	filma(entre(olho(v(-8, 3.4, 6.2), 9.0, 66, 34, 46), olho(v(-8, 3.8, 6.0), 7.4, 58, 24, 46), u01(0, 1.0)), t, .010, .6, 6)
func q_surfe(t: float) -> void:
	mundo(t); var p := v(-1.6 + 2.6 * s, 0, 9.2); var y := L - .42 + bob(t, 1); ob("carro0", v(p.x, y, p.z), Vector3(.08 * sin(t * 4), PI / 2, .10 * sin(t * 5))); onda(p, 1.5, 1.0); gotas(v(p.x + 1.3, L, p.z), t, 14, 3.4, .20, true, 1.0)
	var c := v(p.x, y + 1.60, p.z); at("M", "MOR3", [[0.0, v(-1.6, .7 + 1.60, 9.2)], [2.0, v(3.6, .7 + 1.60, 9.2), "reto"]], [[0.0, 1.2]], "equilibrio", [[0.0, "medo"], [.55, "feliz", .1]], {"foco": true}).raiz.position.y = c.y + .02
	at("O", "MOR4", v(6.4, 4.18, 9.6), -1.1, "que_isso", "surpreso", {"olha": [[0.0, func(z): return v(-1.6 + 2.6 * z, 2.5, 9.2)]]})
	filma(olho(v(p.x + .3, L + 1.25, p.z), 5.2, 14, 6, 44), t, .02, .8, 2.4)
func q_ricos(t: float) -> void:
	mundo(t); var A := at("a", "RICO", v(12.1, AL, 4.35), -.5, [[0.0, "cintura"], [.8, "mostrar", .25]], [[0.0, "orgulho"], [.8, "riso", .1]], {"olha": [[0.0, v(6, 1, 10)]], "foco": true}); at("b", "RICA", v(13.6, AL, 4.4), -.7, [[0.0, "coca"], [1.0, "gargalhada", .2]], [[0.0, "calmo"], [1.0, "riso", .1]], {"olha": [[0.0, v(6, 1, 10)]]})
	at("p", "PREFEITO", v(15.0, AL, 4.2), -.8, "acenar", "feliz", {"olha": [[0.0, v(6, 1, 10)]]}); var N := at("n", "MOR2", [[0.0, v(11.6, .4, 8.4)], [2.0, v(14.6, .4, 7.4), "reto"]], null, "solto", "medo"); nadando(N, s); onda(N.raiz.position, .7)
	lente_em(v(5.4, 4.9, 9.6).lerp(v(8.2, 8.1, 8.6), u01(.1, 1.5)), v(12.6, 5.4, 5).lerp(v(13.0, 7.55, 4.3), u01(.0, 1.3)), 44, t, -1, 0, .6)
func q_barcos(t: float) -> void:
	mundo(t)
	for q in [[0, "MOR1", v(-2.6, 0, 9.0), 1.5, "vassoura"], [1, "MOR2", v(-5.6, 0, 6.6), 1.35, "remo"], [2, "MOR3", v(-6.6, 0, 9.6), 1.7, "remo"]]:
		var p: Vector3 = q[2] + v(q[3] * s, 0, 0); var y := tampinha(q[0], p, t, t * .2); var x := at("m%d" % q[0], q[1], [[0.0, v(q[2].x, 0, q[2].z)], [2.4, v(q[2].x + q[3] * 2.4, 0, q[2].z), "reto"]], [[0.0, .95]], "solto", ["forca", "medo", "feliz"][q[0]]); rema(x, y, p, q[4])
	filma(olho(v(-2.0 + 1.5 * s, L + .75, 8.4), 4.9, 16, 9, 44), t, .018, .8, 2.4)
func rema(x: Ator, y: float, p: Vector3, com: String) -> void:             # remada: as duas maos no cabo, tronco vai e volta
	x.raiz.position = v(p.x, y, p.z); var f := sin(s * 5.0 + p.z); x.r("torso", .20 + .16 * f, .25 * f, 0); var B_ := x.raiz.transform; var e: float = x.e_corpo
	var m1: Vector3 = B_ * v(.10, 1.18, .30 + .06 * f); var m2: Vector3 = B_ * v(.52, .80, .26 + .16 * f); x.braco("D", m1, 1.0); x.braco("E", m2, 1.0); x.r("coxaE", 0, 0, .12); x.r("coxaD", 0, 0, -.12); x.vestir()
	var d := (m2 - m1).normalized(); var o := ob("remo" if com == "remo" else "vassoura", m1 - d * .25); o.basis = Basis(Quaternion(Vector3.UP, d)); if com != "remo": o.position = m1 - d * .2 + d * 1.2; o.basis = Basis(Quaternion(Vector3.UP, -d))
	if f > .2: gotas(v(m2.x, L, m2.z) + d * .5, fposmod(s, .6), 5, 1.8, .12, false, 1.0, p.z)
func q_cima(t: float) -> void:
	mundo(t)
	for q in [[0, "MOR1", v(1.0, 0, 11.4), -1.2, "vassoura"], [1, "MOR2", v(-1.8, 0, 8.6), 1.0, "remo"], [2, "MOR3", v(2.2, 0, 6.2), -.9, "remo"]]:
		var p: Vector3 = q[2] + v(q[3] * s, 0, .5 * s * (1 if q[0] != 1 else -1)); var y := tampinha(q[0], p, t, t * .3); var x := at("m%d" % q[0], q[1], v(p.x, 0, p.z), 1.0 if q[3] > 0 else -1.9, "solto", "medo"); rema(x, y, p, q[4])
	var pv := v(-1.2, 0, 11.7 - .5 * s); var yv := tampinha(2, pv, t, .4); var V := at("v", "MOR4", v(pv.x, yv, pv.z), .7, "sentado", "calmo", {}); V.raiz.position = v(pv.x, yv - .25, pv.z); ob("sombrinha", V.ponto("maoD"), Vector3(0, 0, .1))
	filma(entre(olho(v(0, L, 9.0), 9.0, 20, 68, 44), olho(v(-.2, L + .3, 9.6), 6.6, 34, 48, 44), u01(0, 1.5)), t, .012, .6, 5)
# ================= o prefeito
func q_corre(t: float) -> void:
	mundo(t); at("P", "PREFEITO", v(2.9, TE, 1.45), [[0.0, .2], [.75, -1.35]], [[0.0, "cintura"], [1.0, "conversar", .25]], "orgulho", {"olha": [[0.0, v(4, 4, 8)], [.7, v(1.4, 5, 1.4), .2]]})
	var H := at("H", "BASE", [[0.0, v(-3.5, TE, 1.35)], [1.25, v(1.45, TE, 1.4), "chega"]], [[1.1, 1.5]], [[0.0, "correr"], [1.05, "bravo", .2]], [[0.0, "medo"], [1.0, "indignado", .1]], {"foco": true}); gotas(H.raiz.position + v(0, .3, 0), t, 6, 1.6, .09, true)
	filma(olho(v(lerpf(-2.6, 1.7, u01(0, 1.3)), TE + 1.0, 1.4), 3.5, -12, 7, 42), t, .02, .9, 1.4)
func dupla(fp, sp, fh, sh, op := {}, oh := {}) -> Array: return [at("P", "PREFEITO", v(2.9, TE, 1.45), -1.35, fp, sp, op), at("H", "BASE", v(1.55, TE, 1.25), 1.45, fh, sh, oh)]
func q_controle(t: float) -> void:
	mundo(t); dupla([[0.0, "conversar"], [.55, "poupa", .2], [1.15, "cintura", .2]], [[0.0, "fala_feliz"], [1.45, "orgulho", .12]], [[0.0, "que_isso"], [.9, "indignado", .2]], "indignado", {"olha": [[0.0, v(1.55, 4.95, 1.25)]], "foco": true}, {"olha": [[0.0, v(2.9, 5.0, 1.45)]]})
	filma(entre(olho(v(2.6, TE + 1.18, 1.45), 2.1, -28, 6, 36), olho(v(2.72, TE + 1.24, 1.45), 1.6, -34, 6, 36), u01(0, 1.7)), t, .010, 1.0, .8)
func carro_prefeito(t: float, z: float) -> void:
	var p := v(6.6, L - .36 + bob(t, 2), z); var o := ob("carro0", p, Vector3(.07 * sin(t * 2.3), .25 + .1 * sin(t), .09 * sin(t * 1.9))); onda(p, 1.5, 1.0); var l := texto("PREFEITO", Vector3.ZERO, 0, .0042, Color("FFF3D6"), 0.0, 10); l.transform = o.transform * Transform3D(Basis(Vector3.UP, -PI / 2), v(-.86, .62, 0)); gotas(p + v(0, .5, 1.6), t, 6, 1.6, .14, true)
func q_boia(t: float) -> void:
	mundo(t); carro_prefeito(t, lerpf(-3.6, 3.3, clampf((s - .35) / 2.0, 0, 1)))
	dupla([[0.0, "cintura"], [.9, "poupa", .2]], "orgulho", [[0.0, "bravo"], [1.05, "solto", .25]], [[0.0, "indignado"], [1.1, "surpreso", .1]], {"olha": [[0.0, v(1.55, 4.95, 1.25)]], "foco": true}, {"olha": [[0.0, v(2.9, 5.0, 1.45)], [.95, func(z): return v(6.6, 3.2, lerpf(-3.6, 3.3, clampf((z - .35) / 2.0, 0, 1))), .16]]})
	lente_em(v(-3.9, 5.5, 4.5).lerp(v(-3.6, 5.4, 4.4), u01(0, 2)), v(2.7, 4.35, 1.75), 46, t, -1, 0, .25)
func q_olhar(t: float) -> void:
	mundo(t); carro_prefeito(t, 3.3 + s * 1.2); dupla("poupa", "orgulho", "solto", [[0.0, "surpreso"], [.42, "desconfia", .03]], {}, {"olha": [[0.0, v(6.6, 3.4, 3.4)], [.40, v(2.9, 5.0, 1.45), .10]], "foco": true})
	filma(entre(olho(v(1.6, TE + 1.30, 1.28), 1.25, 52, 6, 32), olho(v(1.6, TE + 1.30, 1.28), 1.12, 52, 6, 32), s), t, .008)
func q_amarelo(t: float) -> void:
	mundo(t); carro_prefeito(t, 4.2 + s * .8); dupla([[0.0, "poupa"], [.45, "ajeita", .2]], [[0.0, "orgulho"], [.32, "amarelo", .08]], "solto", "desconfia", {"olha": [[0.0, v(1.55, 4.95, 1.25)], [.35, v(-1.0, 5.4, 4.5), .12]], "foco": true}, {"olha": [[0.0, v(2.9, 5.0, 1.45)]]})
	filma(olho(v(2.88, TE + 1.30, 1.45), lerpf(1.45, 1.2, u01(0, .7)), -54, 5, 32), t, .008)
# ================= a tampa
func fundo(t: float) -> void:
	sub = true; mundo(t, {"boia": false})
	for i in 26: var u := fposmod(t * (.25 + .2 * h(i, 2)) + h(i, 1), 1.0); var g := ob("gota", v(-8 + 7 * h(i, 3), .1 + u * (L - .1), -1 + 5 * h(i, 4))); g.scale = Vector3.ONE * (.03 + .05 * h(i, 5)); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func mergulho(x: Ator, p: Vector3, g: float, inc: float) -> void:
	nadando(x, s * .6); x.raiz.position = p; x.raiz.rotation = Vector3(inc, g, 0); x.vestir()
func q_mergulha(t: float) -> void:
	fundo(t); var u := u01(0, 1.7); var p := v(-10.4, 2.3, 1.7).lerp(v(-7.9, 1.0, .75), u); var H := at("H", "BASE", v(-9, 0, 1.6), 1.85, "solto", [[0.0, "surpreso"], [1.2, "susto", .1]], {"foco": true}); mergulho(H, p, 1.85, lerpf(1.9, 1.45, u))
	lente_em(v(-7.4, 1.4, -2.9).lerp(v(-6.4, 1.0, -2.7), u), p + v(.35, .35, -.1).lerp(v(.95, .15, -.2), u), 50, t, -1, 0, .6)
func q_tampa(t: float) -> void:
	fundo(t); var H := at("H", "BASE", v(-7.4, 0, .7), 1.8, "solto", "susto"); mergulho(H, v(-7.5, 1.0 + .05 * sin(t * 2), .75), 1.75, 1.0); H.braco("E", v(-6.2, 1.0, .35), u01(.5, .9)); H.vestir()
	lente_em(v(-9.3, 1.1, -1.4).lerp(v(-12.9, 2.0, -2.2), u01(0, 2.2)), v(-5.9, .9, .4).lerp(v(-4.4, 1.7, .1), u01(0, 2.2)), 60, t, -1, 0, .35)
func roda_(foco_: String, fz: Dictionary) -> void:                        # moradores reunidos na laje
	for q in [["H", "BASE", v(-9.2, LA, 5.9), -.9], ["a", "MOR1", v(-10.9, LA, 6.7), 1.6], ["b", "MOR2", v(-11.5, LA, 5.6), 1.45], ["F", "FORTE", v(-10.7, LA, 4.3), 1.0], ["c", "MOR5", v(-12.6, LA, 6.7), 1.6], ["d", "MOR3", v(-8.0, LA, 6.9), -1.8]]:
		var d: Array = fz.get(q[0], ["solto", "neutro"]); at(q[0], q[1], q[2], q[3], d[0], d[1], {"olha": d[2] if d.size() > 2 else [[0.0, v(-9.2, 5.9, 5.9)]], "foco": q[0] == foco_})
func q_plano(t: float) -> void:
	mundo(t); roda_("H", {"H": [[[0.0, "aponta"], [.75, "puxar", .2], [1.35, "ideia", .18]], [[0.0, "fala_bravo"], [1.3, "fala_feliz", .1]], [[0.0, v(-2, 3, 2)], [.6, v(-10.9, 5.8, 6.2), .2]]]})
	filma(entre(olho(v(-9.3, LA + 1.05, 5.9), 3.0, -32, 6, 40), olho(v(-9.25, LA + 1.15, 5.9), 2.2, -24, 6, 40), u01(0, 1.6)), t, .012, .8, 1.4)
func q_topam(t: float) -> void:
	mundo(t); roda_("F", {"H": ["mostrar", "feliz", [[0.0, v(-10.7, 6, 5)]]], "F": [[[0.0, "cintura"], [.45, "bravo", .2]], [[0.0, "desconfia"], [.5, "orgulho", .1]]], "a": [[[0.0, "solto"], [.5, "comemorar_leve", .2]], "feliz"], "b": [[[0.0, "testa"], [.7, "acenar", .2]], [[0.0, "medo"], [.7, "feliz", .1]], [[0.0, v(-10.7, 6.2, 4.3)], [.7, v(-9.2, 5.9, 5.9)]]], "d": [[[.4, "pular", .15]], "feliz"]})
	filma(entre(olho(v(-11.0, LA + 1.0, 4.6), 3.7, 112, 9, 42), olho(v(-10.8, LA + 1.12, 4.1), 2.7, 104, 7, 42), u01(0, 1.5)), t, .012, .8, 1.8)
# ================= a corda
const TIME := [["F", "FORTE", -8.35], ["H", "BASE", -9.5], ["a", "MOR1", -10.55], ["b", "MOR2", -11.6], ["c", "MOR5", -12.6], ["d", "MOR3", -13.5]]
func time(f: float, caras: Array, t: float, de := 0, ate := 6) -> void:
	for i in range(de, ate): var q: Array = TIME[i]; var x := at(q[0], q[1], v(q[2], LA, linha(q[2]).z - .40), .28, "solto", caras[i % caras.size()], {"foco": i == 1}); puxando(x, s + i * .13, f * (.85 + .15 * sin(i * 2.0 + s * 3)), linha)
	corda(P0, linha(-14.3), .0, 6); corda(linha(-14.3), v(-14.6, LA + .04, 6.2), -.1, 4); corda(P0, AN, .02 + .35 * (1 - f), 8)
func q_reune(t: float) -> void:
	mundo(t)
	for i in 6: var q: Array = TIME[i]; at(q[0], q[1], [[0.0, v(q[2] - 1.9 - .2 * i, LA, 7.2 - .1 * i)], [1.15, v(q[2], LA, 5.2), "chega"]], [[1.0, .28]], [[0.0, "solto"], [1.05, "bate_mao" if i == 0 else "poupa", .2]], ["orgulho", "bravo", "feliz", "neutro", "bravo", "feliz"][i], {"foco": i == 1})
	filma(entre(olho(v(-11.0, LA + .9, 6.0), 4.4, 24, 6, 44), olho(v(-10.0, LA + .95, 5.4), 4.0, 10, 6, 44), u01(0, 1.3)), t, .016, .8, 2.2)
func q_amarra(t: float) -> void:
	fundo(t); var a_ := AN + v(-.12, .05, .16); var x := at("M", "MOR5", v(-6.9, 0, .9), 2.0, "solto", "forca", {"foco": true}); var k := .5 + .5 * sin(s * 9); x.raiz.position = v(-6.42, .30, .62); x.raiz.rotation = Vector3(.55, 1.95, 0); pernas_soltas(x, s * 1.4, 1.2); x.braco("E", AN + v(-.02, .10 + .10 * k, -.02), 1); x.braco("D", AN + v(-.10, -.05 - .10 * k, .16), 1); x.vestir()
	corda(AN + v(0, .14, 0), AN + v(-.05, -.14, .06), .0, 3, 2.6); corda(AN + v(0, .14, 0), AN + v(.12, -.12, -.02), .0, 3, 2.6); corda(AN, AN + v(-.35, .35 + .1 * k, .3), -.03, 4, 2.4); corda(AN, v(-6.6, 3.6, 3.2), .15, 8)
	filma(entre(olho(v(-5.95, 1.0, .5), 2.6, -140, 8, 40), olho(v(-5.8, .9, .4), 2.0, -146, 8, 40), u01(0, 1.0)), t, .012, .6, 1.4)
func q_estica(t: float) -> void:
	mundo(t); var f := u01(.35, .95); time(f * .75, ["forca", "bravo", "bravo"], t)
	filma(entre(olho(v(-10.6, LA + .75, 5.3), 4.4, 34, 8, 46), olho(v(-9.8, LA + .7, 5.3), 4.0, 22, 6, 46), u01(0, 1.1)), t, .012, .7, 3)
func q_um(t: float) -> void:                                                # detalhe: maos e corda
	mundo(t); time(.55 + .45 * exp(-3 * maxf(0, s - .05)) * float(s > .05), ["forca"], t, 0, 3); filma(pancada(olho(linha(-9.65) + v(0, .05, 0), 1.35, -24, 10, 34), s, .06, .05), t, .006, 1.0, .5)
func q_dois(t: float) -> void:
	mundo(t); time(.6 + .5 * exp(-3 * maxf(0, s - .08)) * float(s > .08), ["grito", "forca", "bravo", "forca", "grito", "forca"], t); filma(pancada(olho(v(-8.55, LA + 1.05, 5.0), 2.3, 66, 7, 38), s, .1, .07), t, .008, .9, 1.2)
func q_tres(t: float) -> void:
	mundo(t); time(.75 + .6 * u01(.0, .3) - .3 * u01(.7, .95), ["grito", "forca", "grito"], t)
	lente_em(v(-6.2, LA + .35, 8.6).lerp(v(-6.0, LA + .2, 8.0), u01(0, .9)), v(-10.0, LA + 1.0, 5.2), 52, t, .12, .12, .6)
func q_nada(t: float) -> void:                                             # tudo continua igual: a boia de sinal nem se mexe
	mundo(t, {"agito": .2}); corda(P0, AN, .5, 8); for i in 3: var q: Array = TIME[i]; at(q[0], q[1], v(q[2], LA, 5.0), 2.3, "cansado" if false else "vergonha", "triste", {"olha": [[0.0, v(0, 5, 0)]]})
	filma(olho(v(-.4, 4.6, .6), 9.4, 20, 4, 40), t, .003, .3, 6)
func q_desiste(t: float) -> void:
	mundo(t); corda(P0, linha(-14.3), .25, 8); corda(P0, AN, .6, 8)
	at("F", "FORTE", [[0.0, v(-8.5, LA, 5.5)], [.9, v(-8.5, LA, 5.5)], [1.9, v(-7.7, LA, 6.7), "chega"]], [[0.0, .15], [1.7, .8]], [[0.0, "forca" if false else "puxar"], [.42, "rendido", .2], [1.05, "que_isso", .2]], [[0.0, "forca"], [.42, "triste", .1], [1.2, "vergonha", .1]], {"foco": true})
	at("H", "BASE", v(-9.9, LA, 5.2), 1.2, [[0.0, "vergonha"], [.7, "que_isso", .2]], [[0.0, "surpreso"], [.9, "indignado", .1]], {"olha": [[0.0, v(-8.4, 5.9, 5.8)]]}); at("a", "MOR1", v(-10.9, LA, 5.6), 1.1, "triste", "triste", {"olha": [[0.0, v(-8.4, 5.9, 5.8)]]})
	filma(entre(olho(v(-8.8, LA + 1.05, 5.5), 3.0, 14, 5, 40), olho(v(-8.4, LA + 1.05, 6.0), 2.7, 6, 5, 40), u01(.2, 1.8)), t, .010, .8, 1.5)
func q_nadando(t: float) -> void:
	mundo(t); var F := at("F", "FORTE", [[0.0, v(-6.0, 0, 6.6)], [1.7, v(-1.4, 0, 7.6), "reto"]], null, "solto", "calmo", {"foco": true}); nadando(F, s); onda(F.raiz.position + v(.6, 0, .1), .8, 1.0); gotas(F.raiz.position + v(-.1, .3, 0), t, 10, 2.6, .2, true, .9)
	at("H", "BASE", v(-7.6, LA, 6.4), 1.2, [[0.0, "que_isso"], [.8, "acenar", .2]], "desconfia", {"olha": [[0.0, func(z): return v(-6.0 + 3.0 * z, 3, 7)]]}); at("a", "MOR1", v(-8.2, LA, 7.5), 1.2, "maoscabeca12", "triste", {"olha": [[0.0, v(-3, 3, 7)]]}); at("b", "MOR3", v(-8.0, LA, 4.2), 1.2, "acenar", "triste", {"olha": [[0.0, v(-3, 3, 7)]]})
	filma(entre(olho(v(-5.4, L + 1.0, 6.7), 4.4, 62, 9, 46), olho(v(-3.4, L + .9, 7.0), 4.4, 70, 9, 46), u01(0, 1.4)), t, .014, .5, 3)
# ================= seu Geraldo
const PG := Vector3(-8.9, 4.435, 4.0)
func q_chega(t: float) -> void:
	mundo(t); var u := u01(-.2, 1.7); var p := v(lerpf(-1.2, -4.6, u), 0, lerpf(9.6, 7.2, u)); var y := tampinha(1, p, t, -.6); ob("caixote", v(p.x + .55, y, p.z - .5), Vector3(0, .5, 0), .8)
	var G := at("G", "GERALDO", v(p.x, y, p.z), -.62, [[0.0, "cruzar"]], [[0.0, "neutro"], [1.2, "desconfia", .12]], {"olha": [[0.0, v(-6, 5.4, 10)]], "foco": true}); G.raiz.position = v(p.x, y, p.z)
	filma(entre(olho(v(p.x, y + .85, p.z), 4.2, -44, -3, 42), olho(v(p.x, y + 1.02, p.z), 2.2, -34, -4, 42), u01(.1, 2.0)), t, .012, .8, 1.6)
func geraldo(fz, st, o := {}, g = -.75) -> Ator: o["foco"] = true; return at("G", "GERALDO", PG, g, fz, st, o)
func q_cinto(t: float) -> void:
	mundo(t); geraldo([[0.0, "cintura"], [1.5, "cruzar", .3]], [[0.0, "neutro"], [1.7, "desconfia", .15]], {"olha": [[0.0, v(-10.5, 5.2, 6.2)]]}); var u := u01(.1, 1.7)
	filma(entre(olho(PG + v(0, .62, 0), 1.0, -30, 4, 34), olho(PG + v(0, 1.22, 0), 1.5, -36, 5, 34), u), t, .008, 1.0, .7)
func caidos(fz: Dictionary) -> void:
	for q in [["H", "BASE", v(-10.2, LA, 5.4), 2.2, "mostrar", "neutro"], ["a", "MOR1", v(-11.5, LA, 5.0), 1.9, "testa", "triste"], ["b", "MOR2", v(-11.2, LA, 6.5), 2.2, "cintura", "triste"], ["c", "MOR5", v(-12.6, LA, 5.8), 1.8, "vergonha", "triste"], ["d", "MOR3", v(-9.9, LA, 7.0), 2.7, "sentado", "triste"]]:
		var d: Array = fz.get(q[0], [q[4], q[5]]); at(q[0], q[1], q[2], q[3], d[0], d[1], {"olha": d[2] if d.size() > 2 else [[0.0, PG + v(0, 1.3, 0)]]})
	corda(P0, v(-13.6, LA + .05, 5.6), .72, 9)
func q_olhou(t: float) -> void:
	mundo(t); geraldo("cruzar", [[0.0, "neutro"], [1.1, "fala"]], {"olha": [[0.0, v(-10.2, 5.6, 5.4)]]}); caidos({"H": ["poupa", "neutro"], "c": [[[0.0, "testa"], [.8, "vergonha", .2]], "triste"]})
	filma(entre(olho(v(-10.6, LA + 1.0, 5.6), 3.6, 118, 14, 40), olho(v(-10.7, LA + .95, 5.6), 3.2, 122, 12, 40), u01(0, 1.7)), t, .010, .7, 2.2)
func q_burros(t: float) -> void:
	mundo(t); geraldo([[0.0, "cruzar"], [.85, "que_isso", .25]], [[0.0, "fala"], [1.52, "neutro", .06]], {"olha": [[0.0, v(-10.2, 5.6, 5.4)], [.8, v(-11.4, 5.4, 6.2), .3]]}); filma(entre(olho(PG + v(0, 1.18, 0), 1.75, -38, 4, 34), olho(PG + v(0, 1.24, 0), 1.35, -42, 4, 34), u01(0, 1.5)), t, .006, 1.0, .6)
func q_reacao(t: float) -> void:
	mundo(t); caidos({"H": [[[0.0, "solto"], [.32, "vergonha", .15]], [[0.0, "surpreso"], [.3, "vergonha", .08]]], "a": ["solto", "surpreso", [[0.0, PG + v(0, 1.3, 0)], [.2, v(-11.2, 5.7, 6.5), .1]]], "b": ["solto", "surpreso", [[0.0, PG + v(0, 1.3, 0)], [.2, v(-11.5, 5.7, 5.0), .1]]]})
	filma(olho(v(-10.9, LA + 1.05, 5.6), 2.7, 118, 6, 38), t, .006, .8, 1.4)
func q_aponta(t: float) -> void:
	mundo(t); var alvo := v(26, 8.2, 2); geraldo([[0.0, "cruzar"], [.12, "aponta", .2]], [[0.0, "neutro"], [.2, "fala"]], {"olha": [[0.0, v(-10.2, 5.6, 5.4)], [.1, alvo, .15]]}, [[0.0, -.75], [.10, .85]]); var G: Ator = atores[pn + "G"]; G.braco("E", G.raiz.position + v(.95, 1.28, .10), vai(.10, .34, s)); G.vestir(); caidos({"H": [[[.4, "olha_cima", .2]], "surpreso", [[0.0, PG + v(0, 1.3, 0)], [.35, alvo, .15]]]})
	filma(entre(olho(PG + v(.1, 1.2, 0), 1.9, 24, 6, 38), olho(PG + v(.35, 1.2, 0), 2.2, 12, 5, 40), u01(.2, 1.1)), t, .010, .8, .9)
func q_voo(t: float) -> void:
	mundo(t); var u := u01(-.15, 1.35); lente_em(v(-8.0, 6.6, 6.0).lerp(v(15.5, 10.4, 7.0), u), v(4, 6.0, 3.0).lerp(v(26.0, 8.4, 2), clampf(u * 1.5, 0, 1)), lerpf(56, 40, u), t, -1, 0, .3)
# ================= a saida
func q_saida(t: float) -> void:
	mundo(t); at("a", "RICO", v(15.3, AL, 3.6), 1.4, "aponta", "surpreso", {"olha": [[0.0, v(26, 8, 2)]]}); lente_em(v(18.4, 9.2, 5.2).lerp(v(20.6, 9.3, 4.1), u01(0, 1.8)), v(26, 9.0, 2), 42, t, -1, 0, .4)
func q_cabelo(t: float) -> void:
	mundo(t); gotas(v(25.6, 6.6, 1.2), t, 4, .4, .10, true, .4); lente_em(v(20.6, 9.0, 3.8).lerp(v(22.7, 7.9, 3.3), u01(0, 2.2)), v(26, 8.6, 2).lerp(v(25.9, 7.8, 1.7), u01(0, 2.2)), 40, t, -1, 0, .6)
func q_alto(t: float) -> void:
	mundo(t); var p := v(20.6, 0, 3.4 - .15 * s); var y := tampinha(0, p, t, .5)
	for q in [["H", "BASE", v(.35, 0, .25), 1.5], ["G", "GERALDO", v(-.45, 0, -.3), 1.3]]: var x := at(q[0], q[1], v(p.x + q[2].x, y, p.z + q[2].z), q[3], "olha_cima" if q[0] == "G" else [[0.0, "olha_cima"], [1.1, "apontar", .25]], "surpreso" if q[0] == "H" else "neutro", {"olha": [[0.0, v(26, 9, 2)]]}); x.raiz.position.y = y
	lente_em(v(17.6, L + .35, 6.0).lerp(v(17.2, L + .30, 5.7), u01(0, 2.3)), v(22.0, L + 1.3, 3).lerp(v(23.6, 8.0, 2.2), u01(.1, 1.5)), 58, t, -1, 0, .4)
func q_faisca(t: float) -> void:
	mundo(t); var up := v(10.6, 16, 2)
	at("H", "BASE", v(12.7, AL, 3.4), .35, [[0.0, "testa"], [.55, "ideia", .16]], [[0.0, "neutro"], [.5, "feliz", .08]], {"olha": [[0.0, v(13.9, 7.9, 3.3)], [.85, up, .16]], "foco": true}); at("G", "GERALDO", v(14.0, AL, 3.3), -.35, [[0.0, "cruzar"]], [[0.0, "desconfia"], [.9, "surpreso", .1]], {"olha": [[0.0, v(12.7, 7.9, 3.4)], [.95, up, .16]]})
	lente_em(v(14.0, AL + 1.2, 8.0).lerp(v(14.4, AL + .5, 8.4), u01(.7, 1.6)), v(13.3, AL + 1.0, 3.3).lerp(v(12.2, AL + 6.5, 2.2), u01(.80, 1.55)), 40, t, -1, 0, .5)
# ================= a ponte
func q_empurra(t: float) -> void:
	var f := u01(.35, 1.3); var an := PI / 2 - .02 - .22 * f * f; mundo(t, {"escova": an}); var i := 0
	for q in [["H", "BASE", 2.42], ["G", "GERALDO", 1.42], ["a", "MOR5", 3.4]]:
		var x := at(q[0], q[1], v(10.95, AL, q[2]), PI / 2, "empurrar", ["bravo", "forca", "grito"][i], {"foco": i == 0}); x.raiz.rotation.x = .16 + .14 * f; x.raiz.position.x = 10.62 + .16 * f
		for l in ["E", "D"]: x.braco(l, v(EB.x + 1.12 / tan(an) - .02, AL + 1.12, clampf(q[2], 1.52, 2.46) + (-.17 if l == "E" else .17)), 1)
		x.vestir(); i += 1
	lente_em(v(8.6, AL + .7, 7.6).lerp(v(8.9, AL + .5, 7.0), u01(0, 1.1)), v(11.0, AL + 1.4, 2.2).lerp(v(11.3, AL + 2.3, 2.2), f), 46, t, .5, .05, .6)
const DEI := .030
func q_tomba(t: float) -> void:
	var B := .72; var u := clampf(s / B, 0, 1); var an := lerpf(PI / 2 - .24, DEI, u * u * u); var am := exp(-5 * maxf(0, s - B)) * float(s > B); an += .035 * am * absf(sin((s - B) * 15))
	mundo(t, {"escova": an}); poeira(v(25.2, 6.4, 2), s - B, 12, 2.6, .8, Color(.9, .95, .96)); gotas(v(23.5, L, 2), s - B - .05, 40, 6.5, .36, false, 1.6); gotas(v(25.4, 6.3, 2), s - B, 18, 5.0, .2)
	for q in [["H", "BASE", 2.7], ["G", "GERALDO", 1.3]]: at(q[0], q[1], v(10.7, AL, q[2]), PI / 2, [[0.0, "empurrar"], [.35, "protege" if q[0] == "H" else "cintura", .15]], "surpreso")
	lente_em(v(17.0, L + 1.0, 13.5), v(17.5, 11.5, 2).lerp(v(19.8, 7.0, 2), u01(.1, .75)), 60, t, B, .40, .35)
func q_ponte(t: float) -> void:
	mundo(t, {"escova": DEI}); at("H", "BASE", v(12.0, AL + .66, 1.85), PI / 2, [[0.0, "comemorar"]], "feliz"); at("G", "GERALDO", [[0.0, v(13.4, AL + .69, 2.1)], [1.2, v(14.6, AL + .72, 2.05), "reto"]], null, "solto", "neutro")
	lente_em(v(24.8, 10.8, 5.2).lerp(v(23.6, 10.2, 5.0), u01(0, .98)), v(19.0, 7.0, 2).lerp(v(15.0, 7.2, 2), u01(.05, .95)), 48, t, -1, 0, .3)
func topo(x: float) -> float: return AL + EH * (1 - sin(DEI)) + (x - EB.x) * tan(DEI)
func q_cruza(t: float) -> void:
	mundo(t, {"escova": DEI}); var g0 := 14.0; var g1 := 17.4
	var G := at("G", "GERALDO", [[0.0, v(g0, topo(g0), 2.0)], [2.2, v(g1, topo(g1), 2.0), "reto"]], null, "equilibrio", [[0.0, "neutro"], [.9, "forca", .2]], {"foco": true}); var H := at("H", "BASE", [[0.0, v(g0 - 1.8, topo(g0 - 1.8), 2.0)], [2.2, v(g1 - 1.8, topo(g1 - 1.8), 2.0), "reto"]], null, "equilibrio", "medo", {"olha": [[0.0, v(17, 5, 3)]]})
	for i in 3: gotas(v(14 + i * 2.4, L, 3.4), t + i * .4, 8, 4.6, .22, true, .8, i * 11.0)
	filma(entre(olho(v(g0 - .4 + 1.55 * s, topo(15) + .75, 2), 4.4, -14, 6, 44), olho(v(g0 - .1 + 1.55 * s, topo(15) + .75, 2), 3.7, 14, 3, 44), u01(0, 1.6)), t, .020, .5, 3)
func q_corrente(t: float) -> void:
	mundo(t, {"escova": DEI + .010 * sin(t * 17), "erola": .06 * sin(t * 9), "agito": 1.0}); at("G", "GERALDO", [[0.0, v(17.6, topo(17.6), 2.0)], [1.2, v(18.6, topo(18.6), 2.0), "reto"]], null, "equilibrio", "susto"); at("H", "BASE", v(16.0, topo(16), 2.0), PI / 2, "equilibrio", "medo")
	for i in 6: gotas(v(15 + i * 1.7, L, 1.0), t + i * .23, 12, 6.0, .30, true, 1.2, i * 13.0)
	lente_em(v(14.6, 15.5, 7.0).lerp(v(15.4, 13.8, 6.2), u01(0, .95)), v(18.4, 6.6, 1.9), 48, t, .15, .16, .4, .03)
func q_escorrega(t: float) -> void:
	var f := pow(clampf((s - .12) / .95, 0, 1), 2); var an := DEI - .20 * f; var ro := .75 * f; mundo(t, {"escova": an, "erola": ro + .06 * sin(t * 19) * (1 - f), "eb": v(EB.x, AL + EH, EB.z - .9 * f), "agito": 1.0})
	var y := func(x: float) -> float: return AL + EH + (x - EB.x) * tan(an)
	var G := at("G", "GERALDO", v(23.6, topo(23.6), 2.0), PI / 2, [[0.0, "equilibrio"], [.25, "cair", .2]], [[0.0, "susto"], [.3, "grito", .08]], {"foco": true}); G.raiz.position = v(23.6 + .5 * f, y.call(23.6) - .6 * f * f, 2.0 - .5 * f); G.raiz.rotation.z = -.75 * f; G.raiz.rotation.x = -.35 * f; G.vestir()
	var H := at("H", "BASE", [[0.0, v(22.0, topo(22.0), 2.3)], [.35, v(22.0, topo(22.0), 2.3)], [1.0, v(24.6, topo(24.6), 3.0), "sai"]], [[0.0, PI / 2]], [[0.0, "equilibrio"], [.35, "correr", .15]], "grito"); H.raiz.position.y = maxf(y.call(H.raiz.position.x), 7.0) + .3 * f
	gotas(v(22, L, 1), t, 26, 6.6, .32, true, 1.8, 33.0); filma(pancada(olho(v(23.6, 8.0, 2.2), 4.4, -30, 9, 46), s, .15, .16), t, .02, .7, 2.4)
# ================= pendurados
const H1 := Vector3(25.90, 8.30, 3.74)
var aperta := Vector3.ZERO
func duo(t: float, o := {}) -> Array:                                      # de costas para a parede: heroi preso ao aro do buraco com a esquerda; Geraldo preso na direita dele, ao lado do cabelo
	var cai: float = o.get("cai", 0.0); var sw: float = .05 * sin(t * 2.6) * float(o.get("bal", 1.0)); var gy := lerpf(6.13, 6.62, cai)
	var H := at("H", "BASE", v(25.5, 6.8, 3.14), -PI / 2, "solto", o.get("cH", "forca"), {"olha": o.get("oH", [[0.0, v(24.9, 6.7, 1.6)]]), "foco": true}); H.raiz.position = v(25.62, 6.78, 3.14 + sw * .4); H.raiz.rotation = Vector3(.05, -PI / 2 - .10, -.16 - sw); pernas_soltas(H, s, 1.0)
	aperta = v(25.52, 7.47, 2.50 + sw); H.braco("E", H1, 1); H.braco("D", aperta, 1); H.vestir()
	var G := at("G", "GERALDO", v(25.46, 5.9, 1.95), -PI / 2, "solto", o.get("cG", "susto"), {"olha": o.get("oG", [[0.0, v(24.8, 7.4, 3.1)]]), "foco": true}); G.raiz.position = v(25.55, gy, 1.98 + sw * 1.4 - .35 * cai); G.raiz.rotation = Vector3(.05, -PI / 2 + .12, -.12 - sw * 1.5 - .4 * cai); pernas_soltas(G, s + .7, 1.3)
	G.braco("E", H.ponto("maoD", v(0, -.05, 0)) + v(-.02, -.01, -.02), 1); if o.has("mao"): G.braco("D", o.mao, o.get("w", 1.0))
	G.vestir(); return [H, G]
func escova_boia(t: float) -> Dictionary: return {"escova": .02 * sin(t * 1.4), "eb": v(9.2, L - .05 + bob(t, 3), 6.8), "erola": .12 * sin(t * 1.1)}
func q_agarra(t: float) -> void:
	mundo(t, escova_boia(t)); var c := 1 - vai(.0, .30, s); duo(t, {"cai": c, "bal": 2.4 * exp(-s), "cH": [[0.0, "grito"], [.45, "forca", .1]], "cG": [[0.0, "grito"]], "mao": v(25.2, 7.4 - .5 * u01(.3, .8), 1.25), "w": 1 - u01(.3, .8)}); gotas(aperta, s - .28, 14, 2.4, .10)
	filma(pancada(entre(olho(v(25.4, 7.5, 2.65), 3.9, -84, 6, 42), olho(v(25.45, 7.4, 2.7), 2.9, -96, 4, 42), u01(.1, .9)), s, .30, .14), t, .014, .8, 1.4)
func q_maos(t: float) -> void:
	mundo(t, escova_boia(t)); duo(t, {}); gotas(aperta + v(0, -.1, 0), t, 3, .3, .05, true, .3); filma(entre(olho(aperta, 1.25, -78, 6, 30), olho(aperta, .95, -72, 6, 30), u01(0, .95)), t, .008, 1.0, .35)
func q_pendura(t: float) -> void:
	mundo(t, escova_boia(t)); duo(t, {"cH": "forca", "cG": "medo", "bal": 1.6, "oG": [[0.0, v(24, 3, 2)]]}); gotas(v(24.6, L, 2), t, 18, 4.0, .24, true, 1.6)
	lente_em(v(17.6, L + .5, 8.4).lerp(v(18.4, L + .8, 7.2), u01(0, 1.44)), v(25.2, 7.4, 2.5), 48, t, -1, 0, .4)
func q_agua(t: float) -> void:                                             # de cima: rosto do heroi, Geraldo e a agua subindo
	mundo(t, escova_boia(t)); duo(t, {"cH": [[0.0, "forca"], [.35, "medo", .1]], "cG": "medo", "oH": [[0.0, v(22.5, 5.9, 2.4)]], "oG": [[0.0, v(22.5, 5.6, 1.9)]]}); gotas(v(25.0, L, 1.8), t, 14, 3.4, .2, true, 1.2)
	filma(olho(v(25.3, 7.2, 2.6), 3.2, -84, 27, 46), t, .012, .6, 2.5)
func alicate(G: Ator, k: float) -> void:
	var m := G.ponto("maoD", v(0, -.06, 0)); var o := ob("alicate", m); var d := (v(25.70, 6.96, .92) - m); d = d.normalized() if d.length() > .05 else v(.6, .1, -.2).normalized(); var cima := v(0, 1, 0).lerp(-d, k).normalized(); o.basis = Basis(Quaternion(Vector3.UP, cima if k > 0 else Vector3.DOWN)) * Basis.from_scale(Vector3.ONE * 1.25)
	o.position = m + (-cima) * .02
func q_alicate(t: float) -> void:
	mundo(t, escova_boia(t)); var bolso := v(25.30, 6.52, 1.66); var alto := v(25.16, 7.10, 1.45); var m := bolso.lerp(alto, u01(.55, .95)); var D := duo(t, {"cH": "forca", "cG": [[0.0, "bravo"], [.9, "orgulho", .1]], "mao": m, "w": u01(0, .3), "oG": [[0.0, bolso], [.75, alto, .15]]}); if s > .42: alicate(D[1], 0.0)
	filma(entre(olho(v(25.35, 6.75, 1.75), 1.8, -92, 5, 36), olho(v(25.3, 7.0, 1.75), 1.6, -96, 4, 36), u01(.35, 1.1)), t, .008, 1.0, .8)
const PEGA := Vector3(25.52, 6.99, 1.20)
func q_morde(t: float) -> void:
	mundo(t, escova_boia(t)); var m := v(25.16, 7.10, 1.45).lerp(PEGA, u01(.05, .35)); var D := duo(t, {"bal": .4, "cH": "forca", "cG": "bravo", "mao": m, "oG": [[0.0, v(25.66, 6.92, 1.2)]]}); alicate(D[1], 1.0); gotas(v(25.66, 6.92, 1.2), s - .36, 8, 1.5, .06)
	filma(pancada(entre(olho(v(25.5, 6.98, 1.25), 1.35, -90, 6, 32), olho(v(25.55, 6.98, 1.05), .95, -96, 4, 32), u01(.1, 1.2)), s, .36, .03), t, .006, 1.0, .45)
func puxada(t: float, f: float, o := {}) -> void:
	var tr := .02 * sin(t * 41) * f; mundo(t, escova_boia(t).merged({"cabelo": f, "cabelo_p": v(-.06 * f + tr, .02 * f, .16 * f)})); var m := PEGA + v(-.10 * f + tr, .04 * f, .22 * f); o["mao"] = m; var D := duo(t, o); alicate(D[1], 1.0); gotas(v(26, 6.9, 1.7), t, 6, 1.6 + 2 * f, .10, true, .8)
func q_puxa(t: float) -> void:
	puxada(t, .25 + .35 * absf(sin(s * 3.6)), {"cH": "forca", "cG": "forca", "oG": [[0.0, v(25.8, 7.2, 1.3)]], "bal": 1.2}); filma(entre(olho(v(25.4, 7.3, 2.4), 3.1, -84, 7, 40), olho(v(25.4, 7.3, 2.3), 2.6, -98, 4, 40), u01(0, 1.6)), t, .012, .8, 1.3)
func q_forca(t: float) -> void:
	puxada(t, .55 + .45 * u01(0, 1.45), {"cH": "grito", "cG": [[0.0, "forca"], [.7, "grito", .1]], "oG": [[0.0, v(25.8, 7.2, 1.3)]], "bal": .8})
	filma(entre(olho(v(25.4, 7.2, 2.0), 2.3, -92, 4, 36), olho(v(25.45, 7.25, 1.85), 1.6, -98, 2, 36), u01(0, 1.5)), t, .010 + .012 * s, .9, .9)
func jorra(t: float, k := 1.0) -> void:                                      # a agua corre para dentro do buraco
	for i in 90: var u := fposmod(t * (1.3 + .5 * h(i, 2)) + h(i, 1), 1.0); var a_ := v(25.0 - 3.6 * h(i, 3), maxf(L, 6.2) + .5 * h(i, 4), 2 + 4.6 * (h(i, 5) - .5)); var g := ob("gota", a_.lerp(v(26.3, 7.7, 2), u * u) + v(0, 1.1 * sin(PI * u) * h(i, 6), 0)); g.basis = Basis(Vector3.BACK, PI / 2 - .3) * Basis.from_scale(Vector3(.05, .16, .05) * k * (.6 + h(i, 7))); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func entra(t: float, k: float) -> void:                                  # lingua de agua que entra pelo buraco
	var a_ := v(23.9, maxf(L - .15, 6.1), 2.1); var b_ := v(26.6, 7.35, 2.0); var o := ob("jato", a_); o.basis = Basis(Quaternion(Vector3.UP, (b_ - a_).normalized())) * Basis.from_scale(v(.62 * k, a_.distance_to(b_), .62 * k)); material("pc_jato").set_shader_parameter("tt", t)
func q_solta(t: float) -> void:
	var B := .10; var f := maxf(0, s - B); var q := v(-3.6 * f - .2, 1.5 * f - 4.0 * f * f, -.7 * f); mundo(t, escova_boia(t).merged({"cabelo": 1.0 if s < B else .3, "cabelo_p": q if s >= B else v(-.2, 0, 0), "agito": .9}))
	var D := duo(t, {"cH": [[0.0, "grito"], [.35, "surpreso", .1], [.7, "feliz", .1]], "cG": [[0.0, "grito"], [.45, "feliz", .1]], "mao": PEGA + v(-.10, .04, .22) + v(-.35, .35, .05) * u01(B, .3), "bal": 1.0 + 3.0 * exp(-3 * f) * float(s > B)}); alicate(D[1], 1.0)
	if s > B: jorra(t, 1.0 + u01(.1, .5)); entra(t, u01(.12, .6)); gotas(v(25.8, 7.8, 2), s - B, 46, 4.6, .19, false, 1.5); gotas(v(25.8, 7.6, 1.6), s - B - .12, 30, 3.4, .15, false, 1.8, 21.0)
	filma(pancada(entre(olho(v(25.4, 7.2, 1.8), 1.9, -92, 3, 40), olho(v(25.0, 7.3, 2.0), 5.2, -80, 8, 48), u01(B - .05, .55)), s, B, .24), t, .016, .7, 3)
func q_vaza(t: float) -> void:
	mundo(t, escova_boia(t).merged({"cabelo": 2.0, "agito": .8})); jorra(t, 1.7); entra(t, 1.0 - u01(.5, 1.2)); duo(t, {"cH": "feliz", "cG": "feliz", "mao": v(25.2, 7.4, 1.3)}); gotas(v(25.4, 6.7, 2), t, 26, 5.0, .26, true, 1.6)
	lente_em(v(9.0, 17, 17).lerp(v(6.0, 20, 19), u01(0, 1.2)), v(19.5, 5.4, 1.5).lerp(v(14, 4.6, .5), u01(0, 1.2)), 54, t, -1, 0, .3)
# ================= o ralo abre
func q_baixa(t: float) -> void:                                             # a linha d'agua desce na fachada
	mundo(t, {"cabelo": 2.0, "escova": -.02, "eb": v(9.2, L - .05, 6.8)}); at("a", "MOR4", v(-9.0, LA, 7.2), .5, [[0.0, "aponta"], [.5, "comemorar", .16]], [[0.0, "surpreso"], [.45, "feliz", .1]], {"olha": [[0.0, v(-6, 3, 9)]]}); at("b", "MOR1", v(-10.2, LA, 7.1), .4, [[0.0, "maoscabeca12"], [.6, "pular", .16]], "feliz", {"olha": [[0.0, v(-6, 3, 9)]]})
	lente_em(v(-2.2, L + 1.5, 9.4), v(-8.6, LA + .1, 6.7), 42, t, -1, 0, .6); gotas(v(-8.5, LA - .1, 8.1), t, 12, 1.2, .14, true, 3.0)
func q_denovo(t: float) -> void:
	mundo(t, {"cabelo": 2.0, "escova": -.02, "eb": v(9.2, L - .05, 6.8), "redemo": .25 * u01(.6, 1.2)}); time(.65 + .55 * u01(.1, 1.0), ["grito", "forca", "grito"], t)
	filma(pancada(entre(olho(v(-9.6, LA + .85, 5.3), 3.9, 40, 5, 46), olho(v(-8.9, LA + .9, 5.3), 3.2, 58, 6, 46), u01(0, 1.2)), s, .95, .1), t, .016, .7, 2.6)
func q_abre(t: float) -> void:
	var f := u01(.0, .5); var j := .24 * f + .02 * sin(s * 24) * exp(-3 * s); var gi := Vector3(0, 0, -j); mundo(t, {"cabelo": 2.0, "escova": -.02, "eb": v(9.2, L - .05, 6.8), "redemo": u01(.1, .8), "agito": .9, "shop": v(0, .86 + 1.25 * f, -1), "tampa": v(0, 1.25 * f, -1) + v(.2, -.05, 0) * f, "shopr": gi})
	corda(P0, v(0, 1.25 * f, -1) + Basis(Vector3(0, 0, 1), -j) * v(-5.5, .72, 1.2), .0, 8); gotas(v(-4.6, L, 1.4), t, 30, 7.0, .34, true, 1.6); gotas(v(-4.6, L, 1.4), s - .05, 34, 8.4, .4, false, 1.4, 50.0); poeira(v(-4.4, L + .2, 1.6), s, 14, 3.0, 1.0, Color(.88, .95, .97), 1.3)
	for i in 4: var q: Array = TIME[i]; at(q[0], q[1], v(q[2], LA, 5.0), 1.6, [[0.0, "comemorar"]], "feliz")
	lente_em(v(-11.5, 8.6, 13.5).lerp(v(-10.5, 7.8, 12.4), u01(0, 1.1)), v(-1.8, 3.6, 0), 50, t, .06, .30, .4)
const ABERTO := {"cabelo": 2.0, "shop": Vector3(0, 2.11, -1), "tampa": Vector3(.2, 1.20, -1), "shopr": Vector3(0, 0, -.24)}
func q_redemo(t: float) -> void:
	mundo(t, ABERTO.merged({"redemo": 1.0, "agito": .9, "escova": -.02, "eb": v(9.2, maxf(L, .5) - .05, 6.8), "jato": 1 - u01(.1, .8)})); gotas(v(-4.0, L, 1), t, 24, 6.0, .3, true, 2.0)
	lente_em(v(-7.5, 21, 15).lerp(v(-9, 16, 14), u01(0, .9)), v(0, 1.5, 0), 52, t, -1, 0, .3)
func q_salva(t: float) -> void:
	mundo(t, ABERTO.merged({"jato": 0.0, "escova": .0, "eb": v(9.2, .85, 7.0), "L": 0.0})); var c := v(-.2, .062, 9.4)
	at("H", "BASE", c + v(-.42, 0, .1), .35, [[0.0, "comemorar"], [.45, "abraco", .15]], "gargalhada", {"pula": [[.05, .4, .32]], "foco": true}); at("G", "GERALDO", c + v(.55, 0, 0), -.3, [[0.0, "cruzar"], [.4, "comemorar_leve", .2]], [[0.0, "calmo"], [.3, "feliz", .1]])
	for q in [["a", "MOR1", v(-1.6, 0, -.9)], ["b", "MOR2", v(1.7, 0, -.8)], ["d", "MOR3", v(-1.3, 0, .9)], ["F", "FORTE", v(.1, 0, -1.6)], ["c", "MOR5", v(1.75, 0, .7)]]: at(q[0], q[1], c + q[2], .15, "comemorar", "feliz", {"pula": [[.1 + .09 * q[2].x + .1, .42, .3], [.62 + .05 * q[2].x, .42, .3]]})
	for i in 40: var u := fposmod(t * .8 + h(i, 1), 1.0); var g := ob("gota", v(-3.4 + 6.8 * h(i, 2), 4.2 * (1 - u), 7 + 4.6 * h(i, 3))); g.scale = Vector3(.035, .07, .035)
	filma(entre(olho(c + v(0, 1.1, 0), 4.6, 10, 12, 44), olho(c + v(0, 1.1, 0), 3.7, 2, 6, 44), u01(0, .85)), t, .014, .7, 2.4)
# ================= uma semana depois
func q_posse(t: float) -> void:
	mundo(t, ABERTO.merged({"jato": 0.0, "L": 0.0, "escova": .0, "eb": v(9.2, .85, 7.0)})); var c := v(0, .062, 7.6); for x in [-1.2, -.4, .4, 1.2]: ob("caixote", v(x, .06, 7.6), Vector3.ZERO, 1.0); ob("caixote", v(x, .06, 6.8), Vector3.ZERO, 1.0)
	at("G", "GERALDO2", v(0, .77, 7.3), .1, [[0.0, "ajeita"], [.8, "acenar", .2]], [[0.0, "neutro"], [.9, "orgulho", .12]], {"foco": true}); at("H", "BASE", v(-1.45, .062, 9.3), 2.6, "comemorar", "feliz", {"olha": [[0.0, v(0, 2, 7.3)]]})
	for q in [["a", "MOR1", v(1.35, .062, 9.4), -2.7], ["b", "MOR2", v(2.3, .062, 8.4), -2.0], ["d", "MOR3", v(-2.35, .062, 8.3), 2.0], ["c", "MOR5", v(2.7, .062, 9.7), -2.5]]: at(q[0], q[1], q[2], q[3], ["comemorar", "acenar", "pular", "comemorar_leve"][int(q[2].x + 3) % 4], "feliz", {"olha": [[0.0, v(0, 2, 7.3)]]})
	for i in 40: var u := fposmod(t * .35 + h(i, 1), 1.0); var n := ob("nota", v(-2.6 + 5.2 * h(i, 2) + .2 * sin(t * 3 + i), 4.4 * (1 - u), 5.8 + 4 * h(i, 3)), Vector3(t * 3 + i, i, t * 2), .35); n.material_override = material("pc_luz") if i % 2 else material("pc_plastico")
	filma(entre(olho(v(0, 1.75, 7.6), 4.8, 18, 4, 42), olho(v(0, 1.95, 7.4), 2.6, 4, 2, 42), u01(.2, 1.9)), t, .012, .7, 2)
func q_demole(t: float) -> void:
	var B := .78; var f := maxf(0, s - B); var tomba := minf(1.0, f * 1.5); mundo(t, ABERTO.merged({"jato": 0.0, "L": 0.0, "escova": .0, "eb": v(9.2, .85, 7.0), "nome": f <= 0, "shop": v(.6 * tomba, 2.11 - 4.4 * tomba * tomba, -1), "shopr": Vector3(-.10 * tomba, 0, -.24 - .75 * tomba * tomba)}, true))
	var an := lerpf(-1.25, .16, minf(1, pow(s / B, 1.7))) if s < B else .16 * cos(f * 2.4) + .10 * sin(f * 2.4); var pv := v(-3.2, 19, 1.4); var p := pv + v(sin(an) * 13.6, -cos(an) * 13.6, 0); ob("bola", p, Vector3.ZERO, 1.45); corda(pv, p, .0, 5, 3.0)
	if f > 0:
		for i in 26: var a_ := v(4.2 * (h(i, 1) - .3), 2.8 + 3.0 * h(i, 2), 4.4 * h(i, 3)); var q := v(-1.4, 4.4, 1.0) + v(a_.x * f * 1.7, a_.y * f - 5.4 * f * f, a_.z * f * 1.5); q.y = maxf(q.y, .3); ob("caco%d" % (i % 3), q, Vector3(f * 5 + i, i, f * 4), .55 + .7 * h(i, 5))
	poeira(v(-1, 4.0, 1.2), f if f > 0 else -1.0, 22, 4.0, 1.6, Color(.80, .76, .70), 1.9); poeira(v(0, .5, 2), f - .4, 22, 6.0, 1.8, Color(.80, .76, .70), 1.8)
	at("G", "GERALDO2", v(-1.15, .062, 9.6), PI - .3, [[0.0, "aponta"], [B + .1, "cintura", .2]], "orgulho", {"olha": [[0.0, v(0, 4, 0)]]}); at("H", "BASE", v(1.0, .062, 9.5), PI + .3, [[0.0, "olha_cima"], [B, "comemorar", .15]], "feliz", {"olha": [[0.0, v(0, 4, 0)]], "pula": [[B + .05, .4, .3]]})
	lente_em(v(.3, 1.3, 14.4), v(0, 3.7, 1), 54, t, B, .34, .5)
func loja(t: float) -> void:
	mundo(t, {"cabelo": 2.0, "shop": v(0, -40, -1), "tampa": v(0, -40, -1), "nome": false, "jato": 0.0, "L": 0.0, "escova": .0, "eb": v(9.2, .85, -17.0)}); var c := v(6.6, 0, 12.3); ob("letreiro", v(6.6, 3.02, 11.50)); texto("LOJA DE BARCOS", v(6.6, 3.02, 11.60), 0, .0066, Color("FFE9A8")); ob("balcao", c + v(0, .06, .15))
	for i in 3: ob("tampinha%d" % i, v(3.4 + .1 * i, .06 + .52 * i, 12.2), Vector3(0, i, 0)); ob("tampinha%d" % ((i + 1) % 3), v(9.9, .06 + .52 * i, 12.3), Vector3(0, i * 2.0, 0))
	var k := ob("tampinha0", v(4.6, 2.55, 13.2), Vector3(1.25, .2, 0), .55); k.visible = false
	for i in 5: ob("nota", c + v(-.75, 1.14 + .03 * i, .15), Vector3(0, .1 * i, 0)); ob("nota", c + v(-.72, 1.14 + .03 * i, .42), Vector3(0, -.1 * i, 0)); ob("nota", c + v(.85, 1.14 + .03 * i, .2), Vector3(0, .2 * i, 0))
	ob("moeda", c + v(.45, 1.16, .35), Vector3(PI / 2, 0, 0), .16) if moldes.has("moeda") else null
func q_loja(t: float) -> void:
	loja(t); at("P", "PREFEITO", v(6.6, .062, 11.95), .05, [[0.0, "acenar"], [1.0, "mostrar", .2]], [[0.0, "fala_feliz"], [1.4, "feliz"]], {"foco": true})
	for q in [["a", "RICO", v(5.3, .062, 13.7), PI - .3], ["b", "MOR1", v(7.45, .062, 14.0), PI + .1], ["c", "MOR5", v(8.65, .062, 13.6), PI + .5], ["d", "MOR2", v(4.6, .062, 14.7), 2.6], ["e", "MOR3", v(8.1, .062, 15.2), PI + .2]]: at(q[0], q[1], q[2], q[3], ["acenar", "comemorar_leve", "apontar", "conversar", "pular"][int(q[2].x) % 5], "feliz", {"olha": [[0.0, v(6.6, 1.5, 12)]]})
	filma(entre(olho(v(6.6, 1.95, 12.6), 8.2, 16, 9, 46), olho(v(6.6, 1.9, 12.4), 6.6, 4, 7, 46), u01(0, 2.3)), t, .010, .6, 3)
func q_rico(t: float) -> void:
	loja(t); var P := at("P", "PREFEITO", v(6.6, .062, 11.95), .05, "solto", [[0.0, "feliz"], [.75, "gargalhada", .1]], {"olha": [[0.0, v(6.6, 1.1, 12.6)], [.7, v(6.0, 1.4, 15), .15]], "foco": true}); var k := fposmod(s * 3.4, 1.0); var m := v(6.40, 1.17, 12.34); var m2 := v(6.84, 1.18, 12.34).lerp(v(6.56, 1.22, 12.38), sin(k * PI)); P.braco("D", m, 1); P.braco("E", m2, 1); P.vestir()
	for i in 6: ob("nota", m + v(.03, .03 + .006 * i, .05), Vector3(.35, .06 * i, 0))
	ob("nota", m2 + v(-.02, .03, .05), Vector3(.12 + .3 * k, .2, .3 * k)); for i in 14: var u := fposmod(s * .55 + h(i, 1), 1.0); ob("nota", v((5.2 + .85 * h(i, 2)) if i % 2 == 0 else (7.75 + .7 * h(i, 2)), 3.0 * (1 - u) + .3, 12.3 + .7 * h(i, 3)), Vector3(t * 3 + i, i, t * 2.2))
	at("H", "BASE", v(7.50, .062, 11.80), -.25, "cruzar", "desconfia", {"olha": [[0.0, v(6.6, 1.4, 12)], [.8, v(6.9, 1.5, 16), .12]]})
	filma(entre(olho(v(7.0, 1.42, 12.1), 3.35, 6, 15, 38), olho(v(6.98, 1.46, 12.1), 2.75, 3, 14, 38), u01(0, 1.1)), t, .008, .9, 1.4)
func q_fim(t: float) -> void: q_rico(t)
