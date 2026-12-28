"""MOTOR 2: corpo continuo, com maos de quatro dedos, roupa em pecas e cabelo em mechas. python gente2.py SAIDA [NOME...] -> SAIDA/NOME.npz
Cada peca: v (repouso), f (quads/tris), w (peso por osso), mat (nome), cor. Rosto nao fica aqui: e refeito a cada quadro em rosto2.py. Unidade metro, z para cima, frente = -y."""
import sys, os, numpy as np
OSSOS = ["bacia", "cintura", "peito", "pescoco", "cabeca"] + [o + l for l in "ED" for o in ("clav", "braco", "ante", "mao", "d1a", "d1b", "d2a", "d2b", "d3a", "d3b", "pola", "polb", "coxa", "canela", "pe", "bico")]
I = {n: i for i, n in enumerate(OSSOS)}
PAI = {"bacia": None, "cintura": "bacia", "peito": "cintura", "pescoco": "peito", "cabeca": "pescoco"}
for l in "ED":
    PAI.update({"clav" + l: "peito", "braco" + l: "clav" + l, "ante" + l: "braco" + l, "mao" + l: "ante" + l, "coxa" + l: "bacia", "canela" + l: "coxa" + l, "pe" + l: "canela" + l, "bico" + l: "pe" + l, "pola" + l: "mao" + l, "polb" + l: "pola" + l})
    for d in "123": PAI["d" + d + "a" + l] = "mao" + l; PAI["d" + d + "b" + l] = "d" + d + "a" + l
FICHA = {   # alt = altura das pernas/tronco; lar = largura; bar = barriga; cab = tamanho da cabeca
    "TEO": dict(alt=1.0, lar=1.0, bar=.0, cab=1.0, pele="E9B58F", blusa="06A59B", calca="33456B", tenis="F4F2EA", sola="12A894", cabelo="5A3420", iris="6B3F1D", bone=1, faixa=1, oculos="F7F6F0", larg=1.0, alto=1.0),
    "DUDU": dict(alt=1.10, lar=1.24, bar=.055, cab=1.04, pele="B97B50", blusa="E08A2C", calca="3B4A6B", tenis="C7423A", sola="F1ECE0", cabelo="1F1512", iris="3A2212", bone=0, faixa=0, oculos=None, larg=1.10, alto=.95),
    "JANA": dict(alt=1.06, lar=.90, bar=.0, cab=1.0, pele="8A5436", blusa="F2C230", calca="7A4FA0", tenis="F4F2EA", sola="E0567A", cabelo="17100E", iris="2E1A10", bone=0, faixa=0, oculos=None, larg=.95, alto=1.0, cab_tipo="coques", curta=1),
    "SEUPAULO": dict(alt=1.42, lar=1.10, bar=.045, cab=1.0, pele="D9A27C", blusa="7FA6C9", calca="4A4038", tenis="3A2A20", sola="1E1713", cabelo="C9C6BF", iris="4A3524", bone=0, faixa=0, oculos=None, larg=.96, alto=1.08, cab_tipo="careca", curta=1),
}
hx = lambda s: np.array([(int(s[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))

def juntas(f):
    a, L = f["alt"], f["lar"]; h = .07 + .43 * a; J = {"bacia": (0, 0, h), "cintura": (0, 0, h + .065 * a), "peito": (0, 0, h + .19 * a), "pescoco": (0, .008, h + .365 * a), "cabeca": (0, .004, h + .405 * a)}
    J = {k: np.array(v, float) for k, v in J.items()}; r = np.radians(48); d = np.array([np.sin(r), 0, -np.cos(r)])
    for l, s in (("E", 1), ("D", -1)):
        m = np.array([s, 1, 1.]); o = np.array([.128 * (1 + (L - 1) * .85), .004, h + .306 * a]); J["clav" + l] = np.array([.040, .004, h + .306 * a]) * m; J["braco" + l] = o * m; c = o + d * .165 * a; J["ante" + l] = c * m; p = c + d * .155 * a; J["mao" + l] = p * m
        t = np.array([d[2] * -1, 0, d[0]]) * 0 + np.array([0, -1., 0]); q = lambda u, v, w=0: (p + d * u + t * v) * m                 # palma olha para o corpo; dedos em fila de frente para tras
        for k, y in (("1", .026), ("2", 0), ("3", -.026)): J["d" + k + "a" + l] = q(.062 - abs(y) * .15, y); J["d" + k + "b" + l] = q(.090 - abs(y) * .2, y)
        J["pola" + l] = q(.016, .030); J["polb" + l] = q(.040, .054); x = .078 * (1 + (L - 1) * .8)
        J["coxa" + l] = np.array([x, 0, h - .01]) * m; J["canela" + l] = np.array([x, -.004, .07 + .21 * a]) * m; J["pe" + l] = np.array([x, .008, .07]) * m; J["bico" + l] = np.array([x, -.075, .03]) * m
    return J, d

def loft(C, A, B, eixo, n=40, exp=2.5, fecha=True):                          # aneis ao longo de uma linha: centros C, meias medidas A (lado) e B (frente), eixo = (lado, frente) por anel
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); V = []
    for i in range(len(C)):
        e = exp[i] if np.ndim(exp) else exp; k = (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e); u, v = eixo[i] if isinstance(eixo, list) else eixo; V.append(C[i] + np.outer(c * k * A[i], u) + np.outer(s * k * B[i], v))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(C) - 1) for j in range(n)]; V = np.concatenate(V)
    if fecha:
        m = len(V); V = np.r_[V, [C[0]], [C[-1]]]; b = (len(C) - 1) * n; F += [(m, (j + 1) % n, j, m) for j in range(n)] + [(m + 1, b + j, b + (j + 1) % n, m + 1) for j in range(n)]
    return V, np.array(F)
