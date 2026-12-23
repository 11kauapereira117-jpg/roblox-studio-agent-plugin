extends "res://boneco.gd"
# Folha do caderno (880x600): o traco aparece conforme "feito" (0 a 1). ponta() diz onde esta o lapis.
var feito = 0.0; var brilho = 0.0; var vazio = 0.0; var riscos = []
func _ready() -> void:
	var o := Vector2(440, 300)
	for q in [[205, 165], [70, 52]]:
		var l := PackedVector2Array()
		for i in 97: l.append(o + Vector2(cos(TAU * i / 96 - 1.4) * q[0], sin(TAU * i / 96 - 1.4) * q[1]) + Vector2(sin(i * .31), cos(i * .23)) * 4)
		riscos.append(l)
	var g := PackedVector2Array()
	for i in 121: g.append(o + Vector2(cos(TAU * i / 120 + .4), sin(TAU * i / 120 + .4)) * (Vector2(168, 130) + Vector2.ONE * 13 * sin(i * TAU / 12.0)))
	riscos.append(g)
	for i in 9:
		var a := TAU * i / 9 + .3; var c0 := o + Vector2(cos(a) * 122, sin(a) * 92); var d := Vector2.from_angle(a * 2.1) * 14
		riscos.append(PackedVector2Array([c0 - d, c0 + d]))
func _total() -> float:
	var s := 0.0
	for l in riscos: s += l.size()
	return s
func ponta() -> Vector2:
	var k: float = feito * _total()
	for l in riscos:
		if k <= l.size() - 1: return l[int(k)].lerp(l[mini(int(k) + 1, l.size() - 1)], k - int(k))
		k -= l.size()
	return riscos[-1][-1]
func _draw() -> void:
	draw_rect(Rect2(0, 0, 880, 600), Color("efe6d6"))
	for i in 11: draw_line(Vector2(0, 50 + i * 52), Vector2(880, 50 + i * 52), Color("a9c3e6"), 3)
	draw_line(Vector2(90, 0), Vector2(90, 600), Color("ffb3b3"), 3)
	var k: float = feito * _total(); var cor_: Color = Color("3a3358").lerp(Color("ffd23c"), brilho)
	for l in riscos:
		var n := mini(l.size(), int(k)); k -= l.size()
		if n > 1: draw_polyline(l.slice(0, n), Color(cor_, 1.0 - vazio), 9 + 8 * brilho)
