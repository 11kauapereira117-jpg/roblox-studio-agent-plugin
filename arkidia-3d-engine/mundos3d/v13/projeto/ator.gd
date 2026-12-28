extends "res://atos2.gd"
# ATOR V1.3 (so mudou andar, correr e apoiar o pe; poses, rosto e contato iguais a V1.2). ATOR V1.2: corpo que dobra + movimento com antecipacao, mola e atraso das pontas + pes presos no chao + rosto continuo.
# Tudo e funcao do tempo: qualquer quadro pode ser desenhado sozinho (os blocos em paralelo continuam valendo).
# Uso:  x.caminho([[0, p0], [2, p1]])  x.faz([[0,"solto"],[2,"susto",.22]])  x.sente([[0,"feliz"],[2,"susto",.1]])  x.olha([[0,null],[2,ponto]])
#       x.pula([[t, dur, altura]])  x.toca([[t0, t1, "D", ponto]])  x.vira([[t, giro]])  e em cada quadro  x.viver(t)
const JT := ["torso", "cabeca", "uarmE", "uarmD", "farmE", "farmD", "maoE", "maoD", "coxaE", "coxaD", "canelaE", "canelaD", "peE", "peD"]
const ATRASO := {"torso": 0.0, "cabeca": .045, "uarmE": .02, "uarmD": .035, "farmE": .055, "farmD": .07, "maoE": .09, "maoD": .105}
const PASSO := .02
var esq := Skeleton3D.new()
var ossos := []
var liga: Array[Transform3D] = []
var malhas := []
var pele: ShaderMaterial
var manchas := []
var k_faz := [[0.0, "solto", .3]]
var k_sente := [[0.0, "feliz", .2]]
var k_olha := [[0.0, null]]
var k_vira := []
var k_pula := []
var k_toca := []
var cam_keys := []
var trilho := {}                                                           # posicao, giro, velocidade e fase da passada a 50 por segundo
var pisadas := {"E": [], "D": []}                                          # [chega, sai, ponto, giro]
var ombros := 0.0
var e_corpo := 1.0
var ate := 0.0

static func moldes_de(ix: Dictionary, n: String) -> Dictionary:            # a V1.1 so le malha e posicao: entrega juntas vazias
	var m := {}
	for k: String in PAI:
		var o := MeshInstance3D.new()
		var q: Array = ix.junta.get(k, ix.junta.cabeca)
		o.position = Vector3(q[0], q[1], q[2])
		m[n + "__" + k] = o
	return m

func _init(ix: Dictionary, n: String, sup: Array, mats: Dictionary, semente := 0.0) -> void:
	super(moldes_de(ix, n), n, semente)
	ossos = ix.ossos
	for l in ["E", "D"]:                                                   # pose em A: a mesma do corpo.py
		p["uarm" + l].rotation.z = deg_to_rad(ix.ab) * (1 if l == "E" else -1)
		p["coxa" + l].rotation.z = deg_to_rad(ix.ap) * (1 if l == "E" else -1)
	var g := globais()
	var pele_ := Skin.new()
	for i in ossos.size():
		esq.add_bone(ossos[i]); pele_.add_bind(i, g[i].affine_inverse())
	raiz.add_child(esq)
	for s in sup:
		var o := MeshInstance3D.new()
		o.mesh = s[0]; o.skin = pele_; o.material_override = s[1] if s[1] is Material else mats[s[1]]
		if s[2] == "rosto":
			pele = o.material_override.duplicate(); o.material_override = pele; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		esq.add_child(o); o.skeleton = NodePath(".."); malhas.append(o)
	zerar()

# ---------- ossos: as juntas de sempre + ossos do meio (dobra macia em cintura, ombro, cotovelo, quadril e joelho)
func globais() -> Array[Transform3D]:
	var r: Array[Transform3D] = []
	var q := quadril.transform
	var t: Transform3D = q * p.torso.transform
	var cab: Transform3D = t * p.cabeca.transform
	r.append(q); r.append(meio(q, p.torso.transform)); r.append(t); r.append(meio(t, p.cabeca.transform)); r.append(cab)
	for l in ["E", "D"]:
		var u: Transform3D = t * p["uarm" + l].transform
		var f: Transform3D = u * p["farm" + l].transform
		var x: Transform3D = q * p["coxa" + l].transform
		var c: Transform3D = x * p["canela" + l].transform
		r.append(meio(t, p["uarm" + l].transform)); r.append(u); r.append(meio(u, p["farm" + l].transform)); r.append(f); r.append(f * p["mao" + l].transform)
		r.append(meio(q, p["coxa" + l].transform)); r.append(x); r.append(meio(x, p["canela" + l].transform)); r.append(c); r.append(c * p["pe" + l].transform)
	return r
func meio(pai: Transform3D, f: Transform3D) -> Transform3D:
	return pai * Transform3D(Basis(Quaternion.IDENTITY.slerp(f.basis.get_rotation_quaternion(), .5)), f.origin)
