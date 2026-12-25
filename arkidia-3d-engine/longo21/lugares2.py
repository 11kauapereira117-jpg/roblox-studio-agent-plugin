"""Mais lugares do motor longo V2.1: quintal (garagem, casa, cerca e vizinho), sala_aula, refeitorio e escritorio. Telhado da garagem e cerca sao objetos vivos (coisas.gd: placa, ripa), porque quebram em cena."""
from lugares import *
import lugares as _l


def telhado(x0, x1, z0, z1, y, alt, cor, sobra=.45):            # duas aguas, cumeeira no eixo x
    zm = (z0 + z1) / 2; a, b, c, d = x0 - sobra, x1 + sobra, z0 - sobra, z1 + sobra
    malha([(a, y, c), (b, y, c), (b, y, d), (a, y, d), (a, y + alt, zm), (b, y + alt, zm)], [(3, 2, 5, 4), (1, 0, 4, 5), (0, 3, 4), (2, 1, 5), (0, 1, 2, 3)], "liso:" + cor)
    for i in range(1, 5): u = i / 5; cx(((a + b) / 2, y + alt * u + .02, d + (zm - d) * u), (b - a, .035, .06), "liso:" + cor, bev=0)
    cx(((a + b) / 2, y + alt + .03, zm), (b - a + .1, .14, .22), "liso:F6EBD6", bev=.03); cx(((a + b) / 2, y - .04, d), (b - a, .16, .08), "liso:F6EBD6", bev=.02)


def janela(x, y, z, w=1.3, h=1.3, flor=True):
    cr = "liso:F8F0DF"; caixas([((x, y, z + .03), (w + .2, h + .2, .12))], cr); caixas([((x, y, z + .08), (w, h, .08))], "vidro:6FAFC8"); caixas([((x, y, z + .13), (.06, h, .05)), ((x, y + .1, z + .13), (w, .06, .05)), ((x, y - h / 2 - .14, z + .16), (w + .4, .09, .34))], cr)
    if flor: cx((x, y - h / 2 - .02, z + .24), (w * .9, .18, .22), "madeira:9C5F38"); [bola((x + a * w * .36, y - h / 2 + .13, z + .24), .13, "folha:" + c, sub=1) for a, c in ((-1, "5BA257"), (-.5, "E4573D"), (0, "5BA257"), (.5, "F0B93A"), (1, "5BA257"))]


def morada(x0, x1, z0, z1, h, cor, teto, porta, px, jan):
    cx(((x0 + x1) / 2, h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), "fachada:" + cor, bev=0); cx(((x0 + x1) / 2, .16, (z0 + z1) / 2), (x1 - x0 + .14, .32, z1 - z0 + .14), "liso:A8958A", bev=0); telhado(x0, x1, z0, z1, h, 1.9, teto)
    cr = "liso:F8F0DF"; cx((px, 1.22, z1 + .04), (1.42, 2.44, .16), cr); cx((px, 1.16, z1 + .10), (1.10, 2.14, .10), "madeira:" + porta); [cx((px + a, y, z1 + .155), (.40, .66, .02), "madeira:" + porta) for a in (-.25, .25) for y in (.62, 1.56)]; bola((px + .42, 1.12, z1 + .19), .045, "metal:E8B04A", sub=2)
    cx((px, .08, z1 + .62), (1.9, .16, 1.1), "liso:D8C8B0", bev=.03); cx((px, 2.62, z1 + .52), (1.9, .10, 1.0), "liso:" + teto, bev=.03); [cil((px + a, 1.35, z1 + .92), .045, .045, 2.46, cr, bev=0, lados=10) for a in (-.82, .82)]; cx((px, .172, z1 + .55), (.86, .025, .5), "tecido:B9793F")
    for x, y in jan: janela(x, y, z1)


def arbusto(x, z, r=.55, cor="5BA257"): [bola((x + a * r, .42 * r / .55 + b, z + c), r * k, "folha:" + cor, (1.1, .9, 1), .05, 2) for a, b, c, k in ((-.6, 0, 0, .8), (.5, .02, .05, .9), (0, .22, -.05, .85))]


