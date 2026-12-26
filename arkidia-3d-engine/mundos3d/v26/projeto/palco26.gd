extends "res://palco25.gd"
# V2.6: luz mais macia (sol menor, sombra difusa, mais ambiente frio) e beirada mais forte na sombra viva. A V2.5 continua igual.
const LUZ26 := {"rua25": {"forca": 2.12, "ambf": .72, "frente": .40, "contra": .62, "expo": 1.02}, "praca": {"forca": 2.12, "ambf": .72, "frente": .40, "contra": .62, "expo": 1.02},
	"sala": {"forca": 1.78, "ambf": .76}, "escritorio": {"forca": 1.74, "ambf": .74}, "apto": {"forca": 1.62, "ambf": .80}, "academia": {"forca": 1.80, "ambf": .76}}
func iniciar(libs: Array) -> void:
	super.iniciar(libs)
	for k in LUZ26:
		MUNDOS[k] = MUNDOS[k].duplicate(true); MUNDOS[k].luz.merge(LUZ26[k], true)
func fechar20(t: float) -> void:
	super.fechar20(t); sol.shadow_opacity = .84; sol.shadow_blur = 2.5
func veste_sombra(x) -> void:
	var novo: bool = not x.has_meta("s25"); super.veste_sombra(x)
	if novo: beira25.set_shader_parameter("tom", Vector3(.30, .44, .74)); beira25.set_shader_parameter("forca", .80)
