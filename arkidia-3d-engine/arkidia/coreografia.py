"""Dancas de corpo inteiro para qualquer Humanoide (gente ou criatura gigante), presas na batida da musica.

Tudo sai de k, a batida da musica (est["k0"] + t * bpm / 60): o corte nao quebra a danca e todo mundo pisa junto.
Os pes tem apoio fixo no chao; o quadril vai para cima do pe de apoio, os joelhos cedem na batida e a cabeca responde por ultimo.
  coreo     a coreografia da cidade, em blocos de 4 batidas: groove (captura de movimento CC0), aponta, joelho, lado
  estranha  a danca que ninguem conhece: pinca, manivela e galinha
  rebolar   quadril em circulo, maos na cabeca
  inventa   a danca do Lucas em segundos: ventilador de bracos, giro, tropeco, queda de bunda. Mesmo tempo para ele e para quem imita."""
import math
import os

import numpy as np
from mathutils import Matrix, Vector

from .acoes import chaves
from .cena_aprovacao import I3, mistura
from .malha import smooth
from .movimento import rx, ry, rz

BPM = 124
_ARQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "dancas.npz")
_D = {}
sen, cos, pi = math.sin, math.cos, math.pi


def _groove(k):
    """Pose capturada (Universal Animation Library, CC0): um ciclo a cada 2 batidas. Rotacoes do mundo por osso, ja compostas para aplicar()."""
    if not _D:
        d = np.load(_ARQ)
        _D.update(R=d["Dance_Loop_R"], P=d["Dance_Loop_P"], i={str(n): j for j, n in enumerate(d["ossos"])}, rh=d["rh"])
    R, i, n = _D["R"], _D["i"], len(_D["R"]) - 1
    x = (k / 2 % 1) * n
    a, w = int(x), x - int(x)
    q = lambda b: Matrix(R[a][i[b]].tolist()).to_quaternion().slerp(Matrix(R[(a + 1) % n][i[b]].tolist()).to_quaternion(), w).to_matrix()
    H, T, C = q("hips"), q("s3"), q("head")
    br = {}
    for l, s in (("L", 1), ("R", -1)):
        T0 = ry(-s * 90)                                              # a captura parte do T; o nosso repouso tem o braco para baixo
        U, F, M = q("ua" + l) @ T0.inverted(), q("fa" + l) @ T0.inverted(), q("ha" + l) @ T0.inverted()
        br[l] = (T.inverted() @ U, U.inverted() @ F, F.inverted() @ M)
    p = _D["P"][a][i["hips"]] * (1 - w) + _D["P"][(a + 1) % n][i["hips"]] * w - _D["rh"][i["hips"]]
    return (float(p[0]), float(p[1]) - .04, float(p[2])), H, H.inverted() @ T, T.inverted() @ C, br


def _pes(h, abre, levanta=None, dy=None, dx=None):
    """Apoios: levanta/dy/dx por lado, em metros do corpo de 1,7 m."""
    r = {}
    for l in "LR":
        up = (levanta or {}).get(l, 0)
        ang = -26 * min(1, up / .06) if up > .001 else 0
        y, z = h.tornozelo(l, -(dy or {}).get(l, 0), ang)
        r[l] = (h.p("pe" + l).x * abre + (dx or {}).get(l, 0), y, z + up, ang, up <= .001)
    return r


def _corpo(h):
    """Comprimento da perna em relacao ao da gente: o deslocamento do quadril acompanha o tamanho do bicho."""
    return sum(h._comp("L")) / .80


def _aplicar(h, f, qd, g, tr, cb, br, pes):
    k = _corpo(h)
    h.aplicar(f, tuple(v * k for v in qd), g, tr, cb, br, pes)


def _escalar(h, pes):
    return pes


