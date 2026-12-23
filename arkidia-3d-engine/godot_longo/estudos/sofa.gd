extends "res://estudos/cena.gd"
# Quadro de referencia da direcao aprovada: sala brasileira texturizada + dupla em 2D. Uso: -- x arquivo.png
const TX := "shader_type spatial; uniform int tipo; uniform vec3 a:source_color; uniform vec3 b:source_color; varying vec3 p; varying vec3 v; varying vec3 n;
float h(vec2 x){return fract(sin(dot(x,vec2(127.1,311.7)))*43758.5453);} float r(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} float fb(vec2 x){return r(x)*.5+r(x*2.1)*.27+r(x*4.3)*.15+r(x*8.7)*.08;}
void vertex(){v=VERTEX;p=VERTEX+MODEL_MATRIX[3].xyz;n=NORMAL;}
void fragment(){vec3 m=abs(n);vec2 u=m.y>.6?p.xz:(m.x>.6?p.zy:p.xy);vec3 c=a;
if(tipo==0){vec2 q=u.x*0.>1.?u:u;float g=fb(vec2(q.x*4.,q.y*55.)+fb(q*3.)*3.);c=mix(a,b,smoothstep(.3,.75,g));}
if(tipo==1){vec2 q=u/.26;vec2 i=floor(q);vec2 f=fract(q);if(mod(i.x+i.y,2.)>.5)f=f.yx;float t=floor(f.y*4.);float k=h(i*7.+t);float g=fb(vec2(f.x*5.+k*40.,f.y*38.));c=mix(a,b,k*.6+g*.45);float s=fract(f.y*4.);float d=min(min(s,1.-s)*.25,min(f.x,1.-f.x));c*=mix(.42,1.,smoothstep(.0,.014,d));ROUGHNESS=.55;}
if(tipo==2){float w=sin(u.x*1050.)*sin(u.y*1050.);c=mix(a,b,fb(u*9.)*.55)*(1.+w*.075)*(.90+.2*fb(u*70.));}
if(tipo==3){c=mix(a,b,smoothstep(.25,.8,fb(u*2.2)))*(.94+.12*fb(u*60.));}
if(tipo==4){float s=fract(u.x/.115);float k=h(vec2(floor(u.x/.115),3.));c=mix(a,b,.35*k+.5*fb(vec2(u.x*55.,u.y*4.)));c*=mix(.52,1.,smoothstep(0.,.07,min(s,1.-s)));}
if(tipo==5){float d=length(v.xz);float z=d*15.+.35*abs(fract(atan(v.z,v.x)*11.)-.5);float k=mod(floor(z),4.);c=k<1.?a:(k<2.?b:(k<3.?mix(a,vec3(.75,.32,.2),.7):a*.86));c*=.82+.3*fb(v.xz*90.);}
if(tipo==6){float z=fract(u.y*13.+abs(fract(u.x*7.)-.5)*1.3);c=mix(a,b,smoothstep(.46,.5,z)-smoothstep(.96,1.,z));c*=(1.+sin(u.x*900.)*sin(u.y*900.)*.06)*(.88+.2*fb(u*60.));}
if(tipo==7){vec2 q=u/.46;vec2 i=floor(q);vec2 e=min(fract(q),1.-fract(q));c=mix(a,b,.6*h(i)+.5*fb(u*5.))*(.86+.24*fb(u*46.));c*=mix(.66,1.,smoothstep(.0,.03,min(e.x,e.y)));}
if(tipo==8){float w=fb(vec2(u.x*42.,u.y*13.)+fb(u*3.)*4.);c=mix(a,b,smoothstep(.25,.75,w))*(.82+.36*fb(u*1.3));}
if(tipo==9){float w=abs(sin(u.x*17.));float l=fract(u.y*5.);c=mix(a,b,h(vec2(floor(u.x*5.41),floor(u.y*5.))))*(.62+.42*w)*mix(.62,1.,smoothstep(0.,.16,l));}
if(tipo==10){vec3 q=v*7.;float w=r(q.xy+q.z*1.7)*.55+r(q.zy*2.1+q.x)*.45;float w2=r(q.xz*4.+q.y*3.)*.6+r(q.xy*5.)*.4;c=mix(b,a,smoothstep(.32,.62,w*.6+w2*.4))*(.80+.30*smoothstep(-.3,.6,n.y));}
if(tipo==11){float y=u.y/.62+.26*sin(u.x*4.2);float k=step(.5,fract(y));vec2 q=u/.052;float p2=h(floor(q));vec2 e=min(fract(q),1.-fract(q));c=mix(a,b,k)*(.86+.22*p2)*mix(.78,1.,smoothstep(0.,.14,min(e.x,e.y)));}
if(tipo==12){c=mix(a,b,fb(u*2.))*(.86+.26*h(floor(u*70.)));}
ALBEDO=c;if(tipo!=1)ROUGHNESS=.92;SPECULAR=.25;}"
var sht: Shader
func tx(t: int, a: String, b: String) -> ShaderMaterial:
	if sht == null: sht = Shader.new(); sht.code = TX
	var m := ShaderMaterial.new(); m.shader = sht; m.set_shader_parameter("tipo", t); m.set_shader_parameter("a", Color(a)); m.set_shader_parameter("b", Color(b)); return m
