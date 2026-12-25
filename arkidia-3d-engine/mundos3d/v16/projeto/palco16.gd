extends "res://palco15.gd"
# V1.6: luz de cinema, materiais por universo, fisica de impacto e batidas para o som. Nada muda sozinho: cena da V1.5 continua igual ate chamar estas funcoes.
# Ordem no plano: limpar() > cena() e universo() > cinema() > objetos e atores > camera > fechar()
const M16 := preload("res://materiais16.gd")
var cine := {}
var alturas16 := []
var reflexo := "nublado"
var recorte := OmniLight3D.new()
var batidas := {}
var agora16 := 0.0                                                           # segundo do video (a cena escreve): liga a imagem ao som

# ================= materiais. "m16_metal" ou "m16_metal:C8CDD2" (com cor); peca do Blender usa o mesmo nome
func material(n: String) -> Material:
	if n == "poeira" and not mats.has(n):                                    # a nuvem some rente ao chao em vez de ser cortada por ele
		var p: ShaderMaterial = super.material(n); var c := p.shader.code; var i := c.rfind("}"); p.shader.code = c.insert(i, " ALPHA *= smoothstep(.0, .34, (INV_VIEW_MATRIX*vec4(VERTEX,1.)).y - .062); "); return p
	if mats.has(n) or not n.begins_with("m16_"): return super.material(n)
	var q := n.split(":"); var x := shader(M16.COD[q[0]]); if q.size() > 1: x.set_shader_parameter("tinta", _v(Color(q[1])))
	if q[0] == "m16_vidro": x.render_priority = 110                       # vidro entra depois da lente, senao ela o apaga
	mats[n] = x; return x
func molde(nome: String, malha: Mesh, mat: String) -> void:                  # peca feita na hora; depois e so ob(nome, ...)
	var o := MeshInstance3D.new(); malha.surface_set_material(0, material(mat)); o.mesh = malha; moldes[nome] = o
func iniciar(libs: Array) -> void:
	super.iniciar(libs)
	var c := lente.shader.code; var ch := "vec2 v = u-.5; ALBEDO = c*("; assert(ch in c)       # separa quem esta em foco do fundo: a lente ja sabe a distancia de cada ponto
	lente.shader.code = c.replace("uniform float forca = 1.; ", "uniform float forca = 1.; uniform float separa = 0.; uniform vec3 ar = vec3(1.); ").replace(ch, "{ float fz = separa*smoothstep(foco+faixa, foco*2.4+faixa, z)*step(z,500.); float lu = dot(c,vec3(.30,.59,.11)); c = mix(c, mix(vec3(lu), c, .80)*ar, fz); c *= 1.+.05*separa*(1.-smoothstep(faixa*.6, faixa*1.4, abs(z-foco))); } " + ch)
	recorte.shadow_enabled = false; recorte.omni_range = 3.4; recorte.omni_attenuation = 1.2; recorte.visible = false; recorte.light_specular = .4; add_child(recorte)
	var g := SphereMesh.new(); g.radius = 1; g.height = 2; g.radial_segments = 10; g.rings = 5; molde("gota16", g, "m16_gota:7FC4DC")
	var l := BoxMesh.new(); l.size = Vector3(1, .7, .85); molde("lasca16", l, "m16_pedra:9A8F82")

