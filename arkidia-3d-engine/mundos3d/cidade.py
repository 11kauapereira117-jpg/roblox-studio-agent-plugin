"""Pecas de mundos em miniatura: casas feitas de comida e louca, rua, feirinha, balcao, mao gigante. Tudo devolve Malha com a base em z=0 e a porta para -Y."""
import math
import random

import numpy as np

from forma import Malha, V, girar

r_ = random.Random(7)
PAO = V(.56, .34, .15); LUZ = "FFD88A"


def porta(m, y, c="4A3226", x=0, z=0, e=1.0, giro=0):
    R = girar("Z", giro); p = Malha()
    p.caixa((1.35, .3, 2.3), "8A8172", b=.05, em=(0, 0, 0)); p.caixa((1.05, .3, 2.05), c, b=.04, em=(0, -.07, 0)); p.bola(.075, "F2C22E", "liso", em=(.34, -.26, 1.0), seg=8, an=6)
    p.caixa((1.7, .7, .16), "E8DCC4", b=.07, em=(0, -.25, 0))
    return m.junta(p, R, R @ V(x, y, 0) + V(0, 0, z), e)


def janela(m, y, z, x=0, c="A79D8B", l=1.0, h=1.25, giro=0, flor=None, luz=None):
    R = girar("Z", giro); p = Malha(); ac = r_.random() < .28; flor = None
    p.caixa((l + .24, .24, h + .28), c, b=.04, em=(0, 0, 0)); p.caixa((l, .24, h), LUZ if ac else "26303C", "luz" if ac else "liso", .03, em=(0, -.05, .15)); p.caixa((.07, .26, h), c, b=.03, em=(0, -.07, .15)); p.caixa((l, .26, .07), c, b=.03, em=(0, -.07, .13 + h / 2))
    p.caixa((l + .4, .36, .12), c, b=.03, em=(0, -.12, -.08))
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
        p.por(v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(4)] + [(8, 9, 11, 10), (10, 11, 13, 12)], c1, "dupla")
    return m.junta(p, R, R @ V(0, y, 0) + V(0, 0, z))


