"""Casa do Leo: quarto (cama alta, porta, celular no chao) e cozinha vista do corredor. Mesmos materiais e luzes dos cenarios aprovados."""
import math
import random

import bpy

from . import pecas, quadros
from .malha import smooth  # noqa: F401
from .pecas import mat

ACAB = dict(exposicao=.45, look="AgX - Medium High Contrast", acab=dict(brilho=.12, limiar=1.3, vinheta=.36, sat=1.12))


def _luzes():
    return {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}


def _porta(k, loc, giro, num=None):
    g = k.dentro(k.grupo(loc, giro))
    mad = mat("madeira", "4A2F22", .5)
    g.caixa((0, .03, 1.06), (1.0, .10, 2.06), mat("madeira", "7A4628", .5), .012)
    for q in (-1, 1):
        g.caixa((q * .56, 0, 1.10), (.13, .20, 2.24), mad, .02)
        for z, h in ((.55, .74), (1.45, .80)):
            g.caixa((q * .23, -.03, z), (.34, .03, h), mat("madeira", "8F5530", .5), .018)
    g.caixa((0, 0, 2.24), (1.25, .20, .14), mad, .02)
    g.bola((-.40, -.09, 1.02), .05, mat("metal", "C79A4B", .3))
    return g


def _rodape(k, a, b, y, eixo="x", s=1):
    c, l = (a + b) / 2, abs(b - a)
    cr = mat("liso", "F1E3C8", .55)
    k.caixa((c, y - s * .10, .09) if eixo == "x" else (y - s * .10, c, .09), (l, .05, .18) if eixo == "x" else (.05, l, .18), cr, .012)


def celular(k, loc, giro=0):
    g = k.dentro(k.grupo(loc, giro))
    g.caixa((0, 0, .010), (.20, .40, .020), mat("liso", "15171C", .25), .009)
    g.caixa((0, 0, .0215), (.18, .37, .002), mat("luz", "2C6FB0", forca=.55), 0)
    br = mat("luz", "FFFFFF", forca=.95)
    g.texto("MÃE", (0, .10, .0240), .070, br, rot=(0, 0, 0), prof=.0008)
    g.texto("chamando...", (0, .042, .0240), .032, mat("liso", "F4F6FA", .6), rot=(0, 0, 0), prof=.0008)
    for x, h in ((-.05, "E5453A"), (.05, "3CC46A")):
        g.cilindro((x, -.11, .0240), .027, .002, mat("luz", h, forca=.8), ch=0)
        g.caixa((x, -.11, .0258), (.028, .008, .001), br, 0, (0, 0, 0 if x < 0 else 45))
    return g


