extends "res://estudos/cena.gd"
# Diretor do visual oficial. A sala 3D e fotografada uma vez por camera (com sol, sem sol e onde cai a sombra); a dupla e desenhada e projeta sombra em todo quadro.
var A := {}; var P := []; var D := {}; var f := 0; var fim := 0; var fase := 0; var lista := []; var fotos := {}; var fila := []; var alvo; var vd; var dupla; var sol_; var som_mat; var mat_uv; var foco_; var fundo; var mpos; var cam2; var pulados := 0; const O := Vector3(.20, .50, .50); const UN := .0049; const LADO := 440.0; const MEIO := Vector2(-55, -75)
func J(n): return JSON.parse_string(FileAccess.get_file_as_string(n))
func _ready() -> void:
	var v = OS.get_cmdline_user_args()
	for i in range(0, v.size() - 1, 2): A[v[i].trim_prefix("--")] = v[i + 1]
	var T = J(A.tempo); P = T.planos; f = int(A.inicio); fim = int(A.fim); g.seed = 12
	for p in J(A.roteiro).planos: D[p.id] = p.dir
	if A.has("lista"): lista = Array(A.lista.split(",")).map(func(x): return int(x))
	else: lista = range(f, fim)
	for x in lista: var id = _plano(x)[0].id; if not id in fila: fila.append(id)
	alvo = SubViewport.new(); alvo.size = Vector2i(1920, 1080); alvo.own_world_3d = true; alvo.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(alvo)
	var est := Node3D.new(); est.set_script(load("res://estudos/sala3d.gd")); alvo.add_child(est); foco_ = est
	vd = SubViewport.new(); vd.size = Vector2i(1540, 1540); vd.transparent_bg = true; vd.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vd)
	dupla = load("res://oficial.gd").new(); dupla.scale = Vector2.ONE * 1540 / LADO; dupla.position = Vector2(770, 770) - MEIO * 1540 / LADO; dupla.e = dupla.PADRAO.duplicate(true); dupla.d = dupla.PADRAO_CAO.duplicate(true); vd.add_child(dupla)
	cam2 = Camera3D.new(); add_child(cam2); cam2.near = .05
	var fu := QuadMesh.new(); fu.size = Vector2(2, 2); fundo = ShaderMaterial.new(); var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, depth_test_disabled, cull_disabled, shadows_disabled; uniform sampler2D a: source_color, filter_linear; uniform sampler2D b: source_color, filter_linear; uniform sampler2D u: filter_nearest; uniform sampler2D t: filter_linear; void vertex(){POSITION=vec4(VERTEX.xy,1.,1.);} void fragment(){vec4 k=texture(u,SCREEN_UV);float l=floor(k.b*255.+.5);vec2 p=k.rg+vec2(floor(l/16.)+.5,mod(l,16.)+.5)/16./255.;p=p*1.5-.25;float s=0.;if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.){for(int i=0;i<8;i++){float q=float(i)*2.4;s+=texture(t,p+vec2(cos(q),sin(q))*.0035*sqrt(float(i)+.5)).a;}s/=8.;}vec2 v=SCREEN_UV;vec3 c=mix(texture(a,v).rgb,texture(b,v).rgb,s);ALBEDO=c;ALPHA=1.;}"
	fundo.shader = sh; fundo.render_priority = -20; fundo.set_shader_parameter("t", vd.get_texture()); var n := peca(fu, Vector3.ZERO, fundo); n.extra_cull_margin = 1000; n.cast_shadow = 0
	var q := QuadMesh.new(); q.size = Vector2.ONE * LADO * UN; var s2 := Shader.new(); s2.code = "shader_type spatial; render_mode unshaded, cull_disabled, shadows_disabled, depth_test_disabled; uniform sampler2D t: source_color, filter_linear_mipmap; void fragment(){vec4 c=texture(t,UV);float x=(UV.x-.5)*440.-55.;float y=(UV.y-.5)*440.-75.;float lx=smoothstep(-188.,98.,x);float ly=smoothstep(108.,-124.,y);vec3 luz=mix(vec3(.80,.80,.95),vec3(1.05,.99,.88),lx);luz*=mix(.74,1.,ly);ALBEDO=(c.a>.001?c.rgb:vec3(0.))*luz;ALPHA=c.a;}"
	var m := ShaderMaterial.new(); m.shader = s2; m.set_shader_parameter("t", vd.get_texture()); m.render_priority = 10; var qn := peca(q, O + Vector3(MEIO.x, -MEIO.y, 0) * UN, m); qn.cast_shadow = 0
	var cl := CanvasLayer.new(); add_child(cl); var r := ColorRect.new(); r.set_anchors_preset(15); mpos = ShaderMaterial.new(); var s3 := Shader.new()
	s3.code = "shader_type canvas_item; uniform sampler2D t: hint_screen_texture, filter_linear; uniform vec3 z=vec3(1.,.5,.5); void fragment(){ vec2 u=(SCREEN_UV-z.yz)/z.x+z.yz; vec3 c=texture(t,u).rgb; vec3 g=vec3(0.); for(int i=0;i<10;i++){ float a=float(i)*2.4; float r=.0104*sqrt(float(i)+1.); g+=max(texture(t,u+vec2(cos(a),sin(a)*1.77)*r).rgb-.78,0.); } c+=g*vec3(1.,.85,.6)*.09; vec2 d=(UV-vec2(.47,.48)); c*=1.-dot(d,d)*.95; c=mix(c,c*c*(3.-2.*c),.25); c*=vec3(1.02,.995,.97); COLOR=vec4(c,1.);}"
	mpos.shader = s3; r.material = mpos; cl.add_child(r); _fotografar()

