"""Os tres conceitos visuais de "Sombra": elenco (A natural, B exagerado, C simplificado a tinta) e o quarto do Lucas na festa, um por estilo."""
import math
import random

import bpy

from . import aderecos, casa, estilizado, fera, figurino, palco_horror, pecas  # noqa: F401
from .pecas import mat

R = lambda tipo, cor, **k: dict(tipo=tipo, cor=cor, **k)


def _lucas(forma, contorno=0, **k):
    return dict(gente="estilo", adulto=True, pele="E2A684", iris="6B4423", forma=dict(contorno=contorno) | forma, cabelo=dict(corte="bagunca", cor="2A1812", cor2="4A2A1C") | k.pop("cabelo", {}), roupa=[
        R("camisa", "ECE6D8", folga=.008, manga=0, ate=.92), R("camisa", k.get("casaco", "C8452E"), aberta=.032, punho=.945, folga=.022, dobra=k.get("dobra", .006)), R("capuz", k.get("casaco2", "B53A26")), R("cordao", "F0E8DA"),
        R("calca", "2F3E5C", dobra=k.get("dobra", .005)), R("tenis", "E9E4DA", faixa="C8452E"), R("pulseira", "A3211C")]) | {a: b for a, b in k.items() if a in ("pele", "corado", "iris", "iris_tam", "sobrancelha", "rubor", "labio")}


def _pai(forma, contorno=0, **k):
    return dict(gente="estilo", adulto=True, pele="D59A78", iris="4F6B62", barba="3A2A22", forma=dict(contorno=contorno, ombro=1.10, barriga=.05) | forma, sobrancelha=dict(grossa=1.4, cor="2B1D16"), cabelo=dict(corte="social", cor="2A1D17", cor2="8D8078") | k.pop("cabelo", {}), roupa=[
        R("camisa", "DAD3C2", folga=.012, ate=.92, punho=1.02), R("camisa", k.get("colete", "3F5B52"), folga=.020, manga=0, ate=.95, aberta=.016, lapela=3.2), R("colarinho", "E4DECF"), R("botoes", "2B2320"),
        R("calca", "4A4038", tec="tecido"), R("tenis", "4B2F22", sola="1E1612")]) | {a: b for a, b in k.items() if a in ("pele", "corado", "iris", "iris_tam", "sobrancelha", "rubor", "labio")}


figurino.FICHAS.update({
    "LUCAS_A": _lucas(dict(cabeca=1.14, olho=1.06, nariz=.92)),
    "PAI_CA": _pai(dict(cabeca=1.08, olho=.92, nariz=1.18, queixo=1.12, adunco=.006, altura=1.03)),
    "LUCAS_B": _lucas(dict(cabeca=1.42, olho=1.26, nariz=.88, queixo=.88, mao=1.32, pe=1.30, membro=.90, exagero=1.22), cabelo=dict(tam=1.25, volume=1.5, grossura=1.15)),
    "PAI_CB": _pai(dict(cabeca=1.30, olho=1.12, nariz=1.42, queixo=1.26, longo=1.6, adunco=.010, altura=1.06, mao=1.38, pe=1.28, membro=.92, ombro=1.20, barriga=.09, exagero=1.25), cabelo=dict(grossura=1.2, volume=1.4)),
    "LUCAS_C": _lucas(dict(cabeca=1.52, olho=1.34, nariz=.70, queixo=.82, mao=1.36, pe=1.40, membro=.88, exagero=1.2, simples=26), .0062, cabelo=dict(cor="1B1830", cor2="1B1830", passo=.034, grossura=1.9, tam=1.35, volume=1.5),
                      casaco="F0512E", casaco2="F0512E", dobra=.0015, pele="F2B48C", iris="1B1830", iris_tam=19, corado=.9, sobrancelha=dict(grossa=1.5, cor="1B1830")),
    "PAI_CC": _pai(dict(cabeca=1.40, olho=1.16, nariz=1.30, queixo=1.24, altura=1.08, mao=1.42, pe=1.36, membro=.90, ombro=1.22, barriga=.08, exagero=1.2, simples=22), .0062, cabelo=dict(cor="1B1830", cor2="6E6A86", passo=.030, grossura=1.8, volume=1.6),
                    colete="1E8C86", pele="E29C78", iris="1B1830", iris_tam=17, corado=.8, sobrancelha=dict(grossa=2.0, cor="1B1830")),
})
for _n in ("LUCAS_A", "LUCAS_B", "LUCAS_C", "PAI_CA", "PAI_CB", "PAI_CC"):
    figurino.FICHAS[_n]["nome"] = _n

