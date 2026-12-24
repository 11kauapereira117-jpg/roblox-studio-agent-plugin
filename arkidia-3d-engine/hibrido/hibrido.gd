extends "res://principal.gd"
# Bonecos 2D (hibrido/bonecos.py) dentro do cenario 3D: recebem parte da luz, fazem sombra e tem sombra de contato no chao.
var bon: Dictionary
var dados: PackedByteArray
var corpo := MeshInstance3D.new()
var vulto := MeshInstance3D.new()
var manchas: Array[MeshInstance3D] = []
var mat_b := ShaderMaterial.new()


func _ready() -> void:
	super()
	bon = JSON.parse_string(FileAccess.get_file_as_string(a.cena + "/bonecos.json"))
	dados = FileAccess.get_file_as_bytes(a.cena + "/bonecos.bin")
	var s := Shader.new()
	s.code = """shader_type spatial;
render_mode cull_disabled, specular_disabled, diffuse_lambert_wrap, ambient_light_disabled;
uniform float luz = .45; uniform float propria = .55; uniform vec3 tom = vec3(1.0);
void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	NORMAL = normalize(vec3(0.0, .15, 1.0));
	ALBEDO = c * luz;
	EMISSION = c * tom * propria + c * COLOR.a * 1.6;
	ROUGHNESS = 1.0;
}"""
	mat_b.shader = s
	for m in [corpo, vulto]:
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.material_override = mat_b
		add_child(m)
	corpo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vulto.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var sm := Shader.new()
	sm.code = """shader_type spatial;
render_mode unshaded, blend_mix, shadows_disabled, depth_draw_never;
uniform float f = .5;
void fragment() { float r = length(UV * 2.0 - 1.0); ALBEDO = vec3(.03, .015, .04); ALPHA = f * pow(clamp(1.0 - r, 0.0, 1.0), .8); }"""
	for k in 14:
		var q := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(1, 1)
		q.mesh = pm
		var mm := ShaderMaterial.new()
		mm.shader = sm
		q.material_override = mm
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(q)
		manchas.append(q)
	mostrar(ordem[0])


func malha_de(o: Array) -> ArrayMesh:
	var n := int(o[1])
	var m := ArrayMesh.new()
	if n == 0:
		return m
	var v := []
	v.resize(Mesh.ARRAY_MAX)
	v[Mesh.ARRAY_VERTEX] = dados.slice(int(o[0]), int(o[0]) + n * 12).to_vector3_array()
	v[Mesh.ARRAY_COLOR] = dados.slice(int(o[0]) + n * 12, int(o[0]) + n * 28).to_color_array()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, v)
	return m


func mostrar(f: int) -> void:
	super(f)
	if bon.is_empty():
		return
	var q: Dictionary = bon.quadros[f - int(d.quadros[0].f)]
	corpo.mesh = malha_de(q.corpo)
	vulto.mesh = malha_de(q.vulto)
	mat_b.set_shader_parameter("luz", float(q.luz))
	mat_b.set_shader_parameter("propria", float(q.propria))
	mat_b.set_shader_parameter("tom", Vector3(q.tom[0], q.tom[1], q.tom[2]))
	for k in manchas.size():
		manchas[k].visible = k < q.manchas.size()
		if manchas[k].visible:
			var p: Array = q.manchas[k]                               # x, y, z, largura, forca
			manchas[k].position = Vector3(p[0], p[1], p[2])
			manchas[k].scale = Vector3(p[3], 1, p[3] * .42)
			manchas[k].material_override.set_shader_parameter("f", float(p[4]))
