"""Mundo das baterias: medidor, tomadas, carregadores, onibus, caminhao, estacao, bairro rico, escola, quarto, beco, usina e sala. Devolve Malha com a base em z=0 e a frente para -Y."""
import math, random
import numpy as np
import cidade as K
from forma import Malha, V, cor, girar
BR, PT, CI, AM = "E4E0D6", "1C2027", "4FD6EE", "F2C33A"
def acender(m):
    """Vidro escuro e janela acesa viram materiais que a cena apaga e acende (apagao, noite)."""
    c = np.vstack(m.c); v = cor("26303C"); q = np.abs(c - v).sum(1) < 1e-3; m.m = ["vidro" if a == "liso" and q[f[0]] else "janela" if a == "luz" else a for a, f in zip(m.m, m.f)]; return m
def pilha():
    m = Malha(); m.caixa((.70, .06, .34), PT, "liso", .05, em=(0, .03, -.17))
    for d, e in (((.76, .16, .05), (0, 0, .15)), ((.76, .16, .05), (0, 0, -.20)), ((.05, .16, .36), (-.355, 0, -.18)), ((.05, .16, .36), (.355, 0, -.18))): m.caixa(d, BR, "liso", .02, em=e)
    m.caixa((.07, .13, .17), BR, "liso", .025, em=(.41, 0, -.085)); return m
def carga(): return Malha().caixa((1, .06, .27), "FFFFFF", "carga", .03, em=(.5, -.03, -.135))
def raio(c=AM):
    p = [(-.02, .5), (.22, .5), (.06, .1), (.24, .1), (-.14, -.5), (-.02, -.06), (-.22, -.06)]; n = len(p); m = Malha()
    return m.por([(x, y, z) for y in (-.05, .05) for x, z in p], [(0, 1, 2), (0, 2, 5), (0, 5, 6), (2, 3, 4), (2, 4, 5)] + [(n, n + 2, n + 1), (n, n + 5, n + 2), (n, n + 6, n + 5), (n + 2, n + 4, n + 3), (n + 2, n + 5, n + 4)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(n)], c, "brilho")
def espelho(m, x, y, z, e=1.0):
    p = Malha(); p.caixa((.34, .05, .34), BR, "liso", .05, em=(0, 0, -.17)); p.torno([(0, .11), (.02, .11)], "B8B4AA", R=girar("X", 90), em=(0, -.025, 0), seg=16); [p.torno([(0, .02), (.025, .02)], PT, R=girar("X", 90), em=(s * .045, -.03, 0), seg=8) for s in (-1, 1)]; return m.junta(p, None, (x, y, z), e)
def tomada_rua():
    m = Malha(); m.caixa((1.15, .5, .14), "6E6A64", "pedra", .04); m.caixa((.95, .4, 1.55), "C08A2E", b=.08, em=(0, 0, .1)); m.caixa((1.05, .5, .12), "3A3C40", b=.04, em=(0, 0, 1.62)); espelho(m, -.22, -.21, 1.15); espelho(m, .22, -.21, 1.15); m.junta(raio("26282C"), None, (0, -.2, .62), .5); return m
def plugue():
    m = Malha(); m.caixa((.13, .16, .13), "2A2C32", "liso", .04, em=(0, .05, -.065)); [m.caixa((.018, .10, .03), "D8D8D4", "metal", .004, em=(s * .035, -.07, -.015)) for s in (-1, 1)]; return m
def fio(): return Malha().torno([(0, .024), (1, .024)], "17181B", R=girar("X", 90), seg=7)
def ultra():
    """Poltrona de recarga ultrarrapida: anel de luz por cima da cabeca."""
    m = Malha(); m.torno([(0, 1.05), (.10, 1.05), (.14, .95)], BR, "liso", seg=36); m.torno([(.13, .98), (.16, .98)], CI, "brilho", seg=36); m.caixa((.9, .8, .18), "B8923E", b=.06, em=(0, 0, .12)); m.caixa((.9, .22, 1.25), "EDE8DC", b=.09, em=(0, .42, .14), R=girar("X", -8)); [m.caixa((.18, .8, .42), "EDE8DC", b=.07, em=(s * .5, 0, .14)) for s in (-1, 1)]
    m.tubo([(.0, .75, .1), (0, .95, 1.6), (0, .72, 2.55), (0, .1, 2.72)], [.10, .08, .07, .05], BR, "liso", 12); a = np.linspace(0, 2 * math.pi, 33); m.tubo([(.52 * math.cos(q), .52 * math.sin(q), 2.68) for q in a], .055, CI, "brilho", 8, suave=1); return m
