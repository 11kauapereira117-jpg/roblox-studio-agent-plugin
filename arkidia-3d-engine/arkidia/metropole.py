"""Cenarios do perfil adulto (TikTok/Facebook): cidade moderna, apartamento, loja, restaurante, quadra, escritorio, concessionaria e mansao.

Medidas em metros, camera quase sempre olhando para +Y. Todo assento tem o tampo a .385 m (acoes.sentar). O que se mexe fica em aderecos.py."""
import math
import random

import bpy

from . import pecas
from .pecas import mat

FACHADAS = ("E9DFD0", "C9785A", "6F8FA8", "D9B26A", "8FA58C", "B7A9BC", "F2EADF", "A65248", "5F7F86", "D8C3A5")
LOJAS = (("CAFÉ 24H", "2F6B5A"), ("PIZZARIA", "C8352B"), ("BARBEARIA", "23262E"), ("MERCADO", "E08A2B"), ("ACADEMIA", "3A5FB0"), ("FARMÁCIA", "2F9C6A"), ("LAVANDERIA", "3D8FB5"), ("LANCHES", "D8A02C"))
AR = dict(aberto=True, longe=600, sombra=90, acab=dict(brilho=.06, limiar=1.5, vinheta=.16, sat=1.16))


def _luzes(k):
    return {o.name: o for o in k.col.objects if o.type == 'LIGHT'}


def _dia(k, alvo=(-8, -7, 12), forca=3.6):
    k.luz('SUN', forca, "FFEBCB", alvo, (0, 0, 0), angle=.015)
    pecas.ceu([(0, "E4F2FA"), (.14, "B4DCF5"), (.45, "6CB2EA"), (1, "3A80CF")], "FFFFFF", 1.0, 1.0)


def predio(k, loc, giro, w, d, n, i, perto=False, terreo=True):
    """Predio de frente para -Y local: faixas de vidro, varandas, terreo com loja quando perto."""
    g, r = k.dentro(k.grupo(loc, giro)), random.Random(i * 13 + 5)
    c = FACHADAS[i % len(FACHADAS)]
    par, esc = mat("reboco" if perto else "liso", c, .85), mat("liso", "2A2F38", .5)
    vid = mat("liso", ("33566B", "3E6A78", "2C4660")[i % 3], .10)
    cl = mat("liso", "F1ECE3", .6)
    t0, h = 3.6, 3.6 + 3.0 * n
    g.caixa((0, d / 2, h / 2), (w, d, h), par, .04 if perto else 0)
    g.caixa((0, d / 2, h + .18), (w + .3, d + .3, .36), cl, 0)
    est = i % 4
    m = max(2, round(w / 2.4))
    for a in range(n):
        z = t0 + 3.0 * a + 1.55
        if est == 0:                                                  # fita de vidro corrida
            g.caixa((0, -.02, z), (w - .8, .10, 1.7), vid, 0)
            g.caixa((0, -.10, z - 1.0), (w - .4, .30, .16), cl, 0)
        for j in range(m):
            x = -w / 2 + w * (j + .5) / m
            if est == 0:
                g.caixa((x + w / m / 2, -.06, z), (.08, .10, 1.7), esc, 0)
            elif est == 1:                                            # varanda
                g.caixa((x, -.02, z), (w / m * .66, .10, 2.0), vid, 0)
                g.caixa((x, -.45, z - 1.08), (w / m * .80, .90, .14), cl, 0)
                g.caixa((x, -.88, z - .60), (w / m * .80, .05, .85), mat("liso", "8FB6C4", .1), 0)
                if perto and (j + a) % 2:
                    g.bola((x + .5, -.6, z - .75), .26, mat("folha", "4E8C45", .7), .2, i + j + a, 2)
            else:                                                     # janela com moldura; luz acesa aqui e ali
                g.caixa((x, -.03, z), (w / m * .56, .12, 1.65), cl, 0)
                g.caixa((x, -.07, z), (w / m * .56 - .16, .10, 1.49), vid, 0)
                if perto and (j * 3 + a + i) % 5 == 0:
                    g.caixa((x, -.32, z - 1.0), (.75, .45, .42), mat("liso", "DADCDD", .5), .02)      # ar condicionado
        if est in (2, 3):
            for s in (-1, 1):
                for y in range(1, int(d / 3)):
                    g.caixa((s * (w / 2 + .02), y * 3, z), (.10, 1.2, 1.4), vid, 0)
    for j in range(r.randrange(1, 4)):
        g.caixa((r.uniform(-.3, .3) * w, d * r.uniform(.3, .7), h + .9), (r.uniform(1, 2.2), 1.4, 1.4), cl, 0)
    if r.random() < .4:
        g.cilindro((w * .25, d * .5, h + 1.7), .9, 2.0, mat("madeira" if perto else "liso", "8A5A3A", .8), .9, 0, lados=14)
    if terreo:
        nome, cor = LOJAS[i % len(LOJAS)]
        g.caixa((0, -.05, 1.55), (w - .7, .12, 2.7), mat("liso", "1D2A33", .08), 0)
        g.caixa((0, -.16, 3.25), (w - .5, .26, .72), mat("liso", cor, .45), .03 if perto else 0)
        if perto:
            g.texto(nome, (0, -.32, 3.25), .46, mat("luz", "FFF6E0", forca=1.0))
            for j in range(m + 1):
                g.caixa((-(w - .7) / 2 + (w - .7) * j / m, -.12, 1.55), (.09, .12, 2.7), esc, .01)
            g.caixa((w * .22, -.14, 1.15), (1.1, .10, 2.2), mat("liso", cor, .4), .02)
            g.caixa((-w * .20, .02, 1.3), (w * .35, .06, 1.6), mat("luz", "FFD9A0", forca=.7), 0)
            if i % 2:
                g.toldo((-w * .16, -.30, 2.86), w * .5, 1.2, mat("listras", cor, .75, 1, "FFF7E8"), .36)


def arv(k, x, y, e=1.0, i=0):
    g = k.dentro(k.grupo((x, y, 0), i * 47, e))
    g.cilindro((0, 0, 1.1), .12, 2.3, mat("madeira", "6B4A34", .8), .08, 0, lados=10)
    for a, b, z, r in ((0, 0, 3.1, .95), (.5, .15, 2.6, .62), (-.5, -.2, 2.7, .68), (.05, .1, 3.8, .60)):
        g.bola((a, b, z), r, mat("folha", ("4F8F45", "6BA84C", "3F7F4F")[i % 3], .7), .17, i, 3)


def palmeira(k, x, y, h=5.0, i=0):
    g = k.dentro(k.grupo((x, y, 0), i * 61))
    pts = [(0, 0, 0), (.12, 0, h * .35), (.32, 0, h * .7), (.62, 0, h)]
    g.tubo(pts, .13, mat("madeira", "8C6A48", .85))
    for j in range(11):
        a = j * 2 * math.pi / 11 + i
        q = (math.cos(a), math.sin(a))
        l = []
        for t in range(7):
            u = t / 6
            c, z, w = 2.1 * u, h + .55 * math.sin(u * 2.2) - 1.25 * u * u, .30 * math.sin(math.pi * min(1, .12 + u * .88)) + .02
            l.append([(.62 + q[0] * c - q[1] * w, q[1] * c + q[0] * w, z - .10), (.62 + q[0] * c, q[1] * c, z), (.62 + q[0] * c + q[1] * w, q[1] * c - q[0] * w, z - .10)])
        g.folha(l, mat("folha", ("4E9A4A", "3F8A4C")[j % 2], .6), .012)
    for j in range(4):
        g.bola((.62 + .16 * math.cos(j * 1.6), .16 * math.sin(j * 1.6), h - .12), .12, mat("liso", "7A5030", .6), 0, j, 2)


def quarteiroes(k, sem, xs=(-58, -40, -22, 22, 40, 58), ys=range(-40, 75, 15), alt=(3, 9)):
    """Miolo da cidade em volta do lugar principal; sem(x, y) diz onde nao construir."""
    r = random.Random(3)
    i = 0
    for x in xs:
        for y in ys:
            i += 1
            if sem(x, y):
                continue
            predio(k, (x + r.uniform(-1, 1), y, 0), r.choice((0, 90, -90, 180)) if abs(x) > 30 else (-90 if x > 0 else 90), r.uniform(8, 12), r.uniform(8, 11), r.randrange(*alt), i, False, abs(x) < 30)


# ---- avenida ------------------------------------------------------------------------------------------------

