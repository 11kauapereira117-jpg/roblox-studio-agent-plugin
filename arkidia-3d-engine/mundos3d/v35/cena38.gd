# ================= AGUA VIVA. fx {nome:"agua38", nivel, cor, chuva 0..1, n (gotas de chuva), golpes:[[t do FILME, x, z, forca]], boias:[[move, meia largura, meio fundo, espuma]], respingos:[[t do FILME, x, z, forca]]}
# As ondas sao a mesma conta de boia38.py: o que boia no ep.py fica exatamente em cima da agua desenhada.
var ag38 := {}
var vp38: SubViewport
var ce38: Camera3D
var am38: Environment
var mm38: MultiMeshInstance3D
func alt38(x: float, z: float, t: float) -> float:
	var y := .020 * sin(x * 1.7 + t * 1.9) + .017 * sin(z * 2.1 - t * 2.3) + .011 * sin((x + z) * 3.3 + t * 3.1)
	for g in ag38.get("golpes", []):
		var s: float = t - g[0]; if s <= 0 or s > 4: continue
		var d := Vector2(x - g[1], z - g[2]).length(); var A: float = g[3]; var q := (d - 2.8 * s) / .55
		y += A * exp(-.7 * s) / sqrt(1 + 1.2 * d) * exp(-q * q) * cos(4.5 * (d - 2.8 * s)) * smoothstep(0, .12, s) - .9 * A * exp(-d * d / .30) * exp(-5 * s) * smoothstep(0, .05, s) + .8 * A * exp(-d * d / .10) * exp(-pow((s - .42) / .16, 2))
	return y
func fx_agua38(f: Dictionary, P: Dictionary, s: float, t: float) -> void:
	ag38 = f; var nv: float = f.get("nivel", .34)
	if not moldes.has("agua38"):
		var g := PlaneMesh.new(); g.size = Vector2(22, 26); g.subdivide_width = 150; g.subdivide_depth = 180; molde("agua38", g, "m22_agua38:" + f.get("cor", "2F6A8C"))
		var c := CylinderMesh.new(); c.top_radius = 1.0; c.bottom_radius = .62; c.height = 1; c.radial_segments = 56; c.rings = 10; c.cap_top = false; c.cap_bottom = false; var ar := c.get_mesh_arrays(); var V: PackedVector3Array = ar[0]; var U: PackedVector2Array = ar[4]
		for i in V.size(): V[i].y += .5; U[i].y = V[i].y; var k := 1 + .35 * V[i].y * V[i].y; V[i].x *= k; V[i].z *= k
		var bo := SphereMesh.new(); bo.radius = 1; bo.height = 2; bo.radial_segments = 10; bo.rings = 6; molde("gota38", bo, "m22_gota38"); material("m22_gota38").render_priority = 111
		ar[0] = V; ar[4] = U; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); molde("coroa38", am, "m22_coroa38")
	var o := ob("agua38", Vector3(0, nv, f.get("z", 1.0))); o.layers = 2; o.extra_cull_margin = 4; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for r in f.get("respingos", []): _respinga38(r, nv, t)
	for q in f.get("pinga", []):                                               # quem saiu da agua escorre: [quem, osso, [x,y,z], n]
		var x: Ator = gente[P.nome + q[0]]
		for i in int(q[3]):
			var u := fposmod(t * 1.5 + h(i, 5), 1.0); var c := floorf(t * 1.5 + h(i, 5)); var pg := x.ponto(q[1], v3(q[2]) + Vector3((h(i + c * 7, 1) - .5) * .34, 0, (h(i + c * 7, 2) - .5) * .34)); pg.y -= 2.2 * u * u
			if pg.y > nv:
				var gt := ob("gota38", pg); gt.scale = Vector3(.009, .018 + .03 * u, .009); gt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func _gotas38(p: Vector3, s: float, n: int, vel: float, e: float, sem: float, chao: float) -> void:      # gotas de verdade: claras na borda, transparentes no meio, esticadas na direcao em que voam
	if s < 0 or s > 1.6: return
	for i in n:
		var an := TAU * h(i, 1 + sem); var u := vel * (.40 + .75 * h(i, 2 + sem)); var d := Vector3(cos(an) * u * .55, u * .95, sin(an) * u * .55); var q := p + d * s + Vector3(0, -4.9 * s * s, 0)
		if q.y < chao: continue
		var ve := d + Vector3(0, -9.8 * s, 0); var tm := e * (.35 + 1.1 * h(i, 5) * h(i, 6)); var o := ob("gota38", q); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.basis = Basis(Quaternion(Vector3.UP, ve.normalized())) * Basis.from_scale(Vector3(tm * .55, tm * (.8 + ve.length() * .10), tm * .55))