def nuvens(l):
    for x, y, zz, k in l: [bola((x + a * k, y + b * k, zz), r * k, "nuvem:FFFFFF", (1.15, .72, .8), 0, 3) for a, b, r in ((-9, 0, 4.6), (-3, 2.4, 6.2), (4, 1.0, 5.4), (10, -.4, 3.8))]


def quintal():
    cx((2, -.05, 2), (64, .1, 44), "folha:7DB04C", bev=0); morada(-1.2, 5.2, -9.4, -5.2, 3.3, "F2D08E", "D8694A", "2F8F86", .5, ((2.9, 1.7), (4.3, 1.7))); morada(-18.4, -10.6, -9.8, -5.6, 3.3, "8FC4C4", "5A6FA8", "E4573D", -13.6, ((-11.7, 1.7), (-16.0, 1.7), (-17.4, 1.7)))
    # garagem aberta na frente; o telhado (placas) entra em cena como objeto
    w = "fachada:E9DDBF"; cx((-4.6, 1.5, -9.3), (6.2, 3.0, .16), w, bev=0); [cx((x, 1.5, -6.8), (.16, 3.0, 5.0), w, bev=0) for x in (-7.62, -1.58)]; cx((-4.6, .01, -6.8), (6.0, .06, 5.0), "liso:B8AEA4", bev=0); [cx((x, 1.5, -4.28), (.30, 3.04, .24), "liso:F8F0DF") for x in (-7.55, -1.65)]; cx((-4.6, .02, -1.0), (4.2, .05, 6.6), "calcada:D9CDB8", bev=0)
    cx((-6.5, 1.75, -9.08), (1.8, .06, .36), "madeira:B9793F"); [cil((-7.1 + i * .3, 1.90, -9.05), .09, .09, .24, "liso:" + c, lados=14) for i, c in enumerate(("E4573D", "F0B93A", "3E7C86", "F6EBD6", "5BA257"))]; cx((-3.0, .45, -8.9), (1.9, .9, .6), "madeira:9C5F38"); cx((-3.0, .93, -8.9), (2.0, .07, .7), "madeira:C98A4E"); cx((-3.0, 1.75, -9.19), (1.7, .9, .05), "madeira:D8B070")
    for i, a in enumerate((-.6, -.3, 0, .3, .6)): cil((-3.0 + a, 1.72, -9.13), .02, .02, .5, "metal:" + ("C9CDD6" if i % 2 else "E4573D"), bev=0, lados=8); bola((-3.0 + a, 1.98, -9.13), .06, "metal:8D93A6", sub=1)
    [cx(p, t, "tecido:" + c, bev=.02) for p, t, c in (((-7.0, .30, -8.2), (.8, .6, .7), "C99A62"), ((-7.0, .80, -8.2), (.6, .42, .5), "D9AE78"), ((-6.9, .28, -7.2), (.7, .55, .6), "C99A62"))]; cil((-2.0, .33, -7.2), .33, .33, .20, "liso:2B2740", (0, 0, math.pi / 2)); cil((-2.0, .33, -7.2), .18, .18, .22, "metal:C9CDD6", (0, 0, math.pi / 2))
    # caminho, canteiros, varal de brinquedo, casinha do cachorro
    [cil((.5 + .18 * math.sin(i * 2), .012, -3.4 + i * .95), .42, .42, .05, "liso:D8CBB4", bev=0, lados=18) for i in range(13)]; cx((3.6, .12, -4.75), (2.9, .24, .7), "folha:6B4A36", bev=0); [bola((2.35 + i * .36, .42 + .06 * (i % 2), -4.72 + .1 * (i % 3)), .20, "folha:" + ["E4573D", "5BA257", "F0B93A", "5BA257", "C56BB0"][i % 5], sub=1) for i in range(8)]
    cx((3.9, .45, -2.6), (1.0, .8, 1.1), "madeira:E8694A", bev=.02); cx((3.9, .38, -2.03), (.46, .56, .06), "liso:3A2430"); cil((3.9, .66, -2.03), .23, .23, .06, "liso:3A2430", (math.pi / 2, 0, 0), 0); malha([(3.2, .82, -3.3), (4.6, .82, -3.3), (4.6, .82, -1.85), (3.2, .82, -1.85), (3.9, 1.38, -3.3), (3.9, 1.38, -1.85)], [(0, 3, 5, 4), (2, 1, 4, 5), (3, 2, 5), (1, 0, 4), (0, 1, 2, 3)], "liso:3D5FA8"); cil((3.0, .06, -1.8), .20, .16, .12, "metal:E4573D")
    # jardim do vizinho: canteiro caprichado, anao, caixa de correio, banco
    [arbusto(x, -4.7, .5, c) for x, c in ((-11.4, "4F9450"), (-15.2, "4F9450"), (-16.6, "7DB356"), (-17.8, "4F9450"))]; [bola((-9.0 - .5 * i, .16, -3.9 + .12 * (i % 2)), .15, "folha:" + ["F0B93A", "E4573D", "C56BB0", "F6EBD6"][i % 4], sub=1) for i in range(15)]
    cil((-8.9, .16, -2.6), .16, .13, .32, "liso:3D5FA8", lados=14); bola((-8.9, .42, -2.6), .13, "liso:F0C39C", sub=2); bola((-8.9, .36, -2.52), .11, "liso:FFFFFF", (1, 1.1, .8), sub=2); cil((-8.9, .66, -2.6), .15, .01, .36, "liso:E4573D", lados=14); [cil((-13.6 + .15 * math.sin(i * 2), .012, -3.9 + i * .95), .42, .42, .05, "liso:E6DAC6", bev=0, lados=18) for i in range(13)]
    for x in (1.9, -12.2): cx((x, .55, 8.6), (.09, 1.1, .09), "madeira:9C5F38"); cx((x, 1.2, 8.6), (.30, .28, .48), "metal:" + ("E4573D" if x > 0 else "3D5FA8"), bev=.06)
    # divisas brancas do outro lado, arvores, rua e casas em frente
    caixas([((7.6, .62, -9 + i * .42), (.05, 1.0 + .08 * (i % 2), .30)) for i in range(40)] + [((7.6, y, -.7), (.09, .09, 17)) for y in (.35, .9)], "liso:F6EFE0"); caixas([((-19 + i * .42, .72, -12), (.30, 1.2 + .08 * (i % 2), .05)) for i in range(68)], "madeira:B98A5A")
    for x, z, k, c in ((-9.0, -10.6, 1.25, "5BA257"), (6.4, -10.2, 1.35, "4F9450"), (11.8, -7.5, 1.2, "7DB356"), (-18.6, 4.4, 1.0, "7DB356"), (10.6, 4.5, 1.1, "5BA257")): arvore(x, z, k, c)
    cx((2, .03, 10.4), (64, .16, 2.0), "calcada:DCCFBA", bev=0); cx((2, .0, 15), (64, .06, 7.0), "liso:7A7E90", bev=0); [cx((-28 + i * 4, .035, 15), (1.9, .02, .16), "liso:F1E8D8", bev=0) for i in range(16)]; cx((2, .03, 19.4), (64, .16, 2.0), "calcada:DCCFBA", bev=0); d = len(PECAS); cx((2, -.4, 60), (160, .5, 80), "folha:9CCB74", bev=0); cx((2, -.4, -60), (160, .5, 90), "folha:9CCB74", bev=0)
    for i, (x, c, t) in enumerate(((-17, "E9A48A", "5A6FA8"), (-7, "F3E2B8", "C9593A"), (3, "9CC2D8", "8A5A4A"), (13, "F0C98E", "3F7F78"), (23, "D9A8B8", "5A6FA8"))): cx((x, 1.9, 25), (7.4, 3.8, 5), "fachada:" + c, bev=0); telhado(x - 3.7, x + 3.7, 22.5, 27.5, 3.8, 1.9, t); [cx((x + a, 1.7, 22.45), (1.2, 1.3, .1), "vidro:6FAFC8", bev=0) for a in (-2.2, 2.2)]; cx((x, 1.1, 22.45), (1.1, 2.2, .1), "liso:7A4A32", bev=0)
    for i, (x, z, r) in enumerate(((-26, -34, 13), (-6, -40, 16), (16, -36, 13), (38, -40, 17), (-40, -30, 12), (-24, 58, 15), (8, 64, 18), (34, 58, 14))): bola((x, -4, z), r, "folha:" + ["7DB97A", "93C983"][i % 2], (1.5, .62, 1), 0, 3)
    nuvens(((-40, 34, -90, 1.0), (10, 40, -96, 1.3), (52, 32, -86, 1.0), (-30, 36, 100, 1.1), (30, 42, 104, 1.2))); FORA.extend(PECAS[d:]); del PECAS[d:]


