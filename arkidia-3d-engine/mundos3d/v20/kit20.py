"""Cenarios da V2.0. blender -b --factory-startup --python-exit-code 1 -P kit20.py -- PASTA QUAL ; QUAL = casa aula mercado lixo gelo mesa soltas
Cada um vira QUAL20.glb + QUAL20_mapa.json (letreiros, lampadas e etiquetas presas ao cenario). Todos em volta da origem: so aparece o que o plano pede."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v18"]
import kit_cidade18 as C8
from kit_cidade18 import *
MAPA = C8.MAPA; MAPA["etiquetas"] = []; MAPA["placas"] = []; pi = math.pi
Lugar.letreiro = lambda s, tx, c, px, cor: MAPA["letreiros"].append([tx, *roda(c, s.em, s.ang), s.ang, px, cor, s.ob])      # cada letreiro sabe de que cenario e
def etiq(q, x, y, z, ang=0, w=.6, rola=0.0, ob=""): MAPA["etiquetas"].append([q, x, y, z, ang, w, rola, ob])
def lamp(x, y, z, cor, alc, f): MAPA["lampadas"].append([x, y, z, cor, alc, f])
def letra(tx, x, y, z, ang, px, cor): MAPA["letreiros"].append([tx, x, y, z, ang, px, cor])
def chao(ob, x0, x1, z0, z1, cor, mat, y=.06, n=12, f=None): grade(ob, lambda u, v: (x0 + (x1 - x0) * u, y + (f(x0 + (x1 - x0) * u, z0 + (z1 - z0) * v) if f else 0), z0 + (z1 - z0) * v) if x1 < x0 else (x1 + (x0 - x1) * u, y + (f(x1 + (x0 - x1) * u, z0 + (z1 - z0) * v) if f else 0), z0 + (z1 - z0) * v), n, n, cor, mat, bool(f))
def pocos(ob, n, ax, az, cores, r=None, tam=.07, livre=None):
    r = r or np.random.default_rng(3)
    for i in range(n):
        x, z = r.uniform(*ax), r.uniform(*az); e = tam * r.uniform(.7, 1.6); c = cores[i % len(cores)]
        if livre and livre(x, z): continue
        if i % 3 == 0: bola(ob, (x, .06 + e * .7, z), e, c, "m16_casca", 9)
        elif i % 3 == 1: caixa(ob, (x, .075, z), (e * 1.6, .05, e * 1.2), c, "m18_biscoito", .02, giro(r.random() * 3))
        else: tubo(ob, [(x, .09, z), (x + e * 1.8 * math.cos(i), .09, z + e * 1.8 * math.sin(i))], .03, c, "m16_plastico", 6)
def livro(L, x, y, z, w, h, d, cor): L.caixa((x, y + h / 2, z), (w, h, d), cor, "m18_papel", .02); L.caixa((x, y + h * .72, z + d / 2 + .005), (w * .7, h * .12, .012), "FFF1D0", "m18_papel", .004)
def pote(L, x, y, z, r, h, cor, tampa): L.torno([(r * .9, 0), (r, .04), (r, h * .8), (r * .82, h * .92)], (x, y, z), cor, "m16_geleia", 18); L.torno([(r * .9, h * .9), (r * .92, h * 1.08), (.01, h * 1.1)], (x, y, z), tampa, "m16_metal", 18)


def forro(ob, W, D, H, cor, viga):
    """Teto de papelao com vigas (nao faz sombra: o sol continua entrando)."""
    grade(ob, lambda u, v: (-W + 2 * W * u, H, -D + 8 * v), 6, 6, cor, "m18_papel", False); [caixa(ob, (0, H - .10, z), (2 * W, .22, .24), viga, "m16_madeira", .04) for z in np.arange(-D + .9, 4.2, 1.35)]


def casa():
    """Dentro da casa do heroi: caixinha por dentro, cama-lata de sardinha, janela para a rua acesa."""
    S = "S_20_casa"; L = Lugar(S, (0, 0, 0)); W, D, H = 4.3, 3.4, 4.9; r = np.random.default_rng(4)
    for i, z in enumerate(np.arange(-D + .2, 4.2, .42)):
        for j in range(5): x = -W + .9 + 1.85 * j + .8 * (i % 2) - .4; caixa(S, (max(-W + .5, min(W - .5, x)), .03, z), (1.80, .07, .39), ("B9743A", "A9662F", "C88748")[(i * 2 + j) % 3], "m16_madeira", .02)
    grade(S, lambda u, v: (-W + 2 * W * u, H * v, -D), 6, 6, "C77F6A", "m18_papel", False)
    for i in range(14): caixa(S, (-W + .31 + i * .62, H / 2 + .5, -D + .012), (.24, H - 1.0, .02), "E3A98C", "m18_papel", .005)
    for s, c in ((1, "B96F62"), (-1, "B96F62")):
        grade(S, lambda u, v: (s * W, H * (v if s > 0 else 1 - v), -D + 7.4 * u), 6, 6, c, "m18_papel", False); [caixa(S, (s * (W - .012), H / 2 + .5, -D + .3 + i * .62), (.02, H - 1.0, .24), "D89C82", "m18_papel", .005) for i in range(11)]
        for i in range(8): caixa(S, (s * (W - .06), .50, -D + .45 + i * .9), (.12, .95, .84), ("E8C48A", "DDB478")[i % 2], "m18_biscoito", .05)
    for i in range(10): caixa(S, (-W + .43 + i * .86, .50, -D + .06), (.80, .95, .12), ("E8C48A", "DDB478")[i % 2], "m18_biscoito", .05)
    caixa(S, (0, 1.02, -D + .08), (2 * W, .10, .20), "8E5A34", "m16_madeira", .03); caixa(S, (0, H - .1, -D + .1), (2 * W, .22, .22), "8E5A34", "m16_madeira", .05)
    # janela grande: rua acesa atras do vidro
    caixa(S, (.35, 2.65, -D + .02), (2.3, 1.95, .10), "24306E", "m16_plastico", .02)
    for i in range(26): x, y = r.uniform(-.65, 1.35), r.uniform(1.8, 3.5); caixa(S, (x, y, -D + .075), (.10 + .12 * r.random(), .14 + .14 * r.random(), .012), ("FFC46A", "FF8A5A", "8EDB9A", "7FC8FF", "FFE39A")[i % 5], "m16_luz" if i % 3 else "m16_janela", .01)
    for a, b, c in (((.35, 3.68, .16), (2.60, .16, .26), 0), ((.35, 1.62, .20), (2.70, .14, .42), 0), ((-.82, 2.65, .14), (.14, 2.0, .18), 0), ((1.52, 2.65, .14), (.14, 2.0, .18), 0), ((.35, 2.65, .14), (.07, 1.95, .10), 0), ((.35, 2.70, .14), (2.3, .07, .10), 0)): caixa(S, (a[0], a[1], -D + a[2]), b, "FFF1DC", "m16_madeira", .03)
    for s in (1, -1): V = [(.35 + s * (1.75 - .62 * k + .05 * math.sin(k * 14)), y, -D + .32 + .05 * math.sin(k * 25)) for k in np.linspace(0, 1, 16) for y in (1.45, 3.78)]; poe(S, "m18_pano2", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(15)], hexa("3FA9A0"), True)
    tubo(S, [(-1.6, 3.82, -D + .32), (2.3, 3.82, -D + .32)], .04, "E8C25A", "m16_metal", 8); [vaso(L, x, -D + .42, c, .42) for x, c in ()]
    for x, c in ((-.45, "E4574C"), (1.15, "FFC64F")): M = Lugar(S, (x, 1.68, -D + .30)); vaso(M, 0, 0, c, .55)
    # cama-lata com colcha de guardanapo e travesseiro de marshmallow
    B = Lugar(S, (-2.55, .06, -1.75)); n = 40; P = [((1.15) * abs(math.cos(a)) ** .5 * (1 if math.cos(a) > 0 else -1), 1.50 * abs(math.sin(a)) ** .5 * (1 if math.sin(a) > 0 else -1)) for a in np.linspace(0, 2 * pi, n, False)]
    for k0, y0, k1, y1, c, m in ((1, .10, 1.0, .62, "E8B23E", "m16_metal"), (1.0, .62, 1.05, .66, "F6E3B0", "m16_metal"), (1.05, .66, .93, .66, "F6E3B0", "m16_metal"), (.93, .66, .90, .40, "C98A28", "m16_metal")): poe(S, m, [roda((x * k, y, z * k), B.em, 0) for k, y in ((k0, y0), (k1, y1)) for x, z in P], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], hexa(c), True)
    B.caixa((0, .52, 0), (1.95, .34, 2.65), "FFF6E8", "m16_pano", .14); B.caixa((0, .78, -.98), (1.35, .30, .62), "FFFFFF", "m16_comida", .14)
    for i in range(6):
        for j in range(5): B.caixa((-.86 + i * .344, .715 + .02 * math.sin(i * 1.3 + j), -.38 + j * .36), (.35, .12, .37), ("E2574C", "FFF1DC")[(i + j) % 2], "m16_pano", .03)
    q = np.linspace(0, 4.4 * pi, 40); V = [(-2.55 + s * 1.0, 1.25 + (.40 - .024 * a) * math.sin(a), -3.12 + (.40 - .024 * a) * math.cos(a) * .5) for a in q for s in (-1, 1)]; poe(S, "m16_metal", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(39)] + [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(39)], hexa("F2D48A"), False)
    # criado-mudo de carretel + abajur de limao
    N = Lugar(S, (-1.02, .06, -2.75)); N.torno([(.42, 0), (.42, .08), (.26, .14), (.26, .60), (.42, .66), (.42, .74), (.01, .74)], (0, 0, 0), "D9A05A", "m16_madeira", 22); N.torno([(.27, .16), (.29, .2), (.29, .55), (.27, .58)], (0, 0, 0), "E2574C", "m16_pano", 22, tampa=False); N.torno([(.14, .74), (.10, .80), (.03, .84), (.03, 1.2)], (0, 0, 0), "8D5B34", "m16_madeira", 14); rodela(S, (-1.02, 1.55, -2.72), .34, "FFC83A", .2); lamp(-1.0, 1.75, -2.1, "FFC46A", 4.6, 1.9)
    # estante com potes, livros, trofeu
    E_ = Lugar(S, (3.05, 0, -3.05)); [E_.caixa((0, y, 0), (1.9, .10, .52), "8E5A34", "m16_madeira", .03) for y in (1.55, 2.35, 3.15)]
    for i in range(7): livro(E_, -.80 + i * .16, 2.40, .02, .13, .42 + .10 * (i % 3), .34, ("3E7FC1", "E2574C", "4FA04A", "FFC64F", "9B6AD8")[i % 5])
    for i, (c, t) in enumerate((("D8322F", "F6E3B0"), ("F6B93A", "E2574C"), ("7B3FA0", "F6E3B0"), ("4FA04A", "FFF1DC"))): pote(E_, -.70 + i * .46, 1.60, .02, .17, .46, c, t)
    E_.torno([(.16, 0), (.18, .06), (.05, .12), (.05, .26), (.20, .46), (.22, .60), (.02, .5)], (.62, 2.40, .02), "F2C84A", "m16_metal", 18); vaso(E_, .05, .05, "3E7FC1", .1); M = Lugar(S, (2.55, 3.20, -3.02)); vaso(M, 0, 0, "FF8A5A", .62); etiq(14, 3.62, 3.52, -2.95, 0, .62, .08, S)
    # cozinha: fogao de caixa de fosforo, panela de tampinha, mesa
    F_ = Lugar(S, (3.55, .06, -1.2), -pi / 2); F_.caixa((0, .50, 0), (1.45, 1.0, .85), "D8322F", "m18_papel", .06); F_.caixa((0, .56, .44), (1.0, .55, .04), "FFF1DC", "m18_papel", .02); F_.caixa((0, .56, .47), (.72, .34, .03), "FF9A3A", "m16_janela", .02); F_.caixa((0, 1.04, 0), (1.5, .08, .9), "4A4E66", "m16_metal", .03)
    F_.torno([(.26, 0), (.30, .05), (.30, .30), (.34, .32), (.01, .27)], (-.32, 1.08, 0), "3FA9D8", "m16_metal", 22, onda=(.02, 16, lambda y: 1.0)); F_.torno([(.22, 0), (.26, .16), (.01, .14)], (.38, 1.08, 0), "E8C25A", "m16_metal", 20); [F_.bola((-.32 + .09 * (i % 3 - 1), 1.38 + .05 * (i % 2), .07 * (i // 3 - .5)), .07, "86A654", "m16_casca", 8) for i in range(6)]
    T = Lugar(S, (1.95, .06, .15)); T.torno([(.14, 0), (.34, .05), (.12, .16), (.12, .70), (.20, .74)], (0, 0, 0), "C98A4C", "m16_madeira", 18); T.torno([(.72, .74), (.80, .80), (.78, .90), (.70, .92), (.01, .92)], (0, 0, 0), "F2C84A", "m16_metal", 36, onda=(.03, 21, lambda y: 1.0 if y < .86 else 0)); T.torno([(.09, 0), (.13, .20), (.11, .20), (.01, .05)], (.25, .92, .05), "FFF1DC", "m16_ceramica", 16); T.caixa((-.25, .98, .05), (.34, .12, .26), "D9A05A", "m16_comida", .05)
    for x, z in ((2.95, -.55), (2.85, .85)): J_ = Lugar(S, (x, .06, z)); J_.torno([(.26, 0), (.28, .06), (.26, .46), (.24, .50), (.01, .51)], (0, 0, 0), "D9B98A", "m16_papelao", 18)
    a = np.linspace(0, 2 * pi, 61)                                           # tapete de rodela
    for r0, r1, c, m, y in ((0, 1.35, "F2904A", "m16_pano", .075), (1.35, 1.50, "FFF1DC", "m16_pano", .078), (1.50, 1.62, "D8322F", "m16_pano", .080)): poe(S, m, [(-.15 + q * math.cos(b), y, .55 + q * .82 * math.sin(b)) for b in a for q in (max(r0, .001), r1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(60)], hexa(c), False)
    # porta na parede esquerda, quadros, calendario riscado, ima de letras, varal de luzinha
    Q = Lugar(S, (-W + .05, 0, 1.55), pi / 2); K.porta(Q, 0, 0, "2F8F86", 1.15, 2.15); G2 = Lugar(S, (W - .06, 0, 1.2), -pi / 2)
    for x, y, w, h, c in ((-.7, 2.7, .8, 1.0, "F2C84A"), (.35, 2.95, .62, .62, "8D5B34"), (.35, 2.2, .62, .55, "3E7FC1")): G2.caixa((x, y, 0), (w, h, .07), c, "m16_madeira", .02); G2.caixa((x, y, .04), (w * .8, h * .8, .02), "FFF1DC", "m18_papel", .01); G2.bola((x, y - .02, .06), min(w, h) * .22, ("F2904A", "86A654", "E2574C")[int(x * 10) % 3], "m16_casca", 14, (1, 1, .3))
    caixa(S, (-1.62, 2.75, -D + .04), (.86, 1.05, .04), "FFF6E8", "m18_papel", .01); caixa(S, (-1.62, 3.18, -D + .065), (.86, .24, .03), "D8322F", "m18_papel", .01); [caixa(S, (-1.95 + .165 * (i % 5), 2.92 - .17 * (i // 5), -D + .066), (.12, .12, .012), ("E8DCC8" if i < 18 else "D8322F"), "m18_papel", .004) for i in range(19)]
    varal((-W + .1, 4.5, -D + .5), (W - .1, 4.4, -D + .7), .45, 13, S); varal((-W + .1, 4.4, 1.6), (W - .1, 4.55, 1.2), .4, 12, S); lamp(1.6, 3.4, .2, "FFB26A", 6.5, 1.5); lamp(-2.4, 3.2, 1.4, "FF9E6A", 5.0, .8); lamp(.35, 2.6, -2.5, "7FA8FF", 3.4, 1.1)
    forro("S_20_tetocasa", W, D, H, "D9B07A", "8E5A34"); pocos(S, 26, (-3.8, 3.8), (-2.2, 3.6), ("E2574C", "FFC64F", "86A654", "7FC8FF"), r, .045, lambda x, z: math.hypot(x + .15, z - .55) < 1.7 or x < -1.4 and z < -.2)


def aula():
    """Escolinha: quadro com conta, carteira de bolacha, letras de ima, professor na mesa de manteiga."""
    S = "S_20_aula"; L = Lugar(S, (0, 0, 0)); W, D, H = 4.8, 3.6, 4.8; r = np.random.default_rng(6)
    for i in range(12):
        for j in range(11): caixa(S, (-W + .4 + i * .84, .03, -D + .35 + j * .84), (.82, .07, .82), ("7FB8A8", "F0E2C4")[(i + j) % 2], "m18_biscoito", .02)
    grade(S, lambda u, v: (-W + 2 * W * u, H * v, -D), 6, 6, "F0C25E", "m18_papel", False); caixa(S, (0, .55, -D + .05), (2 * W, 1.1, .10), "3F8E86", "m16_madeira", .02); caixa(S, (0, 1.12, -D + .07), (2 * W, .09, .16), "FFF1DC", "m16_madeira", .02)
    for s in (1, -1): grade(S, lambda u, v: (s * W, H * (v if s > 0 else 1 - v), -D + 9 * u), 6, 6, "EDB852", "m18_papel", False); caixa(S, (s * (W - .05), .55, .9), (.10, 1.1, 9), "3F8E86", "m16_madeira", .02)
    caixa(S, (-.35, 2.65, -D + .08), (4.9, 2.2, .12), "8D5B34", "m16_madeira", .05); caixa(S, (-.35, 2.65, -D + .13), (4.6, 1.95, .06), "24523F", "m20_quadro", .01); caixa(S, (-.35, 1.60, -D + .24), (4.4, .07, .22), "A9723F", "m16_madeira", .02); [caixa(S, (-1.8 + i * .5, 1.67, -D + .26), (.24, .07, .07), ("FFFFFF", "FFD04A", "F2A0B0")[i % 3], "m16_papel", .02) for i in range(4)]
    letra("100 ANOS - 1 DIA = ?", -.35, 3.18, -D + .175, 0, .0062, "F4F2E6"); letra("7 x 8 = 54", -1.35, 2.62, -D + .175, 0, .0058, "FFE08A"); letra("X", -.48, 2.62, -D + .176, 0, .0070, "FF8A7A"); letra("PROVA HOJE!", -.7, 2.08, -D + .175, 0, .0058, "F2B0C0")
    for i, (t, c) in enumerate(zip("ABCDEFG", ("E2574C", "3E7FC1", "F2A02E", "4FA04A", "9B6AD8", "E2574C", "3E7FC1"))): caixa(S, (-2.6 + i * .75, 4.10, -D + .10), (.52, .52, .14), c, "m16_plastico", .08); letra(t, -2.6 + i * .75, 4.10, -D + .18, 0, .0060, "FFFFFF")
    M = Lugar(S, (2.75, .06, -2.35)); M.caixa((0, .88, 0), (2.0, .30, .95), "FFE08A", "m16_comida", .08); M.caixa((0, .42, 0), (1.7, .66, .75), "3E7FC1", "m18_papel", .05); M.caixa((0, .42, .39), (1.2, .30, .02), "FFF1DC", "m18_papel", .01); livro(M, -.6, 1.03, 0, .42, .12, .52, "E2574C"); livro(M, -.6, 1.15, 0, .38, .10, .48, "4FA04A"); M.torno([(.02, 0), (.13, .06), (.16, .20), (.10, .30), (.02, .28)], (.55, 1.03, .05), "D8322F", "m16_casca", 16); M.tubo([(.55, 1.30, .05), (.58, 1.42, .05)], .015, "6E4A2A", "m16_madeira", 5)
    for i, (x, z) in enumerate(((-2.6, .2), (0, .2), (2.6, .2), (-2.6, 2.5), (0, 2.5), (2.6, 2.5))):
        q = Lugar(S, (x, .06, z)); q.caixa((0, .80, 0), (1.35, .09, .82), "E8B25E", "m18_biscoito", .04); [q.tubo([(s * .55, 0, k * .32), (s * .55, .78, k * .32)], .045, "8E5A34", "m16_madeira", 7) for s in (1, -1) for k in (1, -1)]; q.caixa((-.15, .87, .02), (.55, .03, .42), "FFFFFF", "m18_papel", .01); q.tubo([(.32, .87, -.12), (.42, .87, .20)], .022, ("E2574C", "3E7FC1", "4FA04A")[i % 3], "m16_plastico", 6); q.torno([(.24, 0), (.26, .05), (.24, .44), (.01, .46)], (0, 0, .82), "D9B98A", "m16_papelao", 16)
    for z in (-1.6, .8): J = Lugar(S, (-W + .05, 2.75, z), pi / 2); J.caixa((0, 0, 0), (1.7, 1.7, .10), "FFF1DC", "m16_madeira", .04); J.caixa((0, 0, .04), (1.45, 1.45, .06), "9FD8FF", "m16_janela", .01); J.caixa((0, 0, .08), (.07, 1.45, .05), "FFF1DC", "m16_madeira", .01); J.caixa((0, 0, .08), (1.45, .07, .05), "FFF1DC", "m16_madeira", .01)
    for i, c in enumerate(("FFF6E8", "FFE3EA", "E3F0FF")): caixa(S, (3.05 + .0 * i, 3.45 - .85 * i, -D + .05), (1.05, .72, .03), c, "m18_papel", .01, giro(.05 * (i - 1), "z")); bola(S, (3.05, 3.45 - .85 * i, -D + .07), .20, ("F2904A", "86A654", "E2574C")[i], "m16_casca", 12, (1.2, 1, .15))
    R_ = Lugar(S, (-4.1, .06, -3.0)); [livro(R_, -.3 + .16 * i, 0, 0, .14, .8 + .1 * (i % 3), .4, ("3E7FC1", "E2574C", "FFC64F", "4FA04A")[i % 4]) for i in range(5)]; vaso(L, 4.2, -3.0, "E2574C", 1.4); caixa(S, (0, 4.55, -D + .1), (2 * W, .16, .2), "3F8E86", "m16_madeira", .03)
    varal((-W + .1, 4.6, -1.4), (W - .1, 4.6, -1.0), .5, 12, S); forro("S_20_tetoaula", W, D, H, "FFF1DC", "3F8E86"); lamp(0, 3.6, -1.8, "FFE2A8", 6.5, 1.3); lamp(-3.4, 3.0, .4, "BFE0FF", 5, 1.2); lamp(2.8, 3.2, 1.4, "FFC88A", 5, .9); pocos(S, 22, (-4, 4), (-2.6, 4), ("E2574C", "FFC64F", "3E7FC1", "FFFFFF"), r, .045)


def barraca(S, x, z, ang, cores, lona, nome=None, r=None):
    L = Lugar(S, (x, .06, z), ang); r = r or np.random.default_rng(1); L.caixa((0, .50, 0), (2.5, 1.0, .95), "7A4E34", "m16_madeira", .04); [L.caixa((-1.05 + .42 * i, .50, .485), (.38, .92, .04), ("8E5C3C", "70472F")[i % 2], "m16_madeira", .02) for i in range(6)]; L.caixa((0, 1.04, .02), (2.7, .09, 1.15), "C98A4C", "m16_madeira", .03)
    [L.tubo([(s * 1.22, 0, d), (s * 1.22, 2.55 + .3 * (d < 0), d)], .055, "5E3E2C", "m16_madeira", 8) for s in (1, -1) for d in (.45, -.45)]; toldo(L, 0, 2.95, -.55, 2.9, lona, 1.45, 8); L.caixa((0, 1.75, -.52), (2.5, 1.7, .06), "4A3140", "m16_pano", .02)
    for k in range(4):
        X = -.92 + .61 * k; L.caixa((X, 1.17, .10), (.54, .20, .66), "A9723F", "m16_madeira", .02); t = (k + int(abs(x * 3))) % 4
        for i in range(9):
            p = (X - .16 + .16 * (i % 3), 1.31 + .05 * (i % 2), -.10 + .19 * (i // 3))
            if t == 0: L.torno([(.075, 0), (.085, .02), (.085, .10), (.01, .11)], p, cores[i % len(cores)], "m16_pano", 12)
            elif t == 1: L.bola(p, .085, cores[(i + 1) % len(cores)], "m16_casca", 9)
            elif t == 2: L.caixa(p, (.13, .16, .10), cores[(i + 2) % len(cores)], "m18_papel", .015)
            else: L.torno([(.05, 0), (.06, .02), (.06, .13), (.02, .18), (.02, .22)], p, cores[i % len(cores)], "m16_vidrop", 9)
    if nome: L.caixa((0, 3.12, .55), (2.2, .52, .10), "2A1C3A", "m16_plastico", .05); L.letreiro(nome, (0, 3.12, .62), .0062, "FFD36A")
    return L


def mercado():
    """Mercado clandestino na gaveta de legumes: noite roxa, lanternas, etiquetas penduradas, chao molhado."""
    S = "S_20_mercado"; r = np.random.default_rng(12); chao(S, -9, 9, -20, 8, "4A4C86", "m18_vidro", .02, 20)
    for i, z in enumerate(np.arange(-17, 7.5, .74)):
        for x in np.arange(-2.7, 2.8, .90):
            x += .45 * (i % 2) - .2
            if r.random() < .10 or abs(x) > 2.8: continue
            caixa(S, (x + r.uniform(-.03, .03), .028 + r.uniform(0, .02), z), (.82, .07, .66), ("6A5A78", "7A6684", "5C5070")[int(r.random() * 3)], "m18_biscoito", .04, giro(r.uniform(-.06, .06)))
    for s in (1, -1):                                                        # parede da gaveta com nervura e legume gigante espiando
        grade(S, lambda u, v: (s * 7.2, 12 * (v if s > 0 else 1 - v), -20 + 28 * u), 12, 8, "3A3F86", "m18_parede", False); [caixa(S, (s * 7.05, 5, z), (.4, 11, .6), "4A52A0", "m18_parede", .15) for z in np.arange(-18, 8, 3.2)]
    grade(S, lambda u, v: (-8 + 16 * u, 12 * v, -20), 8, 8, "343A80", "m18_parede", False); caixa(S, (0, 11.4, -6), (15, .4, 28), "2C3170", "m18_parede", .1)
    for x, z, e in ((-5.9, -13.5, 1.5), (5.8, -15.5, 1.7), (-5.8, 3.6, .95), (5.9, 4.4, 1.0)): brocolis((x, .0, z), e, S, int(abs(z)))
    for x, z, h, t, c in ((-5.6, -8.0, 8.5, .16, "E0742E"), (5.7, -9.6, 9.4, -.14, "E87E34"), (-4.4, -17, 9.6, .08, "D96A28")): torno(S, [(.05, 0), (.5, .8), (.85, 3.2), (1.05, h * .7), (.9, h * .92), (.02, h * .95)], (x, .0, z), c, "m16_casca", 20, giro(t, "z"), onda=(.05, 5, lambda y: abs(math.sin(y * 3))))
    for i in range(9): a = i * .72; q = Lugar(S, (4.0, 0, -17.6), a); q.torno([(.02, 0), (.9, .5), (1.4, 2.6), (.9, 4.6), (.02, 5.2)], (0, 0, .5), ("7DB84A", "93C95E", "6AA43E")[i % 3], "m16_folha", 10, None, oval=(1, .22))
    cor = ("F2D98A", "E9A0A8", "8ED0C0", "F0EAD8", "9FC0F0")
    barraca(S, -4.1, 2.2, 1.25, ("E2574C", "FFC64F", "8EDB6A"), ("6A3E8E", "E8C25A"), "CARIMBOS", r); barraca(S, 4.2, 1.2, -1.2, ("7FC8FF", "FF9ECB", "FFE39A"), ("2F8F86", "F6E7C6"), "PRAZOS", r); barraca(S, -4.2, -2.9, 1.35, ("FF8A5A", "FFE39A", "B08AE0"), ("C93A5E", "F6E7C6"), "TAMPAS", r); barraca(S, 4.3, -4.0, -1.35, ("8EDB9A", "FFC64F", "7FC8FF"), ("E28A2E", "4A3A7A"), "SEGREDOS", r); barraca(S, -3.9, -8.4, 1.1, cor, ("3E7FC1", "F6E7C6"), None, r); barraca(S, 3.9, -9.2, -1.1, cor, ("8E2F4E", "E8C25A"), None, r)
    for z in (4.6, 1.0, -2.8, -6.6, -10.6):                                   # varal de etiqueta e lanterna de tomatinho
        a, b = A([-4.4, 4.7 + .3 * math.sin(z), z]), A([4.4, 4.9 + .3 * math.cos(z), z - .8]); P = [a * (1 - u) + b * u - A([0, 3.6 * u * (1 - u), 0]) for u in np.linspace(0, 1, 15)]; tubo(S, P, .02, "2A2A44", "m16_borracha", 5)
        for i in range(1, 14):
            p = P[i]
            if i % 3 == 1: bola(S, p - A([0, .26, 0]), .21, ("FF6A3A", "FFB03A", "FF4A6A")[(i + int(z * 2)) % 3], "m18_led", 14, (1, .9, 1)); torno(S, [(.10, 0), (.09, .04), (.02, .06)], tuple(p - A([0, .08, 0])), "4FA04A", "m16_comida", 8)
            else: etiq((i * 5 + int(abs(z) * 3)) % 12, p[0], p[1] - .24, p[2], .0, .52, .16 * math.sin(i * 7 + z), S)
    # barraca do velho: no fundo da viela, de frente
    L = Lugar(S, (0, .06, -5.9)); L.caixa((0, .56, 0), (3.1, 1.1, .95), "5E3A5E", "m16_madeira", .05); [L.caixa((-1.33 + .53 * i, .56, .49), (.47, .95, .05), ("7A4E7A", "6A426A")[i % 2], "m16_madeira", .02) for i in range(6)]; L.caixa((0, 1.15, .02), (3.35, .10, 1.2), "D9A05A", "m16_madeira", .03); L.caixa((0, 2.0, -1.15), (4.2, 3.6, .08), "38285A", "m16_pano", .02)
    [L.tubo([(s * 1.62, 0, d), (s * 1.62, 3.5, d)], .07, "4A3140", "m16_madeira", 8) for s in (1, -1) for d in (.5, -1.1)]; toldo(L, 0, 3.75, -1.1, 4.0, ("C93A5E", "F6E7C6", "E8A02E", "F6E7C6"), 2.1, 11)
    for i in range(15): etiq((i * 7) % 12, -1.55 + .76 * (i % 5) + .1 * (i // 5 % 2), 1.72 + .62 * (i // 5), -6.98, 0, .60, .10 * math.sin(i * 5), S)
    for x, c in ((-1.25, "F2D98A"), (-.92, "E9A0A8"), (1.05, "8ED0C0"), (1.36, "9FC0F0")): L.torno([(.06, 0), (.15, 0), (.15, .15), (.06, .15), (.055, .01)], (x, 1.20, .18), c, "m16_pano", 18, tampa=False)
    L.torno([(.10, 0), (.12, .16), (.02, .18)], (.60, 1.20, .25), "7E3A2A", "m16_madeira", 12); L.caixa((.60, 1.21, .25), (.26, .05, .16), "2B2440", "m16_borracha", .01); L.caixa((0, 4.35, .72), (3.3, .82, .16), "241636", "m16_plastico", .08); L.letreiro("ETIQUETAS", (0, 4.35, .83), .0108, "FF7AB0")
    P = [(-1.6, 3.96, .84), (1.6, 3.96, .84), (1.6, 4.74, .84), (-1.6, 4.74, .84), (-1.6, 3.96, .84)]; L.tubo(P, .035, "FF5A9A", "m18_led", 8); L.caixa((2.35, 2.55, .2), (1.15, .60, .07), "FFF1DC", "m18_papel", .02); L.letreiro("QUASE ORIGINAIS", (2.35, 2.55, .25), .0025, "8E2F3E")
    for s in (1, -1): rodela(S, (s * 1.95, 3.1, -5.2), .30, "FFB02E"); lamp(s * 1.9, 2.9, -4.7, "FFB04A", 4.4, 1.8)
    for x, z, h in ((-2.6, 4.3, .8), (2.75, 3.3, .7), (-2.7, -.4, .75), (2.7, -1.6, .85), (-2.3, -5.6, .7), (2.7, -6.5, .8)): L = Lugar(S, (x, .06, z), x); L.caixa((0, h / 2, 0), (.95, h, .75), "9A6A42", "m16_madeira", .03); L.caixa((0, h * .5, .385), (.80, .12, .02), "6A4228", "m16_madeira", .01); [L.bola((-.28 + .28 * (i % 3), h + .08, -.16 + .32 * (i // 3)), .16, ("E2574C", "8EDB6A", "9B6AD8", "FFC64F")[(i + int(abs(z))) % 4], "m16_casca", 10) for i in range(6)]
    for x, y, z, c, a, f in ((-2.6, 3.4, 2.4, "FF8A4A", 6, 2.0), (2.6, 3.4, .8, "FF5A7A", 6, 1.8), (-2.6, 3.4, -3.2, "FFB04A", 6, 1.8), (2.8, 3.4, -4.6, "7A8AFF", 6, 1.6), (0, 4.2, -9.0, "FF7A3A", 7, 1.8), (0, 3.6, -4.2, "FF9AC8", 5, 1.2)): lamp(x, y, z, c, a, f)
    pocos(S, 70, (-3.6, 3.6), (-12, 6), ("E9A0A8", "F2D98A", "8ED0C0", "E2574C", "B08AE0"), r, .055)


def lixo():
    """Fundo da lixeira, visto de dentro: boca redonda la em cima, casca, papel amassado e lata."""
    S = "S_20_lixo"; r = np.random.default_rng(9); n = 56; an = np.arange(n) * 2 * pi / n
    V = [(R * math.cos(a), y, R * math.sin(a)) for R, y in ((6.2, -.5), (7.4, 9), (8.2, 16)) for a in an]; poe(S, "m16_plastico", V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)], hexa("2F7F78"), True); torno(S, [(8.0, 15.6), (8.7, 15.8), (8.7, 16.8), (8.0, 17.0), (7.9, 16.0)], (0, 0, 0), "49A89E", "m16_plastico", 56, tampa=False)
    for y in (3.2, 6.8, 10.6): torno(S, [(6.2 + y * .12, y), (6.0 + y * .12, y + .2), (6.2 + y * .13, y + .4)], (0, 0, 0), "3A948A", "m16_plastico", 56, tampa=False)
    chao(S, -7, 7, -7, 7, "8A7A5A", "m16_papelao", .0, 26, lambda x, z: .30 * math.sin(x * 1.1) * math.cos(z * 1.3) * min(1, max(0, (math.hypot(x, z) - 1.0) / 2)) + .12 * max(0, math.hypot(x, z) - 2.2) ** 1.25)
    def bolota(x, y, z, e, c): q = np.random.default_rng(int(x * 100 + z * 31) % 997); L = Lugar(S, (x, y, z), x); [L.caixa((q.uniform(-.2, .2) * e, q.uniform(-.15, .2) * e, q.uniform(-.2, .2) * e), (e * q.uniform(.5, .9), e * q.uniform(.5, .8), e * q.uniform(.5, .9)), c, "m18_papel", .10 * e, giro(q.uniform(0, 3)) @ giro(q.uniform(0, 3), "x")) for _ in range(5)]
    for x, y, z, e, c in ((-2.9, .7, -2.3, 1.7, "F6EFE0"), (2.6, .9, -3.1, 1.9, "E8D9F0"), (-3.7, 1.0, 1.0, 1.5, "FFE3C0"), (3.9, 1.0, .8, 1.6, "DCEBFF"), (.6, .8, -4.3, 1.4, "FFD9D0"), (2.0, .4, 2.8, 1.1, "F6EFE0"), (-1.8, .5, 3.1, 1.2, "E6F0D0")): bolota(x, y, z, e, c)
    for a0, x, z in ((.4, -1.7, -3.6), (2.6, 3.1, -1.2)):                   # casca de banana
        for k in range(4): a = a0 + k * 1.5; tubo(S, [(x, 1.35, z), (x + .55 * math.cos(a), 1.25, z + .55 * math.sin(a)), (x + 1.25 * math.cos(a), .62, z + 1.25 * math.sin(a)), (x + 1.75 * math.cos(a), .45, z + 1.75 * math.sin(a))], [.20, .26, .24, .05], ("F2C83A", "E0B02E")[k % 2], "m16_casca", 10)
        tubo(S, [(x, 1.3, z), (x + .1, 1.9, z)], [.16, .10], "7A5A2E", "m16_madeira", 8)
    P = [(-4.4 + .42 * i, 1.35 + .1 * math.sin(i), -.9 - .22 * i) for i in range(8)]; tubo(S, P, .07, "F6F0E2", "m16_ceramica", 8); [tubo(S, [(p[0] - .05, p[1] + .62 - .06 * i, p[2]), p, (p[0] - .05, p[1] - .62 + .06 * i, p[2])], .045, "F6F0E2", "m16_ceramica", 6) for i, p in enumerate(P[1:7])]; bola(S, (-4.75, 1.45, -.75), .52, "F6F0E2", "m16_ceramica", 16, (1.1, .9, .45)); bola(S, (-4.85, 1.55, -.50), .12, "2A2430", "m16_plastico", 10)
    L = Lugar(S, (3.7, .7, -3.4), .5); L.torno([(1.0, 0), (1.05, .08), (1.05, 2.3), (.98, 2.4), (.95, .3), (.02, .3)], (0, 0, 0), "D8322F", "m16_metal", 28, giro(.9, "z") @ giro(.3, "x")); etiq(1, 1.6, .75, 1.9, .3, 1.1, .4, S)
    for i in range(46): x, z = r.uniform(-4.6, 4.6), r.uniform(-4.6, 4.6); q = math.hypot(x, z); e = r.uniform(.10, .26); (bola(S, (x, .10 + .09 * q, z), e, ("7DB84A", "E2574C", "F2904A", "C9A06A")[i % 4], "m16_casca", 9) if i % 2 else caixa(S, (x, .10 + .09 * q, z), (e * 2, .06, e * 1.5), ("D9A05A", "FFF1DC", "8E5A34")[i % 3], "m16_papelao", .02, giro(i) @ giro(.4, "x"))) if q > 1.1 else None
    grade(S, lambda u, v: (-60 + 120 * u, 46, 60 - 120 * v)[::1], 2, 2, "FFD9A0", "m18_janelao", False); lamp(0, 7, 2.5, "FFD9A0", 11, 2.0); lamp(-3, 3, 2, "8ED0C0", 6, 1.0)


def neve(ob, em, r, oval=(1.2, .4, 1.0), cor="EEF5FF"): bola(ob, em, r, cor, "m20_neve", 18, oval)


def iglu(em, ang, R, ob, nome=None):
    """Iglu de cubo de gelo, porta-tunel acesa e chamine."""
    L = Lugar(ob, em, ang); r = np.random.default_rng(int(R * 10))
    for k in range(6):
        a0 = k * .255 + .03; y, q = R * math.sin(a0 + .10), R * math.cos(a0 + .10); n = max(5, int(2 * pi * q / 1.02))
        for i in range(n):
            a = 2 * pi * (i + .5 * (k % 2)) / n
            if k < 3 and abs((a - pi / 2 + pi) % (2 * pi) - pi) < .62 / max(q, .5) * 1.15: continue
            L.caixa((q * math.cos(a), y, q * math.sin(a)), (2 * pi * q / n * .95, R * .26, .46), ("B4DBF6", "C6E6FB", "A2CDEE", "D6EEFC")[int(r.random() * 4)], "m20_gelo", .10, giro(pi / 2 - a) @ giro(-(a0 + .10), "x"))
    L.bola((0, R * 1.0, 0), R * .30, "EEF5FF", "m20_neve", 16, (1.2, .5, 1.2)); [L.caixa((1.02 * math.cos(a), .15 + 1.42 * math.sin(a) * 1.0, R * 1.0), (.46, .40, 1.15), ("C6E6FB", "A2CDEE")[i % 2], "m20_gelo", .09, giro(a - pi / 2, "z")) for i, a in enumerate(np.linspace(.0, pi, 9))]
    L.caixa((0, .75, R * .72), (1.7, 1.6, .10), "FFC46A", "m16_janela", .05); L.torno([(.24, 0), (.24, 1.1), (.32, 1.12), (.32, 1.3), (.2, 1.3)], (R * .45, R * .72, -.2), "D8453F", "m16_metal", 16, tampa=False); neve(ob, roda((R * .45, R * .72 + 1.32, -.2), em, ang), .32); luzinha(L, (0, 1.3, R + 1.2), "FFB04A", 5, 2.2)
    for s in (1, -1): J = R * .76; L.caixa((s * J, R * .50, J * .62), (.62, .62, .16), "FFD98A", "m16_janela", .06, giro(s * .9)); neve(ob, roda((s * (R + .1), .05, .5), em, ang), .8, (1.3, .5, 1.1))
    if nome: L.caixa((0, 2.20, R * 1.0 + .62), (2.1, .52, .12), "8D5B34", "m16_madeira", .04); L.letreiro(nome, (0, 2.20, R + .70), .0056, "FFF1DC"); neve(ob, roda((0, 2.48, R + .62), em, ang), .5, (2.0, .28, .4))


def picole(em, ang, h, cor, casca, ob, nome=None):
    """Casa-picole em pe: palito vira escada, mordida vira varanda."""
    L = Lugar(ob, em, ang); w, d = h * .46, h * .22; y0 = 1.1; n = 44; an = np.linspace(0, 2 * pi, n, False); f = lambda a: (w / 2 * abs(math.cos(a)) ** .45 * (1 if math.cos(a) > 0 else -1), y0 + h / 2 + (h / 2) * (math.sin(a) if math.sin(a) > 0 else -abs(math.sin(a)) ** .35))
    V = []
    for k, z in ((.02, -d / 2), (.90, -d / 2), (1, -d / 2 + .22), (1, d / 2 - .22), (.90, d / 2), (.02, d / 2)): V += [roda((f(a)[0] * k, y0 + h / 2 + (f(a)[1] - y0 - h / 2) * k, z), em, ang) for a in an]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)]; poe(ob, "m20_picole", V, F, hexa(cor), True)
    V2 = [];                                                                 # cobertura escorrida na metade de cima
    for k, z in ((.02, -d / 2 - .07), (.92, -d / 2 - .07), (1.03, -d / 2 + .2), (1.03, d / 2 - .2), (.92, d / 2 + .07), (.02, d / 2 + .07)): V2 += [roda((f(a)[0] * k, max(y0 + h * .60 + .22 * math.sin(f(a)[0] * 5.0) + .02, y0 + h / 2 + (f(a)[1] - y0 - h / 2) * (k if k > 1 else k)), z), em, ang) for a in an]
    poe(ob, "m18_calda", V2, F, hexa(casca), True); r = np.random.default_rng(int(h * 10)); [L.tubo([(x, y, d / 2 + .10), (x + .16 * math.cos(i), y + .16 * math.sin(i), d / 2 + .10)], .035, ("FFE39A", "7FC8FF", "FF9ECB", "FFFFFF")[i % 4], "m16_plastico", 6) for i, (x, y) in enumerate(zip(r.uniform(-w * .36, w * .36, 22), r.uniform(y0 + h * .68, y0 + h * .93, 22)))]
    for s in (1, -1): L.caixa((s * w * .17, y0 * .5, 0), (w * .20, y0 + .2, d * .5), "E2B77A", "m16_madeira", .06)
    porta(L, 0, d / 2 + .02, "3E5FA8", .95, 1.6) if False else None; M = Lugar(ob, roda((0, y0 - .05, 0), em, ang), ang); K.porta(M, 0, d / 2 + .02, "3E6FC1", .95, 1.65); [L.caixa((0, .12 + .22 * k, d / 2 + 1.15 - .30 * k), (1.5, .20, .40), "E2B77A", "m16_madeira", .04) for k in range(5)]
    for s in (1, -1): janela(L, s * w * .30, y0 + h * .36, d / 2 + .02, .55, .68, 0, True, "FFF6E8")
    janela(L, 0, y0 + h * .50, d / 2 + .02, .55, .60, 0, True, "FFF6E8"); neve(ob, roda((0, y0 + h * .995, 0), em, ang), w * .30, (1.3, .42, .9)); neve(ob, roda((w * .55, .05, d * .3), em, ang), .9); luzinha(L, (0, y0 + 1.5, d / 2 + 1.3), "FFB04A", 4.5, 1.7)
    if nome: L.caixa((0, y0 + 2.12, d / 2 + .16), (w * .82, .48, .10), "24306E", "m16_plastico", .05); L.letreiro(nome, (0, y0 + 2.12, d / 2 + .23), .0052, "FFE7A0")


def forminha(em, ang, ob):
    """Predio-forma de gelo: cada cubo e uma janela acesa."""
    L = Lugar(ob, em, ang); w, h, d = 4.4, 8.8, 2.2; L.caixa((0, h / 2, 0), (w, h, d), "3E7FD0", "m16_plastico", .25)
    for i in range(3):
        for j in range(6):
            x, y = -1.35 + 1.35 * i, 1.0 + 1.38 * j; lig = (i * 5 + j * 3) % 4
            if j == 0 and i == 1: K.porta(L, x, d / 2 + .02, "E2574C", .95, 1.6); continue
            L.caixa((x, y, d / 2 + .02), (1.12, 1.16, .24), "2F62B0", "m16_plastico", .08); L.caixa((x, y, d / 2 + .10), (.92, .96, .20), ("FFD08A" if lig else "A9D8F6"), "m16_janela" if lig else "m20_gelo", .10); L.caixa((x, y, d / 2 + .21), (.05, .94, .03), "DDEBFA", "m16_plastico", .01)
            if (i + j) % 3 == 0: neve(ob, roda((x, y - .52, d / 2 + .20), em, ang), .30, (1.7, .30, .55))
    neve(ob, roda((0, h, 0), em, ang), 1.5, (1.55, .34, .85)); [L.torno([(.02, -.7 - .4 * (i % 3)), (.07, -.3), (.13, 0)], (-2.0 + .45 * i, h - .1, d / 2 + .06), "D6EEFC", "m20_gelo", 7) for i in range(10)]; L.caixa((0, h + .75, .2), (3.4, .9, .16), "24306E", "m16_plastico", .06); L.letreiro("CUBO HOTEL", (0, h + .75, .31), .0088, "9FE0FF"); luzinha(L, (0, 2.0, d / 2 + 1.4), "FFC07A", 5.5, 1.9)


def potesorvete(em, ang, ob, cor="F2A0B8", nome="SORVETERIA"):
    L = Lugar(ob, em, ang); L.torno([(1.85, 0), (1.95, .08), (2.25, 3.0), (2.40, 3.02), (2.40, 3.35), (2.2, 3.35)], (0, 0, 0), cor, "m18_papel", 44); L.torno([(2.02, .7), (2.18, 2.5)], (0, 0, 0), "FFF6E8", "m18_papel", 44, tampa=False)
    for x, z, q, c in ((-.85, .2, 1.35, "F7D9E4"), (.95, .1, 1.40, "8E5A3C"), (.05, -.6, 1.45, "F6E9C0"), (.1, .35, 1.25, "8ED0B0")): L.bola((x, 3.75 + (.9 if c == "8ED0B0" else 0), z), q, c, "m16_comida", 26, (1, .92, 1))
    L.bola((.1, 5.95, .35), .34, "D8322F", "m18_calda", 16); L.tubo([(1.3, 3.9, -.4), (2.0, 6.6, -.9)], .30, "D9A05A", "m16_casca", 14); K.porta(L, -.55, 1.98, "8E3E6A", .95, 1.65); vitrine(L, .85, 1.95, 1.15, .85, .72); toldo(L, .1, 2.65, 1.95, 3.0, ("FFFFFF", cor), .8, 8); L.letreiro(nome, (0, 2.98, 2.32), .0060, "8E2F5A") if nome else None; neve(ob, roda((-1.9, .05, 1.0), em, ang), .8); luzinha(L, (0, 1.9, 3.1), "FFB88A", 5, 2.0)


def ervilhas(em, ang, ob):
    L = Lugar(ob, em, ang); n, m = 30, 20; V = []
    for j in range(m + 1):
        v = j / m; y = 7.4 * v
        for i in range(n): a = 2 * pi * i / n; g = (1 - .30 * v) * (1 + .05 * math.sin(a * 4 + y * 2)); e = (1.0 if v < .86 else max(.10, 1 - (v - .86) * 6)); V.append(roda((2.6 * g * abs(math.cos(a)) ** .7 * (1 if math.cos(a) > 0 else -1), y, 1.25 * e * abs(math.sin(a)) ** .7 * (1 if math.sin(a) > 0 else -1) * (1 + .12 * math.sin(y * 3 + a * 3))), em, ang))
    poe(ob, "m16_plastico", V, [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(m) for i in range(n)], hexa("3E9A5A"), True); L.caixa((0, 3.6, 1.30), (3.4, 2.0, .10), "FFF6E8", "m18_papel", .2); L.letreiro("ERVILHA", (0, 4.0, 1.38), .0105, "2F7A3E"); [L.bola((-.9 + .45 * i, 3.15, 1.38), .20, ("7DBB3C", "8FCB4C")[i % 2], "m16_casca", 12) for i in range(5)]
    [L.bola((1.9 + .45 * (i % 4), .22 + .33 * (i // 8), 1.6 + .42 * (i // 4 % 2) + .2 * (i % 2)), .23, ("7DBB3C", "8FCB4C", "6AA83A")[i % 3], "m16_casca", 12) for i in range(12)]; neve(ob, roda((0, 7.3, 0), em, ang), 1.0, (1.4, .3, .6))


def postegelo(em, ang, ob, cor):
    L = Lugar(ob, em, ang); L.caixa((0, 1.45, 0), (.20, 2.9, .09), "E2B77A", "m16_madeira", .04); L.caixa((0, 3.35, 0), (.62, 1.05, .30), cor, "m18_led", .14); neve(ob, roda((0, 3.88, 0), em, ang), .30, (1.1, .4, .7)); neve(ob, roda((0, .05, 0), em, ang), .42, (1.2, .5, 1.2)); luzinha(L, (0, 3.0, .7), cor, 5.0, 1.9)


def gelo():
    """Cidade do congelador: gelo, neve, palito e sorvete. Azul e roxo com janelas quentes."""
    S = "S_20_gelo"; r = np.random.default_rng(21); chao(S, -13, 13, -26, 12, "E4EEFF", "m20_neve", .03, 60, lambda x, z: .0 if abs(x) < 3.4 else .10 * math.sin(x * .9 + z * .4) + .16 * max(0, min(2.5, abs(x) - 3.4)) + .05 * math.sin(z * 1.7))
    for i, z in enumerate(np.arange(-20, 11, .92)):                          # rua de placa de gelo
        for x in np.arange(-2.4, 2.5, 1.18):
            x += .59 * (i % 2) - .28
            if r.random() < .07 or math.hypot(x, z + 3.2) < 2.7 or abs(x) > 2.6: continue
            caixa(S, (x + r.uniform(-.03, .03), .045 + r.uniform(0, .015), z), (1.06, .08, .82), ("8FC4EC", "A6D4F4", "7FB4E0", "B8DEF8")[int(r.random() * 4)], "m20_gelo", .04, giro(r.uniform(-.05, .05)))
    F = "S_20_ceu"; grade(F, lambda u, v: (-26 + 52 * u, -2 + 34 * v, -27 - 4 * math.sin(pi * u)), 30, 14, "2A3E9A", "m20_aurora", True)
    for s in (1, -1): grade(F, lambda u, v: (s * (13.2 + 1.2 * math.sin(u * 9) * v), -1 + 20 * (v if s > 0 else 1 - v), -27 + 40 * u), 30, 12, "3E6AC0", "m20_gelo", True)
    for i in range(40): s = 1 if i % 2 else -1; z = r.uniform(-25, 11); h = r.uniform(1.6, 5.2); torno(S, [(.9 * h * .3, 0), (.7 * h * .3, h * .5), (.02, h)], (s * r.uniform(10.2, 12.4), 0, z), ("9CC8F0", "B8DCF8")[i % 2], "m20_gelo", 6, giro(r.uniform(-.2, .2), "z"))
    for i in range(70): x, z, h = r.uniform(-12, 12), r.uniform(-25, 9), r.uniform(1.0, 4.4); torno(F, [(.02, -h), (.14, -h * .55), (.42, 0)], (x, 15.5, z), "BFE0FA", "m20_gelo", 7)
    caixa(F, (0, 15.7, -8), (27, .4, 40), "5E8AD0", "m20_gelo", .1)
    iglu((-6.4, .1, 4.4), 1.25, 2.5, "S_20_iglu0"); picole((6.3, .1, 4.8), -1.30, 5.4, "F08AA0", "6E3F2E", S, "PADARIA FRIA"); potesorvete((-6.6, .1, -1.6), 1.30, S); picole((-6.9, .1, -7.0), 1.05, 6.6, "8ED0B0", "FFF1DC", S, "CASACOS"); forminha((6.9, .1, -1.6), -1.25, S); iglu((6.4, .1, -8.2), -.95, 2.3, S, "CAFÉ QUENTE"); ervilhas((-5.6, .1, -13.4), .55, S); picole((5.8, .1, -14.2), -.4, 7.4, "B08AE0", "3E2A6E", S)
    L = Lugar(S, (0, .1, -19.0))                                             # torre de casquinha no fundo da rua
    L.torno([(2.9, 0), (3.0, .3), (2.7, 1.0), (1.2, 7.2), (.02, 7.6)], (0, 0, 0), "D9984A", "m16_casca", 40); [L.torno([(2.95 - .27 * k * 1.0, .9 + k * .95), (3.0 - .27 * k * 1.0, 1.0 + k * .95), (2.92 - .27 * k * 1.0, 1.1 + k * .95)], (0, 0, 0), "A86F38", "m16_casca", 40, tampa=False) for k in range(6)]; [L.bola((x, y, z), q, c, "m20_neve", 28, (1, .85, 1)) for x, y, z, q, c in ((0, 8.0, 0, 2.1, "F2C0D4"), (0, 10.0, 0, 1.6, "FFF6E8"), (0, 11.5, 0, 1.1, "BFE6FF"))]; L.bola((0, 12.6, 0), .42, "D8322F", "m18_calda", 16); K.porta(L, 0, 2.75, "3E6FC1", 1.2, 1.9); [janela(L, s * .75, 4.0, 2.0, .55, .7, 0, True, "FFF6E8") for s in (1, -1)]; L.torno([(.7, 0), (.7, .12), (.02, .13)], (0, 5.7, 1.62), "FFF6E8", "m16_ceramica", 26, giro(pi / 2, "x")); L.caixa((.10, 5.82, 1.78), (.06, .36, .03), "24306E", "m16_plastico", .01); L.caixa((-.10, 5.72, 1.78), (.06, .26, .03), "24306E", "m16_plastico", .01, giro(1.2, "z")); luzinha(L, (0, 2.2, 4.6), "FFB04A", 7, 2.2)
    G = Lugar(S, (0, .05, -3.2)); G.torno([(1.95, 0), (2.05, .1), (2.05, .55), (1.75, .60), (1.70, .42), (.02, .42)], (0, 0, 0), "A6D4F4", "m20_gelo", 36); G.torno([(.35, .4), (.25, 1.0), (.75, 1.5), (.95, 1.75), (.2, 1.6)], (0, 0, 0), "C6E6FB", "m20_gelo", 24)      # chafariz congelado no ar
    [G.tubo([(0, 1.6, 0), (.45 * math.cos(a), 2.5, .45 * math.sin(a)), (1.05 * math.cos(a), 2.3, 1.05 * math.sin(a)), (1.45 * math.cos(a), 1.1, 1.45 * math.sin(a)), (1.55 * math.cos(a), .45, 1.55 * math.sin(a))], [.10, .12, .13, .10, .05], "D6EEFC", "m20_gelo", 8) for a in np.arange(9) * 2 * pi / 9]
    for x, z, a, c in ((-3.5, 7.2, 1.2, "FF9A5A"), (3.5, 6.4, -1.2, "7FE0FF"), (-3.6, .8, 1.4, "FF7AA8"), (3.6, .9, -1.4, "FFD04A"), (-3.5, -9.2, 1.2, "7FE0FF"), (3.5, -10.4, -1.2, "FF9A5A")): postegelo((x, .1, z), a, S, c)
    B = Lugar(S, (3.35, .1, 2.6), -.8); [B.bola((0, y, 0), q, "F6FAFF", "m20_neve", 20) for y, q in ((.55, .62), (1.40, .45), (2.02, .33))]; B.torno([(.02, 0), (.05, 0), (.012, .34)][::1], (0, 2.02, .30), "F2792B", "m16_casca", 8, giro(pi / 2, "x")); [B.bola((s * .11, 2.12, .29), .045, "1C1A22", "m16_plastico", 8) for s in (1, -1)]; [B.bola((0, 1.2 + .2 * i, .44), .045, "1C1A22", "m16_plastico", 8) for i in range(3)]; B.torno([(.40, 0), (.42, .05), (.26, .06), (.26, .36), (.02, .37)], (0, 2.27, 0), "D8322F", "m16_metal", 22, onda=(.03, 16, lambda y: 1.0 if y < .06 else 0))
    for x, z, a in ((-2.9, 2.2, 1.5), (2.95, -6.4, -1.3)): B = Lugar(S, (x, .1, z), a); [B.caixa((0, .46, -.16 + .22 * k), (1.8, .08, .18), "E2B77A", "m16_madeira", .03) for k in range(3)]; [B.caixa((0, .78 + .2 * k, -.32), (1.8, .15, .06), "E2B77A", "m16_madeira", .03) for k in range(2)]; [B.caixa((s * .7, .22, 0), (.2, .44, .5), "A6D4F4", "m20_gelo", .04) for s in (1, -1)]; neve(S, roda((.3, .52, .05), (x, .1, z), a), .30, (1.8, .25, .6))
    for a, b, f in (((-4.6, 5.4, 6.6), (4.4, 5.8, 5.4), .9), ((-4.6, 5.6, .2), (4.6, 5.2, -1.0), .9), ((-4.8, 5.4, -5.6), (4.4, 5.6, -6.4), .9)): varal(a, b, f, 12, S, ("FFC24A", "FF7AA8", "7FE0FF", "FFFFFF", "FF8A5A"))
    for i in range(46): x, z = r.choice([-1, 1]) * r.uniform(2.8, 9), r.uniform(-18, 10); neve(S, (x, .06, z), r.uniform(.25, .8), (1.3, .42, 1.1))
    for i in range(40): x, z = r.uniform(-3, 3), r.uniform(-15, 9); e = r.uniform(.06, .16); caixa(S, (x, .08 + e * .4, z), (e * 1.7, e * 1.3, e * 1.5), ("B8DEF8", "FFFFFF")[i % 2], "m20_gelo" if i % 2 else "m20_neve", .03, giro(i))
    for x, y, z, c, f in ((-5, 9, 3, "7FA8FF", 2.0), (5, 9, -4, "B08AFF", 2.0), (0, 10, -12, "6FE0D8", 2.4)): lamp(x, y, z, c, 11, f)
    # casa nova (caixinha com neve) e a segunda loja: so aparecem no fim
    N = "S_20_nova"; caixinha((-6.2, .1, 4.2), 1.15, 3.6, 3.0, 5.0, "FFE3A8", "E2574C", "LAR", "vaca" if False else "listra", N); L = Lugar(N, (-6.2, .1, 4.2), 1.15); neve(N, roda((0, 6.3, 0), L.em, L.ang), 1.6, (1.2, .30, .75)); neve(N, roda((0, 2.86, 2.3), L.em, L.ang), 1.0, (1.8, .16, .4)); [neve(N, roda((x, .05, 2.2), L.em, L.ang), .6) for x in (-2.0, 2.1)]; L.torno([(.24, 0), (.24, 1.3), (.32, 1.32), (.32, 1.5), (.2, 1.5)], (1.1, 5.4, .3), "8E5A34", "m18_biscoito", 14, tampa=False)
    Q = "S_20_loja"; L = barraca(Q, 0, 0, 0, ("F2D98A", "E9A0A8", "8ED0C0"), ("C93A5E", "F6E7C6", "E8A02E", "F6E7C6"), None, r); L.caixa((0, 3.75, .40), (3.3, .95, .16), "241636", "m16_plastico", .08); L.letreiro("ETIQUETAS 2", (0, 3.75, .51), .0098, "FF7AB0"); L.tubo([(-1.6, 3.32, .52), (1.6, 3.32, .52), (1.6, 4.18, .52), (-1.6, 4.18, .52), (-1.6, 3.32, .52)], .035, "FF5A9A", "m18_led", 8); [etiq((i * 5) % 12, -1.0 + .5 * i, 2.35, -.46 + .0, 0, .46, .1 * math.sin(i * 5), Q) for i in range(5)]; [etiq((i * 5 + 3) % 12, -1.0 + .5 * i, 1.85, -.46, 0, .46, .1 * math.cos(i * 5), Q) for i in range(5)]
    L.caixa((1.95, 1.55, .75), (1.1, .55, .06), "FFE08A", "m18_papel", .02, giro(-.12, "z")); L.letreiro("SEM DEVOLUÇÃO", (1.95, 1.55, .80), .0025, "8E2F3E"); neve(Q, (0, 3.02, -.1), 1.0, (1.6, .16, .7)); lamp(0, 2.5, 1.6, "FF9AC8", 5, 1.8); [varal((-1.7, 3.2, .9), (1.7, 3.2, .9), .25, 7, Q)]


def mesa():
    """Mesa da cozinha em escala gigante: tabua, potes, saquinhos, xicara; cozinha de manha ao fundo."""
    S = "S_20_mesa"; r = np.random.default_rng(31); chao(S, -48, 48, -22, 34, "B97A45", "m20_tampo", .06, 8); caixa(S, (0, -1.6, -22.4), (96, 3.2, .9), "9A5F34", "m20_tampo", .3)
    L = Lugar(S, (0, .06, 0)); a = np.linspace(0, 2 * pi, 61)                 # jogo americano listrado
    for i in range(18): caixa(S, (-15.3 + 1.8 * i, .09, -2), (1.78, .08, 21), ("E2574C", "FFF1DC", "3FA9A0", "FFF1DC")[i % 4], "m16_pano", .03)
    L.caixa((-14.5, .85, -11.5), (15, 1.5, 10), "D9A562", "m20_tampo", .5); [L.torno([(1.5, 0), (1.55, .1), (1.55, .75), (.02, .8)], (-18.5 + 3.4 * i, 1.6, -12 + 1.2 * (i % 2)), "F2792B", "m16_casca", 26) for i in range(4)]; L.torno([(.3, 0), (1.3, 1.0), (1.75, 5.5), (1.5, 8), (.02, 8.4)][::1], (-9.5, 3.2, -8.6), "F2792B", "m16_casca", 26, giro(1.45, "z"), onda=(.04, 5, lambda y: abs(math.sin(y * 2.5))))
    def tupper(x, z, w, h, d, cor, tampa, rec, q=0.0): g = Lugar(S, (x, .06, z), q); g.caixa((0, h / 2, 0), (w, h, d), cor, "m16_vidrop", .5); g.caixa((0, h + .25, 0), (w + .5, .6, d + .5), tampa, "m16_plastico", .25); g.caixa((0, h + .60, 0), (w * .7, .2, d * .7), tampa, "m16_plastico", .1); etiq(rec, *roda((0, h * .55, d / 2 + .06), g.em, q), q, w * .55, .03, S)
    tupper(14, -12, 9, 4.6, 7, "E07A5A", "3E7FC1", 12, -.15); tupper(14.4, -12.3, 7.6, 9.6, 6, "8FCB7A", "E2574C", 12, .10); tupper(23, -7, 7, 5, 7, "F6D27A", "2F8F86", 12, -.5)
    def saquinho(x, z, q, cor, e=1.0):                                      # saquinho de congelar cheio
        g = Lugar(S, (x, .06, z), q); n, m = 26, 12; V = []
        for j in range(m + 1):
            v = j / m; y = 5.2 * e * v; k = math.sin(pi * min(1, v * 1.02 + .14)) ** .6 if v < .82 else max(.03, .62 - (v - .82) * 3.4)
            for i in range(n): b = 2 * pi * i / n; V.append(roda((2.5 * e * abs(math.cos(b)) ** .6 * (1 if math.cos(b) > 0 else -1), y, 1.25 * e * k * math.sin(b)), g.em, q))
        poe(S, "m16_vidrop", V, [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(m) for i in range(n)], hexa(cor), True); g.caixa((0, 5.0 * e, 0), (5.0 * e, .28, .16), "3E7FC1", "m16_plastico", .06); etiq(12, *roda((0, 2.4 * e, 1.32 * e), g.em, q), q, 2.4 * e, -.04, S)
    saquinho(-6.4, -10.8, .15, "E2574C"); saquinho(-23, -3, .7, "F2A02E", 1.2)
    X = Lugar(S, (24, .06, 5), -.5); X.torno([(2.6, 0), (3.1, .4), (3.4, 6.6), (3.2, 6.7), (3.0, 1.0), (.02, .9)], (0, 0, 0), "3FA9A0", "m16_ceramica", 40); X.torno([(3.05, 5.7), (.02, 5.75)], (0, 0, 0), "7A4A2E", "m18_calda", 36); X.tubo([(3.2, 5.4, 0), (5.2, 5.2, 0), (5.6, 3.4, 0), (4.8, 1.9, 0), (3.1, 1.7, 0)], .42, "3FA9A0", "m16_ceramica", 14)
    for i, (x, z, e, c) in enumerate(((-24, -14, 3.0, "D8322F"), (-29, -11, 2.8, "7DBB3C"), (-27, -17, 3.1, "F2A02E"), (30, -15, 3.2, "D8322F"))): L.torno([(.02, .1 * e), (.5 * e, 0), (.95 * e, .5 * e), (1.05 * e, 1.0 * e), (.85 * e, 1.55 * e), (.35 * e, 1.78 * e), (.02, 1.6 * e)], (x, 0, z), c, "m16_casca", 30); L.tubo([(x, 1.6 * e, z), (x + .3, 2.2 * e, z)], .14, "6E4A2A", "m16_madeira", 7)
    L.tubo([(8, .55, 9.5), (17, .55, 12.5)], .55, "24306E", "m16_plastico", 16); L.tubo([(6.6, .55, 9.0), (8, .55, 9.5)], [.18, .5], "E2574C", "m16_plastico", 14); L.torno([(1.0, 0), (1.9, 0), (1.9, 1.3), (1.0, 1.3), (.95, .02)], (-17, 0, 5), "FFF1DC", "m18_papel", 30, tampa=False)           # caneta e rolo de etiqueta
    for i in range(90): x, z = r.uniform(-16, 16), r.uniform(-10, 14); e = r.uniform(.06, .22); caixa(S, (x, .10 + e * .4, z), (e * 1.6, e, e * 1.3), ("D9A05A", "C98A4C", "EBCB90")[i % 3], "m16_comida", e * .3, giro(i))
    G = "S_20_cozinha"; f = "m20_fundo"; cx = lambda c, t, cor, b=.8: caixa(G, c, t, cor, f, b)
    cx((0, 60, -95), (420, 260, 2), "F0B878"); [cx((x, 60, -93.6), (4, 260, .6), "E8A868", .1) for x in np.arange(-190, 191, 16)]; cx((0, -46, -20), (420, 2, 260), "8E5A40"); cx((-52, 40, -91), (72, 62, 3), "FFF6E4"); caixa(G, (-52, 40, -89), (64, 54, 1), "FFE9B0", "m18_janelao", .2); caixa(G, (-52, 22, -88.4), (64, 18, .6), "BFE6A8", "m18_janelao", .2); cx((-52, 40, -87.6), (3, 54, 1.4), "FFF6E4", .3); cx((-52, 40, -87.6), (64, 3, 1.4), "FFF6E4", .3); [cx((-52 + s * 39, 40, -87), (13, 70, 3), "3FA9A0") for s in (1, -1)]; cx((-52, 76, -86), (96, 9, 4), "2F8F86")
    cx((62, 2, -82), (64, 190, 34), "EAF1F6"); cx((62, 34, -64.6), (58, 3, 1), "9FB8C8"); cx((38, 14, -63), (2.6, 24, 3), "8FA3B0"); cx((38, 54, -63), (2.6, 18, 3), "8FA3B0"); [cx((52 + 9 * i, 60 - 7 * (i % 2), -64), (6, 6, 1), c, .6) for i, c in enumerate(("E2574C", "FFC64F", "3E7FC1"))]      # a geladeira vista de fora, com imas
    cx((-4, 88, -86), (30, 34, 16), "C97A4A"); cx((8, 88, -77), (1.6, 8, 1), "FFE08A"); [cx((x, y, 60), (30, 40, 20), c) for x, y, c in ((-60, 10, "2F8F86"), (60, 10, "E2574C"))]


def soltas20():
    """Objetos que entram em cena: borracha, mala, dinheiro, cachorro-salsicha, bacon, saco de pao, caixa de leite deitada..."""
    n = "borracha"; caixa(n, (.05, 0, 0), (.34, .13, .17), "3E6FC1", "m16_borracha", .03); caixa(n, (-.17, 0, 0), (.16, .13, .17), "F08AA0", "m16_borracha", .045); caixa(n, (.03, 0, 0), (.20, .134, .174), "FFF6E8", "m18_papel", .01)
    n = "mala"; caixa(n, (0, .42, 0), (.95, .70, .32), "A9623A", "m16_madeira", .09); [caixa(n, (x, .42, 0), (.09, .72, .345), "6A3A28", "m16_borracha", .02) for x in (-.28, .28)]; tubo(n, [(-.16, .77, 0), (-.14, .92, 0), (.14, .92, 0), (.16, .77, 0)], .032, "6A3A28", "m16_borracha", 8); [caixa(n, (s * .42, y, 0), (.14, .14, .34), "E8C25A", "m16_metal", .03) for s in (1, -1) for y in (.13, .71)]; caixa(n, (.02, .47, .165), (.20, .16, .02), "FFC64F", "m18_papel", .01); caixa(n, (.06, .10, -.02), (.40, .10, .30), "E9A0A8", "m16_pano", .04)
    n = "nota"; caixa(n, (0, 0, 0), (.44, .20, .012), "E9A85A", "m18_papel", .004); caixa(n, (0, 0, .008), (.36, .13, .006), "F6D59A", "m18_papel", .002); bola(n, (0, 0, .010), .055, "B9622E", "m18_papel", 12, (1, 1, .15))
    n = "bacon"
    for k, c in enumerate(("C8453A", "F6D9C0", "D8584A", "F9E6D0", "C03E34")): V = [(.055 * (k - 2.5 + j) + .0, .62 * (u - .5), .05 * math.sin(u * 13)) for u in np.linspace(0, 1, 18) for j in (0, 1)]; F_ = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(17)]; poe(n, "m16_comida", V + [(x, y, z - .02) for x, y, z in V], F_ + [tuple(q + 36 for q in f[::-1]) for f in F_], hexa(c), True)
    n = "prato_bacon"; torno(n, [(.30, 0), (.50, .06), (.54, .09), (.40, .05), (.02, .04)], (0, 0, 0), "FFF6E8", "m16_ceramica", 28)
    for i in range(7): a = .3 * math.sin(i * 2); z = -.24 + .08 * i; [caixa(n, (0, .10 + .035 * i, z + .035 * k), (.60, .035, .034), c, "m16_comida", .012, giro(a)) for k, c in enumerate(("C8453A", "F6D9C0", "C03E34"))]
    n = "cachorro"                                                          # cachorro-salsicha: salsicha no pao, com coleira
    tubo(n, [(0, .36, -.62), (0, .33, -.45), (0, .34, 0), (0, .36, .42), (0, .42, .58)], [.10, .17, .18, .17, .13], "C8583E", "m16_casca", 18); [tubo(n, [(s * .15, .38, -.40), (s * .17, .30, 0), (s * .15, .38, .36)], [.09, .13, .09], "E8B25E", "m16_comida", 12) for s in (1, -1)]; bola(n, (0, .62, .70), .20, "D0644A", "m16_casca", 18, (.92, .95, 1.05)); bola(n, (0, .57, .90), .115, "D87A5C", "m16_casca", 14, (.9, .75, 1.15)); bola(n, (0, .62, 1.02), .045, "2A2024", "m16_plastico", 10); [bola(n, (s * .085, .70, .865), .052, "FFFFFF", "m16_plastico", 12) for s in (1, -1)]; [bola(n, (s * .088, .70, .908), .026, "1C1A22", "m16_plastico", 8) for s in (1, -1)]
    [tubo(n, [(s * .15, .72, .66), (s * .25, .58, .66), (s * .24, .44, .70)], [.05, .075, .05], "8E3A2A", "m16_casca", 10) for s in (1, -1)]; [tubo(n, [(s * .11, .26, z), (s * .12, .05, z + .02)], [.06, .055], "B94E38", "m16_casca", 9) for s in (1, -1) for z in (.36, -.44)]; tubo(n, [(0, .42, -.66), (.02, .62, -.80), (.08, .74, -.78)], [.05, .04, .015], "B94E38", "m16_casca", 8); a = np.linspace(0, 2 * pi, 20); tubo(n, [(.165 * math.cos(q), .47 + .05 * math.sin(q), .54 + .12 * math.sin(q) * -1) for q in a], .028, "3E7FC1", "m16_borracha", 7); P = [(.0 + .035 * math.sin(k * 1.9), .545 + .02 * math.cos(k * 3), -.40 + k * .066) for k in range(13)]; tubo(n, P, .022, "FFC83A", "m18_calda", 7)
    # caixa de leite deitada, aberta para +z (esconderijo): oco de verdade
    n = "caixote"; W, H, D = 2.7, 2.35, 3.6; e = .09
    for c, t in (((0, e / 2, -D / 2), (W, e, D)), ((0, H - e / 2, -D / 2), (W, e, D)), ((W / 2 - e / 2, H / 2, -D / 2), (e, H, D)), ((-W / 2 + e / 2, H / 2, -D / 2), (e, H, D)), ((0, H / 2, -D + e / 2), (W, H, e))): caixa(n, c, t, "F3F1EA", "m18_papel", .02)
    for s in (1, -1): caixa(n, (s * (W / 2 + .002), H * .5, -D * .5), (.02, H * .92, D * .55), "3E7FD0", "m18_papel", .005); caixa(n, (s * (W / 2 + .30), H / 2, .30), (.05, H * .96, .85), "F3F1EA", "m18_papel", .015, giro(s * .72))
    caixa(n, (0, H + .30, .32), (W * .96, .05, .85), "F3F1EA", "m18_papel", .015, giro(-.62, "x")); caixa(n, (0, H + .002, -D * .5), (W * .92, .02, D * .55), "3E7FD0", "m18_papel", .005); [bola(n, (x, H + .01, z), q, "FFFFFF", "m18_papel", 14, (1, .08, 1)) for x, z, q in ((-.5, -1.5, .34), (.4, -2.2, .42), (.6, -1.3, .22))]
    n = "sombra_caixa"; caixa(n, (0, 1.17, -1.82), (2.50, 2.14, 3.4), "9FB4D8", "m18_papel", .0)
    # saco de pao: fatias, plastico, rotulo e lacre. Deitado no eixo x, boca em -x. "_ab" boca aberta, "_fe" fechada
    for i in range(9):
        x = -1.2 + 1.0 * i; P = [(1.9 * math.cos(a) * (1 if math.sin(a) < .2 else 1.06), 1.75 + 1.7 * (math.sin(a) if math.sin(a) < 0 else .92 * math.sin(a) ** .6)) for a in np.linspace(0, 2 * pi, 30, False)]
        for k, x0, x1, c in ((1.0, x - .38, x + .38, "D08A3E"), (.90, x - .42, x + .42, "FFF0CC")):
            V = [(x0, 1.72 + (y - 1.72) * k, z * k) for z, y in P] + [(x1, 1.72 + (y - 1.72) * k, z * k) for z, y in P]; m = 30; poe("pao_fatias", "m18_pudim", V, [(j, (j + 1) % m, m + (j + 1) % m, m + j)[::-1] for j in range(m)] + [tuple(range(m)), tuple(range(m, 2 * m))[::-1]], hexa(c), False)
    for nome, fim in (("saco_ab", 1), ("saco_fe", 0)):
        n_, m = 34, 26; V = []
        for j in range(m + 1):
            u = j / m; x = 8.0 - (13.4 if fim else 12.2) * u; g = min(1, (.25 + u * 9)) if u < .1 else 1.0
            if u > .60: t = (u - .60) / .40; g = 1 + (.10 * t if fim else -.93 * math.sin(min(1, t * 1.25) * pi / 2) + (.42 * max(0, t - .82) / .18))
            for i in range(n_): a = 2 * pi * i / n_; w = 1 + .035 * math.sin(a * 7 + x * 2.1) + .02 * math.sin(x * 5 + a * 3); z, y = 2.12 * g * w * math.cos(a), 1.95 * g * w * math.sin(a); V.append((x, max(.03, 1.86 * (g if fim and g > 1 else min(1, .35 + .65 * g) if fim == 0 and u > .6 else 1) + y), z))
        poe(nome, "m20_filme", V, [(j * n_ + i, j * n_ + (i + 1) % n_, (j + 1) * n_ + (i + 1) % n_, (j + 1) * n_ + i) for j in range(m) for i in range(n_)], hexa("DCEBFF"), True)
    caixa("lacre", (0, 0, 0), (.42, 1.0, .80), "E2574C", "m16_plastico", .06)
    n = "saco_ervilha"; V = []; n1, m1 = 26, 12
    for j in range(m1 + 1):
        v = j / m1; y = 5.4 * v; k = math.sin(pi * min(1, v * 1.02 + .14)) ** .6 if v < .82 else max(.03, .62 - (v - .82) * 3.4); V += [(2.6 * abs(math.cos(b)) ** .6 * (1 if math.cos(b) > 0 else -1), y, 1.3 * k * math.sin(b)) for b in np.arange(n1) * 2 * pi / n1]
    poe(n, "m16_vidrop", V, [(j * n1 + (i + 1) % n1, j * n1 + i, (j + 1) * n1 + i, (j + 1) * n1 + (i + 1) % n1) for j in range(m1) for i in range(n1)], hexa("7DBB3C"), True); caixa(n, (0, 5.2, 0), (5.2, .28, .16), "3E7FC1", "m16_plastico", .06)
    n = "placa_fechado"; caixa(n, (0, 0, 0), (1.75, .78, .07), "E8D2A0", "m16_madeira", .03); [tubo(n, [(s * .7, .36, 0), (s * .55, .85, 0)], .015, "2A2A44", "m16_borracha", 5) for s in (1, -1)]
    n = "teia"; [tubo(n, [(0, 0, 0), (1.0 * math.cos(a), 1.0 * math.sin(a), 0)], .006, "E8EEF6", "m16_pano", 4) for a in np.linspace(0, pi / 2, 5)]; [tubo(n, [(q * math.cos(a), q * math.sin(a), 0) for a in np.linspace(0, pi / 2, 5)], .006, "E8EEF6", "m16_pano", 4) for q in (.35, .6, .85)]
    bola("floco", (0, 0, 0), 1.0, "FFFFFF", "m20_luzneve", 6); caixa("caco", (0, 0, 0), (1, .5, .8), "CFE8FA", "m20_gelo", .12); caixa("papelzinho", (0, 0, 0), (1, .02, .7), "FFFFFF", "m18_papel", .0); bola("farelo", (0, 0, 0), 1.0, "E8A0A8", "m16_borracha", 6)
    caixa("bloco_gelo", (0, .95, 0), (1.35, 1.9, 1.05), "DDF0FF", "m20_filme", .14); caixa("caixa_mudanca", (0, .35, 0), (.9, .7, .7), "C99A62", "m16_papelao", .03); caixa("caixa_mudanca", (0, .35, 0), (.14, .71, .71), "E8D2A0", "m18_papel", .005)
    n = "caneca"; torno(n, [(.09, 0), (.11, .02), (.12, .24), (.105, .24), (.10, .04), (.01, .04)], (0, 0, 0), "E2574C", "m16_ceramica", 18); torno(n, [(.105, .20), (.01, .205)], (0, 0, 0), "8E5A34", "m18_calda", 14); tubo(n, [(.11, .19, 0), (.19, .17, 0), (.18, .08, 0), (.11, .06, 0)], .02, "E2574C", "m16_ceramica", 7)


if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); {"casa": casa, "aula": aula, "mercado": mercado, "lixo": lixo, "gelo": gelo, "mesa": mesa, "soltas": soltas20}[q](); exporta(q + "20"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + f"/{q}20_mapa.json", "w"))
