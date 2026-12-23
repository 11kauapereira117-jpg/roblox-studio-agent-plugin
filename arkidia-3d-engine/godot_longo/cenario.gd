extends Node3D
# Ambientes 3D simples, luz suave. Cada ambiente e uma funcao; a mobilia e reaproveitada entre eles.
var folha: Texture2D
func mat(c: Color, luz := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = .95; m.metallic_specular = .15
	if luz > 0: m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = luz
	return m
func peca(me: Mesh, o: Vector3, m: Material, r := Vector3.ZERO) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = me; n.material_override = m; n.position = o; n.rotation = r; add_child(n); return n
func caixa(o: Vector3, s: Vector3, c, r := Vector3.ZERO, luz := 0.0) -> MeshInstance3D:
	var b := BoxMesh.new(); b.size = s; return peca(b, o, mat(Color(c), luz), r)
func tubo(o: Vector3, r1: float, r2: float, h: float, c, r := Vector3.ZERO, luz := 0.0) -> MeshInstance3D:
	var b := CylinderMesh.new(); b.top_radius = r1; b.bottom_radius = r2; b.height = h; b.radial_segments = 24; return peca(b, o, mat(Color(c), luz), r)
func bola(o: Vector3, r: float, c, luz := 0.0, e := Vector3.ONE) -> MeshInstance3D:
	var b := SphereMesh.new(); b.radius = r; b.height = r * 2; b.radial_segments = 20; b.rings = 10
	var n := peca(b, o, mat(Color(c), luz)); n.scale = e; return n
func degrade(cs: Array) -> StandardMaterial3D:
	var g := Gradient.new(); g.offsets = PackedFloat32Array(cs.map(func(x): return x[0])); g.colors = PackedColorArray(cs.map(func(x): return Color(x[1])))
	var t := GradientTexture2D.new(); t.gradient = g; t.fill_from = Vector2(0, 0); t.fill_to = Vector2(0, 1); t.width = 8; t.height = 256
	var m := StandardMaterial3D.new(); m.albedo_texture = t; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; return m
func lampada(o: Vector3, c, e: float, a: float, sombra := false) -> void:
	var l := OmniLight3D.new(); l.position = o; l.light_color = Color(c); l.light_energy = e; l.omni_range = a; l.shadow_enabled = sombra; l.shadow_blur = 2.0; l.omni_attenuation = 1.2; add_child(l)
func ambiente(c, e: float) -> void:
	var w := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("181430")
	v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_color = Color(c); v.ambient_light_energy = e; w.environment = v; add_child(w)

func livros(o: Vector3, larg: float, sem: int) -> void:
	var g := RandomNumberGenerator.new(); g.seed = sem; var x := -larg / 2; var cs := ["f25f4c", "ffc93c", "3fb8af", "f4e9d8", "7a5cc9", "ff8fb8", "4a7fe0"]
	while x < larg / 2 - .05:
		var w := g.randf_range(.03, .055); var h := g.randf_range(.17, .25)
		caixa(o + Vector3(x + w / 2, h / 2, 0), Vector3(w * .92, h, .16), cs[g.randi() % 7], Vector3(0, 0, .12 if g.randf() < .12 else 0.0)); x += w
func quadro(o: Vector3, s: Vector2, fundo, ry := 0.0) -> void:
	var b := Basis(Vector3.UP, ry)
	caixa(o, Vector3(s.x + .06, s.y + .06, .03), "f4e9d8", Vector3(0, ry, 0)); caixa(o + b * Vector3(0, 0, .012), Vector3(s.x, s.y, .03), fundo, Vector3(0, ry, 0))
func mesa(o: Vector3, s: Vector3, c) -> void:
	caixa(o + Vector3(0, s.y - .025, 0), Vector3(s.x, .05, s.z), c)
	caixa(o + Vector3(0, s.y - .09, 0), Vector3(s.x - .08, .09, s.z - .08), Color(c).darkened(.18))
	for x in [-1, 1]:
		for z in [-1, 1]: tubo(o + Vector3(x * (s.x / 2 - .07), s.y / 2 - .02, z * (s.z / 2 - .07)), .028, .02, s.y - .05, Color(c).darkened(.25))
func planta(o: Vector3, k := 1.0) -> void:
	tubo(o + Vector3(0, .1, 0) * k, .11 * k, .08 * k, .2 * k, "e8734f")
	for i in 11: bola(o + Vector3(cos(i * 2.4) * .10, .30 + .035 * (i % 5), sin(i * 2.4) * .10) * k, .06 * k, ["3f9d6b", "56b87d", "2f7f5a"][i % 3], 0, Vector3(1, 2.3, .55))

func montar(nome: String) -> void: call(nome)
func quarto() -> void:                                          # quarto do protagonista, fim de tarde
	ambiente("9a96cf", .46)
	for i in 14: caixa(Vector3(-2.6 + i * .4, -.03, 0), Vector3(.385, .06, 5.2), ["b9764a", "ad6c43", "c28052"][i % 3])
	var par := "52639f"
	caixa(Vector3(0, 1.4, -2.05), Vector3(5.6, 2.9, .1), par); caixa(Vector3(-2.45, 1.4, 0), Vector3(.1, 2.9, 5), Color(par).darkened(.1)); caixa(Vector3(2.75, 1.4, 0), Vector3(.1, 2.9, 5), Color(par).darkened(.06))
	caixa(Vector3(0, .32, -1.98), Vector3(5.6, .64, .05), "7b89bd"); caixa(Vector3(0, .66, -1.96), Vector3(5.6, .05, .08), "f4e9d8"); caixa(Vector3(0, .06, -1.95), Vector3(5.6, .12, .06), "f4e9d8")
	caixa(Vector3(-2.38, .32, 0), Vector3(.05, .64, 5), "7b89bd"); caixa(Vector3(-2.36, .66, 0), Vector3(.08, .05, 5), "f4e9d8"); caixa(Vector3(-2.35, .06, 0), Vector3(.06, .12, 5), "f4e9d8")
	tubo(Vector3(0, .012, .2), 1.35, 1.35, .024, "f25f4c"); tubo(Vector3(0, .016, .2), 1.12, 1.12, .026, "ffd9a0"); tubo(Vector3(0, .02, .2), .8, .8, .028, "f25f4c")
	# janela com por do sol
	var jx := -.95
	var ceu := QuadMesh.new(); ceu.size = Vector2(1.0, 1.0); peca(ceu, Vector3(jx, 1.42, -1.985), degrade([[0.0, "4b3f9e"], [.45, "ff8f7a"], [.75, "ffd27a"], [1.0, "ffb066"]]))
	for i in 6: caixa(Vector3(jx - .42 + i * .17, 1.0 + .03 * (i * 7 % 4), -1.975), Vector3(.13, .24 + .07 * (i * 5 % 3), .01), "4a3a80")
	for x in [-.52, 0, .52]: caixa(Vector3(jx + x, 1.42, -1.95), Vector3(.05, 1.08, .07), "f4e9d8")
	for y in [.88, 1.45, 1.95]: caixa(Vector3(jx, y, -1.95), Vector3(1.1, .05, .08), "f4e9d8")
	for s in [-1, 1]:
		for i in 5: tubo(Vector3(jx + s * (.56 + i * .05), 1.38, -1.88), .035, .045, 1.35, ["ffb84d", "f2a33a"][i % 2])
	tubo(Vector3(jx, 2.07, -1.88), .018, .018, 1.8, "7a4a2c", Vector3(0, 0, PI / 2))
	# estante
	caixa(Vector3(1.35, .95, -1.93), Vector3(1.2, 1.9, .04), "7a4a2c")
	for x in [.75, 1.95]: caixa(Vector3(x, .95, -1.8), Vector3(.05, 1.9, .3), "9a6138")
	for k in 5: caixa(Vector3(1.35, .03 + k * .465, -1.8), Vector3(1.2, .045, .3), "9a6138")
	livros(Vector3(1.2, .52, -1.8), .75, 3); livros(Vector3(1.5, .985, -1.8), .72, 8); livros(Vector3(1.2, 1.45, -1.8), .6, 5)
	bola(Vector3(1.05, 1.13, -1.78), .11, "4a9fe0"); planta(Vector3(1.75, 1.45, -1.8), .75); caixa(Vector3(1.78, .62, -1.8), Vector3(.2, .2, .2), "ffc93c", Vector3(0, .3, 0)); bola(Vector3(1.5, 2.0, -1.8), .1, "f25f4c")
	# cama
	caixa(Vector3(-1.75, .22, -1.15), Vector3(1.1, .3, 1.6), "9a6138"); caixa(Vector3(-1.75, .42, -1.15), Vector3(1.04, .16, 1.54), "f4e9d8"); caixa(Vector3(-1.75, .47, -.85), Vector3(1.1, .14, 1.0), "3fb8af"); caixa(Vector3(-1.75, .55, -1.72), Vector3(.7, .16, .32), "ffffff", Vector3(-.3, 0, 0))
	# parede: desenhos presos e luzinhas
	for i in 6: quadro(Vector3(.02 + (i % 3) * .24, 1.32 + (i / 3) * .3, -1.985), Vector2(.15, .2), ["ffd9a0", "ff8fb8", "9fe0d8", "fff4e6", "ffc93c", "b7a5ff"][i])
	for i in 15: bola(Vector3(-2.2 + i * .33, 2.33 - .11 * sin(PI * fmod(i, 5) / 4.0), -1.9), .028, ["ffd27a", "ff9f8a", "9fe0ff"][i % 3], 2.2)
	quadro(Vector3(-2.385, 1.5, -.35), Vector2(.7, .5), "3fb8af", PI / 2); quadro(Vector3(-2.385, 1.45, .55), Vector2(.42, .55), "ffc93c", PI / 2)
	bola(Vector3(-2.36, 1.52, -.35), .14, "ffd9a0", 0, Vector3(.1, 1, 1)); caixa(Vector3(-2.2, .45, 1.5), Vector3(.4, .9, .7), "9a6138"); planta(Vector3(-2.15, .9, 1.45), 1.2)
	# mesa de desenho
	mesa(Vector3(0, 0, .45), Vector3(1.6, .56, .72), "d8925a")
	tubo(Vector3(-.66, .575, .25), .1, .11, .03, "f25f4c"); tubo(Vector3(-.66, .73, .25), .014, .014, .3, "f4e9d8", Vector3(0, 0, -.12)); tubo(Vector3(-.61, .90, .27), .05, .12, .13, "f25f4c", Vector3(.15, 0, .35)); bola(Vector3(-.595, .84, .28), .05, "fff0b8", 3.0)
	tubo(Vector3(.66, .62, .24), .05, .045, .12, "3fb8af")
	for i in 5: tubo(Vector3(.66 + .02 * cos(i * 1.3), .71, .24 + .02 * sin(i * 1.3)), .008, .008, .15, ["ffc93c", "f25f4c", "7a5cc9", "ff8fb8", "4a7fe0"][i], Vector3(.15 * sin(i * 1.3), 0, -.15 * cos(i * 1.3)))
	caixa(Vector3(-.60, .575, .56), Vector3(.24, .03, .17), "7a5cc9", Vector3(0, .3, 0)); caixa(Vector3(-.60, .602, .56), Vector3(.2, .025, .15), "ffc93c", Vector3(0, .1, 0))
	caixa(Vector3(0, .566, .33), Vector3(.47, .012, .33), "4a3a80")
	var pg := PlaneMesh.new(); pg.size = Vector2(.44, .30); var m := StandardMaterial3D.new(); m.albedo_texture = folha; m.roughness = 1; m.emission_enabled = true; m.emission_texture = folha; m.emission_energy_multiplier = .08
	peca(pg, Vector3(0, .575, .33), m)
	# cadeira
	tubo(Vector3(0, .36, -.14), .2, .2, .05, "ffc93c"); tubo(Vector3(0, .17, -.14), .03, .03, .34, "4a3a80"); tubo(Vector3(0, .02, -.14), .19, .2, .03, "4a3a80")
	var s := DirectionalLight3D.new(); s.rotation = Vector3(-.75, .55, 0); s.light_color = Color("ffe0b8"); s.light_energy = .5; s.shadow_enabled = true; s.shadow_blur = 2.5; s.directional_shadow_max_distance = 8; add_child(s)
	lampada(Vector3(-.45, .95, .45), "ffc070", .28, 1.6, false); lampada(Vector3(-.95, 1.5, -1.5), "ff9a70", .5, 2.2); lampada(Vector3(1.6, 2.1, .4), "8fa0ff", .3, 3.5)
