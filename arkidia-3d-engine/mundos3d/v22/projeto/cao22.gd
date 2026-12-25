extends RefCounted
# CAO V2.2: quadrupede articulado. Tudo e funcao do tempo (qualquer quadro pode ser desenhado sozinho). Patas presas no chao enquanto apoiam; passada tirada da distancia andada.
# Uso: x.caminho([[t, Vector3, modo]]) x.vira([[t, giro]]) x.faz([[t, pose, dur]]) x.sente([[t, humor, dur]]) x.olha([[t, null|ponto|Callable]]) x.late([[t, forca]]) x.pula([[t, dur, alt]]) x.lambe([[ini, fim]]) x.pronto(dur, escala, passo) ; por quadro: x.viver(t)
const PASSO := .02
const PERNAS := ["maoE", "maoD", "peE", "peD"]
# canais da pose (alturas em H, comprimentos em L, angulos em rad; + = focinho para cima)
#   py sobe anca | pz anca para frente | pp anca | lp lombo | cp peito | np pescoco | hp cabeca | hr tomba cabeca | fz fy fx patas da frente | tz ty tx de tras | mt metatarso deitado | solta pernas soltas | ra rabo | tr tremor
const NADA := {"py": 0.0, "pz": 0.0, "pp": 0.0, "lp": 0.0, "cp": 0.0, "np": 0.0, "hp": 0.0, "hr": 0.0, "fz": 0.0, "fy": 0.0, "fx": 0.0, "tz": 0.0, "ty": 0.0, "tx": 0.0, "mt": 0.0, "solta": 0.0, "ra": 0.0, "tr": 0.0, "mf": 0.0}
const POSES := {
	"em_pe": {}, "valente": {"pp": .10, "cp": .06, "np": .22, "hp": .10, "fz": .05, "tz": -.05, "fx": .10, "ra": .5, "py": .01},
	"sentado": {"py": -.47, "pz": .13, "pp": .86, "lp": -.06, "cp": -.18, "np": .10, "tz": .33, "tx": .35, "mt": 1.0, "fz": -.03, "ra": -.75},
	"deitado": {"py": -.555, "pp": .10, "cp": .05, "np": .20, "fz": .30, "mf": 1.0, "tz": .22, "tx": .55, "mt": 1.0, "ra": -.3},
	"esparramado": {"py": -.60, "pp": .0, "np": -.55, "hp": -.05, "fz": .34, "mf": 1.0, "tz": -.10, "tx": .5, "mt": 1.0, "ra": -.4},
	"brinca": {"py": .0, "pp": -.40, "cp": -.12, "np": .45, "fz": .24, "mf": .8, "tz": -.03, "ra": .9},
	"encolhe": {"py": -.20, "pp": -.04, "np": -.40, "hp": -.05, "fz": -.02, "tz": .12, "ra": -1.5, "tr": 1.0},
	"puxa_frente": {"py": -.10, "pz": .12, "pp": -.10, "np": -.18, "hp": .16, "fz": -.02, "tz": -.16, "ra": .3},
	"puxa_tras": {"py": -.16, "pz": -.10, "pp": .02, "np": .05, "hp": .10, "fz": .20, "tz": .10, "ra": .4},
	"apoiado": {"py": -.08, "pz": .06, "pp": .78, "lp": .10, "cp": .05, "np": -.05, "tz": .02, "fz": .12, "ra": -.3},
	"empina": {"py": -.10, "pz": .30, "pp": 1.18, "lp": .08, "cp": -.05, "np": -.10, "fy": 1.0, "fz": .02, "tz": .20, "mt": .45, "solta": .0, "ra": -.6},
	"carregado": {"pp": .06, "np": .20, "fy": .20, "fz": .10, "ty": .16, "tz": .06, "mf": -.5, "mt": .2, "ra": -.2},
	"cheira": {"pp": -.16, "np": -.85, "hp": -.45, "fz": .06, "ra": .2},
	"agacha": {"py": -.18, "pz": -.06, "pp": -.03, "np": .10, "fz": .07, "tz": .06, "ra": .3},
	"volante": {"py": -.44, "pz": .10, "pp": .86, "cp": -.12, "np": .04, "tz": .34, "tx": .3, "mt": 1.0, "fy": .52, "fz": .24, "ra": -.6}}
