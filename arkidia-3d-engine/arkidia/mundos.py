"""Mundos do visual em blocos: grandes, coloridos e feitos de poucas pecas repetidas. Mesma escala de lugares.py (metros, frente = -Y).

nave: corredor metalico de estacao; caverna: salao com cristais; dormitorio: quarto de noite ou de dia; praia: mar, palmeiras e pedras; ilha: chao flutuante sobre as nuvens."""
import math
import random

from . import pecas
from .lugares import _ceu, _sala, _sorte
from .metropole import _luzes
from .pecas import mat


def _nuvem(k, x, y, z, e, i, cor="F6FAFF"):
    r = random.Random(i)
    for j in range(5):
        k.bola((x + (j - 2) * 1.5 * e, y + r.uniform(-.6, .6) * e, z + r.uniform(-.2, .5) * e * (2 - abs(j - 2))), (1.5 * e, 1.1 * e, (1.0 - .18 * abs(j - 2)) * e), mat("liso", cor, .9), .06, i + j, 1)


def _cristal(k, x, y, h, m, i):
    r = random.Random(i)
    for j in range(4):
        a, q = r.uniform(0, 6.3), h * r.uniform(.45, 1)
        k.cilindro((x + .22 * h * math.cos(a) * (j > 0), y + .22 * h * math.sin(a) * (j > 0), q * .45), q * .15, q, m, .001, 0, (r.uniform(-22, 22) * (j > 0), r.uniform(-22, 22) * (j > 0), 0), lados=6)


def nave(hora):
    """Corredor 6.4 x 22: paineis e portas dos lados, janelao no fundo (y = 11) para o espaco. Livre em |x| < 2.3."""
    k = pecas.Kit("NAVE")
    a, b, pr, fx = mat("liso", "4C5A70", .5), mat("liso", "36425A", .5), mat("liso", "1E2636", .6), mat("luz", {"dia": "7FE3FF", "tarde": "FFB45E", "noite": "FF5A4A"}[hora], forca=1.6)
    _sala(k, -3.2, 3.2, -11, 11, 3.6, b, mat("liso", "5A6880", .5), pr, frente=True)
    for i in range(12):
        y = -10.2 + i * 1.85
        k.caixa((0, y, .012), (6.2, .06, .02), pr, 0)
        for s in (-1, 1):
            k.caixa((s * 3.02, y, 1.8), (.34, .30, 3.6), a, .02), k.caixa((s * 2.72, y, 3.40), (.9, .30, .34), a, .02, (0, s * 40, 0))
            if i < 11:
                k.caixa((s * 3.10, y + .92, 1.15), (.10, 1.20, 1.5), a, .03), k.caixa((s * 3.12, y + .92, 2.55), (.08, 1.3, .10), fx, 0)
                r = _sorte(i * 2 + (s > 0))
                if r.random() < .5:
                    for j in range(6):
                        k.caixa((s * 3.03, y + .62 + .12 * j, 1.3 + .12 * (j % 3)), (.03, .07, .06), mat("luz", r.choice(("FF5A4A", "7CFF8A", "FFD23C", "7FE3FF")), forca=1.4), 0)
        k.caixa((0, y + .92, 3.57), (1.1, .9, .05), mat("luz", "E8F4FF", forca=1.1), 0)
    k.caixa((0, 11.05, 1.8), (6.6, .12, 3.7), pr, 0), k.caixa((0, 10.94, 1.95), (4.6, .06, 2.3), mat("luz", "141C4A", forca=.6), 0)
    r = _sorte(5)
    for i in range(46):
        k.caixa((r.uniform(-2.2, 2.2), 10.89, r.uniform(.9, 3.0)), (.035, .01, .035), mat("luz", "FFFFFF", forca=2), 0)
    k.bola((1.05, 10.86, 2.15), (.62, .04, .62), mat("luz", "F2A65A", forca=.9), 0, 0, 2)
    for s, y in ((-1, -7.5), (1, -4.2), (-1, 6.6), (1, 8.6)):                  # caixas e tambores encostados
        k.caixa((s * 2.62, y, .36), (.70, .85, .72), mat("liso", "D8892B", .6), .03), k.caixa((s * 2.62, y + .1, .92), (.48, .5, .40), mat("liso", "3F8FB0", .6), .03)
    for y in (-7, 0, 7):
        k.luz('POINT', 60, "CFE6FF", (0, y, 3.0), shadow_soft_size=.3)
    if hora == "noite":
        k.luz('POINT', 90, "FF6A50", (0, 9, 2.4), shadow_soft_size=.3)
    pecas.ceu([(0, "28344C"), (1, "131A2C")], None, .7)
    return dict(exposicao=.15, rebate="6A80A8", ambiente=.5, acab=dict(brilho=.12, limiar=1.4, vinheta=.24, sat=1.12)), _luzes(k), None


