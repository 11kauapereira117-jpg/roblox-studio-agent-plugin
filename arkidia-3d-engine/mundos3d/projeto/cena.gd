extends "res://mundo.gd"
const Boneco := preload("res://boneco.gd")
# "A cidade que mora no balcao da padaria": previa de 10 s. Rua no eixo Z; Tel corre para +Z.
const R := 2.3
const GE := 85.0
var tel: Boneco
var gigante: Boneco
var pao: Node3D
var npc: Array[Dictionary] = []
var carros: Array[Dictionary] = []
var soltos: Array[Dictionary] = []
var pos: Array[Dictionary] = []
var mao = Node3D.new()
var dedos = {}
var rng = RandomNumberGenerator.new()

func _ready() -> void:
	ler()
	luz()
	for x in ["elenco", "pecas"]:
		carregar(x)
	carregar("padaria", true)
	rng.seed = 5
	tel = Boneco.new(moldes, "TEL", 1.0)
	add_child(tel.raiz)
	gigante = Boneco.new(moldes, "GIGANTE", 2.0)
	add_child(gigante.raiz)
	gigante.raiz.scale = Vector3.ONE * GE
	for k in ["farmD", "maoD", "coxaE", "coxaD"]:
		gigante.p[k].visible = false
	pao = peca("pao")
	add_child(mao)
	for k in ["palma", "antebraco", "manga"]:
		dedos[k] = peca("mao__" + k, mao)
	for d in 5:
		var pai: Node3D = mao
		for k in 3:
			var o = peca("mao__d%d_%d" % [d, k], pai)
			dedos["%d_%d" % [d, k]] = o
			o.position = [[Vector3(-2.05, 0, 6.1), Vector3(0, 0, 2.9), Vector3(0, 0, 2.0)], [Vector3(-.68, 0, 6.4), Vector3(0, 0, 3.2), Vector3(0, 0, 2.2)], [Vector3(.69, 0, 6.2), Vector3(0, 0, 3.0), Vector3(0, 0, 2.1)], [Vector3(2.0, 0, 5.75), Vector3(0, 0, 2.4), Vector3(0, 0, 1.6)], [Vector3(-2.3, -.9, 2.9), Vector3(0, 0, 2.6), Vector3(0, 0, 2.2)]][d][k]
			pai = o
	povo()
	ensaio()

const PLANOS := [0.0, 1.15, 2.0, 3.1, 4.05, 5.0, 6.15, 99.0]
var oculto: Array[Dictionary] = []

func ensaio() -> void:
	# quem chegaria perto demais da lente fica fora do plano INTEIRO: nada some nem aparece no meio do plano
	var res: Array[Dictionary] = []
	for i in PLANOS.size() - 1:
		var f := {}
		for s in 14:
			pose(lerpf(PLANOS[i], minf(PLANOS[i + 1], 10.0) - .02, s / 13.0))
			var q = cam.position
			var fr = -cam.basis.z
			var lista = []
			for n in npc: lista.append([n.b.raiz, 5.5 if i == 5 else 2.3, .9])
			for k in soltos: lista.append([k.o, 1.6, 0.0])
			for k in carros: lista.append([k.o, 4.6, .8])
			for x in lista:
				var v = x[0].position + Vector3(0, x[2], 0) - q
				if v.length() < x[1] and v.normalized().dot(fr) > .55:
					f[x[0]] = true
		res.append(f)
	oculto = res