def curva(X, Y, n):                                                          # passa por todos os pontos sem barriga (hermite monotono)
    X, Y = np.asarray(X, float), np.asarray(Y, float); Y = Y.reshape(len(X), -1); h = np.diff(X)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); p = d[1:] * d[:-1]; m[1:-1] = np.where(p > 0, 2 * p / (d[1:] + d[:-1] + 1e-12), 0); m[0], m[-1] = d[0], d[-1]
    x = np.linspace(X[0], X[-1], n) if np.isscalar(n) else np.asarray(n); i = np.clip(np.searchsorted(X, x, "right") - 1, 0, len(X) - 2); H = h[i]; u = ((x - X[i])[:, None]) / H; r = (2*u**3-3*u**2+1)*Y[i] + (u**3-2*u**2+u)*H*m[i] + (3*u**2-2*u**3)*Y[i+1] + (u**3-u**2)*H*m[i+1]; return x, r
def fio(P, r, n=26, k=12, chato=.75):                                        # mecha: tubo afinado por pontos
    P = np.asarray(P, float); x, C = curva(np.linspace(0, 1, len(P)), P, n); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = P.mean(0) * [1, 1, 0] + [1e-4, 1e-3, 0]; E = []
    for t in T: a = np.cross(t, [0, -.3, 1.]); a /= np.linalg.norm(a) + 1e-9; E.append((a, np.cross(a, t)))
    R = np.interp(x, np.linspace(0, 1, len(r)), r); R = np.maximum(R, .0012); return loft(C, R, R * chato, E, k, 2.2)

