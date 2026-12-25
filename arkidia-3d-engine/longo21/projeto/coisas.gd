class_name Coisas
extends Node3D
# Objetos grandes e de cena da V2.1: comida, louca, mesa, carros, onibus, edificio em andares, entulho e poeira. Cada malha e feita uma vez; q.coisas = lista de [nome, matriz12, extra].
# extra.am / extra.pl: contato (a peca cede onde alguem encosta). extra.v: variante (cor, semente).
var cache := {}; var livres := []; var usados := []; var grosso: ShaderMaterial; var fino: ShaderMaterial; var moles := {}; var reserva := []; var po: MultiMeshInstance3D; var pom: ShaderMaterial
const PO := "shader_type spatial; render_mode ambient_light_disabled, specular_disabled, blend_mix, depth_draw_always, shadows_disabled, cull_back; uniform vec3 clara:source_color=vec3(.96,.86,.70); uniform vec3 escura:source_color=vec3(.60,.47,.42); uniform vec4 nevoa=vec4(0.); varying float al; varying vec3 wn; varying vec3 lo; varying float sm;
float h3(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5); } float ru(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
void vertex(){ sm=INSTANCE_CUSTOM.y; al=INSTANCE_CUSTOM.x; vec3 n=normalize(VERTEX); vec3 q=n*1.7+sm*17.; float d=ru(q)*.62+ru(q*2.3)*.30; vec3 t1=normalize(cross(n,vec3(.31,.9,.2))); vec3 t2=cross(n,t1); float e=.12; float dx=ru((q+t1*e))*.62+ru((q+t1*e)*2.3)*.30-d; float dy=ru((q+t2*e))*.62+ru((q+t2*e)*2.3)*.30-d; VERTEX=n*(.62+d*.75); NORMAL=normalize(n-(t1*dx+t2*dy)*3.2); wn=normalize(mat3(MODEL_MATRIX)*NORMAL); lo=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ float f=max(dot(NORMAL,VIEW),0.); vec3 c=mix(escura,clara,smoothstep(-.55,.75,wn.y*.8+wn.z*.25-wn.x*.25)); c*=.94+.12*ru(lo*2.2); float d=length(lo-CAMERA_POSITION_WORLD); c=mix(c,nevoa.rgb,(1.-exp(-d*nevoa.a))*.7); ALBEDO=vec3(0.); EMISSION=c; ALPHA=al*smoothstep(.02,.50,f)*smoothstep(.15,1.6,d); }"
func _init() -> void:
	for i in 3: reserva.append(Traco3.par(.055))
	grosso = Traco3.par(.055); fino = Traco3.par(.0175); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var s := SphereMesh.new(); s.radius = 1; s.height = 2; s.radial_segments = 26; s.rings = 15; mm.mesh = s; mm.instance_count = 420; mm.visible_instance_count = 0
	po = MultiMeshInstance3D.new(); po.multimesh = mm; pom = Traco3.novo(PO); Traco3.todos.append(pom); po.material_override = pom; po.cast_shadow = 0; po.extra_cull_margin = 500; add_child(po)
# superficie por linhas de pontos (cada linha fechada em volta); normais e lado de fora saem da propria forma
func grade(t: Traco3, G: Array, C: Array) -> void:
	var L := G.size(); var K: int = G[0].size() - 1; var b := t.P.size(); var N := []
	for j in L:
		var m := Vector3.ZERO; for p in G[j]: m += p
		m /= K + 1; var l := []
		for i in K + 1:
			var du: Vector3 = G[j][(i + 1) if i < K else 1] - G[j][(i - 1) if i > 0 else K - 1]; var dv: Vector3 = G[mini(j + 1, L - 1)][i] - G[maxi(j - 1, 0)][i]; var n := du.cross(dv); n = n.normalized() if n.length() > 1e-9 else Vector3.ZERO; l.append(n)
		N.append(l)
	var ce := Vector3.ZERO; var tot := 0; for l in G: for p in l: ce += p; tot += 1
	ce /= tot; var s := 0.0; for j in L: for i in K + 1: s += (N[j][i] as Vector3).dot((G[j][i] as Vector3) - ce)
	var sg := 1.0 if s > 0 else -1.0
	for j in L:
		for i in K + 1: var n: Vector3 = N[j][i] * sg; t.P.append(G[j][i]); t.N.append(n if n != Vector3.ZERO else ((G[j][i] as Vector3) - ce).normalized()); t.C.append(C[j])
	for j in L - 1: for i in K:
		var q := b + j * (K + 1) + i; var w := q + K + 1
		if sg < 0: t.I.append_array([q, q + 1, w + 1, q, w + 1, w])
		else: t.I.append_array([q, w + 1, q + 1, q, w, w + 1])
func casco(t: Traco3, an: Array, e := .55, K := 32) -> void:              # an: [z, meia largura, y0, y1, cor]; secao quase retangular de canto redondo
	var G := []; var C := []
	for a in an:
		var l := []; for i in K + 1: var g := TAU * i / K; var c := cos(g); var s := sin(g); l.append(Vector3(signf(c) * pow(absf(c), e) * a[1], (a[2] + a[3]) * .5 + signf(s) * pow(absf(s), e) * (a[3] - a[2]) * .5, a[0]))
		G.append(l); C.append(Color(a[4]))
	grade(t, G, C)
func rev(t: Traco3, pf: Array, K := 36, f = null, o := Vector3.ZERO) -> void:      # pf: [raio, y, cor]; f(angulo, linha) -> (multiplica raio, soma y)
	var G := []; var C := []
	for j in pf.size():
		var l := []; for i in K + 1: var g := TAU * (i % K) / K; var d: Vector2 = f.call(g, j) if f != null else Vector2(1, 0); l.append(o + Vector3(cos(g) * pf[j][0] * d.x, pf[j][1] + d.y, sin(g) * pf[j][0] * d.x))
		G.append(l); C.append(Color(pf[j][2]))
	grade(t, G, C)
func cxr(t: Traco3, p: Vector3, s: Vector3, c, tp = null) -> void: t.caixa(Transform3D(Basis.IDENTITY, p), s, Color(c), Color(tp) if tp != null else null)
func malha(n: String, v) -> ArrayMesh:
	var ch := n + str(v)
	if cache.has(ch): return cache[ch]
	var t := Traco3.new(); call("m_" + n, t, v); t.fecha(); var r := t.am; t.mesh = null; t.free(); cache[ch] = r; return r
# ---------- comida: raio 1, altura 1,42
func m_burger(t: Traco3, _v) -> void:
	var pa := "e9a24a"; var pc := "f6cf8a"
	rev(t, [[.02, 0, pa], [.70, 0, pa], [.90, .04, pa], [.98, .13, "d98c36"], [.97, .22, "eeb562"], [.92, .27, pc], [.02, .28, pc]], 44)
	var carne := func(g: float, j: int) -> Vector2: return Vector2(1 + (.018 * sin(g * 13) + .014 * sin(g * 23 + j * 2)) * (1.0 if j > 0 and j < 6 else 0.0), .008 * sin(g * 9 + j))
	for y in [.27, .66]: rev(t, [[.02, y, "5b3022"], [.90, y, "5b3022"], [1.02, y + .05, "6d3a28"], [1.05, y + .12, "7a4430"], [1.01, y + .19, "6d3a28"], [.90, y + .23, "5b3022"], [.02, y + .23, "5b3022"]], 52, carne)
	for k in 2:                                                  # queijo quadrado: quinas caem pela lateral
		var y: float = [.515, .895][k]; var G := []; var C := []; var gi: float = [.35, 1.05][k]
		for j in 7:
			var l := []; for i in 49: var g := TAU * (i % 48) / 48; var r: float = 1.0 / maxf(absf(cos(g - gi)), absf(sin(g - gi))) * .93 * [.02, .55, .9, 1.0, 1.0, .9, .02][j]; var f := maxf(0, r - 1.00); l.append(Vector3(cos(g) * minf(r, 1.125), y + [.03, .03, .03, .02, -.012, -.012, -.012][j] - f * 1.05, sin(g) * minf(r, 1.125)))
			G.append(l); C.append(Color("ffc233" if k == 0 else "ffb01f"))
		grade(t, G, C)
	rev(t, [[.02, .905, "d63a2e"], [.95, .905, "d63a2e"], [1.03, .935, "e8503c"], [.95, .97, "d63a2e"], [.02, .97, "d63a2e"]], 44, func(g: float, _j: int) -> Vector2: return Vector2(1 + .03 * sin(g * 3 + 1), 0))
	rev(t, [[.02, .97, "8fce4a"], [.85, .97, "8fce4a"], [1.02, .965, "7cc23e"], [1.17, .93, "a6dd5c"], [1.165, .955, "bdea78"], [1.0, 1.00, "7cc23e"], [.02, 1.01, "8fce4a"]], 96, func(g: float, j: int) -> Vector2: var w: float = [0, .1, .55, 1, 1, .55, 0][j]; return Vector2(1 + .035 * w * sin(g * 7 + 1), w * (.050 * sin(g * 17) + .025 * sin(g * 9 + 2))))
	rev(t, [[.02, 1.0, pc], [.90, 1.0, pc], [1.0, 1.03, "eeb562"], [1.03, 1.10, pa], [.99, 1.22, pa], [.88, 1.33, "e39a40"], [.70, 1.42, "de9139"], [.45, 1.485, "da8a34"], [.20, 1.51, "d88732"], [.01, 1.515, "d88732"]], 48)
	for i in 46: var u := .06 + .90 * sqrt((i + .5) / 46.0); var a := i * 2.39996; var r := u * .90; var y := 1.02 + .50 * sqrt(maxf(0, 1 - pow(r / 1.03, 2.4))); var n := Vector3(cos(a) * r * .75, .9, sin(a) * r * .75).normalized(); var x := n.cross(Vector3(cos(i * 1.7), 0, sin(i * 1.7))).normalized(); t.bola(Transform3D(Basis(x, n, x.cross(n)), Vector3(cos(a) * r, y, sin(a) * r)), Vector3(.026, .014, .045), Color("fff1cf"), 9, 6)
func m_prato(t: Traco3, _v) -> void: rev(t, [[.01, .0, "e8eef2"], [.075, .0, "e8eef2"], [.13, .018, "f8f6ee"], [.155, .026, "5aa7c4"], [.158, .030, "5aa7c4"], [.13, .026, "fffaf0"], [.08, .012, "f1ede2"], [.01, .012, "f1ede2"]], 36)
func m_copo(t: Traco3, _v) -> void: rev(t, [[.01, 0, "cfe9f2"], [.032, 0, "cfe9f2"], [.040, .11, "e6f6fa"], [.036, .11, "e6f6fa"], [.034, .085, "f08a3c"], [.01, .085, "f59a4a"]], 24)
func m_frasco(t: Traco3, v) -> void: rev(t, [[.01, 0, v], [.036, 0, v], [.040, .02, v], [.040, .13, v], [.026, .155, v], [.024, .165, "f6efe0"], [.018, .17, "f6efe0"], [.007, .225, "f6efe0"], [.001, .228, "f6efe0"]], 24); t.tubo([Vector3(0, .05, 0), Vector3(0, .10, 0)], [.0415, .0415], Color("f6efe0"), 24, 1.0, Vector3.ZERO, false)
func m_tabua(t: Traco3, v) -> void: casco(t, [[-.451, .02, -.02, .02, "c98a4e"], [-.45, v[0] * .5, -.022, .022, "c98a4e"], [.45, v[0] * .5, -.022, .022, "d99b5c"], [.451, .02, -.02, .02, "c98a4e"]], .16, 36); for i in 3: cxr(t, Vector3(0, .0222, -.30 + i * .30), Vector3(v[0] * .93, .002, .006), "a86c39")
func m_perna(t: Traco3, _v) -> void: t.tubo([Vector3(0, 0, 0), Vector3(0, -.35, 0), Vector3(0, -.71, 0)], [.036, .030, .020], Color("b9793f"), 12)
func m_cadeira(t: Traco3, v) -> void:
	casco(t, [[-.201, .02, .43, .47, v], [-.20, .21, .425, .475, v], [.20, .21, .425, .475, v], [.201, .02, .43, .47, v]], .2, 28)
	for p in [[-.17, .165], [.17, .165], [.17, -.165], [-.17, -.165]]: t.tubo([Vector3(p[0], .43, p[1]), Vector3(p[0] * 1.12, .015, p[1] * 1.12)], [.022, .016], Color("a86c39"), 10)
	for s in [-1, 1]: t.tubo([Vector3(s * .175, .45, -.18), Vector3(s * .175, .92, -.23)], [.022, .019], Color("a86c39"), 10)
	for y in [.64, .80]: cxr(t, Vector3(0, y, -.182 - (y - .45) * .10), Vector3(.35, .10, .024), v)
# ---------- rua
func roda(t: Traco3, x: float, z: float, r: float, w: float) -> void:
	var s := signf(x); t.tubo([Vector3(x - w * .5, r, z), Vector3(x + w * .5, r, z)], [r * .96, r * .96], Color("2b2740"), 24, 1.0, Vector3.ZERO, false)
	for q in [[0.0, .96, "2b2740"], [.012, .62, "d9dde6"], [.022, .24, "8d93a6"]]:
		var c := Vector3(x + s * (w * .5 + q[0]), r, z); var b := t.P.size(); var n := Vector3(s, 0, 0); t.P.append(c); t.N.append(n); t.C.append(Color(q[2]))
		for i in 25: var g := TAU * i / 24; t.P.append(c + Vector3(0, sin(g), cos(g)) * r * q[1]); t.N.append(n); t.C.append(Color(q[2]))
		for i in 24: t.I.append_array([b, b + 1 + i, b + 2 + i] if s > 0 else [b, b + 2 + i, b + 1 + i])
func m_carro(t: Traco3, v) -> void:                                       # v = [cor, farol aceso]; 3,7 m, frente em +z
	var c: String = v[0]; var e := Color(c).darkened(.16).to_html(false); var vi := "2c4a68"
	casco(t, [[-1.86, .30, .42, .62, e], [-1.84, .68, .34, .80, c], [-1.72, .80, .28, .88, c], [-1.2, .85, .25, .90, c], [0, .87, .25, .90, c], [.9, .86, .25, .88, c], [1.45, .82, .26, .80, c], [1.74, .74, .30, .70, c], [1.84, .60, .36, .60, c], [1.86, .30, .42, .55, e]], .42, 40)
	casco(t, [[-1.66, .50, .84, .90, vi], [-1.60, .70, .82, .96, vi], [-1.36, .70, .82, 1.36, vi], [-.9, .70, .82, 1.44, vi], [.0, .70, .82, 1.44, vi], [.34, .69, .82, 1.32, vi], [.86, .70, .82, .92, vi], [.92, .5, .82, .87, vi]], .42, 36)
	casco(t, [[-1.44, .40, 1.34, 1.40, c], [-1.38, .66, 1.33, 1.45, c], [-.9, .70, 1.36, 1.53, c], [-.1, .70, 1.36, 1.53, c], [.20, .67, 1.33, 1.46, c], [.26, .40, 1.34, 1.40, c]], .5, 32)
	for s in [-1, 1]:
		t.tubo([Vector3(s * .70, .86, .84), Vector3(s * .655, 1.38, .22)], [.040, .040], Color(c), 8); t.tubo([Vector3(s * .705, .86, -.42), Vector3(s * .675, 1.40, -.42)], [.040, .040], Color(c), 8); t.tubo([Vector3(s * .70, .86, -1.56), Vector3(s * .66, 1.38, -1.34)], [.055, .055], Color(c), 8)
		t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .56, .60, 1.74)), Vector3(.150, .150, .10), Color("fff3a8") if v[1] else Color("fbf6e6"), 18, 10); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .62, .66, -1.80)), Vector3(.10, .12, .06), Color("ff5a3c") if v[1] else Color("c8382f"), 14, 8)
		t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .90, .95, .62)), Vector3(.10, .075, .07), Color(e), 12, 8); t.tubo([Vector3(s * .872, .74, -.18), Vector3(s * .872, .74, .02)], [.022, .022], Color("e7e9f0"), 8)
		for z in [-1.12, 1.14]: roda(t, s * .78, z, .34, .22); t.tubo(range(11).map(func(i: int) -> Vector3: var a := -.12 + 3.38 * i / 10.0; return Vector3(s * .855, .34 + sin(a) * .41, z + cos(a) * .41)), range(11).map(func(_i: int) -> float: return .040), Color(e), 8, 1.0, Vector3.ZERO, false)
	t.tubo([Vector3(-.66, .38, 1.78), Vector3(0, .38, 1.88), Vector3(.66, .38, 1.78)], [.062, .066, .062], Color("e7e9f0"), 12); t.tubo([Vector3(-.66, .40, -1.80), Vector3(0, .40, -1.90), Vector3(.66, .40, -1.80)], [.062, .066, .062], Color("e7e9f0"), 12)
	t.tubo([Vector3(-.26, .56, 1.84), Vector3(.26, .56, 1.84)], [.050, .050], Color("2b2740"), 10); cxr(t, Vector3(0, .40, 1.945), Vector3(.34, .10, .02), "fbf6e6"); cxr(t, Vector3(0, .60, -1.87), Vector3(.34, .10, .02), "fbf6e6")
