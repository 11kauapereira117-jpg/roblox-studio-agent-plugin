"""blender -b -P mundo.py -- SAIDA parte: extras | cidade | gigantes. Usa o motor WORLDS 3D sem altera-lo."""
import math, os, random, sys, time
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "..", "..", "mundos3d"))
import numpy as np
import cidade as K, doces as D
from forma import Q, Malha, V, contato, girar, limpar, objeto, salvar
SAI, QUE = sys.argv[sys.argv.index("--") + 1:][:2]; T = time.time(); limpar(); K.r_.seed(7)
if QUE == "extras":
    import gente; P = dict; Q[0] = 1.2
    gente.ficha("PAI", **P(pele="B07C58", camisa="A9A294", calca="33363E", tenis="2A2420", cab="curto", cabc="2A1C16", bigode="2C1E18", listra="7A2E28", detalhe="7A2E28", gordo=1.12, nariz=1.6, sobr=1.6, palp=.30, iris="3E4A3A", tcab=.96))
    Q[0] = 1.0; gente.ficha("PREFEITO", **P(pele="C89A78", camisa="D8D2C6", calca="26282E", tenis="16161A", cab="careca", cabc="6A625A", bigode="4A4038", jaqueta="2A2E3A", detalhe="7A2E28", gordo=1.25, nariz=1.7, sobr=1.3))
    def pc(n, m, l=(0, 0, 0)): o = objeto(n, m, l); return o
    L = []; m = Malha(); m.tubo([(.232 * math.cos(a), .158 * math.sin(a), .86 + .20 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)], .034, "B8923E", "fosco", 8, .4, 1); pc("faixa", m, (0, 0, .62))
    m = Malha(); [m.caixa(d, "5A2A5A", b=.03, em=e) for d, e in (((1.3, .05, .72), (0, -.42, 0)), ((1.3, .05, .72), (0, .42, 0)), ((.05, .84, .72), (-.63, 0, 0)), ((.05, .84, .72), (.63, 0, 0)))]; m.caixa((1.38, .96, .07), "7A3E7A", b=.03, em=(0, 0, .72)); m.caixa((1.0, .02, .34), "C8A84A", b=.01, em=(0, -.455, .2)); m.tubo([(-.66, -.2, .8), (.66, .2, .8)], .035, "C8A84A", "metal", 6, .4)
    for i in range(6): m.bola((.12, .12, .10), ("B8923E", "8E3A30", "3E5A7A")[i % 3], "metal", em=(-.5 + .2 * i, (-.15, .15)[i % 2], .84), seg=10, an=7)
    L.append(pc("bombons", m))
    m = Malha(); m.caixa((1.5, 1.1, .75), "8A6440", b=.04); [m.caixa((1.54, .05, .12), "6E4E32", b=.02, em=(0, -.56, z)) for z in (.06, .32, .58)]; L.append(pc("caixote", m))
    m = Malha(); m.torno([(0, .30), (.05, .30), (.06, .03), (1.05, .025)], "3A3C40", "metal", seg=14); m.bola((.05, .05, .08), "1E1E20", "metal", em=(0, -.03, 1.12)); L.append(pc("microfone", m))
    m = Malha(); m.caixa((.05, .05, .55), "8A6440", b=.015, em=(0, 0, -.1)); m.caixa((.11, .24, .11), "5A5E64", "metal", .02, em=(0, -.03, .42)); L.append(pc("martelo", m))
    m = Malha(); m.caixa((.7, 1.5, .10), "B8923E", b=.04, em=(0, .2, .32)); m.caixa((.7, .1, .9), "A83A2E", b=.04, R=girar("X", -38), em=(0, .75, .34)); [m.caixa((.07, .07, .34), "6E4E32", b=.02, em=(x, y, 0)) for x in (-.3, .3) for y in (-.4, .8)]; L.append(pc("espreguica", m))
    m = Malha(); [m.caixa((2.2, .06, .9), "D8CFB8", b=.03, em=(0, 0, 1.5)), m.caixa((2.3, .04, 1.0), "7A2E28", b=.03, em=(0, .03, 1.45))]; [m.caixa((.09, .09, 1.6), "6E4E32", b=.02, em=(x, .06, 0)) for x in (-.8, .8)]; L.append(pc("placa", m))
    L.append(pc("passa", D.passa(1.05))); L.append(pc("gota", D.gota(2.6, 1.3, False))); [L.append(pc(f"cubo{i}", D.fruta(c, 1.3, i, False))) for i, c in enumerate(("A83A2E", "5E7A34", "C07A2A"))]
    m = Malha(); m.caixa((.5, 1.9, .1), "D8D2C6", b=.03, em=(0, 0, .75)); [m.tubo([(x, -1.25, .74), (x, 1.25, .74)], .035, "6E4E32", seg=6) for x in (-.27, .27)]; L.append(pc("maca", m))
    contato(L, .5, 10, .6)
