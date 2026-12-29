"""EFEITOS DE DESENHO ANIMADO do motor 2: Portal, Estrelas, amasso de cabeca e queda de cara. Uso: ver LEIA.md."""
from estudio2 import *; from atua2 import sua; from corpo2 import eu, un, rot
def tremor(t, t0, f, am): return np.exp(-(t - t0) * am) * np.cos((t - t0) * f) if t > t0 else 0.          # mola que assenta depois da pancada
PIVO = np.array([0, 0, .62])
def brilho():
    if "mag" not in MAT:
        m = bpy.data.materials.new("mag"); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]; at = n.nodes.new("ShaderNodeAttribute"); at.attribute_name = "cor"; n.links.new(at.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.25; b.inputs["Base Color"].default_value = (0, 0, 0, 1); MAT["mag"] = m
    return "mag"
class Portal:                                                                # disco de luz girando; vive(t, raio) por quadro ; corta = funcao para Ator.corta (some com o que ainda esta do outro lado)
    def __init__(s, onde, sai, cores=("2A1A8C", "B04CFF", "7FF6FF", "8CEBFF"), n=60):
        brilho(); s.o, s.n, s.c = np.asarray(onde, float), un(np.asarray(sai, float)), [hx(c) for c in cores]; s.x = np.array([1., 0, 0]); s.y = np.cross(s.n, s.x); K, J = 96, 26; an, ra = np.meshgrid(np.linspace(0, 2 * np.pi, K, endpoint=False), np.linspace(.02, 1, J)); s.an, s.ra = an.ravel(), ra.ravel()
        s.F = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(J - 1) for j in range(K)]; s.d = objeto("portal", np.zeros((K * J, 3)), s.F, MAT["mag"], np.ones((K * J, 3))); s.fa = np.random.default_rng(5).uniform(size=(n, 4)); s.FF = [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(n)]; s.g = objeto("faisca", np.zeros((n * 4, 3)), s.FF, MAT["mag"], np.ones((n * 4, 3)), liso=False); s.l = luz("AREA", s.o + s.n * .1, s.o + s.n, 1, "B48CFF", .9)
    def vive(s, t, R):
        an, ra = s.an, s.ra; r = max(R, .001); w = r + (.035 * np.sin(an * 5 + t * 6) * min(1, r) + .02 * np.sin(an * 9 - t * 8)) * ra ** 3; V = s.o + np.outer(np.cos(an) * ra * w, s.x) + np.outer(np.sin(an) * ra * w, s.y) + np.outer(.02 * np.sin(an * 3 + t * 5) * ra - .16 * (1 - ra) ** 2, s.n)
        a, b, mi_, bo = s.c; sp = np.sin(an * 3 + ra * 9 - t * 7.5) * .5 + .5; br = np.clip((ra - .86) / .1, 0, 1); mi = np.clip(1 - ra * 2.4, 0, 1); C = np.outer(1 - sp, a) + np.outer(sp, b); C = C * (1 - mi)[:, None] + np.outer(mi, mi_); C = C * (1 - br)[:, None] + np.outer(br * (1.3 + .5 * np.sin(an * 7 - t * 11)), bo); encha(s.d, V, s.F, C); s.d.hide_render = R < .01; s.l.data.energy = 26 * max(0, R); V, C = [], []
        for i, f in enumerate(s.fa):
            u = (f[0] + t * (.7 + f[1])) % 1; g = f[2] * 6.28 + t * (2 + 2 * f[1]); p = s.o + (s.x * np.cos(g) + s.y * np.sin(g)) * max(R, 0) * (1 + .5 * u) + s.n * (.5 * u * f[3]); z = .022 * (1 - u) * (R > .05); k = np.array([0, 0, 1.]); V += [p - s.x * z * .5, p - k * z, p + s.x * z * .5, p + k * z]; C += [hx(("8CEBFF", "D9A0FF", "FFF3B0")[i % 3]) * 1.6] * 4
        encha(s.g, np.array(V), s.FF, np.array(C))
    def corta(s, v):
        d = (v - s.o) @ s.n
        if d.max() < .03: return v * 0 - [0, 0, 6]
        return v + np.outer(np.clip(-.005 - d, 0, None) * (d < -.005), s.n) - np.outer((d < -.005) * .02, s.n)
class Estrelas:                                                              # tonto: vive(t, centro_da_cabeca, quanto 0..1)
    def __init__(s, n=5): brilho(); s.n = n; s.F = [(i * 11, i * 11 + 1 + b, i * 11 + 1 + (b + 1) % 10, i * 11 + 1 + (b + 1) % 10) for i in range(n) for b in range(10)]; s.o = objeto("estrelas", np.zeros((n * 11, 3)), s.F, MAT["mag"], np.ones((n * 11, 3)), liso=False)
    def vive(s, t, c, q, raio=.34, alto=.20):
        V = []
        for i in range(s.n):
            g = i * 2 * np.pi / s.n + t * 4.2; p = np.asarray(c, float) + [np.cos(g) * raio, np.sin(g) * raio * .76, alto + .02 * np.sin(g * 2)]; V += [p]
            for b in range(10): r = (.040 * q + .0001) * (1 if b % 2 == 0 else .45); h = b * np.pi / 5 + t * 3; V += [p + [np.sin(h) * r, 0, np.cos(h) * r]]
        encha(s.o, np.array(V), s.F, hx("FFD21F")); s.o.hide_render = q < .02
def prato(t, t0, k=1.): w = 1 + .10 * tremor(t, t0, 24, 3); return (1 + .75 * k * w, 1 - .76 * k, 1 + .60 * k * (2 - w))     # q["esc_cab"]: rosto achatado como prato
def desamassa(t, t0): v = tremor(t, t0, 27, 5.5); return (1 - .20 * v, 1 + .55 * v, 1 - .14 * v)                       # volta ao normal com mola
def sanfona(t, t0): v = 1 - .28 * tremor(t, t0, 28, 5); return (1 + .46 * v, 1 + .22 * v, 1 - .47 * v)                 # peso caiu na cabeca
def cai_de_cara(at, q, t, t_solta, t_bate, alto, giro=76., tomba=.67):       # poe q["mundo"] e q["esc_cab"]: despenca, bate o rosto exatamente no chao, balanca e tomba
    im = max(0, t - t_bate); sq = 0 if t < t_bate else 1 - .20 * tremor(t, t_bate, 34, 6); tb = sua(t_bate + tomba, t_bate + tomba + .53, t); g = 180 - 92 * tb ** 1.7 + 6 * np.sin(im * 13) * sua(.17, .42, im) * (1 - tb)
    q["esc_cab"] = (1 + .72 * sq, 1 - .76 * sq, 1 + .62 * sq) if im else (.9, 1.18, .92); q["esc"] = np.ones(3) + np.array([.16, .16, -.22]) * tremor(t, t_bate, 26, 6) if im else (.93, .93, 1.12); q["cabeca"] = np.array([-72. + 66 * tb, 0, 0])
    A = rot(np.radians(giro), (0, 0, 1)) @ eu([g, 0, 0]); q["mundo"] = (A, PIVO, np.zeros(3)); at.c.pose(q); p = at.c.T["cabeca"] + at.c.M["cabeca"] @ np.array([0, -.155, .10]); d = np.array([-p[0], -p[1], .004 - p[2]]); d[2] += max(0, .125 - at.c.T["bacia"][2] - d[2]) * (tb > 0); h = 0 if im else alto * (1 - np.clip((t - t_solta) / (t_bate - t_solta), 0, 1) ** 2); q["mundo"] = (A, PIVO, d + [0, 0, h]); return q
