"""Lugar e objetos V3.5: sala de casa brasileira (piso frio, janela com grade, estante com TV de tubo, filtro de barro, corredor aceso ao fundo) e pecas que quebram.
FONTE24=letra.ttf blender -b --factory-startup --python-exit-code 1 -P kit35.py -- PASTA sala|soltas|festa"""
import os, sys, math
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + "/../v30", AQ + "/../v25", AQ + "/../v24", AQ + "/../v22", AQ + "/../v20"]
from kit25 import *
from kit22 import mistura_
W35, D35, H35 = 3.35, 3.0, 2.95
def retrato(L, x, y, z, w, h, mold, ceu, gente, a=0):                      # porta-retrato com gente de verdade desenhada em blocos
    g = giro(a, "z"); L.caixa((x, y, z), (w, h, .035), mold, "m16_madeira", .012, g); L.caixa((x, y, z + .016), (w - .07, h - .07, .012), ceu, "m18_papel", .003, g); n = len(gente)
    for i, (pele, cab, roupa, e) in enumerate(gente): px = x + (i - (n - 1) / 2) * w * .26; L.caixa((px, y - h * .24, z + .028), (w * .22, h * .30 * e, .010), roupa, "m18_papel", .004); L.caixa((px, y - h * .02 * (2 - e), z + .030), (w * .14, w * .14, .012), pele, "m18_papel", .004); L.caixa((px, y - h * .02 * (2 - e) + w * .06, z + .034), (w * .155, w * .06, .014), cab, "m18_papel", .004)
