extends Node3D
# Desenha o filme a partir de cena.json (estado pronto de cada quadro). Uso: -- --cena X.json --amb PASTA --ini A --fim B --saida quadros%05d  (ou --lista 1,2,3)
var A := {}; var D := {}; var gente := {}; var cam := Camera3D.new(); var amb: Ambiente; var obj: Objetos; var coi: Coisas; var lista := []; var post: ColorRect; var pm: ShaderMaterial
const POS := "shader_type canvas_item; uniform sampler2D t: hint_screen_texture, filter_linear_mipmap; uniform float vin=.14; uniform vec3 tom=vec3(1.); uniform float claro=0.; uniform float borra=0.; uniform vec2 centro=vec2(.5);
void fragment(){ vec3 c=texture(t,SCREEN_UV).rgb; if(borra>0.){ vec2 v=SCREEN_UV-centro; float k=smoothstep(.10,.62,length(v))*borra; for(int i=1;i<9;i++) c+=texture(t,centro+v*(1.-k*float(i)/8.)).rgb; c/=9.; } vec3 g=textureLod(t,SCREEN_UV,4.).rgb*.5+textureLod(t,SCREEN_UV,5.5).rgb*.5; c+=max(g-.62,0.)*.34; vec2 q=SCREEN_UV-.5; c*=1.-vin*smoothstep(.16,.62,dot(q,q)*1.5); c*=tom; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.04); c=mix(c,c*c*(3.-2.*c),.14); c=mix(c,vec3(1.),claro); COLOR=vec4(c,1.); }"
func J(n): return JSON.parse_string(FileAccess.get_file_as_string(n))
func _ready() -> void:
	var v := OS.get_cmdline_user_args(); for i in range(0, v.size() - 1, 2): A[v[i].trim_prefix("--")] = v[i + 1]
	D = J(A.cena); add_child(cam); cam.near = .04; cam.far = 260; cam.current = true; amb = Ambiente.new(); add_child(amb); amb.montar(D.ambiente, A.amb); obj = Objetos.new(); add_child(obj); coi = Coisas.new(); add_child(coi)
	for n in D.elenco: var fi = D.elenco[n]; gente[n] = Bicho.new().criar(fi) if fi is Dictionary and fi.has("bicho") else Boneco.new().criar(fi); add_child(gente[n])
	var cl := CanvasLayer.new(); add_child(cl); post = ColorRect.new(); post.set_anchors_preset(Control.PRESET_FULL_RECT); pm = Traco3.novo(POS); post.material = pm; cl.add_child(post)
	lista = Array(A.lista.split(",")).map(func(x): return int(x)) if A.has("lista") else range(int(A.ini), int(A.fim)); _rodar()
func _rodar() -> void:
	await get_tree().process_frame; await get_tree().process_frame; var t0 := Time.get_ticks_msec(); var tc := 0
	for i in lista:
		var a := Time.get_ticks_msec(); _quadro(D.quadros[i]); tc += Time.get_ticks_msec() - a; await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8)
		if A.saida.ends_with(".rgb"):
			var fl := FileAccess.open(A.saida, FileAccess.WRITE if i == lista[0] else FileAccess.READ_WRITE); fl.seek_end(); fl.store_buffer(im.get_data()); fl.close()
		else: im.save_png(A.saida % i)
	print("QUADROS %d  s/quadro %.3f  montar %.3f" % [lista.size(), (Time.get_ticks_msec() - t0) / 1000.0 / lista.size(), tc / 1000.0 / lista.size()]); get_tree().quit()
func _quadro(q: Dictionary) -> void:
	var c: Array = q.cam; cam.position = Vector3(c[0], c[1], c[2]); cam.look_at(Vector3(c[3], c[4], c[5])); cam.rotate_object_local(Vector3.BACK, deg_to_rad(c[7])); cam.fov = c[6]; amb.hora(q.hora); pm.set_shader_parameter("claro", q.get("claro", 0.0)); pm.set_shader_parameter("borra", q.get("borra", 0.0)); var tm: Array = q.get("tom", [1, 1, 1]); pm.set_shader_parameter("tom", Vector3(tm[0], tm[1], tm[2])); var oc := []
	for n in gente:
		var e = q.gente.get(n); gente[n].visible = e != null
		if e != null:
			gente[n].por(e); var es: Array = e.esp
			if e.has("bicho"):
				var k: float = e.esc; for p in e.patas: oc.append(Vector4(p[3][0], p[3][1], p[3][2], .07 * k))
				for i in [0, 2, 4]: oc.append(Vector4(es[i][0], es[i][1], es[i][2], .15 * k))
				oc.append(Vector4(e.cab[0], e.cab[1], e.cab[2], .16 * k)); continue
			for p in [e.pes[0], e.pes[1]]: oc.append(Vector4(p[0] + p[9] * .03, p[1] + .05, p[2] + p[11] * .03, .10))
			oc.append(Vector4(es[0][0], es[0][1], es[0][2], .17)); oc.append(Vector4(es[4][0], es[4][1], es[4][2], .17)); oc.append(Vector4(e.cab[0], e.cab[1], e.cab[2], .26)); for m in e.pul: oc.append(Vector4(m[0], m[1], m[2], .055))
			for m in e.joe: oc.append(Vector4(m[0], m[1], m[2], .08))
	obj.por(q.obj, oc); coi.por(q.get("coisas", []), oc); amb.sombras(oc)
	amb.porta(q.get("porta", 0.0))