func povo() -> void:
	var nomes = ["DONA", "CHEF", "MENINA", "CACHOS", "FEIRA", "ENTREGA", "AVO"]
	var acoes = ["varrer", "acenar", "conversar", "bandeja", "sombrinha", "conversar", "andar"]
	for i in 88:
		var b = Boneco.new(moldes, nomes[i % 7], i * 1.37)
		add_child(b.raiz)
		var rua = i % 5 < 3 or i >= 66
		var lado = -1.0 if i % 2 else 1.0
		var z = (-22.0 + i * .98 if i < 66 else 1.0 + (i - 66) * .95) + rng.randf_range(-.6, .6)
		var x = rng.randf_range(.9, 3.0) * lado if rua else rng.randf_range(4.4, 6.6) * lado
		var ac: String = acoes[i % 7] if not rua else ["andar", "acenar", "bandeja"][i % 3]
		var n = {"b": b, "x": x, "z": z, "rua": rua, "lado": lado, "ac": ac, "v": rng.randf_range(5.2, 7.6), "foge": rng.randf_range(4.9, 6.9) * lado, "giro": rng.randf_range(-1.2, 1.2) - lado * 1.0, "salta": rua and i % 4 == 0, "br": ["corre", "cabeca", "corre", "panico"][i % 4], "fim": ["apontar", "cabeca", "pular", "apontar"][i % 4], "e": rng.randf_range(.9, 1.06) * (.78 if nomes[i % 7] in ["MENINA", "CACHOS"] else 1.0)}
		n.ta = tempo_de(z - rng.randf_range(8, 13))
		var it: String = {"varrer": "vassoura", "bandeja": "bandeja", "sombrinha": "sombrinha"}.get(ac, "")
		if it != "":
			var o = peca(it, b.p.maoD)
			o.position = {"vassoura": Vector3(0, -.62, .06), "bandeja": Vector3(.2, -.02, .16), "sombrinha": Vector3(0, -.05, .05)}[it]
			o.rotation = {"vassoura": Vector3(1.1, 0, 0), "bandeja": Vector3(1.6, 0, 0), "sombrinha": Vector3(2.5, 0, 0)}[it]
			n.item = o
		b.raiz.scale = Vector3.ONE * n.e
		npc.append(n)
	for i in 6:
		carros.append({"o": peca("carro%d" % (i % 4)), "x": 2.0 if i % 2 else -2.1, "z": [-3.0, 9.0, 21.0, 40.0, -34.0, 52.0][i], "v": [0.0, 2.0, 0.0, -3.0, 0.0, 0.0][i], "g": 0.0 if i % 2 else PI})
	for i in 40:
		var tipo = "acucar" if i % 5 < 3 else "tomate"
		var zz: float = [-9.0, 4.0, 12.5, 16.0, 24.0][i % 5]
		soltos.append({"o": peca(tipo), "p": Vector3((1.0 if i % 5 % 2 else -1.0) * rng.randf_range(1.5, 3.2), .27 + .42 * (i % 3), zz + rng.randf_range(-.7, .7)), "v": Vector3(rng.randf_range(-6, 6), rng.randf_range(5, 12), rng.randf_range(4, 13)), "g": Vector3(rng.randf_range(-9, 9), rng.randf_range(-9, 9), rng.randf_range(-9, 9)), "t": tempo_de(zz - R)})
	var po := StandardMaterial3D.new()                                      # poeira translucida, da cor da rua
	po.albedo_color = Color(.66, .62, .56, .09); po.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; po.roughness = 1.0
	for i in 60:
		var o = peca("poeira")
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		o.material_override = po
		pos.append({"o": o, "s": rng.randf(), "x": rng.randf_range(-1, 1), "h": rng.randf()})

# ---------- tempo da acao
func pao_z(t: float) -> float:
	return -24.0 + 9.4 * minf(t, 4.7) + 9.4 * .32 * (1 - exp(-maxf(0, t - 4.7) / .32))
func tempo_de(z: float) -> float:
	return (z + 24.0) / 9.4
func tel_z(t: float) -> float:
	return pao_z(t) + lerpf(6.2, 4.2, smoothstep(0, 4.4, t))
func subida(t: float) -> float:
	return smoothstep(5.85, 9.6, t)
func pao_pos(t: float) -> Vector3:
	var z = pao_z(t)
	var q = absf(sin(z * .42)) * .55 * (1 - smoothstep(4.4, 5.0, t))
	var c = Vector3(.35 * sin(z * .22), R * .94 + q, z)
	var u = subida(t)
	var h = smoothstep(6.9, 9.6, t)
	return Vector3(lerpf(c.x, 20, h), lerpf(c.y, 34, smoothstep(5.85, 8.9, t)), lerpf(c.z, -17, h))

func pose(t: float) -> void:
	var c = pao_pos(t)
	pao.position = c
	pao.rotation = Vector3(pao_z(t) / R, .2 * sin(t), 0)
	fazer_mao(t, c)
	fazer_tel(t, c)
	fazer_gigante(t, c)
	for n in npc:
		fazer_npc(n, t, c)
	for k in carros:
		var th = tempo_de(k.z - R - 1.6)
		var o: Node3D = k.o
		var u = t - th
		if u < 0 or k.v < 0:
			o.position = Vector3(k.x, .06, k.z + k.v * t)
			o.rotation = Vector3(0, k.g, 0)
		else:
			var s = signf(k.x)
			var ar = minf(u, 1.35)
			o.position = Vector3(k.x + s * 3.1 * ar, .06 + maxf(0, 8.6 * ar - 6.4 * ar * ar), k.z + k.v * th + 3.5 * ar)
			o.rotation = Vector3(-ar * 4.65, k.g + s * ar * .9, 0)
	for k in soltos:
		var u: float = t - k.t
		var o: Node3D = k.o
		if u < 0:
			o.position = k.p; o.rotation = Vector3.ZERO
			continue
		var pp: Vector3 = k.p
		var v: Vector3 = k.v
		for i in 4:                                                       # quica ate parar
			var q = (v.y + sqrt(v.y * v.y + 2 * 20 * maxf(0, pp.y - .3))) / 20
			if u <= q or i == 3:
				u = minf(u, q)
				pp += v * u + Vector3(0, -10 * u * u, 0)
				break
			pp += v * q + Vector3(0, -10 * q * q, 0)
			u -= q
			v = Vector3(v.x * .5, (20 * q - v.y) * .42, v.z * .5)
		pp.y = maxf(pp.y, .3)
		o.position = pp
		o.rotation = k.g * minf(t - k.t, 1.6)
	poeira(t, c)
	camera(t, c)
	limpar_lente(t)

