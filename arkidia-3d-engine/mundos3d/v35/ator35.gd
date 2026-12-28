# ================= V3.5: corpo com dedos, cabelo e barra soltos, crescimento continuo, pose por chaves e andar com antecipacao
func nasce35(ix: Dictionary) -> void:
	if not ix.junta.has("_forma"): return
	novo35 = true; pk0 = ix.junta._forma[0]; bk0 = ix.junta._forma[1]; pk = pk0; bk = bk0
	for k: String in ix.junta:
		if k.begins_with("_") and k != "_forma": var q: Array = ix.junta[k]; jx[k.trim_prefix("_")] = [q[0], Vector3(q[1], q[2], q[3])]
func sobe35() -> float: return (.53 * (pk0 - 1)) if novo35 else 0.0
func extras35(r: Array[Transform3D]) -> void:
	var G := {}
	for i in 25: G[ossos[i]] = r[i]
	for i in range(25, ossos.size()):
		var n: String = ossos[i]
		if not jx.has(n): r.append(Transform3D()); continue
		var q: Array = jx[n]; var T: Transform3D = G[q[0]] * Transform3D(Basis(GIR35.get(n, Quaternion.IDENTITY)), q[1] * ESC35.get(q[0], Vector3.ONE)); G[n] = T; r.append(T)
static func suave35(K: Array, t: float) -> float:                            # curva sem tranco: velocidade continua em toda chave
	if t <= K[0][0]: return K[0][1]
	for i in range(1, K.size()):
		if t < K[i][0]:
			var a: Array = K[i - 1]; var b: Array = K[i]; var d: float = b[0] - a[0]; var u: float = (t - a[0]) / d; var va := _vel35(K, i - 1); var vb := _vel35(K, i); var u2 := u * u; var u3 := u2 * u
			return a[1] * (2 * u3 - 3 * u2 + 1) + va * d * (u3 - 2 * u2 + u) + b[1] * (3 * u2 - 2 * u3) + vb * d * (u3 - u2)
	return K[-1][1]
static func _vel35(K: Array, i: int) -> float:
	if i <= 0 or i >= K.size() - 1: return 0.0
	var a: float = (K[i][1] - K[i - 1][1]) / (K[i][0] - K[i - 1][0]); var b: float = (K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0])
	return 0.0 if a * b <= 0 else 2 * a * b / (a + b)
func medidas35(t: float) -> void:                                            # tamanho de cada parte neste instante; a roupa so acompanha ate onde o pano deixa
	ESC35 = {}; GIR35 = {}; pk = pk0; bk = bk0; kpe = 1.0; kge = 1.0; ktr = Vector3.ONE
	if k_cresce.is_empty(): return
	var v := func(n: String) -> float: return suave35(k_cresce[n], t) if k_cresce.has(n) else 1.0
	var pe_: float = v.call("perna"); var br: float = v.call("braco"); var la: float = v.call("largura"); var tr: float = v.call("tronco"); var ca: float = v.call("cabeca"); var ma: float = v.call("mao"); var p_: float = v.call("pe")
	kge = v.call("tudo"); pk = pk0 * pe_; bk = bk0 * br; ktr = Vector3(la, tr, la)
	for o in ["torso", "cintura", "abaE", "abaD"]: ESC35[o] = ktr
	ESC35.bacia = Vector3(la, 1, la); ESC35.cabeca = Vector3.ONE * ca; ESC35.pescoco = Vector3.ONE * lerpf(1, ca, .5); ESC35.tufo = Vector3.ONE * ca; ESC35.tufo2 = Vector3.ONE * ca
	for l in ["E", "D"]:
		var g := lerpf(1, la, .8); var solta := lerpf(1.0, g, .45)
		ESC35["uarm" + l] = Vector3(g, br, g); ESC35["ombro" + l] = Vector3(g, lerpf(1, br, .5), g); ESC35["cotov" + l] = Vector3(g, br, g); ESC35["farm" + l] = Vector3(g, 1 + (br - 1) * .55, g); ESC35["manga" + l] = Vector3(solta, 1, solta)
		ESC35["coxa" + l] = Vector3(g, pe_, g); ESC35["viril" + l] = Vector3(g, lerpf(1, pe_, .5), g); ESC35["joelho" + l] = Vector3(g, pe_, g); ESC35["canela" + l] = Vector3(g, 1 + (pe_ - 1) * .30, g); ESC35["barra" + l] = Vector3(solta, 1, solta)
		for o in ["mao", "indic", "dedos", "ponta", "pole"]: ESC35[o + l] = Vector3.ONE * ma
		var rt: float = k_rasga.get(l, 999.0); var forca := clampf((p_ - 1.0) / .16, 0, 1); var cabe := 1 + minf(p_ - 1, .10); var u := t - rt      # o tenis cede 10% e nao mais; depois disso alguma coisa abre
		var tensao: float = forca * (1 - macio(0, .05, u)); var tr_ := .012 * sin(t * 55) * tensao * macio(-.6, 0, u)
		ESC35["pe" + l] = Vector3(cabe * (1 + .05 * tensao), cabe, cabe); ESC35["nu" + l] = Vector3.ONE * (p_ if u > 0 else minf(p_, 1.13)); ESC35["topo" + l] = Vector3(cabe * (1 + .07 * tensao), cabe * (1 + .10 * tensao), cabe) ; ESC35["sola" + l] = ESC35["pe" + l]; ESC35["bico" + l] = ESC35["pe" + l]
		var abre := 0.0 if u <= 0 else 1.0 - exp(-u * 13) * cos(u * 21)
		GIR35["topo" + l] = Quaternion(Vector3.RIGHT, -.05 * tensao + tr_ - (.92 + .30 * clampf(p_ - 1.15, 0, 1)) * abre) * Quaternion(Vector3.BACK, (.16 if l == "E" else -.22) * abre); GIR35["sola" + l] = Quaternion(Vector3.RIGHT, .03 * abre)
		kpe = lerpf(cabe, maxf(cabe, p_ * .98), macio(0, .12, u)) if l == "E" else kpe
		for o in ["canela", "coxa"]: pass
		p["canela" + l].position = base["canela" + l] * pe_; p["pe" + l].position = base["pe" + l] * pe_; p["farm" + l].position = base["farm" + l] * br; p["mao" + l].position = base["mao" + l] * br; p["coxa" + l].position = base["coxa" + l] * Vector3(la, 1, 1)
