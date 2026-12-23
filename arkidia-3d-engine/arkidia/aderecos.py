"""Objetos que as pessoas seguram, derrubam ou perdem. Origem no ponto de pega."""
import math
import random

import bpy
from mathutils import Matrix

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


NOVAS, COM_NUMERO = {}, ()                                           # preenchidos no fim do arquivo
PECAS = {"PANELA": panela, "GARFO": talher, "CHAPEU": chapeu, "CADEIRA": cadeira}


def criar(nome):
    k = Kit("ADERECO_" + nome)
    g = k.grupo()
    n = nome.split(".")
    PECAS[n[0]](k.dentro(g), *(n[1:] if n[0] in COM_NUMERO else ()))
    if n[0] in NOVAS:
        fundir(g)
    return g


def fundir(g):
    """Uma malha por grupo movel: um carro inteiro sao tres desenhos, nao trinta."""
    for e in [g, *[q for q in g.children_recursive if q.type == 'EMPTY']]:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.update()
        obs = []
        for o in [q for q in g.children_recursive if q.type != 'EMPTY']:
            p = o.parent
            while p != g and not p.name.startswith("Roda"):
                p = p.parent
            if p == e:
                obs.append(o)
                o.select_set(True)
        if not obs:
            continue
        bpy.context.view_layer.objects.active = next(o for o in obs if o.type == 'MESH')
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        M = e.matrix_world.inverted() @ o.matrix_world
        o.parent, o.matrix_parent_inverse = e, Matrix.Identity(4)
        o.matrix_basis = Matrix.Identity(4)
        o.data.transform(M)
        o.select_set(False)


def microfone(k):
    """Microfone de pedestal: base no chao, capsula a 1,38 m."""
    pr = mat("liso", "2A2A34", .4)
    k.cilindro((0, 0, .02), .17, .04, pr, lados=12), k.cilindro((0, 0, .66), .018, 1.28, pr, lados=6), k.cilindro((0, .03, 1.32), .032, .17, pr, .026, rot=(35, 0, 0), lados=8), k.bola((0, .085, 1.40), .055, mat("metal", "C8CCD4", .35), 0, 0, 2)


def sacola(k):
    k.caixa((0, 0, -.22), (.26, .16, .30), mat("tecido", "FFD23F", .85), .02)
    k.tubo([(-.07, 0, -.08), (-.05, 0, .0), (.05, 0, .0), (.07, 0, -.08)], .010, mat("tecido", "E08A2B", .85))
    for i in range(4):
        k.bola((-.07 + .05 * i, math.sin(i * 2) * .03, -.06), .045, mat("folha" if i % 2 else "liso", "5CA046" if i % 2 else "FF6B4A", .6), .15, i, 2)


PECAS["SACOLA"] = sacola
PECAS["MIC"] = microfone


def fone(k):
    """Celular na mao, tela virada para o rosto (-Y)."""
    k.caixa((0, 0, .06), (.16, .026, .32), mat("liso", "15171C", .25), .008)
    k.caixa((0, -.0145, .06), (.142, .002, .29), mat("luz", "4C9BE8", forca=1.4), 0)


PECAS["FONE"] = fone


# ---- perfil adulto -------------------------------------------------------------------------------------------

def cel(k):
    """Celular: tela para quem segura (+Y e o corpo de quem segura com o gesto celular)."""
    k.caixa((0, 0, .05), (.105, .016, .215), mat("liso", "15171C", .2), .007)
    k.caixa((0, .0088, .05), (.094, .002, .198), mat("luz", "57C7E8", forca=1.6), 0)
    k.caixa((.025, -.010, .12), (.036, .006, .036), mat("liso", "2B2F38", .2), .004)