def constroi(nome):
    f = FICHA[nome]; J, d = juntas(f); a, L, B = f["alt"], f["lar"], f["bar"]; h = J["bacia"][2]; P = []; X, Y, Z = np.eye(3); nb = len(OSSOS)
    def add(n, vf, w, mat, cor, **k): v, F = vf; P.append(dict(nome=n, v=v, f=F, w=w / np.maximum(w.sum(1, keepdims=True), 1e-9), mat=mat, cor=cor if isinstance(cor, np.ndarray) else hx(cor), **k))
    def W0(v): return np.zeros((len(v), nb))
    def rig(v, o): w = W0(v); w[:, I[o]] = 1; return w
    # --- tronco: camisa/agasalho
    zs = np.array([-.045, -.035, 0, .06, .13, .20, .27, .315, .345, .362, .372]) * a; ta = np.array([.130, .139, .141, .136, .138, .146, .150, .146, .116, .080, .062]) * L; tb = np.array([.108, .117, .119, .113, .113, .116, .110, .098, .082, .068, .060]) * (1 + (L - 1) * .8)
    x, R = curva(zs, np.c_[ta, tb], 46); g = np.exp(-((x - .05 * a) / (.10 * a)) ** 2) * B; C = np.c_[np.zeros(46), .004 - g * .75, h + x]; v, F = loft(C, R[:, 0] + g * .35, R[:, 1] + g, (X, Y), 56, 2.7)
    def wtronco(v):
        w = W0(v); z = v[:, 2] - h; s1 = sm(.015 * a, .10 * a, z); s2 = sm(.11 * a, .23 * a, z); w[:, I["bacia"]] = 1 - s1; w[:, I["cintura"]] = s1 * (1 - s2); w[:, I["peito"]] = s1 * s2
        for l, s in (("E", 1), ("D", -1)):
            q = sm(.075 * L, .150 * L, v[:, 0] * s) * sm(.22 * a, .31 * a, z) * .55; w *= (1 - q)[:, None]; w[:, I["clav" + l]] += q; k = np.clip(.5 + v[:, 0] * s / .16, 0, 1) * np.clip((.020 - z) / .06, 0, 1) * .62; w *= (1 - k)[:, None]; w[:, I["coxa" + l]] += k
        return w
    zz = v[:, 2] - h; an = np.arctan2(v[:, 0], -v[:, 1]); ru = .0032 * np.exp(-((zz - .02) / .05) ** 2) * np.sin(an * 5 + zz * 60 + 1.3 * np.sin(an * 2)) + .0022 * np.exp(-((np.abs(v[:, 0]) - .12 * L) / .05) ** 2) * np.sin((zz * 1.0 + np.abs(v[:, 0]) * .8) * 130 + an) * sm(.10, .20, zz); v = v + np.c_[np.sin(an), -np.cos(an), an * 0] * ru[:, None]
    add("tronco", (v, F), wtronco(v), "blusa", f["blusa"])
    z0 = h - .047 * a; C = np.array([[0, .004 - B * .1, z0 + z] for z in (0, .004, .022, .026)]); vb = loft(C, np.array([.135, .1445, .1455, .139]) * L + B * .1, np.array([.112, .1225, .1235, .117]) * (1 + (L - 1) * .8) + B * .15, (X, Y), 56, 2.7); add("barra", vb, wtronco(vb[0]), "malha", "F4F2EA" if f["faixa"] else f["blusa"])
    n = 14; q = np.linspace(0, 2 * np.pi, n); zc = h + .372 * a; C = np.c_[np.zeros(n), np.full(n, .005), zc + .011 * np.sin(q)]; vb = loft(C, .072 * (1 + (L - 1) * .5) + .011 * np.cos(q), .067 * (1 + (L - 1) * .5) + .011 * np.cos(q), (X, Y), 40, 2.2, False); w = rig(vb[0], "pescoco") * .35 + rig(vb[0], "peito") * .65; add("gola", vb, w, "malha", "F4F2EA" if f["faixa"] else f["blusa"])
    C = np.c_[np.zeros(8), np.full(8, .008), np.linspace(h + .34 * a, h + .45 * a, 8)]; vb = loft(C, np.full(8, .050 * (1 + (L - 1) * .5)), np.full(8, .049), (X, Y), 32, 2.1); s = sm(h + .36 * a, h + .42 * a, vb[0][:, 2]); w = W0(vb[0]); w[:, I["peito"]] = (1 - s); w[:, I["pescoco"]] = s; add("pescoco", vb, w, "pele", f["pele"])
    for l, s in (("E", 1), ("D", -1)):
        m = np.array([s, 1, 1.]); dd = d * m; lado = np.cross(dd, Y); lado /= np.linalg.norm(lado); o, c, p = J["braco" + l], J["ante" + l], J["mao" + l]; la, lb = .165 * a, .155 * a; curta = nome == "DUDU" or f.get("curta")
        def wbraco(v):
            u = (v - o) @ dd; w = W0(v); e = sm(la - .045, la + .045, u); q = sm(-.035, .045, u); w[:, I["ante" + l]] = e; w[:, I["braco" + l]] = (1 - e) * q; w[:, I["clav" + l]] = (1 - e) * (1 - q); return w
        g = 1 + (L - 1) * .75; fim = la * .72 if curta else la + lb - .012; us = np.array([-.030, -.018, .0, .04, .10, la, la + .07, la + lb - .03, la + lb - .012]) if not curta else np.array([-.030, -.018, 0, .04, .08, fim - .012, fim]); r = np.array([.012, .030, .046, .054, .052, .049, .046, .043, .042][:len(us)]) * g
        if curta: r[-3:] = .055 * g, .057 * g, .056 * g
        x, R = curva(us, r, 52); C = o + np.outer(x, dd); vb = loft(C, R[:, 0], R[:, 0] * 1.04, (lado, Y), 36, 2.3); add("manga" + l, vb, wbraco(vb[0]), "blusa", f["blusa"], tubo=(l, "braco"))
        u0 = la + lb - .022; C = o + np.outer([u0, u0 + .003, u0 + .018, u0 + .021], dd)
        if not curta: vb = loft(C, np.array([.040, .0455, .0450, .038]), np.array([.041, .047, .0465, .039]), (lado, Y), 36, 2.3); add("punho" + l, vb, wbraco(vb[0]), "malha", "F4F2EA")
        us = np.linspace(la * .3 if curta else la + lb * .7, la + lb + .012, 30); R = np.interp(us, [la * .3, la, la + .05, la + lb - .01, la + lb + .012], np.array([.041, .038, .038, .029, .027]) * (g * .5 + .5)); vb = loft(o + np.outer(us, dd), R * .92, R * 1.05, (lado, Y), 30, 2.1); w = wbraco(vb[0]); e = sm(la + lb - .014, la + lb + .014, (vb[0] - o) @ dd); w *= (1 - e)[:, None]; w[:, I["mao" + l]] += e; add("anteb" + l, vb, w, "pele", f["pele"])
        add("mao" + l, mao(J, l, dd, lado, g), None if False else pesos_mao(J, l, dd), "pele", f["pele"])
        # perna
        cx, jo, pe = J["coxa" + l], J["canela" + l], J["pe" + l]; zz = np.array([h + .035 * a, h + .015, h - .05 * a, jo[2] + .06, jo[2], jo[2] - .06, .115, .098]); ra = np.array([.050, .074, .078, .066, .0625, .061, .061, .060]) * (1 + (L - 1) * .75); berm = nome == "DUDU"
        if berm: zz = zz[:5].copy(); zz[4] = jo[2] + .02; ra = np.array([.050, .074, .079, .073, .073]) * (1 + (L - 1) * .75)
        x, R = curva(-zz, ra, 48); C = np.c_[np.full(48, cx[0]), np.interp(-x, [.07, jo[2], h], [.008, -.004, 0]), -x]; vb = loft(C, R[:, 0], R[:, 0] * 1.10, (X, Y), 36, 2.4); q_ = vb[0]; an = np.arctan2(q_[:, 0] - cx[0], -q_[:, 1]); zb = zz.min(); ru = .0035 * np.exp(-((q_[:, 2] - zb - .03) / .035) ** 2) * np.sin(q_[:, 2] * 210 + 1.6 * np.sin(an * 2 + s)) + .0022 * np.exp(-((q_[:, 2] - jo[2]) / .05) ** 2) * np.sin(q_[:, 2] * 150 + an * 1.5); q_[:, 0] += np.sin(an) * ru; q_[:, 1] -= np.cos(an) * ru
        def wperna(v): z = v[:, 2]; w = W0(v); e = sm(jo[2] + .05, jo[2] - .05, z) if False else 1 - sm(jo[2] - .05, jo[2] + .05, z); q = sm(h - .05, h + .045, z) * .8; w[:, I["canela" + l]] = e; w[:, I["coxa" + l]] = (1 - e) * (1 - q); w[:, I["bacia"]] = (1 - e) * q; return w
        add("calca" + l, vb, wperna(vb[0]), "calca", f["calca"], tubo=(l, "perna"))
        zz = np.linspace(jo[2] + .06, .085, 24) if berm else np.linspace(.125, .085, 6); R = np.interp(zz, [.085, .12, jo[2] - .06, jo[2] + .06], np.array([.040, .040, .050, .052]) * (1 + (L - 1) * .6)); vb = loft(np.c_[np.full(len(zz), cx[0]), np.full(len(zz), .004), zz], R, R * 1.06, (X, Y), 30, 2.1); add("perna" + l, vb, wperna(vb[0]), "pele" if berm else "malha", f["pele"] if berm else "F4F2EA")
        # tenis: aneis do calcanhar ao bico
        def pes_pe(v): w = W0(v); e = sm(-.045, -.095, v[:, 1]) if False else 1 - sm(-.100, -.050, v[:, 1]); w[:, I["bico" + l]] = e; w[:, I["pe" + l]] = 1 - e; return w
        y = np.array([.062, .056, .035, 0, -.04, -.08, -.115, -.140, -.150]); la_ = np.array([.018, .037, .046, .047, .050, .054, .051, .036, .012]); al = np.array([.030, .043, .050, .049, .041, .033, .028, .021, .010]); x, R = curva(-y, np.c_[la_, al], 40); C = np.c_[np.full(40, cx[0]), -x, .020 + R[:, 1] * .92]; vb = loft(C, R[:, 0], R[:, 1], (X, Z), 36, 2.6); vb[0][:, 2] = np.maximum(vb[0][:, 2], .016); add("tenis" + l, vb, pes_pe(vb[0]), "tenis", f["tenis"])
        vb = loft(np.c_[np.full(40, cx[0]), -x * 1.03, np.full(40, .013)], R[:, 0] * 1.09 + .002, np.full(40, .013), (X, Z), 30, 4); add("sola" + l, vb, pes_pe(vb[0]), "borracha", f["sola"])
        for i, yy in enumerate((-.030, -.052, -.074)):                       # cadarco
            zt = np.interp(yy, [-.08, -.04, 0], [.0505, .0585, .066]); q = np.linspace(-1, 1, 12); vb = fio(np.c_[cx[0] + q * .030, yy + .004 * np.cos(q * 2), zt - .010 * q ** 2 + .002], [.0042, .0042], 14, 8, .8); add("cad%d%s" % (i, l), vb, pes_pe(vb[0]), "malha", f["sola"])
    C = np.c_[np.zeros(10), np.zeros(10), np.linspace(h - .055, h + .05, 10)]; r = np.sin(np.linspace(.35, np.pi - .6, 10)); vb = loft(C, .148 * L * r, .108 * (1 + (L - 1) * .8) * r, (X, Y), 44, 2.4); w = rig(vb[0], "bacia"); add("quadril", vb, w, "calca", f["calca"])
    return f, J, P