# ================= luz. forca 0 = luz da V1.5; 1 = cinema. O sol nao gira com a camera: a sombra continua no mesmo lugar entre os cortes
func cinema(forca := 1.0, o := {}) -> void:
	if uni.is_empty(): return
	reflexo = o.get("reflexo", uni.get("reflexo", reflexo)); var R: Array = M16.REFLEXO[reflexo]; cine = {"f": forca, "o": o}
	sol.light_energy = uni.forca * lerpf(1.0, 1.26, forca); sol.shadow_blur = lerpf(1.8, 1.25, forca); sol.shadow_opacity = lerpf(.80, .92, forca)
	amb.ambient_light_energy = uni.ambf * lerpf(1.0, .70, forca); amb.ambient_light_color = Color(uni.amb).lerp(Color(uni.alto), .35 * forca)      # preenchimento mais baixo e mais frio que o sol: volume
	contra.light_energy = lerpf(uni.get("contra", .50), .82, forca); contra.light_color = Color(R[4]); frente.light_energy = lerpf(uni.get("frente", .14), .11, forca)
	if "ssao_enabled" in amb: amb.ssao_radius = lerpf(.55, .42, forca); amb.ssao_intensity = lerpf(1.7, 2.5, forca)
	recorte.visible = forca > 0 and o.get("recorte", true); recorte.light_color = Color(R[4]); recorte.light_energy = 1.5 * forca
	lente.set_shader_parameter("separa", o.get("separa", .85) * forca); lente.set_shader_parameter("ar", _v(Color.WHITE.lerp(Color(uni.nevoa), .30) * .93))
func limpar() -> void:
	super.limpar(); alturas16 = []; cine = {}; recorte.visible = false; lente.set_shader_parameter("separa", 0.0)
	if "ssao_enabled" in amb: amb.ssao_radius = .55; amb.ssao_intensity = 1.7
	sol.shadow_blur = 1.8; sol.shadow_opacity = .80
func mancha(p: Vector3, r: float, f := .5, chao := .062) -> void:
	if marcas.size() < 40: alturas16.append(chao)
	super.mancha(p, r, f, chao)
func assenta(o: MeshInstance3D, chao := .062, f := .62) -> void:              # sombra de contato que segue a base da peca: nucleo escuro e halo macio; some quando ela sobe
	var b := o.global_transform * o.mesh.get_aabb(); var c := b.get_center(); var p := Vector3(c.x, b.position.y, c.z); var lx := b.size.x * .5; var lz := b.size.z * .5; var r := minf(lx, lz); var comp := maxf(lx, lz) - r; var n := clampi(int(ceilf(comp / maxf(r * .8, .01))), 0, 2)
	for i in n * 2 + 1: var d := (i - n) / maxf(n, 1.0) * comp; super.mancha(p + (Vector3(d, 0, 0) if lx > lz else Vector3(0, 0, d)), r * 1.32, f * (.85 if n else 1.0), chao); if alturas16.size() < marcas.size(): alturas16.append(chao)
	mancha(p, maxf(lx, lz) * 1.75, f * .34, chao)
func fechar(t: float) -> void:
	super.fechar(t)
	if recorte.visible: var fr := -cam.global_basis.z; var al: Vector3 = cam.global_position + fr * foco; recorte.position = al + Vector3(fr.x, 0, fr.z).normalized() * .95 + Vector3(0, .75, 0) + cam.global_basis.x * (-.9 if cam.global_basis.x.dot(sol.global_basis.z) > 0 else .9)      # atras e do lado escuro
	var L := PackedVector4Array(marcas); L.resize(40); var Y := PackedFloat32Array(alturas16); Y.resize(40); var R: Array = M16.REFLEXO[reflexo]
	for n: String in mats:
		if not n.begins_with("m16_"): continue
		var m: ShaderMaterial = mats[n]; m.set_shader_parameter("n_marca", marcas.size()); m.set_shader_parameter("marca", L); m.set_shader_parameter("marca_y", Y); m.set_shader_parameter("tt", t)
		m.set_shader_parameter("r_chao", _v(Color(R[0]))); m.set_shader_parameter("r_ceu", _v(Color(R[1]))); m.set_shader_parameter("r_luz", _v(Color(R[2]))); m.set_shader_parameter("r_dir", R[3])
	if a.has("batidas") and quadro + int(a.passo) > int(a.fim): var f := FileAccess.open(a.batidas, FileAccess.WRITE); f.store_string(JSON.stringify(batidas.values())); f.close()