def controle(k):
    c = mat("liso", "F1F2F4", .35)
    k.caixa((0, 0, 0), (.17, .075, .04), c, .016)
    for s in (-1, 1):
        k.caixa((s * .075, .03, -.012), (.05, .11, .042), c, .02, (0, 0, s * 14))
        k.cilindro((s * .035, .010, .027), .013, .022, mat("liso", "20242B", .5), lados=16)
    for j, h in enumerate(("E2443A", "35C46A", "3A6FC0")):
        k.cilindro((.062 + .014 * (j - 1), -.018 + .014 * (j % 2), .022), .006, .008, mat("luz", h, forca=1), lados=12)


def uniforme(k):
    """Camisa dobrada com o bone em cima."""
    k.caixa((0, 0, .03), (.34, .28, .06), mat("tecido", "C8352B", .85), .025)
    k.caixa((0, 0, .075), (.32, .26, .035), mat("tecido", "23262E", .85), .015)
    k.caixa((0, -.10, .094), (.12, .05, .006), mat("liso", "F3C23C", .6), .002)
    k.bola((0, .03, .125), (.115, .125, .085), mat("tecido", "C8352B", .8), 0, 0, 3)
    k.caixa((0, -.12, .105), (.17, .12, .014), mat("tecido", "F3C23C", .8), .006)


def caixa(k):
    k.caixa((0, 0, .17), (.44, .36, .34), mat("liso", "C99A62", .85), .012)
    k.caixa((0, 0, .17), (.07, .364, .344), mat("liso", "E8D2A8", .5), .004)


def pizza(k):
    for j in range(3):
        k.caixa((0, 0, .03 + .058 * j), (.42, .42, .052), mat("liso", "F1E4CC", .8), .006, (0, 0, 3 * j - 3))
        k.caixa((0, -.211, .03 + .058 * j), (.30, .004, .030), mat("liso", "D8432C", .6), 0, (0, 0, 3 * j - 3))
    k.cilindro((0, 0, .178), .13, .004, mat("liso", "D8432C", .6), ch=0)


def bandeja(k):
    k.cilindro((0, 0, .012), .20, .018, mat("metal", "D3D6D8", .25), .215)
    for x, y, c in ((-.07, .04, "FF9A3C"), (.08, .03, "FF5A7A"), (0, -.08, "4FD0C0")):
        k.cilindro((x, y, .09), .032, .14, mat("liso", c, .1), .042, lados=18)
        k.cilindro((x + .012, y, .18), .004, .13, mat("liso", "FFFFFF", .5), lados=6)
        k.cilindro((x - .03, y, .155), .028, .008, mat("liso", "F2C22E", .5), rot=(80, 0, 30), lados=14)


def bola(k):
    k.bola((0, 0, 0), .125, mat("liso", "F4F4F2", .4), 0, 0, 4)
    for j in range(12):
        a, z = j * 2.4, 1 - 2 * (j + .5) / 12
        r = math.sqrt(1 - z * z)
        k.bola((.092 * r * math.cos(a), .092 * r * math.sin(a), .092 * z), .042, mat("liso", "20242B", .5), 0, 0, 2)


def conta(k):
    """Nota comprida do restaurante."""
    b, t = mat("liso", "FBFAF4", .8), mat("liso", "3A3F48", .8)
    k.folha([[(x, -.02 * math.sin(z * 9), z) for x in (-.055, 0, .055)] for z in (.10, .04, -.02, -.08, -.14, -.20, -.26)], b, .003)
    for j in range(8):
        for q in (-1, 1):
            k.caixa((-.012, -.02 * math.sin((.075 - .036 * j) * 9) + q * .004, .075 - .036 * j), (.06 - .012 * (j % 3), .002, .006), t, 0)


def livro(k):
    k.caixa((0, 0, .02), (.24, .32, .05), mat("liso", "7A2A2A", .6), .008)
    k.caixa((.008, 0, .02), (.235, .30, .038), mat("liso", "F4EAD0", .8), .004)
    k.caixa((0, 0, .046), (.10, .10, .004), mat("metal", "D9B26A", .3), 0, (0, 0, 45))


