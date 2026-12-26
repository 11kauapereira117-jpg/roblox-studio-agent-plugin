extends "res://palco27.gd"
# V2.8: sol com sombra mais firme e contato do pe macio (antes era um buraco preto). "sombra de canto" (ssao) testada e REPROVADA: pinta contorno preto e pontinhos na grama; so liga com --ssao 1.
func mancha(p: Vector3, r: float, f := .5, chao := .062) -> void: super.mancha(p, r * .86, f * .70, chao)
func fechar20(t: float) -> void:
	super.fechar20(t); sol.shadow_opacity = .92; sol.shadow_blur = 2.0
	if mundo == "estadio" and amb.adjustment_saturation > 1.0: amb.adjustment_saturation = .97   # o verde passava do limite de neon e pedia correcao depois de pronto
	if "ssao_enabled" in amb and a.get("ssao", "0") == "1": amb.ssao_enabled = true; amb.ssao_radius = clampf(foco * .10, .12, .55); amb.ssao_intensity = 2.0
