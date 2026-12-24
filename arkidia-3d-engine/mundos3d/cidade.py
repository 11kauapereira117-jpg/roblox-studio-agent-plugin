"""Pecas de mundos em miniatura: casas feitas de comida e louca, rua, feirinha, balcao, mao gigante. Tudo devolve Malha com a base em z=0 e a porta para -Y."""
import math
import random

import numpy as np

from forma import Malha, V, girar

r_ = random.Random(7)
PAO = V(.80, .47, .17); LUZ = "FFD88A"


def porta(m, y, c="8E4A2E", x=0, z=0, e=1.0, giro=0):
    R = girar("Z", giro); p = Malha()
    p.caixa((1.35, .3, 2.3), "FFF6E4", b=.13, em=(0, 0, 0)); p.caixa((1.05, .3, 2.05), c, b=.12, em=(0, -.07, 0)); p.bola(.075, "F2C22E", "liso", em=(.34, -.26, 1.0), seg=8, an=6)
    p.bola((.26, .05, .26), LUZ, "luz", em=(0, -.21, 1.55), seg=12, an=6); p.caixa((1.7, .7, .16), "E8DCC4", b=.07, em=(0, -.25, 0))
    return m.junta(p, R, R @ V(x, y, 0) + V(0, 0, z), e)


def janela(m, y, z, x=0, c="FFF6E4", l=1.0, h=1.15, giro=0, flor=None, luz=LUZ):
    R = girar("Z", giro); p = Malha()
    p.caixa((l + .3, .24, h + .3), c, b=.11, em=(0, 0, 0)); p.caixa((l, .24, h), luz, "luz", .1, em=(0, -.05, .15)); p.caixa((.07, .26, h), c, b=.03, em=(0, -.07, .15)); p.caixa((l, .26, .07), c, b=.03, em=(0, -.07, .13 + h / 2))
    p.caixa((l + .5, .42, .16), c, b=.07, em=(0, -.12, -.08))
    if flor:
        for i in range(5): p.bola(.13, flor if i % 2 else "5FA84A", em=(-.45 * l + i * .225 * l, -.25, .14), seg=8, an=6)
    return m.junta(p, R, R @ V(x, y, 0) + V(0, 0, z))


def toldo(m, y, z, l, c1, c2="FFFFFF", prof=1.3, giro=0):
    R = girar("Z", giro); p = Malha(); n = max(4, int(l / .45))
    for i in range(n):
        x = -l / 2 + (i + .5) * l / n; w = l / n / 2 * 1.01
        v = [];
        for t in np.linspace(0, 1, 5): v += [(x - w, -prof * t, .62 * (1 - t ** 1.6)), (x + w, -prof * t, .62 * (1 - t ** 1.6))]
        v += [(x - w * .9, -prof - .02, -.22), (x + w * .9, -prof - .02, -.22), (x - w * .4, -prof - .02, -.32), (x + w * .4, -prof - .02, -.32)]
        p.por(v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(4)] + [(8, 9, 11, 10), (10, 11, 13, 12)], c1 if i % 2 else c2, "dupla")
    return m.junta(p, R, R @ V(0, y, 0) + V(0, 0, z))


def caneca(c="E8503A", c2="FFFFFF"):
    m = Malha(); m.torno([(0, 2.5), (.12, 2.85), (.6, 3.1), (5.6, 3.2), (6.0, 3.25), (6.15, 3.2), (6.15, 3.0), (5.9, 2.95), (5.4, 2.93)], c, "liso", seg=40); m.torno([(5.38, 2.94), (5.4, 2.0)], "5A3018", "liso", seg=30)
    m.torno([(1.5, 3.155), (1.52, 3.185), (2.1, 3.20), (2.12, 3.17)], c2, "liso", seg=40, tampa=False); m.tubo([(3.05, 0, 5.0), (4.6, 0, 5.0), (5.0, 0, 3.4), (4.4, 0, 1.9), (3.0, 0, 1.7)], [.42, .40, .38, .38, .42], c, "liso", 12)
    for i in range(9): m.bola((.5, .5, .16), "F6E6D0", em=(1.1 * math.cos(i * 2.4) * (i % 3), 1.1 * math.sin(i * 2.4) * (i % 3) * .9, 5.42), seg=10, an=6)
    porta(m, -3.12, "2E7A8A"); janela(m, -3.2, 3.2, giro=-38, flor="F25A8A"); janela(m, -3.2, 3.2, giro=38, flor="F2C22E"); janela(m, -3.22, 3.9, flor="F25A8A"); toldo(m, -3.1, 2.55, 2.4, c)
    return m