def caverna(hora):
    """Salao de pedra 13 x 20 com cristais que iluminam. Livre em |x| < 2.8, -7 < y < 7."""
    k = pecas.Kit("CAVERNA")
    p1, p2, ch = mat("liso", "5B4A72", .9), mat("liso", "453A60", .9), mat("liso", "6E5C80", .95)
    cr = {"dia": ("5CF2E0", "B07CFF"), "tarde": ("FFB45E", "FF6A8A"), "noite": ("5CB8FF", "7CFF9A")}[hora]
    k.caixa((0, 1, -.10), (30, 40, .20), ch, 0)
    k.caixa((0, 1, 8.4), (30, 40, .4), p2, 0)
    r = _sorte(3)
    for i in range(64):
        a = i * 2 * math.pi / 64
        x, y = 5.6 * math.cos(a) * r.uniform(1, 1.15), 1 + 10.4 * math.sin(a) * r.uniform(1, 1.1)
        h = r.uniform(4, 8.6)
        k.cilindro((x, y, h * .45), r.uniform(1.0, 1.7), h, p1 if i % 3 else p2, r.uniform(.3, .8), 0, (r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(0, 90)), lados=6)
    for i in range(34):
        x, y, h = r.uniform(-5, 5), r.uniform(-8, 11), r.uniform(.6, 2.6)
        k.cilindro((x, y, 8.3 - h / 2), r.uniform(.16, .42), h, p1, .001, 0, (180, 0, 0), lados=6)
    for i, (x, y, h) in enumerate(((-3.7, -3.4, 1.7), (3.8, -1.2, 2.1), (-3.9, 2.4, 2.4), (3.6, 4.6, 1.9), (-2.9, 8.3, 2.8), (2.4, 9.2, 3.2), (3.9, -5.6, 1.4))):
        _cristal(k, x, y, h, mat("luz", cr[i % 2], forca=1.5), i)
        k.luz('POINT', 46, cr[i % 2], (x * .86, y - .4, 1.5), shadow_soft_size=.3)
    for i in range(16):
        s = r.choice((-1, 1))
        k.bola((s * r.uniform(3.0, 4.2), r.uniform(-7, 9), .12), (r.uniform(.2, .5), r.uniform(.2, .45), r.uniform(.15, .35)), p1, .15, i, 1)
    pecas.ceu([(0, "3A2F5A"), (1, "1A1530")], None, .7)
    return dict(exposicao=.25, rebate="8A74B8", ambiente=.5, acab=dict(brilho=.14, limiar=1.4, vinheta=.26, sat=1.14)), _luzes(k), None