COR = {
    "a": dict(par="6F7F86", par2="65757C", rodape="E6DAC2", mad="8A5A3A", esc="5A3826", chao="8C5B3C", chao2="3A2316", teto="B9B4A8", colcha="35557A", lencol="E6DCC8", tapete="7A3B34", tapete2="C9A15A", cort="B5563C", party=("D9512C", "F0B63A", "3E93B5", "7E9A5A"), rel="liso"),
    "b": dict(par="4B4668", par2="423D5E", rodape="C9B79A", mad="7E4A30", esc="4A2A20", chao="7A4A34", chao2="2C1812", teto="6E6A80", colcha="2F6F86", lencol="E8D6BC", tapete="8C2F3A", tapete2="E0A53E", cort="A63F3A", party=("F2552C", "FFC23A", "2FA6C4", "9A55C0"), rel="liso"),
    "c": dict(par="2C8F93", par2="27848A", rodape="F4E3BE", mad="D98A3A", esc="B4622C", chao="C9713A", chao2="8A4526", teto="1F6F78", colcha="F0512E", lencol="F8E8C6", tapete="F2B93C", tapete2="F0512E", cort="F0512E", party=("F0512E", "F8C33C", "F8E8C6", "1B1830"), rel="liso"),
}


def festa(hora):
    """Quarto 4,6 x 5 m visto da porta para a janela do fundo. hora = a, b ou c. Tudo foi pego no meio do susto: cadeira caindo, bolo no ar, presentes abertos."""
    c = COR[hora]
    k = pecas.Kit("FESTA")
    L = lambda h, r=.6: mat("liso", h, r)
    T = lambda h: mat("tecido", h, .92) if hora != "c" else L(h, .85)
    M = lambda h, d=1: mat("madeira", h, .5, forca=d) if hora != "c" else L(h, .7)
    X0, X1, Y0, Y1, H = -2.3, 2.3, -4.2, 2.0, 2.9
    ch = .035 if hora != "a" else .018
    k.caixa((0, (Y0 + Y1) / 2, -.05), (4.6, Y1 - Y0, .10), mat("tabua", c["chao"], .45, 1, c["chao2"]) if hora != "c" else L(c["chao"], .7), 0)
    if hora == "c":
        for i in range(9):
            k.caixa((-2.05 + .51 * i, (Y0 + Y1) / 2, .001), (.014, Y1 - Y0, .004), L(c["chao2"]), 0)
    p1 = mat("reboco", c["par"], .9, .5, c["par2"]) if hora != "c" else L(c["par"], .9)
    for ce, d in (((0, Y1 + .08, H / 2), (4.9, .16, H)), ((X0 - .08, (Y0 + Y1) / 2, H / 2), (.16, Y1 - Y0, H)), ((X1 + .08, (Y0 + Y1) / 2, H / 2), (.16, Y1 - Y0, H)), ((0, Y0 - .08, H / 2), (4.9, .16, H))):
        k.caixa(ce, d, p1, 0)
    k.caixa((0, (Y0 + Y1) / 2, H + .04), (4.6, Y1 - Y0, .08), L(c["teto"], .95), 0)
    cr, mad, esc = L(c["rodape"], .5), M(c["mad"]), M(c["esc"], 3)
    # lambri: ripas ate 1 m, com barra
    lam = L(c["rodape"] if hora == "a" else c["par2"], .6)
    for i in range(23):
        k.caixa((-2.2 + .2 * i, Y1 - .015, .50), (.186, .03, .92), lam, .012)
    for i in range(20):
        for s, x in ((1, X0 + .015), (-1, X1 - .015)):
            k.caixa((x, Y1 - .12 - .2 * i, .50), (.03, .186, .92), lam, .012)
    k.caixa((0, Y1 - .03, .98), (4.6, .07, .06), cr, .015), k.caixa((0, Y1 - .03, .08), (4.6, .05, .16), cr, .015)
    for x in (X0 + .03, X1 - .03):
        k.caixa((x, -1, .98), (.07, 6, .06), cr, .015), k.caixa((x, -1, .08), (.05, 6, .16), cr, .015)
    # janela do fundo, com o entardecer
    jx, jz, w, h = .62, 1.72, 1.20, 1.30
    ceu = {"a": "FFB878", "b": "5E7BE0", "c": "F8D27A"}[hora]
    k.caixa((jx, Y1 - .012, jz), (w, .01, h), mat("luz", ceu, forca={"a": 1.5, "b": 1.1, "c": 1.0}[hora]), 0)
    if hora == "b":
        k.bola((jx + .30, Y1 - .02, jz + .32), (.15, .006, .15), mat("luz", "F4F0E0", forca=2.2))
    for i, (x, z, r) in enumerate(((-.5, -.62, .22), (-.2, -.60, .16), (.15, -.63, .24), (.5, -.60, .20))):       # copas la fora
        k.bola((jx + x, Y1 - .016, jz + z + .08), (r, .008, r), L({"a": "4A3A34", "b": "1B1A34", "c": "1F6F78"}[hora], 1))
    for s in (-1, 1):
        k.caixa((jx + s * w / 2, Y1 - .04, jz), (.10, .12, h + .18), cr, ch), k.caixa((jx, Y1 - .04, jz + s * h / 2), (w + .18, .12, .10), cr, ch)
        for i in range(7):
            k.cilindro((jx + s * (w / 2 + .02 + .062 * i), Y1 - .16 - .02 * (i % 2), 1.55), .040, 1.95, T(c["cort"]), lados=12)
    k.caixa((jx, Y1 - .035, jz), (.05, .05, h), cr, .01), k.caixa((jx, Y1 - .035, jz + .12), (w, .05, .045), cr, .01)
    k.caixa((jx, Y1 - .10, jz - h / 2 - .06), (w + .3, .24, .06), cr, .015)
    k.cilindro((jx, Y1 - .16, 2.56), .022, 2.3, esc, rot=(0, 90, 0))
    # cama a direita
    k.caixa((1.55, .95, .22), (1.35, 1.95, .24), esc, ch), k.caixa((1.55, .95, .46), (1.30, 1.90, .26), T(c["lencol"]), .09, seg=5)
    k.caixa((1.55, .65, .60), (1.36, 1.30, .15), T(c["colcha"]), .07, (2, -2, 3), 5), k.caixa((.92, .50, .48), (.20, 1.0, .34), T(c["colcha"]), .08, (0, 14, 5), 5)
    k.caixa((1.55, 1.93, .74), (1.42, .10, 1.10), esc, .05), k.caixa((1.55, 1.62, .68), (.86, .42, .20), T(c["lencol"]), .10, (18, 0, -6), 5)
    # comoda com luminaria e estante a esquerda
    k.caixa((-1.62, 1.66, .46), (1.10, .56, .84), mad, ch)
    for z in (.26, .52, .76):
        k.caixa((-1.62, 1.372, z), (.98, .03, .22), M(c["esc"], 2), .02)
        for x in (-.28, .28):
            k.bola((-1.62 + x, 1.34, z), .026, mat("metal", "D9B25A", .35))
    k.cilindro((-1.95, 1.62, .97), .075, .16, L(c["party"][2], .35), r2=.045), k.cilindro((-1.95, 1.62, 1.20), .17, .24, mat("luz", "FFD79A", forca=1.7), r2=.10, ch=0)
    rnd = random.Random(5)
    k.caixa((-1.55, 1.86, 1.62), (1.25, .24, .045), mad, .012), k.caixa((-1.55, 1.86, 2.10), (1.25, .24, .045), mad, .012)
    for z0 in (1.645, 2.125):
        x = -2.12
        while x < -1.10:
            w_, h_ = rnd.uniform(.04, .075), rnd.uniform(.20, .30)
            if rnd.random() < .16:
                k.bola((x + .08, 1.84, z0 + .075), .075, L(rnd.choice(c["party"]), .5))
                x += .17
                continue
            k.caixa((x + w_ / 2, 1.85, z0 + h_ / 2), (w_ * .9, .17, h_), L(rnd.choice((*c["party"], c["lencol"], c["colcha"])), .6), .006, (0, rnd.uniform(-5, 5), 0))
            x += w_ + .003
    # desenhos de crianca na parede: Lucas e a Sombra de maos dadas
    for i, (x, z, g) in enumerate(((-.62, 1.66, -5), (-.30, 2.06, 4), (-.22, 1.42, 7))):
        g_ = k.dentro(k.grupo((x, Y1 - .03, z)))
        g_.pai.rotation_euler.y = math.radians(g)
        g_.caixa((0, 0, 0), (.27, .008, .34), L("F6EEDC", .8), 0)
        g_.bola((.045, -.006, .02), (.050, .004, .095), L("17151F", .9)), g_.bola((.045, -.007, .11), (.034, .004, .034), L("17151F", .9))
        for s in (-1, 1):
            g_.bola((.045 + s * .013, -.011, .115), (.007, .003, .007), L("FFFFFF", .9))
        g_.bola((-.055, -.006, -.03), (.026, .004, .050), L(c["party"][0], .9)), g_.bola((-.055, -.006, .035), (.022, .004, .022), L("E2A684", .9))
        g_.caixa((0, -.004, -.10), (.22, .004, .03), L(c["party"][3 if hora != "c" else 2], .9), 0), g_.caixa((0, -.012, .16), (.05, .006, .025), L(c["party"][1]), 0)
    # tapete redondo e faixa
    for r, q in ((1.35, c["tapete"]), (1.12, c["tapete2"]), (1.02, c["tapete"]), (.52, c["tapete2"]), (.44, c["tapete"])):
        k.cilindro((-.05, -.45, .004 + (1.4 - r) * .008), r, .012, T(q), ch=.004, lados=56)
    for j, (z, y, n) in enumerate(((2.72, Y1 - .05, 15), (2.80, .9, 13))):
        f = lambda u: z - .30 * math.sin(math.pi * u) - .04 * math.sin(3 * math.pi * u)
        k.tubo([(-2.25 + 4.5 * i / 16, y, f(i / 16)) for i in range(17)], .008, cr)
        for i in range(n):
            u = (i + .5) / n
            k.caixa((-2.25 + 4.5 * u, y - .004, f(u) - .125), (.23, .014, .24), T(c["party"][(i + j) % 4]), 0, (rnd.uniform(-14, 14), 180, 0), topo=.04)
    for i, (x, y, z, r) in enumerate(((-1.05, 1.3, 2.32, .17), (-.80, 1.45, 2.50, .16), (-1.30, 1.5, 2.55, .18), (1.75, 1.2, 2.30, .18), (1.98, 1.4, 2.52, .17), (1.50, 1.45, 2.56, .16), (-2.0, .1, 2.55, .19), (2.02, -.2, 2.5, .19))):
        q = L(c["party"][i % 3], .22)
        k.bola((x, y, z), (r, r, r * 1.2), q), k.cilindro((x, y, z - r * 1.22), .02, .04, q, r2=.008)
        k.tubo([(x, y, z - r * 1.24), (x + .05, y, z - r * 1.24 - .25), (x - .03, y + .05, z - r * 1.24 - .55)], .0035, cr)
    # luzinhas penduradas
    for i in range(18):
        u = i / 17
        k.bola((X0 + .06, 1.9 - 4.0 * u, 2.45 - .12 * abs(math.sin(4 * math.pi * u))), .028, mat("luz", ("FFC36B", "FF7A4A", "7FD0FF")[i % 3], forca=2.4), sub=2)
        k.bola((X1 - .06, 1.9 - 4.0 * u, 2.45 - .12 * abs(math.sin(4 * math.pi * u))), .028, mat("luz", ("FFC36B", "7FD0FF", "FF7A4A")[i % 3], forca=2.4), sub=2)
    # confete no ar e no chao
    for i in range(130):
        no = i < 80
        x, y, z = rnd.uniform(-1.4, 1.4), rnd.uniform(-1.5, 1.2), rnd.uniform(.3, 2.5) if no else .024
        k.caixa((x, y, z), (.034, .022, .003), L(c["party"][i % (3 if hora == "c" else 4)], .5), 0, (rnd.uniform(0, 180) if no else 0, rnd.uniform(0, 180) if no else 0, rnd.uniform(0, 180)))
    if hora == "c":
        bpy.context.view_layer.update()
        for o in list(k.col.objects):
            if o.type == 'MESH' and max(o.dimensions) < 2.6 and min(o.dimensions) > .02 and not any(m.name.startswith("luz") for m in o.data.materials):
                estilizado.contornar(o, .007 if max(o.dimensions) > .3 else .0045)
    # luz: chave quente e baixa das velas e da luminaria, contra fria ou dourada da janela
    if hora == "a":
        k.luz('AREA', 210, "FFB070", (jx, Y1 - .3, 1.8), (-.2, -.8, 1.0), shape='RECTANGLE', size=1.2, size_y=1.3), k.luz('SPOT', 620, "FFE0B8", (-1.7, -3.2, 2.7), (.1, -.1, 1.3), spot_size=1.0, spot_blend=.5, shadow_soft_size=.15)
        k.luz('POINT', 40, "FFC98A", (-1.95, 1.35, 1.3), shadow_soft_size=.15), k.luz('AREA', 60, "9FC4E8", (1.9, -2.6, 2.5), (.3, 0, 1.2), shape='DISK', size=1.4)
        pecas.ceu([(0, "8FA6BC"), (1, "B9CBDA")], forca=.6)
        aj = dict(exposicao=.55, look="AgX - Medium High Contrast", acab=dict(brilho=.16, limiar=1.2, vinheta=.34, sat=1.10))
    elif hora == "b":
        k.luz('AREA', 420, "7C9CFF", (jx + .1, Y1 - .25, 1.95), (-.2, -.9, 1.1), shape='RECTANGLE', size=1.2, size_y=1.3), k.luz('SPOT', 900, "FFA55C", (-1.9, -2.3, .55), (.25, .2, 1.55), spot_size=1.15, spot_blend=.5, shadow_soft_size=.08)
        k.luz('SPOT', 420, "FF4A3A", (2.1, -1.6, 2.6), (.4, .3, 1.6), spot_size=1.0, spot_blend=.6, shadow_soft_size=.1), k.luz('POINT', 46, "FFB766", (-1.95, 1.35, 1.3), shadow_soft_size=.15)
        pecas.ceu([(0, "2A2F55"), (1, "3A4270")], forca=.6)
        aj = dict(exposicao=.62, look="AgX - Medium High Contrast", acab=dict(brilho=.22, limiar=1.1, vinheta=.50, sat=1.18))
    else:
        k.luz('SPOT', 1500, "FFF0D8", (-2.0, -3.6, 2.8), (.1, 0, 1.2), spot_size=1.1, spot_blend=.3, shadow_soft_size=.02), k.luz('AREA', 160, "FFD79A", (jx, Y1 - .3, 1.8), (0, -.8, 1.0), shape='RECTANGLE', size=1.2, size_y=1.3)
        k.luz('AREA', 90, "8FE0E0", (1.9, -2.6, 2.4), (.3, 0, 1.2), shape='DISK', size=1.6)
        pecas.ceu([(0, "9FC6C8"), (1, "BFDAD8")], forca=.8)
        aj = dict(exposicao=.75, look="AgX - Medium High Contrast", acab=dict(brilho=.08, limiar=1.4, vinheta=.18, sat=1.25))
    return aj, casa._luzes(), None


