"""Cidade dentro da pia (WORLDS 3D V1.5). blender -b --factory-startup --python-exit-code 1 -P pia.py -- PASTA   -> PASTA/pia.glb
Coordenadas do palco: x direita, y cima, z para o sul (a torneira fica no norte, z negativo)."""
import sys, math, os
import bpy, numpy as np
O = {}; rnd = np.random.default_rng(4); A = np.array
hexa = lambda c: tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def poe(ob, mat, v, f, cor, liso=False):
    q = O.setdefault((ob, mat, liso), [[], [], [], 0]); v = np.asarray(v, float); c = np.asarray(cor, float); c = np.broadcast_to(c, (len(v), 3)) if c.ndim == 1 else c
    q[0].append(v); q[2].append(c); q[1] += [tuple(i + q[3] for i in x) for x in f]; q[3] += len(v)


def giro(a, eixo="y"):
    c, s = math.cos(a), math.sin(a); return A([[c, 0, s], [0, 1, 0], [-s, 0, c]]) if eixo == "y" else A([[c, -s, 0], [s, c, 0], [0, 0, 1]]) if eixo == "z" else A([[1, 0, 0], [0, c, -s], [0, s, c]])


def caixa(ob, c, t, cor, mat="pc_fosco", b=.05, g=None):
    h = A(t) / 2; b = min(b, *(h * .49)); V, ix = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = A([sx, sy, sz])
                for e in range(3): p = s * (h - b); p[e] = s[e] * h[e]; ix[sx, sy, sz, e] = len(V); V.append(p)
    F = []
    for e in range(3):
        u, w = (e + 1) % 3, (e + 2) % 3
        for s in (-1, 1):
            q = []
            for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0, 0, 0]; k[e], k[u], k[w] = s, a_, b_; q.append(ix[(*k, e)])
            F.append(q if s > 0 else q[::-1])
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                k0, k1 = [0, 0, 0], [0, 0, 0]; k0[e], k1[e] = -1, 1
                for k in (k0, k1): k[u], k[w] = a_, b_
                q = [ix[(*k0, u)], ix[(*k1, u)], ix[(*k1, w)], ix[(*k0, w)]]; F.append(q if a_ * b_ > 0 else q[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): q = [ix[sx, sy, sz, e] for e in range(3)]; F.append(q if sx * sy * sz > 0 else q[::-1])
    V = A(V); V = V @ g.T if g is not None else V; poe(ob, mat, V + A(c, float), F, hexa(cor) if isinstance(cor, str) else cor)


def torno(ob, perfil, em, cor, mat="pc_fosco", n=32, g=None, oval=(1, 1), onda=None, tampa=True):
    k = len(perfil); an = np.arange(n) * 2 * np.pi / n; V = []; C = []; c0 = hexa(cor) if isinstance(cor, str) else cor
    for i, p in enumerate(perfil):
        r = p[0] * (1 + (onda[0] * np.cos(an * onda[1]) * onda[2](p[1]) if onda else 0)); V += list(np.c_[r * np.cos(an) * oval[0], np.full(n, p[1]), r * np.sin(an) * oval[1]]); C += [hexa(p[2]) if len(p) > 2 else c0] * n
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k - 1) for j in range(n)]
    if tampa: F += [tuple(range(n)), tuple((k - 1) * n + j for j in range(n))[::-1]]
    V = A(V); V = V @ g.T if g is not None else V; poe(ob, mat, V + A(em, float), F, A(C), True)


def tubo(ob, P, r, cor, mat="pc_fosco", n=12):
    P = A(P, float); k = len(P); r = np.broadcast_to(r, k); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); V = []
    for i in range(k):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); an = np.arange(n) * 2 * np.pi / n; V += list(P[i] + r[i] * (np.cos(an)[:, None] * u + np.sin(an)[:, None] * w))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    poe(ob, mat, V, F, hexa(cor) if isinstance(cor, str) else cor, True)