def quarto(hora):
    k = pecas.Kit("QUARTO")
    par, cr, mad = mat("reboco", "46608A", .9, .7, "39507A"), mat("liso", "F1E3C8", .55), mat("madeira", "7A4628", .45)
    k.caixa((0, -.6, -.05), (4.7, 5.4, .10), mat("tabua", "A5683C", .38, 1, "3B2212"), 0)
    k.caixa((0, 1.98, 1.5), (4.7, .16, 3.0), par, 0)
    k.caixa((2.33, -.6, 1.5), (.16, 5.4, 3.0), par, 0)
    k.caixa((-2.28, -.6, 1.5), (.16, 5.4, 3.0), par, 0)
    _rodape(k, -2.2, 2.25, 1.98)
    _rodape(k, .10, 1.9, -2.28, "y", -1)
    _rodape(k, -3.2, -1.3, -2.28, "y", -1)
    k.caixa((0, -.6, 3.03), (4.7, 5.4, .08), mat("reboco", "C9C0AE", .9), 0)
    for i in range(16):
        k.caixa((-2.05 + .28 * i, 1.892, .62), (.03, .02, .88), mat("liso", "5C78A6", .7), .004)
    k.caixa((0, 1.88, 1.08), (4.5, .05, .06), cr, .015)
    # porta com a fresta de luz do corredor
    _porta(k, (-2.15, -.60, 0), 90)
    k.caixa((-2.13, -.60, .014), (.10, .94, .022), mat("luz", "FFC98A", forca=5), 0)
    # cama alta de madeira: da para se esconder embaixo
    c, lc = mat("madeira", "8F5530", .45), mat("tecido", "C4573A", .92)
    for x in (.45, 1.98):
        for y in (-.92, 1.62):
            k.caixa((x, y, .60 if y < 0 else .85), (.13, .13, 1.20 if y < 0 else 1.70), c, .02)
        k.caixa((x, .35, .84), (.07, 2.42, .20), c, .015)
    k.caixa((1.215, 1.64, 1.25), (1.42, .07, .66), c, .02)
    k.caixa((1.215, -.93, .92), (1.42, .06, .34), c, .02)
    k.caixa((1.215, .35, .80), (1.44, 2.42, .05), mat("madeira", "5E3A24", .6), 0)
    k.caixa((1.215, .35, .96), (1.42, 2.40, .26), mat("tecido", "EFE3CC", .9), .05)
    k.caixa((1.215, .05, 1.07), (1.50, 1.78, .12), lc, .05)
    k.caixa((1.215, .86, 1.13), (1.50, .28, .07), mat("tecido", "E9C27A", .9), .03)
    k.caixa((1.215, 1.30, 1.17), (.86, .44, .19), mat("tecido", "F4EAD6", .9), .08, (10, 0, 0))
    # tapete, mesinha, luminaria, brinquedos
    k.caixa((-.55, -.75, .010), (2.1, 1.7, .018), mat("tecido", "2F6B62", .95), .006)
    k.caixa((-.55, -.75, .014), (1.8, 1.4, .018), mat("tecido", "E0C48C", .95), .006)
    k.caixa((-.02, 1.55, .30), (.55, .48, .60), mad, .02)
    for z in (.18, .42):
        k.caixa((-.02, 1.30, z), (.46, .03, .20), mat("madeira", "8F5530", .5), .012)
        k.bola((-.02, 1.27, z), .025, mat("metal", "C79A4B", .3))
    k.cilindro((-.02, 1.55, .72), .035, .24, mat("metal", "C79A4B", .3))
    k.cilindro((-.02, 1.55, .92), .17, .24, mat("luz", "FFC27A", .9, forca=2.2), .11, 0)
    rnd = random.Random(5)
    k.caixa((-1.45, 1.70, .95), (.95, .30, .05), mad, .01)
    k.caixa((-1.45, 1.70, .50), (.95, .30, .05), mad, .01)
    for x in (-1.91, -.99):
        k.caixa((x, 1.70, .50), (.05, .30, 1.0), mad, .01)
    x = -1.84
    while x < -1.10:
        w, h = rnd.uniform(.035, .065), rnd.uniform(.22, .32)
        k.caixa((x + w / 2, 1.68, .53 + h / 2), (w * .94, .20, h), mat("liso", rnd.choice(("B8402E", "2F6B62", "E0A336", "3C5F8C", "EAD9B6")), .55), .006)
        x += w + .003
    k.bola((-1.70, 1.66, 1.09), .11, mat("liso", "C8473A", .4))
    k.caixa((-1.30, 1.66, 1.06), (.17, .17, .17), mat("liso", "E0A336", .5), .02, (0, 0, 20))
    k.quadro((-1.40, 1.88, 1.95), .62, .78, mad, mat("reboco", "D98A4E", .7, 2, "3F7F74"))
    k.quadro((-.55, 1.88, 2.05), .44, .52, cr, mat("reboco", "5C7FA8", .7, 2, "E7C58A"))
    # janela com lua sobre a cama
    k.caixa((1.2, 1.885, 2.25), (1.0, .01, .95), mat("luz", "24488A", forca=1.0), 0)
    k.cilindro((1.42, 1.875, 2.42), .13, .006, mat("luz", "FFF1CF", forca=3), rot=(90, 0, 0), ch=0)
    for s in (-1, 1):
        k.caixa((1.2 + s * .53, 1.86, 2.25), (.08, .10, 1.08), cr, .015)
        k.caixa((1.2, 1.86, 2.25 + s * .51), (1.14, .10, .08), cr, .015)
    k.caixa((1.2, 1.86, 2.25), (.045, .05, .96), cr, .008)
    celular(k, (1.10, -.80, .0), 8)
    k.luz('POINT', 26, "FFB266", (-.02, 1.55, .98), shadow_soft_size=.14)
    k.luz('AREA', 40, "7FA6E6", (.6, -2.9, 2.5), (0, .3, .6), shape='DISK', size=1.4)
    k.luz('AREA', 10, "6FB2FF", (1.10, -1.45, .42), (1.15, -.2, .38), shape='DISK', size=.35)
    k.luz('SPOT', 60, "FFC08A", (-1.95, -.60, .10), (.8, -.6, .02), spot_size=1.5, spot_blend=.9, shadow_soft_size=.05)
    pecas.ceu([(0, "1E2436"), (1, "1E2436")], forca=.5)
    return dict(ACAB), _luzes(), None


