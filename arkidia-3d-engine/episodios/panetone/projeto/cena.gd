extends "res://mundo.gd"
const B := preload("res://atos.gd")
const K := 320.0
const CABO := -.27
const TP := ["MENINA", "CACHOS", "FEIRA", "ENTREGA", "AVO", "DONA", "CHEF"]
# inicio de cada plano, preso as palavras da narracao
const CORTES := [0.0, .95, 2.9, 4.15, 5.2, 6.0, 7.2, 8.62, 10.05, 11.95, 13.2, 15.08, 16.22, 16.88, 17.82, 19.05, 20.05, 21.28, 22.7, 24.95, 25.93, 27.33, 28.4, 29.85, 31.35, 32.15, 33.88, 35.2, 36.2, 37.88, 39.05, 40.4, 41.3, 42.2, 44.0, 45.98, 47.12, 48.42, 49.3, 51.0, 52.15, 53.7, 55.48, 57.3, 58.85, 60.62, 62.1, 63.4, 65.18, 66.3, 67.3, 68.33, 69.35, 70.2, 71.5, 73.03, 74.15, 75.4, 76.38, 78.0, 80.18, 82.0, 83.2, 85.0, 86.0, 88.1, 999.0]
var cid := Node3D.new()
var mL := Node3D.new()
var mR := Node3D.new()
var giga := Node3D.new()
var pr := {}
var lu := {}
var pool := {}
var usa := {}
var cont := 0
var gpos := Vector3.ZERO
var mao := Node3D.new()
var dedos := {}
var mar: MeshInstance3D
var letras := {}
var fonte: FontFile

func material(n: String) -> Material:
	if n == "parede": n = "massa"
	if mats.has(n): return mats[n]
	var cab := "shader_type spatial; render_mode cull_disabled; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; uniform float tt = 0.; varying vec3 o; varying vec3 w; varying vec3 nn; void vertex(){ o = VERTEX; w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; nn = NORMAL; %s } void fragment(){ %s }"
	var c := ""
	var vx := ""
	match n:
		"massa": c = "vec2 q = abs(nn.y)>.7 ? o.xz : (abs(nn.x)>abs(nn.z) ? o.zy : o.xy); float v = texture(ruido,q*.05).r; float p = smoothstep(.33,.42,texture(ruido,q*.26+.3).r); ALBEDO = COLOR.rgb*mix(.80,1.,p)*(.90+.40*v); ROUGHNESS=.92; SPECULAR=.2;"
		"miolo": c = "vec2 q = abs(nn.y)>.75 ? o.xz : vec2(atan(o.x,o.z)*40., o.y); float v = texture(ruido,q*.006).r; float p = smoothstep(.30,.42,texture(ruido,q*.05+.2).r); float p2 = smoothstep(.30,.40,texture(ruido,q*.13+.6).r); ALBEDO = COLOR.rgb*mix(.76,1.,p)*mix(.84,1.,p2)*(.72+.36*v); ROUGHNESS=.95; SPECULAR=.15;"
		"chaom": c = "float v = texture(ruido,o.xz*.02).r; float p = smoothstep(.32,.42,texture(ruido,o.xz*.13).r); ALBEDO = COLOR.rgb*mix(.66,1.,p)*(.74+.44*v); ROUGHNESS=.95; SPECULAR=.15;"
		"casca": c = "float v = texture(ruido,o.xz*.012+vec2(o.y*.013,o.y*.009)).r; float g = texture(ruido,o.xz*.05+o.y*.03).r; ALBEDO = COLOR.rgb*mix(vec3(.62,.50,.42),vec3(1.35,1.22,1.05),smoothstep(.25,.75,v))*(.80+.36*g); ROUGHNESS=.62; SPECULAR=.35;"
		"papel": c = "float v = texture(ruido,o.xy*.02+o.z*.01).r; ALBEDO = COLOR.rgb*(.85+.28*v); ROUGHNESS=.55; SPECULAR=.4;"
		"gelatina": c = "float v = texture(ruido,o.xz*.09+o.y*.07).r; ALBEDO = COLOR.rgb*(.80+.45*v); EMISSION = COLOR.rgb*COLOR.rgb*.10; ROUGHNESS=.30; SPECULAR=.5;"
		"passa": c = "float v = texture(ruido,o.xy*.12+o.z*.1).r; ALBEDO = COLOR.rgb*(.80+.5*v); ROUGHNESS=.46; SPECULAR=.45;"
		"tijolo": c = "vec2 b = vec2(o.x/.22+.5*mod(floor(o.y/.08),2.),o.y/.08); vec2 f = abs(fract(b)-.5); float j = smoothstep(.5,.46,f.x)*smoothstep(.5,.41,f.y); float r = fract(sin(dot(floor(b),vec2(12.9,78.2)))*437.5); ALBEDO = COLOR.rgb*mix(.72,.88+.22*r,j); ROUGHNESS=.9; SPECULAR=.2;"
		"aco": c = "ALBEDO = vec3(.62,.66,.70)*(.8+.35*smoothstep(-.02,.07,o.y)); ROUGHNESS=.25; SPECULAR=.8; METALLIC=.35;"
		"choc":
			vx = "float h = sin(o.x*.55+tt*2.1)*.16+sin(o.z*.8+tt*1.6+o.x*.3)*.13; VERTEX.y += h; NORMAL = normalize(vec3(-cos(o.x*.55+tt*2.1)*.09-.04*cos(o.z*.8+tt*1.6+o.x*.3),1.,-cos(o.z*.8+tt*1.6+o.x*.3)*.10));"
			c = "float v = texture(ruido,o.xz*.035+vec2(tt*.01,0.)).r; ALBEDO = COLOR.rgb*(.8+.5*v); ROUGHNESS=.10; SPECULAR=.75;"
	if c == "": return super.material(n)
	mats[n] = shader(cab % [vx, c])
	return mats[n]

func _ready() -> void:
	ler(); luz()
	for x in ["elenco", "pecas", "extras", "cidade", "gigantes"]: carregar(x)
	add_child(cid); cid.add_child(mL); cid.add_child(mR); add_child(giga)
	giga.scale = Vector3.ONE * K
	for k: String in moldes:
		if k.begins_with("L_") or k.begins_with("R_"):
			if k.ends_with("quintal"): continue
			var o := peca(k, mL if k[0] == "L" else mR)
			o.position = moldes[k].position; pr[k] = o
			if k.ends_with("casca") or k.ends_with("chao"): o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mar = peca("mar", mR); mar.position = Vector3(31, .50, -25)
	pr.laco = peca("laco", cid); pr.laco.position.y = 72
	for k in ["M_mercado", "Z_cozinha", "R_quintal", "F_salao"]:
		lu[k] = peca(k, giga); lu[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mao)
	for k in ["palma", "antebraco", "manga"]: dedos[k] = peca("mao__" + k, mao)
	for d in 5:
		var pai: Node3D = mao
		for k in 3:
			var o := peca("mao__d%d_%d" % [d, k], pai)
			dedos["%d_%d" % [d, k]] = o
			o.position = [[Vector3(-2.05, 0, 6.1), Vector3(0, 0, 2.9), Vector3(0, 0, 2.0)], [Vector3(-.68, 0, 6.4), Vector3(0, 0, 3.2), Vector3(0, 0, 2.2)], [Vector3(.69, 0, 6.2), Vector3(0, 0, 3.0), Vector3(0, 0, 2.1)], [Vector3(2.0, 0, 5.75), Vector3(0, 0, 2.4), Vector3(0, 0, 1.6)], [Vector3(-2.3, -.9, 2.9), Vector3(0, 0, 2.6), Vector3(0, 0, 2.2)]][d][k]
			pai = o
	fonte = FontFile.new(); fonte.data = FileAccess.get_file_as_bytes(a.lib + "/Anton.ttf")
	letra("ESCOLA", pr.L_escola, Vector3(1.0, 2.78, 3.78).rotated(Vector3.UP, deg_to_rad(30)), 30, .0085)
	letra("HOSPITAL", pr.L_hospital, Vector3(1.0, 2.78, 3.46).rotated(Vector3.UP, deg_to_rad(25)), 25, .0085)
	letra("OFERTA DE NATAL", lu.M_mercado, Vector3(0, 2.86, -1.96), 0, .0062)
	letra("FESTA DE NATAL", lu.F_salao, Vector3(0, 4.72, -9.72), 0, .0105); letra("500 CONVIDADOS", lu.F_salao, Vector3(0, 4.02, -9.72), 0, .0095, Color("F0C860"))

func _process(d: float) -> void:
	if a.has("lista"):
		var l: PackedStringArray = a.lista.split(",")
		if int(a.ini) != -7: a.fim = str(l.size() - 1); a.ini = "-7"; quadro = 0
	super._process(d)

func letra(tx: String, pai: Node3D, p: Vector3, giro: float, px: float, cor := Color("EFE6D0")) -> Label3D:
	var l := Label3D.new()
	l.text = tx; l.font = fonte; l.font_size = 64; l.outline_size = 0; l.pixel_size = px; l.modulate = cor; l.shaded = false; l.position = p; l.rotation.y = deg_to_rad(giro); l.double_sided = false
	pai.add_child(l); return l

# ---------- palco imediato: cada quadro pede quem precisa; o resto fica escondido
func pega(ch: String, faz: Callable) -> Variant:
	if not pool.has(ch): pool[ch] = []
	var i: int = usa.get(ch, 0)
	usa[ch] = i + 1
	if i >= pool[ch].size(): pool[ch].append(faz.call())
	return pool[ch][i]

func npc(tipo: String, p: Vector3, giro: float, ac: String, t: float, cr := "feliz", e := 0.0, g := false) -> B:
	var pai: Node3D = giga if g else cid
	var b: B = pega("n" + tipo + str(g), func(): var x := B.new(moldes, tipo.trim_suffix("#")); pai.add_child(x.raiz); return x)
	cont += 1
	b.sem = cont * 1.37
	b.raiz.visible = true
	b.raiz.scale = Vector3.ONE * (e if e > 0 else (.80 if tipo in ["MENINA", "CACHOS"] and not g else 1.0))
	b.raiz.rotation = Vector3(0, giro, 0); b.raiz.position = p
	for q in ["cabeca", "uarmE", "uarmD"]: b.p[q].visible = true
	b.ato(ac, t); b.cara(cr, t)
	return b

func ob(nome: String, p: Vector3, rot := Vector3.ZERO, e := 1.0, pai: Node3D = null) -> MeshInstance3D:
	if pai == null: pai = cid
	var o: MeshInstance3D = pega("o" + nome + str(pai == giga), func(): return peca(nome, pai))
	o.visible = true; o.position = p; o.rotation = rot; o.scale = Vector3.ONE * e
	return o

