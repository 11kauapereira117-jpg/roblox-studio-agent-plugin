"""Lugar e objetos V3.5: sala de casa brasileira (piso frio, janela com grade, estante com TV de tubo, filtro de barro, corredor aceso ao fundo) e pecas que quebram.
FONTE24=letra.ttf blender -b --factory-startup --python-exit-code 1 -P kit35.py -- PASTA sala|soltas"""
import os, sys, math
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + "/../v30", AQ + "/../v25", AQ + "/../v24", AQ + "/../v22", AQ + "/../v20"]
from kit25 import *
from kit22 import mistura_
W35, D35, H35 = 3.35, 3.0, 2.95
def retrato(L, x, y, z, w, h, mold, ceu, gente, a=0):                      # porta-retrato com gente de verdade desenhada em blocos
    g = giro(a, "z"); L.caixa((x, y, z), (w, h, .035), mold, "m16_madeira", .012, g); L.caixa((x, y, z + .016), (w - .07, h - .07, .012), ceu, "m18_papel", .003, g); n = len(gente)
    for i, (pele, cab, roupa, e) in enumerate(gente): px = x + (i - (n - 1) / 2) * w * .26; L.caixa((px, y - h * .24, z + .028), (w * .22, h * .30 * e, .010), roupa, "m18_papel", .004); L.caixa((px, y - h * .02 * (2 - e), z + .030), (w * .14, w * .14, .012), pele, "m18_papel", .004); L.caixa((px, y - h * .02 * (2 - e) + w * .06, z + .034), (w * .155, w * .06, .014), cab, "m18_papel", .004)
def sala():
    S = "S_35_sala"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(35); par, bar, bra = "B9B79A", "8E9A84", "E9E1CF"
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
    a, b = -1.35, -2.42; sf = "6B5A4C"; L.caixa((a, .30, b), (2.15, .30, .86), sf, "m16_pano", .07); [L.caixa((a + s * .50, .52, b + .06), (.98, .22, .76), mistura_(sf, "FFFFFF", .06), "m16_pano", .08) for s in (1, -1)]; [L.caixa((a + s * .50, .90, b - .30), (.98, .62, .24), mistura_(sf, "FFFFFF", .03), "m16_pano", .09, giro(-.14, "x")) for s in (1, -1)]; [L.caixa((a + s * 1.13, .55, b), (.24, .62, .88), sf, "m16_pano", .09) for s in (1, -1)]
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
    T = "S_35_teto"; Lug(T, (0, 0, 0)).caixa((0, H35 + .05, 1.5), (2 * W35 + .3, .10, 9.2), "D6CFBC", "m16_plastico", .004)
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
if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); globals()[q](); exporta(q + "35")