func m_onibus(t: Traco3, v) -> void:                                      # 9,5 m
	var c: String = v; var e := Color(c).darkened(.15).to_html(false); var vi := "2c4a68"
	casco(t, [[-4.76, 1.0, .6, 2.6, e], [-4.70, 1.22, .42, 2.95, c], [-4.4, 1.27, .36, 3.05, c], [4.3, 1.27, .36, 3.05, c], [4.68, 1.22, .40, 2.95, c], [4.76, 1.0, .6, 2.6, e]], .22, 40); casco(t, [[-4.5, 1.0, 2.98, 3.12, "f6efe0"], [-4.4, 1.12, 2.96, 3.16, "f6efe0"], [4.2, 1.12, 2.96, 3.16, "f6efe0"], [4.3, 1.0, 2.98, 3.12, "f6efe0"]], .3, 24)
	for s in [-1, 1]:
		for i in 6: cxr(t, Vector3(s * 1.262, 2.05, -3.7 + i * 1.42), Vector3(.05, .95, 1.18), vi)
		cxr(t, Vector3(s * 1.265, 1.20, 0), Vector3(.04, .16, 8.9), "f6efe0"); for z in [-2.9, 2.9]: roda(t, s * 1.14, z, .50, .30)
		t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .92, .82, 4.72)), Vector3(.17, .17, .08), Color("fff3a8"), 14, 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .98, .95, -4.72)), Vector3(.11, .20, .06), Color("e2402f"), 12, 8)
	cxr(t, Vector3(0, 1.95, 4.75), Vector3(2.05, 1.15, .05), vi); cxr(t, Vector3(0, 2.74, 4.74), Vector3(1.5, .22, .06), "2b2740"); cxr(t, Vector3(0, 2.0, -4.75), Vector3(1.8, .9, .05), vi); t.tubo([Vector3(-1.1, .48, 4.72), Vector3(1.1, .48, 4.72)], [.10, .10], Color("e7e9f0"), 10)