func item(b: B, nome: String, p: Vector3, rot: Vector3, junta := "maoD") -> MeshInstance3D:
	var o := ob(nome, Vector3.ZERO, Vector3.ZERO, 1.0, b.raiz.get_parent())
	var m: Transform3D = b.raiz.transform * b.quadril.transform
	var cad := []
	var k := junta
	while k != "": cad.push_front(k); k = b.PAI[k]
	for x in cad: m = m * b.p[x].transform
	o.transform = m * Transform3D(Basis.from_euler(rot), p)
	return o

func h(i: float, k: float) -> float:
	return fposmod(sin(i * 12.9898 + k * 78.233) * 43758.5453, 1.0)

func turba(n: int, x0: float, x1: float, z0: float, z1: float, ac: Array, t: float, cr: Array, dir := 99.0, vel := 0.0, s := 0.0) -> void:
	for i in n:
		var u := (i + .5) / n
		var p := Vector3(lerpf(x0, x1, fposmod(i * .618 + s * .13, 1.0)), .06, lerpf(z0, z1, u) + h(i, s + 3) - .5)
		var g := dir + (h(i, s + 5) - .5) * .5 if dir < 90 else h(i, s + 4) * TAU
		var v := vel * (.8 + .4 * h(i, s + 6))
		p += Vector3(sin(g), 0, cos(g)) * v * (t - CORTES[pl])
		npc(TP[(i * 3 + int(s)) % 7], p, g, ac[i % ac.size()], t, cr[i % cr.size()])

func set_mao(alvo: Vector3, rot: Vector3, e: float, fecha: float) -> void:
	mao.visible = true
	var bas := Basis.from_euler(rot) * Basis.from_scale(Vector3.ONE * e)
	mao.transform = Transform3D(bas, alvo - bas * Vector3(0, -3.75, 6.3))
	for d in 4:
		dedos["%d_0" % d].rotation = Vector3(lerpf(-.15, .60, fecha) + .05 * d, (d - 1.5) * -.11 * (1 - fecha * .6), 0)
		dedos["%d_1" % d].rotation = Vector3(lerpf(.25, .95, fecha), 0, 0); dedos["%d_2" % d].rotation = Vector3(lerpf(.15, .8, fecha), 0, 0)
	dedos["4_0"].rotation = Vector3(lerpf(.55, 1.0, fecha), lerpf(-.95, .10, fecha), 0); dedos["4_1"].rotation = Vector3(lerpf(.1, .35, fecha), lerpf(0, .25, fecha), 0); dedos["4_2"].rotation = Vector3(lerpf(.1, .45, fecha), 0, 0)

func treme(t: float, f: float) -> Vector3:
	return Vector3(sin(t * 61), sin(t * 73 + 1), sin(t * 67 + 2)) * f

func cam_c(de: Vector3, para: Vector3, fov := 60.0, rola := 0.0, sombra := 75.0) -> void:
	mirar(de, para, fov, sombra, Vector2(70, 330), .30, rola); cam.near = .12; cam.far = 1400

func gig(lugar: String, p: Vector3, giro := 0.0, fundo := Color("4A4844")) -> void:
	# coloca o cenario dos gigantes em volta da cidade: p = onde o nosso panetone esta, em metros
	if lugar != "": lu[lugar].visible = true
	giga.visible = true; gpos = p
	giga.basis = Basis(Vector3.UP, giro) * Basis.from_scale(Vector3.ONE * K)
	giga.position = -(giga.basis * p); amb.background_color = fundo
	sol.rotation_degrees = Vector3(-48, -38, 0)

func cam_g(de: Vector3, para: Vector3, fov := 45.0, rola := 0.0) -> void:
	mirar(giga.transform * de, giga.transform * para, fov, K * 5, Vector2(K * 6, K * 30), .25, rola); cam.near = 4; cam.far = K * 28

func claro(f: float) -> void:
	sol.light_energy = 1.45 * f; amb.ambient_light_energy = lerpf(.26, .62, f)

func balanco(t: float, f: float) -> void:
	for k: String in pr:
		if k.contains("cas") and not k.ends_with("casca") and not k.contains("telcasa") or k.contains("fundo") or k.contains("rico") or k.contains("pobre") or k.contains("alto"):
			pr[k].rotation = Vector3(sin(t * 7.3 + k.hash() % 7), 0, sin(t * 6.1 + k.hash() % 5)) * f

func abre(x: float) -> void:
	mL.position.x = -x; mR.position.x = x

var pl := 0
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	usa.clear(); cont = 0
	for k in pool:
		for x in pool[k]:
			if x is Node3D: x.visible = false
			else: x.raiz.visible = false
	for k in lu: lu[k].visible = false
	giga.visible = false; giga.basis = Basis.from_scale(Vector3.ONE * K); giga.position = Vector3.ZERO; mao.visible = false
	cid.visible = true; cid.transform = Transform3D.IDENTITY; pr.laco.visible = false
	mL.position = Vector3.ZERO; mR.position = Vector3.ZERO
	for k in pr: pr[k].scale = Vector3.ONE; pr[k].rotation = Vector3.ZERO
	pr.L_garagem.visible = false; pr.R_garagem.visible = false
	sol.rotation_degrees = Vector3(-40, -42, 0); amb.background_color = Color("A9A698"); claro(1.0)
	(mats.choc as ShaderMaterial).set_shader_parameter("tt", t)
	pl = 0
	while t >= CORTES[pl + 1] - .001: pl += 1
	var i: float = CORTES[pl]
	var u := clampf((t - i) / (minf(CORTES[pl + 1], 89.3) - i), 0, 1)
	call("p%d" % pl, t, t - i, u)
	for k in pool:                                                         # longe da lente: sem rosto nem sombra miuda
		if k[0] != "n": continue
		for b in pool[k]:
			if not b.raiz.visible: continue
			var d: float = b.raiz.global_position.distance_to(cam.position) / b.raiz.global_transform.basis.get_scale().x
			for q in ["iris", "sobrE", "sobrD"]: b.p[q].visible = d < 34
			if d < 1.0 and pl not in [3, 46, 40]: b.raiz.visible = false

func tel(p: Vector3, giro: float, ac: String, t: float, cr := "feliz") -> B:
	return npc("TEL", p, giro, ac, t, cr)
func suave(x: float) -> float:
	return smoothstep(0.0, 1.0, x)
func rua(t: float, n := 14, s := 1.0) -> void:                            # vida normal na avenida
	turba(n, -5.6, 5.6, -26, 26, ["andar", "conversar", "andar", "acenar", "andar"], t, ["feliz", "calmo"], 99, 0, s)
	ob("carro1", Vector3(2.0, .06, -14 + 3 * (t - CORTES[pl])), Vector3.ZERO); ob("carro3", Vector3(-2.1, .06, 20 - 3 * (t - CORTES[pl])), Vector3(0, PI, 0))

# ---------- BLOCO A
func corrida(t: float) -> float:
	return -10.0 + 7.5 * t
func p0(t: float, _s: float, _u: float) -> void:
	balanco(t, .055)
	var z := corrida(t)
	var b := tel(Vector3(.4 * sin(t * 3), .06, z), 0, "correr", t, "grito"); b.r("cabeca", -.1, -.7 * sin(t * 3.2))
	for k in 12: npc(TP[k % 7], Vector3((-1 if k % 2 else 1) * (1.5 + h(k, 1) * 3), .06, z - 3 - k * 1.3), 0, ["correr", "panico", "maoscabeca"][k % 3], t, ["grito", "susto"][k % 2])
	ob("cubo0", Vector3(-3.2, 1.0 + absf(sin(t * 6)) * 1.2, z - 5 + t * 2), Vector3(t * 7, t * 2, 0)); ob("carro0", Vector3(3.0, .06, z - 9), Vector3(0, .3 * sin(t * 8), 0))
	cam_c(Vector3(1.3 - .6 * t, .75, z + 3.5) + treme(t, .03), Vector3(.2, 1.75, z - 1), 66, .05 * sin(t * 8))
func p1(t: float, _s: float, u: float) -> void:                           # a grande revelacao
	p0(t, 0, 0)
	gig("M_mercado", Vector3(1.82, .76, .02), PI / 2)
	pr.laco.visible = true
	var w := pow(suave(u), 1.25)
	var z := corrida(t)
	var de := Vector3(.7, .8, z + 3.5).lerp(Vector3(-105, 120, 520), pow(w, 1.8))
	cam_c(de, Vector3(.2, 1.7, z - 1).lerp(Vector3(0, 36, 0), minf(1, w * 1.5)), lerpf(66, 46, w), 0, lerpf(75, 1000, w)); cam.near = lerpf(.12, 3, w); amb.fog_density = .12
	set_mao(Vector3(20, 175, 210).lerp(Vector3(0, 92, 14), suave((t - 2.3) / .8)), Vector3(.75, PI, 0), 5.6, 0)
func p2(t: float, s: float, _u: float) -> void:                           # a mao leva o mundo
	gig("M_mercado", Vector3(1.82, .76, .02), PI / 2); pr.laco.visible = true
	var f := suave((s - .05) / .35)
	var l := suave((s - .4) / .9)
	cid.position = Vector3(0, 62 * l, 120 * l); cid.rotation = Vector3(.10 * sin(s * 9) * l, 0, .10 * sin(s * 7) * l)
	set_mao(cid.position + Vector3(0, 90, 6), Vector3(.75, PI, 0), 5.6, f)
	balanco(t, .06 * l)
	cam_c(Vector3(-215, 40 + 20 * l, 265 + 60 * l), Vector3(10, 62 + 50 * l, 30 + 80 * l), 50, -.05, 800); cam.near = 3; amb.fog_density = .12
func p3(t: float, s: float, u: float) -> void:                            # o rosto do gigante na janela do mundo
	balanco(t, .05); amb.background_color = Color("5A5650")
	gig("", Vector3.ZERO, 0, Color("6A6660"))
	var g := npc("PAI", Vector3(.03, -1.33 + .04 * sin(s * 3), .60 - .07 * u), PI, "segurar", t, "feliz", 1.1, true); g.r("cabeca", .10, .12 * sin(s * 3), .06)
	sol.rotation_degrees = Vector3(-30, 160, 0)
	var b := tel(Vector3(2.9, .1, 7.5), -.4, "equilibrio", t, "grito"); b.r("cabeca", -.2, .8)
	for k in 9: npc(TP[k % 7], Vector3(-4.5 + k * 1.05, .06, 13 + 5 * h(k, 2)), 2.6 + h(k, 3), ["maoscabeca", "equilibrio", "panico"][k % 3], t, "grito")
	cam_c(Vector3(1.0, 1.5, 1.5) + treme(t, .04), Vector3(.5, 7.0 + u, 30), 72, .16 * sin(s * 3.5), 120)