# ---------- dedos: [junta do dedo, ponta, indicador, polegar, abre]
const MAOS35 := {"relax": [.30, .42, .20, .22, .0], "aberta": [.02, .06, -.04, -.28, .5], "tensa": [-.12, .34, -.10, -.42, .9], "punho": [1.45, 1.55, 1.75, 1.05, 0], "aponta": [1.40, 1.50, .02, .95, 0], "pega": [.78, .80, .62, .62, 0], "concha": [.46, .50, .36, .30, .1], "palma": [.10, .12, .06, -.10, .2], "pinca": [.95, 1.0, .86, .90, 0]}
const MAO_DO_GESTO := {"solto": ["relax", "relax"], "susto": ["tensa", "tensa"], "espanto": ["tensa", "tensa"], "surpresa28": ["aberta", "tensa"], "medo": ["punho", "concha"], "medo28": ["concha", "punho"], "indignado": ["punho", "punho"], "indignado28": ["punho", "palma"], "aponta": ["relax", "aponta"], "dedo_nao": ["punho", "aponta"], "que_isso": ["aberta", "aberta"], "nada_nos": ["palma", "aberta"], "pensa": ["concha", "aponta"], "mao_boca": ["concha", "palma"], "mao_peito": ["relax", "palma"], "empurra": ["palma", "palma"], "segura_frente": ["pega", "pega"], "abraco": ["palma", "palma"], "gargalhada": ["concha", "palma"], "vergonha": ["concha", "concha"], "come": ["pega", "pinca"]}
func maos35(t: float) -> void:
	var v := {"E": MAOS35.relax.duplicate(), "D": MAOS35.relax.duplicate()}; var K := []
	if k_maos.size(): K = k_maos
	else: for q in k_faz: var m: Array = MAO_DO_GESTO.get(q[1], JEITO_MAO.get(q[1], ["relax", "relax"])); K.append([q[0] + .05, m[0], m[1], q[2] if q.size() > 2 else .26])
	var cor_ := macio(1.6, 2.8, no("v", t)) if w35 < .5 else 0.0
	for i in K.size():
		if t < K[i][0] - .1 and i > 0: break
		var u := 1.0 if i == 0 else clampf(mola(t - K[i][0], K[i][3] if K[i].size() > 3 else .20), -.1, 1.12)
		for j in 5: v.E[j] = lerpf(v.E[j], MAOS35[K[i][1]][j], u); v.D[j] = lerpf(v.D[j], MAOS35[K[i][2]][j], u)
	for l in ["E", "D"]:
		var s := 1.0 if l == "E" else -1.0; var a: Array = v[l]; var vida := .06 * sin(t * 1.7 + sem + s) + .04 * sin(t * 3.1 + sem * 2 - s)
		for j in 4: a[j] = lerpf(a[j], [1.05, 1.15, 1.1, .7][j], cor_ * .85)
		GIR35["dedos" + l] = Quaternion(Vector3.BACK, -s * (a[0] + vida)); GIR35["ponta" + l] = Quaternion(Vector3.BACK, -s * (a[1] + vida * .8)); GIR35["indic" + l] = Quaternion(Vector3.RIGHT, -.10 * a[4]) * Quaternion(Vector3.BACK, -s * (a[2] + vida * 1.3)); GIR35["pole" + l] = Quaternion(Vector3.UP, s * .5 * maxf(0, a[3])) * Quaternion(Vector3.RIGHT, -.55 * -minf(0, a[3]) - .1 * a[4]) * Quaternion(Vector3.BACK, -s * a[3] * .75)
