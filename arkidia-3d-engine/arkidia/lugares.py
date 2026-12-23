"""Cenarios modulares da biblioteca: escola, escola de magia, hospital, floresta e praca. Mesmas pecas e escala de metropole.py.

Medidas em metros, frente = -Y, assentos com tampo a .385 (acoes.sentar). A variacao (luz, objetos, cores) vem do nome da hora: dia, tarde ou noite,
e de "variacao" no roteiro, que muda a semente dos objetos soltos."""
import math
import random

from . import pecas
from .metropole import AR, _dia, _luzes, arv, cad, dia_fora, noite_fora, planta, predio, quarteiroes
from .pecas import mat

VARIACAO = 0
CORES = ("E2572B", "2F9C6A", "3A6FC0", "F2C22E", "7A3FA0", "35A0B0", "D94F7A")


def _sorte(n):
    return random.Random(n * 101 + VARIACAO)


def _ceu(k, hora, alvo=(-8, -7, 12)):
    """Luz de fora por hora do dia. Devolve os ajustes da imagem."""
    if hora == "noite":
        pecas.ceu([(0, "35548C"), (.16, "1B3468"), (.45, "0D1C44"), (1, "070F2A")], None, .6)
        k.luz('SUN', .9, "9DB9FF", (6, -5, 11), (0, 0, 0), angle=.03)
        return dict(AR, exposicao=.75, rebate="5A78B8", ambiente=.55, acab=dict(brilho=.12, limiar=1.4, vinheta=.28, sat=1.14))
    if hora == "tarde":
        k.luz('SUN', 3.4, "FFC98E", (-11, -8, 7), (0, 0, 0), angle=.02)
        pecas.ceu([(0, "FFDDB0"), (.16, "FFC08A"), (.45, "C99AC0"), (1, "5F7FC0")], "FFE9D8", 1.0, 1.0)
        return dict(AR, exposicao=-.22, rebate="FFD0A8", ambiente=.55)
    _dia(k, alvo)
    return dict(AR, exposicao=-.30, rebate="F4E2C8", ambiente=.55)


def _sala(k, x0, x1, y0, y1, h, parede, piso, teto, frente=True):
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k.caixa((cx, cy, -.05), (w + .2, d + .2, .10), piso, 0)
    k.caixa((cx, cy, h + .05), (w + .2, d + .2, .10), teto, 0)
    for s in (x0 - .06, x1 + .06):
        k.caixa((s, cy, h / 2), (.12, d + .2, h), parede, 0)
    if frente:
        k.caixa((cx, y0 - .06, h / 2), (w + .2, .12, h), parede, 0)


def _carteira(k, x, y, i):
    """Aluno olha para +Y (quadro): cadeira em y - .55."""
    g, pr = k.dentro(k.grupo((x, y, 0))), mat("liso", "3A4250", .4)
    g.caixa((0, 0, .72), (.70, .48, .04), mat("madeira", "D8AE74", .45), .012)
    g.caixa((0, .02, .60), (.60, .38, .10), pr, .01)
    for a in (-.31, .31):
        for b in (-.20, .20):
            g.cilindro((a, b, .35), .016, .70, pr, lados=8)
    r = _sorte(i + 7)
    if r.random() < .75:
        g.caixa((-.14, .02, .752), (.24, .30, .022), mat("liso", r.choice(CORES), .5), .004, (0, 0, r.uniform(-14, 14)))
    if r.random() < .5:
        g.cilindro((.24, .10, .775), .035, .07, mat("liso", r.choice(CORES), .4))
    cad(k, x, y - .62, 180, "3D7FB5")


