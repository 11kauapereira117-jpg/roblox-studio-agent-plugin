extends "res://palco.gd"
# PALCO V1.2: tudo do palco.gd (moradores, objetos, textos) + atores novos, luz clara e macia, ceu com nuvens, fundo desfocado, cameras prontas e vigia.
const Ator := preload("res://ator.gd")
const Mat12 := preload("res://materiais.gd")
var ix := {}
var sup12 := {}
var atores := {}
var lente: ShaderMaterial
var quadro_lente := MeshInstance3D.new()
var contra := DirectionalLight3D.new()
var frente := DirectionalLight3D.new()
var ceu12: ShaderMaterial
var nuvens := MultiMeshInstance3D.new()
var marcas := []
var foco := 5.0
var abertura := 1.0
var faixa := .9
var em_cena := []                                                           # quem importa neste plano: o vigia confere tamanho, corte e obstaculo
var relato := []
var ant := {}
var malha_t := {}

func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	if n in Mat12.COD:
		mats[n] = shader(Mat12.COD[n]); return mats[n]
	var m := super.material(n)
	if n in ["piso", "pedra"]:                                               # sombra macia embaixo de quem pisa, pintada pelo proprio chao (a lente so enxerga coisa solida)
		m.shader.code = m.shader.code.replace("void fragment(){", "uniform vec4 marca[40]; uniform int n_marca = 0; void fragment(){ float so = 1.; if (nn.y > .6) for (int i=0;i<n_marca;i++){ float d = length(w.xz-marca[i].xy)/marca[i].z; if (d<1.) so *= 1.-marca[i].w*pow(1.-d,1.5); } ").replace("(.74+.46*v)", "(.74+.46*v)*so")
	return m
func texto(tx: String, p: Vector3, giro: float, px: float, cor := Color("EFE6D0"), rx := 0.0, contorno := 0) -> Label3D:
	var l := super.texto(tx, p, giro, px, cor, rx, contorno); l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; return l
func iniciar(libs: Array) -> void:
	super.iniciar(libs)
	sol.shadow_blur = 2.6; sol.shadow_opacity = .74
	for x in [[contra, Color("CFE0FF"), .30], [frente, Color("FFE6CC"), .16]]:
		x[0].light_color = x[1]; x[0].light_energy = x[2]; x[0].shadow_enabled = false; x[0].light_specular = .25; add_child(x[0])
	if "ssao_enabled" in amb:
		amb.ssao_enabled = a.get("ssao", "1") == "1"; amb.ssao_radius = .55; amb.ssao_intensity = 1.7; amb.ssao_power = 1.4
	var g := QuadMesh.new(); g.size = Vector2(2, 2); quadro_lente.mesh = g; lente = shader(Mat12.COD.lente); lente.render_priority = 100; quadro_lente.material_override = lente
	quadro_lente.extra_cull_margin = 16000; quadro_lente.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; quadro_lente.visible = a.get("lente", "1") == "1"; cam.add_child(quadro_lente); quadro_lente.position.z = -1
	ceu12 = shader(Mat12.COD.ceu)
	var e := SphereMesh.new(); e.radius = 1; e.height = 2; e.radial_segments = 20; e.rings = 12; e.material = shader(Mat12.COD.nuvem)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = e; mm.instance_count = 16 * 11; var i := 0
	for k in 16:                                                             # nuvens de verdade, com volume
		var az := k * TAU / 16 + h(k, 1) * .3; var di := 210.0 + 50 * h(k, 2); var c := Vector3(sin(az) * di, 34 + 95 * h(k, 3), cos(az) * di); var tam := 8.0 + 7 * h(k, 4); var dir := Vector3(cos(az), 0, -sin(az))
		for j in 11:
			var u := (j / 10.0 - .5) * 2; var r := tam * (1.05 - .72 * u * u) * (.62 + .5 * h(k * 11 + j, 5))
			mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(r, r * .78, r)), c + dir * u * tam * 2.5 + Vector3(0, r * .55, 0))); i += 1
	nuvens.multimesh = mm; nuvens.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; nuvens.extra_cull_margin = 16000; add_child(nuvens)
	abrir_atores()
