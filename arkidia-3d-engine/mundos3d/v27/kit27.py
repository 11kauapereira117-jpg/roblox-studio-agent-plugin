"""Futebol dos gigantes (V2.7). blender -b --factory-startup --python-exit-code 1 -P kit27.py -- PASTA QUAL ; QUAL = estadio grama torso peito cabeca pernas oficina vestiario soltas
Duas escalas: em `estadio` e `vestiario` o gigante tem tamanho 1 (gente pequena = .125); em `grama`, `oficina` e no interior a gente pequena tem tamanho 1 (gigante = 8)."""
import os, sys
A27 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A27 + "/../v26", A27 + "/../v25"]
import kit26 as K26
from kit26 import *
AM, VD, RX, BR = "FFC61A", "1F9A50", "7A3FC0", "FFF8EA"
Z = lambda *k: np.random.default_rng(k[0] if k else 27)
def tufos27(S, n, ax, az, h, livre=None, sem=3, cor=("478F3C", "5FAE4C", "38803A", "7DBB58"), larg=.10):
    """Folhas de grama de verdade (curvas), juntas numa malha so."""
    r = Z(sem); V = []; F = []; C = []; k = 0
    for i in range(n):
        x, z = r.uniform(*ax), r.uniform(*az)
        if livre and livre(x, z): continue
        a = r.uniform(0, 2 * pi); H_ = h * r.uniform(.55, 1.25); w = larg * r.uniform(.7, 1.3); d = r.uniform(.15, .55) * H_; c = hexa(cor[i % len(cor)]); ux, uz = math.cos(a), math.sin(a)
        for j, t in enumerate((0, .4, .75, 1)):
            q = w * (1 - t ** 1.6); y = .03 + H_ * t * (1 - .12 * t); o = d * t * t
            for s in (-1, 1): V.append((x + ux * o - uz * q * s / 2, y, z + uz * o + ux * q * s / 2)); C.append([v * (.62 + .5 * t) for v in c])
        for j in range(3): b = k + j * 2; F += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 1, b)]
        k += 8
    poe(S, "m22_folhas", V, F, A(C), True)
def linha(S, x0, z0, x1, z1, y=.035, cor="FFFFFF", L_=.11): caixa(S, ((x0 + x1) / 2, y, (z0 + z1) / 2), (max(L_, abs(x1 - x0) + L_ * (x0 == x1)), .012, max(L_, abs(z1 - z0) + L_ * (z0 == z1))), cor, "m18_papel", .003)
def curva_(S, cx, cz, r, a0, a1, y=.035, L_=.11, n=48, cor="FFFFFF"): grade(S, lambda u, v: (cx + (r - L_ / 2 + L_ * v) * math.cos(a0 + (a1 - a0) * u), y + .006, cz + (r - L_ / 2 + L_ * v) * math.sin(a0 + (a1 - a0) * u)), n, 1, cor, "m18_papel", False)
ADS = ("PALITÃO", "SOPA DE GENTE", "MOLHO DO ZÉ", "GIGA COLA", "CHUTEIRÃO", "PETISCO JÁ", "RONCO FM", "TAMANHO 94")