def predio(w=6.4, d=5.6, n=3, par="8E6A56", tel="3E3A3E", sem=0, loja="4E5A50", plano=False):
    """Predio de bairro, modular: loja no terreo, n andares, sacada, chamine, caixa d'agua e antena sorteados pela semente."""
    m = Malha(); r = random.Random(sem); P = 2.75; H = 3.1 + (n - 1) * P; m.caixa((w, d, H), par, "parede", .05); m.caixa((w + .16, d + .16, .55), "5E5A56", "pedra", .04)
    m.caixa((w - .5, .3, 2.35), "2A2C2E", b=.05, em=(0, -d / 2 - .03, .2)); m.caixa((w - 2.4, .3, 1.5), "FFD9A0" if r.random() < .6 else "28323C", "luz" if r.random() < .6 else "liso", .03, em=(.85, -d / 2 - .08, .75)); porta(m, -d / 2 - .1, loja, -w / 2 + 1.05, e=.92)
    m.caixa((w - .3, .34, .55), loja, b=.04, em=(0, -d / 2 - .1, 2.5)); m.caixa((w - 2.8, .1, .16), "CFC4AC", b=.02, em=(0, -d / 2 - .28, 2.7))
    if r.random() < .6: toldo(m, -d / 2 - .15, 2.45, w - .8, loja, prof=1.2)
    k = max(2, int(w / 1.9))
    for a in range(1, n):
        z = 3.1 + (a - 1) * P; m.caixa((w + .22, d + .22, .16), "8A8274", "pedra", .03, em=(0, 0, z - .08))
        for i in range(k):
            x = -w / 2 + (i + .5) * w / k; janela(m, -d / 2, z + .75, x)
            if r.random() < .35:
                m.caixa((1.7, .9, .12), "6E6860", "pedra", .03, em=(x, -d / 2 - .5, z + .35)); [m.caixa((.05, .05, .75), "23262A", "metal", .01, em=(x - .78 + q * .26, -d / 2 - .9, z + .45)) for q in range(7)]; m.caixa((1.7, .07, .07), "23262A", "metal", .02, em=(x, -d / 2 - .9, z + 1.18))
            elif r.random() < .22: m.caixa((.8, .45, .55), "A8A59C", "metal", .05, em=(x, -d / 2 - .3, z + .12))
        for g in (90, -90): [janela(m, -w / 2, z + .75, x, giro=g) for x in (-d / 4, d / 4)]
    if plano:
        for x, y, a, b in ((0, -d / 2, w + .3, .3), (0, d / 2, w + .3, .3), (-w / 2, 0, .3, d + .3), (w / 2, 0, .3, d + .3)): m.caixa((a, b, .7), "8A8274", "pedra", .05, em=(x, y, H - .1))
        if r.random() < .7:
            for q in range(4): m.tubo([(1 + .6 * (-1) ** q, .6 + .6 * (-1) ** (q // 2), H), (1 + .6 * (-1) ** q, .6 + .6 * (-1) ** (q // 2), H + 1.1)], .06, "3A342E", seg=5, suave=1)
            m.torno([(H + 1.1, 1.0), (H + 2.7, 1.0), (H + 2.72, 1.12), (H + 3.4, .06)], "5E4A3A", em=(1, .6, 0), seg=16)
    else:
        a, b, h = w / 2 + .45, d / 2 + .45, 2.1; v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a + .5, 0, h), (a - .5, 0, h)]
        m.por(v, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], tel, "telha", em=(0, 0, H - .02)); m.tubo([(-a + .5, 0, H + h), (a - .5, 0, H + h)], .13, tel, seg=6, suave=1)
    x = r.choice((-1, 1)) * w * .3; m.caixa((.8, .8, 2.3), "6A4A3E", "parede", .04, em=(x, 1.0, H + .1)); m.caixa((1.0, 1.0, .2), "4A4642", "pedra", .03, em=(x, 1.0, H + 2.35))
    m.tubo([(-x, 1.2, H), (-x, 1.2, H + 3.6)], .035, "23262A", "metal", 5, suave=1); [m.tubo([(-x - .5, 1.2, H + 2.6 + .4 * q), (-x + .5, 1.2, H + 2.6 + .4 * q)], .022, "23262A", "metal", 5, suave=1) for q in range(3)]
    return m


def relogio():
    """Torre no fim da rua: marco do bairro."""
    m = Malha(); m.caixa((9, 8, 9), "7E7468", "parede", .06); m.caixa((9.4, 8.4, .4), "8A8274", "pedra", .05, em=(0, 0, 8.8)); m.caixa((4.6, 4.6, 19), "86796A", "parede", .06, em=(0, -1, 0)); m.caixa((5.2, 5.2, .5), "8A8274", "pedra", .05, em=(0, -1, 18.8))
    m.torno([(0, 1.9), (.12, 1.9)], "2A2622", "metal", R=girar("X", 90), em=(0, -3.32, 16.2), seg=28); m.torno([(0, 1.65), (.2, 1.65)], "E8D8B0", "luz", R=girar("X", 90), em=(0, -3.32, 16.2), seg=28)
    m.tubo([(0, -3.56, 16.2), (0, -3.56, 17.4)], .09, "1A1A1C", seg=5, suave=1); m.tubo([(0, -3.56, 16.2), (.75, -3.56, 15.8)], .09, "1A1A1C", seg=5, suave=1)
    v = [(-2.9, -3.9, 0), (2.9, -3.9, 0), (2.9, 1.9, 0), (-2.9, 1.9, 0), (0, -1, 5.4)]; m.por(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], "3A4442", "telha", em=(0, 0, 19.2)); porta(m, -4.05, e=1.5)
    for x in (-3.2, 3.2): janela(m, -4.0, 5.2, x); janela(m, -4.0, 2, x)
    for z in (10.5, 13): janela(m, -3.3, z, 0)
    return m


def caneca(c="E8503A", c2="FFFFFF"):
    m = Malha(); m.torno([(0, 2.5), (.12, 2.85), (.6, 3.1), (5.6, 3.2), (6.0, 3.25), (6.15, 3.2), (6.15, 3.0), (5.9, 2.95), (5.4, 2.93)], c, "liso", seg=40); m.torno([(5.44, 2.94), (5.5, 2.0)], "4A2C1A", "liso", seg=30)
    m.torno([(1.5, 3.155), (1.52, 3.185), (2.1, 3.20), (2.12, 3.17)], c2, "liso", seg=40, tampa=False); m.tubo([(3.05, 0, 5.0), (4.6, 0, 5.0), (5.0, 0, 3.4), (4.4, 0, 1.9), (3.0, 0, 1.7)], [.42, .40, .38, .38, .42], c, "liso", 12)
    porta(m, -3.12, "2E7A8A"); janela(m, -3.2, 3.2, giro=-38, flor="F25A8A"); janela(m, -3.2, 3.2, giro=38, flor="F2C22E"); janela(m, -3.22, 3.9, flor="F25A8A"); toldo(m, -3.1, 2.55, 2.4, c)
    return m


