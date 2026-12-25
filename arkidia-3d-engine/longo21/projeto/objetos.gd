class_name Objetos
extends Node3D
# Objetos que participam da cena (com contorno, sombra e contato). q.obj: lista de [nome, matriz12, extra]
var t := Traco3.new(); var pag := MeshInstance3D.new(); var pm: ShaderMaterial; var cache := {}; var usados := []; var livres := []
const PAG := "shader_type spatial; render_mode ambient_light_disabled, specular_disabled, cull_disabled;" + Traco3.LUZ + " uniform float feito=0.; uniform int arte=0; varying vec3 wn; varying vec3 wp; void vertex(){ wn=normalize(mat3(MODEL_MATRIX)*NORMAL); wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
float seg(vec2 p, vec2 a, vec2 b, float u){ b=mix(a,b,clamp(u,0.,1.)); if(u<=0.) return 9.; vec2 q=p-a,d=b-a; return length(q-d*clamp(dot(q,d)/max(dot(d,d),1e-6),0.,1.)); }
void fragment(){ vec2 u=vec2(UV.x,1.-UV.y); vec3 c=vec3(.97,.94,.86); float li=abs(fract(u.y*15.)-.5); c=mix(vec3(.62,.76,.90),c,smoothstep(.0,.09,.5-li)); c=mix(vec3(.92,.45,.42),c,smoothstep(.002,.006,abs(u.x-.10))); float m=9.; float n=float(PTS); 
 vec2 A[RISCOS]; vec2 B[RISCOS]; #ARTE
 for(int i=0;i<RISCOS;i++){ vec2 q=u+vec2(sin(u.y*40.+float(i)),cos(u.x*37.+float(i)*2.))*.0022; m=min(m,seg(q,A[i],B[i],feito*float(RISCOS)-float(i))); }
 c=mix(vec3(.12,.12,.28),c,smoothstep(.0095,.0145,m)); c=pow(c,vec3(2.2)); ALBEDO=c; EMISSION=c*volume(normalize(wn),wp); } void light(){ DIFFUSE_LIGHT+=max(dot(NORMAL,LIGHT),0.)*ATTENUATION*sol; }"
# cadeira de tres pernas: tracos na ordem em que o lapis passa (tambem usados pela mao em cena)
const CAD := [[.32, .84, .32, .44], [.32, .84, .60, .88], [.60, .88, .60, .50], [.32, .68, .60, .72], [.32, .44, .60, .50], [.60, .50, .78, .40], [.78, .40, .49, .33], [.49, .33, .32, .44], [.32, .44, .32, .14], [.49, .33, .49, .06], [.78, .40, .78, .12]]
func _init() -> void:
	add_child(t); var a := ""; for i in CAD.size(): a += "A[%d]=vec2(%f,%f);B[%d]=vec2(%f,%f);" % [i, CAD[i][0], CAD[i][1], i, CAD[i][2], CAD[i][3]]
	pm = Traco3.novo(PAG.replace("#ARTE", a).replace("RISCOS", str(CAD.size())).replace("PTS", "1")); var q := PlaneMesh.new(); q.size = Vector2(.24, .32); pag.mesh = q; pag.material_override = pm; add_child(pag)
func bl(m: Transform3D, p: Vector3, s: Vector3, c: String, tp = null) -> void: t.caixa(m * Transform3D(Basis.IDENTITY, p), s, Color(c), Color(tp) if tp != null else null)
func maco(m: Transform3D, i := 0) -> void: var v: String = ["86c98a", "93d195", "7bc081"][i % 3]; bl(m, Vector3(0, .0225, 0), Vector3(.19, .045, .088), v, "b9e6b4"); bl(m, Vector3(0, .0225, 0), Vector3(.040, .049, .092), "fbf0d2"); bl(m, Vector3(.062, .0455, 0), Vector3(.026, .002, .040), "4c9a55"); bl(m, Vector3(-.062, .0455, 0), Vector3(.026, .002, .040), "4c9a55")
func _pilha(n: int, col: int, lin: int, s: int) -> ArrayMesh:          # montada uma vez e reaproveitada em todos os quadros
	var g := Traco3.new(); var ant := t; t = g; var R := RandomNumberGenerator.new(); R.seed = s; var i := 0; var y := 0
	while i < n:
		for a in col:
			for b in lin:
				if i >= n: break
				var gi := R.randf_range(-.09, .09) if i < n - 3 else R.randf_range(-.6, .6); maco(Transform3D(Basis(Vector3.UP, gi), Vector3((a - (col - 1) * .5) * .196 + R.randf_range(-.008, .008), y * .0465, (b - (lin - 1) * .5) * .096 + R.randf_range(-.006, .006))), i); i += 1
		y += 1
	g.fecha(); t = ant; var r := g.am; g.mesh = null; g.free(); return r