def leite(c="4AA8E0", h=11):
    m = Malha(); m.caixa((5.4, 5.4, h), "FBF8F0", b=.28); m.caixa((5.46, 5.46, 2.6), c, b=.2, em=(0, 0, h * .60)); m.caixa((5.46, 5.46, .5), "F2C22E", b=.1, em=(0, 0, h * .60 - .55))
    v = [(-2.6, -2.6, 0), (2.6, -2.6, 0), (2.6, 2.6, 0), (-2.6, 2.6, 0), (-2.6, -.12, 2.6), (2.6, -.12, 2.6), (2.6, .12, 2.6), (-2.6, .12, 2.6)]
    m.por(v, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)], c, em=(0, 0, h - .12)); m.caixa((5.3, .42, 1.1), "FBF8F0", b=.14, em=(0, 0, h + 2.3))
    m.torno([(0, .75), (.1, .8), (.7, .8), (.8, .7)], "E8402F", "liso", R=girar("X", 45), em=(0, -1.5, h + 1.1))
    porta(m, -2.68, "D8402F")
    for g in (0, 90, -90):
        for z in (2.9 if g == 0 else 1.2, 4.6 if g == 0 else 3.6): janela(m, -2.72, z, -1.3, giro=g, flor="F25A8A" if z < 3 else None); janela(m, -2.72, z, 1.3, giro=g, flor=None if z < 3 else "F2C22E")
    m.bola((.95, .1, 1.05), "3A2A20", em=(0, -2.76, h * .60 + 1.3), seg=16); m.bola((.6, .12, .5), "FFFFFF", em=(-.1, -2.79, h * .60 + 1.15), seg=12)      # mancha da vaquinha
    return m


def lata(c="3E9A5A", rot="FFF4DC", h=7.5):
    m = Malha(); m.torno([(0, 2.45), (.1, 2.6), (.3, 2.62), (.35, 2.5), (.8, 2.5), (.85, 2.56), (h - .9, 2.56), (h - .85, 2.5), (h - .35, 2.5), (h - .3, 2.62), (h - .1, 2.62), (h, 2.5), (h - .12, 2.4)], "C8CCD2", "metal", seg=36)
    m.torno([(.95, 2.58), (.97, 2.6), (h - 1.0, 2.6), (h - .98, 2.58)], c, seg=36, tampa=False); m.torno([(h * .5, 2.605), (h * .5 + .02, 2.63), (h * .5 + 1.4, 2.63), (h * .5 + 1.42, 2.605)], rot, seg=36, tampa=False)
    n = 36; an = [(z, q, q) for z, q in ((h - .05, 3.3), (h + .1, 3.32), (h + 2.0, 1.3), (h + 2.9, .25), (h + 3.0, .05))]; m.aneis(an, "E8503A", seg=n, onda=(.05, 12)); m.bola(.32, "F2C22E", "liso", em=(0, 0, h + 3.15))
    porta(m, -2.55, "F2A03C")
    for g in (-42, 42): janela(m, -2.62, 1.5, giro=g)
    for g in (-55, 0, 55): janela(m, -2.65, h * .5 + .1, giro=g, l=.8, h=.9)
    toldo(m, -2.5, 2.5, 2.2, "F2A03C")
    return m