# ---------- edificio: andar de 13 x 10,5 x 3,1 m com origem no meio do piso
func m_andar(t: Traco3, vv) -> void:
	var v := int(vv)
	var c := "f3e2c2"; var az := "2f8f96"; var terreo: bool = v == 0; cxr(t, Vector3(0, 1.55, 0), Vector3(12.6, 3.1, 10.1), "7f6b6a" if terreo else c); cxr(t, Vector3(0, .13, 0), Vector3(13.1, .30, 10.6), az); cxr(t, Vector3(0, 3.02, 0), Vector3(12.9, .16, 10.4), "fff6e2")
	for s in [-1, 1]:
		for i in 5:
			var x := -5.0 + i * 2.5; var z: float = s * 5.05
			if terreo: cxr(t, Vector3(x, 1.45, z), Vector3(2.0, 2.3, .16), "2c4a68"); cxr(t, Vector3(x + 1.25, 1.5, z), Vector3(.34, 2.9, .34), "fff6e2"); continue
			cxr(t, Vector3(x, 1.62, z), Vector3(1.62, 1.86, .18), "fff6e2"); cxr(t, Vector3(x, 1.62, z + s * .03), Vector3(1.36, 1.62, .18), "3d7fa3" if (i * 3 + v * 5) % 4 else "ffd98a"); cxr(t, Vector3(x, 1.62, z + s * .07), Vector3(.08, 1.62, .16), "fff6e2")
			if (i + v) % 2 == 0: cxr(t, Vector3(x, .50, z + s * .42), Vector3(2.0, .16, .86), "fff6e2"); cxr(t, Vector3(x, .86, z + s * .82), Vector3(2.0, .10, .07), az); for k in 5: cxr(t, Vector3(x - .9 + k * .45, .68, z + s * .82), Vector3(.05, .34, .05), az)
		for i in 3: var z := -3.2 + i * 3.2; cxr(t, Vector3(s * 6.3, 1.62, z), Vector3(.18, 1.86, 1.7), "fff6e2"); cxr(t, Vector3(s * 6.33, 1.62, z), Vector3(.18, 1.62, 1.44), "3d7fa3")
func m_topo(t: Traco3, _v) -> void:
	cxr(t, Vector3(0, .2, 0), Vector3(13.6, .5, 11.1), "fff6e2"); for s in [-1, 1]: cxr(t, Vector3(0, .75, s * 5.2), Vector3(13.2, .7, .3), "2f8f96"); cxr(t, Vector3(s * 6.45, .75, 0), Vector3(.3, .7, 10.6), "2f8f96")
	t.tubo([Vector3(-3, .4, -1), Vector3(-3, 3.2, -1)], [1.4, 1.4], Color("d8694a"), 24, 1.0, Vector3.ZERO, false); t.bola(Transform3D(Basis.IDENTITY, Vector3(-3, 3.2, -1)), Vector3(1.5, .7, 1.5), Color("c04f38"), 24, 10); cxr(t, Vector3(3, 1.3, -1.5), Vector3(3.2, 2.0, 3), "e6d3ae", "fff6e2"); t.tubo([Vector3(4.6, .4, 2.5), Vector3(4.6, 5.5, 2.5)], [.09, .05], Color("5a5668"), 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(4.6, 5.6, 2.5)), Vector3.ONE * .24, Color("ff4a38"), 12, 8)
func m_entulho(t: Traco3, vv) -> void:                                      # pedaco de parede de canto torto; v = semente
	var v := int(vv); var R := RandomNumberGenerator.new(); R.seed = v; var cs := ["f3e2c2", "fff6e2", "2f8f96", "b89f92", "f3e2c2", "9c8580"]; var b := Basis.from_euler(Vector3(R.randf(), R.randf(), R.randf()) * .5); t.caixa(Transform3D(b, Vector3.ZERO), Vector3(R.randf_range(.7, 1.2), R.randf_range(.35, .8), R.randf_range(.5, 1.0)), Color(cs[v % 6]), Color(cs[(v + 1) % 6])); t.caixa(Transform3D(b.rotated(Vector3.UP, .6), Vector3(.28, .12, .1)), Vector3(.5, .4, .45), Color(cs[v % 6]).darkened(.08))
# ---------- casa, escola e comercio (origem embaixo, frente em +z, medidas reais em metros salvo aviso)
func anelx(t: Traco3, o: Vector3, r: float, g: float, c, eixo := 1, n := 32) -> void:      # aro de tubo; eixo: 0 roda (x), 1 deitado (y), 2 de frente (z)
	var p := []; var w := []; for i in n + 1: var a := TAU * i / n; p.append(o + [Vector3(0, sin(a), cos(a)), Vector3(cos(a), 0, sin(a)), Vector3(cos(a), sin(a), 0)][eixo] * r); w.append(g)
	t.tubo(p, w, Color(c), 10, 1.0, Vector3.ZERO, false)