F0 = "A_pia"
# ---------- a pia: chao, parede curva, borda e bancada
ax = lambda y: 21 + 4.85 * (1 - math.exp(-y / 3)) + .1 * y
def pia():
    n = 112; an = np.arange(n) * 2 * np.pi / n; P = [(.02, .02, .05, 1), (5, 4, .05, 1), (12, 9.5, .05, 1), (18, 14.4, .05, .97), (20.4, 16.4, .06, .90)] + [(ax(y), ax(y) - 4, y, .86 + .12 * min(1, y / 6)) for y in (.1, .35, .8, 1.5, 2.5, 4, 6, 8, 10, 12, 14, 16)]
    P += [(ax(17) + .1, ax(17) - 3.9, 16.9, 1), (28.0, 24.0, 17.45, 1), (28.8, 24.8, 17.7, 1), (31.5, 28.2, 17.75, 1), (32.4, 29.1, 17.55, .97), (32.7, 29.4, 17.0, .8)]
    V = []; C = []
    for a, b, y, k in P: V += list(np.c_[a * np.cos(an), np.full(n, y), b * np.sin(an)]); C += [(k * .985, k * .99, k)] * n
    poe(F0, "pc_cera", V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)], A(C), True)
    V = []
    for a, b in ((32.6, 29.3), (60, 60), (170, 150)): V += list(np.c_[a * np.cos(an), np.full(n, 17.05), b * np.sin(an)])
    poe(F0, "pc_marmore", V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)], hexa("8E8A86"), True)
    for p, t in (((0, 60, -46), (300, 100, 1)), ((-110, 60, 0), (1, 100, 240)), ((110, 60, 0), (1, 100, 240)), ((0, 60, 110), (300, 100, 1))): caixa(F0, p, t, "A9C3C6", "pc_azul", .01)
    # janela, espelho, prateleira, toalha
    caixa(F0, (-62, 58, -45), (38, 44, 1.6), "F4F1EA"); [caixa(F0, (-71.2 + 18.4 * i, 48.5 + 20 * j, -44), (16.4, 18, .6), "FFF6DE", "pc_luz") for i in (0, 1) for j in (0, 1)]
    caixa(F0, (8, 60, -45), (62, 46, 1.4), "D9D2C6", b=.5); caixa(F0, (8, 60, -44.2), (58, 42, .4), "DCEBEE", "pc_espelho")
    caixa(F0, (72, 52, -41), (38, 1.6, 9), "B98B5E"); [torno(F0, [(3 + i % 2, 0), (3.2 + i % 2, 9 + 2 * i), (1.4, 11 + 2 * i), (1.4, 14 + 2 * i)], (60 + 9 * i, 52.8, -41), c) for i, c in enumerate(("7FA79A", "E3C27A", "C9857A"))]
    caixa(F0, (109, 46, -4), (1.6, 46, 26), "D98E7A", b=.6); tubo(F0, [(107.5, 70, -22), (107.5, 70, 14)], .9, "C8CDD2", "pc_cromo")
    # higiene na borda
    torno(F0, [(4.6, 0), (5, .8), (5, 13), (4.2, 15), (2.0, 15.6), (2.0, 17)], (21, 17.6, -33), "E58F7B", n=40); torno(F0, [(1.2, 17), (1.2, 20), (2.0, 20.2), (2.0, 21.6)], (21, 17.6, -33), "C8CDD2", "pc_cromo"); tubo(F0, [(21, 38.4, -33), (19, 38.6, -31), (17.4, 37.6, -29.4)], .8, "C8CDD2", "pc_cromo"); caixa(F0, (21, 25.5, -28.2), (5.6, 6, .5), "FBF1E2", b=.2)
    torno(F0, [(2.6, 0, "D94B3D"), (2.8, 2.8, "D94B3D"), (2.8, 2.8, "F3F4F2"), (4.2, 5, "F3F4F2"), (4.6, 12, "F3F4F2"), (4.6, 12, "3E8FB8"), (4.8, 15, "3E8FB8"), (4.8, 15, "F3F4F2"), (5.0, 22, "F3F4F2")], (-21, 17.6, -33), "F3F4F2", oval=(1, .55))
    torno(F0, [(5.2, 0), (5.6, 14), (5.2, 14), (4.9, 1)], (-41, 17.1, -10), "BFD9DC", "pc_vidro2", n=40); g = giro(.18, "z"); caixa(F0, (-39.5, 30, -10), (1.6, 28, .9), "5FB58A", b=.4, g=g); caixa(F0, (-41.6, 45.5, -10), (2.2, 6, 1), "5FB58A", b=.4, g=g); caixa(F0, (-41.6, 45.5, -8.6), (1.9, 5.4, 2), "F4F6F4", b=.2, g=g)
    caixa(F0, (42, 18.4, -8), (13, 1.6, 19), "E9E4DA", b=.7); caixa(F0, (42, 21, -8), (9.5, 4.4, 15), "F0C6BE", b=1.6)
    caixa(F0, (38, 23, -32), (8, 12, 5), "C6A5D6", "pc_vidro2", b=1.2); torno(F0, [(1.6, 0), (1.6, 4.4)], (38, 29, -32), "D8B35A", "pc_cromo")
    # torneira
    M = "pc_cromo"; torno(F0, [(4.4, 0), (4.6, .5), (4.2, 1.2), (2.9, 1.8), (2.6, 3)], (0, 17.6, -31), "D5DADF", M, 48); a = np.linspace(0, np.pi * .86, 26); r = 8.6
    tubo(F0, [(0, 20, -31), (0, 24, -31)] + [(0, 26.5 + r * math.sin(x) * .92, -31 + r * 1.06 * (1 - math.cos(x))) for x in a] + [(0, 25.4, -13.2)], [2.3, 2.3] + [2.3 - .35 * i / 25 for i in range(26)] + [1.95], "D5DADF", M, 36)
    torno(F0, [(2.05, 0), (2.35, .1), (2.35, 1.5), (2.0, 1.7)], (0, 23.9, -13.0), "D5DADF", M, 40)
    for s in (-1, 1): torno(F0, [(2.5, 0), (2.6, .4), (1.6, 1.2), (1.4, 4), (2.2, 4.6), (2.2, 6)], (s * 10, 17.6, -30), "D5DADF", M, 36); [tubo(F0, [(s * 10 - 3.6 * math.cos(q), 22.9, -30 - 3.6 * math.sin(q)), (s * 10 + 3.6 * math.cos(q), 22.9, -30 + 3.6 * math.sin(q))], .7, "D5DADF", M) for q in (.4, .4 + np.pi / 2)]; torno(F0, [(1.2, 0), (1.2, .3)], (s * 10, 23.65, -30), "C9473C" if s < 0 else "3D76B8", n=24)
    # ralo no centro e saida de emergencia na parede leste
    torno(F0, [(4.35, 0), (4.35, .10), (3.8, .12), (3.8, .02)], (0, .02, -1), "C8CDD2", M, 56, tampa=False); torno(F0, [(3.8, .055), (3.79, .056)], (0, .0, -1), "17191D", n=48)
    for q in range(4): caixa(F0, (0, .10, -1), (7.7, .10, .42), "B9BFC6", M, .04, giro(q * np.pi / 4))
    an = np.linspace(0, 2 * np.pi, 41); tubo(F0, [(25.86, 8.2 + 1.85 * math.sin(x), 2 + 1.85 * math.cos(x)) for x in an], .26, "D5DADF", M, 14); torno(F0, [(1.86, -1.4), (1.86, .0), (1.84, .02)], (25.86, 8.2, 2), "0C0D10", n=36, g=giro(np.pi / 2, "z"))
    caixa(F0, (25.98, 10.95, 2), (.16, .95, 3.3), "2F8F5B", b=.06)


