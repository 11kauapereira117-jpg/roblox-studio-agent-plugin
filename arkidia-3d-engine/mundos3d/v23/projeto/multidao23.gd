extends RefCounted
# GIGANTE COLETIVO V2.3: um corpo feito de milhares de pessoinhas de verdade (cada uma com cabeca, bracos, pernas, rosto e roupa) presas a um esqueleto invisivel.
# Duas formas, HUMANO e CAO, com as MESMAS pessoas: `forma` 0..1 faz cada uma soltar, escalar por fora e se prender no lugar novo, em ordem.
const F := 1.4                                                               # medidas abaixo sao em "metro de desenho"; F leva ao mundo. Gigante de pe = 40*F = 56 m; pessoa = 1.9 m
const SH := """shader_type spatial; render_mode diffuse_lambert_wrap;
uniform float tt = 0.; uniform vec3 tom = vec3(1.); varying vec3 cor; varying vec2 fuv; varying float rosto; varying float som; varying float sm; varying vec3 nn;
mat3 rx(float a){ float c = cos(a), s = sin(a); return mat3(vec3(1.,0.,0.), vec3(0.,c,s), vec3(0.,-s,c)); }
mat3 rz(float a){ float c = cos(a), s = sin(a); return mat3(vec3(c,s,0.), vec3(-s,c,0.), vec3(0.,0.,1.)); }
vec3 hx(float r, float g, float b){ return vec3(r,g,b); }
void vertex(){
	float parte = floor(UV2.x+.5); float memb = floor(UV2.y+.5); float sem = INSTANCE_CUSTOM.x; float ato = floor(INSTANCE_CUSTOM.y+.5); float veste = INSTANCE_CUSTOM.z; float fo = INSTANCE_CUSTOM.w; sm = sem;
	float lado = memb == 1. || memb == 3. ? 1. : -1.; float t = tt*(2.2+1.6*sem)+sem*40.; vec3 v = VERTEX; vec3 n = NORMAL;
	if (memb == 1. || memb == 2.) { float a; float b = 0.;
		if (ato < .5) { a = 0.; b = lado*(1.95+.45*sin(sem*61.+lado*2.)+.07*sin(t)); }
		else if (ato < 1.5) { a = 2.6+.9*sin(t*5.+lado*1.6); b = lado*.6; }
		else if (ato < 2.5) { a = 1.15*sin(t*3.4+(lado>0.?0.:3.14)); }
		else if (ato < 3.5) { a = 0.; b = lado*(2.55+.30*sin(t*2.6)); }
		else if (ato < 4.5) { a = 1.35+.10*sin(t*2.); b = -lado*.28; }
		else { a = .10*sin(t); b = lado*.12; }
		mat3 m = rz(b)*rx(-a); vec3 p = vec3(lado*.40, 1.04, 0.); v = m*(v-p)+p; n = m*n; }
	if (memb == 3. || memb == 4.) { float a = 0.; float b = 0.; if (ato < .5) { b = lado*(.10+.22*fract(sem*17.)); a = -.12-.3*fract(sem*29.+lado*.3); } else if (ato < 1.5) a = 1.1*sin(t*5.+lado*1.6); else if (ato < 2.5) a = 1.05*sin(t*3.4+(lado>0.?3.14:0.)); else if (ato > 3.5 && ato < 4.5) a = 1.45; mat3 m = rz(b)*rx(-a); vec3 p = vec3(lado*.18, .56, 0.); v = m*(v-p)+p; n = m*n; }
	if (memb == 5.) { float a = .16*sin(t*.7+sem*9.); mat3 m = rz(a); v = m*(v-vec3(0.,1.14,0.))+vec3(0.,1.14,0.); n = m*n; }
	VERTEX = v; NORMAL = n; nn = n; fuv = UV; rosto = parte == 5. ? 1. : 0.;
	vec3 pele = mix(vec3(.93,.70,.52), vec3(.38,.22,.14), fract(sem*7.31)*fract(sem*7.31)); float hc = fract(sem*13.7); vec3 cab = hc < .3 ? vec3(.10,.07,.06) : hc < .55 ? vec3(.30,.16,.08) : hc < .72 ? vec3(.62,.36,.12) : hc < .84 ? vec3(.55,.18,.08) : hc < .92 ? vec3(.80,.62,.26) : vec3(.66,.66,.70);
	vec3 calca = mix(COLOR.rgb*.42, vec3(.12,.16,.30), step(.5, fract(sem*23.))); vec3 q = COLOR.rgb;
	if (parte == 0. || parte == 5.) q = mix(pele, COLOR.rgb*1.04, veste > 1.5 ? 1. : 0.); else if (parte == 2.) q = veste > .5 ? COLOR.rgb*.86 : calca; else if (parte == 3.) q = veste > .5 ? COLOR.rgb*.90 : cab; else if (parte == 4.) q = veste > .5 ? COLOR.rgb*.70 : vec3(.90,.88,.84);
	cor = q; som = mix(.50, 1.06, clamp(fo, 0., 1.))*mix(.66, 1.05, smoothstep(.0, 1.3, v.y));
}
void fragment(){
	vec3 c = cor*tom; if (rosto > .5) { vec2 p = fuv; float ab = .55+.45*step(.06, fract(tt*.31+sm*9.)); float o = min(length((p-vec2(-.17,.03))*vec2(1.,.72/ab)), length((p-vec2(.17,.03))*vec2(1.,.72/ab))); float w = fwidth(o)+.004; c = mix(vec3(.97), c, smoothstep(.118-w,.118+w,o)); c = mix(vec3(.03,.02,.03), c, smoothstep(.074-w,.074+w,o)); float bo = length((p-vec2(0.,-.24))*vec2(.62+.5*fract(sm*5.),1.)); c = mix(vec3(.30,.07,.06), c, smoothstep(.05,.07+w,bo)); }
	float fr = pow(1.-clamp(dot(normalize(VIEW),normalize(NORMAL)),0.,1.),2.6); ALBEDO = c*som; EMISSION = c*fr*.20*som; ROUGHNESS = .82; SPECULAR = .2; }
"""
const NUCLEO := "shader_type spatial; render_mode diffuse_lambert_wrap; uniform sampler2D ruido; uniform vec3 tinta; varying vec3 o; void vertex(){ o = VERTEX; } void fragment(){ float v = texture(ruido, o.xy*.11+o.z*.07).r; ALBEDO = tinta*(.22+.30*v); ROUGHNESS = 1.; SPECULAR = 0.; }"
const MOLE := "shader_type spatial; uniform vec3 tinta; void fragment(){ ALBEDO = tinta; ROUGHNESS = .6; }"
# parte: nome, osso, ponta a, ponta b, frente, perfil [[u, rx, rz], ...] (raios de lado e de fundo), grupo, cores, denso
static func _pf(L: Array) -> Array: return L
static func _ov(r: float, z := 0.0, n := 9) -> Array: return range(n).map(func(i): var a: float = PI * i / (n - 1); return [.5 - .5 * cos(a), r * sin(a) + .02, (z if z > 0 else r) * sin(a) + .02])      # ovo entre as pontas
static func _tu(r0: float, r1: float, k := .10) -> Array: return [[0.0, r0 * .35, r0 * .35], [k * .5, r0 * .85, r0 * .85], [k, r0, r0], [1 - k, r1, r1], [1 - k * .5, r1 * .85, r1 * .85], [1.0, r1 * .35, r1 * .35]]
static func humano() -> Array:
	var P := [
		["cabeca", "cabeca", Vector3(0, 26.6, 0), Vector3(0, 40, 0), [[0.0, 3.0, 3.0], [.05, 5.4, 4.8], [.14, 6.9, 6.0], [.35, 7.5, 6.6], [.62, 7.5, 6.7], [.82, 7.0, 6.2], [.94, 5.4, 4.8], [1.0, 2.6, 2.4]], "cab", ["F0B78A", "F4C59A", "E8A878", "F2BC8E"]],
		["orelhaE", "cabeca", Vector3(7.7, 31, 0), Vector3(7.7, 35.6, 0), _ov(1.5, 2.1), "cab", ["F0AE80", "E89C70"]], ["orelhaD", "cabeca", Vector3(-7.7, 31, 0), Vector3(-7.7, 35.6, 0), _ov(1.5, 2.1), "cab", ["F0AE80", "E89C70"]],
		["nariz", "cabeca", Vector3(0, 30.6, 7.3), Vector3(0, 33.6, 7.0), _ov(1.75, 1.7), "nariz", ["E8674E", "F07C5C", "E25A48"]],
		["torso", "torso", Vector3(0, 13.2, 0), Vector3(0, 27.4, 0), [[0.0, 3.0, 2.4], [.06, 5.4, 4.0], [.2, 6.4, 4.7], [.5, 6.9, 5.0], [.78, 7.4, 4.9], [.92, 6.4, 4.0], [1.0, 3.0, 2.4]], "tor", ["E8483A", "F0603C", "D83A3A", "F28A3A", "E8483A"]],
		["uarmE", "uarmE", Vector3(8.2, 24.6, 0), Vector3(9.0, 18.6, 0), _tu(2.7, 2.4, .2), "braE", ["E8483A", "F0603C", "F28A3A"]], ["uarmD", "uarmD", Vector3(-8.2, 24.6, 0), Vector3(-9.0, 18.6, 0), _tu(2.7, 2.4, .2), "braD", ["E8483A", "F0603C", "F28A3A"]],
		["farmE", "farmE", Vector3(9.0, 19.0, 0), Vector3(9.3, 13.0, 0), _tu(2.3, 2.0, .15), "braE", ["F0B78A", "F4C59A", "E8A878"]], ["farmD", "farmD", Vector3(-9.0, 19.0, 0), Vector3(-9.3, 13.0, 0), _tu(2.3, 2.0, .15), "braD", ["F0B78A", "F4C59A", "E8A878"]],
		["maoE", "maoE", Vector3(9.3, 13.6, 0), Vector3(9.4, 9.6, 0), _ov(2.3, 2.5), "braE", ["F0B78A", "F4C59A", "E8A878"]], ["maoD", "maoD", Vector3(-9.3, 13.6, 0), Vector3(-9.4, 9.6, 0), _ov(2.3, 2.5), "braD", ["F0B78A", "F4C59A", "E8A878"]]]
	for l in [["E", 1.0], ["D", -1.0]]:
		var s: float = l[1]; var n: String = l[0]
		P.append(["coxa" + n, "coxa" + n, Vector3(3.4 * s, 15.2, 0), Vector3(3.5 * s, 8.6, 0), _tu(3.4, 3.0, .15), "per" + n, ["3E6FD8", "4F86E8", "2F58B8", "5B9BE8"]])
		P.append(["joelho" + n, "coxa" + n, Vector3(3.5 * s, 11.4, 0), Vector3(3.5 * s, 6.4, 0), _ov(2.6, 2.6), "per" + n, ["3E6FD8", "4F86E8", "2F58B8", "5B9BE8"]]); P.append(["joelhobraco" + n, "uarm" + n, Vector3(9.0 * s, 20.8, 0), Vector3(9.0 * s, 16.8, 0), _ov(2.05, 2.05), "bra" + n, ["F0B78A", "F4C59A", "E8A878"]])      # gente que tapa a dobra quando o joelho ou o cotovelo fecha
		P.append(["canela" + n, "canela" + n, Vector3(3.5 * s, 9.2, 0), Vector3(3.6 * s, 2.6, 0), _tu(3.0, 2.6, .15), "per" + n, ["3E6FD8", "4F86E8", "2F58B8", "5B9BE8"]])
		P.append(["pe" + n, "pe" + n, Vector3(3.6 * s, 1.7, -2.6), Vector3(3.6 * s, 1.35, 6.0), [[0.0, 1.0, 1.0], [.08, 2.1, 1.6], [.3, 2.5, 2.0], [.7, 2.9, 1.5], [.92, 2.7, 1.25], [1.0, 1.6, .8]], "per" + n, ["F0B78A", "F4C59A", "E8A878"]])
		P.append(["dedao" + n, "pe" + n, Vector3((3.6 - 1.75) * s, 1.35, 5.2), Vector3((3.6 - 1.85) * s, 1.45, 8.6), _ov(1.5, 1.45), "per" + n, ["F5A070", "F8B484", "F09468"]])
		for i in 3: P.append(["dedo%d%s" % [i, n], "pe" + n, Vector3((3.6 + .15 + i * 1.05) * s, 1.0, 5.4 - i * .45), Vector3((3.6 + .15 + i * 1.08) * s, .95, 7.7 - i * .55), _ov(.86, .86, 7), "per" + n, ["F0B78A", "F4C59A"]])
		for i in 3: P.append(["dma%d%s" % [i, n], "maoL" + n, Vector3((9.4) * s, 10.6, (i - 1) * 1.45), Vector3((9.35) * s, 7.2, (i - 1) * 1.6), _ov(.95, .95, 7), "bra" + n, ["F0B78A", "F4C59A"]])
		P.append(["polegar" + n, "mao" + n, Vector3((8.2) * s, 12.4, 1.6), Vector3((7.6) * s, 9.9, 3.0), _ov(.95, .95, 7), "bra" + n, ["F0B78A", "F4C59A"]])
	return P
