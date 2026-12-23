extends "res://estudos/sofa.gd"
# A sala oficial dentro de uma viewport propria: mirar() escolhe a camera e modo() escolhe a foto (0 com sol, 1 sem sol, 2 mapa da sombra da dupla).
var astro: DirectionalLight3D; var qf: MeshInstance3D; var qu: MeshInstance3D
func _ready() -> void:
	g.seed = 12; ver(Vector3(.1, 1, 3), Vector3.ZERO, 38); _sala(); _foco()
	for n in get_children():
		if n is DirectionalLight3D: astro = n
		if n is MeshInstance3D and n.extra_cull_margin == 100: qf = n
	for q2 in [[.20, .434, .20, .62, .30, .8], [-.42, .434, .22, .44, .22, .8], [.05, .434, .16, 1.2, .42, .45], [.40, .014, .58, .26, .14, .85], [.01, .014, .58, .26, .14, .85], [.2, .012, .55, .9, .4, .5]]: mancha(Vector3(q2[0], q2[1], q2[2]), Vector2(q2[3], q2[4]), q2[5])
	var q := QuadMesh.new(); q.size = Vector2(2, 2); var sh := Shader.new(); var b := astro.basis.z
	sh.code = "shader_type spatial; render_mode unshaded, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled; uniform sampler2D z: hint_depth_texture, filter_nearest; uniform vec3 l; void vertex(){POSITION=vec4(VERTEX.xy,1.,1.);} vec2 cod(float x){x=clamp(x,0.,.9999)*255.;return vec2(floor(x)/255.,fract(x));} vec3 inv(vec3 c){return mix(pow((c+.055)/1.055,vec3(2.4)),c/12.92,lessThan(c,vec3(.04045)));} void fragment(){vec4 w=INV_PROJECTION_MATRIX*vec4(vec3(SCREEN_UV,texture(z,SCREEN_UV).r)*2.-1.,1.);vec3 p=(INV_VIEW_MATRIX*vec4(w.xyz/w.w,1.)).xyz;float k=(.5-p.z)/l.z;vec2 u=vec2(9.);if(k>.02){vec3 h=p+l*k;u=vec2((h.x-.20)/.0049+55.,-(h.y-.50)/.0049+75.)/440.+.5;}u=clamp((u+.25)/1.5,0.,.9999)*255.;vec2 h=floor(u);vec2 b=floor(fract(u)*16.);ALBEDO=inv(vec3(h/255.,(b.x*16.+b.y)/255.));ALPHA=1.;}"
	var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("l", b); m.render_priority = 100; qu = peca(q, Vector3(0, .8, 0), m); qu.extra_cull_margin = 101; qu.cast_shadow = 0; qu.visible = false
func mirar(p: Vector3, a: Vector3, fv: float) -> void:
	cam.look_at_from_position(p, a); cam.fov = fv; qf.material_override.set_shader_parameter("ini", p.distance_to(a) + .95)
func modo(x: int) -> void: astro.light_energy = .92 if x == 0 else 0.0001; qu.visible = x == 2; qf.visible = x < 2