CORES = "E6D5BC A9BDB0 C7A79A B9C6D2 DCC491 CFC3D0 D8A98E BFCBB6".split()
def janela(x, y, z, lado, w=.85, h=1.05, cor="F3EEE4", sac=False):
    dx, dz = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "o": (-1, 0)}[lado]; t = lambda a, b, c: (a, b, c) if dz else (c, b, a); q = lambda k: (x + dx * k, y, z + dz * k)
    caixa(F0, q(.03), t(w + .22, h + .22, .10), cor, b=.02); caixa(F0, q(.07), t(w, h, .06), "5E7F96", "pc_vidro", .01); caixa(F0, q(.10), t(.05, h, .05), cor, b=.005); p = q(.12); caixa(F0, (p[0], y - h / 2 - .13, p[2]), t(w + .36, .09, .26), cor, b=.02)
    if sac: p = q(.32); caixa(F0, (p[0], y - h / 2 - .22, p[2]), t(w + .7, .12, .7), "D9D2C6", b=.03); p = q(.64); caixa(F0, (p[0], y - h / 2 + .30, p[2]), t(w + .7, .06, .06), "4A505A", b=.01); [caixa(F0, (p[0] + (i * .22 if dz else 0), y - h / 2 + .05, p[2] + (0 if dz else i * .22)), t(.04, .5, .04), "4A505A", b=.005) for i in range(-3, 4)]


