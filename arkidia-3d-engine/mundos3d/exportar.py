"""blender -b -P exportar.py -- SAIDA [elenco mundo]: gera elenco.glb, pecas.glb (moveis) e padaria.glb (cenario parado, juntado e com sombra de contato)."""
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import cidade as K
from forma import Q, Malha, V, contato, girar, limpar, objeto, salvar

O = sys.argv[sys.argv.index("--") + 1:]; SAI, QUE = O[0], O[1:] or ["elenco", "pecas", "padaria"]; os.makedirs(SAI, exist_ok=True); T = time.time()


def fim(n):
    global T
    salvar(f"{SAI}/{n}.glb"); print("FEITO", n, round(time.time() - T, 1), "s", flush=True); T = time.time()


if "elenco" in QUE:
    import gente
    limpar()
    for n, f in gente.ELENCO.items():
        Q[0] = {"TEL": 1.0, "GIGANTE": 1.3}.get(n, .74); gente.ficha(n, **f)
    Q[0] = 1.0
    fim("elenco")

if "pecas" in QUE:
    limpar(); L = []; Q[0] = 1.3
    L.append(objeto("pao", K.paodequeijo()))
    for i, c in enumerate(("F2C22E", "4AA8E0", "F25A8A", "3E9A5A")): L.append(objeto(f"carro{i}", K.carro(c)))
    m = Malha(); m.caixa((.42, .42, .42), "F4F0E8", "liso", .08, em=(0, 0, -.21)); L.append(objeto("acucar", m))
    m = Malha(); m.bola(.2, "E8402F", "liso", seg=12, an=8); L.append(objeto("tomate", m))
    m = Malha(); m.torno([(-.05, .42), (0, .45), (.05, .42)], "D8D0C4", "metal", seg=16); m.bola((.3, .24, .14), K.PAO, "pao", em=(0, 0, .12)); m.bola((.2, .2, .12), "E8B060", "pao", em=(.12, .1, .2)); L.append(objeto("bandeja", m))
    m = Malha(); m.tubo([(0, 0, .0), (0, 0, 1.25)], .022, "C8905A", seg=6, suave=1); m.aneis([(-.25, .17, .06), (-.02, .11, .05), (.03, .05, .04)], "F2C22E", "cabelo", seg=14, onda=(.05, 9)); L.append(objeto("vassoura", m))
    m = Malha(); m.torno([(0, .035), (.7, .03)], "8E4A2E", seg=6); n = 12; a = np.arange(n) * 2 * math.pi / n
    for j in range(n): m.por([(q * math.cos(a[(j + d) % n]), q * math.sin(a[(j + d) % n]), z) for q, z in ((.0, 1.02), (.4, .92), (.72, .66)) for d in (0, 1)], [(0, 1, 3, 2), (2, 3, 5, 4)], "F25A8A" if j % 2 else "FFFFFF", "dupla")
    L.append(objeto("sombrinha", m))
    # mao gigante direita, aberta: palma na origem (pulso em y=0), dedos para -Y; unidades da cidade
    p = Malha(); p.bola((3.0, 3.9, 1.5), "E8AC80", "pele", 2.7, 40, 28, em=(0, -3.2, 0)); p.aneis([(-.4, 1.95, 1.5), (.8, 2.0, 1.45), (2.2, 2.3, 1.4), (3.4, 2.2, 1.1)], "E8AC80", "pele", 2.3, 30, R=girar("X", 90)); p.bola((1.6, 2.3, 1.3), "E8AC80", "pele", em=(-1.75, -2.4, -.55), R=girar("Z", -24))
    for i in range(4): p.bola((.62, .7, .42), "EBB48C", "pele", em=(-2.05 + 1.37 * i, -5.9 - (.25, .5, .35, 0)[i], .92))
    L.append(objeto("mao__palma", p))
    p = Malha(); p.torno([(-22, 3.4), (-16, 3.1), (-6, 2.35), (0.3, 1.95), (.6, 1.6)], "E8AC80", "pele", seg=26, e=2.2, R=girar("X", 90)); L.append(objeto("mao__antebraco", p))
    p = Malha(); p.aneis([(-26, 5.2, 5.2), (-20, 5.0, 5.0), (-12.5, 4.3, 4.3), (-9.6, 3.9, 3.9), (-9.5, 4.25, 4.25), (-7.6, 4.15, 4.15), (-7.4, 3.9, 3.9), (-7.5, 3.4, 3.4)], "FBF8F2", "fosco", 2.2, 34, R=girar("X", 90), onda=(.015, 7)); L.append(objeto("mao__manga", p))
    for i, (x, y, l, r) in enumerate(((-2.05, -6.1, (2.9, 2.0, 1.55), .74), (-.68, -6.4, (3.2, 2.2, 1.65), .78), (.69, -6.2, (3.0, 2.1, 1.6), .74), (2.0, -5.75, (2.4, 1.6, 1.35), .63))):
        for k in range(3): L.append(objeto(f"mao__d{i}_{k}", K.falange(0, l[k], r * (1 - .10 * k), r * (.9 - .10 * k), k == 2)))
    for k, l in enumerate((2.6, 2.2, 1.7)): L.append(objeto(f"mao__d4_{k}", K.falange(0, l, (1.0, .86, .8)[k], (.88, .8, .66)[k], k == 2)))
    m = Malha(); m.bola(1, "FFFFFF", "luz", seg=12, an=8); L.append(objeto("poeira", m))
    for o in L: contato([o], .6, 10, .6)
    fim("pecas")

