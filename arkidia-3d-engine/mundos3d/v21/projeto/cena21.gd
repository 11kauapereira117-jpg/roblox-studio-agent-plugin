extends "res://base21.gd"
var u0 := 0
var velha := ""
var nova := ""
func pose(t: float) -> void:
	var z := Time.get_ticks_usec(); var x: String = a.get("x", "-"); var m := "-MBV"[quadro % 4] if x == "ABC" else "-"
	sol.shadow_enabled = true; super.pose(t)
	quadro_lente.visible = m != "L"; if m == "S": sol.shadow_enabled = false
	if m == "O": for l in luzes: l.visible = false
	amb.glow_enabled = m != "G"; lente.shader = lente_v if m == "V" else lente_n
	if m == "B": lente.set_shader_parameter("feixe", 0.0)
	if m == "M": for n in mats: if mats[n] is ShaderMaterial: mats[n].set_shader_parameter("n_marca", 0)
	print("Q ", quadro, " ", m, " total ", (z - u0) / 1000); u0 = z
