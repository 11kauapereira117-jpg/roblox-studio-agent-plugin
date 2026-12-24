extends "res://boneco.gd"
# Acoes novas do elenco WORLDS 3D (reutilizaveis): somam-se as do boneco.gd sem altera-lo.
func dois(x: float, z: float, fx: float, fz := 0.0) -> void:
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0
		r("uarm" + l, x, 0, g * z); r("farm" + l, fx, 0, g * fz)

func ato(q: String, t: float) -> void:
	zerar()
	var s := sin(t * 5.5 + sem)
	match q:
		"empurrar":
			correr(t * 7 + sem, .5); dois(-1.75, .02, -.12); r("torso", .52, .06 * s); r("cabeca", -.35, .1 * s)
		"martelar":
			parado(t); var h := fposmod(t * 2.1 + sem, 1.0); var b := -2.3 + 1.5 * (h * h * h if h < .8 else (1 - h) * 2.5)
			r("uarmD", b, 0, -.1); r("farmD", -.5); r("uarmE", -.8, 0, .1); r("farmE", -.8); r("torso", .15 + .10 * (b + 2.3), .15)
		"cruzar":
			parado(t); dois(-.70, .12, -.85, -1.25); r("cabeca", .02, .05 * s, .03 * s)
		"cintura":
			parado(t); dois(.05, .85, -.35, -1.55); r("cabeca", -.04, .16 * sin(t * 2.1))
		"segurar":
			parado(t); dois(-1.05, .02, -.42, -.42)
		"levar":
			correr(t * 5.2 + sem, .40); dois(-1.05, .02, -.42, -.42)
		"carro":
			correr(t * 5.2 + sem, .40); dois(-.95, .05, -.35)
		"equilibrio":
			parado(t); dois(-.3 + .5 * s, 1.35 + .35 * sin(t * 9 + sem), -.4); r("torso", .28 * sin(t * 6.1 + sem), .2 * s, .30 * sin(t * 5.2 + sem)); r("coxaE", -.45 * maxf(0, s), 0, .22); r("canelaE", .8 * maxf(0, s)); r("coxaD", -.45 * maxf(0, -s), 0, -.22); r("canelaD", .8 * maxf(0, -s)); assentar()
		"discurso":
			parado(t); dois(-1.15 + .16 * sin(t * 8), .30, -.25); r("cabeca", .05 * s, .3 * sin(t * 2.6))
		"deitado":
			parado(t); quadril.rotation.x = -1.35; quadril.position.y = .16; dois(-2.7, .5, -1.7, -.6); r("canelaD", .5); r("cabeca", .25)
		"nadar":
			quadril.rotation.x = 1.35; quadril.position.y = .02
			for l in ["E", "D"]:
				var g := 1.0 if l == "E" else -1.0
				r("uarm" + l, -1.6 - PI * .9 * sin(t * 4 + sem + g * 1.5), 0, g * .3); r("coxa" + l, .3 * sin(t * 12 + g * 1.5))
			r("cabeca", -1.0)
		"cair":
			for l in ["E", "D"]:
				var g := 1.0 if l == "E" else -1.0
				r("uarm" + l, -2.2 + .7 * sin(t * 13 + sem + g), 0, g * .7); r("farm" + l, -.4); r("coxa" + l, -.5 + .7 * sin(t * 11 + sem + g * 2)); r("canela" + l, .8 + .4 * s)
			r("torso", .2 * s, .2 * sin(t * 4))
		"esticar":
			parado(t); dois(-2.95, .28 + .08 * s, -.25); r("torso", -.16, 0, .08 * s); r("cabeca", -.25)
		"ideia":
			parado(t); r("uarmD", -2.3, 0, -.25); r("farmD", -.75 + .1 * s); r("uarmE", .05, 0, .8); r("farmE", -.35, 0, -1.5); r("cabeca", -.08, .1 * s)
		"testa":
			parado(t); r("uarmD", -1.75, 0, .42); r("farmD", -1.95, 0, .55); r("uarmE", -.2, 0, .3); r("cabeca", .30, .10 * s)
		"comemorar":
			var h := absf(sin(t * 6.5 + sem)); dois(-2.7 + .3 * s, .35, -.35); r("coxaE", -.6 * (1 - h)); r("coxaD", -.6 * (1 - h)); r("canelaE", 1.1 * (1 - h)); r("canelaD", 1.1 * (1 - h)); r("cabeca", -.2, .15 * s); assentar(.32 * h)
		"segurateto":
			parado(t); dois(-2.85, .15, -.25 - .12 * s); r("torso", .05 * s, 0, .06 * s); r("coxaE", -.35, 0, .2); r("canelaE", .7); r("coxaD", -.35, 0, -.2); r("canelaD", .7); r("cabeca", -.45); assentar()
		"susto":
			parado(t); dois(-2.5 + .1 * sin(t * 31), .8, -1.9, -.5); r("torso", -.22); r("cabeca", -.05, .10 * sin(t * 28))
		"arremesso":
			parado(t)
		"garfo":
			parado(t); r("uarmD", -1.5 + .2 * s, 0, -.1); r("farmD", -1.0); r("uarmE", -1.1, 0, .2); r("farmE", -.8)
		"andar":
			andar(t * 4.6 + sem)
		"correr":
			correr(t * 11.5 + sem, 1.05)
		"panico":
			correr(t * 11.5 + sem, 1.0, "panico")
		"maoscabeca":
			correr(t * 11.5 + sem, 1.0, "cabeca")
		"pendurado":
			pendurado(t)
		_:
			agir(q, t)

func cara(e: String, t: float, olhar := Vector2.ZERO) -> void:
	p.bocaS.scale = Vector3.ONE
	match e:
		"bravo", "fala_bravo":
			rosto("riso", t, olhar); p.bocaS.scale = Vector3(.9, -1, 1)
			for l in ["E", "D"]:
				p["sobr" + l].rotation.z = .36 if l == "E" else -.36; p["sobr" + l].position.y = base["sobr" + l].y - .016
		"triste", "fala_triste":
			rosto("calmo", t, olhar); p.bocaS.scale = Vector3(.9, -1, 1)
			for l in ["E", "D"]: p["sobr" + l].rotation.z = -.28 if l == "E" else .28
		"fala":
			rosto("calmo", t, olhar)
		_:
			rosto(e, t, olhar)
	if e.begins_with("fala"):
		var k := absf(sin(t * 15.3) * sin(t * 6.1 + 1))
		p.bocaA.visible = k > .16; p.bocaS.visible = k <= .16; p.bocaA.scale = Vector3(.95, clampf(k, .25, .8), 1)