def carteira(x, z, livro=True):
    m, me = "madeira:D9A05C", "metal:5A6FA8"; cx((x, .66, z), (.72, .045, .46), m, bev=.012); [cil((x + a, .33, z + b), .017, .017, .64, me, bev=0, lados=8) for a in (-.31, .31) for b in (-.18, .18)]; cx((x, .52, z), (.60, .10, .36), "metal:7F93C4", bev=.01)
    cx((x, .40, z + .52), (.40, .035, .38), m, bev=.012); cx((x, .74, z + .72), (.40, .22, .03), m, bev=.012); [cil((x + a, .20, z + .52 + b), .015, .015, .39, me, bev=0, lados=8) for a in (-.17, .17) for b in (-.15, .15)]; [cil((x + a, .57, z + .71), .014, .014, .36, me, bev=0, lados=8) for a in (-.17, .17)]
    if livro: cx((x + .20, .70, z - .06), (.17, .035, .23), "liso:" + R.choice(["E4573D", "3E7C86", "F0B93A", "8A6FC0"]), (0, R.uniform(-.4, .4), 0), .004)


def sala_aula():
    casa("liso:BFDDD2", "painel:F2E2C4", "piso:D9A469", "tecido:F0B93A"); cx((-1.30, 1.62, -2.16), (2.90, 1.22, .06), "madeira:9C5F38"); cx((-1.30, 1.62, -2.125), (2.74, 1.08, .02), "liso:2F6B58", bev=0); cx((-1.30, 1.00, -2.09), (2.8, .04, .12), "madeira:B9793F"); [cil((-2.1 + i * .3, 1.035, -2.08), .012, .012, .10, "liso:" + c, (0, 0, math.pi / 2)) for i, c in enumerate(("FFFFFF", "F6D36A", "F08A8A"))]
    for p, t, r in ([((-2.25 + i * .19, 1.92, -2.112), (.12, .018, .004), 0) for i in range(9)] + [((-2.30 + i * .22, 1.74, -2.112), (.15, .018, .004), 0) for i in range(6)] + [((-.55, 1.60, -2.112), (.5, .018, .004), a) for a in (0, 1.05, -1.05)]): cx((p[0] + (.12 if r > 0 else -.12 if r < 0 else 0), p[1] - (.21 if not r else 0) if t[0] == .5 else p[1], p[2]), t, "liso:F3F4EA", (0, 0, r), 0)
    cx((2.35, .78, -1.45), (1.05, .05, .60), "madeira:C98A4E"); cx((2.35, .40, -1.45), (.95, .74, .50), "madeira:9C5F38"); livros(2.0, .81, -1.5, 5); bola((2.66, 1.02, -1.5), .15, "liso:5AA7C4", sub=3); cil((2.66, .83, -1.5), .09, .07, .05, "madeira:7A4A32"); bola((2.70, 1.05, -1.38), .07, "folha:6FB86A", (1, .7, .5), 0, 2)
    for x in (-1.9, -.2, 1.5): [carteira(x, z) for z in (.05, 1.30)]
    cil((3.05, 2.15, .1), .17, .17, .04, "madeira:7A4A32", (0, 0, math.pi / 2)); cil((3.02, 2.15, .1), .145, .145, .03, "liso:F8F0DF", (0, 0, math.pi / 2))
    # fundo da sala (contraplano): mural, mapa, estante, mochilas
    cx((-1.4, 1.70, 2.46), (2.2, 1.1, .04), "tecido:D9A15C"); [cx((-2.25 + i * .42, 1.72 + .22 * (-1) ** i, 2.43), (.32, .38, .01), "liso:" + c, (0, 0, R.uniform(-.1, .1)), .002) for i, c in enumerate(("F6EBD6", "8FC1C9", "F0B93A", "F6EBD6", "E88A6A"))]; cx((1.6, 1.75, 2.46), (1.7, 1.1, .03), "liso:8FC9DE"); [bola((1.6 + a, 1.75 + b, 2.45), r, "folha:" + c, (1, .8, .05), .1, 2) for a, b, r, c in ((-.45, .1, .28, "7DB356"), (.15, .15, .30, "F0B93A"), (.5, -.2, .18, "E8875C"), (-.3, -.3, .15, "9CC27A"))]
    cx((.2, .42, 2.28), (4.6, .84, .36), "madeira:B9793F"); [cx((-1.9 + i * .7, .42, 2.09), (.62, .70, .02), "liso:" + c) for i, c in enumerate(("E88A6A", "8FC1C9", "F0D27A", "9CC27A", "8FA9D6", "E88A6A", "F0D27A"))]; livros(-1.6, .84, 2.26, 9); planta(1.9, .84, 2.26, .6, "E4573D"); livros(.4, .84, 2.26, 7); planta(-2.75, 0, 1.9, 1.05, "3E7C86"); [cil((x, 2.60, z), .02, .02, .28, "liso:F8F0DF") for x in (-1.2, 1.2) for z in (.3,)]; [cx((x, 2.45, .3), (.9, .07, .24), "luz:FFF4DC") for x in (-1.2, 1.2)]; la_fora()


