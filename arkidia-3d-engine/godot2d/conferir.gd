extends SceneTree
# godot --headless --path godot2d -s conferir.gd -- --tempo X --fonte Y : pe apoiado nao desliza, membro nao estica alem de 3%, todo quadro tem os dois olhos.
var p
func _initialize():
	p = load("res://palco.tscn").instantiate(); root.add_child(p)
var ja = false
func _process(_d):
	if ja: return true
	ja = true
	var ant = {}; var desl = 0.0; var estica = 1.0; var olhos = 0; var n = 0
	for f in p.fim:
		p.f = f; p._quadro(); n += 1
		for q in [["leo", p.leo.e, 162.0, 14.0, -15.0], ["monstro", p.mon.e, 330.0, 112.0, -46.0]]:
			var e = q[1]
			for i in 2:
				var k = q[0] + str(i); var pe = e.pes[i]
				if ant.has(k) and pe.y == 0 and ant[k].y == 0 and (q[0] == "leo" or p.mon.visible): desl = maxf(desl, absf(pe.x - ant[k].x))
				ant[k] = pe
				var h = e.quadril + Vector2((i * 2 - 1) * q[3], 0)
				estica = maxf(estica, h.distance_to(pe + Vector2(0, q[4])) / q[2])
			if e.has("olho") and e.has("olhar") and absf(e.olhar.x) <= 1 and absf(e.olhar.y) <= 1: olhos += 1
	print("CONFERIR quadros %d | pe apoiado deslizou no maximo %.2f px | perna esticou no maximo %.1f%% | olhos presentes %d de %d" % [n, desl, (estica - 1) * 100, olhos, n * 2])
	return true