static func cachorro() -> Array:
	var c := ["F28A3A"]; var P := [
		["Dtorso", "Dtorso", Vector3(0, 17.4, -12.0), Vector3(0, 18.4, 11.0), [[0.0, 2.4, 2.4], [.06, 4.6, 4.6], [.22, 5.5, 5.3], [.5, 5.0, 4.6], [.75, 5.9, 6.1], [.93, 5.0, 5.2], [1.0, 2.6, 2.6]], "tor", c],
		["Dpesco", "Dpesco", Vector3(0, 19.6, 8.6), Vector3(0, 27.0, 14.4), _tu(4.1, 3.5, .12), "tor", c],
		["Dcabeca", "Dcabeca", Vector3(0, 23.8, 15.6), Vector3(0, 34.2, 15.6), [[0.0, 2.4, 2.2], [.10, 5.0, 4.6], [.35, 6.1, 5.5], [.65, 6.1, 5.4], [.88, 4.6, 4.2], [1.0, 2.0, 1.9]], "cab", c],
		["Dfocinho", "Dcabeca", Vector3(0, 27.4, 19.2), Vector3(0, 26.8, 26.4), [[0.0, 3.2, 2.7], [.5, 3.0, 2.4], [.85, 2.6, 2.1], [1.0, 1.4, 1.1]], "foc", c], ["Dnariz", "Dcabeca", Vector3(0, 28.4, 25.4), Vector3(0, 28.7, 27.5), _ov(1.5, 1.2, 7), "nariz", c],
		["DorelhaE", "DorelhaE", Vector3(4.6, 33.0, 14.6), Vector3(9.0, 26.2, 14.4), _ov(2.0, 1.1), "ore", c], ["DorelhaD", "DorelhaD", Vector3(-4.6, 33.0, 14.6), Vector3(-9.0, 26.2, 14.4), _ov(2.0, 1.1), "ore", c]]
	for l in [["E", 1.0], ["D", -1.0]]:
		var s: float = l[1]; var n: String = l[0]
		P.append(["Dfa" + n, "Dfa" + n, Vector3(3.7 * s, 17.0, 8.2), Vector3(3.8 * s, 9.2, 7.6), _tu(2.9, 2.2, .15), "bra" + n, c]); P.append(["Dfb" + n, "Dfb" + n, Vector3(3.8 * s, 9.6, 7.6), Vector3(3.8 * s, 1.6, 8.2), _tu(2.1, 1.8, .12), "bra" + n, c]); P.append(["Dfp" + n, "Dfp" + n, Vector3(3.8 * s, 1.3, 6.6), Vector3(3.8 * s, 1.2, 11.2), _ov(2.3, 1.3), "bra" + n, c])
		P.append(["Dta" + n, "Dta" + n, Vector3(3.6 * s, 17.4, -8.6), Vector3(3.9 * s, 9.4, -7.4), _tu(3.5, 2.4, .15), "per" + n, c]); P.append(["Dtb" + n, "Dtb" + n, Vector3(3.9 * s, 9.8, -7.6), Vector3(3.9 * s, 1.6, -9.6), _tu(2.3, 1.8, .12), "per" + n, c]); P.append(["Dtp" + n, "Dtp" + n, Vector3(3.9 * s, 1.3, -11.0), Vector3(3.9 * s, 1.2, -6.4), _ov(2.3, 1.3), "per" + n, c])
	for i in 8: P.append(["Dcauda%d" % i, "Dcauda%d" % i, CAU[i], CAU[i + 1] + (CAU[i + 1] - CAU[i]) * .12, _tu(1.75 - i * .10, 1.65 - i * .10, .06), "cau", c])
	return P