def prova(k):
    """Folha de prova com nota, virada para quem segura e para a camera."""
    k.caixa((0, 0, .09), (.21, .004, .29), mat("liso", "FBFAF4", .8), 0)
    for s in (-1, 1):
        for j in range(5):
            k.caixa((-.01, s * .003, .16 - .035 * j), (.15 - .02 * (j % 2), .001, .008), mat("liso", "5A6270", .8), 0)
        k.anel((.055, s * .004, .195), .026, .0035, mat("liso", "D8322C", .5), (90, 0, 0))


def varinha(k):
    k.cilindro((0, 0, .12), .011, .36, mat("madeira", "4A2C1C", .5), .005, 0, lados=10)
    k.cilindro((0, 0, -.03), .016, .09, mat("madeira", "7A4A2C", .5), lados=12)
    k.bola((0, 0, .31), .024, mat("luz", "FFE89A", forca=3), 0, 0, 2)


def dinheiro(k):
    for j in range(5):
        k.caixa((0, 0, .014 + .026 * j), (.20, .095, .023), mat("liso", "5FA56A", .8), .003, (0, 0, 7 * math.sin(j * 2)))
        k.caixa((0, 0, .014 + .026 * j), (.045, .098, .0245), mat("liso", "F1E9D0", .8), 0, (0, 0, 7 * math.sin(j * 2)))


def chave(k):
    k.caixa((0, 0, .02), (.05, .016, .075), mat("liso", "17191E", .3), .008)
    k.anel((0, 0, .075), .022, .004, mat("metal", "D9D6CF", .2), (90, 0, 0))
    k.caixa((0, 0, -.045), (.014, .005, .06), mat("metal", "D9D6CF", .2), .002)


def onda(k):
    """Duplicacao: dois aneis e uma chuva de cubinhos de luz que abrem em volta do corpo."""
    c, b, r = mat("luz", "4FE3FF", forca=2.6), mat("luz", "E8FCFF", forca=2.6), random.Random(3)
    for z, R in ((.06, .62), (1.05, .74), (1.85, .55)):
        k.anel((0, 0, z), R, .012, c)
    for j in range(34):
        a, R, q = j * 2.4, r.uniform(.5, .95), r.uniform(.018, .046)
        k.caixa((R * math.cos(a), R * math.sin(a), r.uniform(.05, 2.0)), (q, q, q * r.uniform(1, 3)), b if j % 3 else c, 0)


def _roda(k, x, y, r, larg=.20, cor="1A1B1F"):
    e = k.grupo((x, y, r))
    e.name, e["raio"] = "Roda", r
    g = k.dentro(e)
    g.cilindro((0, 0, 0), r, larg, mat("liso", cor, .75), ch=.04, rot=(0, 90, 0), lados=32)
    for s in (-1, 1):
        g.cilindro((s * larg * .48, 0, 0), r * .64, .03, mat("metal", "CFD3D8", .22), ch=.008, rot=(0, 90, 0), lados=28)
        for j in range(5):
            a = j * 2 * math.pi / 5
            g.caixa((s * (larg * .52 + .004), r * .34 * math.sin(a), r * .34 * math.cos(a)), (.02, r * .16, r * .56), mat("liso", "2A2D33", .4), .006, (-math.degrees(a), 0, 0))


CORES_CARRO = ("F1ECE3", "2E4F7A", "E0A33A", "3E7A56", "8A8F98", "A83A32", "1F2228", "D98A6A")