func vestir(resp := 0.0) -> void:
	var g := globais()
	for i in ossos.size():
		esq.set_bone_pose_position(i, g[i].origin); esq.set_bone_pose_rotation(i, g[i].basis.get_rotation_quaternion())
		esq.set_bone_pose_scale(i, Vector3(1 + resp * .5, 1, 1 + resp) if ossos[i] == "torso" else Vector3.ONE)

# ---------- curvas
func mola(x: float, dur: float) -> float:                                  # antes: recua um pouco; depois: chega, passa e assenta
	if x <= -.10: return 0.0
	if x < 0: return -.07 * sin(PI * (x + .10) / .10)
	var z := .62; var w := 4.2 / maxf(dur, .03); var d := w * sqrt(1 - z * z)
	return 1.0 - exp(-z * w * x) * (cos(d * x) + z * w / d * sin(d * x))
func macio(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)
func impulso(x: float, dur: float) -> float:                               # sobe rapido, cai com um balancinho
	return 0.0 if x < 0 else exp(-3.2 * x / dur) * sin(minf(x / dur, 3.0) * PI)

# ---------- caminho
func caminho(k: Array) -> void: cam_keys = k
func vira(k: Array) -> void: k_vira = k
func faz(k: Array) -> void: k_faz = k
func sente(k: Array) -> void: k_sente = k
func olha(k: Array) -> void: k_olha = k
func pula(k: Array) -> void: k_pula = k
func toca(k: Array) -> void: k_toca = k
func lugar(t: float) -> Vector3:
	if cam_keys.is_empty(): return Vector3.ZERO
	if t <= cam_keys[0][0]: return cam_keys[0][1]
	for i in range(1, cam_keys.size()):
		if t < cam_keys[i][0]:
			var a: Array = cam_keys[i - 1]; var b: Array = cam_keys[i]; var u: float = (t - a[0]) / (b[0] - a[0])
			var m: String = b[2] if b.size() > 2 else "liso"                # "reto" emenda velocidades; "sai" e "chega" so amaciam uma ponta
			u = u if m == "reto" else (u * u * (1.6 - .6 * u) if m == "sai" else (1 - (1 - u) * (1 - u) * (1.6 - .6 * (1 - u)) if m == "chega" else u * u * (3 - 2 * u)))
			return (a[1] as Vector3).lerp(b[1], u)
	return cam_keys[-1][1]
func pronto(fim: float, escala := 1.0) -> void:                            # calcula a passada inteira uma vez
	ate = fim
	e_corpo = escala
	var n := int(fim / PASSO) + 30
	var P := []; var G := []; var W := []; var F := []; var f := 0.0
	var g := 0.0
	for i in n:
		var t := i * PASSO; var a := lugar(t); var v := (lugar(t + .03) - lugar(t - .03)) / .06; var y := v.y; v.y = 0
		var alvo := g
		if v.length() > .12: alvo = atan2(v.x, v.z)
		for q in k_vira:
			if t >= q[0] and (q.size() < 3 or t < q[2]): alvo = q[1]
		if i == 0: g = alvo
		else: g = lerp_angle(g, alvo, 1 - exp(-PASSO / .075))
		P.append(a); G.append(g); var s := v.length() / escala; W.append(s)
		if s > .12: f += s * PASSO / (2 * passada(s))
		F.append(f)
	trilho = {"p": P, "g": G, "v": W, "f": F}
	for l: String in ["E", "D"]:
		var L := []; var fora := .098 * (1 if l == "E" else -1); var of := 0.0 if l == "E" else .5
		var i := 0; var ini := -9.0; var pt: Vector3 = chao_de(0, fora); var gg: float = G[0]
		while i < n:
			if W[i] > .12:                                                  # andando: apoia quando a fase manda
				var fase: float = F[i] + of; var ap := apoio(W[i]); var k := floorf(fase)
				if fase - k > ap or L.is_empty() and i == 0:
					L.append([ini, i * PASSO, pt, gg]); var j := i
					while j < n - 1 and F[j] + of < k + 1 and (W[j] > .12): j += 1
					var m := j
					while m < n - 1 and F[m] + of < k + 1 + ap * .5 and W[m] > .12: m += 1
					if j - i < 6: j = mini(i + 9, n - 1)
					ini = j * PASSO; pt = chao_de(mini(maxi(m, j), n - 1), fora); gg = G[mini(m, n - 1)]; i = j + 1; continue
			else:                                                           # parado: se o pe ficou longe do lugar, da um passinho
				var c := chao_de(i, fora)
				if c.distance_to(pt) > .085 * escala or absf(angle_difference(gg, G[i])) > .45:
					var sai := i if l == "E" else i + 7
					if sai < n:
						L.append([ini, sai * PASSO, pt, gg]); var j := mini(sai + 9, n - 1); ini = j * PASSO; pt = chao_de(j, fora); gg = G[j]; i = j + 1; continue
			i += 1
		L.append([ini, 999.0, pt, gg]); pisadas[l] = L
