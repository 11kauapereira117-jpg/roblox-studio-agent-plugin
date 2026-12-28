# ================= TEMPESTADE. fx {nome:"tempestade39", raios:[[t do FILME, [x,y,z] de cima, [x,y,z] de baixo, semente, forca, largura (so em raio pequeno: .10 a .3)]], quedas:[[x, z, largura]] = gotas no pe das cascatas, mar:[[x,z],...] (mais agua em volta), nivel}. Colocar DEPOIS do agua38
var te39 := {}
var fi39: Array[MeshInstance3D] = []
var om39: OmniLight3D
var ceu39 := false
func fx_tempestade39(f: Dictionary, _P: Dictionary, _s: float, _t: float) -> void:
	te39 = f
	_pes39(f, _t)
	for q in f.get("mar", []): var o := ob("agua38", Vector3(q[0], f.get("nivel", .6), q[1])); o.layers = 2; o.extra_cull_margin = 4; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func _pes39(f: Dictionary, t: float) -> void:                                # pe da cascata: gota que quica e nevoa baixa, sem parar. quedas:[[x, z, largura]]
	var nv: float = f.get("nivel", .6); var n := 0
	for q in f.get("quedas", []):
		for i in 5:
			var ci := t * 2.6 + i / 5.0 + n * .37; var u := fposmod(ci, 1.0); var c := floorf(ci); var p := Vector3(q[0] + (h(i * 7 + c, 1 + n) - .5) * q[2], nv + .02, q[1] + (h(i * 7 + c, 2 + n) - .5) * q[2] * (.9 if absf(q[0]) < 2 else .3)); _gotas38(p, u / 2.6, 9, 1.5 + 1.2 * h(i + c, 3), .010, c + i * 3 + n * 11, nv)
		n += 1
func clarao39(s: float) -> float:                                            # bate, apaga um instante, bate de novo mais fraco e morre
	if s < 0 or s > 1.1: return 0.0
	return exp(-s * 13) + .75 * exp(-pow((s - .16) / .045, 2)) + .30 * exp(-pow((s - .34) / .10, 2))
func tempestade39(t: float) -> void:
	for o in fi39: o.visible = false
	if om39: om39.visible = false
	var P := plano35(t); var tem := false
	for q in P.get("fx", []): if q.nome == "tempestade39": tem = true
	if tem: nuvens.visible = false; ceu39 = true
	elif ceu39: nuvens.visible = true; ceu39 = false
	var C4 := PackedVector4Array(); C4.resize(4); var soma := 0.0
	if tem:
		var i := 0
		for r in te39.get("raios", []):
			var s: float = t - r[0]; var k: float = clarao39(s) * (r[4] if r.size() > 4 else 1.0); if k < .004: continue
			var a := v3(r[1]); var b := v3(r[2]); if i < 4: C4[i] = Vector4(a.x, a.y, a.z, k)
			soma += k
			if s < .24:
				while fi39.size() <= i: var n := MeshInstance3D.new(); n.mesh = ImmediateMesh.new(); n.material_override = material("m22_raio39"); n.material_override.render_priority = 112; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 60; add_child(n); fi39.append(n)
				fi39[i].visible = true; _raio39(fi39[i].mesh, a, b, int(r[3]), clampf(k, .25, 1.0) * (r[5] if r.size() > 5 else 1.0))
			if om39 == null: om39 = OmniLight3D.new(); om39.omni_attenuation = .9; om39.shadow_enabled = false; om39.light_color = Color("BFD2FF"); add_child(om39)
			om39.visible = true; om39.position = b.lerp(a, .25); om39.omni_range = 26 if r.size() < 6 else 7; om39.light_energy = 7.0 * k * (1.0 if r.size() < 6 else .45); i += 1
		soma = minf(soma, 1.3); amb.ambient_light_energy *= 1 + .9 * soma; recorte.light_energy *= 1 + 1.6 * soma; frente.light_energy *= 1 + .5 * soma
	if mats.has("m22_nuvem39"): mats["m22_nuvem39"].set_shader_parameter("clar", C4); mats["m22_nuvem39"].set_shader_parameter("tt", t)
	for n39 in ["m22_nuvinha39", "m22_chuvinha39"]:
		if mats.has(n39): mats[n39].set_shader_parameter("tt", t)
	if mats.has("m22_nuvinha39"): mats["m22_nuvinha39"].set_shader_parameter("clar", C4)
	if mats.has("m22_queda39"): mats["m22_queda39"].set_shader_parameter("tt", t); mats["m22_queda39"].render_priority = 108      # depois da lente, senao ela apaga
func _raio39(im: ImmediateMesh, a: Vector3, b: Vector3, sem: int, k: float) -> void:
	im.clear_surfaces(); im.surface_begin(Mesh.PRIMITIVE_TRIANGLES); var P := _zigue39(a, b, 18, sem, .085); _fita39(im, P, .85 * k)
	for g in 5:
		var i := 3 + g * 3; var p: Vector3 = P[i]; var L := a.distance_to(b) * (.14 + .16 * h(sem + g, 3)); var d := (b - a).normalized() + Vector3((1 if g % 2 else -1) * (.7 + .5 * h(sem + g, 4)), .1, (h(sem + g, 5) - .5) * .6); _fita39(im, _zigue39(p, p + d.normalized() * L, 7, sem + 20 + g, .12), .36 * k)
	im.surface_end()
func _zigue39(a: Vector3, b: Vector3, n: int, sem: int, q: float) -> Array[Vector3]:
	var R: Array[Vector3] = []; var L := a.distance_to(b)
	for i in n + 1:
		var u := i / float(n); var e := q * L * sin(PI * clampf(u * .9 + .08, 0, 1)) * .55; R.append(a.lerp(b, u) + Vector3((h(sem * 31 + i, 1) - .5) * 2 * e, (h(sem * 31 + i, 2) - .5) * e * .5, (h(sem * 31 + i, 6) - .5) * e))
	return R
func _fita39(im: ImmediateMesh, P: Array[Vector3], larg: float) -> void:
	var co := cam.global_position
	for i in range(1, P.size()):
		var w0 := larg * (1 - .75 * (i - 1) / P.size()); var w1 := larg * (1 - .75 * i / P.size()); var d := (P[i] - P[i - 1]).normalized(); var la := d.cross((co - P[i]).normalized()).normalized(); var q := [P[i - 1] + la * w0, P[i - 1] - la * w0, P[i] - la * w1, P[i] + la * w1]; var U := [0.0, 1.0, 1.0, 0.0]
		for j in [0, 1, 2, 0, 2, 3]: im.surface_set_uv(Vector2(U[j], .5)); im.surface_add_vertex(q[j])