const CAU := [Vector3(0, 20, -11.0), Vector3(0, 21.6, -13.6), Vector3(0, 23.8, -15.6), Vector3(0, 26.4, -17.0), Vector3(0, 29.2, -17.6), Vector3(0, 32.0, -17.4), Vector3(0, 34.6, -16.4), Vector3(0, 36.8, -14.8), Vector3(0, 38.6, -12.8)]
# de onde saem as pessoas de cada pedaco do cachorro
const DONO := {"tor": ["tor", "cabX"], "cab": ["cab"], "foc": ["cab", "tor"], "nariz": ["nariz"], "ore": ["cab"], "braE": ["braE"], "braD": ["braD"], "perE": ["perE"], "perD": ["perD"], "cau": ["cos"]}

static func quadro(a: Vector3, b: Vector3, fr: Vector3) -> Transform3D:
	var y := (b - a).normalized(); var x := y.cross(fr); x = x.normalized() if x.length() > .001 else y.cross(Vector3.RIGHT).normalized(); return Transform3D(Basis(x, y, x.cross(y)), a)
static func frente_de(a: Vector3, b: Vector3) -> Vector3: return Vector3(0, 0, 1) if absf((b - a).normalized().z) < .8 else Vector3.UP

class Gente:                                                                 # uma forma: quem fica onde, em coordenada do osso
	var n := 0; var osso := PackedInt32Array(); var pos := PackedVector3Array(); var bas := []; var mundo := PackedVector3Array(); var norm := PackedVector3Array(); var cor := PackedColorArray(); var veste := PackedFloat32Array(); var grupo := []; var zona := PackedInt32Array(); var esc := PackedFloat32Array(); var fora := PackedFloat32Array()
var H_ := Gente.new()
var D_ := Gente.new()
var ossos := {}                                                              # nome -> [repouso, comprimento]
var nomes := []
var destino := PackedInt32Array()                                            # pessoa i do humano -> lugar no cachorro
var atraso := PackedFloat32Array()
var sem := PackedFloat32Array()
var mm_longe: MultiMeshInstance3D
var mm_perto: MultiMeshInstance3D
var mat: ShaderMaterial
var nucleos := {}
var extras := {}
var no := Node3D.new()
var now := {}
var U := PackedVector3Array()
static func h(i: int, k: int) -> float: return fposmod(sin(i * 12.9898 + k * 78.233) * 43758.5453, 1.0)

static func pessoa(n: int) -> ArrayMesh:                                       # boneco em blocos arredondados; n = divisoes por face
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	#         centro                    meio tamanho             redondo parte membro
	var Q := [[Vector3(0, .84, 0), Vector3(.33, .31, .21), .35, 1, 0], [Vector3(.18, .32, 0), Vector3(.150, .27, .17), .25, 2, 3], [Vector3(-.18, .32, 0), Vector3(.150, .27, .17), .25, 2, 4], [Vector3(.18, .07, .05), Vector3(.165, .075, .24), .4, 4, 3], [Vector3(-.18, .07, .05), Vector3(.165, .075, .24), .4, 4, 4],
		[Vector3(.45, .84, 0), Vector3(.12, .25, .14), .35, 1, 1], [Vector3(-.45, .84, 0), Vector3(.12, .25, .14), .35, 1, 2], [Vector3(.45, .53, 0), Vector3(.11, .10, .12), .6, 0, 1], [Vector3(-.45, .53, 0), Vector3(.11, .10, .12), .6, 0, 2], [Vector3(0, 1.46, 0), Vector3(.36, .33, .32), .35, 0, 5], [Vector3(0, 1.70, -.06), Vector3(.40, .19, .37), .45, 3, 5], [Vector3(0, 1.52, -.22), Vector3(.385, .28, .17), .4, 3, 5]]
	for q in Q:
		for f in 6:
			var e := [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD][f] as Vector3; var a := Vector3(e.y, e.z, e.x); var b := e.cross(a)
			for i in n:
				for j in n:
					for k in [[0, 0], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1]]:
						var c: Vector3 = e + a * (2.0 * (i + k[0]) / n - 1) + b * (2.0 * (j + k[1]) / n - 1); var r: Vector3 = c.normalized(); var re: float = q[2]; var v: Vector3 = c.lerp(r * 1.18, re); var no_: Vector3 = (e + r * (.25 + re) * 1.2).normalized()
						st.set_uv2(Vector2(5 if q[4] == 5 and q[3] == 0 and f == 4 else q[3], q[4])); st.set_uv(Vector2(c.x, c.y) * .5); st.set_normal((no_ / (q[1] as Vector3) * .3).normalized()); st.add_vertex(q[0] + v * q[1])
	return st.commit()