def escola(hora):
    """Sala de aula 9 x 9.4: quadro em y = 4.9 e frente livre ate y = 2.3; carteiras em CARTEIRAS (aluno de frente para o quadro); porta em (-4.5, 3); janelas em x = 4.5."""
    k = pecas.Kit("ESCOLA")
    par, az, br, pr = mat("liso", "F0E6CF", .85), mat("liso", "4F93B8", .6), mat("liso", "F6F4EE", .4), mat("liso", "2A2F38", .4)
    _sala(k, -4.5, 4.5, -4.4, 5.0, 3.3, par, mat("laje", "D9CDB8", .35, 1.6), mat("liso", "F4F2EC", .9))
    k.caixa((0, 5.06, 1.65), (9.2, .12, 3.3), par, 0)
    for s in (-1, 1):
        k.caixa((s * 4.47, .3, .55), (.05, 9.4, 1.1), az, 0)
    for y in (4.97, -4.37):
        k.caixa((0, y, .55), (9, .05, 1.1), az, 0)
    k.caixa((0, 4.93, 1.85), (4.6, .07, 1.5), mat("madeira", "A8713F", .5), .02)                    # quadro verde
    k.caixa((0, 4.88, 1.85), (4.4, .04, 1.32), mat("reboco", "2F6B54", .9), 0)
    k.texto("PROVA HOJE" if VARIACAO % 2 == 0 else "BOM DIA, 3º B", (-.5, 4.85, 2.12), .34, mat("liso", "F4F1E6", .9))
    k.texto("2x + 7 = 21", (-.9, 4.85, 1.62), .24, mat("liso", "F2D98A", .9))
    k.caixa((0, 4.82, 1.12), (4.4, .12, .04), mat("madeira", "A8713F", .5), .01)
    k.cilindro((3.2, 4.92, 2.7), .24, .06, br, rot=(90, 0, 0)), k.caixa((3.2, 4.87, 2.76), (.02, .02, .15), pr, 0), k.caixa((3.26, 4.87, 2.70), (.13, .02, .02), pr, 0)
    k.caixa((2.7, 3.7, .74), (1.6, .75, .05), mat("madeira", "9A623A", .4), .015)                    # mesa do professor
    for s in (-1, 1):
        k.caixa((2.7 + s * .72, 3.7, .36), (.06, .66, .72), mat("madeira", "7A4A2C", .5), .01)
    k.caixa((2.7, 3.40, .45), (1.4, .04, .55), mat("madeira", "7A4A2C", .5), .01)
    for j in range(3):
        k.caixa((3.15, 3.75, .79 + .055 * j), (.30, .40, .05), mat("liso", CORES[j], .5), .006, (0, 0, 8 * j))
    k.bola((2.25, 3.65, .82), .055, mat("liso", "C8352B", .3), 0, 0, 3)
    cad(k, 2.7, 4.32, 0, "2A2F38")
    for i, (x, y) in enumerate(CARTEIRAS):
        _carteira(k, x, y, i)
    k.caixa((-4.42, 3.0, 1.08), (.08, .98, 2.16), mat("madeira", "7FA8B8", .5), .015)
    k.caixa((-4.37, 3.0, 1.55), (.02, .50, .55), mat("liso", "CFE6EC", .1), 0)
    k.bola((-4.33, 2.62, 1.02), .035, mat("metal", "D9B26A", .3), 0, 0, 2)
    r = _sorte(3)
    for j in range(6):                                                                           # trabalhos dos alunos
        g = k.dentro(k.grupo((-4.44, -3.4 + .95 * j, 1.95 + .07 * (j % 2)), 90))
        g.caixa((0, 0, 0), (.62, .015, .46), mat("liso", r.choice(CORES), .7), 0)
        g.caixa((0, -.012, 0), (.52, .01, .36), br, 0)
        g.bola((r.uniform(-.1, .1), -.02, r.uniform(-.05, .05)), (.10, .008, .10), mat("liso", r.choice(CORES), .7), 0, j, 2)
    for y in (-2.8, 0, 2.8):                                                                      # janelas grandes
        k.caixa((4.43, y, 1.95), (.05, 2.1, 1.45), mat("luz", "CFE8F8" if hora != "noite" else "27376A", forca=1.2 if hora != "noite" else .35), 0)
        for z in (1.2, 1.95, 2.70):
            k.caixa((4.39, y, z), (.07, 2.2, .07), br, .01)
        for b in (-1.08, -.36, .36, 1.08):
            k.caixa((4.39, y + b, 1.95), (.07, .06, 1.55), br, .01)
    k.caixa((-2.6, -4.12, .95), (2.6, .40, 1.9), mat("liso", "8FA8B4", .4), .02)                      # armarios no fundo
    for j in range(4):
        k.caixa((-3.57 + .65 * j, -3.91, .95), (.60, .02, 1.8), mat("liso", ("6F9AB0", "E0A33A")[j % 2], .4), .008)
    k.caixa((2.2, -4.15, .5), (2.8, .36, 1.0), mat("madeira", "B98A5A", .5), .02)
    for j in range(16):
        k.caixa((1.0 + .15 * j, -4.12, 1.0 + .13), (.10, .22, .20 + .06 * (j * 7 % 3)), mat("liso", CORES[(j * 3) % 7], .5), .004)
    planta(k, 4.0, 4.5, 1.2, 0, 2), planta(k, -4.1, -3.6, 1.3, 0, 5, "E2572B")
    for x in (-2.2, 2.2):
        for y in (-2.4, .6, 3.4):
            k.caixa((x, y, 3.27), (.32, 1.7, .05), mat("luz", "FFFFFF", forca=1.5), .01)
    n = hora == "noite"
    tom = "FFE9C8" if hora == "tarde" else "FFF6E8"
    L = [k.luz('AREA', 60 if n else 150, tom, (x, y, 3.2), (x, y, 0), shape='RECTANGLE', size=2.4, size_y=2.4) for x, y in ((-1.8, -2), (1.8, -2), (0, 1.8))]
    L += [k.luz('AREA', 60 if n else 170, "8FB0FF" if n else "FFD9A8" if hora == "tarde" else "EAF4FF", (4.2, 0, 2.2), (0, 0, .6), shape='RECTANGLE', size=7, size_y=1.6)]
    pecas.ceu([(0, "DDEEF8"), (1, "7FB8E8")], forca=.8)
    return dict(aberto=True, sombra=18, longe=80, ambiente=.40 if n else .68, rebate="FFEBD0", exposicao=.05 if n else -.18, acab=dict(brilho=.06, limiar=1.5, vinheta=.18, sat=1.13)), {o.name: o for o in L}, None


CARTEIRAS = [(x, y) for y in (.9, -.8, -2.5) for x in (-2.7, -.9, .9, 2.7)]