def _tinta(f):
    """Versao com contorno da mesma peca, para o conceito C."""
    def g(k):
        n = set(k.col.objects)
        f(k)
        bpy.context.view_layer.update()
        for o in set(k.col.objects) - n:
            if o.type == 'MESH' and not any(m.name.startswith("luz") for m in o.data.materials):
                estilizado.contornar(o, .006)
    return g


def cadeira(k):
    m, t = mat("madeira", "A8683C", .5), mat("tecido", "C8452E", .9)
    k.caixa((0, 0, .46), (.44, .44, .055), m, .02), k.caixa((0, 0, .505), (.40, .40, .05), t, .022)
    for x in (-.18, .18):
        k.cilindro((x, -.18, .23), .024, .46, m, r2=.030), k.cilindro((x, .19, .48), .024, .98, m)
    for z in (.68, .80, .92):
        k.caixa((0, .20, z), (.40, .030, .065), m, .014)


def presente(k):
    c, f = mat("liso", "2F8FB0", .5), mat("liso", "F2B63A", .4)
    k.caixa((0, 0, .14), (.34, .34, .28), c, .012), k.caixa((0, 0, .14), (.35, .055, .29), f, .006), k.caixa((0, 0, .14), (.055, .35, .29), f, .006)
    for s in (-1, 1):
        k.anel((s * .065, 0, .315), .055, .014, f, (90, 0, s * 25))