func p4(t: float, s: float, u: float) -> void:                            # ele sai andando com a cidade nas maos
	var z := -2.5 + 1.25 * s
	gig("M_mercado", Vector3(0, .98 + .015 * sin(t * 10), z + .40)); pr.laco.visible = true
	npc("PAI", Vector3(0, 0, z), 0, "levar", t, "feliz", 1.12, true)
	npc("DONA", Vector3(-.95, 0, -3.4), 2.0, "conversar", t, "feliz", 1.0, true); npc("ENTREGA", Vector3(.95, 0, -4.2 + s), 0, "andar", t, "calmo", 1.08, true)
	cid.rotation.z = .06 * sin(t * 7)
	cam_g(Vector3(-.55 + .3 * u, .72, z + 1.75), Vector3(0, 1.12, z), 52, .05)
func p5(t: float, s: float, u: float) -> void:                            # voo sobre o bairro rico
	npc("DONA", Vector3(26, .1, 27), .3, "sombrinha", t); item(pool["nDONAfalse"][0], "sombrinha", Vector3(0, -.05, .05), Vector3(2.5, 0, 0))
	npc("AVO", Vector3(31, .1, 20.5), -.6, "acenar", t); npc("CHEF", Vector3(27.5, .1, 21), .8, "bandeja", t); npc("ENTREGA", Vector3(18, .1, 31 - 2 * s), PI, "andar", t); ob("carro2", Vector3(15 + 6 * s, .1, 20.2), Vector3(0, PI / 2, 0), 1.2)
	npc("MENINA", Vector3(29, .42, 25.5), 0, "nadar", t)
	cam_c(Vector3(2 + 7 * u, 13 - 4 * u, 46 - 5 * u), Vector3(25, 4.5, 16), 58, -.05)
func p6(t: float, s: float, u: float) -> void:                            # mansao de chocolate, de baixo para cima
	var c := npc("CHEF", Vector3(20.4 + .5 * s, .1, 32.6), .9, "andar", t, "calmo"); c.r("uarmD", -1.0, 0, -.12); c.r("farmD", -.6); item(c, "bandeja", Vector3(.05, -.02, .16), Vector3(1.6, 0, 0))
	ob("espreguica", Vector3(23.2, .05, 32.2), Vector3(0, .5, 0)); npc("AVO", Vector3(23.2, .42, 32.5), .5, "deitado", t, "riso")
	var d := npc("DONA", Vector3(18.6, .3, 30.6), .2, "sombrinha", t, "feliz"); item(d, "sombrinha", Vector3(0, -.05, .05), Vector3(2.5, 0, 0)); npc("ENTREGA", Vector3(16.9, .1, 31.8), -.2, "acenar", t)
	cam_c(Vector3(17.6 + 1.4 * u, .7 + .5 * u, 37.4 - 1.2 * u), Vector3(21.6, 2.6 + 2.4 * u, 26), 64, .04)
func p7(t: float, s: float, u: float) -> void:                            # bairro pobre, passeio lateral
	npc("FEIRA", Vector3(-18.2, .06, 31.2), .4, "varrer", t, "calmo"); item(pool["nFEIRAfalse"][0], "vassoura", Vector3(0, -.62, .06), Vector3(1.1, 0, 0))
	npc("CACHOS", Vector3(-19 - 3 * s, .06, 32.6), -1.6, "correr", t); npc("MENINA", Vector3(-17.4 - 3 * s, .06, 32.9), -1.6, "correr", t, "riso"); ob("passa", Vector3(-20.3 - 3 * s, .3 + .2 * absf(sin(t * 7)), 32.5), Vector3(0, 0, t * 7), .28)
	npc("DONA", Vector3(-23.2, .06, 29.6), 2.4, "segurateto", t, "calmo"); npc("AVO", Vector3(-26.4, .06, 28.5), .5, "cruzar", t, "bravo"); npc("ENTREGA", Vector3(-28.6, .06, 26.4), 1.0, "martelar", t, "forca"); item(pool["nENTREGAfalse"][0], "martelo", Vector3(0, -.10, .03), Vector3(1.5, 0, 0))
	cam_c(Vector3(-15.5 - 6 * u, 1.7 + .3 * u, 38.2), Vector3(-21 - 5 * u, 2.7, 25), 60)
func p8(t: float, s: float, u: float) -> void:                            # segurando a casa de cima para nao cair
	var q := .13 * sin(s * 4.2) + .05
	pr.L_alto0.rotation = Vector3(.05 * sin(s * 5), 0, q); pr.L_alto0.position = moldes.L_alto0.position + Vector3(-q * 2.2, 0, 0)
	npc("FEIRA", Vector3(-22.4, .06, 28.9), PI + .3, "segurateto", t, "forca"); npc("ENTREGA", Vector3(-24.6, .06, 29.3), PI - .1, "segurateto", t, "forca")
	npc("CACHOS", pr.L_alto0.position + Vector3(-q * 2.6, 2.75, .5), .4, "equilibrio", t, "susto"); npc("DONA", Vector3(-20.4, .06, 30.2), -2.2, "cintura", t, "bravo")
	cam_c(Vector3(-18.9 - .8 * u, .9, 34.6), Vector3(-23.6, 3.7, 25.5), 62, .05)
func p9(t: float, _s: float, u: float) -> void:                           # Tel, indignado
	var b := tel(Vector3(-17.6, .06, 11.2), .22, "cruzar", t, "fala_bravo"); b.r("cabeca", .02, -.10 + .12 * sin(t * 4), .09)
	npc("MENINA", Vector3(-23.5, .06, 14 - 1.2 * u), 2.6, "andar", t)
	cam_c(Vector3(-16.75, 1.30, 13.55 - .35 * u), Vector3(-17.45, 1.14, 11.2), 42)
func p10(t: float, s: float, u: float) -> void:                           # e a casa de uva-passa
	var w := suave(minf(1, s / 1.0))
	var b := tel(Vector3(-17.6, .06, 11.2), .22, "cruzar" if s < 1.05 else "cintura", t, "bravo"); b.r("cabeca", 0, .9 * suave((s - .3) / .3) * (1 - suave((s - 1.3) / .25)))
	var m := suave((s - 1.02) / .22); pr.L_telcasa.scale = Vector3(1 + .10 * m, 1 - .20 * m + .05 * sin(s * 26) * m * exp(-(s - 1.02) * 5), 1 + .08 * m)
	npc("AVO", Vector3(-13.6, .06, 8.4), -1.2, "conversar", t, "riso"); npc("DONA", Vector3(-13.4, .06, 6.9), -1.2, "apontar", t, "riso")
	cam_c(Vector3(-16.75, 1.30, 13.2).lerp(Vector3(-14.6, 2.3, 18.4), w), Vector3(-17.45, 1.14, 11.2).lerp(Vector3(-18.9, 1.9, 7), w), lerpf(42, 56, w))
func p11(t: float, s: float, u: float) -> void:
	rua(t, 26); npc("FEIRA", Vector3(-5.6, .2, 12), 1.5, "acenar", t); ob("barraca" if moldes.has("barraca") else "carro0", Vector3(8, .06, -3.8), Vector3(0, 1.57, 0))
	cam_c(Vector3(-9 + 5 * u, 27 - 6 * u, 47 - 4 * u), Vector3(0, 2, -4), 60, .03, 110)
func p12(t: float, s: float, u: float) -> void:                           # escola
	for k in 9: npc(["MENINA", "CACHOS"][k % 2], Vector3(-19.5 - k * .55 + 3.0 * s * -.5, .06, -1.5 - k * .5 - 3.4 * s + 2 * h(k, 1)), PI + .55, ["correr", "correr", "panico"][k % 3], t, "riso")
	npc("AVO", Vector3(-20.6, .06, -6.2), .6, "acenar", t)
	cam_c(Vector3(-16.6 - u, 1.1, 2.2), Vector3(-24.6, 4.2, -10), 66, -.04)
func p13(t: float, s: float, u: float) -> void:                           # hospital: a maca e de uma gota derretida
	var z := -13.0 - 4.5 * s
	var x := -14.8 - 1.4 * s
	ob("maca", Vector3(x, .06, z), Vector3(0, .3, 0)); ob("gota", Vector3(x, .92, z), Vector3(0, .3, .0), .42 * (1 + .04 * sin(t * 20)))
	npc("CHEF", Vector3(x - .45, .06, z - 1.5), PI + .3, "correr", t, "forca"); npc("ENTREGA", Vector3(x - .95, .06, z + .9), PI + .3, "correr", t, "forca"); npc("DONA", Vector3(-17.6, .06, -19.4), .6, "acenar", t, "susto")
	cam_c(Vector3(-13.3, 2.5 - .3 * u, -7.6 - 1.5 * u), Vector3(-17.4, 2.7, -21), 64, .04)
func praia(t: float) -> void:
	for k in 7:
		var p := Vector3(16.5 + k * 2.3, .38, -10.2 - 1.6 * sin(k * 2.1))
		ob("espreguica", p, Vector3(0, .3 * sin(k), 0)); npc(TP[(k * 2) % 7], p + Vector3(0, .36, .3), .3 * sin(k), "deitado", t, "riso"); ob("sombrinha", p + Vector3(.9, 0, 0), Vector3(.08, 0, .1 * sin(k)), 2.3)
	for k in 7: npc(TP[k], Vector3(23 + 2.6 * k, .55 + .12 * sin(t * 2 + k), -20 - 3.5 * h(k, 2) + .8 * sin(t + k)), 1.5 + k, "nadar", t, "riso")
	npc("CACHOS", Vector3(24, .38, -13.0), 2.2, "correr", t, "riso")
func p14(t: float, s: float, u: float) -> void:
	praia(t); ob("gota", Vector3(36, .6 + .1 * sin(t * 2), -24), Vector3(0, 0, .1 * sin(t * 2)), 1.0); npc("MENINA", Vector3(36, 3.1 + .1 * sin(t * 2), -24), -1.2, "acenar", t, "riso")
	cam_c(Vector3(18 + 3 * u, 5.0 - .6 * u, -9.3), Vector3(26.5, .2, -18.5), 62, .03)