def cozinha(hora):
    """Corredor de casa ao longo de x (y de -3.5 a -1.75) com vao aberto para a cozinha (y ate 1.8)."""
    k = pecas.Kit("COZINHA")
    par, coz, cr, mad = mat("reboco", "4E7A72", .9, .7, "41665F"), mat("reboco", "C9B48C", .9, .6, "B49F78"), mat("liso", "F1E3C8", .55), mat("madeira", "7A4628", .45)
    k.caixa((0, -2.6, -.05), (9.4, 1.9, .10), mat("tabua", "A5683C", .38, 1, "3B2212"), 0)
    for i in range(12):
        for j in range(7):
            k.caixa((-3.05 + .5 * i, -1.45 + .5 * j, -.05), (.49, .49, .10), mat("liso", "E7D7B8" if (i + j) % 2 else "3F6A62", .35), .004)
    k.caixa((0, -3.58, 1.45), (9.4, .16, 2.9), par, 0)                        # parede do corredor atras da camera
    k.caixa((0, -.9, 2.93), (9.4, 5.6, .08), mat("reboco", "C9C0AE", .9), 0)
    X0, X1 = -.75, 1.05                                                       # vao
    k.caixa(((X0 - 4.7) / 2, -1.72, 1.45), (4.7 + X0, .14, 2.9), par, 0)
    k.caixa(((X1 + 4.7) / 2, -1.72, 1.45), (4.7 - X1, .14, 2.9), par, 0)
    k.caixa(((X0 + X1) / 2, -1.72, 2.62), (X1 - X0, .14, .56), par, 0)
    for x in (X0, X1):
        k.caixa((x, -1.72, 1.18), (.12, .22, 2.36), cr, .015)
    k.caixa(((X0 + X1) / 2, -1.72, 2.36), (X1 - X0 + .24, .22, .12), cr, .015)
    for a, b in ((-4.7, X0 - .06), (X1 + .06, 4.7)):
        c, l = (a + b) / 2, b - a
        k.caixa((c, -1.815, .09), (l, .05, .18), cr, .012)
        k.caixa((c, -1.81, .98), (l, .05, .06), cr, .015)
    _porta(k, (-4.62, -2.65, 0), 90)
    _porta(k, (4.62, -2.65, 0), -90)
    for i, (x, w, h) in enumerate(((-3.6, .46, .56), (-2.7, .38, .46), (-1.7, .50, .40), (2.0, .46, .56), (3.1, .40, .48))):
        k.quadro((x, -1.82, 1.72), w, h, mad, mat("reboco", ("D98A4E", "5C7FA8", "E3B1A0")[i % 3], .7, 2, ("3F7F74", "E7C58A", "A94F38")[i % 3]))
    k.caixa((0, -2.62, .008), (7.6, .9, .016), mat("tecido", "9C3B2E", .95), .006)
    k.caixa((0, -2.62, .012), (7.4, .7, .016), mat("tecido", "C77A4A", .95), .006)
    # cozinha: parede do fundo livre a direita, para a sombra
    k.caixa((0, 1.88, 1.45), (6.4, .16, 2.9), coz, 0)
    k.caixa((2.95, 0, 1.45), (.16, 3.7, 2.9), coz, 0)
    k.caixa((-3.15, 0, 1.45), (.16, 3.7, 2.9), coz, 0)
    k.caixa((0, 1.78, .09), (6.1, .05, .18), cr, .012)
    ver, tampo = mat("liso", "2F6B62", .5), mat("madeira", "8F5530", .4)
    for i in range(4):
        x = -2.75 + .62 * i
        k.caixa((x, 1.48, .43), (.60, .60, .86), ver, .012)
        k.caixa((x, 1.17, .46), (.50, .03, .62), mat("liso", "3C7D73", .5), .015)
        k.bola((x + .18, 1.14, .66), .025, mat("metal", "C79A4B", .3))
        k.caixa((x, 1.62, 2.10), (.60, .34, .70), ver, .012)
        k.caixa((x, 1.44, 2.10), (.50, .03, .58), mat("liso", "3C7D73", .5), .015)
    k.caixa((-1.82, 1.46, .89), (2.52, .66, .06), tampo, .015)
    k.cilindro((-2.3, 1.45, 1.00), .15, .16, mat("metal", "B9502F", .35))
    k.cilindro((-1.3, 1.50, 1.04), .07, .24, mat("liso", "E0A336", .4))
    for i in range(3):
        k.cilindro((-1.35 + .06 * i, 1.50, 1.24), .010, .24, mad, rot=(6 * (i - 1), 8 * (i - 1), 0))
    # luz baixa e quente no chao da cozinha: projeta a sombra na parede
    s = k.luz('SPOT', 1500, "FFB05E", (-2.60, -1.30, .30), (.6, 1.8, 1.45), spot_size=1.6, spot_blend=.5, shadow_soft_size=.03, use_shadow=True)
    k.luz('AREA', 26, "7FA6E6", (-2.8, -3.0, 2.5), (.2, -2.4, .9), shape='DISK', size=1.0)
    k.luz('AREA', 26, "7FA6E6", (3.2, -3.0, 2.5), (.2, -2.4, .9), shape='DISK', size=1.0)
    pecas.ceu([(0, "1A2030"), (1, "1A2030")], forca=.45)
    s.name = "fogo"
    return dict(ACAB), _luzes(), None