func passada(v: float) -> float: return clampf(.30 + .17 * v, .30, 1.0)
func apoio(v: float) -> float: return clampf(.70 - .105 * v, .34, .64)
func chao_de(i: int, fora: float) -> Vector3:
	return trilho.p[i] + Basis(Vector3.UP, trilho.g[i]) * Vector3(fora, 0, .0) * e_corpo
func no(c: String, t: float) -> Variant:
	var x := clampf(t / PASSO, 0, trilho.p.size() - 1.001); var i := int(x)
	if c == "g": return lerp_angle(trilho.g[i], trilho.g[i + 1], x - i)
	return lerp(trilho[c][i], trilho[c][i + 1], x - i)
func altura(t: float) -> Array:                                            # [subida do corpo, agachamento]
	var y := 0.0; var a := 0.0
	for q in k_pula:
		var x: float = t - q[0]; var d: float = q[1]
		if x > -.16 and x < 0: a += .10 * sin(PI * minf(1, (x + .16) / .20))
		elif x >= 0 and x < d: y += q[2] * 4 * (x / d) * (1 - x / d)
		elif x >= d and x < d + .45: a += .13 * exp(-(x - d) * 9) * sin(minf(PI, (x - d) * 22 + .5)) * (1 + q[2])
	return [y, a]
func pe(l: String, t: float) -> Array:                                     # [ponto do tornozelo no mundo, giro, dobra da sola, apoiado]. Pisa de calcanhar, rola e empurra com a ponta
	var L: Array = pisadas[l]
	for i in L.size():
		var cor_ := macio(1.7, 3.0, no("v", t)); var anda := macio(.15, .7, no("v", t))
		if t < L[i][1]:
			var d := 0.0
			if i > 0: d -= .34 * anda * (1 - .75 * cor_) * (1 - macio(0, .09, t - L[i][0]))                     # calcanhar primeiro (correndo, pe quase chapado)
			if i + 1 < L.size(): d += .62 * macio(L[i][1] - lerpf(.17, .08, cor_), L[i][1], t) * macio(.15, .7, no("v", L[i][1]))    # calcanhar sobe antes de o pe sair
			return [L[i][2], L[i][3], d, true]
		if i + 1 < L.size() and t < L[i + 1][0]:
			var u: float = (t - L[i][1]) / maxf(.02, L[i + 1][0] - L[i][1]); var s := u * u * (3 - 2 * u); var a: Vector3 = L[i][2]; var b: Vector3 = L[i + 1][2]; var ks := macio(.15, .7, no("v", L[i][1])); var kc := macio(.15, .7, no("v", L[i + 1][0]))
			var alto := clampf(.045 + a.distance_to(b) * (.055 + .165 * cor_), .05, .42) * e_corpo
			var sobe := sin(PI * pow(u, .72)) * (1 - .35 * macio(.55, 1, u))
			var d := lerpf(.62 * ks, .62 * ks + .45 + .55 * cor_, macio(0, .28, u)) * (1 - macio(.24, .68, u)) - .34 * kc * (1 - .75 * cor_) * macio(.62, .95, u)
			return [a.lerp(b, s) + Vector3(0, alto * sobe, 0), lerp_angle(L[i][3], L[i + 1][3], s), d, false]
	return [L[-1][2], L[-1][3], 0.0, true]
func sons_de_passo() -> Array:                                             # [segundo, forca, x, z]: a trilha usa direto
	var r := []
	for l in pisadas:
		for i in range(1, pisadas[l].size()):
			var q: Array = pisadas[l][i]; r.append([q[0], clampf(.25 + no("v", q[0]) * .16, .25, .9), q[2].x, q[2].z])
	for q in k_pula: r.append([q[0] + q[1], 1.0, lugar(q[0]).x, lugar(q[0]).z])
	return r

# ---------- poses de cima (bracos, tronco, cabeca); as pernas seguem os pes
func guarda() -> Dictionary:
	var d := {"y": quadril.position.y, "hq": quadril.quaternion, "hx": quadril.position.x, "hz": quadril.position.z, "om": ombros}
	for k: String in JT: d[k] = p[k].quaternion
	return d
func pose_de(q: String, t: float, t0: float) -> Dictionary:
	ombros = 0.0
	if q == "solto": andando(t)
	elif not gesto(q, t, t - t0): ato(q, t)
	return guarda()