def dormitorio(hora):
    """Quarto 6.4 x 6.6: cama encostada em x = -2.2, janela no fundo (y = 3.3), escrivaninha a direita, tapete no centro livre."""
    k, noite = pecas.Kit("DORMITORIO"), hora == "noite"
    par = mat("liso", "4A5F96" if noite else "8FC3E8", .9)
    _sala(k, -3.2, 3.2, -3.6, 3.3, 3.0, par, mat("liso", "8A6444" if noite else "D0A070", .7), mat("liso", "33406A" if noite else "F1ECE0", .9), frente=False)
    k.caixa((0, 3.36, 1.5), (6.6, .12, 3.0), par, 0)
    v = mat("luz", "2A3C8C" if noite else "BFE8FF" if hora == "dia" else "FFC48A", forca=.8 if noite else 1.0)
    k.caixa((.9, 3.28, 1.75), (1.7, .05, 1.3), v, 0)
    for a in (-.88, 0, .88):
        k.caixa((.9 + a, 3.25, 1.75), (.07, .07, 1.42), mat("liso", "F4EFE6", .6), 0)
    for a in (-.68, 0, .68):
        k.caixa((.9, 3.25, 1.75 + a), (1.8, .07, .07), mat("liso", "F4EFE6", .6), 0)
    if noite:
        k.bola((1.3, 3.24, 2.05), (.16, .01, .16), mat("luz", "FFF6D8", forca=2.4), 0, 0, 2)
    for s in (-1, 1):
        k.caixa((.9 + s * 1.12, 3.20, 1.70), (.42, .10, 1.75), mat("liso", "D94F4F", .9), .03)
    cob = mat("liso", "E2572B", .9)
    k.caixa((-2.2, 1.7, .24), (1.7, 2.9, .30), mat("liso", "7A5236", .7), .03), k.caixa((-2.2, 1.7, .46), (1.55, 2.75, .22), mat("liso", "F4EFE6", .9), .05)
    k.caixa((-2.2, 1.25, .56), (1.66, 1.95, .16), cob, .05), k.caixa((-2.2, 2.75, .66), (1.05, .46, .18), mat("liso", "FFFFFF", .9), .06), k.caixa((-2.2, 3.18, .75), (1.75, .12, 1.3), mat("liso", "7A5236", .7), .04)
    md = mat("liso", "A9774C", .7)
    k.caixa((2.72, -.2, .74), (.85, 1.9, .06), md, .01)
    for y in (-1.05, .65):
        k.caixa((2.72, y, .37), (.75, .06, .72), md, 0)
    k.caixa((2.90, -.2, 1.16), (.06, .95, .58), mat("liso", "1E2430", .4), .02), k.caixa((2.86, -.2, 1.16), (.02, .86, .50), mat("luz", "7FE3FF", forca=1.2), 0)
    k.caixa((2.62, -.95, 1.0), (.18, .18, .44), mat("luz", "FFD890", forca=1.4), .03)
    g = _sorte(9)
    for z in (1.75, 2.2):
        k.caixa((3.02, 1.9, z), (.30, 1.5, .05), md, 0)
        for j in range(8):
            k.caixa((3.02, 1.28 + .17 * j, z + .19), (.22, .12, .30 + .06 * g.random()), mat("liso", g.choice(("E2572B", "2F9C6A", "3A6FC0", "F2C22E", "7A3FA0")), .7), 0)
    for i, (y, c) in enumerate(((-2.4, "F2C22E"), (-1.2, "3A6FC0"), (.05, "D94F7A"))):
        k.caixa((-3.12, y, 1.85), (.03, .72, .95), mat("liso", c, .8), 0), k.caixa((-3.10, y, 1.85 + .1 * (i - 1)), (.03, .40, .34), mat("liso", "F4EFE6", .8), 0)
    k.cilindro((.35, .1, .012), 1.25, .02, mat("liso", "5CB8A8", .95), lados=20), k.cilindro((.35, .1, .02), .85, .02, mat("liso", "F4EFE6", .95), lados=20)
    k.caixa((-2.75, -.35, .25), (.55, .5, .50), md, .02), k.caixa((-2.75, -.35, .68), (.16, .16, .34), mat("luz", "FFD890", forca=1.6), .02)
    for x, y, c in ((-2.5, -2.6, "F2C22E"), (-2.1, -2.95, "3A6FC0"), (2.4, -2.7, "E2572B")):
        k.bola((x, y, .17), .17, mat("liso", c, .7), 0, 0, 2)
    k.luz('POINT', 46 if noite else 80, "FFD9A0" if noite else "FFF4E0", (0, -.6, 2.6), shadow_soft_size=.4)
    pecas.ceu([(0, "24305C" if noite else "DDE6F2"), (1, "10183A" if noite else "9FB4D0")], None, .7)
    return dict(exposicao=.20 if noite else -.10, rebate="7088C8" if noite else "F4E8D4", ambiente=.5, acab=dict(brilho=.10, limiar=1.4, vinheta=.24, sat=1.14)), _luzes(k), None


