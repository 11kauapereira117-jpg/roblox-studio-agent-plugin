extends Node2D
# DIRETOR DE HISTORIAS do visual oficial (roteiro com "palco": "historia"). Varios cenarios e atores de corpo inteiro.
# Cada camera e fotografada uma vez (com sol, sem sol, profundidade) e guardada em cache; atores, sombras e contato com o chao sao desenhados em todo quadro.
var A := {}; var P := []; var D := {}; var lista := []; var LIB := {}; var FT := {}; var alvo; var estudio; var cena := ""; var tela; var tras; var nos := {}; var mf; var mp; var hs := ""; var usa_tras := false
const UN := .0049; const FIG := {"ele": {}, "viz": {"pele": "c98f66", "camisa": "f1ede2", "calca": "b5533c", "cabelo": "viz", "mecha": "3a2a33", "larg": 1.32, "manga": "curta", "pes": ["chinelo", "descalco"], "sola": "2f8fbd"},
	"prof": {"pele": "f0cdaa", "camisa": "7a5fa8", "calca": "3f4460", "cabelo": "coque", "mecha": "7a4630", "larg": .98, "oculos": true, "sola": "3f4460"}, "mae": {"pele": "f3d3b4", "camisa": "d96f5e", "calca": "46608c", "cabelo": "longo", "mecha": "4a2a26", "larg": .96, "sola": "d96f5e"}, "colega": {"pele": "a87350", "camisa": "e8b93e", "calca": "46608c", "cabelo": "cachos", "mecha": "2a1c1e", "larg": .96, "sola": "e8b93e"}, "colega2": {"pele": "f0cdaa", "camisa": "6fa8d6", "calca": "5a4a6c", "cabelo": "curto", "mecha": "b5652f", "larg": 1.0, "sola": "6fa8d6"},
	"rab": {"tipo": "rabisco", "camisa": "b79af0", "calca": "f2b62f", "mecha": "7f62c8", "forma": "batata", "larg": .8}, "aj1": {"tipo": "rabisco", "camisa": "f29a4a", "calca": "4f86c4", "mecha": "c9573c", "forma": "quadrada", "larg": .85}, "aj2": {"tipo": "rabisco", "camisa": "6fc7a0", "calca": "d9574a", "mecha": "2f7a62", "forma": "triangulo", "larg": .8}, "aj3": {"tipo": "rabisco", "camisa": "f08fb0", "calca": "3f4460", "mecha": "b5406a", "forma": "nuvem", "larg": .85}, "cr1": {"tipo": "rabisco", "camisa": "7fb8f0", "calca": "f2b62f", "mecha": "3f6fb8", "forma": "alta", "larg": .7}}; const ESC := {"ele": 1.0, "viz": 1.27, "cao": 1.0, "prof": 1.13, "mae": 1.12, "colega": .98, "colega2": 1.0, "rab": .74, "aj1": .66, "aj2": .66, "aj3": .66, "cr1": .8, "obj": 1.0}
const OBJ := "shader_type canvas_item; uniform vec2 c; uniform float k=1.; uniform float larg=200.; uniform float rev=1.; uniform float alfa=1.; uniform float gi=0.; uniform vec4 luz=vec4(1.); void fragment(){vec2 q=(SCREEN_UV*vec2(1920.,1080.)-c)/k;q=mat2(vec2(cos(gi),-sin(gi)),vec2(sin(gi),cos(gi)))*q;if(rev<1.&&q.x+sin(q.y*.11)*.05*larg>mix(-.56*larg,.60*larg,rev))discard;COLOR.a*=alfa;COLOR.rgb*=luz.rgb;}"