def bolinho(c="F25A9A", forma="8E5AC8"):
    m = Malha(); m.aneis([(0, 2.2, 2.2), (.1, 2.3, 2.3), (3.4, 3.1, 3.1), (3.5, 3.05, 3.05)], forma, seg=72, onda=(.028, 18)); m.torno([(3.2, 2.9), (3.7, 3.3), (4.2, 3.1)], "D89A58", seg=30, em=(0, 0, 0))
    pts = [(2.55 * (1 - t) ** .8 * math.cos(t * 21), 2.55 * (1 - t) ** .8 * math.sin(t * 21), 4.25 + 3.5 * t) for t in np.linspace(0, 1, 40)]; m.tubo(pts, [.95 * (1 - .72 * t) for t in np.linspace(0, 1, 40)], c, "liso", 10, 1, 2); m.torno([(3.9, 2.4), (7, .4)], c, seg=20)
    m.bola(.62, "D81F30", "liso", em=(0, 0, 8.15)); m.tubo([(0, 0, 8.6), (.1, 0, 9.1), (.45, 0, 9.5)], .06, "3E6A2A", seg=6)
    for i in range(40):
        t = i / 40; a = i * 2.4; q = 2.95 * (1 - t) ** .7 + .25; m.tubo([(q * math.cos(a), q * math.sin(a), 4.6 + 3 * t), (q * math.cos(a + .12), q * math.sin(a + .12), 4.75 + 3 * t)], .075, ("F2C22E", "4AA8E0", "FFFFFF", "3E9A5A")[i % 4], "liso", 6)
    porta(m, -2.75, "F2C22E"); janela(m, -2.95, 1.5, giro=-45); janela(m, -2.95, 1.5, giro=45); toldo(m, -2.75, 2.55, 2.3, c)
    return m


def bule(c="F2C04A"):
    m = Malha(); m.torno([(0, 2.3), (.2, 2.6), (1.2, 3.9), (3, 4.5), (4.8, 4.0), (6.0, 2.7), (6.3, 2.2)], c, "liso", seg=40); m.torno([(6.25, 2.5), (6.45, 2.55), (7.0, 1.9), (7.4, .9), (7.5, .2)], "FFF6E4", "liso", seg=36); m.bola(.6, "E8503A", "liso", em=(0, 0, 7.9))
    m.tubo([(3.6, 0, 2.2), (5.6, 0, 2.9), (6.4, 0, 4.6), (7.5, 0, 5.9)], [1.0, .75, .55, .5], c, "liso", 14); m.tubo([(-3.4, 0, 5.0), (-5.8, 0, 5.4), (-6.3, 0, 3.4), (-4.0, 0, 1.5)], [.45, .4, .4, .45], c, "liso", 12)
    porta(m, -3.55, "E8503A"); toldo(m, -3.7, 2.7, 2.5, "E8503A")
    for g in (-34, 34): janela(m, -4.45, 2.4, giro=g, flor="F25A8A")
    for g in (-18, 18): janela(m, -4.2, 4.1, giro=g, l=.8, h=.8)
    for i in range(16): a = i * .3927; m.bola((.28, .28, .28), "FFFFFF" if i % 2 else "E8503A", "liso", em=(4.42 * math.cos(a), 4.42 * math.sin(a), 3.4), seg=8, an=6)
    return m


def biscoitos(n=5):
    m = Malha()
    for i in range(n):
        x, y = .25 * math.sin(i * 2.1), .25 * math.cos(i * 1.7); z = i * 1.5; m.torno([(z, 2.6), (z + .15, 2.95), (z + .5, 3.0), (z + .7, 2.8)], "8A4A26" if i % 2 else "C88A4A", em=(x, y, 0), seg=30); m.torno([(z + .68, 2.6), (z + .8, 2.75), (z + 1.3, 2.75), (z + 1.45, 2.6)], "FFF2DC", em=(x, y, 0), seg=30)
    m.torno([(n * 1.5, 2.6), (n * 1.5 + .2, 2.95), (n * 1.5 + .55, 2.8), (n * 1.5 + .8, 2.0)], "C88A4A", seg=30)
    for i in range(12): a = i * 2.4; m.bola((.26, .26, .2), "4A2414", "liso", em=(1.9 * math.sqrt((i + .5) / 12) * math.cos(a), 1.9 * math.sqrt((i + .5) / 12) * math.sin(a), n * 1.5 + .78), seg=8, an=6)
    porta(m, -2.95, "3E9A5A"); janela(m, -3.0, 3.4, giro=-28, flor="F2C22E"); janela(m, -3.0, 3.4, giro=28, flor="F25A8A"); janela(m, -3.0, 5.4)
    return m