func m_pao(t: Traco3, _v) -> void:                                          # comprimento 1 em z
	var a := "d8903c"; var b := "e8a850"; casco(t, [[-.50, .05, .07, .16, a], [-.48, .16, .03, .24, a], [-.40, .25, .005, .31, b], [-.22, .30, .0, .36, b], [0, .315, .0, .375, "edb35c"], [.22, .30, .0, .36, b], [.40, .25, .005, .31, b], [.48, .16, .03, .24, a], [.50, .05, .07, .16, a]], .85, 36)
	for i in 4: var z := -.27 + i * .18; t.tubo([Vector3(-.17, .315, z - .05), Vector3(-.06, .368, z - .01), Vector3(.06, .370, z + .03), Vector3(.17, .318, z + .07)], [.010, .030, .030, .010], Color("fbe0a4"), 10)
func m_prova(t: Traco3, v) -> void:                                         # folha deitada de .21 x .30; v = [tinta do risco, linhas]
	cxr(t, Vector3(0, .001, 0), Vector3(.21, .002, .297), "fbf8ee"); cxr(t, Vector3(-.03, .0025, -.122), Vector3(.10, .001, .014), v[0]); anelx(t, Vector3(.075, .0025, -.118), .014, .0016, "d8433b", 1, 16)
	for i in int(v[1]): cxr(t, Vector3(-.080, .0025, -.090 + i * .023), Vector3(.012, .001, .010), v[0]); cxr(t, Vector3(.012 - .012 * (i % 3), .0025, -.090 + i * .023), Vector3(.145 - .024 * (i % 3), .001, .0045), "8d93a6")
func m_resma(t: Traco3, _v) -> void: for i in 7: t.caixa(Transform3D(Basis(Vector3.UP, sin(i * 2.3) * .06), Vector3(.003 * sin(i * 3.1), .008 + i * .0155, 0)), Vector3(.21, .0145, .297), Color("f6f1e2") if i % 2 else Color("fffdf4"))
func m_batata(t: Traco3, _v) -> void: casco(t, [[-.5, .040, .020, .10, "e8a93a"], [-.49, .058, .002, .118, "e8a93a"], [-.2, .060, .0, .120, "f6c84e"], [.2, .060, .0, .120, "fbd35c"], [.49, .058, .002, .118, "e8a93a"], [.5, .040, .020, .10, "e8a93a"]], .22, 28)      # comprimento 1 em z
func m_bandeja(t: Traco3, v) -> void: casco(t, [[-.17, .20, .0, .02, v], [-.165, .225, .0, .028, v], [.165, .225, .0, .028, v], [.17, .20, .0, .02, v]], .2, 28); cxr(t, Vector3(0, .029, 0), Vector3(.39, .004, .28), Color(v).lightened(.25).to_html(false))
func m_tv(t: Traco3, v) -> void:                                            # largura 1, altura .66; v = 1 ligada
	var p := "2b2a3c"; cxr(t, Vector3(0, .36, 0), Vector3(1.0, .60, .055), p); cxr(t, Vector3(0, .36, -.045), Vector3(.62, .36, .05), "3a3850"); cxr(t, Vector3(0, .015, 0), Vector3(.42, .03, .20), p); t.tubo([Vector3(0, .02, -.01), Vector3(0, .10, -.01)], [.035, .030], Color(p), 12); var z := .029
	if int(v) == 0: cxr(t, Vector3(0, .365, z), Vector3(.93, .52, .004), "4a5674"); cxr(t, Vector3(-.2, .42, z + .003), Vector3(.25, .30, .002), "5d6a8c"); return
	cxr(t, Vector3(0, .365, z), Vector3(.93, .52, .004), "6cc4ea"); cxr(t, Vector3(0, .185, z + .003), Vector3(.93, .16, .003), "7dc850"); t.bola(Transform3D(Basis.IDENTITY, Vector3(.27, .52, z + .003)), Vector3(.062, .062, .004), Color("ffd84e"), 20, 8)
	for q in [[-.27, .265, .16], [-.04, .265, .12], [.24, .265, .15]]: t.bola(Transform3D(Basis.IDENTITY, Vector3(q[0], q[1], z + .001)), Vector3(q[2], .075, .004), Color("58a84a"), 20, 8)
	for q in [[-.30, .53], [-.22, .55], [-.14, .53]]: t.bola(Transform3D(Basis.IDENTITY, Vector3(q[0], q[1], z + .004)), Vector3(.055, .035, .003), Color("ffffff"), 14, 8)
func m_caixa(t: Traco3, _v) -> void: cxr(t, Vector3(0, .2, 0), Vector3(.5, .4, .4), "c99a62", "d9ae78"); cxr(t, Vector3(0, .2, .001), Vector3(.09, .404, .402), "efdcae")
func m_fosforo(t: Traco3, v) -> void:                                       # caixa de fosforos de 11 cm (z); v = 0 capa, 1 gaveta
	if int(v) == 1: cxr(t, Vector3(0, .004, 0), Vector3(.066, .006, .108), "f4ead2"); for s in [-1, 1]: cxr(t, Vector3(s * .0315, .014, 0), Vector3(.004, .024, .108), "f4ead2"); cxr(t, Vector3(0, .014, s * .052), Vector3(.066, .024, .004), "f4ead2")
	else:
		for y in [.0, .031]: cxr(t, Vector3(0, y, 0), Vector3(.076, .003, .110), "e8a93a")
		for s in [-1, 1]: cxr(t, Vector3(s * .0365, .0155, 0), Vector3(.003, .031, .110), "7a4030")
		t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .0328, 0)), Vector3(.026, .002, .034), Color("d8433b"), 20, 6); t.tubo([Vector3(0, .035, .022), Vector3(0, .035, -.006)], [.0024, .0024], Color("fbe6c2"), 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .035, -.012)), Vector3(.006, .003, .010), Color("ffd84e"), 10, 6)
func m_tralha(t: Traco3, vv) -> void:                                       # bagunca do quarto, uma peca por v
	var v := int(vv); var c: String = ["e4573d", "3d8fc4", "f2c14e", "8a6fc0", "5ba257", "f6efe0"][v % 6]
	match v % 6:
		0, 5: rev(t, [[.02, .0, c], [.20, .0, c], [.23, .03, c], [.16, .075, c], [.10, .10, c], [.01, .105, c]], 40, func(g: float, j: int) -> Vector2: return Vector2(1 + .20 * sin(g * 3 + j) + .10 * sin(g * 7 + j * 2), .018 * sin(g * 5 + j * 3) if j > 1 else 0.0)); t.tubo([Vector3(.14, .03, .10), Vector3(.24, .04, .19), Vector3(.30, .03, .16)], [.050, .046, .040], Color(c), 12)
		1: for i in 3: t.caixa(Transform3D(Basis(Vector3.UP, i * .5), Vector3(0, .02 + i * .04, 0)), Vector3(.17, .036, .24), Color(["3d8fc4", "e4573d", "f2c14e"][i]), null)
		2: t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .12, 0)), Vector3.ONE * .12, Color(c), 24, 14); anelx(t, Vector3(0, .12, 0), .1205, .004, "2b2440", 1); anelx(t, Vector3(0, .12, 0), .1205, .004, "2b2440", 2)
		3: t.tubo([Vector3(0, .035, -.12), Vector3(0, .035, .02), Vector3(.05, .035, .09), Vector3(.13, .035, .10)], [.036, .040, .042, .030], Color(c), 12); t.tubo([Vector3(0, .035, -.13), Vector3(0, .035, -.10)], [.042, .042], Color("f6efe0"), 12)
		4: cxr(t, Vector3(0, .055, 0), Vector3(.34, .06, .20), "4a5674"); cxr(t, Vector3(0, .087, 0), Vector3(.12, .004, .10), "8fd0e8"); for s in [-1, 1]: t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .115, .088, 0)), Vector3(.028, .012, .028), Color("e4573d"), 12, 6)
