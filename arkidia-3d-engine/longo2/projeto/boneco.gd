class_name Boneco
extends Node3D
# Personagem do motor longo V2. Recebe as juntas ja resolvidas (atuacao.py) e so desenha: corpo continuo, mao de quatro dedos, rosto em tinta sobre a cabeca.
var f := {}; var corpo := Traco3.new(); var cab := MeshInstance3D.new(); var mf: ShaderMaterial
const ELENCO := {
	"heroi": {"pele": "f7e6cc", "blusa": "17a068", "punho": "0f8455", "calca": "4c5a94", "tenis": "f6efe0", "sola": "f2a53a", "cabelo": "343c78", "luz": "6f7cc4", "cordao": "fbf3df", "r": .285, "larg": 1.0, "cab": "topete", "cap": true},
	"mae": {"pele": "f0c39c", "blusa": "e8694a", "punho": "c44f36", "calca": "4f6296", "tenis": "f3ead8", "sola": "f6efe0", "cabelo": "6e3c33", "luz": "a8604a", "cordao": "f6efe0", "r": .262, "larg": .92, "cab": "chanel", "cap": false}}
const ROSTO := "shader_type spatial; render_mode ambient_light_disabled, specular_disabled;" + Traco3.LUZ + "
uniform vec3 pele:source_color; uniform vec4 olho=vec4(.8,.8,0.,0.); uniform vec4 sob=vec4(0.,0.,0.,0.); uniform vec4 sob2=vec4(1.,1.,0.,0.); uniform vec4 boca=vec4(.5,0.,0.,0.); uniform vec4 ext=vec4(0.); uniform vec3 tinta:source_color=vec3(.13,.09,.21); uniform float cilio=0.;
varying vec3 l; varying vec3 wn; varying vec3 wp;
void vertex(){ l=VERTEX; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
float seg(vec2 p, vec2 a, vec2 b){ vec2 q=p-a, d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)); }
float arco(vec2 p, float w, float h){ float x=clamp(p.x/w,-1.,1.); vec2 a=vec2(-w,0.); float m=1e3; for(int i=1;i<=8;i++){ float u=float(i)/4.-1.; vec2 b=vec2(u*w,h*(1.-u*u)); m=min(m,seg(p,a,b)); a=b; } return m; }
void fragment(){
 vec3 d=normalize(l); vec2 u=vec2(atan(d.x,d.z), asin(clamp(d.y,-1.,1.))); u.x*=cos(u.y*.75); float aa=fwidth(u.y)*.9+.0006; vec3 c=pele; float frente=step(0.,d.z);
 vec2 g=u-vec2(olho.z,olho.w)*.13-vec2(0.,-.06); vec3 k=c;
 for(int s=0;s<2;s++){ float e=s==0?-1.:1.; float ab=s==0?olho.x:olho.y; vec2 p=g-vec2(e*.30,.02); 
  float bl=length((p-vec2(e*.13,-.25))*vec2(1.,1.5)); k=mix(k,vec3(.95,.42,.36),ext.x*.55*(1.-smoothstep(.05,.15,bl)));
  if(ext.y>.5){ float a=abs(arco(p-vec2(0.,-.04),.115,.105))-.021; k=mix(tinta,k,smoothstep(-aa,aa,a)); }
  else if(ab<.10){ float a=arco(p-vec2(0.,-.05),.115,-.045)-.020; k=mix(tinta,k,smoothstep(-aa,aa,a)); }
  else { float t=ext.z; vec2 r=mix(vec2(.114,.176),vec2(.158,.182),t); r*=1.+max(ab-1.,0.)*.35; float q=(length(p/r)-1.)*min(r.x,r.y); float tampa=p.y-(-r.y+2.*r.y*min(ab,1.05)); 
   float o=max(q,tampa); if(t>.5){ k=mix(vec3(1.,.985,.95),k,smoothstep(-aa,aa,o)); vec2 pp=p-vec2(olho.z,olho.w)*.05; float pu=max(length(pp)-.050,tampa); k=mix(tinta,k,smoothstep(-aa,aa,pu)); k=mix(tinta,k,smoothstep(-aa,aa,max(abs(q)-.013,tampa))); }
   else { k=mix(tinta,k,smoothstep(-aa,aa,o)); float br=max(length((p-vec2(-.032+olho.z*.02,.055))*vec2(1.,.85))-.034,tampa+.03); k=mix(vec3(1.),k,smoothstep(-aa,aa,br)); float b2=max(length(p-vec2(.034,-.060))-.016,tampa+.02); k=mix(vec3(.72,.70,.95),k,smoothstep(-aa,aa,b2)); }
   if(ab<.93){ float ty=-r.y+2.*r.y*ab; float tw=r.x*sqrt(max(0.,1.-pow(ty/r.y,2.)))+.030; float li=seg(p,vec2(-tw,ty),vec2(tw,ty))-.017; k=mix(tinta,k,smoothstep(-aa,aa,li)); }
   if(cilio>.5){ float ty=-r.y+2.*r.y*min(ab,1.); float x0=e*r.x*sqrt(max(0.,1.-pow(clamp(ty*.8/r.y,-1.,1.),2.))); for(int j=0;j<2;j++){ float jj=float(j); vec2 a=vec2(x0*.93,ty*.8-jj*.045); float ci=seg(p,a,a+vec2(e*.06,.045-jj*.03))-.012; k=mix(tinta,k,smoothstep(-aa,aa,ci)); } } }
  float bh=s==0?sob.x:sob.z; float ba=s==0?sob.y:sob.w; float bc=s==0?sob2.x:sob2.y; vec2 bp=p-vec2(e*.01,.27+bh); float an=e*ba; bp=mat2(vec2(cos(an),-sin(an)),vec2(sin(an),cos(an)))*bp; float bw=arco(bp,.138,.050*bc)-mix(.042,.031,smoothstep(-.1,.13,bp.x*e)); k=mix(tinta,k,smoothstep(-aa,aa,bw)); }
 vec2 m=g-vec2(ext.w,-.335+(boca.z>.05?.02:0.)); float cu=boca.y; float w=boca.x*.27;
 if(boca.z<.06){ vec2 q=m; q.y-=boca.w*q.x*.9; float a=arco(q-vec2(0.,cu*.045),w,-cu*.115)-.023; k=mix(tinta,k,smoothstep(-aa,aa,a)); }
 else { float h=boca.z*.24; float x=m.x/w; float topo=cu*.10*(x*x-.35)+(cu>=0.?.012:h*.42*sqrt(max(0.,1.-x*x))); float base=cu*.10*(x*x-.35)-h*(cu>=0.?1.:.62)*sqrt(max(0.,1.-x*x*.98)); vec2 z=m; z.y-=boca.w*m.x*.9; float ins=max(max(z.y-topo,base-z.y),abs(m.x)-w); vec3 dentro=vec3(.30,.06,.12); float lin=length((z-vec2(0.,base+h*.12))*vec2(1.,1.25))-w*.55; dentro=mix(vec3(.93,.40,.38),dentro,smoothstep(-aa,aa,lin)); if(cu>=-.2) dentro=mix(vec3(1.,.98,.94),dentro,smoothstep(-aa,aa,topo-h*.24-z.y)); k=mix(dentro,k,smoothstep(-aa,aa,ins)); k=mix(tinta,k,smoothstep(-aa,aa,abs(ins)-.013)); }
 c=mix(c,k,frente); c=pow(c,vec3(1.)); ALBEDO=c; float b=pow(1.-max(dot(NORMAL,VIEW),0.),3.); EMISSION=c*volume(normalize(wn),wp)*(1.+.2*b); }
