extends "res://palco15.gd"
# Palco da cidade dentro da pia: materiais, agua com nivel continuo, objetos moveis e ferramentas de cena. O roteiro fica em cena.gd.
const CAB0 := "uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; uniform vec4 marca[40]; uniform float marca_y[40]; uniform int n_marca = 0; uniform float tt = 0.; varying vec3 w; varying vec3 nn; float contato(){ float so = 1.; if (nn.y > .6) for (int i=0;i<n_marca;i++){ float d = length(w.xz-marca[i].xy)/marca[i].z; if (d<1. && abs(w.y-marca_y[i])<.45) so *= 1.-marca[i].w*smoothstep(1.,.30,d); } return so; } vec3 sala(vec3 d){ vec3 c = mix(vec3(.34,.32,.30), vec3(.74,.82,.85), smoothstep(-.25,.65,d.y)); c *= 1.-.45*smoothstep(.16,.0,abs(d.y-.06)); vec3 f = normalize(vec3(-.62,.50,.60)); vec3 x = normalize(cross(vec3(0.,1.,0.),f)); vec3 y = cross(f,x); float a = dot(d,f); vec2 q = vec2(dot(d,x),dot(d,y))/max(a,.05); float k = a > .05 ? smoothstep(.36,.31,abs(q.x))*smoothstep(.46,.41,abs(q.y))*smoothstep(.012,.03,abs(q.x))*smoothstep(.012,.03,abs(q.y)) : 0.; return c + vec3(1.,.95,.84)*k*.95; } "
const CAB := "shader_type spatial; " + CAB0
const VTX := "void vertex(){ w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; nn = (MODEL_MATRIX*vec4(NORMAL,0.)).xyz; } "
const REF := "vec3 vv = normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz); vec3 n3 = normalize(nn); vec3 rr = reflect(-vv,n3); float fr = pow(1.-clamp(dot(vv,n3),0.,1.),4.); "
const PC := {
	"pc_fosco": CAB + VTX + "void fragment(){ float v = texture(ruido, w.xz*.11+w.y*.07).r; vec3 c = pow(COLOR.rgb, vec3(1.25)); ALBEDO = c*(.74+.19*v)*contato()*mix(.80,1.,smoothstep(0.,1.1,w.y)); ROUGHNESS = .82; SPECULAR = .25; }",
	"pc_rua": CAB + VTX + "void fragment(){ float v = texture(ruido, w.xz*.23).r; float g = texture(ruido, w.xz*1.7).r; vec3 c = pow(COLOR.rgb, vec3(1.25)); ALBEDO = c*(.80+.18*v+.12*g)*contato(); ROUGHNESS = .78; SPECULAR = .3; }",
	"pc_cera": CAB + VTX + "void fragment(){ " + REF + "float v = texture(ruido, w.xz*.03).r; vec3 c = pow(COLOR.rgb, vec3(1.5))*vec3(.575,.605,.625)*(.93+.10*v)*mix(.80,1.,smoothstep(0.,9.,w.y)); ALBEDO = c*contato(); EMISSION = sala(rr)*(.055+.50*fr); ROUGHNESS = .22; SPECULAR = .55; }",
	"pc_marmore": CAB + VTX + "void fragment(){ " + REF + "float v = texture(ruido, w.xz*.012).r; float u = texture(ruido, w.xz*.02+v*.4).r; float r = smoothstep(.05,.0,abs(u-.5)); vec3 c = mix(vec3(.40,.37,.35), vec3(.55,.51,.48), v); ALBEDO = mix(c, vec3(.72,.69,.65), r*.6); EMISSION = sala(rr)*(.02+.35*fr); ROUGHNESS = .3; }",
	"pc_azul": CAB + VTX + "void fragment(){ vec2 p = abs(nn.z) > .5 ? w.xy : w.zy; vec2 q = p/vec2(9.,9.); vec2 f = abs(fract(q)-.5); float r = smoothstep(.482,.490,max(f.x,f.y)); float k = fract(sin(dot(floor(q),vec2(12.9,78.2)))*43758.5); vec3 c = mix(vec3(.42,.58,.61), vec3(.48,.63,.65), k); ALBEDO = mix(c, vec3(.72,.76,.76), r); ROUGHNESS = .3; }",
	"pc_cromo": CAB + VTX + "void fragment(){ " + REF + "ALBEDO = COLOR.rgb*.30*contato(); EMISSION = pow(sala(rr), vec3(1.15))*COLOR.rgb*(.80+.4*fr); ROUGHNESS = .15; SPECULAR = .6; }",
	"pc_vidro": CAB + VTX + "void fragment(){ " + REF + "float v = texture(ruido, floor(w.xz*.9)*.137+floor(w.y*.55)*.21).r; vec3 c = pow(COLOR.rgb, vec3(1.6))*.55; ALBEDO = c; EMISSION = sala(rr)*(.12+.5*fr) + vec3(1.,.72,.36)*.50*step(.60,v); ROUGHNESS = .1; }",
	"pc_vidro2": CAB + VTX + "void fragment(){ " + REF + "ALBEDO = COLOR.rgb*.75; EMISSION = sala(rr)*(.10+.6*fr); ROUGHNESS = .1; }",
	"pc_espelho": CAB + VTX + "void fragment(){ float d = smoothstep(.0,.02,abs(fract((w.x+w.y*.6)*.03)-.5)-.18); ALBEDO = vec3(.30); EMISSION = mix(vec3(.62,.74,.77), vec3(.70,.81,.83), d)*.62; ROUGHNESS = .1; }",
	"pc_luz": CAB + VTX + "void fragment(){ ALBEDO = vec3(.3); EMISSION = COLOR.rgb*.95; }",
	"pc_borracha": CAB + VTX + "void fragment(){ " + REF + "ALBEDO = COLOR.rgb*.42*contato(); EMISSION = sala(rr)*(.03+.25*fr); ROUGHNESS = .5; }",
	"pc_plastico": CAB + VTX + "void fragment(){ " + REF + "ALBEDO = pow(COLOR.rgb,vec3(1.3))*.95*contato(); EMISSION = sala(rr)*(.03+.35*fr); ROUGHNESS = .28; SPECULAR = .5; }",
	"pc_cerda": CAB + VTX + "void fragment(){ float l = texture(ruido, vec2(w.x*1.9, w.z*1.9)).r; ALBEDO = pow(COLOR.rgb,vec3(1.2))*(.72+.36*l); ROUGHNESS = .6; }",
	"pc_cabelo": CAB + VTX + "void fragment(){ " + REF + "ALBEDO = COLOR.rgb*.55; EMISSION = vec3(.55,.45,.38)*fr*.35; ROUGHNESS = .38; SPECULAR = .5; }",
	"pc_corda": CAB + VTX + "void fragment(){ float l = sin((UV.x*3.+UV.y*30.)*6.283); ALBEDO = vec3(.66,.50,.30)*(.85+.15*l); ROUGHNESS = .8; }",
	"pc_gota": CAB + VTX + "void fragment(){ " + REF + "ALBEDO = vec3(.34,.68,.80); EMISSION = sala(rr)*(.22+.55*fr); ROUGHNESS = .06; SPECULAR = .7; }",
	"pc_jato": CAB + "void vertex(){ float y = (MODEL_MATRIX*vec4(VERTEX,1.)).y; VERTEX.xz *= 1.+.06*sin(y*1.7+tt*16.)+.05*sin(y*3.1+tt*23.+VERTEX.x*3.); w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; nn = (MODEL_MATRIX*vec4(NORMAL,0.)).xyz; } void fragment(){ " + REF + "float a = atan(nn.z,nn.x)/6.283; float s = texture(ruido, vec2(a*1.5, w.y*.035+tt*1.35)).r; float q = texture(ruido, vec2(a*4., w.y*.08+tt*2.3)).r; vec3 c = mix(vec3(.36,.68,.79), vec3(.95,.98,1.), smoothstep(.40,.72,s*.6+q*.5)); ALBEDO = c; EMISSION = sala(rr)*(.08+.35*fr); ROUGHNESS = .12; }",
	"pc_agua": "shader_type spatial; render_mode cull_disabled; " + CAB0 + "uniform vec4 pred[16]; uniform int n_pred = 0; uniform vec4 onda[30]; uniform int n_onda = 0; uniform float agito = .5; uniform float redemo = 0.; uniform float raio = 99.; uniform vec2 ab = vec2(21.,17.); void vertex(){ vec3 p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float d = length(p.xz-vec2(0.,-12.5)); float y = (.05+.07*agito)*(sin(p.x*.8+tt*2.3)+sin(p.z*.95-tt*2.0+1.)+.6*sin((p.x+p.z)*1.7+tt*3.4)) + .22*exp(-d*.16)*sin(d*1.5-tt*9.); float r = length(p.xz-vec2(0.,-1.)); y -= redemo*min(1.7, max(p.y-.16,0.)*.8)*exp(-r*r/9.); VERTEX.y += y*smoothstep(.02,.4,p.y); w = p; nn = vec3(0.,1.,0.); } float ru(vec2 p){ return texture(ruido,p*.045+vec2(tt*.021,tt*.034)).r*.6+texture(ruido,p*.13-vec2(tt*.05,tt*.03)).r*.4; } void fragment(){ vec2 p = w.xz; float n = ru(p); float d0 = length(p-vec2(0.,-12.5)); if (d0+n*3. > raio) discard; vec3 n4 = normalize(vec3((ru(p+vec2(-.12,0.))-ru(p+vec2(.12,0.)))*5.5, 1., (ru(p+vec2(0.,-.12))-ru(p+vec2(0.,.12)))*5.5)); vec3 vv = normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz); float fr = pow(1.-clamp(dot(vv,n4),0.,1.),3.); vec3 c = mix(vec3(.10,.40,.50), vec3(.26,.62,.70), smoothstep(.3,.7,n)); float f = smoothstep(5.2,1.0,d0+n*2.4); f = max(f, .55*smoothstep(.55,.95,sin(d0*1.5-tt*9.+n*3.))*exp(-d0*.13)); for (int i=0;i<n_pred;i++){ vec2 q = abs(p-pred[i].xy)-pred[i].zw; float sd = length(max(q,vec2(0.))); f = max(f, smoothstep(.34,.02,sd+(n-.5)*.7+.07*sin(tt*2.6+p.x+p.y))); } for (int i=0;i<n_onda;i++){ float d = length(p-onda[i].xy); float r = onda[i].z; if (onda[i].w > 1.5 && d < r*.84) discard; f = max(f, min(onda[i].w,.85)*smoothstep(.20,.02,abs(d-r+(n-.5)*.35))); f = max(f, .5*min(onda[i].w,.85)*smoothstep(.10,.0,abs(d-r*1.65-.1*sin(tt*3.)+(n-.5)*.3))); } f = max(f, smoothstep(.972,.992,length(p/ab)+(n-.5)*.02)); f = max(f, agito*.75*smoothstep(.60,.72,texture(ruido,p*.05+vec2(tt*.08,-tt*.02)).r)*smoothstep(.45,.62,texture(ruido,p*.31+tt*.05).r)); float r = length(p-vec2(0.,-1.)); float an = atan(p.y+1.,p.x)+log(r+.3)*2.6+tt*5.; f = max(f, redemo*smoothstep(.35,.9,sin(an*3.+n*2.))*smoothstep(11.,1.5,r)); c = mix(c, vec3(.03,.14,.19), redemo*smoothstep(2.4,.3,r)); f = clamp(f,0.,1.); ALBEDO = mix(c, vec3(.93,.97,.98), f*.92); EMISSION = sala(reflect(-vv,n4))*(.05+.55*fr)*(1.-f*.8); NORMAL = normalize((VIEW_MATRIX*vec4(n4,0.)).xyz); ROUGHNESS = mix(.10,.7,f); SPECULAR = .6; if (!FRONT_FACING) { ALBEDO = vec3(.10,.40,.48); EMISSION = mix(vec3(.10,.42,.50), vec3(.60,.92,.95), smoothstep(.42,.70,n+.12*n4.x)); } }"}