func fofo(o: Vector3, s: Vector3, r: float, m: Material, rot := Vector3.ZERO, inchar := 0.0) -> MeshInstance3D:       # caixa de cantos redondos, com enchimento
	var b := BoxMesh.new(); b.size = Vector3(2, 2, 2); b.subdivide_width = 18; b.subdivide_height = 18; b.subdivide_depth = 18; var ar := b.get_mesh_arrays(); var V: PackedVector3Array = ar[0]; var N: PackedVector3Array = ar[1]; var h := s / 2
	for i in V.size():
		var u := V[i]; for k in 3: u[k] = signf(u[k]) * (1 - pow(1 - absf(u[k]), 2.0))
		var q := u * h; var d := q.clamp(-(h - Vector3.ONE * r), h - Vector3.ONE * r); var nn := (q - d).normalized(); var e := N[i]; var bo := 1.0
		for k in 3: if absf(e[k]) < .5: bo *= 1 - u[k] * u[k]
		if s[e.abs().max_axis_index()] > minf(s.x, minf(s.y, s.z)) + .001: bo = 0.0
		V[i] = d + nn * r + e * inchar * bo; N[i] = (nn + Vector3(u.x * (1 - absf(e.x)), u.y * (1 - absf(e.y)), u.z * (1 - absf(e.z))) * inchar * 3).normalized()
	ar[0] = V; ar[1] = N; ar[2] = null; ar[3] = null; ar[4] = null; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); return peca(me, o, m, rot)
func cx(o: Vector3, s: Vector3, m: Material, rot := Vector3.ZERO) -> MeshInstance3D: var b := BoxMesh.new(); b.size = s; return peca(b, o, m, rot)
func tela(w: int, hh: int, f: Callable) -> Texture2D:
	var s := SubViewport.new(); s.size = Vector2i(w, hh); s.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(s); var n := Node2D.new(); s.add_child(n); n.draw.connect(f.bind(n)); return s.get_texture()
func arte(o: Vector3, s: Vector2, t: Texture2D, mold: Material) -> void:
	for q in [[0, s.y / 2, s.x + .07, .035], [0, -s.y / 2, s.x + .07, .035]]: cx(o + Vector3(0, q[1], .012), Vector3(q[2], q[3], .04), mold)
	for x in [-1, 1]: cx(o + Vector3(x * s.x / 2, 0, .012), Vector3(.035, s.y, .04), mold)
	var p := QuadMesh.new(); p.size = s; var m := StandardMaterial3D.new(); m.albedo_texture = t; m.roughness = .9; peca(p, o + Vector3(0, 0, .004), m)

func _ready() -> void:
	var a = OS.get_cmdline_user_args(); g.seed = 12
	ver(Vector3(.10, 1.06, 3.10), Vector3(-.10, .90, 0), 38.5); _sala(); _foco(); _dupla()
	var cl := CanvasLayer.new(); add_child(cl); var r := ColorRect.new(); r.set_anchors_preset(15); var sm := ShaderMaterial.new(); var sh := Shader.new()
	sh.code = "shader_type canvas_item; uniform sampler2D t: hint_screen_texture, filter_linear; void fragment(){ vec3 c=texture(t,SCREEN_UV).rgb; vec3 g=vec3(0.); for(int i=0;i<30;i++){ float a=float(i)*2.4; float r=.006*sqrt(float(i)+1.); g+=max(texture(t,SCREEN_UV+vec2(cos(a),sin(a)*1.77)*r).rgb-.78,0.); } c+=g*vec3(1.,.85,.6)*.03; vec2 d=(UV-vec2(.47,.48)); c*=1.-dot(d,d)*.95; c=mix(c,c*c*(3.-2.*c),.25); c*=vec3(1.02,.995,.97); COLOR=vec4(c,1.);}"
	sm.shader = sh; r.material = sm; cl.add_child(r)
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(1920, 1080, Image.INTERPOLATE_LANCZOS); im.save_png(a[1]); get_tree().quit()