def refeitorio():
    casa("azulejo:F6E9C8", "azulejo:F09A5E", "ladrilho:7FB6A8", "tecido:3D8FC4"); me = "metal:C9CDD6"
    cx((-1.35, .52, -1.75), (3.0, 1.04, .62), "liso:F0B93A"); cx((-1.35, 1.06, -1.72), (3.1, .05, .74), me); [cx((-2.4 + i * .7, 1.10, -1.72), (.56, .05, .44), "metal:8D93A6") for i in range(4)]; [bola((-2.4 + i * .7 + a, 1.13, -1.72 + b), .09, "liso:" + c, (1, .6, 1), .1, 2) for i, c in enumerate(("E4573D", "7DB356", "F2C66B", "B9793F")) for a, b in ((-.14, -.08), (.05, .06), (.16, -.07))]
    cx((-1.35, 1.62, -1.62), (3.0, .04, .30), "vidro:9FD0E0", (.35, 0, 0)); [cil((x, 1.36, -1.56), .015, .015, .55, me, bev=0) for x in (-2.8, .1)]; cx((-1.35, 2.25, -2.14), (2.6, .55, .06), "liso:3A4668"); [cx((-2.35 + i * .8, 2.25, -2.105), (.62, .40, .012), "liso:" + c, bev=.004) for i, c in enumerate(("F0B93A", "E88A6A", "9CC27A"))]; [bola((-2.35 + i * .8, 2.25, -2.10), .11, "liso:" + c, (1, .75, .15), 0, 2) for i, c in enumerate(("E4573D", "F6EBD6", "D8694A"))]
    for z in (.55, 1.75): cx((.35, .72, z), (4.4, .055, .66), "liso:F6EFE0", bev=.02); cx((.35, .70, z), (4.44, .03, .70), "metal:3D8FC4"); [cil((x, .35, z), .035, .05, .70, me, bev=0, lados=12) for x in (-1.5, .35, 2.2)]; [cx((.35, .42, z + b), (4.2, .05, .30), "madeira:E8875C") for b in (-.56, .56)]; [cil((x, .20, z + b), .025, .025, .42, me, bev=0, lados=8) for x in (-1.4, 2.1) for b in (-.56, .56)]
    cx((2.85, .95, -1.55), (.42, 1.9, .9), "metal:D8433B", bev=.05); [cx((2.63, 1.35 - i * .3, -1.55), (.02, .22, .66), "liso:" + c) for i, c in enumerate(("F6EBD6", "8FC1C9", "F0B93A"))]; [cx((-1.8 + i * 1.5, 1.72, 2.46), (1.0, .70, .03), "liso:" + c) for i, c in enumerate(("8FC1C9", "F0B93A", "E88A6A"))]; [bola((-1.8 + i * 1.5, 1.72, 2.45), .22, "liso:" + c, (1, 1.1, .08), 0, 2) for i, c in enumerate(("E4573D", "5BA257", "F6EBD6"))]
    planta(-2.72, 0, 1.95, 1.1, "F0E4C8"); cil((2.75, .38, 2.05), .22, .19, .76, "metal:5BA257"); [cx((x, 2.60, .6), (1.1, .07, .26), "luz:FFF4DC") for x in (-1.2, 1.4)]; la_fora()