const LUZ := "shader_type canvas_item; uniform vec2 c; uniform float k=1.; void fragment(){vec2 q=(SCREEN_UV*vec2(1920.,1080.)-c)/k;vec3 l=mix(vec3(.903,.903,.977),vec3(1.022,.995,.944),smoothstep(-105.,105.,q.x));l*=mix(.885,1.,smoothstep(125.,-110.,q.y));COLOR.rgb*=l;}"
const FUNDO := "shader_type canvas_item; uniform sampler2D a: filter_linear; uniform sampler2D b: filter_linear; uniform sampler2D z: filter_nearest; uniform sampler2D t: filter_linear; uniform sampler2D r: filter_linear; uniform float L=1.; uniform float of=0.; uniform float tg; uniform mat4 cm; uniform mat4 vm; uniform vec3 l; uniform vec3 n; uniform vec4 at[4]; uniform vec3 atz[4]; uniform int na=0; uniform float dt=0.;
vec2 tl(vec3 p){vec3 q=(vm*vec4(p,1.)).xyz;vec2 s=q.xy/max(-q.z,.01)/vec2(tg*1.77778,tg);return vec2(.5+s.x*.5-of*L,.5-s.y*.5);}
void fragment(){vec2 u=vec2(.5+(UV.x-.5)/L+of,UV.y);vec4 h=texture(z,u);float d=(floor(h.r*255.+.5)+floor(h.g*255.+.5)/256.)/255.*40.;vec3 p=(cm*vec4((u.x*2.-1.)*tg*1.77778*L*d,(1.-2.*u.y)*tg*d,-d,1.)).xyz;float s=0.;float o=1.;
for(int i=0;i<na;i++){vec3 c=at[i].xyz;float k=dot(c-p,n)/dot(l,n);if(k>.02&&d<39.){vec3 q=p+l*k;vec3 e=q-c;if(length(e.xz)<1.25*at[i].w&&e.y>-.06&&e.y<2.1*at[i].w){vec2 v=tl(q);if(v.x>0.&&v.x<1.&&v.y>0.&&v.y<1.){float m=0.;for(int j=0;j<6;j++){float g=float(j)*2.4;m+=texture(t,v+vec2(cos(g),sin(g)*1.77)*.0016*sqrt(float(j)+.5)).a;}s=max(s,m/6.);}}}
vec3 f=p-vec3(c.x,atz[i].x,c.z);if(f.y<.07&&f.y>-.08){vec2 w=vec2(dot(f.xz,vec2(n.z,-n.x)),dot(f.xz,n.xz))/vec2(atz[i].y,atz[i].z);o*=1.-.46*exp(-dot(w,w)*1.6);}}
vec3 c=mix(texture(a,u).rgb,texture(b,u).rgb,s)*o;if(dt>0.){vec4 g=texture(r,UV);if(d>dt)c=c*(1.-g.a)+g.rgb;}COLOR=vec4(c,1.);}"
const POS := "shader_type canvas_item; uniform sampler2D t: hint_screen_texture, filter_linear; uniform vec3 z=vec3(1.,.5,.5); uniform vec2 tr=vec2(0.); uniform vec3 hr=vec3(1.); void fragment(){ vec2 u=(SCREEN_UV-z.yz)/z.x+z.yz+tr; vec3 c=texture(t,u).rgb; vec3 g=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*2.4; float r=.0104*sqrt(float(i)+1.); g+=max(texture(t,u+vec2(cos(a),sin(a)*1.77)*r).rgb-.80,0.); } c+=g*vec3(1.,.85,.6)*.08; vec2 d=(UV-vec2(.48,.48)); c*=1.-dot(d,d)*.72; c=mix(c,c*c*(3.-2.*c),.25); c*=vec3(1.02,.995,.97)*hr; COLOR=vec4(c,1.);}"
func J(n): return JSON.parse_string(FileAccess.get_file_as_string(n))
func _mat(c: String) -> ShaderMaterial: var m := ShaderMaterial.new(); var s := Shader.new(); s.code = c; m.shader = s; return m
func _ready() -> void:
	var v = OS.get_cmdline_user_args()
	for i in range(0, v.size() - 1, 2): A[v[i].trim_prefix("--")] = v[i + 1]
	P = J(A.tempo).planos; LIB = J("res://movimentos.json"); hs = (FileAccess.get_file_as_string("res://mundo.gd") + FileAccess.get_file_as_string("res://estudos/sofa.gd") + FileAccess.get_file_as_string("res://cenario.gd")).md5_text()
	for p in J(A.roteiro).planos: D[p.id] = p.dir; for x in p.dir.atores: x.k = _canais(x) if x.q != "obj" else _canais_obj(x); if x.has("atras"): usa_tras = true
	lista = Array(A.lista.split(",")).map(func(x): return int(x)) if A.has("lista") else range(int(A.inicio), int(A.fim))
	tela = _tela(); tras = _tela(); if not usa_tras: tras.render_target_update_mode = SubViewport.UPDATE_DISABLED
	mf = _mat(FUNDO); var f := ColorRect.new(); f.size = Vector2(1920, 1080); f.material = mf; add_child(f); mf.set_shader_parameter("t", tela.get_texture()); mf.set_shader_parameter("r", tras.get_texture())
	var s := TextureRect.new(); s.texture = tela.get_texture(); var pm := CanvasItemMaterial.new(); pm.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA; s.material = pm; add_child(s); var cl := CanvasLayer.new(); add_child(cl); mp = _mat(POS); var r := ColorRect.new(); r.size = Vector2(1920, 1080); r.material = mp; cl.add_child(r); _rodar()