# ---------- o que e solto chega depois: cabelo e barra da jaqueta
func cab35(t: float) -> Quaternion:
	var R := cru28(t); var o := olhar_em(t); return Quaternion(Vector3.UP, no("g", t) + o.x * .8) * Quaternion(Vector3.RIGHT, -o.y * .7) * R.hq * R.torso * R.cabeca
var atraso35 := Vector3.ZERO
func antes35(t: float) -> void:                                              # tem de vir antes da pose: olhar o corpo de um instante atras desmancha a pose atual
	var d := .055
	var q0 := cab35(t); var q1 := cab35(t - d); var q2 := cab35(t - 2 * d); var q3 := cab35(t - 3 * d); atraso35 = (q0.inverse() * q1.slerp(q2, .5).slerp(q3, .25)).get_euler()
func solto35(t: float, _R: Dictionary) -> void:
	maos35(t); var atraso := atraso35
	var ac := func(z: float) -> Vector3: var a := lugar(z) + Vector3(0, altura(z)[0], 0); var b := lugar(z - .08) + Vector3(0, altura(z - .08)[0], 0); var c := lugar(z + .08) + Vector3(0, altura(z + .08)[0], 0); return (a * 2 - b - c) / .0064
	var g: float = no("g", t); var a_: Vector3 = Basis(Vector3.UP, -g) * (ac.call(t - .05) as Vector3) * .011; var f: float = no("f", t) * TAU; var m := macio(.1, .8, no("v", t)); var c := macio(1.7, 3.0, no("v", t))
	var b := -.05 * cos(2 * f - 2.2) * m * (1 + c) - .10 * c; var v35 := Vector3(clampf(-a_.z + atraso.x * 1.3 + b + clampf(a_.y, -.35, .35), -.45, .45), clampf(atraso.y * .9, -.5, .5), clampf(a_.x + atraso.z * 1.2 - atraso.y * .25, -.40, .40))
	GIR35.tufo = Quaternion.from_euler(v35 * .32); GIR35.tufo2 = Quaternion.from_euler(v35 * .62)
	for l in ["E", "D"]:
		var s := 1.0 if l == "E" else -1.0; var sobe: float = clampf(-(p["coxa" + l].basis.get_euler().x) - .55, 0, 1.0); var cx: float = p.torso.basis.get_euler().x
		GIR35["aba" + l] = Quaternion.from_euler(Vector3(clampf(-.55 * sobe - maxf(0, cx) * .35 - .05 * sin(f + (0.0 if l == "E" else PI)) * m - a_.z * .5, -.75, .12), 0, s * clampf(.05 * c + .10 * sobe + a_.x * .4, -.12, .25)))
