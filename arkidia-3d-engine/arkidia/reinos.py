"""Cenarios do visual rico: pecas prontas CC0 (kits.py) com textura pintada, tijolo, madeira, vidro colorido, plantas e panos.

feira: praca com barracas, casas e castelo ao fundo; magia: torre dos livros com circulo no chao; floresta: bosque florido com casa; castelo: patio com escadaria.
Mesmas zonas livres de lugares.py, entao o diretor nao muda. Metros, frente = -Y."""
import math
import random

import bmesh

from . import pecas
from .kits import arte, peca
from .lugares import _ceu, _sorte
from .metropole import _luzes
from .pecas import mat

FESTA = ("C8402E", "F2B632", "2E9C93", "5A6AC8", "E8E2D0", "C85A9A")
CASAS = (("F2DDB4", "C8503A"), ("8CC8BE", "5A4A8C"), ("F0A888", "3F6A8C"), ("C8B4E0", "B8405A"), ("F4D27A", "2E7D78"), ("A8C8E8", "C86A3A"))


def _tris(k, pts, cores):
    """Triangulos soltos com cores alternadas numa malha so."""
    bm = bmesh.new()
    for i, t in enumerate(pts):
        f = bm.faces.new([bm.verts.new(p) for p in t])
        g = bm.faces.new([bm.verts.new((p[0], p[1] + .004, p[2])) for p in reversed(t)])
        f.material_index = g.material_index = i % len(cores)
    me = [mat("liso", c, .9) for c in cores]
    o = k.por("Bandeiras", bm, me, liso=0)
    return o


def bandeirinhas(k, a, b, n=14, cai=.7, cores=FESTA):
    p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - cai * 4 * t * (1 - t))
    k.tubo([p(i / 8) for i in range(9)], .014, mat("liso", "4A3428", .9), lados=1)
    T = []
    for i in range(n):
        q, r = p((i + .12) / n), p((i + .88) / n)
        T.append((q, r, ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2 - .03, (q[2] + r[2]) / 2 - .42)))
    _tris(k, T, cores)