func andando(t: float) -> void:                                            # quadril leva, tronco responde contrario, braco chega por ultimo e o antebraco balanca solto
	zerar()
	var v: float = no("v", t); var f: float = no("f", t) * TAU; var m := macio(.1, .8, v); var c := macio(1.7, 3.0, v)
	var a: float = (no("v", t + .10) - no("v", t - .10)) / .20                 # acelerar joga o corpo para a frente, frear joga para tras
	var gira := clampf(angle_difference(no("g", t - .08), no("g", t + .08)) / .16, -4, 4) * m
	var r1 := sin(t * 1.9 + sem); var r2 := sin(t * 1.15 + sem * 2.1); var par := 1 - m
	var s := cos(f - .35); var st := cos(f - .75); var sa := cos(f - .95); var sf_ := cos(f - 1.45)      # +1: perna E na frente; cada parte atrasa mais que a anterior
	var peso := sin(f + .15)                                                 # corpo passa por cima da perna que apoia
	quadril.rotation = Vector3(.05 * c, -(.20 + .06 * c) * s * m, .085 * peso * m * (1 - .45 * c) + .045 * r2 * par)
	quadril.position.x = (.034 - .016 * c) * peso * m + .034 * r2 * par
	r("torso", .045 * m + .25 * c + clampf(a * .050, -.26, .30) + .035 * m * cos(2 * f - .6) + .016 * r1 * par, (.34 + .16 * c) * st * m + .04 * r2 * par, -(.075 - .02 * c) * peso * m - .055 * r2 * par - .045 * gira)
	r("cabeca", -.03 * m - .17 * c - clampf(a * .03, -.14, .16) - .045 * m * cos(2 * f - 1.3), -(.17 + .10 * c) * st * m, .035 * peso * m + .03 * r2 * par + .035 * gira)
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0; var b := sa * g; var bf := sf_ * g
		r("uarm" + l, (.12 * c + b * (.62 + .48 * c) - .06 * (1 - c)) * m - .05 * par * (1 + r1), 0, g * (.12 + .09 * c + .02 * r1 * par) + .05 * peso * m)
		r("farm" + l, lerpf(-.24 - .06 * r1 * g, lerpf(-.38 - .46 * maxf(0, -bf) - .10 * bf, -1.50 - .42 * maxf(0, -bf) + .22 * maxf(0, bf), c), m), 0, -g * .16 * c)
		r("mao" + l, -.12 + .20 * bf * m, 0, g * .06)
	ombros = .012 * cos(2 * f - 1.0) * m