func abrir_atores(arq := "atores") -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a.lib + "/%s.json" % arq)); var b := FileAccess.get_file_as_bytes(a.lib + "/%s.bin" % arq)
	if ix.is_empty(): ix = j
	for n: String in j.gente:
		var L := []
		for s in j.gente[n].sup:
			var q := int(s.n); var A := []; A.resize(Mesh.ARRAY_MAX)
			var v3 := func(o): return b.slice(int(o), int(o) + q * 12).to_vector3_array()
			A[Mesh.ARRAY_VERTEX] = v3.call(s.v); A[Mesh.ARRAY_NORMAL] = v3.call(s.no); A[Mesh.ARRAY_COLOR] = b.slice(int(s.c), int(s.c) + q * 16).to_color_array()
			A[Mesh.ARRAY_TEX_UV] = b.slice(int(s.uv), int(s.uv) + q * 8).to_vector2_array(); A[Mesh.ARRAY_TEX_UV2] = b.slice(int(s.uv2), int(s.uv2) + q * 8).to_vector2_array()
			A[Mesh.ARRAY_BONES] = b.slice(int(s.b), int(s.b) + q * 16).to_int32_array(); A[Mesh.ARRAY_WEIGHTS] = b.slice(int(s.w), int(s.w) + q * 16).to_float32_array(); A[Mesh.ARRAY_INDEX] = b.slice(int(s.ix), int(s.ix) + int(s.i) * 4).to_int32_array()
			var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); m.custom_aabb = AABB(Vector3(-1.2, -.4, -1.2), Vector3(2.4, 2.8, 2.4)); var mt: Material = material(s.mat)
			if s.mat == "rosto":
				mt = mt.duplicate()
				var g: Dictionary = j.gente[n]
				for c in ["iris", "sobr", "pele"]: mt.set_shader_parameter(c, Vector3(g[c][0], g[c][1], g[c][2]))
				mt.set_shader_parameter("grossa", g.grossa); mt.set_shader_parameter("esc", g.k)
			L.append([m, mt, s.mat])
		sup12[n] = L
func ator(chave: String, tipo: String, semente := 0.0) -> Ator:            # cria uma vez; a cena escreve o papel dele em _ready
	if not atores.has(chave):
		var x := Ator.new(ix, tipo, sup12[tipo], mats, semente); cid.add_child(x.raiz); atores[chave] = x
	return atores[chave]
func npc(tipo: String, p: Vector3, giro: float, ac: String, t: float, cr := "feliz", pct := -2.0, e := 0.0) -> B:
	if not sup12.has(tipo): return super.npc(tipo, p, giro, ac, t, cr, pct, e)
	var b: Ator = pega("n" + tipo, func(): var x := Ator.new(ix, tipo, sup12[tipo], mats, 0.0); cid.add_child(x.raiz); return x)   # cenas da V1.1 ganham o corpo novo sem mudar nada
	cont += 1; b.sem = cont * 1.37; b.raiz.visible = true; b.topo = .84; b.pct = floorf(8 + 90 * h(cont, pl + 2)) if pct == -2.0 else pct
	b.raiz.scale = Vector3.ONE * (e if e > 0 else (.80 if tipo in ["MENINA", "CACHOS"] else 1.0)); b.raiz.rotation = Vector3(0, giro, 0); b.raiz.position = p
	b.cara(cr, t); b.ato(ac, t); mole.append(b); return b
var mole := []

# ---------- luz
func noite(k: float, onda := 0.0, foco_ := Vector2.ZERO) -> void:
	super.noite(k, onda, foco_)
	sol.light_energy = lerpf(1.20, .22, k); sol.light_color = Color(1, .925, .82).lerp(Color(.55, .68, 1), k); amb.ambient_light_color = Color("BFCDE4").lerp(Color("5A6C9A"), k); amb.ambient_light_energy = lerpf(.70, .42, k)
	amb.tonemap_exposure = 1.42; amb.adjustment_saturation = 1.18; amb.adjustment_contrast = 1.02; amb.background_color = Color("9CC0DE").lerp(Color("141C2E"), k); amb.fog_light_color = Color("C4D2DC").lerp(Color("1A2438"), k)
	contra.light_energy = lerpf(.30, .30, k); frente.light_energy = lerpf(.16, .10, k); nuvens.visible = k < .5
	(ceu12 as ShaderMaterial).set_shader_parameter("alto", _v(Color("6FA3D2").lerp(Color("0C1226"), k))); ceu12.set_shader_parameter("baixo", _v(Color("D3E0E6").lerp(Color("2A3856"), k)))
	var nm: ShaderMaterial = nuvens.multimesh.mesh.material if nuvens.multimesh else null
	if nm: nm.set_shader_parameter("luz", Vector3(.93, .94, .95)); nm.set_shader_parameter("sombra", Vector3(.66, .74, .83))