# ================= fisica. peso 0 = leve (xicara), .5 = movel, 1 = gigante. t0 = instante do contato, no relogio do plano (s)
func antes(peso: float) -> float: return lerpf(.16, .44, clampf(peso, 0, 1))  # quanto dura a preparacao
func bate(tipo: String, s: float, t0: float, peso: float, lado := .5) -> void:   # anota a batida: o som sai no mesmo quadro
	var t := agora16 - s + t0; batidas["%s%.2f" % [tipo, t]] = [snappedf(t, .001), tipo, peso, lado]
func queda16(s: float, t0: float, alt: float, peso: float) -> Dictionary:     # coisa que cai e bate em t0. y = altura, gira = balanco, amassa = 1 normal
	var g := 9.8 * lerpf(1.25, .72, peso); var T := sqrt(2 * alt / g); var x := s - t0; var r := {"y": alt, "gira": 0.0, "amassa": 1.0, "bateu": x >= 0}
	if x < -T: r.gira = .035 * sin(s * 31) * smoothstep(-T - antes(peso), -T, x); return r                                                         # treme antes de soltar
	if x < 0: r.y = alt - .5 * g * (x + T) * (x + T); return r
	var v := g * T * lerpf(.40, .10, peso); var z := x; r.y = 0.0
	for i in 3:
		var d := 2 * v / g
		if z < d: r.y = v * z - .5 * g * z * z; break
		z -= d; v *= .36
	r.gira = lerpf(.16, .035, peso) * exp(-x * lerpf(4.0, 7.0, peso)) * sin(x * lerpf(15, 24, peso)); r.amassa = 1 - lerpf(.05, .10, peso) * exp(-x * 13) * cos(x * 30); return r
func arrasta16(s: float, t0: float, dur: float, peso: float) -> Dictionary:   # empurrar ou puxar: gruda, solta, freia. u = 0..1 do caminho; gira = inclinacao
	var x := clampf((s - t0) / dur, 0, 1); var n := 1 + int(peso * 3.2); var k := x * n; var i := floorf(k); var f := k - i; var u := (minf(i, n) + (0.0 if i >= n else smoothstep(.22 * peso, 1.0, f))) / n
	return {"u": lerpf(x * x * (3 - 2 * x), u, clampf(peso * 1.6, 0, 1)), "gira": (-.05 * sin(PI * f) * (1 - peso * .5) if x > 0 and x < 1 else .02 * exp(-(s - t0 - dur) * 9) * sin((s - t0 - dur) * 26) * float(s > t0 + dur)), "anda": x > 0 and x < 1}
func vibra16(p: Vector3, origem: Vector3, s: float, t0: float, peso: float) -> Vector3:   # vizinho pula quando a onda chega nele
	var d := p.distance_to(origem); var x := s - t0 - d / 14.0; if x < 0: return Vector3.ZERO
	var k := .16 * peso * peso * exp(-d * .16) * exp(-x * 5.5); return Vector3(.12 * k * sin(x * 61), k * absf(sin(x * 17)), 0)
func treme16(c: Array, s: float, t0: float, peso: float, perto := 1.0) -> Array: return pancada(c, s, t0, (.012 + .23 * pow(peso, 1.6)) * perto)
func gotas16(p: Vector3, s: float, n: int, vel: float, e: float, peca_ := "gota16", semente := 0.0, chao := .062) -> void:
	if s < 0 or s > 1.8: return
	for i in n:
		var an := TAU * h(i, 1 + semente); var u := vel * (.40 + .75 * h(i, 2 + semente)); var d := Vector3(cos(an) * u * .55, u * .95, sin(an) * u * .55); var q := p + d * s + Vector3(0, -4.9 * s * s, 0); var agua := peca_ == "gota16"
		if q.y < chao and agua: continue
		var tm := e * (.30 + .90 * h(i, 5) * h(i, 6)) * clampf(1.8 - s, 0, 1); var o := ob(peca_, q); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if agua: var ve := d + Vector3(0, -9.8 * s, 0); o.basis = Basis(Quaternion(Vector3.UP, ve.normalized())) * Basis.from_scale(Vector3(tm * .62, tm * (1.15 + ve.length() * .22), tm * .62))
		else: q.y = maxf(q.y, chao + tm * .3); o.position = q; o.basis = Basis.from_euler(Vector3(h(i, 7), h(i, 8), h(i, 9)) * 9 * minf(s, .9 + .3 * h(i, 3))) * Basis.from_scale(Vector3.ONE * tm)