def carteira():
    m = Malha(); m.caixa((.95, .55, .05), "A87A4A", "madeira", .02, em=(0, -.52, .52)); [m.caixa((.045, .045, .52), "3E4A5A", "metal", .01, em=(x, y, 0)) for x in (-.42, .42) for y in (-.74, -.30)]
    m.caixa((.46, .42, .05), "A87A4A", "madeira", .02, em=(0, .08, .23)); m.caixa((.46, .05, .34), "A87A4A", "madeira", .02, em=(0, .30, .52)); [m.caixa((.04, .04, .24 if y < .2 else .80), "3E4A5A", "metal", .01, em=(x, y, 0)) for x in (-.2, .2) for y in (-.08, .30)]; return m
def onibus(c="B0662A", c2=BR):
    m = Malha(); L, W = 4.3, 1.3
    m.caixa((2 * W, 2 * L, .22), "3A3C40", "piso", .04, em=(0, 0, .42)); m.caixa((2 * W + .06, 2 * L + .06, .18), "26282C", b=.05, em=(0, 0, .40))
    m.caixa((.10, 2 * L, .85), c, "liso", .04, em=(W, 0, .5)); m.caixa((.10, 2 * L - 1.7, .85), c, "liso", .04, em=(-W, .85, .5)); m.caixa((.10, .35, .85), c, "liso", .04, em=(-W, -L + .18, .5))
    for s in (-1, 1): m.caixa((.11, 2 * L - 1.8, .13), c2, "liso", .02, em=(s * (W + .01), .85, .95)); [m.caixa((.09, .13, 1.3), c, "liso", .03, em=(s * W, y, 1.3)) for y in (-4.22, -2.55, -.9, .8, 2.5, 4.22)]
    m.caixa((2 * W, .10, .95), c, "liso", .04, em=(0, -L, .5)); m.caixa((2 * W, .10, 1.0), c, "liso", .04, em=(0, L, .5)); m.caixa((2 * W + .1, 2 * L + .1, .2), c2, "liso", .09, em=(0, 0, 2.52)); m.caixa((1.9, .12, .32), "1E2024", "liso", .04, em=(0, -L - .04, 2.28))
    for s in (-1, 1):
        m.torno([(0, .15), (.05, .15)], "FFF2C8", "brilho", R=girar("X", 90), em=(s * .95, -L - .05, .85), seg=14); m.caixa((.3, .05, .14), "C8342A", "brilho", .02, em=(s * .95, L + .06, .9)); m.caixa((.06, .10, .3), "26282C", b=.02, em=(s * 1.5, -L + .1, 1.7)); m.caixa((.3, .05, .05), "26282C", b=.01, em=(s * 1.38, -L + .1, 1.95))
        for y in (-2.9, 2.7): m.torno([(-.14, .40), (-.11, .47), (.11, .47), (.14, .40)], "222224", R=girar("Y", 90), em=(s * (W - .04), y, .47), seg=22); m.torno([(-.17, .2), (.17, .2)], "B8B4AA", "metal", R=girar("Y", 90), em=(s * (W - .02), y, .47), seg=12)
    m.caixa((2.2, .2, .22), "26282C", b=.06, em=(0, -L - .05, .38)); m.caixa((2.2, .2, .22), "26282C", b=.06, em=(0, L + .05, .38))
    for y in (-1.3, -.1, 1.1, 2.3, 3.5):
        for x in (-.78, .78): m.caixa((.85, .46, .12), "4A6A8A", b=.05, em=(x, y, .82)); m.caixa((.85, .11, .62), "4A6A8A", b=.05, em=(x, y + .27, .86)); m.caixa((.7, .3, .2), "3A3C40", b=.03, em=(x, y, .62))
    m.caixa((.6, .5, .14), "3A3C40", b=.05, em=(.65, -2.9, .82)); m.caixa((.6, .11, .8), "3A3C40", b=.05, em=(.65, -2.6, .86)); m.caixa((.5, .4, .2), "2A2C30", b=.03, em=(.65, -2.9, .62)); a = np.linspace(0, 2 * math.pi, 21); m.tubo([V(.65, -3.62, 1.32) + girar("X", -35) @ V(.28 * math.cos(q), .28 * math.sin(q), 0) for q in a], .03, "1A1A1C", "liso", 7, suave=1); m.tubo([(.65, -3.62, 1.32), (.65, -3.95, .9)], .04, "1A1A1C", seg=6, suave=1); m.caixa((2.3, .4, .5), "2E3036", b=.08, em=(0, -4.05, .62))
    [m.tubo([(s * .33, -2.3, 2.3), (s * .33, 3.9, 2.3)], .022, "C8C4BA", "metal", 6, suave=1) for s in (-1, 1)]; return m