func _v(c: Color) -> Vector3: return Vector3(c.r, c.g, c.b)
func interno(fundo: String, sol_x := -52.0, sol_y := -28.0) -> void:
	super.interno(fundo, sol_x, sol_y); amb.ambient_light_energy = .95; nuvens.visible = false; ceu12.set_shader_parameter("alto", _v(Color(fundo))); ceu12.set_shader_parameter("baixo", _v(Color(fundo)))
func pintar_ceu() -> void:
	ceu.material_override = ceu12; ceu.position = cam.position; nuvens.position = Vector3(cam.position.x, 0, cam.position.z)

# ---------- cameras prontas
func olho(alvo: Vector3, vista: float, az: float, el: float, fov := 38.0, sobe := 0.0, rola := 0.0) -> Array:
	# vista = quantos metros cabem de cima a baixo no ponto do alvo; az/el em graus (az 0 = de frente para +Z); sobe = alvo acima (+) do centro, em fracao da tela
	var d := vista / (2 * tan(deg_to_rad(fov) / 2)); var A := deg_to_rad(az); var E := deg_to_rad(el); var dir := Vector3(sin(A) * cos(E), sin(E), cos(A) * cos(E))
	var cima := Vector3.UP.slide(dir).normalized() if absf(el) < 88 else Vector3.FORWARD; var pa := alvo - cima * sobe * vista
	return [pa + dir * d, pa, fov, rola, d]
func junta_todos(pontos: Array, az: float, el: float, folga := .30, fov := 36.0, sobe := 0.0, minimo := 1.2) -> Array:   # acha sozinha a distancia para caber todo mundo na tela em pe
	var A := deg_to_rad(az); var E := deg_to_rad(el); var dir := Vector3(sin(A) * cos(E), sin(E), cos(A) * cos(E)); var x := Vector3.UP.cross(dir).normalized(); var y := dir.cross(x); var lo := Vector2(1e9, 1e9); var hi := -lo; var pz := 0.0
	for p in pontos: var v := Vector2(p.dot(x), p.dot(y)); lo = lo.min(v); hi = hi.max(v); pz += p.dot(dir) / pontos.size()
	var c := (lo + hi) / 2; return olho(x * c.x + y * c.y + dir * pz, maxf(minimo, maxf(hi.y - lo.y + folga * 2, (hi.x - lo.x + folga * 1.55) / .5625)), az, el, fov, sobe)
func filma(c: Array, t := 0.0, mao_ := .012, ab := 1.0, fx := -1.0) -> void:   # c = olho(...); mao_ = respiro de camera na mao
	var de: Vector3 = c[0]; var pa: Vector3 = c[1]; var k: float = c[4] * mao_
	de += Vector3(sin(t * 1.3) + .5 * sin(t * 2.9 + 1), sin(t * 1.7 + 2) + .4 * sin(t * 3.7), 0) * k * .5; pa += Vector3(sin(t * 1.1 + 4), sin(t * 1.9 + 3), 0) * k * .35
	if de.y < .10: de.y = .10
	cam_c(de, pa, c[2], c[3]); foco = c[4]; abertura = ab; faixa = fx if fx >= 0 else maxf(.45, c[4] * .16)
func cam_c(de: Vector3, para: Vector3, fov := 60.0, rola := 0.0, sombra := 60.0) -> void:   # cena da V1.1: o foco acompanha o ponto olhado
	super.cam_c(de, para, fov, rola, sombra); foco = de.distance_to(para); faixa = maxf(.45, foco * .16)