func m_celular(t: Traco3, v) -> void:                                       # .075 x .15 em pe, tela em +z; v = cor da tela
	casco(t, [[-.005, .034, .003, .147, "2b2a3c"], [-.004, .0375, .0, .15, "2b2a3c"], [.004, .0375, .0, .15, "2b2a3c"], [.005, .034, .003, .147, "2b2a3c"]], .22, 24); cxr(t, Vector3(0, .075, .0055), Vector3(.065, .132, .001), v); cxr(t, Vector3(0, .092, .0064), Vector3(.052, .040, .001), "fffaf0"); for i in 3: cxr(t, Vector3(-.006 * i, .060 - i * .013, .0064), Vector3(.050 - .012 * i, .006, .001), "fffaf0"); cxr(t, Vector3(0, .017, .0064), Vector3(.034, .011, .001), "ffd84e")
	t.bola(Transform3D(Basis.IDENTITY, Vector3(.020, .130, -.006)), Vector3(.008, .008, .003), Color("8d93a6"), 10, 6)
func m_sofa(t: Traco3, v) -> void:
	var e := Color(v).darkened(.14).to_html(false); casco(t, [[-.42, .84, .10, .40, e], [-.40, .90, .08, .42, v], [.40, .90, .08, .42, v], [.42, .84, .10, .40, e]], .25, 32); casco(t, [[-.44, .82, .30, .86, e], [-.42, .90, .28, .92, v], [-.22, .90, .28, .90, v], [-.19, .82, .30, .84, v]], .35, 32)
	for s in [-1, 1]: t.tubo([Vector3(s * .86, .40, -.40), Vector3(s * .86, .44, .38)], [.135, .135], Color(e), 18, 1.0); for z in [-.34, .34]: t.tubo([Vector3(s * .76, .10, z), Vector3(s * .78, .0, z)], [.035, .025], Color("6e3f27"), 10)
	casco(t, [[.40, .68, .40, .54, v], [.38, .72, .40, .56, v], [-.18, .72, .40, .56, v], [-.20, .68, .40, .54, v]], .35, 28)
	t.tubo([Vector3(0, .565, -.17), Vector3(0, .565, .40)], [.007, .007], Color(e), 6)
func m_comoda(t: Traco3, v) -> void: cxr(t, Vector3(0, .44, 0), Vector3(.9, .80, .46), v); cxr(t, Vector3(0, .86, 0), Vector3(.96, .05, .52), Color(v).lightened(.15).to_html(false)); for i in 3: cxr(t, Vector3(0, .19 + i * .25, .232), Vector3(.80, .21, .02), Color(v).lightened(.10).to_html(false)); for s in [-1, 1]: t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .22, .19 + i * .25, .25)), Vector3.ONE * .022, Color("f2b93b"), 10, 6)
func m_piscina(t: Traco3, _v) -> void:                                      # raio 1, altura .30
	for i in 3: anelx(t, Vector3(0, .055 + i * .10, 0), .94, .062, ["3d8fc4", "ffd84e", "e4573d"][i], 1, 44)
	rev(t, [[.01, .02, "bfe6f2"], [.93, .02, "bfe6f2"], [.93, .03, "bfe6f2"], [.01, .03, "bfe6f2"]], 40); rev(t, [[.01, .215, "2f9fd0"], [.45, .222, "46b2de"], [.92, .212, "2f9fd0"], [.92, .20, "2a8cc0"], [.01, .20, "2a8cc0"]], 40)
	for r in [.28, .56, .78]: anelx(t, Vector3(.06, .222, .04), r, .006, "a8e2f4", 1, 36)
func m_sapato(t: Traco3, v) -> void:                                        # comprimento 1 em z, altura .52
	var e := Color(v).darkened(.2).to_html(false); casco(t, [[-.50, .12, .05, .34, v], [-.47, .17, .02, .44, v], [-.30, .19, .02, .50, v], [-.10, .19, .02, .44, v], [.10, .205, .02, .33, v], [.32, .215, .02, .27, v], [.46, .16, .03, .21, v], [.50, .08, .05, .14, v]], .75, 32)
	casco(t, [[-.52, .14, .0, .07, "f6efe0"], [-.50, .19, -.02, .09, "f6efe0"], [.10, .225, -.02, .09, "f6efe0"], [.34, .235, -.02, .09, "f6efe0"], [.49, .17, -.02, .10, "f6efe0"], [.53, .08, .0, .08, "f6efe0"]], .5, 32); t.tubo([Vector3(0, .47, -.30), Vector3(0, .475, -.24)], [.135, .12], Color("2b2440"), 20, 1.0, Vector3.ZERO, false); anelx(t, Vector3(0, .47, -.27), .135, .035, e, 1, 24)
	for i in 4: var z := -.06 + i * .085; var y := .435 - i * .050; t.tubo([Vector3(-.10, y - .02, z), Vector3(0, y + .025, z + .01), Vector3(.10, y - .02, z)], [.018, .020, .018], Color("fffaf0"), 8)
	for s in [-1, 1]: t.tubo([Vector3(s * .185, .13, -.28), Vector3(s * .20, .22, -.02), Vector3(s * .175, .20, .16)], [.022, .026, .014], Color("f2c14e"), 8)
func m_bolsa(t: Traco3, v) -> void: casco(t, [[-.06, .13, .01, .20, v], [-.055, .155, .0, .215, v], [.055, .155, .0, .215, v], [.06, .13, .01, .20, v]], .45, 28); cxr(t, Vector3(0, .165, .062), Vector3(.24, .09, .012), Color(v).darkened(.15).to_html(false)); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .13, .070)), Vector3(.018, .018, .010), Color("f2b93b"), 10, 6); t.tubo([Vector3(-.10, .21, 0), Vector3(-.075, .33, 0), Vector3(0, .37, 0), Vector3(.075, .33, 0), Vector3(.10, .21, 0)], [.012, .012, .012, .012, .012], Color(v).darkened(.25), 10)
func m_jornal(t: Traco3, v) -> void:                                        # .40 x .54 em pe, capa em +z, com foto do heroi dos dois dedos
	var p := "f4ecd8"; var i := "4a4660"; cxr(t, Vector3(0, .27, 0), Vector3(.40, .54, .006), p); cxr(t, Vector3(0, .495, .004), Vector3(.35, .045, .001), i); cxr(t, Vector3(0, .457, .004), Vector3(.35, .005, .001), i); cxr(t, Vector3(0, .425, .004), Vector3(.30, .030, .001), "d8433b"); cxr(t, Vector3(0, .285, .004), Vector3(.35, .215, .001), v)
	t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .305, .005)), Vector3(.052, .050, .002), Color("f7e6cc"), 20, 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(-.004, .347, .006)), Vector3(.050, .022, .002), Color("343c78"), 16, 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .215, .005)), Vector3(.058, .046, .002), Color("17a068"), 16, 8); for s in [-1, 1]: t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .017, .303, .007)), Vector3(.007, .011, .001), Color("2b2440"), 8, 6)
	t.tubo([Vector3(.045, .225, .006), Vector3(.088, .255, .006), Vector3(.092, .310, .006)], [.013, .012, .012], Color("17a068"), 8); for s in [-1, 1]: t.tubo([Vector3(.092, .315, .007), Vector3(.092 + s * .014, .345, .007)], [.006, .005], Color("f7e6cc"), 8)
	for c in 3: for l in 6: cxr(t, Vector3(-.12 + c * .12, .155 - l * .022, .004), Vector3(.10 - .02 * ((l + c) % 2), .006, .001), "8a849c")