def caminhao(c="3E5E7A"):
    m = Malha(); m.caixa((2.3, 7, .3), "26282C", b=.05, em=(0, 0, .55)); m.caixa((2.45, 4.9, 2.4), "CFC8B8", b=.08, em=(0, 1.1, .85)); [m.caixa((2.5, .07, 2.3), "A8A296", b=.02, em=(0, y, .9)) for y in (-1.2, .3, 1.8, 3.4)]
    m.caixa((2.35, 1.8, 1.25), c, "liso", .14, em=(0, -2.5, .7)); m.caixa((2.2, 1.45, 1.0), c, "liso", .2, em=(0, -2.35, 1.85)); m.caixa((1.95, .1, .65), "1E2832", "liso", .05, em=(0, -3.07, 1.98)); [m.caixa((.1, .9, .6), "1E2832", "liso", .05, em=(s * 1.1, -2.4, 1.98)) for s in (-1, 1)]
    for s in (-1, 1):
        m.torno([(0, .17), (.05, .17)], "FFF2C8", "brilho", R=girar("X", 90), em=(s * .8, -3.4, 1.05), seg=14)
        for y in (-2.5, 1.4, 2.6): m.torno([(-.16, .42), (-.13, .5), (.13, .5), (.16, .42)], "222224", R=girar("Y", 90), em=(s * 1.05, y, .5), seg=20); m.torno([(-.19, .2), (.19, .2)], "B8B4AA", "metal", R=girar("Y", 90), em=(s * 1.05, y, .5), seg=12)
    m.caixa((2.4, .2, .25), "B8B4AA", "metal", .05, em=(0, -3.42, .5)); return m
def moeda(): return Malha().torno([(-.012, .10), (-.008, .11), (.008, .11), (.012, .10)], "D8A83A", "metal", R=girar("X", 90), seg=22).torno([(-.016, .07), (.016, .07)], "B8862A", "metal", R=girar("X", 90), seg=18)
def monte(n=420, r=2.6, h=1.5, sem=3):
    a = random.Random(sem); m = Malha(); m.aneis([(0, r, r), (h * .45, r * .66, r * .66), (h * .85, r * .28, r * .28), (h * .95, .1, .1)], "B8862A", "metal", seg=30)
    for i in range(n): q = math.sqrt(a.random()); g = a.random() * 6.28; x = q * r; z = h * (1 - q) ** .9 * .98; m.torno([(-.012, .125), (.012, .125)], ("D8A83A", "C8962E", "E8BE52")[i % 3], "metal", R=girar("Z", a.random() * 360) @ girar("X", a.gauss(22, 26)), em=(x * math.cos(g), x * math.sin(g), z + .05), seg=10)
    return m
def saco():
    m = Malha(); m.torno([(0, .30), (.08, .40), (.35, .42), (.6, .26), (.68, .12), (.72, .14), (.84, .20)], "8A7448", seg=18); m.torno([(.66, .14), (.70, .14)], "5A3A2E", seg=14); return m
def folha(): return Malha().caixa((.42, .012, .56), "E8E4DA", "fosco", .004, em=(0, 0, -.28))
def placa(l=1.6, h=.8, c="26383E", pe=.9):
    m = Malha(); m.caixa((l, .07, h), c, b=.04, em=(0, 0, pe)); [m.caixa((l + .06, .09, .05), "C8A05A", b=.015, em=(0, 0, z)) for z in (pe - .02, pe + h - .03)]; [m.caixa((.07, .07, pe + .1), "6E4E32", b=.02, em=(s * l * .36, .05, 0)) for s in (-1, 1)] if pe else 0; return m
