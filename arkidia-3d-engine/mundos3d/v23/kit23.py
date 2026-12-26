"""Mundos em escala de gigante (gente de 1.9 m, gigante de 56 m). blender -b --factory-startup --python-exit-code 1 -P kit23.py -- PASTA QUAL ; QUAL = vale floresta muralha ceu soltas"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v22", os.path.dirname(os.path.abspath(__file__)) + "/../v20"]
_a = sys.argv; import kit20 as K20
from kit20 import *
from kit22 import moita, flores, tufos, mistura_, casinha, janela
MAPA = K20.MAPA
VERDE = ("5FAE4A", "7CC45A", "4C9640"); OUTRO = (("4FA04A", "6CBB55", "3F8A44"), ("8CC152", "A6D468", "74A840"), ("3F9A6A", "58B480", "2F8258"), ("F2A93B", "F6C05A", "E08A30"))


def relevo(x, z, sem=0): return math.sin(x * .061 + sem) * math.cos(z * .047 + 1.3 * sem) + .5 * math.sin(x * .13 + z * .11 + sem)
def montanha(ob, x, z, r, h, cor, sem, neve=True):
    """Cone de rocha com cristas e boca de neve."""
    g = np.random.default_rng(sem); f1, f2, f3 = g.uniform(0, 6.28, 3); N = 40; M = 15
    def P(u, v):
        a = u * 2 * pi; k = 1 + .20 * math.sin(3 * a + f1) + .12 * math.sin(7 * a + f2 + v * 3) + .06 * math.sin(13 * a + f3 - v * 5) + .10 * math.sin(4 * a - v * 9 + f2) * math.sin(v * 7 + f1); rr = r * ((1 - v) ** 1.1 * .86 + .14 * (1 - v ** 6)) * k + .02 * r * (1 - v); y = h * v ** .92 * (1 + .05 * math.sin(5 * a + f2) * (1 - v)); return (x + rr * math.cos(a), y - 1.5, z - rr * math.sin(a))
    corte = .66
    grade(ob, lambda u, v: P(u, v * corte), N, M, cor, "m23_rocha"); grade(ob, lambda u, v: P(u, corte + (1 - corte) * v), N, 9, "F6FAFF" if neve else cor, "m23_rocha")
def pedra(ob, x, y, z, r, cor="A8A298", sem=0, oval=(1, .75, 1)):
    g = np.random.default_rng(sem + 7); f = g.uniform(0, 6.28, 4); nv, nu = 9, 16
    def P(u, v):
        a = u * 2 * pi; b = v * pi; k = 1 + .14 * math.sin(3 * a + f[0] + 2 * b) + .10 * math.sin(5 * b + f[1]) * math.cos(2 * a + f[2]) + .07 * math.sin(7 * a + f[3]) * math.sin(b); return (x + r * k * oval[0] * math.sin(b) * math.cos(a), y - r * k * oval[1] * math.cos(b), z - r * k * oval[2] * math.sin(b) * math.sin(a))
    grade(ob, P, nu, nv, cor, "m23_rocha")
def arvorona(L, x, z, h, cor=VERDE, sem=0, base=0.0, copas=9):
    """Arvore de tronco grosso com raizes; copa em bolas grandes de folha."""
    g = np.random.default_rng(sem); r = h * .052; t = g.uniform(-.04, .04, 2) * h
    L.tubo([(x, base - .6, z), (x + t[0] * .3, base + h * .25, z + t[1] * .3), (x + t[0], base + h * .72, z + t[1])], [r * 1.35, r, r * .55], "7A5236", "m16_casca", 12)
    for i in range(5): a = i * 1.2566 + g.uniform(-.3, .3); L.tubo([(x + r * .4 * math.cos(a), base + r * 1.5, z + r * .4 * math.sin(a)), (x + r * 1.5 * math.cos(a), base + r * .5, z + r * 1.5 * math.sin(a)), (x + r * 2.6 * math.cos(a), base - .25, z + r * 2.6 * math.sin(a))], [r * .55, r * .42, r * .18], "6E4A30", "m16_casca", 7)
    for i in range(4): a = i * 1.57 + g.uniform(0, 1); L.tubo([(x + t[0] * .7, base + h * .50, z + t[1] * .7), (x + h * .17 * math.cos(a), base + h * .66, z + h * .17 * math.sin(a))], [r * .5, r * .25], "7A5236", "m16_casca", 7)
    for i in range(copas): a = i * 2.4 + sem; q = math.sqrt((i + .4) / copas); L.bola((x + t[0] + h * .21 * q * math.cos(a), base + h * (.70 + .20 * math.sqrt(max(0, 1 - q * q))), z + t[1] + h * .21 * q * math.sin(a)), h * (.135 + .045 * g.random()), cor[i % 3], "m23_copa", 14, (1.08, .86, 1.08))
def pinheiro(L, x, z, h, cor=("2F7A52", "3A8C5E", "276A48"), sem=0, base=0.0):
    L.tubo([(x, base - .4, z), (x, base + h * .3, z)], [h * .035, h * .03], "6E4A30", "m16_casca", 8)
    for i in range(5): y = base + h * (.16 + .17 * i); q = h * (.20 - .034 * i); L.torno([(q * .5, -.02 * h), (q, 0), (q * .92, .02 * h), (q * .30, .20 * h), (.02, .25 * h)], (x, y, z), cor[(i + sem) % 3], "m23_copa", 14)
def cogumelo(L, x, z, e, cor="E2453A", y=0): L.torno([(.30 * e, -.1), (.24 * e, .5 * e), (.20 * e, 1.0 * e)], (x, y, z), "F6E8D0", "m16_biscoito", 14); L.torno([(.18 * e, .92 * e), (.78 * e, .92 * e), (.86 * e, 1.02 * e), (.70 * e, 1.34 * e), (.36 * e, 1.56 * e), (.01, 1.62 * e)], (x, y, z), cor, "m16_plastico", 22); [L.bola((x + .56 * e * math.cos(a), y + 1.38 * e, z + .56 * e * math.sin(a)), .11 * e, "FFF6E8", "m16_plastico", 8, (1, .5, 1)) for a in np.arange(5) * 1.2566]
def samambaia(L, x, z, e, cor="4FA04A"):
    for i in range(7): a = i * .9; c, s = math.cos(a), math.sin(a); L.tubo([(x, 0, z), (x + .55 * e * c, .85 * e, z + .55 * e * s), (x + 1.25 * e * c, .62 * e, z + 1.25 * e * s)], [.09 * e, .15 * e, .02], (cor, "6CBB55")[i % 2], "m23_copa", 5)


def ceu():
    C = "S_23_ceu"; L = Lugar(C, (0, 0, 0)); r = np.random.default_rng(6)
    for k in range(22): a = k * 2 * pi / 22 + r.uniform(-.1, .1); q = r.uniform(300, 420); montanha(C, q * math.sin(a), q * math.cos(a), r.uniform(70, 110), r.uniform(80, 150), ("8FA0BE", "9CACC6", "8496B8")[k % 3], k + 40)
    for k in range(18):
        a = k * .349 + .2; q = r.uniform(230, 330); c = A([q * math.sin(a), r.uniform(75, 170), q * math.cos(a)]); e = r.uniform(6, 11)
        for j in range(-3, 4): L.bola(tuple(c + A([math.cos(a) * j * e * 1.05, e * .35 * math.cos(j * .8), -math.sin(a) * j * e * 1.05])), e * (1.25 - .13 * abs(j)), "FFFFFF", "m22_tela", 14, (1.15, .78, 1))


def vale():
    """Vale entre montanhas com estrada de terra no eixo z, rio de pedras, mato, pinheiros e vilinhas de placa."""
    S = "S_23_vale"; L = Lugar(S, (0, 0, 0)); r = np.random.default_rng(3); onda = lambda x, z: 0 if abs(x) < 26 else min(16, .012 * (abs(x) - 26) ** 1.75) + .8 * relevo(x, z) * min(1, (abs(x) - 26) / 20)
    chao(S, 130, -130, -190, 190, "7CC258", "m23_relva", .0, 64, onda); xs = lambda z: 5.0 * math.sin(z * .021)
    grade(S, lambda u, v: (xs(-190 + 380 * v) + (u - .5) * -(17 + 2.0 * math.sin(v * 90)), .05 + .02 * math.sin(u * 3.14), -190 + 380 * v), 6, 120, "D2A872", "m23_terra")
    for i, (x, z, R, h) in enumerate(((-78, -40, 46, 88), (84, -58, 50, 104), (-92, 44, 48, 92), (90, 36, 44, 82), (-66, -132, 48, 112), (62, -142, 46, 98), (-84, 128, 46, 90), (86, 118, 44, 96), (8, -215, 60, 130))): montanha(S, x, z, R, h, ("9A8E84", "A8988A", "8E8A92")[i % 3], i)
    n = 0
    while n < 62:
        x, z = r.uniform(-60, 60), r.uniform(-160, 160)
        if abs(x) < 19: continue
        y = onda(x, z); n += 1; pinheiro(L, x, z, r.uniform(6, 13), sem=n, base=y) if n % 3 else arvorona(L, x, z, r.uniform(7, 12), OUTRO[n % 3], n, y, 7)
    for i in range(80): x = r.choice([-1, 1]) * r.uniform(10.5, 34); z = r.uniform(-120, 120); pedra(S, x, onda(x, z), z, r.uniform(.4, 2.4), ("A8A298", "B8AFA2", "96929A")[i % 3], i)
    for i in range(70): x, z = r.uniform(-9, 9), r.uniform(-100, 100); pedra(S, x + xs(z), .05, z, r.uniform(.12, .42), "B09070", i)
    for i in range(46): x = r.choice([-1, 1]) * r.uniform(11, 30); z = r.uniform(-90, 90); moita(L, x, z, r.uniform(.7, 1.5), OUTRO[i % 3])
    lv = lambda x, z: abs(x - xs(z)) < 9.5
    flores(L, 220, (-28, 28), (-50, 50), lv, 5); tufos(L, 420, (-26, 26), (-50, 50), lv)
    for x, z, tx in ((11.5, 14, "CIDADE"), (-12.5, -30, "CUIDADO: PÉ")): L.tubo([(x, 0, z), (x, 2.6, z)], .12, "8A5A36", "m16_madeira", 8); L.caixa((x, 2.7, z + .1), (3.0, .9, .16), "C98A4A", "m16_madeira", .06); L.letreiro(tx, (x, 2.68, z + .24), .0062, "FFF8E4")


def floresta():
    """Floresta de arvores altas com clareira no eixo z: o gigante passa com a cabeca acima das copas."""
    S = "S_23_floresta"; L = Lugar(S, (0, 0, 0)); r = np.random.default_rng(11); onda = lambda x, z: 0 if abs(x) < 20 else .7 * relevo(x, z, 2) + min(5, .03 * (abs(x) - 20) ** 1.3)
    chao(S, 120, -120, -170, 170, "5FA84C", "m23_relva", .0, 60, onda); xs = lambda z: 4.0 * math.sin(z * .03 + 1); grade(S, lambda u, v: (xs(-170 + 340 * v) + (u - .5) * -(13 + 2.5 * math.sin(v * 70)), .05, -170 + 340 * v), 6, 110, "A88458", "m23_terra")
    P = []; t = 0
    while len(P) < 120 and t < 9000:                                         # arvores baixas na clareira (a camera do gigante passa por cima), altas em volta
        t += 1; x, z = r.uniform(-105, 105), r.uniform(-150, 150); dentro = (x / 74) ** 2 + (z / 104) ** 2 < 1
        if abs(x) < 15 or any(math.hypot(x - a, z - b) < (7 if dentro else 11) for a, b in P) or (dentro and sum((a / 74) ** 2 + (b / 104) ** 2 < 1 for a, b in P) >= 52): continue
        P.append((x, z)); h = r.uniform(5, 9.5) if dentro else r.uniform(24, 38); i = len(P); (pinheiro(L, x, z, h * .95, sem=i, base=onda(x, z)) if i % 4 == 0 else arvorona(L, x, z, h, OUTRO[i % 3], i, onda(x, z), 9))
    for i in range(16): a = i * .39; montanha(S, 150 * math.cos(a) * 1.05, 175 * math.sin(a), 44, r.uniform(48, 80), "7E9A86", i + 90, i % 3 == 0)
    for i in range(60): x = r.choice([-1, 1]) * r.uniform(8.5, 32); z = r.uniform(-100, 100); pedra(S, x, onda(x, z), z, r.uniform(.5, 2.8), ("8E9A88", "A0A294", "7E8A80")[i % 3], i)
    for i in range(60): x = r.choice([-1, 1]) * r.uniform(8, 26); z = r.uniform(-80, 80); cogumelo(L, x, z, r.uniform(.6, 2.2), ("E2453A", "F2A93B", "B08AD8")[i % 3], onda(x, z))
    for i in range(90): x = r.choice([-1, 1]) * r.uniform(7.5, 26); z = r.uniform(-80, 80); samambaia(L, x, z, r.uniform(.7, 1.8), ("4FA04A", "3F8A44")[i % 2])
    for i in range(30): x = r.choice([-1, 1]) * r.uniform(9, 28); z = r.uniform(-80, 80); moita(L, x, z, r.uniform(1, 2.0), OUTRO[i % 3])
    for x, z, a in ((-13, 18, .4), (14, -22, -.7), (-15, -48, 1.0)): L.tubo([(x - 5 * math.cos(a), 1.0, z - 5 * math.sin(a)), (x + 5 * math.cos(a), 1.1, z + 5 * math.sin(a))], [1.15, 1.0], "6E4A30", "m16_casca", 14)
    lv = lambda x, z: abs(x - xs(z)) < 6.8; tufos(L, 420, (-20, 20), (-45, 45), lv); flores(L, 90, (-20, 20), (-40, 40), lv, 8); [pedra(S, 9.6, 0, 6.0, 4.2, "9AA494", 77, (1.1, .95, .9))]


def muralha():
    """Cidade murada: praca redonda de montagem, muralha com torres e portao de gigante ao fundo, casas coloridas, andaimes e bandeirinhas."""
    S = "S_23_muralha"; L = Lugar(S, (0, 0, 0)); r = np.random.default_rng(5); chao(S, 150, -150, -150, 150, "86B860", "m23_relva", -.02, 40)
    L.torno([(46, 0), (46, .04), (.01, .05)], (0, 0, 0), "E2C79A", "m23_terra", 60)
    for a0, R0, n in ((0, 8, 14), (.1, 14, 24), (.2, 20, 34), (0, 26, 44)):
        for i in range(n): a = a0 + i * 2 * pi / n; L.caixa((R0 * math.cos(a), .06, R0 * math.sin(a)), (2.6, .10, 3.0), ("E8D4AC", "D8BE90", "F0DFBC")[(i + n) % 3], "m22_piso", .12, giro(-a))
    L.torno([(5.4, .05), (5.4, .75), (5.0, .85), (.01, .86)], (0, 0, 0), "E8694A", "m16_madeira", 40); L.torno([(4.4, .8), (4.4, .92), (.01, .93)], (0, 0, 0), "FFE9B8", "m16_madeira", 40)
    WR = 72
    for i in range(48):                                                     # muralha com ameias; portao em -z
        a = i * 2 * pi / 48; x, z = WR * math.sin(a), WR * math.cos(a)
        if abs(i - 24) <= 2: continue
        L.caixa((x, 9, z), (9.8, 18, 3.4), ("D8B890", "CFAE86", "E0C29C")[i % 3], "m23_rocha", .25, giro(a)); [L.caixa((x + (k - 1) * 3.2 * math.cos(a), 19, z - (k - 1) * 3.2 * math.sin(a)), (1.9, 2.4, 3.6), "E6CBA6", "m23_rocha", .2, giro(a)) for k in range(3)]
        if i % 6 == 0 or abs(i - 24) == 3:
            H = 34 if abs(i - 24) == 3 else 25; L.torno([(5.2, 0), (4.6, 2), (4.4, H), (5.4, H + .6), (5.4, H + 3), (4.4, H + 3)], (x, 0, z), "E0C29C", "m23_rocha", 24); L.torno([(6.0, H + 3), (5.8, H + 3.4), (.05, H + 11)], (x, 0, z), ("E2553F", "3E7FC1", "F2A93B", "4FB3BF")[i % 4], "m16_plastico", 24); L.tubo([(x, H + 10, z), (x, H + 15, z)], .14, "8A5A36", "m16_madeira", 6); L.caixa((x + 1.7, H + 13.6, z), (3.2, 1.9, .1), "F2C14E", "m16_pano", .04); [L.caixa((x - 4.5 * math.sin(a), H * .6 + k * 5 - 4, z - 4.5 * math.cos(a)), (1.4, 2.4, .5), "3A3040", "m16_borracha", .2, giro(a)) for k in range(2)]
    L.caixa((0, 38, -WR), (34, 5, 4.4), "E8694A", "m16_madeira", .4); L.letreiro("CIDADE DO GIGANTE", (0, 38, -WR + 2.5), .046, "FFF8E4")
    CS = ("F2A93B", "4FB3BF", "E8694A", "8CC152", "B08AD8", "F2C14E", "5E9FE0", "F08FA8"); n = 0
    for R0, m, e in ((36, 17, 2.5), (52, 24, 3.0)):
        for i in range(m):
            a = i * 2 * pi / m + (.1 if m > 20 else 0)
            if math.cos(a) < -.86: continue
            n += 1; casinha(Lugar(S, (R0 * math.sin(a), 0, R0 * math.cos(a)), a + pi), 4.0 * e * .9, 3.0 * e * r.uniform(.9, 1.5), 3.6 * e * .8, CS[n % 8], ("C8503A", "3E6FA8", "B8783A", "5A8A4A")[n % 4], sotao=False)
    for s in (1, -1):                                                       # andaimes dos dois lados da praca
        for x in (13, 18):
            for z in (-3, 3): L.tubo([(s * x, 0, z), (s * x, 32, z)], .22, "C98A4A", "m16_madeira", 7)
        for y in (6, 13, 20, 27, 32): L.caixa((s * 15.5, y, 0), (6.4, .35, 7.4), "E0A868", "m16_madeira", .08); [L.tubo([(s * 12.6, y + 1.2, z), (s * 18.4, y + 1.2, z)], .09, "FFF1DC", "m16_madeira", 5) for z in (3.4, -3.4)]
        for k in range(4): L.tubo([(s * 13, 6 + k * 7, 3), (s * 18, 13 + k * 7, 3)], .12, "A8713C", "m16_madeira", 5); L.tubo([(s * 18, 6 + k * 7, -3), (s * 13, 13 + k * 7, -3)], .12, "A8713C", "m16_madeira", 5)
    for k in range(10):                                                     # varais de bandeirinha
        a = k * .628; b = a + 1.9; P0, P1 = A([31 * math.sin(a), 12, 31 * math.cos(a)]), A([31 * math.sin(b), 12, 31 * math.cos(b)]); L.tubo([tuple(P0 + (P1 - P0) * u - A([0, 4 * 1.6 * u * (1 - u), 0])) for u in np.linspace(0, 1, 9)], .05, "FFF1DC", "m16_pano", 4)
        for j in range(1, 16): u = j / 16; q = P0 + (P1 - P0) * u - A([0, 6.4 * u * (1 - u) + .55, 0]); L.caixa(tuple(q), (1.0, 1.0, .06), CS[(j + k) % 8], "m16_pano", .02, giro(math.atan2(-(P1 - P0)[2], (P1 - P0)[0])))
    for i in range(26): a = r.uniform(0, 6.28); q = r.uniform(27, 31); x, z = q * math.sin(a), q * math.cos(a); (L.torno([(.7, 0), (.8, .2), (.8, 1.5), (.7, 1.7), (.01, 1.72)], (x, 0, z), "A8713C", "m16_madeira", 16) if i % 3 == 0 else L.caixa((x, .7, z), (1.5, 1.4, 1.5), "D8A060", "m16_madeira", .08, giro(a)) if i % 3 == 1 else moita(L, x, z, 1.3))


def soltas():
    n = lambda k: Lugar(k, (0, 0, 0))
    # ---- monstro: moita viva com chifres de galho, cogumelos nas costas e boca enorme (medidas para escala 5; corpo ~6.5 de altura)
    q = n("mon_corpo"); g = np.random.default_rng(2); cv = ("4E8A3E", "5C9A48", "447A3A")
    def P(u, v):
        a = u * 2 * pi; b = v * pi; y = -math.cos(b); rr = math.sin(b) ** .8; k = 1 + .035 * math.sin(9 * a + 5 * v) + .03 * math.sin(14 * a - 11 * v); fz = math.sin(a); z = 1.75 * rr * k * fz; x = 2.25 * rr * k * math.cos(a); Y = 2.55 + 2.55 * y * k
        if fz > .3 and 1.45 < Y < 2.55: z -= .42 * (fz - .3) / .7 * math.sin((Y - 1.45) / 1.1 * pi)                                                     # boca recuada
        return (x, Y, z)
    grade(q.ob, lambda u, v: P(1 - u, v), 56, 34, "57943F", "m23_musgo")
    for i in range(120):                                                    # tufos de musgo que quebram o contorno
        u = g.random(); v = math.acos(1 - 2 * g.uniform(.12, .97)) / pi; p = A(P(u, v)); c = A([0, 2.55, 0]); d = (p - c) / np.linalg.norm(p - c)
        if p[2] > .8 and 1.0 < p[1] < 4.4 and abs(p[0]) < 1.7: continue
        q.tubo([tuple(p - d * .15), tuple(p + d * .16 + A([0, -.06, 0])), tuple(p + d * .30 + A([0, -.24, 0]))], [.20, .15, .01], cv[i % 3], "m23_musgo", 6)
    q.torno([(.01, -.02), (1.25, .0), (1.15, .06), (.01, .08)], (0, 2.02, 1.18), "3A0E14", "m22_boca", 30, giro(pi / 2, "x") @ giro(0), oval=(1, .46))
    for i in range(9): x = -1.12 + i * .28; h = .26 + .16 * (i % 2); z = 1.62 - .22 * abs(x) ** 1.6; q.torno([(.115, .02), (.10, -h * .45), (.01, -h)], (x, 2.50 - .07 * abs(x), z - .06), "FFF3D0", "m22_dente", 8)
    q.bola((0, 3.30, 1.72), .26, "2E4A2A", "m16_borracha", 14, (1.3, .8, .7))
    for s in (1, -1):
        q.tubo([(s * 1.15, 4.7, -.2), (s * 1.9, 5.5, -.3), (s * 2.1, 6.5, -.1)], [.20, .15, .05], "8A5A36", "m16_casca", 8); q.tubo([(s * 1.75, 5.35, -.3), (s * 2.6, 5.7, -.2)], [.11, .03], "8A5A36", "m16_casca", 6); q.tubo([(s * 2.0, 6.0, -.2), (s * 1.6, 6.5, 0)], [.08, .02], "8A5A36", "m16_casca", 6); [q.bola((s * x, y, -.1), .20, ("8CC152", "6CBB55")[i % 2], "m23_copa", 8, (1.2, .7, 1.2)) for i, (x, y) in enumerate(((2.65, 5.75), (2.12, 6.6), (1.55, 6.6)))]
        q.bola((s * .92, 4.45, .85), .60, "57943F", "m23_musgo", 18)
    for i, (x, y, z, e, c) in enumerate(((.5, 4.75, -1.0, .75, "E2453A"), (-.7, 4.6, -1.0, .60, "F2A93B"), (0, 5.05, -.2, .5, "E2453A"), (1.5, 3.6, -1.1, .55, "F2A93B"), (-1.6, 3.7, -.9, .65, "E2453A"))): cogumelo(q, x, z, e, c, y)
    q = n("mon_queixo"); q.torno([(.01, -.52), (.90, -.44), (1.42, -.10), (1.40, .06), (1.18, .08), (1.05, -.10), (.01, -.20)], (0, .0, .55), "57943F", "m23_musgo", 34, oval=(1.05, .82)); q.torno([(.01, -.17), (1.08, -.02), (1.06, .0), (.01, -.10)], (0, .02, .55), "7A1E28", "m22_boca", 28, oval=(1.05, .82)); q.bola((0, -.02, .75), .58, "F08A8A", "m22_lingua", 18, (1, .26, 1.0)); [q.torno([(.12, 0), (.10, h * .5), (.01, h)], (1.32 * math.cos(a), .02, .55 + 1.04 * math.sin(a)), "FFF3D0", "m22_dente", 8) for a, h in ((.25, .5), (.62, .28), (1.0, .34), (1.35, .26), (1.79, .26), (2.14, .34), (2.52, .28), (2.89, .5))]
    for i in range(14): a = .1 + i * .225; q.tubo([(1.40 * math.cos(a), -.10, .55 + 1.12 * math.sin(a)), (1.46 * math.cos(a), -.36, .55 + 1.18 * math.sin(a)), (1.40 * math.cos(a), -.66, .55 + 1.12 * math.sin(a))], [.19, .14, .01], cv[i % 3], "m23_musgo", 6)
    q = n("mon_olho"); q.bola((0, 0, 0), .50, "FFF6D0", "m16_ceramica", 24); q.bola((0, 0, .16), .39, "F2B52E", "m16_ceramica", 22, (1, 1, 1)); q.bola((0, 0, .335), .235, "140C10", "m16_ceramica", 18, (.62, 1.15, 1)); q.bola((-.12, .17, .46), .075, "FFFFFF", "m23_brilha", 10)
    q = n("mon_palpebra"); a = np.linspace(0, pi, 20); grade("mon_palpebra", lambda u, v: (.545 * math.cos(v * pi) * -1, .545 * math.sin(v * pi) * math.sin(u * 1.75 + .0), .545 * math.sin(v * pi) * -math.cos(u * 1.75) * -1 * 1.0 - 0.0), 12, 20, "3F7A34", "m23_musgo")
    q = n("mon_perna"); q.torno([(.62, .35), (.72, -.2), (.66, -.8), (.78, -1.1), (.84, -1.28), (.70, -1.34), (.01, -1.35)], (0, 0, 0), "4E8A3E", "m23_musgo", 22); [q.torno([(.17, 0), (.13, .22), (.01, .42)], (x, -1.22, .66), "F0E0B0", "m22_dente", 9, giro(pi / 2, "x")) for x in (-.42, 0, .42)]; [q.tubo([(.68 * math.cos(b), -.5, .68 * math.sin(b)), (.80 * math.cos(b), -.85, .80 * math.sin(b)), (.80 * math.cos(b), -1.2, .80 * math.sin(b))], [.17, .13, .01], cv[i % 3], "m23_musgo", 5) for i, b in enumerate(np.arange(9) * .7)]
    q = n("mon_braco"); q.tubo([(0, .15, 0), (.12, -.8, .05), (0, -1.85, 0)], [.56, .50, .44], "57943F", "m23_musgo", 16); [q.tubo([(.42 * math.cos(b) + .08, -y, .42 * math.sin(b)), (.62 * math.cos(b) + .08, -y - .25, .62 * math.sin(b)), (.60 * math.cos(b) + .05, -y - .55, .60 * math.sin(b))], [.17, .13, .01], cv[i % 3], "m23_musgo", 5) for i, (b, y) in enumerate((b_ * 1.26 + y_ * 2, y_) for y_ in (.1, .55, 1.0) for b_ in range(5))]
    q = n("mon_mao"); q.tubo([(0, .1, 0), (0, -.9, .05), (0, -1.5, .1)], [.44, .50, .54], "57943F", "m23_musgo", 16); q.bola((0, -1.75, .12), .66, "4E8A3E", "m23_musgo", 18, (1.05, .9, .8)); [(q.tubo([(x, -2.0, .15), (x * 1.25, -2.45, .25), (x * 1.15, -2.75, .45)], [.20, .18, .14], "4E8A3E", "m23_musgo", 9), q.torno([(.12, 0), (.09, .18), (.01, .36)], (x * 1.12, -2.72, .44), "F0E0B0", "m22_dente", 8, giro(2.5, "x"))) for x in (-.46, 0, .46)]
    # ---- objetos do corpo gigante
    q = n("rede"); a = np.linspace(-1, 1, 15); grade("rede", lambda u, v: ((v * 2 - 1) * 1.35, .62 * (v * 2 - 1) ** 2 + .16 * (2 * u - 1) ** 2, (u - .5) * -1.0 * (1 - .55 * (2 * v - 1) ** 4)), 8, 22, "F2C14E", "m16_pano"); grade("rede", lambda u, v: ((v * 2 - 1) * 1.35, .62 * (v * 2 - 1) ** 2 + .16 * (2 * u - 1) ** 2 - .03, (u - .5) * 1.0 * (1 - .55 * (2 * v - 1) ** 4)), 8, 22, "E8694A", "m16_pano"); [q.tubo([(s * 1.3, .58, 0), (s * 1.9, 1.05, 0), (s * 2.3, 1.5, 0)], .035, "E8D2A0", "m16_pano", 6) for s in (1, -1)]
    q = n("copo"); q.torno([(.075, 0), (.10, .24), (.09, .24), (.07, .03), (.01, .03)], (0, 0, 0), "BFE4F4", "m16_vidro", 18); q.torno([(.068, .02), (.088, .20), (.01, .205)], (0, 0, 0), "F28A3A", "m16_geleia", 16); q.tubo([(.02, .05, 0), (.05, .34, 0), (.11, .40, 0)], .012, "E2453A", "m16_plastico", 7); q.torno([(.055, 0), (.055, .015), (.01, .016)], (-.085, .23, 0), "F2C14E", "m16_comida", 12, giro(pi / 2, "x"))
    q = n("marmita"); q.caixa((0, .09, 0), (.52, .18, .38), "4FB3BF", "m16_plastico", .05); q.caixa((0, .165, 0), (.45, .05, .31), "FFF6E8", "m16_comida", .02); q.bola((-.12, .22, .02), .085, "8A4A2E", "m16_comida", 10, (1.2, .7, 1)); [q.bola((.12 + .05 * (i % 2), .20, -.08 + i * .05), .035, "5FAE4A", "m16_comida", 7) for i in range(4)]
    q = n("sanduiche"); q.caixa((0, 0, 0), (.34, .07, .26), "E8B870", "m16_biscoito", .03); q.caixa((0, .045, 0), (.38, .03, .30), "5FAE4A", "m16_folha", .012); q.caixa((0, .07, 0), (.33, .03, .25), "E2553F", "m16_comida", .012); q.caixa((0, .12, 0), (.34, .08, .26), "E8B870", "m16_biscoito", .035)
    q = n("toalha"); [q.caixa(((i - 3.5) * .5, .02, (j - 2.5) * .5), (.5, .03, .5), ("E2553F", "FFF8E8")[(i + j) % 2], "m16_pano", .008) for i in range(8) for j in range(6)]
    q = n("rocha"); pedra("rocha", 0, 0, 0, 1.0, "9A948C", 5); q = n("rocha_g"); pedra("rocha_g", 0, 0, 0, 1.0, "9AA494", 77, (1.1, .95, .9)); q = n("lasca"); pedra("lasca", 0, 0, 0, .5, "B8A080", 9)
    q = n("folhinha"); q.bola((0, 0, 0), .5, "7CC45A", "m16_folha", 7, (1, .16, .55)); q = n("polen"); q.bola((0, 0, 0), .5, "FFE070", "m23_brilha", 9); [q.bola((.42 * math.cos(b), .42 * math.sin(b) * math.cos(b), .42 * math.sin(b)), .15, "FFF2A8", "m23_brilha", 6) for b in np.arange(6) * 1.05]
    q = n("gota"); q.bola((0, 0, 0), .5, "BFE8FF", "m16_vidrop", 9); q = n("arvore23"); arvorona(q, 0, 0, 10, sem=4); q = n("pinheiro"); pinheiro(q, 0, 0, 10); q = n("moita23"); moita(q, 0, 0, 1.4); q = n("samambaia"); samambaia(q, 0, 0, 1.4); q = n("cogumelo"); cogumelo(q, 0, 0, 1.0); q = n("tufo"); tufos(q, 14, (-.5, .5), (-.3, .3)); flores(q, 6, (-.5, .5), (-.3, .3))
    q = n("placa_nariz"); q.caixa((0, 0, 0), (1.0, .42, .06), "C98A4A", "m16_madeira", .04); q = n("cracha"); q.caixa((0, 0, 0), (.30, .20, .02), "FFF8E4", "m18_papel", .01); q.caixa((0, .07, .012), (.30, .06, .01), "E2553F", "m18_papel", .004); q = n("capacete"); q.torno([(.44, 0), (.47, .02), (.40, .05), (.39, .16), (.28, .32), (.01, .39)], (0, 0, 0), "F2C14E", "m16_plastico", 26); q.caixa((0, .20, 0), (.09, .40, .70), "FFF1DC", "m16_plastico", .04)
    q = n("banheiro"); q.caixa((0, 2.4, 0), (3.6, 4.8, 3.6), "4FB3BF", "m16_plastico", .18); q.caixa((0, 2.2, 1.82), (2.2, 3.9, .14), "FFF1DC", "m16_plastico", .06); q.torno([(.34, 0), (.34, .1), (.01, .11)], (0, 3.3, 1.88), "3A3040", "m16_borracha", 20, giro(pi / 2, "x")); q.caixa((0, 5.0, 0), (4.0, .5, 4.0), "E8694A", "m16_plastico", .16); q.bola((.8, 2.1, 1.95), .13, "F2C84A", "m16_metal", 10); q.caixa((0, 5.75, 1.0), (2.9, 1.1, .2), "FFF1DC", "m16_madeira", .06)
    q = n("trilho"); q.caixa((0, 0, 0), (3.2, .22, 2.2), "C98A4A", "m16_madeira", .06); [q.tubo([(s * 1.5, 0, z), (s * 1.5, 1.0, z)], .05, "FFF1DC", "m16_madeira", 6) for s in (1, -1) for z in (-1, 1)]; [q.tubo([(-1.5, .95, z), (1.5, .95, z)], .045, "FFF1DC", "m16_madeira", 6) for z in (-1,)]


if __name__ == "__main__" and "kit23.py" in " ".join(sys.argv):
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); MAPA["letreiros"].clear(); {"vale": vale, "floresta": floresta, "muralha": muralha, "ceu": ceu, "soltas": soltas}[q](); [k.append("S_23_" + q) for k in MAPA["letreiros"] if len(k) == 7]; exporta(q + "23"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + f"/{q}23_mapa.json", "w"))