func m_bicicleta(t: Traco3, v) -> void:                                     # 1,65 m, frente em +z
	for z in [-.54, .56]:
		anelx(t, Vector3(0, .33, z), .30, .030, "2b2740", 0, 36); anelx(t, Vector3(0, .33, z), .265, .010, "e7e9f0", 0, 32); for i in 8: var a := TAU * i / 8; t.tubo([Vector3(0, .33, z), Vector3(0, .33 + sin(a) * .26, z + cos(a) * .26)], [.004, .004], Color("c9cdd6"), 5)
		t.tubo([Vector3(-.045, .33, z), Vector3(.045, .33, z)], [.03, .03], Color("8d93a6"), 12)
	var c := Color(v); for q in [[[0, .33, -.54], [0, .36, -.08]], [[0, .36, -.08], [0, .74, .38]], [[0, .72, -.22], [0, .78, .36]], [[0, .36, -.08], [0, .84, -.26]], [[0, .33, -.54], [0, .72, -.22]], [[0, .33, .56], [0, .92, .34]]]: t.tubo([Vector3(q[0][0], q[0][1], q[0][2]), Vector3(q[1][0], q[1][1], q[1][2])], [.024, .024], c, 10)
	t.tubo([Vector3(-.25, .96, .20), Vector3(-.17, .97, .32), Vector3(0, .94, .34), Vector3(.17, .97, .32), Vector3(.25, .96, .20)], [.018, .016, .016, .016, .018], Color("e7e9f0"), 10); for s in [-1, 1]: t.tubo([Vector3(s * .25, .96, .22), Vector3(s * .25, .955, .13)], [.026, .026], Color("2b2740"), 10); t.tubo([Vector3(s * .02, .36, -.08), Vector3(s * .08, .36 + s * .12, -.08 + s * .05)], [.014, .014], Color("8d93a6"), 8); cxr(t, Vector3(s * .13, .36 + s * .12, -.08 + s * .05), Vector3(.09, .025, .10), "2b2740")
	casco(t, [[-.42, .06, .84, .90, "2b2740"], [-.38, .095, .83, .915, "2b2740"], [-.24, .070, .84, .905, "2b2740"], [-.13, .03, .85, .895, "2b2740"]], .7, 20); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .82, .44)), Vector3(.055, .055, .045), Color("fff3a8"), 14, 8)
func m_guardachuva(t: Traco3, v) -> void:                                   # raio 1; ponta do cabo em y = 0, copa em 1,25
	var e := Color(v).darkened(.12).to_html(false); var on := func(g: float, j: int) -> Vector2: var k := absf(sin(g * 4.0)); var w: float = [0, .1, .4, .8, 1, .8, .4, 0][j]; return Vector2(1 - .07 * (1 - k) * w, -.045 * (1 - k) * w * -1.0)
	rev(t, [[.01, 1.26, v], [.36, 1.21, v], [.70, 1.08, v], [.92, .92, v], [1.0, .80, v], [.90, .895, e], [.36, 1.17, e], [.01, 1.22, e]], 64, on); for i in 8: var a := TAU * i / 8 + PI / 8 * 0; t.tubo([Vector3(0, 1.225, 0), Vector3(cos(a) * .36, 1.165, sin(a) * .36), Vector3(cos(a) * .70, 1.045, sin(a) * .70), Vector3(cos(a) * .93, .87, sin(a) * .93)], [.008, .008, .008, .006], Color("e7e9f0"), 6)
	t.tubo([Vector3(0, .10, 0), Vector3(0, 1.36, 0)], [.018, .014], Color("8d93a6"), 10); t.tubo([Vector3(0, .24, 0), Vector3(0, .05, 0), Vector3(.03, .0, 0), Vector3(.08, .0, 0), Vector3(.105, .05, 0)], [.030, .030, .030, .030, .026], Color("8a5232"), 12)
func m_barreira(t: Traco3, _v) -> void:                                     # 1,6 m
	for k in 2: cxr(t, Vector3(0, .80 - k * .34, 0), Vector3(1.6, .22, .06), "fbf6e6"); for i in 4: cxr(t, Vector3(-.60 + i * .40, .80 - k * .34, 0), Vector3(.19, .224, .066), "e4573d")
	for s in [-1, 1]: t.tubo([Vector3(s * .62, .95, 0), Vector3(s * .62, .04, 0)], [.035, .035], Color("4a5674"), 10); cxr(t, Vector3(s * .62, .03, 0), Vector3(.14, .06, .55), "4a5674"); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .62, 1.0, 0)), Vector3.ONE * .065, Color("ffb52e"), 14, 8)
func m_cone(t: Traco3, _v) -> void: cxr(t, Vector3(0, .02, 0), Vector3(.40, .04, .40), "e4573d"); rev(t, [[.01, .03, "e86a3a"], [.15, .03, "e86a3a"], [.115, .22, "e86a3a"], [.110, .24, "fbf6e6"], [.082, .38, "fbf6e6"], [.078, .40, "e86a3a"], [.035, .60, "e86a3a"], [.01, .615, "e86a3a"]], 24)
func m_tampa(t: Traco3, _v) -> void:
	rev(t, [[.01, 0, "6d7388"], [.44, 0, "6d7388"], [.46, .02, "7f869c"], [.44, .045, "8d94aa"], [.40, .045, "6d7388"], [.38, .038, "7f869c"], [.01, .038, "7f869c"]], 36)
	for i in 3: anelx(t, Vector3(0, .040, 0), .10 + i * .10, .010, "5a6076", 1, 28)
	for i in 8: var a := TAU * i / 8; t.tubo([Vector3(cos(a) * .1, .040, sin(a) * .1), Vector3(cos(a) * .36, .040, sin(a) * .36)], [.009, .009], Color("5a6076"), 6)
func m_bueiro(t: Traco3, _v) -> void: rev(t, [[.01, .004, "1c1828"], [.44, .004, "1c1828"], [.46, .012, "9aa0b2"], [.54, .012, "9aa0b2"], [.55, .0, "9aa0b2"], [.01, .0, "1c1828"]], 40)
func m_dino(t: Traco3, v) -> void:                                          # dinossauro de brinquedo: comprimento 1 (z), cabeca em +z, altura .72
	var c := Color(v); var b := Color("ffe08a"); var e := c.darkened(.18); t.tubo([Vector3(0, .17, -.52), Vector3(0, .19, -.38), Vector3(0, .26, -.22), Vector3(0, .33, -.05), Vector3(0, .42, .08), Vector3(0, .53, .15), Vector3(0, .60, .20)], [.012, .045, .105, .150, .135, .098, .088], c, 22); t.tubo([Vector3(0, .235, -.10), Vector3(0, .315, .045), Vector3(0, .42, .150), Vector3(0, .50, .185)], [.085, .115, .090, .055], b, 18)
	t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .625, .245)), Vector3(.108, .092, .125), c, 22, 14); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .600, .345)), Vector3(.088, .058, .105), c, 20, 12); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .562, .325)), Vector3(.076, .036, .100), b, 18, 10); t.tubo([Vector3(-.080, .585, .335), Vector3(-.05, .578, .420), Vector3(0, .580, .444), Vector3(.05, .578, .420), Vector3(.080, .585, .335)], [.006, .006, .006, .006, .006], Color("2b2440"), 6)
	for s in [-1, 1]:
		t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .070, .672, .295)), Vector3(.036, .042, .030), Color("fffaf0"), 14, 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .078, .672, .318)), Vector3(.019, .025, .015), Color("2b2440"), 12, 8); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .030, .632, .440)), Vector3(.010, .008, .008), e, 8, 6)
		t.tubo([Vector3(s * .095, .27, -.09), Vector3(s * .125, .15, -.045), Vector3(s * .118, .05, -.085)], [.092, .070, .050], c, 16); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .120, .030, -.040)), Vector3(.058, .032, .090), c, 16, 8); for k in 3: t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .120 + (k - 1) * .034, .022, .040)), Vector3(.015, .016, .018), b, 8, 6)
		t.tubo([Vector3(s * .105, .43, .12), Vector3(s * .135, .375, .185), Vector3(s * .105, .375, .245)], [.034, .027, .022], c, 12)
	for i in 9: var u := i / 8.0; var p := Vector3(0, lerpf(.24, .715, u) + .10 * sin(u * PI) , lerpf(-.40, .17, u)); var h: float = .050 + .050 * sin(u * PI); t.tubo([p - Vector3(0, .02, 0), p + Vector3(0, h, -h * .45)], [h * .60, .004], Color("ff8a3c"), 10, .35, Vector3.RIGHT)
	for i in 7: var a := i * 2.4; t.bola(Transform3D(Basis.IDENTITY, Vector3((1 if i % 2 else -1) * (.128 - .008 * i), .34 + .018 * i, -.16 + .034 * i)), Vector3(.012, .022, .022), e, 8, 6)