# humor: cima baixo corte iris | sobrancelha y, angulo | orelha tras(-)/frente(+), abre | boca ofega | abana (amplitude, vezes/s) rabo | tomba cabeca
const HUMOR := {
	"calmo": [.86, .06, 0, 1, 0, 0, 0, 0, 0, 0, .25, 1.6, 0, 0], "mandao": [.60, .24, -.34, .94, -.22, -.34, .28, 0, 0, 0, .10, 3.0, .35, 0], "bravo": [.64, .30, -.52, .84, -.32, -.50, .45, .05, .16, 0, .06, 7.0, .5, 0],
	"feliz": [.90, .26, .06, 1.08, .20, .10, -.15, .15, .26, .55, .75, 3.6, .3, 0], "medo": [1.05, .0, .34, .70, .42, .52, -1.0, .35, .08, 0, 0, 1, -1.0, 0], "susto": [1.12, -.05, .05, .66, .60, .12, .55, -.1, .22, 0, 0, 1, .2, 0],
	"triste": [.70, .10, .46, 1.05, .22, .56, -.75, .30, 0, 0, .08, 1.0, -.7, .10], "confuso": [.92, .06, .05, 1.0, .30, .06, .35, 0, 0, 0, .1, 1.4, 0, .42], "orgulho": [.44, .18, -.06, 1, .22, -.02, .22, 0, .0, 0, .30, 2.4, .5, -.06],
	"carinho": [.62, .36, .22, 1.18, .24, .30, -.45, .20, .10, .2, .9, 4.2, .3, .16], "sono": [.18, .20, .06, 1, .0, .1, -.3, .2, 0, 0, 0, 1, -.2, 0], "desconfia": [.52, .34, -.12, .92, -.10, -.16, .1, 0, 0, 0, .05, 1, 0, .12], "riso": [.55, .52, .10, 1.05, .25, .10, -.1, .2, .48, .7, .9, 4.4, .4, .05]}
var f := {}
var raiz := Node3D.new()
var esq := Skeleton3D.new()
var malhas := []
var olhos := []
var sobr := []
var J := {}
var G := {}
var sem := 0.0
var e := 1.0
var H := 1.0
var LL := 1.0
var marcha := "auto"
var trilho := {}
var passos := {}
var ritmo := {}
var K_cam := []; var K_vira := []; var K_faz := [[0, "em_pe"]]; var K_sente := [[0, "calmo"]]; var K_olha := [[0, null]]; var K_late := []; var K_pula := []; var K_lambe := []; var K_apoio := []; var K_livre := []
var desliza := false
var ultimo := -99.0
var fixo = null                                                             # Transform3D do dono do lugar (colo, mochila, carro): pernas deixam o chao

func _init(ficha: Dictionary, veste: Array, mat: Callable, semente := 0.0) -> void:
	f = ficha; sem = semente; H = f.H; LL = f.L; raiz.add_child(esq); var pe := Skin.new(); var i := 0
	for o: String in f.ossos: J[o] = Vector3(f.junta[o][0], f.junta[o][1], f.junta[o][2]); esq.add_bone(o); pe.add_bind(i, Transform3D(Basis(), -J[o])); i += 1
	var cor := {}
	for v: String in veste: var q := v.split(":"); cor[q[0]] = q[1] if q.size() > 1 else ""
	for s in f.malhas:
		if s[2] != "corpo" and not cor.has(s[2]): continue
		var m := MeshInstance3D.new(); m.mesh = s[0]; m.skin = pe; m.material_override = mat.call(s[1] + (":" + cor[s[2]] if s[2] != "corpo" and cor[s[2]] != "" and not s[1].ends_with("metal") else "")); esq.add_child(m); m.skeleton = NodePath(".."); malhas.append(m)
	for q in f.olhos:
		var o := MeshInstance3D.new(); o.mesh = f.bola; o.material_override = f.olho.duplicate(); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.material_override.set_shader_parameter("lado", q[4]); raiz.add_child(o); olhos.append(o)
		var b := MeshInstance3D.new(); b.mesh = f.sobrancelha; b.material_override = mat.call("m16_cabelo:" + Color(f.sobr[0], f.sobr[1], f.sobr[2]).to_html(false)); b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; raiz.add_child(b); sobr.append(b)
# ---------- tempo
static func mola(x: float, d: float) -> float:
	if x <= -.10: return 0.0
	if x < 0: return -.05 * sin(PI * (x + .10) / .10)
	var z := .68; var w := 4.4 / maxf(d, .03); var q := w * sqrt(1 - z * z); return 1.0 - exp(-z * w * x) * (cos(q * x) + z * w / q * sin(q * x))