func p15(t: float, s: float, u: float) -> void:                           # mergulha e volta de chocolate
	praia(t)
	if s < .38:
		var b := npc("ENTREGA", Vector3(30 - 2 * s, .5, -15 - 6.5 * s), PI + .3, "parado", t, "grito"); b.zerar(); b.mergulhar(s / .5)
	else:
		var b := npc("ENTREGA#", Vector3(28.8, -.55 + 1.0 * suave((s - .42) / .25), -17.6), .6, "cintura" if s > .7 else "esticar", t, "riso")
		for k in b.p:
			if k not in ["olhos", "iris"]: b.p[k].material_override = choco()
	for k in 14:
		var v := s - .36
		if v > 0 and v < .5: ob("poeira", Vector3(28.9 + cos(k * .9) * v * 5 * h(k, 3), .5 + (6 * h(k, 1) + 2) * v - 12 * v * v, -17.6 + sin(k * .9) * v * 5 * h(k, 4)), Vector3.ZERO, .075).material_override = choco()
	cam_c(Vector3(29.6, 2.5, -13.5 + .3 * u), Vector3(28.9, 1.25, -17.6), 50)
var _ch: StandardMaterial3D
func choco() -> Material:
	if _ch == null: _ch = StandardMaterial3D.new(); _ch.albedo_color = Color("4A2716"); _ch.roughness = .15; _ch.metallic_specular = .7
	return _ch
# ---------- BLOCO B
func p16(t: float, s: float, _u: float) -> void:
	rua(t, 12, 3)
	var z := 2.0 + 1.5 * s
	var b := tel(Vector3(.3, .06, z), .05, "andar", t, "fala_triste"); b.r("cabeca", .05, .18 * sin(t * 3)); b.r("uarmD", -.9 + .2 * sin(t * 6), 0, -.2); b.r("farmD", -1.0)
	npc("FEIRA", Vector3(-3.4, .06, z - 3), .6, "segurateto", t); npc("MENINA", Vector3(3.2, .06, z - 2.4), -.5, "comemorar", t, "riso")
	cam_c(Vector3(-.5, 1.25, z + 2.7), Vector3(.25, 1.18, z), 50)
func compras(t: float, s: float) -> void:
	for k in 9:
		var x := -.75 if k % 2 else .55
		var z := -5.5 + k * 1.05 + (.7 * s if k % 2 else -.6 * s)
		var tp: String = ["DONA", "AVO", "ENTREGA", "FEIRA", "MENINA", "CHEF", "AVO", "DONA", "ENTREGA"][k]
		var b := npc(tp, Vector3(x, 0, z), 0.0 if k % 2 else PI, "carro" if k % 3 == 0 else "levar", t, "feliz", 1.05 if tp != "MENINA" else .85, true)
		var f := 1.0 if k % 2 else -1.0
		if k % 3 == 0:
			ob("carrinho", Vector3(x, 0, z + .92 * f), Vector3(0, 0.0 if k % 2 else PI, 0), 1, giga); for q in 4: ob("caixinha%d" % (q % 2), Vector3(x - .10 + .21 * (q % 2), .56, z + (.80 + .24 * (q / 2)) * f), Vector3(0, q, 0), .9, giga)
		else: ob("caixinha%d" % (k % 2), Vector3(x, .92, z + .42 * f), Vector3(0, b.sem, 0), 1.0, giga)
func p17(t: float, s: float, u: float) -> void:
	cid.visible = false; gig("M_mercado", Vector3(1.82, .76, .02)); compras(t, s)
	cam_g(Vector3(.9 - .5 * u, 2.5 - .5 * u, 4.6 - .7 * u), Vector3(-.1, 1.05, -1.5), 56)
func p18(t: float, s: float, u: float) -> void:                           # moradores espiam os gigantes da beirada
	gig("M_mercado", Vector3(1.82, .76, .02), PI / 2, Color("5E5C58")); sol.rotation_degrees = Vector3(-40, -42, 0)
	for k in 4: npc(["AVO", "DONA", "FEIRA", "ENTREGA"][k], Vector3(.55 - .5 * (k % 2), 0, -1.5 + k * 1.0 + (.55 * s if k % 2 else -.5 * s)), 0.0 if k % 2 else PI, "levar", t, "feliz", 1.08, true); ob("caixinha%d" % (k % 2), Vector3(.55 - .5 * (k % 2), .95, -1.5 + k * 1.0 + (.55 * s + .42 if k % 2 else -.5 * s - .42)), Vector3.ZERO, 1.0, giga)
	for k in 11: npc(TP[k % 7], Vector3(-6 + 1.25 * k, .06, 38 + 1.6 * h(k, 1)), PI * (0 if k % 3 else .1), ["cabeca", "apontar", "segurateto", "maoscabeca"][k % 4] if k % 4 != 3 else "equilibrio", t, "susto")
	tel(Vector3(.6, .06, 35.6), .15, "cabeca", t, "susto")
	cam_c(Vector3(-2.6 + 1.6 * u, 1.3 + .5 * u, 29.5 + 1.2 * u), Vector3(2.0, 9.5 + 2 * u, 48), 70, .03, 500); amb.fog_density = .10
func p19(t: float, s: float, u: float) -> void:
	rua(t, 8, 5)
	tel(Vector3(.2, .06, 6), .1, "testa", t, "bravo")
	cam_c(Vector3(-.65, 1.35, 8.2 - .4 * u), Vector3(.2, 1.17, 6), 42, -.05)
func p20(t: float, s: float, u: float) -> void:                           # os gigantes esvaziam a prateleira
	cid.visible = false; gig("M_mercado", Vector3(1.82, .76, .02))
	for k in 4:
		var c := fposmod(s * 1.5 + k * .27, 1.0)
		var b := npc(["DONA", "ENTREGA", "AVO", "CHEF"][k], Vector3(.62, 0, 1.0 - k * .95), PI / 2 - 1.5 * suave(c * 1.4), "segurar", t, "feliz", 1.06, true)
		var g := b.raiz.rotation.y; b.r("uarmE", -1.25, 0, .1); b.r("uarmD", -1.25, 0, -.1); ob("caixinha%d" % (k % 2), b.raiz.position + Vector3(sin(g) * .48, 1.02 + .12 * sin(c * PI), cos(g) * .48), Vector3(0, g, 0), 1.0, giga)
		ob("carrinho", Vector3(-.30, 0, 1.0 - k * .95), Vector3(0, PI / 2, 0), 1, giga); for q in 5: ob("caixinha%d" % (q % 2), Vector3(-.42 + .24 * (q % 2), .56 + .22 * (q / 4), .92 - k * .95 + .2 * (q / 2 % 2)), Vector3(0, q, 0), .9, giga)
	cam_g(Vector3(-.95 + .3 * u, 1.75, 2.75 - .3 * u), Vector3(.5, .95, -.6), 54, -.04)
func p21(t: float, s: float, u: float) -> void:                           # a cidade vizinha indo embora
	gig("M_mercado", Vector3(1.82, .76, .02), PI / 2, Color("5E5C58")); sol.rotation_degrees = Vector3(-40, -42, 0)
	var l := suave(s / 1.1)
	var p := Vector3(70, -8 + 95 * l, 170 + 40 * l)
	ob("outro", p, Vector3(.1 * sin(s * 6), -.5, .12 * sin(s * 5))); set_mao(p + Vector3(0, 88, 0), Vector3(.75, PI - .5, 0), 5.6, 1)
	for k in 9: npc(TP[k % 7], Vector3(1 + 1.3 * k, .06, 38.4 + 1.4 * h(k, 1)), .5, ["acenar", "acenar", "cabeca"][k % 3], t, "susto")
	cam_c(Vector3(1.5, 2.0, 30.5), Vector3(26, 13 + 12 * l, 80), 68, -.04, 500); amb.fog_density = .10
func p22(t: float, s: float, u: float) -> void:                           # fila de carrinhos cheios
	cid.visible = false; gig("M_mercado", Vector3(1.82, .76, .02))
	for k in 5:
		var z := 1.6 - k * 1.75 + 1.5 * s
		var x := -.45 + .85 * (k % 2)
		npc(["DONA", "AVO", "CHEF", "FEIRA", "ENTREGA"][k], Vector3(x, 0, z - .95), 0, "carro", t, "feliz", 1.05, true); ob("carrinho", Vector3(x, 0, z), Vector3.ZERO, 1, giga)
		for q in 7: ob("caixinha%d" % ((q + k) % 2), Vector3(x - .10 + .21 * (q % 2), .56 + .23 * (q / 4), z - .22 + .23 * (q / 2 % 2)), Vector3(0, .3 * sin(q), 0), .92, giga)
	cam_g(Vector3(.05, .42 + .1 * u, 4.6), Vector3(-.05, .82, 0), 50, .03)
func p23(t: float, s: float, u: float) -> void:                           # a sombra chega
	var e := suave((s - .55) / .8); claro(1 - .55 * e)
	var b := tel(Vector3(.2, .06, 8), .05, "parado", t, "susto" if e > .3 else "calmo"); b.r("cabeca", -.55 * e, .1); b.cara("susto" if e > .3 else "calmo", t, Vector2(0, .9 * e))
	turba(12, -5, 5, -8, 5, ["conversar", "acenar", "andar"] if e < .3 else ["apontar", "cabeca"], t, ["feliz"] if e < .3 else ["susto"], .1, 0, 2)
	cam_c(Vector3(-.5, .95, 11.4 - 1.1 * u), Vector3(.2, 1.35, 8), 50, .03 * u)
func p24(t: float, s: float, u: float) -> void:                           # a mao entra na paisagem
	gig("", Vector3.ZERO, 0, Color("6E6A62")); claro(.55)
	set_mao(Vector3(40, 75, 230).lerp(Vector3(4, 42, 74), suave(u * 1.1)), Vector3(.35, PI - .1, .15), 6.0, .5 * u); sol.rotation_degrees = Vector3(-30, 160, 0)
	tel(Vector3(1.4, .06, 20), .1, "susto", t, "grito"); turba(14, -6, 7, 14, 34, ["apontar", "susto", "cabeca"], t, ["grito", "susto"], .1, 0, 4)
	cam_c(Vector3(-1, 1.2, 12.5), Vector3(1.5, 8.5, 34), 72, .06 * sin(s * 5), 250)
func p25(t: float, s: float, u: float) -> void:                           # o ceu desaparece
	gig("", Vector3.ZERO, 0, Color("2E2A28").lerp(Color("0E0C0C"), u)); claro(1 - .88 * suave((s - .1) / .7))
	var q := suave((s - .05) / .7); set_mao(Vector3(0, 58, 105).lerp(Vector3(-6, 20, 56), q), Vector3(-.2, PI, .1), 11.0, .35)
	turba(26, -5.5, 5.5, 2, 32, ["cabeca", "susto", "apontar", "equilibrio"], t, ["susto", "grito"], .05, 0, 6)
	tel(Vector3(0, .06, 11), .02, "apontar", t, "susto")
	cam_c(Vector3(-4 + 2 * u, 7.5 - 2 * u, -4 + 2.5 * u), Vector3(0, 9, 34), 70, 0, 250)
