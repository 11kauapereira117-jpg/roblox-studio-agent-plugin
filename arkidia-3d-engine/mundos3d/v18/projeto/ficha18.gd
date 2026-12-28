extends "res://palco18.gd"
func _ready() -> void: ler(); iniciar(["gigante"])
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); var n := int(roundf(t * 30)); dia = 1; var U: Dictionary = NOITE18.duplicate(); U.merge(DIA18, true); universo(U); reflexo = "neve"; cinema(.5, {"reflexo": "neve"}); feixe(0)
	if n < 4: gigante(Vector3.ZERO, 0, -8 if n else 0, 0, Vector3(0, -3, -30) if n != 2 else Vector3(3, -8, -14), [.22, .2, .35, .9][n], ["riso", "o", "eca", "riso"][n], [0, .6, .1, 0][n]); filma(olho(Vector3(0, -1.5, 0), 26, [180, 205, 180, 235][n], [0, -10, 4, 0][n], 39.6), t, 0, 0)
	else: mao18(Vector3(0, 0, 0), [0, .5, 1, 1, 0, .8][n - 4], 0, 0, 0, Vector3(-3, 12, 30)); filma(olho(Vector3(0, 2.5, 2), 15, [0, 90, 0, 90, 180, 215][n - 4], [10, 5, 5, 5, -5, 8][n - 4], 39.6), t, 0, 0)
	fechar18(t)