func _foco() -> void:                                              # fundo desfoca com a distancia; a dupla e desenhada depois, nitida
	var q := QuadMesh.new(); q.size = Vector2(2, 2); var sh := Shader.new(); sh.code = "shader_type spatial; render_mode unshaded, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled; uniform sampler2D t: hint_screen_texture, filter_linear, repeat_disable; uniform sampler2D z: hint_depth_texture, filter_nearest; uniform float ini=3.55; uniform float fundo=.75; void vertex(){POSITION=vec4(VERTEX.xy,1.,1.);} float D(vec2 u,mat4 i){vec4 w=i*vec4(vec3(u,texture(z,u).r)*2.-1.,1.);return -w.z/w.w;} void fragment(){float d=D(SCREEN_UV,INV_PROJECTION_MATRIX);float k=clamp((d-ini)*fundo,0.,1.)*.0042;vec3 c=vec3(0.);float s=0.;for(int j=0;j<40;j++){float a=float(j)*2.39996;float r=sqrt(float(j)/40.);vec2 u=SCREEN_UV+vec2(cos(a),sin(a)*1.777)*r*k;float w=D(u,INV_PROJECTION_MATRIX)>ini-.05||k<.0001?1.:.02;c+=texture(t,u).rgb*w;s+=w;}ALBEDO=c/s;ALPHA=1.;}"
	var m := ShaderMaterial.new(); m.shader = sh; m.render_priority = -20; var n := peca(q, Vector3(0, .8, 0), m); n.extra_cull_margin = 100; n.cast_shadow = 0

func _dupla() -> void:
	var v := SubViewport.new(); v.size = Vector2i(2500, 2500); v.transparent_bg = true; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(v)
	var f = load("res://dupla.gd").new(); f.scale = Vector2(7, 7); f.position = Vector2(1620, 1740); v.add_child(f); var u := .0049 / 7; var o := Vector3(.20, .50, .50)
	var pos := o + Vector3((1250 - 1620) * u, (1740 - 1250) * u, 0); var q := QuadMesh.new(); q.size = Vector2(2500, 2500) * u
	var sh := Shader.new(); sh.code = "shader_type spatial; render_mode unshaded, cull_disabled, shadows_disabled; uniform sampler2D t: source_color, filter_linear_mipmap; void fragment(){vec4 c=texture(t,UV);float lx=smoothstep(.12,.92,UV.x);float ly=smoothstep(1.,.35,UV.y);vec3 luz=mix(vec3(.80,.80,.95),vec3(1.05,.99,.88),lx);luz*=mix(.74,1.,ly);ALBEDO=(c.a>.001?c.rgb:vec3(0.))*luz;ALPHA=c.a;}"
	var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("t", v.get_texture()); m.render_priority = 10; peca(q, pos, m).cast_shadow = 0
	var s := Sprite3D.new(); s.texture = v.get_texture(); s.pixel_size = u; s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD; s.shaded = false; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; s.position = pos + Vector3(0, 0, -.12); add_child(s)
	for q2 in [[.20, .434, .20, .62, .30, .8], [-.38, .434, .22, .44, .22, .8], [.05, .434, .16, 1.2, .42, .45], [.36, .014, .58, .26, .14, .85], [.07, .014, .58, .26, .14, .85], [.2, .012, .55, .9, .4, .5]]: mancha(Vector3(q2[0], q2[1], q2[2]), Vector2(q2[3], q2[4]), q2[5])

