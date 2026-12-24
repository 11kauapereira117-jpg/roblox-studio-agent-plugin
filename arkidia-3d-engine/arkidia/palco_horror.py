"""Cenarios, objetos e expressoes do perfil ARKIDIA HORROR. quarto18: quarto do Lucas no dia do aniversario (hora: manha, atual, noite)."""
import math
import random

import bpy

from . import adulto, casa, pecas
from .pecas import mat

_r = adulto._r
for _n, _k in dict(medo=_r(1.35, sobr=(.66, .60, .42), boca="dentes", abre=1.24, iris=.052), grito=_r(1.3, sobr=(.56, .58, .44), boca="grito", abre=1.2, iris=.052),
                   esforco=_r(.55, -.30, sobr=(.22, .32, .44), boca="dentes"), triste=_r(.40, .26, sobr=(.56, .46, .30), boca="triste"), vidrado=_r(1.25, sobr=(.42, .46, .38), boca="sorriso", iris=.050)).items():
    adulto.CARAS.setdefault(_n, _k)
adulto.ELENCO["PAI_A"] = adulto._ficha("PAI_A", corte="curto", **(dict(pele="CF9670", sobrancelha="2E221C", cor_cabelo="4A423C", iris="3A2A1E", camisa="7F9BB8", manga="7F9BB8", tec_manga="tecido", calca="2E3440", tec_calca="tecido", tenis="3A281E",
                                                                    detalhe="6B4630", sola="1C130F", pecas=[("gola", "7F9BB8"), ("bigode", "3E342E")])))
adulto.figurino.FICHAS["PAI_A"] = adulto.ELENCO["PAI_A"]


def _porta_aberta(k, x, y, cor, mad):
    """Porta na parede esquerda, aberta para dentro do quarto, com o corredor claro atras."""
    for s in (-1, 1):
        k.caixa((x, y + s * .52, 1.06), (.20, .09, 2.12), mad, .012)
    k.caixa((x, y, 2.14), (.20, 1.13, .10), mad, .012)
    g = k.dentro(k.grupo((x + .08, y + .47, 0), -72))
    g.caixa((0, -.46, 1.04), (.045, .92, 2.04), cor, .010)
    for z, h in ((.55, .78), (1.50, .82)):
        g.caixa((.025, -.46, z), (.012, .62, h), mad, .010)
    g.bola((.055, -.84, 1.0), .032, mat("metal", "B9B2A2", .3))
    g.cilindro((.03, -.84, 1.0), .012, .05, mat("metal", "B9B2A2", .3), rot=(0, 90, 0))