def _passo(h, k, bloco, e):
    """(quadril, giro, tronco, cabeca, bracos, pes) do bloco na batida k. b: ida e volta por batida; q: queda na batida."""
    m, s = k % 4, sen(pi * k)
    q = abs(cos(pi * k)) ** 1.5                                       # joelho cede na batida cheia
    c = _corpo(h)
    if bloco == "groove":
        qd, g, tr, cb, br = _groove(k)
        lad = sen(pi * k)
        lev = {"L": .09 * c * max(0, -sen(pi * k)) ** 2, "R": .09 * c * max(0, sen(pi * k)) ** 2}
        return (qd[0] + .07 * lad, qd[1], qd[2] - .02), g, tr, cb @ rx(-4), br, _pes(h, 1.35, lev)
    if bloco == "aponta":                                             # braco cruza embaixo e aponta para o ceu, quadril empurra para o lado
        w = .5 - .5 * cos(pi * k)
        w = smooth(.15, .85, w)
        alto = (ry(150) @ rx(-14), ry(6), rx(-8))
        baixo = (rz(28) @ rx(-34) @ ry(-26), rz(20) @ rx(-22), rx(10))
        lado = (rx(12) @ ry(-46), ry(84) @ rx(-16), I3)
        inv = int(k // 4) % 2                                         # na volta, espelha
        br = {"R": tuple(mistura(a, b, w) for a, b in zip(baixo, alto)), "L": lado}
        qd, g, tr, cb = (-.13 + .22 * w, 0, -.05 - .08 * q), rz(-10 + 20 * w) @ ry(8 - 15 * w), rz(16 - 36 * w) @ ry(-10 + 20 * w), rz(14 - 22 * w) @ rx(8 - 24 * w)
        lev = {"R": .05 * c * w, "L": 0}
        r = (qd, g, tr, cb, br, _pes(h, 1.75, {"R": 0, "L": .05 * c * max(0, .4 - w)}))
        return espelhar(h, r) if inv else r
    if bloco == "joelho":                                             # joelho sobe, cotovelos puxam
        L, R = max(0, s) ** .8, max(0, -s) ** .8
        br = {l: (rx(-62 + 40 * a) @ ry(-z * 34), rx(-96 + 20 * b), rx(-10)) for l, z, a, b in (("L", 1, L, R), ("R", -1, R, L))}
        return (-.10 * L + .10 * R, 0, -.03 - .07 * q), rz(-10 * L + 10 * R) @ ry(6 * L - 6 * R), rz(20 * L - 20 * R) @ ry(-8 * L + 8 * R) @ rx(6), rz(-8 * L + 8 * R) @ rx(-6 + 8 * q), br, \
            _pes(h, 1.3, {"L": .34 * c * L, "R": .34 * c * R}, {"L": -.16 * c * L, "R": -.16 * c * R})
    # lado: dois passos para cada lado com ondas de braco para cima
    x = cos(pi * k / 2)
    v = -sen(pi * k / 2)
    sobe = abs(sen(pi * k))
    br = {l: (ry(-z * (112 + 26 * s * z)) @ rx(-12), ry(-z * (26 - 22 * s * z)), ry(18 * s)) for l, z in (("L", 1), ("R", -1))}
    lev = {"L": .10 * c * sobe * (k % 2 < 1), "R": .10 * c * sobe * (k % 2 >= 1)}
    a, b = k % 2, int(k // 2) % 2
    lado = 1 if b == 0 else -1
    pl, pr = smooth(0, 1, min(1, a)), smooth(0, 1, max(0, a - 1))
    base = -lado * .16
    dx = {"L": c * (base + lado * .32 * (pl if lado > 0 else pr)), "R": c * (base + lado * .32 * (pr if lado > 0 else pl))}
    lev = {"L": .10 * c * sobe * ((a < 1) == (lado > 0)), "R": .10 * c * sobe * ((a >= 1) == (lado > 0))}
    return (base + lado * .32 * smooth(0, 2, a), 0, -.03 - .07 * q), ry(6 * s) @ rz(6 * v), ry(-11 * s) @ rx(3), ry(9 * s) @ rx(-10), br, _pes(h, 1.35, lev, None, dx)


_ESP = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))


def espelhar(h, r):
    e = lambda m: _ESP @ m @ _ESP
    qd, g, tr, cb, br, pes = r
    t = {"L": "R", "R": "L"}
    return (-qd[0], qd[1], qd[2]), e(g), e(tr), e(cb), {l: tuple(e(m) for m in br[t[l]]) for l in "LR"}, {l: (-pes[t[l]][0], *pes[t[l]][1:]) for l in "LR"}


ORDEM = ("groove", "aponta", "joelho", "lado")