func p26(t: float, s: float, u: float) -> void:                           # terremoto
	claro(.62); balanco(t, .085); gig("", Vector3.ZERO, 0, Color("4A4640"))
	turba(16, -5, 5, 2, 20, ["equilibrio", "equilibrio", "panico"], t, ["grito", "susto"], 99, .8, 7); tel(Vector3(.9 + .5 * sin(s * 6), .06, 21.5), -.2, "equilibrio", t, "grito")
	ob("carro2", Vector3(-2 + 3 * sin(s * 4), .06, 13), Vector3(0, .6 * sin(s * 5), 0)); ob("cubo1", Vector3(-3 + 5 * u, .9 + absf(sin(s * 7)) * .8, 17), Vector3(0, 0, -s * 5))
	cam_c(Vector3(-1.6, 1.3, 27.5) + treme(t, .06), Vector3(.2, 2.6, 14), 66, .13 * sin(s * 6))
func p27(t: float, s: float, u: float) -> void:                           # boliche de uva-passa
	claro(.7); balanco(t, .06)
	var z := -4 + 21 * u
	ob("passa", Vector3(.4 * sin(s * 5), 2.4 + .6 * absf(sin(s * 9)), z), Vector3(z / 2.3, 0, .2), 2.4)
	for k in 9:
		var pz := 2.0 + k * 1.5
		var x := (-1.0 if k % 2 else 1.0) * (.6 + 1.6 * h(k, 2))
		var d := clampf((z + 3.2 - pz) / 5.0, 0, 1)
		var b := npc(TP[k % 7], Vector3(x + signf(x) * 3.2 * d, .06, pz + 2 * d), signf(x) * 1.2, "panico", t, "grito")
		if d > 0: b.zerar(); b.mergulhar(d)
	cam_c(Vector3(2.3, .8, 22.5) + treme(t, .05), Vector3(-.2, 1.9, 6), 62, -.07)
func carr(t: float, z: float, cr := "feliz") -> void:                     # nosso panetone no carrinho
	gig("M_mercado", Vector3(0, .56, z + .02)); npc("PAI", Vector3(0, 0, z - .98), 0, "carro", t, cr, 1.12, true); ob("carrinho", Vector3(0, 0, z), Vector3.ZERO, 1, giga); ob("caixinha1", Vector3(.0, .56, z - .28), Vector3(0, .2, 0), .8, giga); pr.laco.visible = true
	npc("DONA", Vector3(-.95, 0, z - 2.6), .3, "conversar", t, "feliz", 1.0, true); npc("ENTREGA", Vector3(.9, 0, z - 3.6), 2.8, "levar", t, "calmo", 1.05, true)
func p28(t: float, s: float, u: float) -> void:
	carr(t, -3.0 + 1.0 * s); balanco(t, .05)
	var w := pow(suave(u * 1.15), 1.3)
	tel(Vector3(1.0, .06, 30), .1, "equilibrio", t, "grito"); turba(8, -5, 5, 18, 28, ["equilibrio", "cabeca"], t, ["grito"], .1, 0, 3)
	cam_c(Vector3(2.5, 2.6, 36).lerp(Vector3(190, 210, 520), pow(w, 1.6)), Vector3(.4, 2.2, 28).lerp(Vector3(0, 60, -60), minf(1, w * 1.4)), lerpf(66, 52, w), 0, lerpf(120, 1500, w)); cam.near = lerpf(.2, 4, w); cam.far = 9000; amb.fog_density = .08; sol.rotation_degrees = Vector3(-48, -38, 0)
func p29(t: float, s: float, u: float) -> void:
	var z := -1.6 + 2.3 * s
	carr(t, z); cid.position = treme(t, 1.5)
	cam_g(Vector3(.72 - .2 * u, .16, z + 1.15) + treme(t, .004), Vector3(-.05, .60, z - .1), 58, .07)
func p30(t: float, s: float, u: float) -> void:                           # o prefeito pede calma
	balanco(t, .03); claro(.8)
	palanque(t, "discurso", "fala"); turba(20, -5, 5, .6, 3.6, ["cabeca", "equilibrio", "panico"], t, ["susto", "grito"], PI, 0, 1)
	cam_c(Vector3(1.9 - .7 * u, 2.35, 5.9 - .8 * u) + treme(t, .02), Vector3(0, 2.0, -2), 50, .03)
func faixa(b: B) -> void:
	var o := item(b, "faixa", Vector3.ZERO, Vector3.ZERO, "torso"); o.transform = o.transform * Transform3D(Basis.from_scale(Vector3(1.16, 1.0, 1.30)), Vector3.ZERO)
func palanque(t: float, ac: String, cr: String, q := 0.0) -> B:
	ob("caixote", Vector3(0, .05, -2)); ob("microfone", Vector3(-.42, .80, -1.60)); var b := npc("PREFEITO", Vector3(0, .80, -2), 0, ac, t, cr, 1.08); b.raiz.position += Vector3(2.8 * q, -.6 * q, -.6 * q); b.raiz.rotation.y = 1.5 * q; faixa(b); return b
func p31(t: float, s: float, u: float) -> void:
	balanco(t, .05); claro(.8); palanque(t, "discurso", "fala")
	turba(30, -5.5, 5.5, .8, 14, ["susto", "panico", "cabeca", "equilibrio"], t, ["grito", "susto"], PI, 0, 1)
	cam_c(Vector3(-.9, 3.3, -4.6) + treme(t, .02), Vector3(.3, 1.2, 5), 60, -.05)
func p32(t: float, s: float, u: float) -> void:                           # olha para os lados... e some
	claro(.85); balanco(t, .02)
	var q := suave((s - .58) / .2)
	var b := palanque(t, "cintura" if s < .5 else "correr", "feliz", q); b.r("cabeca", .03, .95 * sin(s * 11) if s < .55 else 1.2); b.cara("feliz", t, Vector2(.9 * sin(s * 11), 0))
	cam_c(Vector3(.35, 2.15, .6), Vector3(.1 + .5 * q, 2.0, -2), 46)
func p33(t: float, s: float, u: float) -> void:                           # caixa de bombons com pernas
	claro(.9); balanco(t, .03)
	var x := -4.2 + 4.8 * s
	var b := npc("PREFEITO", Vector3(x, .06, 7), PI / 2, "correr", t, "susto", 1.08); b.r("uarmE", 0, 0, .0); b.r("uarmD"); b.r("farmE", -.4); b.r("farmD", -.4)
	ob("bombons", Vector3(x, .60 + .07 * absf(sin(t * 11.5)), 7), Vector3(.05 * sin(t * 11), 0, .05 * sin(t * 12)), 1.0)
	b.quadril.position.y += .02
	letras_bombom(x, .60 + .07 * absf(sin(t * 11.5)))
	for k in 9: npc(TP[k % 7], Vector3(-5 + k * 1.25, .06, 3.2 - h(k, 2)), atan2(x + 5 - k * 1.25, 4.0), ["cintura", "conversar", "apontar"][k % 3] if k % 3 != 2 else "cruzar", t, ["bravo", "susto"][k % 2])
	cam_c(Vector3(x * .8 + .3, 1.05, 11.6), Vector3(x * .9 + .1, 1.15, 6), 48, .03)
func letras_bombom(x: float, y: float) -> void:
	var l: Label3D = pega("lbombom", func(): return letra("BOMBONS", cid, Vector3.ZERO, 0, .0042, Color("3A1A3A")))
	var o: Node3D = pool["obombonsfalse"][0]; l.visible = true; l.transform = o.transform * Transform3D(Basis.IDENTITY, Vector3(0, .37, .487))
# ---------- BLOCO C
func mao_faca(f: Node3D, e: float, d: float) -> void:                                # a mao do gigante fechada no cabo
	var m: Transform3D = giga.transform * f.transform
	var y := m.basis.z.normalized()
	set_mao(Vector3.ZERO, Vector3.ZERO, e, 1.0)
	var b := Basis(y * d, Vector3.UP, (y * d).cross(Vector3.UP)) * Basis.from_scale(Vector3.ONE * e)
	mao.transform = Transform3D(b, m * Vector3(0, .02, CABO) - b * Vector3(0, -3.75, 6.3))
func familia(t: float, ac := "comemorar", cr := "feliz") -> void:
	npc("PAI", Vector3(0, 0, -.86), 0, "garfo" if ac == "faca" else ac, t, cr, 1.14, true); npc("DONA", Vector3(-1.34, 0, -.1), PI / 2, "comemorar", t, "riso", 1.02, true); npc("MENINA", Vector3(1.34, 0, .12), -PI / 2, "comemorar", t, "riso", .92, true); npc("AVO", Vector3(-.72, 0, -.92), .3, "garfo", t, "feliz", 1.0, true); npc("CACHOS", Vector3(.80, 0, -.90), -.3, "acenar", t, "riso", .90, true)
func p34(t: float, s: float, u: float) -> void:
	gig("Z_cozinha", Vector3(0, .80, 0)); familia(t)
	cam_g(Vector3(-1.25 + .75 * u, 2.05 - .5 * u, 2.75 - .75 * u), Vector3(0, .98, -.1), 52)
func p35(t: float, s: float, u: float) -> void:                           # a faca, vista de dentro
	gig("", Vector3(0, .80, 0), 0, Color("5E5A52")); sol.rotation_degrees = Vector3(-30, 165, 0); claro(.85)
	var g := npc("PAI", Vector3(.02, 0, .92), PI, "garfo", t, "riso", 1.14, true); g.r("cabeca", .25, .1 * sin(t * 3))
	ob("faca", Vector3(.0, 1.06 - .10 * suave(u) + .01 * sin(t * 5), .30), Vector3(.16 + .1 * sin(t * 4), .5, 0), 1.0, giga)
	mao_faca(pool["ofacatrue"][0], 6.0, 1.0); g.p.uarmD.visible = false
	tel(Vector3(-1.0, .06, 20), .05, "susto", t, "grito"); turba(12, -5, 6, 15, 32, ["cabeca", "susto", "apontar"], t, ["grito", "susto"], .1, 0, 2)
	cam_c(Vector3(1.2, .9, 13.5), Vector3(-.5, 10 + 3 * u, 36), 74, -.05, 300); amb.fog_density = .1