def _estante(k, x, y, giro, i, w=2.2, h=3.4):
    g, mad, r = k.dentro(k.grupo((x, y, 0), giro)), mat("madeira", "4A2C22", .5), _sorte(i + 40)
    g.caixa((0, 0, h / 2), (w, .42, h), mad, .02)
    n = int(h / .48)
    for j in range(n):
        z = .16 + j * (h - .2) / n
        g.caixa((0, -.19, z + .19), (w - .16, .06, .38), mat("liso", "20130F", .9), 0)
        px = -w / 2 + .12
        while px < w / 2 - .2:
            a, b = r.uniform(.05, .10), r.uniform(.22, .34)
            if r.random() < .9:
                g.caixa((px + a / 2, -.24, z + b / 2 + .01), (a * .92, .16, b), mat("liso", r.choice(("7A2A2A", "2F5A4A", "3A3A7A", "B0803A", "5A2F5F", "8A5A3A")), .6), .004)
            px += a + .005
        g.caixa((0, -.23, z - .01), (w - .10, .08, .03), mad, .006)


def magia(hora):
    """Salao de magia 10 x 12, pe-direito 6: circulo no chao em (0, 0), caldeirao em (-2.4, 2.2), pulpito em (0, 4.4), bancadas em x = +-3.4 (bancos em BANCOS_MAGIA), vitral em y = 6."""
    k = pecas.Kit("MAGIA")
    noite = hora == "noite"
    ped, mad, ou = mat("tijolo", "6E6A86", .9, 1, "4A4662"), mat("madeira", "5A3626", .5), mat("metal", "D9A84A", .3)
    k.caixa((0, 0, -.05), (10.2, 12.2, .10), mat("laje", "5A5670", .5, 1.1), 0)
    for s in (-1, 1):
        k.caixa((s * 5.06, 0, 3), (.12, 12.2, 6), ped, 0)
        k.caixa((0, s * 6.06, 3), (10.2, .12, 6), ped, 0)
    k.caixa((0, 0, 6.05), (10.2, 12.2, .10), mat("madeira", "3A241C", .7), 0)
    for y in (-4.5, -1.5, 1.5, 4.5):                                                                # colunas e arcos
        for s in (-1, 1):
            k.cilindro((s * 4.75, y, 2.3), .22, 4.6, mat("reboco", "8A86A4", .8), .20, .02, lados=16)
            k.cilindro((s * 4.75, y, .12), .32, .24, mat("reboco", "77738F", .8)), k.cilindro((s * 4.75, y, 4.55), .32, .20, mat("reboco", "77738F", .8))
        k.tubo([(4.75 * math.cos(a), y, 4.6 + 1.3 * math.sin(a)) for a in [math.pi * j / 14 for j in range(15)]], .13, mat("reboco", "77738F", .8), lados=8)
    for x, c in ((-2.4, "7A4FE0"), (0, "35C0D8"), (2.4, "7A4FE0")):                                    # vitrais
        k.caixa((x, 5.97, 3.1), (1.3, .05, 3.0), mat("luz", c, forca=1.1 if noite else 1.8), 0)
        k.cilindro((x, 5.97, 4.6), .65, .05, mat("luz", "F2C25A", forca=1.1 if noite else 1.8), rot=(90, 0, 0), ch=0)
        for z in (1.6, 2.35, 3.1, 3.85, 4.6):
            k.caixa((x, 5.93, z), (1.4, .06, .07), mat("liso", "2A2438", .5), 0)
        for a in (-.67, 0, .67):
            k.caixa((x + a, 5.93, 3.1), (.07, .06, 3.1), mat("liso", "2A2438", .5), 0)
    k.anel((0, 0, .012), 1.75, .035, mat("luz", "8FE8FF", forca=1.6)), k.anel((0, 0, .012), 1.35, .02, mat("luz", "8FE8FF", forca=1.6))
    for j in range(5):                                                                              # estrela do circulo
        a, b = (math.radians(90 + 144 * q) for q in (j, j + 1))
        x0, y0, x1, y1 = 1.35 * math.cos(a), 1.35 * math.sin(a), 1.35 * math.cos(b), 1.35 * math.sin(b)
        k.caixa(((x0 + x1) / 2, (y0 + y1) / 2, .006), (math.dist((x0, y0), (x1, y1)), .03, .012), mat("luz", "8FE8FF", forca=1.4), 0, (0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))))
    for s in (-1, 1):                                                                               # bancadas compridas
        k.caixa((s * 3.4, -2.2, .74), (.85, 4.4, .07), mad, .02)
        for y in (-4.1, -2.2, -.3):
            k.caixa((s * 3.4, y, .36), (.65, .10, .72), mat("madeira", "43281C", .6), .01)
        r = _sorte(60 + s)
        for j in range(9):
            y, c = -4.1 + .47 * j, r.choice(("35D0A0", "E05AC0", "F2A83A", "5AA8FF"))
            if j % 2:
                k.bola((s * 3.62, y, .86), .085, mat("liso", c, .1), 0, 0, 3), k.cilindro((s * 3.62, y, .97), .025, .12, mat("liso", "CFE8E4", .1), lados=10)
            else:
                k.caixa((s * 3.50, y, .80), (.30, .24, .05), mat("liso", r.choice(("7A2A2A", "3A3A7A", "2F5A4A")), .6), .008, (0, 0, r.uniform(-20, 20)))
    for x, y, g in BANCOS_MAGIA:
        k.cilindro((x, y, .36), .19, .05, mad), k.cilindro((x, y, .17), .05, .34, mat("madeira", "43281C", .6)), k.cilindro((x, y, .02), .16, .04, mad)
    k.cilindro((-2.4, 2.4, .50), .30, .55, mat("liso", "2A2B33", .4), .48, .04), k.anel((-2.4, 2.4, .78), .48, .05, mat("liso", "3A3B45", .3))   # caldeirao
    k.cilindro((-2.4, 2.4, .76), .44, .03, mat("luz", "5AF0A0", forca=1.6), ch=0)
    for j in range(5):
        a = j * 1.257
        k.bola((-2.4 + .26 * math.cos(a), 2.4 + .26 * math.sin(a), .80 + .03 * (j % 3)), .05 + .015 * (j % 3), mat("luz", "9AFFCF", forca=1.4), 0, j, 2)
        k.cilindro((-2.4 + .30 * math.cos(a), 2.4 + .30 * math.sin(a), .07), .05, .55, mat("madeira", "3A241A", .8), rot=(90, 0, j * 72), lados=8)
    k.caixa((0, 4.75, .10), (3.6, 1.7, .20), mat("reboco", "77738F", .8), .02)                          # estrado e pulpito
    k.caixa((0, 4.25, .72), (.70, .42, 1.04), mad, .03), k.caixa((0, 4.18, 1.27), (.86, .56, .06), mad, .02, (-14, 0, 0)), k.caixa((0, 4.15, 1.32), (.52, .36, .05), mat("liso", "F1E6C8", .7), .01, (-14, 0, 0))
    k.bola((0, 4.02, .82), .12, ou, 0, 0, 3)
    for x, y, g, i in ((-4.55, 3.6, 90, 1), (4.55, 3.2, -90, 2), (4.55, .55, -90, 3), (-3.3, 5.75, 0, 4), (3.6, 5.75, 0, 5)):
        _estante(k, x, y, g, i, 1.9 if abs(x) < 4 else 2.3)
    r = _sorte(9)
    for j in range(26):                                                                             # velas flutuantes
        x, y, z = r.uniform(-3.8, 3.8), r.uniform(-5, 5), r.uniform(3.2, 4.4)
        k.cilindro((x, y, z), .035, .22, mat("liso", "F6EBD0", .6), lados=10), k.bola((x, y, z + .16), (.028, .028, .055), mat("luz", "FFC870", forca=4), 0, 0, 2)
    for s in (-1, 1):                                                                               # estandartes
        for y in (-3.0, 0):
            g = k.dentro(k.grupo((s * 4.96, y, 3.4), -90 * s))
            g.caixa((0, 0, 0), (.95, .03, 1.7), mat("tecido", "5A2F8A" if y else "2F5F8A", .85), 0), g.caixa((0, -.02, .1), (.42, .02, .42), ou, 0, (0, 45, 0)), g.caixa((0, 0, .88), (1.1, .06, .06), ou, .01)
    L = [k.luz('AREA', 190, "FFC98A", (0, -2.4, 5.0), (0, -1.8, 0), shape='DISK', size=4), k.luz('AREA', 170, "FFC98A", (0, 2.4, 5.0), (0, 2.6, 0), shape='DISK', size=3.6),
         k.luz('POINT', 26, "5AF0A0", (-2.4, 2.4, 1.15), shadow_soft_size=.2, use_shadow=False), k.luz('POINT', 22, "8FE8FF", (0, 0, .35), shadow_soft_size=.5, use_shadow=False),
         k.luz('AREA', 90 if noite else 240, "9A8AFF", (0, 5.7, 3.4), (0, 0, .8), shape='RECTANGLE', size=6, size_y=3)]
    pecas.ceu([(0, "3A3460"), (1, "1A1838")], forca=.6)
    return dict(aberto=True, sombra=20, longe=80, ambiente=.46, rebate="C8A8E0", exposicao=.18 if noite else .05, acab=dict(brilho=.12, limiar=1.3, vinheta=.26, sat=1.16)), {o.name: o for o in L}, None