func entre(x: Array, y: Array, u: float) -> Array:                          # viagem entre dois enquadramentos
	return [x[0].lerp(y[0], u), x[1].lerp(y[1], u), lerpf(x[2], y[2], u), lerpf(x[3], y[3], u), lerpf(x[4], y[4], u)]
func vai(a0: float, b0: float, x: float) -> float:                          # acelera e freia
	var u := clampf((x - a0) / (b0 - a0), 0, 1); return u * u * u * (u * (u * 6 - 15) + 10)
func zoom_comico(c: Array, s: float, quando: float, quanto := .62) -> Array:   # soco de zoom com balanco no fim
	var u: float = 0.0 if s < quando else 1 - exp(-11 * (s - quando)) * cos(17 * (s - quando)); var r := c.duplicate(); r[2] = c[2] * lerpf(1, quanto, u); return r
func pancada(c: Array, s: float, quando: float, f := .12) -> Array:          # tremor que nasce no impacto e morre
	if s < quando: return c
	var x := s - quando; var k: float = f * exp(-x * 5.5); var r := c.duplicate(); r[0] = c[0] + Vector3(sin(x * 71) * .5, sin(x * 83 + 1), 0) * k; r[1] = c[1] + Vector3(sin(x * 64 + 2) * .5, sin(x * 77), 0) * k * .7; r[3] = c[3] + sin(x * 58) * k * .10; return r
func atras_de(x: Ator, t: float, y := 1.0) -> Vector3:                       # segue com atraso: a camera tem peso
	var s := Vector3.ZERO
	for i in 7: s += x.no("p", clampf(t - .15 + .05 * i, 0, x.ate))        # media do antes e do depois: macio e sem atraso
	return s / 7 + Vector3(0, y * x.e_corpo, 0)

# ---------- chao: mancha macia embaixo de quem pisa
func mancha(p: Vector3, r: float, f := .5, chao := .062) -> void:
	if marcas.size() < 40: var y := maxf(0, p.y - chao); marcas.append(Vector4(p.x, p.z, r * (1 + y * .5), f * exp(-y * 1.6)))
func poeira(p: Vector3, s: float, n := 14, r := 3.0, e := .5, tom := Color(.70, .65, .58), vida := 1.9) -> void:   # nuvem de poeira macia que sai do impacto (desenhada depois da lente)
	if s < 0 or s > vida: return
	for i in n:
		var o: MeshInstance3D = pega("oPOEIRA", func(): var q := MeshInstance3D.new(); var g := QuadMesh.new(); g.size = Vector2(2, 2); q.mesh = g; q.material_override = material("poeira").duplicate(); q.material_override.render_priority = 127; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.extra_cull_margin = 5; cid.add_child(q); return q)
		var an := i * TAU / n + h(i, 7); var k := 1 - exp(-3.0 * s * (.6 + .7 * h(i, 8))); var m: ShaderMaterial = o.material_override
		o.visible = true; o.position = p + Vector3(sin(an), 0, cos(an)) * r * (.45 + .55 * k) * (.8 + .5 * h(i, 9)) + Vector3(0, e * (.45 + 1.1 * s * h(i, 10)), 0); o.scale = Vector3.ONE * e * (.7 + .9 * h(i, 11)) * (.5 + 1.1 * k)
		m.set_shader_parameter("tom", _v(tom)); m.set_shader_parameter("sem", h(i, 12)); m.set_shader_parameter("opaco", .85 * smoothstep(0, .08, s) * pow(maxf(0, 1 - s / vida), 1.3))

# ---------- quadro
func limpar() -> void:
	super.limpar(); marcas = []; em_cena = []; mole = []; abertura = 1.0
	for x in atores.values(): x.raiz.visible = false