func semeia(P: Array, G: Gente, passo_: float, humano_: bool) -> void:
	var tudo := []; for p in P: var a: Vector3 = p[2] * F; var b: Vector3 = p[3] * F; var fr := frente_de(a, b); tudo.append([quadro(a, b, fr), (b - a).length(), p])
	var k := 0
	for t in tudo:
		var p: Array = t[2]; var T: Transform3D = t[0]; var L: float = t[1]; var on: String = p[1]; var oi := nomes.find(on); var R0: Transform3D = ossos[on][0].affine_inverse(); var pf: Array = p[4]; var arco := 0.0; var linha := 0; var cores: Array = p[6].map(func(z): return Color(z).srgb_to_linear())
		var pq := 1.0 if p[1] != "cabeca" and p[1] != "Dcabeca" else .84; var miudo: bool = "ded" in p[0] or "dma" in p[0] or "poleg" in p[0] or p[0] in ["nariz", "Dnariz", "orelhaE", "orelhaD"]; if miudo: pq = .78
		for i in pf.size() - 1:
			var A := Vector3(pf[i][0] * L, pf[i][1] * F, pf[i][2] * F); var B := Vector3(pf[i + 1][0] * L, pf[i + 1][1] * F, pf[i + 1][2] * F); var d := A.distance_to(B); if d < .001: continue
			while arco < d:
				var c := A.lerp(B, arco / d); arco += 1.18 * passo_ * pq; linha += 1; var per := PI * (3 * (c.y + c.z) - sqrt((3 * c.y + c.z) * (c.y + 3 * c.z))); var m := maxi(1, int(round(per / (.98 * passo_ * pq))))
				for j in m:
					k += 1; var an := TAU * (j + .5 * (linha % 2) + .22 * (h(k, 1) - .5)) / m; var lo := Vector3(sin(an) * c.y, c.x + .25 * (h(k, 2) - .5), cos(an) * c.z); var nl := Vector3(sin(an) / maxf(c.y, .1), 0, cos(an) / maxf(c.z, .1)).normalized(); var dr := Vector2(B.x - A.x, (B.y + B.z - A.y - A.z) * .5).normalized(); nl = (nl * dr.x + Vector3(0, -dr.y, 0)).normalized()
					var w := T * lo; var nw := (T.basis * nl).normalized(); var dentro := false
					for q in tudo:
						if q[2] == p or "joelho" in p[0]: continue
						var z: Vector3 = (q[0] as Transform3D).affine_inverse() * w; var u: float = z.y / q[1]; if u < 0 or u > 1: continue
						var e := perfil(q[2][4], u) * F; if pow(z.x / e.x, 2) + pow(z.z / e.y, 2) < .80: dentro = true; break
					if dentro: continue
					var zona := 0; var cc: Color = cores[int(h(k, 3) * 97) % cores.size()]; var ve := 0.0; var es := pq
					if h(k, 4) < .13: cc = Color.from_hsv(h(k, 5), .62, .85).srgb_to_linear()
					cc = cc * (.80 + .34 * h(k, 6)); cc.a = 1; var gr: String = p[5]; var x := w.x / F; var y := w.y / F
					if humano_:
						if p[0] == "cabeca":
							if y > 39.0 - .06 * absf(x) or (nw.z < -.15 and y > 29.5) or (absf(x) > 6.2 and y > 35.4 and nw.z < .75): zona = 6; ve = 2.0; cc = Color("4A2A1C").srgb_to_linear() * (.7 + .7 * h(k, 6))
							if nw.z > .3:
								for s in [1.0, -1.0]:
									var ex: float = (x - 2.95 * s) / 1.95; var ey: float = (y - 34.5) / 1.75
									if ex * ex + ey * ey < 1.0: zona = 1 if s > 0 else 2; ve = 2.0; cc = Color(.93, .93, .95) * (.92 + .1 * h(k, 6)); 
									if pow((x - 2.75 * s) / 1.02, 2) + pow((y - 34.3) / 1.05, 2) < 1.0: zona = 3 if s > 0 else 4; ve = 2.0; cc = Color(.012, .010, .016)
									if absf(x - 3.1 * s) < 2.35 and absf(y - 37.35 + .12 * absf(x - 3.0 * s)) < .80: zona = 5 if s > 0 else 7; ve = 2.0; cc = Color("3A1E14").srgb_to_linear() * (.8 + .5 * h(k, 6))
								if zona == 0 and absf(x) < 3.9 and absf(y - 28.6 - .105 * x * x) < .62 - .05 * absf(x): zona = 8; ve = 2.0; cc = Color("8E1F22").srgb_to_linear() * (.8 + .4 * h(k, 6))
							if zona > 0 and zona != 6: es = .74
						elif gr == "tor" and nw.z < -.45: gr = "cos"
						if p[0] == "nariz" or "dedao" in p[0]: ve = 1.0
					var up := Vector3.UP; if absf(nw.y) > .80: up = Vector3(0, 0, 1) if nw.y < 0 else Vector3.UP; nw = Vector3(sin(h(k, 7) * .9 - .45), 0, cos(h(k, 7) * .9 - .45)) if nw.y > 0 else nw
					up = (up - nw * up.dot(nw)).normalized(); up = up.rotated(nw, (h(k, 8) - .5) * .55); var fr := nw; if h(k, 9) < .16 and zona == 0: fr = -nw
					var bw := Basis(up.cross(fr), up, fr) * Basis.from_scale(Vector3.ONE * (es * (.92 + .18 * h(k, 10)))); G.n += 1; G.osso.append(oi); var f0 := w - bw * Vector3(0, .92, .05) if up.dot(Vector3.UP) < .99 or absf((T.basis * nl).y) < .8 else w - Vector3(0, .15, 0)
					G.pos.append(R0 * f0); G.bas.append(R0.basis * bw); G.mundo.append(w); G.norm.append((T.basis * nl).normalized()); G.cor.append(cc); G.veste.append(ve); G.grupo.append(gr); G.zona.append(zona); G.esc.append(es); G.fora.append(.80 + .2 * h(k, 12))
			arco -= d