elif QUE == "cidade":
    r = random.Random(8); O = []
    def lugar(n, m, x, y, giro=0, e=1.0): t = Malha().junta(m, girar("Z", giro), (x, y, 0), e); O.append(objeto(("L" if x < 0 else "R") + "_" + n, t, (x, y, 0)))
    par = ("C89A5A", "D8B47A", "B8824A", "CFA468", "C08A50")
    for i in range(5):                                                     # avenida
        y = -12 + i * 9.0; lugar(f"casa{i}", D.casa(i + 1, 3 + i % 2, par[i], loja=("4E5A50", "6A3A34", "38485A")[i % 3], plano=i % 2 == 1), -9.6, y, 90); lugar(f"casb{i}", D.casa(i + 11, 4 - i % 2, par[-1 - i], loja=("38485A", "4E5A50", "6A3A34")[i % 3], plano=i % 2 == 0), 9.6, y, -90)
    t = D.trocar(K.relogio(), "parede", "massa"); O.append(objeto("L_torre", D.metade(Malha().junta(t, None, (0, 38, 0)), -1), (0, 38, 0))); O.append(objeto("R_torre", D.metade(Malha().junta(t, None, (0, 38, 0)), 1), (0, 38, 0)))
    for i, (x, y, h, q, g) in enumerate(((22, -24, 12, 5.4, -20), (34, -14, 10, 4.6, -50), (24, -9, 9, 4.2, -30))): lugar(f"rico{i}", D.gota(h, q), x, y, g)
    fr = [(-18, -27), (-24, -25), (-30, -20), (-19, -19.5), (-25.5, -17), (-32, -13), (-37, -8)]; cf = ("A83A2E", "5E7A34", "C07A2A", "B8923E", "8E3A4A")
    for i, (x, y) in enumerate(fr): lugar(f"pobre{i}", D.fruta(cf[i % 5], 3.6 + .5 * (i % 3), i), x, y, 14 + 10 * (i % 4))
    for i, (x, y, z) in enumerate(((-24.5, -25, 3.9), (-31, -20, 3.6), (-25, -17, 4.1))): O.append(objeto(f"L_alto{i}", Malha().junta(D.fruta(cf[(i + 2) % 5], 2.9, 20 + i), girar("Z", 30 - 20 * i), (x, y, z)), (x, y, z)))
    lugar("telcasa", D.passa(2.6, True), -20, -6, 20); lugar("escola", D.escola(), -26, 12, 30); lugar("hospital", D.hospital(), -20, 25, 25)
    for i, (x, y) in enumerate(((-36, 4), (-30, 28), (-14, 38), (16, 38), (20, 2))): lugar(f"fundo{i}", D.casa(30 + i, 4 + i % 2, par[i]), x, y, (60, 40, 15, -15, -90)[i])
    for s, l in ((-1, "L"), (1, "R")):
        c = Malha(); n = 36; an = [math.radians(90 + (180 * i / n)) * 1 for i in range(n + 1)]; pts = [(s * abs(math.cos(a)) * D.RP, math.sin(a) * D.RP) for a in an]
        v = [(0, y * .9999, 0) for y in np.linspace(D.RP, -D.RP, n + 1)]; w = []; M = 10
        for (px, py) in pts: w += [(px * k / M, py, 0) for k in range(M + 1)]
        f = [(i * (M + 1) + k, i * (M + 1) + k + 1, (i + 1) * (M + 1) + k + 1, (i + 1) * (M + 1) + k) for i in range(n) for k in range(M)]; f = f if s < 0 else [q[::-1] for q in f]; c.por(w, f, D.MASSA, "chaom")
        c.caixa((3.9, 74, .05), "7A6048", "piso", .02, em=(s * 1.96, -3, 0)); c.caixa((2.6, 74, .16), "8E7A5C", "pedra", .04, em=(s * 5.3, -3, 0))
        for i in range(19): c.caixa((.09, 1.7, .055), "D8CDB4", b=.02, em=(s * .05, -38 + i * 3.9, .03))
        for y in (-18, 6): [c.caixa((.5, 2.2, .055), "D8CDB4", b=.03, em=(s * (.55 + i * 1.05), y, .035)) for i in range(4)]
        for y in (-18, 6, 20): c.caixa((30 if s > 0 else 32, 3.6, .045), "7A6048", "piso", .02, em=(s * 21.5, y - 2.2 if s > 0 else y, 0))
        for i in range(8): c.junta(K.poste(), girar("Z", 180 if s > 0 else 0), (s * 4.5, -34 + i * 9, .1))
        for i in range(11): a = r.uniform(5.6, 6.4); c.junta(K.brocolis(r.uniform(.7, 1.0)), None, (s * a, -30 + i * 6.3, .1))
        for i in range(26):                                                 # passas, gotas e cubos soltos pelo chao
            x, y = s * r.uniform(13, 43), r.uniform(-42, 40)
            if math.hypot(x, y) > 43 or math.hypot(x - 20, y + 32) < 8 or math.hypot(x + 21, y + 32) < 7 or (s > 0 and y > 6) or any(abs(x - q.location.x) + abs(y - q.location.y) < 7.5 for q in O): continue
            t = i % 3; c.junta(D.passa(r.uniform(.6, 1.4), sem=i) if t == 0 else D.gota(r.uniform(1.4, 3), r.uniform(.8, 1.5), False) if t == 1 else D.fruta(cf[i % 5], r.uniform(.9, 1.8), i, False), None, (x, y, 0))
        for i in range(90): x, y = s * r.uniform(7, 44), r.uniform(-42, 42); c.bola(r.uniform(.08, .28), "B8884A", "pao", em=(x, y, .05), seg=6, an=4) if math.hypot(x, y) < 44 else 0
        if s < 0:                                                           # varais do bairro pobre
            for i, (a, b) in enumerate((((-20, -26, 3.4), (-27, -22, 4)), ((-21, -20, 3.2), (-30, -16, 3.6)))):
                a, b = V(*a), V(*b); c.tubo([a, (a + b) / 2 - V(0, 0, .5), b], .025, "2A2A2C", seg=5)
                for q in range(6): p = a + (b - a) * (q + 1) / 7 - V(0, 0, 1.15 + .4 * math.sin((q + 1) / 7 * 3.14)); c.caixa((.55, .05, .75), ("8A9AA6", "A8843A", "7A3A34", "C8BEA8")[q % 4], b=.02, em=p, R=girar("Z", -30))
        else:                                                               # piscina dos ricos e areia da praia
            c.torno([(.0, 3.2), (.3, 3.3), (.34, 3.0), (.2, 2.8)], "E0D6C0", "pedra", em=(30, -25, 0), seg=30); c.torno([(.2, 2.85), (.22, 2.85)], "3A7A8A", "liso", em=(30, -25, .02), seg=30)
            c.bola((18, 15, .5), "E0CDA0", "chaom", em=(29, 21, -.1), seg=40, an=8)
        Y, Z = np.meshgrid(np.linspace(-46, 46, 40), np.linspace(-14, 0, 8)); c.por(np.c_[np.full(320, s * .01), Y.ravel(), Z.ravel()], [(j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i) for j in range(7) for i in range(39)], D.MASSA, 'miolo')
        O.append(objeto(l + "_chao", c))
    g = D.garagem(); car = K.carro("7A3A34"); t = Malha().junta(g).junta(car, girar("Z", 0), (0, .3, .1), 1.5)
    for s, l in ((-1, "L"), (1, "R")): O.append(objeto(l + "_garagem", D.metade(t, s)))
    contato(O, 2.6, 9, .9)
    for s, l in ((-1, "L"), (1, "R")): objeto(l + "_casca", D.casca(s))
    m = Malha(); nx = 60; X, Y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nx)); m.por(np.c_[X.ravel() * 14, Y.ravel() * 13, np.zeros(nx * nx)], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nx - 1) for i in range(nx - 1) if (((i - 29.5) / 29.5) ** 2 + ((j - 29.5) / 29.5) ** 2) < 1], "4A2A1A", "choc"); objeto("mar", m)
    objeto("laco", D.laco())
    Q[0] = .55                                                              # vizinhos: panetone inteiro leve, com cidade simples
    for n, ch in (("outro", False), ("chocotone", True)):
        m = D.casca(0, ch, 26, 14); m.torno([(-1, D.RP), (0, D.RP)], D.MASSA if not ch else "6A4428", seg=40)
        for i in range(26):
            x, y = r.uniform(-34, 34), r.uniform(-34, 30)
            if math.hypot(x, y) < 38 and abs(x) > 5:
                h = r.uniform(6, 15); w = r.uniform(5, 8); m.caixa((w, w, h), par[i % 5] if not ch else ("8A5A3A", "CFC0A0")[i % 2], "massa", .05, em=(x, y, 0)); m.por([(-w / 2 - .4, -w / 2 - .4, 0), (w / 2 + .4, -w / 2 - .4, 0), (w / 2 + .4, w / 2 + .4, 0), (-w / 2 - .4, w / 2 + .4, 0), (0, 0, 3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "6E4226", em=(x, y, h))
                for a in range(int(h / 3)): [m.caixa((1, .1, 1.3), "FFD88A" if r.random() < .5 else "26303C", "luz" if r.random() < .5 else "liso", .02, em=(x + q, y - w / 2 - .05, 1 + a * 2.8)) for q in (-1.5, 1.5)]
        objeto(n, m)
else:
    O = [objeto("M_mercado", D.mercado())]; car = objeto("carrinho", D.carrinho()); cz = objeto("Z_cozinha", D.cozinha()); q = objeto("R_quintal", D.quintal()); cx = objeto("papelao", D.caixa_papelao()); s = objeto("F_salao", D.salao())
    m = Malha(); m.por([(0, -.20, 0), (0, .20, 0), (0, .20, .06), (0, -.16, .06), (.004, -.18, .06), (.004, .2, .06), (-.004, .2, .06), (-.004, -.18, .06)], [(0, 1, 5, 4), (1, 0, 7, 6), (4, 5, 6, 7)], "C8CCD0", "aco"); m.caixa((.022, .17, .045), "3A2A20", "liso", .008, em=(0, .285, .012)); objeto("faca", m)
    m = Malha(); m.torno([(0, .08), (.006, .10), (.02, .165), (.026, .17), (.014, .11), (.012, .02)], "E0DCD0", "liso", seg=40); objeto("prato", m)
    m = Malha(); m.caixa((.014, .2, .008), "B8BCC0", "metal", .003, em=(0, .1, 0)); m.caixa((.045, .03, .008), "B8BCC0", "metal", .003, em=(0, -.01, 0)); [m.caixa((.007, .07, .006), "B8BCC0", "metal", .002, em=(-.018 + i * .012, -.055, 0)) for i in range(4)]; objeto("garfo", m)
    for i, c in enumerate((("6A2E26", "A8843A"), ("2E4A5A", "C8B890"))): objeto(f"caixinha{i}", D.caixinha(*c))
    m = Malha(); n = 22; an = np.radians(np.linspace(-24, 24, n)); v = [(0, 0, z) for z in (0, 1)] + [(44 * math.sin(a), -44 * math.cos(a) + 20, z) for a in an for z in (0, 7)]; v[0], v[1] = (0, 20, 0), (0, 20, 7); m.por(v, [(1, 3 + 2 * i, 5 + 2 * i) for i in range(n - 1)] + [(0, 1, 3, 2), (1, 0, 2 * n, 2 * n + 1)], D.MASSA, "miolo"); m.por(v[2:], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::-1] for i in range(n - 1)], "8E5A2C", "casca"); objeto("fatia", m)
    contato([cz, q, cx, s], .25, 8, .7)
salvar(f"{SAI}/{QUE}.glb"); print("FEITO", QUE, round(time.time() - T, 1), "s", flush=True)