def carro(k, n="0"):
    """Compacto de rua, 3.9 m, frente para -Y. O ultimo numero escolhe a cor; 9 e taxi."""
    n = int(n)
    la = mat("liso", "F2C22E" if n == 9 else CORES_CARRO[n % len(CORES_CARRO)], .2)
    vi, pr = mat("liso", "18242C", .06), mat("liso", "1B1C20", .6)
    k.caixa((0, 0, .55), (1.72, 3.9, .52), la, .17, seg=5)
    k.caixa((0, .18, 1.02), (1.50, 2.2, .62), la, .22, seg=5, topo=.80)
    k.caixa((0, .18, 1.03), (1.24, 2.27, .40), vi, .09, topo=.82)
    k.caixa((0, .18, 1.03), (1.535, 1.76, .40), vi, .09, topo=.82)
    k.caixa((0, .26, 1.02), (1.54, .08, .50), la, .02, topo=.84)
    for s in (-1, 1):
        k.caixa((0, s * 1.92, .40), (1.62, .16, .20), pr, .05)
        for q in (-1, 1):
            k.caixa((q * .60, s * 1.94, .64), (.34, .05, .13), mat("luz", "FFF4DC" if s < 0 else "D8322A", forca=1.0), .02)
            _roda(k, q * .78, s * 1.22, .32)
        k.caixa((s * .93, -.62, .92), (.16, .10, .11), la, .03)
    if n == 9:
        k.caixa((0, .18, 1.40), (.62, .20, .17), mat("luz", "FFF4DC", forca=.9), .03)
        k.texto("TAXI", (0, .07, 1.40), .13, mat("liso", "17181C", .5))


def carrao(k):
    """Conversivel esportivo original, 4.5 m, frente para -Y. Banco do motorista em (.40, .32): sentar, modo dirigir, z = .05."""
    la, pr, vi = mat("liso", "F0531C", .12), mat("liso", "17181C", .45), mat("liso", "7FA3B0", .04)
    co, cr = mat("tecido", "EADBC2", .55), mat("metal", "D9DCE0", .15)
    k.caixa((0, .1, .12), (1.80, 4.2, .10), pr, .03)
    for s in (-1, 1):
        k.caixa((s * .87, .12, .50), (.17, 2.1, .44), la, .07, seg=5)                          # portas e laterais
        k.caixa((s * .87, .12, .36), (.19, 1.7, .07), pr, .02)
        k.caixa((s * .79, -1.42, .47), (.36, 1.55, .42), la, .16, seg=6)                        # para-lamas
        k.caixa((s * .77, 1.52, .53), (.44, 1.45, .52), la, .19, seg=6)
        k.caixa((s * .97, -.62, .80), (.20, .10, .12), la, .04)
        k.caixa((s * .56, -2.17, .50), (.42, .06, .055), mat("luz", "F4FBFF", forca=3.0), .015, (0, s * 8, 0))
        k.caixa((s * .52, 2.24, .62), (.66, .05, .045), mat("luz", "FF2E22", forca=2.6), .012)
        for y in (-1.38, 1.42):
            _roda(k, s * .84, y, .36, .24)
        k.cilindro((s * .45, 2.26, .27), .055, .10, cr, rot=(90, 0, 0), lados=20)
        # bancos
        k.caixa((s * .40, .30, .27), (.60, .62, .22), co, .06, seg=5)
        k.caixa((s * .40, .68, .64), (.58, .16, .74), co, .07, (-14, 0, 0), 5)
        k.caixa((s * .40, .80, 1.05), (.30, .11, .20), co, .05, (-14, 0, 0), 5)
        k.tubo([(s * .22, 1.0, .75), (s * .22, .98, 1.12), (s * .58, .98, 1.12), (s * .58, 1.0, .75)], .025, cr)
    k.caixa((0, -1.52, .50), (1.36, 1.42, .34), la, .13, (3.5, 0, 0), 6)                         # capo
    k.caixa((0, -1.50, .672), (.30, 1.16, .02), mat("liso", "FFF1DC", .2), .008, (3.5, 0, 0))
    k.caixa((0, -2.12, .32), (1.62, .20, .24), pr, .06)
    k.caixa((0, 1.62, .60), (1.24, 1.26, .42), la, .16, (-2, 0, 0), 6)
    k.caixa((0, 1.60, .822), (.30, 1.1, .02), mat("liso", "FFF1DC", .2), .008, (-2, 0, 0))
    k.caixa((0, 2.12, .98), (1.66, .30, .045), la, .02, (8, 0, 0))
    for s in (-1, 1):
        k.caixa((s * .60, 2.08, .88), (.05, .16, .18), pr, .01)
    k.caixa((0, 2.18, .34), (1.62, .16, .26), pr, .05)
    k.caixa((0, -.80, .66), (1.56, .22, .20), pr, .05)                                          # painel
    k.caixa((0, .20, .30), (.18, 1.0, .20), pr, .04)
    k.caixa((0, -.86, .93), (1.42, .025, .42), vi, .01, (-34, 0, 0))                            # para-brisa baixo
    k.tubo([(-.76, -.92, .74), (-.70, -.70, 1.09), (.70, -.70, 1.09), (.76, -.92, .74)], .022, cr, suave=False)
    k.anel((.40, -.46, .80), .165, .020, pr, (62, 0, 0))
    k.cilindro((.40, -.56, .76), .025, .22, pr, rot=(62, 0, 0), lados=12)


