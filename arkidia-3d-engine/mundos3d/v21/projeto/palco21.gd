extends "res://palco20.gd"
# V2.1: a mesma imagem da V2.0, mais barata. Lente com a mesma conta (sem seno nem matriz; amostras conforme o tamanho do borrao) e um ruido so para todos os materiais.
const LENTE21 := [
	["{ vec4 v = ip*vec4(vec3(u, texture(prof,u).r)*2.-1., 1.); return min(-v.z/v.w, 600.); }", "{ return min(-ip[3].z/(ip[2].w*(texture(prof,u).r*2.-1.)+ip[3].w), 600.); }"],
	["for (int i=1;i<41;i++){ float a = float(i)*2.39996+an; vec2 q = u + vec2(cos(a)*VIEWPORT_SIZE.y/VIEWPORT_SIZE.x, sin(a))*sqrt(float(i)/40.)*r;", "int nm = int(clamp(r*VIEWPORT_SIZE.y*2.7+4., 12., 40.)); float im = 1./float(nm); vec2 gd = vec2(cos(an), sin(an)); vec2 er = vec2(VIEWPORT_SIZE.y/VIEWPORT_SIZE.x, 1.)*r; for (int i=1;i<=nm;i++){ gd = vec2(gd.x*-.7373658-gd.y*.6754930, gd.x*.6754930+gd.y*-.7373658); vec2 q = u + gd*er*sqrt(float(i)*im);"]]   # r em pontos da tela: borrao pequeno pede menos amostras; o grande segue com 40
var ruido21: ImageTexture
var lente_v: Shader
var lente_n: Shader

func shader(cod: String, par := {}) -> ShaderMaterial:
	if ruido21 == null:
		var f := FastNoiseLite.new(); f.frequency = .02; f.fractal_octaves = 4; var im := f.get_seamless_image(256, 256); im.generate_mipmaps(); ruido21 = ImageTexture.create_from_image(im)
	var s := Shader.new(); s.code = cod; var m := ShaderMaterial.new(); m.shader = s; m.set_shader_parameter("ruido", ruido21)
	for k in par: m.set_shader_parameter(k, par[k])
	return m
func iniciar(libs: Array) -> void:
	super.iniciar(libs)
	lente_v = lente.shader.duplicate(); var c := lente.shader.code
	for q in LENTE21:
		if not q[0] in c: print("SCRIPT ERROR: lente da V2.1 nao encaixou: ", q[0].left(30)); return
		c = c.replace(q[0], q[1])
	lente.shader.code = c; lente_n = lente.shader
