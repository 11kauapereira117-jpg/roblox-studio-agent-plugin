"""Gigante que mora do lado de fora: mao com dedos articulados (13 poses, de aberta a pinca), manga, cabeca com olhos que giram, palpebra, bocas.
blender -b --factory-startup --python-exit-code 1 -P gigante18.py -- PASTA -> gigante.glb. Olha para -z (para dentro do mundo pequeno). 1 unidade = 1 metro da cidade."""
import os, sys, math
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v17"]
from forma17 import *
import bpy
V3 = lambda *p: A(p, float); mist = lambda a, b, u: A(hexa(a)) * (1 - u) + A(hexa(b)) * u
PELE, ROSA, CABELO, PIJAMA, CREME = "F2BC98", "DE7F63", "C9602A", "1F6E86", "F6E7C6"


def solda(partes, voxel, suave=8, fator=.5):
    """Une bolas e capsulas numa pele so. partes = [(P, raios)] ou [(centro, (rx, ry, rz))]"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    O2 = dict(O); O.clear()
    for p in partes:
        if len(p) == 2 and np.ndim(p[0]) == 1: bola("s", p[0], 1.0, "FFFFFF", "x", 28, p[1])
        else:
            P, r = A(p[0], float), np.broadcast_to(p[1], len(p[0])); tubo("s", P, r, "FFFFFF", "x", 20); [bola("s", q, k, "FFFFFF", "x", 20) for q, k in zip(P, r)]
    V = []; F = []; k = 0
    for (v, f, _, _) in O.values(): v = np.concatenate(v); V.append(v); F += [tuple(i + k for i in x) for x in f]; k += len(v)
    O.clear(); O.update(O2); me = bpy.data.meshes.new("s"); me.from_pydata(np.concatenate(V).tolist(), [], F); o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; m = o.modifiers.new("s", "SMOOTH"); m.iterations = suave; m.factor = fator
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get("co", v); return v.reshape(-1, 3), [tuple(p.vertices) for p in e.polygons]


def fora(V, F, c=None):
    """Vira cada face para longe do centro c (ou do eixo z, se c=None)."""
    V = A(V, float); R = []
    for f in F: q = V[list(f)]; m = q.mean(0); n = np.cross(q[1] - q[0], q[2] - q[1]); d = m - A(c, float) if c is not None else A([m[0], m[1], 0]); R.append(f if n @ d > 0 else f[::-1])
    return V, R


# ---------- mao direita, palma para baixo, dedos para -z. q = 0 aberta e ameacadora, 1 = pinca
DEDOS = {"ind": ((-2.05, .10, -4.1), (2.3, 1.55, 1.15), .70, -.13), "med": ((-.70, .28, -4.4), (2.6, 1.75, 1.2), .72, -.03), "ane": ((.70, .18, -4.2), (2.4, 1.6, 1.1), .68, .08), "min": ((1.95, -.05, -3.7), (1.85, 1.25, .95), .60, .20)}
POSE = {"ind": ((-8, 30, 26), (48, 46, 26)), "med": ((-14, 32, 26), (44, 52, 24)), "ane": ((-10, 36, 28), (40, 46, 34)), "min": ((-2, 34, 30), (30, 44, 36))}
POLEGAR = ([(-1.6, -.5, -1.0), (-3.3, -1.0, -2.1), (-4.5, -1.6, -3.5), (-5.1, -2.1, -4.7)], [(-1.6, -.5, -1.0), (-2.7, -1.8, -2.3), (-2.5, -3.15, -3.5), (-2.0, -4.25, -4.05)])
PINCA = (-1.95, -4.35, -4.75)                                                # onde os dedos se encontram


def dedo(n, q):
    b, L, r, ab = DEDOS[n]; P = [V3(*b)]; th = 0; ab = ab * (1.9 * (1 - q) + .35 * q)
    for i in range(3): th += math.radians(POSE[n][0][i] * (1 - q) + POSE[n][1][i] * q); P.append(P[-1] + L[i] * V3(math.sin(ab) * math.cos(th * .5), -math.sin(th), -math.cos(th)))
    return P, [r * 1.06, r, r * .95, r * .80]


def mao(k, q):
    nome = f"mao_{k}"; partes = []; D = {n: dedo(n, q) for n in DEDOS}; pol = [V3(*a) * (1 - q) + V3(*b) * q for a, b in zip(*POLEGAR)]
    for n, (P, r) in D.items():
        u = np.linspace(0, 1, 9); Q = [np.array([np.interp(t * 3, range(4), [p[e] for p in P]) for e in range(3)]) for t in u]; partes.append((Q, np.interp(u * 3, range(4), r))); partes.append(([V3(P[0][0] * .55, -.05, -.4), P[0]], [1.20, .98]))
    partes += [(pol, [1.05, .86, .78, .64]), ((-1.35, -.75, -2.0), (1.35, 1.05, 1.7)), ((1.35, -.55, -1.7), (1.15, .95, 1.7)), ([V3(0, 0, -.2), V3(0, .15, 2.6)], [1.62, 1.55])]
    v, F = solda(partes, .15, 7); c = np.tile(A(hexa(PELE)), (len(v), 1))
    def tinge(p, r, cor, f): d = np.linalg.norm(v - p, axis=1); w = (f * np.clip(1 - d / r, 0, 1) ** 1.3)[:, None]; c[:] = c * (1 - w) + A(hexa(cor)) * w
    for P, r in list(D.values()) + [(pol, [1, .9, .8, .62])]:
        tinge(P[3], 1.15, ROSA, .75); [tinge(P[i] + V3(0, r[i] * .8, 0), .8, ROSA, .42) for i in (1, 2)]; [tinge(P[i] - V3(0, r[i] * .8, 0), .55, "B5674A", .55) for i in (1, 2)]
    tinge(V3(-1.4, -1.7, -2.0), 1.8, ROSA, .35); poe(nome, "m18_pele", v, F, c, True)
    for P, r in list(D.values()) + [(pol, [1, .9, .8, .62])]:                # unhas
        t = P[3] - P[2]; t /= np.linalg.norm(t); lado = np.cross(t, V3(0, 1, 0)) if abs(t[1]) < .95 else V3(1, 0, 0); lado /= np.linalg.norm(lado); up = np.cross(lado, t); up = up if up[1] + (-up[2]) * .4 > 0 else -up
        if P is pol: up = V3(-.55, .35, .75) * (1) ; up -= t * (up @ t); up /= np.linalg.norm(up); lado = np.cross(up, t)
        g = np.stack([lado, up, t], 1); bola(nome, P[3] - t * r[3] * .02 + up * r[3] * .74, r[3], "F3C2B0", "m18_unha", 18, (.62, .42, .70), g)


def manga():
    """Do punho (0,0,0) ate o ombro, ao longo de +z."""
    n = 60; an = np.arange(n) * 2 * np.pi / n; V = []; C = []; Z = np.r_[np.linspace(.6, 3.2, 10), np.linspace(3.4, 34, 80)]
    for z in Z:
        pun = z < 3.3; r = (2.28 + .16 * math.sin((z - .6) / 2.6 * math.pi)) if pun else 2.45 + 1.7 * (1 - math.exp(-(z - 3.3) / 9)); dob = 0 if pun else .16 * math.sin(z * 1.9) * math.exp(-(z - 3.3) / 16) + .10 * math.sin(z * .8 + 1)
        for a in an: k = r + dob * (1 + .8 * math.sin(a * 2 + z * .5)) + (.05 * math.cos(a * 22) if pun else 0); V.append((k * math.cos(a), k * math.sin(a) * .94, z)); li = (math.sin(a * 9) > .35) and not pun; C.append(hexa(CREME) if li or pun and 1.6 < z < 2.2 else (hexa("174F66") if pun else hexa(PIJAMA)))
    m = len(Z); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n)[::-1] for i in range(m - 1) for j in range(n)]; poe("manga", "m18_pijama", *fora(V, F), A(C), True)
    a = np.linspace(0, 2 * np.pi, 41); tubo("manga", [(2.22 * math.cos(q), 2.10 * math.sin(q), .62) for q in a], .20, "174F66", "m18_pijama", 10)


def mecha(a, b, c, r, cor):
    a, b, c = map(A, (a, b, c)); u = np.linspace(0, 1, 12); P = [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for t in u]; tubo("g_cabeca", P, r * np.clip((1 - u) ** .7 * (.82 + .5 * np.sin(np.pi * np.clip(u * 1.25, 0, 1))), .02, 2), cor, "m16_cabelo", 14)


def cabeca():
    """Centro da cabeca na origem; rosto para -z; 12 m de largura."""
    olho = [V3(s * 2.45, .55, -4.55) for s in (-1, 1)]
    v, F = solda([((0, 1.2, .3), (6.0, 6.1, 5.6)), ((0, -2.4, -.6), (4.9, 3.6, 4.7)), ((-3.2, -2.2, -2.9), (2.4, 2.1, 2.0)), ((3.2, -2.2, -2.9), (2.4, 2.1, 2.0)), ((0, -1.35, -5.55), (1.0, .85, .95)), ((-6.0, -.2, .3), (.75, 1.6, 1.25)), ((6.0, -.2, .3), (.75, 1.6, 1.25)), ([V3(0, -4, .8), V3(0, -9.5, 1.6)], [2.6, 3.0])], .22, 10)
    c = np.tile(A(hexa(PELE)), (len(v), 1))
    def tinge(p, r, cor, f, e=1.3): d = np.linalg.norm(v - A(p), axis=1); w = (f * np.clip(1 - d / r, 0, 1) ** e)[:, None]; c[:] = c * (1 - w) + A(hexa(cor)) * w
    [tinge((s * 3.9, -1.9, -4.2), 2.6, "E2694F", .70) for s in (-1, 1)]; tinge((0, -1.3, -6.4), 1.5, "E2694F", .60); [tinge((s * 6.5, -.2, .2), 1.6, ROSA, .75) for s in (-1, 1)]; [tinge(o, 2.3, "C77B5E", .45, .8) for o in olho]; tinge((0, -4.6, -4.4), 1.6, ROSA, .3)
    poe("g_cabeca", "m18_pele", v, F, c, True); r = np.random.default_rng(3)
    for s in (-1, 1):                                                        # sardas
        for i in range(9): x, y = s * (2.4 + 2.2 * r.random()), -1.15 - 1.5 * r.random(); d = np.abs(v[:, 0] - x) + np.abs(v[:, 1] - y) + 9 * (v[:, 2] > 0); p = v[d.argmin()]; bola("g_cabeca", p, .15 + .07 * r.random(), "B5603C", "m18_pele", 8, (1, 1, .35))
    for s in (-1, 1): a = np.linspace(-1, 1, 9); tubo("g_sobr", [(s * (2.55 + q * 1.35), 3.25 - .42 * q * q + .16 * q, -5.05 + .28 * q * q + .20 * q) for q in a], .36 * np.sqrt(np.clip(1.15 - a * a, .05, 1)), "9A4218", "m16_cabelo", 10)
    # cabelo de quem acabou de acordar
    n = 34; an = np.arange(n) * 2 * np.pi / n; L = []
    for t in np.linspace(0, 1, 12):
        for q in an: fr = max(0, math.sin(q)); b = 1.0 - 2.6 * (1 - fr) + 2.1 * fr; y = b + (7.7 - b) * math.sin(t * math.pi / 2); k = math.cos(t * math.pi / 2) ** .60; L.append((6.35 * math.cos(q) * k, y, .5 - 5.9 * math.sin(q) * k))
    poe("g_cabeca", "m16_cabelo", *fora(L, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(11) for j in range(n)] + [tuple(11 * n + j for j in range(n))[::-1]], (0, 1, .4)), hexa(CABELO), True)
    for i in range(74):
        q = i * 2.39996; k = math.sqrt((i + .5) / 74); x, z = 6.1 * k * math.cos(q), 5.6 * k * math.sin(q) + .4; y = 1.0 + 6.4 * math.sqrt(max(0, 1 - .93 * k * k)); fo = V3(x, max(0, y - 1.5) * 1.1, z); fo /= np.linalg.norm(fo); g = V3(math.sin(i * 1.7), .4 + .5 * math.sin(i), math.cos(i * 2.3)); L_ = 1.0 + 1.0 * r.random()
        if z < -2.6 and y < 5.0: continue
        a = V3(x, y, z); mecha(a - fo * 1.5, a + fo * L_ * .8 + g * .3, a + fo * L_ * .8 + g * 1.7, 1.25 + .45 * r.random(), mist(CABELO, "EE8A3C", r.random() * .6))
    for x, dx in ((-3.0, -1.2), (-1.4, .6), (.3, 1.9), (2.0, 1.6), (3.6, 1.0)): mecha((x * .8, 6.6, -1.9), (x + dx * .3, 7.0, -6.3), (x + dx, 4.2, -5.75), 1.15, mist(CABELO, "EE8A3C", .35))
    # olho: gira em volta do proprio centro
    m = 40; k = 26; V = []; C = []
    for i in range(k + 1):
        t = math.pi * i / k
        for j in range(m): a = 2 * math.pi * j / m; V.append((1.85 * math.sin(t) * math.cos(a), 1.85 * math.sin(t) * math.sin(a), -1.85 * math.cos(t))); C.append(hexa("120C0A") if t < .34 else mist("2E7E5E", "7ED08A", min(1, max(0, (t - .34) / .30)) * (.6 + .4 * math.sin(a - 2.2))) if t < .68 else hexa("12352B") if t < .76 else hexa("FBF6EC"))
    poe("g_olho", "m18_olho", *fora(V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k) for j in range(m)], (0, 0, 0)), A(C), True)
    bola("g_brilho", (-.62, .72, -1.72), .40, "FFFFFF", "m16_luz", 14); bola("g_brilho", (.55, -.55, -1.76), .18, "FFFFFF", "m16_luz", 10)
    V = []; m = 32; k = 12                                                   # palpebra: meia casca; girar em x fecha
    for i in range(k + 1):
        t = (math.pi / 2) * i / k
        for j in range(m): a = 2 * math.pi * j / m; V.append((1.98 * math.sin(t) * math.cos(a), 1.98 * math.cos(t), 1.98 * math.sin(t) * math.sin(a)))
    poe("g_palpebra", "m18_palpebra", *fora(V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k) for j in range(m)], (0, 0, 0)), mist(PELE, ROSA, .30), True); a = np.linspace(0, 2 * np.pi, 33); tubo("g_palpebra", [(1.99 * math.cos(q), 0, 1.99 * math.sin(q)) for q in a], .10, "7A3218", "m16_cabelo", 8)
    # bocas
    def curva(nome, f, r, cor, mat="m18_unha"): a = np.linspace(-1, 1, 21); tubo(nome, [f(q) for q in a], r, cor, mat, 10)
    curva("g_boca_riso", lambda q: (q * 2.0, -3.45 + .75 * q * q, -5.42 + .62 * q * q), .16, "8E3A30")
    bola("g_boca_o", (0, -3.7, -5.05), 1.0, "5A1C1E", "m18_unha", 24, (1.0, 1.15, .55)); a = np.linspace(0, 2 * np.pi, 33); tubo("g_boca_o", [(1.02 * math.cos(q), -3.7 + 1.17 * math.sin(q), -5.42 + .10 * abs(math.cos(q))) for q in a], .20, "CF6A58", "m18_unha", 10); bola("g_boca_o", (0, -4.2, -5.30), .55, "D8655E", "m18_unha", 14, (1.1, .6, .5))
    curva("g_boca_eca", lambda q: (q * 1.9, -3.75 - .45 * q * q + .16 * math.sin(q * 12), -5.45 + .55 * q * q), .19, "8E3A30"); bola("g_boca_eca", (.35, -4.35, -5.62), .62, "E07A72", "m18_unha", 16, (1, 1.15, .45))


def corpo():
    """Ombros de pijama; mesma origem da cabeca."""
    v, F = solda([((0, -13.5, 2.5), (8.4, 6.2, 5.2)), ((-7.0, -12.5, 2.3), (3.6, 3.6, 3.6)), ((7.0, -12.5, 2.3), (3.6, 3.6, 3.6)), ((0, -24, 2.6), (8.0, 12, 5.2))], .24, 14); li = np.clip(np.sin(v[:, 0] * 2.6) * 3 - .5, 0, 1); poe("g_corpo", "m18_pijama", v, F, A(hexa(PIJAMA)) * (1 - li[:, None]) + A(hexa(CREME)) * li[:, None], True)
    for s in (-1, 1): grade("g_corpo", lambda u, w, s=s: (s * (.25 + 3.3 * u), -7.9 - 2.3 * w - .3 * u, -2.0 - 1.6 * w + 2.6 * u * u), 8, 6, "F3DFB4", "m18_pano2"); [bola("g_corpo", (0, y, -2.95 - .10 * i), .42, "F2A93B", "m16_plastico", 16, (1, 1, .5)) for i, y in enumerate((-11.0, -13.6, -16.2))]
    tubo("g_corpo", [(7.4, -12.5, 2.0), (9.6, -17, .5), (9.0, -24, -1)], [3.4, 3.0, 2.8], PIJAMA, "m18_pijama", 26)


N = 13
if __name__ == "__main__":
    for k in range(N): mao(k, k / (N - 1))
    manga(); cabeca(); corpo(); exporta("gigante")