def leite(c="4AA8E0", h=11):
    m = Malha(); m.caixa((5.4, 5.4, h), "C4BFB2", b=.28); m.caixa((5.46, 5.46, 2.6), c, b=.2, em=(0, 0, h * .60)); m.caixa((5.46, 5.46, .5), "F2C22E", b=.1, em=(0, 0, h * .60 - .55))
    v = [(-2.6, -2.6, 0), (2.6, -2.6, 0), (2.6, 2.6, 0), (-2.6, 2.6, 0), (-2.6, -.12, 2.6), (2.6, -.12, 2.6), (2.6, .12, 2.6), (-2.6, .12, 2.6)]
    m.por(v, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)], c, em=(0, 0, h - .12)); m.caixa((5.3, .42, 1.1), "C4BFB2", b=.14, em=(0, 0, h + 2.3))
    m.torno([(0, .75), (.1, .8), (.7, .8), (.8, .7)], "8E3A30", "liso", R=girar("X", 45), em=(0, -1.5, h + 1.1))
    porta(m, -2.68, "D8402F")
    for g in (0, 90, -90):
        for z in (2.9 if g == 0 else 1.2, 4.6 if g == 0 else 3.6): janela(m, -2.72, z, -1.3, giro=g, flor="F25A8A" if z < 3 else None); janela(m, -2.72, z, 1.3, giro=g, flor=None if z < 3 else "F2C22E")
    return m


def lata(c="3E9A5A", rot="FFF4DC", h=7.5):
    m = Malha(); m.torno([(0, 2.45), (.1, 2.6), (.3, 2.62), (.35, 2.5), (.8, 2.5), (.85, 2.56), (h - .9, 2.56), (h - .85, 2.5), (h - .35, 2.5), (h - .3, 2.62), (h - .1, 2.62), (h, 2.5), (h - .12, 2.4)], "C8CCD2", "metal", seg=36)
    m.torno([(.95, 2.58), (.97, 2.6), (h - 1.0, 2.6), (h - .98, 2.58)], c, seg=36, tampa=False); m.torno([(h * .5, 2.605), (h * .5 + .02, 2.63), (h * .5 + 1.4, 2.63), (h * .5 + 1.42, 2.605)], rot, seg=36, tampa=False)
    n = 36; an = [(z, q, q) for z, q in ((h - .05, 3.3), (h + .1, 3.32), (h + 2.0, 1.3), (h + 2.9, .25), (h + 3.0, .05))]; m.aneis(an, "6E665E", "metal", seg=n)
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
    m = Malha(); m.tubo([(0, 0, 0), (0, 0, 1.1), (.1, 0, 2.0)], [.34, .30, .42], "4E3C2E", seg=10)
    for i in range(12):
        a = i * 2.4; q = 1.05 * math.sqrt(i / 12); m.bola(.72 - .16 * i / 12, V(*[k for k in (np.array([.055, .115, .035]) * (.8 + .6 * r_.random()))]) if c == "3E8A3A" else c, "folha", em=(q * math.cos(a), q * math.sin(a), 2.75 - .55 * i / 12), seg=12, an=8, ruido=.10)
    return Malha().junta(m, e=e)


def poste():
    m = Malha(); m.torno([(0, .22), (.12, .24), (.5, .11), (.9, .07), (4.6, .055)], "23262A", "metal", seg=10); m.tubo([(0, 0, 4.5), (0, 0, 5.0), (.35, 0, 5.2), (.8, 0, 5.05)], .045, "23262A", "metal", 6); m.torno([(4.72, .27), (4.78, .28), (4.98, .08)], "23262A", "metal", em=(.8, 0, 0), seg=14); m.bola((.17, .17, .1), "FFE0A0", "luz", em=(.8, 0, 4.72), seg=10, an=6)
    return m