static func perfil(pf: Array, u: float) -> Vector2:
	for i in pf.size() - 1: if u <= pf[i + 1][0]: var k: float = (u - pf[i][0]) / maxf(.0001, pf[i + 1][0] - pf[i][0]); return Vector2(lerpf(pf[i][1], pf[i + 1][1], k), lerpf(pf[i][2], pf[i + 1][2], k))
	return Vector2(pf[-1][1], pf[-1][2])

func _init(ruido: Texture2D) -> void:
	for P in [humano(), cachorro()]:
		for p in P: if not ossos.has(p[1]): var a: Vector3 = p[2] * F; var b: Vector3 = p[3] * F; ossos[p[1]] = [quadro(a, b, frente_de(a, b)), (b - a).length()]; nomes.append(p[1])
	semeia(humano(), H_, 1.0, true); semeia(cachorro(), D_, 1.0, false); mat = ShaderMaterial.new(); mat.shader = Shader.new(); mat.shader.code = SH; var ord := {}                                                                   # casa cada pessoa com um lugar do cachorro
	for i in H_.n: var g: String = H_.grupo[i]; ord[g] = ord.get(g, []) + [i]; sem.append(h(i, 21))
	destino.resize(H_.n); destino.fill(-1); atraso.resize(H_.n); var lug := {}; for j in D_.n: var g: String = D_.grupo[j]; lug[g] = lug.get(g, []) + [j]
	var sobra := []; var falta := []
	for g in lug:
		var A := []; for q in DONO[g]: if ord.has(q): A.append_array(ord[q]); ord.erase(q); break
		var B: Array = lug[g]; A.sort_custom(func(x, y): return H_.mundo[x].y + H_.mundo[x].x * .3 > H_.mundo[y].y + H_.mundo[y].x * .3); B.sort_custom(func(x, y): return D_.mundo[x].y + D_.mundo[x].x * .3 > D_.mundo[y].y + D_.mundo[y].x * .3)
		if A.size() >= B.size(): 
			var us := {}; for j in B.size(): var i: int = A[int(float(j) * A.size() / B.size())]; destino[i] = B[j]; us[i] = 1
			for i in A: if not us.has(i): sobra.append(i)
		else:
			var us := {}; for z in A.size(): var j: int = B[int(float(z) * B.size() / A.size())]; destino[A[z]] = j; us[j] = 1
			for j in B: if not us.has(j): falta.append(j)
	for g in ord: sobra.append_array(ord[g])
	for z in mini(sobra.size(), falta.size()): destino[sobra[int(float(z) * sobra.size() / mini(sobra.size(), falta.size()))]] = falta[int(float(z) * falta.size() / mini(sobra.size(), falta.size()))]
	var iz := 0; for i in H_.n: if destino[i] < 0: destino[i] = (iz * 7) % D_.n; iz += 1                      # quem sobra reforca o corpo
	for i in H_.n: var g: String = H_.grupo[i]; atraso[i] = ({"braE": .0, "braD": .04, "perE": .16, "perD": .20, "cos": .34, "tor": .26, "cab": .44, "nariz": .5}.get(g, .3) as float) + .22 * h(i, 22)
	for q in [["longe", 1], ["perto", 4]]:
		var x := MultiMeshInstance3D.new(); var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; m.use_custom_data = true; m.mesh = pessoa(q[1]); m.instance_count = 14000 if q[0] == "longe" else 1400; m.visible_instance_count = 0; x.multimesh = m; x.material_override = mat; x.custom_aabb = AABB(Vector3(-900, -50, -900), Vector3(1800, 400, 1800)); no.add_child(x); if q[0] == "longe": mm_longe = x
		else: mm_perto = x
	var sn := Shader.new(); sn.code = NUCLEO
	for w in [[humano(), "H"], [cachorro(), "D"]]:
		for p in w[0]:
			var o := MeshInstance3D.new(); o.mesh = casca(p, .86); var m := ShaderMaterial.new(); m.shader = sn; m.set_shader_parameter("ruido", ruido); var c := Color(p[6][0]).srgb_to_linear(); m.set_shader_parameter("tinta", Vector3(c.r, c.g, c.b)); o.material_override = m; o.custom_aabb = AABB(Vector3.ONE * -40, Vector3.ONE * 80); no.add_child(o); nucleos[w[1] + p[0]] = [o, p[1]]
	var bo := MeshInstance3D.new(); var es := SphereMesh.new(); es.radius = 1; es.height = 2; es.radial_segments = 24; es.rings = 12; bo.mesh = es; var mb := ShaderMaterial.new(); mb.shader = Shader.new(); mb.shader.code = MOLE; mb.set_shader_parameter("tinta", Vector3(.10, .012, .018)); bo.material_override = mb; no.add_child(bo); extras.boca = bo
	print("gigante: ", H_.n, " pessoas; cachorro: ", D_.n, " lugares; sobra ", sobra.size(), " falta ", falta.size())
