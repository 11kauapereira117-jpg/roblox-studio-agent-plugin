"""Lugares brasileiros V3.5: onibus de linha, supermercado de bairro, cozinha de familia; e pecas de cozinha, mercado, rua e celular.
FONTE24=letra.ttf blender -b --factory-startup --python-exit-code 1 -P kitbr35.py -- PASTA lugares|coisas
Chao sempre em y .06, frente = +z. Na cozinha o fogao e a pia ficam na FRENTE (z .62 a 1.15): quem cozinha olha para a camera."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit35 import *
from kit24 import escreve
CO = ("E8574A", "F2B93B", "3FA7C9", "7CB85A", "F1EADB", "9B6BB0", "E8894A")
def piso(L, x0, x1, z0, z1, a, b, p=.50, xad=False):
    r = np.random.default_rng(7)
    for i, x in enumerate(np.arange(x0 + p / 2, x1, p)):
        for j, z in enumerate(np.arange(z0 + p / 2, z1, p)): L.caixa((x, .02, z), (p - .008, .08, p - .008), (a, b)[(i + j) % 2] if xad else mistura_(a, b, r.random()), "m22_piso", .005)
    L.caixa(((x0 + x1) / 2, -.03, (z0 + z1) / 2), (x1 - x0, .08, z1 - z0), "6A5A4C", "m22_reboco", .001)
def onibus():
    S = "S_35_onibus"; L = Lug(S, (0, 0, 0)); W = 1.36; am, az, cz = "E9A93A", "2F5F86", "D9DCDC"
    L.caixa((0, .02, -1.2), (2 * W, .08, 7.6), "4A4E54", "m22_couro", .002); [L.caixa((0, .063, z), (.52, .008, .10), "8A8F94", "m22_couro", .001) for z in np.arange(-4.6, 2.4, .32)]
    for s in (1, -1):
        x = s * (W + .05); L.caixa((x, .50, -1.2), (.10, .96, 7.6), cz, "m16_plastico", .01); L.caixa((x - s * .055, .72, -1.2), (.02, .10, 7.6), am, "m16_plastico", .005); L.caixa((x, 2.20, -1.2), (.10, .42, 7.6), cz, "m16_plastico", .01); [L.caixa((x, 1.50, z), (.11, 1.10, .11), "3A3E44", "m16_plastico", .02) for z in np.arange(-5.0, 2.7, 1.16)]
        L.caixa((x, 1.64, -1.2), (.05, .035, 7.6), "3A3E44", "m16_metal", .005); L.tubo([(s * .52, 2.12, -4.9), (s * .52, 2.12, 2.4)], .020, am, "m16_metal", 10)
        for i, z in enumerate(np.arange(-4.4, 2.2, .56)): L.caixa((s * .52, 1.98, z), (.022, .24, .035), "2A2C30", "m22_couro", .005); L.tubo([(s * .52 + .062 * math.cos(q), 1.80 + .062 * math.sin(q), z) for q in np.linspace(0, 2 * pi, 19)], .009, "E6E2D6", "m16_plastico", 7)
        for z in (-3.9, -2.75, -1.6, -.45):                                 # bancos duplos virados para a frente
            c = az if z != -.45 else "B5473F"; L.caixa((s * .87, .50, z), (.90, .12, .46), c, "m16_plastico", .04); L.caixa((s * .87, .88, z - .23), (.90, .74, .10), c, "m16_plastico", .05, giro(-.10, "x")); L.caixa((s * .87, .56, z + .01), (.82, .03, .40), mistura_(c, "FFFFFF", .16), "m16_pano", .015); [L.caixa((s * .87 + q, .25, z), (.05, .40, .34), "8A8F94", "m16_metal", .01) for q in (-.36, .36)]; L.tubo([(s * .46, 1.22, z - .27), (s * .46, 1.30, z - .27), (s * 1.26, 1.30, z - .27), (s * 1.26, 1.22, z - .27)], .018, am, "m16_metal", 8)
        for z in (-2.45, .15): L.tubo([(s * .50, .06, z), (s * .50, 2.32, z)], .021, am, "m16_metal", 10)
    L.caixa((0, 2.44, -1.2), (2 * W + .2, .08, 7.6), "ECEDEA", "m16_plastico", .01); [L.caixa((0, 2.392, z), (.34, .02, .9), "FFF3D2", "m16_luz", .005) for z in (-3.6, -1.6, .4)]
    L.caixa((0, .60, -5.0), (2 * W, 1.10, .10), cz, "m16_plastico", .01); L.caixa((0, 2.2, -5.0), (2 * W, .44, .10), cz, "m16_plastico", .01); L.caixa((0, 1.62, -5.02), (2 * W, .95, .02), "B9D3DC", "m22_tela", .003); L.caixa((.0, .50, -4.72), (2.5, .12, .46), az, "m16_plastico", .04); L.caixa((0, .88, -4.92), (2.5, .72, .10), az, "m16_plastico", .05)
    L.caixa((0, 2.22, -4.93), (1.5, .24, .02), "1E2226", "m16_plastico", .01); escreve(S, "PARADA SOLICITADA", (0, 2.22, -4.91), .115, "FF6A3A", None, .006, "m22_tela")
    L.caixa((-1.28, 1.95, -1.05), (.02, .20, .62), "F1EADB", "m18_papel", .003); L.caixa((1.28, 1.95, -1.05), (.02, .20, .62), "F2C230", "m18_papel", .003)
def lata(L, x, y, z, c, e=1.0): L.torno([(.044 * e, 0), (.050 * e, .006), (.050 * e, .124 * e), (.044 * e, .130 * e), (.01, .127 * e)], (x, y, z), "C9CCCE", "m16_metal", 18); L.torno([(.0515 * e, .018 * e), (.0515 * e, .110 * e)], (x, y, z), c, "m18_papel", 18); L.torno([(.0525 * e, .050 * e), (.0525 * e, .080 * e)], (x, y, z), "F6F1E6", "m18_papel", 18)
def mercado():
    S = "S_35_mercado"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(11); piso(L, -4.2, 4.2, -5.0, 3.4, "E3DDCF", "D3CBBB", .6)
    L.caixa((0, 1.8, -5.05), (8.6, 3.6, .12), "EFE3C2", "m22_reboco", .004); L.caixa((0, 2.72, -4.95), (8.6, .60, .08), "C8402F", "m16_plastico", .02); escreve(S, "SUPERMERCADO BOM PREÇO", (0, 2.72, -4.88), .34, "FFF3D2", None, .02); L.caixa((0, 2.38, -4.93), (8.6, .08, .06), "F2B93B", "m16_plastico", .01)
    L.caixa((4.25, 1.8, -1), (.12, 3.6, 8.6), "EFE3C2", "m22_reboco", .004)
    def gondola(x, z, w, h=1.72, an=0, n=4, sem=0):
        G = Lug(S, (x, 0, z), an); G.caixa((0, h / 2 + .06, -.20), (w, h, .06), "E6E0D0", "m16_metal", .01); G.caixa((0, .12, 0), (w, .14, .44), "C8402F", "m16_plastico", .01); q = np.random.default_rng(sem + 3)
        for k in range(n):
            y = .20 + k * (h - .12) / n; G.caixa((0, y, 0), (w, .025, .42), "F1EADB", "m16_metal", .004); G.caixa((0, y - .02, .215), (w, .055, .012), "F2B93B", "m18_papel", .002); px = -w / 2 + .06
            while px < w / 2 - .10:
                c = CO[q.integers(7)]; t = q.integers(3); m = q.integers(2, 5); u = (.105, .125, .145)[t]
                for _ in range(m):
                    if px > w / 2 - .06: break
                    if t == 0: [lata(G, px, y + .013 + .13 * j, .10, c) for j in range(2)]
                    elif t == 1: hh = .22 + .05 * q.random(); G.caixa((px, y + .013 + hh / 2, .06), (.112, hh, .20), c, "m18_papel", .008); G.caixa((px, y + .013 + hh * .6, .163), (.085, hh * .28, .006), "F6F1E6", "m18_papel", .003)
                    else: G.torno([(.052, 0), (.056, .02), (.056, .16), (.022, .21), (.022, .25), (.01, .255)], (px, y + .013, .08), c, "m16_plastico", 14); G.torno([(.0575, .05), (.0575, .12)], (px, y + .013, .08), "F6F1E6", "m18_papel", 14)
                    px += u
                px += .03
    gondola(-1.95, -3.5, 2.8, 1.9, 0, 4, 1); gondola(1.55, -3.9, 2.8, 1.9, 0, 4, 2); gondola(-3.75, -1.0, 3.6, 1.8, math.pi / 2, 4, 3)
    # banca de frutas
    F = Lug(S, (-2.15, 0, -1.55)); F.caixa((0, .36, 0), (1.5, .60, .80), "7A5238", "m16_madeira", .02); [F.caixa((-.5 + .5 * i, .74, 0), (.46, .16, .78), "9A6A42", "m16_madeira", .02, giro(.16, "x")) for i in range(3)]
    for i, (c, e) in enumerate((("E07B2A", .058), ("C9382F", .054), ("8DB84A", .060))):
        for k in range(30): F.bola((-.67 + .5 * i + .085 * (k % 5), .84 + .052 * (k // 15) - .11 * ((k // 5 % 3) - 1) * 1.0 * .16 * 6 * .5, -.22 + .20 * (k // 5 % 3) + .01 * (k % 2)), e, mistura_(c, "FFFFFF", .10 * r.random()), "m16_plastico", 10)
    F.tubo([(-.7, .7, -.38), (-.7, 1.55, -.38)], .015, "8A8F94", "m16_metal", 8); F.tubo([(.7, .7, -.38), (.7, 1.55, -.38)], .015, "8A8F94", "m16_metal", 8); F.caixa((0, 1.55, -.38), (1.5, .30, .03), "F2C230", "m18_papel", .01); escreve(S, "FRUTA FRESCA", (-2.15, 1.55, -1.91), .17, "B5302A", None, .008, "m18_papel")
    # caixa registradora (a mae trabalha aqui): balcao em x .55..2.35, z -.95; ela fica atras, z -1.45
    C = Lug(S, (1.45, 0, -.95)); C.caixa((0, .44, 0), (1.9, .76, .60), "F1EADB", "m16_plastico", .02); C.caixa((0, .50, .305), (1.9, .16, .012), "C8402F", "m16_plastico", .004); C.caixa((0, .845, 0), (1.96, .05, .66), "8A8F94", "m16_metal", .01); C.caixa((-.35, .874, 0), (1.10, .012, .44), "2A2C30", "m22_couro", .003); C.caixa((.62, .96, -.04), (.40, .16, .36), "3A3E44", "m16_plastico", .03); C.caixa((.62, 1.20, -.10), (.36, .27, .05), "2A2C30", "m16_plastico", .02, giro(.12, "x")); C.caixa((.62, 1.20, -.130), (.31, .21, .012), "9BD8C4", "m22_tela", .004, giro(.12, "x")); C.tubo([(-.92, .85, -.24), (-.92, 2.05, -.24)], .02, "8A8F94", "m16_metal", 10); C.caixa((-.92, 2.15, -.24), (.46, .28, .08), "C8402F", "m16_plastico", .03); escreve(S, "CAIXA 3", (.53, 2.15, -1.145), .125, "FFF3D2", None, .008); C.caixa((-.92, 2.36, -.24), (.10, .10, .08), "7CE08A", "m22_tela", .03)
    [C.caixa((-.75 + .16 * i, .93, .04 * (-1) ** i), (.12, .10 + .05 * (i % 2), .16), CO[i], "m18_papel", .01) for i in range(3)]
    # estufa de salgados na ponta do balcao
    E = Lug(S, (3.05, 0, -.95)); E.caixa((0, .46, 0), (.90, .80, .60), "E6E0D0", "m16_plastico", .02); E.caixa((0, .90, 0), (.92, .05, .62), "9A6A42", "m16_madeira", .01); [E.caixa((q, 1.17, w), (.03, .50, .03), "8A8F94", "m16_metal", .004) for q in (-.42, .42) for w in (-.27, .27)]; E.caixa((0, 1.44, 0), (.90, .05, .60), "C8402F", "m16_plastico", .01); E.caixa((0, 1.405, 0), (.7, .015, .3), "FFD890", "m16_luz", .003); E.caixa((0, 1.16, 0), (.84, .015, .52), "C9CCCE", "m16_metal", .002)
    for y in (.93, 1.17): [E.torno([(.01, 0), (.045, .010), (.055, .040), (.040, .080), (.014, .115), (.002, .128)], (-.32 + .13 * i, y, -.14 + .15 * j), "D08A3C", "m22_reboco", 14) for i in range(6) for j in range(3)]
    escreve(S, "SALGADOS", (3.05, 1.445, -.64), .10, "FFF3D2", None, .008)
    for x, z, a, b in ((-2.6, -2.6, "ARROZ", "19,90"), (0, -2.9, "FEIJÃO", "7,99"), (2.4, -2.6, "CAFÉ", "OFERTA")):
        L.caixa((x, 2.50, z), (.86, .56, .015), "F2C230", "m18_papel", .003); escreve(S, a, (x, 2.61, z + .012), .17, "B5302A", None, .004, "m18_papel"); escreve(S, b, (x, 2.40, z + .012), .19, "2A2C30", None, .004, "m18_papel"); [L.tubo([(x + q, 2.78, z), (x + q, 3.4, z)], .004, "8A8F94", "m16_metal", 4) for q in (-.36, .36)]
    T = "S_35_mercadot"; U = Lug(T, (0, 0, 0)); U.caixa((0, 3.55, -1), (8.6, .1, 8.6), "E6E4DC", "m16_plastico", .004); [U.caixa((x, 3.47, z), (.22, .05, 1.5), "FFF8E6", "m16_luz", .01) for x in (-2.6, 0, 2.6) for z in (-3.6, -1.2, 1.2)]
def cozinha():
    S = "S_35_cozinha"; L = Lug(S, (0, 0, 0)); W, D_, H = 2.75, 2.7, 2.85; par, azu, bra, md = "E7CF9C", "DCE9E4", "F0E8D6", "8A6040"
    piso(L, -W, W, -D_, 3.6, "B5573F", "EADFC8", .42, True)
    zj0, zj1 = -.55, .75                                                    # fundo com janela em x zj0..zj1
    for x0, x1, y0, y1 in ((-W, zj0, 0, H), (zj1, W, 0, H), (zj0, zj1, 0, 1.12), (zj0, zj1, 2.18, H)):
        for a, b, c in ((0, 1.40, azu), (1.40, H, par)):
            u, v = max(a, y0), min(b, y1)
            if v > u: L.caixa(((x0 + x1) / 2, (u + v) / 2, -D_ - .06), (x1 - x0, v - u, .12), c, "m22_reboco", .002)
    for i, x in enumerate(np.arange(-W + .11, W, .22)):                      # azulejo com desenho
        for j, y in enumerate(np.arange(.17, 1.38, .22)):
            if zj0 - .1 < x < zj1 + .1 and y > 1.05: continue
            L.caixa((x, y, -D_ + .004), (.212, .212, .012), azu if (i + j) % 3 else "F6F4EC", "m16_ceramica", .003)
            if (i + j) % 3 == 0: L.caixa((x, y, -D_ + .012), (.09, .09, .004), "4F86A8", "m18_papel", .001, giro(.785, "z")); L.caixa((x, y, -D_ + .015), (.04, .04, .004), "F2B93B", "m18_papel", .001, giro(.785, "z"))
    L.caixa((0, 1.405, -D_ + .01), (2 * W, .045, .04), "4F86A8", "m16_ceramica", .005)
    for x in (zj0, zj1, (zj0 + zj1) / 2): L.caixa((x, 1.65, -D_ - .02), (.06, 1.10, .12), bra, "m16_madeira", .008)
    for y in (1.12, 2.18): L.caixa((.10, y, -D_ - .0), (1.42, .06, .22), bra, "m16_madeira", .008)
    L.caixa((.1, 1.7, -4.6), (7, 4, .1), "D6E6EC", "m22_tela", .01); L.bola((-.5, 1.0, -4.0), .75, "6E9A54", "m22_folhas", 12); L.bola((.9, .9, -4.1), .8, "5C8A4C", "m22_folhas", 12); L.caixa((.45, 1.75, -4.4), (1.1, .9, .2), "D98A5A", "m22_reboco", .01); L.caixa((.45, 2.28, -4.35), (1.3, .16, .5), "A8482F", "m22_reboco", .02)
    for s, xo in ((1, zj0 - .12), (-1, zj1 + .12)):                          # cortininha
        n = 22; V = []; F = []
        for i in range(n):
            q = i / (n - 1); x = xo + s * q * .34; z = -D_ + .13 + .024 * math.sin(q * 30)
            for k in range(5): V.append((x - s * .05 * (k / 4) ** 2 * q, 2.20 - k / 4 * .86, z))
        for i in range(n - 1): F += [(i * 5 + k, i * 5 + k + 1, i * 5 + 6 + k, i * 5 + 5 + k) for k in range(4)]
        poe(S, "m18_pano2", V, F, hexa("F4C95A"), True)
    L.tubo([(zj0 - .2, 2.23, -D_ + .13), (zj1 + .2, 2.23, -D_ + .13)], .012, md, "m16_madeira", 8)
    for i, x in enumerate((-.25, .1, .45)): L.torno([(.055, 0), (.075, .10), (.08, .11), (.01, .10)], (x, 1.15, -D_ + .05), "B5653F", "m16_ceramica", 16); [L.bola((x + .04 * math.cos(k * 1.3), 1.30 + .03 * (k % 3), -D_ + .05 + .04 * math.sin(k * 1.3)), .045, ("5E7F4A", "6F8F52")[k % 2], "m22_folhas", 7) for k in range(6)]
    # geladeira com imas e fotos (esquerda ao fundo), armario, prateleira, filtro
    G = Lug(S, (-1.85, 0, -2.28)); G.caixa((0, .95, 0), (.82, 1.76, .72), "D9E4DC", "m16_plastico", .06); G.caixa((0, 1.30, .365), (.80, .015, .02), "9AA8A0", "m16_metal", .002); [G.caixa((.32, y, .385), (.035, .30, .05), "C9CCCE", "m16_metal", .012) for y in (1.10, 1.52)]
    for i, (x, y, c) in enumerate(((-.22, 1.62, "E8574A"), (-.05, 1.55, "F2B93B"), (.12, 1.65, "3FA7C9"), (-.20, 1.05, "7CB85A"), (.05, .98, "E8574A"))): G.caixa((x, y, .368), (.13, .16, .006), "F6F1E6", "m18_papel", .002, giro(.1 * (-1) ** i, "z")); G.bola((x, y + .07, .375), .018, c, "m16_plastico", 8)
    G.torno([(.10, 0), (.13, .10), (.14, .12), (.01, .10)], (-.15, 1.83, 0), "F2B93B", "m16_ceramica", 18); [G.bola((-.15 + .07 * math.cos(k * 1.6), 1.95, .07 * math.sin(k * 1.6)), .05, ("E07B2A", "8DB84A", "C9382F", "F2C230")[k], "m16_plastico", 10) for k in range(4)]
    A_ = Lug(S, (1.75, 0, -2.42)); A_.caixa((0, .46, 0), (1.7, .80, .50), "F0E8D6", "m16_madeira", .02); A_.caixa((0, .88, .01), (1.76, .05, .56), "6B625A", "m16_pedra", .01); [A_.caixa((-.55 + .55 * i, .46, .255), (.50, .68, .02), "E0B07A", "m16_madeira", .012) for i in range(3)]; [A_.bola((-.38 + .55 * i, .60, .28), .018, "8A6040", "m16_madeira", 8) for i in range(3)]
    A_.caixa((.1, 1.82, .02), (1.5, .04, .30), md, "m16_madeira", .008); [A_.torno([(.055, 0), (.06, .02), (.06, .15 + .03 * (i % 2)), (.05, .17 + .03 * (i % 2)), (.01, .18 + .03 * (i % 2))], (-.5 + .16 * i, 1.84, .02), CO[i], "m16_ceramica", 16) for i in range(4)]; A_.torno([(.11, 0), (.12, .16), (.115, .18)], (-.50, .905, -.02), "B5653F", "m16_pedra", 22); A_.torno([(.115, .18), (.125, .20), (.12, .34), (.05, .38), (.01, .40)], (-.50, .905, -.02), "C0704A", "m16_pedra", 22); A_.torno([(.07, 0), (.08, .13), (.04, .20), (.035, .22), (.01, .22)], (-.18, .905, .0), "3F6F8C", "m16_metal", 18)
    [L.tubo([(1.62 + .13 * i, 1.72, -D_ + .06), (1.62 + .13 * i, 1.50 - .03 * (i % 2), -D_ + .06)], .008, "C9CCCE", "m16_metal", 6) for i in range(3)]
    L.caixa((-1.1, 2.02, -D_ + .02), (.34, .44, .012), "F1EADB", "m18_papel", .003); L.caixa((-1.1, 2.15, -D_ + .03), (.34, .16, .010), "4E8A5A", "m18_papel", .003); [L.caixa((-1.21 + .055 * (i % 5), 2.03 - .045 * (i // 5), -D_ + .03), (.028, .022, .006), "7A6A5A", "m18_papel", .001) for i in range(25)]
    # parede esquerda com vao de janela (sol) e direita com porta
    for z0, z1, y0, y1 in ((-D_, -1.7, 0, H), (-.3, 3.6, 0, H), (-1.7, -.3, 0, 1.0), (-1.7, -.3, 2.25, H)):
        for a, b, c in ((0, 1.40, azu), (1.40, H, par)):
            u, v = max(a, y0), min(b, y1)
            if v > u: L.caixa((-W - .06, (u + v) / 2, (z0 + z1) / 2), (.12, v - u, z1 - z0), c, "m22_reboco", .002)
    for z in (-1.7, -1.0, -.3): L.caixa((-W, 1.62, z), (.10, 1.25, .06), bra, "m16_madeira", .008)
    for a, b, c in ((0, 1.40, azu), (1.40, H, par)): L.caixa((W + .06, (a + b) / 2, .45), (.12, b - a, 6.3), c, "m22_reboco", .002)
    L.caixa((W - .01, 1.08, -.9), (.05, 2.04, .92), "A9764C", "m16_madeira", .012); [L.caixa((W - .04, y, -.9), (.02, .78, .66), "95643E", "m16_madeira", .01) for y in (.60, 1.56)]; L.bola((W - .07, 1.05, -.56), .032, "C9B27A", "m16_metal", 10)
    # mesa de jantar com toalha (direita, z -.75)
    M = Lug(S, (1.05, 0, -1.0)); M.caixa((0, .745, 0), (1.30, .05, .78), "F4EFE4", "m16_pano", .02); [M.caixa((x, .38, z), (.06, .70, .06), md, "m16_madeira", .01) for x in (-.56, .56) for z in (-.30, .30)]; [M.caixa((x, .772, 0), (.05, .004, .78), "D8584A", "m16_pano", .001) for x in np.arange(-.6, .61, .15)]; [M.caixa((0, .774, z), (1.30, .004, .04), "D8584A", "m16_pano", .001) for z in np.arange(-.34, .35, .17)]; [M.caixa((0, .66, z), (1.32, .16, .012), "F4EFE4", "m16_pano", .004) for z in (-.395, .395)]
    # FOGAO e PIA na frente (vistos por tras: a camera esta onde seria a parede)
    B = Lug(S, (0, 0, .86)); B.caixa((-.62, .45, 0), (.74, .78, .56), "F1EDE2", "m16_metal", .025); B.caixa((-.62, .855, 0), (.76, .035, .58), "3A3E44", "m16_metal", .01); [B.torno([(.095, .02), (.10, .035), (.06, .035)], (-.62 + s * .18, .855, z), "1E2022", "m16_ferro", 18) for s in (1, -1) for z in (-.14, .14)]
    for s in (1, -1):
        for z in (-.14, .14): [B.caixa((-.62 + s * .18, .905, z), (.22, .014, .014), "1E2022", "m16_ferro", .003, giro(a, "y")) for a in (0, math.pi / 2)]
    B.caixa((.60, .45, 0), (1.62, .78, .54), "E0B07A", "m16_madeira", .02); [B.caixa((x, .45, .275), (.48, .66, .016), "D09A62", "m16_madeira", .01) for x in (.08, .60, 1.12)]
    for x0, x1, z0, z1 in ((-.23, .28, -.29, .29), (.92, 1.45, -.29, .29), (.28, .92, -.29, -.20), (.28, .92, .20, .29)): B.caixa(((x0 + x1) / 2, .865, (z0 + z1) / 2), (x1 - x0, .05, z1 - z0), "8E8A84", "m16_pedra", .004)
    B.caixa((.60, .70, 0), (.64, .02, .40), "C9CCCE", "m16_metal", .004); [B.caixa((x, .78, 0), (.012, .17, .40), "C9CCCE", "m16_metal", .003) for x in (.285, .915)]; [B.caixa((.60, .78, z), (.64, .17, .012), "C9CCCE", "m16_metal", .003) for z in (-.20, .20)]; B.tubo([(.60, .89, .24), (.60, 1.13, .24), (.60, 1.17, .19), (.60, 1.16, .06), (.60, 1.12, .04)], .015, "C9CCCE", "m16_metal", 10); [B.bola((.60 + s * .09, .92, .24), .022, "C9CCCE", "m16_metal", 10) for s in (1, -1)]
    T = "S_35_cozinhat"; U = Lug(T, (0, 0, 0)); U.caixa((0, H + .05, .4), (2 * W + .3, .10, 6.4), "EFE6D0", "m16_plastico", .004); U.tubo([(.1, H, -.5), (.1, 2.42, -.5)], .008, "3A3632", "m16_ferro", 6); U.torno([(.03, .20), (.05, .16), (.20, 0), (.185, 0), (.04, .15)], (.1, 2.24, -.5), "C8584A", "m16_metal", 26); U.bola((.1, 2.28, -.5), .055, "FFE9B8", "m16_luz", 12)
PELE, CAB = "D79C78", "4A2A1E"
def mini(L, x, y, z, e, blusa="B5574E", riso=True, quem="mae", an=0):      # rosto pequeno e legivel para fotos e telas
    p, c = dict(mae=(PELE, CAB), teo=("DDA27A", "5A3828"), filho=("DDA27A", "553628"))[quem]; q = lambda a, b, d: (x + a * e, y + b * e, z + d * e * .5); C = lambda a, b, w, h, cor, k=1: L.caixa(q(a, b, .02 * k), (w * e, h * e, .02 * e), cor, "m18_papel", .004 * e)
    C(0, -.34, .62, .30, blusa, 1); C(0, .06, .44, .46, p, 2)
    if quem == "mae": C(0, .30, .52, .16, c, 3); C(-.24, .08, .08, .40, c, 3); C(.24, .08, .08, .40, c, 3); C(0, .42, .20, .12, c, 2)
    else: C(0, .30, .50, .15, c, 3); C(.16 if quem == "teo" else -.14, .22, .16, .08, c, 3)
    if quem == "filho": C(0, -.10, .44, .14, c, 3)
    [C(s * .10, .10, .055, .085, "2A1A14", 4) for s in (1, -1)]; C(0, -.085, .16, .035, "8A3028", 5); [riso and C(s * .085, -.062, .035, .035, "8A3028", 5) for s in (1, -1)]; [C(s * .10, .175, .085, .022, c, 5) for s in (1, -1)]
def coisas():
    N = lambda n: Lug(n, (0, 0, 0))
    # panela de feijao, tampa, concha, prato, talher
    L = N("panela35"); L.torno([(.01, 0), (.155, 0), (.170, .02), (.172, .17), (.180, .175), (.165, .175), (.158, .03), (.01, .02)], (0, 0, 0), "B9BEC2", "m16_metal", 36); L.torno([(.158, .125), (.08, .130), (.01, .128)], (0, 0, 0), "5A2E1E", "m16_vidrop", 30, onda=(.02, 7, lambda y: 1.0)); [L.bola((.12 * math.sqrt(k / 26) * math.cos(k * 2.4), .131, .12 * math.sqrt(k / 26) * math.sin(k * 2.4)), .015, ("7A3F28", "6A3422")[k % 2], "m22_couro", 7) for k in range(26)]; [L.caixa((s * .205, .14, 0), (.06, .025, .09), "2A2C30", "m16_plastico", .01) for s in (1, -1)]
    L = N("tampa35"); L.torno([(.176, 0), (.172, .012), (.10, .035), (.01, .042)], (0, 0, 0), "C9CCCE", "m16_metal", 32); L.torno([(.012, .04), (.03, .06), (.028, .078), (.01, .082)], (0, 0, 0), "2A2C30", "m16_plastico", 14)
    L = N("concha35"); L.torno([(.01, -.035), (.035, -.028), (.052, 0), (.048, 0), (.03, -.022), (.01, -.028)], (0, -.26, .05), "C9CCCE", "m16_metal", 20); L.tubo([(0, -.255, .005), (0, -.20, -.005), (0, .0, 0), (0, .10, .0)], .010, "C9CCCE", "m16_metal", 8); L.tubo([(0, .0, 0), (0, .10, 0)], .016, "8A6040", "m16_madeira", 10)
    L = N("feijao35"); L.torno([(.05, 0), (.06, .008), (.125, .030), (.120, .034), (.06, .016), (.01, .014)], (0, 0, 0), "F6F1E6", "m16_ceramica", 30); L.torno([(.098, .028), (.05, .040), (.01, .042)], (.012, 0, 0), "5A2E1E", "m16_vidrop", 24, onda=(.06, 5, lambda y: 1.0)); L.torno([(.050, .026), (.040, .060), (.01, .070)], (-.055, 0, .0), "FBF7EC", "m16_pano", 18, onda=(.05, 9, lambda y: 1.0)); [L.bola((.03 + .04 * math.cos(k * 2.4), .044, .04 * math.sin(k * 2.4)), .012, "7A3F28", "m22_couro", 6) for k in range(8)]
    L = N("prato_sujo35"); L.torno([(.05, 0), (.06, .008), (.125, .026), (.120, .030), (.06, .014), (.01, .012)], (0, 0, 0), "EFE9DB", "m16_ceramica", 28); L.torno([(.06, .017), (.01, .018)], (.02, 0, .01), "8A5A38", "m16_vidrop", 14, onda=(.2, 4, lambda y: 1.0))
    L = N("prato_limpo35"); L.torno([(.05, 0), (.06, .008), (.125, .026), (.120, .030), (.06, .014), (.01, .012)], (0, 0, 0), "FAF7EE", "m16_ceramica", 28); L.torno([(.112, .0285), (.104, .026)], (0, 0, 0), "4F86A8", "m16_ceramica", 28)
    L = N("caneca35"); L.torno([(.036, 0), (.042, .01), (.042, .09), (.036, .09), (.034, .012), (.01, .012)], (0, 0, 0), "4F86A8", "m16_ceramica", 20); L.tubo([(.04, .075, 0), (.07, .07, 0), (.072, .03, 0), (.04, .02, 0)], .007, "4F86A8", "m16_ceramica", 8)
    L = N("espuma35"); [L.bola((.10 * math.cos(k * 2.4) * (k / 14) ** .5, .015 + .02 * ((k * 7) % 3), .08 * math.sin(k * 2.4) * (k / 14) ** .5), .026 + .008 * (k % 3), "F7FBFC", "m16_plastico", 9) for k in range(14)]
    L = N("bolha35"); L.bola((0, 0, 0), .022, "E8F6FA", "m22_bolha", 18)
    L = N("pano35"); n = 12; V = []; F = []
    for i in range(n):
        for j in range(n): x, y = i / (n - 1) - .5, j / (n - 1) - .5; V.append((x * .34, y * .30, .020 * math.sin(i * 1.1) * math.cos(j * .8)))
    F = [(i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j) for i in range(n - 1) for j in range(n - 1)]; poe("pano35", "m18_pano2", V, F, hexa("F4F0E4"), True); [L.caixa((0, y, .024), (.33, .022, .004), "D8584A", "m18_papel", .001) for y in (-.11, .11)]
    for i in range(3): L = N("vapor35_%d" % i); poe("vapor35_%d" % i, "m22_vapor", *_bolota(i), hexa("FFFFFF"), True)
    L = N("bucha35"); L.caixa((0, 0, 0), (.09, .035, .06), "F2C230", "m16_pano", .01); L.caixa((0, .02, 0), (.09, .012, .06), "4E8A5A", "m16_pano", .004)
    # mercado e rua
    for i, c in enumerate(("C8402F", "4E8A5A", "F2B93B")): lata(N("lata35_%d" % i), 0, 0, 0, c, 1.25)
    L = N("sacola35"); L.torno([(.10, 0), (.13, .04), (.13, .24), (.10, .27), (.08, .26)], (0, -.36, 0), "E9ECEA", "m16_pano", 16, onda=(.05, 6, lambda y: 1.0)); [L.tubo([(s * .07, -.10, 0), (s * .04, 0, 0), (0, .03, 0)], .008, "E9ECEA", "m16_pano", 6) for s in (1, -1)]; L.caixa((0, -.21, .128), (.12, .07, .012), "C8402F", "m18_papel", .004); [L.torno([(.02, 0), (.026, .10), (.01, .15)], (.04 * s, -.12, .03), "7CB85A", "m22_folhas", 8) for s in (1, -1)]
    L = N("caixa24h35"); L.caixa((0, .95, 0), (.86, 1.90, .60), "2F5F86", "m16_plastico", .05); L.caixa((0, 1.74, .31), (.78, .22, .03), "F2B93B", "m16_plastico", .01); escreve("caixa24h35", "BANCO 24H", (0, 1.74, .33), .125, "1E3A54", None, .006); L.caixa((0, 1.36, .30), (.62, .42, .04), "1E2226", "m16_plastico", .02); L.caixa((0, .98, .38), (.70, .06, .26), "C9CCCE", "m16_metal", .012, giro(.18, "x")); [L.caixa((-.14 + .075 * (k % 3), 1.025 - .010 * (k // 3), .36 + .055 * (k // 3)), (.055, .022, .040), "F1EADB", "m16_plastico", .006, giro(.18, "x")) for k in range(9)]; L.caixa((.22, 1.03, .36), (.16, .022, .03), "1E2226", "m16_plastico", .004); L.caixa((0, .70, .31), (.44, .08, .03), "1E2226", "m16_plastico", .008); L.caixa((0, .05, 0), (.94, .10, .68), "3A3E44", "m16_plastico", .02)
    for n, c, a, b in (("tela_pin35", "BFE3EE", "SENHA:", "_ _ _ _"), ("tela_erro35", "F06A54", "SENHA", "ERRADA")): L = N(n); L.caixa((0, 0, 0), (.56, .36, .012), c, "m22_tela", .003); escreve(n, a, (0, .075, .010), .115, "1E2A34" if n[5] == "p" else "FFFFFF", None, .003, "m18_papel"); escreve(n, b, (0, -.075, .010), .115, "1E2A34" if n[5] == "p" else "FFFFFF", None, .003, "m18_papel")
    L = N("cartao35"); L.caixa((0, 0, 0), (.17, .108, .008), "7A4FB0", "m16_plastico", .003); L.caixa((-.045, .012, .005), (.034, .026, .004), "E8C35A", "m16_metal", .001); L.caixa((.0, -.03, .005), (.12, .010, .003), "F1EADB", "m18_papel", .001)
    L = N("mega35"); L.caixa((0, 0, 0), (.20, .30, .006), "F6F1E6", "m18_papel", .002); L.caixa((0, .115, .004), (.20, .065, .004), "2F8F5A", "m18_papel", .001); escreve("mega35", "MEGA", (0, .115, .007), .052, "FFFFFF", None, .002, "m18_papel"); [L.caixa((-.066 + .033 * (k % 5), .055 - .033 * (k // 5), .004), (.022, .022, .003), "8FC0A4" if k not in (3, 11, 17) else "1E2226", "m18_papel", .001) for k in range(25)]
    L = N("caneta35"); L.tubo([(0, -.07, 0), (0, .07, 0)], .009, "2F5FA8", "m16_plastico", 8); L.torno([(.009, 0), (.002, .02)], (0, .07, 0), "F2B93B", "m16_metal", 8)
    L = N("grafico35"); L.caixa((0, 0, 0), (.50, .36, .012), "F6F1E6", "m18_papel", .003); [L.caixa((-.18 + .09 * i, -.13 + .5 * h, .010), (.06, h, .010), "7CB85A", "m18_papel", .003) for i, h in enumerate((.05, .08, .07, .14, .22))]; L.tubo([(-.20, -.07, .02), (-.09, -.02, .02), (-.02, -.05, .02), (.17, .14, .02)], .010, "C8402F", "m16_plastico", 6); L.caixa((.17, .14, .02), (.05, .05, .012), "C8402F", "m16_plastico", .002, giro(.785, "z"))
    L = N("dinheiro35"); L.caixa((0, 0, 0), (.22, .11, .004), "8FBF8A", "m18_papel", .001); L.caixa((0, 0, .003), (.18, .075, .002), "B9D9AE", "m18_papel", .001); L.torno([(.026, 0), (.001, .001)], (0, 0, .004), "5E9A62", "m18_papel", 14, giro(math.pi / 2, "x"))
    # celular: tela para +z; versoes de tela
    def fone(n, tela, cor="1E2226"): L = N(n); L.caixa((0, 0, 0), (.150, .285, .018), cor, "m16_plastico", .008); L.caixa((0, 0, .010), (.136, .268, .004), tela, "m22_tela" if tela != "1E2226" else "m16_plastico", .002); L.caixa((-.035, .105, -.011), (.045, .055, .008), "3A3E44", "m16_plastico", .004); L.bola((-.035, .112, -.015), .012, "0E1012", "m16_vidrop", 8); return L
    L = fone("cel_grava35", "F1DFB8"); mini(L, .0, -.02, .013, .16, "E8DFCB"); L.torno([(.010, 0), (.001, .002)], (-.045, .110, .014), "E8302A", "m22_tela", 12, giro(math.pi / 2, "x")); escreve("cel_grava35", "REC", (-.005, .110, .014), .028, "2A2C30", None, .001, "m18_papel")
    L = fone("cel_fotos35", "F6F1E6"); escreve("cel_fotos35", "MÃE  368 FOTOS", (0, .113, .013), .0165, "2A2C30", None, .001, "m18_papel")
    for k in range(12): x, y = -.044 + .044 * (k % 3), .078 - .050 * (k // 3); L.caixa((x, y, .013), (.040, .045, .002), CO[(k * 5) % 7], "m18_papel", .001); mini(L, x, y - .002, .0145, .042, CO[(k * 3 + 1) % 7])
    L = fone("cel_videos35", "20242A"); escreve("cel_videos35", "VÍDEOS", (0, .03, .013), .034, "F6F1E6", None, .001, "m18_papel"); escreve("cel_videos35", "0", (0, -.045, .013), .095, "F06A54", None, .001, "m22_tela")
    L = fone("cel_selfie35", "F1DFB8"); mini(L, .0, -.02, .013, .075, "E8DFCB"); mini(L, -.045, .0, .013, .07, "BC4E30", True, "teo"); mini(L, .045, .012, .013, .075, "4E6A72", True, "filho")
    for i, (q, f) in enumerate((("B5574E", "BFD4D8"), ("4E6A72", "F2D79A"), ("F2B93B", "C8D8B8"), ("2F6E57", "E8C4B0"), ("9B6BB0", "D8E4C8"), ("E8574A", "CFDDE8"))): L = N("foto35_%d" % i); L.caixa((0, 0, 0), (.30, .36, .008), "FBF8F0", "m18_papel", .003); L.caixa((0, .025, .005), (.26, .27, .003), f, "m18_papel", .001); mini(L, 0, .02, .007, .23, q)
    L = N("foto_nos35"); L.caixa((0, 0, 0), (.46, .36, .03), "8A6040", "m16_madeira", .012); L.caixa((0, 0, .014), (.40, .30, .006), "F2D79A", "m18_papel", .001); mini(L, -.115, -.01, .018, .20, "BC4E30", True, "teo"); mini(L, .12, .025, .018, .21, "4E6A72", True, "filho"); mini(L, 0, -.035, .022, .20, "E8DFCB")
    L = N("foto_mae35"); L.caixa((0, 0, 0), (.27, .34, .03), "9A7A4A", "m16_madeira", .012); L.caixa((0, 0, .014), (.21, .28, .006), "BFD4D8", "m18_papel", .001); mini(L, 0, -.01, .018, .21)
    L = N("pulseira35"); L.torno([(.066, -.022), (.072, -.018), (.072, .018), (.066, .022), (.062, 0)], (0, 0, 0), "2A2C30", "m16_plastico", 24); L.caixa((0, 0, .074), (.075, .055, .012), "4FB2FF", "m22_tela", .004); L.caixa((0, 0, .081), (.045, .010, .003), "F6FBFF", "m22_tela", .001)
    L = N("tela_tv35"); L.caixa((0, 0, 0), (.70, .52, .010), "9CB4C4", "m22_tela", .02); [L.caixa((0, y, .007), (.70, .035, .003), "6E8898", "m22_tela", .001) for y in (-.18, -.06, .09, .2)]
    L = N("antena35"); [L.tubo([(0, 0, 0), (s * .26, .40, 0)], .008, "C8C8CC", "m16_metal", 6) for s in (1, -1)]; L.bola((.20, .31, 0), .045, "B9BEC2", "m16_pano", 9); L.torno([(.05, 0), (.04, .03), (.01, .035)], (0, -.02, 0), "2A2C30", "m16_plastico", 14)
    L = N("lagrima35"); L.torno([(.001, -.014), (.010, -.008), (.011, 0), (.005, .012), (.001, .020)], (0, 0, 0), "CFEBF8", "m16_vidrop", 12)
    for i, (h, c) in enumerate(((2.6, "D98A5A"), (3.4, "7FA8A0"), (2.2, "E3C06A"), (3.0, "C97A6A"))): L = N("casa_passa35_%d" % i); L.caixa((0, h / 2, 0), (.5, h, 3.2), c, "m22_reboco", .02); [L.caixa((s * .26, 1.5 + 1.1 * j, -.8 + 1.6 * k), (.04, .7, .6), "4E6A7A", "m16_vidrop", .01) for s in (1, -1) for j in range(1 + (h > 2.8)) for k in range(2)]; L.caixa((0, h + .06, 0), (.7, .14, 3.4), "A8482F", "m22_reboco", .02)
def _bolota(i):
    r = np.random.default_rng(i); V = []; F = []; n, m = 22, 14
    for a in range(m + 1):
        for b in range(n): t = pi * a / m; p = 2 * pi * b / n; k = .085 * (1 + .18 * math.sin(3 * p + i) * math.sin(t)); V.append((k * math.sin(t) * math.cos(p), k * math.cos(t) * 1.1, k * math.sin(t) * math.sin(p)))
    for a in range(m): F += [(a * n + b, a * n + (b + 1) % n, a * n + n + (b + 1) % n, a * n + n + b) for b in range(n)]
    return V, F
def lugares(): onibus(); mercado(); cozinha()
if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); globals()[q](); exporta(q + "35")