func limpar_lente(t: float) -> void:
	# ninguem tapa a camera; rosto e sombra de quem esta longe nao gastam desenho
	var q = cam.position
	var fora: Dictionary = {}
	for i in oculto.size():
		if t >= PLANOS[i] - .001 and t < PLANOS[i + 1] - .001:
			fora = oculto[i]
	for n in npc:
		var d = (n.b.raiz.position + Vector3(0, .9, 0)).distance_to(q)
		n.b.raiz.visible = not fora.has(n.b.raiz) and d < 175
		var longe = d > 30
		if n.get("longe") != longe:
			n.longe = longe
			for k in n.b.p:
				if k in ["olhos", "iris", "sobrE", "sobrD", "peE", "peD"]: continue
				n.b.p[k].cast_shadow = 0 if longe or k in ["bocaA", "bocaS", "maoE", "maoD"] else 1
		for k in ["iris", "sobrE", "sobrD"]:
			n.b.p[k].visible = d < 34
	for k in soltos:
		k.o.visible = not fora.has(k.o)
	for k in carros:
		k.o.visible = not fora.has(k.o)

func poeira(t: float, c: Vector3) -> void:
	for i in pos.size():
		var k = pos[i]
		var o: Node3D = k.o
		var vida = .55
		var n = floorf((t + k.s * vida) / vida)
		var u = fposmod(t + k.s * vida, vida) / vida
		var nas = n * vida - k.s * vida
		var x: float = fposmod(sin(n * 12.9 + i * 78.2) * 43758.5, 1.0) * 2 - 1
		if t < 5.0:
			o.position = Vector3(x * 2.0 + pao_pos(maxf(nas, 0)).x, .15 + u * (.5 + k.h), pao_z(maxf(nas, 0)) - 1.2 - u)
			o.scale = Vector3.ONE * (.12 + .42 * u * (1 - u) * 4 * (.4 + k.h * .5))
			o.visible = true
		else:                                                             # aro de poeira do pouso da mao
			var w = clampf((t - 5.3) / .9, 0, 1)
			var g = i * TAU / pos.size()
			o.visible = w > 0 and w < 1
			o.position = Vector3(cos(g), 0, sin(g)) * (2.5 + 6 * sqrt(w) * (.7 + .5 * k.h)) + Vector3(c.x, .3 + w * 1.1 * k.h, pao_z(9))
			if t > 6.2: o.visible = false
			o.scale = Vector3.ONE * (.36 * sin(PI * w) * (.5 + k.h))

func fazer_tel(t: float, c: Vector3) -> void:
	tel.zerar()
	var z = tel_z(t)
	var g = smoothstep(5.05, 5.45, t)
	if t < 5.05:
		var f = z / .92
		tel.correr(f, 1.12, "corre")
		tel.raiz.position = Vector3(.55 * sin(t * 2.1), .06, z)
		tel.raiz.rotation = Vector3(0, .25 * cos(t * 2.1), 0)
		if t > 1.25 and t < 1.95:                                          # olha para tras
			tel.p.cabeca.rotation.y = -1.0 * sin((t - 1.25) / .7 * PI); tel.p.torso.rotation.y -= .35 * sin((t - 1.25) / .7 * PI)
		if t > 4.25:                                                       # a sombra chega: olha para cima
			tel.p.cabeca.rotation.x = -.55 * smoothstep(4.25, 4.5, t)
		tel.rosto("grito" if fmod(t, 1.3) > .45 or t > 4.2 else "forca", t, Vector2(0, .8 if t > 4.2 else 0.0))
	else:                                                                  # salta, agarra o pao e fica pendurado
		var b = Vector3(.55 * sin(5.05 * 2.1), .06, tel_z(5.05))
		var baixo = 1 - smoothstep(3.3, 5.4, c.y)                          # com o pao no chao, Tel fica na frente dele, nunca embaixo
		var hg = Vector3(c.x - 1.05, maxf(c.y - 3.04, .12), c.z + 1.35 + 1.35 * baixo)
		var bal = .30 * sin((t - 5.4) * 5.0) * exp(-maxf(0, t - 5.4) * .16)
		tel.raiz.position = b.lerp(hg, g) + Vector3(0, sin(g * PI) * .9, 0)
		tel.pendurado(t)
		tel.raiz.rotation = Vector3(bal, lerpf(0, -1.15, smoothstep(5.6, 6.8, t)), bal * .8)
		tel.raiz.position += tel.raiz.basis * Vector3(0, -1.55, 0) + Vector3(0, 1.55, 0) if g >= 1 else Vector3.ZERO
		tel.rosto("grito" if fmod(t, 1.5) < 1.05 else "susto", t, Vector2(0, -.7))