BANCOS_MAGIA = [(s * 2.55, y, 90 * s) for s in (-1, 1) for y in (-3.6, -2.2, -.8)]


def hospital(hora):
    """Recepcao e enfermaria 12 x 10: balcao em (0, 3.4), cadeiras de espera em ESPERA (x = +-5), leito em (-3.6, 1.6) com monitor, porta dupla em y = -4.9, corredor em (4.2, 4.9)."""
    k = pecas.Kit("HOSPITAL")
    par, vd, br, pr = mat("liso", "EEF3F2", .8), mat("liso", "4FA6A0", .5), mat("liso", "FAFBFB", .35), mat("liso", "3A4550", .4)
    _sala(k, -6, 6, -4.9, 5.0, 3.1, par, mat("laje", "DDE6E4", .22, 1.5), mat("liso", "F6F8F8", .9))
    k.caixa((0, 5.06, 1.55), (12.2, .12, 3.1), par, 0)
    for s in (-1, 1):
        k.caixa((s * 5.97, 0, 1.05), (.05, 9.9, .22), vd, 0), k.caixa((s * 5.97, 0, .09), (.05, 9.9, .18), pr, 0)
    k.caixa((0, 4.97, 1.05), (12, .05, .22), vd, 0)
    k.caixa((0, 3.5, .54), (3.4, .62, 1.08), br, .03), k.caixa((0, 3.18, .52), (3.2, .03, .30), vd, .01), k.caixa((0, 3.46, 1.10), (3.6, .80, .06), mat("liso", "5F6E78", .3), .015)     # recepcao
    k.caixa((-.6, 3.5, 1.33), (.52, .05, .36), pr, .015), k.caixa((-.6, 3.53, 1.33), (.47, .01, .31), mat("luz", "7FD0FF", forca=.8), 0), k.caixa((-.6, 3.52, 1.16), (.10, .08, .10), pr, .01)
    k.caixa((.9, 3.4, 1.15), (.34, .24, .04), mat("liso", "F2C22E", .5), .005), k.cilindro((1.35, 3.45, 1.18), .045, .12, mat("liso", "E2572B", .4), .05)
    k.caixa((0, 4.94, 2.35), (4.4, .06, .62), vd, .02), k.texto("RECEPÇÃO", (0, 4.90, 2.35), .40, mat("luz", "FFFFFF", forca=1.2))
    for w, h in ((.42, .13), (.13, .42)):                                                             # cruz
        k.caixa((-2.9, 4.93, 2.35), (w, .05, h), mat("luz", "E2443A", forca=1.2), 0)
    k.caixa((4.2, 4.96, 1.15), (1.9, .06, 2.3), mat("liso", "8FC4C0", .4), .01), k.caixa((4.2, 4.92, 1.15), (.03, .03, 2.3), pr, 0)
    for s in (-1, 1):
        k.caixa((4.2 + s * .45, 4.91, 1.60), (.32, .02, .55), mat("luz", "DFF4FF", forca=.7), 0)
    k.texto("EMERGÊNCIA", (4.2, 4.92, 2.52), .20, mat("liso", "C8352B", .5))
    for x, y, g in ESPERA:                                                                          # longarinas
        q = k.dentro(k.grupo((x, y, 0), g))
        q.caixa((0, -.02, .355), (.52, .50, .06), mat("liso", ("3D8FB5", "4FA6A0")[int(y * 3) % 2], .4), .02), q.caixa((0, .25, .68), (.50, .05, .46), mat("liso", ("3D8FB5", "4FA6A0")[int(y * 3) % 2], .4), .02, (-8, 0, 0))
        q.caixa((0, 0, .17), (.06, .40, .34), mat("metal", "AEB6BC", .3), .01)
    g = k.dentro(k.grupo((-3.6, 1.7, 0)))                                                            # leito, cabeceira em +y
    g.caixa((0, 0, .52), (.98, 2.1, .16), mat("tecido", "F4F8FA", .9), .05), g.caixa((0, 0, .38), (.94, 2.05, .10), mat("metal", "AEB6BC", .3), .02), g.caixa((0, -.35, .615), (1.02, 1.35, .05), mat("tecido", "8FC8D8", .9), .02)
    g.caixa((0, .78, .68), (.66, .40, .14), mat("tecido", "FFFFFF", .9), .06)
    for y in (-1.08, 1.08):
        g.caixa((0, y, .66), (1.0, .05, .62), br, .03)
    for a in (-.42, .42):
        for b in (-.9, .9):
            g.cilindro((a, b, .16), .025, .32, pr, lados=8), g.cilindro((a, b, .05), .05, .04, pr, rot=(0, 90, 0), lados=12)
    k.cilindro((-4.45, 2.6, .9), .02, 1.8, mat("metal", "AEB6BC", .3), lados=8), k.caixa((-4.45, 2.6, 1.78), (.34, .03, .03), mat("metal", "AEB6BC", .3), 0), k.caixa((-4.33, 2.6, 1.58), (.14, .05, .26), mat("liso", "CFE8F0", .1), .02), k.cilindro((-4.45, 2.6, .03), .20, .05, pr)
    k.caixa((-2.55, 2.75, .45), (.46, .42, .90), br, .02), k.caixa((-2.55, 2.75, 1.12), (.50, .16, .38), pr, .02), k.caixa((-2.55, 2.66, 1.12), (.44, .01, .32), mat("luz", "0E3A34", forca=1.0), 0)
    for j in range(9):
        k.caixa((-2.73 + .045 * j, 2.65, 1.12 + (.09 if j == 4 else -.06 if j == 5 else 0)), (.048, .006, .016), mat("luz", "5AF0A0", forca=2.2), 0)
    k.tubo([(-5.9, .3, 2.55), (-2.2, .3, 2.55), (-2.2, 4.9, 2.55)], .02, mat("metal", "AEB6BC", .3), lados=8)
    for j in range(12):                                                                            # cortina recolhida
        k.cilindro((-5.75 + .10 * j, .3 + .05 * (j % 2), 1.35), .07, 2.35, mat("tecido", "9AD0CC", .9), ch=0, lados=10)
    r = _sorte(5)
    for x, c in ((-1.6, "E2572B"), (5.93, "2F9C6A")):
        pass
    for j, y in enumerate((-3.0, -.6, 1.8)):                                                         # cartazes de saude
        for s in (-1, 1):
            q = k.dentro(k.grupo((s * 5.93, y, 1.95), -90 * s))
            q.caixa((0, 0, 0), (.80, .02, 1.0), mat("liso", CORES[(j + (s > 0) * 3 + VARIACAO) % 7], .6), 0), q.caixa((0, -.015, .12), (.60, .01, .50), br, 0), q.caixa((0, -.015, -.32), (.56, .01, .08), br, 0)
    for s in (-1, 1):
        k.caixa((s * .52, -4.86, 1.12), (1.0, .06, 2.24), mat("liso", "A9D2DC", .1), .01), k.caixa((s * .08, -4.81, 1.1), (.04, .05, .5), pr, .01)
        planta(k, s * 1.75, -4.4, 1.5, 0, 3 + s, ("E9E2D6", "4FA6A0")[s > 0])
    k.caixa((1.9, 4.75, .55), (.42, .42, 1.1), mat("liso", "7FB8E0", .3), .03), k.cilindro((1.9, 4.75, 1.32), .16, .42, mat("liso", "BFE4F8", .05), .14)      # bebedouro
    for x in (-3.8, 0, 3.8):
        for y in (-2.8, .4, 3.2):
            k.caixa((x, y, 3.07), (.60, 1.3, .05), mat("luz", "FFFFFF", forca=1.7), .01)
    n = hora == "noite"
    L = [k.luz('AREA', 90 if n else 190, "E6F0FF" if n else "F6FBFF", (x, y, 3.0), (x, y, 0), shape='RECTANGLE', size=2.8, size_y=2.6) for x, y in ((-3.6, -2.4), (3.6, -2.4), (0, .8), (-3.6, 2.4), (3.6, 2.4))]
    pecas.ceu([(0, "DDEEF8"), (1, "7FB8E8")], forca=.8)
    return dict(aberto=True, sombra=18, longe=80, ambiente=.45 if n else .70, rebate="E4F4F4", exposicao=-.02 if n else -.28, acab=dict(brilho=.07, limiar=1.5, vinheta=.2, sat=1.12)), {o.name: o for o in L}, None