def barraca(c, itens):
    m = Malha(); m.caixa((3.0, 1.2, 1.0), "C8905A", b=.1); m.caixa((3.2, 1.4, .14), "F2DDB4", b=.06, em=(0, 0, 1.0))
    for i in range(18): m.bola(.19, itens[i % len(itens)], "liso", em=(-1.25 + (i % 9) * .31, -.3 + .45 * (i // 9), 1.28), seg=8, an=6)
    m.tubo([(0, .5, 0), (0, .5, 3.4)], .07, "F2DDB4", seg=6, suave=1); v = []; n = 16
    for q, z in ((0, 3.7), (.9, 3.42), (1.8, 2.95), (2.05, 2.72)): v += [(q * math.cos(a), .5 + q * math.sin(a), z - (.10 * (j % 2) if q > 1 else 0)) for j, a in enumerate(np.arange(n) * 2 * math.pi / n)]
    for j in range(n): m.por([v[k * n + (j + d) % n] for k in range(4) for d in (0, 1)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], c, "dupla")
    return m


def carro(c):
    m = Malha(); m.aneis([(.32, .75, 1.55), (.42, .88, 1.72), (.85, .92, 1.78), (1.08, .84, 1.66), (1.14, .7, 1.5)], c, "liso", 3.4, 28); m.aneis([(1.08, .74, 1.0, 0, .12), (1.3, .72, .95, 0, .12), (1.72, .62, .74, 0, .12), (1.86, .5, .6, 0, .12), (1.9, .2, .2, 0, .12)], c, "liso", 3.4, 24)
    m.caixa((1.05, .1, .42), "1E2832", "liso", .05, em=(0, -.78, 1.24), R=girar("X", -20)); [m.caixa((.1, 1.2, .40), "1E2832", "liso", .05, em=(s * .67, .12, 1.24)) for s in (-1, 1)]
    for s in (-1, 1):
        m.bola((.17, .08, .17), "FFF2C8", "luz", em=(s * .55, -1.72, .78), seg=12, an=8); m.bola((.13, .06, .1), "E8302F", "luz", em=(s * .6, 1.74, .8), seg=10, an=6)
        for y in (-1.0, 1.05): m.torno([(-.15, .30), (-.13, .38), (.13, .38), (.15, .30)], "2A2624", R=girar("Y", 90), em=(s * .82, y, .38), seg=20); m.torno([(-.17, .16), (.17, .16)], "F6EBD0", "liso", R=girar("Y", 90), em=(s * .82, y, .38), seg=12)
    m.caixa((1.5, .16, .2), "E8E8E8", "liso", .07, em=(0, -1.74, .38)); m.caixa((.9, .06, .22), "1A1C20", "liso", .03, em=(0, -1.77, .58))
    return m


def mesa():
    m = Malha(); m.torno([(0, .4), (.1, .42), (.12, .1), (.85, .1), (.87, .8), (.92, .85), (1.0, .85), (1.02, .75)], "A8A296", "liso", seg=20); m.torno([(1.02, .16), (1.25, .2)], "5A4638", "liso", em=(.3, 0, 0), seg=10)
    for s in (-1, 1): m.torno([(0, .3), (.5, .24), (.55, .34), (.62, .34)], "5A4638", em=(s * 1.35, 0, 0), seg=14)
    return m


def paodequeijo(r=2.3):
    m = Malha(); g = Malha(); g.bola(1, "FFFFFF", "pao", 2.15, 60, 40, ruido=.038)
    p = np.vstack(g.v); n = p / np.linalg.norm(p, axis=1)[:, None]; q = np.sin(5 * n[:, 0] + 1.3) * np.sin(4 * n[:, 1] + .4) + .7 * np.sin(9 * n[:, 2] + 5 * n[:, 0]) + .5 * np.sin(17 * n[:, 1] + 11 * n[:, 0]) * np.sin(15 * n[:, 2])
    t = np.clip(q * .33 + .42, 0, 1)[:, None]; g.c = [V(.80, .60, .34) * (1 - t) + V(.56, .33, .14) * t]; g.v = [p * V(1, 1, .93) * r]
    for i in range(26):                                                    # queijo derretido e buraquinhos tostados
        d = V(r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1)); d /= np.linalg.norm(d); z = r_.uniform(.10, .30); g.bola((z * r * .5, z * r * .42, z * r * .16), "D8BE8E" if i % 3 else "7E5430", "pao", em=d * V(1, 1, .93) * r * .985, R=np.array(__import__("mathutils").Vector(d).to_track_quat("Z", "Y").to_matrix()), seg=12, an=6)
    return g


def falange(a, b, r0, r1, unha=False):
    """Um osso de dedo ao longo de -Y (do ponto a ao b)."""
    m = Malha(); L = b - a; an = [(-r0 * .8 * k, r0 * w, r0 * w) for k, w in ((1, .05), (.9, .45), (.65, .76), (.3, .95))] + [(L * t, r0 + (r1 - r0) * t + (.03 * r0 if t == .5 else 0), (r0 + (r1 - r0) * t) * .96) for t in (0, .25, .5, .75, 1)] + [(L + r1 * .85 * k, r1 * w, r1 * w) for k, w in ((.35, .94), (.7, .72), (.92, .40), (1, .03))]
    m.aneis(an, "B07C58", "pelao", 2.15, 20, R=girar("X", 90))
    if unha: m.bola((r1 * .66, r1 * .78, r1 * .20), "D2AE92", "liso", 2.6, 16, 8, em=(0, -L - r1 * .02, r1 * .80), R=girar("X", 12))
    return m