def quarto18(hora):
    """4,6 x 5,0 m. Porta na parede esquerda (y -.3), janela na direita, cama no fundo a direita, mesa no fundo a esquerda."""
    k = pecas.Kit("QUARTO18")
    B = hora != "atual"
    tom = (lambda b, a: b) if B else (lambda b, a: a)
    par, cr, mad = mat("reboco", tom("8A8F8A", "7FA0B8"), .92, .6, tom("7B817D", "6F90AA")), mat("liso", tom("D9D3C6", "F1E3C8"), .6), mat("madeira", tom("5A4030", "8A5531"), .5)
    esc = mat("madeira", tom("3A2A21", "6B4028"), .45)
    X0, X1, Y0, Y1, H, PY = -2.3, 2.3, -4.6, 1.9, 2.9, -.30
    k.caixa((0, (Y0 + Y1) / 2, -.05), (X1 - X0, Y1 - Y0, .10), mat("tabua", tom("7A5A41", "A5683C"), .42, 1, tom("2A1C14", "3B2212")), 0)
    k.caixa((0, Y1 + .08, H / 2), (X1 - X0 + .3, .16, H), par, 0)
    k.caixa((0, Y0 - .08, H / 2), (X1 - X0 + .3, .16, H), par, 0)
    k.caixa((0, (Y0 + Y1) / 2, H + .04), (X1 - X0, Y1 - Y0, .08), mat("liso", tom("A9A69E", "D8D0C0"), .95), 0)
    for a, b in ((Y0, PY - .5), (PY + .5, Y1)):                              # parede esquerda com o vao da porta
        k.caixa((X0 - .08, (a + b) / 2, H / 2), (.16, b - a, H), par, 0)
        k.caixa((X0 + .02, (a + b) / 2, .07), (.03, b - a - .06, .14), cr, .008)
    k.caixa((X0 - .08, PY, (H + 2.12) / 2), (.16, 1.0, H - 2.12), par, 0)
    _porta_aberta(k, X0 - .04, PY, mat("liso", tom("CFC8BA", "E9DEC8"), .5), cr)
    k.caixa((X0 - 1.25, PY, -.05), (2.2, 3.4, .10), mat("tabua", tom("6E5039", "A5683C"), .42, 1, "2A1C14"), 0)      # corredor
    k.caixa((X0 - 1.55, PY, H / 2), (.12, 3.4, H), mat("reboco", tom("A39B8B", "D9B98A"), .9), 0)
    k.quadro((X0 - 1.47, PY + .1, 1.62), .46, .60, esc, mat("reboco", "7C8A86", .7, 2, "B7A88C"), (0, 0, 90))
    k.caixa((0, Y1 - .02, .07), (X1 - X0, .03, .14), cr, .008)
    JY, JZ, JW, JH = .10, 1.55, 1.35, 1.25                                     # janela na parede direita
    for a, b in ((Y0, JY - JW / 2), (JY + JW / 2, Y1)):
        k.caixa((X1 + .08, (a + b) / 2, H / 2), (.16, b - a, H), par, 0)
    k.caixa((X1 + .08, JY, (JZ - JH / 2) / 2), (.16, JW, JZ - JH / 2), par, 0)
    k.caixa((X1 + .08, JY, (H + JZ + JH / 2) / 2), (.16, JW, H - JZ - JH / 2), par, 0)
    k.caixa((X1 + .30, JY, JZ), (.02, JW + .6, JH + .6), mat("luz", {"noite": "16233F"}.get(hora, tom("DCE8F2", "BFE3FF")), forca={"noite": .5}.get(hora, 1.5)), 0)
    for s in (-1, 1):
        k.caixa((X1 + .02, JY + s * JW / 2, JZ), (.12, .07, JH + .14), cr, .01)
        k.caixa((X1 + .02, JY, JZ + s * JH / 2), (.12, JW + .14, .07), cr, .01)
    k.caixa((X1 + .04, JY, JZ), (.04, .045, JH), cr, .006)
    k.caixa((X1 + .04, JY, JZ + .1), (.04, JW, .035), cr, .006)
    cort = mat("tecido", tom("5E6A70", "C96A4A"), .95)
    k.cilindro((X1 - .08, JY, JZ + JH / 2 + .22), .014, JW + 1.1, esc, rot=(90, 0, 0))
    for s in (-1, 1):
        for i in range(7):
            k.cilindro((X1 - .08 + .018 * (i % 2), JY + s * (JW / 2 + .02 + .058 * i), 1.42), .036, 1.95, cort, lados=10)
    # cama
    lc, lb = mat("tecido", tom("33465A", "3A6FC0"), .95), mat("tecido", tom("C9C4B8", "F4EAD6"), .95)
    k.caixa((1.42, 1.02, .20), (1.50, 1.62, .22), esc, .02)
    k.caixa((1.42, 1.02, .42), (1.46, 1.60, .24), lb, .07, seg=5)
    k.caixa((1.50, .72, .55), (1.40, 1.05, .13), lc, .06, (3, -2, 4), 5)
    k.caixa((.86, .60, .47), (.34, .80, .16), lc, .07, (0, 24, 8), 5)
    k.caixa((1.45, 1.86, .70), (1.56, .07, 1.02), esc, .02)
    k.caixa((1.38, 1.55, .62), (.78, .40, .17), lb, .08, (16, 0, -5), 5)
    # mesa, tela, cadeira
    k.caixa((-1.25, 1.52, .74), (1.60, .66, .05), mad, .01)
    for x in (-1.98, -.52):
        k.caixa((x, 1.52, .36), (.05, .60, .72), esc, .008)
    k.caixa((-1.25, 1.68, 1.12), (.92, .035, .52), mat("liso", "101216", .3), .012)
    k.caixa((-1.25, 1.660, 1.12), (.88, .006, .48), mat("luz", tom("20384C", "3A7FB8"), forca=.6), 0)
    k.cilindro((-1.25, 1.70, .84), .025, .16, mat("metal", "3A3D44", .4))
    k.caixa((-1.25, 1.36, .775), (.44, .14, .02), mat("liso", "1A1C21", .5), .006)
    rnd = random.Random(3)
    k.caixa((-1.25, 1.78, 1.86), (1.50, .22, .035), mad, .006)
    x = -1.95
    while x < -.95:
        w, h = rnd.uniform(.03, .06), rnd.uniform(.18, .27)
        k.caixa((x + w / 2, 1.78, 1.88 + h / 2), (w * .92, .16, h), mat("liso", rnd.choice(tom(("6E3A32", "3C5750", "9A7A48", "34465C", "B8AE98"), ("B8402E", "2F9C6A", "E0A336", "3C5F8C", "EAD9B6"))), .6), .004)
        x += w + .002
    k.bola((-.72, 1.76, 1.97), .09, mat("liso", tom("8C4A36", "E2572B"), .55))
    k.quadro((.05, 1.885, 1.72), .52, .74, esc, mat("reboco", tom("4C5F66", "2F9CC0"), .7, 2, tom("A8794E", "F2B632")))
    k.quadro((-2.285, 1.05, 1.60), .40, .52, esc, mat("reboco", tom("6B5A4C", "D98A4E"), .7, 2, tom("8FA09A", "3F7F74")), (0, 0, 90))
    k.caixa((-.35, -.75, .008), (2.5, 1.9, .016), mat("tecido", tom("4A4E4C", "2F6B62"), .97), .006)
    # aniversario: faixa de bandeirinhas e balooes presos na cabeceira
    cores = tom(("8E4438", "B08A4A", "4A6670", "8A8578"), ("E2572B", "F2C22E", "3A9FD0", "7A4FC0"))
    for i in range(13):
        u = i / 12
        x, z = -2.15 + 4.3 * u, 2.62 - .34 * math.sin(math.pi * u)
        k.caixa((x, 1.86, z - .10), (.20, .008, .22), mat("tecido", cores[i % 4], .9), 0, (0, 45 * 0, 0), topo=.02)
    k.tubo([(-2.2 + 4.4 * i / 16, 1.868, 2.635 - .34 * math.sin(math.pi * i / 16)) for i in range(17)], .006, cr)
    for i, (x, y, z) in enumerate(((.52, 1.62, 1.86), (.74, 1.70, 2.10), (.36, 1.72, 2.16))):
        k.bola((x, y, z), (.135, .135, .165), mat("liso", cores[i], .28))
        k.tubo([(x, y, z - .165), (x * .6 + .4, y + .05, 1.4), (.70, 1.82, 1.02)], .003, cr)
    # luz
    if hora == "noite":
        k.luz('AREA', 60, "7F9FE0", (X1 - .05, JY, JZ), (-.6, -.6, .6), shape='RECTANGLE', size=JW, size_y=JH)
        k.luz('POINT', 14, "FFB266", (-.5, 1.4, 1.1), shadow_soft_size=.12)
        pecas.ceu([(0, "141A2A"), (1, "141A2A")], forca=.4)
    else:
        k.luz('SPOT', tom(3200, 1500), tom("FFD9A8", "FFE9C8"), (4.6, JY + .9, 3.1), (-1.0, -.75, .5), spot_size=.62, spot_blend=.25, shadow_soft_size=.05)
        k.luz('AREA', tom(260, 230), tom("C6DBF0", "E4F1FF"), (X1 - .05, JY, JZ), (-1.0, -.6, .9), shape='RECTANGLE', size=JW, size_y=JH)
        k.luz('AREA', tom(58, 150), tom("B9C6D8", "FFF0DC"), (.3, Y0 + .9, 2.6), (0, .4, .9), shape='DISK', size=1.8)
        k.luz('POINT', tom(30, 40), "FFC890", (X0 - .75, PY + .2, 2.2), shadow_soft_size=.15)
        pecas.ceu([(0, "8FA6BC"), (1, "B9CBDA")], forca=.8)
    aj = dict(exposicao=tom(.42, .55), look="AgX - Medium High Contrast", acab=dict(brilho=.16, limiar=1.25, vinheta=tom(.46, .28), sat=tom(.92, 1.12)))
    return aj, casa._luzes(), None


