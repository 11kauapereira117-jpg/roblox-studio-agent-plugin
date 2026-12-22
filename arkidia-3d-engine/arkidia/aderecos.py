"""Objetos que as pessoas seguram, derrubam ou perdem. Origem no ponto de pega."""
import math

from .cidade import cadeira
from .criaturas import garfo
from .pecas import Kit, mat


def panela(k):
    m, c = mat("metal", "E2574C", .28), mat("metal", "3A3A40", .4)
    k.cilindro((0, 0, .10), .20, .20, m, .21, .012)
    k.cilindro((0, 0, .205), .185, .012, c, None, 0)
    k.anel((0, 0, .205), .205, .014, mat("metal", "E8E4DA", .25))
    k.cilindro((0, 0, .222), .20, .022, m, .185)
    k.bola((0, 0, .255), .032, c, 0, 0, 3)
    for s in (-1, 1):
        k.tubo([(s * .20, -.05, .15), (s * .27, -.04, .155), (s * .27, .04, .155), (s * .20, .05, .15)], .014, c)


def talher(k):
    garfo(k)


def chapeu(k):
    m = mat("tecido", "3F6FC0", .8)
    k.cilindro((0, 0, .01), .44, .024, m, .43)
    k.cilindro((0, 0, .14), .325, .26, m, .285, .03)
    k.cilindro((0, 0, .055), .332, .06, mat("tecido", "FFD23F", .8), .326, .004)


PECAS = {"PANELA": panela, "GARFO": talher, "CHAPEU": chapeu, "CADEIRA": cadeira}


def criar(nome):
    k = Kit("ADERECO_" + nome)
    g = k.grupo()
    PECAS[nome.split(".")[0]](k.dentro(g))
    return g


def sacola(k):
    k.caixa((0, 0, -.22), (.26, .16, .30), mat("tecido", "FFD23F", .85), .02)
    k.tubo([(-.07, 0, -.08), (-.05, 0, .0), (.05, 0, .0), (.07, 0, -.08)], .010, mat("tecido", "E08A2B", .85))
    for i in range(4):
        k.bola((-.07 + .05 * i, math.sin(i * 2) * .03, -.06), .045, mat("folha" if i % 2 else "liso", "5CA046" if i % 2 else "FF6B4A", .6), .15, i, 2)


PECAS["SACOLA"] = sacola


def fone(k):
    """Celular na mao, tela virada para o rosto (-Y)."""
    k.caixa((0, 0, .06), (.16, .026, .32), mat("liso", "15171C", .25), .008)
    k.caixa((0, -.0145, .06), (.142, .002, .29), mat("luz", "4C9BE8", forca=1.4), 0)


PECAS["FONE"] = fone