func _sala() -> void:
	ambiente("a9a6cf", .50); var md := tx(0, "8a5a38", "5d3a24"); var mc := tx(0, "c99a66", "a87444")
	cx(Vector3(0, -.03, .5), Vector3(16, .06, 7), tx(1, "b07a4c", "7d4f2f")); faixa(1.05, 2.1, -1.5, .1, tx(3, "8f9ab8", "7884a6")); cx(Vector3(0, 2.8, -1.5), Vector3(16, 1.4, .1), tx(3, "8f9ab8", "7884a6")); _porta()
	faixa(.42, .84, -1.43, .04, tx(4, "e4d8c2", "cdbfa6")); faixa(.86, .05, -1.41, .08, tx(0, "efe5d2", "ddd0b8")); faixa(.07, .14, -1.40, .06, tx(0, "efe5d2", "ddd0b8"))
	var tp := CylinderMesh.new(); tp.top_radius = 1.45; tp.bottom_radius = 1.45; tp.height = .014; tp.radial_segments = 72; peca(tp, Vector3(.05, .007, .95), tx(5, "eadbbd", "3f6f7a"))
	# sofa de linho
	var li := tx(2, "e0d2b8", "c2b193"); var l2 := tx(2, "d3c4a8", "b5a485"); var ve := mat(Color("a8987c"))
	fofo(Vector3(0, .24, -.02), Vector3(2.16, .24, .86), .05, l2); fofo(Vector3(0, .62, -.40), Vector3(2.10, .66, .24), .09, l2, Vector3(-.10, 0, 0))
	for x in [-.49, .49]: fofo(Vector3(x, .365, .06), Vector3(.965, .15, .80), .055, li, Vector3.ZERO, .018); fofo(Vector3(x, .70, -.24), Vector3(.95, .52, .20), .085, li, Vector3(-.16, 0, 0), .035)
	for x in [-1.13, 1.13]: fofo(Vector3(x, .40, .02), Vector3(.24, .52, .92), .11, l2, Vector3.ZERO, .01); tubo(Vector3(x * .92, .06, .36), .03, .02, .12, "5d3a24")
	for x in [-.49, .49]: tubo(Vector3(x, .425, .452), .005, .005, .84, "a8987c", Vector3(0, 0, PI / 2)); tubo(Vector3(x, .305, .452), .005, .005, .84, "a8987c", Vector3(0, 0, PI / 2))
	fofo(Vector3(.80, .60, .02), Vector3(.40, .38, .13), .06, tx(6, "c8573c", "f0dcb6"), Vector3(-.30, -.30, .16), .04); fofo(Vector3(-.86, .58, -.02), Vector3(.36, .34, .13), .06, tx(2, "2f5d6e", "3f7385"), Vector3(-.28, .32, -.14), .04)
	mancha(Vector3(0, .009, .12), Vector2(1.75, .95), .85); mancha(Vector3(0, .01, .5), Vector2(1.6, .25), .5)
	# aparador com filtro de barro, livros e planta
	var ax := 1.62; cx(Vector3(ax, .74, -1.16), Vector3(1.05, .045, .42), mc); cx(Vector3(ax, .42, -1.16), Vector3(1.0, .60, .38), md)
	for i in 3: cx(Vector3(ax - .33 + i * .33, .42, -.965), Vector3(.30, .52, .02), mc); bola(Vector3(ax - .23 + i * .33, .46, -.945), .016, "e8b93e")
	for x in [-.45, .45]: tubo(Vector3(ax + x, .06, -1.02), .022, .016, .13, "5d3a24")
	var ba := tx(3, "c9714a", "a95536"); for q in [[.13, .12, .24, .885], [.135, .13, .22, 1.125]]: var c := CylinderMesh.new(); c.top_radius = q[0]; c.bottom_radius = q[1]; c.height = q[2]; c.radial_segments = 40; peca(c, Vector3(1.36, q[3], -1.12), ba)
	for y in [.775, 1.005, 1.235]: var c := TorusMesh.new(); c.inner_radius = .115; c.outer_radius = .148; peca(c, Vector3(1.36, y, -1.12), ba)
	bola(Vector3(1.36, 1.245, -1.12), .125, "c9714a", 0, Vector3(1, .42, 1)); bola(Vector3(1.36, 1.31, -1.12), .024, "a95536"); tubo(Vector3(1.36, .83, -.975), .012, .012, .06, "2b2a35", Vector3(PI / 2, 0, 0)); tubo(Vector3(1.36, .81, -.95), .012, .010, .05, "2b2a35"); tubo(Vector3(1.60, .81, -1.05), .035, .028, .09, "dfe8ea")
	livros(Vector3(1.90, .765, -1.18), .34, 4); folhagem(Vector3(-1.62, 0, -.95), 1.95); mancha(Vector3(-1.62, .01, -.92), Vector2(.5, .36), .7); mancha(Vector3(ax, .01, -1.05), Vector2(1.1, .4), .8)
	# janela com persiana e predios
	var ceu := tela(512, 512, func(n): 
		for i in 64: n.draw_rect(Rect2(0, i * 8, 512, 9), Color("8fc4dd").lerp(Color("fbd9a0"), i / 63.0))
		for i in 9: n.draw_rect(Rect2(i * 60 - 10, 250 + (i * 53) % 130, 54, 400), Color("b98f86").lerp(Color("8f86a6"), (i % 3) / 2.0)); for y in 7: for x in 3: n.draw_rect(Rect2(i * 60 - 2 + x * 15, 268 + (i * 53) % 130 + y * 26, 8, 12), Color("f7dfae") if (i + x * y) % 3 else Color("6d6888")))
	var jx := -.98; var qd := QuadMesh.new(); qd.size = Vector2(1.0, 1.05); var jm := StandardMaterial3D.new(); jm.albedo_texture = ceu; jm.shading_mode = 0; peca(qd, Vector3(jx, 1.62, -1.445), jm); var br := tx(0, "f2ead9", "ddd0b8")
	for x in [-.52, 0, .52]: cx(Vector3(jx + x, 1.62, -1.41), Vector3(.05, 1.12, .07), br)
	for y in [1.08, 1.68, 2.16]: cx(Vector3(jx, y, -1.41), Vector3(1.09, .05, .07), br)
	cx(Vector3(jx, 1.05, -1.36), Vector3(1.2, .035, .18), br); tubo(Vector3(jx, 2.22, -1.32), .016, .016, 1.75, "5d3a24", Vector3(0, 0, PI / 2)); var cor2 := tx(2, "94794a", "7c6639")
	for s in [-1, 1]: for i in 7: var t := CylinderMesh.new(); t.top_radius = .030; t.bottom_radius = .044; t.height = 1.45; peca(t, Vector3(jx + s * (.55 + i * .052), 1.49, -1.32 + .02 * (i % 2)), cor2)
	# quadros
	var mar := tela(480, 360, func(n): 
		n.draw_rect(Rect2(0, 0, 480, 360), Color("f3cf96")); n.draw_circle(Vector2(340, 120), 46, Color("e8744a")); n.draw_colored_polygon(PackedVector2Array([Vector2(60, 250), Vector2(120, 130), Vector2(160, 95), Vector2(200, 130), Vector2(235, 250)]), Color("3e5f5a")); n.draw_colored_polygon(PackedVector2Array([Vector2(200, 250), Vector2(270, 190), Vector2(350, 215), Vector2(480, 180), Vector2(480, 250)]), Color("5f8570"))
		n.draw_rect(Rect2(0, 248, 480, 112), Color("3f86a0")); for i in 16: n.draw_line(Vector2(30 + (i * 97) % 400, 262 + i * 6), Vector2(80 + (i * 97) % 400, 262 + i * 6), Color("a9d3d8"), 4))
	var fol := tela(300, 400, func(n): 
		n.draw_rect(Rect2(0, 0, 300, 400), Color("efe3cb")); n.draw_circle(Vector2(180, 130), 70, Color("d99a3f")); n.draw_line(Vector2(140, 370), Vector2(150, 90), Color("2f5d4e"), 8)
		for i in 6: for s in [-1, 1]: n.draw_colored_polygon(PackedVector2Array([Vector2(146, 320 - i * 42), Vector2(146 + s * 50, 280 - i * 42), Vector2(146 + s * 92, 270 - i * 42), Vector2(146 + s * 52, 312 - i * 42)]), Color("3f7a62")))
	arte(Vector3(.98, 1.72, -1.44), Vector2(.62, .46), mar, md); arte(Vector3(1.62, 1.78, -1.44), Vector2(.34, .46), fol, mc)
	# luminaria de piso e luz
	tubo(Vector3(1.05, .72, -.95), .012, .012, 1.44, "2b2a35"); tubo(Vector3(1.05, .015, -.95), .13, .14, .03, "2b2a35"); var cu := CylinderMesh.new(); cu.top_radius = .11; cu.bottom_radius = .19; cu.height = .24; var cm := mat(Color("ffdf9f"), 1.0); peca(cu, Vector3(1.05, 1.50, -.95), cm)
	lampada(Vector3(1.05, 1.45, -.72), "ffc27a", 1.0, 2.4); lampada(Vector3(jx, 1.5, -.95), "ffe2b0", .3, 1.8); lampada(Vector3(-1.5, 1.6, 1.8), "9fb0ff", .35, 4.0)
	# sol entrando por uma janela fora do quadro: grade projetada na parede
	var s := DirectionalLight3D.new(); s.rotation = Vector3(-.46, .62, 0); s.light_color = Color("ffd49a"); s.light_energy = .92; s.shadow_enabled = true; s.shadow_blur = 1.4; s.directional_shadow_max_distance = 9; s.directional_shadow_mode = 0; add_child(s)
	var ori := Node3D.new(); add_child(ori); ori.rotation = s.rotation; var cen := Vector3(.1, .95, -.3) + ori.basis.z * 2.9
	for q in [[0, 1.9, 20, 2.0], [0, -2.05, 20, 2.0], [-5.35, 0, 9, 2.2], [5.45, 0, 9, 2.2], [-.28, 0, .07, 2.2], [.42, 0, .07, 2.2], [0, .28, 3, .06]]:
		var n := cx(cen + ori.basis.x * q[0] + ori.basis.y * q[1], Vector3(q[2], q[3], .03), mat(Color.WHITE), s.rotation); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY

