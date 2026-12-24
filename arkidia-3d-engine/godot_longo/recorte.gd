extends Node
# RECORTES: personagens e objetos oficiais em PNG transparente, em qualquer tamanho (thumbnail, perfil, banner). Entrada: --lista X.json --saida PASTA
func _ready() -> void:
	var A := {}; var v = OS.get_cmdline_user_args(); for i in range(0, v.size() - 1, 2): A[v[i].trim_prefix("--")] = v[i + 1]
	var H: Dictionary = load("res://historia.gd").get_script_constant_map()
	for r in JSON.parse_string(FileAccess.get_file_as_string(A.lista)):
		var tam := Vector2i(int(r.get("w", 1200)), int(r.get("h", 1200))); var tela := SubViewport.new(); tela.size = tam; tela.transparent_bg = true; tela.msaa_2d = Viewport.MSAA_4X; tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(tela)
		var n = load("res://elenco.gd").new(); n.fig = n.F0.duplicate(); n.fig.merge(H.FIG.get(r.q, {}), true); var k: float = r.get("k", 3.0); var obj: bool = r.q == "obj"
		var s := Shader.new(); s.code = (H.OBJ if obj else H.LUZ).replace("vec2(1920.,1080.)", "vec2(%d.,%d.)" % [tam.x, tam.y]); var m := ShaderMaterial.new(); m.shader = s; n.material = m
		n.t = r.get("t", 1.0); n.semente = r.get("semente", 1.0); n.position = Vector2(r.get("x", tam.x / 2.0), r.get("y", tam.y - 40.0)); n.scale = Vector2(k * r.get("vira", 1.0), k); m.set_shader_parameter("k", k)
		if obj:
			n.obj = r.o; var o: Dictionary = n.O0.duplicate(); o.merge(r.get("e", {}), true); n.o = o; n.par = r.get("par", {}); m.set_shader_parameter("c", n.position); m.set_shader_parameter("larg", 5000.0)
		else:
			var e: Dictionary = n.E0.duplicate(true); e.merge(r.get("e", {}), true); for z in ["alvo_e", "alvo_d"]: if e[z] is Array: e[z] = Vector2(e[z][0], e[z][1])
			n.e = e; n.so = int(r.get("so", 0)); m.set_shader_parameter("c", n.position - Vector2(0, 129 * k))
		tela.add_child(n); n.queue_redraw()
		for i in 3: await RenderingServer.frame_post_draw
		var im := tela.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); im.save_png(A.saida + "/" + r.arq + ".png"); tela.queue_free()
	get_tree().quit()