func impacto16(p: Vector3, s: float, t0: float, peso: float, chao := "po", tam := 1.0, tom := Color(.70, .65, .58)) -> void:   # efeito do tamanho do acontecimento. chao: po, agua, metal, liso
	var x := s - t0; bate({"agua": "agua", "metal": "metal"}.get(chao, "queda"), s, t0, peso)
	if chao == "agua": gotas16(p, x, int(10 + 46 * peso), 2.2 + 5.0 * peso, .04 + .08 * peso * tam); gotas16(p, x - .06, int(6 + 20 * peso), 1.4 + 3.0 * peso, .04 + .08 * peso * tam, "gota16", 30.0); return
	if peso > .12 and chao != "metal": poeira(p + Vector3(0, .05, 0), x, int(5 + 13 * peso), tam * (.55 + 1.5 * peso), .10 + .42 * peso * tam, tom, .7 + 1.3 * peso)
	if peso > .55 and chao == "po": gotas16(p, x, int(18 * peso), 1.6 + 2.6 * peso, .05 + .07 * peso, "lasca16")

# ---------- corpo. Chamar depois de x.viver(s). Cada acao tem preparacao, forca e recuperacao; os pes continuam presos no chao
# quadril [x, sobe, frente] | torso | cabeca | braco: uarm [x, z] e farm x (E e D espelhados)
const CORPO := {
	"empurra": {"a": [[0, -.07, -.09], [-.12, 0], [.06, 0], [-.55, .22, -1.70]], "f": [[0, -.09, .09], [.34, 0], [-.22, 0], [-1.35, .10, -.35]], "r": [[0, -.05, .02], [.26, 0], [.20, 0], [-.10, .20, -.45]]},
	"puxa": {"a": [[0, -.08, .05], [.30, 0], [-.18, 0], [-1.30, .06, -.10]], "f": [[0, -.15, -.10], [-.20, 0], [.16, 0], [-1.15, .10, -.55]], "r": [[0, -.05, -.03], [.22, 0], [.18, 0], [.05, .22, -.50]]},
	"salta": {"a": [[0, -.19, -.03], [.44, 0], [-.26, 0], [.95, .22, -.25]], "f": [[0, .0, .0], [-.08, 0], [-.10, 0], [-2.25, .38, -.30]], "r": [[0, -.20, -.02], [.42, 0], [-.18, 0], [-.45, .55, -.60]]},
	"cai": {"a": [[0, -.06, -.05], [-.20, .10], [.22, 0], [-1.10, .95, -.40]], "f": [[0, 0, 0], [.12, .16], [.10, 0], [-2.30, .85, -.30]], "r": [[0, -.24, .02], [.58, 0], [-.22, 0], [-.70, .45, -.55]]},
	"leva_golpe": {"a": [[0, -.05, -.02], [.14, 0], [.10, 0], [-1.05, -.05, -1.80]], "f": [[0, -.06, -.13], [-.42, .16], [.30, -.10], [-1.00, .85, -.45]], "r": [[0, -.05, .03], [.20, 0], [-.10, 0], [-.15, .28, -.70]]},
	"levanta": {"a": [[0, -.25, -.05], [.62, 0], [-.35, 0], [-.95, .10, -.20]], "f": [[0, -.03, .03], [-.16, 0], [.05, 0], [-1.35, .10, -.95]], "r": [[0, -.03, .0], [-.10, 0], [0, 0], [-1.20, .10, -1.05]]}}
