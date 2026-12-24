extends "res://cena12.gd"
# Diretor de roteiro (o mesmo da V1.2) com os moradores da V1.5: figurantes que andam, veem o acontecimento, param, reagem e fogem; universo e cenario vem do plano.
# "lugares": {"nome": {"cenario": ["A"], "universo": "nublado" ou {"base": "nublado", ...}, "povo": 8}}
const VIZ := ["VIZ1", "VIZ2", "VIZ3", "VIZ4", "VIZ5"]
var agora := 0.0
var lug := {}
func iniciar(libs: Array) -> void:                                          # so carrega os cenarios que o plano usa
	ler(); P = JSON.parse_string(FileAccess.get_file_as_string(a.plano)); var usa_ := {}
	for l in P.get("lugares", {}).values(): for q in l.get("cenario", ["A"]): usa_["avenida" if q == "A" else q] = 1
	super.iniciar(libs.filter(func(x): return x != "elenco" and x != "avenida") + usa_.keys())
func piso_de(x: float, c: int) -> float: return super.piso_de(x, c) if "A" in lugar_de(c).get("cenario", ["A"]) else .062
func _ready() -> void:
	super._ready(); contatos()
	for c in P.cenas.size(): povoar(c)
func lugar_de(c: int) -> Dictionary: return P.get("lugares", {}).get(P.cenas[c].get("lugar", ""), {})
# ---------- chao livre: mapa do cenario (mapas/S_x.json, feito por cenario15.py) ou calcada da avenida
var chao := {}
func ocupado(c: int, x: float, z: float, bits := 3) -> bool:
	for q: String in lugar_de(c).get("cenario", ["A"]):
		if q == "A":
			if absf(x) > 6.3: return true
			continue
		if not chao.has(q): chao[q] = JSON.parse_string(FileAccess.get_file_as_string("res://mapas/" + q + ".json"))
		var m: Dictionary = chao[q]; var i := int((x - m.x0) / m.passo); var j := int((z - m.z0) / m.passo)
		if j < 0 or j >= m.linhas.size() or i < 0 or i >= m.linhas[0].length() or int(m.linhas[j][i]) & bits: return true
	return false
func cabe(c: int, p: Vector3, r := .55) -> bool:
	for q in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r), Vector2(r, r) * .7, Vector2(-r, r) * .7, Vector2(r, -r) * .7, Vector2(-r, -r) * .7]: if ocupado(c, p.x + q.x, p.z + q.y): return false
	return true
func evita(c: int) -> Array:                                                 # por onde os protagonistas passam, onde o gigante cai e o que a lente precisa ver: [ponto, folga]
	var o := []; var C: Dictionary = P.cenas[c]
	for k: String in P.atores: if int(P.atores[k].cena) == c: for i in int((C.t1 - C.t0) * 3): o.append([atores[k].lugar(i / 3.0), 1.7])
	for q: String in P.coisas: for w in P.coisas[q].chaves: if P.coisas[q].raio * w[4] > .5 and w[2] < 6: o.append([Vector3(w[1], 0, w[3]), P.coisas[q].raio * w[4] + .5])
	for k: Dictionary in P.cortes:
		if int(k.cena) != c or k.plano == "macro": continue
		var m := Vector3.ZERO; var n := 0.0; var t: float = (k.t0 + k.t1) * .5
		for q in k.foco: m += atores["%s@%d" % [q, c]].lugar(t - C.t0) if atores.has("%s@%d" % [q, c]) else onde(q, t)[0]; n += 1
		m /= maxf(n, 1); m.y = 0; var A := deg_to_rad(k.az); var d: float = minf(k.vista / (2 * tan(deg_to_rad(k.fov) / 2)), 14.0)
		for i in 7: o.append([m + Vector3(sin(A), 0, cos(A)) * d * (i + .5) / 6.0, 1.0])
	return o
