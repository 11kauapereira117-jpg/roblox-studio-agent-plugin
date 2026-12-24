"""Bonecos 2D articulados para cenarios 3D (perfil experimental HIBRIDO 2.5D).

Cada boneco vive num plano x,z em metros. Todo membro e UMA forma so, de ponta a ponta (nada descola nem amassa), com contorno por fora,
sombra chapada do lado oposto a luz e um filete de luz. Pose: bacia, coluna, cabeca, maos e pes por alvos (cinematica inversa)."""
import math
import random

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

A = np.array
TINTA = "2A1D2B"
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
esc = lambda c, k: tuple(min(1, x * k) for x in c)
dir_ = lambda g: A([math.sin(math.radians(g)), math.cos(math.radians(g))])      # 0 = para cima, + = para a direita


def curva(P, n=8, fecha=True):
    """Curva lisa que passa pelos pontos."""
    P = np.asarray(P, float)
    k = len(P)
    r = []
    for i in range(k if fecha else k - 1):
        a, b, c, d = (P[(i + j) % k] if fecha else P[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    r = np.concatenate(r)
    return r if fecha else np.concatenate([r, P[-1:]])


def forma(P, n=8):
    s = Polygon(curva(P, n))
    return s if s.is_valid else s.buffer(0)


def tubo(P, r):
    """Tubo liso por pontos com raio em cada ponto: soma de gomos convexos, nunca tem buraco."""
    P, r = np.asarray(P, float), np.asarray(r, float)
    cs = shapely.buffer(shapely.points(P), r, quad_segs=6)
    return unary_union(list(shapely.convex_hull(shapely.geometrycollections([[a, b] for a, b in zip(cs, cs[1:])]))))


def membro(a, b, c, ra, rb, rc, mole=.30):
    """Ombro-cotovelo-mao: a dobra e um arco, sem quina."""
    a, b, c = A(a), A(b), A(c)
    p, q = b + (a - b) * mole, b + (c - b) * mole
    u = np.linspace(0, 1, 7)[:, None]
    arco = p * (1 - u) ** 2 + 2 * b * u * (1 - u) + q * u * u
    pts = np.concatenate([[a, (a + p) / 2], arco, [(q + c) / 2, c]])
    return pts, np.concatenate([[ra, (ra * .6 + rb * .4)], np.full(7, rb), [(rb + rc) / 2, rc]])


class Tela:
    """Guarda as pecas na ordem em que sao desenhadas. fundo: metros para tras (+) ou para a frente (-) do plano do boneco."""

    def __init__(self, luz=(-.7, .7), brilho="FFD9A0", forca=.35, traco=.013):
        self.itens, self.fundo = [], 0.0
        n = math.hypot(*luz)
        self.luz, self.brilho, self.forca, self.traco = (luz[0] / n, luz[1] / n), rgb(brilho), forca, traco

    def cor(self, s, c, brilha=0):
        if not s.is_empty:
            self.itens.append((s, rgb(c) if isinstance(c, str) else c, self.fundo, brilha))

    def peca(self, s, c, vol=.02, w=None, escuro=.76, filete=1, clip=None):
        """Contorno, cor, sombra chapada e filete de luz."""
        w = self.traco if w is None else w
        c = rgb(c) if isinstance(c, str) else c
        if w:
            self.cor(s.buffer(w, quad_segs=5), TINTA)
        self.cor(s, c)
        if vol:
            lx, lz = self.luz
            so = s.difference(affinity.translate(s, lx * vol, lz * vol))
            self.cor(so.buffer(-.0012).buffer(.0012), mix(esc(c, escuro), rgb("3A2050"), .10))
            if filete and self.forca:
                fi = s.difference(affinity.translate(s, -lx * vol * .34, -lz * vol * .34))
                fi = fi.buffer(-.0022).buffer(.0022)
                self.cor(fi, mix(c, self.brilho, self.forca * filete))
        return s

    def linha(self, P, w=None, c=TINTA):
        self.cor(LineString([tuple(p) for p in P]).buffer((w or self.traco) / 2, quad_segs=4), c)


def ik(a, c, l1, l2, lado, estica=1.0):
    """Cotovelo/joelho e ponta alcancavel. lado: +1/-1. Alem do alcance, estica ate o limite dado (desenho animado) e depois para."""
    a, c = A(a, float), A(c, float)
    d = c - a
    D = float(np.hypot(*d))
    m = (l1 + l2) * .998
    k = 1.0
    if D > m:
        k = min(D / m, estica)
        D2 = min(D, m * k)
        c = a + d / D * D2
        d, D = c - a, D2
    D = max(D, abs(l1 - l2) * k + 1e-4)
    l1, l2 = l1 * k, l2 * k
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    u = d / max(np.hypot(*d), 1e-6)
    return a + u * x + A([-u[1], u[0]]) * h * lado, c, k


# ---------------------------------------------------------------- rosto: as mesmas medidas servem a gente e a monstro
# olho: abertura x,y; iris; pc/pb palpebra de cima/baixo (0 a 1); inc inclinacao da palpebra (+ bravo); sob: altura; sinc: inclinacao (+ bravo)
# boca: larg, abre, cur (+ sorri), dente: 0 nada, 1 em cima, 2 os dois; ond: tremida
_F = dict(ox=1, oy=1, iris=1, pc=.0, pb=0, inc=0, sob=0, sinc=0, larg=.30, abre=0, cur=.05, dente=1, ond=0, desce=0, suor=0, lagr=0, aperta=0)
f_ = lambda **k: _F | k
CARAS = {
    "neutro": f_(), "sorriso": f_(larg=.42, abre=.20, cur=.22, sob=.05), "gargalhada": f_(larg=.52, abre=.46, cur=.26, aperta=1, sob=.10),
    "medo": f_(ox=1.18, oy=1.28, iris=.62, sob=.22, sinc=-24, larg=.50, abre=.20, cur=-.16, dente=2, ond=1, suor=1),
    "pavor": f_(ox=1.30, oy=1.46, iris=.42, sob=.34, sinc=-22, larg=.46, abre=.72, cur=-.14, dente=1, suor=1, desce=.10),
    "grito": f_(ox=1.12, oy=1.14, iris=.72, sob=.02, sinc=20, larg=.56, abre=.82, cur=-.06, dente=2, desce=.13),
    "esforco": f_(ox=1.0, oy=.9, iris=.8, pc=.22, inc=16, pb=.16, sob=-.06, sinc=26, larg=.56, abre=.24, cur=-.10, dente=2, suor=1),
    "dor": f_(aperta=1, sob=-.05, sinc=22, larg=.54, abre=.34, cur=-.12, dente=2, suor=1),
    "surpreso": f_(ox=1.12, oy=1.22, iris=.8, sob=.26, larg=.20, abre=.34, cur=0, dente=0), "bravo": f_(pc=.26, inc=22, sob=-.08, sinc=28, larg=.36, abre=.12, cur=-.16, dente=2),
    # monstros
    "feroz": f_(ox=1.10, oy=1.10, iris=.55, pc=.30, inc=26, larg=1.42, abre=1.0, cur=.10, dente=3, desce=.20), "fera": f_(ox=1.05, oy=1.0, iris=.6, pc=.36, inc=28, larg=1.30, abre=.34, cur=.06, dente=3),
    "terno": f_(iris=1.5, pc=.10, pb=.16, larg=.34, abre=0, cur=.20), "atento": f_(ox=1.1, oy=1.18, iris=1.3, larg=.20, abre=0, cur=.02),
}


def cara(chaves_, t):
    """Expressao no segundo t; troca em 3 quadros, com exagero no meio."""
    if isinstance(chaves_, str):
        return dict(CARAS[chaves_])
    v = dict(CARAS[chaves_[0][1]])
    for a, n in chaves_[1:]:
        u = (t - a) / .11
        if u > 0:
            k = 1 + 2.2 * (min(u, 1) - 1) ** 3 + 1.2 * (min(u, 1) - 1) ** 2
            v = {q: x + (CARAS[n][q] - x) * k for q, x in v.items()}
    return v


class Cabeca:
    """Desenha em unidades de meia altura da cabeca, depois leva ao lugar (giro, amasso)."""

    def __init__(self, T, c, R, giro, estica=1.0):
        g = math.radians(-giro)
        ex, ey = R / estica ** .5, R * estica
        self.m = [ex * math.cos(g), -ey * math.sin(g), ex * math.sin(g), ey * math.cos(g), c[0], c[1]]
        self.T, self.R = T, R

    def __call__(self, s):
        return affinity.affine_transform(s, self.m)

    def ponto(self, x, y):
        a, b, d, e, u, v = self.m
        return A([a * x + b * y + u, d * x + e * y + v])

    def linha(self, P, w, c=TINTA):
        self.T.cor(self(LineString(curva(P, 6, False)).buffer(w / 2, quad_segs=4)), c)


def elipse(x, y, a, b, g=0):
    s = affinity.scale(Point(0, 0).buffer(1, quad_segs=14), a, b)
    return affinity.translate(affinity.rotate(s, g, origin=(0, 0)) if g else s, x, y)


def olhos(C, e, x0, y0, sep, r, vira, olhar, pele, iris="16121A", branco="FFFDF6", w=.052, piscar=0, brilha=0, sobr=None, gr=.075):
    """Dois olhos grandes com palpebra de verdade (recorte), iris presa dentro do branco."""
    for s in (-1, 1):
        lado = 1 - .20 * max(0, s * vira)                              # o olho do lado para onde vira fica mais estreito
        x, a, b = x0 + s * sep * (1 - .08 * abs(vira)), r * e["ox"] * lado, r * 1.12 * e["oy"]
        if e["aperta"] > .5:                                           # olhos espremidos: > <
            for q in (-1, 1):
                C.linha([(x + s * r * .75, y0 + q * r * .55), (x - s * r * .55, y0 + q * r * .04)], w * 1.35)
        else:
            glob = elipse(x, y0, a, b)
            pc, pb = min(1, e["pc"] + piscar * (1 - e["pc"])), e["pb"] * (1 - piscar)
            corte = y0 + b - 2 * b * pc
            t = math.tan(math.radians(s * e["inc"]))
            vis = glob.intersection(Polygon([(x - 3, corte + 3 * t * -1), (x + 3, corte + 3 * t), (x + 3, y0 - 3), (x - 3, y0 - 3)])) if pc > .01 or e["inc"] else glob
            if pb > .01:
                vis = vis.intersection(Polygon([(x - 3, y0 - b + 2 * b * pb), (x + 3, y0 - b + 2 * b * pb), (x + 3, y0 + 3), (x - 3, y0 + 3)]))
            C.T.cor(C(glob.buffer(w)), TINTA)
            C.T.cor(C(glob), esc(pele, .84))
            if vis.area > a * b * .15:
                C.T.cor(C(vis.buffer(w * .42)), TINTA)
                C.T.cor(C(vis), branco, brilha)
                ri = r * .50 * e["iris"]
                ix, iy = x + olhar[0] * max(0, a - ri * .8), y0 + olhar[1] * max(0, b - ri * .8)
                C.T.cor(C(elipse(ix, iy, ri * .95, ri * 1.08).intersection(vis)), iris)
                if e["iris"] > .3:
                    C.T.cor(C(elipse(ix - ri * .32, iy + ri * .38, ri * .36, ri * .40).intersection(vis)), "FFFFFF", brilha), C.T.cor(C(elipse(ix + ri * .36, iy - ri * .36, ri * .17, ri * .19).intersection(vis)), "FFFFFF", brilha)
            else:
                C.linha([(x - a, y0 - b * .1), (x, y0 - b * .35), (x + a, y0 - b * .1)], w)
        if sobr:
            y, g = y0 + r * 1.12 * max(1, e["oy"]) + .10 + e["sob"], math.radians(-s * e["sinc"])
            P = [(-r * .95, -.01), (-r * .2, .035), (r * .9, .0)]
            P = [(x + p * math.cos(g) - q * math.sin(g), y + p * math.sin(g) + q * math.cos(g)) for p, q in P]
            rs = A([.55, 1, .75]) * gr * .62 if s > 0 else A([.75, 1, .55]) * gr * .62
            C.T.cor(C(tubo(curva(P, 4, False), np.interp(np.linspace(0, 2, 9), [0, 1, 2], rs))), sobr)


def boca(C, e, x, y, vira, t, pele, w=.050, fundo="5A1420", lingua="E8606A", dente="FFF8EA", pontas=0):
    la, ab, cu = e["larg"] / 2 * (1 - .12 * abs(vira)), max(0, e["abre"]), e["cur"]
    on = e["ond"] * .022
    X = np.linspace(-1, 1, 13)
    tr = on * np.sin(X * 11 + t * 55)
    cima = np.stack([x + la * X, y + cu * (X ** 2 - .35) + ab * .14 * (1 - X ** 2) + tr], 1)
    if ab < .05:
        C.linha(cima, w)
        return
    baixo = np.stack([x + la * X * (.94 + .10 * np.sqrt(np.maximum(0, 1 - X ** 2))), y + cu * (X ** 2 - .35) - ab * .86 * (1 - np.abs(X) ** 2.6) + tr * .6], 1)
    s = Polygon(np.concatenate([cima, baixo[::-1]])).buffer(.02).buffer(0)
    C.T.cor(C(s.buffer(w)), TINTA)
    C.T.cor(C(s), fundo)
    lg = elipse(x + .02 * vira, y - ab * .86 + cu * -.3 - .02, la * .72, ab * .40)
    C.T.cor(C(s.intersection(lg)), lingua)
    n = int(e["dente"] + .5)
    if n == 3 or pontas:                                               # presas tortas em cima e embaixo
        rnd = random.Random(5)
        m = 9
        for q, (B, sg, k) in enumerate(((cima, -1, .40), (baixo, 1, .30))):
            for i in range(m):
                u0, u1 = i / m, (i + 1) / m
                f = lambda u: A([np.interp(u * 12, range(13), B[:, 0]), np.interp(u * 12, range(13), B[:, 1])])
                h = min(ab, .9) * k * .9 * rnd.uniform(.65, 1.1) * (1.35 if i in (2, m - 3) else 1)
                p = (f(u0) + f(u1)) / 2 + A([rnd.uniform(-.015, .015), sg * h])
                d = Polygon([f(u0) + A([.004, -sg * .03]), p, f(u1) + A([-.004, -sg * .03])])
                C.T.cor(C(d.buffer(.012).intersection(s)), TINTA), C.T.cor(C(d.buffer(-.004).intersection(s)), dente)
    elif n:
        hs = min(ab * .24, .13)
        C.T.cor(C(s.intersection(Polygon(np.concatenate([cima + [0, .1], (cima - [0, hs])[::-1]])))), dente)
        if n > 1:
            hb = min(ab * .16, .06)
            C.T.cor(C(s.intersection(Polygon(np.concatenate([baixo - [0, .1], (baixo + [0, hb])[::-1]])))), dente)
        if ab < .30 and n > 1:                                         # dentes cerrados: riscos
            for u in np.linspace(-.7, .7, 6):
                C.T.cor(C(LineString([(x + la * u, y - 1), (x + la * u, y + 1)]).buffer(.008).intersection(s)), "8A6A66")


# ---------------------------------------------------------------- maos
def mao(T, p, g, tipo, tam, cor, lado, w=None, garra=None, abre=1.0):
    """Mao com punho em p, dedos apontando para o angulo g. tipo: aberta, solta, punho, agarra, garra."""
    u, v = dir_(g), dir_(g + 90) * lado                                # v: lado do polegar
    if tipo in ("punho", "agarra"):
        c = p + u * tam * .42
        s = unary_union([Point(p).buffer(tam * .22), affinity.rotate(affinity.scale(Point(c).buffer(tam * .42, quad_segs=10), .96, 1.04), -g, origin=tuple(c))])
        s = s.buffer(tam * .10).buffer(-tam * .10)
        T.peca(s, cor, tam * .16, w)
        for i in (-1, 0, 1):
            a = c + u * tam * .40 + v * tam * .21 * i
            T.linha([a, a - u * tam * .24], (w or T.traco) * .75)
        T.linha(curva([c + v * tam * .42 - u * tam * .10, c + v * tam * .12 - u * tam * .02, c - v * tam * .06 + u * tam * .06], 4, False), (w or T.traco) * .8)
        return
    palma = p + u * tam * .34
    dd, unhas = [tubo([p, palma], [tam * .20, tam * .30])], []
    if tipo == "garra":
        an, L, r0, r1 = [-34, -12, 11, 33], [.92, 1.12, 1.10, .92], .120, .075
    elif tipo == "solta":
        an, L, r0, r1 = [-13, -3, 7], [.62, .70, .62], .125, .105
    else:
        an, L, r0, r1 = [-30, -5, 21], [.74, .84, .74], .125, .110
    for a, l in zip(an, L):
        b = palma + dir_(g + a * lado * abre * 1.15) * tam * .10 + v * tam * .20 * (a / 30) * (1 if tipo != "garra" else 1.0)
        m = b + dir_(g + a * lado * abre) * tam * l * .55
        f = b + dir_(g + a * lado * abre * .72 + (0 if tipo != "garra" else 10 * lado)) * tam * l
        dd.append(tubo([b, m, f], A([r0, (r0 + r1) / 2, r1]) * tam))
        unhas.append((f, g + a * lado * abre * .4 + (24 * lado if tipo == "garra" else 0)))
    po = p + u * tam * .24 + v * tam * .18
    pf = po + dir_(g + (66 if tipo == "aberta" else 48 if tipo == "garra" else 30) * lado) * tam * .56
    dd.append(tubo([po, pf], A([r0, r1]) * tam))
    s = unary_union(dd).buffer(tam * .035).buffer(-tam * .035)
    if garra:
        for f, a in [*unhas, (pf, g + 40 * lado)]:
            q = dir_(a)
            n_ = A([q[1], -q[0]])
            z = Polygon(curva([f - q * tam * .04 + n_ * tam * .085, f + q * tam * .20 + n_ * tam * .07, f + q * tam * .50 - n_ * tam * .02, f + q * tam * .16 - n_ * tam * .06, f - q * tam * .04 - n_ * tam * .085], 4)).buffer(0)
            T.peca(z, garra, tam * .04, w, filete=0)
    T.peca(s, cor, tam * .11, w)
    if tipo == "solta":
        for i in (-.5, .5):
            a = palma + v * tam * .21 * i + u * tam * .22
            T.linha([a, a + u * tam * .46], (w or T.traco) * .7)


# ---------------------------------------------------------------- gente
class Gente:
    """Ficha: H altura, cab (meia altura da cabeca / H), larguras, cores, cabelo(C, ...), roupa."""

    def __init__(self, **k):
        self.__dict__.update(dict(H=1.62, cab=.142, larg=1.0, pele="E2A36C", cabelo="4A2C1C", iris="1C1418", manga="C8402E", camisa="C8402E", calca="2F3B58", sapato="F2ECE0", sola="C8402E", corte="franja", barra=None, estilo="moletom", dentro="F2ECDC", barriga=0, saia=None, cabX=.86, queixo=1.0, tronco=.275), **k)
        self.lb, self.lp = (.150 * self.H, .150 * self.H), (.225 * self.H, .225 * self.H)

    def desenhar(self, T, q, t):
        """q: bacia [x,z], tronco graus, dobra, cabeca graus, vira -1..1, sobe -1..1, mao{L,R}, pe{L,R}, cara, solto (atraso do cabelo e da roupa)."""
        H, sg, info = self.H, 1 if q["vira"] >= 0 else -1, {}
        P = A(q["bacia"], float)
        st = q.get("estica", 1)
        Ls = self.tronco * H * st
        g = q["tronco"]
        q1, q2 = P + dir_(g - q["dobra"] * .5) * Ls * .5, None
        N = q1 + dir_(g + q["dobra"] * .5) * Ls * .5                     # base do pescoco
        eixo = curva([P, q1, N], 6, False)
        nrm = lambda a: A([a[1], -a[0]])
        dv = dir_(g + q["dobra"] * .5)
        wo = .098 * H * self.larg                                       # meia largura do ombro
        vis = 1 - .22 * abs(q["vira"])
        om = {l: N - dv * .030 * H + nrm(dv) * s * wo * .82 * vis for l, s in (("L", 1), ("R", -1))}
        pq = {l: P + nrm(dir_(g * .3)) * s * .046 * H * self.larg for l, s in (("L", 1), ("R", -1))}
        ordem_perna = ("L", "R") if sg > 0 else ("R", "L")
        calca, tr = self.calca, T.traco
        # pernas
        def perna(l):
            x, z, an = q["pe"][l]
            tz = z + .040 * H
            jo, pe, k = ik(pq[l], (x, tz), *self.lp, q.get("joelho", {}).get(l, sg) * -1, 1.06)
            info["perna" + l] = k
            info["pe" + l] = (pe[0], pe[1] - .040 * H)
            pts, r = membro(pq[l], jo, pe, .052 * H * self.larg, .042 * H, .032 * H)
            s = tubo(pts, r)
            d = q.get("ponta", {}).get(l, sg)
            so = affinity.rotate(forma([(-.030 * H, -.036 * H), (.055 * H, -.036 * H), (.092 * H, -.022 * H), (.082 * H, .006 * H), (.035 * H, .026 * H), (.018 * H, .040 * H), (-.026 * H, .036 * H), (-.040 * H, .0)], 5), an, origin=(0, 0))
            so = affinity.translate(affinity.scale(so, d, 1, origin=(0, 0)), *pe)
            T.peca(so, self.sapato, .014 * H)
            base = affinity.translate(affinity.scale(affinity.rotate(Polygon([(-.05 * H, -.05 * H), (.11 * H, -.05 * H), (.11 * H, -.024 * H), (-.05 * H, -.024 * H)]), an, origin=(0, 0)), d, 1, origin=(0, 0)), *pe)
            T.cor(so.intersection(base), self.sola)
            if self.barra:                                             # perna de fora abaixo da barra
                T.peca(s, self.pele, .016 * H)
                m = len(pts) // 2 + 1
                s = tubo(pts[:m], r[:m] * 1.12)
            T.peca(s, calca, .018 * H)
        # bracos
        def braco(l, inteiro=True):
            s = 1 if l == "L" else -1
            m = q["mao"][l]
            co, pu, k = ik(om[l], m["em"], *self.lb, m.get("lado", s), m.get("estica", 1.12))
            info["braco" + l], info["mao" + l], info["erro" + l] = k, tuple(pu), float(np.hypot(*(A(m["em"]) - pu)))
            gi = m.get("gira")
            an = math.degrees(math.atan2(*(pu - co))) if gi is None else gi
            f0 = T.fundo
            T.fundo = f0 + m.get("fundo", 0)
            mao(T, pu, an, m.get("tipo", "solta"), .082 * H * m.get("tam", 1), self.pele, m.get("polegar", -s))
            pts, r = membro(om[l], co, pu + (pu - co) / max(np.hypot(*(pu - co)), 1e-6) * .004 * H, .043 * H, .036 * H, .033 * H)
            if self.barra or self.estilo == "camiseta":
                T.peca(tubo(pts, r * .82), self.pele, .013 * H)
                pts, r = pts[:6], r[:6] * 1.12
            T.peca(tubo(pts, r), self.manga, .015 * H)
            if self.estilo == "moletom":                               # punho canelado
                d = (pu - co) / max(np.hypot(*(pu - co)), 1e-6)
                T.peca(tubo([pu - d * .020 * H, pu + d * .004 * H], [.034 * H, .032 * H]), esc(rgb(self.manga), .80), .008 * H, tr * .8)
            T.fundo = f0
        tras = [l for l in "LR" if q["mao"][l].get("camada", "frente") == "tras"]
        sobre = [l for l in "LR" if q["mao"][l].get("camada") == "sobre"]
        for l in tras:
            braco(l)
        if q.get("pernas", 1):
            for l in ordem_perna:
                perna(l)
        # tronco
        us = A([0, .18, .45, .72, .92, 1.0])
        wd = A([.066, .068 + .02 * self.barriga, .070 + .034 * self.barriga, .086, .086, .040]) * H * self.larg * (1 - .10 * abs(q["vira"])) / st ** .5
        ex = [eixo[int(round(u * (len(eixo) - 1)))] for u in us]
        tg = [dir_(g - q["dobra"] * .5 + q["dobra"] * u) for u in us]
        bar = -.028 * H
        E, D = [p - nrm(a) * w for p, a, w in zip(ex, tg, wd)], [p + nrm(a) * w for p, a, w in zip(ex, tg, wd)]
        sol = q.get("solto", 0) * .02 * H
        E[0], D[0] = E[0] + tg[0] * bar + [sol, 0], D[0] + tg[0] * bar + [sol, 0]
        tro = forma([*D, *E[::-1]], 6)
        if self.saia:
            b = P + dir_(g * .3) * -.15 * H
            sa = forma([P + nrm(dir_(g)) * .060 * H, b + [.105 * H + sol * 2, 0], b + [sol * 2, -.010 * H], b + [-.105 * H + sol * 2, 0], P - nrm(dir_(g)) * .060 * H, P + dir_(g) * .03 * H], 6)
            T.peca(sa, self.saia, .022 * H)
        T.peca(tro, self.camisa, .026 * H)
        cx = q["vira"] * .030 * H                                      # o meio da roupa anda com o corpo que vira
        meio = [p + nrm(a) * cx for p, a in zip(ex, tg)]
        if self.estilo == "moletom":
            z = Polygon([*(m - nrm(a) * w for m, a, w in zip(meio, tg, A([.020, .019, .020, .026, .036, .034]) * H)), *[m + nrm(a) * w for m, a, w in zip(meio, tg, A([.020, .019, .020, .026, .036, .034]) * H)][::-1]]).buffer(0)
            z = z.union(Point(meio[0] - tg[0] * .03 * H).buffer(.024 * H)).intersection(tro)
            T.cor(z.buffer(tr * .75).intersection(tro), TINTA), T.cor(z, self.dentro), T.cor(z.difference(affinity.translate(z, T.luz[0] * .014 * H, 0)), esc(rgb(self.dentro), .82))
            b = Polygon([D[0] + [.1, -.1], E[0] + [-.1, -.1], E[0] + tg[0] * .030 * H + [-.1, 0], D[0] + tg[0] * .030 * H + [.1, 0]])
            T.cor(tro.intersection(b).difference(z.buffer(tr)), esc(rgb(self.camisa), .80))
        elif self.estilo == "colete":
            c_ = [m for m in meio]
            v = Polygon([c_[-1] - nrm(tg[-1]) * .050 * H, c_[2] + tg[2] * .02 * H, c_[-1] + nrm(tg[-1]) * .050 * H, c_[-1] + tg[-1] * .02 * H]).intersection(tro)
            T.cor(v.buffer(tr * .75).intersection(tro), TINTA), T.cor(v, self.dentro)
            gr = Polygon([c_[-1] - nrm(tg[-1]) * .012 * H, c_[-1] + nrm(tg[-1]) * .012 * H, c_[3] + nrm(tg[3]) * .013 * H, c_[2] + tg[2] * .035 * H, c_[3] - nrm(tg[3]) * .013 * H]).intersection(v)
            T.cor(gr.buffer(tr * .4).intersection(v), TINTA), T.cor(gr, "8E2F38")
            for i in (1, 2):
                T.cor(Point(c_[i] + nrm(tg[i]) * .010 * H).buffer(.0065 * H), TINTA)
            T.linha([c_[2] + tg[2] * .02 * H, c_[0] - tg[0] * .03 * H], tr * .8)
        elif self.estilo == "camiseta":
            T.cor(tro.intersection(LineString([m for m in (E[2], D[2])]).buffer(.022 * H)), self.dentro)
        # pescoco e cabeca
        gc = g * .35 + q["cabeca"]
        R = self.cab * H
        nk = dir_(gc * .6 + g * .4)
        Cc = N + nk * (R * .98) + A([q["vira"] * .012 * H, 0])
        T.peca(tubo([N - dv * .012 * H, N + nk * R * .35], [.028 * H, .026 * H]), esc(rgb(self.pele), .86), 0)
        if self.estilo == "moletom":
            for s in (1, -1):                                          # capuz caido e cordoes
                T.peca(tubo(curva([N - dv * .020 * H + nrm(dv) * s * .018 * H + A([cx, 0]), N + dv * .000 * H + nrm(dv) * s * .052 * H, N + dv * .026 * H + nrm(dv) * s * .060 * H], 4, False), np.linspace(.013, .024, 9) * H), esc(rgb(self.camisa), .90), .012 * H)
                a = N - dv * .030 * H + nrm(dv) * s * .020 * H + A([cx, 0])
                T.linha(curva([a, a - dv * .035 * H + A([sol * .6, 0]), a - dv * .070 * H + A([sol * 2.2, 0])], 4, False), .0075 * H, "FFF4E2")
        elif self.estilo == "colete":
            for s in (1, -1):
                a = N + A([cx, 0])
                T.peca(Polygon([a + dv * .012 * H, a + nrm(dv) * s * .048 * H + dv * .014 * H, a + nrm(dv) * s * .050 * H - dv * .030 * H, a - dv * .012 * H + nrm(dv) * s * .006 * H]), self.dentro, 0, tr * .8)
        for l in ordem_perna[::1]:
            if l not in tras and l not in sobre:
                braco(l)
        self.rosto(T, Cc, R, gc, q, t)
        for l in sobre:
            braco(l)
        info |= dict(cabeca=tuple(Cc), R=R, ombro=om, pescoco=tuple(N))
        return info

    def rosto(self, T, Cc, R, gc, q, t):
        e = cara(q["cara"], t)
        v, so = q["vira"], q["sobe"]
        C = Cabeca(T, Cc, R, gc, q.get("amassa", 1))
        W, d, pele, cab = self.cabX, e["desce"], rgb(self.pele), rgb(self.cabelo)
        w = T.traco / R
        solto = q.get("solto", 0) * .10
        # cabelo de tras e orelha
        if self.corte in ("franja", "longo"):
            fu = .62 if self.corte == "franja" else 1.35
            tr = forma([(-W * 1.02 - v * .10, .1), (-W * .96 - v * .12, .75), (0 - v * .08, 1.13), (W * .96 - v * .12, .75), (W * 1.02 - v * .10, .1), (W * .9 - v * .16 + solto, .1 - fu), (-W * .9 - v * .16 + solto, .1 - fu)], 6)
            T.peca(C(tr), self.cabelo, .06 * R)
        so_ = -1 if v >= 0 else 1                                      # orelha do lado de tras
        for s in ((so_,) if abs(v) > .35 else (-1, 1)):
            o = C(elipse(s * W * (.97 - .30 * abs(v)) - v * .16, -.10, .15, .20))
            T.peca(o, self.pele, .03 * R)
            C.linha([(s * W * (.97 - .3 * abs(v)) - v * .16 + s * .02, -.02), (s * W * (.97 - .3 * abs(v)) - v * .16 + s * .05, -.12), (s * W * (.97 - .3 * abs(v)) - v * .16 - s * .01, -.18)], w * .7)
        qx = self.queixo
        cr = forma([(0, 1.0), (W * .62, .86), (W * .98, .40), (W * .98, -.15), (W * .80 * qx, -.62 - d), (W * .36 * qx + .06 * v, -.96 - d * 1.5), (-W * .36 * qx + .06 * v, -.96 - d * 1.5), (-W * .80 * qx, -.62 - d), (-W * .98, -.15), (-W * .98, .40), (-W * .62, .86)], 7)
        T.peca(C(cr), self.pele, .20 * R, filete=.7)
        x0, y0 = v * .34, .06 + so * .20
        if self.corte == "calvo":                                      # barba por fazer do pai
            b = cr.intersection(Polygon(curva([(x0 - 1.4, -.10), (x0 - .52, -.22), (x0 - .34, -.34), (x0, -.30), (x0 + .34, -.34), (x0 + .52, -.22), (x0 + 1.4, -.10), (1.6, -2), (-1.6, -2)], 5)).buffer(0))
            T.cor(C(b), mix(pele, rgb("5A4640"), .34))
        for s in (-1, 1):
            T.cor(C(elipse(x0 + s * .50, y0 - .36, .13, .075).intersection(cr)), mix(pele, rgb("E0563C"), .34))
        boca(C, e, x0 + .02 * v, y0 - .52 - d * .35, v, t, pele, w)
        olhos(C, e, x0, y0 + .10, .30, .215, v, q["olhar"], pele, self.iris, w=w * .85, piscar=q.get("piscar", 0), sobr=self.cor_sobr if hasattr(self, "cor_sobr") else self.cabelo, gr=getattr(self, "gr_sobr", .085))
        n = elipse(x0 + v * .10, y0 - .20, .085, .080)
        T.cor(C(n.buffer(w * .8)), TINTA), T.cor(C(n), mix(pele, rgb("D0603C"), .16)), T.cor(C(elipse(x0 + v * .10 - .02, y0 - .175, .028, .022)), mix(pele, (1, 1, 1), .5))
        # cabelo da frente
        if self.corte in ("franja", "longo"):
            j = solto
            P = [(-W * 1.05 - v * .04, -.02), (-W * 1.05, .52), (-W * .66, .98), (-.10 + j, 1.20), (W * .60 + j, 1.02), (W * 1.05, .52), (W * 1.04 - v * .04, .06)]
            fr = [(W * .84 + v * .06, .36), (W * .66 + v * .14 + j, .20), (W * .50 + v * .16, .50), (W * .20 + v * .2 + j, .30), (v * .2, .56), (-W * .30 + v * .2 + j, .34), (-W * .46 + v * .16, .54), (-W * .74 + v * .10 + j, .24), (-W * .86, .40)]
            h = Polygon(np.concatenate([curva(P, 6, False), A(fr)])).buffer(-.02).buffer(.035).buffer(-.015)
            T.peca(C(h), self.cabelo, .10 * R)
            for a, b_ in ((-.28, .10), (.22, .16)):
                C.linha([(a + v * .1, .62), (a + b_ * .6 + v * .05, .84), (a + b_ + j, 1.0)], w * .6, esc(cab, .62))
            tf = forma([(-.16, 1.08), (-.30 + j * 1.6, 1.30), (-.02 + j * 1.2, 1.22), (.12 + j * 2, 1.36), (.20, 1.08)], 4)
            T.peca(C(tf), self.cabelo, .04 * R)
        elif self.corte == "calvo":                                    # curto, grisalho dos lados, com entradas
            P = [(-W * 1.03, .02), (-W * 1.05, .52), (-W * .66, .98), (0, 1.12), (W * .66, .98), (W * 1.05, .52), (W * 1.03, .02)]
            h = Polygon(np.concatenate([curva(P, 6, False), A([(W * .86 + v * .05, .26), (W * .72 + v * .12, .52), (W * .42 + v * .2, .76), (v * .25, .60), (-W * .42 + v * .2, .76), (-W * .72 + v * .12, .52), (-W * .86 + v * .05, .26)])])).buffer(-.02).buffer(.03)
            T.peca(C(h), self.cabelo, .10 * R)
            for s in (-1, 1):
                T.cor(C(h.intersection(elipse(s * W * 1.0, .22, .20, .34))), "8D8790")
        elif self.corte == "coque":
            for s in (-1, 1):
                T.peca(C(elipse(s * W * .92 - v * .1 + solto, .86, .30, .30)), self.cabelo, .06 * R)
            h = Polygon(np.concatenate([curva([(-W * 1.03, .10), (-W * 1.03, .55), (-W * .6, .98), (0, 1.10), (W * .6, .98), (W * 1.03, .55), (W * 1.03, .10)], 6, False), curva([(W * .80 + v * .1, .40), (.1 + v * .2, .66), (-W * .82 + v * .1, .30)], 6, False)])).buffer(0)
            T.peca(C(h), self.cabelo, .08 * R)
        elif self.corte == "bebe":
            C.linha([(0, .98), (.10 + solto, 1.22), (.24 + solto, 1.12), (.14 + solto, 1.04)], w * 1.3, self.cabelo)
        elif self.corte == "espeto":
            P = [(-W * 1.03, .02), (-W * 1.1, .50), (-W * 1.0, .80), (-W * .72, .86), (-W * .62, 1.22), (-.26, 1.02), (-.02, 1.36), (.22, 1.04), (W * .72, 1.24), (W * .72, .86), (W * 1.08, .82), (W * 1.04, .50), (W * 1.03, .02), (W * .84, .30), (W * .5, .58), (0, .50), (-W * .5, .58), (-W * .84, .30)]
            T.peca(C(Polygon(P).buffer(-.02).buffer(.035)), self.cabelo, .10 * R)
        if e["suor"] > .5:
            for i, (sx, sy, r) in enumerate(((-.98, .62, .085), (1.0, .42, .10), (-1.06, .20, .07))):
                f = (t * 3.2 + i * .37) % 1
                p = (sx * (1 + .45 * f), sy + .30 * f - .7 * f * f)
                g_ = forma([(p[0], p[1] + r * 1.7), (p[0] + r * .8, p[1]), (p[0], p[1] - r * .8), (p[0] - r * .8, p[1])], 5)
                T.peca(C(g_), "9FE0F5", 0, T.traco * .55)


# ---------------------------------------------------------------- monstros
def pelo(s, n, L, t, sem=1, cai=(0, -1), forca=.75, so=None):
    """Borda rasgada em mechas que tremem a 12 desenhos por segundo. cai: para onde o pelo escorre."""
    r = random.Random(sem)
    b = s.exterior if s.geom_type == "Polygon" else max(s.geoms, key=lambda g: g.area).exterior
    T, M = b.length, []
    k = int(t * 12)
    for i in range(n):
        u, l, j = (i + r.uniform(-.3, .3)) / n * T, L * r.uniform(.55, 1.25), r.uniform(-1, 1)
        p, q = A(b.interpolate(u).coords[0]), A(b.interpolate((u + .01 * T) % T).coords[0])
        a = q - p
        a /= max(np.hypot(*a), 1e-9)
        no = A([a[1], -a[0]]) if b.is_ccw else A([-a[1], a[0]])
        d = no * (1 - forca) + A(cai) * forca + a * .15 * j
        if d @ no < .05:
            d = d + no * (.30 - d @ no)
        d /= np.hypot(*d)
        w = l * .42
        tr = A([math.sin(k * 2.4 + i * 1.7), math.cos(k * 1.9 + i)]) * l * .07
        if so and not so(p):
            continue
        M.append(Polygon([p - a * w - no * w * .6, p + d * l * .5 - a * w * .42 + no * l * .05, p + d * l + tr, p + d * l * .5 + a * w * .55, p + a * w - no * w * .6]).buffer(0))
    return unary_union([s, *M]).buffer(L * .03).buffer(-L * .03)


class Bicho:
    """Monstro do mesmo mundo: mesmo contorno, mesmos olhos e boca; corpo de pelo rasgado. Usa as mesmas chaves de pose de Gente."""

    def __init__(self, **k):
        self.__dict__.update(dict(H=2.5, cor="2B2540", cor2="463B70", barriga=None, garra="F0E6D0", olho="F8FBFF", brilha=1.1, coleira="D8322A", cab=.135, cabX=1.02, larg=1.0, braco=.30, perna=.19, tronco=.36, pelo=1.0, orelha="lamina", mao=.115, grosso=1.0, iris="16121A", sem=1), **k)
        self.lb, self.lp = (self.braco * self.H,) * 2, (self.perna * self.H,) * 2

    def desenhar(self, T, q, t):
        H, info, G = self.H, {}, self.grosso
        sg = 1 if q["vira"] >= 0 else -1
        P, g, st = A(q["bacia"], float), q["tronco"], q.get("estica", 1)
        Ls = self.tronco * H * st
        q1 = P + dir_(g - q["dobra"] * .5) * Ls * .5
        N = q1 + dir_(g + q["dobra"] * .5) * Ls * .5
        dv = dir_(g + q["dobra"] * .5)
        nrm = lambda a: A([a[1], -a[0]])
        wo = .135 * H * self.larg
        vis = 1 - .25 * abs(q["vira"])
        om = {l: N - dv * .055 * H + nrm(dv) * s * wo * .80 * vis for l, s in (("L", 1), ("R", -1))}
        pq = {l: P + nrm(dir_(g * .3)) * s * .055 * H * self.larg for l, s in (("L", 1), ("R", -1))}
        vento = A(q.get("vento", (0, -1)), float)
        cor, esc_ = rgb(self.cor), esc(rgb(self.cor), .72)
        L = .050 * H * self.pelo

        def perna(l, c):
            x, z, an = q["pe"][l]
            jo, pe, k = ik(pq[l], (x, z + .035 * H), *self.lp, q.get("joelho", {}).get(l, sg) * -1, 1.08)
            info["perna" + l], info["pe" + l] = k, (pe[0], pe[1] - .035 * H)
            d = q.get("ponta", {}).get(l, sg)
            pts, r = membro(pq[l], jo, pe, .062 * H * G, .044 * H * G, .026 * H * G)
            for i in (-1, 0, 1):
                f = pe + A([d * (.060 + .012 * i) * H, -.018 * H + .012 * H * (i == 0)])
                T.peca(Polygon([f + [0, .012 * H], f + [d * .040 * H, -.012 * H], f + [-d * .004 * H, -.014 * H]]), self.garra, 0, T.traco * .8)
            s = unary_union([tubo(pts, r), affinity.rotate(affinity.translate(forma([(-.030 * H, -.034 * H), (.068 * H, -.034 * H), (.070 * H, -.006 * H), (.02 * H, .026 * H), (-.03 * H, .02 * H)], 5) if d > 0 else forma([(.030 * H, -.034 * H), (-.068 * H, -.034 * H), (-.070 * H, -.006 * H), (-.02 * H, .026 * H), (.03 * H, .02 * H)], 5), *pe), an * d, origin=tuple(pe))])
            T.peca(pelo(s, int(16 * self.pelo) + 4, L * .8, t, 3 + ord(l), vento, .7, lambda p: p[1] > pe[1] + .03 * H), c, .020 * H)

        def braco(l, c):
            s = 1 if l == "L" else -1
            m = q["mao"][l]
            co, pu, k = ik(om[l], m["em"], *self.lb, m.get("lado", s), m.get("estica", 1.20))
            info["braco" + l], info["mao" + l], info["erro" + l] = k, tuple(pu), float(np.hypot(*(A(m["em"]) - pu)))
            an = math.degrees(math.atan2(*(pu - co))) if m.get("gira") is None else m["gira"]
            f0 = T.fundo
            T.fundo = f0 + m.get("fundo", 0)
            mao(T, pu, an, m.get("tipo", "garra"), self.mao * H * m.get("tam", 1), c, m.get("polegar", -s), garra=self.garra, abre=m.get("abre", 1))
            pts, r = membro(om[l], co, pu, .068 * H * G, .050 * H * G, .034 * H * G)
            d = (pu - om[l]) / max(np.hypot(*(pu - om[l])), 1e-6)
            z = tubo(pts, r)
            T.peca(pelo(z, int(22 * self.pelo) + 4, L, t, 9 + ord(l), vento * .8 - d * .5, .7, lambda p: np.hypot(*(p - pu)) > .05 * H), c, .024 * H)
            T.fundo = f0
        tras = [l for l in "LR" if q["mao"][l].get("camada", "frente") == "tras"]
        for l in tras:
            braco(l, esc(cor, .82))
        o = ("L", "R") if sg > 0 else ("R", "L")
        if q.get("pernas", 1):
            perna(o[0], esc(cor, .82)), perna(o[1], cor)
        us = A([0, .25, .55, .80, 1.0])
        wd = A([.075, .088, .118, .150, .110]) * H * self.larg * (1 - .10 * abs(q["vira"])) * G / st ** .5
        ex = curva([P, q1, N], 6, False)
        ex = [ex[int(round(u * (len(ex) - 1)))] for u in us]
        tg = [dir_(g - q["dobra"] * .5 + q["dobra"] * u) for u in us]
        tro = forma([*(p + nrm(a) * w for p, a, w in zip(ex, tg, wd)), N + dv * .05 * H, *[p - nrm(a) * w for p, a, w in zip(ex, tg, wd)][::-1], P - dir_(g) * .05 * H], 6)
        T.peca(pelo(tro, int(38 * self.pelo) + 6, L * 1.35, t, 21, vento, .62), self.cor, .040 * H)
        if self.barriga:
            T.cor(affinity.scale(tro, .55, .62, origin=tuple(q1)).intersection(tro), self.barriga)
        else:                                                          # mechas claras no peito
            r = random.Random(4)
            for i in range(9):
                p = q1 + dv * r.uniform(-.06, .13) * H + nrm(dv) * r.uniform(-.09, .09) * H * self.larg
                d = vento * .6 - dv * .5
                d /= np.hypot(*d)
                T.cor(Polygon([p + nrm(d) * .012 * H, p + d * .055 * H, p - nrm(d) * .012 * H]).intersection(tro), self.cor2)
        for l in o:
            if l not in tras and q["mao"][l].get("camada") != "sobre":
                braco(l, cor)
        gc = g * .15 + q["cabeca"]
        R = self.cab * H
        nk = dir_(g * .5 + q["cabeca"] * .4)
        Cc = N + nk * R * .62 + A([q["vira"] * .055 * H, 0]) + A(q.get("pesc", (0, 0)))
        if self.coleira:
            a, b = N + dv * .012 * H, N + (Cc - N) * .30
            f = tubo([b - nrm(nk) * .085 * H * self.larg ** .5, b - nk * .030 * H, b + nrm(nk) * .085 * H * self.larg ** .5], A([.017, .019, .017]) * H)
            T.peca(f, self.coleira, .010 * H)
            md = b - nk * .030 * H + A([q["vira"] * .02 * H + q.get("solto", 0) * .03 * H, -.038 * H])
            T.peca(Point(md).buffer(.020 * H), "F0B83C", .010 * H)
        self.rosto(T, Cc, R, gc, q, t, vento, L)
        for l in o:
            if q["mao"][l].get("camada") == "sobre":
                braco(l, cor)
        info |= dict(cabeca=tuple(Cc), R=R, ombro=om, pescoco=tuple(N))
        return info

    def rosto(self, T, Cc, R, gc, q, t, vento, L):
        e, v, W = cara(q["cara"], t), q["vira"], self.cabX
        C = Cabeca(T, Cc, R, gc, q.get("amassa", 1))
        w, d, so = T.traco / R, e["desce"], q.get("solto", 0) * .16
        for s in (-1, 1):
            if self.orelha == "lamina":
                k = 1 if s < 0 else .72                                 # uma orelha rasgada
                P = [(s * W * .34 - v * .1, .62), (s * W * .70 - v * .22 + so, 1.28 * k + .1), (s * W * 1.02 - v * .42 + so * 2, 1.95 * k), (s * W * 1.02 - v * .30 + so, 1.02), (s * W * .88 - v * .12, .42)]
                o = Polygon(P).buffer(-.03).buffer(.05)
                T.peca(C(o), self.cor, .06 * R), T.cor(C(affinity.scale(o, .45, .6, origin=(s * W * .72 - v * .2, .85))), self.cor2)
            elif self.orelha == "galho":
                a = A([s * W * .45 - v * .1, .80])
                T.peca(C(unary_union([tubo([a, a + [s * .22, .42], a + [s * .16 + so, .92]], [.11, .09, .05]), tubo([a + [s * .22, .42], a + [s * .62 + so, .74]], [.08, .05]), tubo([a + [s * .19, .68], a + [-s * .08 + so, 1.02]], [.06, .04])])), "D9B98A", .04 * R)
            elif self.orelha == "caida":
                P = [(s * W * .55, .72), (s * W * 1.15 - v * .1, .80), (s * W * 1.55 - v * .2 + so, .20), (s * W * 1.50 - v * .2 + so * 2, -.55), (s * W * 1.18 - v * .1 + so, -.30), (s * W * .85, .30)]
                T.peca(C(forma(P, 5)), self.cor, .07 * R)
        ab = e["abre"] * .30
        cr = forma([(0, 1.0), (W * .66, .84), (W * 1.0, .36), (W * 1.02, -.20), (W * .82, -.70 - d - ab), (W * .34, -.98 - d * 1.4 - ab * 1.3), (-W * .34, -.98 - d * 1.4 - ab * 1.3), (-W * .82, -.70 - d - ab), (-W * 1.02, -.20), (-W * 1.0, .36), (-W * .66, .84)], 7)
        s = C(cr)
        T.peca(pelo(s, int(20 * self.pelo) + 6, L * .85, t, 31, vento, .55), self.cor, .16 * R)
        x0, y0 = v * .30, .04 + q["sobe"] * .20
        boca(C, e, x0, y0 - .30 - d * .2, v, t, rgb(self.cor), w, fundo="7A1022", lingua="F0555E", dente="FFF6E2")
        olhos(C, e, x0, y0 + .26, .42, .30, v, q["olhar"], rgb(self.cor), self.iris, self.olho, w * .8, q.get("piscar", 0), self.brilha)
        if self.orelha != "lamina":
            T.cor(C(elipse(x0 + v * .1, y0 + .0, .10, .075)), TINTA)


# ---------------------------------------------------------------- malha
def triangulos(itens, passo=.0004):
    """Lista de pecas -> pontos (x, fundo, z), cores. A ordem vira distancia ate a camera."""
    import mapbox_earcut as ear
    P, C = [], []
    for i, (s, c, fundo, br) in enumerate(itens):
        for g in shapely.get_parts(s):
            if g.geom_type != "Polygon" or g.area < 1e-7:
                continue
            g = shapely.simplify(g, .0007)
            an = [np.asarray(r.coords)[:-1] for r in (g.exterior, *g.interiors)]
            an = [a for a in an if len(a) > 2]
            v = np.concatenate(an)
            tr = ear.triangulate_float64(v, np.cumsum([len(a) for a in an]).astype(np.uint32))
            if len(tr):
                q = v[tr]
                P.append(np.stack([q[:, 0], np.full(len(q), fundo - i * passo), q[:, 1]], 1))
                C.append(np.tile([*c, br], (len(q), 1)))
    return np.concatenate(P).astype(np.float32), np.concatenate(C).astype(np.float32)