func p36(t: float, s: float, u: float) -> void:                           # o corte
	gig("Z_cozinha", Vector3(0, .80, 0)); familia(t, "segurar", "riso")
	var d := suave(s / .32); var x := suave((s - .42) / .8); abre(9 * x); pr.L_casca.visible = true
	var im := exp(-maxf(0, s - .3) * 9) * float(s > .28)
	cid.position.y = -2.5 * im; ob("faca", Vector3(0, lerpf(1.20, .80, d * d) + .33 * suave((s - .75) / .45), .02), Vector3(.14 * (1 - d), 0, 0), 1.0, giga)
	mao_faca(pool["ofacatrue"][0], 6.0, -1.0); pool["nPAItrue"][0].p.uarmD.visible = false
	cam_g(Vector3(.40 - .15 * u, 1.24, 1.05 - .12 * u) + treme(t, .012 * im), Vector3(0, .93, 0), 44, .03)
func p37(t: float, s: float, u: float) -> void:                           # a avenida se abre
	var x := 1.6 + 3.8 * suave(u); abre(x); balanco(t, .06); amb.background_color = Color("1A1614")
	amb.background_color = Color("0E0B0A")
	for k in 26:
		var l := -1.0 if k % 2 else 1.0
		npc(TP[k % 7], Vector3(l * (x + .7 + 2.0 * h(k, 1) + 2.4 * s), .06, -14 + k * 1.35), l * (1.2 + .5 * h(k, 2)), ["panico", "correr", "maoscabeca"][k % 3], t, ["grito", "susto"][k % 2])
	tel(Vector3(-x - .55, .06, 19.5), 1.4, "equilibrio", t, "grito"); ob("carro3", Vector3(x + .2, .06 - 6 * s * s, 9), Vector3(0, .4, 1.2 * s))
	cam_c(Vector3(-1.5 + 2 * u, 9.5 + 2.5 * u, 32) + treme(t, .05), Vector3(0, .5, 9), 62, .05)
func p38(t: float, s: float, u: float) -> void:                           # meia garagem, meio carro
	abre(.5 + .9 * u); pr.L_garagem.visible = true; pr.R_garagem.visible = true; pr.L_garagem.position = Vector3(0, .06, 24); pr.R_garagem.position = Vector3(1.2 * u, .06 - 9 * pow(maxf(0, s - .85), 2), 24); pr.R_garagem.rotation.z = -.5 * maxf(0, s - .85)
	amb.background_color = Color("0E0B0A")
	var b := npc("FEIRA", Vector3(-2.75, .1, 31.0), .75 - .5 * suave((s - 1.1) / .2), "cabeca" if s < 1.1 else "cintura", t, "susto" if s < 1.1 else "bravo"); b.r("cabeca", 0, .9 if s < 1.1 else .15)
	npc("DONA", Vector3(-3.9, .1, 29.9), .9, "testa", t, "triste"); npc("AVO", Vector3(5.4, .06, 27), -.9, "acenar", t, "riso")
	cam_c(Vector3(-1.9 + .4 * u, 2.6, 37.6), Vector3(-1.0, 1.7, 25), 58, -.03)
func fatia(p: Vector3, t: float, ac: String) -> void:                     # a escola em cima da fatia
	ob("fatia", p); var e := ob("L_escola", p + Vector3(0, 7, 4), Vector3(0, -deg_to_rad(30), 0), .95)
	if e.get_child_count() == 0: letra("ESCOLA", e, Vector3(1.0, 2.78, 3.78).rotated(Vector3.UP, deg_to_rad(30)), 30, .0085)
	for k in 8: npc(["MENINA", "CACHOS"][k % 2], p + Vector3(-5.5 + 1.5 * k, 7.05, 10.5 + 3 * h(k, 1)), h(k, 2) * TAU if ac != "acenar" else .2 * k - .6, ac if k % 3 else "susto", t, ["grito", "susto"][k % 2], 1.0)
	npc("AVO", p + Vector3(3.2, 12.8, 5), 0, "equilibrio", t, "grito")
func p39(t: float, s: float, u: float) -> void:                           # a escola viaja na faca
	gig("Z_cozinha", Vector3(0, .80, 0)); abre(9); pr.L_escola.visible = false
	var p := Vector3(40, 45, 40).lerp(Vector3(198, 4, -114 + 236), suave(u)); p.y += 34 * sin(PI * suave(u))
	ob("faca", giga.transform.affine_inverse() * (p + Vector3(-12, -1.5, -30)), Vector3(0, .5, PI / 2), 1.0, giga); ob("prato", Vector3(.62, .800, .36), Vector3.ZERO, 1.0, giga)
	fatia(p, t, "equilibrio"); npc("MENINA", Vector3(.62, -.12, 1.0), PI, "comemorar", t, "riso", .95, true)
	cam_c(p + Vector3(-34, 26, 74), p + Vector3(0, 11, 0), 50, .10 * sin(s * 5), 900); cam.near = 1; cam.far = 9000; amb.fog_density = .05; sol.rotation_degrees = Vector3(-42, -30, 0)
func p40(t: float, s: float, u: float) -> void:                           # a crianca e o garfo
	gig("Z_cozinha", Vector3(0, .80, 0)); sol.rotation_degrees = Vector3(-38, 200, 0); cid.visible = true; mL.position.x = -900; mR.position.x = 1500
	var p := Vector3(198, 5, 116); fatia(p, t, "maoscabeca"); ob("prato", Vector3(.62, .800, .36), Vector3.ZERO, 1.0, giga)
	var c := npc("CACHOS", Vector3(.62, -.10, .86), PI, "parado", t, "feliz" if s < .7 else "riso", 1.0, true); c.r("cabeca", .30, .16 * sin(s * 4), .10); c.cara("feliz" if s < .8 else "susto", t, Vector2(0, -.9)); c.r("uarmD", -1.7, 0, .1); c.r("farmD", -1.0 + .25 * sin(s * 6)); item(c, "garfo", Vector3(0, -.08, .05), Vector3(-1.2, 0, 0))
	cam_c(p + Vector3(-26 + 8 * u, 20, -46), p + Vector3(4, 34 + 4 * u, 60), 66, .04, 900); cam.near = 1; cam.far = 9000; amb.fog_density = .05
# ---------- BLOCO D
func p41(t: float, s: float, u: float) -> void:
	abre(.6); amb.background_color = Color("8A8478")
	var id := s > .85
	tel(Vector3(-1.6, .06, 9), .12, "ideia" if id else "testa", t, "riso" if id else "bravo")
	turba(9, -6, 4.5, -7, 5, ["maoscabeca", "correr"], t, ["grito"], 1.4, 2.0, 5)
	cam_c(Vector3(-1.1, 1.3, 11.9 - .75 * suave(u)), Vector3(-1.6, 1.15 + .1 * float(id), 9), 46, -.03)
func p42(t: float, s: float, u: float) -> void:
	abre(.5); ob("caixote", Vector3(-1.5, .05, 5)); var b := tel(Vector3(-1.5, .80, 5), .3 * sin(s * 2), "ideia", t, "fala"); b.r("uarmE", -1.6 + .5 * sin(t * 7), 0, .5); b.r("farmE", -.5)
	for k in 30: var g := k * 2.4; var q := 2.0 + .23 * k; npc(TP[k % 7], Vector3(-1.5 + sin(g) * q, .06, 5 + cos(g) * q), g + PI, ["comemorar", "acenar", "conversar"][k % 3], t, ["riso", "feliz"][k % 2])
	var o := -.7 + .8 * u; cam_c(Vector3(-1.5 + 9.5 * sin(o), 4.6 - 1.4 * u, 5 + 9.5 * cos(o)), Vector3(-1.5, 1.6, 5), 56)
func mutirao(t: float, s: float, z0: float, v: float) -> void:
	for k in 5:
		var x: float = [-3.6, 3.4, -1.2, 1.6, 4.9][k] * 1.0
		var z := z0 - k * 3.6 + v * s
		var r2: float = [1.0, 1.25, .9, 1.1, .85][k]
		if z < 45: ob("passa", Vector3(x, .74 * 1.05 * r2, z), Vector3(z / (1.0 * r2), 0, .1 * k), r2)
		else: ob("passa", Vector3(x, .8 - 9 * pow((z - 45) / v, 2) * 2.2, z), Vector3(z, 0, 0), r2)
		for q in 3: npc(TP[(k * 3 + q) % 7], Vector3(x - .8 + .8 * q, .06, minf(z, 43.4) - 1.28 * r2 - .25), 0, "empurrar" if z < 45 else ["comemorar", "pular", "acenar"][q], t, "forca" if z < 45 else "riso")
func p43(t: float, s: float, u: float) -> void:
	mutirao(t, s, 17, 2.8); tel(Vector3(-5.4, .06, 13.4 + 2.8 * s), .4, "andar", t, "fala")
	cam_c(Vector3(-2.6, 3.0, 24.0 + 2.8 * s), Vector3(-.2, .9, 13.0 + 2.8 * s), 62, .03)
func p44(t: float, s: float, u: float) -> void:                           # caem pela beirada
	gig("Z_cozinha", Vector3(0, .80, 0)); mutirao(t, s, 41.5, 4.0); tel(Vector3(7.4, .06, 42), -1.0, "ideia", t, "riso")
	cam_c(Vector3(7.0 - 2 * u, 4.6, 53.0 - 1.5 * u), Vector3(.2, 3.5, 40), 50, .04, 300); cam.far = 9000; amb.fog_density = .05
func passinhas(t: float, n: int, c: Vector3, dir: float, v: float, e: float, s: float) -> void:   # uvas-passas com pernas em cima da toalha
	for k in n:
		var l := (h(k, 3) - .5) * 2.0
		var d := Vector3(sin(dir), 0, cos(dir)); var la := Vector3(cos(dir), 0, -sin(dir))
		var p := c + la * l * 30 + d * (v * s - k * 7.5) + la * 2 * sin(t * 3 + k)
		var b := npc(TP[k % 7], p, dir + .25 * sin(t * 2 + k), "correr", t + k * .13, "feliz", e); for q in ["uarmE", "uarmD"]: b.p[q].visible = false
		b.p.cabeca.visible = false
		ob("passa", p + Vector3(0, .50 * e + .06 * e * absf(sin(t * 11.5 + k)), 0), Vector3(.1 * sin(t * 12 + k), k, .1 * sin(t * 9 + k)), e * .55)