func m_base(t: Traco3, v) -> void: cxr(t, Vector3(0, -.03, 0), Vector3(1, .06, 1), "8a5232"); cxr(t, Vector3(0, .004, 0), Vector3(.94, .012, .94), v)
func m_giro(t: Traco3, v) -> void: cxr(t, Vector3(0, .03, 0), Vector3(.92, .05, .22), "2b2740"); for s in [-1, 1]: t.tubo([Vector3(s * .14, .10, 0), Vector3(s * .40, .10, 0)], [.075, .075], Color(("ff5040" if s < 0 else "54a8ff") if (s < 0) == (int(v) == 0) else ("8a2a2a" if s < 0 else "2a4a8a")), 14)
func m_faixa(t: Traco3, _v) -> void: for s in [-1, 1]: cxr(t, Vector3(s * .868, .60, .0), Vector3(.03, .20, 2.3), "2f4a8f"); cxr(t, Vector3(s * .872, .60, .0), Vector3(.03, .06, 2.3), "fbf6e6")
func m_maleta(t: Traco3, _v) -> void:                                       # aberta, com dinheiro
	cxr(t, Vector3(0, .05, 0), Vector3(.52, .10, .36), "4a3030"); cxr(t, Vector3(0, .24, -.215), Vector3(.52, .36, .06), "4a3030"); cxr(t, Vector3(0, .24, -.182), Vector3(.47, .31, .01), "a8574a"); for a in 4: for b in 2: cxr(t, Vector3(-.18 + a * .12, .115, -.075 + b * .15), Vector3(.105, .05, .135), ["86c98a", "93d195"][(a + b) % 2], "b9e6b4"); cxr(t, Vector3(-.18 + a * .12, .116, -.075 + b * .15), Vector3(.109, .052, .03), "fbf0d2")
func m_uniforme(t: Traco3, _v) -> void:                                     # roupa vazia, .80 de altura
	casco(t, [[-.05, .10, .28, .70, "d8433b"], [-.045, .15, .26, .74, "d8433b"], [.045, .15, .26, .74, "d8433b"], [.05, .10, .28, .70, "d8433b"]], .55, 28); t.bola(Transform3D(Basis.IDENTITY, Vector3(0, .56, .05)), Vector3(.055, .055, .012), Color("ffd84e"), 18, 8); cxr(t, Vector3(0, .30, 0), Vector3(.31, .05, .11), "ffd84e")
	for s in [-1, 1]: t.tubo([Vector3(s * .13, .69, 0), Vector3(s * .24, .56, .01), Vector3(s * .27, .42, .03)], [.050, .045, .042], Color("d8433b"), 12); t.tubo([Vector3(s * .075, .29, 0), Vector3(s * .080, .12, .01), Vector3(s * .080, .02, .01)], [.072, .062, .058], Color("3a4fa8"), 12)
	casco(t, [[-.09, .16, .04, .70, "3a4fa8"], [-.075, .20, .02, .73, "3a4fa8"], [-.055, .17, .04, .73, "3a4fa8"]], .5, 24)
func m_piano(t: Traco3, _v) -> void:                                        # 1,5 m
	var c := "8a3f2c"; cxr(t, Vector3(0, .62, -.12), Vector3(1.5, 1.24, .42), c); cxr(t, Vector3(0, 1.27, -.12), Vector3(1.58, .06, .50), "a85238"); cxr(t, Vector3(0, .66, .22), Vector3(1.5, .12, .36), c); cxr(t, Vector3(0, .725, .24), Vector3(1.36, .02, .26), "fffaf0"); for i in 13: if i % 7 not in [2, 6]: cxr(t, Vector3(-.60 + i * .10, .742, .19), Vector3(.05, .03, .15), "2b2440")
	for i in 14: cxr(t, Vector3(-.63 + i * .097, .7365, .24), Vector3(.006, .002, .26), "8a849c")
	cxr(t, Vector3(0, .98, .10), Vector3(1.2, .40, .02), "a85238"); for s in [-1, 1]: t.tubo([Vector3(s * .66, .62, .32), Vector3(s * .66, .02, .32)], [.055, .035], Color("a85238"), 12)
func m_ripa(t: Traco3, v) -> void: cxr(t, Vector3(0, .50, 0), Vector3(.26, 1.0, .05), v); t.tubo([Vector3(0, .98, 0), Vector3(0, 1.14, 0)], [.128, .008], Color(v), 4, 1.0, Vector3(1, 0, 1).normalized())
func m_travessa(t: Traco3, v) -> void: cxr(t, Vector3(0, 0, 0), Vector3(1, .10, .06), v)
func m_placa(t: Traco3, v) -> void:                                         # agua de telhado: v = [largura, comprimento, cor]; plano xz
	cxr(t, Vector3(0, 0, 0), Vector3(v[0], .14, v[1]), v[2], Color(v[2]).lightened(.04).to_html(false)); var n := int(v[1] / .42); for i in n: cxr(t, Vector3(0, .085, -v[1] * .5 + (i + .5) * v[1] / n), Vector3(v[0] - .02, .05, .07), Color(v[2]).darkened(.16).to_html(false))
func m_pata(t: Traco3, _v) -> void:                                         # marca no gramado: raio 1
	for q in [[0, -.18, .52, .44], [-.62, .34, .23, .28], [-.23, .66, .23, .30], [.23, .66, .23, .30], [.62, .34, .23, .28]]:
		var o := Vector3(q[0], 0, q[1]); var L := []; var w := []; t.bola(Transform3D(Basis.IDENTITY, o + Vector3(0, .012, 0)), Vector3(q[2], .022, q[3]), Color("6b4a36"), 24, 8)
		for i in 25: var a := TAU * i / 24; L.append(o + Vector3(cos(a) * q[2], .02, sin(a) * q[3])); w.append(.040)
		t.tubo(L, w, Color("8a6248"), 8, 1.0, Vector3.ZERO, false)