def mesa(): m = Malha(); m.caixa((1.7, .75, .07), "A87A4A", "madeira", .025, em=(0, 0, .72)); m.caixa((1.6, .05, .5), "8A3A30", b=.02, em=(0, -.33, .22)); [m.caixa((.07, .07, .72), "6E4E32", b=.02, em=(x, y, 0)) for x in (-.76, .76) for y in (-.3, .3)]; return m
def pirata():
    m = Malha(); m.caixa((.17, .09, .24), "2E3238", "liso", .03, em=(0, 0, -.12)); m.junta(raio(CI), None, (0, -.045, 0), .17); m.bola(.018, "E0352B", "brilho", em=(.055, -.05, .085), seg=8, an=6); [m.caixa((.015, .015, .06), "D8D8D4", "metal", .003, em=(s * .035, 0, .11)) for s in (-1, 1)]; m.tubo([(0, 0, -.12), (.03, 0, -.22), (-.03, 0, -.30), (0, 0, -.38)], .012, "B8342A", seg=5); return m
def aba(s):
    """Um lado do casaco aberto, forrado de carregadores."""
    m = Malha(); m.caixa((.52, .035, .82), "3A3228", b=.015, em=(s * .28, .02, .35)); m.caixa((.47, .02, .76), "7A2E34", b=.008, em=(s * .28, -.005, .38)); [m.junta(pirata(), None, (s * (.17 + .22 * (i % 2)), -.07, .62 + .34 * (i // 2)), .72) for i in range(4)]; return m
def estacao():
    m = Malha(); m.caixa((17, 9, .06), "57585C", "piso", .02); [m.caixa((.5, .5, 5), BR, "liso", .08, em=(x, y, 0)) for x in (-6.6, 6.6) for y in (-3, 3)]
    m.caixa((15, 8.4, .7), BR, "liso", .15, em=(0, 0, 5)); m.caixa((15.2, 8.6, .18), "3E9A5A", "brilho", .05, em=(0, 0, 5.02)); m.caixa((10, .4, 1.5), "1E3A30", b=.08, em=(0, -4.0, 5.7)); m.junta(raio(), None, (-4.3, -4.25, 6.45), 1.25); m.junta(raio(), None, (4.3, -4.25, 6.45), 1.25)
    for x in (-4.6, 4.6):
        for y in (-2, 1.4): m.caixa((1.2, .8, .16), "8E887C", "pedra", .04, em=(x, y, 0)); m.caixa((.8, .5, 2.0), BR, "liso", .1, em=(x, y, .1)); m.caixa((.56, .06, .5), "1C2A34", "liso", .02, em=(x, y - .25, 1.35)); m.junta(raio("4FE07A"), None, (x, y - .29, 1.6), .32); espelho(m, x, y - .26, .95, .8); m.tubo([(x + .4, y, 1.4), (x + .75, y - .1, .9), (x + .55, y - .2, .35), (x + .42, y - .1, 1.1)], .03, "17181B", seg=6)
    m.caixa((3.4, .8, 1.0), "3E6A5A", b=.06, em=(0, 1.0, 0)); m.caixa((3.6, 1.0, .1), BR, "liso", .03, em=(0, 1.0, 1.0)); m.caixa((4.4, .3, 3.4), "4A5A54", "parede", .04, em=(0, 2.9, 0)); m.caixa((3.4, .1, 1.3), "16211E", b=.04, em=(0, 2.7, 1.9)); return m
def mansao(i=0):
    m = Malha(); c = ("E4DDCE", "D8CDB8", "CFC8BC")[i % 3]; m.caixa((9, 6.5, 3.4), c, "parede", .06); m.caixa((6.4, 5.4, 3.0), c, "parede", .06, em=(1.1, .4, 3.4)); m.caixa((9.6, 7.1, .3), "B8923E", b=.05, em=(0, 0, 3.3)); m.caixa((7.0, 6.0, .3), "B8923E", b=.05, em=(1.1, .4, 6.4))
    m.caixa((3.8, .2, 2.4), "FFD88A", "luz", .03, em=(-2.0, -3.2, .5)); [m.caixa((.09, .26, 2.5), "3A3228", b=.02, em=(x, -3.24, .45)) for x in (-3.9, -2.95, -2.0, -1.05, -.1)]; K.porta(m, -3.35, "5A3A2A", 2.4, 0, 1.15); [K.janela(m, -2.35, 4.1, x, c="B8923E", l=1.5, h=1.5) for x in (-.9, 1.1, 3.1)]
    [m.torno([(0, .3), (.15, .24), (3.1, .2), (3.25, .32)], "EFE9DC", "pedra", em=(x, -4.1, 0), seg=14) for x in (1.2, 3.6)]; m.caixa((3.2, 1.7, .25), "EFE9DC", "pedra", .04, em=(2.4, -3.9, 3.2)); return m
def rico():
    m = Malha(); r = random.Random(4); m.caixa((70, 60, .1), "5E7A44", "folha", .02, em=(0, 6, -.12)); m.caixa((60, 6.4, .06), "6A6A70", "piso", .02, em=(0, -4, -.02)); m.caixa((4, 20, .06), "CFC4AC", "pedra", .02, em=(0, 6, -.02))
    for i, (x, y, g) in enumerate(((-11.5, 7, 8), (0, 12, 0), (11.5, 7, -8), (-20, 18, 20), (20, 18, -20))): m.junta(mansao(i), girar("Z", g), (x, y, 0)); m.caixa((8, .4, .8), "4A6A3A", "folha", .15, em=(x, y - 5.6, 0)) if i > 2 else 0
    for i in range(12): x = -27 + i * 4.9; m.torno([(0, .12), (.4, .55), (1.6, .5), (3.6, .04)], "3E5E36", "folha", em=(x, -.2 if abs(x) > 6 else 20, 0), seg=10)
    m.torno([(0, 2.7), (.25, 2.8), (.28, 2.5)], "EFE9DC", "pedra", em=(-5.6, 1.2, 0), seg=30); m.torno([(.17, 2.5), (.19, 2.5)], "3A8AA0", "liso", em=(-5.6, 1.2, 0), seg=30); return acender(m)
def sala(par, chao, w=9, d=8, h=5.4, mat="madeira"):
    m = Malha(); m.caixa((w, d, .1), chao, mat, .01, em=(0, 0, -.1)); m.caixa((w, .2, h), par, "parede", .02, em=(0, d / 2, 0)); [m.caixa((.2, d, h), par, "parede", .02, em=(s * w / 2, 0, 0)) for s in (-1, 1)]; m.caixa((w, .08, .16), BR, b=.02, em=(0, d / 2 - .12, 0)); [m.caixa((.08, d, .16), BR, b=.02, em=(s * (w / 2 - .12), 0, 0)) for s in (-1, 1)]; return m
def janelao(m, x, y, z, l=1.6, h=1.4, giro=0):
    p = Malha(); p.caixa((l + .2, .14, h + .2), BR, b=.03, em=(0, 0, -.1)); p.caixa((l, .16, h), "BCD6E2", "brilho", .02, em=(0, -.01, 0)); p.caixa((.06, .2, h), BR, b=.01); p.caixa((l, .2, .06), BR, b=.01, em=(0, 0, h / 2)); return m.junta(p, girar("Z", giro), (x, y, z))
def escola():
    m = sala("7E9A8A", "9A7450", 9.4, 9.6); m.caixa((5.2, .12, 1.7), "2A4438", b=.02, em=(-.4, 4.62, 1.1)); m.caixa((5.4, .16, .1), "A87A4A", b=.02, em=(-.4, 4.58, 1.02)); m.caixa((5.4, .14, .08), "A87A4A", b=.02, em=(-.4, 4.6, 2.8)); m.caixa((1.6, .7, .8), "8A5E3A", "madeira", .03, em=(3.1, 3.0, 0))
    [janelao(m, -4.55, y, 1.2, giro=90) for y in (-2.4, .2, 2.7)]; [janelao(m, 4.55, y, 1.2, giro=-90) for y in (-2.4, .2)]; m.caixa((.9, .6, .6), "7A5A3E", b=.03, em=(3.1, 3.0, .8)); [m.junta(plugue(), girar("Z", 40 * i), (2.85 + .17 * (i % 4), 2.9 + .2 * (i // 4), 1.45 + .04 * i), 1.5) for i in range(8)]; return m
def fundo():
    """Parede do fundo da sala de aula, para a camera que olha da lousa para a turma."""
    m = Malha(); m.caixa((9.4, .2, 5.4), "7E9A8A", "parede", .02, em=(0, -4.8, 0)); m.caixa((9.4, .08, .16), BR, b=.02, em=(0, -4.66, 0)); m.caixa((1.3, .12, 2.4), "8A5A3A", "madeira", .03, em=(3.2, -4.66, 0)); m.bola(.07, AM, "liso", em=(2.75, -4.56, 1.1)); [m.caixa((1.1, .04, .8), c, b=.01, em=(x, -4.67, 1.7)) for x, c in ((-3.2, "C8963A"), (-1.7, "8A3A40"), (-.2, "3E5E7A"))]; [m.junta(raio(BR), None, (x, -4.62, 2.1), .5) for x in (-3.2, -1.7, -.2)]; return m
def quarto():
    m = sala("5E7486", "8A6444", 6.6, 6.4); janelao(m, 1.2, 3.1, 1.2, 1.7, 1.4); m.caixa((1.5, 2.7, .28), "6E4E32", "madeira", .04, em=(-1.6, 1.5, .05)); m.caixa((1.45, 2.6, .22), "DCD6CA", b=.1, em=(-1.6, 1.5, .28)); m.caixa((1.6, .12, 1.1), "6E4E32", "madeira", .05, em=(-1.6, 2.92, 0)); m.bola((.45, .26, .12), "EDE8DC", em=(-1.6, 2.45, .58)); m.caixa((.6, .5, .55), "6E4E32", "madeira", .03, em=(-.35, 2.6, 0)); m.torno([(0, .1), (.03, .1), (.05, .02), (.25, .02), (.25, .17), (.45, .1)], "C8963A", em=(-.3, 2.7, .55), seg=16)
    espelho(m, .35, 3.07, .5); m.caixa((1.4, .5, 1.9), "7A5A3E", "madeira", .03, em=(2.4, 2.75, 0)); [m.caixa((1.1, .3, .22), c, b=.02, em=(2.4, 2.6, z)) for c, z in (("8A3A30", .5), ("3E5E7A", .95), ("5E7A44", 1.4))]; m.torno([(0, 1.5), (.02, 1.5)], "8A3A40", em=(.6, -.2, 0), seg=30); m.caixa((.14, 1.25, 2.3), "4A3226", "madeira", .03, em=(3.2, -.4, 0)); m.bola(.09, AM, "liso", em=(3.08, -.85, 1.1)); return m
def beco():
    m = Malha(); m.caixa((5, 16, .1), "4A4A4E", "piso", .01, em=(0, 2, -.1)); [m.caixa((3, 16, 9), c, "parede", .03, em=(s * 3.9, 2, 0)) for s, c in ((-1, "6A4436"), (1, "5A4A44"))]; m.caixa((5.5, 1, 9), "4E4640", "parede", .03, em=(0, 9, 0)); [m.junta(Malha().caixa((.9, 1.1, 1.0), "3E5A48", "metal", .06).caixa((1, 1.2, .12), "2E4638", "metal", .04, em=(0, 0, 1.0)), None, (-1.75, y, 0)) for y in (3.0, 4.6)]
    [m.caixa((.6, .6, .5), "8A6440", b=.03, em=(1.8, y, z)) for y, z in ((3.6, 0), (4.3, 0), (3.9, .5))]; [K.janela(m, -2.4, z, y, giro=90) for y, z in ((0, 4), (4, 4), (2, 6.5))]; m.tubo([(2.3, 5, 0), (2.3, 5, 8.5)], .09, "3A342E", "metal", 7, suave=1); m.caixa((.5, .16, .16), "26282C", "metal", .02, em=(2.2, 2.3, 3.5)); m.torno([(0, .22), (.16, .06)], "26282C", "metal", em=(1.9, 2.3, 3.35), seg=12); m.bola(.10, "FFE0A0", "brilho", em=(1.9, 2.3, 3.34)); return acender(m)
def usina():
    m = Malha(); m.caixa((26, 26, .1), "4E5258", "piso", .01, em=(0, 0, -.1)); m.caixa((26, .4, 12), "56606A", "parede", .03, em=(0, 10, 0)); [m.caixa((.4, 26, 12), "4E5862", "parede", .03, em=(s * 11, 0, 0)) for s in (-1, 1)]; m.torno([(0, 2.6), (.25, 2.6), (.35, 2.4)], "3A3E46", "metal", seg=40); m.torno([(.26, 2.52), (.31, 2.52)], CI, "brilho", seg=40); m.torno([(.3, 1.9), (.55, 1.85)], "5A5E66", "metal", seg=36)
    m.caixa((1.0, .85, .28), "7A2E34", b=.09, em=(0, 0, .55)); m.caixa((1.1, .26, 1.7), "7A2E34", b=.1, em=(0, .5, .55)); [m.caixa((.2, .9, .55), "B8923E", "metal", .06, em=(s * .6, 0, .55)) for s in (-1, 1)]; m.caixa((1.3, .3, .16), "B8923E", "metal", .05, em=(0, .5, 2.2))
    for s in (-1, 1):
        for y in (1.5, 5.6):                                                # bobinas gigantes
            x = s * (4.2 if y < 3 else 6.2); m.torno([(0, .9), (.4, .9), (.45, .35), (5, .35), (5.05, .7), (5.3, .85), (5.8, .7), (5.95, .1)], "8A8E94", "metal", em=(x, y, 0), seg=20); [m.torno([(z, .58), (z + .09, .66), (z + .18, .58)], "B0602E", "metal", em=(x, y, 0), seg=20, tampa=False) for z in np.arange(.7, 4.8, .34)]
        m.tubo([(s * .6, .5, .9), (s * 1.7, .9, .25), (s * 3, 1.3, .15), (s * 4.0, 1.4, .5)], .10, "17181B", seg=8); m.tubo([(s * .5, .6, 1.9), (s * 1.6, 3, .6), (s * 4, 5, .2), (s * 6, 5.5, .5)], .10, "B8342A", seg=8)
    m.caixa((7, .5, 4.2), "2A2E36", b=.1, em=(0, 9.5, 4)); m.caixa((6.4, .2, 3.6), "16242E", "liso", .05, em=(0, 9.2, 4.3)); [m.caixa((1.05, .1, 2.8), "4FE07A", "brilho", .04, em=(-2.3 + 1.15 * i, 9.05, 4.7)) for i in range(5)]
    for i in range(6): m.caixa((1.5, .9, 1.3), "6A7078", "metal", .05, em=(-8.8 + 3.5 * i, 8.4, 0)); [m.bola(.07, ("4FE07A", "F2C33A", "E0352B")[j], "brilho", em=(-9.1 + 3.5 * i + .25 * j, 7.94, 1.0), seg=8, an=6) for j in range(3)]
    return m
def cozinha():
    m = sala("A8845A", "B0A48E", 8.4, 7, mat="pedra"); janelao(m, -.2, 3.42, 1.35, 1.6, 1.2)
    m.caixa((1.05, .85, 2.15), "D8D8D2", "liso", .08, em=(-3.2, 2.8, 0)); m.caixa((1.07, .04, .03), "8A8A86", b=.005, em=(-3.2, 2.37, 1.45)); m.caixa((.05, .08, .4), "8A8A86", "metal", .02, em=(-2.8, 2.34, .95))
    m.caixa((.95, .85, 1.0), "E0DED6", "liso", .06, em=(-1.95, 2.8, 0)); m.torno([(0, .33), (.05, .33), (.06, .25)], "4A6A7E", "liso", R=girar("X", 90), em=(-1.95, 2.38, .48), seg=22)
    m.caixa((3.6, .8, .95), "6E4E32", "madeira", .03, em=(2.2, 2.9, 0)); m.caixa((3.7, .9, .08), "CFC8BA", "pedra", .02, em=(2.2, 2.88, .95)); m.caixa((1.25, .12, .78), "16181C", "liso", .04, em=(1.6, 2.95, 1.12)); m.caixa((1.12, .02, .64), "6AC0D8", "brilho", .01, em=(1.6, 2.88, 1.19)); m.caixa((.8, .45, .42), "2A2C32", "liso", .04, em=(3.2, 2.85, 1.03)); m.caixa((.5, .02, .28), "F2B04A", "brilho", .01, em=(3.1, 2.62, 1.1))
    m.torno([(0, .24), (.04, .24), (.06, .03), (1.15, .03)], "3A5A6A", "metal", em=(3.3, .9, 0), seg=16); a = np.linspace(0, 6.283, 21); m.tubo([(3.3 + .34 * math.cos(q), .82, 1.45 + .34 * math.sin(q)) for q in a], .02, "3A5A6A", "metal", 6, suave=1); [m.bola((.13, .02, .07), "6A9AB0", em=V(3.3, .84, 1.45) + girar("Y", 120 * i) @ V(.17, 0, 0), R=girar("Y", 120 * i)) for i in range(3)]; return m
def avenida():
    """Rua principal: predios variados, casa do Tel (esquerda, y=-9), torre no fundo e estacao de recarga na ponta de ca."""
    B = {}; r = random.Random(21); K.r_.seed(9)
    def poe(n, m, x, y, giro=0, e=1.0): B.setdefault(n, Malha()).junta(m, girar("Z", giro), (x, y, 0), e)
    par = ("8E6A56", "7C7468", "9A7A5E", "74564A", "6E8088", "A08A62", "7A5648", "86806E"); lo = ("4E5A50", "6A3A34", "38485A", "8A6A2E")
    for i in range(9):
        y = 34 - i * 8.6
        for s in (-1, 1):
            q = i * 2 + (s > 0)
            if s < 0 and i == 5: poe("casa", K.predio(6.2, 5.6, 2, "A8503A", "2E3A44", 40, "38485A"), -9.6, y, 90); continue
            if y < -26: continue
            poe(f"q{int(s > 0)}{i // 3}", K.predio(6.6 + .5 * (q % 3), 5.6, 3 + (q * 7) % 3, par[q % 8], sem=q + 3, loja=lo[q % 4], plano=q % 2 == 0), s * 9.8, y, -90 * s)
    poe("torre", K.relogio(), 0, 46)
    for i in range(16): s = -1 if i % 2 else 1; poe(f"fundo{int(s > 0)}", K.predio(6.6, 6, 5 + i % 3, par[(i * 3) % 8], sem=50 + i, plano=i % 3 > 0), s * (20 + 3 * (i % 3)), 44 - i * 5.2, -90 * s + r.uniform(-8, 8))
    for i in range(5): poe("fundo2", K.predio(7, 6, 4 + i % 3, par[i], sem=80 + i, plano=i % 2 > 0), -20 + i * 10, -52, 180)
    for i in range(8):
        for s in (-1, 1): y = 36 - i * 8.6; poe("verde", K.poste(), s * 4.5, y, 0 if s < 0 else 180); (poe("verde", K.brocolis(r.uniform(.8, 1.1)), s * 6.0, y - 4.2) if not (s < 0 and i in (4, 5)) and y > -26 else 0)
    for x, y, g in ((-5.6, 6, 90), (5.6, 14, -90), (5.6, -12, -90)): poe("verde", tomada_rua(), x, y, g)
    c = Malha(); c.caixa((130, 150, .1), "8A8272", "pedra", .02, em=(0, -2, -.12)); c.caixa((7.9, 96, .05), "5E5E62", "piso", .02, em=(0, 0, 0))
    for s in (-1, 1): c.caixa((3.4, 72, .16), "6E6A64", "pedra", .04, em=(s * 5.6, 10, 0)); [c.caixa((3.1, 1.75, .08), ("8E887C", "969084", "868074")[i % 3], "pedra", .02, em=(s * 5.6, 45 - i * 2, .13)) for i in range(36)]
    for i in range(20): c.caixa((.16, 1.7, .055), "B8B4A8", b=.03, em=(0, 43 - i * 3.9, .03))
    for y in (20, -4, -20): [c.caixa((.5, 2.2, .055), "B8B4A8", b=.03, em=(-3.2 + i * 1.07, y, .035)) for i in range(7)]
    B["chao"] = c; poe("estacao", estacao(), 0, -35, 180); return {k: acender(m) for k, m in B.items()}