func _tela() -> SubViewport: var s := SubViewport.new(); s.size = Vector2i(1920, 1080); s.transparent_bg = true; s.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(s); return s
func _canais_obj(x: Dictionary) -> Dictionary:
	var k := {}; var b: Dictionary = load("res://elenco.gd").O0
	for c in b:
		if x.has(c): k[c] = x[c] if x[c] is Array else [[0, x[c]]]
	return k
func _canais(x: Dictionary) -> Dictionary:                         # junta os movimentos da biblioteca: cada um parte do estado em que o anterior deixou o corpo
	var G = load("res://gente.gd"); var base: Dictionary = G.D0 if x.q == "cao" else G.E0; var k := {}; var ac: Array = x.get("acoes", []).duplicate(); ac.sort_custom(func(a, b): return a[1] < b[1])
	for a in ac:
		var vz: float = a[2] if a.size() > 2 else 1.0
		if not LIB.has(a[0]): push_error("movimento desconhecido: " + str(a[0])); continue
		for c in LIB[a[0]]:
			var t0: float = a[1]; var l: Array = k.get(c, [[-99.0, base[c]]]); var ja = _val(l, t0); l = l.filter(func(q): return q[0] < t0); l.append([t0, ja]); for q in LIB[a[0]][c]: l.append([t0 + q[0] / vz, q[1], q[2] if q.size() > 2 else ""])
			k[c] = l
	for c in x: if x[c] is Array and (c in base or c in ["alvo_e", "alvo_d"]): k[c] = x[c]
	return k
func _val(k: Array, s: float):
	if s <= k[0][0]: return k[0][1]
	for i in k.size() - 1:
		if s < k[i + 1][0]:
			var a = k[i][1]; var b = k[i + 1][1]; var m: String = k[i + 1][2] if k[i + 1].size() > 2 else ""
			if a == null or b == null or a is String or m == "seco": return a
			var u: float = (s - k[i][0]) / (k[i + 1][0] - k[i][0]); u = (1 + 2.7 * pow(u - 1, 3) + 1.7 * pow(u - 1, 2)) if m == "mola" else (u if m == "reto" else u * u * (3 - 2 * u))
			if a is Array:
				var r := []
				for q in a.size(): r.append(lerpf(a[q], b[q], u))
				return r
			return lerpf(a, b, u)
	return k[-1][1]
func _plano(x: int) -> Array:
	var i := 0
	for p in P: if x < i + int(p.quadros): return [p, x - i]
	else: i += int(p.quadros)
	return [P[-1], int(P[-1].quadros) - 1]
func _porta(id: String, s: float) -> float: return snappedf(_val(D[id].porta, s), .22) if D[id].has("porta") else 0.0
func _cam(id: String, s: float) -> Dictionary:                      # varias cameras no mesmo plano (cams: [{t, camera, pan, zoom, giro}]); sem lista, vale a camera do plano
	var r: Dictionary = D[id]; for c in D[id].get("cams", []): if s >= c.t - .001: r = c
	return r