func gesto(q: String, t: float, u: float) -> bool:                         # acoes novas da V1.2. u = tempo desde que comecou
	var s := sin(t * 5.5 + sem); var r1 := sin(t * 2.3 + sem)
	match q:
		"espanto":                                                           # recua de corpo inteiro, maos abertas na frente
			andando(t); r("torso", -.30 - .05 * r1, .10, .05); r("cabeca", .10, -.08, -.06); quadril.position.z = -.05; ombros = .035
			r("uarmE", -1.10, 0, .75); r("farmE", -1.45, 0, .20); r("maoE", -.75, 0, .2); r("uarmD", -.85, 0, -.95); r("farmD", -1.65, 0, -.1); r("maoD", -.75, 0, -.2)
		"olha_cima":                                                         # encara algo enorme: tronco para tras, bracos esquecidos
			andando(t); r("torso", -.16 + .015 * r1, .05, 0); r("cabeca", -.16 + .02 * r1, 0, .03); ombros = -.01
			r("uarmE", .22, 0, .30); r("farmE", -.25); r("uarmD", .26, 0, -.24); r("farmD", -.18); r("maoE", .15); r("maoD", .15)
		"toca_aqui":                                                         # mao no alto esperando a palma
			andando(t); r("torso", -.06, .28, .10 + .02 * r1); r("cabeca", -.05, -.16, .02); r("uarmD", -2.40 + .05 * r1, 0, -.58); r("farmD", -.38 - .05 * r1, 0, .18); r("maoD", -.10); r("uarmE", .12, 0, .30); r("farmE", -.65)
		"bate_mao":                                                          # arma e bate: a mola do movimento da o estalo
			andando(t); r("torso", .10, .52, .06); r("cabeca", -.05, -.35, .05); r("uarmD", -1.95, 0, .12); r("farmD", -.30); r("maoD", -.2); r("uarmE", .55, 0, .35); r("farmE", -.9); ombros = .01
		"coca":                                                              # disfarca cocando a nuca
			andando(t); ombros = .045; r("torso", .10, .10, .10); r("cabeca", .20, -.30, .16 + .02 * r1); r("uarmD", -2.35, .25, -.62); r("farmD", -2.05 + .10 * sin(t * 13), 0, .55); r("maoD", -.3 + .30 * sin(t * 13)); r("uarmE", -.05, 0, .10); r("farmE", -.45, 0, -.25)
		"vergonha":                                                          # encolhe, maos juntas, olha para o chao
			andando(t); ombros = .055; r("torso", .20, -.10, -.04); r("cabeca", .30, .22 + .03 * r1, .08); dois(-.42, -.10, -1.05 + .04 * sin(t * 9), -.62); r("maoE", .2, 0, .2); r("maoD", .2, 0, -.2)
		"indignado":                                                         # maos na cintura, peito para frente, cabeca corta o ar
			andando(t); r("torso", .16 + .03 * s, .12 * sin(t * 3.1), 0); r("cabeca", -.10 + .06 * absf(sin(t * 7)), .16 * sin(t * 6.5), .06 * s); dois(.30, .78, -1.35, -1.05); r("maoE", .3, 0, -.6); r("maoD", .3, 0, .6)
		"que_isso":                                                          # palmas para cima, ombros la em cima
			andando(t); ombros = .06 + .008 * s; r("torso", -.05, .06 * s, .05); r("cabeca", .06, .10 * s, .16); dois(-.28, .52, -1.35, .95); r("maoE", .85, 0, .4); r("maoD", .85, 0, -.4)
		"medo":                                                              # encolhido, bracos fechados, tremendo
			andando(t); var z := .022 * sin(t * 52); ombros = .06; r("torso", .22 + z, z, 0); r("cabeca", .02 + z, .07 * sin(t * 4), z); dois(-.92 + z, -.12, -1.75, -.42); quadril.position.x += z * .25
		"gargalhada":                                                        # dobra de rir, mao na barriga
			andando(t); var h := absf(sin(t * 9.5)); r("torso", .30 - .22 * h, 0, .06 * s); r("cabeca", -.22 + .22 * h, .08 * s, .08); r("uarmD", -.55, 0, .10); r("farmD", -1.35, 0, 1.0); r("uarmE", -.30 - .25 * h, 0, .35); r("farmE", -.9); ombros = .03 * h
		"abraco":
			andando(t); r("torso", .10, 0, .04 * r1); r("cabeca", .05, .22, .12); r("uarmE", -1.30, 0, .30); r("farmE", -.75, 0, -.95); r("uarmD", -1.05, 0, -.30); r("farmD", -.85, 0, .95)
		"aponta":
			andando(t); r("torso", -.04, .30, 0); r("cabeca", -.05, -.18, 0); r("uarmD", -1.52 + .05 * s, 0, .05); r("farmD", -.06); r("maoD", 0); r("uarmE", .15, 0, .22); r("farmE", -.55)
		"come":                                                              # leva a mao a boca, mastiga
			andando(t); var c := macio(.1, .5, fposmod(t * .9 + sem, 1.0)) * (1 - macio(.7, .95, fposmod(t * .9 + sem, 1.0))); r("uarmE", -.75, 0, .05); r("farmE", -1.15, 0, -.45); r("uarmD", -.70 - .45 * c, 0, -.12); r("farmD", -1.25 - .85 * c, 0, .55 - .15 * c); r("cabeca", .10 - .06 * c, .05 * s, 0)
		"protege":                                                           # cobre a cabeca
			andando(t); ombros = .05; r("torso", .36, 0, .04 * s); r("cabeca", .30, .06 * s); dois(-2.45, .30, -1.75, -.55)
		"comemorar_leve":
			andando(t); r("torso", -.08, 0, .06 * s); r("cabeca", .02, .06 * s, .08); dois(-.75, -.02, -1.85, -.35); ombros = .03 + .01 * s
		"maoscabeca12":                                                      # corre com as maos na cabeca
			andando(t); ombros = .03; r("torso", .20, .10 * s, 0); r("cabeca", -.18, 0, .05 * s); dois(-2.35 + .06 * s, .62, -1.95, -.55)
		"esticar_abraco":
			andando(t); r("torso", .05, .05 * s, 0); r("cabeca", -.08, 0, .05 * s); dois(-1.45, .85, -.35, -.1)
		"ajeita":                                                            # tira a mao e arruma o cabelo, com toda a calma
			andando(t); r("torso", -.04, -.16, -.05); r("cabeca", -.06, -.10, -.14); r("uarmD", -2.15, .1, -.55); r("farmD", -1.95 + .12 * sin(t * 5), 0, .35); r("maoD", -.3); r("uarmE", -.75, 0, .05); r("farmE", -1.15, 0, -.45)
		"poupa":                                                             # braco cai devagar, sem graca
			andando(t); r("torso", .08, .06, .03); r("cabeca", .12, -.05, .05); r("uarmD", -.55, 0, -.20); r("farmD", -.75); ombros = .01
		_:
			return false
	return true