# --- porta da sala: vao na parede (x de -3.25 a -2.35), porta_ que gira de verdade e o quintal do outro lado
var porta_: Node3D
func faixa(y: float, h: float, z: float, d: float, m: Material) -> void: cx(Vector3(-5.625, y, z), Vector3(4.75, h, d), m); cx(Vector3(2.825, y, z), Vector3(10.35, h, d), m)
func _porta() -> void:
	var b := tx(0, "efe5d2", "ddd0b8"); for x in [-3.285, -2.315]: cx(Vector3(x, 1.06, -1.42), Vector3(.09, 2.12, .14), b)
	cx(Vector3(-2.8, 2.14, -1.42), Vector3(1.10, .10, .15), b); porta_ = Node3D.new(); porta_.position = Vector3(-3.24, 0, -1.44); add_child(porta_); var c := tx(0, "39727c", "2d5c66"); var c2 := tx(0, "4a8791", "3a6f79")
	var l := [cx(Vector3(.44, 1.03, 0), Vector3(.88, 2.05, .05), c)]
	for q in [[.24, 1.52, .72], [.64, 1.52, .72], [.24, .56, .80], [.64, .56, .80]]: for z in [-.028, .028]: l.append(cx(Vector3(q[0], q[1], z), Vector3(.30, q[2], .014), c2))
	for z in [-.055, .055]: l.append(bola(Vector3(.81, 1.0, z), .036, "e8b93e")); l.append(tubo(Vector3(.81, 1.0, z * .6), .026, .026, .03, "b98a2a", Vector3(PI / 2, 0, 0)))
	l.append(bola(Vector3(.44, 1.62, .03), .013, "2b2a35"))
	for x in l: remove_child(x); porta_.add_child(x)
	cx(Vector3(-2.8, -.04, -3.2), Vector3(5, .06, 3.3), tx(7, "d8ccb8", "b9ab97")); cx(Vector3(-2.8, .5, -4.9), Vector3(9, 1.1, .1), tx(3, "e0a35f", "cd8c4b")); cx(Vector3(-2.8, 1.07, -4.9), Vector3(9, .07, .2), tx(3, "f2ead9", "ddd0b8"))
	var ce := cx(Vector3(-2.8, 3, -7), Vector3(16, 7, .1), mat(Color("7fb4cc"), .18)); ce.cast_shadow = 0
	for q in [[-3.6, 1.5, -5.6, .9], [-2.4, 1.7, -5.9, 1.0], [-1.5, 1.4, -5.5, .7]]: bola(Vector3(q[0], q[1], q[2]), q[3], "5f8f5a")
	lampada(Vector3(-2.8, 1.9, -2.6), "ffe9c0", 1.6, 3.5)