def misturar(a, b, w):
    if w <= 0:
        return a
    if w >= 1:
        return b
    v = lambda x, y: tuple(p + (q - p) * w for p, q in zip(x, y))
    pes = {l: (*v(a[5][l][:4], b[5][l][:4]), a[5][l][4] and b[5][l][4]) for l in "LR"}
    return v(a[0], b[0]), mistura(a[1], b[1], w), mistura(a[2], b[2], w), mistura(a[3], b[3], w), {l: tuple(mistura(p, q, w) for p, q in zip(a[4][l], b[4][l])) for l in "LR"}, pes


def _k(t, e, est):
    return est.get("k0", 0) + t * e.get("bpm", BPM) / 60 + e.get("fase", 0)


def _olha(r, e, u):
    v, p = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u)
    return (*r[:3], rz(v) @ rx(p) @ r[3], *r[4:])


def coreo(h, f, u, t, e, est):
    k = _k(t, e, est)
    ordem = [e["passo"]] if e.get("passo") else ORDEM
    n = int(k // 4)
    a, w = ordem[n % len(ordem)], k % 4
    r = _passo(h, k, a, e)
    if w > 3.5 and len(ordem) > 1:                                    # emenda os blocos na ultima meia batida
        r = misturar(r, _passo(h, k, ordem[(n + 1) % len(ordem)], e), smooth(3.5, 4, w) * .5)
    elif w < .5 and len(ordem) > 1:
        r = misturar(_passo(h, k, ordem[(n - 1) % len(ordem)], e), r, .5 + .5 * smooth(0, .5, w))
    _aplicar(h, f, *_olha(r, e, u))
    return 0


def _estranha(h, k):
    c, s, m = _corpo(h), sen(pi * k), int(k // 4) % 3
    q = abs(cos(pi * k)) ** 1.5
    if m == 0:                                                        # pinca: um braco abre em cima, o outro fecha embaixo, joelhos para fora
        w = smooth(-.6, .6, s)
        br = {"L": (ry(-150 + 120 * w) @ rx(-10), ry(-80 + 40 * w), ry(-40 * s)), "R": (ry(30 + 120 * w) @ rx(-10), ry(40 + 40 * w), ry(-40 * s))}
        return (0, 0, -.16 - .06 * q), rz(24 * s), rz(-44 * s) @ ry(8 * s), ry(24 * s), br, _pes(h, 2.1)
    if m == 1:                                                        # manivela na frente do nariz, um pe bate
        a = 2 * pi * k
        br = {l: (rx(-84 + 18 * sen(a + d)) @ ry(z * (4 + 14 * cos(a + d))), rz(-z * 50) @ rx(-40), rx(-20)) for l, z, d in (("L", 1, 0), ("R", -1, pi))}
        return (.08, .03, -.08 - .05 * q), rx(-6) @ rz(12), rx(16) @ rz(12 * s), rz(-20) @ ry(16 * s) @ rx(-8), br, _pes(h, 1.4, {"R": .12 * c * max(0, sen(2 * pi * k)), "L": 0}, {"R": -.18 * c, "L": 0})
    L, R = max(0, s), max(0, -s)                                      # galinha: asas dobradas, pescoco vai e volta
    ab = abs(sen(2 * pi * k))
    br = {l: (ry(-z * (38 + 40 * ab)) @ rx(24), ry(z * 118) @ rx(-20), I3) for l, z in (("L", 1), ("R", -1))}
    return (0, .03, -.13 - .04 * q), rx(14), rx(16), rx(-34 + 26 * ab) @ rz(10 * s), br, _pes(h, 1.7, {"L": .20 * c * L, "R": .20 * c * R})


def estranha(h, f, u, t, e, est):
    _aplicar(h, f, *_olha(_estranha(h, _k(t, e, est)), e, u))
    return 0


def errar(h, f, u, t, e, est):
    """Gente tentando copiar a danca desconhecida: atrasada, pela metade e embaralhada."""
    k = _k(t, e, est) - .35 - .13 * est["fase"]
    r = misturar(_estranha(h, k * .93), _passo(h, k * 1.07, ORDEM[est["fase"] % 4], e), .5 + .4 * sen(k * .9 + est["fase"]))
    _aplicar(h, f, *_olha(r, e, u))
    return 0


def rebolar(h, f, u, t, e, est):
    k = _k(t, e, est)
    a, q = pi * k, abs(cos(pi * k)) ** 1.5
    g = rz(20 * cos(a)) @ ry(15 * sen(a)) @ rx(7 * cos(a))
    br = {l: (ry(-z * (128 + 5 * sen(a))) @ rx(-16), ry(-z * 96) @ rx(-14), I3) for l, z in (("L", 1), ("R", -1))} if e.get("maos", "cabeca") == "cabeca" else \
        {l: (rx(14) @ ry(-z * 44), ry(z * 80) @ rx(-14), I3) for l, z in (("L", 1), ("R", -1))}
    r = ((.11 * sen(a), .06 * cos(a), -.10 - .04 * q), g, g.inverted() @ ry(-6 * sen(a)) @ rx(4), ry(9 * sen(a)) @ rx(-5), br, _pes(h, 1.7))
    _aplicar(h, f, *_olha(r, e, u))
    return 0


GIRA = (1.15, 2.05)                                                   # segundos em que o giro acontece
CAI = 2.72                                                            # segundo em que encosta no chao


def giro_inventa(x):
    """Graus do corpo inteiro no segundo x da danca inventada."""
    return 360 * smooth(*GIRA, x)


def _inventa(h, x):
    c = _corpo(h)
    # 1. ventilador: bracos em circulos opostos, joelhos moles
    k = x * 2.1
    s, q = sen(pi * k), abs(cos(pi * k))
    a = 2 * pi * x * 1.7
    vent = ((.10 * s, 0, -.08 - .06 * q), rz(16 * s) @ ry(6 * s), rz(-24 * s) @ rx(6), ry(-16 * s) @ rx(-6),
            {l: (rx(-math.degrees(a) * z - 90 * (z < 0)) @ ry(-z * 34), rx(-12), I3) for l, z in (("L", 1), ("R", -1))}, _pes(h, 1.6, {"L": .12 * c * max(0, s) ** 2, "R": .12 * c * max(0, -s) ** 2}))
    # 2. giro: bracos abertos, pes trocando
    p = sen(2 * pi * x * 2.4)
    gira = ((0, 0, -.06), ry(4), ry(-8) @ rx(4), ry(8) @ rx(-8), {l: (ry(-z * 88), ry(-z * 6), I3) for l, z in (("L", 1), ("R", -1))}, _pes(h, .9, {"L": .06 * c * max(0, p), "R": .06 * c * max(0, -p)}))
    # 3. tropeco: um pe engancha, corpo vai, bracos remam
    r = sen(x * 26)
    trop = ((0, .10, -.12), rx(-10), rx(-20) @ rz(8 * r), rx(16), {l: (ry(-z * (104 + 34 * r * z)) @ rx(-24), ry(-z * 20), I3) for l, z in (("L", 1), ("R", -1))},
            _pes(h, 1.2, {"R": .34 * c, "L": 0}, {"R": -.40 * c, "L": 0}))
    # 4. sentado no chao, pernas para a frente
    qz = h.p("quadril").z / c
    bate = .05 * math.exp(-max(0, x - CAI) * 7) * abs(sen(max(0, x - CAI) * 16))
    sola = h.tornozelo("L", 0, 40)[1]
    senta = ((0, .34, -(qz - .145) + bate), rx(-12), rx(4), rx(10), {l: (rx(34) @ ry(-z * 22), rx(-8), rx(-40)) for l, z in (("L", 1), ("R", -1))},
             {l: (h.p("pe" + l).x * 1.9, -.40 * c, sola * 1.0 + .02 * c + bate * c, 40, False) for l in "LR"})
    r = misturar(vent, gira, smooth(GIRA[0] - .15, GIRA[0] + .12, x))
    r = misturar(r, trop, smooth(GIRA[1] - .05, GIRA[1] + .22, x))
    return misturar(r, senta, smooth(CAI - .36, CAI, x) ** 1.6)


def inventa(h, f, u, t, e, est):
    """e["de"], e["vel"]: em que segundo da danca o plano comeca e a que velocidade passa."""
    x = e.get("de", 0) + t * e.get("vel", 1)
    if "ate" in e:
        x = min(x, e["ate"])
    if e.get("volta"):                                                # repete so a parte de cima, sem cair
        x = x % e["volta"]
    _aplicar(h, f, *_olha(_inventa(h, x), e, u))
    return 0


CORPO = dict(coreo=coreo, estranha=estranha, errar=errar, rebolar=rebolar, inventa=inventa)