func _chave(id: String, p: float, c: Dictionary) -> String: return (str(D[id].cena) + D[id].get("hora", "") + str(c.camera) + str(p) + hs).md5_text()
func _macaneta(p: float) -> Vector3: return Vector3(-3.24 + .81 * cos(p) + .07 * sin(p), 1.0, -1.44 + .81 * sin(p) + .07 * cos(p))
func _rodar() -> void:
	var dir: String = A.saida.get_base_dir().get_base_dir() + "/fotos_cache"; DirAccess.make_dir_recursive_absolute(dir); var fila := {}
	for x in lista: var q := _plano(x); var p := _porta(q[0].id, q[1] / 24.0); var cq := _cam(q[0].id, q[1] / 24.0); fila[_chave(q[0].id, p, cq)] = [q[0].id, p, cq]
	for ch in fila:
		var id: String = fila[ch][0]; var c = fila[ch][2].camera; var L: float = c[3] if c.size() > 3 else 1.0; var r := []
		if FileAccess.file_exists("%s/%s.ok" % [dir, ch]):
			for m in 3: r.append(ImageTexture.create_from_image(Image.load_from_file("%s/%s_%d.png" % [dir, ch, m])))
			FT[ch] = r; continue
		if cena != D[id].cena + D[id].get("hora", ""):
			if alvo: alvo.queue_free()
			cena = D[id].cena + D[id].get("hora", ""); alvo = SubViewport.new(); alvo.own_world_3d = true; alvo.size = Vector2i(64, 36); alvo.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(alvo); estudio = load("res://mundo.gd").new(); alvo.add_child(estudio); estudio.montar(D[id].cena, D[id].get("hora", "dia")); for i in 3: await get_tree().process_frame
		alvo.size = Vector2i(int(1920 * L), 1080); estudio.mirar(Vector3(c[0][0], c[0][1], c[0][2]), Vector3(c[1][0], c[1][1], c[1][2]), c[2])
		if estudio.porta_: estudio.porta_.rotation.y = -fila[ch][1]
		for m in 3:
			estudio.modo(m); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im: Image = alvo.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.save_png("%s/%s_%d.png" % [dir, ch, m]); r.append(ImageTexture.create_from_image(im))
		FT[ch] = r; FileAccess.open("%s/%s.ok" % [dir, ch], FileAccess.WRITE).store_string("1")
	if alvo: alvo.queue_free(); alvo = null
	await get_tree().process_frame; var pulo := Engine.get_process_frames(); var passos := {}
	for x in lista: _quadro(x, passos); await RenderingServer.frame_post_draw; await get_tree().process_frame
	passos["_pular"] = pulo; var j := FileAccess.open(A.saida, FileAccess.WRITE); j.store_string(JSON.stringify(passos)); j.close(); get_tree().quit()

func _no(ch: String, q: String, v) -> Node2D:
	if not nos.has(ch): var n = load("res://elenco.gd").new(); n.fig = n.F0.duplicate(); n.fig.merge(FIG.get(q, {}), true); n.bicho = q == "cao"; n.material = _mat(LUZ if q != "obj" else OBJ); nos[ch] = n; n.visible = false; v.add_child(n)
	var o = nos[ch]
	if o.get_parent() != v: o.reparent(v, false)
	return o
