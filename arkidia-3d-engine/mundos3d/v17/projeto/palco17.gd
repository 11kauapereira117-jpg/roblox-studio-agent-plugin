extends "res://palco16.gd"
# V1.7 (experimental): cameras com nome, frente/meio/fundo, vapor, carimbo na testa e placas de validade. V1.5 e V1.6 continuam iguais.
const M17 := preload("res://materiais17.gd")
const LENTES := {24: 73.7, 35: 54.4, 50: 39.6, 70: 28.8}                      # lente em mm -> abertura vertical do quadro em pe
const FRIO := {"base": "nublado", "giro": -38, "altura": 50, "luz": "EAF3FF", "forca": 1.16, "amb": "8DB4E6", "ambf": .74, "alto": "3E6C9C", "baixo": "9CC6E4", "nevoa": "9CC4E2", "expo": 1.05, "sat": 1.24, "cont": 1.12, "reflexo": "geladeira", "contra": .7, "frente": .22}
const REF17 := ["4F7288", "DCEFFB", "FFFFFF", Vector3(-.50, .66, .55), "BFE2FF"]
var folha: ImageTexture
var mapa := {}
var placas := []
var camera_de := Vector3.ZERO
var chicote := 0.0
var perto := {}

func material(n: String) -> Material:
	if mats.has(n): return mats[n]
	var q := n.split(":")
	if M17.COD.has(q[0]):
		var x := shader(M17.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
		mats[n] = x; return x
	return super.material(n)
func iniciar(libs: Array) -> void:
	ler(); var im := Image.load_from_file(a.lib + "/carimbo.png"); im.generate_mipmaps(); folha = ImageTexture.create_from_image(im)
	super.iniciar(libs)
	var c := lente.shader.code; var ch := "vec2 v = u-.5; ALBEDO = c*("; assert(ch in c)
	lente.shader.code = c.replace("uniform float forca = 1.; ", "uniform float forca = 1.; uniform vec2 chico = vec2(0.); ").replace(ch, "if (dot(chico,chico) > 1e-7) { vec3 s = c; for (int i=1;i<14;i++) s += texture(tela, clamp(u+chico*(float(i)/13.-.5), .002, .998)).rgb; c = s/14.; } " + ch)
	for k: String in sets: if k in ["S_gel_casco", "S_gel_teto", "S_gel_fora"]: sets[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if FileAccess.file_exists(a.lib + "/geladeira_mapa.json"): mapa = JSON.parse_string(FileAccess.get_file_as_string(a.lib + "/geladeira_mapa.json"))
	for p in mapa.get("placas", []):                                         # rotulo de validade na fachada: muda junto com o povo
		var o := MeshInstance3D.new(); var g := QuadMesh.new(); g.size = Vector2(p[4], p[4] * .427); o.mesh = g; o.material_override = shader(M17.PLACA, {"folha": folha}); o.position = Vector3(p[0], p[1], p[2]) + Vector3(sin(p[3]), 0, cos(p[3])) * .06; o.rotation.y = p[3]; o.visible = false; cid.add_child(o); placas.append(o)
func abrir_atores(arq := "atores") -> void:
	super.abrir_atores(arq)
	for n in sup12:
		for s in sup12[n]:
			if s[2] == "rosto" and geral[n].has("olho"): s[1].set_shader_parameter("olhao", geral[n].olho); s[1].set_shader_parameter("curativo", geral[n].curativo); s[1].set_shader_parameter("carimbo", folha); s[1].set_shader_parameter("rug", .62)
func piso_de(_x: float, _c: int) -> float: return .062

# ---------- validade na testa. L = [[segundo, qual]]: 0 a especial, 1 a 3 datas, -1 nada
func validade(x: Ator, L: Array, s: float, t: float) -> void:
	if not x.pele: return
	var de := -1.0; var para := -1.0; var tr := 1.0
	for q in L:
		if s >= q[0]: de = para; para = q[1]; tr = s - q[0] if q[0] > 0 else 9.0
	var pis := 0.0
	if para == 0: pis = 1.5 * exp(-tr * 5) + .30 + .55 * pow(.5 + .5 * sin(t * 10.5), 2)
	x.pele.set_shader_parameter("datas", Vector2(de, para)); x.pele.set_shader_parameter("troca", tr); x.pele.set_shader_parameter("aceso", pis)
	var p := x.ponto("cabeca", Vector3(0, .285, .20)); var d := p.distance_to(camera_de)
	if para == 0 and d > 3.2: halo(p, clampf(d * .055, .22, .95), .26 * pis * smoothstep(3.2, 6.0, d))
func halo(p: Vector3, e: float, f: float, tom := Vector3(1, .12, .07)) -> void:
	var o: MeshInstance3D = pega("oHALO", func(): var q := MeshInstance3D.new(); var g := QuadMesh.new(); g.size = Vector2(2, 2); q.mesh = g; q.material_override = shader(M17.HALO); q.material_override.render_priority = 120; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.extra_cull_margin = 5; cid.add_child(q); return q)
	o.visible = true; o.position = p; o.scale = Vector3.ONE * e; o.material_override.set_shader_parameter("forca", f); o.material_override.set_shader_parameter("tom", tom)
func fachadas(s: float, t: float, onda := 99.0, vel := 26.0, origem := Vector3.ZERO) -> void:   # onda = quando a virada sai da origem; cada predio vira quando ela chega
	for i in placas.size():
		var o: MeshInstance3D = placas[i]; o.visible = true; var tr := s - onda - o.position.distance_to(origem) / vel; var m: ShaderMaterial = o.material_override
		m.set_shader_parameter("de", 1.0 + i % 3); m.set_shader_parameter("para", 0.0); m.set_shader_parameter("troca", tr if tr >= 0 else -1.0); m.set_shader_parameter("pisca", 0.0 if tr < 0 else 1.2 * exp(-tr * 5) + .20 + .55 * pow(.5 + .5 * sin(t * 10.5 + i * .4), 2))
func letreiros() -> void:
	for q in mapa.get("letreiros", []): texto(q[0], Vector3(q[1], q[2], q[3]) + Vector3(sin(q[4]), 0, cos(q[4])) * .05, q[4], q[5], Color(q[6]))
func vapor(t: float, n := 12, f := .20) -> void:                              # ar gelado que rola pelo chao
	for i in n:
		var u := fposmod(t * (.06 + .05 * h(i, 1)) + h(i, 2), 1.0); var p := Vector3(lerpf(-15, 15, h(i, 3)) + 3 * u, .5 + 1.3 * u * h(i, 4), lerpf(-19, 6, fposmod(i * .618, 1.0))); var d := p.distance_to(camera_de)
		var o: MeshInstance3D = pega("oVAPOR", func(): var q := MeshInstance3D.new(); var g := QuadMesh.new(); g.size = Vector2(2, 2); q.mesh = g; q.material_override = material("poeira").duplicate(); q.material_override.render_priority = 118; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.extra_cull_margin = 5; cid.add_child(q); return q)
		o.visible = d > 4.5; o.position = p; o.scale = Vector3(3.4, 1.5, 1) * (.8 + .6 * h(i, 5)); o.material_override.set_shader_parameter("tom", Vector3(.88, .96, 1.0)); o.material_override.set_shader_parameter("sem", h(i, 6)); o.material_override.set_shader_parameter("opaco", f * sin(PI * u) * smoothstep(4.5, 8, d))

# ---------- biblioteca de cameras. q = {nome, alvo, alvo2, vista, ate, az, az2, el, el2, lente, sobe, ...}; alvo ja em Vector3
const PADRAO := {"REVELA": {"vista": 1.5, "ate": 13.0, "el": 4.0, "el2": 24.0, "lente": 35}, "EMPURRA": {"vista": 2.4, "el": 2.0, "lente": 50}, "PUXA": {"vista": 1.0, "ate": 4.6, "el": 4.0, "lente": 35}, "RASTEIRA": {"vista": 2.6, "el": -2.0, "lente": 24, "anda": 2.2}, "ORBITA": {"vista": 2.6, "el": 5.0, "lente": 35},
	"SEGUE": {"vista": 2.6, "el": 4.0, "lente": 35}, "DE_CIMA": {"vista": 15.0, "el": 64.0, "el2": 50.0, "lente": 35}, "BAIXO_PRA_CIMA": {"vista": 4.0, "el": -20.0, "lente": 24, "sobe_alvo": 3.0}, "FIXA_VIVA": {"vista": 2.2, "el": 3.0, "lente": 50}}
func camera17(q: Dictionary, s: float, dur: float) -> Array:
	var d: Dictionary = PADRAO[q.nome].duplicate(); d.merge(q, true); var fov: float = LENTES[int(d.lente)]; var az: float = d.get("az", 0.0); var el: float = d.el; var A: Vector3 = d.alvo; var V: float = d.vista; var so: float = d.get("sobe", 0.0); var u := 0.0; var fim: float = d.get("dur", dur); chicote = 0.0; var fv := fov
	match q.nome:
		"EMPURRA": u = vai(-fim * .25, fim * 1.05, s); V *= lerpf(1.0, d.get("ate", d.vista * .66) / d.vista, u); az = lerpf(az, d.get("az2", az + 4), u); A = A.lerp(d.get("alvo2", A), u)
		"PUXA":
			u = 1 - pow(1 - clampf((s - d.get("em_t", 0.0)) / d.get("rapido", .8), 0, 1), 3.2); V = d.vista * pow(d.ate / d.vista, u) * (1 + .05 * s / dur); az = lerpf(az, d.get("az2", az), u); el = lerpf(el, d.get("el2", el), u); A = A.lerp(d.get("alvo2", A), u); so = lerpf(so, d.get("sobe2", so), u)
		"REVELA": u = vai(-.05 * fim, fim * 1.02, s); V = d.vista * pow(d.ate / d.vista, u); az = lerpf(az, d.get("az2", az), u); el = lerpf(el, d.el2, smoothstep(0, .8, u)); A = A.lerp(d.get("alvo2", A), u); fv = lerpf(fov, LENTES[int(d.get("lente2", d.lente))], u); so = lerpf(so, d.get("sobe2", 0.0), u)
		"RASTEIRA": u = vai(-.2, fim + .2, s) - .5; var x := Basis(Vector3.UP, deg_to_rad(az)) * Vector3.RIGHT; A += x * d.anda * u; az += 10 * u
		"ORBITA": u = vai(-.25, fim + .25, s) - .5; az += d.get("volta", 30.0) * u; V *= 1 - .06 * u
		"SEGUE": u = s / dur; V *= 1 - .08 * u; az = lerpf(az, d.get("az2", az + 5), u)
		"DE_CIMA": u = vai(-.2, fim * 1.05, s); el = lerpf(el, d.el2, u); V *= lerpf(1.0, d.get("ate", d.vista * .86) / d.vista, u); az = lerpf(az, d.get("az2", az + 10), u)
		"BAIXO_PRA_CIMA": u = vai(-.15, fim * 1.0, s); A += Vector3(0, d.sobe_alvo * u, 0); el = lerpf(el, d.get("el2", el - 6), u); az = lerpf(az, d.get("az2", az + 5), u)
		"FIXA_VIVA": V *= 1 - .05 * s / dur
	if d.has("chega"):                                                      # CHICOTE na entrada: chega varrendo e assenta
		var z := clampf(s / .26, 0, 1); var r := pow(1 - z, 3); az += float(d.chega) * r; chicote = float(d.chega) * pow(1 - z, 2) / 90.0
	if d.has("sai"): var z := clampf((s - dur + .15) / .15, 0, 1); az += float(d.sai) * z * z * z; chicote += float(d.sai) * z * z / 90.0
	var c := olho(A, V, az, el, fv, so, deg_to_rad(d.get("rola", 0.0)))
	for i in d.get("impacto", []): c = zoom_comico(c, s, i[0], i[2] if i.size() > 2 else .90); c = pancada(c, s, i[0], i[1] * V * .05)
	return c
func borda(chave: String, L: Array, c: Array) -> void:                       # camada da frente. L = [[peca, x, y, distancia, escala, giro]]: x e y de -1 a 1 na tela; fica parada no mundo e a camera passa por ela
	if not perto.has(chave):
		var fr: Vector3 = (c[1] - c[0]).normalized(); var x := fr.cross(Vector3.UP).normalized(); var y := x.cross(fr); var k := tan(deg_to_rad(c[2]) / 2); perto[chave] = L.map(func(q): return c[0] + fr * q[3] + x * q[1] * q[3] * k * .5625 + y * q[2] * q[3] * k)
	for i in L.size(): var o := ob(L[i][0], perto[chave][i], Vector3(0, L[i][5] if L[i].size() > 5 else 0.0, L[i][6] if L[i].size() > 6 else 0.0), L[i][4]); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func fechar17(t: float, nevoa := 1.0) -> void:
	super.fechar(t); amb.fog_depth_begin = foco * 1.25 + 3; amb.fog_depth_end = foco * 1.25 + 62; amb.fog_density = .52 * nevoa
	for n: String in mats: if n.begins_with("m16_"): var m: ShaderMaterial = mats[n]; m.set_shader_parameter("r_chao", _v(Color(REF17[0]))); m.set_shader_parameter("r_ceu", _v(Color(REF17[1]))); m.set_shader_parameter("r_luz", _v(Color(REF17[2]))); m.set_shader_parameter("r_dir", REF17[3])
	if "ssao_enabled" in amb: amb.ssao_radius = clampf(foco * .085, .05, .38); amb.ssao_intensity = 1.25                                                       # sombra de canto proporcional a distancia: macro sem pontinhos
	recorte.light_color = Color(REF17[4]); lente.set_shader_parameter("chico", Vector2(clampf(chicote, -.5, .5) * .42, 0))
