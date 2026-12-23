"""Cidade colorida para criaturas gigantes, mais o banheiro. Metros, frente = -Y.

vila: praca aberta |x| < 15, -17 < y < 19, com casas prontas em volta, prefeitura ao fundo (0, 33), palanque em (-7, 3) e bairro simplificado ate 130 m.
Quarto do Lucas aberto por tras: piso em (11, -23, 6), janela para a praca em y = -20.6. Tudo parado vira poucas malhas no exportador."""
import math
import random

import bpy

from . import pecas
from .kits import arte, peca
from .metropole import _luzes
from .pecas import mat
from .reinos import _dourada, bandeirinhas, casa, mato

PAREDES = ("F4C95A", "EF8E6B", "7CC6C0", "F2E3C2", "9DB4E8", "F0A3B8", "A9D08A", "E8785A")
TELHAS = ("C8503A", "3F6A9C", "7A4A9C", "2E8C84", "D8873A", "A83E50")
QUARTO = (11.0, -23.0, 6.0)


class Lote:
    """Milhares de caixas simples em poucas malhas: uma por material e por trecho de 48 m. Mesma chamada de Kit.caixa, com giro em pe."""

    def __init__(self, k):
        self.k, self.g = k, {}

    def em(self, x, y, giro=0):
        q = Lote.__new__(Lote)
        q.k, q.g, q.o, a = self.k, self.g, (x, y), math.radians(giro)
        q.c, q.s = math.cos(a), math.sin(a)
        return q

    def caixa(self, c, d, m, *_):
        self._por([(c[0] + a * d[0] / 2, c[1] + b * d[1] / 2, c[2] + e * d[2] / 2) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)],
                  ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), m)

    def telhado(self, z, w, d, alt, m):
        self._por([(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (0, -d / 2, z + alt), (-w / 2, d / 2, z), (w / 2, d / 2, z), (0, d / 2, z + alt)], ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)), m)

    def _por(self, pts, faces, m):
        x, y = self.o
        V, F = self.g.setdefault((m.name, int(x // 48), int(y // 48)), (m, [], []))[1:]
        n = len(V)
        V += [(x + p[0] * self.c - p[1] * self.s, y + p[0] * self.s + p[1] * self.c, p[2]) for p in pts]
        F += [tuple(n + i for i in f) for f in faces]

    def fechar(self):
        for m, V, F in self.g.values():
            me = bpy.data.meshes.new("Lote")
            me.from_pydata(V, [], F)
            me.materials.append(m)
            o = bpy.data.objects.new("Lote", me)
            self.k.col.objects.link(o)


def prisma(k, c, r, fundo, m, achata):
    """Telhado de duas aguas: base r * 1.73, cumeeira ao longo de Y."""
    k.cilindro(c, r, fundo, m, None, 0, (90, 0, 0), lados=3).scale = (1, achata, 1)


def bloco(L, x, y, w, d, h, i, giro=0, telhado=None):
    """Predio simples: corpo, faixa, janelas numa malha so e telhado de duas aguas ou terraco."""
    g, p = L.em(x, y, giro), PAREDES[i % 8]
    g.caixa((0, 0, h / 2), (w, d, h), mat("liso", p, .9), 0)
    g.caixa((0, 0, .5), (w + .16, d + .16, 1.0), mat("liso", "D8CCB8", .9), 0)
    jan, bra = mat("liso", "4A7A9C", .35), mat("liso", "FFF6E4", .8)
    n, a = max(2, int(w / 2.3)), max(1, int((h - 1) / 2.9))
    for lado in (-1, 1):
        for r in range(a):
            z = 2.1 + 2.9 * r
            if z + 1 > h:
                break
            g.caixa((0, lado * (d / 2 + .02), z - .85), (w * .94, .16, .14), bra, 0)
            for c in range(n):
                g.caixa((-w / 2 + w * (c + .5) / n, lado * (d / 2 + .02), z), (1.15, .10, 1.45), bra, 0), g.caixa((-w / 2 + w * (c + .5) / n, lado * (d / 2 + .05), z), (.90, .10, 1.2), jan, 0)
            for c in range(max(1, int(d / 3))):
                g.caixa((lado * (w / 2 + .03), -d / 2 + d * (c + .5) / max(1, int(d / 3)), z), (.10, .95, 1.25), jan, 0)
    t = mat("liso", TELHAS[(i * 5 + 2) % 6], .85)
    if telhado if telhado is not None else h < 13:
        g.telhado(h, w + .7, d + .7, w * .5, t)
    else:
        g.caixa((0, 0, h + .22), (w + .5, d + .5, .5), t, 0), g.caixa((w * .2, 0, h + 1.0), (1.8, 1.8, 1.4), bra, 0), g.caixa((-w * .22, d * .15, h + 1.1), (1.5, 1.5, 1.6), mat("liso", "C8A070", .9))


def arvore(k, x, y, e, i):
    peca(k, f"CommonTree_{1 + i % 5}", (x, y, 0), 53 * i, e, {"Leaves_NormalTree": ("8CD05A", "FFB4C8", "FFD870", "6CC060")[i % 4]}, brilho=1.12)


def prefeitura(k, x, y):
    g, cl, az, ou = k.dentro(k.grupo((x, y, 0))), mat("liso", "FBF0DA", .85), mat("liso", "3F6FB0", .7), mat("liso", "F0BC40", .4)
    g.caixa((0, 0, 5), (17, 8, 10), cl, 0), g.caixa((0, 0, 10.3), (18, 9, .6), ou, 0), g.caixa((0, -4.6, .4), (12, 3, .8), mat("liso", "D8CCB8", .9), 0), g.caixa((0, -5.4, .2), (13, 3, .4), mat("liso", "D8CCB8", .9), 0)
    for i in range(6):
        g.cilindro((-5 + 2 * i, -5, 4.2), .42, 7.0, mat("liso", "FFFAF0", .8), .34, 0, lados=10)
    g.caixa((0, -4.9, 8.1), (12, 2.4, .9), ou, 0), prisma(g, (0, -4.9, 9.6), 6.6, 2.2, az, .32)
    g.caixa((0, 0, 13.4), (5, 5, 6), cl, 0), g.caixa((0, 0, 16.6), (5.8, 5.8, .5), ou, 0), g.cilindro((0, 0, 19), 3.3, 4.4, az, .15, 0, lados=8), g.cilindro((0, 0, 22), .08, 2.4, ou, None, 0, lados=6)
    g.cilindro((0, -2.56, 14.2), 1.6, .2, mat("liso", "FFFFFF", .6), None, 0, (90, 0, 0), lados=14), g.caixa((0, -2.72, 14.7), (.2, .1, 1.1), mat("liso", "2A2A34"), 0), g.caixa((.4, -2.72, 14.2), (.9, .1, .2), mat("liso", "2A2A34"), 0)
    for s in (-1, 1):
        for z in (3, 6.8):
            for q in (5.2, 7.2):
                g.caixa((s * q, -4.05, z), (1.2, .12, 2.0), mat("liso", "4A7A9C", .35), 0)
        g.cilindro((s * 9.6, -5, 5), .08, 10, mat("liso", "8A6A40"), None, 0, lados=6), g.caixa((s * 9.6 + .95, -5, 9.2), (1.8, .06, 1.1), mat("liso", ("E8485A", "F0BC40")[s > 0], .9), 0)
    g.caixa((0, -4.1, 2.2), (2.4, .2, 3.8), mat("liso", "8A5530", .6), 0), g.texto("PREFEITURA", (0, -6.2, 8.1), .85, mat("liso", "3F6FB0", .7))


def palanque(k, x, y):
    g, md = k.dentro(k.grupo((x, y, 0))), arte("tabua", "FFFFFF", 1.4, 1.1)
    g.caixa((0, 0, .45), (4.4, 3.0, .9), md, 0), g.caixa((0, -1.52, .45), (4.4, .05, .8), mat("liso", "3F6FB0", .9), 0), g.caixa((2.6, .2, .22), (.8, 1.4, .45), md, 0)
    for s in (-1, 1):
        g.cilindro((s * 2.05, 1.35, 2.2), .06, 3.0, mat("liso", "8A6A40"), None, 0, lados=6)
    g.caixa((0, 1.35, 3.0), (4.1, .06, 1.2), mat("liso", "E8485A", .9), 0), g.texto("FESTA DA CIDADE", (0, 1.28, 3.0), .40, mat("liso", "FFF6E4", .8))


def quarto(k, lote):
    """Quarto do Lucas no segundo andar: caixa oca, aberta atras (-Y), com janela grande para a praca (+Y)."""
    x, y, z = QUARTO
    g, pa, md = k.dentro(k.grupo((x, y, z))), mat("liso", "8FC8D8", .9), arte("tabua", "FFFFFF", 1.4, 1.1)
    q = lote.em(x, y)
    q.caixa((0, 0, 2.93), (5.4, 5.0, 5.86), mat("liso", "F4C95A", .9)), q.caixa((0, 2.55, 1.2), (1.3, .1, 2.4), mat("liso", "2E8C84", .7)), q.telhado(9.1, 6.2, 5.8, 2.4, mat("liso", "C8503A", .85))
    for s in (-1, 1):
        q.caixa((s * 1.7, 2.54, 3.9), (1.2, .1, 1.3), mat("liso", "4A7A9C", .35)), q.caixa((s * 1.7, 2.52, 1.9), (1.0, .1, 1.3), mat("liso", "4A7A9C", .35))
    g.caixa((0, 0, -.06), (5.2, 4.8, .14), md, 0), g.caixa((0, 0, 3.06), (5.5, 5.1, .16), mat("liso", "FFF6E4", .9), 0)
    for s in (-1, 1):
        g.caixa((s * 2.6, 0, 1.5), (.14, 4.8, 3.0), pa, 0)
    fx = mat("liso", "F4C95A", .9)
    g.caixa((0, 2.4, .45), (5.2, .16, .9), fx, 0), g.caixa((0, 2.4, 2.75), (5.2, .16, .5), fx, 0)                   # parede da janela: vao |x| < 1.3, z .9 a 2.5
    for s in (-1, 1):
        g.caixa((s * 1.95, 2.4, 1.7), (1.3, .16, 1.6), fx, 0), g.caixa((s * 1.33, 2.4, 1.7), (.10, .24, 1.7), mat("liso", "FFFFFF", .6), 0)
        g.caixa((s * 1.9, 2.62, 1.7), (.06, .06, 1.6), mat("liso", "2E8C84"), 0), g.caixa((s * 1.92, 2.58, 1.7), (1.1, .06, 1.62), mat("liso", "2E8C84", .7), 0)
    g.caixa((0, 2.4, .92), (2.8, .34, .08), mat("liso", "FFFFFF", .6), 0), g.caixa((0, 2.4, 2.52), (2.8, .24, .08), mat("liso", "FFFFFF", .6), 0)
    c = g.dentro(g.grupo((-1.55, -.2, 0), 0))                                                                       # cama com a cabeceira na parede esquerda
    c.caixa((0, 0, .24), (1.5, 2.1, .30), mat("liso", "8A5530", .6), 0), c.caixa((0, 0, .46), (1.4, 2.0, .20), mat("liso", "FFFFFF", .9), 0), c.caixa((0, 1.05, .6), (1.5, .1, 1.1), mat("liso", "8A5530", .6), 0)
    c.caixa((0, .75, .62), (.9, .4, .16), mat("liso", "FFF1C8", .9), .03), c.caixa((0, -.42, .55), (1.46, 1.15, .14), mat("listras", "E8485A", .9, 1, "FFF6E4"), .02)
    g.caixa((2.0, 1.4, .45), (.9, .9, .9), mat("liso", "A86A3C", .7), 0)
    for i, (dx, h) in enumerate(((-.22, .5), (.2, .34))):                                                            # trofeus
        q, ou = g.dentro(g.grupo((2.0 + dx, 1.35 + .12 * i, .9))), mat("liso", "F0BC40", .35)
        q.caixa((0, 0, .05), (.2, .2, .1), mat("liso", "4A2E1E"), 0), q.cilindro((0, 0, .1 + h * .3), .025, h * .6, ou, None, 0, lados=6), q.cilindro((0, 0, .1 + h * .75), .06, h * .4, ou, .13, 0, lados=10)
    for i, (yy, cc, tx) in enumerate(((-1.2, "FFF6E4", "FAMOSO!"), (.4, "F4C95A", "REI DA DANÇA"))):
        g.caixa((2.50, yy, 1.85), (.04, 1.35, 1.0), mat("liso", cc, .9), 0, ), g.texto(tx, (2.47, yy, 2.1), .22, mat("liso", "C8352B", .9), (90, 0, -90)), g.caixa((2.47, yy, 1.62), (.02, .9, .36), mat("liso", "4A7A9C", .9), 0)
    return g


def vila(hora):
    k, r = pecas.Kit("VILA"), random.Random(12)
    lote = Lote(k)
    k.caixa((0, 10, -.16), (420, 420, .20), mat("liso", "8CC85E", .95), 0)
    k.caixa((0, 1, -.05), (34, 40, .10), arte("calcada", "FFF0D8", 3.4, 1.15), 0)
    for R, c, z in ((8.4, "E8785A", .008), (7.8, "FFF0D0", .012), (5.4, "3FA8A0", .016), (4.9, "FFF0D0", .020), (2.2, "F0BC40", .024)):          # desenho no chao: pista de danca
        k.cilindro((0, 2, z - .02), R, .05, arte("calcada", c, 1.8, 1.1), None, 0, lados=14)
    asf, gui = mat("liso", "8C8798", .95), mat("liso", "FFF3DF", .9)
    ruas = [(-24.5, 10, 6, 190), (24.5, 10, 6, 190), (-52, 10, 6, 190), (52, 10, 6, 190), (0, -34, 200, 6), (0, 46, 200, 6), (0, 78, 200, 6), (0, -27, 6, 14), (0, -70, 6, 70)]
    for x, y, w, d in ruas:
        k.caixa((x, y, -.045), (w, d, .06), asf, 0), k.caixa((x, y, -.052), (w + 1.2, d + 1.2, .05), gui, 0)
        n = int(max(w, d) / 5)
        for j in range(n):
            q = -max(w, d) / 2 + 5 * j + 2
            k.caixa((x + (q if w > d else 0), y + (0 if w > d else q), -.008), (2, .16, .012) if w > d else (.16, 2, .012), gui, 0)
    for i, (x, y, g, L, P, a) in enumerate(((-18.4, -11.5, 90, 6, 6, 2), (-18.4, -4, 90, 8, 6, 3), (-18.4, 4.5, 90, 6, 6, 2), (-18.4, 12, 90, 8, 6, 3), (18.4, -10, -90, 8, 6, 2), (18.4, -2, -90, 6, 6, 3), (18.4, 5.5, -90, 8, 6, 2), (18.4, 14, -90, 6, 6, 3),
                                            (-14.5, 26, 0, 6, 6, 3), (14.5, 26, 0, 6, 6, 2))):
        casa(k, x, y, g, L, P, a, PAREDES[i % 8], TELHAS[(i * 5 + 1) % 6], i, False, "6A9AB8")
    prefeitura(k, 0, 33), palanque(k, -9, 6), quarto(k, lote)
    i = 0
    for y in list(range(-94, -38, 11)) + [-26.5] + [55, 66, 88, 100, 112]:                                      # bairro
        for x in range(-94, 100, 11):
            if abs(x) < 6 and y < 0 or abs(abs(x) - 24.5) < 6 or abs(abs(x) - 52) < 6 or (y == -26.5 and 3 < x < 19):
                continue
            i += 1
            h = r.uniform(5, 9) if abs(x) < 40 and y < 0 or y == -26.5 else r.uniform(6, 21)
            bloco(lote, x + r.uniform(-.6, .6), y + r.uniform(-.8, .8), r.uniform(6.5, 9), r.uniform(6.5, 8.5), h, i + r.randrange(3), 0)
    for y in range(-24, 44, 11):
        for x in (-94, -83, -72, -63, -41, -33, 33, 41, 63, 72, 83, 94):
            i += 1
            bloco(lote, x, y, r.uniform(6.5, 8.6), r.uniform(6.5, 8.6), r.uniform(6, 14) if abs(x) < 50 else r.uniform(8, 24), i + r.randrange(3), 90)
    for j, (x, y) in enumerate(((-13.6, -15), (13.6, -15), (-13.4, 19.5), (13.4, 19.5), (-14.2, .3), (14.2, 1.8), (-10, 24), (10, 24), (-21, 20), (21, 21), (-5, -20.5), (4.4, -21))):
        arvore(k, x, y, .85 + .2 * r.random(), j), k.cilindro((x, y, .16), 1.05, .32, arte("tijolo", "D8CCB8", 1.4, 1.2), None, 0, lados=10)
        mato(k, [(x + .8 * math.cos(a), y + .8 * math.sin(a)) for a in range(6)], j, flor=.6)
    for j in range(46):
        a = r.uniform(0, 6.28)
        x, y = 118 * math.cos(a) * r.uniform(.95, 1.35), 10 + 118 * math.sin(a) * r.uniform(1, 1.3)
        k.cilindro((x, y, 2), .5, 4, mat("liso", "7A5236"), None, 0, lados=5), k.bola((x, y, 6), r.uniform(3, 4.6), mat("liso", ("6CB85A", "8CCB5E", "F0A3B8")[j % 3], .95), .16, j, 2)
    for x, y, a, b, c, h in ((-150, 190, 90, 60, 46, "7CC46A"), (10, 235, 130, 60, 40, "8CD07A"), (165, 180, 90, 60, 42, "6CB85E"), (-215, 40, 60, 110, 38, "7CC46A"), (215, 40, 60, 110, 38, "8CD07A")):
        k.bola((x, y, -6), (a, b, c), mat("liso", h, .95), .06, int(x), 3)
    for y in (-13, -6, 14):
        if -13 < y < 19:                                                  # o meio da praca e do gigante
            continue
        bandeirinhas(k, (-15, y, 7.2), (15, y, 7.2), 34, 1.0)
    for x, y in ((-12, -9), (12, -9), (-12, 9), (12, 9)):
        k.cilindro((x, y, 1.6), .07, 3.2, mat("liso", "3A2E40", .5), None, 0, lados=6), k.bola((x, y, 3.4), .24, mat("luz", "FFE8B8", forca=.7), 0, 0, 2), k.caixa((x, y, .1), (.5, .5, .2), gui, 0)
    for x, y, g in ((-12.6, -3, 90), (12.6, -5, -90), (12.4, 10.5, -90)):                                           # bancos
        q = k.dentro(k.grupo((x, y, 0), g))
        q.caixa((0, 0, .42), (1.9, .55, .08), mat("liso", "A86A3C", .7), 0), q.caixa((0, .28, .78), (1.9, .07, .5), mat("liso", "A86A3C", .7), 0)
        for s in (-1, 1):
            q.caixa((s * .75, 0, .2), (.08, .5, .4), mat("liso", "3A2E40"), 0)
    lote.fechar()
    aj = _dourada(hora)(k)
    return dict(aj, longe=520, sombra=70), _luzes(k), None


def banheiro(hora):
    """Banheiro 4 x 4: banheira de frente em (0, .6) com espuma ate .82, chuveiro, pato de borracha e cortina."""
    k = pecas.Kit("BANHEIRO")
    az, br, ou = mat("liso", "8FD0D0", .5), mat("liso", "FFFFFF", .35), mat("liso", "F0BC40", .35)
    for i in range(9):
        for j in range(9):
            k.caixa((-2 + .5 * i, -2.2 + .5 * j, -.03), (.5, .5, .06), mat("liso", ("FFFFFF", "5FB8BC")[(i + j) % 2], .4), 0)
    k.caixa((0, 1.95, 1.5), (4.6, .1, 3.0), az, 0), k.caixa((-2.25, 0, 1.5), (.1, 4.4, 3.0), az, 0), k.caixa((2.25, 0, 1.5), (.1, 4.4, 3.0), az, 0), k.caixa((0, 0, 3.05), (4.6, 4.6, .1), br, 0)
    for z in (1.15, 1.25):
        k.caixa((0, 1.88, z), (4.5, .04, .05), ou if z > 1.2 else br, 0)
    for i in range(9):
        k.caixa((-2 + .5 * i, 1.89, 1.5), (.015, .02, 3), br, 0)
    k.caixa((0, .6, .33), (2.1, 1.05, .56), br, .05), k.caixa((0, .6, .62), (2.25, 1.18, .08), br, .03)
    r = random.Random(3)
    for i in range(46):
        a = r.uniform(0, 6.28)
        k.bola((.92 * math.cos(a) * r.uniform(.3, 1), .6 + .42 * math.sin(a) * r.uniform(.4, 1), .70 + r.uniform(0, .10)), r.uniform(.08, .17), mat("liso", ("FFFFFF", "EAF6FF")[i % 2], .3), 0, i, 2)
    for s in (-1, 1):
        for t in (-1, 1):
            k.bola((s * .85, .6 + t * .4, .05), .08, ou, 0, 0, 2)
    k.tubo([(.85, 1.8, .7), (.85, 1.8, 2.4), (.6, 1.4, 2.5), (.4, 1.1, 2.42)], .03, ou, lados=2), k.cilindro((.38, 1.06, 2.36), .17, .06, ou, .10, 0, (20, 0, 0), lados=12)
    k.bola((-.72, .18, .84), .10, mat("liso", "FFD23F", .4), 0, 0, 2), k.bola((-.72, .13, .95), .065, mat("liso", "FFD23F", .4), 0, 0, 2), k.cilindro((-.72, .06, .94), .03, .06, mat("liso", "F0803A", .4), .01, 0, (90, 0, 0), lados=6)
    for i in range(9):
        k.caixa((-1.35 - .07 * i, .05 + .02 * (i % 2), 1.45), (.07, .05 + .03 * (i % 2), 2.3), mat("liso", ("F0A3B8", "FFF6E4")[i % 2], .9), 0)
    k.tubo([(-2.2, .05, 2.64), (2.2, .05, 2.64)], .025, ou, lados=1)
    k.caixa((1.75, 1.6, .45), (.7, .5, .9), mat("liso", "E8785A", .6), 0), k.caixa((1.75, 1.6, .93), (.8, .6, .08), br, 0), k.cilindro((1.75, 1.86, 1.9), .42, .05, mat("liso", "D8F0FA", .1), None, 0, (90, 0, 0), lados=14)
    k.luz('AREA', 60, "FFF1DC", (0, -1.0, 2.9), (0, .4, .8), shape='DISK', size=1.6)
    pecas.ceu([(0, "D8F0F4"), (1, "8AC8E8")], None, .7)
    return dict(exposicao=.05, rebate="E8F4F4", ambiente=.8, acab=dict(brilho=.08, limiar=1.5, vinheta=.16, sat=1.12)), _luzes(k), None


CENARIOS = dict(vila=vila, banheiro=banheiro)
_SOL = ((0, "FFE6C8", 1), (0, "FFFFFF", 1))
ATOR = {"vila_dia": _SOL, "vila_tarde": _SOL, "banheiro_dia": ((8, "FFF1DC", .9), (14, "FFFFFF", .8))}