void light(){ float q=dot(NORMAL,LIGHT); DIFFUSE_LIGHT+=smoothstep(-.12,.42,q)*ATTENUATION*sol; }"
func cor(k: String) -> Color: return Color(f[k])
func criar(q: String) -> Boneco:
	f = ELENCO[q]; add_to_group("rosto"); add_child(corpo); var s := SphereMesh.new(); s.radius = f.r; s.height = f.r * 1.97; s.radial_segments = 56; s.rings = 32; cab.mesh = s; mf = Traco3.novo(ROSTO); mf.set_shader_parameter("pele", cor("pele")); mf.set_shader_parameter("cilio", 1.0 if q == "mae" else 0.0)
	var r := Traco3.novo(Traco3.RISCO.replace("c=COLOR.rgb", "c=vec3(%f,%f,%f)" % [cor("pele").r, cor("pele").g, cor("pele").b])); mf.next_pass = r; cab.material_override = mf; add_child(cab); return self
static func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])
static func tf(a) -> Transform3D: return Transform3D(Basis(v3(a.slice(3, 6)), v3(a.slice(6, 9)), v3(a.slice(9, 12))), v3(a.slice(0, 3)))
func curva(a: Vector3, b: Vector3, c: Vector3, folga := .32) -> Array:          # membro com cotovelo redondo
	var p := a.lerp(b, 1 - folga); var q := b.lerp(c, folga); var r := [a, a.lerp(p, .5)]
	for i in 7: var u := i / 6.0; r.append(p.lerp(b, u).lerp(b.lerp(q, u), u))
	r.append(q.lerp(c, .5)); r.append(c); return r