# ---------- rosto: 24 numeros; toda expressao vira outra sem corte
#           olho: abre cima baixo canto | iris: tam, pisca, x, y | sobr: yE angE yD angD | boca: larg abre curva torto | dentes onda redondo desce | rubor suor lagrima lingua
const CARAS := {
	"calmo": [1.0, .20, .02, 0, 1, 0, 0, 0, 0, .02, 0, .02, .70, 0, .20, .10, 0, 0, 0, 0, 0, 0, 0, 0],
	"feliz": [1.02, .10, .14, 0, 1, 0, 0, 0, .010, .06, .010, .06, 1.05, .30, .95, 0, 1, 0, 0, 0, 0, 0, 0, .3],
	"riso": [.95, .12, .42, 0, 1, 0, 0, 0, .018, .10, .018, .10, 1.22, .85, 1.1, 0, 1, 0, 0, 0, 0, 0, 0, 1],
	"gargalhada": [.95, .50, .52, .1, 1, 0, 0, 0, .026, .14, .026, .14, 1.30, 1.25, 1.1, 0, 1, 0, 0, .004, .15, 0, .4, 1],
	"susto": [1.28, -.10, -.06, 0, .72, 0, 0, 0, .046, .12, .046, .12, .62, .95, 0, 0, 0, 0, 1, -.006, 0, 0, 0, 0],
	"grito": [1.24, -.06, 0, 0, .74, 0, 0, 0, .036, .26, .036, .26, 1.15, 1.45, -.25, 0, .8, 0, .55, -.004, 0, 0, 0, 1],
	"medo": [1.18, .0, .10, -.16, .66, 0, 0, 0, .030, .36, .030, .36, 1.05, .34, -.35, 0, 1, .8, 0, 0, 0, 1, 0, 0],
	"vergonha": [.92, .30, .22, -.12, 1, 0, .6, -.6, .016, .30, .022, .26, .72, 0, .15, .45, 0, .7, 0, 0, .9, .8, 0, 0],
	"amarelo": [1.08, .06, .16, -.05, .86, 0, 0, 0, .030, .26, .024, .16, 1.22, .36, .55, .10, 1.6, .15, 0, 0, .25, .5, 0, 0],
	"indignado": [1.04, .30, .10, .30, .92, 0, 0, 0, -.020, -.34, .012, .10, .80, .55, -.7, .35, .6, 0, 0, 0, .2, 0, 0, .3],
	"bravo": [.98, .34, .16, .36, .95, 0, 0, 0, -.024, -.38, -.024, -.38, .92, .22, -.8, 0, 1.4, 0, 0, 0, .15, 0, 0, 0],
	"triste": [.98, .34, .06, -.32, 1, 0, 0, -.3, .012, .38, .012, .38, .72, 0, -.95, 0, 0, .1, 0, 0, 0, 0, .6, 0],
	"forca": [.80, .30, .46, .20, 1, 0, 0, 0, -.022, -.26, -.022, -.26, 1.12, .34, -.15, 0, 1.6, 0, 0, 0, .35, .6, 0, 0],
	"desconfia": [.96, .42, .34, .12, 1, 0, .7, 0, -.018, -.12, .030, .16, .62, 0, -.15, .55, 0, 0, 0, 0, 0, 0, 0, 0],
	"orgulho": [.92, .46, .16, 0, 1, 0, 0, 0, .020, .04, .020, .04, .85, 0, .85, .35, 0, 0, 0, 0, 0, 0, 0, 0],
	"dorme": [1.0, 1.0, .0, 0, 1, 1, 0, 0, -.004, .03, -.004, .03, .55, 0, .15, 0, 0, 0, 0, 0, 0, 0, 0, 0]}
func num(e: String, t: float) -> Array:
	var b: Array = CARAS[e.trim_prefix("fala_")] if CARAS.has(e.trim_prefix("fala_")) else CARAS.calmo
	if e.begins_with("fala"):                                               # boca de fala: abre, fecha e arredonda em ritmo de silaba
		b = b.duplicate(); var k := absf(sin(t * 14.3) * sin(t * 6.1 + 1)); b[13] = .10 + .85 * k; b[12] = .92 - .30 * absf(sin(t * 8.7 + 2)); b[18] = .35 * absf(sin(t * 5.3)); b[16] = .7; b[23] = .5; b[8] += .012 * sin(t * 5.1); b[10] += .012 * sin(t * 5.1)
	return b
func cara_em(t: float) -> void:
	var r := num(k_sente[0][1], t).duplicate()
	for i in range(1, k_sente.size()):
		var q: Array = k_sente[i]
		if t < q[0]: break
		var u := mola(t - q[0], q[2] if q.size() > 2 else .16); var b := num(q[1], t)
		for j in 24: r[j] = lerpf(r[j], b[j], u)
	var bl := fposmod(t + sem * 1.7, 3.1)                                    # pisca; as vezes pisca duas vezes
	var pis := maxf(1 - absf(bl - .07) / .075, 1 - absf(bl - .30) / .07 if fposmod(sem * 7 + floorf((t + sem * 1.7) / 3.1), 3.0) < 1 else 0.0)
	r[5] = maxf(r[5], clampf(pis * 1.4, 0, 1))
	var o := olhar_em(t + .07)                                               # o olho chega antes da cabeca
	r[6] += clampf(o.x * 1.5, -1, 1); r[7] += clampf(o.y * 1.6, -1, 1)
	r[6] += .10 * signf(sin(t * 1.7 + sem * 3)) * float(sin(t * .9 + sem) > .3)
	pintar(r)