func p45(t: float, s: float, u: float) -> void:
	gig("Z_cozinha", Vector3(0, .80, 0)); sol.rotation_degrees = Vector3(-48, -20, 0)
	var g := npc("PAI", Vector3(-.05, 0, -.80), 0, "parado", t, "calmo" if s < .75 else "susto", 1.14, true); g.r("torso", .30 + .1 * suave(s)); g.r("cabeca", .22, .1 * sin(s * 5)); g.cara("calmo" if s < .75 else "susto", t, Vector2(-.3, -.9)); npc("DONA", Vector3(-1.34, 0, -.1), PI / 2, "conversar", t, "riso", 1.02, true); npc("MENINA", Vector3(1.34, 0, .12), -PI / 2, "garfo", t, "riso", .92, true)
	passinhas(t, 14, Vector3(22, 0, 122), -.75, 38, 6.5, s)
	cam_c(Vector3(-46 + 10 * u, 26, 205), Vector3(-4, 62, -20), 66, .04, 1500); cam.near = 2; cam.far = 9000; amb.fog_density = .05
func p46(t: float, s: float, u: float) -> void:                           # o grito
	cid.visible = false; gig("Z_cozinha", Vector3(0, .80, 0)); var g := npc("PAI", Vector3(0, .02 * absf(sin(t * 17)), -.86), 0, "susto", t, "grito", 1.14, true); g.r("cabeca", -.08, .16 * sin(t * 26), .05 * sin(t * 21))
	npc("DONA", Vector3(-.78, 0, -1.1), .7, "susto", t, "grito", 1.0, true); npc("CACHOS", Vector3(.74, 0, -1.0), -.7, "maoscabeca", t, "grito", .95, true)
	cam_g(Vector3(.16, 1.38, .72 - .42 * suave(s / .5)) + treme(t, .006), Vector3(0, 1.42, -.86), 50, .06 * sin(s * 9))
func p47(t: float, s: float, u: float) -> void:                           # "insetos"
	gig("Z_cozinha", Vector3(0, .80, 0)); passinhas(t, 16, Vector3(40, 0, 150), .9, 46, 6.0, s)
	var b := npc("TEL", Vector3(40, 0, 150) + Vector3(sin(.9), 0, cos(.9)) * (46 * s + 12), .9, "correr", t, "riso", 6.0); b.r("cabeca", 0, .4 * sin(s * 4))
	npc("PAI", Vector3(0, 0, -.95), 0, "susto", t, "grito", 1.14, true)
	cam_c(Vector3(98 + 34 * u, 10, 226), Vector3(38 + 40 * u, 12, 150), 56, -.05, 900); cam.near = 1; cam.far = 9000; amb.fog_density = .05
func p48(t: float, s: float, u: float) -> void:
	var b := tel(Vector3(0, .06, 27), .1, "comemorar", t, "riso"); b.r("cabeca", -.15, .1)
	turba(26, -6, 6, 12, 25.5, ["comemorar", "pular", "acenar"], t, ["riso", "feliz"], .05, 0, 2)
	cam_c(Vector3(-1.2, .8 + 1.2 * u, 31.4 + .8 * u), Vector3(0, 1.6, 25), 60, .05 * sin(s * 5))
func p49(t: float, s: float, u: float) -> void:                           # ele agarra e gira o corpo
	var g0 := .0 if s < .3 else -2.3 * suave((s - .3) / .3) + 4.6 * suave((s - .62) / .32)
	var p := Vector3(0, 0, -.86) + Vector3(sin(g0) * .44, .98, cos(g0) * .44)
	gig("Z_cozinha", p, 0); cid.rotation.y = g0; pr.laco.visible = true
	npc("PAI", Vector3(0, 0, -.86), g0, "segurar", t, "grito", 1.14, true); npc("DONA", Vector3(-1.34, 0, -.1), PI / 2, "susto", t, "grito", 1.02, true); npc("MENINA", Vector3(1.34, 0, .12), -PI / 2, "comemorar", t, "riso", .92, true); npc("AVO", Vector3(-.95, 0, -1.2), .6, "cabeca", t, "susto", 1.0, true)
	cam_g(Vector3(-1.0, 1.55, 1.45), Vector3(.0, 1.10, -.8), 56, .06 * sin(s * 7))
func p50(t: float, s: float, u: float) -> void:                           # janela afora
	var p := Vector3(.0, 2.55 + .75 * s - 1.1 * s * s, -.4 + 2.6 * s)
	gig("R_quintal", p, 0, Color("8FA0AC")); cid.rotation = Vector3(s * 3.2, .4, s * 1.4); pr.laco.visible = true
	npc("PAI", Vector3(.1, 1.12, -.55), 0, "esticar", t, "grito", 1.0, true); npc("AVO", Vector3(-2.6, 0, 1.4), 1.2, "apontar", t, "susto", 1.0, true)
	ob("papelao", Vector3(.1, 0, 2.3), Vector3.ZERO, 1.0, giga)
	cam_g(Vector3(.95, .95, 4.1), Vector3(0, 2.25, 0).lerp(Vector3(0, 2.0, 1.0), u), 56, -.05)
func p51(t: float, s: float, u: float) -> void:                           # queda com a camera presa na cidade
	gig("R_quintal", Vector3(.1, 2.5 - 2.0 * s, 2.0), 0, Color("8FA0AC")); sol.rotation_degrees = Vector3(-40, -42, 0)
	tel(Vector3(-1.2, 1.5 + .4 * sin(s * 8), 41.5), .1, "cair", t, "grito").raiz.rotation = Vector3(.5 * sin(s * 4), .2, .8 * sin(s * 5))
	for k in 15: npc(TP[k % 7], Vector3(-8 + 16 * h(k, 1), 1.5 + 7 * h(k, 2) + sin(s * 6 + k), 26 + 15 * h(k, 3)), k, "cair", t, "grito").raiz.rotation = Vector3(s * (3 * h(k, 4) - 1), k + s, s * 2 * h(k, 5))
	for k in 6: ob("cubo%d" % (k % 3), Vector3(-10 + 20 * h(k, 6), 2 + 9 * h(k, 7), 24 + 16 * h(k, 8)), Vector3(s * 5, k, s * 4), .8)
	ob("carro0", Vector3(5, 5 + s, 26), Vector3(s * 3, 1, s * 2)); balanco(t, .10)
	cam_c(Vector3(2.0, 3.4, 47.5) + treme(t, .08), Vector3(-.6, 2.9, 34), 72, .75 * sin(s * 3.4 + .4), 200); cam.far = 9000; amb.fog_density = .05
func p52(t: float, s: float, u: float) -> void:                           # cai dentro de uma caixa
	var q := minf(s, .20); var y := .62 - 15.5 * q * q if s < .20 else .0 + .10 * absf(sin((s - .20) * 9)) * exp(-(s - .2) * 6)
	gig("R_quintal", Vector3(.1, y, 2.3), 0, Color("8FA0AC")); ob("papelao", Vector3(.1, 0, 2.3), Vector3.ZERO, 1.0, giga); cid.rotation.z = .25 * exp(-s * 6) * sin(s * 20); pr.laco.visible = true
	for k in 22:
		var w := clampf((s - .18) / .5, 0, 1); var g := k * .2856
		if w > 0 and w < 1: ob("poeira", Vector3(.1 + cos(g) * (.25 + .6 * w), .10 + .28 * w * h(k, 1), 2.3 + sin(g) * (.25 + .5 * w)), Vector3.ZERO, .085 * sin(PI * w), giga).material_override = nevoa_po()
	cam_g(Vector3(-.75 + .2 * u, 1.05, 4.05) + treme(t, .02 * exp(-absf(s - .2) * 9)), Vector3(.1, .28, 2.3), 50)
var _po: StandardMaterial3D
func nevoa_po() -> Material:
	if _po == null: _po = StandardMaterial3D.new(); _po.albedo_color = Color(.70, .62, .52, .22); _po.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return _po
# ---------- BLOCO E
func p53(t: float, s: float, u: float) -> void:
	var lv := suave((s - .1) / .5)
	for k in 20:
		var b := npc(TP[k % 7], Vector3(-5.5 + 11 * fposmod(k * .618, 1.0), .06, 10 + k * .8), .1 * sin(k), "deitado" if s < .25 + .3 * h(k, 1) else "comemorar", t, "susto" if s < .3 else "riso")
	tel(Vector3(.2, .06, 27.6), .1, "cabeca" if s < .4 else "esticar", t, "riso")
	cam_c(Vector3(1.8 - 1.2 * u, 1.0 + 2.6 * lv, 32.5), Vector3(0, 1.5, 22), 58)
func p54(t: float, s: float, u: float) -> void:                           # casas novas brotando
	for k in 5:
		for l in ["L_casa", "R_casb"]:
			var w := clampf((s - .12 * k - (.06 if l[0] == "R" else 0.0)) / .42, 0, 1); pr[l + str(k)].scale = Vector3(1, maxf(.02, w * (1 + .35 * sin(w * PI) * (1 - w) * 2)), 1)
	for k in 14:
		var x := (-1.0 if k % 2 else 1.0) * 5.9
		var b := npc(TP[k % 7], Vector3(x, .2, 17 - k * 1.7), -signf(x) * -1.5, "martelar" if k % 3 else "acenar", t, "forca" if k % 3 else "riso"); if k % 3: item(b, "martelo", Vector3(0, -.10, .03), Vector3(1.5, 0, 0))
	for k in 3: npc(TP[k + 2], Vector3(-3.2 + 2.2 * k, .06, 12 - 2 * k + 2.4 * s), 1.35, "empurrar", t, "forca"); ob("cubo%d" % k, Vector3(-2.0 + 2.2 * k + .0 * s, .65, 12.2 - 2 * k + 2.4 * s), Vector3.ZERO, .9)
	tel(Vector3(2.2, .06, 17.5), -.5, "ideia", t, "riso")
	cam_c(Vector3(-2.5 + 2 * u, 2.4 + 3.6 * u, 24.5), Vector3(0, 3.4, 3), 64)
func p55(t: float, s: float, u: float) -> void:                           # lojas abrindo
	npc("CHEF", Vector3(5.6, .2, 9.4), -1.2, "acenar", t, "riso"); npc("DONA", Vector3(5.2, .2, 11.6), -.9, "conversar", t, "riso"); npc("AVO", Vector3(4.4, .2, 12.4), 1.4, "conversar", t); npc("MENINA", Vector3(4.6 + s, .2, 6.6), 1.4, "correr", t, "riso"); npc("CACHOS", Vector3(4.0 + s, .2, 5.6), 1.4, "correr", t, "riso"); npc("FEIRA", Vector3(5.8, .2, 2.4), -1.3, "varrer", t); item(pool["nFEIRAfalse"][0], "vassoura", Vector3(0, -.62, .06), Vector3(1.1, 0, 0))
	for k in 6: npc(TP[(k + 3) % 7], Vector3(3.2 - .9 * (k % 2), .06, 9 - 3 * k + 1.4 * s), 0, "andar", t, "feliz")
	ob("placa", Vector3(3.5, .1, 13.6), Vector3(0, -.4, 0), .8); var l: Label3D = pega("laberto", func(): return letra("ABERTO", cid, Vector3.ZERO, 0, .0085, Color("6A2A24"))); l.visible = true; l.position = Vector3(3.5, .1, 13.6) + Vector3(0, 1.56, .055).rotated(Vector3.UP, -.4); l.rotation.y = -.4
	cam_c(Vector3(1.2, 1.5, 19.6 - 2.2 * u), Vector3(5.6, 1.9, 8.5), 58, .03)