func raios(a: float, b: float, c: float) -> Array: return [a, lerpf(a, b, .55), b, b, b, b, b, b, b, lerpf(b, c, .55), c]
func por(e: Dictionary) -> void:
	var t := corpo; t.zera(); var L: float = f.larg; var B := cor("blusa"); var PU := cor("punho"); var CA := cor("calca"); var PE := cor("pele"); var es := []; for q in e.esp: es.append(tf(q))
	# pernas
	var pv: Transform3D = es[0]; t.bola(pv * Transform3D(Basis.IDENTITY, Vector3(0, -.035, 0)), Vector3(.146 * L, .095, .112), CA, 16, 8)
	for i in 2:
		var h := v3(e.qua[i]); var j := v3(e.joe[i]); var a := v3(e.tor[i]); var F := tf(e.pes[i]); t.tubo(curva(h, j, a, .30), raios(.094 * L, .080 * L, .072 * L), CA, 14)
		var ax := (a - j).normalized(); t.tubo([a - ax * .015, a + ax * .018], [.078 * L, .078 * L], CA.darkened(.12), 14, 1.0, Vector3.ZERO, false); _pe(F)
	# tronco: aneis ao longo da coluna
	var n := es.size(); var pr := true; var rx := [.166, .180, .180, .177, .172, .160, .118, .074]; var rz := [.130, .138, .139, .137, .131, .116, .090, .070]; var hy := [-.052, -.044, 0, 0, 0, 0, -.012, .010]
	for i in n: var m: Transform3D = es[i]; t.anel(m * Vector3(0, hy[i], 0), m.basis.x, -m.basis.z, rx[i] * L, rz[i], B if i > 0 else PU, 26, pr, m.basis.y, [-.8, -.1, 0, .03, .08, .45, 1.0, 1.2][i]); pr = false
	var pt: Transform3D = es[n - 1]; t.tubo([pt * Vector3(0, -.03, 0), pt * Vector3(0, .06, .004)], [.062, .058], PE, 14); _roupa(es, t, L)
	# bracos e maos
	for i in 2:
		var o := v3(e.omb[i]); var c := v3(e.cot[i]); var p := v3(e.pul[i]); var ax := (p - c).normalized(); t.tubo(curva(o, c, p, .34), raios(.071 * L, .065 * L, .058 * L), B, 14); t.tubo([p - ax * .036, p - ax * .004], [.067 * L, .066 * L], PU, 14, 1.0, Vector3.ZERO, false); _mao(tf(e.mao[i]), e.ded[i], 1 - 2 * i)
	var H := tf(e.cab); cab.transform = H; _cabelo(H, e.get("bal", [0, 0, 0])); if float(e.get("oculos", 0)) > .01: _oculos(H, e.oculos)
	t.fecha(); var x: Dictionary = e.rosto
	for k in x: mf.set_shader_parameter(k, Vector4(x[k][0], x[k][1], x[k][2], x[k][3]))
func _pe(F: Transform3D) -> void:                              # tenis; origem no chao, embaixo do tornozelo
	var t := corpo; var c := cor("tenis"); var s := cor("sola"); var b := F.basis; var z := [-.082, -.070, -.03, .03, .09, .135, .158]; var w := [.034, .052, .056, .058, .062, .054, .034]; var h := [.050, .082, .094, .080, .062, .052, .036]; var pr := true
	for i in 7: t.anel(F * Vector3(0, .018 + h[i] * .42, z[i]), b.x, b.y, w[i], h[i] * .62, c, 14, pr, b.z, [-1.6, -.5, 0, .2, .3, .7, 1.8][i]); pr = false
	t.tubo([F * Vector3(0, .016, -.066), F * Vector3(0, .016, .02), F * Vector3(0, .016, .128)], [.018, .018, .018], s, 16, 3.4, b.x); for q in 2: t.tubo([F * Vector3(-.03, .088 - q * .013, .035 + q * .032), F * Vector3(.03, .088 - q * .013, .035 + q * .032)], [.0055, .0055], cor("blusa"), 6)