def mao(J, l, dd, lado, g=1.0):                                              # uma pele so: palma, tres dedos e polegar somados com macio e cortados em malha
    from skimage.measure import marching_cubes
    p = J["mao" + l]; Y = np.array([0, 1., 0]); passo = .0021; u, y, w = [np.arange(a, b, passo) for a, b in ((-.030, .135), (-.104, .060), (-.040, .040))]; G = np.stack(np.meshgrid(u, y, w, indexing="ij"), -1)
    loc = lambda q: np.array([(q - p) @ dd, (q - p)[1], (q - p) @ lado])
    def cap(a, b, ra, rb): ab = b - a; t = np.clip(((G - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(G - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
    une = lambda a, b, k: -k * np.log(np.exp(-np.clip(a / k, -60, 60)) + np.exp(-np.clip(b / k, -60, 60)))
    q = np.abs((G - [.032, .000, 0]) / 1) - np.array([.020, .022, .004]); D = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - .0155 * g; D = une(D, cap(np.array([-.02, 0, 0]), np.array([.02, 0, 0]), .025, .022), .005)
    for k, c in (("1", .031), ("2", .034), ("3", .028)): a, b = loc(J["d" + k + "a" + l]), loc(J["d" + k + "b" + l]); D = une(D, np.minimum(cap(a, b, .0135 * g, .0130 * g), cap(b, b + [c * .72, 0, 0], .0130 * g, .0118 * g)), .0026)
    a, b = loc(J["pola" + l]), loc(J["polb" + l]); D = une(D, np.minimum(cap(a, b, .0150 * g, .0140 * g), cap(b, b + (b - a) * .62 + [.004, 0, 0], .0140 * g, .0122 * g)), .0045)
    v, F, _, _ = marching_cubes(D, 0, spacing=(passo,) * 3); v += [u[0], y[0], w[0]]; V = p + np.outer(v[:, 0], dd) + np.outer(v[:, 1], Y) + np.outer(v[:, 2], lado); F = F if np.dot(np.cross(dd, Y), lado) > 0 else F[:, ::-1]; mao.v = V; return V, np.c_[F, F[:, 2]]
def pesos_mao(J, l, dd):
    v = mao.v; W = np.zeros((len(v), len(OSSOS))); D = {}
    seg = {"mao": (J["mao" + l], J["mao" + l] + dd * .045)}
    for k, c in (("1", .031), ("2", .034), ("3", .028)): seg["d" + k + "a"] = (J["d" + k + "a" + l], J["d" + k + "b" + l]); seg["d" + k + "b"] = (J["d" + k + "b" + l], J["d" + k + "b" + l] + dd * c)
    a, b = J["pola" + l], J["polb" + l]; seg["pola"] = (a, b); seg["polb"] = (b, b + (b - a) * .7)
    for n, (a, b) in seg.items(): ab = b - a; t = np.clip(((v - a) @ ab) / (ab @ ab), 0, 1); r = .021 if n == "mao" else .0125; W[:, I[n + l]] = np.exp(-np.maximum(np.linalg.norm(v - a - t[:, None] * ab, axis=1) - r, 0) / .0032)
    return W ** 1.5
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in sys.argv[2:] or FICHA:
        f, J, P = constroi(n); np.savez_compressed(f"{sys.argv[1]}/{n}.npz", ficha=np.array(f, object), juntas=np.array(J, object), pecas=np.array(P, object)); print(n, len(P), "pecas", sum(len(p["v"]) for p in P), "pontos")