def praia(hora):
    """Areia livre em |x| < 4.5, -8 < y < 6; mar a partir de y = 9; palmeiras, guarda-sol e pedras nos lados."""
    k = pecas.Kit("PRAIA")
    k.caixa((0, -10, -.15), (200, 40, .30), mat("liso", "F2D79C", .95), 0), k.caixa((0, 60, -.22), (400, 100, .30), mat("liso", "2FA7C9", .3), 0)
    k.caixa((0, 9.9, -.12), (200, 1.0, .26), mat("liso", "F7FBFF", .8), 0), k.caixa((0, 13.5, -.10), (200, .5, .20), mat("liso", "BFEAF2", .8), 0), k.caixa((0, 22, -.10), (200, .7, .20), mat("liso", "8AD4E4", .8), 0)
    tr, fo = mat("liso", "A9774C", .9), (mat("liso", "3FA45A", .8), mat("liso", "58BE6A", .8))
    r = _sorte(4)
    for i in range(22):
        s = -1 if i % 2 else 1
        x, y, h = s * r.uniform(5.6, 20), r.uniform(-14, 7.5), r.uniform(3.6, 6.2)
        for j in range(5):
            k.cilindro((x + s * .035 * j * j, y, h * (j + .5) / 5), .20 - .02 * j, h / 5 + .1, tr, .17 - .02 * j, 0, (0, s * 3 * j, 0), lados=7)
        for j in range(7):
            a = j * .9 + i
            k.caixa((x + s * .8 + math.cos(a) * .95, y + math.sin(a) * .95, h + .02), (2.0, .55, .07), fo[j % 2], 0, (0, 26, math.degrees(a)))
    for x, y, c in ((-6.2, 2.5, "E2572B"), (6.6, 4.4, "3A6FC0")):
        k.cilindro((x, y, 1.1), .04, 2.2, mat("liso", "F4F1E8", .6), lados=6), k.cilindro((x, y, 2.2), 1.5, .6, mat("liso", c, .8), .02, 0, lados=8), k.caixa((x + .3, y - .9, .03), (.9, 1.9, .04), mat("liso", "F2C22E", .9), 0)
    for i in range(14):
        s = r.choice((-1, 1))
        k.bola((s * r.uniform(5, 10), r.uniform(5, 9), .1), (r.uniform(.4, 1.2), r.uniform(.4, 1), r.uniform(.3, .8)), mat("liso", "8F8A96", .9), .15, i, 1)
    for i in range(9):
        _nuvem(k, -46 + 12 * i, 90 + 9 * (i % 3), 17 + 5 * (i % 3), 2.6, i, "F6FAFF" if hora != "noite" else "4A5A8C")
    k.bola((-24, 74, -3), (15, 9, 13), mat("liso", "5FAE6A", .9), .1, 3, 2)
    return dict(_ceu(k, hora, (-6, -9, 11)), longe=260, sombra=50), _luzes(k), None