# Molha qualquer material: faixa escura e brilhante ate um palmo acima da agua, salpico de cada golpe e gente/peca encharcada (molha 0..1). O codigo so e trocado nas cenas com agua; as outras continuam identicas.
var ja38 := {}
func _molha38(f: Dictionary, P: Dictionary, nv: float, t: float) -> void:
	var gg := ""
	for g in f.get("golpes", []): gg += "if (enx38<-.5 && agua_t>%.3f) hm = max(hm, smoothstep(%.3f,%.3f,length(w8-vec3(%.3f,%.3f,%.3f))+.5*nz)*.9*exp(-.10*(agua_t-%.3f))); " % [g[0] + .25, 1.0 + 1.6 * g[3], .5 + .8 * g[3], g[1], nv, g[2], g[0]]
	for n: String in mats.keys():
		var mt = mats[n]
		if not mt is ShaderMaterial or "38" in n and not ("madeira" in n or "corda" in n or "tijolo" in n or "metal" in n or "folha" in n or "vela" in n): continue
		if not ja38.has(n):
			var cd: String = mt.shader.code; ja38[n] = false
			if "agua_t" in cd: ja38[n] = true; mt.set_shader_parameter("agua_t", t); continue                                                     # cor diferente do mesmo material: o codigo ja foi trocado
			if "unshaded" in cd or not "ALBEDO" in cd or not "void fragment(){" in cd or "gota" in n or "vidro" in n or "agua" in n: continue
			var gf: float = .30 if "pele" in n or "rosto" in n else .55 if "cabelo" in n or "metal" in n or "plastico" in n else 1.0; var fi := cd.find("void fragment(){") + 16; var ch := 1
			while ch > 0 and fi < cd.length(): ch += 1 if cd[fi] == "{" else -1 if cd[fi] == "}" else 0; fi += 1
			fi -= 1                                                         # fim do fragment (alguns materiais tem luz propria depois)
			mt.shader.code = cd.substr(0, fi).replace("void fragment(){", "uniform float agua_t = -99.; instance uniform float enx38 = -1.; void fragment(){") + " { vec3 w8 = (INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz; float nz = .5+.5*sin(w8.x*21.+3.*sin(w8.z*17.+w8.y*9.))*sin(w8.y*25.+2.*sin(w8.x*13.)); float hm = smoothstep(%.3f,%.3f,w8.y-.13*nz); %s hm = max(hm, smoothstep(.0,.30,enx38*1.3-.30*nz)*step(.001,enx38)); float gz = pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),3.); ALBEDO *= mix(vec3(1.),vec3(.66,.70,.74),hm*%.2f); EMISSION = EMISSION*mix(1.,.82,hm*%.2f)+vec3(.62,.78,.90)*gz*.16*hm; ROUGHNESS = mix(ROUGHNESS,.44,hm); SPECULAR = mix(SPECULAR,.42,hm); } " % [nv + .16, nv + .02, gg, gf, gf] + cd.substr(fi)
			ja38[n] = true
		if ja38[n]: mt.set_shader_parameter("agua_t", t)
	for k in P.get("gente", {}):
		var v: float = curva(P.gente[k].get("molha", [[0, 0.0]]), t - P.t)[0]
		for o in gente[P.nome + k].raiz.find_children("*", "MeshInstance3D", true, false): o.set_instance_shader_parameter("enx38", v)
	for k in f.get("molha", {}):                                              # peca que se mexe: o molhado anda junto com ela
		var v: float = curva(f.molha[k], t)[0]
		for o in cid.get_children(): if o is MeshInstance3D and o.visible and o.position.distance_to(movidos[k].origin) < .001: o.set_instance_shader_parameter("enx38", v)