# ---------- pose por chaves: corpo inteiro (quadril, tronco, bracos e pes) em curvas continuas. Para tropecar, cair, levantar, agachar, sentar
const PARTES35 := ["quadril", "gira", "torso", "cabeca", "uarmE", "farmE", "maoE", "uarmD", "farmD", "maoD", "peE", "peD"]
func valor35(K: Array, n: String, t: float) -> Array:                        # [valor, peso]. chave sem a parte = ela volta ao andar normal
	var L := []
	for q in K: L.append([q[0], q[1].get(n)])
	var i := 0
	while i < L.size() and t >= L[i][0]: i += 1
	var a: int = maxi(0, i - 1); var b: int = mini(i, L.size() - 1); var va = L[a][1]; var vb = L[b][1]
	if va == null and vb == null: return [null, 0.0]
	var d: float = maxf(.001, L[b][0] - L[a][0]); var u: float = clampf((t - L[a][0]) / d, 0, 1); var s := u * u * (3 - 2 * u)
	if va == null: return [vb, s]
	if vb == null: return [va, 1 - s]
	var r := []
	for j in va.size():
		var S := []
		for k in range(a, b + 1): S.append(L[k][1][j])
		var ante: float = (va[j] - L[a - 1][1][j]) / (L[a][0] - L[a - 1][0]) if a > 0 and L[a - 1][1] != null else 0.0; var pos: float = (L[b + 1][1][j] - vb[j]) / (L[b + 1][0] - L[b][0]) if b + 1 < L.size() and L[b + 1][1] != null else 0.0
		var m_: float = (vb[j] - va[j]) / d; var v0 := 0.0 if ante * m_ <= 0 else 2 * ante * m_ / (ante + m_); var v1 := 0.0 if pos * m_ <= 0 else 2 * pos * m_ / (pos + m_); var u2 := u * u; var u3 := u2 * u
		r.append(va[j] * (2 * u3 - 3 * u2 + 1) + v0 * d * (u3 - 2 * u2 + u) + vb[j] * (3 * u2 - 2 * u3) + v1 * d * (u3 - u2) if a != b else va[j])
	return [r, 1.0]
var alto35 := 0.0
func chaves35(t: float) -> void:
	pes35 = {}; w35 = 0.0; var K := k_corpo; var gr := func(v: Array) -> Quaternion: return Quaternion(Vector3.UP, deg_to_rad(v[1])) * Quaternion(Vector3.RIGHT, deg_to_rad(v[0])) * Quaternion(Vector3.BACK, deg_to_rad(v[2]))
	for n in PARTES35:
		var tt := t - (.035 if n == "cabeca" else (.045 if n.begins_with("mao") else (.02 if n.begins_with("farm") else 0.0)))
		var r := valor35(K, n, tt); var w: float = r[1]
		if w <= 0: continue
		match n:
			"quadril": w35 = w; alto35 = r[0][1]; quadril.position.x = lerpf(quadril.position.x, r[0][0], w); quadril.position.z = lerpf(quadril.position.z, r[0][2], w)
			"gira": quadril.quaternion = quadril.quaternion.slerp(gr.call(r[0]), w)
			"peE", "peD": pes35[n.right(1)] = [r[0], w]
			_: p[n].quaternion = p[n].quaternion.slerp(gr.call(r[0]), w)
func pernas35(t: float, g: float, h: Array) -> void:                         # quadril na altura pedida; cada pe no ponto pedido ou onde o andar o deixou; joelho aponta para onde a bacia aponta
	var inv := raiz.transform.affine_inverse(); var P := {}; var normal := .62 + .53 * (pk - 1)
	for l in ["E", "D"]:
		var q := pe(l, t); var a: Vector3 = inv * (q[0] as Vector3); var gi: float = q[1] - g; var so: float = q[2]
		if pes35.has(l): var e: Array = pes35[l][0]; var w: float = pes35[l][1]; a = a.lerp(Vector3(e[0], e[1], e[2]), w); so = lerpf(so, deg_to_rad(e[3]) if e.size() > 3 else 0.0, w); gi = lerpf(gi, deg_to_rad(e[4]) if e.size() > 4 else 0.0, w)
		P[l] = [a, gi, so]
	quadril.position.y = lerpf(normal - .012, alto35 * normal / .62, w35) - desce21 + h[0] / e_corpo
	for l in ["E", "D"]:
		var al := tornozelo(P[l][0], P[l][1], P[l][2]); var o := quadril.transform * (base["coxa" + l] as Vector3); var A := .275 * pk; var B := .255 * pk; var d := al - o; var n := clampf(d.length(), .12, A + B - .0006); var e := d.normalized()
		var lado := 1.0 if l == "E" else -1.0; var fr: Vector3 = (Basis(Vector3.UP, P[l][1]) * Vector3(0, 0, 1)).lerp(quadril.basis.orthonormalized() * Vector3(lado * .22, .25, 1), .75 * w35); var j := (fr - e * fr.dot(e)).normalized()
		var ca := (A * A + n * n - B * B) / (2 * A * n); var joelho := o + e * A * ca + j * A * sqrt(maxf(0, 1 - ca * ca)); var b1 := base_de(o - joelho, j); var b2 := base_de(joelho - (o + e * n), j); var qb := quadril.basis.orthonormalized(); var sb := Basis(Vector3.UP, P[l][1]) * Basis(Vector3.RIGHT, P[l][2])
		p["coxa" + l].basis = qb.inverse() * b1; p["canela" + l].basis = b1.inverse() * b2; p["pe" + l].basis = b2.inverse() * sb