ESPERA = [(s * 5.35, y, -90 * s) for s in (-1, 1) for y in (-3.6, -2.95, -2.3, -1.65)]


def _pinheiro(k, x, y, e, i):
    g = k.dentro(k.grupo((x, y, 0), i * 71, e))
    g.cilindro((0, 0, 1.5), .20, 3.1, mat("madeira", ("5A3E2C", "6B4A34")[i % 2], .9), .13, 0, lados=10)
    for j in range(5):
        g.cilindro((0, 0, 2.2 + .95 * j), 1.55 - .27 * j, 1.35, mat("folha", ("2F6B45", "3F7F4F", "2A5F4A")[(i + j) % 3], .8), .12, 0, lados=11)


def _tronco(k, x, y, e, i):
    g = k.dentro(k.grupo((x, y, 0), i * 53, e))
    g.cilindro((0, 0, 2.4), .34, 4.9, mat("madeira", "6B4E38", .9), .22, 0, lados=12)
    for j in range(5):
        a = j * 1.257
        g.cilindro((.38 * math.cos(a), .38 * math.sin(a), .10), .13, .7, mat("madeira", "6B4E38", .9), .04, 0, rot=(0, 72, math.degrees(a)), lados=8)
    for a, b, z, r in ((0, 0, 5.6, 1.7), (1.1, .4, 5.0, 1.2), (-1.1, -.3, 5.1, 1.25), (.2, 1.0, 5.2, 1.1), (0, -.9, 5.4, 1.1)):
        g.bola((a, b, z), r, mat("folha", ("4E8C45", "3F7F4F", "6BA04C")[(i + int(z * 10)) % 3], .8), .18, i, 3)