func _respinga38(r: Array, nv: float, t: float) -> void:
	var z: float = t - r[0]; var F: float = r[3]; if z < 0 or z > 1.8: return
	var p := Vector3(r[1], nv, r[2]); _gotas38(p, z, int(60 + 110 * F), 2.4 + 3.4 * F, .016 + .012 * F, r[1] * 3 + r[2], nv); _gotas38(p, z - .10, int(40 + 90 * F), 1.6 + 4.4 * F, .010 + .008 * F, r[1] + 40, nv)
	for i in 2:
		var a := z - i * .07; var vd := .62 + .30 * F - i * .12; if a < 0 or a > vd: continue
		var u := a / vd; var al := (1.05 - i * .35) * (.08 + 1.52 * F) * sin(PI * pow(u, .62)); var ra := (.10 + .70 * F) * (.75 + 1.25 * u) * (1 - i * .30); var k: MeshInstance3D = pega("oCOROA38", func(): var q := MeshInstance3D.new(); q.mesh = moldes["coroa38"].mesh; q.material_override = material("m22_coroa38").duplicate(); q.material_override.render_priority = 110; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; cid.add_child(q); return q)
		k.visible = true; k.position = p - Vector3(0, .05, 0); k.rotation.y = i * 1.3 + r[1]; k.scale = Vector3(ra, maxf(al, .01), ra); k.material_override.set_shader_parameter("gasto", smoothstep(.25, 1.0, u)); k.material_override.set_shader_parameter("sem", r[1] + i * .37)