if "padaria" in QUE:
    limpar(); r = random.Random(11); B = {}; Q[0] = 1.0
    def poe(m, x, y, giro=0, e=1.0, z=0): g = f"quadra{int(x > 0)}{int(abs(x) > 14)}_{int((y + 60) // 14)}"; B.setdefault(g, Malha()).junta(m, girar("Z", giro), (x, y, z), e)
    # rua no eixo Y; casas viradas para a rua
    esq = [K.leite("4AA8E0"), K.caneca("E8503A"), K.bolinho(), K.lata("3E9A5A"), K.paocasa(), K.leite("F25A8A", 9), K.biscoitos(5), K.caneca("3E9A8A", "F2C22E")]
    dire = [K.caneca("F2C22E", "E8503A"), K.biscoitos(6), K.lata("8E5AC8", h=9), K.paocasa(), K.bolinho("8AD8C8", "E8503A"), K.caneca("6A86D8"), K.leite("3E9A5A", 12), K.lata("E8503A")]
    for i, m in enumerate(esq): poe(m, -9.3 - .6 * (i % 2), -30 + i * 8.6, 90)
    for i, m in enumerate(dire): poe(m, 9.3 + .6 * (i % 2), -28 + i * 8.6, -90)
    poe(K.bule(), 1.5, 44, 0, 1.45)
    tras = [K.biscoitos(4), K.leite("F2A03C", 14), K.lata("F2C22E", h=11), K.caneca("8E5AC8"), K.bolinho("FFF2DC", "3E9A5A"), K.paocasa()]
    for i in range(12): poe(tras[i % 6], (-19.5 if i % 2 else 19.5) + r.uniform(-1, 1), -34 + i * 6.3, (90 if i % 2 else -90) + r.uniform(-14, 14), r.uniform(.95, 1.2))
    for i in range(9):
        for s in (-1, 1):
            y = -33 + i * 8.4
            poe(K.poste(), s * 4.6, y, 0); poe(K.brocolis(r.uniform(.8, 1.15)), s * (5.6 + r.random()), y + 3.6 + r.random()); 
            if i % 2: poe(K.mesa(), s * 5.5, y + 1.8, r.uniform(0, 90))
    for i in range(26): poe(K.brocolis(r.uniform(.9, 1.7)), r.choice((-1, 1)) * r.uniform(14.5, 23), r.uniform(-40, 56), r.uniform(0, 360))
    for x, y, g, c, it in ((-5.4, -12, 90, "E8402F", ("E8402F", "F2A03C")), (5.4, -3, -90, "4AA8E0", ("F2C22E", "3E9A5A")), (-5.4, 13, 90, "F2A03C", ("8E5AC8", "F25A8A")), (5.4, 20, -90, "3E9A5A", ("E8402F", "F2C22E"))): poe(K.barraca(c, it), x, y, g)
    v = Malha()                                                            # varais com bandeirinhas
    for i in range(6):
        y = -24 + i * 11; P_ = [(-5.8 + 11.6 * t, y + math.sin(t * 9) * .1, 6.6 - 1.5 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)]; v.tubo(P_, .03, "FFF6E4", seg=5, suave=1)
        for j in range(14): a, b = np.array(P_[j]), np.array(P_[j + 1]); v.por([a, b, (a + b) / 2 - (0, 0, .75)], [(0, 1, 2)], ("E8402F", "F2C22E", "4AA8E0", "3E9A5A", "F25A8A")[(i + j) % 5], "dupla")
    B["varais"] = v
    # chao: calcada de biscoito dos dois lados, rua de papel manteiga com faixas de acucar
    c = Malha()
    for s in (-1, 1):
        c.caixa((3.4, 92, .16), "E2B87A", b=.07, em=(s * 5.6, 8, 0))
        for i in range(46): c.caixa((3.1, 1.75, .08), ("EBC88E", "F2D6A2", "DDAE70")[i % 3], b=.035, em=(s * 5.6, -37 + i * 2, .13))
    c.caixa((7.9, 94, .05), "8C95B0", b=.02, em=(0, 8, 0))
    for i in range(24): c.caixa((.34, 1.9, .07), "FFFFFF", b=.03, em=(0, -37 + i * 3.9, .03))
    for y in (-16, 8, 28):
        for i in range(7): c.caixa((.62, 2.4, .07), "FFFFFF", b=.03, em=(-3.2 + i * 1.07, y, .035))
    for i in range(260): x = r.uniform(-24, 24); x = x if abs(x) > 7.6 else math.copysign(7.6 + r.random() * 3, x); c.bola(r.uniform(.05, .2), K.PAO if i % 4 else "FFFFFF", em=(x, r.uniform(-60, 72), .05), seg=6, an=4)
    B["chao"] = c
    Q[0] = 1.0; objs = [objeto(k, m) for k, m in B.items()]
    # balcao de madeira com grade fina para receber sombra de contato
    m = Malha(); nx, ny = 90, 190; X, Y = np.meshgrid(np.linspace(-29, 29, nx), np.linspace(-85, 95, ny)); f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    m.por(np.c_[X.ravel(), Y.ravel(), np.zeros(nx * ny)], f, "D89A5E", "madeira"); balcao = objeto("balcao", m)
    contato([*objs, balcao], 2.2, 10, .8)
    # padaria em volta, em escala de gigante (1 m real = 75)
    g = Malha(); g.caixa((62, 184, 5), "C07C44", "madeira", 2.2, em=(0, 5, -5.03)); 
    g.caixa((52, 176, 58), "F6E6CC", b=2, em=(0, 5, -64)); g.caixa((1.5, 170, 34), "FFDFA0", "luz", .6, em=(-26.2, 5, -46)); g.caixa((3, 176, 3), "8E4A2E", b=1, em=(-27, 5, -50))
    for j in range(2):
        g.caixa((4, 172, 1.2), "C07C44", b=.5, em=(-27.5, 5, -44 + j * 17))
        for i in range(22): g.bola((3.0, 3.4, 2.6), (K.PAO, "C8783A", "F0C47A")[(i + j) % 3], "pao", em=(-28.2, -76 + i * 7.7, -40.4 + j * 17), seg=14, an=8)
    g.caixa((6, 330, 230), "F8DDB8", b=1, em=(128, 5, -64)); g.caixa((7, 330, 62), "4AA39A", b=1, em=(127, 5, -64))
    for i in range(33): g.caixa((1, .7, 60), "3E8F88", b=.3, em=(123.2, -155 + i * 10, -62))
    for z in (24, 62, 100):
        g.caixa((24, 230, 3), "B0703E", b=1.2, em=(113, 5, z))
        for i in range(19):
            y = -104 + i * 12.2; t = (i + int(z)) % 5
            if t == 0: g.bola((8, 5.4, 5), K.PAO, "pao", 2.5, 18, 10, em=(111, y, z + 7.6))
            elif t == 1: g.junta(K.lata(r.choice(("3E9A5A", "E8503A", "F2C22E"))), girar("Z", -90), (112, y, z + 3), 1.7)
            elif t == 2: [g.bola((3.4, 3.4, 3), "D88A3C", "pao", em=(108 + 5 * (q % 2), y - 3 + 5.5 * (q // 2), z + 5.6), seg=12, an=8) for q in range(4)]
            elif t == 3: g.torno([(0, 4.6), (.5, 5), (14, 5), (15, 4)], "BFE0E4", "liso", em=(112, y, z + 3), seg=20); g.torno([(15, 4.6), (18, 4.6), (18.6, 3.8)], "E8503A", em=(112, y, z + 3), seg=20)
            else: g.bola((3.4, 6.6, 3.4), "E8A24E", "pao", em=(110, y, z + 6.2), seg=16, an=8)
    for s in (-1, 1):                                                      # paredes do fundo com janelao, para nenhum lado ficar vazio
        y = 5 + s * 172; g.caixa((330, 6, 230), "F8DDB8", b=1, em=(-20, y, -64)); g.caixa((330, 7, 62), "4AA39A", b=1, em=(-20, y, -64))
        for i in range(4):
            x = -132 + i * 76; f = y - s * 3.4; g.caixa((58, 3, 112), "FFFFFF", b=1.4, em=(x, f, 14)); g.caixa((50, 3.4, 104), "BFE6FA", "luz", .6, em=(x, f, 18))
            for q in range(3): g.bola((11, 1.2, 9), "FFFFFF", "luz", em=(x - 12 + q * 11, f - s * 1.4, 84 + 6 * (q % 2)), seg=16, an=8)
            g.bola((24, 1.6, 15), "8CCB7A", "luz", em=(x - 10, f - s * 1.0, 22)); g.bola((20, 1.6, 11), "6DB868", "luz", em=(x + 14, f - s * 1.2, 20)); g.caixa((2.4, 5, 104), "FFFFFF", b=.6, em=(x, f, 18)); g.caixa((50, 5, 2.4), "FFFFFF", b=.6, em=(x, f, 66))
            for k in range(7): g.torno([(118, 5.2), (128, 4.2), (134, 4)], "E8503A" if k % 2 else "FFFFFF", em=(x - 27 + k * 9, f - s * 4, 0), seg=14)
    for y in (-62, 0, 62):
        g.tubo([(40, y, 240), (40, y, 152)], .5, "3A2A20", seg=6, suave=1); g.torno([(128, 16), (129, 16.4), (140, 11), (150, 4), (153, 1)], "E8503A", "liso", em=(40, y, 0), seg=30); g.bola(6, "FFF0C0", "luz", em=(40, y, 130), seg=16, an=10)
    # vizinhos de balcao: xicara, acucareiro, porta-guardanapo
    x = K.caneca("FFFFFF", "4AA39A"); y0 = Malha(); y0.torno([(0, 6), (.4, 8), (1.6, 11), (1.9, 11), (1.7, 10.4), (.9, 6)], "FFFFFF", "liso", seg=44)
    z = Malha(); z.torno([(0, 4.0), (.4, 4.6), (3, 6.3), (8, 7.0), (8.7, 7.1), (8.8, 6.8), (7.6, 6.5)], "FFFFFF", "liso", seg=44); z.torno([(7.6, 6.5), (7.7, 2)], "4A2612", "liso", seg=34); z.torno([(4.4, 6.62), (4.45, 6.75), (5.6, 6.90), (5.65, 6.8)], "4AA39A", "liso", seg=44, tampa=False); z.tubo([(0, 6.2, 7), (0, 10.4, 7), (0, 10.6, 4), (0, 5.6, 2.6)], .75, "FFFFFF", "liso", 12)
    y0.junta(z, None, (0, 0, 1.0)); g.junta(y0, None, (-4, -62, 0), 1.35)
    q = Malha(); q.torno([(0, 6), (.6, 6.6), (15, 6.4), (17, 5)], "DCEFF2", "liso", seg=36); q.torno([(16.5, 5.8), (20, 5.6), (22, 3), (22.6, 1)], "D0D4DA", "metal", seg=36); q.torno([(1, 6.62), (10, 6.6)], "FFFFFF", seg=36, tampa=False); g.junta(q, None, (8, 76, 0), 1.15)
    objeto("padaria", g)
    fim("padaria")