func povoar(c: int) -> void:
	var C: Dictionary = P.cenas[c]; var dur: float = C.t1 - C.t0 + .5; var n := int(lugar_de(c).get("povo", 8)); var hora := 1e9; var alvo = null; var foge: bool = C.povo != "andar"; var av: bool = "A" in lugar_de(c).get("cenario", ["A"])
	for q: String in P.coisas:                                                # o maior acontecimento desta cena
		var o: Dictionary = P.coisas[q]
		if o.raio < 1: continue
		for i in range(1, o.chaves.size()):
			if o.chaves[i][5] == "cai" and o.chaves[i][0] > C.t0 and o.chaves[i][0] < C.t1 and o.chaves[i][0] - C.t0 < hora: hora = o.chaves[i][0] - C.t0; alvo = q
		if alvo == null and o.ini < C.t1 and o.fim > C.t0: alvo = q
	var ev := evita(c); var usados := []; var centro := Vector3.ZERO; var nc := 0.0
	for q in ev: if q[1] == 1.7: centro += q[0]; nc += 1
	centro /= maxf(nc, 1)
	for i in n:
		var x := ator("povo%d@%d" % [i, c], VIZ[(i * 3 + c) % 5], i * 1.7 + c); var par := i in [2, 4]; var s := 1.0 if i % 3 else -1.0; var v := .72 + .4 * h(i, 9); var de := Vector3(99, 0, 0); var ve: float = minf(hora + .12 + .30 * h(i, 11), dur); var anda := 0.0 if par else v * ve
		if i == 4 and usados.size() > 2 and cabe(c, usados[2] + Vector3(0, 0, 1.15)): de = usados[2] + Vector3(0, 0, 1.15)
		else:
			for k in 60:                                                          # sorteia ate achar chao livre, perto do acontecimento mas fora do caminho e da lente
				var r := 2.6 + (3.0 + k * .16) * h(i * 7 + k, c + 2); var g := TAU * h(k * 3 + i, c + 5); var p := centro + Vector3(cos(g) * r, 0, -absf(sin(g)) * r * 1.5 + (1.8 if k % 4 == 0 else .0))
				if av: p.x = (-1.0 if i % 2 else 1.0) * (4.55 + .8 * h(i + k, c + 4)); p.z = centro.z + lerpf(-15, 1.5, h(i * 5 + k, c))
				var bom := cabe(c, p) and cabe(c, p + Vector3(0, 0, s * anda * .5)) and cabe(c, p + Vector3(0, 0, s * anda))
				for q in ev: if bom and minf(Vector2(p.x - q[0].x, p.z - q[0].z).length(), Vector2(p.x - q[0].x, p.z + s * anda - q[0].z).length()) < q[1]: bom = false
				for q in usados: if bom and Vector2(p.x - q.x, p.z - q.z).length() < 1.35: bom = false
				if bom: de = p; break
		de.y = piso_de(de.x, c); usados.append(de); var F := [[0, "solto"]]; var S := [[0, "neutro"]]; var K := [[0, de]]; var O := [[0, null]]
		if par:                                                              # dois conversando
			x.vira([[0, 0.0 if i == 2 else PI]]); F = [[0, "que_isso" if i == 2 else "solto"], [1.7, "solto", .3], [2.1 if i == 4 else 4.0, "aponta" if i == 4 else "que_isso", .3], [3.6 if i == 4 else 5.2, "solto", .3]]; S = [[0, "riso" if i == 2 else "feliz"]]
		else: K.append([ve, de + Vector3(0, 0, s * anda), "reto"])
		var fuga := func(p: Vector3, m: float) -> Vector3:                      # corre para longe do acontecimento, por onde o chao deixa
			var w: Vector3 = onde(alvo, C.t0 + minf(hora, dur))[0] if alvo else centro; var b := atan2(p.x - w.x, p.z - w.z); var melhor := p
			for k in 9:
				var g: float = b + [0, .35, -.35, .7, -.7, 1.05, -1.05, 1.4, -1.4][k]; var u := p; var e := 0.0
				while e < m and cabe(c, u + Vector3(sin(g), 0, cos(g)) * .4, .4): u += Vector3(sin(g), 0, cos(g)) * .4; e += .4
				if u.distance_to(p) > melhor.distance_to(p) + .5: melhor = u
			return melhor
		if ve < dur:                                                          # percebe -> para e olha -> reage -> consequencia
			var pa: Vector3 = K[-1][1]; pa.z += .0 if par else s * .18; K.append([ve + .30, pa, "chega"]); O.append([ve, func(_t): return onde(alvo, agora)[0] + Vector3(0, P.coisas[alvo].alt * onde(alvo, agora)[1] * .5, 0), .14]); S.append([ve, "surpreso", .10]); F.append([ve + .05, "espanto", .14])
			if foge or i % 3 == 0:
				var g := ve + .75 + .35 * h(i, 13); var f: Vector3 = fuga.call(pa, 9.0); var d := f.distance_to(pa)
				if d > 1: K.append([g, pa]); K.append([g + d / (2.7 + .5 * h(i, 14)), f, "sai"]); F.append([g, "solto", .2]); S.append([g, "medo", .15]); O.append([g, null, .2])
			else: F.append([ve + 1.3, "olha_cima", .3])
		elif foge: var f: Vector3 = fuga.call(de, 9.0); K = [[0, de], [maxf(.5, f.distance_to(de) / (2.7 + .5 * h(i, 14))), f, "reto"]]; S = [[0, "medo"]]
		x.caminho(K); x.faz(F); x.sente(S); x.olha(O); x.pronto(dur, .93 + .10 * h(i, 15))