def floresta(hora):
    """Clareira: chao livre em |x| < 2.6, -8 < y < 10 (trilha ao longo de y); tronco caido para sentar em (-2.3, 2.6); fogueira apagada em (1.9, 3.4); cabana em (3.5, 15)."""
    k = pecas.Kit("FLORESTA")
    gr = mat("reboco", "7FA056" if hora != "noite" else "5F7F56", .95, 1.2, "5F8648")
    k.caixa((0, 10, -.15), (200, 200, .30), gr, 0)
    k.caixa((0, 4, -.147), (3.0, 60, .30), mat("reboco", "B8946A", .95, 1.4, "A07C54"), 0)
    r, ps = _sorte(1), []
    for i in range(420):
        x, y = r.uniform(-30, 30), r.uniform(-24, 46)
        if abs(x) < 3.7 + .5 * math.sin(y) or (abs(x - 3.5) < 4.5 and 11 < y < 20) or any(math.dist((x, y), q) < 2.5 for q in ps):
            continue
        ps.append((x, y))
        (_pinheiro if r.random() < .55 else _tronco)(k, x, y, r.uniform(.85, 1.35), i)
        if len(ps) > 125:
            break
    for i in range(90):                                                                             # moitas, pedras, cogumelos e flores na beira
        s, y = r.choice((-1, 1)), r.uniform(-12, 24)
        x, t = s * r.uniform(2.9, 4.6), r.random()
        if t < .42:
            k.bola((x, y, .22), (r.uniform(.30, .55), r.uniform(.30, .5), r.uniform(.25, .45)), mat("folha", r.choice(("4E8C45", "6BA84C", "3F7F4F")), .8), .2, i, 3)
        elif t < .60:
            k.bola((x, y, .08), (r.uniform(.16, .38), r.uniform(.16, .34), r.uniform(.12, .26)), mat("reboco", "9A9A98", .9), .15, i, 3)
        elif t < .80:
            k.cilindro((x, y, .08), .035, .16, mat("liso", "F4EBD8", .6), lados=10), k.bola((x, y, .18), (.10, .10, .06), mat("liso", r.choice(("D8432C", "E8A32B")), .4), 0, 0, 3)
        else:
            k.cilindro((x, y, .12), .008, .24, mat("folha", "4E8C45", .8), lados=5), k.bola((x, y, .26), (.05, .05, .04), mat("liso", r.choice(("F2C22E", "E0609A", "F4F1E8")), .6), 0, 0, 2)
    k.cilindro((-2.75, 2.6, .20), .20, 2.4, mat("madeira", "6B4E38", .9), .20, .02, rot=(90, 0, 0), lados=14)          # tronco caido: assento
    for q in (1.42, 3.78):
        k.cilindro((-2.75, q, .20), .17, .06, mat("madeira", "D8AE74", .8), rot=(90, 0, 0), lados=14)
    for j in range(9):
        a = j * .698
        k.bola((1.9 + .42 * math.cos(a), 3.4 + .42 * math.sin(a), .07), .11, mat("reboco", "8A8A8A", .9), .12, j, 2)
    noite = hora == "noite"
    for j in range(4):
        k.cilindro((1.9, 3.4, .14), .045, .62, mat("madeira", "4A3224", .9), rot=(74, 0, j * 45), lados=8)
    if noite:
        for j, (h, c) in enumerate(((.42, "FF8A2A"), (.30, "FFC24A"), (.20, "FFE89A"))):
            k.cilindro((1.9, 3.4 - .02 * j, .16 + h / 2), .17 - .04 * j, h, mat("luz", c, forca=3), .01, 0, lados=9)
    g = k.dentro(k.grupo((3.5, 15.5, 0), -14))                                                       # cabana ao fundo
    for j in range(9):
        g.cilindro((0, -2, .18 + .30 * j), .16, 4.6, mat("madeira", "8A5E3E", .8), rot=(0, 90, 0), lados=10), g.cilindro((-2.1, 0, .18 + .30 * j), .16, 4.3, mat("madeira", "7A5236", .8), rot=(90, 0, 0), lados=10)
    g.caixa((0, 0, 1.4), (4.1, 3.9, 2.8), mat("madeira", "7A5236", .8), 0)
    for s in (-1, 1):
        g.caixa((s * 1.35, 0, 3.45), (3.4, 5.0, .16), mat("madeira", "4A5A48", .8), .02, (0, s * 34, 0))
    g.caixa((-.7, -2.18, 1.0), (.95, .08, 2.0), mat("madeira", "5A3626", .6), .02), g.caixa((1.05, -2.18, 1.45), (.95, .08, .85), mat("luz", "FFC46B", forca=2.0 if noite else .7), .01)
    for a in (-.02, .02):
        g.caixa((1.05, -2.23, 1.45), (.05 if a < 0 else 1.0, .05, .9 if a < 0 else .05), mat("madeira", "5A3626", .6), 0)
    aj = _ceu(k, hora, (-6, -7, 12))
    if noite:
        k.luz('POINT', 120, "FF9A4A", (1.9, 3.2, .7), shadow_soft_size=.2)
    return dict(aj, exposicao=aj["exposicao"] + (.10 if noite else .12), longe=160, sombra=50), _luzes(k), None


