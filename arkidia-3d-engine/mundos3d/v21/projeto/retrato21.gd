extends "res://cena21.gd"
# Estudio de retrato: so as pessoas em foco, sem cenario, neblina nem brilho. Pedir cada quadro DUAS vezes: um sai com fundo preto e o outro com branco, e a diferenca da o recorte exato (retrato21.py).
var vez := 0
var aro: OmniLight3D
func _some(n: Node) -> void:
	for x: Ator in gente.values(): if x.raiz == n: return
	if n == quadro_lente or n is Camera3D: return
	if n is GeometryInstance3D: n.visible = false
	for c in n.get_children(): _some(c)
func pose(t: float) -> void:
	super.pose(t); _some(get_tree().root); amb.background_mode = Environment.BG_COLOR; amb.background_color = Color.BLACK if vez % 2 == 0 else Color.WHITE; amb.fog_enabled = false; sol.light_energy *= .42; sol.light_color = Color("FFF1E6"); amb.ambient_light_energy *= .8; amb.glow_enabled = false; vez += 1
	if aro == null:                                                              # luz de recorte: separa o personagem de qualquer fundo
		for q in [[Vector3(1.5, 2.2, -.9), Color("9A7BFF"), 2.2], [Vector3(-1.7, 1.9, -.8), Color("FFC46B"), 1.2]]:
			aro = OmniLight3D.new(); aro.position = q[0] + Vector3(0, 0, .8); aro.light_color = q[1]; aro.light_energy = q[2]; aro.omni_range = 4; aro.shadow_enabled = false; add_child(aro)