const JEITO_MAO := {"conversa35": ["relax", "palma"], "cobra35": ["punho", "aponta"], "cintura35": ["punho", "punho"], "cruzados35": ["punho", "palma"], "recuo35": ["tensa", "aberta"], "olha_pe35": ["aberta", "relax"], "encolhe35": ["concha", "concha"], "mostra_mao35": ["aberta", "relax"], "cansado35": ["relax", "relax"], "disfarca35": ["concha", "relax"], "gelou35": ["tensa", "aberta"]}
func bate35(t: float) -> float:                                              # acento da fala: com narracao segue a voz; sem, um ritmo irregular
	if voz.is_empty(): return maxf(0, sin(t * 4.1 + sem)) * maxf(0, sin(t * 1.7 + 1.3 * sem))
	var i := int((t + voz0 + .06) * 30); return voz[clampi(i, 0, voz.size() - 1)]
func gesto35(q: String, t: float, u: float) -> bool:                         # um braco por vez, peso numa perna, cabeca com intencao
	if not JEITO_MAO.has(q): return false
	andando35(t); var r1 := sin(t * 1.7 + sem); var r2 := sin(t * 1.1 + sem * 2)
	match q:
		"conversa35": var b := bate35(t); r("torso", .03 + .05 * b, .10 + .05 * r2, -.03); r("cabeca", .02 + .08 * b, -.06, .05 * r1); r("uarmD", -.42 - .16 * b, 0, -.16 - .10 * b); r("farmD", -1.18 + .22 * b, 0, .10 - .25 * b); r("maoD", -.20 - .35 * b, .5, 0)
		"cobra35": var b := exp(-2.2 * u) * absf(sin(u * 9)); r("torso", .14 + .08 * b, .20, 0); r("cabeca", -.06 + .08 * b, -.14, -.05); r("uarmD", -.95 - .20 * b, 0, -.10); r("farmD", -.80 + .3 * b, 0, .05); r("maoD", .10, 0, 0); r("uarmE", .22, 0, .62); r("farmE", -1.30, 0, -1.10); r("maoE", .3, 0, -.5); quadril.position.x += .03
		"cintura35": r("torso", -.04 + .02 * r1, .06, .03); r("cabeca", .06, .02, -.07); r("uarmE", .24, 0, .66); r("farmE", -1.28, 0, -1.12); r("maoE", .3, 0, -.5); r("uarmD", .20, 0, -.62); r("farmD", -1.24, 0, 1.08); r("maoD", .3, 0, .5); quadril.position.x += .035
		"cruzados35": r("torso", -.07 + .015 * r1, .05, .02); r("cabeca", .05, -.02, .07); r("uarmE", -.62, 0, .10); r("farmE", -1.42, 0, -1.15); r("uarmD", -.78, 0, -.10); r("farmD", -1.40, 0, 1.12); quadril.position.x += .035
		"recuo35": var z := exp(-3.0 * u); ombros = .045 * (.4 + .6 * z); r("torso", -.16 - .12 * z, .22, .06); r("cabeca", .12, -.18, -.06); r("uarmE", -.95 - .3 * z, 0, .30); r("farmE", -1.25, 0, -.20); r("maoE", -.65, 0, 0); r("uarmD", .10, 0, -.34 - .2 * z); r("farmD", -.55, 0, 0); r("maoD", -.3); quadril.position.z = -.05
		"gelou35": ombros = .05 * exp(-1.2 * u) + .012; r("torso", .05 + .01 * r1, -.05, .02); r("cabeca", -.02, .04, 0); r("uarmE", -.10, 0, .22); r("farmE", -.62, 0, .10); r("maoE", -.55, 0, .1); r("uarmD", -.02, 0, -.16); r("farmD", -.40, 0, -.10); r("maoD", -.40)
		"olha_pe35": r("torso", .22 + .02 * r1, .06, .05); r("cabeca", .10, .10, -.05); r("uarmE", -.20, 0, .42); r("farmE", -.55, 0, .20); r("maoE", -.3); r("uarmD", -.05, 0, -.24); r("farmD", -.40, 0, 0); quadril.position.z = -.045
		"encolhe35": ombros = .05; r("torso", .16, -.14, -.05); r("cabeca", .20, .20, .08); r("uarmE", -.38, 0, .02); r("farmE", -1.25, 0, -.62); r("uarmD", -.30, 0, -.02); r("farmD", -1.10, 0, .70); r("maoE", .2, 0, .2)
		"mostra_mao35": r("torso", .02, .12, .03); r("cabeca", -.02, .14, .06); r("uarmE", -.70, 0, .06); r("farmE", -1.30, 0, -.10); r("maoE", -.25, -.9 + .5 * sin(u * 3), 0); r("uarmD", -.02, 0, -.12); r("farmD", -.30)
		"cansado35": r("torso", .16 + .04 * r1, .03, .03); r("cabeca", .16 - .03 * r1, 0, .06); r("uarmE", -.10, 0, .02); r("farmE", -.18); r("uarmD", -.06, 0, -.02); r("farmD", -.22); ombros = -.018 + .012 * r1
		"disfarca35": ombros = .03; r("torso", .02, -.22, .05); r("cabeca", .04, .30, .12); r("uarmE", .42, 0, .10); r("farmE", -.95, 0, -.75); r("uarmD", -2.05, .2, -.50); r("farmD", -2.10 + .07 * sin(t * 12), 0, .50); r("maoD", -.3 + .2 * sin(t * 12))
	return true
