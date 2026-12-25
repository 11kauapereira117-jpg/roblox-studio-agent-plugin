extends "res://palco16.gd"
# Banco de prova da V1.6 (nao e episodio). --velho 1 = mesma cena com luz e materiais da V1.5
# 0,0 a 2,3 empurra a caixa pesada | 2,3 a 3,9 salta | 3,9 a 6,0 a caneca gigante cai
const M := {"chao16": ["m16_madeira:A9774A", "madeira"], "caixa": ["m16_madeira:C08A52", ""], "ferro": ["m16_ferro:8A8F98", ""], "caneca": ["m16_ceramica:D9E4E2", ""], "lata": ["m16_metal:C9CED4", ""], "tampa": ["m16_metal:D8A24A", ""], "pote": ["m16_vidro:A9D8D0", ""], "bacia": ["m16_ceramica:E9DFCB", ""], "agua16": ["m16_agua:3E93A8", ""], "parede": ["m16_pano:7E9C9A", ""], "bola": ["m16_borracha:B8483C", ""], "pedra16": ["m16_pedra:9C9488", ""], "pao": ["m16_comida:D79B55", ""]}
var velho := false
func bx(n: String, s_: Vector3) -> void: var b := BoxMesh.new(); b.size = s_; molde(n, b, mt(n))
func cl(n: String, r0: float, r1: float, al: float) -> void: var c := CylinderMesh.new(); c.bottom_radius = r0; c.top_radius = r1; c.height = al; c.radial_segments = 48; c.rings = 8; molde(n, c, mt(n))
func mt(n: String) -> String:
	if not velho: return M[n][0]
	var k := "v_" + n; if not mats.has(k): var s_ := StandardMaterial3D.new(); s_.albedo_color = Color(M[n][0].split(":")[1]); s_.roughness = .85; s_.metallic_specular = .3; mats[k] = s_
	return k