def paocasa():
    m = Malha(); m.bola((3.6, 3.0, 2.9), PAO * V(.95, .8, .6), "pao", 2.6, 34, 20, em=(0, 0, 2.6), tirar=lambda p: p[2] < -.92)
    for i in range(3): m.bola((.5, 2.3, .28), "F6DDA8", "pao", em=(-1.9 + i * 1.9, -.2, 5.32), R=girar("Z", 14), seg=14, an=8)
    m.torno([(4.6, .55), (6.8, .5), (6.9, .7), (7.2, .7), (7.25, .5)], "E8503A", em=(1.7, 1.2, 0)); porta(m, -2.95, "8E4A2E")
    for x in (-1.9, 1.9): janela(m, -2.86, 1.2, x, flor="F25A8A")
    toldo(m, -2.75, 2.6, 2.4, "8E5AC8")
    return m


def brocolis(e=1.0, c="3E8A3A"):
    m = Malha(); m.tubo([(0, 0, 0), (0, 0, 1.1), (.1, 0, 2.0)], [.34, .30, .42], "A8CC78", seg=10)
    for i in range(12):
        a = i * 2.4; q = 1.05 * math.sqrt(i / 12); m.bola(.72 - .16 * i / 12, V(*[k for k in (np.array([.05, .26, .05]) * (1 + .5 * r_.random()))]) if c == "3E8A3A" else c, "folha", em=(q * math.cos(a), q * math.sin(a), 2.75 - .55 * i / 12), seg=12, an=8, ruido=.10)
    return Malha().junta(m, e=e)


def poste():
    m = Malha(); m.torno([(0, .28), (.1, .3), (.3, .14)], "FFFFFF", "liso", seg=12)
    for i in range(9): m.torno([(.25 + i * .42, .1), (.25 + i * .42 + .42, .1)], "E8402F" if i % 2 else "FFFFFF", "liso", seg=10)
    m.bola(.36, "FFE9B8", "luz", em=(0, 0, 4.3), seg=14, an=10); m.torno([(4.5, .4), (4.62, .3), (4.8, .06)], "E8402F", "liso", seg=14)
    return m