func _quadro(x: int, passos: Dictionary) -> void:
	var q := _plano(x); var id: String = q[0].id; var s: float = q[1] / 24.0; var d = D[id]; var cq := _cam(id, s); var c = cq.camera; var hr = load("res://mundo.gd").HORAS[d.get("hora", "dia")]; var L: float = c[3] if c.size() > 3 else 1.0; var F = FT[_chave(id, _porta(id, s), cq)]; var po := Vector3(c[0][0], c[0][1], c[0][2]); var al := Vector3(c[1][0], c[1][1], c[1][2])
	var X := Transform3D(Basis.IDENTITY, po).looking_at(al); var Y := X.affine_inverse(); var tg := tan(deg_to_rad(c[2]) / 2); var of: float = _val(cq.pan, s) / (2 * po.distance_to(al) * tg * 1.77778 * L) if cq.has("pan") else 0.0
	var pr := func(w: Vector3) -> Vector3: var e := Y * w; var z := maxf(-e.z, .05); return Vector3(960 + (e.x / z / (tg * 1.77778) * .5 - of * L) * 1920, 540 - e.y / z / tg * 540, 540 / (tg * z))
	var n := X.basis.z; n.y = 0; n = n.normalized(); for u in 3: mf.set_shader_parameter(["a", "b", "z"][u], F[u])
	mf.set_shader_parameter("L", L); mf.set_shader_parameter("of", of); mf.set_shader_parameter("tg", tg); mf.set_shader_parameter("cm", Projection(X)); mf.set_shader_parameter("vm", Projection(Y)); mf.set_shader_parameter("l", Basis.from_euler(hr[0]).z); mf.set_shader_parameter("n", n)
	for k in nos: nos[k].visible = false
	var at := []; var az := []; var dt := 0.0; var od := 0
	var giro := 0.0; var lst: Array = d.atores
	if cq.get("giro", false):                                       # camera automatica: o corpo gira junto e quem esta mais longe e desenhado antes
		var m0 := Transform3D(Basis.IDENTITY, Vector3(d.camera[0][0], d.camera[0][1], d.camera[0][2])).looking_at(Vector3(d.camera[1][0], d.camera[1][1], d.camera[1][2])).basis.z; giro = rad_to_deg(wrapf(atan2(X.basis.z.x, X.basis.z.z) - atan2(m0.x, m0.z), -PI, PI)); lst = lst.duplicate(); lst.sort_custom(func(a, b): return (Y * _pos(a, s)).z < (Y * _pos(b, s)).z)
	for a in lst:
		if a.q == "obj":
			var po2 := _pos(a, s); var w2 := pr.call(po2) as Vector3; var n2 := _no("obj" + str(a.o) + str(a.get("n", "")), "obj", tras if a.has("atras") and _val(a.atras, s) > .5 else tela); var es2 := {}; for k2 in n2.O0: es2[k2] = _val(a.k[k2], s) if a.k.has(k2) else n2.O0[k2]
			var fl := signf(es2.esc); es2.esc = absf(es2.esc)
			var k3: float = w2.z * UN * es2.esc; if k3 < .001 or es2.alfa < .01 or es2.rev < .005 or (Y * po2).z > -.1: continue
			n2.obj = a.o; n2.o = es2; n2.par = a.get("par", {}); n2.semente = float(hash(str(a.o) + str(a.get("n", ""))) % 97) * .13; n2.visible = true; n2.move_to_front(); n2.t = x / 24.0; n2.position = Vector2(w2.x, w2.y); n2.scale = Vector2(k3 * es2.esp * fl, k3); var pq := 0.0; var u2 := 1 / 24.0
			while u2 <= s + .001: pq += _pos(a, u2).distance_to(_pos(a, u2 - 1 / 24.0)); u2 += 1 / 24.0
			n2.fase = pq / UN / es2.esc / float(a.get("passada", 300.0)); n2.vel = po2.distance_to(_pos(a, s - 1 / 24.0)) * 24 / UN / es2.esc; n2.modulate = hr[3]; var mt2 = n2.material; mt2.set_shader_parameter("c", n2.position); mt2.set_shader_parameter("k", absf(k3)); mt2.set_shader_parameter("rev", es2.rev); mt2.set_shader_parameter("alfa", es2.alfa); mt2.set_shader_parameter("larg", float(a.get("larg", 200))); n2.queue_redraw()
			if n2.get_parent() == tras: var d2 := maxf(-(Y * (po2 + Vector3(0, .3, 0))).z, .1); dt = d2 if dt == 0.0 else minf(dt, d2)
			elif a.get("sombra", false) and at.size() < 4: at.append(Vector4(po2.x, po2.y, po2.z, float(a.get("alto", 1.0)))); az.append(Vector3(a.get("chao", po2.y), float(a.get("larg", 200)) * UN * es2.esc * .55, .16 + .06 * es2.esc))
			continue
		var ps := _pos(a, s); var ante := _pos(a, s - 1 / 24.0); var ch: String = a.q + str(a.get("n", "")); var o = _no(ch, a.q, tras if a.has("atras") and _val(a.atras, s) > .5 else tela); var e: Dictionary = (o.D0 if o.bicho else o.E0).duplicate(true); var es: float = ESC[a.q]
		for k in a.k: if not k.begins_with("alvo"): e[k] = _val(a.k[k], s)
		if not o.bicho: e.ang -= giro; e.vida = 1.0 if a.get("vida", true) else 0.0
		o.semente = float(hash(ch) % 97) * .13; o.modulate = hr[3]
		var w := pr.call(ps) as Vector3; var k := w.z * UN * es; o.visible = true; o.move_to_front(); o.t = x / 24.0; var y0: float = e.alto if o.bicho else 0.0
		o.position = Vector2(w.x, w.y - y0 * k); o.scale = Vector2(k * (e.esp if o.bicho else 1), k); o.vel = ps.distance_to(ante) * 24 / UN / es
		if a.get("sem_passo", false): o.vel = 0.0
		var pd := 0.0; var u := 1 / 24.0
		while u <= s + .001: pd += _pos(a, u).distance_to(_pos(a, u - 1 / 24.0)); u += 1 / 24.0
		var S: float = (230.0 if o.vel > 330 else 110.0) if o.bicho else (294.0 if e.passo == "corre" else 150.0); var f1: float = pd / UN / es / S + a.get("fase", 0.0); var f0: float = f1 - o.vel / 24 / S
		if o.vel > 40 and (o.bicho or e.passo != "nao"):
			for g2 in [0.0, .5]:
				if floorf(f1 + g2) > floorf(f0 + g2):
					if not passos.has(id): passos[id] = {}
					passos[id][str(q[1])] = q[1]
		o.fase = f1
		if o.bicho: o.d = e
		else:
			if a.has("porta_mao"):                                        # a mao acompanha a macaneta de verdade e solta quando a porta sai do alcance
				var g3 := _macaneta(_porta(id, s)); var dd := (ps + Vector3(0, 1.07 * es, 0)).distance_to(g3); e[a.porta_mao] = null; var hp := pr.call(g3) as Vector3; e[a.porta_mao] = (Vector2(hp.x, hp.y) - o.position) / k; e.pega = float(e.pega) * (1 - smoothstep(.72, .92, dd))
			for m in ["alvo_e", "alvo_d"]: if a.k.has(m): var g = _val(a.k[m], s); if g != null: var h := pr.call(Vector3(g[0], g[1], g[2])) as Vector3; e[m] = (Vector2(h.x, h.y) - o.position) / k
			o.e = e; o.so = 0
			if e.por_cima != 0: var b = _no(ch + "_braco", a.q, tela); b.semente = o.semente; b.modulate = o.modulate; b.visible = true; b.e = e; b.so = int(e.por_cima); b.position = o.position; b.scale = o.scale; b.t = o.t; b.vel = o.vel; b.fase = o.fase; b.z_index = 5; b.material.set_shader_parameter("c", o.position - Vector2(0, 129 * k)); b.material.set_shader_parameter("k", k); b.queue_redraw()
		o.material.set_shader_parameter("c", o.position - Vector2(0, (60 if o.bicho else 129) * k)); o.material.set_shader_parameter("k", k); o.queue_redraw()
		if o.get_parent() == tras: var d3 := maxf(-(Y * (ps + Vector3(0, .75, 0))).z, .1); dt = d3 if dt == 0.0 else minf(dt, d3)
		elif at.size() < 4: at.append(Vector4(ps.x, ps.y, ps.z, es)); az.append(Vector3(a.get("chao", ps.y), (.34 if not o.bicho else .30) * es * (1.0 + .5 * absf(sin(e.get("gira", 0.0)))), .15 * es))
	var na := at.size()
	while at.size() < 4: at.append(Vector4.ZERO); az.append(Vector3.ONE)
	mf.set_shader_parameter("na", na); mf.set_shader_parameter("at", at); mf.set_shader_parameter("atz", az); mf.set_shader_parameter("dt", dt)
	var z = _val(cq.get("zoom", [[0, [1, .5, .5]]]), s); mp.set_shader_parameter("z", Vector3(z[0], z[1], z[2])); var tr := Vector2.ZERO
	for k in d.get("treme", []): if s >= k[0] and s < k[0] + k[1]: var u: float = 1 - (s - k[0]) / k[1]; tr = Vector2(sin(s * 71), cos(s * 57)) * .010 * u * k[2]
	mp.set_shader_parameter("tr", tr); mp.set_shader_parameter("hr", hr[4])
func _pos(a: Dictionary, s: float) -> Vector3: var p = _val(a.pos, maxf(s, 0)); return Vector3(p[0], p[1], p[2])