# ---------- contato fisico pedido no plano: "toca": {"quem": outro ou coisa, "onde": "palma" | "ombro"}
func contatos() -> void:
	for k: String in P.atores:
		var T := []
		for q in P.atores[k].get("toca", []): T.append([q[0], q[1], q[2], encosto.bind(k, q[2], q[3], q[4])])
		atores[k].toca(T)
func encosto(_t: float, eu: String, mao: String, quem: String, onde_: String) -> Vector3:
	var x: Ator = atores[eu]; var om := x.ponto("uarm" + mao); var suf := "@" + eu.get_slice("@", 1)
	if atores.has(quem + suf):
		var y: Ator = atores[quem + suf]; var oE := y.ponto("uarmE"); var oD := y.ponto("uarmD"); var perto := oE if oE.distance_to(om) < oD.distance_to(om) else oD
		if onde_ == "palma": return om.lerp(perto, .5) + Vector3(0, .20, 0) + (om - perto).normalized() * .035
		return perto + Vector3(0, .155 * y.e_corpo, 0)
	var w := onde(quem, agora); var tm := Transform3D(Basis(Vector3.UP, .5).scaled(Vector3.ONE * w[1]), w[0]); var iv := tm.affine_inverse(); var m: Mesh = moldes[P.coisas[quem].peca].mesh        # coisa: o ponto da casca mais perto do ombro
	if not malha_t.has(m): malha_t[m] = m.generate_triangle_mesh()
	var r: Dictionary = malha_t[m].intersect_segment(iv * (om + Vector3(0, .02, 0)), iv * Vector3(w[0].x, om.y - .10, w[0].z)); return tm * (r.position as Vector3) if not r.is_empty() else om.lerp(w[0], .3)
var solto_de := {}
func onde(q: String, t: float) -> Array:                                    # "segura": a coisa vai na mao de alguem e, quando escapa, cai de onde a mao estava
	var o: Dictionary = P.coisas[q]
	if not o.has("segura") or t < o.segura[0] or t > o.segura[3] + .42: return super.onde(q, t)
	for k: String in P.atores:
		var C: Dictionary = P.cenas[int(P.atores[k].cena)]
		if not k.begins_with(o.segura[1] + "@") or o.segura[0] < C.t0 or o.segura[0] >= C.t1: continue
		var x: Ator = atores[k]; var na_mao := func() -> Vector3: return x.ponto("mao" + o.segura[4], Vector3(0, -.13, .10)) - Vector3(0, o.alt * o.segura[2] * .35, 0)
		if t < o.segura[3]: return [na_mao.call(), o.segura[2]]
		if not solto_de.has(q): x.viver(o.segura[3] - C.t0); solto_de[q] = na_mao.call(); x.viver(agora - C.t0)
		var u := clampf((t - o.segura[3]) / .42, 0, 1); var f: Array = super.onde(q, t); var p: Vector3 = solto_de[q]; return [Vector3(lerpf(p.x, f[0].x, u), lerpf(p.y, f[0].y, u * u), lerpf(p.z, f[0].z, u)), o.segura[2]]
	return super.onde(q, t)
func npc(_a: String, _p: Vector3, _g: float, _ac: String, _t: float, _c := "feliz", _q := -2.0, _e := 0.0) -> B: return null      # os figurantes antigos sairam
func ob(nome: String, p: Vector3, rot := Vector3.ZERO, e := 1.0) -> MeshInstance3D:
	var o := super.ob(nome, p, rot, e)
	if nome.begins_with("carro") and lug.has("cenario") and not "A" in lug.cenario: o.visible = false
	return o
func cena(_v: Array) -> void:
	var c := 0
	while c + 1 < P.cenas.size() and agora >= P.cenas[c + 1].t0 - .001: c += 1
	lug = lugar_de(c); super.cena(lug.get("cenario", ["A"])); universo(lug.get("universo", "nublado"), agora)
	for i in int(lug.get("povo", 8)): atores["povo%d@%d" % [i, c]].viver(agora - P.cenas[c].t0)
func pose(t: float) -> void:
	agora = t if not a.has("lista") else int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	super.pose(t)