func pintar(r: Array) -> void:
	if not pele: return
	for i in 6: pele.set_shader_parameter("f%d" % i, Vector4(r[i * 4], r[i * 4 + 1], r[i * 4 + 2], r[i * 4 + 3]))
func rosto(e: String, t: float, olhar := Vector2.ZERO) -> void:            # compatibilidade: cenas da V1.1 continuam funcionando
	if not pele: return
	var r := num({"triste": "triste"}.get(e, e), t).duplicate(); r[6] += olhar.x; r[7] += olhar.y
	if fposmod(t + sem * 1.7, 2.9) < .10: r[5] = 1.0
	pintar(r)
func cara(e: String, t: float, olhar := Vector2.ZERO) -> void:
	rosto(e, t, olhar)

# ---------- olhar: cabeca e um pouco do tronco viram para o alvo
func olhar_em(t: float) -> Vector2:                                         # angulo que falta entre a frente do corpo e o alvo
	var v := Vector2.ZERO
	for i in k_olha.size():
		var q: Array = k_olha[i]
		if t < q[0] and i > 0: break
		var a := Vector2.ZERO
		if q[1] != null:
			var alvo: Vector3 = q[1].call(t) if q[1] is Callable else q[1]; var d: Vector3 = Basis(Vector3.UP, -no("g", t)) * (alvo - (no("p", t) + Vector3(0, 1.33 * e_corpo, 0)))
			a = Vector2(clampf(atan2(d.x, d.z), -1.35, 1.35), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -.9, .80))
		v = a if i == 0 else v.lerp(a, macio(0, q[2] if q.size() > 2 else .20, t - q[0]))
	return v

# ---------- junta tudo num quadro
func viver(t: float) -> void:
	raiz.visible = true
	var h := altura(t); var pos: Vector3 = no("p", t); var g: float = no("g", t)
	raiz.position = pos; raiz.rotation = Vector3(0, g, 0); raiz.scale = Vector3.ONE * e_corpo
	# 1. pose de cima, cada junta com seu atraso: a ponta do braco chega depois do ombro
	var P := {}; var mx := 0
	for i in k_faz.size():
		if t > k_faz[i][0] - .12: mx = i
	var ini := mx
	while ini > 0 and t - k_faz[ini][0] < 1.2: ini -= 1
	for i in range(ini, mx + 1): P[i] = pose_de(k_faz[i][1], t, k_faz[i][0])
	var R: Dictionary = P[ini].duplicate()
	for i in range(ini + 1, mx + 1):
		var q: Array = k_faz[i]; var dur: float = q[2] if q.size() > 2 else .30
		for k in R:
			var u := mola(t - q[0] - ATRASO.get(k, 0.0), dur)
			if R[k] is Quaternion: R[k] = giro_entre(R[k], P[i][k], u)
			else: R[k] = lerpf(R[k], P[i][k], u)
	for k in JT: p[k].quaternion = R[k]
	quadril.quaternion = R.hq; quadril.position = Vector3(R.hx, .62, R.hz)
	for l in ["E", "D"]: p["uarm" + l].position = base["uarm" + l] + Vector3(-.012 * (1 if l == "E" else -1) * R.om / .05, R.om, 0)
	p.cabeca.position = base.cabeca - Vector3(0, R.om * .35, 0)
	# 2. olhar
	var o := olhar_em(t)
	p.torso.quaternion = p.torso.quaternion * Quaternion(Vector3.UP, o.x * .22) * Quaternion(Vector3.RIGHT, -o.y * .16)
	p.cabeca.quaternion = Quaternion(Vector3.UP, o.x * .58) * Quaternion(Vector3.RIGHT, -o.y * .55) * p.cabeca.quaternion
	# 3. pernas: pes presos no chao, joelho dobra sozinho
	var v: float = no("v", t); var f: float = no("f", t) * TAU; var m := macio(.1, .8, v); var c := macio(1.7, 3.0, v)
	var quica := (-.022 - .024 * cos(2 * f + .5)) * m * (1 - c) + (-.080 + .062 * cos(2 * f - 1.9)) * c
	var alvo := {}
	for l in ["E", "D"]: alvo[l] = pe(l, t)
	var y: float = .612 - .006 * (1 + sin(t * 2.3 + sem)) * (1 - m) + quica - h[1] * .9 - .02 * macio(.02, .06, R.om) + h[0] / e_corpo
	var inv := raiz.transform.affine_inverse()
	for l in ["E", "D"]:                                                     # o quadril desce ate a perna alcancar
		var a: Vector3 = tornozelo(inv * (alvo[l][0] + Vector3(0, h[0] * (.8 if alvo[l][3] else 1.0), 0)), alvo[l][1] - g, alvo[l][2])
		var q: Vector3 = quadril.basis * (base["coxa" + l] as Vector3); var hz := Vector2(a.x - quadril.position.x - q.x, a.z - quadril.position.z - q.z).length()
		if alvo[l][3] and h[0] <= 0: y = minf(y, a.y - q.y + sqrt(maxf(.02, .523 * .523 - hz * hz)))
	quadril.position.y = y
	for l in ["E", "D"]:
		var a: Vector3 = inv * (alvo[l][0] + Vector3(0, h[0] * (.8 if alvo[l][3] else 1.0), 0)); perna(l, a, alvo[l][1] - g, alvo[l][2] + (.55 * minf(1, h[0] * 6)))
	# 4. mao que encosta de verdade
	for q in k_toca:
		var w := macio(q[0] - .16, q[0], t) * (1 - macio(q[1], q[1] + .22, t))
		if w > 0: braco(q[2], q[3].call(t) if q[3] is Callable else q[3], w)
	vestir(.016 * sin(t * 2.3 + sem) + .022 * c * sin(t * 9))
	cara_em(t)
