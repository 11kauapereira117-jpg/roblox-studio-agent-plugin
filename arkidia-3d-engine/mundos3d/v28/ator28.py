"""V2.8 na COPIA do ator do projeto (o original nao muda): juntas com arrasto, curva de caminho sem parada, 5 emocoes de rosto e corpo."""
import sys
p = sys.argv[1]; s = open(p).read()
def troca(a, b):
    global s
    assert s.count(a) == 1, (a[:60], s.count(a)); s = s.replace(a, b)
# 1. junta macia: media curta no tempo; a ponta (mao) chega depois do ombro. Vem antes das pernas e do toque: pe e mao continuam presos.
troca("func viver(t: float) -> void:\n", '''const ARRASTO := {"torso": [0.0, .25, .5, .25], "cabeca": [.10, .30, .42, .18], "uarmE": [.05, .27, .45, .23], "uarmD": [.05, .27, .45, .23], "farmE": [.14, .34, .38, .14], "farmD": [.14, .34, .38, .14], "maoE": [.26, .38, .28, .08], "maoD": [.26, .38, .28, .08]}
static var macio28 := true
func corpo28(t: float) -> Dictionary:
	if not macio28: return cru28(t)
	var A := [cru28(t - .09), cru28(t - .045), cru28(t), cru28(t + .045)]; var R: Dictionary = A[2]
	for k in R:
		var w: Array = ARRASTO.get(k, ARRASTO.torso)
		if R[k] is Quaternion:
			var q := Vector4()
			for i in 4: var z: Quaternion = A[i][k]; var v := Vector4(z.x, z.y, z.z, z.w); q += v * w[i] * (1.0 if v.dot(Vector4(A[2][k].x, A[2][k].y, A[2][k].z, A[2][k].w)) >= 0 else -1.0)
			A[0]["_" + k] = Quaternion(q.x, q.y, q.z, q.w).normalized()
		else: A[0]["_" + k] = A[0][k] * w[0] + A[1][k] * w[1] + A[2][k] * w[2] + A[3][k] * w[3]
	var S := {}
	for k in R: S[k] = A[0]["_" + k]
	return S
func cru28(t: float) -> Dictionary:
@@MEIO@@	return R
func viver(t: float) -> void:
''')
i = s.index("\tvar P := {}; var mx := 0\n"); f = s.index("\tfor k in JT: p[k].quaternion = R[k]\n"); meio = s[i:f]
s = s[:i] + "\tvar R := corpo28(t)\n" + s[f:]; s = s.replace("@@MEIO@@", meio)
# 2. caminho com 3 pontos ou mais: curva continua, sem frear em cada ponto
troca('			var m: String = b[2] if b.size() > 2 else "liso"', '			if macio28 and b.size() < 3 and cam_keys.size() > 2: return curva28(i, u)\n			var m: String = b[2] if b.size() > 2 else "liso"')
troca("func pronto(fim: float", '''func rumo28(i: int) -> Vector3:                                             # velocidade no ponto i; zero nas pontas e onde ele fica parado
	if i <= 0 or i >= cam_keys.size() - 1: return Vector3.ZERO
	var a: Vector3 = (cam_keys[i][1] - cam_keys[i - 1][1]) / maxf(.01, cam_keys[i][0] - cam_keys[i - 1][0]); var b: Vector3 = (cam_keys[i + 1][1] - cam_keys[i][1]) / maxf(.01, cam_keys[i + 1][0] - cam_keys[i][0])
	return Vector3.ZERO if a.length() < .02 or b.length() < .02 or a.dot(b) < 0 else (a + b).normalized() * minf((a.length() + b.length()) * .5, 2.0 * minf(a.length(), b.length()))
func curva28(i: int, u: float) -> Vector3:
	var d: float = cam_keys[i][0] - cam_keys[i - 1][0]; var u2 := u * u; var u3 := u2 * u
	return cam_keys[i - 1][1] * (2 * u3 - 3 * u2 + 1) + rumo28(i - 1) * d * (u3 - 2 * u2 + u) + cam_keys[i][1] * (3 * u2 - 2 * u3) + rumo28(i) * d * (u3 - u2)
func pronto(fim: float''')
# 3. rostos: palpebra pesada, sobrancelhas diferentes entre si, olhar que foge. Exagero de desenho para adulto rir, nao carinha fofa
troca("const CARAS := {\n", '''const CARAS := {
	"vergonha28": [.90, .40, .26, -.16, .90, 0, .85, -.55, .020, .36, .012, .22, .60, .16, -.30, .60, 1.3, .55, 0, 0, 1.0, 1, 0, 0],
	"sarcasmo": [.98, .52, .12, 0, .94, 0, .55, .05, -.012, -.06, .040, .20, .84, 0, .35, 1.0, 0, 0, 0, 0, 0, 0, 0, 0],
	"indignado28": [1.12, .16, .06, .26, .76, 0, 0, 0, -.026, -.40, .034, .10, 1.05, .95, -.85, .40, .9, 0, 0, 0, .30, 0, 0, .4],
	"surpresa28": [1.32, -.14, -.08, 0, .64, 0, 0, .10, .056, .10, .050, .16, .56, 1.15, 0, 0, 0, 0, 1, -.008, 0, 0, 0, 0],
	"medo28": [1.22, .02, .14, -.24, .60, 0, .45, 0, .034, .44, .026, .38, 1.12, .20, -.55, .15, 1.5, .8, 0, 0, 0, 1, 0, 0],
	"ouve": [1.0, .14, .02, 0, 1, 0, 0, 0, .008, .06, .016, .10, .60, 0, .05, .12, 0, 0, 0, 0, 0, 0, 0, 0],
''')
# 4. corpo de cada emocao: chega forte e SEGURA; so a respiracao continua
i = s.index("\tmatch q:\n", s.index("func gesto(")) + len("\tmatch q:\n")
novo = '''"vergonha28":                                                        # encolhe de lado, uma mao na nuca, foge do olhar
	andando(t); ombros = .055; r("torso", .16, -.24, -.08); r("cabeca", .26, .34, .12); r("uarmD", -2.35, 0, -.42); r("farmD", -2.05, 0, .35); r("maoD", -.2); r("uarmE", -.16, 0, .04); r("farmE", -.55, 0, -.35)
"sarcasmo":                                                          # mao na cintura, peso numa perna, cabeca tomba devagar
	andando(t); var z := macio(.0, .9, u); r("torso", -.07 + .02 * r1, .10, -.05); r("cabeca", -.06, -.10, .06 + .13 * z); r("uarmE", .28, 0, .80); r("farmE", -1.35, 0, -1.05); r("maoE", .3, 0, -.6); r("uarmD", -.10, 0, -.10); r("farmD", -.25, 0, .10); quadril.position.x += .035 * z
"indignado28":                                                       # peito avanca, uma mao na cintura e a outra cobra explicacao, dois golpes e para
	andando(t); var z := exp(-1.6 * u) * absf(sin(u * 8.0)); r("torso", .13 + .07 * z, .14, 0); r("cabeca", -.12 + .10 * z, -.10, -.09); r("uarmE", .28, 0, .80); r("farmE", -1.35, 0, -1.05); r("maoE", .3, 0, -.6); r("uarmD", -1.05 - .22 * z, 0, -.42); r("farmD", -.75 + .35 * z, 0, -.20); r("maoD", .75, 0, -.2)
"surpresa28":                                                        # corpo recua, ombros sobem, maos abrem na altura do peito
	andando(t); ombros = .05; r("torso", -.22 + .06 * macio(.2, .8, u), .05, 0); r("cabeca", .10, 0, .03); r("uarmE", -.50, 0, .52); r("farmE", -1.55, 0, .35); r("maoE", -.5, 0, .3); r("uarmD", -.62, 0, -.46); r("farmD", -1.45, 0, -.35); r("maoD", -.5, 0, -.3); quadril.position.z = -.05
"medo28":                                                            # encolhe e treme SO na chegada
	andando(t); var z := .020 * sin(t * 40) * exp(-2.6 * u); ombros = .06; r("torso", .22 + z, -.10, 0); r("cabeca", -.04 + z, .12, .05); dois(-.95 + z, -.12, -1.85, -.40); quadril.position.z = -.05
"cruza":                                                             # quem ouve de maos juntas
	andando(t); r("torso", -.04 + .02 * r1, .05, 0); dois(-.40, -.10, -1.00, -.62); r("maoE", .2, 0, .2); r("maoD", .2, 0, -.2)
'''
s = s[:i] + "".join("\t\t" + l + "\n" for l in novo.rstrip("\n").split("\n")) + s[i:]; open(p, "w").write(s)