func lugar(t: float) -> Vector3:
	if K_cam.is_empty(): return Vector3.ZERO
	if t <= K_cam[0][0]: return K_cam[0][1]
	for i in range(1, K_cam.size()):
		if t < K_cam[i][0]:
			var a: Array = K_cam[i - 1]; var b: Array = K_cam[i]; var u: float = (t - a[0]) / (b[0] - a[0]); var m: String = b[2] if b.size() > 2 else "liso"
			u = u if m == "reto" else (u * u * (1.6 - .6 * u) if m == "sai" else (1 - (1 - u) * (1 - u) * (1.6 - .6 * (1 - u)) if m == "chega" else u * u * (3 - 2 * u))); return (a[1] as Vector3).lerp(b[1], u)
	return K_cam[-1][1]
func pronto(fim: float, escala := 1.0, m := "auto") -> void:                # trilho e pisadas, calculados uma vez
	e = escala; var n := int(fim / PASSO) + 40; var P := []; var Gi := []; var V := []; var F := []; var g := 0.0; var fa := fposmod(sem * .37, 1.0); var vm := 0.0
	for i in n: var t := i * PASSO; var v := (lugar(t + .03) - lugar(t - .03)) / .06; v.y = 0; vm = maxf(vm, v.length() / e)
	var fr := vm / sqrt(9.8 * H); marcha = m if m != "auto" else ("anda" if fr < .42 else ("trote" if fr < 1.05 else "galope"))
	ritmo = {"anda": {"of": {"peE": 0.0, "maoE": .25, "peD": .5, "maoD": .75}, "ap": .64, "comp": 1.15}, "trote": {"of": {"peE": 0.0, "maoD": .03, "peD": .5, "maoE": .53}, "ap": .46, "comp": 1.85}, "galope": {"of": {"peD": 0.0, "peE": .10, "maoD": .46, "maoE": .58}, "ap": .30, "comp": 3.1}}[marcha].duplicate()
	ritmo.comp = maxf(ritmo.comp * H, vm / {"anda": 2.6, "trote": 4.2, "galope": 4.4}[marcha])                                        # perna curta corre com muitos passinhos, mas nunca vira borrao
	for i in n:
		var t := i * PASSO; var a := lugar(t); var v := (lugar(t + .03) - lugar(t - .03)) / .06; v.y = 0; var alvo := g
		if v.length() > .10 and not desliza: alvo = atan2(v.x, v.z)
		for q in K_vira: if t >= q[0] and (q.size() < 3 or t < q[2]): alvo = q[1]
		g = alvo if i == 0 else lerp_angle(g, alvo, 1 - exp(-PASSO / .085)); var s := 0.0 if desliza else v.length() / e; P.append(a); Gi.append(g); V.append(s)
		if s > .08: fa += s * PASSO / ritmo.comp
		F.append(fa)
	trilho = {"p": P, "g": Gi, "v": V, "f": F}
	for l: String in PERNAS:
		var L := []; var of: float = ritmo.of[l]; var ap: float = ritmo.ap; var i := 0; var ini := -9.0; var pt := neutro(l, 0); var gg: float = Gi[0]; var k_ := PERNAS.find(l)
		while i < n:
			if V[i] > .08:
				var fase: float = F[i] + of; var k := floorf(fase)
				if fase - k > ap or (L.is_empty() and i == 0 and fase - k > .02):
					L.append([ini, i * PASSO, pt, gg]); var j := i
					while j < n - 1 and F[j] + of < k + 1 and V[j] > .08: j += 1
					var m2 := j
					while m2 < n - 1 and F[m2] + of < k + 1 + ap * .5 and V[m2] > .08: m2 += 1
					if j - i < 4: j = mini(i + 5, n - 1)
					ini = j * PASSO; pt = neutro(l, mini(maxi(m2, j), n - 1)); gg = Gi[mini(m2, n - 1)]; i = j + 1; continue
			else:
				var c := neutro(l, i)
				if c.distance_to(pt) > .07 * H * e or absf(angle_difference(gg, Gi[i])) > .40:
					var sai: int = i + [0, 6, 7, 1][k_] ; if sai < n: L.append([ini, sai * PASSO, pt, gg]); var j := mini(sai + 7, n - 1); ini = j * PASSO; pt = neutro(l, j); gg = Gi[j]; i = j + 1; continue
			i += 1
		L.append([ini, 999.0, pt, gg]); passos[l] = L