func _ready() -> void:
	ler(); velho = a.get("velho", "0") == "1"; iniciar([])
	bx("chao16", Vector3(30, .1, 30)); bx("caixa", Vector3(1.15, 1.05, 1.0)); bx("ferro", Vector3(1.19, .09, 1.04)); bx("parede", Vector3(40, 24, .3)); cl("lata", .75, .75, 2.3); cl("tampa", .78, .78, .12); cl("bacia", 1.2, 1.5, .5); cl("pote", .6, .6, 1.7); cl("pedra16", .5, .35, .5)
	cl("caneca", 1.0, 1.1, 2.2); var t := TorusMesh.new(); t.inner_radius = .42; t.outer_radius = .62; molde("alca", t, mt("caneca")); var e := SphereMesh.new(); molde("bola", e, mt("bola")); var p := SphereMesh.new(); p.radius = .9; p.height = 1.1; molde("pao", p, mt("pao"))
	var g := PlaneMesh.new(); g.size = Vector2(2.6, 2.6); g.subdivide_width = 40; g.subdivide_depth = 40; molde("agua16", g, mt("agua16"))
	var H := ator("H", "BASE", .3); H.caminho([[0, Vector3(-1.55, .062, 0)], [.72, Vector3(-1.55, .062, 0)], [2.0, Vector3(-.35, .062, 0), "reto"], [2.7, Vector3(-.35, .062, 0)], [3.25, Vector3(-1.10, .062, 1.0), "reto"], [4.0, Vector3(-1.10, .062, 1.0)]]); H.vira([[0, PI / 2], [2.35, .1]]); H.faz([[0, "solto"], [4.62, "protege", .10], [5.4, "olha_cima", .3]]); H.sente([[0, "neutro"], [.4, "forca", .1], [2.1, "neutro", .2], [2.6, "surpreso", .1], [4.5, "medo", .08], [5.5, "surpreso", .2]]); H.olha([[0, null], [4.1, Vector3(1.6, 3.5, -.6), .2]]); H.pula([[2.7, .52, .42]]); H.pronto(7.0, 1.0)
	var G := ator("G", "MOR1", 1.7); G.caminho([[0, Vector3(-2.6, .062, -1.5)]]); G.vira([[0, .9]]); G.faz([[0, "aponta"], [2.2, "comemorar_leve", .2], [4.75, "espanto", .1]]); G.sente([[0, "feliz"], [4.7, "susto", .08]]); G.olha([[0, Vector3(0, .8, 0)], [4.2, Vector3(1.6, 3, -.6), .2]]); G.pronto(7.0, .97)
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); agora16 = t; var s := t; cena([]); universo({"base": "nublado", "giro": -46, "altura": 40, "luz": "FFE2B8", "forca": 1.12, "amb": "B4C2D6", "ambf": .60, "alto": "8FA6B4", "baixo": "D9DCD2", "nevoa": "B9C4C4", "expo": 1.10, "sat": 1.14, "cont": 1.08, "reflexo": "cozinha"}, t); nuvens.visible = false
	if not velho: cinema(1.0)
	const T1 := .72; const T3 := 4.75; var onde_ := Vector3(2.15, .062, -1.3)
	ob("chao16", Vector3(0, .012, 0)); ob("parede", Vector3(0, 11, -7))
	var A := arrasta16(s, T1, 1.28, .7); var cx := Vector3(-.40 + 1.2 * A.u, .062 + .525, 0) + vibra16(Vector3(.8, 0, 0), onde_, s, T3, .85)
	var c := ob("caixa", cx, Vector3(0, 0, A.gira)); for y in [-.475, .475]: ob("ferro", cx + Basis(Vector3.BACK, A.gira) * Vector3(0, y, 0), Vector3(0, 0, A.gira))
	var F := [c]
	if A.anda: poeira(cx + Vector3(-.5, -.55, .3), fposmod(s - T1, .42), 5, .25, .10, Color(.75, .66, .54), .5)
	if s > T1 - .3: bate("arrasta", s, T1, .7)
	var viz := [["lata", Vector3(-3.4, 1.21, -3.0)], ["pote", Vector3(-1.7, .91, -2.9)], ["pedra16", Vector3(3.6, .31, .6)], ["pao", Vector3(-3.0, .50, -.6)], ["bacia", Vector3(.3, .31, -3.4)], ["bola", Vector3(.2, .56, -2.0)]]
	for q in viz: F.append(ob(q[0], q[1] + vibra16(q[1], onde_, s, T3, .85)))
	ob("tampa", Vector3(-3.4, 2.40, -3.0) + 1.4 * vibra16(viz[0][1], onde_, s, T3 + .03, .85)); ob("agua16", Vector3(.3, .50, -3.4), Vector3.ZERO, .98)
	var Q := queda16(s, T3, 5.4, .85); var ck := ob("caneca", onde_ + Vector3(0, 1.1 * Q.amassa + Q.y, 0), Vector3(Q.gira * .5, .5, Q.gira)); ck.scale = Vector3(1 + (1 - Q.amassa) * .5, Q.amassa, 1 + (1 - Q.amassa) * .5); var al := ob("alca", Vector3.ZERO); al.transform = ck.transform * Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(1.15, 0, 0)); F.append(ck)
	if s > T3 - .9: mancha(onde_, 1.9 - .5 * smoothstep(T3 - .9, T3, s), .55 * smoothstep(T3 - .9, T3, s))                                            # a sombra chega antes do objeto
	impacto16(onde_, s, T3, .85, "po", 1.0, Color(.78, .70, .60)); gotas16(Vector3(.3, .5, -3.4), s - T3 - .2, 26, 3.0, .07, "gota16", 3.0, .5)
	if not velho: for o in F: assenta(o)
	var H: Ator = atores.H; H.viver(s); H.raiz.position += vibra16(H.raiz.position, onde_, s, T3, .5); atores.G.viver(s)
	if s < 2.3: var fc: float = cx.x - .575; corpo16(H, s, T1, "empurra", .7, 1.28, {"maos": [Vector3(fc, 1.02, -.20), Vector3(fc, 1.02, .20)]})
	elif s < 4.2: corpo16(H, s, 2.70, "salta", .4, .52); bate("pouso", s, 3.22, .3); poeira(Vector3(-1.1, .08, 1.0), s - 3.22, 5, .3, .10, Color(.75, .66, .54), .6)
	else: corpo16(H, s, T3 + .10, "leva_golpe", .4, .16, {"quanto": .7})
	em_cena = ["H"]
	var k := olho(Vector3(-.62, .92, .1), 3.5, -24, 8, 40)
	if s > 2.3: k = olho(Vector3(-.75, .95, .6), 3.1, -14, 5, 42)
	if s > 3.9: k = entre(olho(Vector3(.75, 2.6, -.4), 8.8, 8, 7, 50), olho(Vector3(.75, 2.0, -.4), 8.0, 8, 7, 50), vai(3.9, 4.7, s))
	filma(treme16(k, s, T3, .85), t, .008, .8, 2.0); fechar(t)
