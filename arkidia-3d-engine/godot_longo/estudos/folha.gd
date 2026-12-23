extends Node2D
var tela: SubViewport
# Folha de comparacao: corpo inteiro + cinco expressoes de cada proposta.
const W := 800.0; const H := 1640.0
var fonte: Font; var B; var R
func grad(r: Rect2, a: Color, b: Color) -> void: draw_polygon(PackedVector2Array([r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)]), PackedColorArray([a, a, b, b]))
func mancha(o: Vector2, r: Vector2, c: Color, n := 48) -> void:
	for i in n:
		var q := PackedVector2Array(); var k := 1.0 - float(i) / n
		for j in 48: q.append(o + Vector2(cos(TAU * j / 48) * r.x, sin(TAU * j / 48) * r.y) * k)
		draw_colored_polygon(q, Color(c, c.a / n))
func gente(f, p, c, o: Vector2, z: float, so: bool) -> void:
	var g = load("res://pessoa.gd").new(); g.ficha = f; g.p = p; g.c = c; g.so_cabeca = so; g.position = o; g.scale = Vector2(z, z); add_child(g)
func cara(n) -> Dictionary: var r = R.base.duplicate(true); r.merge(R[n], true); return r
func _ready() -> void:
	if not (get_parent() is SubViewport):                            # desenha no dobro e reduz: contorno liso
		tela = SubViewport.new(); tela.size = Vector2i(4800, 3280); tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(tela)
		var n = Node2D.new(); n.set_script(get_script()); n.scale = Vector2(2, 2); tela.add_child(n)
		for i in 8: await get_tree().process_frame
		var im := tela.get_texture().get_image(); im.resize(2400, 1640, Image.INTERPOLATE_LANCZOS); im.save_png("res://folha.png"); get_tree().quit(); return
	fonte = load("res://f.ttf"); B = JSON.parse_string(FileAccess.get_file_as_string("res://propostas.json")); R = JSON.parse_string(FileAccess.get_file_as_string("res://rostos2.json")); var x := 0.0
	for k in B:
		var f = B[k]; gente(f, f.pose, cara(f.cara), Vector2(x + 400, 975), 2.12, false); var i := 0
		for n in ["surpresa", "medo", "raiva", "felicidade", "ironia"]:
			gente(f, {"vira": [0.0, -.35, .2, 0.0, .35][i], "cabeca": [0.0, .06, -.04, -.05, .06][i]}, cara(n), Vector2(x + ([140, 400, 660, 270, 530][i]), 1255 if i < 3 else 1552), 1.62, true); i += 1
		x += W
	queue_redraw()
func _draw() -> void:
	if B == null: return
	var x := 0.0
	for k in B:
		var f = B[k]; var a := Color(f.fundo[0]); var b := Color(f.fundo[1])
		grad(Rect2(x, 0, W, 860), a.darkened(.30), a); grad(Rect2(x, 860, W, 200), b.darkened(.06), b.darkened(.22)); draw_rect(Rect2(x, 846, W, 16), a.lightened(.22))
		mancha(Vector2(x + 330, 520), Vector2(390, 420), Color(1, .92, .74, .34)); mancha(Vector2(x + 445, 978), Vector2(250, 40), Color(.14, .08, .2, .55)); mancha(Vector2(x + 402, 976), Vector2(95, 15), Color(.10, .05, .16, .8))
		draw_rect(Rect2(x, 1050, W, H - 1050), Color("e9e1d4") if k != "B" else Color("e2d9ca"))
		draw_string(fonte, Vector2(x, 92), "%s · %s" % [k, f.nome], HORIZONTAL_ALIGNMENT_CENTER, W, 64, Color("fbf4ea")); draw_string(fonte, Vector2(x, 146), f.ideia, HORIZONTAL_ALIGNMENT_CENTER, W, 33, Color("fbf4ea"))
		var i := 0
		for n in ["surpresa", "medo", "raiva", "felicidade", "ironia"]:
			draw_string(fonte, Vector2(x + [140, 400, 660, 270, 530][i] - 130, 1310 if i < 3 else 1607), n, HORIZONTAL_ALIGNMENT_CENTER, 260, 30, Color("4a3d52")); i += 1
		if x > 0: draw_rect(Rect2(x - 3, 0, 6, H), Color("fbf4ea"))
		x += W