def praca(hora):
    """Praca 26 x 26 com piso no zero: fonte em (0, 6), bancos em BANCOS (tampo .385), coreto em (-8, 12), quiosque em (7, 9); predios em volta; caminho livre |x| < 3, y < 3.4."""
    k = pecas.Kit("PRACA")
    k.caixa((0, 10, -.25), (460, 460, .30), mat("asfalto", "6A6C74", .9, .8), 0)
    k.caixa((0, 4, -.08), (30, 32, .16), mat("laje", "D8CBB4", .85, .9), 0)
    r = _sorte(2)
    for s in (-1, 1):
        for y0, d in ((-6.4, 9.2), (6.4, 9.6)):                                                       # canteiros
            k.caixa((s * 9.2, y0 + 1.2, .06), (9.2, d, .16), mat("reboco", "B8A78E", .9), .03), k.caixa((s * 9.2, y0 + 1.2, .10), (8.9, d - .3, .16), mat("reboco", "7FAE56", .95, 1.2, "6A9A48"), 0)
            for j in range(3):
                arv(k, s * (6.6 + 2.6 * j), y0 + (-1.8, 3.4, .6)[j] + 1, 1.15 + .15 * (j % 2), j + (s > 0) * 3)
            for j in range(26):
                k.bola((s * 4.95 + r.uniform(-.12, .12), y0 - 2.9 + .32 * j, .26), .10, mat("liso", r.choice(("E0609A", "F2C22E", "E2572B", "F4F1E8")), .6), .1, j, 2) if y0 - 2.9 + .32 * j < y0 + 5.4 else None
    k.cilindro((0, 6, .22), 2.2, .44, mat("reboco", "CFC4B2", .8), lados=40), k.cilindro((0, 6, .40), 1.98, .10, mat("liso", "5FC0D8", .06), lados=40)      # fonte
    k.cilindro((0, 6, .85), .26, 1.1, mat("reboco", "CFC4B2", .8), .18), k.cilindro((0, 6, 1.42), .20, .16, mat("reboco", "CFC4B2", .8), .85), k.cilindro((0, 6, 1.50), .78, .04, mat("liso", "7FD4E6", .06)), k.cilindro((0, 6, 1.8), .10, .6, mat("reboco", "CFC4B2", .8), .07)
    for j in range(12):
        a = j * math.pi / 6
        k.tubo([(.72 * math.cos(a) * (1 + .75 * t), 6 + .72 * math.sin(a) * (1 + .75 * t), 1.52 + .25 * t - 1.35 * t * t) for t in (0, .2, .4, .6, .8, 1)], .022, mat("liso", "D8F4FA", .1), lados=6)
    for x, y, g in BANCOS:
        q = k.dentro(k.grupo((x, y, 0), g))
        for j in range(4):
            q.caixa((0, -.20 + .125 * j, .365), (1.7, .10, .04), mat("madeira", "A8713F", .5), .01)
        for j in range(3):
            q.caixa((0, .30 + .02 * j, .52 + .14 * j), (1.7, .04, .10), mat("madeira", "A8713F", .5), .01, (-8, 0, 0))
        for a in (-.72, .72):
            q.caixa((a, .02, .17), (.07, .46, .34), mat("liso", "2F4A3E", .4), .01), q.caixa((a, .33, .60), (.07, .05, .55), mat("liso", "2F4A3E", .4), .01, (-8, 0, 0))
    q = k.dentro(k.grupo((-8.4, 13.5, 0)))                                                            # coreto
    q.cilindro((0, 0, .30), 2.5, .60, mat("reboco", "E9DFD0", .8), lados=8), q.cilindro((0, 0, 3.9), 3.0, 1.3, mat("listras", "C8443A", .7, 1, "FFF7E8"), .15, 0, lados=8), q.bola((0, 0, 4.65), .16, mat("metal", "D9B26A", .3), 0, 0, 3)
    for j in range(8):
        a = j * math.pi / 4 + .39
        q.cilindro((2.25 * math.cos(a), 2.25 * math.sin(a), 1.95), .07, 2.7, mat("liso", "F4F1E8", .5), lados=10)
    q = k.dentro(k.grupo((6.6, 10.5, 0), 12))                                                          # quiosque de lanche
    q.caixa((0, 0, .55), (2.6, 1.7, 1.1), mat("liso", "35A0A8", .5), .03), q.caixa((0, -.95, 1.12), (2.8, .45, .06), mat("madeira", "D8AE74", .5), .01), q.caixa((0, .6, 1.8), (2.6, .5, 1.5), mat("liso", "2A6F78", .6), .02), q.caixa((0, -.2, 2.75), (3.1, 2.6, .12), mat("listras", "E8A32B", .7, 1, "FFF7E8"), .03, (-7, 0, 0))
    q.texto("PASTEL", (0, -1.50, 3.0), .36, mat("liso", "C8352B", .5))
    for a in (-1.2, 1.2):
        q.caixa((a, -.75, 1.9), (.08, .08, 1.7), mat("liso", "F4F1E8", .5), .01)
    for x, y in ((-3.6, -5), (3.6, -5), (-3.6, 2), (3.6, 2), (-3.6, 10), (3.6, 10)):                     # luminarias
        k.cilindro((x, y, 1.6), .05, 3.2, mat("liso", "2F4A3E", .4), .04, lados=12), k.bola((x, y, 3.35), .19, mat("luz", "FFE8B8", forca=4 if hora == "noite" else .6), 0, 0, 3), k.cilindro((x, y, .10), .13, .2, mat("liso", "2F4A3E", .4))
    for j, x in enumerate((-26, -16, -6, 4, 14, 24)):
        predio(k, (x + 1, 30, 0), 0, 9.6, 9, 2 + (j * 2) % 4, j + 1, True), predio(k, (x + 1, -26, 0), 180, 9.6, 9, 2 + (j * 3) % 4, j + 7, True)
    for j, y in enumerate((-14, -4, 6, 16)):
        predio(k, (-24, y, 0), 90, 9.6, 9, 2 + j % 3, j + 3, True), predio(k, (24, y, 0), -90, 9.6, 9, 2 + (j + 1) % 3, j + 12, True)
    quarteiroes(k, lambda x, y: abs(x) < 34 and abs(y) < 40, xs=(-62, -44, 44, 62, -26, 0, 26), ys=range(-60, 100, 16), alt=(3, 8))
    aj = _ceu(k, hora, (-9, -8, 11))
    if hora == "noite":
        for x, y in ((-3.6, 2), (3.6, 2), (-3.6, -5), (3.6, 10)):
            k.luz('POINT', 150, "FFC880", (x, y, 3.1), shadow_soft_size=.15, use_shadow=y == 2)
    return aj, _luzes(k), None


BANCOS = [(-3.9, -1.6, 90), (3.9, -1.6, -90), (-3.9, 5.2, 90), (3.9, 5.2, -90), (-2.2, 9.6, 0), (2.2, 9.6, 0)]

CENARIOS = dict(escola=escola, magia=magia, hospital=hospital, floresta=floresta, praca=praca)
_SOL, _LUA = ((0, "FFE6C8", 1), (0, "FFFFFF", 1)), ((34, "FFC98E", .8), (60, "86A8FF", .6))
ATOR = {**{f"{c}_{h}": _SOL for c in ("floresta", "praca") for h in ("dia", "tarde")}, "floresta_noite": _LUA, "praca_noite": _LUA}
for _h in ("dia", "tarde", "noite"):
    ATOR["escola_" + _h], ATOR["hospital_" + _h] = ((8, "FFF1DC", .9), (14, "FFFFFF", .8)), ((8, "FFF6EA", .9), (14, "E4F2FF", .8))
    ATOR["magia_" + _h] = ((18, "FFCF98", .8), (26, "9A8AFF", .7))