def bolo(k):
    cr, ch = mat("liso", "EFE6D6", .5), mat("liso", "4A2A1E", .5)
    k.cilindro((0, 0, .008), .175, .016, mat("liso", "D8DCE0", .25))
    k.cilindro((0, 0, .066), .130, .10, ch, ch=.012)
    k.cilindro((0, 0, .122), .133, .028, cr, ch=.012)
    for i in range(9):
        a = 2 * math.pi * i / 9
        k.bola((.112 * math.cos(a), .112 * math.sin(a), .146), .017, cr)
    v = mat("liso", "A8322A", .5)
    k.texto("18", (0, .0, .190), .125, v, prof=.012)
    k.bola((-.036, 0, .262), (.006, .006, .013), mat("luz", "FFB648", forca=9))
    k.bola((.040, 0, .262), (.006, .006, .013), mat("luz", "FFB648", forca=9))


def prato(k):
    k.cilindro((0, 0, .008), .175, .016, mat("liso", "D8DCE0", .25))


def coleira(k):
    """A coleira da SOMBRA (mesma cor e guizo), aberta no chao."""
    v = mat("tecido", "8E1F1B", .6)
    k.anel((0, 0, .02), .115, .020, v)
    k.bola((0, -.125, .024), .026, mat("metal", "E0B23C", .25))
    k.caixa((.0, .118, .024), (.05, .02, .045), mat("metal", "B9B2A2", .3), .004)