func corpo16(x: Ator, s: float, t0: float, acao: String, peso := .5, dur := .5, o := {}) -> void:   # o.maos = [ponto da mao E, da D] no mundo, para agarrar de verdade; o.recua = lado contrario (leva_golpe)
	var ta: float = o.get("antes", antes(peso)); var wa := smoothstep(t0 - ta, t0 - ta * .30, s) * (1 - smoothstep(t0 - .02, t0 + .09, s)); var z := s - t0 - dur
	var wf := 0.0 if s < t0 - .03 else (1 - exp(-13 * (s - t0 + .03)) * cos(15 * (s - t0 + .03))) * (1 - smoothstep(0, .16, z)); var wr := 0.0 if z < 0 else smoothstep(0, .09, z) * exp(-maxf(0, z - .09) * lerpf(5.5, 3.0, peso))
	var tr := .010 * peso * sin(s * 43) * clampf(wf, 0, 1) * float(acao in ["empurra", "puxa", "levanta"])                                        # esforco: tremor curto so enquanto faz forca
	for q in [["a", wa], ["f", wf], ["r", wr]]:
		var w: float = q[1] * o.get("quanto", 1.0); if absf(w) < .004: continue
		var K: Array = CORPO[acao][q[0]]; x.quadril.position += Vector3(K[0][0], K[0][1], K[0][2]) * w
		_soma(x, "torso", Vector3(K[1][0] + tr, K[1][1], 0), w); _soma(x, "cabeca", Vector3(K[2][0] - tr, K[2][1], 0), w)
		for l in ["E", "D"]: var g := 1.0 if l == "E" else -1.0; _vai(x, "uarm" + l, Vector3(K[3][0], 0, g * K[3][1]), clampf(w, 0, 1)); _vai(x, "farm" + l, Vector3(K[3][2], 0, 0), clampf(w, 0, 1))
	var wm := 0.0
	if o.has("maos"):
		wm = smoothstep(t0 - ta * .8, t0 - .04, s) * (1.0 if o.get("segue", false) else 1 - smoothstep(0, .18, z))
		for volta in 2:                                                                                                                             # mao nao chega: o corpo todo chega mais perto (ate 22 cm); se ainda faltar, avisa no log
			var falta := Vector3.ZERO; for i in 2: var om := x.ponto("uarm" + ["E", "D"][i]); var dv: Vector3 = o.maos[i] - om; falta += dv.normalized() * maxf(0, dv.length() - .49) * .5
			if volta == 1:
				if wm > .95 and falta.length() > .04: print("MAO LONGE t=%.2f falta=%.2f" % [agora16, falta.length()])
				break
			falta = x.raiz.global_basis.inverse() * falta.limit_length(.22); falta.y = clampf(falta.y, -.14, .02); x.quadril.position += falta * 1.15 * wm
	var t := s; var G: float = x.no("g", t); var inv := x.raiz.transform.affine_inverse(); var al := x.altura(t)
	for l in ["E", "D"]: var f: Array = x.pe(l, t); x.perna(l, inv * (f[0] + Vector3(0, al[0] * (.8 if f[3] else 1.0), 0)), f[1] - G, f[2] + .55 * minf(1, al[0] * 6))
	if wm > 0: x.braco("E", o.maos[0], wm); x.braco("D", o.maos[1], wm)
	x.vestir(.02 * wr * sin(s * 14))                                                                                                                # respira fundo depois do esforco
func _soma(x: Ator, j: String, e: Vector3, w: float) -> void: x.p[j].quaternion = x.p[j].quaternion * Quaternion.from_euler(e * w)
func _vai(x: Ator, j: String, e: Vector3, w: float) -> void: x.p[j].quaternion = x.p[j].quaternion.slerp(Quaternion.from_euler(e), w)