func fechar(t: float) -> void:
	for b in mole: b.vestir(.014 * sin(t * 2.3 + b.sem))
	for x in atores.values():
		if not x.raiz.visible: continue
		var pe_y := .062 if absf(x.raiz.position.x) < 3.95 else .2
		mancha(x.raiz.position + Vector3(0, maxf(0, x.altura(t)[0]), 0), .52 * x.e_corpo, .42, pe_y)
		for l in ["E", "D"]: mancha(x.ponto("pe" + l, Vector3(0, -.06, .05)), .20 * x.e_corpo, .55, pe_y)
	super.fechar(t); amb.fog_depth_begin = maxf(amb.fog_depth_begin, foco * 1.6); amb.fog_density *= .55
	for q in ["piso", "pedra"]:
		var mq: ShaderMaterial = material(q); var L := marcas.duplicate(); L.resize(40); for i in 40: if L[i] == null: L[i] = Vector4.ZERO
		mq.set_shader_parameter("n_marca", marcas.size()); mq.set_shader_parameter("marca", L)
	var fr := -cam.global_basis.z; contra.look_at_from_position(Vector3.ZERO, Vector3(-fr.x, -.55, -fr.z).rotated(Vector3.UP, .5)); frente.look_at_from_position(Vector3.ZERO, Vector3(fr.x, -.20, fr.z).rotated(Vector3.UP, -.35))
	lente.set_shader_parameter("foco", foco); lente.set_shader_parameter("faixa", faixa); lente.set_shader_parameter("forca", abertura)
	if a.has("vigia"): vigiar(t)

# ---------- vigia: confere cada quadro do jeito que o espectador ve
func tela(p: Vector3) -> Vector2:                                           # 0..1 na tela; fora da faixa = cortado
	var q := cam.global_transform.affine_inverse() * p
	if q.z > -.05: return Vector2(9, 9)
	var k := tan(deg_to_rad(cam.fov) / 2); return Vector2(.5 + q.x / (-q.z * k * 2 * .5625), .5 - q.y / (-q.z * k * 2))
func tapado(p: Vector3, menos: Node) -> String:                             # tem alguma coisa entre a lente e o rosto?
	var de := cam.global_position
	for o in cid.get_children():
		if o == menos or not (o is Node3D) or not o.visible: continue
		if o is MeshInstance3D and o.mesh and o.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			var i: Transform3D = o.global_transform.affine_inverse(); var A: Vector3 = i * de; var P: Vector3 = i * p
			if not o.mesh.get_aabb().intersects_segment(A, P): continue
			if not malha_t.has(o.mesh): malha_t[o.mesh] = o.mesh.generate_triangle_mesh()
			if malha_t[o.mesh] and not malha_t[o.mesh].intersect_segment(A, P).is_empty(): return "objeto"
		elif o.get_child_count() > 0:
			for x in atores:
				if atores[x].raiz == o and Geometry3D.segment_intersects_sphere(de, p, atores[x].cabeca_no_mundo(), .20 * atores[x].e_corpo).size() > 0: return x
	return ""
func vigiar(t: float) -> void:
	var r := {"t": t, "gente": []}
	for k in atores:
		var x: Ator = atores[k]
		if not x.raiz.visible: continue
		var c := x.cabeca_no_mundo(); var s := tela(c); var al := tela(c + cam.global_basis.y * .24 * x.e_corpo); var mexe := 0.0; var at := []
		for q in x.JT: at.append(x.p[q].global_basis.get_rotation_quaternion())
		if ant.has(k) and t - ant[k][0] < .2 and t > ant[k][0]:
			for i in at.size(): mexe += (at[i] as Quaternion).angle_to(ant[k][1][i])
			mexe /= (t - ant[k][0]) * at.size()
		else: mexe = -1
		ant[k] = [t, at]; var pe_b := minf(x.ponto("peE", Vector3(0, -.09, 0)).y, x.ponto("peD", Vector3(0, -.09, 0)).y)
		var falta := 0.0
		for q in x.k_toca:                                                   # a mao chegou mesmo onde devia encostar?
			if t >= q[0] + .02 and t <= q[1]: falta = x.ponto("mao" + q[2], Vector3(0, -.06, 0)).distance_to(q[3].call(t) if q[3] is Callable else q[3])
		r.gente.append({"falta": falta, "quem": k, "foco": k in em_cena, "x": s.x, "y": s.y, "tam": absf(s.y - al.y) * 2, "mexe": mexe, "pe": pe_b, "tapa": tapado(c, x.raiz) if k in em_cena else ""})
	relato.append(r)
	if quadro + int(a.passo) > int(a.fim):
		var f := FileAccess.open(a.vigia, FileAccess.WRITE); f.store_string(JSON.stringify(relato)); f.close()
