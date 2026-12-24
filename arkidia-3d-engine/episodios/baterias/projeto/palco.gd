extends "res://mundo.gd"
# Palco dos episodios WORLDS 3D: cada quadro pede quem precisa (npc, ob, cabo, texto, medidor); o resto fica escondido.
const B := preload("res://atos2.gd")
const TP := ["MENINA", "CACHOS", "FEIRA", "ENTREGA", "AVO", "DONA", "CHEF"]
var cid := Node3D.new()
var sets := {}
var pool := {}
var usa := {}
var cont := 0
var pl := 0
var fonte: FontFile
var pil_e := 1.0
var niv := []
var ceu := MeshInstance3D.new()
var ceus := {}
func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	if n in ["janela", "vidro"]:
		var c := "float d = length(w.xz-foco); float on = smoothstep(onda,onda-4.,d); "
		if n == "janela": c += "ALBEDO = vec3(0.); EMISSION = COLOR.rgb*mix(.05,1.,on);"
		else: c += "float r = fract(sin(dot(floor(w*vec3(.55,.36,.55)),vec3(12.9,78.2,37.7)))*437.5); ALBEDO = COLOR.rgb; EMISSION = vec3(1.,.72,.34)*on*noite*step(.25,r)*1.35; ROUGHNESS=.22; SPECULAR=.6;"
		mats[n] = shader("shader_type spatial; uniform float onda = 999.; uniform float noite = 0.; uniform vec2 foco = vec2(0.); varying vec3 w; void vertex(){ w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; } void fragment(){ " + c + " }")
		return mats[n]
	if n in ["brilho", "carga"]:
		var s := StandardMaterial3D.new(); s.vertex_color_use_as_albedo = true; s.vertex_color_is_srgb = not compat(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mats[n] = s
		return s
	return super.material(n)
func iniciar(libs: Array) -> void:
	ler(); luz(); add_child(cid)
	for x in libs: carregar(x)
	fonte = FontFile.new(); fonte.data = FileAccess.get_file_as_bytes(a.lib + "/Anton.ttf")
	for k: String in moldes:
		if k.begins_with("A_") or k.begins_with("S_"):
			var o := peca(k, cid); o.position = moldes[k].position; sets[k] = o
	var e := SphereMesh.new(); e.radius = 320; e.height = 640; e.radial_segments = 16; e.rings = 8; ceu.mesh = e; ceu.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(ceu)
	for c in ["E23A2C", "F2A62E", "46C45C", "3FD0F0", "F7D24A"]:
		var s := StandardMaterial3D.new(); s.albedo_color = Color(c); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; niv.append(s)
func _process(d: float) -> void:
	if a.has("lista") and int(a.ini) != -7: a.fim = str(a.lista.split(",").size() - 1); a.ini = "-7"; quadro = 0
	super._process(d)
func pega(ch: String, faz: Callable) -> Variant:
	if not pool.has(ch): pool[ch] = []
	var i: int = usa.get(ch, 0)
	usa[ch] = i + 1
	if i >= pool[ch].size(): pool[ch].append(faz.call())
	return pool[ch][i]
func h(i: float, k: float) -> float:
	return fposmod(sin(i * 12.9898 + k * 78.233) * 43758.5453, 1.0)
func suave(x: float) -> float:
	return smoothstep(0.0, 1.0, x)
func npc(tipo: String, p: Vector3, giro: float, ac: String, t: float, cr := "feliz", pct := -2.0, e := 0.0) -> B:
	var b: B = pega("n" + tipo, func(): var x := B.new(moldes, tipo); cid.add_child(x.raiz); return x)
	cont += 1
	b.sem = cont * 1.37; b.raiz.visible = true; b.topo = .84
	b.pct = floorf(8 + 90 * h(cont, pl + 2)) if pct == -2.0 else pct
	b.raiz.scale = Vector3.ONE * (e if e > 0 else (.80 if tipo in ["MENINA", "CACHOS"] else 1.0))
	b.raiz.rotation = Vector3(0, giro, 0); b.raiz.position = p
	for q in ["uarmE", "uarmD"]: b.p[q].visible = true
	b.cara(cr, t); b.ato(ac, t)
	return b
func tel(p: Vector3, giro: float, ac: String, t: float, cr := "feliz", pct := 3.0) -> B:
	return npc("TEL", p, giro, ac, t, cr, pct)
func ob(nome: String, p: Vector3, rot := Vector3.ZERO, e := 1.0) -> MeshInstance3D:
	var o: MeshInstance3D = pega("o" + nome, func(): return peca(nome, cid))
	o.visible = true; o.position = p; o.rotation = rot; o.scale = Vector3.ONE * e
	return o
func junta(b: B, q: String) -> Transform3D:
	var m: Transform3D = b.raiz.transform * b.quadril.transform
	var cad := []
	while q != "": cad.push_front(q); q = b.PAI[q]
	for x in cad: m = m * b.p[x].transform
	return m
func item(b: B, nome: String, p: Vector3, rot := Vector3.ZERO, q := "maoD", e := 1.0) -> MeshInstance3D:
	var o := ob(nome, Vector3.ZERO); o.transform = junta(b, q) * Transform3D(Basis.from_euler(rot) * Basis.from_scale(Vector3.ONE * e), p); return o
func mao(b: B, l := "D") -> Vector3:
	return junta(b, "mao" + l) * Vector3(0, -.10, .02)
func cabo(p: Vector3, q: Vector3, folga := .5, n := 7, cor: Material = null) -> void:
	var ant := p
	for i in n:
		var u := (i + 1.0) / n
		var x := p.lerp(q, u) - Vector3(0, folga * 4 * u * (1 - u), 0); x.y = maxf(x.y, .05)
		var d := x - ant; var o := ob("fio", ant); o.basis = Basis.looking_at(-d.normalized(), Vector3.RIGHT if absf(d.normalized().y) > .95 else Vector3.UP) * Basis.from_scale(Vector3(1, 1, d.length())); o.material_override = cor
		ant = x
func texto(tx: String, p: Vector3, giro: float, px: float, cor := Color("EFE6D0"), rx := 0.0, contorno := 0) -> Label3D:
	var l: Label3D = pega("t", func():
		var x := Label3D.new(); x.font = fonte; x.font_size = 64; x.shaded = false; x.double_sided = false; cid.add_child(x); return x)
	l.visible = true; l.text = tx; l.outline_size = contorno; l.outline_modulate = Color("14161A"); l.pixel_size = px; l.modulate = cor; l.position = p; l.rotation = Vector3(rx, giro, 0); l.render_priority = 0; return l
func medidor(p: Vector3, pct: float, e: float, t: float) -> void:           # bateria 3D virada para a lente
	var g := atan2(cam.position.x - p.x, cam.position.z - p.z)
	if pct > 100: p += Vector3(sin(t * 47), sin(t * 53), 0) * .012 * e * minf(3, pct / 200)
	var o := ob("pilha", p, Vector3(0, g, 0), e)
	var c := ob("carga", o.transform * Vector3(-.325, 0, 0), Vector3(0, g, 0)); var k := clampf(pct / 100, .07, 1)
	c.scale = Vector3(.65 * k * e, e, e); c.visible = pct > 0 and not (pct <= 5 and fposmod(t * 3.2, 1) < .4)
	c.material_override = niv[0 if pct <= 15 else 1 if pct <= 45 else 2 if pct <= 100 else 3 if pct < 900 else 4]
	texto("%d%%" % int(pct), o.transform * Vector3(0, -.005, .10), g, .0042 * e * (1.0 if pct < 1000 else .85), Color.WHITE if pct > 15 else Color("FFB0A0") if pct > 0 else Color("FF5A4A"), 0, 18)
func turba(n: int, x0: float, x1: float, z0: float, z1: float, ac: Array, t: float, cr: Array, dir := 99.0, vel := 0.0, s := 0.0, pct := -2.0) -> void:
	for i in n:
		var u := (i + .5) / n
		var p := Vector3(lerpf(x0, x1, fposmod(i * .618 + s * .13, 1.0)), .06, lerpf(z0, z1, u) + h(i, s + 3) - .5)
		if absf(p.x) > 3.95: p.y = .2
		var g := dir + (h(i, s + 5) - .5) * .5 if dir < 90 else h(i, s + 4) * TAU
		p += Vector3(sin(g), 0, cos(g)) * vel * (.8 + .4 * h(i, s + 6)) * t
		npc(TP[(i * 3 + int(s)) % 7], p, g, ac[i % ac.size()], t, cr[i % cr.size()], pct)
func faiscas(p: Vector3, t: float, n: int, r: float, e: float) -> void:
	for k in n:
		var q := floorf(t * 14) + k * 7.0
		ob("raio", p + Vector3(h(q, 1) - .5, h(q, 2) - .5, h(q, 3) - .5) * 2 * r, Vector3(0, h(q, 5) - .5, h(q, 4) * TAU), e * (.5 + h(q, 6)))
func treme(t: float, f: float) -> Vector3:
	return Vector3(sin(t * 61), sin(t * 73 + 1), sin(t * 67 + 2)) * f
func cam_c(de: Vector3, para: Vector3, fov := 60.0, rola := 0.0, sombra := 60.0) -> void:
	mirar(de, para, fov, sombra, Vector2(60, 260), .35, rola)
func cena(v: Array) -> void:                                               # quais cenarios aparecem
	for k: String in sets: sets[k].visible = (k.begins_with("A_") and "A" in v) or k in v
func noite(k: float, onda := 0.0, foco := Vector2.ZERO) -> void:
	sol.light_energy = lerpf(1.45, .20, k); sol.light_color = Color(1, .87, .68).lerp(Color(.55, .68, 1), k); amb.ambient_light_energy = lerpf(.62, .30, k); amb.background_color = Color("9CB2C0").lerp(Color("10151F"), k); amb.fog_light_color = Color("9CA8B2").lerp(Color("131A26"), k)
	for n in ["janela", "vidro"]:
		var m: ShaderMaterial = material(n); m.set_shader_parameter("onda", lerpf(999, onda, float(k > 0))); m.set_shader_parameter("noite", k); m.set_shader_parameter("foco", foco)
func interno(fundo: String, sol_x := -52.0, sol_y := -28.0) -> void:
	amb.background_color = Color(fundo); amb.fog_light_color = Color(fundo); sol.rotation_degrees = Vector3(sol_x, sol_y, 0); sol.light_energy = 1.15; amb.ambient_light_energy = .85
func limpar() -> void:
	for k in sets: sets[k].position = moldes[k].position
	usa.clear(); cont = 0; pil_e = 1.0; sol.rotation_degrees = Vector3(-42, -38, 0); noite(0)
	for k in pool:
		for x in pool[k]:
			if x is Node3D: x.visible = false
			else: x.raiz.visible = false
func pintar_ceu() -> void:                                                 # a cor de fundo do Godot chega um quadro atrasada no corte: ceu proprio
	var c := amb.background_color.to_html()
	if not ceus.has(c):
		var s := StandardMaterial3D.new(); s.albedo_color = amb.background_color; s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.disable_fog = true; ceus[c] = s
	ceu.material_override = ceus[c]; ceu.position = cam.position
func fechar(t: float) -> void:                                             # medidores acima da cabeca; longe da lente: sem rosto
	pintar_ceu()
	for k: String in pool.keys():
		if k[0] != "n": continue
		for b: B in pool[k]:
			if not b.raiz.visible: continue
			var c: Vector3 = b.p.cabeca.global_position
			var d := c.distance_to(cam.position)
			for q in ["iris", "sobrE", "sobrD"]: b.p[q].visible = d < 30
			if d < .7: b.raiz.visible = false; continue
			if b.pct >= 0: medidor(c + Vector3(0, b.topo * b.raiz.scale.y, 0), b.pct, pil_e * clampf(d / 9.0, .86, 2.3), t + b.sem)
