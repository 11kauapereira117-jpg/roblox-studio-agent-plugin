extends "res://base21.gd"
# Banco de medicao: alterna lente nova (N) e velha (V) dentro do mesmo processo, para o ruido da maquina nao enganar.
var u0 := 0
func pose(t: float) -> void:
	var z := Time.get_ticks_usec(); super.pose(t); var m := "NV"[quadro % 2]; lente.shader = lente_v if m == "V" else lente_n
	print("Q ", quadro, " ", m, " total ", (z - u0) / 1000); u0 = z