func _mao(M: Transform3D, d: Array, lado: int) -> void:          # M: origem no punho, y = para onde os dedos apontam, z = costas da mao; d = [polegar, 1, 2, 3, abertura]
	var t := corpo; var c := cor("pele"); t.bola(M * Transform3D(Basis.IDENTITY, Vector3(0, .046, 0)), Vector3(.047, .052, .031), c, 14, 8)
	for i in 3:
		var a: float = (i - 1) * (.10 + .30 * d[4]); var o := Vector3((i - 1) * .029, .080 - absf(i - 1) * .006, 0); var cu: float = d[i + 1] * 1.62; var p := [M * o]; var ang := cu * .35; var L: float = [.030, .034, .029][i]
		for k in 3: o += Vector3(sin(a) * cos(ang), cos(a) * cos(ang), -sin(ang)) * L; p.append(M * o); ang += cu * (.75 if k == 0 else .62)
		t.tubo(p, [.0185, .0190, .0180, .0165], c, 10)
	var q: float = d[0]; var o2 := Vector3(lado * -.036, .028, -.004); var p2 := [M * o2]; for k in 3: var an := 1.05 - q * (.55 + k * .55); o2 += Vector3(-lado * sin(an), cos(an) * .9, -.55 * q).normalized() * .024; p2.append(M * o2)
	t.tubo(p2, [.0195, .0195, .0185, .0165], c, 10)
func _roupa(es: Array, t: Traco3, L: float) -> void:
	var B := cor("blusa"); var esc := Color(B.r * .30, B.g * .34, B.b * .42); var c: Transform3D = es[6]; var m: Transform3D = es[2]
	if f.cap:                                                  # capuz, cordoes e bolso do moletom
		var p := []; var r := []
		for i in 13: var a := -PI * .5 + TAU * i / 12.0; var tr := .5 - .5 * sin(a); p.append(c * Vector3(cos(a) * .125, .018 + .050 * tr, -.020 - sin(a) * -.098 - .022 * tr)); r.append(.034 + .024 * tr)
		t.tubo(p, r, B.lightened(.04), 12, 1.0, Vector3.ZERO, false)
		t.bola(c * Transform3D(Basis.from_euler(Vector3(-.35, 0, 0)), Vector3(0, -.035, -.128)), Vector3(.112, .095, .052), B.darkened(.05), 16, 8)
		for s in [-1, 1]: var y := .0; t.tubo([c * Vector3(s * .036, .000, .094), c * Vector3(s * .041, -.045, .131), c * Vector3(s * .040, -.095, .146), c * Vector3(s * .044, -.135, .148)], [.0075, .0075, .0075, .010], cor("cordao"), 8)
		var b := []; for q in [[-.098, -.055], [-.070, .040], [0, .050], [.070, .040], [.098, -.055]]: b.append(m * Vector3(q[0] * L, q[1], .139 * sqrt(maxf(.02, 1 - pow(q[0] / .180, 2))) - .001))
		t.tubo(b, [.0042, .0042, .0042, .0042, .0042], esc, 6)
	else:                                                      # blusa da mae: gola redonda, avental curto e bolso
		var p := []; for i in 13: var a := TAU * i / 12.0; p.append(c * Vector3(cos(a) * .088, .026, sin(a) * .070)); 
		var r := []; r.resize(13); r.fill(.017); t.tubo(p, r, cor("cordao"), 10, 1.0, Vector3.ZERO, false)
		for s in [-1, 0, 1]: t.bola((es[3 + s] as Transform3D) * Transform3D(Basis.IDENTITY, Vector3(0, 0, .137 - .004 * absf(s))), Vector3(.012, .012, .007), cor("cordao"), 10, 6)