const LA := 4.435
const AL := 6.635
const TE := 3.62
const PRED := [[-12, -8, 3, 2.5], [-17, -1.6, 1.8, 2.5], [8, -10.2, 2.5, 2], [14.6, -7.6, 2.2, 2.2], [6.6, 8.9, 2.3, 2.3], [12.6, 10, 2.5, 1.9], [-13, 11.4, 2.7, 1.5], [-6, 11.8, 1.9, 2], [-7.2, -12, 1.8, 1.5], [-17.4, 5.4, 1.7, 2.1], [-11, 5.5, 4, 2.5], [13, 2, 3, 3]]
const NIV := [[0, 0], [2.4, .02], [4.2, .10], [9, .16], [14.9, .22], [16.2, .30], [17.7, .52], [18.7, 1.15], [19.8, 1.65], [24.9, 2.2], [32, 2.55], [36.5, 2.8], [50, 3.25], [66, 3.75], [73.7, 4.35], [77.3, 4.85], [82, 5.5], [86.6, 6.35], [88.35, 6.62], [90.4, 5.1], [91.7, 4.38], [93.2, 4.0], [94.2, 2.4], [95.0, .7], [95.8, .12], [95.86, 0]]
const ALT := {"GERALDO": .95, "GERALDO2": .95, "FORTE": 1.12, "MOR3": .80, "MOR4": .92, "RICO": 1.04, "PREFEITO": 1.03, "MOR1": .97, "RICA": .98}
var L := 0.0
var ondas := []
var alturas := []
var tg := 0.0
const EE := .84
const EH := .63
var EB := Vector3(11.4, 7.27, 2)
var sub := false
func v(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
func material(n: String) -> Material:
	if n.begins_with("pc_"):
		if not mats.has(n): mats[n] = shader(PC[n])
		return mats[n]
	return super.material(n)
func nivel(t: float) -> float:
	for i in range(1, NIV.size()): if t < NIV[i][0]: return lerpf(NIV[i - 1][1], NIV[i][1], (t - NIV[i - 1][0]) / (NIV[i][0] - NIV[i - 1][0]))
	return 0.0
func solo(p: Vector3) -> float:
	if p.y > 6.3 and p.x > 10: return AL if p.x < 15.9 and p.y < 7.2 else p.y
	if p.y > 4.2 and p.x < -6.9: return LA
	if p.y > 3.4 and absf(p.x) < 4: return TE
	return .062
func mancha(p: Vector3, r: float, f := .5, _c := .062) -> void: 
	if marcas.size() < 40: alturas.append(solo(p))
	super.mancha(p, r, f, solo(p))
func onda(p: Vector3, r: float, f := .8) -> void: if ondas.size() < 30: ondas.append(Vector4(p.x, p.z, r, f))
# ---------- mundo: tudo que tem lugar fixo no mapa. o = o que muda neste plano
func mundo(t: float, o := {}) -> void:
	tg = t; ondas = []; alturas = []; L = o.get("L", nivel(t)); cena(["A"]); var seco: bool = o.get("seco", false)
	universo({"base": "nublado", "giro": -42, "altura": 44, "luz": "FFEFD6", "forca": 1.12, "amb": "B9CBD6", "ambf": .60, "alto": "C4D6D8", "baixo": "E9E6DC", "nevoa": "CBDADC", "expo": 1.10, "sat": 1.16, "cont": 1.10, "contra": .55, "frente": .16}, t); nuvens.visible = false
	if not seco:
		var sh := ob("shopping", o.get("shop", v(0, .86, -1)), o.get("shopr", Vector3.ZERO)); ob("tampa", o.get("tampa", v(0, 0, -1)), o.get("shopr", Vector3.ZERO))
		if o.get("nome", true):
			var l := texto("SHOPPING", Vector3.ZERO, 0, .0165, Color("FFF3D6")); l.transform = sh.transform * Transform3D(Basis.IDENTITY, v(0, 7.17, 1.78))
	texto("PADARIA", v(-11, 2.95, 8.22), 0, .0085, Color("F6E7C4")); texto("MERCADO", v(6.6, 2.95, 11.34), 0, .0085, Color("F6E7C4")); texto("HOTEL", v(-12, 2.95, -5.35), 0, .0085, Color("F6E7C4"))
	var q := texto("SAÍDA DE", v(25.87, 11.16, 2), -PI / 2, .0062, Color("F4FFF6")); q = texto("EMERGÊNCIA", v(25.87, 10.72, 2), -PI / 2, .0062, Color("F4FFF6"))
	var ang: float = o.get("escova", PI / 2 - .01); var eb: Vector3 = o.get("eb", v(EB.x, AL + EH * (1 - sin(clampf(ang, 0, PI / 2))), EB.z)); ob("escova", eb, Vector3(o.get("erola", 0.0), 0, ang), EE)
	var cb: float = o.get("cabelo", 0.0)
	if cb < 1.5: var m := ob("cabelo", v(25.95, 8.2, 2) + o.get("cabelo_p", Vector3.ZERO), Vector3(.02 * sin(t * 1.7), 0, .03 * sin(t * 2.1))); m.scale = Vector3(1, 1 + cb * .25, 1)
	var fl: float = o.get("jato", 1.0); var ya := maxf(L, .06)
	if fl > 0: var j := ob("jato", v(0, ya - .1, -13.0)); j.scale = Vector3(1.75 * fl, 24.3 - ya, 1.75 * fl); material("pc_jato").set_shader_parameter("tt", t); gotas(v(0, ya + .1, -12.6), t, 16, 5.2 * sqrt(fl), .22, true)
	if L > .085 or o.has("poca"):
		var y: float = L if not o.has("poca") else .30; var A := Vector2(21 + 4.85 * (1 - exp(-y / 3)) + .1 * y, 17 + 4.85 * (1 - exp(-y / 3)) + .1 * y); var ag := ob("agua", v(0, y, 0) if not o.has("poca") else v(0, .30, -1))
		if o.has("poca"): A = Vector2(4.1, 4.1)
		ag.scale = Vector3(A.x, 1, A.y); ag.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ag.extra_cull_margin = 30; var m: ShaderMaterial = material("pc_agua")
		m.set_shader_parameter("ab", A if not o.has("poca") else Vector2(99, 99)); m.set_shader_parameter("tt", t); m.set_shader_parameter("agito", o.get("agito", clampf(.25 + L * .14, 0, .95))); m.set_shader_parameter("redemo", o.get("redemo", 0.0)); m.set_shader_parameter("raio", 99.0 if t > 15 or o.has("poca") else lerpf(3.0, 42.0, clampf((t - 2.4) / 13.0, 0, 1)))
		var R := PackedVector4Array(); for r in PRED: R.append(Vector4(r[0], r[1], r[2], r[3]))
		if not seco: R.append(Vector4(0, -1.9, 3.7, 2.8) if L > .9 else Vector4(0, -1, 4.6, 4.6))
		var n := R.size(); R.resize(16); m.set_shader_parameter("pred", R); m.set_shader_parameter("n_pred", 0 if o.has("poca") else n)
		if o.get("boia", true) and L > .5: boiando(t)
	elif o.get("boia", true): parados()
func parados() -> void:
	ob("carro3", v(-1.75, .062, 6.6)); ob("carro2", v(-13, .062, -3.6), Vector3(0, PI / 2, 0)); ob("carro1", v(9.5, .062, -3.4), Vector3(0, -PI / 2, 0))
	for c in [v(-1.75, .06, 6.6), v(-13, .06, -3.6), v(9.5, .06, -3.4)]: mancha(c, 1.5, .5)
func bob(t: float, k: float) -> float: return .07 * sin(t * 2.1 + k) + .04 * sin(t * 3.7 + k * 2)
func boiando(t: float) -> void:                                             # cada coisa deriva no mesmo caminho o episodio inteiro
	for q in [["carro2", v(-6.4, 0, -4.2), .22, 1.0, 2.0], ["carro1", v(6.8, 0, -4.6), -.18, .4, 4.0], ["caixote", v(-3.4, 0, 8.0), .5, 0.0, 1.0], ["caixote", v(4.4, 0, 4.6), -.4, 0.0, 5.0], ["caixote", v(18.2, 0, 7.4), .3, 0.0, 2.6], ["caixote", v(-8.5, 0, -1.2), .3, 0.0, 3.3]]:
		var p: Vector3 = q[1] + v(1.1 * sin(t * .21 + q[4]), 0, .9 * cos(t * .26 + q[4])); p.y = maxf(.062, L - (.42 if q[0] != "caixote" else .38) + bob(t, q[4])); ob(q[0], p, Vector3(.06 * sin(t * 1.9 + q[4]), t * q[2] * .5 + q[4], .07 * sin(t * 1.6 + q[4]))); onda(p, 1.45 if q[0] != "caixote" else .60, .75)
func tampinha(k: int, p: Vector3, t: float, gira := 0.0) -> float:           # devolve a altura do piso do barco
	var y := L - .24 + bob(t, k * 2.0); ob("tampinha%d" % (k % 3), v(p.x, y, p.z), Vector3(.05 * sin(t * 2.2 + k), gira, .05 * sin(t * 1.8 + k * 3))); onda(p, 1.36, 2.0); return y + .12
func gotas(p: Vector3, s: float, n: int, vel: float, e: float, sempre := false, abre := 1.0, semente := 0.0) -> void:   # respingo em arco
	n = int(n * 1.7)
	for i in n:
		var vida := .75 + .5 * h(i, 3 + semente); var x := fposmod(s + i * vida / n * 3.7, vida) if sempre else s; if x < 0 or x > 1.6: continue
		var a_ := TAU * h(i, 1 + semente + (floorf((s + i * vida / n * 3.7) / vida) if sempre else 0.0)); var u := vel * (.45 + .75 * h(i, 2 + semente)); var d := v(cos(a_) * u * .55 * abre, u * .95, sin(a_) * u * .55 * abre); var q := p + d * x + v(0, -4.9 * x * x, 0)
		if q.y > p.y - .5: var g := ob("gota", q); var ve := d + v(0, -9.8 * x, 0); var tm := e * .46 * (.35 + .95 * h(i, 5) * h(i, 6)) * clampf(1.5 - x, .2, 1); g.basis = Basis(Quaternion(Vector3.UP, ve.normalized())) * Basis.from_scale(Vector3(tm, tm * (1.0 + ve.length() * .16), tm)); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func lente_em(de: Vector3, para: Vector3, fov: float, t: float, bate := -1.0, forca := .15, ab := 1.0, mao_ := .010) -> void:
	var c := [de, para, fov, 0.0, de.distance_to(para)]
	if bate >= 0: c = pancada(c, t, bate, forca)
	filma(c, tg, mao_, ab, -1.0 if c[4] < 12 else c[4] * .45)
func fechar(t: float) -> void:
	super.fechar(t); sol.directional_shadow_max_distance = clampf(foco * 4.0, 22, 125) if foco < 12 else clampf(foco * 2.1, 45, 130)
	var M_ := PackedVector4Array(marcas); M_.resize(40); var Y_ := PackedFloat32Array(alturas); Y_.resize(40); var O := PackedVector4Array(ondas); O.resize(30)
	for n in ["pc_fosco", "pc_rua", "pc_cera", "pc_borracha", "pc_plastico"]: material(n).set_shader_parameter("n_marca", marcas.size()); material(n).set_shader_parameter("marca", M_); material(n).set_shader_parameter("marca_y", Y_)
	if sub: amb.fog_light_color = Color("2E8FA0"); amb.fog_depth_begin = .4; amb.fog_depth_end = 17; amb.fog_density = 1.0; amb.background_color = Color("2E8FA0"); sol.light_color = Color("9FE6EE"); sol.light_energy = .95; amb.ambient_light_color = Color("5FC0CC")
	material("pc_agua").set_shader_parameter("onda", O); material("pc_agua").set_shader_parameter("n_onda", ondas.size())
# ---------- poses do episodio (por cima do andar comum)
func puxando(x: Ator, s: float, f: float, linha: Callable) -> void:         # de lado para a corda, pes firmes, corpo inteiro para tras (-x)
	var gr := x.nome == "FORTE"; var kk := .12 if gr else 1.0                      # ombro largo: inclina menos, abaixa e chega perto, senao a mao nao alcanca a corda
	x.raiz.rotation.z = (.10 + .22 * f) * kk + .015 * sin(s * 21) * f; x.raiz.position.x -= .06 * f
	if gr: x.raiz.position.z += .10; x.raiz.position.y -= .0
	x.r("torso", (.34 if gr else .16) * f, 0, .10 * f * kk); x.r("cabeca", .05, 0, -.10 - .10 * f); x.r("coxaE", 0, 0, .30); x.r("coxaD", 0, 0, -.12 - .10 * f); x.r("canelaD", .28 * f, 0, 0)
	for l in ["E", "D"]: x.braco(l, linha.call(x.raiz.position.x + ((.50 if x.nome != "FORTE" else .46) if l == "E" else -.25)), 1.0)
	x.vestir()
func nadando(x: Ator, s: float) -> void:
	x.raiz.position.y = L - .30 + .05 * sin(s * 5); x.raiz.rotation.x = 1.30; x.r("cabeca", -.75, .25 * sin(s * 5.2), 0); x.r("torso", -.10, .25 * sin(s * 5.2), 0)
	x.r("uarmE", -s * 5.2, 0, .25); x.r("uarmD", -s * 5.2 - PI, 0, -.25); x.r("farmE", -.2); x.r("farmD", -.2)
	for l in ["E", "D"]: var g := 1.0 if l == "E" else -1.0; x.r("coxa" + l, .25 * sin(s * 13) * g); x.r("canela" + l, .25 + .2 * sin(s * 13 + 1) * g)
	x.vestir()
func corda(p: Vector3, q: Vector3, folga := .1, n := 8, e := 2.2) -> void:
	var antes := p
	for i in n:
		var u := (i + 1.0) / n; var x := p.lerp(q, u) - Vector3(0, folga * 4 * u * (1 - u), 0); var d := x - antes; var o := ob("fio", antes); o.basis = Basis.looking_at(-d.normalized(), Vector3.RIGHT if absf(d.normalized().y) > .95 else Vector3.UP) * Basis.from_scale(Vector3(e, e, d.length() * 1.02)); o.material_override = material("pc_corda"); antes = x
func pernas_soltas(x: Ator, s: float, k := 1.0) -> void:
	x.r("coxaE", -.10 + .22 * k * sin(s * 5.1), 0, .10); x.r("coxaD", -.10 - .22 * k * sin(s * 5.1 + .4), 0, -.10); x.r("canelaE", .35 + .22 * k * sin(s * 5.1 + 1.2)); x.r("canelaD", .35 - .22 * k * sin(s * 5.1 + 1.6)); x.r("peE", .35); x.r("peD", .35)