func m_chuva(t: Traco3, v) -> void: var R := RandomNumberGenerator.new(); R.seed = int(v); for i in 210: var p := Vector3(R.randf_range(-9, 9), R.randf_range(0, 9), R.randf_range(-9, 9)); t.tubo([p, p + Vector3(.05, -.42, 0)], [.004, .009], Color("d8ecf8"), 4, 1.0, Vector3.ZERO, false)
func m_poca(t: Traco3, _v) -> void: rev(t, [[.01, .006, "8fb8d0"], [.9, .006, "8fb8d0"], [1.0, .001, "7aa2bc"], [.01, .0, "7aa2bc"]], 36, func(g: float, j: int) -> Vector2: return Vector2(1 + .12 * sin(g * 3 + 1) + .06 * sin(g * 5), 0)); anelx(t, Vector3(.2, .010, .1), .3, .006, "d8ecf8", 1, 24)
func m_panela(t: Traco3, v) -> void: rev(t, [[.01, 0, v], [.13, 0, v], [.145, .02, v], [.145, .13, v], [.155, .135, "e7e9f0"], [.135, .13, "5a5668"], [.13, .03, "5a5668"], [.01, .03, "5a5668"]], 30); t.tubo([Vector3(.14, .11, 0), Vector3(.24, .12, 0), Vector3(.34, .125, 0)], [.014, .016, .018], Color("2b2740"), 10)
func m_sujeira(t: Traco3, _v) -> void: rev(t, [[.01, .012, "a8573a"], [.07, .012, "a8573a"], [.075, .010, "a8573a"], [.01, .008, "a8573a"]], 24, func(g: float, _j: int) -> Vector2: return Vector2(1 + .25 * sin(g * 3) + .12 * sin(g * 7), 0))
func m_mesa(t: Traco3, v) -> void: cxr(t, Vector3(0, .72, 0), Vector3(v[0], .06, v[1]), v[2]); for a in [-1, 1]: for b in [-1, 1]: t.tubo([Vector3(a * (v[0] * .5 - .07), .70, b * (v[1] * .5 - .07)), Vector3(a * (v[0] * .5 - .05), .01, b * (v[1] * .5 - .05))], [.035, .024], Color(v[2]).darkened(.2), 10)
# gente da plateia numa malha so (barata: centenas cabem no quadro). v = [semente, pose 0 parada, 1 e 2 comemorando, 3 e 4 correndo]
func m_povo(t: Traco3, v) -> void:
	var R := RandomNumberGenerator.new(); R.seed = int(v[0]) * 7 + 3; var k := R.randf_range(.86, 1.08); var pele := Color(["f7dcc0", "f0c39c", "d9a074", "a86a48", "e9b48c", "7f4f3a"][R.randi() % 6]); var bl := Color(["c8604c", "5f8fb8", "d8b05a", "7a9a6a", "9a86b8", "d8cbb8", "5f9f8f", "b87a8a"][R.randi() % 8]); var ca := Color(["4c5a84", "5a4a5a", "3f6470", "6b5a4a"][R.randi() % 4]); var cb := Color(["3a2430", "6e3c33", "2b2440", "c88a4a", "8a8494", "a8503a"][R.randi() % 6]); var p := int(v[1]); var lg := R.randf_range(.92, 1.15); var y := .78 * k; var inc := .16 if p >= 3 else 0.0
	for s in [-1, 1]:
		var f: float = (s if p == 3 else -s) * .30 if p >= 3 else 0.0; t.tubo([Vector3(s * .078, y, 0), Vector3(s * .088, y * .54, f * .55 + .03), Vector3(s * .09, .09 + (.14 if f < 0 else 0.0), f)], [.088, .074, .066], ca, 12); t.bola(Transform3D(Basis.IDENTITY, Vector3(s * .09, .055 + (.14 if f < 0 else 0.0), f + .045)), Vector3(.058, .052, .105), Color("3a2a34") if R.randi() % 2 else Color("f6efe0"), 12, 8)
		var o := Vector3(s * .165 * lg, y + .42 * k, inc * .8); var q := []
		match p:
			0: q = [o, o + Vector3(s * .075, -.25, .02), o + Vector3(s * .06, -.48, .10)]
			1: q = [o, o + Vector3(s * .16, .16, .06), o + Vector3(s * .10, .42, .10)]
			2: q = [o, o + Vector3(s * .19, .05, .12), o + Vector3(s * .07, .27, .24)]
			_: q = [o, o + Vector3(s * .10, -.20, -f * .5), o + Vector3(s * .04, -.16, -f * .5 + .24)]
		t.tubo(q, [.068, .060, .052], bl, 12); t.bola(Transform3D(Basis.IDENTITY, q[2] + (q[2] - q[1]).normalized() * .055), Vector3.ONE * .055, pele, 12, 8)
	t.tubo([Vector3(0, y - .02, 0), Vector3(0, y + .20, inc * .3), Vector3(0, y + .42 * k, inc * .8), Vector3(0, y + .52 * k, inc)], [.158, .160, .140, .070], bl, 18, lg, Vector3.RIGHT); var hc := Vector3(0, y + .76 * k, inc * 1.3); var r := .245; t.bola(Transform3D(Basis.IDENTITY, hc), Vector3(r, r * .98, r), pele, 24, 14)
	var tp := R.randi() % 4; var M := Transform3D(Basis.from_euler(Vector3(-.42, 0, 0)), hc + Vector3(0, .045, -.030)); t.bola(M, Vector3(r * 1.06, r * .98, r * 1.03), cb if tp != 3 else Color(["d8695a", "e8b04a", "5f8fb8"][R.randi() % 3]), 24, 12)
	if tp == 1: t.bola(Transform3D(Basis.IDENTITY, hc + Vector3(0, .22, -.14)), Vector3.ONE * .11, cb, 14, 8)
	if tp == 2: t.tubo([hc + Vector3(0, .05, -.20), hc + Vector3(0, -.16, -.25), hc + Vector3(0, -.36, -.20)], [.17, .18, .08], cb, 16)
	t.bola(Transform3D(Basis.IDENTITY, hc + Vector3(0, -.02, .055)), Vector3(r * .93, r * .80, r * .86), pele, 22, 12)
	for s in [-1, 1]: t.bola(Transform3D(Basis.IDENTITY, hc + Vector3(s * .075, .0, .258)), Vector3(.024, .042, .014), Color("2b2440"), 12, 8); t.tubo([hc + Vector3(s * .040, .082, .245), hc + Vector3(s * .080, .096, .238), hc + Vector3(s * .115, .082, .222)], [.007, .009, .006], cb.darkened(.3), 6)
	if p in [1, 2]: t.bola(Transform3D(Basis.IDENTITY, hc + Vector3(0, -.095, .235)), Vector3(.048, .034, .016), Color("6a1f33"), 14, 8)
	elif p >= 3: t.bola(Transform3D(Basis.IDENTITY, hc + Vector3(0, -.100, .232)), Vector3(.030, .042, .016), Color("6a1f33"), 12, 8)
	else: t.tubo([hc + Vector3(-.035, -.092, .246), hc + Vector3(0, -.102, .250), hc + Vector3(.035, -.092, .246)], [.006, .007, .006], Color("6a3a3a"), 6)
func m_dinheiro(t: Traco3, _v) -> void:                                    # maco de notas em pe, .16 x .08, frente +z
	for k in 4: cxr(t, Vector3(.004 * k - .006, .04 + .004 * k, -.006 * k), Vector3(.16, .076, .004), "7ccf8a" if k % 2 == 0 else "a6e0ab")
	cxr(t, Vector3(-.006, .04, .003), Vector3(.134, .054, .002), "b9ecbd")
	t.bola(Transform3D(Basis.IDENTITY, Vector3(-.006, .04, .004)), Vector3(.020, .020, .003), Color("3f9d5c"), 16, 6)
func rachadura(m: Transform3D, x: Dictionary) -> ArrayMesh:                 # riscos escuros que sobem pela fachada; x.u quanto ja abriu
	var t := Traco3.new(); var R := RandomNumberGenerator.new(); R.seed = x.get("s", 3)
	for k in 5:
		var p := Vector3(-4.6 + k * 2.3, .1, 5.32); var l := [p]; var dir := R.randf_range(-.5, .5); var n := 15
		for i in n: p += Vector3((dir + R.randf_range(-.9, .9)) * .62, R.randf_range(.45, 1.05), 0); p.x = clampf(p.x, -6.1, 6.1); l.append(p)
		var ate := clampf(x.u * 1.35 - k % 3 * .16, 0, 1) * n
		if ate < .2: continue
		var q := []; var r := []
		for i in n + 1:
			if i > ate: break
			q.append(l[i]); r.append(.17 * (1 - .75 * float(i) / maxf(ate, 1)))
		if ate < n: var i := int(ate); q.append((l[i] as Vector3).lerp(l[i + 1], ate - i)); r.append(.01)
		if q.size() > 1: t.tubo(q, r, Color("2c1f2e"), 5, 1.0, Vector3.ZERO, false)
	t.fecha(); var a := t.am; t.mesh = null; t.free(); return a
func por(l: Array, oc: Array) -> void:
	for mi in usados: mi.visible = false; livres.append(mi)
	usados.clear(); var np := 0
	for q in l:
		var x: Dictionary = q[2] if q.size() > 2 else {}
		if q[0] == "poeira":
			for p in x.l:
				if np >= 420: break
				po.multimesh.set_instance_transform(np, Transform3D(Basis.from_euler(Vector3(p[5] * 3.0, p[5] * 5.0, 0)).scaled(Vector3.ONE * p[3]), Vector3(p[0], p[1], p[2]))); po.multimesh.set_instance_custom_data(np, Color(p[4], p[5], 0, 0)); np += 1
			continue
		var mi: MeshInstance3D = livres.pop_back() if not livres.is_empty() else null
		if mi == null: mi = MeshInstance3D.new(); mi.extra_cull_margin = 2; add_child(mi)
		usados.append(mi); mi.visible = true; mi.transform = Boneco.tf(q[1]); mi.mesh = rachadura(mi.transform, x) if q[0] == "rachadura" else malha(q[0], x.get("v", 0)); mi.material_override = grosso if q[0] in ["carro", "onibus", "andar", "topo", "entulho", "rachadura", "burger"] or x.get("grosso", false) else fino
		if x.has("mole"):
			if not moles.has(x.mole): moles[x.mole] = reserva.pop_back()      # feito no comeco, senao nasce sem a luz do lugar
			mi.material_override = moles[x.mole]; Traco3.contato([moles[x.mole], moles[x.mole].next_pass], x, mi.transform.affine_inverse(), 3.0)
		if x.has("oc"): oc.append(Vector4(x.oc[0], x.oc[1], x.oc[2], x.oc[3]))
	po.multimesh.visible_instance_count = np
