extends "res://atos.gd"
# Acoes do mundo das baterias (reutilizaveis): desligar, sentar, dormir na mesa, puxar, apertar a mao, abrir o casaco...
var pct := -1.0
var topo := .84
func desliga(u: float) -> void:                                           # da pose atual ate cair sentado, mole
	var k := smoothstep(0.0, 1.0, clampf(u, 0, 1))
	var alvo := {"torso": Vector3(.40, 0, .06), "cabeca": Vector3(.50, 0, .12)}
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0
		alvo["uarm" + l] = Vector3(-.10, 0, g * .30); alvo["farm" + l] = Vector3(-.30, 0, 0); alvo["coxa" + l] = Vector3(-1.45, 0, g * .24); alvo["canela" + l] = Vector3(.14, 0, 0); alvo["pe" + l] = Vector3(.10, 0, 0)
	for q in p: p[q].rotation = p[q].rotation.lerp(alvo.get(q, Vector3.ZERO), k)
	quadril.rotation = quadril.rotation.lerp(Vector3.ZERO, k)
	var y := lerpf(quadril.position.y, .13, minf(1, u * u * 1.0)) if u < 1 else .13 + .05 * absf(sin((u - 1) * 7)) * exp(-(u - 1) * 3)
	quadril.position.y = y
	if u > .25: cara("dorme", 0)
func ato(q: String, t: float) -> void:
	zerar()
	var s := sin(t * 5.5 + sem)
	match q:
		"apagado":
			desliga(9.0)
		"sentado", "rei", "volante", "mesa", "prova":
			parado(t); quadril.position.y = .40
			for l in ["E", "D"]: r("coxa" + l, -1.50, 0, .10 if l == "E" else -.10); r("canela" + l, 1.42); r("pe" + l, .06)
			match q:
				"rei": dois(-2.55, .75, -2.1, -.4); r("torso", -.16); r("cabeca", -.02, .12 * s)
				"volante": dois(-1.15, .02, -.35); r("cabeca", .05, .06 * s)
				"mesa": dois(-1.75, .55, -.9, -1.1); r("torso", .62); r("cabeca", .55, .3 * sin(sem))
				"prova": dois(-.95, .15, -.85, -.4); r("torso", .22); r("cabeca", .30, .05 * s)
				_: dois(-.62, .10, -.55, -.35)
		"puxar":
			parado(t); dois(-1.35, -.06, -.12); r("torso", -.34 + .10 * s); r("cabeca", .18); r("coxaE", -.75); r("canelaE", .35); r("coxaD", .10); r("canelaD", .55); quadril.position.y = .56; quadril.position.z = -.10 + .05 * s
		"aperto":
			parado(t); r("uarmD", -1.28 + .16 * sin(t * 16), 0, .12); r("farmD", -.18); r("torso", .08)
		"casaco":
			parado(t); dois(-.22, 1.02, -.12); r("cabeca", -.04, .10 * s)
		"rendido":
			parado(t); dois(-2.75, .38, -.35 + .05 * sin(t * 24)); r("cabeca", -.05, .12 * sin(t * 6))
		"tremer":
			parado(t); dois(-.5 + .3 * sin(t * 47), .8, -.5 + .3 * sin(t * 53)); r("torso", .12 * sin(t * 59), 0, .1 * sin(t * 43)); r("cabeca", -.15 + .1 * sin(t * 61), .12 * sin(t * 57)); quadril.position.y = .62 + .05 * absf(sin(t * 31))
		"esconder":
			parado(t); dois(.75, .25, -1.0, -.7); r("cabeca", -.02, .25 * sin(t * 3))
		"mostrar":
			parado(t); r("uarmD", -1.20, 0, .12); r("farmD", -.75); r("uarmE", -.10, 0, .12); r("cabeca", .16, .06 * s)
		"marchar":
			correr(t * 8 + sem * 0, .62); r("cabeca")
		"congelado":
			dois(-.95, .75, -1.0); r("torso", .22); r("coxaE", -.95); r("canelaE", 1.15); r("cabeca", -.12); assentar()
		"cartaz":
			parado(t); quadril.position.y = .40
			for l in ["E", "D"]: r("coxa" + l, -1.50, 0, .10 if l == "E" else -.10); r("canela" + l, 1.42)
			dois(-2.75, .10, -.35); r("cabeca", .05, .1 * s)
		_:
			super.ato(q, t)
func cara(e: String, t: float, olhar := Vector2.ZERO) -> void:
	if e == "dorme":
		super.cara("calmo", 1.0, olhar); p.olhos.scale.y = .07; p.iris.scale = Vector3(.01, .01, .01)
		return
	super.cara(e, t, olhar)
