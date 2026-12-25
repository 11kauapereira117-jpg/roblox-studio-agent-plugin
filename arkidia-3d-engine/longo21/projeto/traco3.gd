class_name Traco3
extends MeshInstance3D
# Malha refeita a cada quadro: tubos e bolas com contorno colorido de espessura igual na tela. Tudo que e gente ou objeto de cena passa por aqui.
var P := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var am := ArrayMesh.new()
const LUZ := "
uniform vec3 ceu=vec3(.62,.68,.80); uniform vec3 chao=vec3(.50,.40,.34); uniform vec3 sol=vec3(1.05,.92,.72); uniform vec3 abajur=vec3(0.); uniform vec3 abpos=vec3(0.); uniform vec4 nevoa=vec4(0.);
vec3 volume(vec3 n, vec3 w){ float h=n.y*.5+.5; vec3 a=mix(chao,ceu,h); vec3 d=abpos-w; float q=length(d); a+=abajur*clamp(dot(n,d/q)*.6+.4,0.,1.)/(.35+q*q); return a; }"
const AM := "
uniform vec4 am[12]; uniform int nam=0; uniform vec4 pc[6]; uniform vec4 pn[6]; uniform int npl=0; uniform float lim=.0175;
vec3 amassa(vec3 v, inout vec3 n){
 for(int i=0;i<npl;i++){ vec3 d=v-pc[i].xyz; float q=length(d); if(q<pc[i].w){ float s=dot(d,pn[i].xyz)-pn[i].w; float fo=pc[i].w/1.35-pn[i].w; float e=.012*pc[i].w; float k=.5*(s+sqrt(s*s+e*e)); v-=pn[i].xyz*k; vec3 l=d-pn[i].xyz*dot(d,pn[i].xyz); float z=(s+.18*pc[i].w)/(.22*pc[i].w); v+=normalize(l+1e-5)*max(fo,0.)*.34*exp(-z*z); n=normalize(mix(n,pn[i].xyz,smoothstep(0.,.10*pc[i].w,s)*.55)); } }
 for(int i=0;i<nam;i++){ vec3 d=v-am[i].xyz; float q=length(d)+1e-5; float r=am[i].w; if(q<r*1.4){ if(q<r) v+=d/q*(r-q); else v+=d/q*r*.10*sin(3.1416*(q-r)/(r*.4)); } }
 return v; }"
const CHEIO := "shader_type spatial; render_mode ambient_light_disabled, specular_disabled;" + LUZ + AM + "
varying vec3 wn; varying vec3 wp; void vertex(){ VERTEX=amassa(VERTEX,NORMAL); wn=normalize(mat3(MODEL_MATRIX)*NORMAL); wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ vec3 c=COLOR.rgb; float nv=1.-exp(-length(wp-CAMERA_POSITION_WORLD)*nevoa.a); ALBEDO=c*(1.-nv); float b=pow(1.-max(dot(NORMAL,VIEW),0.),3.); EMISSION=mix(c*volume(normalize(wn),wp)*(1.+.25*b),nevoa.rgb,nv); }
void light(){ float d=dot(NORMAL,LIGHT); DIFFUSE_LIGHT+=smoothstep(-.12,.42,d)*mix(.25,1.,ATTENUATION)*ATTENUATION*sol; }"
const RISCO := "shader_type spatial; render_mode unshaded, cull_front, shadows_disabled;" + AM + " uniform float px=7.0; uniform vec4 tinta:source_color=vec4(.13,.09,.26,1.); varying vec3 c;
void vertex(){ vec3 no=NORMAL; vec3 ve=amassa(VERTEX,no); vec4 v=MODELVIEW_MATRIX*vec4(ve,1.); vec3 n=normalize(mat3(MODELVIEW_MATRIX)*no); float w=px*(-v.z)/(abs(PROJECTION_MATRIX[1][1])*540.); w=min(w,lim); v.xyz+=n*w; POSITION=PROJECTION_MATRIX*v; c=COLOR.rgb; }
void fragment(){ ALBEDO=mix(c*c*.30,tinta.rgb,.72); }"
static var todos := []; static var mc: ShaderMaterial; static var mr: ShaderMaterial
static func novo(codigo: String) -> ShaderMaterial: var m := ShaderMaterial.new(); var s := Shader.new(); s.code = codigo; m.shader = s; return m
static func par(li := .0175) -> ShaderMaterial: var a := novo(CHEIO); a.next_pass = novo(RISCO); a.next_pass.set_shader_parameter("lim", li); todos.append(a); return a      # material proprio de quem pode ser amassado
static func contato(mats: Array, e: Dictionary, inv := Transform3D.IDENTITY, esc := 1.0) -> void:   # planos (corpo com corpo) e esferas (mao, braco) que afundam a superficie
	var a := []; var c := []; var n := []; var s := inv.basis.x.length()
	for q in e.get("am", []): a.append(Vector4(0, 0, 0, q[3])); var p := inv * Vector3(q[0], q[1], q[2]); a[-1] = Vector4(p.x, p.y, p.z, q[3] * s)
	for q in e.get("pl", []): var p := inv * Vector3(q[0], q[1], q[2]); var d := (inv.basis * Vector3(q[4], q[5], q[6])).normalized(); c.append(Vector4(p.x, p.y, p.z, q[3] * s)); n.append(Vector4(d.x, d.y, d.z, q[7] * s))
	var na := mini(a.size(), 12); var np := mini(c.size(), 6); a.resize(12); c.resize(6); n.resize(6)
	for i in 12: if a[i] == null: a[i] = Vector4.ZERO
	for i in 6: if c[i] == null: c[i] = Vector4.ZERO; n[i] = Vector4.ZERO
	for m in mats: m.set_shader_parameter("nam", na); m.set_shader_parameter("npl", np); m.set_shader_parameter("am", a); m.set_shader_parameter("pc", c); m.set_shader_parameter("pn", n); m.set_shader_parameter("lim", .0175 * esc)