def moto(k, n="0"):
    """Moto urbana, 2 m, frente para -Y. Piloto: sentar, modo moto, z = .33, em y = +.22. MOTO.1 leva o bau de entrega."""
    la, pr, cr = mat("liso", "D8432C" if n == "1" else "2E5FC2", .18), mat("liso", "1B1C20", .5), mat("metal", "BFC4C9", .22)
    for y in (-.68, .68):
        _roda(k, 0, y, .31, .13)
    k.caixa((0, .02, .46), (.26, .50, .34), mat("metal", "7E848B", .35), .05)
    k.caixa((0, -.16, .76), (.26, .52, .22), la, .09, (8, 0, 0), 6)
    k.caixa((0, .40, .765), (.27, .74, .09), pr, .04, (-3, 0, 0), 5)
    k.caixa((0, .74, .70), (.16, .34, .12), la, .05, (-14, 0, 0), 5)
    k.caixa((0, .92, .72), (.13, .04, .06), mat("luz", "FF2E22", forca=2.0), .01)
    for s in (-1, 1):
        k.tubo([(s * .09, -.68, .31), (s * .09, -.52, .72), (s * .08, -.44, .98)], .022, cr, suave=False)
        k.tubo([(s * .05, -.44, .99), (s * .20, -.40, 1.03), (s * .34, -.30, 1.01)], .016, pr)
        k.tubo([(s * .07, .68, .31), (s * .07, .20, .42)], .022, pr, suave=False)
        k.cilindro((s * .20, -.04, .34), .02, .16, pr, rot=(0, 90, 0), lados=10)
        k.tubo([(s * .30, -.40, 1.02), (s * .33, -.44, 1.16)], .008, pr, suave=False)
        k.caixa((s * .33, -.45, 1.19), (.13, .02, .08), pr, .01)
    k.tubo([(.14, 0, .30), (.17, .45, .28), (.18, .86, .36)], .042, cr)
    k.bola((0, -.62, .90), (.13, .10, .13), la, 0, 0, 3)
    k.cilindro((0, -.72, .90), .085, .03, mat("luz", "FFF6E0", forca=2.5), rot=(90, 0, 0), lados=20)
    k.caixa((0, -.70, .66), (.13, .40, .05), la, .02, (-14, 0, 0))
    if n == "1":
        k.caixa((0, .86, 1.03), (.46, .46, .46), la, .04)
        k.caixa((0, .86, 1.25), (.48, .48, .05), pr, .015)
        k.texto("PIZZA", (0, 1.10, 1.05), .13, mat("liso", "FFF6E0", .5), (90, 0, 180))
        for s in (-1, 1):
            k.texto("PIZZA", (s * .235, .86, 1.05), .13, mat("liso", "FFF6E0", .5), (90, 0, s * 90))


COM_NUMERO = ("CARRO", "MOTO")
NOVAS = dict(CEL=cel, LIVRO=livro, PROVA=prova, VARINHA=varinha, CONTROLE=controle, UNIFORME=uniforme, CAIXA=caixa, PIZZA=pizza, BANDEJA=bandeja, BOLA=bola, CONTA=conta, DINHEIRO=dinheiro, CHAVE=chave, ONDA=onda,
             CARRO=carro, CARRAO=carrao, MOTO=moto)
PECAS.update(NOVAS)