func por(l: Array, oc: Array) -> void:
	t.zera(); pag.visible = false; for mi in usados: mi.visible = false
	livres.append_array(usados); usados.clear()
	for q in l:
		var m := Boneco.tf(q[1]); var x: Dictionary = q[2] if q.size() > 2 else {}
		match q[0]:
			"cadeira":
				var c := "c9803f"; bl(m, Vector3(0, .44, 0), Vector3(.42, .045, .40), c, "dc9853"); for p in [[-.175, .165], [.175, .165], [.175, -.165]]: t.tubo([m * Vector3(p[0], .42, p[1]), m * Vector3(p[0] * 1.10, .018, p[1] * 1.10)], [.024, .019], Color(c), 10)
				for s in [-1, 1]: t.tubo([m * Vector3(s * .175, .45, -.175), m * Vector3(s * .175, .88, -.215)], [.022, .020], Color(c), 10)
				for y in [.62, .80]: bl(m, Vector3(0, y, -.178 - (y - .45) * .09), Vector3(.36, .085, .022), "dc9853")
				if x.get("pe", true): oc.append(Vector4(m.origin.x, m.origin.y + .3, m.origin.z, .20))
			"caderno":
				bl(m, Vector3(0, -.008, 0), Vector3(.262, .016, .342), "3d4fa3"); bl(m, Vector3(.004, .004, 0), Vector3(.244, .010, .324), "f4ecd8"); pag.visible = true; pag.transform = m * Transform3D(Basis.IDENTITY, Vector3(.004, .0098, 0)); pm.set_shader_parameter("feito", x.get("feito", 1.0)); for i in 9: t.tubo([m * Vector3(-.13, .000, -.14 + i * .035), m * Vector3(-.134, .016, -.14 + i * .035), m * Vector3(-.118, .012, -.14 + i * .035)], [.0032, .0032, .0032], Color("d9d4e6"), 6)
			"lapis": t.tubo([m * Vector3(0, .012, 0), m * Vector3(0, .034, 0)], [.0022, .0085], Color("f2cf9a"), 10, 1.0, Vector3.ZERO, false); t.tubo([m * Vector3(0, .0, 0), m * Vector3(0, .012, 0)], [.0008, .0026], Color("2a2540"), 8, 1.0, Vector3.ZERO, false); t.tubo([m * Vector3(0, .034, 0), m * Vector3(0, .175, 0)], [.0088, .0088], Color("f2b434"), 10, 1.0, Vector3.ZERO, false); t.tubo([m * Vector3(0, .176, 0), m * Vector3(0, .196, 0)], [.0092, .0092], Color("ee7f86"), 10)
			"pilha":                                                # x.n macos, x.k quantos ja existem (0..1)
				var n: int = x.n; var col: int = x.get("c", 3); var lin: int = x.get("l", 2); var ch := "%d %d %d %d" % [n, col, lin, int(x.get("s", 1))]
				if not cache.has(ch): cache[ch] = _pilha(n, col, lin, int(x.get("s", 1)))
				var mi: MeshInstance3D = livres.pop_back() if not livres.is_empty() else null
				if mi == null: mi = MeshInstance3D.new(); mi.material_override = Traco3.mc; add_child(mi)
				usados.append(mi); mi.mesh = cache[ch]; mi.transform = m; mi.visible = true; var y := ceili(float(n) / (col * lin))
				oc.append(Vector4(m.origin.x, m.origin.y + y * .015, m.origin.z, .09 * maxf(col, lin * .6)))
			"nota": t.tubo([m * Vector3(-.075, .010 * x.get("d", 1.0), 0), m * Vector3(-.03, -.006, 0), m * Vector3(.03, .006, 0), m * Vector3(.075, -.010 * x.get("d", 1.0), 0)], [.0015, .0015, .0015, .0015], Color("9bd79a"), 8, 22.0, m.basis.z, false); t.bola(m * Transform3D(Basis.IDENTITY, Vector3.ZERO), Vector3(.018, .005, .016), Color("e9f6d8"), 10, 4)
			"po": for i in 9: var a := i * TAU / 9.0 + .3; var u: float = x.u; var r: float = (.05 + .02 * (i % 3)) * (1 - u) * sin(PI * minf(1, u * 2 + .25)); if r > .004: t.bola(Transform3D(Basis.IDENTITY, m * Vector3(cos(a) * (.16 + .42 * u) * x.get("r", 1.0), .04 + .10 * u + .03 * (i % 2), sin(a) * (.16 + .34 * u) * x.get("r", 1.0))), Vector3(r, r, r), Color("fbf0dc"), 10, 6)
			"raio": for i in 10: var a := i * TAU / 10.0; var u: float = x.u; var p := m.basis * Vector3(cos(a), sin(a), 0); var r0: float = x.r * (.75 + .7 * u); t.tubo([m.origin + p * r0, m.origin + p * (r0 + x.r * .5 * (1 - u))], [.010 * (1 - u) + .001, .003], Color("ffd34d"), 6)
			"poder":                                                # mira do poder: quatro cantos que abrem ou fecham com os dedos. x.r raio, x.a forca 0..1
				var r: float = x.r; var fo: float = x.a; var g: float = .010 * fo * x.get("g", 1.0)
				if fo > .02:
					for sx in [-1, 1]: for sy in [-1, 1]: t.tubo([m * Vector3(sx * r, sy * r * .62, 0), m * Vector3(sx * r * .97, sy * r * .97, 0), m * Vector3(sx * r * .62, sy * r, 0)], [g * .5, g * 1.5, g * .5], Color("fff2b0"), 8)
	t.fecha()