func fazer_mao(t: float, c: Vector3) -> void:
	# a mao vem do lado do padeiro (+X), dedos para -X; fecha em volta do pao
	var fecha = smoothstep(5.28, 5.62, t)
	var desce = smoothstep(4.0, 5.32, t)
	var alvo = c if t > 5.0 else Vector3(pao_pos(5.3).x, pao_pos(5.3).y, pao_pos(5.3).z)
	var bas = Basis.from_euler(Vector3(lerpf(.62, .02, smoothstep(7.2, 9.2, t)), -PI / 2 - .35 * smoothstep(7.2, 9.2, t), 0))
	var local = Vector3(0, -3.75, 6.3)
	mao.basis = bas
	mao.position = alvo - bas * local + Vector3(22, 46, 0) * pow(1 - desce, 1.15)
	mao.visible = t > 3.4
	for d in 4:
		dedos["%d_0" % d].rotation = Vector3(lerpf(-.15, .60, fecha) + .05 * d, (d - 1.5) * -.11 * (1 - fecha * .6), 0)
		dedos["%d_1" % d].rotation = Vector3(lerpf(.25, .80, fecha), 0, 0)
		dedos["%d_2" % d].rotation = Vector3(lerpf(.15, .62, fecha), 0, 0)
	dedos["4_0"].rotation = Vector3(lerpf(.55, 1.0, fecha), lerpf(-.95, .10, fecha), 0)
	dedos["4_1"].rotation = Vector3(lerpf(.1, .35, fecha), lerpf(0, .25, fecha), 0)
	dedos["4_2"].rotation = Vector3(lerpf(.1, .45, fecha), 0, 0)

func fazer_gigante(t: float, c: Vector3) -> void:
	gigante.zerar(); gigante.parado(t)
	gigante.raiz.position = Vector3(66, -62, 8)
	gigante.raiz.rotation.y = -PI / 2
	gigante.raiz.visible = t > 3.4
	gigante.p.torso.rotation = Vector3(.10, 0, 0)
	gigante.p.cabeca.rotation = Vector3(.16 + .03 * sin(t * 2), .05 * sin(t * 1.4), .04 * sin(t * 1.7))
	gigante.rosto("riso" if t > 8.3 else "calmo", t, Vector2(-.3, -.7))
	gigante.r("uarmE", -.55, 0, .30); gigante.r("farmE", -1.15, 0, -.25)
	# braco direito: do ombro ate o cotovelo da mao de verdade
	var o: Node3D = gigante.p.uarmD
	var alvo = mao.transform * Vector3(0, 0, -20)
	var loc: Vector3 = (gigante.p.torso.global_transform.affine_inverse() * alvo) - o.position
	var L = loc.length()
	o.quaternion = Quaternion(Vector3(0, -1, 0), loc.normalized())
	o.scale = Vector3(1, clampf(L / .26, .6, 2.6), 1)

