"""Cenarios das aberturas: cidade grande e colorida (dia comum ou dia de festa) e sala de jantar de familia.

Medidas em metros. Avenida ao longo de +Y, faixa de |x| < 4, calcadas ate 6.4, casas de frente para ela; mais quatro fileiras de quarteiroes para
as vistas aereas. O morro (criaturas.Montanha) fica no fim da avenida, em y = 84."""
import math
import random

import bpy

from . import pecas
from .pecas import mat

PAREDES = ("FF8FA3", "FFC55C", "6FD0C4", "8CB8FF", "FFA36B", "B79BF2", "9BDB82", "FF7F6B", "FFE08A", "7FD8F0")
TELHADOS = ("C8452F", "3E6FB0", "8A4FA8", "2F8F80", "D9702E")
PORTAS = ("2E5FA3", "C23B4E", "2F8F6B", "7A3FA0", "E08A2B")


def casa(k, loc, giro, larg, fundo, andares, i, perto=True):
    """Casa olhando para -Y local. perto=False: so volume, telhado e janelas, para o fundo."""
    g, r = k.dentro(k.grupo(loc, giro)), random.Random(i * 7 + 1)
    h, ch = .5 + 2.7 * andares, .05 if perto else 0
    par, br = mat("liso", PAREDES[i % len(PAREDES)], .85, .25), mat("liso", "FFF7E8", .5)
    tel, por = mat("canelado" if perto else "liso", TELHADOS[(i * 3 + i // 5) % len(TELHADOS)], .7), mat("liso", PORTAS[(i * 2) % len(PORTAS)], .4)
    vid = mat("liso", "3E7FA0", .12)
    g.caixa((0, fundo / 2, h / 2), (larg, fundo, h), par, ch)
    est = i % 3
    if est < 2:                                                      # duas aguas, de frente ou de lado
        a = larg / 2 + .35 if est == 0 else fundo / 2 + .35
        alt = 1.5 + .5 * (i % 2)
        c, ang = math.hypot(a, alt), math.degrees(math.atan2(alt, a))
        for s in (-1, 1):
            if est == 0:
                g.caixa((s * a / 2, fundo / 2, h + alt / 2 + .05), (c, fundo + .6, .16), tel, ch, (0, s * ang, 0))
            else:
                g.caixa((0, fundo / 2 + s * a / 2, h + alt / 2 + .05), (larg + .6, c, .16), tel, ch, (-s * ang, 0, 0))
        q = g.dentro(g.grupo((0, 0 if est == 0 else fundo / 2, h), 0 if est == 0 else 90))
        L = larg if est == 0 else fundo
        for y in ((.06, fundo - .06) if est == 0 else (-larg / 2 + .06, larg / 2 - .06)):
            q.folha([[(-L / 2, y, 0), (L / 2, y, 0)], [(-.02, y, alt * L / (2 * a)), (.02, y, alt * L / (2 * a))]], par, .10)
    else:                                                            # platibanda com bolas
        g.caixa((0, fundo / 2, h + .12), (larg + .4, fundo + .4, .28), br, ch)
        g.caixa((0, -.02, h + .55), (larg * .55, .25, .7), par, ch)
        for s in (-1, 0, 1):
            g.bola((s * larg * .24, -.02, h + (1.05 if s == 0 else .95)), .16, br, 0, 0, 2)
    n = max(2, round(larg / 1.7))
    for a in range(andares):
        for j in range(n):
            x = -larg / 2 + larg * (j + .5) / n
            if a == 0 and j == i % n:
                continue
            z = 1.6 + 2.7 * a
            if perto:
                fl = (mat("liso", "8A4B32", .7), mat("folha", "4F9A3F", .7), mat("liso", "FF4F6D", .5), mat("liso", "FFD23F", .5)) if (i + j + a) % 2 else None
                g.janela((x, -.02, z), .85, 1.15, br, vid, mat("tecido", ("FFE9C9", "FFC2CF", "CDEFFF")[(i + j) % 3], .9), fl)
                for s in (-1, 1):
                    g.caixa((x + s * .66, -.05, z), (.30, .07, 1.2), por, .015)
            else:
                g.caixa((x, -.03, z), (1.0, .10, 1.3), br, 0)
                g.caixa((x, -.07, z), (.8, .06, 1.08), vid, 0)
    x = -larg / 2 + larg * (i % n + .5) / n
    g.caixa((x, -.04, 1.15), (1.25, .16, 2.4), br, ch)
    g.caixa((x, -.10, 1.10), (1.0, .10, 2.15), por, .02 if perto else 0)
    if perto:
        g.bola((x + .36, -.19, 1.08), .05, mat("metal", "FFD36B", .25), 0, 0, 2)
        g.caixa((x, -.45, .08), (1.5, .8, .16), mat("reboco", "E9D9C2", .8), .03)
        if i % 2 == 0:
            g.toldo((x, -.12, 2.75), 1.9, .95, mat("listras", PORTAS[(i * 2) % len(PORTAS)], .75, 1, "FFF7E8"), .34)
        for s in (-1, 1):
            g.cilindro((x + s * .85, -.42, .30), .17, .42, mat("reboco", "D8744A", .8), .22)
            g.bola((x + s * .85, -.42, .68), .30, mat("folha", ("4F9A3F", "78BE4B")[r.randrange(2)], .7), .2, i + s, 3)
        if i % 4 == 1:
            g.caixa((larg * .28, fundo * .4, h + 1.6), (.5, .5, 1.6), mat("tijolo", "B5533B", .9), .03)


def arvorinha(k, x, y, e, i):
    g = k.dentro(k.grupo((x, y, 0), i * 40, e))
    g.cilindro((0, 0, .7), .13, 1.5, mat("madeira", "7A5236", .8), .09, 0, lados=10)
    c = ("4FA043", "7CC24F", "FF9EBB", "FFC24A")[i % 4 if i % 3 == 0 else i % 2]
    for a, b, z, r in ((0, 0, 2.1, .85), (.45, .1, 1.75, .55), (-.4, -.2, 1.8, .6), (.05, .1, 2.75, .55)):
        g.bola((a, b, z), r, mat("folha", c, .7), .16, i, 3)


def bandeirinhas(k, a, b, i, n=17):
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - 3.4 * t * (1 - t)) for t in (j / n for j in range(n + 1))]
    k.tubo(pts, .015, mat("tecido", "FFF7E8", .8), lados=2)
    for j, (p, q) in enumerate(zip(pts, pts[1:])):
        m = [(p[c] + q[c]) / 2 for c in range(3)]
        d = .19
        k.folha([[(m[0] - d, m[1], m[2]), (m[0] + d, m[1], m[2])], [(m[0] - .01, m[1], m[2] - .42), (m[0] + .01, m[1], m[2] - .42)]],
                mat("tecido", ("FF4F6D", "FFD23F", "33B8A6", "4E86F0", "FF8A3C")[(i + j) % 5], .85), .01)


def alto_falante(k, x, y, giro):
    g = k.dentro(k.grupo((x, y, 0), giro))
    g.cilindro((0, 0, 1.6), .06, 3.2, mat("liso", "F5F0E6", .4))
    for s in (-1, 1):
        q = g.dentro(g.grupo((0, 0, 3.1), s * 38))
        q.cilindro((0, -.30, 0), .10, .55, mat("liso", "FF4F6D" if s > 0 else "FFD23F", .35), .42, .01, (90, 0, 0))
        q.cilindro((0, -.55, 0), .36, .03, mat("liso", "3A2030", .6), None, 0, (90, 0, 0))
    g.cilindro((0, 0, .1), .26, .2, mat("liso", "4E86F0", .5))


def barraca(k, x, y, giro, i):
    g = k.dentro(k.grupo((x, y, 0), giro))
    c = ("FF4F6D", "33B8A6", "FF8A3C", "4E86F0")[i % 4]
    ma = mat("madeira", "C98A4B", .6)
    g.caixa((0, 0, .5), (2.3, .9, 1.0), mat("liso", c, .6), .04)
    g.caixa((0, 0, 1.04), (2.5, 1.1, .08), ma, .02)
    for a in (-1.1, 1.1):
        g.caixa((a, .3, 1.5), (.09, .09, 3.0), ma, .015)
    g.toldo((0, .75, 3.0), 2.7, 1.7, mat("listras", c, .75, 1, "FFF7E8"), .55)
    r = random.Random(i)
    for j in range(12):
        g.bola((-1 + .18 * j, r.uniform(-.25, .25), 1.17), .10, mat("liso", r.choice(("FFD23F", "FF6B4A", "8AC94B", "FF9EBB")), .45), .05, j, 2)


def cidade(hora):
    k = pecas.Kit("CIDADE")
    festa = hora == "festa"
    k.caixa((0, 40, -.30), (420, 420, .30), mat("folha", "7CC45A", .9, .10), 0)
    cal, gui, asf = mat("laje", "F2DDC2", .85, .8), mat("reboco", "FFF3DF", .8), mat("asfalto", "9C8FA8", .9, .8)
    k.caixa((0, 14, -.10), (8, 84, .20), asf, 0)
    for s in (-1, 1):
        k.caixa((s * 5.3, 14, -.02), (2.4, 84, .32), cal, 0)
        k.caixa((s * 4.05, 14, 0), (.22, 84, .34), gui, .03)
    if festa:
        c = [mat("liso", h, .55) for h in ("FF7F9C", "FFD35C", "5CCFC0", "7FA8FF")]
        for i in range(8):
            for j in range(22):
                k.caixa((-3.5 + i, -11.5 + j, .005), (.97, .97, .03), c[(i + 2 * j + (j // 2)) % 4], .012, seg=1)
    else:
        for j in range(22):
            k.caixa((0, -26 + j * 3.6, .004), (.16, 1.7, .012), mat("liso", "FFF3DF", .8), 0)
        for y in (-6.5, 12, 30):
            for i in range(8):
                k.caixa((-3.4 + .97 * i, y, .005), (.52, 2.2, .014), mat("liso", "FFF7E8", .8), 0)
    i = 0
    r = random.Random(4)
    for s in (-1, 1):
        y = -26
        while y < 50:
            w = r.uniform(5.2, 7.4)
            casa(k, (s * 6.5, y + w / 2, .14), -90 * s, w - .25, 7, 1 + (i * 5 + (s > 0)) % 3 if y > -4 else 1 + i % 2, i * 3 + (s > 0), y > -20 and y < 34)
            y, i = y + w, i + 1
    for f, x in enumerate((-46, -31, -20, 20, 31, 46)):              # quarteiroes de tras, para as vistas do alto
        y = -24
        while y < 46:
            w = r.uniform(5.5, 8)
            casa(k, (x, y + w / 2, 0), -90 if x > 0 else 90, w - .6, 6, 1 + r.randrange(3), i, False)
            y, i = y + w + (3.5 if r.random() < .25 else 0), i + 1
    for x in (-38.5, -16.3, 16.3, 38.5):
        k.caixa((x, 10, -.08), (4.2 if abs(x) > 20 else 2.6, 76, .2), asf, 0)
    for j in range(12):
        for s in (-1, 1):
            if festa and -8 < -20 + 5.6 * j < 8:
                continue
            arvorinha(k, s * 5.0, -20 + 5.6 * j, .95 + .1 * (j % 3), j * 2 + (s > 0))
    for j in range(80):
        a, d = r.uniform(0, 6.28), r.uniform(56, 120)
        x, y = d * math.cos(a), 10 + d * math.sin(a)
        if y > 50 and abs(x) < 52:
            continue
        arvorinha(k, x, y, r.uniform(1.6, 2.6), j)
    for x, y, a, b, c, h in ((-120, 150, 70, 50, 34, "86CB6A"), (115, 160, 80, 50, 28, "76BE66"), (-10, 215, 120, 50, 30, "9AD488"), (-150, 40, 50, 80, 24, "76BE66"), (150, 50, 50, 80, 26, "86CB6A"), (0, -130, 160, 50, 22, "86CB6A")):
        k.bola((x, y, -4), (a, b, c), mat("folha", h, .9, .06), .06, int(x + y), 4)
    for j in range(6):
        for s in (-1, 1):
            if not festa or abs(-15 + 10 * j) > 6:
                k.poste((s * 4.45, -15 + 10 * j, .14), 3.1, 0, .6)
    if festa:
        for j in range(8):
            bandeirinhas(k, (-6.6, -12 + 3.8 * j, 5.6 + .3 * (j % 2)), (6.6, -10.5 + 3.8 * j, 5.8 - .3 * (j % 2)), j)
        for x, y, g, n in ((-5.2, 3.0, 90, 0), (5.2, 4.5, -90, 1), (-5.2, 8.5, 90, 2), (5.2, 10, -90, 3), (-5.2, -6.5, 90, 3)):
            barraca(k, x, y, g, n)
        for x, y, g in ((-4.6, .2, 60), (4.6, .6, -60), (-4.6, 12.5, 60), (4.6, 13.5, -60)):
            alto_falante(k, x, y, g)
        k.luz('SUN', 3.6, "FFC08A", (-9, -9, 9), (0, 0, 0), angle=.02)
        pecas.ceu([(0, "FFC7A0"), (.12, "FFA3B0"), (.4, "B78CE8"), (1, "5C6FD8")], "FFE3D0", .95, 1.0)
        aj = dict(exposicao=-.32, rebate="FFB9A8", ambiente=.62)
    else:
        for x, y, z, c, e in ((-26, 44, 30, ("FF4F6D", "FFF3DF"), 1), (30, 30, 36, ("33B8A6", "FFD23F"), .9), (-52, 70, 42, ("4E86F0", "FFD23F"), 1.1)):       # baloes
            g = k.dentro(k.grupo((x, y, z), 20, e))
            for j in range(12):
                a = j * math.pi / 6
                g.bola((.55 * math.cos(a), .55 * math.sin(a), 0), (2.35, 2.35, 3.2), mat("liso", c[j % 2], .6), 0, 0, 3)
            g.caixa((0, 0, -5), (1.0, 1.0, .8), mat("madeira", "A5683C", .7), .06)
            for a in (-.45, .45):
                g.tubo([(a, 0, -4.6), (a * 2.6, 0, -2.4)], .03, mat("liso", "5A3A2C", .6), lados=2)
        k.luz('SUN', 3.7, "FFF0D2", (-8, -7, 12), (0, 0, 0), angle=.015)
        pecas.ceu([(0, "D9F3FF"), (.14, "A6DEFF"), (.45, "5FB4F5"), (1, "2F7FDB")], "FFFFFF", 1.0, 1.0)
        aj = dict(exposicao=-.32, rebate="FFE0BE", ambiente=.55)
    aj.update(longe=600, sombra=90, aberto=True, acab=dict(brilho=.06, limiar=1.6, vinheta=.16, sat=1.2))
    return aj, {o.name: o for o in k.col.objects if o.type == 'LIGHT'}, None


# ---- sala de jantar ------------------------------------------------------------------------------------

def cadeira(k, x=0, y=0, giro=0):
    g, m = k.dentro(k.grupo((x, y, 0), giro)), mat("madeira", "8F5530", .45)
    g.caixa((0, 0, .335), (.62, .56, .05), m, .015)
    g.caixa((0, -.02, .366), (.56, .50, .03), mat("tecido", "D8574A", .9), .012)
    for a in (-.27, .27):
        for b in (-.24, .24):
            g.caixa((a, b, .16), (.05, .05, .32), m, .01)
        g.caixa((a, .30, .78), (.055, .05, .95), m, .012)
    for z in (.70, .90, 1.14):
        g.caixa((0, .305, z), (.52, .03, .10), m, .012)


def jantar(hora):
    """Mesa de 2,3 x 1,3 m no centro; Leo senta em -Y (de costas para a camera do corredor), pai na ponta +X, mae em +Y."""
    k = pecas.Kit("JANTAR")
    par, cr, mad = mat("listras", "F6C98A", .85, 2, "F2BB74"), mat("liso", "FFF3DF", .5), mat("madeira", "8F5530", .45)
    k.caixa((0, 0, -.05), (7.2, 6.4, .10), mat("tabua", "B5713F", .38, 1, "4A2A17"), 0)
    k.caixa((0, 0, .006), (4.2, 3.2, .012), mat("tecido", "2F7F86", .95), .004)
    k.caixa((0, 0, .010), (3.9, 2.9, .012), mat("tecido", "EFC26A", .95), .004)
    k.caixa((0, 0, .014), (3.6, 2.6, .012), mat("tecido", "B8413A", .95), .004)
    k.caixa((0, 0, 2.98), (7.2, 6.4, .08), mat("reboco", "FFF0DA", .9), 0)
    for c, d in (((0, 2.75, 1.47), (7.2, .14, 2.94)), ((0, -2.95, 1.47), (7.2, .14, 2.94)), ((-3.2, 0, 1.47), (.14, 6.4, 2.94)), ((3.2, 0, 1.47), (.14, 6.4, 2.94))):
        k.caixa(c, d, par, 0)
    for y, s in ((2.66, 1), (-2.86, -1)):
        k.caixa((0, y, .45), (6.3, .05, .90), cr, .01)
        k.caixa((0, y - s * .03, .92), (6.3, .08, .07), mad, .015)
    for x in (-3.11, 3.11):
        k.caixa((x, 0, .45), (.05, 5.6, .90), cr, .01)
        k.caixa((x, 0, .92), (.08, 5.6, .07), mad, .015)
    # parede da mae: janela com a noite azul, quadros, aparador com flores
    k.janela((-1.75, 2.66, 1.75), 1.1, 1.2, cr, mat("luz", "2B4C9A", forca=.8), mat("tecido", "D8574A", .9))
    for x, z, w, h, c in ((.75, 1.95, .56, .66, "4E9A8C"), (1.55, 1.70, .44, .44, "E88A4A"), (1.50, 2.28, .40, .32, "7A5FB5"), (2.25, 1.98, .50, .60, "D8574A")):
        k.quadro((x, 2.65, z), w, h, mad, mat("reboco", c, .7, 2, "FFE3AE"))
    k.caixa((1.5, 2.42, .42), (1.9, .44, .84), mat("madeira", "7A4628", .45), .02)
    k.cilindro((.95, 2.40, .98), .09, .26, mat("liso", "3F8FB0", .3), .12)
    for j in range(9):
        k.bola((.95 + .13 * math.cos(j * 2.4), 2.40 + .09 * math.sin(j * 2.4), 1.20 + .03 * (j % 4)), .075, mat("folha" if j % 3 == 0 else "liso", ("4F9A3F", "FF6B81", "FFD23F")[j % 3], .6), .2, j, 2)
    k.cilindro((2.05, 2.40, 1.02), .035, .34, mat("metal", "D9A648", .3))
    k.cilindro((2.05, 2.40, 1.28), .20, .26, mat("luz", "FFD49A", forca=1.4), .12)
    # mesa
    for a in (-1.0, 1.0):
        for b in (-.52, .52):
            k.caixa((a, b, .35), (.09, .09, .70), mad, .015)
    k.caixa((0, 0, .715), (2.3, 1.3, .05), mad, .015)
    xa = [mat("tecido", c, .9) for c in ("D8442F", "FFF6E4")]
    n, m, q = 18, 10, 2.36 / 18
    for i in range(n):                                               # toalha xadrez: tampo e barra pendurada
        for j in range(m):
            k.caixa((-1.18 + q * (i + .5), -.655 + .131 * (j + .5), .745), (q, .131, .012), xa[(i + j) % 2], 0)
    for i in range(n):
        for l in range(2):
            for s in (-1, 1):
                o = .012 * math.sin(i * 1.3)
                k.caixa((-1.18 + q * (i + .5), s * (.662 + o), .751 - .131 * (l + .5)), (q, .010, .131), xa[(i + l + (s > 0)) % 2], 0)
    for j in range(m):
        for l in range(2):
            for s in (-1, 1):
                k.caixa((s * 1.186, -.655 + .131 * (j + .5), .751 - .131 * (l + .5)), (.010, .131, .131), xa[(j + l + (s > 0)) % 2], 0)
    lou, az = mat("liso", "FFFDF6", .2), mat("liso", "4E86C8", .3)
    for x, y in ((0, -.44), (0, .44), (.92, 0), (-.92, 0)):
        k.cilindro((x, y, .760), .150, .018, az, .160)
        k.cilindro((x, y, .772), .135, .016, lou, .145)
        for j in range(7):
            k.bola((x - .04 + .03 * (j % 3), y - .03 + .035 * (j // 3), .795), .026, mat("liso", ("D8442F", "F0C14B", "6DAA48")[j % 3], .5), .15, j, 2)
        k.bola((x + .05, y + .01, .80), (.05, .04, .028), mat("liso", "A8592E", .5), .1, 3, 3)
    for x, y in ((.27, -.36), (-.28, .38), (.86, .30), (-.86, -.30)):
        k.cilindro((x, y, .82), .040, .14, mat("liso", "F39A2E", .15), .046)
    k.cilindro((0, 0, .79), .20, .08, mat("liso", "D9763A", .4), .24)                  # travessa com frango
    k.bola((0, 0, .90), (.17, .13, .10), mat("liso", "C9742E", .35), .12, 2, 4)
    for s in (-1, 1):
        k.bola((s * .13, -.05, .90), (.05, .08, .045), mat("liso", "B8621F", .35), .1, s + 3, 3)
    for j in range(8):
        k.bola((.20 * math.cos(j * .785), .17 * math.sin(j * .785), .84), .045, mat("liso" if j % 2 else "folha", "F0C14B" if j % 2 else "5CA046", .5), .15, j, 2)
    k.cilindro((-.52, .12, .86), .065, .22, mat("liso", "F39A2E", .1), .085)
    k.cilindro((.50, .15, .80), .11, .09, mat("liso", "FFFDF6", .2), .14)
    for j in range(7):
        k.bola((.50 + .06 * math.cos(j * 2.4), .15 + .06 * math.sin(j * 2.4), .855), .045, mat("folha", "6DB04A", .6), .2, j, 2)
    for x, y, g in ((0, .98, 0), (1.50, 0, -90), (-1.50, 0, 90)):
        cadeira(k, x, y, g)
    # lustre
    k.cilindro((0, 0, 2.62), .012, .66, mat("metal", "8A6A3A", .4))
    k.cilindro((0, 0, 2.14), .36, .30, mat("luz", "FFD9A0", forca=1.1), .16, 0)
    L = k.luz('POINT', 95, "FFCB8A", (0, 0, 1.93), shadow_soft_size=.16, use_shadow=True)
    L.name = "lustre"
    a = k.luz('AREA', 46, "FFD9B0", (-1.6, -2.3, 2.6), (0, .2, .9), shape='DISK', size=1.4)
    b = k.luz('AREA', 34, "FFC890", (2.2, 2.1, 2.5), (0, 0, .8), shape='DISK', size=1.0)
    c = k.luz('AREA', 1.6, "6F9BFF", (.9, .5, .10), (0, -.2, .5), shape='DISK', size=.5)
    a.name, b.name, c.name = "geral", "fundo", "embaixo"
    pecas.ceu([(0, "24305A"), (1, "24305A")], forca=.5)
    return dict(exposicao=.05, acab=dict(brilho=.09, limiar=1.4, vinheta=.26, sat=1.16)), {o.name: o for o in (L, a, b, c)}, None