def tampa(k):
    c, f = mat("liso", "D9512C", .5), mat("liso", "F2EAD6", .4)
    k.caixa((0, 0, 0), (.36, .36, .07), c, .012), k.caixa((0, 0, .002), (.37, .055, .075), f, .006)


def copo(k):
    k.cilindro((0, 0, .06), .034, .12, mat("liso", "F2B63A", .5), r2=.046)


def fatia(k):
    k.caixa((0, 0, .04), (.11, .13, .07), mat("liso", "4A2A1E", .6), .012), k.caixa((0, 0, .082), (.115, .135, .024), mat("liso", "F4EAD6", .5), .010)


PECAS = {"CADEIRA18": cadeira, "PRESENTE": presente, "TAMPA": tampa, "COPO": copo, "FATIA": fatia}
PECAS |= {n + "_C": _tinta(f) for n, f in (*PECAS.items(), ("BOLO", palco_horror.bolo), ("PRATO", palco_horror.prato))}
palco_horror.PECAS.update(PECAS)
palco_horror.CENARIOS["festa"] = festa
palco_horror.ATOR.update({"festa_a": ((14, "FFE6C8", .9), (16, "FFC08A", .8)), "festa_b": ((14, "FFB777", .8), (30, "7C9CFF", .8)), "festa_c": ((18, "FFF2DC", 1), (10, "BFF0F0", .7))})
