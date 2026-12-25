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
		usados.append(mi); mi.visible = true; mi.transform = Boneco.tf(q[1]); mi.mesh = rachadura(mi.transform, x) if q[0] == "rachadura" else malha(q[0], x.get("v", 0)); mi.material_override = grosso if q[0] in ["carro", "onibus", "andar", "topo", "entulho", "rachadura", "burger"] else fino
		if x.has("mole"):
			if not moles.has(x.mole): moles[x.mole] = reserva.pop_back()      # feito no comeco, senao nasce sem a luz do lugar
			mi.material_override = moles[x.mole]; Traco3.contato([moles[x.mole], moles[x.mole].next_pass], x, mi.transform.affine_inverse(), 3.0)
		if x.has("oc"): oc.append(Vector4(x.oc[0], x.oc[1], x.oc[2], x.oc[3]))
	po.multimesh.visible_instance_count = np
