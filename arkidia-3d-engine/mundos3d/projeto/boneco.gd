extends RefCounted
# Boneco WORLDS 3D: pecas com origem na junta. Toda pose e funcao do tempo: qualquer quadro pode ser desenhado sozinho.
const PAI := {"torso": "", "cabeca": "torso", "uarmE": "torso", "uarmD": "torso", "farmE": "uarmE", "farmD": "uarmD", "maoE": "farmE", "maoD": "farmD", "coxaE": "", "coxaD": "", "canelaE": "coxaE", "canelaD": "coxaD", "peE": "canelaE", "peD": "canelaD",
	"olhos": "cabeca", "iris": "cabeca", "sobrE": "cabeca", "sobrD": "cabeca", "bocaA": "cabeca", "bocaS": "cabeca"}
var raiz := Node3D.new()
var quadril := Node3D.new()
var p := {}
var base := {}
var sem := 0.0
var nome := ""

func _init(moldes: Dictionary, n: String, semente := 0.0) -> void:
	nome = n
	sem = semente
	raiz.add_child(quadril)
	quadril.position.y = .62
	for k: String in PAI:
		var m: MeshInstance3D = moldes[n + "__" + k]
		var o := MeshInstance3D.new()
		o.mesh = m.mesh
		p[k] = o
		var pai: String = PAI[k]
		base[k] = m.position - (moldes[n + "__" + pai].position if pai != "" else Vector3(0, .62, 0))
		o.position = base[k]
		(p[pai] if pai != "" else quadril).add_child(o)
		if k in ["olhos", "iris", "sobrE", "sobrD", "bocaA", "bocaS", "peE", "peD"]:
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rosto("feliz", 0)

func r(k: String, x := 0.0, y := 0.0, z := 0.0) -> void:
	p[k].rotation = Vector3(x, y, z)

func zerar() -> void:
	for k in p:
		p[k].rotation = Vector3.ZERO
	quadril.rotation = Vector3.ZERO
	quadril.position = Vector3(0, .62, 0)

func rosto(e: String, t: float, olhar := Vector2.ZERO) -> void:
	var pisca := fposmod(t + sem * 1.7, 2.9) < .10
	var ab := {"feliz": 0.0, "susto": .75, "grito": 1.05, "forca": .40, "calmo": 0.0, "riso": 0.0}[e] as float
	var ol := {"feliz": 1.0, "susto": 1.12, "grito": 1.05, "forca": .80, "calmo": .86, "riso": .82}[e] as float
	var so := {"feliz": .012, "susto": .022, "grito": .012, "forca": -.014, "calmo": 0.0, "riso": -.008}[e] as float
	var inc := {"feliz": 0.0, "susto": .20, "grito": .16, "forca": -.30, "calmo": .02, "riso": -.14}[e] as float
	p.bocaA.visible = ab > 0
	p.bocaS.visible = ab == 0
	p.bocaA.scale = Vector3(.85 if e == "susto" else 1.1, max(.2, ab * (.9 + .1 * sin(t * 23 + sem))), 1)
	var y := .08 if pisca else ol
	p.olhos.scale = Vector3(lerpf(1, ol, .5), y, 1)
	p.iris.scale = Vector3(1, minf(y, 1.0), 1) * (.86 if ol > 1.1 else 1.0)
	p.iris.position = base.iris + Vector3(olhar.x * .011, olhar.y * .011, 0)
	for s in ["E", "D"]:
		p["sobr" + s].position = base["sobr" + s] + Vector3(0, so, 0)
		p["sobr" + s].rotation.z = -inc if s == "E" else inc

func assentar(solo := 0.0) -> void:
	# o pe mais baixo encosta no chao: sem flutuar e sem afundar
	var m := 9.0
	for l in ["E", "D"]:
		var c: Transform3D = p["coxa" + l].transform * p["canela" + l].transform * p["pe" + l].transform
		var q := quadril.transform.basis
		for v: Vector3 in [Vector3(0, -.09, .16), Vector3(0, -.09, -.06)]:
			m = minf(m, (q * (c * v)).y)
	quadril.position.y = solo - m