func giro_entre(a: Quaternion, b: Quaternion, u: float) -> Quaternion:      # aceita passar do ponto (mola)
	if a.dot(b) < 0: b = -b
	if u >= 0 and u <= 1: return a.slerp(b, u)
	var d := (b * a.inverse()).normalized(); var g := d.get_angle()
	if g < .001: return b
	return (Quaternion(d.get_axis().normalized(), (g if g <= PI else g - TAU) * u) * a).normalized()
func tornozelo(a: Vector3, giro: float, sola: float) -> Vector3:            # sobe pela ponta do pe, chega pelo calcanhar
	var fr := Basis(Vector3.UP, giro); var ez := .10 if sola >= 0 else -.07
	return a + fr * Vector3(0, 0, ez) + fr * Basis(Vector3.RIGHT, sola) * Vector3(0, .09, -ez)
func perna(l: String, a: Vector3, giro: float, sola: float) -> void:
	var frente := Basis(Vector3.UP, giro); var sb := frente * Basis(Vector3.RIGHT, sola)
	var alvo := tornozelo(a, giro, sola)  # a sola gira em volta da ponta do pe
	var o := quadril.transform * (base["coxa" + l] as Vector3); var A := .275; var B := .255; var d := alvo - o; var n := clampf(d.length(), .12, A + B - .004); var e := d.normalized()
	var fr := frente * Vector3(.10 * (1 if l == "E" else -1), 0, 1); var j := (fr - e * fr.dot(e)).normalized()
	var ca := (A * A + n * n - B * B) / (2 * A * n); var joelho := o + e * A * ca + j * A * sqrt(maxf(0, 1 - ca * ca))
	var b1 := base_de(o - joelho, j); var b2 := base_de(joelho - (o + e * n), j)
	var q := quadril.basis.orthonormalized()
	p["coxa" + l].basis = q.inverse() * b1; p["canela" + l].basis = b1.inverse() * b2; p["pe" + l].basis = b2.inverse() * sb
func base_de(cima: Vector3, frente: Vector3) -> Basis:
	var y := cima.normalized(); var x := frente.cross(y) * -1.0
	x = y.cross(frente).normalized(); return Basis(x, y, x.cross(y))
func braco(l: String, mundo: Vector3, w: float) -> void:
	var T: Transform3D = quadril.transform * p.torso.transform; var a := T.affine_inverse() * (raiz.transform.affine_inverse() * mundo)
	var o: Vector3 = p["uarm" + l].position; var A := .23; var B := .275; var d := a - o; var n := clampf(d.length(), .10, A + B - .004); var e := d.normalized()
	var g := 1.0 if l == "E" else -1.0; var cot := Vector3(g * .7, -.8, -.5); var j := (cot - e * cot.dot(e)).normalized()
	var ca := (A * A + n * n - B * B) / (2 * A * n); var c := o + e * A * ca + j * A * sqrt(maxf(0, 1 - ca * ca))
	var b1 := base_de(o - c, -j); var b2 := base_de(c - (o + e * n), -j)
	p["uarm" + l].quaternion = p["uarm" + l].quaternion.slerp(b1.get_rotation_quaternion(), w); p["farm" + l].quaternion = p["farm" + l].quaternion.slerp((b1.inverse() * b2).get_rotation_quaternion(), w)
	p["mao" + l].quaternion = p["mao" + l].quaternion.slerp(Quaternion.IDENTITY, w)
func ponto(q: String, de := Vector3.ZERO) -> Vector3:                      # posicao de uma junta no mundo
	var m: Transform3D = raiz.transform * quadril.transform; var cad := []
	while q != "": cad.push_front(q); q = PAI[q]
	for x in cad: m = m * p[x].transform
	return m * de
func cabeca_no_mundo() -> Vector3: return ponto("cabeca", Vector3(0, .22, 0))