func agua38(t: float) -> void:                                               # depois da camera pronta: reflexo, chuva e espuma em volta do que toca a agua
	var P := plano35(t); var f := {}
	for q in P.get("fx", []): if q.nome == "agua38": f = q
	if mm38: mm38.visible = false
	if f.is_empty():
		ag38 = {}; if vp38: vp38.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	var nv: float = f.get("nivel", .34); var m: ShaderMaterial = material("m22_agua38:" + f.get("cor", "2F6A8C")); var G := PackedVector4Array(); for g in f.get("golpes", []): G.append(Vector4(g[1], g[2], g[0], g[3]))
	var ng := G.size(); G.resize(6); m.set_shader_parameter("golpe", G); m.set_shader_parameter("n_golpe", ng); m.set_shader_parameter("tt", t); m.set_shader_parameter("chove", f.get("chuva", 1.0))
	_molha38(f, P, nv, t)
	var L := PackedVector4Array()
	for k in P.get("gente", {}):
		var x: Ator = gente[P.nome + k]
		for q in [["canelaE", Vector3(0, -.05, 0)], ["canelaD", Vector3(0, -.05, 0)], ["torso", Vector3(0, .05, 0)], ["farmE", Vector3(0, -.14, 0)], ["farmD", Vector3(0, -.14, 0)]]:
			var v := x.ponto(q[0], q[1]); var lim: float = .30 if q[0] == "torso" else .20
			if absf(v.y - nv) < lim and L.size() < 16: L.append(Vector4(v.x, v.z, .25 if q[0] == "torso" else .10, 1.0 - .5 * absf(v.y - nv) / lim))
	var np := L.size(); L.resize(16); m.set_shader_parameter("perto", L); m.set_shader_parameter("n_perto", np)
	var B1 := PackedVector4Array(); var B2 := PackedVector4Array()
	for b in f.get("boias", []):
		var c: Array = curva(P.move[b[0]].chaves, t - P.t); if c[1] > nv + .9: continue
		var g := deg_to_rad(c[3]); B1.append(Vector4(c[0], c[2], b[1], b[2])); B2.append(Vector4(cos(g), sin(g), b[3], 0))
	var nb := B1.size(); B1.resize(4); B2.resize(4); m.set_shader_parameter("bal", B1); m.set_shader_parameter("bal2", B2); m.set_shader_parameter("n_bal", nb)
	if f.get("espelho", true):
		var tam := Vector2i(get_viewport().get_visible_rect().size)
		if vp38 == null:
			vp38 = SubViewport.new(); vp38.msaa_3d = Viewport.MSAA_DISABLED; vp38.positional_shadow_atlas_size = 1024; add_child(vp38); ce38 = Camera3D.new(); vp38.add_child(ce38); quadro_lente.layers = 4; ce38.cull_mask = 0xFFFFF & ~6; ce38.current = true
			am38 = Environment.new(); ce38.environment = am38
			for n: String in mats:                                             # o que esta debaixo da agua nao aparece no reflexo
				var mt = mats[n]; if not mt is ShaderMaterial: continue
				var cd: String = mt.shader.code; if "varying vec3 w;" in cd and not n.begins_with("m22_agua38") and not "CAMERA_VISIBLE_LAYERS" in cd: mt.shader.code = cd.replace("void fragment(){", "void fragment(){ if ((CAMERA_VISIBLE_LAYERS & 2u) == 0u && w.y < %.3f) discard; " % (nv - .01))
		vp38.world_3d = get_viewport().find_world_3d(); vp38.size = tam * .5; vp38.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		am38.background_mode = amb.background_mode; am38.background_color = amb.background_color; am38.ambient_light_source = amb.ambient_light_source; am38.ambient_light_color = amb.ambient_light_color; am38.ambient_light_energy = amb.ambient_light_energy; am38.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		var T := cam.global_transform; var S := func(v: Vector3): return Vector3(v.x, -v.y, v.z)
		var b := T.basis.orthonormalized()
		ce38.global_transform = Transform3D(Basis(S.call(b.x), -S.call(b.y), S.call(b.z)), Vector3(T.origin.x, 2 * nv - T.origin.y, T.origin.z)); ce38.fov = cam.fov; ce38.keep_aspect = cam.keep_aspect; ce38.near = cam.near; ce38.far = cam.far
		m.set_shader_parameter("espelho", vp38.get_texture()); m.set_shader_parameter("tem", 1.0)
	else: m.set_shader_parameter("tem", 0.0)
	var n := int(f.get("n", 420)); if n <= 0: return
	if mm38 == null:
		mm38 = MultiMeshInstance3D.new(); var g := QuadMesh.new(); g.size = Vector2(1, 1); g.material = material("m22_chuva38"); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = g; mm.instance_count = 900; mm38.multimesh = mm; mm38.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mm38.extra_cull_margin = 60; mm38.layers = 4; add_child(mm38)
	mm38.visible = true; mm38.multimesh.visible_instance_count = n; var co := cam.global_position; var fr := -cam.global_basis.z; var gi := atan2(-fr.x, -fr.z); var ve: Vector2 = Vector2(f.get("vento", .10), 0)
	for i in n:                                                               # risco fino, em celulas presas ao mundo: a chuva nao anda junto com a camera
		var R := 5.0; var bx := (h(i, 11) * 2 * R); var bz := (h(i, 12) * 2 * R); var v := 8.0 + 3 * h(i, 13); var y := fposmod(h(i, 14) * 7 - t * v, 7.0); var c0 := co + Vector3(fr.x, 0, fr.z).normalized() * 4.4
		var x := c0.x - R + fposmod(bx - c0.x + R, 2 * R); var z := c0.z - R + fposmod(bz - c0.z + R, 2 * R); var e := .22 + .26 * h(i, 15)
		var pp := Vector3(x + ve.x * (7 - y), nv + y, z); if (pp - co).length() < 1.3: pp.y = -50
		mm38.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, gi) * Basis(Vector3(0, 0, 1), ve.x) * Basis.from_scale(Vector3(.0055, e, 1)), pp))