func neutro(l: String, i: int) -> Vector3: var q: Vector3 = J[l]; return trilho.p[i] + Basis(Vector3.UP, trilho.g[i]) * Vector3(q.x, 0, q.z) * e
func no(c: String, t: float) -> Variant:
	var x := clampf(t / PASSO, 0, trilho.p.size() - 1.001); var i := int(x); return lerp_angle(trilho.g[i], trilho.g[i + 1], x - i) if c == "g" else lerp(trilho[c][i], trilho[c][i + 1], x - i)
func pata(l: String, t: float) -> Array:                                     # [ponto no chao, giro, levantada 0..1 (fase), altura]
	if desliza: var i := int(clampf(t / PASSO, 0, trilho.p.size() - 1)); return [neutro(l, i).lerp(neutro(l, mini(i + 1, trilho.p.size() - 1)), t / PASSO - i), trilho.g[i], 0.0, 0.0]
	var L: Array = passos[l]
	for i in L.size():
		if t < L[i][1]: return [L[i][2], L[i][3], 0.0, 0.0]
		if i + 1 < L.size() and t < L[i + 1][0]:
			var u: float = (t - L[i][1]) / maxf(.02, L[i + 1][0] - L[i][1]); var s := u * u * (3 - 2 * u); var a: Vector3 = L[i][2]; var b: Vector3 = L[i + 1][2]; var alto := clampf(.035 * H + a.distance_to(b) / e * {"anda": .13, "trote": .15, "galope": .17}[marcha], .03 * H, .34 * H) * e
			return [a.lerp(b, s), lerp_angle(L[i][3], L[i + 1][3], s), sin(PI * u), alto * sin(PI * pow(u, .80))]
	return [L[-1][2], L[-1][3], 0.0, 0.0]
func sons_de_passo() -> Array:
	var r := []
	for l in passos: for i in range(1, passos[l].size()): r.append([passos[l][i][0], .3])
	return r
# ---------- numeros do quadro
func canais(t: float) -> Dictionary:
	var c := NADA.duplicate()
	for i in K_faz.size():
		var q: Array = K_faz[i]
		if t < q[0] and i > 0: break
		var P: Dictionary = POSES[q[1]]; var w := 1.0 if i == 0 else mola(t - q[0], q[2] if q.size() > 2 else .26)
		for k in c: c[k] = lerpf(c[k], P.get(k, 0.0), w)
	return c
func humor(t: float) -> Array:
	var r: Array = HUMOR[K_sente[0][1]].duplicate()
	for i in range(1, K_sente.size()):
		var q: Array = K_sente[i]; if t < q[0]: break
		var w := mola(t - q[0], q[2] if q.size() > 2 else .16); var b: Array = HUMOR[q[1]]; for j in r.size(): r[j] = lerpf(r[j], b[j], w)
	return r
func latido(t: float) -> Array:                                              # [recuo antes, estouro, boca]
	var a := 0.0; var b := 0.0; var m := 0.0
	for q in K_late:
		var z: float = t - q[0]; var k: float = q[1] if q.size() > 1 else 1.0
		if z > -.12 and z < 0.0: a = maxf(a, k * sin(PI * (z + .12) / .12) * .8)
		if z >= -.02 and z < .5: b = maxf(b, k * (1 - exp(-(z + .02) * 60)) * exp(-maxf(0, z - .03) * 13)); m = maxf(m, k * smoothstep(-.03, .02, z) * (1 - smoothstep(.10, .21, z)))
	return [a, b, m]
func giros(t: float, c_: Dictionary) -> Vector2:                                             # olhar: quanto falta entre o corpo e o alvo
	var v := Vector2.ZERO
	for i in K_olha.size():
		var q: Array = K_olha[i]
		if t < q[0] and i > 0: break
		var a := Vector2.ZERO
		if q[1] != null:
			var al: Vector3 = q[1].call(t) if q[1] is Callable else q[1]; var c: Vector3 = raiz.transform * (J.cabeca + Vector3(f.centro_cab[0], f.centro_cab[1] + c_.py * H * .4, f.centro_cab[2])); var B_: Basis = raiz.transform.basis.orthonormalized(); var d: Vector3 = B_.inverse() * (al - c); a = Vector2(clampf(atan2(d.x, d.z), -1.9, 1.9), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.0, 1.15))
		v = a if i == 0 else v.lerp(a, smoothstep(0, q[2] if q.size() > 2 else .22, t - q[0]))
	return v
