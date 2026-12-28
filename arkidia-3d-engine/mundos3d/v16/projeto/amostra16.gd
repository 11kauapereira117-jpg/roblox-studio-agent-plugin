extends "res://palco16.gd"
# Mostruario da V1.6 (nao e episodio): 0 a 1,9 materiais de perto | 2 a 4 puxa | 4 a 6 levanta | 6 a 8 cai
const T := ["m16_metal:C9CED4", "m16_ferro:8A8F98", "m16_ceramica:F0EBDD", "m16_vidro:A9D8D0", "m16_plastico:3F7FD0", "m16_borracha:B8483C", "m16_pedra:9C9488", "m16_comida:C98A4A", "m16_cabelo:5A3420", "m16_madeira:B07A48", "m16_pano:7A5FA0", "m16_gota:7FC4DC"]
func _ready() -> void:
	ler(); iniciar([]); var g := PlaneMesh.new(); g.size = Vector2(9, 5); g.subdivide_width = 90; g.subdivide_depth = 50; molde("agua", g, "m16_agua:3E93A8")
	var c := BoxMesh.new(); c.size = Vector3(30, .1, 30); molde("chao16", c, "m16_madeira:A9774A"); var b := BoxMesh.new(); b.size = Vector3(.8, .7, .7); molde("caixa", b, "m16_plastico:C8463C"); var p := BoxMesh.new(); p.size = Vector3(40, 24, .3); molde("parede", p, "m16_pano:7E9C9A")
	for i in T.size(): var e := SphereMesh.new(); e.radius = .5; e.height = 1.0; molde("e%d" % i, e, T[i])
	var H := ator("H", "BASE", .3); H.caminho([[0, Vector3(0, .062, 0)]]); H.vira([[0, .75]]); H.faz([[0, "solto"]]); H.sente([[0, "forca"], [6.2, "susto", .1]]); H.pronto(9.0, 1.0)
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); agora16 = t; cena([]); universo({"base": "nublado", "giro": -46, "altura": 40, "luz": "FFE2B8", "forca": 1.12, "amb": "B4C2D6", "ambf": .60, "alto": "8FA6B4", "baixo": "D9DCD2", "nevoa": "B9C4C4", "expo": 1.10, "sat": 1.14, "cont": 1.08, "reflexo": "cozinha"}, t); nuvens.visible = false; cinema(1.0)
	ob("chao16", Vector3(0, .012, 0)); ob("parede", Vector3(0, 11, -7)); em_cena = []
	if t < 1.95:
		for i in T.size(): var o := ob("e%d" % i, Vector3(-1.15 + 1.15 * (i % 3), .562, -1.15 * (i / 3))); assenta(o)
		ob("agua", Vector3(0, .12, 3.2), Vector3.ZERO, 1); mancha(Vector3(.6, .12, 2.6), .5, .7, .12); filma(olho(Vector3(0, .3, .4), 6.4, 0, 28, 46), t, 0, 1.6, 2.5); fechar(t); return
	var H: Ator = atores.H; var k := int((t - 2) / 2); var s := t - 2 - 2 * k; H.viver(s); var f := Vector3(sin(.75), 0, cos(.75)); var d := Vector3(f.z, 0, -f.x); var c0 := f * .82 + Vector3(0, .412, 0)
	if k == 0: var A := arrasta16(s, .6, .8, .6); var p: Vector3 = c0 - f * .20 * A.u + f * .06; assenta(ob("caixa", p, Vector3(A.gira, .75, 0))); corpo16(H, s, .6, "puxa", .6, .8, {"maos": [p - f * .30 + d * .41 + Vector3(0, .22, 0), p - f * .30 - d * .41 + Vector3(0, .22, 0)]})
	elif k == 1:
		var u := smoothstep(.55, 1.05, s); var p: Vector3 = c0 - f * .22 * u + Vector3(0, .62 * u - .03 * sin(PI * smoothstep(1.05, 1.35, s)), 0); assenta(ob("caixa", p, Vector3(0, .75, 0))); corpo16(H, s, .55, "levanta", .5, .5, {"segue": true, "maos": [p + d * .41 - f * .24, p - d * .41 - f * .24]})
	else: H.raiz.position.y += maxf(0, 1.3 - 4.9 * s * s * .9) if s < .55 else 0.0; corpo16(H, s, .10, "cai", .5, .40); impacto16(H.raiz.position, s, .55, .25); mancha(Vector3(0, .062, 0), .5, .5)
	em_cena = ["H"]; filma(olho(Vector3(.2, .85, .2), 3.6, -12, 6, 42), t, 0, .8, 2.0); fechar(t)