def barraca(c, itens):
    m = Malha(); m.caixa((3.0, 1.2, 1.0), "C8905A", b=.1); m.caixa((3.2, 1.4, .14), "F2DDB4", b=.06, em=(0, 0, 1.0))
    for i in range(18): m.bola(.19, itens[i % len(itens)], "liso", em=(-1.25 + (i % 9) * .31, -.3 + .45 * (i // 9), 1.28), seg=8, an=6)
    m.tubo([(0, .5, 0), (0, .5, 3.4)], .07, "F2DDB4", seg=6, suave=1); v = []; n = 16
    for q, z in ((0, 3.7), (.9, 3.42), (1.8, 2.95), (2.05, 2.72)): v += [(q * math.cos(a), .5 + q * math.sin(a), z - (.10 * (j % 2) if q > 1 else 0)) for j, a in enumerate(np.arange(n) * 2 * math.pi / n)]
    for j in range(n): m.por([v[k * n + (j + d) % n] for k in range(4) for d in (0, 1)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], c if (j // 2) % 2 else "FFFFFF", "dupla")
    return m


def carro(c):
    m = Malha(); m.aneis([(.32, .75, 1.55), (.42, .88, 1.72), (.85, .92, 1.78), (1.08, .84, 1.66), (1.14, .7, 1.5)], c, "liso", 3.4, 28); m.aneis([(1.08, .74, 1.0, 0, .12), (1.3, .72, .95, 0, .12), (1.72, .62, .74, 0, .12), (1.86, .5, .6, 0, .12), (1.9, .2, .2, 0, .12)], "FFF6E4", "liso", 3.4, 24)
    m.caixa((1.05, .1, .42), "3A5A7A", "liso", .05, em=(0, -.78, 1.24), R=girar("X", -20)); [m.caixa((.1, 1.2, .40), "3A5A7A", "liso", .05, em=(s * .67, .12, 1.24)) for s in (-1, 1)]
    for s in (-1, 1):
        m.bola((.17, .08, .17), "FFF2C8", "luz", em=(s * .55, -1.72, .78), seg=12, an=8); m.bola((.13, .06, .1), "E8302F", "luz", em=(s * .6, 1.74, .8), seg=10, an=6)
        for y in (-1.0, 1.05): m.torno([(-.15, .30), (-.13, .38), (.13, .38), (.15, .30)], "2A2624", R=girar("Y", 90), em=(s * .82, y, .38), seg=20); m.torno([(-.17, .16), (.17, .16)], "F6EBD0", "liso", R=girar("Y", 90), em=(s * .82, y, .38), seg=12)
    m.caixa((1.5, .16, .2), "E8E8E8", "liso", .07, em=(0, -1.74, .38)); m.tubo([(-.35, -1.80, .66), (0, -1.83, .60), (.35, -1.80, .66)], .035, "5A2418", seg=6)
    return m


def mesa():
    m = Malha(); m.torno([(0, .4), (.1, .42), (.12, .1), (.85, .1), (.87, .8), (.92, .85), (1.0, .85), (1.02, .75)], "F6EBD0", "liso", seg=20); m.torno([(1.02, .16), (1.25, .2)], "E8503A", "liso", em=(.3, 0, 0), seg=10)
    for s in (-1, 1): m.torno([(0, .3), (.5, .24), (.55, .34), (.62, .34)], "E8503A", em=(s * 1.35, 0, 0), seg=14)
    return m


def paodequeijo(r=2.3):
    m = Malha(); g = Malha(); g.bola(1, "FFFFFF", "pao", 2.15, 60, 40, ruido=.038)
    p = np.vstack(g.v); n = p / np.linalg.norm(p, axis=1)[:, None]; q = np.sin(5 * n[:, 0] + 1.3) * np.sin(4 * n[:, 1] + .4) + .7 * np.sin(9 * n[:, 2] + 5 * n[:, 0]) + .5 * np.sin(17 * n[:, 1] + 11 * n[:, 0]) * np.sin(15 * n[:, 2])
    t = np.clip(q * .33 + .42, 0, 1)[:, None]; g.c = [V(.90, .66, .31) * (1 - t) + V(.74, .42, .13) * t]; g.v = [p * V(1, 1, .93) * r]
    for i in range(26):                                                    # queijo derretido e buraquinhos tostados
        d = V(r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1)); d /= np.linalg.norm(d); z = r_.uniform(.10, .30); g.bola((z * r * .5, z * r * .42, z * r * .16), "F4D48A" if i % 3 else "B8702E", "pao", em=d * V(1, 1, .93) * r * .985, R=np.array(__import__("mathutils").Vector(d).to_track_quat("Z", "Y").to_matrix()), seg=12, an=6)
    return g


def falange(a, b, r0, r1, unha=False):
    """Um osso de dedo ao longo de -Y (do ponto a ao b)."""
    m = Malha(); L = b - a; an = [(-r0 * .8 * k, r0 * w, r0 * w) for k, w in ((1, .05), (.9, .45), (.65, .76), (.3, .95))] + [(L * t, r0 + (r1 - r0) * t + (.03 * r0 if t == .5 else 0), (r0 + (r1 - r0) * t) * .96) for t in (0, .25, .5, .75, 1)] + [(L + r1 * .85 * k, r1 * w, r1 * w) for k, w in ((.35, .94), (.7, .72), (.92, .40), (1, .03))]
    m.aneis(an, "E8AC80", "pele", 2.15, 20, R=girar("X", 90))
    if unha: m.bola((r1 * .66, r1 * .78, r1 * .20), "F8CDB4", "liso", 2.6, 16, 8, em=(0, -L - r1 * .02, r1 * .80), R=girar("X", 12))
    return m