const JEITOS35 := {"TEO35": [1.0, 1.0, .0, 1.0], "TEOR35": [1.0, 1.0, .0, 1.0], "FILHO35": [.75, .8, -.03, .85], "MAE35": [.85, .75, .04, .8], "MAEM35": [.85, .75, .04, .8], "DUDU35": [1.5, 1.15, -.05, 1.15], "CAMILA35": [.9, 1.15, -.03, 1.1], "BRUNA35": [.9, 1.0, -.02, .9], "NEGO35": [1.25, 1.25, -.04, 1.2], "SEUZE35": [1.2, .6, .12, .6]}   # balanco lateral, giro, postura, braco
func eco35(c: Callable, freq: float, morre: float) -> float:                 # mola: resposta de uma parte solta a um empurrao que varia no tempo
	var s := 0.0; var h_ := .035
	for i in 14: var z := i * h_; s += float(c.call(z)) * exp(-morre * z) * cos(freq * z) * h_
	return s
func andando35(t: float) -> void:
	zerar()
	var J: Array = JEITOS35.get(nome, [1.0, 1.0, 0.0, 1.0]); var v: float = no("v", t); var f: float = no("f", t) * TAU; var m := macio(.1, .8, v); var c := macio(1.8, 3.1, v); var par := 1 - m
	var acel := func(z: float) -> float: return (no("v", maxf(0, t - z) + .05) - no("v", maxf(0, t - z - .05))) / .10
	var gir := func(z: float) -> float: return angle_difference(no("g", maxf(0, t - z - .05)), no("g", maxf(0, t - z) + .05)) / .10
	var emp := clampf(eco35(acel, 6.5, 4.2), -3, 3); var vir := clampf(eco35(gir, 6.0, 4.5), -1.6, 1.6)
	var vai_ := macio(.15, 1.2, no("v", t + .26)) * (1 - macio(.1, .9, v)); var antes_g := clampf(angle_difference(no("g", t), no("g", t + .20)), -1.1, 1.1)      # corpo sabe que vai sair ou virar antes de o pe se mexer
	var r1 := sin(t * 1.8 + sem); var r2 := sin(t * 1.05 + sem * 2.1); var ld := 1.0 if sin(sem * 7.3 + 1.0) > 0 else -1.0; var tr := ld * tanh(2.6 * sin(t * .50 + sem * 3.1))
	var s := cos(f - .35); var st := cos(f - .80); var sa := cos(f - .95); var sf_ := cos(f - 1.55); var peso := sin(f + .15)
	quadril.rotation = Vector3(.04 * m + .10 * c + .05 * vai_, -(.17 + .10 * c) * J[1] * s * m + antes_g * .25, (.060 * peso * m * (1 - .4 * c)) * J[0] + (.012 * r2 + .055 * tr) * par)
	quadril.position.x = (.040 - .020 * c) * J[0] * peso * m + (.008 * r2 + .040 * tr) * par; quadril.position.z = -.012 * vai_ + .010 * emp
	r("torso", J[2] + .045 * m + .20 * c - .07 * vai_ + clampf(emp * .20, -.30, .32) + .030 * m * cos(2 * f - .6) * (1 + .6 * c) + .014 * r1 * par, (.20 + .17 * c) * J[1] * st * m + .035 * r2 * par + antes_g * .35 - vir * .12, -(.060 - .010 * c) * J[0] * peso * m - (.014 * r2 + .075 * tr) * par - .13 * vir * m)
	r("cabeca", -J[2] * .7 - .02 * m - .15 * c - clampf(emp * .11, -.18, .18) + .05 * vai_ - .035 * m * cos(2 * f - 1.4) * (1 + .5 * c), -(.12 + .13 * c) * J[1] * st * m + antes_g * .75, .035 * J[0] * peso * m + (.025 * r2 + .042 * tr) * par + .07 * vir * m)
	for l in ["E", "D"]:
		var g := 1.0 if l == "E" else -1.0; var b := sa * g; var bf := sf_ * g; var ab := 1.0 if g == ld else .55
		r("uarm" + l, ((-.04 + .16 * c) + b * lerpf(.40, .82, c) * J[3]) * m - .04 * par * (1 + r1 * ab) - emp * .16, -.10 * g * m, g * (.060 + .10 * c + .016 * r1 * par) + .035 * peso * m + .03 * tr * par + vir * .08)
		r("farm" + l, lerpf(-.20 - .03 * r1 * g - .10 * g * ld, lerpf(-.22 - .30 * maxf(0, -bf) + .05 * maxf(0, bf), -1.45 - .40 * maxf(0, -bf) + .30 * maxf(0, bf), c), m) - .15 * maxf(0, emp), 0, -g * (.05 + .22 * c))
		r("mao" + l, -.08 + .22 * bf * m * (1 - .5 * c) - .1 * emp, 0, g * .05)
	ombros = (.010 + .010 * c) * cos(2 * f - 1.0) * m + .006 * r1 * par