def armario(k):
    m, e = mat("madeira", "6B4630", .5), mat("liso", "050507", .9)
    k.caixa((0, .30, 1.06), (1.24, .04, 2.12), e, 0)
    for x in (-.60, .60):
        k.caixa((x, .02, 1.06), (.05, .60, 2.12), m, .008)
    k.caixa((0, .02, 2.14), (1.32, .66, .07), m, .01)
    k.caixa((0, .02, .05), (1.24, .60, .10), m, .01)


def porta_arm(k, lado):
    """Origem na dobradica; lado -1 (esquerda) ou 1 (direita)."""
    s, m = -float(lado), mat("madeira", "7C5338", .5)
    k.caixa((s * .287, 0, 1.08), (.572, .035, 1.98), m, .008)
    for z, h in ((.62, .78), (1.56, .80)):
        k.caixa((s * .287, -.02, z), (.42, .012, h), mat("madeira", "6B4630", .5), .01)
    k.bola((s * .51, -.045, 1.06), .026, mat("metal", "D8B15A", .25))


def moldura(k):
    k.quadro((0, 0, .26), .36, .48, mat("madeira", "3A2A21", .45), mat("liso", "9FB7B0", .8))


PECAS = {"BOLO": bolo, "PRATO": prato, "COLEIRA": coleira, "ARMARIO": armario, "PORTA_ARM_E": lambda k: porta_arm(k, -1), "PORTA_ARM_D": lambda k: porta_arm(k, 1), "MOLDURA": moldura}
CENARIOS = {"quarto18": quarto18}
ATOR = {"quarto18_manha": ((26, "FFE2C0", .9), (24, "BFD6FF", .7)), "quarto18_atual": ((16, "FFF0DC", 1), (30, "DCEBFF", .9)), "quarto18_noite": ((9, "FFCFA0", .6), (18, "7FA6E6", .5))}

from . import palco_sombra  # noqa: E402,F401  conceitos A, B e C
