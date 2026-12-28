"""V3.5 na COPIA do projeto (depois da V3.4): python3 corpo35.py PASTA. So age em quem veio do gente35.py (junta com "_forma"); os bonecos antigos continuam andando como na V3.4."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import materiais35 as M
p = sys.argv[1]; A = {}
def tr(arq, x, y, n=1):
    if arq not in A: A[arq] = open(p + "/" + arq).read()
    assert A[arq].count(x) == n, (arq, A[arq].count(x), x[:80]); A[arq] = A[arq].replace(x, y)
at = "ator.gd"
# ---------- materiais
A["materiais.gd"] = open(p + "/materiais.gd").read(); L = A["materiais.gd"].split("\n"); i = next(k for k, l in enumerate(L) if l.startswith('	"rosto5"')); j = i + 1
while not L[j].startswith('	"'): j += 1
A["materiais.gd"] = "\n".join(L[:i] + ['	"%s": "%s",' % (k, v) for k, v in M.COD.items()] + M.rosto35("\n".join(L[i:j]) + "\n").rstrip("\n").split("\n") + L[i:])
tr("palco15.gd", 'if s[2] == "rosto5":', 'if s[2] in ["rosto5", "rosto35"]:')
tr("palco15.gd", 'm.set_shader_parameter("alt", k[4])', 'm.set_shader_parameter("alt", k[4]); m.set_shader_parameter("idade", g.get("idade", 0.0)); m.set_shader_parameter("mulher", g.get("mulher", 0.0)); m.set_shader_parameter("barba", g.get("barba", 0.0)); m.set_shader_parameter("compacto", g.get("compacto", 0.0))')
tr(at, 'if s[2] in ["m16_cabelo", "m16_plastico"]: continue', 'if s[2] in ["m16_cabelo", "m16_plastico", "cabelo35"]: continue')
tr("materiais22.gd", "static var COD := {\n", "static var COD := {\n" + "".join('	"%s": "%s",\n' % q for q in M.PORT.items()))
# ---------- ossos a mais
tr(at, "const RJ := .171\n", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vars35.gd")).read() + "const RJ := .171\n")
tr(at, "	ossos = ix.ossos\n", "	ossos = ix.ossos; nasce35(ix)\n")
tr(at, '''r.append(meio(x, p["canela" + l].transform)); r.append(c); r.append(c * p["pe" + l].transform)
	return r
''', '''r.append(meio(x, p["canela" + l].transform)); r.append(c); r.append(c * p["pe" + l].transform)
	if ossos.size() > 25: extras35(r)
	return r
''')
tr(at, 'esq.set_bone_pose_scale(i, Vector3(1 + resp * .5, 1, 1 + resp) if ossos[i] == "torso" else Vector3.ONE)', 'esq.set_bone_pose_scale(i, (Vector3(1 + resp * .5, 1, 1 + resp) if ossos[i] == "torso" else Vector3.ONE) * ESC35.get(ossos[i], Vector3.ONE))')
# ---------- perna e braco de comprimento proprio
tr(at, "var A := .275 * perna_k; var B := .255 * perna_k; var d := alvo - o;", "var A := .275 * perna_k * pk; var B := .255 * perna_k * pk; var d := alvo - o;")
tr(at, "var y: float = .6195 -", "var y: float = .6195 + .53 * (pk - 1) - .09 * (1 - kpe) -"); tr(at, ".5296 * .5296 - hz * hz", ".5296 * .5296 * pk * pk - hz * hz")
tr(at, "Basis(Vector3.RIGHT, sola) * Vector3(0, .09, -ez)", "Basis(Vector3.RIGHT, sola) * Vector3(0, .09 * kpe, -ez)")
tr(at, "var A := .23; var B := .275; var d := a - o;", "var A := .23 * bk; var B := .275 * bk; var d := a - o;")
tr(at, "var L: float = .475 * x.e_corpo", "var L: float = .475 * x.bk * x.e_corpo")
tr(at, "func passada(v: float) -> float: return clampf(.30 + .17 * v, .30, 1.0)", "func passada(v: float) -> float: return clampf(.30 + .17 * v, .30, 1.0) if not novo35 else clampf(.27 + .20 * v, .27, 1.18) * lerpf(1.0, pk, .7)")
tr(at, "Vector3(0, 1.33 * e_corpo, 0)", "Vector3(0, (1.33 + sobe35()) * e_corpo, 0)")
tr("base18.gd", '"pe": .05}[onde] * x.e_corpo', '"pe": .05}[onde] * x.e_corpo + (x.sobe35() * x.e_corpo if onde != "pe" else 0.0)')
# ---------- quadro: crescer, pose de chaves, cabelo e pano
tr(at, "	raiz.visible = true\n	var h := altura(t)", "	raiz.visible = true\n	if novo35: medidas35(t); antes35(t)\n	var h := altura(t)")
tr(at, "raiz.scale = Vector3.ONE * e_corpo\n", "raiz.scale = Vector3.ONE * e_corpo * kge\n")
tr(at, 'p["uarm" + l].position = base["uarm" + l] +', 'p["uarm" + l].position = base["uarm" + l] * Vector3(ktr.x, ktr.y, 1) +')
tr(at, "p.cabeca.position = base.cabeca - Vector3(0, R.om * .35, 0)", "p.cabeca.position = base.cabeca * Vector3(1, ktr.y, 1) - Vector3(0, R.om * .35, 0)")
tr(at, "	desce21 = 0.0\n	for f_ in corpo21: f_.call(t)\n", "	desce21 = 0.0\n	for f_ in corpo21: f_.call(t)\n	if novo35 and k_corpo.size(): chaves35(t)\n")
tr(at, '	if modo_j != "": joelhos(t, g)\n', '	if modo_j != "": joelhos(t, g)\n	elif novo35 and w35 > .001: pernas35(t, g, h)\n')
tr(at, "	for q_ in palmas: deita(q_, t)\n", "	for q_ in palmas: deita(q_, t)\n	if novo35: solto35(t, R)\n")
tr(at, '	if q == "solto": andando(t)\n', '	if novo35 and gesto35(q, t, t - t0): pass\n	elif q == "solto": andando(t)\n')
tr(at, "func andando(t: float) -> void:", "func andando(t: float) -> void:\n	if novo35: andando35(t); return\n	velho35(t)\nfunc velho35(t: float) -> void:")
tr(at, "perna(l, a, alvo[l][1] - g, alvo[l][2] +", "perna(l, a, alvo[l][1] - g + ((.13 if l == \"E\" else -.13) * (1 - m) if novo35 else 0.0), alvo[l][2] +")
tr("palco30.gd", 'MUNDOS.merge({"escola"', 'MUNDOS.merge({"sala35": mundo_(["S_35_sala", "S_35_teto"], SALA35, {}, .8, .05), "onibus35": mundo_(["S_35_onibus"], ONIBUS35, {}, .9, .05), "mercado35": mundo_(["S_35_mercado", "S_35_mercadot"], MERCADO35, {}, .9, .05), "cozinha35": mundo_(["S_35_cozinha", "S_35_cozinhat"], COZINHA35, {}, .8, .05), "escola"')
tr("palco30.gd", "const NOI :=", 'const SALA35 := {"giro": -62, "altura": 30, "luz": "FFD2A0", "forca": 3.4, "amb": "A9B4CC", "ambf": .58, "alto": "C4CCD0", "baixo": "E0C49A", "nevoa": "C8B8A0", "expo": 1.03, "sat": 1.05, "cont": 1.10, "contra": .35, "frente": .22}\nconst ONIBUS35 := {"giro": -70, "altura": 34, "luz": "FFE0B0", "forca": 3.2, "amb": "B4C4D8", "ambf": .66, "alto": "D0DAE0", "baixo": "C8BCA8", "nevoa": "C8D0D8", "expo": 1.02, "sat": 1.05, "cont": 1.08, "contra": .35, "frente": .26}\nconst MERCADO35 := {"giro": -40, "altura": 48, "luz": "FFF0D8", "forca": 1.7, "amb": "D8DCE0", "ambf": .74, "alto": "F0F0EC", "baixo": "D8CDB8", "nevoa": "E0DCD0", "expo": 1.0, "sat": 1.06, "cont": 1.08, "contra": .30, "frente": .26}\nconst COZINHA35 := {"giro": -66, "altura": 30, "luz": "FFCB8E", "forca": 3.4, "amb": "B4B8C8", "ambf": .60, "alto": "D8D0C0", "baixo": "E0BE92", "nevoa": "D0BCA0", "expo": 1.03, "sat": 1.05, "cont": 1.10, "contra": .35, "frente": .24}\nconst NOI :=')
tr(at, "		L.append([ini, 999.0, pt, gg]); pisadas[l] = L\n", "		L.append([ini, 999.0, pt, gg]); pisadas[l] = L\n	if novo35 and modo_j == \"\": pisa35()\n")
tr(at, "		quadril.position.y = y - desce21\n", "		if novo35: y = maxf(quadril35(y, t), .53 + .53 * (pk - 1) - .06 * c)\n		quadril.position.y = y - desce21\n")
tr(at, "		else: g = lerp_angle(g, alvo, 1 - exp(-PASSO / .075))\n", "		elif novo35: gv35 += (angle_difference(g, alvo) * 150.0 - gv35 * 23.0) * PASSO; g += gv35 * PASSO      # virar tem peso: arranca, gira e assenta\n		else: g = lerp_angle(g, alvo, 1 - exp(-PASSO / .075))\n")
tr(at, "			a = Vector2(clampf(atan2(d.x, d.z), -1.35, 1.35), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -.9, .80))\n", "			a = Vector2(clampf(atan2(d.x, d.z), -1.35, 1.35), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -.9, .80))\n			if novo35: a *= 1 - macio(1.9, 2.8, absf(atan2(d.x, d.z)))      # o que esta nas costas nao puxa a cabeca de um lado para o outro\n")
D = os.path.dirname(os.path.abspath(__file__)); cn = open(p + "/cena30.gd").read() + "\n" + open(D + "/cena35.gd").read(); A["cena30.gd"] = cn
tr("cena30.gd", "	super.pose(t)\n	limite(agora16)\n", "	luz35_antes(t)\n	super.pose(t)\n	limite(agora16)\n	luz35(agora16); mede35(agora16)\n"); tr("cena30.gd", '		x.vida34 = g.get("vida", C.get("vida", 1.0))\n', '		x.vida34 = g.get("vida", C.get("vida", 1.0))\n		veste35(x, g)\n')
A[at] += "\n" + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ator35.gd")).read()
tr(at, 'const CARAS := {\n', """const CARAS := {
	"malandro": [1.02, .30, .20, .06, 1.04, 0, .28, .02, -.014, -.20, .062, .26, 1.10, .0, 1.25, 1.5, 0, 0, 0, 0, 0, 0, 0, 0],
	"malandro_riso": [1.0, .32, .30, .06, 1.04, 0, .28, .02, -.004, -.14, .054, .20, 1.10, .22, 1.10, .85, 1, 0, 0, 0, 0, 0, 0, 0],
""")
for k, v in A.items(): open(p + "/" + k, "w").write(v)