func _plano(x: int) -> Array:
	var i := 0
	for p in P: if x < i + int(p.quadros): return [p, x - i]
	else: i += int(p.quadros)
	return [P[-1], int(P[-1].quadros) - 1]
func _fotografar() -> void:
	for i in 3: await get_tree().process_frame; pulados += 1
	for id in fila:
		var r := []; var c = D[id].camera; foco_.mirar(Vector3(c[0][0], c[0][1], c[0][2]), Vector3(c[1][0], c[1][1], c[1][2]), c[2])
		for modo in 3:
			foco_.modo(modo); await get_tree().process_frame; await RenderingServer.frame_post_draw; pulados += 1
			r.append(ImageTexture.create_from_image(alvo.get_texture().get_image()))
		fotos[id] = r
	alvo.render_target_update_mode = SubViewport.UPDATE_DISABLED; foco_.visible = false
	var j := FileAccess.open(A.saida, FileAccess.WRITE); await get_tree().process_frame; var pulo := Engine.get_process_frames()
	for x in lista: _quadro(x); await RenderingServer.frame_post_draw; await get_tree().process_frame
	j.store_string(JSON.stringify({"_pular": pulo})); j.close(); get_tree().quit()

func _val(k: Array, s: float):                                     # chaves [tempo, valor, curva?]; curva: "" macia, "seco" salto, "mola" passa e volta
	if s <= k[0][0]: return k[0][1]
	for i in k.size() - 1:
		if s < k[i + 1][0]:
			var a = k[i][1]; var b = k[i + 1][1]; var m: String = k[i + 1][2] if k[i + 1].size() > 2 else ""
			if a is String or m == "seco": return a
			var u: float = (s - k[i][0]) / (k[i + 1][0] - k[i][0]); u = (1 + 2.7 * pow(u - 1, 3) + 1.7 * pow(u - 1, 2)) if m == "mola" else (u if m == "reto" else u * u * (3 - 2 * u))
			if a is Array:
				var r := []
				for q in a.size(): r.append(lerpf(a[q], b[q], u))
				return r
			return lerpf(a, b, u)
	return k[-1][1]
func _quadro(x: int) -> void:
	var q := _plano(x); var id: String = q[0].id; var s: float = q[1] / 24.0; var c = D[id].camera; var F = fotos[id]
	cam2.fov = c[2]; cam2.look_at_from_position(Vector3(c[0][0], c[0][1], c[0][2]), Vector3(c[1][0], c[1][1], c[1][2])); cam2.current = true
	fundo.set_shader_parameter("a", F[0]); fundo.set_shader_parameter("b", F[1]); fundo.set_shader_parameter("u", F[2])
	var z = _val(D[id].get("zoom", [[0, [1, .5, .5]]]), s); mpos.set_shader_parameter("z", Vector3(z[0], z[1], z[2]))
	dupla.t = x / 24.0; dupla.e = dupla.PADRAO.duplicate(true); dupla.d = dupla.PADRAO_CAO.duplicate(true)
	for k in D[id].get("ele", {}): dupla.e[k] = _val(D[id].ele[k], s)
	for k in D[id].get("cao", {}): dupla.d[k] = _val(D[id].cao[k], s)
	for k in D[id].get("treme", []):                                 # [inicio, fim, forca]: cabo de guerra
		if s >= k[0] and s < k[1]: var w: float = sin(s * 31) * k[2]; dupla.d.cab = [dupla.d.cab[0] + w, dupla.d.cab[1], dupla.d.cab[2] + w * .02]; dupla.d.orelha += absf(w) * .03; dupla.e.md = [dupla.e.md[0] + w * .8, dupla.e.md[1]]; dupla.e.me = [dupla.e.me[0] + w * .8, dupla.e.me[1]]; dupla.e.incl += w * .006
	dupla.queue_redraw()