func fazer_npc(n: Dictionary, t: float, c: Vector3) -> void:
	var b: Boneco = n.b
	var u: float = t - n.ta
	b.zerar()
	var x: float = n.x
	var z: float = n.z
	var gi: float = n.giro
	if u < 0:
		if n.ac == "andar":
			var s: float = 1.3 * t
			b.andar(s / .42 + n.b.sem); z += s * (1 if n.lado > 0 else -1); gi = 0.0 if n.lado > 0 else PI
		else:
			b.agir(n.ac, t)
		b.rosto("feliz", t)
	else:
		if n.ac == "andar":
			z += 1.3 * n.ta * (1 if n.lado > 0 else -1)
		var corre: float = 1.5 if n.rua else 1.9
		var w = minf(u, corre)
		var pg = smoothstep(0.0, 1.0, w / corre)
		if n.salta and w > .55:                                            # mergulha para a calcada
			var m = clampf((w - .55) / .75, 0, 1)
			var zz: float = z + n.v * (.55 + .5 * m)
			b.mergulhar(m)
			b.raiz.position = Vector3(lerpf(x, n.foge, m), .06, zz)
			b.raiz.rotation.y = n.lado * 1.2
			b.rosto("grito", t)
		else:
			if u < corre:
				b.correr((z + n.v * w) / .62 + n.b.sem, 1.0, n.br)
				gi = n.lado * .75 * sin(PI * pg) if n.rua else .25 * sin(t * 3 + n.b.sem)
				b.rosto("grito" if int(n.b.sem * 3) % 2 else "susto", t)
			else:
				b.agir(n.fim, t)
				var dir = Vector2(c.x - n.foge, c.z - (z + n.v * w))
				gi = atan2(dir.x, dir.y)
				b.rosto("susto", t, Vector2(0, .9))
			b.raiz.position = Vector3(lerpf(x, n.foge, pg), .06 if n.rua and pg < .5 else .2, z + n.v * w)
			b.raiz.rotation.y = gi
		if n.has("item"): n.item.visible = u < .25
		return
	b.raiz.position = Vector3(x, .06 if n.rua else .2, z)
	b.raiz.rotation.y = gi
	if n.has("item"): n.item.visible = true

func treme(t: float, f: float) -> Vector3:
	return Vector3(sin(t * 61), sin(t * 73 + 1), sin(t * 67 + 2)) * f

func camera(t: float, c: Vector3) -> void:
	var k = tel.raiz.position
	if t < 1.15:                                                           # A frente, baixo, recuando
		mirar(Vector3(1.0 - .5 * t, .62 + .25 * t, tel_z(t) + 3.5) + treme(t, .012), Vector3(k.x * .5, 1.55, tel_z(t) - 1.0), 66, 45, Vector2(30, 130), .35, .04)
	elif t < 2.0:                                                          # B de lado, colado no rosto, pao crescendo atras
		mirar(Vector3(-2.3, 1.45, tel_z(t) + 2.2) + treme(t, .012), Vector3(k.x + .1, 1.5, tel_z(t) - .75), 66, 45, Vector2(30, 130), .35, -.05)
	elif t < 3.1:                                                          # C do alto, a rua inteira foge
		var u = (t - 2.0) / 1.1
		mirar(Vector3(-3.2 + 2 * u, 10.5 - 2.5 * u, pao_z(t) + 18.5), Vector3(0, .8, pao_z(t) + 5.0), 56, 60, Vector2(40, 150), .35)
	elif t < 4.05:                                                         # D parado na calcada: o povo pula e o pao passa
		var u = (t - 3.1) / .95
		mirar(Vector3(-3.7 + .3 * u, 1.05, 19.8), Vector3(1.0 + .7 * u, 1.55, 8.5 + 1.5 * u), 62, 45, Vector2(30, 130), .35, .03)
	elif t < 5.0:                                                          # E de baixo: a sombra e a mao descendo
		mirar(Vector3(-1.5, .45, tel_z(t) + 3.3) + treme(t, .015), Vector3(1.6, 3.1 + 1.0 * (t - 4.05), tel_z(t) - 2.0), 72, 60, Vector2(60, 260), .3, .03)
	elif t < 6.15:                                                         # F aberto: a mao fecha
		var u = (t - 5.0) / 1.15
		mirar(Vector3(-2.4 + .8 * u, 1.5 + .6 * u, pao_z(9) + 13.2) + treme(t, .10 * exp(-absf(t - 5.4) * 5)), Vector3(1.6, 4.2 + 1.2 * u, pao_z(9)), 62, 60, Vector2(60, 260), .3)
	else:                                                                  # G e H: sobe com o Tel e recua ate caber a padaria inteira
		var u = smoothstep(7.35, 9.55, t)
		u = pow(u, 1.5)
		var perto = k + Vector3(0, 1.0, 0) + Vector3(-1.7 - .4 * (t - 6.15), .55, 2.9 + .3 * (t - 6.15))
		var longe = Vector3(-96, 47, 14) + Vector3(6, -1, 0) * smoothstep(9.2, 10, t)
		var de = perto.lerp(longe, u)
		var para = (k + Vector3(.25, .55, -.3)).lerp(Vector3(20, 18, -1), minf(1, u * 1.35))
		mirar(de, para, lerpf(62, 56, u), lerpf(60, 300, u), Vector2(lerpf(50, 150, u), 420), .32)