def casa(k, x, y, giro=0, L=6, P=6, andares=2, parede="F0E2C4", telha="C8503A", i=0, pedra=False, vidro="6A9AB8", z=0, costas=False):
    """Casa de madeira aparente: porta na frente, janelas com folhas, telhado de telha, trepadeira."""
    P = max(P, L)                                                       # telhados prontos: 4x4 a 8x14, sempre mais fundos que largos
    g, r = k.dentro(k.grupo((x, y, z), giro)), _sorte(i + 31)
    t = {"MI_Plaster": parede, "MI_RoundTiles": telha, "MI_WindowGlass": vidro, "MI_WoodTrim_Wear": "%02X%02X%02X" % tuple(min(255, int(int(telha[q:q + 2], 16) * 1.3 + 24)) for q in (0, 2, 4))}
    porta = r.randrange(L // 2)
    for a in range(andares):
        base = "UnevenBrick" if pedra and a == 0 else "Plaster"
        lados = [(0, -P / 2, L // 2, 0), (90, L / 2, P // 2, 1), (-90, L / 2, P // 2, 2)] + ([(180, P / 2, L // 2, 3)] if costas else [])
        for ang, d, n, f in lados:
            for j in range(n):
                s = -n + 1 + 2 * j
                q = (s, -P / 2) if f == 0 else (L / 2, s) if f == 1 else (-L / 2, s) if f == 2 else (s, P / 2)
                loc = (*q, 3 * a)
                if f == 0 and a == 0 and j == porta:
                    peca(g, f"Wall_{base}_Door_Round", loc, ang, tom=t), peca(g, "DoorFrame_Round_WoodDark", loc, ang, tom=t), peca(g, f"Door_{(1, 2, 4, 8)[i % 4]}_Round", (loc[0] - .55 if i % 4 else loc[0] - .55, loc[1], loc[2]), ang, tom=t)
                elif r.random() < (.75 if f == 0 else .5):
                    tipo = ("Wide_Flat", "Wide_Round")[(i + a) % 2]
                    peca(g, f"Wall_{base}_Window_{tipo}", loc, ang, tom=t), peca(g, f"Window_{tipo}1", loc, ang, tom=t)
                    if r.random() < .8:
                        peca(g, f"WindowShutters_{tipo}_Open", loc, ang, tom=t)
                else:
                    peca(g, r.choice(("Wall_Plaster_Straight_L", "Wall_Plaster_Straight_R", "Wall_Plaster_Straight")) if a and base == "Plaster" else f"Wall_{base}_Straight", loc, ang, tom=t)
        for sx in (-1, 1):
            peca(g, "Corner_ExteriorWide_Wood", (sx * L / 2, -P / 2, 3 * a), 0 if sx < 0 else 90, tom=t)
    peca(g, f"Roof_RoundTiles_{L}x{P}", (0, 0, 3 * andares), 0, tom=t), peca(g, f"Roof_Front_Brick{L}", (0, -P / 2, 3 * andares), 0, tom=t)
    if costas:
        peca(g, f"Roof_Front_Brick{L}", (0, P / 2, 3 * andares), 180, tom=t)
    if i % 3 != 1:
        peca(g, "Prop_Chimney", (L * .28, P * .15, 3 * andares + .6), 0, tom=t)
    if i % 2 and andares > 1:
        for j in range(L // 2 - 1):
            peca(g, "Balcony_Cross_Straight", (-L / 2 + 2 + 2 * j, -P / 2, 3), 0, tom=t)
    peca(g, f"Prop_Vine{(1, 2, 5)[i % 3]}", (-L / 2 + .8, -P / 2 - .06, 3 * andares - .4), 0, 1.1)
    return g


def torre(k, x, y, z, r, h, pedra="C8BCA8", telha="5A4A9C", janelas=3):
    k.cilindro((x, y, z + h / 2), r, h, arte("tijolo", pedra, 3.0, 1.35), r * .94, 0, lados=14)
    k.cilindro((x, y, z + h + .25 * r), r * 1.16, .5 * r, arte("tijolo", pedra, 3.0, 1.1), None, 0, lados=14)
    k.cilindro((x, y, z + h * .55), r * 1.05, .22 * r, mat("liso", "EBB53A", .4), None, 0, lados=14)
    peca(k, "Roof_Tower_RoundTiles", (x, y, z + h + .5 * r + .2 * r), 0, r * .47, {"MI_RoundTiles": telha})
    for j in range(janelas):
        k.caixa((x + (j % 2 - .5) * r * .5, y - r * .97, z + h * (.22 + .25 * j)), (.26 * r, .12 * r, .62 * r), mat("luz", "FFD98A", forca=1.1), 0)
    k.cilindro((x, y, z + h + 4.4 * r), .03 * r, 1.0 * r, mat("liso", "6A5236"), None, 0, lados=5)
    _tris(k, [((x, y, z + h + 4.85 * r), (x, y, z + h + 4.3 * r), (x + .95 * r, y, z + h + 4.6 * r))], ("C8402E",))


def fortaleza(k, x, y, z, e=1.0, pedra="C8BCA8", telha="5A4A9C"):
    """Castelo de fundo: muralha, portal, torres de alturas diferentes e torre de menagem."""
    m, ou = arte("tijolo", pedra, 3.0, 1.3), mat("liso", "EBB53A", .4)
    k.caixa((x, y, z + 5 * e), (26 * e, 3 * e, 10 * e), m, 0), k.caixa((x, y + 5 * e, z + 9 * e), (15 * e, 9 * e, 18 * e), m, 0), k.caixa((x, y - 1.6 * e, z + 8.6 * e), (26.4 * e, .5 * e, .5 * e), ou, 0)
    for i in range(14):
        k.caixa((x + (-12.4 + 1.9 * i) * e, y - 1.3 * e, z + 10.6 * e), (1.0 * e, .6 * e, 1.3 * e), m, 0)
    k.caixa((x, y - 1.6 * e, z + 3 * e), (4.4 * e, .4 * e, 6 * e), mat("liso", "3A2A3C", .8), 0), k.cilindro((x, y - 1.6 * e, z + 6 * e), 2.2 * e, .4 * e, mat("liso", "3A2A3C", .8), None, 0, (90, 0, 0), lados=14)
    for s in (-1, 1):
        k.caixa((x + s * 5.4 * e, y - 1.7 * e, z + 5.4 * e), (1.6 * e, .16 * e, 5.4 * e), mat("liso", "C8402E", .9), 0), k.caixa((x + s * 5.4 * e, y - 1.8 * e, z + 5.6 * e), (.8 * e, .16 * e, .8 * e), ou, 0, (0, 45, 0))
    k.caixa((x, y - .3 * e, z + .9 * e), (26.6 * e, 3.4 * e, 1.8 * e), arte("tijolo", pedra, 2.2, .95), 0), k.caixa((x, y + 5 * e, z + 15.2 * e), (15.5 * e, 9.5 * e, .6 * e), ou, 0)
    for i in range(9):                                                  # contrafortes, janelas em arco e ameias da torre do meio
        q = (-11.4 + 2.85 * i) * e
        if abs(q) > 7 * e:
            k.caixa((x + q, y - 1.7 * e, z + 3.6 * e), (.9 * e, .9 * e, 7.2 * e), arte("tijolo", pedra, 2.2, 1.05), 0, topo=.8)
        if abs(q) < 7.2 * e:
            k.caixa((x + q, y + .45 * e, z + 13.0 * e), (.9 * e, .3 * e, 2.0 * e), mat("luz", "FFD98A", forca=.8), 0), k.cilindro((x + q, y + .45 * e, z + 14.0 * e), .45 * e, .3 * e, mat("luz", "FFD98A", forca=.8), None, 0, (90, 0, 0), lados=8)
            k.caixa((x + q * 1.02, y + .7 * e, z + 18.6 * e), (1.0 * e, .6 * e, 1.3 * e), m, 0)
    for dx, dy, r, h in ((-13, 0, 2.6, 13), (13, 0, 2.6, 13), (-6.8, 4, 2.0, 21), (6.8, 4, 2.0, 21), (0, 8, 3.4, 28), (-19, 6, 1.7, 9), (19, 6, 1.7, 9)):
        torre(k, x + dx * e, y + dy * e, z, r * e, h * e, pedra, telha)


def serra(k, y, n=9, larg=34, cores=("6A9A6A", "7FB0A0", "9AC0C8"), h=(9, 22), seed=5):
    r = random.Random(seed)
    for j, c in enumerate(cores):
        for i in range(n):
            q = r.uniform(*h) * (1 + .5 * j)
            k.cilindro(((i - n / 2 + r.random()) * larg, y + 40 * j, q * .4 - 1), q * 1.9, q, mat("liso", c, .95), .2, 0, (0, 0, r.uniform(0, 90)), lados=7)


def mato(k, pts, sem=0, alto=False, flor=.2, tom="FFFFFF"):
    r = random.Random(sem)
    for x, y in pts:
        n = r.choice(("Grass_Common_Short", "Grass_Wispy_Short", "Grass_Wispy_Tall" if alto else "Grass_Common_Short", "Clover_1"))
        if r.random() < flor:
            n = r.choice(("Flower_3_Group", "Flower_4_Group", "Flower_3_Single", "Flower_4_Single"))
        peca(k, n, (x, y, 0), r.uniform(0, 360), r.uniform(.42, .62), brilho=1.1)


def barraca(k, x, y, giro, tom, i, e=1.18):
    g, r = k.dentro(k.grupo((x, y, 0), giro)), _sorte(i + 77)
    peca(g, ("Stall_Empty", "Stall_Cart_Empty")[i % 2], (0, 0, 0), 0, e, tom)
    alt = .98 * e
    for j in range(4 + 2 * (i % 2)):
        u = (-.72 + .48 * j) * (1 if i % 2 == 0 else .85) - (.35 if i % 2 else 0)
        n = r.choice(("FarmCrate_Apple", "FarmCrate_Carrot", "Potion_1", "Potion_2", "Potion_4", "BookGroup_Small_1", "Vase_4", "SmallBottles_1", "Chalice", "Bottle_1", "Coin_Pile_2"))
        peca(g, n, (u, -.12, alt), r.uniform(-15, 15), 1.0 if "Crate" in n or "Vase" in n else 1.7)
    for u, n in ((-1.35, "Barrel_Apples"), (1.45, "FarmCrate_Carrot"), (1.5, "Bag")):
        peca(g, n, (u * (1.25 if i % 2 else 1), -.55 + .3 * (n == "Bag"), 0), r.uniform(0, 90), 1.05)


def poste(k, x, y, luz="FFD27A", h=3.1):
    k.cilindro((x, y, .12), .20, .24, arte("tijolo", "C8BCA8", 1.2), .16, 0, lados=8), k.cilindro((x, y, h / 2), .055, h, mat("liso", "3A2E40", .5), None, 0, lados=7)
    k.cilindro((x, y, h + .02), .17, .06, mat("liso", "3A2E40", .5), .10, 0, lados=6), k.cilindro((x, y, h + .22), .10, .34, mat("luz", luz, forca=1.8), .14, 0, lados=6), k.cilindro((x, y, h + .48), .20, .18, mat("liso", "3A2E40", .5), .02, 0, lados=6)


def _dourada(hora):
    """Luz de fora do visual rico: sol quente e ceu azul de verdade, com nuvens."""
    def f(k):
        if hora == "noite":                                              # noite de fantasia: luar violeta, ceu azul-roxo claro e janelas acesas
            k.luz('SUN', 1.9, "A8B4FF", (8, -9, 11), (0, 0, 0), angle=.03)
            pecas.ceu([(0, "B070C8"), (.08, "7A5AC0"), (.32, "3A44A8"), (1, "161C58")], "9A7AD8", .8, 1.0)
            return dict(exposicao=.12, rebate="8A80D0", ambiente=.85, aberto=True, acab=dict(brilho=.14, limiar=1.1, vinheta=.20, sat=1.12))
        if hora != "dia":
            return _ceu(k, hora)
        k.luz('SUN', 3.9, "FFE9C4", (-8, -9, 11), (0, 0, 0), angle=.02)
        pecas.ceu([(0, "D8F0F4"), (.10, "9ADAF0"), (.40, "4AA8E8"), (1, "2A6AC8")], "FFFFFF", 1.0, 1.0)
        return dict(exposicao=-.28, rebate="E8DCD0", ambiente=.55, aberto=True, acab=dict(brilho=.08, limiar=1.5, vinheta=.16, sat=1.12))
    return f


def feira(hora):
    """Praca de pedra com fonte de cristal no fundo, barracas dos dois lados, casas altas, bandeirinhas e castelo. Livre em |x| < 3.6, -9 < y < 4."""
    k, r, noite = pecas.Kit("FEIRA"), _sorte(8), hora == "noite"
    vd = "FFC860" if hora != "dia" else "6A9AB8"
    k.caixa((0, 10, -.10), (90, 110, .20), arte("calcada", "FFFFFF", 3.2, 1.05), 0)
    for R, c in ((5.3, "D8A850"), (5.0, "8A94B8"), (3.9, "D8A850"), (3.7, "C8B49A")):                # roseta no chao
        k.cilindro((0, 9.2, .006 + .004 * (6 - R)), R, .012, arte("calcada", c, 1.6, 1.1), None, 0, lados=14)
    # fonte com cristal
    pd = arte("tijolo", "D8CCB8", 1.6, 1.35)
    k.cilindro((0, 9.2, .30), 2.5, .60, pd, None, 0, lados=14), k.cilindro((0, 9.2, .61), 2.2, .03, mat("luz", "5AD8E8", forca=.55), None, 0, lados=14), k.cilindro((0, 9.2, .95), .55, 1.9, pd, .38, 0, lados=10), k.cilindro((0, 9.2, 1.95), 1.15, .26, pd, 1.25, 0, lados=14)
    k.cilindro((0, 9.2, 3.15), .02, 1.0, mat("luz", "7AF0E0", forca=1.3), .42, 0, lados=6), k.cilindro((0, 9.2, 4.2), .42, 1.1, mat("luz", "7AF0E0", forca=1.3), .02, 0, lados=6)
    for j in range(8):
        a = j * math.pi / 4
        k.tubo([(1.1 * math.cos(a), 9.2 + 1.1 * math.sin(a), 2.05), (1.5 * math.cos(a), 9.2 + 1.5 * math.sin(a), 1.9), (1.75 * math.cos(a), 9.2 + 1.75 * math.sin(a), .65)], .05, mat("luz", "BFF4F8", forca=.7), lados=1)
    # casas dos lados, viradas para a praca
    lin = [(-1, -13, 6, 6, 2), (-1, -5.6, 6, 6, 3), (-1, 2, 8, 6, 2), (-1, 10, 6, 6, 3), (-1, 18, 6, 6, 2), (1, -12, 6, 6, 3), (1, -4.4, 8, 6, 2), (1, 4, 6, 6, 3), (1, 11.6, 6, 6, 2), (1, 19, 8, 6, 3)]
    for i, (s, y, L, P, a) in enumerate(lin):
        w, t = CASAS[i % 6]
        casa(k, s * (12.4 + .5 * (i % 2)), y, 90 * s * -1 if s > 0 else 90, L, P, a, w, t, i, i % 2 == 0, vd)
    for i, (x, y, L, a) in enumerate(((-10.5, 30, 6, 2), (10.8, 31, 6, 2), (-18, 34, 8, 3), (18.5, 35, 8, 3))):
        w, t = CASAS[(i + 2) % 6]
        casa(k, x, y, (18, -18, 12, -12)[i], L, 6, a, w, t, i + 20, False, vd)
    fortaleza(k, 0, 78, 6, 1.25, "D8CCC0" if not noite else "8A8CB0"), k.cilindro((0, 86, 0), 44, 12, arte("grama", "8CB878" if not noite else "6A8AA0", 5), 30, 0, lados=14), serra(k, 130)
    for i, (x, y, z, e) in enumerate(((-22, 58, 2.2, 1.7), (-13, 52, 1.2, 1.5), (12, 53, 1.2, 1.6), (21, 57, 2.0, 1.8), (-29, 66, 3.0, 2.0), (29, 66, 3.0, 2.0), (-7.5, 47.5, 0, 1.2), (7.5, 48, 0, 1.2))):
        peca(k, ("Pine_1", "CommonTree_2")[i % 2], (x, y, z), 60 * i, e, None if i % 2 == 0 else {"Leaves_NormalTree": ("FFE08A", "FFB4C8")[i // 2 % 2]}, brilho=1.1)
    # barracas
    for i, (x, y, g) in enumerate(((-5.6, -5.4, 82), (5.7, -4.2, -80), (-5.9, -.6, 96), (6.0, 1.4, -96), (-5.8, 4.6, 88), (6.0, 6.4, -86), (-6.2, -10.4, 80), (6.2, -9.6, -84))):
        barraca(k, x, y, g, FESTA[i % 6], i)
    for x, y, n, e in ((-7.4, 2.2, "Prop_Wagon", 1.0), (7.6, -1.6, "Prop_Crate", .9), (7.9, -2.6, "Barrel", 1.1), (-7.8, -2.8, "Barrel", 1.1), (-7.5, -3.7, "Crate_Wooden", 1.0), (7.7, 4.2, "Cauldron", 1.1), (-4.5, 7.6, "Barrel_Apples", 1.0), (4.6, 8.0, "Crate_Wooden", .9), (4.0, 12.6, "Bench", 1.0), (-3.6, 12.8, "Bench", 1.0)):
        peca(k, n, (x, y, 0), r.uniform(0, 360) if n != "Prop_Wagon" else 160, e)
    for y in (-11.5, -7.2, -2.4, 2.8, 7.4, 13.5):
        bandeirinhas(k, (-9.4, y, 6.0 + .5 * r.random()), (9.4, y + r.uniform(-1.5, 1.5), 6.0 + .5 * r.random()), 26, .9)
    for s in (-1, 1):
        for y in (-7.8, 2.9, 11.2):
            poste(k, s * 4.4, y)
        for j, y in enumerate((-9, 0, 8, 16)):
            peca(k, f"Banner_{1 + j % 2}", (s * 9.15, y, 5.2), -90 * s, 1.15, FESTA[(j + (s > 0) * 2) % 6])
    for i, (x, y) in enumerate(((-8.4, 14.5), (8.2, 15.2), (-7.2, 23), (7.6, 24), (-15, 24.6), (15.5, 25.6))):
        peca(k, f"CommonTree_{1 + i % 5}", (x, y, 0), 50 * i, .85, {"Leaves_NormalTree": ("FFFFFF", "FFB4C8", "FFE08A")[i % 3]}, brilho=1.15), k.cilindro((x, y, .2), 1.1, .4, pd, None, 0, lados=10)
        mato(k, [(x + .75 * math.cos(a), y + .75 * math.sin(a)) for a in range(6)], i, flor=.5)
    if noite:
        for x, y in ((-4.2, -3), (4.2, 1), (0, 7)):
            k.luz('POINT', 90, "FFC070", (x, y, 3.2), shadow_soft_size=.3)
    return dict(_dourada(hora)(k), longe=260, sombra=46), _luzes(k), None


def magia(hora):
    """Torre dos livros 10 x 15 x 7: estantes ate o teto, vitral redondo, caldeirao, circulo aceso no chao, livros voando. Livre em |x| < 2.2, -5 < y < 4."""
    k, r = pecas.Kit("MAGIA"), _sorte(6)
    noite = hora == "noite"
    pa, md, ou, ro = arte("tijolo", "B8A0E0", 2.4, 1.9), arte("tabua", "E8C8A8", 1.4, 1.25), mat("liso", "E8B840", .35), mat("liso", "5A2F7A", .9)
    k.caixa((0, 0, -.05), (10.4, 16, .10), arte("arcano", "FFFFFF", 2.2, 1.5, 0, .35), 0), k.caixa((0, 0, 7.4), (10.4, 16, .2), arte("tabua", "C8A8B0", 2.0, 1.0), 0)
    for s in (-1, 1):
        k.caixa((s * 5.1, 0, 3.7), (.2, 16, 7.4), pa, 0), k.caixa((s * 4.96, 0, 3.34), (.5, 15.8, .16), md, 0), k.caixa((s * 4.70, 0, 3.44), (.08, 15.8, .08), ou, 0)
        for j in range(8):                                              # estantes embaixo e parede de livros em cima
            y = -6.9 + 1.95 * j
            peca(k, "Bookcase_2", (s * 4.72, y, 0), -90 * s, (1.22, 1.2, 1.28)), k.caixa((s * 4.88, y, 5.0), (.28, 1.62, 2.7), arte("livros", "FFFFFF", 1.35), 0)
            for q in range(3):
                peca(k, r.choice(("BookGroup_Medium_1", "BookGroup_Medium_2", "BookGroup_Medium_3")), (s * 4.66, y, .42 + .62 * q + .1), -90 * s, 1.15)
            k.caixa((s * 4.80, y + .97, 3.7), (.44, .20, 7.4), md, 0), k.caixa((s * 4.80, y + .97, 6.5), (.52, .28, .14), ou, 0), k.caixa((s * 4.80, y + .97, .20), (.54, .30, .40), md, 0)
        for y in (-5.9, 0.0, 5.8):
            peca(k, f"Banner_{1 + (y > 0)}", (s * 4.45, y, 6.3), -90 * s, 1.2, ("7A2E8C", "2E7D8A")[(y > 0) ^ (s > 0)])
        peca(k, "CandleStick_Stand", (s * 3.7, 5.6, 0), 0, 1.3), peca(k, "CandleStick_Stand", (s * 3.75, -6.2, 0), 40, 1.3)
    # fundo: vitral grande num arco
    k.caixa((0, 7.9, 3.7), (10.4, .2, 7.4), pa, 0)
    vt = arte("vitral", "FFFFFF", 4.0, 1.0, 1.0)
    vt["inteira"] = 1
    k.caixa((0, 7.76, 3.9), (3.5, .06, 5.0), vt, 0)
    for s in (-1, 1):
        k.caixa((s * 1.95, 7.66, 3.7), (.44, .34, 7.4), md, 0), k.caixa((s * 1.95, 7.62, 6.5), (.56, .42, .18), ou, 0), k.caixa((s * 1.95, 7.62, 1.2), (.56, .42, .18), ou, 0)
        w2 = arte("vitral", "FFFFFF", 1.4, .8, .8)
        w2["inteira"] = 1
        k.caixa((s * 3.4, 7.76, 4.4), (1.3, .06, 3.2), w2, 0), k.caixa((s * 3.4, 7.70, 2.74), (1.6, .2, .14), ou, 0)
    k.caixa((0, 7.60, 1.28), (4.4, .5, .22), md, 0), k.caixa((0, 7.60, 6.52), (4.4, .5, .22), md, 0)
    # tablado do mestre com mesa, caldeirao e pocoes
    k.caixa((0, 6.1, .13), (6.4, 3.0, .26), md, 0), k.caixa((0, 4.58, .13), (6.5, .08, .30), ou, 0)
    peca(k, "Table_Large", (0, 6.0, .26), 0, 1.05), peca(k, "Cauldron", (-2.4, 5.9, .26), 0, 1.15), k.cilindro((-2.4, 5.9, 1.06), .42, .05, mat("luz", "6AF08A", forca=1.6), None, 0, lados=12), peca(k, "BookStand", (2.4, 5.6, .26), 20, 1.1), peca(k, "Chest_Wood", (3.9, 4.0, 0), -70, 1.0)
    for x, n in ((-1.2, "Potion_1"), (-.9, "Potion_2"), (-.55, "Book_Stack_1"), (-.1, "CandleStick_Triple"), (.4, "Scroll_1"), (.75, "Potion_4"), (1.1, "Book_Stack_2")):
        peca(k, n, (x, 5.95, 1.10), r.uniform(-30, 30), 1.7)
    # circulo no chao
    for R, e, c in ((1.95, .05, "7AF0E0"), (1.72, .025, "7AF0E0"), (1.05, .035, "C8A0FF")):
        k.anel((0, .4, .02), R, e * .6, mat("luz", c, forca=1.6 if noite else 1.2))
    for j in range(2):
        q = [(1.70 * math.cos(math.radians(90 + 120 * i + 60 * j)), .4 + 1.70 * math.sin(math.radians(90 + 120 * i + 60 * j)), .02) for i in range(3)]
        k.tubo(q, .014, mat("luz", "7AF0E0", forca=1.4), True, 1, False)
    for i in range(8):
        a = i * math.pi / 4
        k.bola((1.84 * math.cos(a), .4 + 1.84 * math.sin(a), .04), .07, mat("luz", "C8A0FF", forca=1.8), 0, 0, 1)
    # livros, velas e poeira de luz no ar
    for i in range(16):
        s = r.choice((-1, 1))
        peca(k, r.choice(("Book_7", "Book_5", "Book_Simplified_Single")), (s * r.uniform(1.6, 3.6), r.uniform(-5, 6), r.uniform(2.7, 5.6)), 0, 1.5, rot=(r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(0, 360)))
    for i in range(14):
        x, y, z = r.uniform(-3.6, 3.6), r.uniform(-5, 6.4), r.uniform(3.6, 5.8)
        k.cilindro((x, y, z), .035, .26, mat("liso", "F6EAD2", .6), None, 0, lados=6), k.bola((x, y, z + .20), (.035, .035, .07), mat("luz", "FFC860", forca=3), 0, 0, 1)
    for y in (-3.2, 2.6):
        peca(k, "Chandelier", (0, y, 7.3), 0, 1.5)
    for s in (-1, 1):                                                   # bancos dos aprendizes, nos mesmos lugares do diretor
        for y in (-3.6, -2.2, -.8):
            k.caixa((s * 2.55, y, .36), (.46, .52, .05), md, 0), k.caixa((s * 2.55, y, .17), (.36, .40, .34), md, 0), peca(k, "Stool", (s * 3.35, y, 0), 0, 1.2), peca(k, r.choice(("Book_Stack_1", "Potion_2", "Candle_1", "Book_Stack_2")), (s * 3.35, y, .70), r.uniform(0, 90), 1.6)
    k.luz('POINT', 260, "FFD0A0", (0, -2.4, 4.4), shadow_soft_size=.4), k.luz('POINT', 220, "D8B0FF" if noite else "FFE0B8", (0, 4.0, 4.4), shadow_soft_size=.4), k.luz('POINT', 34, "6AF0E0", (0, .4, .9), shadow_soft_size=.3), k.luz('POINT', 26, "6AF08A", (-2.4, 5.4, 1.8), shadow_soft_size=.2)
    pecas.ceu([(0, "3A2F5A"), (1, "1A1530")], None, .7)
    return dict(exposicao=.35, rebate="B89AD0", ambiente=.62, acab=dict(brilho=.16, limiar=1.2, vinheta=.24, sat=1.16)), _luzes(k), None


def floresta(hora):
    """Bosque florido: trilha de pedra, arvores retorcidas cor-de-rosa e verdes, cogumelos, riacho de luz e a casa do mago no fundo. Livre em |x| < 2.4, -7 < y < 8."""
    k, r = pecas.Kit("FLORESTA"), _sorte(12)
    k.caixa((0, 10, -.10), (160, 160, .20), arte("grama", "FFFFFF", 4.0, 1.1), 0)
    for i in range(18):
        y = -13 + 1.75 * i
        peca(k, r.choice(("RockPath_Round_Wide", "RockPath_Square_Wide", "RockPath_Round_Thin")), (.7 * math.sin(y * .28) + r.uniform(-.2, .2), y, -.04), r.uniform(0, 360), r.uniform(.95, 1.25), "E8DCC8", brilho=1.25)
    # tronco de sentar, no lugar que o diretor conhece
    k.cilindro((-2.75, 2.65, .20), .21, 2.3, arte("tabua", "B08A68", 1.0), None, 0, (90, 0, 0), lados=10)
    rosa, verde, ouro = {"Leaves_TwistedTree": "FF9AC8"}, {"Leaves_TwistedTree": "B8F07A", "Leaves_NormalTree": "D8FF9A"}, {"Leaves_NormalTree": "FFC85A", "Leaves_TwistedTree": "FFB45A"}
    for i, (x, y, n, e, t) in enumerate(((-6.6, 1.0, "TwistedTree_1", .62, rosa), (6.9, 3.4, "TwistedTree_3", .60, verde), (-7.8, 9.5, "TwistedTree_4", .62, verde), (8.6, 11.5, "TwistedTree_5", .66, rosa), (5.8, -5.0, "CommonTree_1", 1.0, ouro), (-6.2, -6.4, "CommonTree_2", 1.0, verde), (-12.5, 4, "CommonTree_4", 1.1, ouro), (13, -1, "CommonTree_3", 1.1, verde), (-13, 17, "TwistedTree_2", .7, rosa), (15, 19, "TwistedTree_1", .75, ouro), (-9.4, -12, "Pine_1", 1.1, {}), (9.8, -12, "Pine_3", 1.2, {}))):
        peca(k, n, (x, y, 0), 70 * i, e, t, brilho=1.25)
    for i in range(46):                                                 # mata do fundo
        a = r.uniform(-.2, math.pi + .2)
        d = r.uniform(24, 46)
        x, y = d * math.cos(a), 6 + d * math.sin(a) * .9
        if abs(x) < 7 and y < 34:
            continue
        peca(k, r.choice(("Pine_2", "Pine_4", "Pine_5", "CommonTree_1", "CommonTree_4", "CommonTree_5")), (x, y, 0), r.uniform(0, 360), r.uniform(1.1, 1.7), r.choice((verde, ouro, {"Leaves_NormalTree": "FFB4D0"})), brilho=1.2)
    for i in range(20):
        s = r.choice((-1, 1))
        x, y = s * r.uniform(3.2, 9), r.uniform(-9, 15)
        peca(k, r.choice(("Bush_Common", "Bush_Common_Flowers", "Fern_1", "Plant_1_Big", "Rock_Medium_1", "Rock_Medium_2", "Mushroom_Common", "Mushroom_Laetiporus")), (x, y, 0), r.uniform(0, 360), r.uniform(.55, .9), brilho=1.15)
    pts = []
    for i in range(230):
        s = r.choice((-1, 1))
        pts.append((s * (1.9 + abs(r.gauss(0, 3.0))), r.uniform(-10, 17)))
    mato(k, pts, 3, True, .22)
    for i in range(9):                                                  # cogumelos gigantes acesos
        x, y, h = r.choice((-1, 1)) * r.uniform(3.4, 6.5), r.uniform(-4, 13), r.uniform(.5, 1.5)
        k.cilindro((x, y, h / 2), .10 * h + .04, h, mat("liso", "F4E8D0", .8), .07 * h + .03, 0, lados=8), k.cilindro((x, y, h + .10 * h), .42 * h, .30 * h, mat("liso", ("E2572B", "7A5AE0", "2E9C93")[i % 3], .6), .10 * h, 0, lados=12), k.cilindro((x, y, h - .06 * h), .40 * h, .02, mat("luz", ("FFC87A", "C8A8FF", "9AF0E0")[i % 3], forca=1.2), None, 0, lados=12)
    casa(k, 1.6, 21, -8, 6, 6, 2, "F2DDB4", "7A3F8C", 4, True, "FFD070"), torre(k, 6.1, 22, 0, 1.6, 8.2, "C8BCA8", "7A3F8C", 2)
    for s, y in ((-1, 12.5), (1, 12.8), (-1, 15.5), (1, 15.6)):
        peca(k, "Prop_WoodenFence_Single", (s * 3.4, y, 0), 90, 1.1)
    peca(k, "Prop_Wagon", (-4.6, 16.2, 0), 60, 1.0), poste(k, -1.9, 16.8), poste(k, 3.6, 9.2)
    fortaleza(k, -34, 96, 10, 1.1), k.cilindro((-34, 104, 2), 40, 16, arte("grama", "D8F0C0", 6), 24, 0, lados=14), serra(k, 120)
    if hora == "noite":
        k.luz('POINT', 90, "FFC070", (0, 14, 3.2), shadow_soft_size=.3), k.luz('POINT', 70, "7AE0FF", (-3, 3, 2.4), shadow_soft_size=.3)
    return dict(_dourada(hora)(k), longe=260, sombra=46), _luzes(k), None


def castelo(hora):
    """Patio do castelo: escadaria com tapete, torres, estandartes, jardim e estatuas de cristal. Livre em |x| < 4, -9 < y < 4."""
    k, r = pecas.Kit("CASTELO"), _sorte(4)
    pd, ou, tp = arte("tijolo", "E0D4C0", 2.6, 1.35), mat("liso", "EBB53A", .35), mat("liso", "B8304A", .9)
    k.caixa((0, 10, -.10), (120, 120, .20), arte("calcada", "F0E4F0", 3.0, 1.05), 0), k.caixa((0, -2, .012), (2.8, 26, .024), tp, 0)
    for s in (-1, 1):
        k.caixa((s * 1.32, -2, .016), (.12, 26, .03), ou, 0)
    for j in range(8):
        k.caixa((0, 7.0 + .42 * j, .11 + .20 * j), (13 - .5 * j, .44, .22 + .001 * j), pd, 0), k.caixa((0, 6.99 + .42 * j, .125 + .20 * j), (2.8, .46, .22), tp, 0)
    k.caixa((0, 15, .85), (30, 9.4, 1.7), pd, 0)
    fortaleza(k, 0, 22, 1.7, .92, "E8DCCC", "3F5FA8")
    for s in (-1, 1):
        torre(k, s * 11.5, 12.5, 0, 2.2, 11, "E8DCCC", "3F5FA8", 3), k.caixa((s * 15, 0, 2.4), (1.4, 34, 4.8), pd, 0)
        for i in range(13):
            k.caixa((s * 15, -15.4 + 2.4 * i, 5.2), (1.4, 1.2, .9), pd, 0)
        for y in (-10, -4, 2):
            k.caixa((s * 5.2, y, .5), (1.1, 1.1, 1.0), pd, 0), k.caixa((s * 5.2, y, 1.04), (1.3, 1.3, .12), ou, 0), k.cilindro((s * 5.2, y, 1.8), .04, 1.2, mat("luz", "9AE8FF", forca=1.0), .34, 0, lados=6), k.cilindro((s * 5.2, y, 2.9), .34, 1.1, mat("luz", "9AE8FF", forca=1.0), .02, 0, lados=6)
        for y in (-13, -7, -1, 5):
            peca(k, f"Banner_{1 + (y > -4)}", (s * 14.2, y, 4.4), -90 * s, 1.5, ("B8304A", "3F5FA8")[(int(y) // 6) % 2])
        k.caixa((s * 9.4, -4, .18), (5.4, 20, .36), arte("grama", "FFFFFF", 3.0, 1.1), 0), k.caixa((s * 6.6, -4, .22), (.24, 20.2, .46), pd, 0)
        for i, y in enumerate((-11, -5.5, 0, 4.6)):
            peca(k, ("CommonTree_1", "CommonTree_5")[i % 2], (s * 9.8, y, .36), 80 * i, .72, {"Leaves_NormalTree": ("FFB4D0", "D8FF9A")[i % 2]}, brilho=1.2)
        for i in range(34):
            peca(k, r.choice(("Flower_3_Group", "Flower_4_Group", "Bush_Common_Flowers", "Clover_1", "Grass_Common_Short")), (s * r.uniform(7.0, 12), r.uniform(-13.5, 5.5), .36), r.uniform(0, 360), r.uniform(.4, .6), brilho=1.1)
        poste(k, s * 3.4, 6.2), poste(k, s * 3.4, -7.0)
    for y in (-8, -2, 4):
        bandeirinhas(k, (-14.2, y, 6.6), (14.2, y, 6.6), 36, 1.2, ("B8304A", "EBB53A", "3F5FA8", "F4EFE6"))
    serra(k, 120)
    return dict(_dourada(hora)(k), longe=260, sombra=46), _luzes(k), None


CENARIOS = dict(feira=feira, castelo=castelo)
RICOS = dict(praca=feira, magia=magia, floresta=floresta)
_FORA = ((0, "FFE6C8", 1), (0, "FFFFFF", 1))
ATOR = {f"{c}_{h}": _FORA for c in CENARIOS for h in ("dia", "tarde", "noite")}