def ilha(hora):
    """Ilha voadora de raio 9 acima das nuvens, com ruinas em arco (y = 7), arvores e outras ilhas flutuando. Livre em |x| < 4, |y| < 5."""
    k = pecas.Kit("ILHA")
    gr, te = mat("liso", "6FBF5A", .95), mat("liso", "9A7452", .95)
    k.cilindro((0, 0, -.25), 9.2, .5, gr, 9.0, 0, lados=14), k.cilindro((0, 0, -3.4), 9.0, 5.9, te, .6, 0, (180, 0, 0), lados=9)
    pd = mat("liso", "CFC6B4", .9)
    for s in (-1, 1):
        for j in range(6):
            k.caixa((s * 1.9, 7.0, .35 + .70 * j), (.95 - .03 * (j % 2), .95, .68), pd, .03, (0, 0, 3 * (j % 3 - 1)))
    k.caixa((0, 7.0, 4.55), (5.2, 1.0, .75), pd, .04)
    k.cilindro((0, 7.05, 2.1), 1.35, .06, mat("luz", {"dia": "8A7CFF", "tarde": "FF8AC0", "noite": "5CF2E0"}[hora], forca=1.5), None, 0, (90, 0, 0), lados=20)
    r = _sorte(6)
    for i in range(9):
        a = .5 + i * .66
        x, y = 7.4 * math.cos(a), 7.4 * math.sin(a)
        if abs(x) < 3.4 and y > 0:
            continue
        k.cilindro((x, y, .8), .20, 1.6, mat("liso", "7A5236", .9), .15, 0, lados=7), k.bola((x, y, 2.5), (1.25, 1.25, 1.15), mat("liso", ("F29AC0", "4FA45A", "8ACF6A")[i % 3], .9), .08, i, 1)
    for i in range(18):
        a, q = r.uniform(0, 6.28), r.uniform(5.4, 8.4)
        k.bola((q * math.cos(a), q * math.sin(a), .08), (.20, .20, .13), mat("liso", r.choice(("F2C22E", "E0609A", "F4F1E8", "CFC6B4")), .9), 0, 0, 1)
    for i, (x, y, z, e) in enumerate(((-26, 34, 5, 5), (24, 44, 11, 6), (4, 74, 16, 9), (-44, 66, -5, 8), (46, 30, -7, 5), (-15, 22, -7, 2.4), (17, 17, 8, 1.8))):
        k.cilindro((x, y, z), e, e * .22, gr, None, 0, lados=11), k.cilindro((x, y, z - e * .62), e * .97, e * 1.05, te, .1, 0, (180, 0, 0), lados=8)
        k.bola((x, y, z + e * .5), (e * .42, e * .42, e * .40), mat("liso", "4FA45A", .9), .08, i, 1)
    for i in range(34):
        _nuvem(k, r.uniform(-90, 90), r.uniform(-40, 120), -14 - r.uniform(0, 5), r.uniform(4, 7), i, "F6FAFF" if hora != "noite" else "5A6AA0")
    return dict(_ceu(k, hora, (-7, -8, 11)), longe=260, sombra=50), _luzes(k), None


CENARIOS = dict(nave=nave, caverna=caverna, dormitorio=dormitorio, praia=praia, ilha=ilha)
_FORA = ((0, "FFE6C8", 1), (0, "FFFFFF", 1))
ATOR = {**{f"{c}_{h}": _FORA for c in ("praia", "ilha") for h in ("dia", "tarde", "noite")}, **{f"nave_{h}": ((14, "FFF0DC", .8), (20, "9DC8FF", .6)) for h in ("dia", "tarde", "noite")},
        **{f"caverna_{h}": ((18, "FFE6D0", .8), (24, "9A8CFF", .6)) for h in ("dia", "tarde", "noite")}, "dormitorio_noite": ((9, "FFE0B8", .8), (10, "8FA8FF", .6)), "dormitorio_dia": ((8, "FFF0DC", .8), (0, "FFFFFF", .6)), "dormitorio_tarde": ((10, "FFE0B8", .8), (6, "FFC090", .6))}