def escritorio():
    casa("liso:C8CDE4", "painel:7A5A48", "piso:A8764E", "tecido:3A4668"); cx((.1, .74, .45), (3.3, .08, 1.35), "madeira:7A4A32", bev=.03); cx((.1, .36, .45), (1.6, .70, .5), "madeira:5E3826"); [cx((x, .006, .4), (4.6, .012, 2.7), "tecido:6A7AB0", bev=0) for x in (.1,)]
    cx((-1.75, 1.72, -2.15), (1.7, .95, .05), "liso:2B2A3C"); cx((-1.75, 1.72, -2.12), (1.6, .85, .015), "liso:EAF2F6"); [cx((-2.30 + i * .28, 1.45 + .08 * i, -2.108), (.17, .16 + .16 * i, .01), "liso:" + c, bev=0) for i, c in enumerate(("8FC1C9", "5AA7C4", "F0B93A", "E88A4A", "E4573D"))]
    cx((-2.3, .45, -1.95), (1.2, .9, .42), "madeira:5E3826"); planta(-2.65, .90, -1.95, .5, "F0E4C8"); cil((-2.1, 1.02, -1.95), .06, .09, .22, "metal:E8B04A"); bola((-2.1, 1.20, -1.95), .09, "metal:E8B04A", sub=2); planta(2.7, 0, -1.7, 1.3, "F6EBD6")
    cx((1.9, 1.0, 2.24), (2.0, 2.0, .46), "madeira:5E3826"); [livros(1.05 + (i % 2) * .85, .35 + i * .42, 2.05, 7) for i in range(4)]; moldura_f(-1.2, 1.65); cil((3.05, 1.8, .3), .26, .26, .03, "metal:E8B04A", (0, 0, math.pi / 2)); cil((3.03, 1.8, .3), .20, .20, .03, "liso:3A4668", (0, 0, math.pi / 2)); [cx((x, 2.58, .45), (1.3, .05, .16), "luz:FFF0D0") for x in (-.9, 1.1)]; planta(-2.7, 0, 2.0, 1.15, "3E7C86")
    d = len(PECAS)
    for i, (x, z, w, h) in enumerate(((-6, -16, 5, 9), (0, -20, 5, 13), (4.2, -15, 3.6, 7.5), (8, -19, 4.5, 11), (12, -15, 4, 6), (-11, -18, 5, 12))): cx((x, h / 2 - 6, z), (w, h, 3), "fachada:" + ["E8B08A", "A9BEDC", "F2D08E", "9CC2D8", "D9A8B8", "B8C6DE"][i], bev=0); caixas([((x + (c - 1) * w * .28, h - 7.2 - r * 1.3, z + 1.52), (w * .17, .75, .06)) for c in range(3) for r in range(6)], "liso:5F9DBD")
    FORA.extend(PECAS[d:]); del PECAS[d:]


for _n in ("quintal", "sala_aula", "refeitorio", "escritorio"): setattr(_l, _n, globals()[_n])