def avenida(hora):
    """Avenida ao longo de +Y: asfalto |x| < 5.4, calcadas ate 9 (altura .15), predios depois; cruzamento em y = 20; ponto de onibus em (7.2, 3)."""
    k = pecas.Kit("AVENIDA")
    k.caixa((0, 30, -.40), (460, 460, .30), mat("reboco", "A9B08F", .9), 0)
    asf, cal, br = mat("asfalto", "5B5E68", .9, .8), mat("laje", "CFC6B8", .85, .8), mat("liso", "F4F1E8", .8)
    k.caixa((0, 20, -.10), (10.8, 130, .20), asf, 0)
    k.caixa((0, 20, -.099), (130, 9, .20), asf, 0)
    for s in (-1, 1):
        for y, l in ((-15, 60), (56, 61)):
            k.caixa((s * 7.3, y, 0), (3.8, l, .30), cal, 0)
            k.caixa((s * 5.45, y, .01), (.24, l, .32), mat("reboco", "EDE6D8", .8), .03)
        k.caixa((s * .12, -15, .004), (.09, 58, .012), mat("liso", "F2C22E", .7), 0)
        k.caixa((s * .12, 56, .004), (.09, 60, .012), mat("liso", "F2C22E", .7), 0)
        for j in range(20):
            for y0 in (-43, 27):
                k.caixa((s * 2.8, y0 + j * 3, .004), (.13, 1.5, .012), br, 0)
        for y in (13.6, 26.4):
            for j in range(10):
                k.caixa((-4.7 + 1.04 * j, y, .005), (.55, 2.4, .014), br, 0)
    r, i = random.Random(8), 0
    for s in (-1, 1):
        for y0, y1 in ((-44, 14), (26, 84)):
            y = y0
            while y < y1 - 6:
                w = min(r.uniform(8.5, 12), y1 - y)
                if y1 - y - w < 6:
                    w = y1 - y
                predio(k, (s * 9.2, y + w / 2, .14), -90 if s > 0 else 90, w - .3, 10, 2 + (i * 3 + (s > 0) * 2) % 5, i * 3 + (s > 0), -26 < y < 50)
                y, i = y + w, i + 1
    quarteiroes(k, lambda x, y: abs(y - 20) < 8, xs=(-62, -44, -28, 28, 44, 62), ys=range(-44, 100, 16))
    for x, y, w, h, c in ((-30, 150, 16, 50, "7D97AE"), (0, 165, 20, 66, "5F7F96"), (28, 150, 15, 44, "A7B4BF"), (-66, 140, 18, 38, "B49A86"), (62, 145, 18, 56, "6C8794")):       # torres no fim da avenida
        k.caixa((x, y, h / 2), (w, 14, h), mat("liso", c, .35), 0)
        for z in range(4, int(h) - 1, 3):
            k.caixa((x, y - 7.05, z), (w - 1.2, .12, 1.7), mat("liso", "34546A", .1), 0)
    for s in (-1, 1):
        for j, y in enumerate((-34, -26, -18, -10, 9, 32, 40, 48, 56, 64)):
            arv(k, s * 6.5, y, 1.0 + .12 * (j % 3), j + (s > 0))
            k.caixa((s * 6.5, y, .16), (1.0, 1.0, .06), mat("reboco", "7A5E48", .9), .01)
        for y in (-30, -14, -1.2, 28, 44, 60):                          # postes de rua modernos
            k.cilindro((s * 5.85, y, 3.2), .07, 6.2, mat("liso", "3A3F48", .4), .05, lados=12)
            k.caixa((s * 5.0, y, 6.25), (1.9, .14, .10), mat("liso", "3A3F48", .4), .02)
            k.caixa((s * 4.3, y, 6.18), (.6, .22, .06), mat("luz", "FFF3D8", forca=.6), .01)
        for y in (15.2, 24.8):                                       # semaforos
            k.cilindro((s * 6.0, y, 2.2), .06, 4.2, mat("liso", "2A2E36", .4), lados=12)
            k.caixa((s * 6.0, y, 3.9), (.32, .30, .95), mat("liso", "1C1F25", .4), .04)
            for q, c in enumerate(("35C46A", "F2C22E", "E2443A")):
                k.cilindro((s * 6.0, y - .16 if y < 20 else y + .16, 3.62 + .28 * q), .10, .04, mat("luz", c, forca=1.6 if q == 0 else .15), rot=(90, 0, 0), lados=16)
        for j, (y, c) in enumerate(((-22, "D9D9D6"), (-6.5, "2E4F7A"), (6.5, "A83A32"), (36, "3E7A56"), (52, "E0A33A"))):       # carros estacionados
            k.carro((s * 4.45, y, 0), 90 * s, c)
    # ponto de onibus
    g = k.dentro(k.grupo((7.35, 3, .15), -90))
    me, vi = mat("liso", "2A3038", .4), mat("liso", "9CC4D2", .08)
    for x in (-1.5, 1.5):
        g.caixa((x, .55, 1.2), (.08, .08, 2.4), me, .01)
        g.caixa((x, -.45, 1.2), (.08, .08, 2.4), me, .01)
    g.caixa((0, .05, 2.44), (3.4, 1.5, .10), mat("liso", "E2572B", .45), .03)
    g.caixa((0, .58, 1.25), (2.9, .04, 1.9), vi, 0)
    g.caixa((0, .28, .36), (2.2, .42, .05), mat("madeira", "A5683C", .5), .02)
    for x in (-.9, .9):
        g.caixa((x, .28, .17), (.08, .34, .34), me, .01)
    g.caixa((0, -.62, 2.62), (1.6, .10, .34), mat("liso", "2E5FC2", .4), .02)
    g.texto("ÔNIBUS", (0, -.69, 2.62), .24, mat("luz", "FFFFFF", forca=.8))
    for x, y, c in ((-8.2, -3, "2E5FC2"), (8.4, -12, "2F9C6A"), (-8.3, 9.5, "C8352B")):                                   # lixeiras e banca
        k.cilindro((x, y, .62), .26, .95, mat("liso", c, .4), .30)
    g = k.dentro(k.grupo((-7.6, 5.4, .15), 90))
    g.caixa((0, .3, 1.15), (2.6, 1.3, 2.3), mat("liso", "2F6B5A", .5), .05)
    g.caixa((0, -.38, 1.35), (2.2, .06, 1.2), mat("luz", "FFE2B0", forca=.6), 0)
    for j in range(16):
        g.caixa((-1.0 + .28 * (j % 8), -.44, 1.08 + .5 * (j // 8)), (.22, .04, .32), mat("liso", ("E2572B", "F2C22E", "3A6FC0", "F1ECE3", "7A3FA0")[j % 5], .5), 0)
    g.toldo((0, -.36, 2.35), 2.7, 1.0, mat("listras", "2F6B5A", .75, 1, "FFF7E8"), .3)
    # painel de propaganda no alto
    g = k.dentro(k.grupo((-9.0, 2, 0), 90))
    g.caixa((0, -.3, 8.4), (6.6, .20, 3.0), mat("liso", "20242C", .4), .05)
    g.caixa((0, -.42, 8.4), (6.3, .05, 2.7), mat("luz", "F06A3A", forca=.7), 0)
    g.texto("SEJA 2.", (0, -.47, 8.8), 1.15, mat("luz", "FFF6E0", forca=1.2))
    g.texto("CLONE-SE HOJE", (0, -.47, 7.75), .52, mat("luz", "FFF6E0", forca=1.2))
    _dia(k)
    return dict(AR, exposicao=-.30, rebate="F2DEC4", ambiente=.55), _luzes(k), None


# ---- moveis -------------------------------------------------------------------------------------------------

def sofa(k, loc, giro=0, w=2.3, cor="4B6A78", almofadas=("E2572B", "F2C98A")):
    """Tampo a .385; o encosto fica em +Y local."""
    g, t = k.dentro(k.grupo(loc, giro)), mat("tecido", cor, .9)
    g.caixa((0, .10, .17), (w, .95, .20), t, .05)
    n = max(1, round(w / .85))
    for j in range(n):
        x = -(w - .44) / 2 + (w - .44) * (j + .5) / n
        g.caixa((x, .02, .315), ((w - .46) / n, .80, .14), t, .05, seg=5)
        g.caixa((x, .50, .66), ((w - .46) / n, .24, .58), t, .08, (-8, 0, 0), 5)
    for s in (-1, 1):
        g.caixa((s * (w / 2 - .11), .10, .36), (.22, .95, .50), t, .07, seg=5)
        for y in (-.28, .48):
            g.caixa((s * (w / 2 - .2), y, .04), (.07, .07, .08), mat("madeira", "7A5236", .5), .01)
    for j, c in enumerate(almofadas):
        g.caixa(((-1) ** j * (w / 2 - .42), .30, .60), (.40, .16, .40), mat("malha", c, .9), .07, (-14, 0, (-1) ** j * 8), 5)
    return g


def cad(k, x, y, giro=0, cor="C9785A", z=0, perna="2A2F38"):
    """Cadeira moderna: tampo a .385, encosto em +Y local."""
    g, m = k.dentro(k.grupo((x, y, z), giro)), mat("liso", perna, .4)
    g.caixa((0, 0, .355), (.52, .50, .06), mat("tecido", cor, .8), .025)
    g.caixa((0, .27, .74), (.50, .05, .42), mat("tecido", cor, .8), .024, (-6, 0, 0))
    for a in (-.22, .22):
        g.caixa((a, .245, .50), (.035, .035, .36), m, .008, (-4, 0, 0))
        for b in (-.20, .22):
            g.caixa((a, b, .165), (.035, .035, .33), m, .008)


def mesa_red(k, x, y, r=.55, h=.74, cor="8A5A3A"):
    k.cilindro((x, y, h - .025), r, .05, mat("madeira", cor, .4), ch=.012, lados=40)
    k.cilindro((x, y, h / 2), .045, h - .05, mat("liso", "24272E", .4))
    k.cilindro((x, y, .02), r * .55, .04, mat("liso", "24272E", .4))


def planta(k, x, y, h=1.2, z=0, i=0, vaso="E9E2D6"):
    g = k.dentro(k.grupo((x, y, z), i * 50))
    g.cilindro((0, 0, h * .15), h * .13, h * .30, mat("liso", vaso, .5), h * .17)
    for j in range(9):
        a, l = j * 2.4, h * (.45 + .06 * (j % 4))
        q = (math.cos(a), math.sin(a))
        g.folha([[(q[0] * u * l * .8 - q[1] * w, q[1] * u * l * .8 + q[0] * w, h * .28 + l * (1.35 * u - .55 * u * u)) for w in (-.10 * h * math.sin(math.pi * (.1 + .88 * u)), 0, .10 * h * math.sin(math.pi * (.1 + .88 * u)))]
                 for u in (t / 6 for t in range(7))], mat("folha", ("3F8A4C", "5CA04E")[j % 2], .6), .008)


def caixote_(k, c, d, cor="C99A62"):
    k.caixa(c, d, mat("reboco", cor, .85), .012)
    k.caixa((c[0], c[1], c[2]), (d[0] * .16, d[1] + .004, d[2] + .004), mat("liso", "E8D2A8", .5), .004)


def noite_fora(k, y, larg, z0=-6, giro=0, x=0):
    """Cidade acesa vista pela janela."""
    r = random.Random(5)
    g = k.dentro(k.grupo((x, y, 0), giro))
    for j in range(int(larg / 3)):
        w, h = r.uniform(3, 5.5), r.uniform(9, 24)
        px, py = -larg / 2 + 3 * j, r.uniform(6, 26)
        g.caixa((px, py, z0 + h / 2), (w, 3, h), mat("liso", ("232C46", "2B3350", "1D2640")[j % 3], .8), 0)
        for _ in range(16):
            g.caixa((px + r.uniform(-.42, .42) * w, py - 1.53, z0 + r.uniform(.15, .95) * h), (.45, .05, .55), mat("luz", r.choice(("FFD28A", "FFE6B8", "8FC8FF")), forca=1.3), 0)


def dia_fora(k, y, larg, z0=-8, x=0, giro=0):
    r = random.Random(6)
    g = k.dentro(k.grupo((x, y, 0), giro))
    for j in range(int(larg / 5)):
        predio(g, (-larg / 2 + 5 * j, r.uniform(9, 30), z0), 0, r.uniform(5, 8), 6, r.randrange(3, 7), j + 11, False, False)


# ---- apartamento --------------------------------------------------------------------------------------------

def ap(hora):
    """Sala 7.2 x 6.4. Sofa em (0, .75) olhando para -Y, TV em y = -2.95, cozinha no fundo a esquerda, janela no fundo a direita, porta em x = 3.6, y = -1.4,
    escrivaninha em x = -3.3. Chao livre em y de -2.3 a -.1."""
    k, noite = pecas.Kit("AP"), hora == "noite"
    par, br = mat("liso", "E6DED2", .85), mat("liso", "F4F0E8", .5)
    ac, mad, pr = mat("liso", "3F5F68", .85), mat("madeira", "A8703F", .45), mat("liso", "23272F", .4)
    k.caixa((0, 0, -.05), (7.4, 6.6, .10), mat("tabua", "B98A5C", .42, 1, "6B4A30"), 0)
    k.caixa((0, 0, 2.98), (7.4, 6.6, .08), mat("liso", "F1ECE2", .85), 0)
    for c, d, m in (((-3.67, 0, 1.47), (.14, 6.6, 2.94), ac), ((3.67, 0, 1.47), (.14, 6.6, 2.94), par), ((0, -3.27, 1.47), (7.4, .14, 2.94), par),
                    ((-1.55, 3.27, 1.47), (4.3, .14, 2.94), par), ((3.45, 3.27, 1.47), (.5, .14, 2.94), par), ((1.9, 3.27, .30), (2.7, .14, .60), par), ((1.9, 3.27, 2.80), (2.7, .14, .30), par)):
        k.caixa(c, d, m, 0)
    for y in (-3.18, 3.18):
        k.caixa((-1.5 if y > 0 else 0, y, .06), (4.2 if y > 0 else 7.2, .03, .12), br, .006)
    k.caixa((1.9, 3.27, 1.62), (2.6, .05, .06), pr, .01)                                      # janelao
    for x in (.62, 1.9, 3.18):
        k.caixa((x, 3.26, 1.62), (.07, .10, 2.06), pr, .01)
    for s in (0, 1):
        l = [[(.62 + s * 2.56 + (1 - 2 * s) * .75 * i / 14, 3.10 + .035 * math.sin(i * 1.9), z) for i in range(15)] for z in (.08, 2.72)]
        k.folha(l, mat("tecido", "D9C6A8", .9), .01)
    k.cilindro((1.9, 3.10, 2.74), .018, 3.1, pr, rot=(0, 90, 0))
    (noite_fora if noite else dia_fora)(k, 3.6, 46, -9, 2)
    k.caixa((.1, -.35, .008), (4.0, 2.9, .016), mat("tecido", "D8CDBB", .95), .004)                       # tapete
    k.caixa((.1, -.35, .012), (3.6, 2.5, .016), mat("listras", "5E8088", .95, 1, "E4DACA"), .004)
    sofa(k, (0, .75, 0))
    # cozinha
    k.caixa((-2.2, 2.90, .44), (2.7, .60, .88), mat("liso", "2F4A52", .5), .015)
    k.caixa((-2.2, 2.88, .90), (2.8, .66, .05), mat("reboco", "EFE9DF", .3), .01)
    for j in range(4):
        k.caixa((-3.2 + .67 * j, 2.585, .46), (.62, .02, .74), mat("liso", "365761", .45), .008)
        k.caixa((-3.2 + .67 * j, 2.565, .76), (.22, .02, .02), mat("metal", "D9B26A", .3), .004)
    k.caixa((-2.2, 3.02, 2.02), (2.7, .36, .66), mad, .015)
    for j in range(3):
        k.caixa((-3.09 + .9 * j, 2.83, 2.02), (.86, .02, .62), mat("madeira", "B97E4A", .45), .008)
    k.caixa((-.42, 2.86, .95), (.74, .66, 1.90), mat("metal", "C5CACD", .3), .03)                       # geladeira
    k.caixa((-.42, 2.52, 1.22), (.72, .02, .012), pr, 0)
    for z in (.95, 1.45):
        k.caixa((-.70, 2.50, z), (.03, .04, .34), pr, .01)
    for j, c in enumerate(("E2572B", "F2C22E", "3A6FC0", "3E9A5C")):
        k.caixa((-.45 + .11 * (j % 3), 2.518, 1.5 + .10 * (j // 2)), (.08, .012, .08), mat("liso", c, .5), .004)
    k.cilindro((-2.9, 2.85, 1.06), .09, .26, mat("metal", "D3D6D8", .25), .07)
    k.caixa((-1.7, 2.85, 1.05), (.44, .34, .26), pr, .03)
    # estante da TV e videogame
    k.caixa((0, -2.98, .22), (2.7, .42, .40), mad, .015)
    k.caixa((0, -3.06, 1.02), (1.9, .06, 1.08), mat("liso", "101216", .25), .015)
    tela = k.dentro(k.grupo((0, -3.02, 1.02)))                                                            # fase de um jogo de plataforma original
    tela.caixa((0, 0, 0), (1.82, .012, 1.0), mat("luz", "3C7FD0", forca=1.2), 0)
    for x, z, w, h, c in ((-.45, -.40, .9, .20, "4FB05A"), (.55, -.36, .7, .28, "4FB05A"), (.10, .02, .42, .07, "D9823A"), (-.55, .18, .30, .07, "D9823A"), (.05, .12, .09, .13, "F4F0E6"), (.62, -.12, .12, .18, "E2443A"), (.70, .36, .3, .08, "F4F7FA"), (-.3, .40, .36, .07, "F4F7FA")):
        tela.caixa((x, .010, z), (w, .008, h), mat("luz", c, forca=1.2), 0)
    k.caixa((.75, -2.92, .47), (.34, .26, .08), mat("liso", "F2F3F5", .3), .015)
    k.caixa((-.85, -2.92, .60), (.22, .20, .36), pr, .02)
    # escrivaninha com neon e computador
    k.caixa((-3.25, -.9, .735), (.66, 1.8, .05), mad, .012)
    for y in (-1.72, -.08):
        k.caixa((-3.25, y, .36), (.58, .06, .70), pr, .01)
    k.caixa((-3.42, -.9, 1.12), (.05, .95, .54), pr, .015)
    k.caixa((-3.39, -.9, 1.12), (.012, .89, .48), mat("luz", "7A4FE0", forca=1.0), 0)
    k.caixa((-3.12, -.9, .775), (.20, .56, .03), pr, .008)
    k.caixa((-3.35, -1.62, 1.0), (.36, .20, .44), pr, .015)
    k.caixa((-3.35, -1.51, 1.0), (.26, .01, .34), mat("luz", "35D0C4", forca=1.3), 0)
    for z, c in ((2.55, "35D0C4"),):
        k.caixa((-3.57, -.9, z), (.03, 2.4, .035), mat("luz", c, forca=2.6), 0)
    for y, z, w, h, c in ((-1.45, 1.85, .60, .80, "E2572B"), (-.55, 1.95, .50, .50, "F2C22E"), (1.2, 1.75, .80, 1.05, "D9B26A")):
        g = k.dentro(k.grupo((-3.585, y, z), 90))
        g.quadro((0, 0, 0), w, h, pr, mat("reboco", c, .6, 2, "23272F"))
    for z in (1.15, 1.60):                                                                              # prateleiras com tenis e livros
        k.caixa((3.42, 1.5, z), (.34, 1.7, .04), mad, .01)
        for j in range(8):
            k.caixa((3.44, .85 + .13 * j, z + .16), (.22, .09, .26 + .04 * (j % 3)), mat("liso", ("E2572B", "2F6B5A", "F2C22E", "3A5FB0", "F1ECE3")[(j + int(z * 10)) % 5], .6), .006)
    # porta
    k.caixa((3.60, -1.4, 1.08), (.06, 1.06, 2.16), br, .015)
    k.caixa((3.575, -1.4, 1.05), (.05, .90, 2.06), mat("madeira", "C9743C", .45), .015)
    k.bola((3.52, -1.76, 1.02), .035, mat("metal", "D9B26A", .25), 0, 0, 3)
    planta(k, 3.1, 2.5, 1.5, 0, 1, "E2572B"), planta(k, -3.1, 1.6, 1.1, 0, 2)
    # bagunca de quem mora sozinho
    for j in range(3):
        k.caixa((-1.55, .05, .035 + .052 * j), (.44, .44, .045), mat("reboco", "E8D8BC", .8), .006, (0, 0, 9 * j - 8))
        k.caixa((-1.55, .05, .06 + .052 * j), (.20, .20, .004), mat("liso", "D8432C", .6), 0, (0, 0, 9 * j - 8))
    for x, y in ((1.55, .10), (1.62, .28)):
        k.cilindro((x, y, .085), .036, .13, mat("metal", "2F9C6A", .3), lados=18)
    k.caixa((2.35, 1.6, .30), (.5, .5, .58), mat("malha", "8A97A3", .95), .10, (0, 0, 14), 5)           # cesto de roupa
    for j, c in enumerate(("E2572B", "F1ECE3", "3A5FB0")):
        k.bola((2.30 + .08 * j, 1.56 + .05 * j, .62), (.20, .17, .10), mat("malha", c, .9), .3, j, 3)
    L = [k.luz('AREA', 40 if noite else 95, "FFCF98" if noite else "FFE6C8", (.2, -.6, 2.86), (.2, -.6, 0), shape='DISK', size=1.6),
         k.luz('AREA', 14 if noite else 150, "7FA0FF" if noite else "DCEBFF", (1.9, 3.0, 1.75), (.6, 0, .7), shape='RECTANGLE', size=2.4, size_y=1.9),
         k.luz('AREA', 26, "6FB2FF", (0, -2.8, 1.0), (0, 1, .9), shape='RECTANGLE', size=1.7, size_y=.9),
         k.luz('AREA', 12, "35D0C4", (-3.4, -.9, 2.4), (-2, -.6, .6), shape='DISK', size=.6)]
    k.cilindro((.2, -.6, 2.90), .34, .07, mat("luz", "FFF0D6", forca=1.2))
    pecas.ceu([(0, "2A3560"), (1, "141B38")] if noite else [(0, "DDEEF8"), (.3, "9CCBEE"), (1, "4F97D8")], forca=.6 if noite else 1.0)
    return dict(aberto=True, sombra=18, longe=300, ambiente=.30 if noite else .62, rebate="FFC090" if noite else "FFE2C2", exposicao=.05 if noite else -.05, acab=dict(brilho=.09, limiar=1.4, vinheta=.24, sat=1.12)), {o.name: o for o in L}, None


# ---- loja ---------------------------------------------------------------------------------------------------

def _gondola(k, x, y, giro, w=4.4, i=0):
    g = k.dentro(k.grupo((x, y, 0), giro))
    br, r = mat("liso", "EDEFF0", .5), random.Random(i)
    g.caixa((0, 0, .08), (w, .95, .16), mat("liso", "C8352B", .5), .01)
    g.caixa((0, 0, 1.0), (w, .05, 1.85), br, .005)
    for s in (-1, 1):
        g.caixa((s * w / 2, 0, .98), (.05, .95, 1.9), br, .01)
    for z in (.18, .62, 1.06, 1.50):
        g.caixa((0, 0, z), (w, .92, .035), br, .006)
        for s in (-1, 1):
            g.caixa((0, s * .47, z), (w, .012, .055), mat("liso", "F2C22E", .5), 0)
            px = -w / 2 + .10
            while px < w / 2 - .25:                                   # blocos do mesmo produto, como em loja de verdade
                n, a, h = r.randrange(2, 5), r.uniform(.10, .17), r.uniform(.18, .34)
                c = mat("liso", r.choice(("E2572B", "F2C22E", "2F9C6A", "3A6FC0", "7A3FA0", "F1ECE3", "D94F7A", "35A0B0")), .45)
                et, forma = mat("liso", "FFF7E8", .5), r.random()
                for _ in range(n):
                    if px + a > w / 2 - .08:
                        break
                    if forma < .6:
                        g.caixa((px + a / 2, s * .28, z + .02 + h / 2), (a * .92, .26, h), c, 0)
                        g.caixa((px + a / 2, s * .413, z + .02 + h * .52), (a * .60, .004, h * .36), et, 0)
                    else:
                        g.cilindro((px + a / 2, s * .30, z + .02 + h / 2), a * .45, h, c, a * .38, 0, lados=12)
                    px += a
                px += .03


def loja(hora):
    """14 x 15 m. Corredor central |x| < 1.5 ate y = 7; gondolas dos lados em y = .5 e 4.2; caixas em (-4.2, -3.6) e (4.2, -3.6); vitrine e porta em y = -6."""
    k = pecas.Kit("LOJA")
    br, ver, am = mat("liso", "F1F2F2", .5), mat("liso", "C8352B", .5), mat("liso", "F2C22E", .5)
    k.caixa((0, 1.5, -.05), (14.2, 15.2, .10), mat("laje", "E3E1DB", .25, 1.4), 0)
    k.caixa((0, 1.5, 4.05), (14.2, 15.2, .10), mat("liso", "E9EAEB", .85), 0)
    for c, d in (((-7.05, 1.5, 2), (.12, 15.2, 4)), ((7.05, 1.5, 2), (.12, 15.2, 4)), ((0, 9.05, 2), (14.2, .12, 4))):
        k.caixa(c, d, mat("liso", "F0EAE0", .85), 0)
    k.caixa((0, 8.95, 3.15), (14, .08, 1.0), ver, 0)
    k.texto("LOJÃO DO POVO", (0, 8.88, 3.15), .72, mat("luz", "FFF3D0", forca=1.4))
    for s in (-1, 1):
        k.caixa((s * 6.95, 1.5, 3.3), (.08, 15, .5), ver, 0)
        for j, (y, w) in enumerate(((.5, 4.4), (4.2, 4.4))):
            for q, x in enumerate((2.0, 3.55, 5.1)):
                _gondola(k, s * (x + .25), y - .1, 90, 2.9, j * 7 + q + (s > 0) * 3)
        for j, t in enumerate(("OFERTA", "2 POR 1")):                                            # placas penduradas
            k.caixa((s * 3.8, .4 + 3.8 * j, 3.15), (1.7, .05, .56), am, .02)
            k.texto(t, (s * 3.8, .37 + 3.8 * j, 3.15), .34, mat("liso", "C8352B", .5))
            for x in (-.7, .7):
                k.cilindro((s * 3.8 + x, .4 + 3.8 * j, 3.72), .008, .6, mat("liso", "555A62", .4), lados=6)
        g = k.dentro(k.grupo((s * 4.2, -3.6, 0)))                                                  # caixa registradora
        g.caixa((0, 0, .46), (2.3, .80, .92), ver, .03)
        g.caixa((0, 0, .94), (2.4, .90, .05), mat("liso", "2B2F36", .3), .015)
        g.caixa((-.55, .02, .972), (1.0, .50, .012), mat("liso", "16181C", .6), .004)
        g.caixa((.62, .10, 1.06), (.40, .38, .20), mat("liso", "D9DCDE", .4), .03)
        g.caixa((.62, .16, 1.32), (.38, .05, .28), mat("liso", "20242A", .3), .015)
        g.caixa((.62, .19, 1.32), (.34, .006, .24), mat("luz", "7FD0FF", forca=.9), 0)
        for j in range(4):
            g.caixa((-.9 + .24 * j, .05, 1.07), (.18, .16, .18 + .04 * (j % 2)), mat("liso", ("E2572B", "2F9C6A", "3A6FC0", "F2C22E")[j], .5), .01)
        k.caixa((s * 6.7, 6.5, 1.0), (.55, 3.6, 2.0), mat("liso", "DDE3E6", .3), .02)                 # geladeira de bebidas
        k.caixa((s * 6.41, 6.5, 1.05), (.02, 3.4, 1.7), mat("luz", "BFE6FF", forca=.55), 0)
        for z in (.35, .85, 1.35):
            for j in range(16):
                k.cilindro((s * 6.36, 4.95 + .205 * j, z + .13), .055, .26, mat("liso", ("E2443A", "2F9C6A", "F08A2A", "3A6FC0")[(j // 4 + int(z * 2)) % 4], .2), .045, 0, lados=10)
    for x in (-5.25, -1.75, 1.75, 5.25):                                                          # luminarias
        for y in (-3.5, .5, 4.5):
            k.caixa((x, y, 3.98), (.30, 1.9, .05), mat("luz", "FFFFFF", forca=1.8), .01)
    for x in (-5.0, 5.0):                                                                         # fachada de vidro
        k.caixa((x, -6.05, 1.9), (4.0, .05, 3.4), mat("liso", "A9CCD8", .05), 0)
        for q in (-2, 0, 2):
            k.caixa((x + q, -6.05, 2.0), (.10, .12, 4.0), mat("liso", "2B2F36", .4), .01)
    k.caixa((0, -6.05, 3.5), (6, .14, 1.0), ver, .01)
    for j in range(5):                                                                            # pilha de caixas em promocao
        caixote_(k, (2.05 - .44 * (j % 2), 7.6, .22 + .42 * (j // 2)), (.42, .42, .41))
    caixote_(k, (-2.0, 7.7, .22), (.5, .42, .41)), caixote_(k, (-2.02, 7.7, .62), (.42, .38, .36))
    L = [k.luz('AREA', 210, "FFF6E8", (x, y, 3.9), (x, y, 0), shape='RECTANGLE', size=3.0, size_y=3.0) for x, y in ((0, -3.4), (0, 1.2), (0, 5.8), (-4.6, -2), (4.6, -2))]
    pecas.ceu([(0, "DDEEF8"), (1, "7FB8E8")], forca=.8)
    return dict(aberto=True, sombra=22, longe=200, ambiente=.70, rebate="FFF0DC", exposicao=-.22, acab=dict(brilho=.06, limiar=1.5, vinheta=.18, sat=1.14)), {o.name: o for o in L}, None


# ---- restaurante --------------------------------------------------------------------------------------------

def restaurante(hora):
    """10 x 9 m. Mesa principal em (0, 0), cadeiras em x = -.95 e .95; outras mesas em (-3, 2.2), (3, 2.2), (-3, -1.4), (3, -1.4); bar no fundo."""
    k = pecas.Kit("RESTAURANTE")
    tij, mad, pr = mat("tijolo", "A85A42", .9), mat("madeira", "7A4C30", .4), mat("liso", "1E2126", .4)
    k.caixa((0, .5, -.05), (10.2, 9.2, .10), mat("laje", "5A5550", .4, 1.2), 0)
    k.caixa((0, .5, 3.45), (10.2, 9.2, .10), mat("liso", "2B2E33", .85), 0)
    k.caixa((0, 5.05, 1.7), (10.2, .12, 3.4), tij, 0)
    for s in (-1, 1):
        k.caixa((s * 5.05, .5, 1.7), (.12, 9.2, 3.4), mat("liso", "2F5A50", .85) if s < 0 else tij, 0)
    k.caixa((0, -4.05, 1.7), (10.2, .12, 3.4), mat("liso", "2F5A50", .85), 0)
    # bar com garrafas iluminadas
    k.caixa((0, 3.55, .52), (5.6, .60, 1.04), mat("madeira", "8A5636", .4), .02)
    k.caixa((0, 3.50, 1.07), (5.8, .74, .06), mat("reboco", "ECE6DA", .2), .015)
    for z in (1.55, 2.05, 2.55):
        k.caixa((0, 4.85, z), (5.2, .30, .05), mad, .01)
        k.caixa((0, 4.96, z + .24), (5.2, .02, .03), mat("luz", "FFC27A", forca=1.6), 0)
        for j in range(26):
            h = .22 + .05 * ((j * 7 + int(z * 10)) % 4)
            c = ("3E8A5C", "D98A2A", "7A2A3A", "E8E0C8", "3A6A9A")[(j * 3 + int(z * 4)) % 5]
            k.cilindro((-2.45 + .196 * j, 4.80, z + .03 + h / 2), .045, h, mat("liso", c, .12), ch=0, lados=10)
            k.cilindro((-2.45 + .196 * j, 4.80, z + .03 + h + .05), .016, .10, mat("liso", c, .12), ch=0, lados=8)
    k.caixa((0, 4.95, 3.02), (3.4, .06, .50), pr, .02)
    k.texto("CANTINA 22", (0, 4.90, 3.02), .40, mat("luz", "FFB45A", forca=2.0))
    for x in (-1.9, 0, 1.9):                                                                      # banquetas
        k.cilindro((x, 2.95, .70), .19, .07, mat("tecido", "C8703A", .7))
        k.cilindro((x, 2.95, .35), .03, .68, pr)
        k.cilindro((x, 2.95, .02), .18, .04, pr)
    for j, (x, y) in enumerate(((0, 0), (-3, 2.0), (3, 2.0), (-3, -1.6), (3, -1.6))):
        mesa_red(k, x, y, .55 if j else .58)
        for s in (-1, 1):
            cad(k, x + s * .95, y, -90 if s > 0 else 90, ("C8703A", "2F7A6C")[j % 2])
        k.cilindro((x, y, .775), .03, .08, mat("liso", "F1ECE3", .3), .02)
        k.cilindro((x, y, .83), .014, .05, mat("luz", "FFC46B", forca=2.5), .004)
        if j:
            for s in (-1, 1):
                k.cilindro((x + s * .30, y, .752), .13, .018, mat("liso", "F7F4EC", .2), .145)
                k.bola((x + s * .30, y, .775), (.08, .06, .03), mat("liso", ("D9823A", "A83A32")[s > 0], .5), .2, j, 3)
        k.cilindro((x, y, 2.9), .008, 1.1, pr, lados=6)
        k.cilindro((x, y, 2.30), .20, .20, mat("liso", "D9A24A", .3), .05, 0)
        k.bola((x, y, 2.20), .07, mat("luz", "FFE0A8", forca=3), 0, 0, 3)
    for s in (-1, 1):                                                                             # pratos vazios da mesa da briga
        k.cilindro((s * .30, .04, .752), .13, .018, mat("liso", "F7F4EC", .2), .145)
        k.cilindro((s * .30, -.22, .80), .035, .11, mat("liso", "BFD9E0", .06), .042)
    for x, y, i in ((-4.5, 4.4, 1), (4.5, 4.4, 2), (-4.5, -3.4, 3), (4.5, -3.4, 4)):
        planta(k, x, y, 1.7, 0, i, "D9B26A")
    for j, (y, w, h, c) in enumerate(((-1.4, .7, .9, "D9823A"), (0, .9, .6, "E9E2D6"), (1.3, .6, .8, "2F7A6C"))):
        for s in (-1, 1):
            g = k.dentro(k.grupo((s * 4.96, y, 1.95), -90 * s))
            g.quadro((0, 0, 0), w, h, mat("metal", "D9B26A", .3), mat("reboco", c, .7, 2, "1E2126"))
    L = [k.luz('POINT', 60, "FFC080", (x, y, 2.05), shadow_soft_size=.10, use_shadow=j == 0) for j, (x, y) in enumerate(((0, 0), (-3, 2.0), (3, 2.0)))]
    L += [k.luz('AREA', 120, "FFE0B8", (0, -2.6, 3.3), (0, .3, .8), shape='DISK', size=2.4), k.luz('AREA', 60, "FFB870", (0, 3.2, 3.1), (0, 4.6, 1.4), shape='RECTANGLE', size=4, size_y=.5)]
    pecas.ceu([(0, "3A3440"), (1, "20222E")], forca=.6)
    return dict(aberto=True, sombra=18, longe=100, ambiente=.50, rebate="FFC896", exposicao=.05, acab=dict(brilho=.10, limiar=1.4, vinheta=.26, sat=1.12)), {o.name: o for o in L}, None


# ---- quadra -------------------------------------------------------------------------------------------------

def quadra(hora):
    """Quadra poliesportiva 16 x 28 (|x| < 8, |y| < 14), piso no zero; gols em y = 13 e -13; arquibancada em x = -10; predios em volta."""
    k = pecas.Kit("QUADRA")
    k.caixa((0, 10, -.25), (460, 460, .30), mat("reboco", "9DA68A", .9), 0)
    k.caixa((0, 0, -.08), (20.5, 32, .16), mat("reboco", "2F7F86", .75), 0)
    k.caixa((0, 0, -.074), (16, 28, .16), mat("reboco", "D9764A", .75), 0)
    li = mat("liso", "F7F3E8", .7)
    for s in (-1, 1):
        k.caixa((s * 7.9, 0, .009), (.09, 27.8, .008), li, 0)
        k.caixa((0, s * 13.9, .009), (15.9, .09, .008), li, 0)
        k.caixa((0, s * 9.0, .009), (6.4, .09, .008), li, 0)
        for x in (-3.2, 3.2):
            k.caixa((x, s * 11.4, .009), (.09, 4.9, .008), li, 0)
        for x in (-1.5, 1.5):                                         # gol
            k.cilindro((x, s * 13.2, 1.05), .05, 2.1, li, lados=14)
            k.cilindro((x, s * 14.1, .55), .03, 1.1, li, lados=10)
        k.cilindro((0, s * 13.2, 2.1), .05, 3.1, li, rot=(0, 90, 0), lados=14)
        re = mat("liso", "E9EEF0", .8)
        for j in range(13):
            k.caixa((-1.5 + .25 * j, s * 13.65, 1.58), (.012, 1.35, .012), re, 0, (-s * 47, 0, 0))
        for j in range(8):
            k.caixa((0, s * (13.25 + .11 * j), 2.05 - .135 * j), (3.0, .012, .012), re, 0)
        k.cilindro((s * 9.6, 14.6 * s, 4), .10, 8, mat("liso", "5B6670", .4), lados=12)              # refletor
        k.caixa((s * 9.6, 14.6 * s, 8.1), (1.8, .3, .6), mat("luz", "FFF6E0", forca=.7), .03)
    k.caixa((0, 0, .009), (15.9, .09, .008), li, 0)
    k.anel((0, 0, .008), 2.0, .045, li)
    al, f = mat("liso", "DDE3E6", .5), mat("metal", "6E7A84", .4)                                  # alambrado
    for s in (-1, 1):
        for j in range(17):
            k.cilindro((s * 10.6, -16 + 2 * j, 2), .05, 4, f, lados=8)
        for j in range(11):
            k.cilindro((-10.5 + 2.1 * j, s * 16.1, 2), .05, 4, f, lados=8)
        for z in (.1, 2, 4):
            k.cilindro((s * 10.6, 0, z), .035, 32.2, f, rot=(90, 0, 0), lados=8)
            k.cilindro((0, s * 16.1, z), .035, 21.2, f, rot=(0, 90, 0), lados=8)
        for j in range(20):
            k.caixa((s * 10.6, 0, .2 + .2 * j), (.008, 32, .010), al, 0)
            k.caixa((0, s * 16.1, .2 + .2 * j), (21, .008, .010), al, 0)
    for j in range(4):                                                                            # arquibancada
        k.caixa((-9.0 - .42 * j, 0, .18 + .36 * j), (.46, 18, .10), mat("liso", ("3A5FB0", "F1ECE3")[j % 2], .5), .02)
        k.caixa((-8.85 - .42 * j, 0, .09 + .18 * j), (.06, 18, .18 + .36 * j), mat("reboco", "B9B4AA", .9), 0)
    g = k.dentro(k.grupo((0, 10.2, 0)))                                                           # caixotes de onde o Lucas fala: topo a .5
    for x in (-.32, .32):
        g.caixa((x, 0, .25), (.60, .60, .50), mat("madeira", "B97E4A", .6), .02)
        for z in (.10, .25, .40):
            g.caixa((x, -.305, z), (.56, .02, .09), mat("madeira", "D09A5E", .6), .006)
    quarteiroes(k, lambda x, y: abs(x) < 16 and abs(y) < 22, xs=(-62, -44, -26, 26, 44, 62), ys=range(-52, 90, 16), alt=(3, 8))
    r = random.Random(2)
    for j, x in enumerate((-19, -8.5, 2, 12.5)):
        predio(k, (x + 1, 27, 0), 0, 9.6, 9, 3 + (j * 2) % 4, j + 1, True)
        predio(k, (x + 1, -27, 0), 180, 9.6, 9, 3 + (j * 3) % 4, j + 5, True)
    for j in range(9):
        arv(k, 13.6, -16 + 4 * j, 1.05 + .1 * (j % 3), j), arv(k, -14.2, -16 + 4 * j, 1.0 + .1 * (j % 2), j + 4)
        if j < 7:
            arv(k, -10 + 3.4 * j, 19.5, .9 + .1 * (j % 3), j + 2)
    _dia(k, (-9, 5, 11))
    return dict(AR, exposicao=-.30, rebate="F4D8BE", ambiente=.55), _luzes(k), None


# ---- escritorio ---------------------------------------------------------------------------------------------

def notebook(k, loc, giro, cor="7FC8FF"):
    g = k.dentro(k.grupo(loc, giro))
    g.caixa((0, 0, .012), (.34, .24, .022), mat("metal", "B9BEC4", .3), .006)
    g.caixa((0, .13, .13), (.34, .016, .23), mat("metal", "B9BEC4", .3), .006, (-12, 0, 0))
    g.caixa((0, .119, .13), (.315, .004, .205), mat("luz", cor, forca=1.0), 0, (-12, 0, 0))


def escritorio(hora):
    """12 x 10 m, vista da cidade em y = 5. Mesa do chefe em (-3.2, 2.2), cadeira atras em y = 3.05; mesa de reuniao 3.6 x 1.3 em (2, .4), cadeiras em x = 1.02 - ... (ver CADEIRAS_REUNIAO)."""
    k, noite = pecas.Kit("ESCRITORIO"), hora == "noite"
    mad, pr, br = mat("madeira", "7A4F35", .35), mat("liso", "20242B", .35), mat("liso", "F1F0EC", .4)
    k.caixa((0, 0, -.05), (12.2, 10.2, .10), mat("tecido", "59626E", .95), 0)
    k.caixa((0, 0, 3.35), (12.2, 10.2, .10), mat("liso", "ECEBE7", .85), 0)
    k.caixa((-6.05, 0, 1.65), (.12, 10.2, 3.3), mat("madeira", "A87A54", .5), 0)
    k.caixa((6.05, 0, 1.65), (.12, 10.2, 3.3), mat("liso", "DAD9D3", .85), 0)
    k.caixa((0, -5.05, 1.65), (12.2, .12, 3.3), mat("liso", "DAD9D3", .85), 0)
    for j in range(9):
        k.caixa((-6 + 1.5 * j, 5.0, 1.65), (.08, .14, 3.3), pr, .01)
    for z in (.10, 3.22):
        k.caixa((0, 5.0, z), (12, .14, .20), pr, .01)
    noite_fora(k, 5.4, 70, -7) if noite else dia_fora(k, 5.4, 70, -13)
    # mesa do dono da empresa
    k.caixa((-3.2, 2.2, .73), (2.1, .90, .06), mad, .015)
    for s in (-1, 1):
        k.caixa((-3.2 + s * .95, 2.2, .35), (.08, .80, .70), pr, .01)
    k.caixa((-3.2, 1.82, .40), (1.8, .03, .52), mad, .01)
    k.caixa((-3.2, 1.75, .90), (.64, .05, .13), mat("metal", "D9B26A", .25), .01, (18, 0, 0))
    k.texto("LUCAS CEO", (-3.2, 1.715, .90), .085, mat("liso", "20242B", .4), (72, 0, 0))
    k.cilindro((-2.45, 2.25, .81), .045, .10, br, .05)
    cad(k, -3.2, 3.05, 0, "20242B")
    k.caixa((-5.9, 1.2, 2.0), (.10, 2.6, .9), pr, .02)
    g = k.dentro(k.grupo((-5.83, 1.2, 2.0), 90))
    g.texto("CLONE & CIA", (0, 0, 0), .36, mat("luz", "FFC46B", forca=1.8))
    for y, h in ((-2.4, 2.1), (-1.2, 1.6)):                                                       # estante com trofeus
        k.caixa((-5.75, y, h / 2), (.42, 1.1, h), mad, .02)
        for z in range(1, 4):
            k.caixa((-5.53, y, z * h / 4), (.02, 1.0, h / 4 - .06), mat("liso", "3A2A20", .6), 0)
            for j in range(5):
                k.caixa((-5.5, y - .4 + .19 * j, z * h / 4 - .02), (.06, .13, h / 4 - .16), mat("liso", ("E2572B", "2F6B5A", "D9B26A", "3A5FB0", "F1ECE3")[(j + z) % 5], .5), .004)
    # reuniao
    k.caixa((2.0, .4, .73), (1.35, 3.7, .06), mad, .02)
    for y in (-.9, 1.7):
        k.caixa((2.0, y, .35), (.80, .10, .70), pr, .01)
    for x, y, g_ in CADEIRAS_REUNIAO:
        cad(k, x, y, g_, "C8703A" if abs(x - 2) < .1 else "3F5F68")
    for y, s in ((-.6, 1), (.4, -1), (1.4, 1)):
        notebook(k, (2.0 + s * .36, y, .76), 90 * s)
        k.cilindro((2.0 - s * .34, y + .22, .82), .035, .11, mat("liso", ("E2572B", "F1ECE3", "2F9C6A")[int(y + 1) % 3], .4), .04)
    k.caixa((5.95, .4, 1.85), (.08, 2.8, 1.6), pr, .02)                                          # telao com grafico subindo
    k.caixa((5.90, .4, 1.85), (.012, 2.65, 1.45), mat("luz", "17324A", forca=1.0), 0)
    for j in range(7):
        h = .18 + .16 * j
        k.caixa((5.885, 1.38 - .32 * j, 1.22 + h / 2), (.012, .20, h), mat("luz", "35D07A" if j > 4 else "4FB0E0", forca=1.5), 0)
    planta(k, -5.3, 4.2, 1.8, 0, 1), planta(k, 5.4, 4.2, 1.6, 0, 2, "E2572B"), planta(k, 5.4, -4.3, 1.5, 0, 3)
    sofa(k, (-3.2, -4.1, 0), 180, 2.2, "7A4A3A", ("D9B26A",))
    for x, y in ((-3.2, 1.6), (-3.2, -2.2), (2, 1.5), (2, -1)):
        k.caixa((x, y, 3.28), (1.5, .28, .05), mat("luz", "FFF6E6", forca=.25 if noite else 1.4), .01)
    if noite:
        k.caixa((2, .4, 2.35), (.14, 2.4, .08), pr, .02)
        k.caixa((2, .4, 2.30), (.10, 2.3, .03), mat("luz", "FFD9A0", forca=3), 0)
        for y in (-.5, 1.3):
            k.cilindro((2, y, 2.85), .008, 1.0, pr, lados=6)
    L = [k.luz('AREA', 105 if noite else 120, "FFCE94" if noite else "FFF3E2", (2, .4, 2.24 if noite else 3.2), (2, .4, 0), shape='RECTANGLE', size=.5 if noite else 2.5, size_y=2.4),
         k.luz('AREA', 8 if noite else 130, "8FB0FF" if noite else "FFF3E2", (-3.2, 0, 3.2), (-3.2, .8, 0), shape='DISK', size=2.4),
         k.luz('AREA', 45 if noite else 300, "6F8FE8" if noite else "E4F0FF", (0, 4.7, 1.9), (0, 0, .6), shape='RECTANGLE', size=10, size_y=2.6)]
    pecas.ceu([(0, "3A3F78"), (.3, "20285A"), (1, "10163A")] if noite else [(0, "E4F2FA"), (.2, "B4DCF5"), (1, "4F97D8")], None if noite else "FFFFFF", .7 if noite else 1.0)
    return dict(aberto=True, sombra=22, longe=400, ambiente=.34 if noite else .66, rebate="A8A0E0" if noite else "FFEBD4", exposicao=.12 if noite else -.15, acab=dict(brilho=.10 if noite else .07, limiar=1.4, vinheta=.28 if noite else .2, sat=1.12)), {o.name: o for o in L}, None


CADEIRAS_REUNIAO = [(x, y, g) for x, g in ((.95, 90), (3.05, -90)) for y in (-.6, .4, 1.4)] + [(2.0, 2.75, 0), (2.0, -1.95, 180)]


# ---- concessionaria -----------------------------------------------------------------------------------------

def concessionaria(hora):
    """18 x 15 m, pe direito 5. Palco redondo em (0, 2.2), raio 3, topo a .10, vazio: o carro dos sonhos e um adereco. Fachada de vidro ao fundo, y = 7."""
    k = pecas.Kit("CONCESSIONARIA")
    pr, br = mat("liso", "1E2229", .3), mat("liso", "F4F4F2", .4)
    k.caixa((0, 0, -.05), (18.4, 14.6, .10), mat("laje", "E9E8E4", .12, .8), 0)
    k.caixa((0, 0, 5.05), (18.4, 14.6, .10), mat("liso", "2A2E36", .85), 0)
    for s in (-1, 1):
        k.caixa((s * 9.15, 0, 2.5), (.12, 14.6, 5), mat("liso", "E6E4DE" if s > 0 else "2F3640", .85), 0)
    k.caixa((0, -7.25, 2.5), (18.4, .12, 5), mat("liso", "E6E4DE", .85), 0)
    for j in range(10):
        k.caixa((-9 + 2 * j, 7.1, 2.5), (.10, .14, 5), pr, .01)
    k.caixa((0, 7.1, 4.6), (18.2, .30, .8), pr, .02)
    k.texto("SONHO MOTORS", (0, 6.92, 4.6), .56, mat("luz", "FFFFFF", forca=2.0))
    k.cilindro((0, 2.2, .05), 3.0, .10, mat("liso", "2A2E36", .25), lados=72)
    k.anel((0, 2.2, .08), 3.02, .035, mat("luz", "FF8A3C", forca=3.0))
    for x, y, g, c in ((-6.3, 3.4, -55, "3A6FC0"), (6.3, 3.6, 235, "F1ECE3"), (-6.6, -2.6, -20, "2F9C6A"), (6.8, -2.8, 200, "E0A33A")):
        k.carro((x, y, 0), g, c)
        k.caixa((x, y, .004), (4.4, 2.6, .008), mat("liso", "CFCDC6", .3), 0, (0, 0, g))
    for x in (-3, 0, 3):
        for y in (-3, 1, 4.6):
            k.caixa((x, y, 4.95), (.18, 2.6, .06), mat("luz", "FFFFFF", forca=2.4), .01)
    k.caixa((-4.2, -5.6, .52), (2.4, .8, 1.04), mat("madeira", "A87A54", .4), .02)
    k.caixa((-4.2, -5.6, 1.07), (2.5, .9, .05), br, .01)
    for j, c in enumerate(("FF8A3C", "F1ECE3", "FF8A3C")):
        k.caixa((8.98, -3 + 3 * j, 2.6), (.05, 1.8, 2.4), mat("luz", c, forca=.55), .02)
    for x in (-8.4, 8.4):
        planta(k, x, 6.2, 1.9, 0, int(x), "2A2E36")
    r = random.Random(1)
    for j in range(7):
        predio(k, (-27 + 9 * j, 24, -.1), 0, 8.6, 8, 2 + (j * 2) % 4, j + 2, True)
    k.caixa((0, 15, -.12), (90, 16, .10), mat("asfalto", "5B5E68", .9), 0)
    for j in range(8):
        arv(k, -24 + 7 * j, 9.8, 1.0, j)
    L = [k.luz('AREA', 260, "FFF8EE", (x, y, 4.8), (x * .6, y * .8 + .4, 0), shape='RECTANGLE', size=3, size_y=3) for x, y in ((-3, -2), (3, -2), (0, 3))]
    L += [k.luz('AREA', 260, "E4F0FF", (0, 6.7, 2.6), (0, 0, .8), shape='RECTANGLE', size=15, size_y=3.6)]
    pecas.ceu([(0, "E4F2FA"), (.2, "B4DCF5"), (1, "4F97D8")], "FFFFFF", 1.0)
    return dict(aberto=True, sombra=26, longe=400, ambiente=.66, rebate="FFF2E2", exposicao=-.28, acab=dict(brilho=.09, limiar=1.4, vinheta=.2, sat=1.14)), {o.name: o for o in L}, None


# ---- mansao -------------------------------------------------------------------------------------------------

def espreguicadeira(k, x, y, giro=0, cor="F1ECE3", z=0):
    """Pes para -Y local. Assento a .385 e encosto reclinado 35 graus (acoes.sentar, modo sol)."""
    g, m, t = k.dentro(k.grupo((x, y, z), giro)), mat("madeira", "B97E4A", .5), mat("tecido", cor, .9)
    g.caixa((0, -.62, .30), (.70, 1.50, .05), m, .015)
    g.caixa((0, -.62, .355), (.64, 1.46, .06), t, .025)
    g.caixa((0, .43, .62), (.70, .92, .05), m, .015, (38, 0, 0))
    g.caixa((0, .40, .665), (.64, .88, .06), t, .025, (38, 0, 0))
    for a in (-.30, .30):
        for b in (-1.28, .05):
            g.caixa((a, b, .14), (.06, .06, .28), m, .01)


def mansao(hora):
    """Piscina de x -6 a 6, y 0 a 6 (agua a -.10); deck no zero; espreguicadeiras em ESPREGUICADEIRAS; casa em y = 11."""
    k = pecas.Kit("MANSAO")
    gr, dk, br = mat("folha", "6FAE4C", .9, .10), mat("laje", "E9DECB", .7, .9), mat("reboco", "F6F3EC", .8)
    for c, d in (((0, -30, -.20), (300, 56, .30)), ((0, 75, -.20), (300, 134, .30)), ((-80, 3, -.20), (140, 20, .30)), ((80, 3, -.20), (140, 20, .30))):
        k.caixa(c, d, gr, 0)
    for c, d in (((0, -2.2, -.03), (18, 4.0, .16)), ((0, 8.4, -.03), (18, 4.4, .16)), ((-7.6, 3, -.03), (2.8, 6.4, .16)), ((7.6, 3, -.03), (2.8, 6.4, .16))):
        k.caixa(c, d, dk, .02)
    k.caixa((0, 3, -.95), (12.4, 6.4, .10), mat("laje", "4FC4DC", .3, 1.2), 0)
    k.caixa((0, 3, -.16), (12.3, 6.3, .02), mat("liso", "3DB6D8", .03), 0)
    r = random.Random(7)
    for j in range(46):                                                                          # brilho da agua
        x, y = r.uniform(-5.6, 5.6), r.uniform(.4, 5.6)
        k.tubo([(x + .32 * i, y + .07 * math.sin(i * 1.8 + j), -.145) for i in range(4)], .012, mat("luz", "D8F6FF", forca=.7), lados=2)
    for s in (-1, 1):
        k.caixa((s * 6.15, 3, .03), (.34, 6.6, .12), br, .03)
        k.caixa((0, 3 + s * 3.15, .03), (12.6, .34, .12), br, .03)
    # casa branca moderna de dois andares
    vid, mad = mat("liso", "3E6F86", .06), mat("madeira", "A86F42", .5)
    k.caixa((1, 16, 1.7), (16, 8, 3.4), br, .03)
    k.caixa((-2, 15.6, 5.1), (12, 8.4, 3.2), br, .03)
    k.caixa((-2, 15.4, 3.42), (13.4, 9.6, .26), mat("liso", "FBFAF6", .6), .03)
    k.caixa((-2, 15.4, 6.85), (13.4, 9.8, .30), mat("liso", "FBFAF6", .6), .03)
    for x, w in ((-4.4, 4.2), (.4, 4.2), (6.2, 4.4)):
        k.caixa((x, 11.95, 1.6), (w, .10, 2.7), vid, 0)
        k.caixa((x, 12.02, 1.5), (w * .8, .04, 1.9), mat("luz", "FFDFA8", forca=.5), 0)
        for q in (-1, 0, 1):
            k.caixa((x + q * w / 2, 11.90, 1.6), (.08, .10, 2.8), mat("liso", "2A2E36", .4), .01)
    for x, w in ((-5.4, 3.6), (-1.0, 3.6)):
        k.caixa((x, 11.35, 5.1), (w, .10, 2.3), vid, 0)
        k.caixa((x, 11.30, 5.1), (.08, .10, 2.3), mat("liso", "2A2E36", .4), 0)
    k.caixa((2.6, 11.36, 5.1), (2.6, .12, 2.9), mad, .01)
    k.caixa((-2, 10.75, 4.05), (13.2, .05, 1.0), mat("liso", "A9D2DC", .06), 0)
    k.caixa((-2, 10.75, 4.58), (13.2, .08, .06), mat("metal", "C9CDD0", .3), .01)
    for x in (-8.2, 4.2):
        k.caixa((x, 10.95, 1.7), (.26, .26, 3.4), br, .02)
    for x, y, h, i in ((-9.5, 8.6, 6.2, 1), (9.6, 8.8, 5.6, 2), (-10.4, 1.0, 5.4, 3), (10.6, 1.5, 6.0, 4), (-12.5, 12, 7, 5), (13, 13, 6.6, 6), (12, -5, 5.6, 7)):
        palmeira(k, x, y, h, i)
    for j in range(24):
        k.bola((-14 + 1.2 * j + .2 * (j % 2), 20.6, .9), (.9, .7, 1.1), mat("folha", ("4E8C45", "5E9C4A")[j % 2], .7), .12, j, 3)
        if j < 12:
            for s in (-1, 1):
                k.bola((s * 15.5, -8 + 2.2 * j, .8), (.8, 1.3, 1.0), mat("folha", ("4E8C45", "5E9C4A")[j % 2], .7), .12, j + 30, 3)
    for j, (x, y, g, _) in enumerate(ESPREGUICADEIRAS):
        espreguicadeira(k, x, y, g, ("F1ECE3", "F2B84A", "35A0A8")[j % 3])
    for x, c in ((-3.1, "E2572B"), (1.1, "F2C22E"), (5.3, "2F8FA0")):                               # guarda-sois
        k.cilindro((x, -.55, 1.25), .035, 2.5, br, lados=12)
        k.cilindro((x, -.55, 2.55), 1.35, .45, mat("listras", c, .8, 1, "FFF7E8"), .05, 0, lados=20)
        k.cilindro((x, -.55, .33), .22, .04, br), k.cilindro((x, -.55, .05), .24, .10, br)
        k.cilindro((x + .08, -.60, .42), .035, .14, mat("liso", "FF9A3C", .1), .045)
    for x, y, c in ((-2.6, 3.6, "FF7FA6"), (2.8, 2.2, "F2C22E")):                                   # boias
        k.anel((x, y, -.06), .50, .17, mat("liso", c, .3))
    for j, (x, y, w, h) in enumerate(((-40, 70, 12, 26), (-24, 80, 14, 36), (-6, 86, 12, 30), (14, 82, 13, 42), (32, 74, 12, 28), (50, 70, 14, 34))):
        k.caixa((x, y, h / 2), (w, 10, h), mat("liso", ("8FA5B8", "A9B9C6", "7D97AE")[j % 3], .4), 0)
        for z in range(3, int(h), 3):
            k.caixa((x, y - 5.05, z), (w - 1, .1, 1.6), mat("liso", "45677E", .1), 0)
    _dia(k, (-7, -9, 11))
    return dict(AR, exposicao=-.32, rebate="FFE9CC", ambiente=.55), _luzes(k), None


ESPREGUICADEIRAS = [(-4.2, -1.1, 0, 1), (-2.0, -1.1, 0, 2), (0, -1.1, 0, 3), (2.2, -1.1, 0, 4), (4.2, -1.1, 0, 5), (6.4, -1.1, 0, 6)]

CENARIOS = dict(avenida=avenida, ap=ap, loja=loja, restaurante=restaurante, quadra=quadra, escritorio=escritorio, concessionaria=concessionaria, mansao=mansao)
_SOL = ((0, "FFE6C8", 1), (0, "FFFFFF", 1))
ATOR = dict(avenida_dia=_SOL, quadra_dia=_SOL, mansao_dia=_SOL, ap_dia=((10, "FFE4C4", .9), (16, "BFD8FF", .7)), ap_noite=((14, "FFCF98", .8), (26, "7FA0FF", .6)), loja_dia=((8, "FFF1DC", 1), (14, "FFFFFF", .8)),
            restaurante_dia=((12, "FFD9A8", .8), (18, "FFB870", .6)), escritorio_dia=((9, "FFEBD0", .9), (14, "DCEBFF", .8)), escritorio_noite=((14, "FFCE94", .7), (26, "7F9CFF", .6)), concessionaria_dia=((8, "FFF1DC", 1), (14, "FFFFFF", .8)))