def estadio():
    S = "S_27_estadio"; L = Lug(S, (0, 0, 0))
    for i in range(22):                                                     # gramado listrado
        z = -20 + i * 2.0; grade(S, lambda u, v, z=z: (-15.6 + 31.2 * u, .02, z + 2.0 * (1 - v)), 10, 1, ("468F3E", "5BA648")[i % 2], "m22_grama", False)
    grade(S, lambda u, v: (-40 + 80 * u, .0, 40 - 80 * v), 4, 4, "D98A52", "m22_piso", False)
    for a in ((-13, -18, 13, -18), (-13, 18, 13, 18), (-13, -18, -13, 18), (13, -18, 13, 18), (-13, 0, 13, 0), (-7.5, -18, -7.5, -10.5), (7.5, -18, 7.5, -10.5), (-7.5, -10.5, 7.5, -10.5), (-4.2, -18, -4.2, -15.4), (4.2, -18, 4.2, -15.4), (-4.2, -15.4, 4.2, -15.4)): linha(S, *a)
    curva_(S, 0, 0, 3.6, 0, 2 * pi); curva_(S, 0, -11.2, 2.7, .28, pi - .28); [torno(S, [(.14, 0), (.13, .012), (.01, .014)], (0, .03, z), "FFFFFF", "m18_papel", 16) for z in (0, -11.2)]
    tufos27(S, 5200, (-9, 9), (-18, 8), .085, sem=2, larg=.028)
    r = Z(5); [bola(S, (r.uniform(3.6, 9) * (1 if i % 2 else -1), .035, r.uniform(-15, 8)), .020, ("FFFFFF", "FFE05A")[i % 2], "m22_folhas", 6) for i in range(60)]
    # traves
    G_ = Lug(S, (0, 0, -18))
    for s in (1, -1): G_.tubo([(s * 2.6, 0, 0), (s * 2.6, 2.55, 0)], .075, "FFFFFF", "m16_plastico", 14); G_.tubo([(s * 2.6, 2.55, 0), (s * 2.6, 2.4, -.7), (s * 2.6, .05, -1.45)], .035, "DDE4EA", "m16_metal", 8)
    G_.tubo([(-2.6, 2.55, 0), (2.6, 2.55, 0)], .075, "FFFFFF", "m16_plastico", 14); G_.tubo([(-2.6, .05, -1.45), (2.6, .05, -1.45)], .035, "DDE4EA", "m16_metal", 8)
    # placas de propaganda
    cs = ("E8372E", "2E6FD8", "F28A1E", "18A79A", "C83A8E", "7A3FC0")
    def placas(x0, z0, ang, n, w, k0=0):
        for i in range(n):
            P = Lug(S, (x0 + math.cos(ang) * (i - (n - 1) / 2) * w, .0, z0 - math.sin(ang) * (i - (n - 1) / 2) * w), ang); c = cs[(i + k0) % 6]; P.caixa((0, .52, 0), (w - .08, .92, .14), c, "m16_plastico", .04); P.caixa((0, .52, .05), (w - .28, .74, .06), mistura_(c, "FFFFFF", .10), "m16_plastico", .03); P.escreve(ADS[(i * 3 + k0) % 8], (0, .52, .09), .40, "FFFFFF")
    placas(0, -20.2, 0, 7, 4.0); placas(-14.6, 0, pi / 2, 9, 4.0, 2); placas(14.6, 0, -pi / 2, 9, 4.0, 4); [placas(x, 20.4, pi, 3, 4.0, q) for x, q in ((-8.6, 1), (8.6, 3))]
    # arquibancadas: degraus, cadeiras, guarda-corpo, escadas
    FX = ("FFC61A", "1F9A50", "F4F0E4", "7A3FC0")
    def arq(ang, d0, comp, meio=0):
        Q = Lug(S, (0, 0, 0), ang)
        for i in range(10):
            y, z = 1.35 + .62 * i, -(d0 + .95 * i)
            for a, b in (((-comp / 2, comp / 2),) if not meio else ((-comp / 2, -meio), (meio, comp / 2))): Q.caixa(((a + b) / 2, y / 2, z), (b - a, y, .97), ("D8CDB8", "C8BCA6")[i % 2], "m16_pedra", .03); n = int((b - a) / .62); [Q.caixa((a + .31 + .62 * k, y + .26, z - .30), (.50, .52, .10), FX[int((k + (0 if a < 0 else 7)) / 7 + i / 4) % 4], "m16_plastico", .04) for k in range(n) if k % 13 != 6]
        w = comp / 2
        if not meio: Q.caixa((0, 1.2, -d0 + .55), (comp, .14, .14), BR, "m16_madeira", .03); Q.caixa((0, .62, -d0 + .52), (comp, 1.2, .10), ("1F9A50"), "m16_plastico", .03)
        else: [Q.caixa((s * (w + meio) / 2, .62, -d0 + .52), (w - meio, 1.2, .10), "7A3FC0", "m16_plastico", .03) for s in (1, -1)]
        # cobertura com trelica, colunas e bandeirolas
        zt_ = -(d0 + 9.9); Q.caixa((0, 6.0, zt_ - .25), (comp + 2, 12.0, .5), ("F2D8A8"), "m22_reboco", .05); [Q.caixa((x, 9.2, zt_ + .06), (2.2, 2.6, .12), "7FC4EE", "m22_tela", .04) for x in np.arange(-comp / 2 + 2, comp / 2 - 1, 3.4)]; [Q.caixa((x, 6.0, zt_ + .10), (.34, 12.0, .34), BR, "m22_reboco", .05) for x in np.arange(-comp / 2 + .3, comp / 2, 3.4)]
        Q.caixa((0, 12.1, zt_ + 3.4), (comp + 2.4, .22, 8.0), "F4F6F8", "m16_metal", .05, giro(-.10, "x")); [Q.tubo([(x, 11.7, zt_), (x, 11.3, zt_ + 3.4), (x, 12.3, zt_ + 7.2)], .07, "E8372E", "m16_metal", 8) for x in np.arange(-comp / 2, comp / 2 + 1, 4.2)]
        for i in range(int(comp / .55)): x = -comp / 2 + .55 * i; Q.caixa((x, 11.95 - .18 * abs(math.sin(i * .5)), zt_ + 7.45), (.36, .42, .03), CORES[i % 8], "m16_pano", .01, giro(.785, "z"))
        for k, t in enumerate(("VAI, GIGANTE!", "HOJE TEM JANTAR", "UH! É DEZ!")): Q.caixa((-comp / 2 + comp * (k + .5) / 3 + (1.8 if meio and k == 1 else 0), 1.0 if not meio else 7.4, -d0 + .62 if not meio else zt_ + .3), (5.6, .95, .05), ("FFF8EA", AM, "FFF8EA")[k], "m16_pano", .02); Q.escreve(t, (-comp / 2 + comp * (k + .5) / 3 + (1.8 if meio and k == 1 else 0), 1.0 if not meio else 7.4, -d0 + .67 if not meio else zt_ + .35), .55, ("E8372E", VD, RX)[k])
    arq(0, 21.6, 33); arq(pi / 2, 16.4, 40); arq(-pi / 2, 16.4, 40); arq(pi, 21.8, 33, 2.2)
    for sx in (1, -1):                                                      # cantos com torre de refletor
        for z in (-22.5, 22.5): T = Lug(S, (sx * 18.6, 0, z)); T.caixa((0, 4, 0), (3.2, 8, 3.2), "F2D8A8", "m22_reboco", .1); T.tubo([(0, 8, 0), (0, 17, 0)], .28, "C8D0D8", "m16_metal", 10); T.caixa((0, 17.4, 0), (3.6, 2.2, .4), "5A6270", "m16_metal", .06, giro(-sx * .7 if z < 0 else sx * .7 + pi)); [T.bola((1.2 * a * math.cos(.7), 17.4 + .55 * b, -.1 + .3 * (1 if z < 0 else -1)), .36, "FFF6D8", "m16_luz", 10) for a in (-1, 0, 1) for b in (-1, 1)]
    # placar
    T = Lug(S, (0, 0, -31.5)); [T.caixa((s * 4.2, 9, 0), (.6, 18, .6), "5A6270", "m16_metal", .06) for s in (1, -1)]
    # banco de reservas
    for z in (-3.2, 3.2):
        B_ = Lug(S, (-13.9, 0, z), pi / 2); B_.caixa((0, .10, 0), (4.0, .2, 1.3), "C8BCA6", "m16_pedra", .03); B_.caixa((0, 1.15, -.62), (4.0, 2.2, .08), "9ADCF4", "m16_vidrop", .02); B_.caixa((0, 2.30, -.1), (4.2, .12, 1.4), AM if z < 0 else RX, "m16_plastico", .05); [B_.tubo([(s * 1.95, .2, .5), (s * 1.95, 2.3, .5)], .05, BR, "m16_metal", 8) for s in (1, -1)]; [(B_.caixa((-1.5 + .75 * k, .48, -.1), (.60, .12, .55), VD, "m16_plastico", .05), B_.caixa((-1.5 + .75 * k, .85, -.36), (.60, .70, .10), VD, "m16_plastico", .05)) for k in range(5)]; [B_.torno([(.09, 0), (.10, .26), (.05, .32), (.05, .38)], (1.0 + .24 * k, .2, .45), ("2E6FD8", "F28A1E", "18A79A")[k], "m16_plastico", 12) for k in range(3)]
    # mesa do premio e tunel
    M_ = Lug(S, (9.4, 0, -14.2), -.6); M_.caixa((0, .45, 0), (2.4, .9, 1.0), "C8302E", "m16_pano", .06); M_.caixa((0, .92, 0), (2.6, .08, 1.15), "FFD84A", "m16_pano", .03); M_.escreve("PRÊMIO", (0, .48, .52), .42, "FFF8EA"); [M_.bola((-1.2 + .3 * k, .86, .56), .07, AM, "m16_metal", 8) for k in range(9)]
    U = Lug(S, (0, 0, 21.4), pi)
    for s in (1, -1): U.caixa((s * 2.0, 1.9, -5.5), (.5, 3.8, 11), "E8DCC4", "m22_reboco", .05); U.caixa((s * 1.74, 1.0, -5.5), (.06, 1.9, 10.6), VD, "m16_ceramica", .02); [U.caixa((s * 1.73, 2.6, -1.6 - 2.4 * k), (.05, .7, 1.4), CORES[(k * 3 + (s > 0)) % 8], "m18_papel", .02) for k in range(4)]
    U.caixa((0, 3.75, -5.5), (4.4, .3, 11), "D8CDB8", "m22_reboco", .05); U.caixa((0, 4.25, .1), (4.8, .9, .4), AM, "m16_plastico", .08); U.escreve("TÚNEL", (0, 4.25, .32), .62, "2A2418"); [U.caixa((0, 3.56, -1.5 - 2.6 * k), (1.6, .08, .34), "FFF2C8", "m16_luz", .02) for k in range(4)]; U.caixa((0, 1.9, -11), (4.4, 3.8, .3), "3A3040", "m22_reboco", .05)
    # ceu com nuvens e serra
    r = Z(8)
    for i in range(16): a = i * 2 * pi / 16; R_ = 150; [bola("S_27_ceu", (R_ * math.cos(a) + r.uniform(-10, 10), 44 + r.uniform(0, 34) , R_ * math.sin(a) + r.uniform(-10, 10)), r.uniform(6, 11), "FFFFFF", "m20_luzneve", 12, (1.7, .55, 1)) for _ in range(4)]


