class_name Ambiente
extends Node3D
# Ambiente 3D da biblioteca: malha unica + luz que rebate ja calculada + sol ao vivo. Recebe das pessoas a oclusao de contato (esferas).
var mats := []; var luz := {}; var sol := DirectionalLight3D.new(); var agora := ""; var nome := ""; var folha := Traco3.new(); var we := WorldEnvironment.new(); var ceu: ShaderMaterial; var ru: NoiseTexture2D
const HORA := {"dia": [Vector3(-.62, 2.72, 0), Vector3(1.25, 1.08, .82), Vector3(.90, .92, .98), Vector3(.70, .56, .48), Vector3(.10, .07, .04), [Color("6fb6e6"), Color("d8eef4")], 2.7], "tarde": [Vector3(-.36, 2.60, 0), Vector3(1.16, .70, .38), Vector3(.80, .66, .76), Vector3(.66, .46, .42), Vector3(.30, .19, .08), [Color("7f86c8"), Color("ffc07a")], 2.7]}
const TIPO := {"liso": 0, "parede": 1, "painel": 2, "piso": 3, "madeira": 4, "tecido": 5, "xadrez": 6, "metal": 7, "folha": 8, "tapete": 9, "luz": 10, "bolafut": 11}
# ajustes por lugar ao ar livre: [sol, cor do sol, ceu, chao, abajur, [ceu alto, ceu baixo], forca da luz rebatida, nevoa(cor, densidade)]
const FORA := {"avenida": {"dia": [Vector3(-.86, 2.45, 0), Vector3(.50, .43, .30), Vector3(.86, .90, .98), Vector3(.70, .60, .52), Vector3.ZERO, [Color("4fa3e0"), Color("d6eef6")], 1.75, Vector4(.74, .86, .92, .0062), 2.1], "tarde": [Vector3(-.50, 2.36, 0), Vector3(.72, .42, .22), Vector3(.74, .64, .80), Vector3(.62, .46, .44), Vector3.ZERO, [Color("6d6fb4"), Color("ffb271")], 2.3, Vector4(.92, .62, .46, .0085), .38]}, "quintal": {"dia": [Vector3(-.86, 2.45, 0), Vector3(.40, .34, .23), Vector3(.86, .90, .98), Vector3(.66, .66, .50), Vector3.ZERO, [Color("4fa3e0"), Color("d6eef6")], 1.15, Vector4(.74, .86, .92, .0050), 2.5]}}
const INTERNO := {"cozinha": 1.0, "sala_aula": .50, "refeitorio": .48, "escritorio": .72}      # ajuste da luz rebatida de cada comodo
const COD := "shader_type spatial; render_mode ambient_light_disabled, specular_disabled, cull_back; uniform vec3 cor:source_color; uniform sampler2D lm: filter_linear, repeat_disable; uniform sampler2D ru: filter_linear_mipmap, repeat_enable; uniform vec3 sol; uniform float mult=1.; uniform float fora=0.;  uniform int no=0; uniform vec4 oc[28]; uniform vec4 nevoa=vec4(0.);
varying vec3 w; varying vec3 n;
void vertex(){ w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; n=normalize(mat3(MODEL_MATRIX)*NORMAL); }
float h1(float x){ return fract(sin(x*127.1)*43758.5); }
void fragment(){ vec3 a=abs(n); vec2 u=a.y>.6?w.xz:(a.x>.6?w.zy:w.xy); vec3 c=cor; float r=texture(ru,u*.9).r, r2=texture(ru,u*.23+.37).r;
 #TIPO
 float o=1.; for(int i=0;i<no;i++){ vec3 d=oc[i].xyz-w; float q=length(d); float s=oc[i].w; float k=s*s/(q*q+s*s*.35)*clamp(dot(n,d/q)*.75+.28,0.,1.); o*=1.-min(.62,k*.62); }
 float nv=1.-exp(-length(w-CAMERA_POSITION_WORLD)*nevoa.a); ALBEDO=c*mix(o,1.,.45)*(1.-nv); vec3 L=mix(texture(lm,UV2).rgb*mult+vec3(.10,.10,.12), vec3(.55,.62,.70)+.12*n.y, fora); EMISSION=mix(c*L*o,nevoa.rgb,nv); #EMI }
void light(){ float d=max(dot(NORMAL,LIGHT),0.); DIFFUSE_LIGHT+=smoothstep(0.,.30,d)*(.55+.45*d)*ATTENUATION*sol; }"
const COZINHA := [1.7, Vector3(1.10, 1.06, 1.02), Vector3(.92, .74, .62)]      # forca da luz rebatida, ceu e chao dos personagens
const DES := {"liso": "c*=.97+.06*r;", "parede": "float f=smoothstep(.012,.018,abs(fract(u.x/.36)-.5)*.36); float f2=abs(fract(u.x/.36)-.5); vec2 g=vec2(fract(u.x/.36+.5)-.5,fract(u.y/.36+floor(u.x/.36+.5)*.5)-.5); float lz=smoothstep(.115,.10,abs(g.x)*1.4+abs(g.y)); c=mix(c,c*vec3(.90,.82,.70),lz*.55); c*=.94+.10*r2+.03*r;", "painel": "c*=.90+.12*r2+.07*r;",
	"piso": "float t=floor(u.y/.155); float of=h1(t)*1.3; float b=floor((u.x+of)/1.25); float id=h1(t*7.+b*3.1); vec2 f=vec2(fract((u.x+of)/1.25)*1.25,fract(u.y/.155)*.155); float ve=texture(ru,vec2(u.x*.22+id*5.,u.y*2.6+id)).r; c*=.74+.34*id+.26*(ve-.5); c=mix(c,c*vec3(1.08,.96,.82),id); float e=min(min(f.x,1.25-f.x),min(f.y,.155-f.y)); c*=mix(.42,1.,smoothstep(.001,.0055,e));", "madeira": "vec2 v=a.y>.6?u:u.yx; if(a.y<=.6&&a.x<.6) v=u; float ve=texture(ru,vec2(v.x*.35,v.y*3.4)).r; float l2=texture(ru,vec2(v.x*.9,v.y*9.)).r; c*=.80+.34*ve; c*=mix(.86,1.,smoothstep(.36,.46,l2));",
	"tecido": "float t=sin(u.x*420.)*sin(u.y*420.); c*=.95+.08*r2+.025*t;", "xadrez": "vec2 q=fract(w.xz/.26); float lx=step(.5,q.x)+step(.5,q.y); c=mix(c,vec3(.93,.80,.56),lx*.36); vec2 z=abs(fract(w.xz/.13)-.5); c*=mix(.86,1.,smoothstep(.46,.44,max(z.x,z.y))); c*=.94+.10*r;", "metal": "c*=.9+.2*r2; c+=pow(1.-max(dot(NORMAL,VIEW),0.),3.)*.18;", "folha": "c*=.80+.36*r2+.10*r;",
	"tapete": "vec2 p=w.xz-vec2(.15,.35); float d=length(p); float an=atan(p.y,p.x); vec3 cr=vec3(.93,.82,.60); float k=step(.5,fract(an*24./6.2832+.25*step(.5,fract(d/.16)))); c=mix(c,cr,smoothstep(1.10,1.105,d)*(1.-smoothstep(1.17,1.175,d))); c=mix(c,vec3(.80,.24,.12),smoothstep(.93,.935,d)*(1.-smoothstep(1.06,1.065,d))*k); c=mix(c,cr,(smoothstep(.52,.525,d)-smoothstep(.57,.575,d))); float es=cos(an*8.)*.09+.33; c=mix(c,vec3(.90,.60,.18),1.-smoothstep(es-.004,es+.004,d)); c*=.92+.10*r+.03*sin(d*420.);", "luz": "", "azulejo": "vec2 g=fract(u/.155); float e=min(min(g.x,1.-g.x),min(g.y,1.-g.y)); vec2 i=floor(u/.155); c*=.95+.07*h1(i.x*3.1+i.y*7.7); float k=step(.5,fract((i.x+i.y)*.5)); c=mix(c,c*vec3(.80,.93,.94),k*.55); c*=mix(.80,1.,smoothstep(.02,.05,e)); c+=.05*smoothstep(.10,.0,abs(g.x-g.y+.15))*smoothstep(.05,.2,e);",
	"ladrilho": "vec2 g=fract(u/.42); float e=min(min(g.x,1.-g.x),min(g.y,1.-g.y)); vec2 i=floor(u/.42); float k=step(.5,fract((i.x+i.y)*.5)); c=mix(c,vec3(.90,.80,.62),k); c*=.92+.10*h1(i.x*5.3+i.y*2.9)+.10*(r2-.5); c*=mix(.62,1.,smoothstep(.010,.022,e));", "calcada": "vec2 g=fract(u/1.0); float e=min(min(g.x,1.-g.x),min(g.y,1.-g.y)); vec2 i=floor(u); c*=.90+.12*h1(i.x*5.3+i.y*2.9)+.16*(r2-.5)+.06*r; c*=mix(.70,1.,smoothstep(.010,.03,e));",
	"asfalto": "c*=.86+.26*r2+.10*r; float cen=smoothstep(.075,.065,abs(w.x))*step(.45,fract(w.z/5.)); float bo=smoothstep(.07,.06,abs(abs(w.x)-6.35)); float fx=0.; for(int i=0;i<2;i++){ float z0=i==0?-20.:14.; float d=abs(w.z-z0); fx=max(fx,step(d,1.7)*step(.5,fract(w.x/1.25+.25))); cen*=step(3.2,d); fx=max(fx,step(abs(d-2.7),.16)); } float ta=max(max(cen,bo),fx*step(abs(w.x),6.5))*(.70+.45*r2); c=mix(c,vec3(.93,.90,.82),clamp(ta,0.,1.)); float q=length(vec2(w.x-3.1,mod(w.z,23.)-9.)); c*=mix(.62,1.,smoothstep(.02,.05,abs(q-.42)));",
	"fachada": "vec2 b=vec2(u.x/.62,u.y/.26); b.x+=.5*step(.5,fract(floor(b.y)*.5)); vec2 g=fract(b); float e=min(min(g.x,1.-g.x)*2.4,min(g.y,1.-g.y)); float tj=smoothstep(.52,.62,r2); c*=mix(1.,mix(.86,1.,smoothstep(.04,.10,e))*(.94+.12*h1(floor(b.x)*3.7+floor(b.y)*9.1)),tj); c*=.90+.16*r2; c*=mix(.80,1.,smoothstep(0.,7.,w.y));", "vidro": "float d=fract((u.x+u.y*.7+w.x*.13)/3.4); c=mix(c*.72,c*1.25,smoothstep(0.,2.4,fract(u.y/3.))); c=mix(c,vec3(.86,.95,1.),.55*(smoothstep(.30,.31,d)-smoothstep(.44,.45,d))+.4*(smoothstep(.48,.485,d)-smoothstep(.52,.525,d)));", "toldo": "float k=step(.5,fract(w.z/.62)); c=mix(c,vec3(.97,.93,.84),k); c*=.93+.10*r2;", "nuvem": "c=vec3(1.);", "bolafut": "vec3 k=normalize(w-vec3(-1.28,1.83,-2.07)); float m=0.; for(int i=0;i<6;i++){ float t=float(i)*2.4; float y=1.-float(i)*.4; vec3 z=vec3(sqrt(max(0.,1.-y*y))*cos(t),y,sqrt(max(0.,1.-y*y))*sin(t)); m=max(m,step(.90,dot(k,z))); } c=mix(c,vec3(.03,.03,.08),m);"}
func montar(q: String, pasta: String) -> void:
	nome = q; var gl := GLTFDocument.new(); var st := GLTFState.new(); gl.append_from_file("%s/%s.glb" % [pasta, q], st); var no := gl.generate_scene(st); add_child(no)
	var im := Image.create_empty(256, 256, true, Image.FORMAT_L8); var fn := FastNoiseLite.new(); fn.frequency = .035; fn.fractal_octaves = 4; im = fn.get_seamless_image(256, 256); im.generate_mipmaps(); var rt := ImageTexture.create_from_image(im)
	for h in HORA:
		var arq := "%s/%s_%s.luz" % [pasta, q, h]
		if FileAccess.file_exists(arq): var b := FileAccess.get_file_as_bytes(arq); var L := int(sqrt(b.size() / 8.0)); luz[h] = ImageTexture.create_from_image(Image.create_from_data(L, L, false, Image.FORMAT_RGBAH, b))
	for m in _malhas(no):
		for s in m.mesh.get_surface_count():
			var n: String = m.mesh.surface_get_material(s).resource_name; var p := n.split(":"); var mt := Traco3.novo(COD.replace("#TIPO", DES[p[0]]).replace("#EMI", "EMISSION=c*mult*1.6;" if p[0] == "luz" else "")); mt.set_shader_parameter("cor", Color(p[1])); mt.set_shader_parameter("ru", rt); mt.set_shader_parameter("fora", 1.0 if str(m.name).begins_with("fora") else 0.0); m.set_surface_override_material(s, mt); mats.append(mt)
	add_child(sol); sol.shadow_enabled = true; sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sol.directional_shadow_max_distance = 11;
	if FORA.has(q): sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sol.directional_shadow_max_distance = 95; sol.directional_shadow_split_1 = .10; sol.directional_shadow_split_2 = .25; sol.directional_shadow_split_3 = .5
	sol.shadow_bias = .03; sol.shadow_normal_bias = .8; sol.shadow_blur = 1.1; add_child(folha); porta(0.0)
	ceu = Traco3.novo("shader_type spatial; render_mode unshaded, cull_disabled, shadows_disabled; uniform float nuv=1.; uniform vec3 a:source_color; uniform vec3 b:source_color; varying vec3 v; void vertex(){v=VERTEX;} void fragment(){ float h=clamp(v.y*30./length(v)/16.,0.,1.); vec3 c=mix(b,a,pow(h,.6)); vec3 vv=v*30./length(v); vec2 q=vv.xy*vec2(.10,.24); float n=sin(q.x*3.+sin(q.y*4.))*.5+sin(q.x*7.1+1.)*.25+sin(q.y*9.+q.x*2.)*.25; c=mix(c,vec3(1.,.98,.94),smoothstep(.30,.62,n)*.75*nuv*smoothstep(.02,.2,h)); ALBEDO=c; }")
	ceu.set_shader_parameter("nuv", 0.0 if FORA.has(q) else 1.0); var es := SphereMesh.new(); var ra := 230.0 if FORA.has(q) else 30.0; es.radius = ra; es.height = ra * 2; var mi := MeshInstance3D.new(); mi.mesh = es; mi.material_override = ceu; mi.cast_shadow = 0; add_child(mi)
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color("bfe0ee"); e.tonemap_mode = Environment.TONE_MAPPER_FILMIC; e.tonemap_white = 2.6; e.tonemap_exposure = 1.0; we.environment = e; add_child(we)
func _malhas(n: Node) -> Array:
	var r := []
	if n is MeshInstance3D: r.append(n)
	for c in n.get_children(): r.append_array(_malhas(c))
	return r
func hora(h: String) -> void:
	if h == agora: return
	agora = h; var q: Array = FORA[nome][h] if FORA.has(nome) else HORA[h]; var nv: Vector4 = q[7] if q.size() > 7 else Vector4.ZERO; if nome in INTERNO: q = q.duplicate(); q[6] = COZINHA[0] * INTERNO[nome]; q[2] = COZINHA[1]; q[3] = COZINHA[2]; q[4] = Vector3.ZERO
	sol.rotation = q[0]; ceu.set_shader_parameter("a", q[5][0]); ceu.set_shader_parameter("b", q[5][1])
	for m in mats: m.set_shader_parameter("lm", luz[h]); m.set_shader_parameter("sol", q[1]); m.set_shader_parameter("mult", q[6]); m.set_shader_parameter("nevoa", nv)
	var pele := [Traco3.mc]; pele.append_array(Traco3.todos); for x in get_tree().get_nodes_in_group("rosto"): pele.append_array([x.mf, x.ms[0]])
	for m in pele: m.set_shader_parameter("sol", q[1] * (.42 if h == "tarde" and not FORA.has(nome) else (q[8] if q.size() > 8 else 1.0))); m.set_shader_parameter("nevoa", nv); m.set_shader_parameter("ceu", q[2]); m.set_shader_parameter("chao", q[3]); m.set_shader_parameter("abajur", q[4]); m.set_shader_parameter("abpos", Vector3(-1.9, 1.06, -1.95))
func sombras(oc: Array) -> void:
	var v := []; for i in 28: v.append(oc[i] if i < oc.size() else Vector4.ZERO)
	for m in mats: m.set_shader_parameter("oc", v); m.set_shader_parameter("no", mini(oc.size(), 28))
func porta(a: float) -> void:
	if FORA.has(nome): return
	#                                    # folha da porta: gira na dobradica
	folha.zera(); var m := Transform3D(Basis(Vector3.UP, a), Vector3(-3.10, 0, -.34)); var c := Color("3f8f96"); folha.caixa(m * Transform3D(Basis.IDENTITY, Vector3(0, 1.045, .465)), Vector3(.045, 2.08, .92), c)
	for y in [.52, 1.50]: folha.caixa(m * Transform3D(Basis.IDENTITY, Vector3(0, y, .465)), Vector3(.062, .78, .62), c.lightened(.06))
	for s in [-1, 1]: folha.bola(m * Transform3D(Basis.IDENTITY, Vector3(s * .065, 1.0, .85)), Vector3(.036, .036, .036), Color("e8b04a"), 12, 8)
	folha.fecha()