func _init() -> void:
	if mc == null: mc = novo(CHEIO); mr = novo(RISCO); mc.next_pass = mr
	mesh = am; extra_cull_margin = 50; material_override = mc
func zera() -> void: P.clear(); N.clear(); C.clear(); I.clear()
func fecha() -> void:
	am.clear_surfaces()
	if P.is_empty(): return
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_INDEX] = I; am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
func anel(o: Vector3, x: Vector3, y: Vector3, rx: float, ry: float, c: Color, k: int, primeiro: bool, eixo := Vector3.ZERO, inc := 0.0) -> void:
	var b := P.size()
	for i in k + 1:
		var a := TAU * i / k; var co := cos(a); var si := sin(a); P.append(o + x * (co * rx) + y * (si * ry)); N.append((x * (co * ry) + y * (si * rx) + eixo * inc * maxf(rx, ry)).normalized()); C.append(c)
	if primeiro: return
	var q := b - k - 1
	for i in k: I.append_array([q + i, b + i, b + i + 1, q + i, b + i + 1, q + i + 1])
# tubo com pontas redondas; achata = raio do lado / raio da frente; ref = direcao "de lado"
func tubo(p: Array, r: Array, c: Color, k := 14, achata := 1.0, ref := Vector3.ZERO, redondo := true) -> void:
	var n := p.size()
	if n < 2: return
	var tg: Vector3 = (p[1] - p[0]).normalized(); var x: Vector3 = ref - tg * ref.dot(tg)
	if x.length() < .001: x = tg.cross(Vector3.UP if absf(tg.y) < .9 else Vector3.RIGHT)
	x = x.normalized(); var pr := true
	if redondo:
		for a in [1.5706, 1.05, .55]: anel(p[0] - tg * r[0] * sin(a), x, tg.cross(x), r[0] * cos(a) * achata, r[0] * cos(a), c, k, pr, -tg, tan(a)); pr = false
	for i in n:
		var t: Vector3 = ((p[mini(i + 1, n - 1)] - p[i]).normalized() + (p[i] - p[maxi(i - 1, 0)]).normalized()).normalized(); if t.length() < .5: t = tg
		x = (x - t * x.dot(t)).normalized(); tg = t; var dl: float = maxf(.0001, (p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)]).length()); anel(p[i], x, t.cross(x), r[i] * achata, r[i], c, k, pr, t, -(r[mini(i + 1, n - 1)] - r[maxi(i - 1, 0)]) / dl); pr = false
	if redondo: for a in [.55, 1.05, 1.5706]: anel(p[n - 1] + tg * r[n - 1] * sin(a), x, tg.cross(x), r[n - 1] * cos(a) * achata, r[n - 1] * cos(a), c, k, false, tg, tan(a))
func bola(m: Transform3D, r: Vector3, c: Color, k := 18, l := 10) -> void:
	var b := P.size()
	for j in l + 1:
		var v := PI * j / l
		for i in k + 1: var a := TAU * i / k; var d := Vector3(sin(v) * cos(a), cos(v), -sin(v) * sin(a)); P.append(m * (d * r)); N.append((m.basis * (d / r)).normalized()); C.append(c)
	for j in l: for i in k: var q := b + j * (k + 1) + i; I.append_array([q, q + k + 2, q + k + 1, q, q + 1, q + k + 2])
func caixa(m: Transform3D, t: Vector3, c: Color, tampa = null) -> void:
	for q in [[Vector3.RIGHT, Vector3.UP, Vector3.BACK], [Vector3.LEFT, Vector3.UP, Vector3.FORWARD], [Vector3.UP, Vector3.BACK, Vector3.RIGHT], [Vector3.DOWN, Vector3.BACK, Vector3.LEFT], [Vector3.BACK, Vector3.UP, Vector3.LEFT], [Vector3.FORWARD, Vector3.UP, Vector3.RIGHT]]:
		var b := P.size(); var cc: Color = tampa if tampa != null and absf(q[0].y) > .5 else c
		for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]: var d: Vector3 = q[0] + q[1] * e[0] + q[2] * e[1]; P.append(m * (d * t * .5)); N.append((m.basis * (q[0] * 1.0 + (q[1] * e[0] + q[2] * e[1]) * .55)).normalized()); C.append(cc)
		I.append_array([b, b + 2, b + 1, b, b + 3, b + 2])