def grama():                                                                # o gramado visto por quem tem 1,9 m num mundo de 15 m
    S = "S_27_grama"; L = Lug(S, (0, 0, 0)); grade(S, lambda u, v: (-90 + 180 * u, .02, 60 - 180 * v), 30, 30, lambda u, v: ("448C3A", "58A248")[int(v * 11) % 2], "m22_grama", False)
    liv = lambda x, z: (abs(x) < 3.4 and -2.2 < z < 6) or (x * x + (z - 9) ** 2 < 14); tufos27(S, 5200, (-20, 20), (-26, 5), 1.15, liv, 4, larg=.17); tufos27(S, 700, (-3.6, 3.6), (-2.4, 5), .20, None, 6, larg=.07); tufos27(S, 260, (-8, 8), (-7, -2.5), 2.1, None, 9, larg=.26)
    for x in (-15.0,): caixa(S, (x, .05, -20), (1.0, .02, 90), "FFFFFF", "m18_papel", .005)
    r = Z(11)
    for i in range(34):                                                     # margaridas, trevos, cogumelos
        x, z = r.uniform(-12, 12), r.uniform(-15, 2)
        if liv(x, z): continue
        h = r.uniform(1.1, 2.2); L.tubo([(x, 0, z), (x + .1, h * .6, z), (x + .2, h, z)], .045, "3C9A34", "m22_folhas", 6)
        if i % 3: [L.bola((x + .2 + .24 * math.cos(q), h, z + .24 * math.sin(q)), .15, "FFFFFF", "m22_folhas", 8, (1, .35, 1)) for q in np.arange(8) * pi / 4]; L.bola((x + .2, h + .05, z), .17, "FFC61A", "m22_folhas", 10, (1, .7, 1))
        else: [L.bola((x + .2 + .24 * math.cos(q), h, z + .24 * math.sin(q)), .24, "3FA848", "m22_folhas", 9, (1, .3, 1)) for q in (0, 2.1, 4.2)]
    for x, z, e in ((-5.6, -3.4, 1.0), (6.4, -5.2, 1.5), (4.6, 1.2, .7)): L.torno([(.22 * e, 0), (.17 * e, .8 * e), (.20 * e, 1.1 * e)], (x, 0, z), "FFF3DC", "m16_ceramica", 16); L.torno([(.85 * e, 1.0 * e), (.88 * e, 1.1 * e), (.55 * e, 1.55 * e), (.01, 1.72 * e)], (x, 0, z), "E8372E", "m16_ceramica", 24); [L.bola((x + .55 * e * math.cos(q), 1.38 * e, z + .55 * e * math.sin(q)), .12 * e, "FFFFFF", "m16_ceramica", 8, (1, .6, 1)) for q in np.arange(6) * pi / 3]
    for i in range(16): x, z = r.uniform(-9, 9), r.uniform(-9, 4); L.bola((x, .10, z), r.uniform(.10, .30), ("C8B8A0", "A89A88", "D8C8B0")[i % 3], "m16_pedra", 9, (1.2, .7, 1))
    # fundo: placas, arquibancada colorida e gol gigantes, sempre fora de foco
    for i in range(9): x = -72 + 18 * i; L.caixa((x, 4.2, -66), (17.2, 7.4, 1.0), ("E8372E", "2E6FD8", "F28A1E", "18A79A", "C83A8E", "7A3FC0")[i % 6], "m16_plastico", .3); L.escreve(ADS[i % 8], (x, 4.2, -65.3), 3.0, "FFFFFF")
    for j in range(11): L.caixa((0, 6 + 4.6 * j, -74 - 5.0 * j), (190, 9, 5.0), ("D8CDB8", "C8BCA6")[j % 2], "m16_pedra", .2); [(L.caixa((-88 + 4.4 * k + r.uniform(-.8, .8), 13 + 4.6 * j, -73 - 5.0 * j), (3.2, 5.0, 2.2), CORES[int(r.integers(8))] if r.random() < .55 else (AM, VD, RX, BR)[int(r.integers(4))], "m16_pano", .6), L.bola((-88 + 4.4 * k, 17.0 + 4.6 * j, -73 - 5.0 * j), 1.5, ("E8B088", "B97A52", "8A5A3E", "F2D2B4")[int(r.integers(4))], "m16_plastico", 8)) for k in range(41)]
    for s in (1, -1): L.tubo([(-24 + s * 14, 0, -58), (-24 + s * 14, 17, -58)], .55, "FFFFFF", "m16_plastico", 12)
    L.tubo([(-38, 17, -58), (-10, 17, -58)], .55, "FFFFFF", "m16_plastico", 12)
def _tela(S, f, cor, nu=60, nv=14, mat="m16_pano"): grade(S, f, nu, nv, cor, mat, True); grade(S, lambda u, v: f(1 - u, v), nu, nv, cor, mat, True)
def tabuas(L, y, x0, x1, z0, z1, cor=("C98A4A", "B87A3E", "D89A58"), buraco=None, esp=.16):
    for i, x in enumerate(np.arange(x0, x1 - .01, .46)):
        for a, b in (((z0, z1),) if not buraco or not (buraco[0] - .1 < x + .23 < buraco[1] + .1) else ((z0, buraco[2]), (buraco[3], z1))): L.caixa((x + .23, y - esp / 2, (a + b) / 2), (.44, esp, b - a), cor[(i * 2) % 3], "m16_madeira", .02); [L.bola((x + .23 + q * .12, y + .003, b - .14), .024, "5A6270", "m16_metal", 6) for q in (-1, 1)]
def escada(L, x, z, y0, y1, a=0):
    E_ = Lug(L.ob, roda((x, 0, z), L.em, L.ang), a); [E_.tubo([(s * .34, y0, 0), (s * .34, y1 + .5, 0)], .055, "8E5A34", "m16_madeira", 8) for s in (1, -1)]; [E_.tubo([(-.34, y, 0), (.34, y, 0)], .042, "D8A05A", "m16_madeira", 7) for y in np.arange(y0 + .3, y1 + .45, .36)]
def lampada(L, x, y, z, c="FFD88A", f=2.2, alc=6.0): L.tubo([(x, y + .75, z), (x, y + .12, z)], .018, "3A3040", "m16_borracha", 6); L.torno([(.05, .16), (.24, .0), (.23, -.01), (.04, .13)], (x, y, z), "E8372E", "m16_metal", 16); L.bola((x, y - .04, z), .11, "FFF2C0", "m16_luz", 12); p = roda((x, y - .25, z), L.em, L.ang); lamp(*p, c, alc, f)
def placa27(L, x, y, z, tx, c=BR, t="2A2418", tam=.26, a=0, w=None):
    w = w or max(1.0, len(tx) * tam * .62 + .3); L.caixa((x, y, z), (w, tam * 1.9, .07), c, "m16_madeira", .03, giro(a, "z")); L.escreve(tx, (x, y, z + .05), tam, t, giro(a, "z")); [L.tubo([(x + s * w * .4, y + tam * .9, z), (x + s * w * .34, y + tam * .9 + .5, z)], .014, "8A6A3A", "m16_pano", 5) for s in (1, -1)]