func correr(f: float, forca := 1.0, bracos := "corre") -> void:
	for l in ["E", "D"]:
		var a := f if l == "E" else f + PI
		var s := sin(a)
		r("coxa" + l, -.30 * forca - 1.0 * s * forca)
		r("canela" + l, .30 + 1.25 * maxf(0, cos(a)) * forca)
		r("pe" + l, .25 - .35 * s)
		var g := 1.0 if l == "E" else -1.0
		if bracos == "corre":
			r("uarm" + l, .15 + 1.0 * s * forca, 0, g * .16)
			r("farm" + l, -1.55 - .25 * s)
		elif bracos == "panico":
			r("uarm" + l, -2.7 + .25 * sin(f * 1.7 + g), 0, g * (.35 + .22 * sin(f * 2.0 + g)))
			r("farm" + l, -.35 - .3 * sin(f * 2.3))
		elif bracos == "cabeca":
			r("uarm" + l, -2.35, 0, g * .75)
			r("farm" + l, -1.9, 0, -g * .5)
	r("torso", .20 * forca, .22 * sin(f) * forca, .04 * cos(f))
	r("cabeca", -.14 * forca, -.18 * sin(f) * forca, 0)
	assentar(.075 * forca * maxf(0, absf(cos(f + .5)) - .25))

func andar(f: float) -> void:
	correr(f, .42)
	for l in ["E", "D"]:
		r("farm" + l, -.35)

func parado(t: float) -> void:
	var s := sin(t * 2.4 + sem)
	r("torso", .02 * s, .06 * sin(t * 1.1 + sem), .03 * sin(t * 1.3 + sem))
	r("cabeca", .05 * sin(t * 1.9 + sem), .28 * sin(t * .9 + sem * 2), .05 * s)
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0
		r("uarm" + l, -.10 + .08 * s, 0, g * .14)
		r("farm" + l, -.30 - .10 * s)
	quadril.position.y = .62 - .012 * (1 + s)
	for l in ["E", "D"]:
		r("coxa" + l, -.06); r("canela" + l, .12); r("pe" + l, -.06)

func agir(q: String, t: float) -> void:
	parado(t)
	var s := sin(t * 5.5 + sem)
	match q:
		"acenar":
			r("uarmD", -2.7, 0, -.35 + .25 * s); r("farmD", -.3, 0, .5 * s); r("torso", 0, 0, .06 * s)
		"varrer":
			r("uarmD", -.75 + .2 * s, 0, .25); r("farmD", -.8, 0, .3 * s); r("uarmE", -.95 - .2 * s, 0, -.30); r("farmE", -.7); r("torso", .22, .35 * s)
		"bandeja":
			r("uarmD", -1.0, 0, -.12); r("farmD", -.60 + .05 * s); r("uarmE", -1.0, 0, .12); r("farmE", -.60 + .05 * s)
		"apontar":
			r("uarmD", -2.35 + .06 * s, 0, -.12); r("farmD", -.08); r("torso", -.16, .1); r("cabeca", -.42)
		"cabeca":
			r("uarmD", -2.4, 0, -.75); r("farmD", -1.9, 0, .5); r("uarmE", -2.4, 0, .75); r("farmE", -1.9, 0, -.5); r("cabeca", -.35, .12 * s); r("torso", -.1)
		"pular":
			var h := absf(sin(t * 6 + sem))
			for l in ["E", "D"]:
				var g := 1.0 if l == "E" else -1.0
				r("uarm" + l, -2.8, 0, g * (.3 + .25 * s)); r("coxa" + l, -.7 * (1 - h)); r("canela" + l, 1.3 * (1 - h)); r("pe" + l, -.6 * (1 - h))
			assentar(.35 * h)
		"conversar":
			r("uarmD", -.75 + .3 * s, 0, -.2); r("farmD", -1.3 + .35 * sin(t * 4 + sem)); r("cabeca", .08 * s, .1, .06 * s)
		"sombrinha":
			r("uarmD", -1.15, 0, .1); r("farmD", -1.35)

func mergulhar(u: float) -> void:
	# salto de lado com pouso: u de 0 a 1
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0
		r("uarm" + l, -2.9, 0, g * .25); r("farm" + l, -.2); r("coxa" + l, .25 * g + .1); r("canela" + l, .7 - .4 * g)
	quadril.rotation.x = 1.25 * smoothstep(0, .35, u)
	quadril.position.y = .62 + 1.0 * sin(PI * minf(u * 1.05, 1)) - .42 * smoothstep(.4, 1, u)

func pendurado(t: float) -> void:
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0
		var a := t * 9 + (0.0 if l == "E" else PI)
		r("uarm" + l, -3.05 + .05 * sin(t * 7), 0, -g * .10); r("farm" + l, -.12)
		r("coxa" + l, -.45 - .65 * sin(a)); r("canela" + l, .75 + .55 * cos(a)); r("pe" + l, .3)
	r("torso", .10 * sin(t * 4), .12 * sin(t * 3)); r("cabeca", .35, .30 * sin(t * 3.1))