func confete(t: float, c: Vector3, n := 46) -> void:
	for k in n: ob("cubo%d" % (k % 3), c + Vector3(-5 + 10 * h(k, 1), 6 - fposmod(t * 2.2 + 7 * h(k, 2), 6.0), -3 + 7 * h(k, 3)), Vector3(t * 5 + k, k, t * 3), .055)
func p56(t: float, s: float, u: float) -> void:                           # prefeita nova
	ob("caixote", Vector3(0, .05, -2)); ob("microfone", Vector3(.5, .80, -1.60)); var b := npc("DONA", Vector3(0, .80, -2), 0, "esticar" if s < .6 else "acenar", t, "riso", 1.05); faixa(b); confete(t, Vector3(0, 0, -1))
	turba(24, -5.2, 5.2, .4, 3.4, ["comemorar", "pular", "acenar"], t, ["riso"], PI, 0, 1)
	cam_c(Vector3(-1.5 + .9 * u, 2.9 + .2 * u, 3.0), Vector3(0, 1.85, -2), 54, -.04)
func p57(t: float, s: float, u: float) -> void:                           # o antigo espia da caixa
	var y := .95 * suave(s / .22) - .95 * suave((s - .72) / .12)
	var b := npc("PREFEITO", Vector3(-3.4, -.78 + y, 6), .35, "segurar", t, "susto", 1.08); b.dois(-.6, .1, -1.6); b.r("cabeca", 0, .8 * sin(s * 9)); b.cara("bravo", t, Vector2(.9 * sin(s * 9), 0))
	ob("bombons", Vector3(-3.4, .06, 6), Vector3(0, .35, 0)); confete(t, Vector3(0, 0, 0), 24); turba(12, -5, 5, -4, 3, ["comemorar", "pular"], t, ["riso"], PI, 0, 4)
	cam_c(Vector3(-2.2, 1.25, 9.8 - .5 * u), Vector3(-3.2, 1.05, 6), 46)
func p58(t: float, s: float, u: float) -> void:                           # manha seguinte
	sol.light_color = Color(1, .80, .56); var o := s > .95
	var b := tel(Vector3(-17.3, .06, 10.4 + .5 * minf(s, .8)), .35, "esticar" if s < .8 else "parado", t, "riso" if not o else "susto"); if o: b.r("cabeca", -.5 * suave((s - .9) / .3), .1); b.cara("susto", t, Vector2(0, .9))
	npc("MENINA", Vector3(-22.6, .06, 13 - s), 2.5, "andar", t); npc("AVO", Vector3(-13.6, .06, 7.4), -1.0, "varrer", t)
	cam_c(Vector3(-15.6, 1.1, 14.9 - .5 * u), Vector3(-17.6, 1.55, 9.5), 52)
func caixona(t: float, p: Vector3) -> void:                               # nossa cidade no meio de dezenas
	ob("papelao", p, Vector3.ZERO, 1.42, giga)
	for i in 7:
		for j in 6:
			if i == 3 and j == 5: continue
			ob("chocotone" if (i * 5 + j * 3) % 11 == 4 or (i == 4 and j == 5) else "outro", (Vector3(p.x - 1.17 + i * .39, p.y, p.z - .98 + j * .39) - gpos) * K, Vector3(0, .3 * sin(i * 3 + j), 0))
func p59(t: float, s: float, u: float) -> void:
	sol.light_color = Color(1, .84, .64); var w := pow(suave(u * 1.12), 1.15)
	gig("R_quintal", Vector3(.1, 0, 2.3 + .97), 0, Color("8FA0AC")); caixona(t, Vector3(.1, 0, 2.3))
	var b := tel(Vector3(0, .06, 38), .1, "parado", t, "susto"); b.r("cabeca", -.6, .1); rua(t, 10)
	var c := [Vector3(.8, 1.7, 42), Vector3(3, 25, 61), Vector3(12, 200, 73), Vector3(60, 720, 470)]   # sai pela janela e passa por cima da borda da caixa
	var de: Vector3 = c[0].lerp(c[1], pow(w / .22, 1.5)) if w < .22 else c[1].lerp(c[2], (w - .22) / .16) if w < .38 else c[2].lerp(c[3], pow((w - .38) / .62, 1.25))
	cam_c(de, Vector3(0, 1.6, 36).lerp(Vector3(0, 0, -190), pow(w, 1.1)), lerpf(60, 54, w), 0, lerpf(120, 1900, w)); cam.near = lerpf(.2, 6, w); cam.far = 9000; amb.fog_density = .06
func p60(t: float, s: float, u: float) -> void:                           # sobrevoo da caixa
	gig("R_quintal", Vector3(.1, 0, 3.27), 0, Color("8FA0AC")); caixona(t, Vector3(.1, 0, 2.3)); sol.rotation_degrees = Vector3(-52, -35, 0)
	var p := Vector3(.49, .55 - .52 * suave(s / 1.1), 2.3 - .2); ob("outro", (p - gpos) * K + Vector3(0, 6, 0), Vector3(0, .4, .1 * sin(s * 6))); set_mao((p - gpos) * K + Vector3(0, 95 + 90 * suave((s - 1.15) / .5), 0), Vector3(.85, PI * .75, 0), 5.6, 1 - suave((s - 1.1) / .2))
	cam_g(Vector3(-1.05 + .75 * u, .82 + .10 * u, 3.75 - .5 * u), Vector3(.0 + .25 * u, .06, 2.2), 50, .06)
func p61(t: float, s: float, u: float) -> void:                           # doacao: a caixa vai embora
	var z := -1.5 + 1.1 * s
	gig("F_salao", Vector3(0, .82, z + .97), 0, Color("3A3230")); caixona(t, Vector3(0, .82 + .012 * sin(t * 10), z)); placa_g("DOAÇÃO", Vector3(0, .98, z + 1.245), .0032)
	for l in [-1, 1]: npc("PAI" if l < 0 else "CHEF", Vector3(l * 1.86, 0, z), -l * PI / 2, "levar", t, "feliz", 1.12, true); npc(["AVO", "DONA"][int(l > 0)], Vector3(l * 1.0, 0, z - 1.75), 0, "levar", t, "riso", 1.08, true)
	cam_g(Vector3(-.95 + .5 * u, 1.55, z + 4.9), Vector3(0, 1.12, z), 52, .03)
func placa_g(tx: String, p: Vector3, px: float) -> void:
	var l: Label3D = pega("lg" + tx, func(): return letra(tx, giga, Vector3.ZERO, 0, px, Color("4A2A1A"))); l.visible = true; l.position = p
func p62(t: float, s: float, u: float) -> void:                           # quinhentos convidados
	cid.visible = false; gig("F_salao", Vector3.ZERO, 0, Color("3A3230"))
	for k in 104:
		var m := k % 8; var x: float = -4.5 + 3.0 * (m / 2) + (.85 if m % 2 else -.85); var f := -PI / 2 if m % 2 else PI / 2
		npc(TP[(k * 5 + k / 8) % 7], Vector3(x, 0, 5.2 - (k / 8) * .98), f + .5 * sin(k), ["comemorar", "garfo", "conversar", "acenar", "pular"][(k * 3) % 5], t, ["riso", "feliz"][k % 2], .98 + .14 * h(k, 1), true)
	cam_g(Vector3(1.6 - 1.4 * u, 2.6 + 1.3 * u, 9.4 - .6 * u), Vector3(0, 1.9 - .1 * u, -3), 60)
func p63(t: float, s: float, u: float) -> void:                           # todos de garfo na mao olhando para nos
	gig("F_salao", Vector3(0, .82, 0), 0, Color("3A3230")); mL.position.x = -9000; mR.position.x = 9000
	for k in 9:
		var g := -1.1 + k * .275; var b := npc(["AVO", "PAI", "DONA", "CACHOS", "FEIRA", "CHEF", "MENINA", "ENTREGA", "DONA"][k], Vector3(sin(g) * 1.25, 0, -cos(g) * 1.25), -g, "garfo", t, "riso", 1.05, true); b.r("torso", .34 + .12 * u); b.r("uarmD", -.45, 0, -.55); b.r("farmD", -1.9); b.r("uarmE", .1, 0, .3); b.r("farmE", -.4); b.r("cabeca", .12, .1 * sin(t * 3 + k)); item(b, "garfo", Vector3(0, -.08, .04), Vector3(-1.4, 0, 0))
	cam_g(Vector3(0, .92, .42 - .12 * u), Vector3(0, 1.26, -1.2), 66, .05 * sin(s * 4))
func vizinho_choc() -> void:
	gig("", Vector3.ZERO, 0, Color("9A8C78")); ob("chocotone", Vector3(46, -6, 182), Vector3(0, PI + .5, 0)); ob("outro", Vector3(-40, -6, 235), Vector3(0, PI - .2, 0)); ob("outro", Vector3(215, -6, 250), Vector3(0, PI + .6, 0)); sol.rotation_degrees = Vector3(-36, 205, 0); amb.ambient_light_energy = .85
func p64(t: float, s: float, u: float) -> void:                           # indignado
	var b := tel(Vector3(0, .06, 30), .12, "cintura" if s < 1.2 else "cruzar", t, "fala_bravo"); b.r("cabeca", .02, .16 * sin(t * 5), .08 * sin(t * 2.5))
	npc("AVO", Vector3(-2.6, .06, 25.5), .4, "testa", t, "triste"); npc("MENINA", Vector3(2.5, .06, 25), -.3, "cabeca", t, "susto"); turba(8, -6, 6, 12, 22, ["maoscabeca", "conversar"], t, ["susto"], 1.5, 1.2, 3)
	cam_c(Vector3(.75, 1.32, 32.7 - .75 * u), Vector3(.05, 1.15, 30), 44, .03)
func p65(t: float, s: float, u: float) -> void:                           # e olha para o chocotone ao lado
	vizinho_choc(); var b := tel(Vector3(-.55, .06, 39.3), PI + .1, "cruzar", t, "fala_bravo")
	b.r("cabeca", .02, .14 * sin(t * 5), .09)
	cam_c(Vector3(-.62, 1.34, 36.5 + .35 * u), Vector3(-.32, 1.42, 39.3), 46, 0, 500); amb.fog_density = .05