def sala():
    S = "S_35_sala"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(35); par, bar, bra = "DCC69C", "5F9C94", "F0E8D6"
    for i, x in enumerate(np.arange(-W35 + .26, W35 + .3, .52)):            # piso frio com rejunte
        for j, z in enumerate(np.arange(-D35 + .26, 6.0, .52)): L.caixa((x, .02, z), (.512, .08, .512), mistura_("BFA383", "A98A6B", r.random()), "m22_piso", .006)
    L.caixa((0, -.01, 1.5), (2 * W35, .08, 9.2), "7A6552", "m22_reboco", .001)
    # fundo com vao do corredor em x 1.25..2.25
    for x0, x1 in ((-W35, 1.22), (2.28, W35)): c, w = (x0 + x1) / 2, x1 - x0; L.caixa((c, H35 / 2 + .53, -D35 - .08), (w, H35 - 1.06, .16), par, "m22_reboco", .004); L.caixa((c, .55, -D35 - .08), (w, 1.02, .16), bar, "m22_reboco", .004); L.caixa((c, 1.075, -D35 + .005), (w, .05, .035), bra, "m16_madeira", .008); L.caixa((c, .125, -D35 + .01), (w, .13, .035), bra, "m16_madeira", .008)
    L.caixa((1.75, 2.56, -D35 - .08), (1.08, .80, .16), par, "m22_reboco", .004); [L.caixa((x, 1.10, -D35 + .0), (.10, 2.16, .22), "7B5A40", "m16_madeira", .012) for x in (1.20, 2.30)]; L.caixa((1.75, 2.20, -D35), (1.20, .10, .22), "7B5A40", "m16_madeira", .012)
    # corredor e cozinha ao fundo
    L.caixa((1.75, .02, -4.6), (1.3, .08, 3.2), "A98A6B", "m22_piso", .004); [L.caixa((x, 1.4, -4.6), (.10, 2.9, 3.1), "C7B48F", "m22_reboco", .004) for x in (1.10, 2.44)]; L.caixa((1.77, 1.4, -6.2), (1.5, 2.9, .10), "D8C49A", "m22_reboco", .004); L.caixa((1.77, .50, -5.92), (1.25, .86, .50), "E6DFD0", "m16_madeira", .02); L.caixa((1.77, .96, -5.90), (1.30, .06, .56), "6B625A", "m16_pedra", .01); L.caixa((1.77, 1.95, -6.05), (1.2, .62, .30), "E6DFD0", "m16_madeira", .02); L.torno([(.12, 0), (.15, .16), (.13, .18), (.02, .20)], (1.95, 1.0, -5.85), "9AA0A6", "m16_metal", 20); L.caixa((1.77, 2.80, -4.6), (.7, .04, .7), "FFE2AE", "m16_luz", .01); L.caixa((1.77, 2.86, -4.6), (1.4, .05, 3.2), "CFC4AA", "m22_reboco", .004)
    # parede da janela (esquerda), com vao de verdade: o sol entra por ele
    x = -W35 - .08; za, zb, ya, yb = -1.75, .15, 1.02, 2.32
    for z0, z1, y0, y1 in ((-D35, za, 0, H35), (zb, 6.0, 0, H35), (za, zb, 0, ya), (za, zb, yb, H35)):
        if y0 < 1.05 and y1 > 1.1: L.caixa((x, (1.06 + y1) / 2, (z0 + z1) / 2), (.16, y1 - 1.06, z1 - z0), par, "m22_reboco", .003); L.caixa((x, .53, (z0 + z1) / 2), (.16, 1.06, z1 - z0), bar, "m22_reboco", .003)
        else: L.caixa((x, (y0 + y1) / 2, (z0 + z1) / 2), (.16, y1 - y0, z1 - z0), bar if y0 == 0 else par, "m22_reboco", .003)
    for z in (za, zb, (za + zb) / 2): L.caixa((x, (ya + yb) / 2, z), (.12, yb - ya + .1, .07), bra, "m16_madeira", .01)
    for y in (ya, yb): L.caixa((x + .02, y, (za + zb) / 2), (.22, .07, zb - za + .16), bra, "m16_madeira", .01)
    for z in np.arange(za + .16, zb, .19): L.tubo([(x - .08, ya, z), (x - .08, yb, z)], .010, "3A3632", "m16_ferro", 6)
    L.tubo([(x + .20, yb + .16, za - .35), (x + .20, yb + .16, zb + .35)], .018, "7B5A40", "m16_madeira", 8)
    for z0, s in ((za - .30, 1), (zb + .30, -1)):                           # cortina de pano com pregas
        n = 30; V = []; F = []
        for i in range(n):
            q = i / (n - 1); z = z0 + s * q * .52; xo = x + .20 + .035 * math.sin(q * 26)
            for k in range(6): V.append((xo * 1.0 + .02 * k / 5 * math.sin(q * 26 + 1), yb + .14 - k / 5 * 2.05, z + s * .02 * k * math.sin(q * 9)))
        for i in range(n - 1): F += [(i * 6 + k, i * 6 + k + 1, i * 6 + 7 + k, i * 6 + 6 + k) for k in range(5)]
        poe(S, "m18_pano2", V, F, hexa("D9C9A6"), True)
    L.caixa((-5.6, 1.4, -.8), (.1, 7, 9), "CFE0EA", "m22_tela", .01); L.bola((-4.9, 1.0, -1.6), .7, "5C8A4C", "m22_folhas", 12); L.bola((-4.8, .9, -.4), .6, "6E9A54", "m22_folhas", 12)
    # parede direita
    L.caixa((W35 + .08, 2.0, 1.5), (.16, 1.9, 9.0), par, "m22_reboco", .003); L.caixa((W35 + .08, .53, 1.5), (.16, 1.06, 9.0), bar, "m22_reboco", .003); L.caixa((W35 - .005, 1.075, 1.5), (.035, .05, 9.0), bra, "m16_madeira", .008)
    # sofa com manta de croche
    a, b = -1.35, -2.42; sf = "3F6A86"; L.caixa((a, .30, b), (2.15, .30, .86), sf, "m16_pano", .07); [L.caixa((a + s * .50, .52, b + .06), (.98, .22, .76), mistura_(sf, "FFFFFF", .06), "m16_pano", .08) for s in (1, -1)]; [L.caixa((a + s * .50, .90, b - .30), (.98, .62, .24), mistura_(sf, "FFFFFF", .03), "m16_pano", .09, giro(-.14, "x")) for s in (1, -1)]; [L.caixa((a + s * 1.13, .55, b), (.24, .62, .88), sf, "m16_pano", .09) for s in (1, -1)]
    for i in range(6): L.caixa((a - .86 + .13 * i, 1.215, b - .30), (.125, .05, .32), ("C8684A", "E3C06A", "7A9A8A")[i % 3], "m16_pano", .02); L.caixa((a - .86 + .13 * i, .96, b - .150), (.125, .50, .035), ("C8684A", "E3C06A", "7A9A8A")[i % 3], "m16_pano", .012, giro(-.14, "x"))
    L.caixa((a + .62, .80, b + .02), (.44, .40, .16), "B5764A", "m16_pano", .08, giro(-.3, "x") @ giro(.2, "z")); L.caixa((a - .1, .078, -.55), (2.7, .025, 1.75), "8A6A58", "m16_pano", .01); L.caixa((a - .1, .086, -.55), (2.45, .025, 1.5), "BFA88C", "m16_pano", .01); L.caixa((a - .1, .092, -.55), (2.1, .025, 1.18), "9C5F48", "m16_pano", .01)
    # estante da TV na parede direita
    P = Lug(S, (W35 - .32, 0, .1), -math.pi / 2); md = "7A583E"; P.caixa((0, .30, 0), (2.0, .46, .48), md, "m16_madeira", .02); [P.caixa((q, .30, .25), (.60, .36, .02), mistura_(md, "FFFFFF", .10), "m16_madeira", .01) for q in (-.65, 0, .65)]; [P.bola((q + .2, .30, .27), .018, "C9B27A", "m16_metal", 8) for q in (-.65, 0, .65)]
    P.caixa((0, .90, -.02), (.98, .70, .46), "2A2A2E", "m16_plastico", .06); P.caixa((-.09, .91, .215), (.72, .54, .03), "4E5A60", "m16_vidrop", .05); [P.bola((.39, .76 + .10 * k, .22), .026, "8A8A8E", "m16_plastico", 10) for k in range(4)]; P.tubo([(0, 1.25, -.05), (-.26, 1.62, -.08)], .006, "C8C8CC", "m16_metal", 5); P.tubo([(0, 1.25, -.05), (.22, 1.66, -.08)], .006, "C8C8CC", "m16_metal", 5); P.caixa((0, 1.262, .0), (.66, .012, .40), "F1EADB", "m16_pano", .004)
    [P.caixa((.78, .56 + .035 * i, .02), (.24, .032, .20), ("8A3F3A", "3F5F7A", "C9A24A", "4E6A4A")[i % 4], "m18_papel", .004, giro(.12 * math.sin(i * 2))) for i in range(5)]; P.torno([(.07, 0), (.085, .08), (.06, .15), (.05, .15), (.01, .02)], (-.76, .53, .04), "C98B5A", "m16_ceramica", 18)
    # canto: filtro de barro, planta, relogio, quadros
    L.caixa((.50, .42, -2.70), (.56, .74, .46), "8A6544", "m16_madeira", .02); L.caixa((.50, .80, -2.70), (.62, .035, .52), "9A7450", "m16_madeira", .01); L.torno([(.15, 0), (.17, .04), (.175, .22), (.165, .25)], (.42, .82, -2.70), "B5653F", "m16_pedra", 26); L.torno([(.165, .25), (.18, .28), (.175, .46), (.15, .50), (.05, .53), (.045, .56), (.01, .57)], (.42, .82, -2.70), "C0704A", "m16_pedra", 26); L.tubo([(.42, .89, -2.53), (.42, .89, -2.47), (.42, .86, -2.45)], .014, "E8E4DA", "m16_plastico", 7); L.torno([(.036, 0), (.044, .11), (.040, .11), (.03, .01), (.01, .01)], (.66, .82, -2.60), "BFD0D4", "m16_vidrop", 14)
    L.torno([(.15, 0), (.20, .26), (.21, .30), (.17, .30), (.02, .26)], (2.82, .06, -2.55), "8F4A33", "m16_ceramica", 22)
    for i in range(9): q = i * 2.4; h = .62 + .30 * r.random(); t = .16 + .10 * r.random(); c0 = np.array([2.82 + .07 * math.cos(q), .32, -2.55 + .07 * math.sin(q)]); P1 = c0 + np.array([t * math.cos(q) * .5, h, t * math.sin(q) * .5]); V = [tuple(c0 + np.array([-.035 * math.sin(q), 0, .035 * math.cos(q)])), tuple(c0 - np.array([-.035 * math.sin(q), 0, .035 * math.cos(q)])), tuple((c0 + P1) / 2 + np.array([-.045 * math.sin(q), 0, .045 * math.cos(q)])), tuple((c0 + P1) / 2 - np.array([-.045 * math.sin(q), 0, .045 * math.cos(q)])), tuple(P1)]; poe(S, "m22_folhas", V, [(0, 1, 3, 2), (2, 3, 4)], hexa(("5E7F4A", "6F8F52", "4F7044")[i % 3]), False)
    L.torno([(.01, 0), (.20, 0), (.22, .02), (.22, .05), (.19, .05), (.01, .045)], (.50, 2.22, -D35 + .01), "6A4A34", "m16_madeira", 34, giro(math.pi / 2, "x")); L.torno([(.185, .046), (.01, .048)], (.50, 2.22, -D35 + .015), "F3EBDA", "m18_papel", 34, giro(math.pi / 2, "x")); L.caixa((.50, 2.265, -D35 + .08), (.012, .10, .008), "2A2420", "m16_plastico", .002); L.caixa((.55, 2.22, -D35 + .08), (.11, .010, .008), "2A2420", "m16_plastico", .002)
    te, ma, ir = ("DDA27A", "5A3828", "BC4E30", .92), ("D79C78", "4A2A1E", "B5574E", 1.0), ("C08A66", "8E867C", "C9B78E", 1.0)
    retrato(L, -2.35, 1.98, -D35 + .02, .46, .56, "6A4A34", "BFD4D8", [ma, te], .02); retrato(L, -1.72, 2.12, -D35 + .02, .62, .46, "9A7A4A", "D9CFA8", [ir, ma, te]); retrato(L, -1.05, 1.93, -D35 + .02, .38, .48, "6A4A34", "C8D8B8", [te], -.03); L.caixa((-.35, 1.92, -D35 + .02), (.40, .56, .012), "F1EADB", "m18_papel", .003); L.caixa((-.35, 2.09, -D35 + .03), (.40, .20, .010), "A8563E", "m18_papel", .003); [L.caixa((-.48 + .065 * (i % 5), 1.93 - .055 * (i // 5), -D35 + .030), (.034, .026, .006), "7A6A5A", "m18_papel", .001) for i in range(25)]
    L.caixa((1.02, 1.32, -D35 + .015), (.085, .13, .02), "F1EADB", "m16_plastico", .008); L.caixa((1.02, 1.32, -D35 + .03), (.03, .05, .015), "E0D8C6", "m16_plastico", .004)
    T = "S_35_teto"; Lug(T, (0, 0, 0)).caixa((0, H35 + .05, 1.5), (2 * W35 + .3, .10, 9.2), "EFE6D0", "m16_plastico", .004)
def perfil_vaso(): return [(.060, 0), (.078, .015), (.105, .09), (.118, .17), (.100, .25), (.060, .31), (.048, .35), (.062, .395), (.070, .40)]
def soltas():
    L = Lug("bola35", (0, 0, 0)); L.bola((0, 0, 0), .105, "E8E2D4", "m22_couro", 26); g = np.linspace(0, 2 * pi, 41)
    for e in (0, 1, 2): L.tubo([[(math.cos(t) * .1055, math.sin(t) * .1055, 0), (0, math.cos(t) * .1055, math.sin(t) * .1055), (math.sin(t) * .1055, 0, math.cos(t) * .1055)][e] for t in g], .0055, "2E3440", "m22_couro", 6)
    L.torno([(.036, .099), (.034, .104), (.01, .1068)], (0, 0, 0), "B8452F", "m22_couro", 18); L.torno([(.036, .099), (.034, .104), (.01, .1068)], (0, 0, 0), "B8452F", "m22_couro", 18, giro(pi, "x"))
    L = Lug("mesinha35", (0, 0, 0)); L.torno([(.01, .60), (.27, .60), (.285, .615), (.285, .635), (.27, .65), (.01, .65)], (0, 0, 0), "8A5F40", "m16_madeira", 34); [L.tubo([(.17 * math.cos(q), .60, .17 * math.sin(q)), (.23 * math.cos(q), 0, .23 * math.sin(q))], .022, "6E4A32", "m16_madeira", 8) for q in (.6, 2.17, 3.74, 5.31)]; L.torno([(.01, .652), (.20, .652), (.205, .656), (.01, .658)], (0, 0, 0), "F1EADB", "m16_pano", 30, onda=(.012, 14, lambda y: 1.0))
    p = np.array(perfil_vaso()); u = np.linspace(0, 1, 25); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; d /= d[-1]; R_ = np.interp(u, d, p[:, 0]); Y = np.interp(u, d, p[:, 1]); cor_ = lambda y: "3F6F8C" if .10 < y < .125 or .20 < y < .225 else ("E9E3D4" if y < .30 else "3F6F8C")
    def casca(L, r0, r1, a0, a1, o):                                        # pedaco com espessura e miolo de barro
        na = 9; A_ = np.linspace(a0, a1, na); Ys = range(r0, r1 + 1); V = lambda k: [(R_[i] - k) * math.cos(t) - o[0] if j == 0 else ((Y[i] - o[1]) if j == 1 else (R_[i] - k) * math.sin(t) - o[2]) for i in Ys for t in A_ for j in range(3)]
        q = lambda k: [tuple(v) for v in np.array(V(k)).reshape(-1, 3)]; n = len(list(Ys)); P, Q = q(0), q(.011)
        for i in range(n - 1): c = cor_(Y[r0 + i]); poe(L.ob, "m16_ceramica", P[i * na:(i + 2) * na], [(j, na + j, na + j + 1, j + 1) for j in range(na - 1)], hexa(c), True)
        poe(L.ob, "m16_pedra", Q, [(i * na + j, i * na + j + 1, (i + 1) * na + j + 1, (i + 1) * na + j) for i in range(n - 1) for j in range(na - 1)], hexa("B98560"), True)
        if abs(a1 - a0 - 2 * pi) > .01:
            for j in (0, na - 1): poe(L.ob, "m16_pedra", [P[i * na + j] for i in range(n)] + [Q[i * na + j] for i in range(n)], [((i, i + 1, n + i + 1, n + i) if j else (i, n + i, n + i + 1, i + 1)) for i in range(n - 1)], hexa("A8704C"), False)
        for i in (0, n - 1): poe(L.ob, "m16_pedra", P[i * na:(i + 1) * na] + Q[i * na:(i + 1) * na], [((j, j + 1, na + j + 1, na + j) if i == 0 else (j, na + j, na + j + 1, j + 1)) for j in range(na - 1)], hexa("A8704C"), False)
    L = Lug("vaso35", (0, 0, 0)); casca(L, 0, 24, 0, 2 * pi, (0, 0, 0)); L.torno([(.066, .012), (.01, .012)], (0, 0, 0), "A8704C", "m16_pedra", 20); L.torno([(.042, .30), (.01, .31)], (0, 0, 0), "4A3326", "m16_pedra", 14)
    M = []; g = np.random.default_rng(4); faixas = [(0, 7), (7, 14), (14, 19), (19, 24)]
    for f, (r0, r1) in enumerate(faixas):
        n = (4, 6, 4, 3)[f]; a = np.sort((np.arange(n) + g.uniform(-.25, .25, n)) * 2 * pi / n + f * .5)
        for i in range(n):
            a0, a1 = a[i], (a[i + 1] if i < n - 1 else a[0] + 2 * pi); m = (a0 + a1) / 2; k = (r0 + r1) // 2; o = ((R_[k] - .005) * math.cos(m), Y[k], (R_[k] - .005) * math.sin(m)); casca(Lug("caco35_%d" % len(M), (0, 0, 0)), r0, r1, a0, a1, o); M.append([round(float(q), 4) for q in o])
    json.dump(M, open(sys.argv[sys.argv.index("--") + 1] + "/cacos35.json", "w"))
    for i, c in enumerate(("F1ECE0", "BC4E30", "F4F1EA")):                  # tiras rasgadas (borracha, couro, meia)
        L = Lug("tira35_%d" % i, (0, 0, 0)); n = 9; V = []; F = []
        for j in range(n): t = j / (n - 1); w = .018 * (1 - .75 * abs(2 * t - 1) ** 2) * (1 + .3 * math.sin(j * 7)); y = .02 * math.sin(t * 3); V += [(t * .11 - .055, y, -w), (t * .11 - .055, y, w), (t * .11 - .055, y + .008, w), (t * .11 - .055, y + .008, -w)]
        for j in range(n - 1): F += [(j * 4 + k, j * 4 + (k + 1) % 4, j * 4 + 4 + (k + 1) % 4, j * 4 + 4 + k) for k in range(4)]
        poe(L.ob, "m22_couro", V, F + [(0, 3, 2, 1), (n * 4 - 4, n * 4 - 3, n * 4 - 2, n * 4 - 1)], hexa(c), True)
def festa():
    """aniversario de dezoito anos e o portal"""
    r = np.random.default_rng(18); L = Lug("mesa35", (0, 0, 0)); L.caixa((0, .745, 0), (1.72, .05, .80), "F4EFE4", "m16_pano", .02); [L.caixa((x, .37, z), (.07, .72, .07), "7A5238", "m16_madeira", .01) for x in (-.76, .76) for z in (-.30, .30)]
    def saia(p0, p1, n=44):                                                 # toalha com barra de pregas
        p0, p1 = np.array(p0), np.array(p1); d = (p1 - p0) / np.linalg.norm(p1 - p0); o = np.array([d[1], -d[0]]); V = []; F = []
        for i in range(n):
            q = i / (n - 1); c = p0 + (p1 - p0) * q
            for j in range(5): w = .004 + .022 * j / 4 * (1 + math.sin(q * np.linalg.norm(p1 - p0) * 48)); V.append((c[0] + o[0] * w, .765 - .30 * j / 4, c[1] + o[1] * w))
        for i in range(n - 1): F += [(i * 5 + k, i * 5 + k + 1, i * 5 + 6 + k, i * 5 + 5 + k) for k in range(4)]
        poe("mesa35", "m18_pano2", V, F, hexa("E8574A"), True)
    a, b = .865, .405; saia((-a, b), (a, b)); saia((a, b), (a, -b), 24); saia((a, -b), (-a, -b)); saia((-a, -b), (-a, b), 24)
    L.torno([(.01, 0), (.20, 0), (.23, .025), (.22, .03), (.01, .012)], (.56, .77, .05), "F1EADB", "m16_ceramica", 28); [(L.bola((.56 + d * math.cos(q), .81, .05 + d * math.sin(q)), .034, "4A2A1C", "m22_couro", 10), L.torno([(.038, 0), (.034, .012), (.01, .0)], (.56 + d * math.cos(q), .785, .05 + d * math.sin(q)), ("F2C14E", "5BA8D8", "E8574A")[i % 3], "m18_papel", 10)) for i, (d, q) in enumerate([(0, 0)] + [(.085, k * 1.047) for k in range(6)] + [(.165, k * .628) for k in range(10)])]
    def vela(L, x, y, z, e=1.0):
        t = .021 * e; L.tubo([(x - .10 * e, y + .115 * e, z), (x - .065 * e, y + .155 * e, z), (x - .065 * e, y, z)], t, "F6C945", "m16_plastico", 10); [L.tubo([(x + .055 * e + R_ * e * math.cos(q), y + c * e + R_ * e * math.sin(q), z) for q in np.linspace(0, 2 * pi, 19)], t, "F6C945", "m16_plastico", 10) for c, R_ in ((.040, .038), (.118, .032))]
    def bolo(L):
        L.torno([(.01, 0), (.25, 0), (.27, .012), (.01, .014)], (0, 0, 0), "D9D2C4", "m16_metal", 34); ch_, cr = "5A3220", "FBF3E6"
        for R_, y0, h in ((.215, .012, .125), (.145, .150, .105)): L.torno([(R_, 0), (R_, h), (R_ - .012, h + .010), (.01, h + .012)], (0, y0, 0), ch_, "m16_pano", 40); L.torno([(R_ + .006, h * .60), (R_ + .010, h), (R_ - .010, h + .020), (.01, h + .022)], (0, y0, 0), cr, "m16_pano", 60, onda=(.012, 11, lambda y: 1.0)); [L.bola((R_ * .84 * math.cos(q), y0 + h + .035, R_ * .84 * math.sin(q)), .020, ("D8433A" if i % 2 else cr), "m16_plastico", 9) for i, q in enumerate(np.arange(12) * pi / 6)]
    L = Lug("bolo35", (0, 0, 0)); bolo(L); vela(L, 0, .272, 0)
    for s in (0, 1): L = Lug("chama35_%d" % s, (0, 0, 0)); L.torno([(.004, 0), (.013, .012), (.010, .030), (.001, .052)], (0, 0, 0), ("FFD36A", "FFF1B8")[s], "m22_tela", 10)
    L = Lug("vela35", (0, 0, 0)); vela(L, 0, 0, 0)
    L = Lug("massa35", (0, 0, 0)); L.torno([(.30, 0), (.27, .030), (.17, .060), (.10, .085), (.01, .075)], (0, 0, 0), "5A3220", "m16_pano", 40, onda=(.055, 11, lambda y: 1.0)); L.torno([(.24, .035), (.19, .075), (.09, .105), (.01, .095)], (.02, .004, .01), "FBF3E6", "m16_pano", 40, onda=(.09, 8, lambda y: 1.0)); [L.bola((d * math.cos(q), .06, d * math.sin(q)), .020, "D8433A", "m16_plastico", 9) for d, q in ((.12, .4), (.20, 2.1), (.16, 3.6), (.24, 5.1), (.05, 1.2))]
    for i in range(6):                                                      # pedacos: fatia torta de chocolate com creme em cima
        L = Lug("naco35_%d" % i, (0, 0, 0)); e = .040 + .012 * (i % 3); L.caixa((0, 0, 0), (e * 1.6, e, e * 1.2), "5A3220", "m16_pano", e * .3, giro(.3 * i, "y")); L.caixa((.004, e * .55, 0), (e * 1.5, e * .4, e * 1.1), "FBF3E6", "m16_pano", e * .18, giro(.3 * i + .1, "y"))
    L = Lug("creme35", (0, 0, 0)); [L.torno([(R_, -.02), (R_ * .97, .008), (R_ * .75, .017), (R_ * .4, .021), (.002, .022)], (x, y, 0), c, "m16_pano", 34, giro(math.pi / 2, "x"), onda=(w, 5, lambda y: 1.0)) for x, y, R_, w, c in ((0, 0, .050, .07, "FBF3E6"), (.046, -.030, .026, .05, "FBF3E6"), (-.030, -.050, .016, .05, "5A3220"))]
    for i, c in enumerate(("E8574A", "3FA7C9", "F2B93B", "7CB85A")): L = Lug("balao35_%d" % i, (0, 0, 0)); L.torno([(.010, 0), (.020, .012), (.075, .09), (.125, .20), (.130, .27), (.100, .345), (.045, .385), (.002, .392)], (0, 0, 0), c, "m16_plastico", 28); L.torno([(.018, -.018), (.006, 0)], (0, 0, 0), c, "m16_plastico", 10); L.tubo([(.012 * math.sin(k * 1.1), -.02 - .075 * k, .010 * math.cos(k * 1.4)) for k in range(12)], .0028, "F1EADB", "m16_pano", 5)
    ou = "F0B52E"; L = Lug("num1_35", (0, 0, 0)); L.tubo([(-.17, .46, 0), (-.03, .60, 0), (-.02, .56, 0), (-.02, .02, 0)], .075, ou, "m16_metal", 18)
    L = Lug("num8_35", (0, 0, 0)); [L.tubo([(R_ * math.cos(q), c + R_ * math.sin(q), 0) for q in np.linspace(0, 2 * pi, 33)], .072, ou, "m16_metal", 18) for c, R_ in ((.13, .125), (.455, .110))]
    L = Lug("varal35", (0, 0, 0)); n = 13; Y = lambda q: -.20 * (1 - (2 * q - 1) ** 2); P = [(-1.7 + 3.4 * q, Y(q), 0) for q in np.linspace(0, 1, 27)]; L.tubo(P, .006, "F1EADB", "m16_pano", 5)
    for i in range(n): q = (i + .5) / n; x = -1.7 + 3.4 * q; y = Y(q); poe("varal35", "m18_pano2", [(x - .10, y, .004), (x + .10, y, .004), (x, y - .22, .012)], [(0, 2, 1)], hexa(("E8574A", "F2B93B", "3FA7C9", "7CB85A", "F1EADB")[i % 5]), False)
    L = Lug("garrafa35", (0, 0, 0)); L.torno([(.01, 0), (.052, .004), (.056, .03), (.056, .19), (.050, .22), (.020, .29), (.018, .31)], (0, 0, 0), "4A2418", "m16_vidrop", 24); L.torno([(.057, .09), (.057, .16)], (0, 0, 0), "F2B93B", "m18_papel", 24); L.torno([(.022, .305), (.022, .33), (.01, .333)], (0, 0, 0), "E8574A", "m16_plastico", 16)
    L = Lug("coxinha35", (0, 0, 0)); L.torno([(.01, 0), (.045, .010), (.055, .040), (.040, .080), (.014, .115), (.002, .128)], (0, 0, 0), "D08A3C", "m22_reboco", 20); L.torno([(.050, .002), (.062, .038), (.01, -.004)], (0, -.003, 0), "F6F1E6", "m18_papel", 14, onda=(.05, 9, lambda y: 1.0))
    L = Lug("chinelo35", (0, 0, 0)); [L.caixa((0, y, 0), (.115, .018, .27), c, "m22_couro", .008) for y, c in ((.009, "2F5FA8"), (.026, "F1EADB"))]; [L.tubo([(0, .034, .075), (s * .030, .066, .040), (s * .052, .036, -.045)], .009, "2F5FA8", "m22_couro", 8) for s in (1, -1)]
    L = Lug("corda35", (0, 0, 0)); L.tubo(P, .006, "F1EADB", "m16_pano", 5)      # varal sem bandeira: as bandeirinhas sao soltas e batem no vento
    for i, c in enumerate(("E8574A", "F2B93B", "3FA7C9", "7CB85A", "F1EADB")): poe("bandeira35_%d" % i, "m18_pano2", [(-.10, 0, 0), (.10, 0, 0), (-.052, -.105, .004), (.052, -.105, .004), (0, -.22, .010)], [(0, 2, 3), (0, 3, 1), (2, 4, 3), (1, 3, 0), (3, 2, 0), (3, 4, 2)], hexa(c), False); Lug("bandeira35_%d" % i, (0, 0, 0))
    for i, c in enumerate(("E8574A", "3FA7C9", "F2B93B")): L = Lug("copo35_%d" % i, (0, 0, 0)); L.torno([(.004, .004), (.028, .004), (.036, .095), (.039, .098), (.033, .096), (.026, .012), (.004, .012)], (0, 0, 0), c, "m16_plastico", 20)
    L = Lug("prato35", (0, 0, 0)); L.torno([(.004, 0), (.06, .002), (.10, .016), (.098, .020), (.058, .008), (.004, .007)], (0, 0, 0), "F6F1E6", "m18_papel", 26)
    for i, c in enumerate(("F6F1E6", "F2B93B")): L = Lug("guarda35_%d" % i, (0, 0, 0)); L.caixa((0, 0, 0), (.13, .004, .13), c, "m18_papel", .001); L.caixa((.035, .012, 0), (.06, .004, .125), c, "m18_papel", .001, giro(.5, "z"))
    L = Lug("cadeira35", (0, 0, 0)); L.caixa((0, .44, 0), (.42, .045, .40), "9A6A42", "m16_madeira", .015); [L.caixa((x, .22, z), (.045, .43, .045), "7A5238", "m16_madeira", .008) for x in (-.18, .18) for z in (-.17, .17)]; [L.caixa((x, .68, -.18), (.045, .50, .04), "7A5238", "m16_madeira", .008) for x in (-.18, .18)]; [L.caixa((0, y, -.18), (.34, .075, .025), "9A6A42", "m16_madeira", .008) for y in (.62, .76, .89)]
    L = Lug("chapeu35", (0, 0, 0)); L.torno([(.10, 0), (.06, .11), (.002, .23)], (0, 0, 0), "3FA7C9", "m18_papel", 24); L.bola((0, .235, 0), .025, "F2B93B", "m16_pano", 10); L.torno([(.102, 0), (.090, .028)], (0, 0, 0), "F2B93B", "m18_papel", 24)
    # portal: disco em espiral com luz propria, braco solto na frente e aro irregular (raio 1, olhando para +z)
    Lug("portal35", (0, 0, 0)); Lug("espiral35", (0, 0, 0))
    def chapa(nome, mat, R1, z, na=96, nr=20):                              # disco liso; o desenho e do material
        V = [(R1 * j / nr * math.cos(2 * pi * i / na), R1 * j / nr * math.sin(2 * pi * i / na), z - .16 * max(0, 1 - R1 * j / nr) ** 2) for j in range(1, nr + 1) for i in range(na)] + [(0, 0, z - .16)]
        F = [((j - 1) * na + i, j * na + i, j * na + (i + 1) % na, (j - 1) * na + (i + 1) % na) for j in range(1, nr) for i in range(na)] + [(na * nr, i, (i + 1) % na) for i in range(na)]; poe(nome, mat, V, F, np.array([1., 1., 1.]), True)
    chapa("portal35", "m22_portal", 1.02, 0); chapa("espiral35", "m22_halo", 1.45, .05)
    L = Lug("faisca35", (0, 0, 0)); poe("faisca35", "m22_tela", [(0, .05, 0), (.014, 0, 0), (0, -.05, 0), (-.014, 0, 0), (0, 0, .014), (0, 0, -.014)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5)], np.array([.70, .95, 1.0]), False)
if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); globals()[q](); exporta(q + "35")