var cabeca0 := Vector3.ZERO
static func ang(x: float, y := 0.0, z := 0.0) -> Basis: return Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, -x) * Basis(Vector3(0, 0, 1), z)      # x + = para cima
static func alinha(d0: Vector3, p0: Vector3, d1: Vector3, p1: Vector3) -> Basis:       # leva a direcao d0 (e o lado p0) para d1 (e p1)
	var a0 := d0.normalized(); var b0 := (p0 - a0 * p0.dot(a0)).normalized(); var a1 := d1.normalized(); var b1 := p1 - a1 * p1.dot(a1); b1 = b1.normalized() if b1.length() > .001 else a1.cross(Vector3.RIGHT).normalized()
	return Basis(a1, b1, a1.cross(b1)) * Basis(a0, b0, a0.cross(b0)).transposed()
static func joelho(o: Vector3, p: Vector3, A: float, B: float, polo: Vector3) -> Vector3:
	var d := p - o; var n := clampf(d.length(), absf(A - B) + .001, A + B - .0005); var x := d.normalized(); var j := (polo - x * polo.dot(x)).normalized(); var c := (A * A + n * n - B * B) / (2 * A * n); return o + x * A * c + j * A * sqrt(maxf(0, 1 - c * c))
# ---------- um quadro
func viver(t: float) -> void:
	raiz.visible = true; ultimo = t; var c := canais(t); var h_ := humor(t); var la := latido(t); var g: float = no("g", t); var v: float = 0.0 if fixo != null else no("v", t); var fa: float = no("f", t) * TAU; var m := smoothstep(.05, .5, v / sqrt(H))
	var solto: bool = fixo != null; var ch := 0.0; var agacha := 0.0
	for q in K_pula:
		var x: float = t - q[0]; var d: float = q[1]
		if x > -.16 and x < 0: agacha += .22 * sin(PI * minf(1, (x + .16) / .2))
		elif x >= 0 and x < d: ch += q[2] * 4 * (x / d) * (1 - x / d)
		elif x >= d and x < d + .4: agacha += .24 * exp(-(x - d) * 10) * sin(minf(PI, (x - d) * 24 + .5))
	raiz.transform = Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3.ONE * e), no("p", t) + Vector3(0, ch, 0)) if not solto else fixo
	var livre := {}
	if not K_livre.is_empty(): pass
	# marcha: o tronco acompanha as patas
	var r1 := sin(t * 2.6 + sem); var r2 := sin(t * 1.3 + sem * 2.3); var bob := 0.0; var pit := 0.0; var dob := 0.0; var rol := 0.0; var gin := 0.0
	match marcha:
		"anda": bob = .018 * cos(2 * fa + .6); pit = .018 * sin(2 * fa); rol = .05 * sin(fa); gin = .07 * sin(fa + .4)
		"trote": bob = .045 * cos(2 * fa + 2.4); pit = .020 * sin(2 * fa + .5); rol = .03 * sin(fa); gin = .04 * sin(fa)
		"galope": bob = .10 * cos(fa - 2.0); pit = .20 * sin(fa - .6); dob = .30 * cos(fa - .35)
	bob *= m; pit *= m; dob *= m; rol *= m; gin *= m; var tr: float = c.tr * .010 * sin(t * 71 + sem); var resp: float = (.010 + .010 * h_[9]) * sin(t * (2.1 + 13 * h_[9]) + sem) * (1 - .6 * m); var vir := clampf(angle_difference(no("g", t - .08), no("g", t + .08)) / .16, -4, 4) * m
	var sobe: float = c.py + bob - agacha - .05 * la[0] + .05 * la[1]; var bp: float = c.pp + pit - .09 * la[0] + .15 * la[1] * (.5 if H > .6 else 1.0)
	var Rp := ang(bp - dob * .5, gin, rol - vir * .05); var Rl := Rp * ang(c.lp + dob * .5, vir * .08); var Rt := Rl * ang(c.cp + dob * .5, vir * .10 - gin * 1.4, -rol * .6)
	var olhar := giros(t, c); var pos: Vector3 = J.pelve + Vector3(tr, sobe * H, c.pz * LL + (.05 * la[1] - .04 * la[0]) * H)
	# patas: no chao (mundo) ou soltas (junto do corpo)
	var inv := raiz.transform.affine_inverse(); var alvo := {}; var gp := {}; var ergue := {}
	for l: String in PERNAS:
		var fr: bool = l.begins_with("mao"); var de := Vector3(signf(J[l].x) * (c.fx if fr else c.tx) * .10 * H, (c.fy if fr else c.ty) * H, (c.fz if fr else c.tz) * LL)
		if solto: alvo[l] = Vector3(J[l].x, 0, J[l].z) + de; gp[l] = 0.0; ergue[l] = 0.0
		else: var q := pata(l, t); alvo[l] = inv * (q[0] + Vector3(0, q[3] + ch * (.75 if ch > 0 else 0.0), 0)) + de; gp[l] = angle_difference(g, q[1]); ergue[l] = maxf(q[2] * m, minf(1.0, ch * 5))
		if fr and la[1] > .05 and not solto: alvo[l].y += .10 * H * la[1] * smoothstep(.55, .3, H); ergue[l] = maxf(ergue[l], .5 * la[1])
	var solta_ := {}; for l in PERNAS: solta_[l] = 0.0
	for a in K_apoio: if t >= a[0] and t < a[1]: var w := smoothstep(a[0], a[0] + .18, t) * (1 - smoothstep(a[1] - .15, a[1], t)); alvo[a[2]] = alvo[a[2]].lerp(inv * (a[3].call(t) if a[3] is Callable else a[3]), w); ergue[a[2]] *= 1 - w; solta_[a[2]] = w           # pata que alcanca algo nao puxa o corpo para baixo
	var A1: float = (J.anteE - J.bracoE).length(); var A2: float = (J.maoE - J.anteE).length(); var B1: float = (J.pernaE - J.coxaE).length(); var B2: float = (J.metaE - J.pernaE).length(); var B3: Vector3 = J.metaE - J.peE; var pul := {}; var hoq := {}
	for l in ["E", "D"]:
		var am: float = 1.05 * ergue["mao" + l] + maxf(0, c.mf) * -.15; pul["mao" + l] = alvo["mao" + l] + Vector3(0, J["mao" + l].y, 0) + Vector3(0, .02 * H, -.035 * H) * ergue["mao" + l]
		var at: float = .75 * ergue["pe" + l] - 1.02 * c.mt; var q := Basis(Vector3.RIGHT, at) * Vector3(0, B3.y, B3.z); pul["pe" + l] = alvo["pe" + l] + Vector3(0, J["pe" + l].y, 0) + Vector3(0, .03 * H, -.02 * H) * ergue["pe" + l]; hoq[l] = pul["pe" + l] + q; gp["a" + l] = am; gp["t" + l] = at
	for vez in 3:                                                           # corpo nunca fica alto demais para as pernas que apoiam
		var falta := 0.0; var Tp := Transform3D(Rp, pos); var Tl := Tp * Transform3D(Rp.inverse() * Rl, J.lombo - J.pelve); var Tt := Tl * Transform3D(Rl.inverse() * Rt, J.peito - J.lombo)
		if solto: break
		for l in ["E", "D"]:
			if solta_["mao" + l] < .05: falta = maxf(falta, (Tt * (J["braco" + l] - J.peito)).distance_to(pul["mao" + l]) - (A1 + A2) * .992)
			falta = maxf(falta, (Tp * (J["coxa" + l] - J.pelve)).distance_to(hoq[l]) - (B1 + B2) * .992)
		if falta <= .0005 or ch > .02: break
		pos.y = maxf(pos.y - falta * 1.05, J.pelve.y * .45)
	G.pelve = Transform3D(Rp, pos); G.lombo = Transform3D(Rl, G.pelve * (J.lombo - J.pelve)); G.peito = Transform3D(Rt, G.lombo * (J.peito - J.lombo))
	# pescoco e cabeca: mira o alvo, cabeca nivelada; latido joga para a frente
	var chp: float = c.pp + c.lp + c.cp; var np: float = c.np + chp * .30 + pit * .3 - .30 * la[0] * -1.0 - .38 * la[1] + .30 * olhar.y + .03 * r1 - .10 * m * float(marcha == "galope") * sin(fa); var ny: float = clampf(olhar.x * .42, -.75, .75) + .03 * r2
	var Rn := ang(np, ny, 0); G.pescoco = Transform3D(Rn, G.peito * (J.pescoco - J.peito)); var lam := 0.0; for q in K_lambe: lam = maxf(lam, smoothstep(q[0] - .1, q[0] + .1, t) * (1 - smoothstep(q[1] - .1, q[1] + .1, t)))
	var li := sin(t * 15.0 + sem); var hp: float = c.hp + .62 * olhar.y + .10 * la[0] + .34 * la[1] + .025 * r1 + .10 * lam * li - bob * .6; var hy: float = clampf(olhar.x * .80, -1.45, 1.45) + .02 * r2; var hr: float = c.hr + h_[13] * (1 if fposmod(sem, 2.0) < 1 else -1) + .02 * r2 + tr * 3
	G.cabeca = Transform3D(ang(hp, hy, hr), G.pescoco * (J.cabeca - J.pescoco)); cabeca0 = raiz.transform * (G.cabeca * Vector3(f.centro_cab[0], f.centro_cab[1], f.centro_cab[2]))
	var ofe: float = h_[9] * (.5 + .5 * sin(t * 17 + sem)); var boca: float = clampf(h_[8] + .16 * ofe + .62 * la[2] + .16 * lam, 0, .85); G.mandibula = Transform3D(G.cabeca.basis * ang(-boca * .92), G.cabeca * (J.mandibula - J.cabeca))
	var lin: float = maxf(h_[9] * .8, lam * (.55 + .45 * li)); G.lingua = Transform3D(G.mandibula.basis * ang(-.55 * h_[9] + .55 * lam * (li + .5)), G.mandibula * (J.lingua - J.mandibula + Vector3(0, .015, .16) * f.cab * lin))
	# orelhas: humor + atraso do movimento
	var ba: float = .22 * m * cos(2 * fa - 1.2) * (1.6 if marcha != "anda" else .6) - .55 * la[1] + .25 * la[0] + .10 * agacha; var ere: bool = f.orelha == "ereta"
	for l in ["E", "D"]:
		var s := 1.0 if l == "E" else -1.0; var tic := .22 * exp(-fposmod(t * .7 + sem + s * .3, 3.7) * 9) * sin(fposmod(t * .7 + sem + s * .3, 3.7) * 40); var fo: float = h_[6]
		var R := ang((-.62 * maxf(0, -fo) + .20 * maxf(0, fo) + ba * .6 + tic) if ere else (.10 * fo + ba * .4), 0, -s * (.95 * maxf(0, -fo) + .45 * h_[7] + .18 * absf(ba)) if ere else s * (.30 * maxf(0, fo) + .55 * h_[7] + .75 * absf(ba)))
		G["orelha" + l] = Transform3D(G.cabeca.basis * R, G.cabeca * (J["orelha" + l] - J.cabeca)); G["ponta" + l] = Transform3D(G["orelha" + l].basis * ang(ba * .8 + tic - .3 * maxf(0, -fo) * float(ere), 0, -s * ba * .25), G["orelha" + l] * (J["ponta" + l] - J["orelha" + l]))
	# rabo
	var ab: float = h_[10] * (1 - .5 * m) + .10 * m; var fb: float = h_[11] * TAU; var ra: float = c.ra + h_[12]; var pr: Transform3D = G.pelve; var ant := "pelve"
	for i in range(1, 5): var o := "rabo%d" % i; var R := pr.basis * ang(clampf(-ra * [.55, .22, .14, .10][i - 1], -1.0, 1.3) * -1.0 * -1.0, ab * [.55, .40, .35, .30][i - 1] * sin(t * fb - i * .55 + sem) - vir * .06, 0); G[o] = Transform3D(R, pr * (J[o] - J[ant])); pr = G[o]; ant = o
	# pernas
	var fre := Vector3(0, 0, 1)
	for l in ["E", "D"]:
		var o: Vector3 = G.peito * (J["braco" + l] - J.peito); var p: Vector3 = pul["mao" + l]; var polo := Vector3(signf(J["mao" + l].x) * .12, .25 * maxf(0, c.mf), -1); var d1: Vector3 = J["ante" + l] - J["braco" + l]; var d2: Vector3 = J["mao" + l] - J["ante" + l]; var j := joelho(o, p, d1.length(), d2.length(), polo); var fim := j + (p - j).normalized() * d2.length()
		G["braco" + l] = Transform3D(alinha(d1, -fre, j - o, polo), o); G["ante" + l] = Transform3D(alinha(d2, -fre, fim - j, polo), j); var Bp := Basis(Vector3.UP, gp["mao" + l]) * Basis(Vector3.RIGHT, gp["a" + l]); G["mao" + l] = Transform3D(Bp if not solto else G["ante" + l].basis.slerp(G.peito.basis * Basis(Vector3.RIGHT, .9), .6), fim)
		o = G.pelve * (J["coxa" + l] - J.pelve); p = hoq[l]; polo = Vector3(signf(J["pe" + l].x) * (.22 + .8 * c.mt), .3 * c.mt, 1); d1 = J["perna" + l] - J["coxa" + l]; d2 = J["meta" + l] - J["perna" + l]; j = joelho(o, p, d1.length(), d2.length(), polo); fim = j + (p - j).normalized() * d2.length()
		G["coxa" + l] = Transform3D(alinha(d1, fre, j - o, polo), o); G["perna" + l] = Transform3D(alinha(d2, fre, fim - j, polo), j); var y := Basis(Vector3.UP, gp["pe" + l]); G["meta" + l] = Transform3D(y * Basis(Vector3.RIGHT, gp["t" + l]), fim); G["pe" + l] = Transform3D(y * Basis(Vector3.RIGHT, .8 * ergue["pe" + l] + (.7 if solto else 0.0)), G["meta" + l] * (J["pe" + l] - J["meta" + l]))
	for i in f.ossos.size(): var o: String = f.ossos[i]; esq.set_bone_pose_position(i, G[o].origin); esq.set_bone_pose_rotation(i, G[o].basis.get_rotation_quaternion()); esq.set_bone_pose_scale(i, Vector3(1 + resp, 1 + resp, 1) if o in ["peito", "lombo"] else (Vector3(1, 1, 1 + .9 * lin) if o == "lingua" else Vector3.ONE))
	# rosto
	var bl := fposmod(t + sem * 1.7, 2.7); var pis := clampf(maxf(1 - absf(bl - .07) / .075, 0) * 1.4, 0, 1); var ab_: float = h_[0] * (1 - pis) - .55 * la[1] * h_[0] * .6; var ce := Vector3(f.centro_cab[0], f.centro_cab[1], f.centro_cab[2]); var mi := Vector2(clampf(olhar.x - hy, -.42, .42) + .05 * signf(sin(t * 1.7 + sem * 3)) * float(sin(t * .9 + sem) > .3), clampf(olhar.y - hp, -.34, .34))
	for i in 2:
		var q: Array = f.olhos[i]; var o: MeshInstance3D = olhos[i]; var T: Transform3D = G.cabeca * Transform3D(Basis(Vector3.UP, q[4] * .16), ce + Vector3(q[0], q[1], q[2])); o.transform = T * Transform3D(Basis.from_scale(Vector3.ONE * q[3]), Vector3.ZERO); var mt: ShaderMaterial = o.material_override
		mt.set_shader_parameter("mira", mi - Vector2(q[4] * .16, 0)); mt.set_shader_parameter("cima", ab_); mt.set_shader_parameter("baixo", maxf(h_[1], .55 * pis)); mt.set_shader_parameter("corte", h_[2] * -1.0); mt.set_shader_parameter("tam", h_[3]); mt.set_shader_parameter("agua", maxf(0, h_[2]) * 1.6)
		sobr[i].transform = G.cabeca * Transform3D(Basis(Vector3.UP, q[4] * .22) * Basis(Vector3(0, 0, 1), -q[4] * h_[5]) * Basis(Vector3.RIGHT, -.35) * Basis.from_scale(Vector3(1.05, 1.25, 1.1) * q[3]), ce + Vector3(q[0] * .98, q[1] + q[3] * (1.10 + .60 * h_[4] + .25 * la[0] - .2 * la[1]), q[2] + q[3] * (.80 - .35 * maxf(0, h_[4]))))
func osso(o: String) -> Transform3D: return raiz.transform * G[o]
func ponto(o: String, de := Vector3.ZERO) -> Vector3: return raiz.transform * (G[o] * de)
func de_repouso(o: String, p: Array) -> Vector3: return ponto(o, Vector3(p[0], p[1], p[2]) - J[o])       # ponto medido no corpo em repouso (boca, argola, nariz)
func boca_() -> Vector3: return de_repouso("cabeca", f.boca)
func argola() -> Vector3: return de_repouso("pescoco", f.argola)