func _cabelo(H: Transform3D, bal: Array) -> void:
	var t := corpo; var c := cor("cabelo"); var R: float = f.r; var b := v3(bal)
	if f.cab == "topete":                                      # tres mechas que nascem no alto e caem para a frente
		t.bola(H * Transform3D(Basis.from_euler(Vector3(.10, 0, .05)), Vector3(-.02, .90, .06) * R), Vector3(.47, .15, .44) * R, c, 24, 10)
		for q in [[[-.22, .92, -.12], [-.34, 1.10, -.12], [-.40, 1.26, -.06], [-.36, 1.38, .0], [-.24, 1.45, .06], [.150, .150, .115, .065, .012]], [[-.26, .93, .20], [-.20, 1.10, .24], [-.02, 1.24, .28], [.22, 1.29, .32], [.46, 1.17, .34], [.185, .215, .195, .125, .014]], [[.16, .92, .04], [.26, 1.06, .04], [.40, 1.15, .06], [.55, 1.15, .10], [.66, 1.06, .12], [.150, .150, .110, .060, .010]]]:
			var p := []; var r := []; for i in 17:
				var u := i / 4.0; var k := mini(int(u), 3); var w := u - k; var p0 := v3(q[maxi(k - 1, 0)]); var p1 := v3(q[k]); var p2 := v3(q[k + 1]); var p3 := v3(q[mini(k + 2, 4)]); p.append(H * (p1.cubic_interpolate(p2, p0, p3, w) * R + b * (u * u) * .06)); r.append(lerpf(q[5][k], q[5][k + 1], w) * R)
			t.tubo(p, r, c, 18)
		t.tubo([H * (Vector3(-.16, 1.27, .40) * R + b * .3), H * (Vector3(.0, 1.38, .42) * R + b * .4), H * (Vector3(.20, 1.40, .42) * R + b * .5)], [.004, .009, .003], cor("luz"), 8); return
	# chanel: casca com franja de lado e pontas viradas para dentro; o lado de dentro tambem e cabelo (nunca aparece vazio)
	var k := 72; var l := 16; var g := []; g.resize((k + 1) * (l + 1)); var cs := []; cs.resize(g.size())
	for j in l + 1:
		for i in k + 1:
			var a := TAU * i / k - PI; var af := absf(a + .10); var lado := smoothstep(.86, 1.42, af); var bo: float = lerpf(.88 + .15 * sin(a * 1.4 + .9), 2.36 + .06 * cos(a), lado); var u := float(j) / l; var v := bo * u
			var fo := 1.085 + .13 * smoothstep(.30, .80, u) * lado - .13 * pow(u, 6.0) * lado - .045 * pow(u, 5.0) * (1.0 - lado); var d := Vector3(sin(v) * sin(a), cos(v) - maxf(0, v - 1.55) * .24, sin(v) * cos(a))
			g[j * (k + 1) + i] = d * R * fo + b * u * u * .9; cs[j * (k + 1) + i] = c.lerp(cor("luz"), .8 * exp(-pow((v - .56 - .07 * sin(a * 4.0)) * 9.0, 2)))
	for dentro in 2:
		var b0 := t.P.size(); var esc := c.darkened(.32)
		for j in l + 1:
			for i in k + 1:
				var x := j * (k + 1); var du: Vector3 = g[x + (i + 1 if i < k else 1)] - g[x + (i - 1 if i > 0 else k - 1)]; var dv: Vector3 = g[mini(j + 1, l) * (k + 1) + i] - g[maxi(j - 1, 0) * (k + 1) + i]; var n := dv.cross(du).normalized() if j > 0 else Vector3.UP; var p: Vector3 = g[x + i]
				if n.dot(p) < 0: n = -n
				if j == l and dentro == 0: n = (n + dv.normalized() * .8).normalized()
				t.P.append(H * (p if dentro == 0 else p * .985)); t.N.append((H.basis * (n if dentro == 0 else -n)).normalized()); t.C.append(cs[x + i] if dentro == 0 else esc)
		for j in l: for i in k:
			var q := b0 + j * (k + 1) + i
			if dentro == 0: t.I.append_array([q, q + k + 2, q + k + 1, q, q + 1, q + k + 2])
			else: t.I.append_array([q, q + k + 1, q + k + 2, q, q + k + 2, q + 1])
	for s in [-1, 1]: t.bola(H * Transform3D(Basis.IDENTITY, Vector3(s * 1.02, -.34, .30) * R), Vector3(.020, .020, .020), Color("f6efe0"), 10, 6)
func _oculos(H: Transform3D, k: float) -> void:
	var t := corpo; var R: float = f.r; var y := lerpf(.62, -.05, k); for s in [-1, 1]:
		var d := Vector3(s * .34, y, 1).normalized(); var m := H * Transform3D(Basis.looking_at(-d), d * R * 1.03); t.bola(m, Vector3(.090, .076, .022), Color("1a1830"), 18, 8); t.tubo([m * Vector3(-.03, .028, .021), m * Vector3(.02, .036, .021)], [.006, .006], Color("8fa0e0"), 6); t.tubo([m * Vector3(0, .03, -.005), H * (Vector3(s * .82, y + .06, .62).normalized() * R * 1.05), H * (Vector3(s, y + .05, 0).normalized() * R * 1.04)], [.010, .010, .008], Color("1a1830"), 8)
	t.tubo([H * (Vector3(-.10, y + .06, 1).normalized() * R * 1.06), H * (Vector3(.10, y + .06, 1).normalized() * R * 1.06)], [.012, .012], Color("1a1830"), 8)