def predio(x, z, w, d, h, cor, telhado="laje", loja=None, toldo="C9574A", topo=True):
    caixa(F0, (x, h / 2, z), (w, h, d), cor, b=.07); esc = tuple(c * .72 for c in hexa(cor)); caixa(F0, (x, .32, z), (w + .12, .64, d + .12), esc, b=.04); na = max(1, int((h - .4) // 2.05))
    for k in range(1, na): caixa(F0, (x, .5 + 2.05 * k, z), (w + .14, .12, d + .14), "EFE7DA", b=.03)
    for k in range(na):
        y = 1.5 + 2.05 * k
        for lado, larg in (("s", w), ("n", w), ("e", d), ("o", d)):
            m = max(1, int(larg // 1.65))
            for i in range(m):
                u = (i - (m - 1) / 2) * larg / m
                if k == 0 and lado == "s" and loja: continue
                if k == 0 and i == m // 2: # porta
                    p = {"s": (x + u, .95, z + d / 2 + .03), "n": (x + u, .95, z - d / 2 - .03), "e": (x + w / 2 + .03, .95, z + u), "o": (x - w / 2 - .03, .95, z + u)}[lado]; t = (1.0, 1.9, .12) if lado in "sn" else (.12, 1.9, 1.0); caixa(F0, p, tuple(q + .16 if q > .5 else q for q in t), "EFE7DA", b=.02); q = {"s": (0, .05), "n": (0, -.05), "e": (.05, 0), "o": (-.05, 0)}[lado]; caixa(F0, (p[0] + q[0], .93, p[2] + q[1]), t, ("7B4B36", "3F6B62", "8A3F38")[int(rnd.integers(3))], b=.03); continue
                p = {"s": (x + u, y, z + d / 2, "s"), "n": (x + u, y, z - d / 2, "n"), "e": (x + w / 2, y, z + u, "e"), "o": (x - w / 2, y, z + u, "o")}[lado]; janela(*p, sac=k > 0 and rnd.random() < .28)
                if rnd.random() < .14 and k: e = {"s": (.0, .3), "n": (0, -.3), "e": (.3, 0), "o": (-.3, 0)}[lado]; caixa(F0, (p[0] + e[0] + (.8 if lado in "sn" else 0), y - .4, p[2] + e[1] + (0 if lado in "sn" else .8)), (.6, .45, .5), "E3E5E4", b=.04)
    if loja:
        caixa(F0, (x, 1.12, z + d / 2 + .04), (w - .5, 1.75, .10), "F3EEE4", b=.02); caixa(F0, (x, 1.12, z + d / 2 + .08), (w - .8, 1.5, .08), "6E8FA3", "pc_vidro", .01); caixa(F0, (x + w * .28, 1.0, z + d / 2 + .12), (.95, 1.9, .10), "7B4B36", b=.03); g = giro(.42, "x"); nl = int((w - .3) / .42)
        for i in range(nl): caixa(F0, (x + (i - (nl - 1) / 2) * .42, 2.28, z + d / 2 + .55), (.42, .07, 1.25), toldo if i % 2 else "F6F0E4", b=.01, g=g)
        caixa(F0, (x, 2.95, z + d / 2 + .10), (min(w - .4, 4.6), .72, .16), "3B4048", b=.04)
    if telhado == "agua":
        for s in (-1, 1): L = d * .5 / math.cos(.62) + .35; caixa(F0, (x, h + d * .25 * math.tan(.62) - .02, z + s * d * .25), (w + .6, .16, L), "B5654A" if rnd.random() < .6 else "6F7F8C", b=.03, g=giro(s * .62, "x"))
        V = [(x - w / 2, h, z - d / 2), (x - w / 2, h, z + d / 2), (x - w / 2, h + d / 2 * math.tan(.62), z), (x + w / 2, h, z - d / 2), (x + w / 2, h, z + d / 2), (x + w / 2, h + d / 2 * math.tan(.62), z)]; poe(F0, "pc_fosco", V, [(0, 1, 2), (5, 4, 3)], hexa(cor))
    elif topo:
        for a, b, c, e in ((0, d / 2, w, .16), (0, -d / 2, w, .16), (w / 2, 0, .16, d), (-w / 2, 0, .16, d)): caixa(F0, (x + a, h + .22, z + b), (c + .16, .5, e + .16), "EFE7DA", b=.03)
        torno(F0, [(.62, 0), (.66, .1), (.60, 1.1), (.5, 1.2)], (x - w * .25, h + .3, z - d * .22), "D94B3D" if rnd.random() < .5 else "4E90A8", onda=(.03, 18, lambda y: 1)); [caixa(F0, (x - w * .25 + i * .4, h + .15, z - d * .22 + j * .4), (.1, .3, .1), "5A5F66", b=.01) for i in (-1, 1) for j in (-1, 1)]
        tubo(F0, [(x + w * .3, h, z - d * .3), (x + w * .3, h + 1.9, z - d * .3)], .035, "5A5F66", n=6); [tubo(F0, [(x + w * .3 - .4, h + 1.2 + i * .25, z - d * .3), (x + w * .3 + .4, h + 1.2 + i * .25, z - d * .3)], .02, "5A5F66", n=5) for i in range(3)]


def cidade():
    asf, cal = "6C7076", "BDB7AC"
    for c, t in (((0, .03, 9.8), (5.2, .062, 11.4)), ((-1, .028, 10.2), (30, .060, 2.0)), ((-9.6, .029, .4), (12, .061, 3.4)), ((9.2, .029, -3.6), (9, .061, 3.2)), ((0, .03, -8), (3.6, .062, 6))): caixa(F0, c, (t[0], t[1], t[2]), asf, "pc_rua", .01)
    for s in (-1, 1): caixa(F0, (s * 3.25, .045, 10.1), (1.3, .075, 11), cal, "pc_rua", .02)
    for i in range(7): caixa(F0, (0, .064, 5.2 + i * 1.6), (.16, .008, .85), "F1EBD8", b=.001)
    for i in range(5): caixa(F0, (-1.9 + i * .95, .064, 4.4), (.5, .008, 1.3), "F1EBD8", b=.001)
    L = [(-12, -8, 6, 5, 6.9, "E6D5BC", "laje", "x", "4E90A8"), (-17, -1.6, 3.6, 5, 5.0, "C7A79A", "agua"), (8, -10.2, 5, 4, 5.4, "B9C6D2", "agua"), (14.6, -7.6, 4.4, 4.4, 8.4, "DCC491", "laje"), (6.6, 8.9, 4.6, 4.6, 4.0, "A9BDB0", "laje", "x", "3F7C74"), (12.6, 10, 5, 3.8, 5.0, "D8A98E", "agua", "x"), (-13, 11.4, 5.4, 3.0, 5.6, "CFC3D0", "agua"), (-6.0, 11.8, 3.8, 4, 4.4, "DCC491", "agua", "x", "C9574A"), (-7.2, -12, 3.6, 3, 4.6, "BFCBB6", "agua"), (-17.4, 5.4, 3.4, 4.2, 6.2, "B9C6D2", "laje")]
    for q in L: predio(*q)
    predio(-11, 5.5, 8, 5, 4.4, "D9B9A0", "x", "x", "C9574A", topo=False); predio(13, 2, 6, 6, 6.6, "C9D2CE", "x", topo=False)          # laje da corda e predio alto
    for a, b, c, e, h in ((-11, 3.05, 8, .14, 4.4), (-14.95, 5.5, .14, 5, 4.4), (13, -.95, 6, .14, 6.6), (13, 4.95, 6, .14, 6.6)): caixa(F0, (a, h + .20, b), (c, .40, e), "EFE7DA", b=.03)
    caixa(F0, (-11, 4.41, 5.5), (7.7, .04, 4.7), "B9AFA3", b=.01); caixa(F0, (13, 6.61, 2), (5.8, .04, 5.8), "B9AFA3", b=.01)
    for x, z in ((-3.3, 6.2), (3.3, 13), (-3.3, 13.4), (3.4, 5.6), (-8, -3), (9, -5.6), (-15, 8.9), (15, 7)):   # postes de cotonete
        tubo(F0, [(x, 0, z), (x, 3.3, z)], .075, "E9EDF0", n=10); torno(F0, [(.10, 0), (.24, .12), (.27, .4), (.2, .72), (.06, .82)], (x, 3.2, z), "FBFAF6", n=14); torno(F0, [(.24, 0), (.27, .1), (.1, .2)], (x, 0, z), "8A9098", n=14)
    for x, z in ((-3.35, 8.6), (3.35, 9.6), (-5, -6), (8.4, -.6), (-15.6, -4.6)): caixa(F0, (x, .42, z), (.5, .09, 1.5), "A8754C", b=.03); [caixa(F0, (x, .2, z + k * .55), (.4, .4, .08), "4A505A", b=.01) for k in (-1, 1)]
    for x, z, c in ((-3.4, 11, "7FA06C"), (3.45, 7.4, "6D9468"), (-4.2, 3.4, "7FA06C"), (5.2, 3.2, "8AA874"), (-9, -10, "6D9468"), (3.8, -9.2, "7FA06C"), (10.6, 7, "7FA06C")):
        torno(F0, [(.38, 0), (.5, .7), (.42, .7)], (x, .05, z), "C98A62", n=18)
        for k in range(5): r = .42 + .16 * rnd.random(); torno(F0, [(.02, -r)] + [(r * math.cos(q), r * math.sin(q)) for q in np.linspace(-1.3, 1.3, 7)] + [(.02, r)], (x + .28 * math.cos(k * 1.26), 1.0 + .22 * (k % 3), z + .28 * math.sin(k * 1.26)), c, n=12)
    torno(F0, [(.20, 0), (.22, .1), (.15, .2), (.15, .95), (.21, 1.0), (.21, 1.08)], (-7.4, 4.42, 4.9), "8A9098", "pc_cromo", 20); torno(F0, [(.45, 0), (.45, .08)], (-7.4, 4.42, 4.9), "5A5F66", n=24)      # poste onde a corda faz a curva


def moveis():
    # shopping (origem no centro da tampa, y=0 no topo dela) e tampa de borracha
    s = "shopping"; caixa(s, (0, 1.5, -.9), (7.4, 3.0, 5.6), "E9E2D6", b=.10); caixa(s, (0, 4.7, -.9), (7.0, 3.6, 5.2), "E9E2D6", b=.12); caixa(s, (0, 2.62, 1.1), (7.8, .26, 4.0), "D3C8B8", b=.05)
    caixa(s, (0, 4.6, 1.72), (5.8, 2.7, .12), "6E9DB5", "pc_vidro", .02); [caixa(s, (x, 4.6, 1.80), (.12, 2.8, .10), "F6F0E4", b=.02) for x in (-2.9, -1.45, 0, 1.45, 2.9)]; caixa(s, (0, 1.35, 1.95), (5.4, 2.2, .12), "6E9DB5", "pc_vidro", .02); [caixa(s, (x, 1.35, 2.03), (.14, 2.3, .12), "F6F0E4", b=.02) for x in (-2.7, -.9, .9, 2.7)]
    caixa(s, (0, 7.15, 1.55), (6.2, 1.5, .4), "B23A34", b=.10); caixa(s, (0, 6.62, -.9), (7.3, .3, 5.5), "D9B25E", b=.06); [caixa(s, (x, 3.05, 3.0), (.09, .7, .09), "D9B25E", b=.02) for x in np.linspace(-3.8, 3.8, 9) if abs(x) > 1.0 or True]; caixa(s, (0, 3.42, 3.0), (7.8, .08, .12), "D9B25E", b=.02)
    for x in (-3.4, 3.4): torno(s, [(.24, 0), (.2, .2), (.2, 2.3), (.28, 2.5)], (x, 0, 2.7), "F6F0E4", n=20)
    for l in (-1, 1):
        for k in range(3):
            for j in range(2): caixa(s, (l * 3.52, 3.9 + 1.6 * j, -2.6 + 1.7 * k), (.10, 1.1, 1.1), "6E9DB5", "pc_vidro", .02)
    for i in range(12): torno(s, [(.02, -.09), (.09, 0), (.02, .09)], (-3 + i * .545, 7.98, 1.78), "FFE9A8", "pc_luz", n=8)
    torno("tampa", [(4.55, 0), (4.95, .10), (5.0, .55), (4.8, .80), (4.3, .86), (4.2, .80), (3.9, .80)], (0, 0, 0), "2E3034", "pc_borracha", 64); an = np.linspace(0, 2 * np.pi, 25); tubo("tampa", [(-4.75 - .42 + .42 * math.cos(q), .62 + .42 * math.sin(q), 1.2) for q in an], .09, "D5DADF", "pc_cromo", 10)
    # escova: deitada em +x, topo em y=0, cerdas para baixo na ponta
    e = "escova"; P = [(0, 1.3), (.6, 1.6), (4, 1.45), (8, 1.15), (11.6, .9), (12.8, 1.0), (13.4, 1.9), (17, 1.9), (17.3, 1.5)]
    for (a, wa), (b, wb) in zip(P, P[1:]):
        V = [(a, y, s * wa / 2) for y in (0, -.75) for s in (-1, 1)] + [(b, y, s * wb / 2) for y in (0, -.75) for s in (-1, 1)]; poe(e, "pc_plastico", V, [(0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)] + ([(0, 2, 3, 1)] if a == 0 else []) + ([(4, 5, 7, 6)] if b > 17 else []), hexa("3E8FB8" if a < 8 or a >= 12.8 else "F0C04A"))
    for i in range(7): caixa(e, (2 + i * .75, .03, 0), (.34, .10, 1.0), "F3F4F2", b=.03)
    for i in range(8):
        for j in range(5): caixa(e, (13.75 + i * .42, -1.32, -.72 + j * .36), (.30, 1.2, .27), "F4F6F4" if (i // 2) % 2 else "7CC4DD", "pc_cerda", .08)
    # cabelo do ralo: tufo com fios caidos (origem no centro do buraco)
    for i in range(230):
        q, r = rnd.random() * 6.28, 1.45 * math.sqrt(rnd.random()); a = A([.05, r * math.sin(q), r * math.cos(q)]); c = a + A([-.22 - .25 * rnd.random(), .3 * rnd.normal(), .3 * rnd.normal()]); sul = a[2] > .35; b = A([-.30 - .22 * rnd.random(), -.9 - 1.4 * rnd.random(), -1.12 + .17 * rnd.normal()]) if i < 74 and not sul else a + A([-.06, .45 * rnd.normal(), (.4 if sul else -.45) * abs(rnd.normal()) * (-1 if sul and rnd.random() < .6 else 1)])
        c = a + A([-.10, .3 * rnd.normal(), .3 * rnd.normal()]) if sul else c
        tubo("cabelo", [(1 - u) ** 2 * a + 2 * u * (1 - u) * c + u * u * b + A([0, .06 * math.sin(u * 9 + i), .07 * math.sin(u * 7 + i * 2)]) for u in np.linspace(0, 1, 9)], np.linspace(.060, .022, 9), ("3A2A22", "4B362A", "2C2220")[i % 3], "pc_cabelo", 6)
    # alicate (origem no cabo, bico em -y)
    for s in (-1, 1): tubo("alicate", [(s * .10, .22, 0), (s * .11, .05, 0), (s * .03, -.12, 0)], .032, "C9473C", n=8); tubo("alicate", [(s * .03, -.10, 0), (s * .055, -.20, 0), (s * .02, -.34, 0)], [.04, .038, .018], "AEB6BE", "pc_cromo", 8)
    torno("alicate", [(.05, -.04), (.05, .04)], (0, -.12, 0), "8A9098", "pc_cromo", 12, giro(np.pi / 2, "x"))
    for k, c in enumerate(("C9473C", "D9B25E", "3F7C94")):                    # tampinhas-barco
        torno(f"tampinha{k}", [(.9, 0, c), (1.12, .06, c), (1.22, .30, c), (1.40, .66, c), (1.44, .70, c), (1.36, .70, "D5DADF"), (1.16, .30, "C3C9CF"), (1.05, .12, "B4BBC2"), (.02, .12, "B4BBC2")], (0, 0, 0), c, "pc_plastico", 84, onda=(.035, 21, lambda y: min(1, y * 1.6)))
    tubo("remo", [(0, 0, 0), (0, 1.9, 0)], .035, "E9EDF0", n=8); [torno("remo", [(.05, 0), (.13, .08), (.14, .24), (.05, .36)], (0, y, 0), "FBFAF6", n=12) for y in (-.25, 1.85)]
    r = np.linspace(-np.pi / 2, np.pi / 2, 13); torno("gota", [(max(.003, math.cos(q)), math.sin(q)) for q in r], (0, 0, 0), "8FD0E6", "pc_gota", 20)
    torno("gotona", [(max(.003, math.cos(q)), math.sin(q)) for q in r[:7]] + [(1.0 * (1 - u) ** .9 + .001, u * 2.1) for u in np.linspace(.08, 1, 9)], (0, 0, 0), "8FD0E6", "pc_gota", 32)
    torno("jato", [(1.0, 0), (1.0, .25), (1.0, .5), (1.0, .75), (1.0, 1)], (0, 0, 0), "BFE6F2", "pc_jato", 32)
    n = 96; an = np.arange(n) * 2 * np.pi / n; R_ = [0.0, .06, .12, .2, .28, .36, .44, .52, .6, .68, .76, .84, .92, .97, 1.0]; V = []; [V.extend(np.c_[q * np.cos(an), np.zeros(n), q * np.sin(an)]) for q in R_]; poe("agua", "pc_agua", V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(R_) - 1) for j in range(n)], (.3, .7, .8), True)
    torno("bola", [(max(.003, math.cos(q)), math.sin(q)) for q in r], (0, 0, 0), "3A3E45", "pc_cromo", 28); caixa("nota", (0, 0, 0), (.42, .015, .20), "7FB07A", b=.004); caixa("nota", (0, .009, 0), (.16, .006, .13), "DCEBD0", b=.002)
    caixa("balcao", (0, .5, 0), (2.2, 1.0, .7), "A8754C", b=.05); caixa("balcao", (0, 1.03, 0), (2.4, .08, .85), "E9E2D6", b=.03); caixa("letreiro", (0, 0, 0), (4.4, 1.0, .16), "2F5F7A", b=.05); caixa("caixote", (0, .35, 0), (.8, .7, .8), "B98B5E", b=.04); caixa("caixote", (0, .35, 0), (.84, .12, .84), "8F6840", b=.02)
    for i in range(6): caixa(f"caco{i % 3}", (0, 0, 0), (.9 + .4 * (i % 3), .7, .6 + .3 * (i % 2)), ("E9E2D6", "D9B25E", "6E9DB5")[i % 3], b=.06, g=giro(i * .7, "z")) if i < 3 else None


pia(); cidade(); moveis()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
nomes = {}
for (ob, mat, liso), (V, F, C, _) in O.items(): nomes.setdefault(ob, []).append((mat, liso, np.concatenate(V), F, np.concatenate(C)))
tot = 0
for ob, L in nomes.items():
    me = bpy.data.meshes.new(ob); V = np.concatenate([q[2] for q in L]); C = np.concatenate([q[4] for q in L]); F = []; mi = []; li = []; k = 0; ms = []
    for mat, liso, v, f, _ in L:
        if mat not in ms: ms.append(mat)
        F += [tuple(i + k for i in x) for x in f]; mi += [ms.index(mat)] * len(f); li += [liso] * len(f); k += len(v)
    me.from_pydata(np.c_[V[:, 0], -V[:, 2], V[:, 1]].tolist(), [], F); me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", li)
    for m in ms: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    a = me.color_attributes.new("cor", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel()); me.color_attributes.active_color = a; me.update()
    o = bpy.data.objects.new(ob, me); bpy.context.scene.collection.objects.link(o); me.calc_loop_triangles(); tot += len(me.loop_triangles)
s = sys.argv[sys.argv.index("--") + 1]; os.makedirs(s, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=s + "/pia.glb", export_format="GLB", export_yup=True, export_apply=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_texcoords=False, export_animations=False)
print("PIA", len(nomes), "objetos", tot, "triangulos", os.path.getsize(s + "/pia.glb") // 1024, "KB")