def corpo_dentro(S, y0):
    """O jogador por dentro, cortado como casa de boneca, olhando para -z. y0 desloca tudo para o andar pedido ficar em y=.06."""
    L = Lug(S, (0, .06 - y0, 0)); o = .06 - y0; R_ = 4.7; ark = lambda R_, d=1.0, z0=1.0, f=.07, n=46: (lambda u, y: (-(R_ + f * math.sin(u * n)) * math.cos(pi * u), y, z0 - (R_ + f * math.sin(u * n)) * d * math.sin(pi * u)))
    # tronco: camisa amarela por dentro, com listra verde, costura e botoes
    k = ark(R_, .86); _tela(S, lambda u, v: (lambda p: (p[0] * (1 + .04 * math.sin(v * pi)), p[1] + o, p[2]))(k(u, 9.2 * v)), lambda u, v: VD if .43 < v < .52 or v > .94 else ("F0AE1C" if int(u * 16) % 2 else "E09A14"), 92, 26)
    for q in (.25, .5, .75): a = pi * q; [L.caixa((-(R_ - .12) * math.cos(a), .3 + .42 * i, 1 - (R_ - .12) * .86 * math.sin(a)), (.05, .24, .05), "FFF8EA", "m16_pano", .01, giro(.35 * (-1) ** i, "z")) for i in range(21)]
    tabuas(L, 0, -4.5, 4.55, -2.9, 1.9, buraco=(-3.9, -2.9, -1.4, -.2)); tabuas(L, 4.4, -4.5, 4.55, -2.9, 1.9, buraco=(2.9, 3.9, -1.4, -.2)); [L.caixa((0, y - .28, 1.86), (9.3, .24, .20), "8E5A34", "m16_madeira", .04) for y in (0, 4.4)]; [L.caixa((x, 2.05, z), (.24, 4.3, .24), "A8683C", "m16_madeira", .03) for x in (-4.2, 4.2) for z in (1.6, -1.8)]; [L.caixa((s * 3.75, 3.75, 1.6), (.16, 1.5, .16), "A8683C", "m16_madeira", .02, giro(s * .8, "z")) for s in (1, -1)]
    escada(L, 3.4, -.75, .0, 4.4); escada(L, -3.4, -.75, -4.4, 0); escada(L, 1.2, -1.9, 4.4, 9.6)
    # barriga: painel de comando, tubos, relogios, estoque
    P_ = Lug(S, (0, o, -2.35)); P_.caixa((0, .55, 0), (3.6, 1.1, .7), "3F7F92", "m16_metal", .06); P_.caixa((0, 1.18, -.02), (3.7, .12, .95), "8E5A34", "m16_madeira", .03, giro(.22, "x"))
    for i in range(9): P_.bola((-1.5 + .375 * i, 1.33, .10), .075, ("E8372E", "FFC61A", "2FB85A")[i % 3], "m16_luz", 10)
    for i, x in enumerate((-1.2, 0, 1.2)): P_.torno([(.36, 0), (.36, .08), (.30, .08), (.01, .06)], (x, 2.0, -.15), "D8A05A", "m16_metal", 24, giro(pi / 2, "x")); P_.torno([(.30, .075), (.01, .076)], (x, 2.0, -.15), "FFF8EA", "m18_papel", 24, giro(pi / 2, "x")); P_.caixa((x + .06, 2.06, -.05), (.035, .26, .02), "E8372E", "m16_plastico", .005, giro(-.7 + .6 * i, "z")); P_.tubo([(x, 1.1, -.2), (x, 1.7, -.2)], .05, "C8803A", "m16_metal", 8)
    placa27(L, 0, 3.05, -2.55, "BARRIGA", AM, tam=.34); placa27(L, -2.75, 2.5, -1.95, "NÃO ESPIRRAR", BR, "C8302E", .20, .05); placa27(L, 2.55, 2.75, -2.0, "ROTA DE FUGA", "2FB85A", "FFFFFF", .20, -.04)
    for i, (x, c) in enumerate(((-3.6, "C8803A"), (3.75, "8A9AA8"))): L.tubo([(x, 0, -1.9), (x, 2.0, -1.95), (x * .9, 3.2, -2.1), (x * .82, 4.3, -2.2)], .14, c, "m16_metal", 12); [L.torno([(.20, 0), (.20, .12)], (x, y, -1.93), "E8372E", "m16_metal", 14) for y in (.5, 1.6)]
    for x, z, c, h in ((3.3, .9, "C8803A", .8), (3.95, .5, "B87A3E", .6), (3.5, 1.0, "E8C070", 0)): L.caixa((x, h / 2 + (.8 if h == 0 else 0) + (.22 if h == 0 else 0), z), (.72 if h else .5, h or .44, .62), c, "m16_madeira", .03)
    r = Z(4); [L.bola((-4.0 + .22 * (i % 4), .20 + .30 * (i // 4), .9 + .18 * (i % 3)), .20, CORES[i % 8], "m16_pano", 9, (1.1, .75, 1)) for i in range(8)]
    L.caixa((-1.9, .10, 1.1), (1.4, .12, .8), "E8644A", "m16_pano", .05); L.caixa((-2.35, .22, 1.1), (.40, .16, .6), "FFF8EA", "m16_pano", .07)
    # peito: cordas dos bracos, roldanas, volantes, coracao de lanterna
    for s in (1, -1):
        [L.tubo([(s * 1.5, 4.4 + 1.5 + .3 * q, -.9 + .3 * q), (s * 3.2, 4.4 + 2.5 + .25 * q, -.6 + .3 * q), (s * 4.7, 4.4 + 2.55 + .25 * q, -.2 + .3 * q), (s * 9.6, 4.4 + 1.6 + .25 * q, .2 + .3 * q)], .05, ("D8B070", "C89A58")[q % 2], "m16_pano", 7) for q in range(3)]; L.torno([(.42, -.10), (.34, -.04), (.34, .04), (.42, .10)], (s * 3.2, 6.9, -.55), "8E5A34", "m16_madeira", 22, giro(pi / 2, "x")); L.torno([(.62, -.05), (.62, .05), (.50, .05), (.50, -.05)], (s * 1.5, 5.75, -1.2), "E8372E", "m16_madeira", 26, giro(pi / 2, "x"), tampa=False); L.caixa((s * 1.5, 5.75, -1.2), (1.1, .09, .07), "E8372E", "m16_madeira", .02); L.caixa((s * 1.5, 5.75, -1.2), (.09, 1.1, .07), "E8372E", "m16_madeira", .02); L.caixa((s * 1.5, 5.05, -1.35), (.24, 1.3, .24), "8E5A34", "m16_madeira", .03)
        placa27(L, s * 2.75, 8.1, -1.4, "BRAÇO DIR." if s > 0 else "BRAÇO ESQ.", ("2E6FD8", "E8372E")[s > 0], "FFFFFF", .24)
        # tubo do braco
        kk = Lug(S, (0, 0, 0)); _tela(S, lambda u, v, s=s: (s * (4.4 + 6.4 * v), o + 6.4 - .7 * v + 1.45 * math.sin(-.35 + (pi + .7) * u) * 1.0 - .35, .4 - 1.45 * math.cos(-.35 + (pi + .7) * u) * (1 if u > -1 else 1)), lambda u, v: VD if v > .86 else "E8A418", 26, 18); tabuas(L, 5.0, min(s * 4.6, s * 10.4), max(s * 4.6, s * 10.4), -.8, 1.4, esp=.12); L.caixa((s * 7.6, 4.8, .3), (6.0, .16, .2), "8E5A34", "m16_madeira", .03)
    L.torno([(.05, -.42), (.36, .0), (.40, .20), (.30, .38), (.0, .30)], (0, 8.2, -2.4), "E8372E", "m16_luz", 20, None, oval=(1, .6)); placa27(L, 0, 7.3, -2.72, "CORAÇÃO (NÃO MEXER)", BR, "C8302E", .17)
    for i in range(24): a = pi * (.06 + .88 * i / 23); L.bola((-4.45 * math.cos(a), 3.75 - .22 * abs(math.sin(i * .7)), 1 - 3.8 * math.sin(a)), .075, ("FFE08A", "FF9A7A", "9AE0FF", "B8F09A")[i % 4], "m16_luz", 9)
    # pescoco e cabeca (olhos e boca na parede do fundo, abertos para o campo)
    y9 = 9.2; k = ark(1.7, .9, .4, .03); _tela(S, lambda u, v: (k(u, 0)[0] * (1 + 1.0 * (1 - v) ** 3), o + y9 + 1.0 * v, k(u, 0)[2]), "E8A878", 30, 6); tabuas(L, 10.4, -3.0, 3.1, -2.1, 1.5, buraco=(.8, 1.7, -2.1, -1.0)); L.caixa((0, 10.12, 1.46), (6.2, .22, .18), "8E5A34", "m16_madeira", .04)
    k2 = ark(3.35, .90, .7, .025, 30); furo = lambda x, y: ((abs(x) - 1.35) / .72) ** 2 + ((y - 13.0) / .78) ** 2 < 1 or (x / 1.45) ** 2 + ((y - 11.35) / .52) ** 2 < 1
    V = []; F = []; C = []; nu, nv = 110, 60
    for i in range(nu + 1):
        for j in range(nv + 1): v = j / nv; e = (1 - max(0, (v - .55) / .45) ** 2.4) ** .5 if v < 1 else .02; p = k2(i / nu, 0); V.append((p[0] * e, o + 10.4 + 4.9 * v, .7 + (p[2] - .7) * e)); C.append(hexa(("EDB083", "E6A578")[int(i / 7) % 2]))
    for i in range(nu):
        for j in range(nv):
            c = [sum(V[a * (nv + 1) + b][q] for a in (i, i + 1) for b in (j, j + 1)) / 4 for q in (0, 1, 2)]
            if furo(c[0], c[1] - o) and c[2] < -.8: continue
            q = (i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1); F.append(q)
    poe(S, "m16_pano", V, F, A(C), True); V2 = [(p[0] * 1.012, p[1] + .02, p[2] - .03) for p in V]; poe(S, "m16_pano", V2, [q[::-1] for q in F], A(C), True)
    zf = lambda x: .7 - 3.35 * .90 * math.sqrt(max(0, 1 - (x / 3.35) ** 2))
    for s in (1, -1): L.tubo([(s * 1.35 + .76 * math.cos(q), 13.0 + .82 * math.sin(q), zf(s * 1.35 + .76 * math.cos(q)) + .02) for q in np.linspace(0, 2 * pi, 37)], .08, "FFF8EA", "m16_madeira", 8); L.tubo([(s * 1.35, 12.2, zf(1.35)), (s * 1.35, 13.8, zf(1.35))], .035, "FFF8EA", "m16_madeira", 6)
    L.tubo([(1.52 * math.cos(q), 11.35 + .58 * math.sin(q), zf(1.52 * math.cos(q)) + .03) for q in np.linspace(0, 2 * pi, 45)], .10, "C85A4A", "m16_pano", 10); [L.caixa((-.95 + .27 * i, 11.72 - .02 * abs(i - 3.5), zf(-.95 + .27 * i) + .10), (.25, .30, .12), "FFFFFF", "m16_ceramica", .04) for i in range(8)]
    for q, c in ((-6.0, "5FC04A"), ): grade(S, lambda u, v: (-9 + 18 * u, o + 9.5 + 3.4 * v, -7.5), 1, 1, "6CC84C", "m22_tela", False); grade(S, lambda u, v: (-9 + 18 * u, o + 12.9 + 4 * v, -7.6), 1, 1, "8CD0F8", "m22_tela", False); [L.bola((-7 + .8 * i, 12.7 + .25 * (i % 2), -7.3), .42, CORES[i % 8], "m16_luz", 8) for i in range(19)]
    placa27(L, 0, 12.35, -1.75, "BOCA", "E8372E", "FFFFFF", .26); placa27(L, -2.35, 12.0, -.9, "OLHO", "2E6FD8", "FFFFFF", .20, .1)
    for i in range(16): a = pi * (.1 + .8 * i / 15); L.bola((-3.1 * math.cos(a), 14.1 - .12 * abs(math.sin(i * .8)), .7 - 2.7 * math.sin(a)), .06, ("FFE08A", "FF9A7A", "9AE0FF", "B8F09A")[i % 4], "m16_luz", 8)
    L.caixa((2.35, 10.75, .4), (.8, .7, .7), "C8803A", "m16_madeira", .04); L.caixa((-2.4, 10.65, .5), (.9, .5, .6), "B87A3E", "m16_madeira", .04); [L.caixa((-2.4, 10.95 + .1 * i, .5), (.5, .09, .36), CORES[i], "m18_papel", .01) for i in range(3)]
    # pernas: calcao verde, perna e meiao; chuteira com alcapao na direita
    for s in (1, -1):
        cx = s * 2.45; k3 = ark(2.05, .95, .5, .035, 40); _tela(S, lambda u, v, cx=cx, k3=k3: (cx + k3(u, 0)[0] * (1.10 if v > .62 else 1), o - 9.0 + 8.9 * v, k3(u, 0)[2]), lambda u, v: VD if v > .62 else ("E8A878" if v > .44 else ("FFF8EA" if int(v * 26) % 4 else VD)), 44, 50); b = (cx - .75, cx + .75, -.55, .75) if s > 0 else None
        tabuas(L, -9.0, cx - 1.9, cx + 1.95, -1.4, 1.7, ("3A3448", "453E54", "322C40"), b); tabuas(L, -4.4, cx - 1.9, cx + 1.95, -1.4, 1.5, buraco=(cx - 1.75 if s < 0 else cx + .8, cx - .85 if s < 0 else cx + 1.7, -1.0, .1)); L.caixa((cx, -4.68, 1.48), (4.0, .22, .18), "8E5A34", "m16_madeira", .04); escada(L, cx + s * 1.28, -.45, -9.0, -4.4); placa27(L, cx, -1.5, -1.25, "PERNA DIR." if s > 0 else "PERNA ESQ.", ("2E6FD8", "E8372E")[s > 0], "FFFFFF", .27); placa27(L, cx - s * .5, -6.1, -1.28, "CHUTEIRA", "2A2418", "FFC61A", .24)
        L.torno([(.80, -.10), (.86, 0), (.80, .10), (.30, .10), (.30, -.10)], (cx, -3.4, -1.05), "D8A05A", "m16_madeira", 24, giro(pi / 2, "x")); [L.caixa((cx + .86 * math.cos(q), -3.4 + .86 * math.sin(q), -1.05), (.22, .22, .2), "B87A3E", "m16_madeira", .02, giro(q, "z")) for q in np.arange(10) * pi / 5]; [L.tubo([(cx + q, -.2, -1.0), (cx + q, -3.4, -.9), (cx + q * .8, -8.6, -1.0)], .045, "D8B070", "m16_pano", 7) for q in (-.9, .9)]
        for i in range(6): L.bola((cx - 1.4 + .56 * i, -.75 - .10 * (i % 2), -1.1), .06, ("FFE08A", "FF9A7A", "9AE0FF")[i % 3], "m16_luz", 8)
    for x, y, z in ((-1.4, 3.0, 0), (1.7, 3.0, -.2), (-.2, 8.0, -.2), (-1.5, 13.7, .2), (1.6, 13.6, .3), (-2.45, -5.5, .1), (2.45, -5.5, .1), (-2.45, -1.0, .2), (2.45, -1.0, .2)):
        if abs(y + o - 2.2) < 3.6: lampada(L, x, y, z, f=2.4, alc=6.5)
    for i in range(7): L.caixa((-.60 + .20 * i, -4.5, .05), (.19, .10, 3.0), ("C98A4A", "D89A58")[i % 2], "m16_madeira", .012)
    for v_ in (-1.0,): grade(S, lambda u, v: (-1.1 + 2.2 * u, o - 4.6 + 4.9 * v, -1.62 - .10 * math.sin(pi * u)), 8, 8, VD, "m16_pano", True); L.tubo([(0, -4.4, -1.55), (0, .2, -1.55)], .06, "FFC61A", "m16_pano", 8); placa27(L, 0, -1.9, -1.35, "QUEM MANDA?", "FFF8EA", "E8372E", .22)
    b = "S_27_fundo_" + S.split("_")[-1]; grade(b, lambda u, v: (-40 + 80 * u, -30 + 60 * v, -12), 1, 1, "2E2A5A", "m18_papel", False)
def torso(): corpo_dentro("S_27_torso", 0)
def peito(): corpo_dentro("S_27_peito", 4.4)
def cabeca(): corpo_dentro("S_27_cabeca", 10.4)
def pernas(): corpo_dentro("S_27_pernas", -4.4)
def pe(): corpo_dentro("S_27_pe", -9.0)


def oficina():                                                              # sotao: a gente pequena costura o gigante no meio das coisas de costura
    S = "S_27_oficina"; L = Lug(S, (0, 0, 0)); [L.caixa((-26 + 2.6 * i, .0, 2), (2.55, .12, 44), ("A8683C", "9A5E34", "B87646")[(i * 2) % 3], "m16_madeira", .04) for i in range(21)]
    [L.caixa((-26 + 3.2 * i, 14, -15), (3.12, 30, .5), ("C88A54", "BA7E4A", "D49A62")[(i * 2) % 3], "m16_madeira", .06) for i in range(18)]; [L.caixa((x, 14, -14.5), (1.0, 30, 1.0), "7A4A2E", "m16_madeira", .1) for x in (-20, -7.5, 7.5, 20)]; L.caixa((0, 22, -14.4), (52, 1.1, 1.1), "7A4A2E", "m16_madeira", .1)
    for x in (-13.8, 13.8): L.caixa((x, 13.5, -14.6), (8.6, 10.6, .4), BR, "m16_madeira", .1); L.caixa((x, 13.5, -14.4), (7.8, 9.8, .2), "8CD0F8", "m22_tela", .05); L.caixa((x, 13.5, -14.2), (.4, 9.8, .3), BR, "m16_madeira", .05); L.caixa((x, 13.5, -14.2), (7.8, .4, .3), BR, "m16_madeira", .05); [L.bola((x + q, 9.4 + abs(q) * .2, -14.3), 1.3, "5FC04A", "m22_folhas", 10) for q in (-3, -1, 1.4, 3.1)]
    for x, z, h, c in ((-10.6, -6.5, 5.2, "E8372E"), (-13.8, -4.0, 4.4, "2E6FD8"), (10.8, -7.2, 5.2, AM), (14.2, -4.6, 4.2, VD), (-8.0, -10.5, 6.0, RX)): L.torno([(1.7, 0), (1.7, .4), (.6, .5), (.6, h - .5), (1.7, h - .4), (1.7, h)], (x, .06, z), "D8A05A", "m16_madeira", 28); L.torno([(1.35, .55), (1.45, 1.2), (1.45, h - 1.2), (1.35, h - .55)], (x, .06, z), c, "m16_pano", 28, onda=(.02, 40, lambda q: 1.0))
    for i, (x, z, c) in enumerate(((-5.4, 1.6, "FF8A5A"), (5.8, 2.6, "5AC8E8"), (7.6, -1.0, "FFC61A"), (-7.4, -1.6, "9AE07A"))): L.torno([(1.0, 0), (1.05, .10), (1.0, .28), (.78, .30), (.74, .20), (.01, .20)], (x, .06, z), c, "m16_plastico", 28); [L.torno([(.13, .20), (.13, .24), (.01, .24)], (x + .24 * a, .06, z + .24 * b), "4A3A30", "m16_plastico", 10) for a in (1, -1) for b in (1, -1)]
    L.tubo([(-9.2, .4, 2.0), (-4.6, 9.4, -9)], .13, "D8E0E8", "m16_metal", 10); L.tubo([(-4.7, 9.2, -8.8), (-6.4, 7.0, -5), (-8.2, 1.2, -4), (-6.0, .2, 1.0), (-2.6, .15, 2.4)], .06, "E8372E", "m16_pano", 7)
    for s in (1, -1):                                                       # andaime dos dois lados do gigante
        for x in (s * 4.2, s * 7.0):
            for z in (-4.6, -1.8): L.tubo([(x, 0, z), (x, 15.4, z)], .11, "D8A05A", "m16_madeira", 8)
        for y in (4.0, 8.2, 12.2): L.caixa((s * 5.6, y, -3.2), (3.4, .16, 3.4), ("C98A4A", "B87A3E")[int(y) % 2], "m16_madeira", .03); L.tubo([(s * 4.2, y + .9, -1.7), (s * 7.0, y + .9, -1.7)], .05, "E8372E", "m16_madeira", 6)
        L.tubo([(s * 4.2, .2, -1.75), (s * 7.0, 4, -1.75)], .07, "B87A3E", "m16_madeira", 6); L.tubo([(s * 7.0, 4.1, -1.75), (s * 4.2, 8.1, -1.75)], .07, "B87A3E", "m16_madeira", 6); escada(L, s * 7.3, -3.2, 0, 12.2, pi / 2)
    Q = Lug(S, (-13.5, 6.6, -14.0)); P2 = Lug(S, (13.6, 5.6, -13.9)); P2.caixa((0, 0, 0), (6.4, 5.4, .16), "2E5FA8", "m18_papel", .05); P2.escreve("PLANO 10", (0, 2.1, .12), .85, "FFFFFF"); P2.tubo([(.55 * math.cos(q) - 1.6, .95 + .55 * math.sin(q), .14) for q in np.linspace(0, 2 * pi, 25)], .05, "FFFFFF", "m18_papel", 5); [P2.tubo(p, .05, "FFFFFF", "m18_papel", 5) for p in ([(-2.4, .3, .14), (-.8, .3, .14), (-.8, -1.1, .14), (-2.4, -1.1, .14), (-2.4, .3, .14)], [(-2.1, -1.1, .14), (-2.1, -2.3, .14)], [(-1.1, -1.1, .14), (-1.1, -2.3, .14)], [(-.6, .1, .14), (.4, .8, .14)], [(-.6, -1.6, .14), (.4, -1.6, .14)])]; P2.escreve("BRAÇO: 8", (1.7, .8, .12), .42, "FFE08A"); P2.escreve("PERNA: 10", (1.7, -1.6, .12), .42, "FFE08A"); P2.escreve("BOCA: 1 :(", (1.6, -.4, .12), .42, "FF9A8A")
    for i in range(34): x = -24 + 1.45 * i; L.bola((x, 17.4 - 1.5 * abs(math.sin(i * .26)), -11.5), .26, ("FFE08A", "FF9A7A", "9AE0FF", "B8F09A")[i % 4], "m16_luz", 10)
    r = Z(6); [L.bola((r.uniform(-9, 9), .14, r.uniform(-1, 8)), .12, CORES[i % 8], "m16_pano", 7, (1.6, .4, 1)) for i in range(50)]; [L.caixa((x, .8, z), (1.6, 1.5, 1.3), c, "m16_papelao", .04, giro(a)) for x, z, c, a in ((8.8, 4.2, "C89858", .3), (9.2, 1.8, "D8A868", -.2), (-9.0, 4.8, "C89858", -.4))]
    for x, y, z in ((-4, 8, 4), (5, 7, 4)): lamp(x, y, z, "FFD88A", 16, 2.2)


def vestiario():
    S = "S_27_vestiario"; L = Lug(S, (0, 0, 0)); ladrilho(S, -6, 6, -3.4, 6, "F4EEDC", "5FC0A8", .8); H_ = 4.2; L.caixa((0, H_ / 2, -3.5), (12.4, H_, .2), "FFF1D0", "m22_reboco", .02); [L.caixa((s * 6, H_ / 2, 1.2), (.2, H_, 9.6), "F6D88A", "m22_reboco", .02) for s in (1, -1)]; [L.caixa((-5.7 + .6 * i, .62, -3.38), (.57, 1.1, .05), ("1F9A50", "28AE5E")[i % 2], "m16_ceramica", .02) for i in range(20)]
    for i in range(9):
        x = -4.6 + 1.15 * i; L.caixa((x, 1.35, -3.02), (1.08, 2.5, .66), ("FFC61A", "1F9A50", "FFC61A")[i % 3], "m16_metal", .04); [L.caixa((x, 2.05 + .10 * k, -2.67), (.6, .04, .03), "3A3040", "m16_metal", .01) for k in range(4)]; L.bola((x + .36, 1.4, -2.66), .05, "F4F6F8", "m16_metal", 8); L.caixa((x, 1.72, -2.675), (.30, .24, .02), BR, "m18_papel", .01); L.escreve(str((7, 9, 11, 5, 10, 8, 3, 6, 2)[i]), (x, 1.72, -2.66), .20, "2A2418")
    for x in (-2.8, 2.8): L.caixa((x, .50, -1.75), (3.6, .12, .55), "C98A4A", "m16_madeira", .04); [L.caixa((x + s * 1.5, .24, -1.75), (.12, .46, .45), "5A6270", "m16_metal", .03) for s in (1, -1)]
    for x, c in ((-3.9, "E8372E"), (-2.0, "2E6FD8"), (3.6, "FFC61A")): L.caixa((x, .76, -1.75), (.8, .42, .42), c, "m16_pano", .12); L.tubo([(x - .2, .95, -1.75), (x, 1.12, -1.75), (x + .2, .95, -1.75)], .03, "2A2418", "m16_pano", 6)
    Q = Lug(S, (5.86, 2.2, .6), -pi / 2); Q.caixa((0, 0, 0), (3.0, 1.9, .10), "8E5A34", "m16_madeira", .04); Q.caixa((0, 0, .05), (2.8, 1.7, .04), "2E7A4E", "m18_papel", .02); [Q.torno([(.10, 0), (.07, .02)], (-1 + .5 * k, .4 * math.sin(k * 2), .08), "FFFFFF", "m18_papel", 12, giro(pi / 2, "x")) for k in range(5)]
    for i in range(5): L.torno([(.11, 0), (.12, .30), (.06, .38), (.06, .46), (.01, .46)], (1.2 + .34 * i, .56, -1.75), ("5AC8E8", "FF8A5A", "9AE07A")[i % 3], "m16_plastico", 14)
    L.torno([(.55, 0), (.62, .7), (.60, .74), (.50, .10), (.01, .10)], (-4.9, .06, .4), "2E6FD8", "m16_plastico", 24); [L.bola((-4.9 + .22 * math.cos(q), .72, .4 + .22 * math.sin(q)), .19, "FFFFFF", "m16_plastico", 10) for q in (0, 2, 4)]; L.caixa((0, 3.35, -3.36), (4.4, .7, .06), "7A3FC0", "m16_plastico", .03); L.escreve("CASA DOS CRAQUES", (0, 3.35, -3.32), .40, "FFFFFF"); [L.caixa((x, 4.05, -.6), (2.0, .10, .4), "FFF6DC", "m16_luz", .02) for x in (-2.6, 2.6)]; grade("S_27_tetovest", lambda u, v: (-6 + 12 * u, H_, -3.5 + 9.5 * v), 2, 2, "FFF1D0", "m18_papel", False); [L.caixa((0, H_ - .12, z), (12, .2, .2), "C98A4A", "m16_madeira", .03) for z in (-2.2, 0, 2.2)]


def soltas():
    n = "bola27"; L = Lug(n, (0, 0, 0)); L.bola((0, 0, 0), .20, "FFFFFF", "m16_plastico", 28); g = (1 + 5 ** .5) / 2
    for v in [(0, a, b * g) for a in (1, -1) for b in (1, -1)] + [(a, b * g, 0) for a in (1, -1) for b in (1, -1)] + [(a * g, 0, b) for a in (1, -1) for b in (1, -1)]:
        v = A(v, float) / np.linalg.norm(v); t = np.cross(v, [0, 1, .3]); t /= np.linalg.norm(t); w = np.cross(v, t); P = [v * .2025 * math.cos(.36) + (t * math.cos(q) + w * math.sin(q)) * .2025 * math.sin(.36) for q in np.arange(5) * 2 * pi / 5]; q = [tuple(p) for p in P] + [tuple(v * .2055)]; poe(n, "m16_plastico", q, [f for i in range(5) for f in ((i, (i + 1) % 5, 5), ((i + 1) % 5, i, 5))], hexa("22202E"))
    n = "rede27"; W_, H_, D0, D1 = 2.56, 2.5, .75, 1.45
    perfil = lambda v: (H_, -D0 * v / .22) if v < .22 else (H_ * (1 - (v - .22) / .78) ** .9 if v < 1 else .02, -(D0 + (D1 - D0) * (v - .22) / .78))
    grade(n, lambda u, v: (-W_ + 2 * W_ * u, perfil(v)[0], perfil(v)[1]), 44, 34, "FFFFFF", "m27_rede", True); [grade(n, lambda u, v, s=s: (s * W_, .02 + perfil(1 - u)[0] * v, perfil(1 - u)[1]), 20, 14, "FFFFFF", "m27_rede", True) for s in (1, -1)]
    n = "taca27"; L = Lug(n, (0, 0, 0)); L.torno([(.24, 0), (.26, .05), (.24, .12), (.10, .16), (.06, .24), (.07, .32), (.20, .42), (.27, .62), (.29, .82), (.26, .82), (.18, .50), (.01, .46)], (0, 0, 0), "FFD23A", "m16_metal", 30); [L.tubo([(s * .26, .74, 0), (s * .42, .74, 0), (s * .44, .56, 0), (s * .32, .44, 0), (s * .20, .44, 0)], .028, "FFD23A", "m16_metal", 8) for s in (1, -1)]; L.caixa((0, .07, .25), (.22, .08, .02), BR, "m16_metal", .01)
    n = "cesta27"; L = Lug(n, (0, 0, 0))
    for j in range(7): R_ = .44 + .022 * j; L.tubo([((R_ + .018 * math.sin(q * 14 + j * pi)) * math.cos(q), .04 + .062 * j, (R_ + .018 * math.sin(q * 14 + j * pi)) * .8 * math.sin(q)) for q in np.linspace(0, 2 * pi, 85)], .034, ("C98A4A", "B87A3E")[j % 2], "m16_madeira", 7)
    L.torno([(.46, 0), (.46, .03), (.01, .03)], (0, 0, 0), "A8683C", "m16_madeira", 28, None, oval=(1, .8)); L.torno([(.43, .03), (.44, .08), (.01, .10)], (0, 0, 0), "E8372E", "m16_pano", 24, None, oval=(1, .8)); L.tubo([(-.60 * math.cos(q), .42 + .62 * math.sin(q), 0) for q in np.linspace(0, pi, 25)], .038, "8E5A34", "m16_madeira", 8); L.caixa((0, .20, .47), (.52, .20, .03), BR, "m16_madeira", .02, giro(-.1, "x")); L.escreve("PETISCO", (0, .20, .495), .12, "C8302E")
    for q, tx, t in (("A", "0 x 0", "12:40"), ("B", "1 x 1", "89:00"), ("C", "2 x 1", "FIM!")):
        n = "placar27" + q; L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (10.4, 5.2, .6), "2A2440", "m16_plastico", .15); L.caixa((0, 0, .28), (9.8, 4.6, .12), "0E0C1A", "m22_tela", .05); L.escreve(tx, (0, -.35, .40), 2.3, "FFD23A", None, .03); L.escreve(t, (0, 1.55, .40), 1.0, "7CF08A" if q != "C" else "FF6A5A", None, .03); L.caixa((-3.9, -.35, .38), (1.2, 1.5, .06), AM, "m16_luz", .04); L.caixa((3.9, -.35, .38), (1.2, 1.5, .06), RX, "m16_luz", .04); [L.bola((-5.0 + .62 * i, s * 2.5, .34), .12, "FFF2C0", "m16_luz", 8) for i in range(17) for s in (1, -1)]
    n = "alavanca27"; L = Lug(n, (0, 0, 0)); L.tubo([(0, 0, 0), (0, 1.55, 0)], .07, "C8D0D8", "m16_metal", 12); L.bola((0, 1.62, 0), .20, "E8372E", "m16_plastico", 18); L.tubo([(-.32, 1.18, 0), (.32, 1.18, 0)], .05, "8E5A34", "m16_madeira", 8)
    n = "base27"; L = Lug(n, (0, 0, 0)); L.caixa((0, .14, 0), (.80, .28, .60), "5A6270", "m16_metal", .05); L.caixa((0, .29, 0), (.20, .04, .46), "1E1A26", "m16_borracha", .01); [L.caixa((s * .32, .29, 0), (.08, .05, .5), AM, "m16_plastico", .01) for s in (1, -1)]
    n = "porta27"; L = Lug(n, (0, 0, 0)); [L.caixa((.12 + .24 * i, 0, 0), (.225, .10, 1.26), ("453E54", "3A3448")[i % 2], "m16_madeira", .02) for i in range(3)]; [L.caixa((.36, .06, s * .42), (.70, .04, .12), "E8C05A", "m16_metal", .01) for s in (1, -1)]
    n = "garrafa27"; L = Lug(n, (0, 0, 0)); L.torno([(.10, 0), (.115, .04), (.115, .27), (.05, .35), (.05, .39)], (0, 0, 0), "5AC8F0", "m16_vidrop", 20); L.torno([(.117, .10), (.117, .22)], (0, 0, 0), "FFFFFF", "m16_plastico", 20, tampa=False); L.torno([(.058, .39), (.058, .44), (.03, .47)], (0, 0, 0), "E8372E", "m16_plastico", 14)
    n = "balde27"; L = Lug(n, (0, 0, 0)); L.torno([(.24, 0), (.32, .50), (.35, .52), (.30, .50), (.22, .06), (.01, .06)], (0, 0, 0), "2E6FD8", "m16_plastico", 22); L.torno([(.28, .38), (.01, .39)], (0, 0, 0), "9ADCF8", "m16_ceramica", 20)
    n = "sombrinha27"; L = Lug(n, (0, 0, 0)); L.tubo([(0, -.9, 0), (0, .55, 0)], .025, "8E5A34", "m16_madeira", 8); [grade(n, lambda u, v, k=k: (.95 * v * math.sin((k + u) * pi / 4), .60 - .42 * v ** 2.0 - .05 * v * math.sin(u * pi), .95 * v * math.cos((k + u) * pi / 4)), 6, 8, ("E8372E", BR)[k % 2], "m16_pano", True) for k in range(8)]; [grade(n, lambda u, v, k=k: (.95 * v * math.sin((k + 1 - u) * pi / 4), .59 - .42 * v ** 2.0 - .05 * v * math.sin(u * pi), .95 * v * math.cos((k + 1 - u) * pi / 4)), 6, 8, ("C02A24", "E8DCC4")[k % 2], "m16_pano", True) for k in range(8)]
    n = "celular27"; L = Lug(n, (0, 0, 0)); L.caixa((0, 4.4, 0), (5.2, 9.0, .5), "2A2440", "m16_plastico", .24); L.caixa((0, 4.4, .24), (4.8, 8.5, .08), "F4F0FF", "m22_tela", .10); L.caixa((0, 7.9, .30), (4.8, 1.2, .05), "E8372E", "m22_tela", .03); L.escreve("URGENTE", (0, 7.9, .36), .84, "FFFFFF"); L.caixa((0, 5.2, .30), (4.3, 3.6, .05), "6CC84C", "m22_tela", .06)
    L.escreve("20 MILHÕES", (0, 2.65, .32), .84, "E8372E"); L.escreve("CLUBE QUER O CRAQUE", (0, 1.75, .32), .40, "2A2440"); [L.caixa((-.3 * (i % 2), 1.15 - .30 * i, .30), (3.8 - .6 * (i % 2), .13, .03), "C8C0D8", "m22_tela", .02) for i in range(3)]
    n = "contrato27"; L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (.62, .84, .02), "FFFFFF", "m18_papel", .01); L.escreve("CONTRATO", (0, .33, .015), .105, "2A2440", None, .004); L.escreve("50%", (0, .02, .015), .30, "E8372E", None, .006); L.escreve("PRA MIM", (0, -.18, .015), .10, "2A2440", None, .004); [L.caixa((0, -.28 - .045 * i, .012), (.46, .014, .004), "B8B0C8", "m18_papel", .002) for i in range(3)]
    n = "calc27"; L = Lug(n, (0, 0, 0)); L.caixa((0, .16, 0), (2.9, .32, 4.0), "3F4A6A", "m16_plastico", .12); L.caixa((0, .34, -1.45), (2.5, .06, .75), "B8E0A8", "m22_tela", .03); L.escreve("20000000", (0, .385, -1.45), .50, "1E3A24", giro(-pi / 2, "x"), .01); [(L.caixa((-1.0 + .667 * i, .36, -.65 + .62 * j), (.56, .14, .50), ("F4F0E4", "F4F0E4", "F4F0E4", "F28A1E")[i], "m16_plastico", .05), L.escreve(("789+", "456-", "123x", "0.%=")[j][i], (-1.0 + .667 * i, .44, -.65 + .62 * j), .34, "2A2440", giro(-pi / 2, "x"), .01)) for i in range(4) for j in range(4)]
    n = "bandeira27"; L = Lug(n, (0, 0, 0)); L.tubo([(0, 0, 0), (0, 1.5, 0)], .03, BR, "m16_plastico", 7); _tela(n, lambda u, v: (.9 * u, .85 + .6 * v, .06 * math.sin(u * 7)), lambda u, v: AM if (v > .5) else VD, 12, 3)
    n = "apito27"; L = Lug(n, (0, 0, 0)); L.torno([(.05, -.03), (.055, 0), (.05, .03)], (0, 0, 0), "E8372E", "m16_plastico", 16, giro(pi / 2, "z")); L.caixa((0, .028, .06), (.045, .035, .10), "E8372E", "m16_plastico", .01)
    n = "corda27"; tubo(n, [(0, .5 - i * .1, .02 * math.sin(i * 1.3)) for i in range(60)], .045, "D8B070", "m16_pano", 8); [torno(n, [(.10, 0), (.10, .10)], (0, .3 - .7 * i, 0), "C89A58", "m16_pano", 10) for i in range(8)]
    tufos27("tufo27", 46, (-.35, .35), (-.25, .25), 1.0); n = "gota27"; bola(n, (0, 0, 0), .062, "BDEBFF", "m16_ceramica", 10, (.7, 1.5, .7)); n = "bilhete27"; caixa(n, (0, 0, 0), (.09, .012, .13), "FFF8EA", "m18_papel", .003); n = "anc27"; torno(n, [(1, 0), (.96, .012), (.01, .014)], (0, 0, 0), "2A2440", "m16_plastico", 12)
if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); globals()[q](); [k.append("S_27_" + q) for k in MAPA["letreiros"] if len(k) == 7]; exporta(q + "27"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + f"/{q}27_mapa.json", "w"))