func casca(p: Array, k: float) -> ArrayMesh:                                    # recheio escuro atras das pessoas, no referencial do osso
	var a: Vector3 = p[2] * F; var b: Vector3 = p[3] * F; var T: Transform3D = (ossos[p[1]][0] as Transform3D).affine_inverse() * quadro(a, b, frente_de(a, b)); var L := (b - a).length(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var pf: Array = p[4]; var N := 18
	for i in pf.size() - 1:
		for j in N:
			for z in [[0, 0], [1, 1], [0, 1], [0, 0], [1, 0], [1, 1]]:
				var q: Array = pf[i + z[0]]; var an: float = TAU * (j + z[1]) / N; st.set_normal(T.basis * Vector3(sin(an), 0, cos(an))); st.add_vertex(T * Vector3(sin(an) * maxf(q[1] * F * k - .55, .1), lerpf(.5, L - .5, q[0]), cos(an) * maxf(q[2] * F * k - .55, .1)))
	return st.commit()

# ---------- esqueleto
static func ik(a: Vector3, c: Vector3, l1: float, l2: float, polo: Vector3) -> Array:   # quadril/ombro a, alvo c: devolve [joelho, ponta]
	var d := c - a; var L := clampf(d.length(), .1, (l1 + l2) * .999); d = d.normalized(); var x := (l1 * l1 - l2 * l2 + L * L) / (2 * L); var y := sqrt(maxf(0, l1 * l1 - x * x)); var p := (polo - d * polo.dot(d)).normalized(); return [a + d * x + p * y, a + d * L]
static func rot(q: Vector3) -> Basis: return Basis.from_euler(Vector3(deg_to_rad(q.x), deg_to_rad(q.y), deg_to_rad(q.z)))
func humano_pose(q: Dictionary) -> Dictionary:                                # q: fase, passo (m), alto, corre 0..1, torso/cabeca Vector3 graus, bracoE/D [frente, abre, cotovelo], agacha, peE/peD desvio
	var J := {}; var f: float = q.get("fase", 0.0); var co: float = q.get("corre", 0.0); var an: float = q.get("anda", 0.0); var pas: float = q.get("passo", 7.0) * F * an; var alt: float = lerpf(2.2, 5.6, co) * F * an; var ba := absf(sin(f * TAU)) * lerpf(.35, 1.1, co) * F * an
	var bac := Vector3(sin(f * TAU) * .5 * F * an, 15.2 * F - lerpf(.4, 1.6, co) * F * an + ba - q.get("agacha", 0.0) * F, 0); var Bb := rot(Vector3(0, sin(f * TAU) * 9 * an, sin(f * TAU) * 3 * an)); var To: Vector3 = q.get("torso", Vector3.ZERO); var Bt := rot(To + Vector3(lerpf(3, 14, co) * an, -sin(f * TAU) * lerpf(6, 13, co) * an, -sin(f * TAU) * 2.5 * an))
	var tb := bac + Vector3(0, -2.0 * F, 0); J.torso = [tb, tb + Bt * Vector3(0, 14.2 * F, 0), Bt * Vector3(0, 0, 1)]; var Bc := Bt * rot(q.get("cabeca", Vector3.ZERO) + Vector3(-lerpf(2, 9, co) * an + sin(f * TAU * 2) * 2.0 * an, 0, 0)); var pc := tb + Bt * Vector3(0, 13.4 * F, 0); J.cabeca = [pc, pc + Bc * Vector3(0, 13.4 * F, 0), Bc * Vector3(0, 0, 1)]
	for l in [["E", 1.0, 0.0], ["D", -1.0, .5]]:
		var s: float = l[1]; var n: String = l[0]; var u := fposmod(f + l[2], 1.0); var hip := bac + Bb * Vector3(3.4 * F * s, 0, 0); var z: float; var y := 0.0; var pt := 0.0                       # metade do ciclo no chao (pe vai para tras), metade no ar
		if u < .5: z = lerpf(1, -1, u * 2)
		else: var w := (u - .5) * 2; z = lerpf(-1, 1, smoothstep(0, 1, w)); y = sin(w * PI); pt = lerpf(48, -22, w) * an * sin(w * PI) if w < .5 else lerpf(13, -26, (w - .5) * 2) * an
		var dv: Vector3 = q.get("pe" + n, Vector3.ZERO) * F; var torn := Vector3(3.6 * F * s, 2.6 * F + y * alt, z * pas) + dv; pt += q.get("ponta" + n, 0.0); var k := ik(hip, torn, 6.6 * F, 6.7 * F, Vector3(.12 * s, 0, 1)); J["coxa" + n] = [hip, k[0], Vector3(0, 0, 1)]; J["canela" + n] = [k[0], k[1], Vector3(0, 0, 1)]
		var Bp := rot(Vector3(pt, 0, 0)); var pe: Vector3 = k[1] + Bp * Vector3(0, -.9 * F, -2.6 * F); J["pe" + n] = [pe, pe + Bp * Vector3(0, -.35 * F, 8.6 * F), Bp * Vector3.UP]
		var br: Array = q.get("braco" + n, [0, 0, 0]); var bal := cos((f + l[2]) * TAU) * lerpf(20, 46, co) * an; var om := tb + Bt * Vector3(8.2 * F * s, 11.4 * F, 0); var Ba := Bt * Basis(Vector3(0, 0, 1), deg_to_rad(s * (7 + br[1]))) * Basis(Vector3.RIGHT, deg_to_rad(-br[0] + bal)); var cot := om + Ba * Vector3(0, -6.05 * F, 0); var Bf := Ba * Basis(Vector3.RIGHT, deg_to_rad(-br[2] - lerpf(12, 72, co) * an - 6)); var pu := cot + Bf * Vector3(0, -5.6 * F, 0)
		J["uarm" + n] = [om, cot, Ba * Vector3(0, 0, 1)]; J["farm" + n] = [cot, pu, Bf * Vector3(0, 0, 1)]; var Bm: Basis = Bf * Basis(Vector3.RIGHT, deg_to_rad(-(br[3] if br.size() > 3 else 0.0))); J["mao" + n] = [pu, pu + Bm * Vector3(0, -4 * F, 0), Bm * Vector3(0, 0, 1)]; var pl := pu + Bm * Vector3(0, -3.0 * F, 0); J["maoL" + n] = [pl, pl + Bm * Vector3(0, -3.4 * F, 0), Bm * Vector3(0, 0, 1)]
	return J
func cao_pose(q: Dictionary) -> Dictionary:                                   # galope: fase, corre; cabeca Vector3; cauda [pontos do mundo do corpo] ou abano
	var J := {}; var f: float = q.get("fase", 0.0); var co: float = q.get("corre", 0.0); var t: float = q.get("t", 0.0); var g := sin(f * TAU); var pul := maxf(0, sin(f * TAU + .6)) * 3.4 * F * co; var incl := deg_to_rad(9 * cos(f * TAU) * co); var B := Basis(Vector3.RIGHT, incl) * rot(q.get("torso", Vector3.ZERO)); var c0 := Vector3(0, 17.8 * F, 0) + Vector3(0, pul - q.get("agacha", 0.0) * F, 0)
	var lev := func(p: Vector3) -> Vector3: return c0 + B * (p * F - Vector3(0, 17.8 * F, 0))
	J.Dtorso = [lev.call(Vector3(0, 17.4, -12)), lev.call(Vector3(0, 18.4, 11)), B * Vector3.UP]; var ce: Vector3 = q.get("cabeca", Vector3.ZERO); var pa: Vector3 = lev.call(Vector3(0, 19.6, 8.6)); var Bn := B * rot(Vector3(ce.x * .5 + 6 * g * co, ce.y * .4, 0)); var pb := pa + Bn * (Vector3(0, 7.4, 5.8) * F); J.Dpesco = [pa, pb, frente_de(Vector3(0, 19.6, 8.6), Vector3(0, 27, 14.4))]
	var Bh := B * rot(ce + Vector3(-5 * g * co, 0, 0)); var hc := pb + Bh * (Vector3(0, -3.2, 1.2) * F); J.Dcabeca = [hc, hc + Bh * Vector3(0, 10.4 * F, 0), Bh * Vector3(0, 0, 1)]
	for l in [["E", 1.0], ["D", -1.0]]:
		var s: float = l[1]; var n: String = l[0]; var o := hc + Bh * (Vector3(4.6 * s, 9.2, -1.0) * F); var fl := deg_to_rad(s * (32 * maxf(0, g) * co + 6 * sin(t * 3 + s))); var dd := Bh * Basis(Vector3(0, 0, 1), fl) * (Vector3(4.4 * s, -6.8, -.2 - 3 * co) * F); J["Dorelha" + n] = [o, o + dd, Bh * Vector3(0, 0, 1)]
		for w in [["f", 8.2, 0.0, 17.0, 7.8, 8.0, -1.0], ["t", -8.6, .46, 17.4, 8.1, 8.3, 1.0]]:
			var u := fposmod(f + w[2] + (.09 if s > 0 else 0.0), 1.0); var hip: Vector3 = lev.call(Vector3(3.7 * s, w[3], w[1])); var z := 0.0; var y := 0.0; var am := 9.0 * F * co
			if u < .42: z = lerpf(1, -1, u / .42)
			else: var v := (u - .42) / .58; z = lerpf(-1, 1, smoothstep(0, 1, v)); y = sin(v * PI)
			var alvo := Vector3(3.85 * s * F, 1.7 * F + y * 6.4 * F * co, w[1] * F + z * am + (-1.0 * F if w[0] == "t" else 0.0)); alvo += (q.get("pata" + w[0] + n, Vector3.ZERO) as Vector3) * F; var k := ik(hip, alvo, w[4] * F, w[5] * F, Vector3(0, 0, w[6])); var a: String = "D" + w[0]; J[a + "a" + n] = [hip, k[0], Vector3(0, 0, 1)]; J[a + "b" + n] = [k[0], k[1], Vector3(0, 0, 1)]; var Bp := rot(Vector3(y * 40 * co, 0, 0)); J[a + "p" + n] = [k[1] + Bp * Vector3(0, -.4 * F, -1.5 * F), k[1] + Bp * Vector3(0, -.5 * F, 3.1 * F), Bp * Vector3.UP]
	var P := []; var puxa: Array = q.get("cauda", [])                            # [forca, x, y, z]: ponta vai ate o ponto (referencial do corpo)
	for i in 9: var b: Vector3 = CAU[i]; var am := i / 8.0; b.x += sin(t * q.get("abano", 5.0) - i * .45) * 4.4 * am * q.get("alegre", 1.0); P.append(lev.call(b))
	if puxa and puxa[0] > 0:
		var a0: Vector3 = P[0]; var fim := Vector3(puxa[1], puxa[2], puxa[3]); var m1 := a0 + Vector3(0, 12 * F, -8 * F); var m2 := fim + Vector3(0, 9 * F, 3 * F)
		for i in 9: var u := i / 8.0; P[i] = (P[i] as Vector3).lerp(a0.bezier_interpolate(m1, m2, fim, u), puxa[0])
	for i in 8: J["Dcauda%d" % i] = [P[i], P[i] + (P[i + 1] - P[i]) * 1.12, frente_de(CAU[i], CAU[i + 1])]
	return J

# ---------- desenha. o: {raiz: Transform3D, H: pose, D: pose, forma, t, olho 0..1, boca [abre, larg], some [zonas/grupos], voa {t0 decorrido, zonas}, cam, perto}
var nl := 0; var np := 0; var bl := PackedFloat32Array(); var bp := PackedFloat32Array()
func comeca(t: float) -> void:
	nl = 0; np = 0; bl.resize(14000 * 20); bp.resize(1400 * 20); mat.set_shader_parameter("tt", t); no.visible = false; for k in nucleos: nucleos[k][0].visible = false
	extras.boca.visible = false
func poe(T: Transform3D, c: Color, s: float, ato: float, ve: float, fo: float, cam: Vector3, perto: float) -> void:
	var o := T.origin; var pt := np < 1400 and o.distance_squared_to(cam) < perto * perto; var i: int
	if pt: i = np * 20; np += 1
	else:
		if nl >= 14000: return
		i = nl * 20; nl += 1
	var b := T.basis; var B := bp if pt else bl
	B[i] = b.x.x; B[i + 1] = b.y.x; B[i + 2] = b.z.x; B[i + 3] = o.x; B[i + 4] = b.x.y; B[i + 5] = b.y.y; B[i + 6] = b.z.y; B[i + 7] = o.y; B[i + 8] = b.x.z; B[i + 9] = b.y.z; B[i + 10] = b.z.z; B[i + 11] = o.z; B[i + 12] = c.r; B[i + 13] = c.g; B[i + 14] = c.b; B[i + 15] = 1; B[i + 16] = s; B[i + 17] = ato; B[i + 18] = ve; B[i + 19] = fo
func termina() -> void:
	no.visible = nl + np > 0; mm_longe.multimesh.visible_instance_count = nl; mm_perto.multimesh.visible_instance_count = np
	if nl: mm_longe.multimesh.buffer = bl
	if np: mm_perto.multimesh.buffer = bp
func desenha(o: Dictionary, so_osso := false) -> void:
	var fo: float = o.get("forma", 0.0); var t: float = o.t; var R: Transform3D = o.raiz; var J := humano_pose(o.get("H", {})) if fo < 1 else {}; J.merge(cao_pose(o.get("D", {})) if fo > 0 else {})
	var X := []; X.resize(nomes.size()); var Y := PackedFloat32Array(); Y.resize(nomes.size()); now = {}
	for i in nomes.size():
		if not J.has(nomes[i]): X[i] = null; continue
		var j: Array = J[nomes[i]]; X[i] = R * quadro(j[0], j[1], j[2]); Y[i] = j[0].distance_to(j[1]) / ossos[nomes[i]][1]; now[nomes[i]] = X[i] * (ossos[nomes[i]][0] as Transform3D).affine_inverse()
	if so_osso: return
	for k in nucleos: var q: Array = nucleos[k]; var ok: bool = now.has(q[1]) and (fo <= .10 if k[0] == "H" else fo >= .93); var som_: Array = o.get("some_nucleo", []); if ok and not q[1] in som_: q[0].visible = true; var i := nomes.find(q[1]); q[0].transform = X[i] * Transform3D(Basis.from_scale(Vector3(1, Y[i], 1)), Vector3.ZERO)
	var cam: Vector3 = o.cam; var perto: float = o.get("perto", 26.0); var olho: float = o.get("olho", 1.0); var some: Array = o.get("some", []); var voa: Dictionary = o.get("voa", {}); var tz: float = voa.get("z", -1.0); var vz: Array = voa.get("zonas", []); var esc_: float = o.get("esc", 1.0); var agita: float = o.get("agita", 0.0); var ato0: float = o.get("ato", 0.0); var alm: Dictionary = o.get("ato_de", {}); var bo: Array = o.get("boca", [0.0, 1.0]); var pele := Color("E8A878").srgb_to_linear(); var bab: float = o.get("sobr", 0.0) * F; var mira: Vector2 = o.get("mira", Vector2.ZERO) * F
	var vis: Array = o.get("vis", [])
	for i in H_.n:
		var z: int = H_.zona[i]; var g: String = H_.grupo[i]; if g in some or z in some: continue
		var c: Color = H_.cor[i]; var s := sem[i]; var ato: float = alm.get(g, ato0); var T: Transform3D; var ve: float = H_.veste[i]; var fr: float = H_.fora[i]
		if z == 6 and o.get("cabelo_claro", false): ve = 1.0; c = Color(["6B4A3A", "4A5A7A", "7A3F3A", "55705A"][i % 4]).srgb_to_linear()      # de perto, quem forma o cabelo tem rosto e roupa
		var m := 0.0; if fo > 0: m = 1.0 if fo >= 1 else clampf((fo * 1.0 - atraso[i]) / .34, 0, 1)
		if m < 1:
			var oi := H_.osso[i]; var p: Vector3 = H_.pos[i]; p.y *= Y[oi]; var b: Basis = H_.bas[i]
			if z > 0 and z < 5 and nomes[oi] == "cabeca":                      # olhos: a pupila anda, a palpebra desce fileira por fileira (os de branco viram para a pele)
				if z > 2: p += Vector3(mira.x, mira.y, 0)
				if (H_.mundo[i].y / F - 32.6) / 3.6 > olho: c = pele * (.85 + .3 * h(i, 6)); ve = 1.0
			elif z == 5 or z == 7: p.y += bab
			if bo[0] > .02 and nomes[oi] == "cabeca" and (z == 0 or z == 8) and H_.norm[i].z > .3:             # labios: quem esta no lugar da boca se afasta
				var d := Vector2(H_.mundo[i].x, H_.mundo[i].y - 29.0 * F) / F; var rr := Vector2(d.x / (2.6 * bo[1]), d.y / (2.0 * bo[0])); if rr.length() < 1.12: var e := rr.normalized() * 1.12; p.x += (e.x * 2.6 * bo[1] - d.x) * F; p.y += (e.y * 2.0 * bo[0] - d.y) * F; p.z += .25; c = Color("D8604E").srgb_to_linear() * (.8 + .4 * s); ve = 1.0
			p += (b.y * (.05 * sin(t * (2.0 + s * 2) + s * 50) + agita * .22 * sin(t * (9 + 6 * s) + s * 70)) + b.x * agita * .16 * sin(t * 11 + s * 31)); T = X[oi] * Transform3D(b, p)
			if tz > 0 and (z in vz or g in vz) and (h(i, 30) < voa.get("frac", .5) or z == voa.get("todos", -9)):
				var N: Vector3 = X[oi].basis * (Vector3(H_.norm[i].x, H_.norm[i].y, H_.norm[i].z)); var V: Vector3 = (N * 9 + voa.get("dir", Vector3(0, 3, 26)) + Vector3(h(i, 31) - .5, h(i, 32) - .3, h(i, 33) - .5) * 22) * voa.get("forca", 1.0); var zz := maxf(0, tz - .10 * h(i, 34)); T.origin += V * zz + Vector3(0, -7.5 * zz * zz, 0); T.basis = Basis(Vector3(h(i, 35) - .5, h(i, 36) - .5, h(i, 37) - .5).normalized(), zz * (4 + 6 * h(i, 38))) * T.basis; ato = 1; fr = 1
		if m > 0:
			var k := destino[i]; var oj := D_.osso[k]; var p: Vector3 = D_.pos[k]; p.y *= Y[oj]; var b: Basis = D_.bas[k]; p += b.y * .05 * sin(t * (2 + s * 2) + s * 50); var fora: Transform3D = X[oj] * Transform3D(b, p)
			if z == 1 or z == 2 or z == 3 or z == 4 or z == 5 or z == 7: fora = cara_cao(i, z, X[nomes.find("Dcabeca")], b, olho)
			if m >= 1: T = fora
			else: var e := smoothstep(0, 1, m); var a := T.origin; var mei := a.lerp(fora.origin, e); var c_: Vector3 = R * Vector3(0, 18 * F, 0); var ra := mei - c_; mei += Vector3(ra.x, 0, ra.z).normalized() * sin(PI * e) * (4 + 9 * s) + Vector3(0, sin(PI * e) * (2 + 5 * h(i, 40)), 0); var q0 := T.basis.get_rotation_quaternion(); var q1: Quaternion = fora.basis.get_rotation_quaternion(); T = Transform3D(Basis(q0.slerp(q1, e)) * Basis.from_scale(Vector3.ONE * lerpf(T.basis.get_scale().x, fora.basis.get_scale().x, e)), mei); ato = 2.0 if e > .08 and e < .92 else ato; fr = 1
		if T.origin.y < .1 and tz > 0: T.origin.y = .1
		if vis:                                                              # quem tem nome aparece: a multidao abre um corredor entre ele e a camera
			var x0 := T.origin + T.basis.y * .9; var fora_ := false
			for q in vis:
				var d: Vector3 = q[0] - cam; var u: float = (x0 - cam).dot(d) / d.length_squared(); if u > .05 and u < 1.0 + q[2] / d.length() and (x0 - cam - d * u).length() < q[1] * (.45 + .55 * minf(u, 1.0)): fora_ = true; break
			if fora_: continue
		poe(T, c, s, ato, ve, fr, cam, perto)
	if fo <= .02 and bo[0] > .02 and not "cab" in some: var b: MeshInstance3D = extras.boca; b.visible = true; b.transform = now.cabeca * Transform3D(Basis.from_scale(Vector3(2.75 * bo[1], 2.1 * bo[0], 1.0) * F), Vector3(0, 29.0, 5.75) * F)
var _cc := {}
func cara_cao(i: int, z: int, X: Transform3D, b: Basis, _olho: float) -> Transform3D:   # olhos e sobrancelhas do rosto humano vao para o rosto do cachorro, com o mesmo desenho
	if not _cc.has(i):
		var w: Vector3 = H_.mundo[i] / F; var s := 1.0 if z in [1, 3, 5] else -1.0; var x := (w.x - 2.95 * s) * .82 + 2.65 * s; var y := (w.y - 34.5) * .85 + 30.4; var u := (y - 23.8) / 10.4; var e := perfil(cachorro()[2][4], clampf(u, 0, 1)); var zz := sqrt(maxf(0, 1 - pow(minf(absf(x) / e.x, .98), 2))) * e.y + (.35 if z > 2 else .1); _cc[i] = [Vector3(x, y, 15.6 + zz) * F, atan2(x / (e.x * e.x), zz / (e.y * e.y))]
	var q: Array = _cc[i]; var R0: Transform3D = (ossos["Dcabeca"][0] as Transform3D).affine_inverse(); var B := Basis(Vector3.UP, q[1]) * Basis.from_scale(Vector3.ONE * .74); return X * (R0 * Transform3D(B, q[0] - B * Vector3(0, .92, .05)))
