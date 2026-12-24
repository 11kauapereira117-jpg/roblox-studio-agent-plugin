extends "res://palco12.gd"
# V1.3: luz quente e baixa com preenchimento lilas (principio da referencia). Chamar luz_quente() em pose(), depois de cena().
func luz_quente(giro := -9.0, altura := 38.0, forca := 1.0) -> void:
	sol.rotation_degrees = Vector3(-altura, giro, 0); sol.light_color = Color("FFD6A6"); sol.light_energy = 1.12 * forca; sol.shadow_blur = 1.8; sol.shadow_opacity = .80
	amb.ambient_light_color = Color("B4A6DC"); amb.ambient_light_energy = .56; amb.tonemap_exposure = 1.36; amb.adjustment_saturation = 1.20; amb.adjustment_contrast = 1.04
	amb.background_color = Color("F0C8A8"); amb.fog_light_color = Color("EBC3B0"); ceu12.set_shader_parameter("alto", _v(Color("8C9CD2"))); ceu12.set_shader_parameter("baixo", _v(Color("F6CFA6")))
	contra.light_color = Color("A9A0FF"); contra.light_energy = .46; frente.light_color = Color("FFD9B8"); frente.light_energy = .20
	var nm: ShaderMaterial = nuvens.multimesh.mesh.material; nm.set_shader_parameter("luz", Vector3(.98, .88, .78)); nm.set_shader_parameter("sombra", Vector3(.72, .64, .78))
func fechar(t: float) -> void:                                             # sombra projetada nitida: o mapa cobre so o trecho visto
	sol.directional_shadow_max_distance = clampf(foco * 5.0, 24, 60); super.fechar(t)
