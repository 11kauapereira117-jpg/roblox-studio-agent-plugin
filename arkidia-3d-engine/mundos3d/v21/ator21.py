"""Motor de contato V2.1 na COPIA do ator do projeto (o original nao muda): superficie do corpo, correcao antes das pernas (pes ficam plantados) e maos que nunca atravessam."""
import sys
p = sys.argv[1]; s = open(p).read()
def troca(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
troca("const PASSO := .02\n", "const PASSO := .02\nstatic var vols := {}                                                       # tipo -> {cabeca: [centro, meia medida], torso: [...]} no espaco do osso\nvar vol := {}\nvar corpo21 := []                                                          # Callable(t): mexe em tronco, quadril e cabeca antes das pernas\nvar vizinhos := []                                                         # quem as maos nao podem atravessar, alem do proprio corpo\nvar desce21 := 0.0\nvar cotovelo := 0.0                                                        # 1 = cotovelo aberto para o lado (abraco)\nvar polo := {\"E\": Vector3(1, .55, .1), \"D\": Vector3(-.75, -.9, .1)}    # no abraco: braco E por cima, braco D por baixo\nvar firme := true\nvar palmas := []                                                          # [de, ate, lado, Callable -> [direcao dos dedos, para fora da pele]]\n")
troca("\t\tesq.add_child(o); o.skeleton = NodePath(\"..\"); malhas.append(o)\n\tzerar()\n", "\t\tesq.add_child(o); o.skeleton = NodePath(\"..\"); malhas.append(o)\n\tzerar(); vol = volume_de(n, sup)\n")
troca("\t# 3. pernas:", "\tdesce21 = 0.0\n\tfor f_ in corpo21: f_.call(t)\n\t# 3. pernas:")
troca("\tquadril.position.y = y\n", "\tquadril.position.y = y - desce21\n")
troca("\tvestir(.016 * sin(t * 2.3 + sem)", "\tif firme: solta_maos()\n\tfor q_ in palmas: deita(q_, t)\n\tvestir(.016 * sin(t * 2.3 + sem)")
troca("var cot := Vector3(g * .7, -.8, -.5);", "var cot := Vector3(g * .7, -.8, -.5).lerp(polo[l], cotovelo);")
s += '''
# ---------- superficie do corpo (V2.1)
static func volume_de(n: String, sup: Array) -> Dictionary:                # caixa arredondada da cabeca (sem cabelo) e do tronco, medida na malha
	if vols.has(n): return vols[n]
	var L := {"cabeca": [[], [], []], "torso": [[], [], []]}; var o := {"cabeca": Vector3(0, 1.231, 0), "torso": Vector3(0, .62, 0)}
	for s in sup:
		if s[2] in ["m16_cabelo", "m16_plastico"]: continue
		var A: Array = s[0].surface_get_arrays(0); var v: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var b: PackedInt32Array = A[Mesh.ARRAY_BONES]; var w: PackedFloat32Array = A[Mesh.ARRAY_WEIGHTS]
		for i in range(0, v.size(), 3):
			var m := 0
			for j in 4: if w[i * 4 + j] > w[i * 4 + m]: m = j
			var k: String = {4: "cabeca", 1: "torso", 2: "torso"}.get(b[i * 4 + m], "")
			if k != "": var z: Vector3 = v[i] - o[k]; L[k][0].append(z.x); L[k][1].append(z.y); L[k][2].append(z.z)
	var r := {}
	for k in L:
		if L[k][0].size() < 8: continue
		var a := Vector3(); var c := Vector3()
		for e in 3: var q: Array = L[k][e]; q.sort(); a[e] = q[int(q.size() * .015)]; c[e] = q[int(q.size() * .985)]
		r[k] = [(a + c) * .5, (c - a) * .5]
	vols[n] = r; return r
func osso(q: String) -> Transform3D:
	var m: Transform3D = raiz.transform * quadril.transform; var cad := []
	while q != "": cad.push_front(q); q = PAI[q]
	for x in cad: m = m * p[x].transform
	return m
func na_pele(q: String, u: Vector3, folga := 0.0) -> Vector3:              # ponto da superficie; u de -1 a 1 em cada eixo (z = -1: costas)
	var c: Array = vol[q]; return osso(q) * (c[0] + c[1] * u + u.normalized() * folga)
func _caixa(l: Vector3, m: Vector3) -> float:
	var k: float = .5 * minf(m.x, minf(m.y, m.z)); var q := l.abs() - (m - Vector3.ONE * k); return Vector3(maxf(q.x, 0), maxf(q.y, 0), maxf(q.z, 0)).length() + minf(maxf(q.x, maxf(q.y, q.z)), 0) - k
func dentro(m: Vector3, raio: float) -> float:                             # quanto uma bola entra neste corpo (metros)
	var r := 0.0
	for q in vol: r = maxf(r, raio - _caixa(osso(q).affine_inverse() * m - vol[q][0], vol[q][1]) * e_corpo)
	return r
func fora(m: Vector3, raio: float) -> Vector3:                             # empurra a bola ate encostar na superficie
	for q in vol:
		var T := osso(q); var l: Vector3 = T.affine_inverse() * m - vol[q][0]; var h: Vector3 = vol[q][1]; var d := _caixa(l, h)
		if d * e_corpo < raio:
			var g := Vector3(_caixa(l + Vector3(.004, 0, 0), h) - _caixa(l - Vector3(.004, 0, 0), h), _caixa(l + Vector3(0, .004, 0), h) - _caixa(l - Vector3(0, .004, 0), h), _caixa(l + Vector3(0, 0, .004), h) - _caixa(l - Vector3(0, 0, .004), h))
			if g.length() > .0001: m = T * (l + g.normalized() * (raio / e_corpo - d) + vol[q][0])
	return m
func contorno(k: float, sx: float, uy: float, folga: float) -> Array:      # k de 0 (meio das costas) a 1 (lateral, na frente): [ponto, para fora, para onde vao os dedos]
	var c: Array = vol.torso; var m: Vector3 = c[1]; var a: float = m.x * .75; var b: float = m.z * 1.7; var d := k * (a + b); var T := osso("torso"); var B := T.basis.orthonormalized(); var y: float = c[0].y + m.y * uy
	var l := Vector3(sx * (m.x * .25 + minf(d, a)), 0, -m.z + maxf(0, d - a)); var q := smoothstep(a - .10, a + .10, d)     # quina arredondada
	var n := Vector3(sx * q, 0, -(1 - q)).normalized(); var dd := Vector3(-sx * (1 - q), .25, -q); return [T * (Vector3(c[0].x, y, c[0].z) + l) + B * n * folga, B * n, B * dd]
func alcanca(x: RefCounted, l: String, sx: float, uy: float, folga: float) -> Array:      # o ponto mais para tras que o braço de x alcanca sem esticar demais
	var o: Vector3 = x.ponto("uarm" + l); var L: float = .475 * x.e_corpo
	if contorno(0, sx, uy, folga)[0].distance_to(o) <= L: return contorno(0, sx, uy, folga)
	var a := 0.0; var b := 1.0
	for i in 14:
		var k := (a + b) * .5
		if contorno(k, sx, uy, folga)[0].distance_to(o) > L: a = k
		else: b = k
	return contorno(b, sx, uy, folga)
func deita(q: Array, t: float) -> void:                                    # mao espalmada: dedos ao longo da superficie, palma para dentro
	var w := macio(q[0] - .10, q[0] + .06, t) * (1 - macio(q[1], q[1] + .2, t))
	if w <= 0: return
	var d: Array = q[3].call(t); var y: Vector3 = -(d[0] as Vector3).normalized(); var x: Vector3 = (d[1] as Vector3); x = (x - y * x.dot(y)).normalized() * (1 if q[2] == "E" else -1)
	var B := Basis(x, y, x.cross(y)); var pai := osso("farm" + q[2]).basis.orthonormalized(); var m: Node3D = p["mao" + q[2]]
	m.quaternion = m.quaternion.slerp((pai.inverse() * B).get_rotation_quaternion(), w)
func solta_maos() -> void:
	for l in ["E", "D"]:
		for vez in 2:
			var z := ponto("mao" + l); var m := ponto("mao" + l, Vector3(0, -.05, 0)); var n := fora(m, .050 * e_corpo)
			for v in vizinhos: n = v.fora(n, .050 * e_corpo)
			if n.distance_to(m) < .006 * e_corpo: break
			braco(l, z + n - m, 1.0)
'''
open(p, "w").write(s)