# ---------- V3.5: o pe solta o chao antes de a perna acabar, e o quadril sobe e desce sem degrau na troca de apoio
func longe35(l: String, pt: Vector3, t: float) -> float: var x: float = (base["coxa" + l] as Vector3).x; var q: Vector3 = no("p", t) + Basis(Vector3.UP, no("g", t)) * Vector3(x, 0, 0) * e_corpo - pt; return Vector2(q.x, q.z).length() / e_corpo
func alcance35(t: float) -> float: return .33 * pk + .055 * no("v", t)
func pisa35() -> void:
	for l: String in ["E", "D"]:
		var L: Array = pisadas[l]
		for i in L.size():
			var a: float = maxf(0, L[i][0]); var b: float = minf(L[i][1], ate + .5)
			if i > 0:                                                        # chega: so encosta quando o corpo ja esta perto
				var t0 := a
				while t0 < b - .08 and longe35(l, L[i][2], t0) > alcance35(t0): t0 += PASSO
				L[i][0] = t0 if t0 < b - .08 else L[i][0]
			if i + 1 < L.size():
				var t1: float = maxf(0, L[i][0]) + .05
				while t1 < b and longe35(l, L[i][2], t1) <= alcance35(t1): t1 += PASSO
				L[i][1] = minf(L[i][1], maxf(t1, maxf(0, L[i][0]) + .05))
func teto35(l: String, i: int, t: float) -> float: var z := maxf(0, longe35(l, pisadas[l][i][2], t) - .085); return .085 + sqrt(maxf(.02, .5296 * .5296 * pk * pk - z * z))
func quadril35(y: float, t: float) -> float:
	var r := y
	for l: String in ["E", "D"]:
		var L: Array = pisadas[l]
		for i in L.size():
			if i + 1 < L.size() and t >= L[i][1] and t < L[i][1] + .20: r = minf(r, lerpf(minf(y, teto35(l, i, L[i][1])), y, smoothstep(0, .20, t - L[i][1])))
			if i > 0 and t < L[i][0] and t > L[i][0] - .16: r = minf(r, lerpf(minf(y, teto35(l, i, L[i][0])), y, smoothstep(0, .16, L[i][0] - t)))
	return r
