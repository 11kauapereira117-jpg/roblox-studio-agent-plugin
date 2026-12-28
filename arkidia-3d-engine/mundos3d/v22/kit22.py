"""Mundo dos cachorros. blender -b --factory-startup --python-exit-code 1 -P kit22.py -- PASTA QUAL ; QUAL = adocao lar bairro parque canil arena soltas
Cada um vira QUAL22.glb + QUAL22_mapa.json. Portas, balcoes e bancos na altura de cachorro; casas em forma de casinha; osso e patinha em todo canto."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v20"]
import kit20 as K20
from kit20 import *
MAPA = K20.MAPA; R = np.random.default_rng(22)
CORES = ("F2A93B", "4FB3BF", "E8694A", "8CC152", "B08AD8", "F2C14E", "5E9FE0", "F08FA8")


def osso(L, c, comp, r, cor="FFF3DC", mat="m18_biscoito", g=None):
    """Osso deitado em x (biscoito, puxador, placa, luminaria)."""
    q = lambda p: tuple(A(c, float) + (g @ A(p, float) if g is not None else A(p, float))); L.tubo([q((-comp / 2, 0, 0)), q((0, 0, 0)), q((comp / 2, 0, 0))], [r, r * .86, r], cor, mat, 12)
    for s in (1, -1): [L.bola(q((s * comp / 2, t * r * .92, 0)), r * 1.16, cor, mat, 12) for t in (1, -1)]
def pata(L, c, r, cor, mat="m16_plastico", deitada=False, ang=0.0):
    """Patinha em relevo (parede ou chao)."""
    for x, y, e in ((0, -.18, .62), (-.72, .42, .30), (-.26, .86, .32), (.26, .86, .32), (.72, .42, .30)):
        x, y = x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang); L.bola((c[0] + x * r, c[1] + (0 if deitada else y * r), c[2] - (y * r if deitada else 0)), e * r, cor, mat, 12, (1, .12, 1) if deitada else (1, 1, .14))
def coleira(L, c, r, cor, g=None):
    a = np.linspace(0, 2 * pi, 25); P = [A(c, float) + ((g if g is not None else np.eye(3)) @ A([r * math.cos(q), r * math.sin(q), 0])) for q in a]; L.tubo(P, r * .15, cor, "m16_borracha", 8); L.bola(tuple(P[18] + A([0, -r * .30, .01])), r * .22, "F2C84A", "m16_metal", 10, (1, 1, .3))
def arvore(L, x, z, e=1.0, cor=("5FAE4A", "7CC45A", "4C9640"), tronco="8A5A36", sem=0):
    r = np.random.default_rng(sem); L.tubo([(x, 0, z), (x + .06 * e, .9 * e, z), (x - .04 * e, 1.9 * e, z)], [.26 * e, .17 * e, .15 * e], tronco, "m16_madeira", 12); [L.tubo([(x, 1.3 * e, z), (x + .62 * e * math.cos(a), 2.05 * e, z + .62 * e * math.sin(a))], [.11 * e, .06 * e], tronco, "m16_madeira", 7) for a in (.4, 2.5, 4.4)]
    for i in range(16): a = i * 2.4; q = math.sqrt((i + .5) / 16); L.bola((x + 1.0 * e * q * math.cos(a), (2.35 + .95 * math.sqrt(1 - .9 * q * q)) * e, z + 1.0 * e * q * math.sin(a)), (.50 + .14 * r.random()) * e, cor[i % 3], "m22_folhas", 11)
def moita(L, x, z, e=.5, cor=("5FAE4A", "7CC45A", "4C9640")): [L.bola((x + q * e, .26 * e + .1 * (i % 2) * e, z + .2 * e * (i % 2)), .48 * e, cor[i % 3], "m22_folhas", 10) for i, q in enumerate((-.7, -.2, .3, .75))]
def flores(L, n, ax, az, livre=None, sem=5):
    r = np.random.default_rng(sem)
    for i in range(n):
        x, z = r.uniform(*ax), r.uniform(*az)
        if livre and livre(x, z): continue
        h = r.uniform(.12, .24); L.tubo([(x, 0, z), (x + .02, h, z)], .012, "4C9640", "m16_folha", 5); c = CORES[i % 8]; [L.bola((x + .045 * math.cos(a), h, z + .045 * math.sin(a)), .035, c, "m16_pano", 6) for a in np.arange(5) * 1.2566]; L.bola((x, h + .02, z), .03, "FFE27A", "m16_pano", 6)
def tufos(L, n, ax, az, livre=None, sem=9, cor=("6DB04A", "86C45A", "559A3C")):
    r = np.random.default_rng(sem)
    for i in range(n):
        x, z = r.uniform(*ax), r.uniform(*az)
        if livre and livre(x, z): continue
        for k in range(4): a = k * 1.6 + i; h = r.uniform(.10, .22); L.tubo([(x, 0, z), (x + .05 * math.cos(a), h * .7, z + .05 * math.sin(a)), (x + .12 * math.cos(a), h, z + .12 * math.sin(a))], [.018, .013, .003], cor[(i + k) % 3], "m16_folha", 4)
def poste22(L, x, z):
    L.torno([(.20, 0), (.20, .10), (.09, .20), (.07, 2.7), (.10, 2.76), (.01, 2.8)], (x, 0, z), "3E5A78", "m16_metal", 14); osso(L, (x, 2.95, z), .62, .13, "FFE9A8", "m16_luz")
def hidrante(L, x, z, e=1.0): L.torno([(.20, 0), (.20, .07), (.14, .09), (.14, .50), (.18, .52), (.18, .57), (.13, .62), (.07, .70), (.01, .72)], (x, 0, z), "E2453A", "m16_plastico", 18); [L.torno([(.06, 0), (.06, .10), (.01, .11)], (x + s * .13, .38, z), "F2C84A", "m16_metal", 10, giro(-s * pi / 2, "z")) for s in (1, -1)]
def banco22(L, x, z, cor="E8694A", larg=1.6):
    for i in range(3): L.caixa((x, .30, z - .16 + i * .17), (larg, .06, .14), cor, "m16_madeira", .025)
    for i in range(2): L.caixa((x, .52 + i * .17, z - .28 - i * .03), (larg, .13, .06), cor, "m16_madeira", .025)
    for s in (1, -1): L.caixa((x + s * larg * .42, .15, z), (.10, .30, .46), "4A5670", "m16_metal", .03); L.caixa((x + s * larg * .42, .45, z - .25), (.08, .55, .06), "4A5670", "m16_metal", .02)
def casinha(L, w, h, d, cor, telha, porta="7A4A2E", nome=None, loja=None, sotao=True, cx="FFF1DC"):
    """Casa em forma de casinha de cachorro: telhado de duas aguas, porta em arco com nome no alto."""
    zf = d / 2; L.caixa((0, h / 2, 0), (w, h, d), cor, "m22_reboco", .06); L.caixa((0, .16, 0), (w + .12, .32, d + .12), mistura_(cor, "5A4A40", .45), "m16_pedra", .05); H = w * .50
    for s in (1, -1):                                                       # telhado: fileiras de telha arredondada
        for k in range(6): u = (k + .5) / 6; c = telha if k % 2 else mistura_(telha, "FFFFFF", .14); L.caixa((s * (w / 2 + .28) * (1 - u), h + H * u * 1.02 + .02, 0), (w * .125, .13, d + .55), c, "m16_plastico", .05, giro(-s * math.atan2(H, w / 2), "z"))
    V = [(-w / 2, h, 0), (w / 2, h, 0), (0, h + H * .96, 0)]
    for z, o in ((zf - .02, 1), (-zf + .02, -1)): poe(L.ob, "m22_reboco", [roda((x, y, z), L.em, L.ang) for x, y, _ in V], [(0, 1, 2)[::o]], hexa(cor))
    L.caixa((0, h + H + .06, 0), (.24, .16, d + .62), mistura_(telha, "FFFFFF", .25), "m16_plastico", .06)
    for s in (1, -1): L.tubo([(s * (w / 2 + .26), h - .10, zf + .26), (0, h + H + .02, zf + .26)], .075, cx, "m16_madeira", 8)
    L.caixa((0, h - .02, zf + .05), (w + .1, .14, .12), cx, "m16_madeira", .03)
    if sotao: L.torno([(.34, 0), (.34, .08), (.26, .09), (.26, .05)], (0, h + H * .34, zf), cx, "m16_madeira", 22, giro(pi / 2, "x")); L.torno([(.27, 0), (.27, .06), (.01, .065)], (0, h + H * .34, zf), "FFD98A", "m16_janela", 22, giro(pi / 2, "x"))
    if not loja:
        pw = min(.62, w * .24); a = np.linspace(0, pi, 13); P = [(-pw, 0), *[(-pw * math.cos(q), 1.0 + pw * math.sin(q)) for q in a], (pw, 0)]; n = len(P); poe(L.ob, "m16_madeira", [roda((x, y + .05, zf + .055), L.em, L.ang) for x, y in P], [tuple(range(n))[::-1]], hexa(porta)); L.tubo([(x, y + .05, zf + .07) for x, y in P], .075, cx, "m16_madeira", 8); poe(L.ob, "m16_borracha", [roda((x * .52, .22 + y * .42, zf + .065), L.em, L.ang) for x, y in P], [tuple(range(n))[::-1]], hexa("2E2430")); L.tubo([(x * .52, .22 + y * .42, zf + .07) for x, y in P], .03, "E8C25A", "m16_metal", 6)
        for s in (1, -1): janela(L, s * w * .34, 1.45, zf, .62, .72, 0, True, cx); L.caixa((s * w * .34, .92, zf + .16), (.86, .20, .26), porta, "m16_madeira", .04); [L.bola((s * w * .34 + (i - 2) * .16, 1.07, zf + .17), .10, (CORES[(i * 3) % 8], "5FAE4A")[i % 2], "m22_folhas", 8) for i in range(5)]
        osso(L, (0, 2.02, zf + .10), 1.0, .14, "FFF3DC", "m16_madeira"); nome and L.letreiro(nome, (0, 1.99, zf + .27), .0030, "7A4A2E")
        for i in range(3): L.caixa((0, .05, zf + .2 + i * .02), (pw * 2.4, .08 + .0 * i, .5), "D8C4A4", "m16_pedra", .03)
    else:
        L.caixa((-w * .16, 1.02, zf + .02), (w * .58, 1.30, .10), "FFE2A0", "m16_janela", .02); L.caixa((-w * .16, .36, zf + .08), (w * .62, .18, .24), cx, "m16_madeira", .04); [L.caixa((-w * .16 + s * w * .30, 1.02, zf + .08), (.09, 1.42, .12), cx, "m16_madeira", .03) for s in (1, 0, -1)]
        L.caixa((w * .31, .78, zf + .03), (.86, 1.50, .10), porta, "m16_madeira", .05); L.caixa((w * .31, .50, zf + .09), (.52, .62, .04), "2E2430", "m16_borracha", .02); L.caixa((w * .31, 1.20, zf + .09), (.54, .42, .04), "FFE2A0", "m16_janela", .02); toldo(L, 0, 2.12, zf + .05, w * .98, loja[1], .85, 9)
        L.caixa((0, 2.62, zf + .16), (w * .94, .56, .16), loja[2], "m16_madeira", .07); L.letreiro(loja[0], (0, 2.60, zf + .27), min(.0062, .0100 * w / max(8, len(loja[0]))), "FFF8E4"); osso(L, (0, 3.02, zf + .2), .8, .11, "FFF3DC", "m16_madeira")
        interior(L, w, zf, loja[3])
def mistura_(a, b, k): a, b = hexa(a), hexa(b); return "%02X%02X%02X" % tuple(int(255 * (x * (1 - k) + y * k)) for x, y in zip(a, b))
def pacote(L, x, y, z, e, cor, tarja="FFF1D0", ang=0): g = giro(ang); q = lambda a, b, c: tuple(A([x, y, z]) + g @ A([a, b, c]) * e); L.caixa(q(0, .36, 0), (.50 * e, .72 * e, .24 * e), cor, "m18_papel", .06 * e, g); L.caixa(q(0, .38, .122), (.42 * e, .30 * e, .02 * e), tarja, "m18_papel", .02 * e, g); L.caixa(q(0, .74, 0), (.50 * e, .06 * e, .08 * e), mistura_(cor, "FFFFFF", .3), "m18_papel", .02 * e, g); L.bola(q(0, .60, .11), .07 * e, "F0BE93", "m16_plastico", 10, (1, 1, .4)); osso(L, q(0, .16, .13), .20 * e, .035 * e, "E8A85A")
def tigela(L, x, y, z, r, cor, cheia=True): L.torno([(r * 1.1, 0), (r * 1.15, .03), (r * .92, r * .52), (r * .82, r * .52), (r * .74, r * .22), (.01, r * .2)], (x, y, z), cor, "m16_ceramica", 24); cheia and [L.bola((x + r * .62 * math.sqrt(i / 14) * math.cos(i * 2.4), y + r * .42 + .02 * (i % 3), z + r * .62 * math.sqrt(i / 14) * math.sin(i * 2.4)), r * .16, ("C8813E", "A9622E", "E0A050")[i % 3], "m18_biscoito", 7) for i in range(14)]
def bolota(L, x, y, z, r, cor="D6E84A"): L.bola((x, y + r, z), r, cor, "m16_pano", 14); a = np.linspace(0, 2 * pi, 25); L.tubo([(x + r * 1.0 * math.cos(q), y + r + r * .42 * math.sin(2 * q), z + r * 1.0 * math.sin(q) * .92) for q in a], r * .07, "FFFFFF", "m16_pano", 5)
def parede(L, x0, z0, x1, z1, H, cor, rod="FFF1DC", faixa=None):
    """Parede com lambri baixo e rodape. Anda de (x0,z0) a (x1,z1); o lado de dentro fica a esquerda de quem anda... a caixa serve dos dois lados."""
    c = ((x0 + x1) / 2, (z0 + z1) / 2); n = math.hypot(x1 - x0, z1 - z0); a = -math.atan2(z1 - z0, x1 - x0); g = giro(a); L.caixa((c[0], H / 2, c[1]), (n, H, .16), cor, "m22_reboco", .02, g)
    for y, t, p, k in ((.12, .24, .24, rod), (1.02, .09, .25, rod), (H - .08, .18, .30, rod)): L.caixa((c[0], y, c[1]), (n, t, p), k, "m16_madeira", .03, g)
    m = max(1, round(n / .62))
    for i in range(m): u = (i + .5) / m; L.caixa((x0 + (x1 - x0) * u, .56, z0 + (z1 - z0) * u), (n / m * .92, .78, .21), faixa or mistura_(cor, "FFFFFF", .28), "m16_madeira", .03, g)
def quadro(L, x, y, z, w, h, cor, dentro="F7E6C4", ang=0): g = giro(ang); L.caixa((x, y, z), (w + .16, h + .16, .08), cor, "m16_madeira", .04, g); L.caixa(tuple(A([x, y, z]) + g @ A([0, 0, .035])), (w, h, .05), dentro, "m18_papel", .01, g)
def ladrilho(ob, x0, x1, z0, z1, c1, c2, passo=.8, mat="m22_piso"):
    nx, nz = round((x1 - x0) / passo), round((z1 - z0) / passo)
    for i in range(nx):
        for j in range(nz): caixa(ob, (x0 + (i + .5) * passo, .02, z0 + (j + .5) * passo), (passo * .985, .08, passo * .985), (c1, c2)[(i + j) % 2], mat, .015)


def adocao():
    """Centro de adocao: cercados com humanos ao fundo, balcao com degrau para pata, parede de coleiras."""
    S = "S_22_adocao"; L = Lugar(S, (0, 0, 0)); W, D, H = 7.2, 5.2, 4.6; ladrilho(S, -W, W, -D, 6.0, "E6C890", "7CC0B6"); [pata(L, (x, .065, z), .17, "5FA8A0", "m16_plastico", True, a) for x, z, a in ((-.6, 1.1, .3), (.4, 2.0, -.2), (1.4, .7, .5), (-1.8, 2.4, -.4), (2.6, 2.2, .2), (3.6, 3.4, .8), (-3.4, 3.6, -.6), (.2, 3.8, .1))]
    parede(L, -W, -D, W, -D, H, "58B7AE"); parede(L, -W, 6, -W, -D, H, "F0A860"); parede(L, W, -D, W, 6, H, "F0A860"); grade("S_22_tetoadocao", lambda u, v: (-W + 2 * W * u, H, -D + 11.2 * v), 4, 4, "FFF1DC", "m18_papel", False); [caixa("S_22_tetoadocao", (0, H - .1, z), (2 * W, .2, .2), "C98A4A", "m16_madeira", .03) for z in np.arange(-D + 1, 6, 1.5)]
    L.caixa((0, 3.72, -D + .20), (6.6, .92, .16), "E2553F", "m16_madeira", .10); letra("ADOTE UM HUMANO", 0, 3.70, -D + .33, 0, .0098, "FFF8E4"); [osso(L, (s * 3.9, 3.72, -D + .25), .8, .16, "FFF3DC", "m16_madeira") for s in (1, -1)]; [pata(L, (s * 5.6, 3.3, -D + .12), .42, "FFF1DC") for s in (1, -1)]
    # cercados: 4 baias com almofada, tigela, bolinha e numero
    for i in range(4):
        x = -4.65 + i * 3.1; c = CORES[i * 2]; L.caixa((x, .05, -D + 1.35), (2.9, .10, 2.3), mistura_(c, "FFFFFF", .55), "m16_pano", .04); L.torno([(.80, 0), (.90, .08), (.88, .24), (.70, .28), (.55, .16), (.01, .15)], (x, .08, -D + 1.0), c, "m16_pano", 28, None, oval=(1.15, .75))
        for s in (1, -1): L.caixa((x + s * 1.5, .50, -D + 1.35), (.10, .92, 2.4), "FFF1DC", "m16_madeira", .03); L.caixa((x + s * 1.5, .55, -D + 2.55), (.20, 1.10, .20), "C98A4A", "m16_madeira", .05); osso(L, (x + s * 1.5, 1.18, -D + 2.55), .26, .08, "FFF3DC", "m16_madeira")
        for k in range(9): (k not in (3, 4, 5) or i in (0, 3)) and L.caixa((x - 1.28 + k * .32, .44, -D + 2.55), (.07, .72, .06), "FFF1DC", "m16_madeira", .02)
        L.caixa((x, 2.35, -D + .12), (1.05, .62, .08), "FFF8E4", "m18_papel", .03); letra(("CARENTE", "COME POUCO", "NÃO MORDE", "SOLTA PELO")[i], x, 2.47, -D + .19, 0, .0029, "C8443A"); letra(("R$ 3 OSSOS", "R$ 9 OSSOS", "R$ 1 OSSO", "GRÁTIS")[i], x, 2.20, -D + .19, 0, .0033, "3A6A8A"); tigela(L, x + .95, .08, -D + 1.9, .17, CORES[(i * 2 + 3) % 8]); bolota(L, x - .95, .10, -D + 1.95, .11)
        janela(L, x, 1.62, -D + .09, .0001 + .8, .62, 0, True, "FFF1DC") if False else None
    # balcao de adocao a direita: frente baixa, degrau acolchoado, sineta e fichas
    B = Lugar(S, (4.7, 0, 1.2), -.55); B.caixa((0, .52, 0), (2.7, 1.04, .72), "C9743A", "m16_madeira", .08); B.caixa((0, 1.08, 0), (2.95, .11, .92), "FFF1DC", "m16_pedra", .04); [B.caixa((-1.0 + i * .66, .54, .37), (.56, .72, .05), "E0935A", "m16_madeira", .03) for i in range(4)]; pata(B, (0, .54, .41), .24, "FFF1DC"); B.caixa((0, .17, -.85), (2.4, .34, .8), "7F9AD8", "m16_pano", .10)
    B.torno([(.10, 0), (.10, .02), (.08, .07), (.01, .09)], (-.95, 1.14, .15), "F2C84A", "m16_metal", 14); [B.caixa((.55, 1.15 + i * .022, 0), (.36, .02, .46), ("FFFFFF", "F7E6C4")[i % 2], "m18_papel", .004, giro(.1 * math.sin(i * 3))) for i in range(6)]; tigela(B, 1.05, 1.13, .1, .15, "E2553F"); [osso(B, (.1 + .1 * i, 1.17 + .04 * (i % 2), .18), .16, .028, "E8A85A") for i in range(3)]; B.caixa((0, 2.75, -.1), (2.2, .50, .10), "3E7FC1", "m16_madeira", .05); B.letreiro("RECEPÇÃO", (0, 2.73, -.03), .0056, "FFF8E4"); [B.tubo([(s * .9, 2.98, -.1), (s * .9, 4.5, -.1)], .02, "4A5670", "m16_metal", 6) for s in (1, -1)]
    # parede de coleiras a esquerda e prateleiras
    E = Lugar(S, (-W + .16, 0, .4), pi / 2); E.caixa((0, 2.25, .02), (3.6, 1.7, .06), "C98A4A", "m16_madeira", .04); E.letreiro("COLEIRAS", (0, 3.28, .08), .0062, "FFF8E4"); [(coleira(E, (-1.45 + i * .58, 2.72 - j * .56, .12), .20, CORES[(i + j * 3) % 8]), E.tubo([(-1.45 + i * .58, 2.94 - j * .56, .05), (-1.45 + i * .58, 2.96 - j * .56, .18)], .015, "E8C25A", "m16_metal", 5)) for i in range(6) for j in range(3)]
    for z, y in ((3.0, 1.35), (3.0, 2.1), (3.0, 2.85)): E.caixa((-z, y, .22), (1.9, .08, .46), "8E5A34", "m16_madeira", .03); [pacote(E, -z - .66 + i * .44, y + .04, .22, .72, CORES[(i * 2 + int(y * 3)) % 8]) for i in range(4)]
    for i in range(4): vaso(L, *((-6.5, -2.2), (6.5, -2.4), (6.6, 4.6), (-6.4, 5.3))[i], CORES[i * 2 + 1], 1.2)
    # caixas de transporte empilhadas (area de resgate) e carrinho
    for x, y, z, c in ((6.35, 0, -.9 - .6, "5E9FE0"), (6.35, .78, -1.5, "F2A93B"), (5.4, 0, -2.0, "8CC152")): L.caixa((x, y + .40, z), (.95, .74, .80), c, "m16_plastico", .12); L.caixa((x, y + .40, z + .405), (.66, .50, .03), "2E2A3A", "m16_borracha", .05); [L.tubo([(x - .27 + k * .135, y + .16, z + .43), (x - .27 + k * .135, y + .64, z + .43)], .016, "D8DEE6", "m16_metal", 5) for k in range(5)]
    [L.tubo([(x, H, z), (x, 3.55, z)], .015, "4A5670", "m16_metal", 5) or osso(L, (x, 3.45, z), .52, .11, "FFE9A8", "m16_luz") for x, z in ((-2.4, .8), (2.2, 1.2), (0, -2.4))]; [lamp(x, 3.1, z, "FFD28A", 5.0, 1.1) for x, z in ((-3, -2.5), (3, -2.5), (0, 1.5))]
    pocos(S, 26, (-5.5, 5.5), (0, 5.6), ("E8A85A", "C98148", "D6E84A", "E2553F"), tam=.045)


def lar():
    """Casa do chihuahua: tudo na altura dele; caminha de humano minuscula, sofa baixo, retrato de general, potes de petisco."""
    S = "S_22_lar"; L = Lugar(S, (0, 0, 0)); W, D, H = 5.4, 4.0, 4.4
    for i, z in enumerate(np.arange(-D + .2, 5.6, .40)): [caixa(S, (-W + .9 + 1.8 * j + .7 * (i % 2) - .35, .02, z), (1.77, .08, .385), ("B8743C", "A8652F", "C68448")[(i * 2 + j) % 3], "m22_piso", .015) for j in range(7)]
    parede(L, -W, -D, W, -D, H, "E8896A", faixa="FFE3B8"); parede(L, -W, 5.6, -W, -D, H, "E07A60", faixa="FFE3B8"); parede(L, W, -D, W, 5.6, H, "E07A60", faixa="FFE3B8"); [pata(L, (-4.6 + i * 1.03, 1.55 + .62 * (i % 2) + 1.1 * (i % 3), -D + .09), .11, "F6B08E") for i in range(10)]; grade("S_22_tetolar", lambda u, v: (-W + 2 * W * u, H, -D + 9.6 * v), 4, 4, "FFF1DC", "m18_papel", False)
    L.torno([(1.9, 0), (1.92, .02), (1.9, .035), (.01, .036)], (0, .05, 1.4), "4F9FB0", "m16_pano", 40); L.torno([(1.5, 0), (1.5, .045), (.01, .046)], (0, .05, 1.4), "E6BE80", "m16_pano", 40); pata(L, (0, .10, 1.4), .62, "E8694A", "m16_pano", True)
    # sofa baixo de osso
    B = Lugar(S, (-2.9, .06, -2.3), .35); B.caixa((0, .22, 0), (2.5, .32, 1.05), "3F8FA8", "m16_pano", .12); [B.caixa((s * .58, .43, .06), (1.12, .20, .92), "5FB3C4", "m16_pano", .09) for s in (1, -1)]; B.caixa((0, .72, -.46), (2.5, .85, .30), "3F8FA8", "m16_pano", .14); [B.caixa((s * 1.28, .48, 0), (.30, .60, 1.08), "3F8FA8", "m16_pano", .14) for s in (1, -1)]; osso(B, (-.55, .72, -.18), .52, .13, "F2C14E", "m16_pano", giro(.5, "z")); osso(B, (.70, .70, -.2), .46, .12, "E8694A", "m16_pano", giro(-.4, "z")); [B.torno([(.07, 0), (.05, .1)], (s * 1.1, -.04, .4), "7A4A2E", "m16_madeira", 10) for s in (1, -1)]
    # caminha do humano: almofadinha ridicula com placa
    C = Lugar(S, (3.35, .06, -2.3), -.3); C.torno([(.52, 0), (.62, .07), (.60, .24), (.46, .28), (.36, .15), (.01, .13)], (0, 0, 0), "8E7AB8", "m16_pano", 28, None, oval=(1.2, .85)); C.torno([(.37, .14), (.30, .19), (.01, .20)], (0, 0, 0), "F6E2B8", "m16_pano", 24, None, oval=(1.2, .85)); C.caixa((0, .95, -.95), (1.2, .46, .07), "FFF3DC", "m16_madeira", .05); C.letreiro("CAMA DO HUMANO", (0, .94, -.90), .0030, "7A4A2E"); tigela(C, -.95, 0, .45, .19, "5E9FE0"); tigela(C, -.95, 0, .95, .19, "E2553F", False); C.letreiro("BETO", (-.95, .06, .67), .0018, "FFFFFF")
    # retrato do dono: general
    x, y = -2.85, 2.55; quadro(L, x, y, -D + .16, 1.35, 1.55, "E8B23E", "4A6A5A"); q = Lugar(S, (x, y, -D + .24)); q.bola((0, -.52, 0), .42, "2F4A8A", "m16_pano", 18, (1.1, .75, .14)); [q.bola((s * .34, -.36, .04), .13, "F2C84A", "m16_metal", 10, (1.2, .5, .4)) for s in (1, -1)]; q.bola((0, .05, .03), .30, "D9964F", "m16_pano", 20, (1, .95, .22)); [q.torno([(.15, 0), (.12, .16), (.01, .40)], (s * .24, .18, .02), "D9964F", "m16_pano", 10, giro(-s * .55, "z"), oval=(1, .2)) for s in (1, -1)]; [q.bola((s * .13, .08, .08), .085, "FFFFFF", "m16_ceramica", 12, (1, 1, .4)) for s in (1, -1)]; [q.bola((s * .125, .07, .105), .055, "2A1A14", "m16_borracha", 10, (1, 1, .4)) for s in (1, -1)]; [q.caixa((s * .13, .185, .11), (.17, .035, .03), "5A3A20", "m16_madeira", .01, giro(-s * -.35, "z")) for s in (1, -1)]; q.bola((0, -.09, .08), .11, "F7E3C4", "m16_pano", 12, (1, .8, .5)); q.bola((0, -.04, .14), .04, "2B2024", "m16_borracha", 8); q.caixa((0, .37, .08), (.70, .16, .07), "2F4A8A", "m16_pano", .06); q.caixa((0, .43, .06), (.36, .20, .06), "2F4A8A", "m16_pano", .06); q.bola((0, .38, .13), .06, "F2C84A", "m16_metal", 10, (1, 1, .4)); L.caixa((x, 1.55, -D + .2), (.95, .20, .04), "E8B23E", "m16_metal", .02); letra("O CHEFE", x, 1.545, -D + .24, 0, .0026, "5A3A20")
    # janela, tv baixa, estante de petiscos, trofeus
    janela(L, .35, 2.55, -D + .09, 1.5, 1.35, 0, False, "FFF1DC"); L.caixa((.35, 2.55, -D + .172), (1.45, 1.30, .02), "9FD8F6", "m22_tela", .01); [L.bola((-.05 + i * .28, 2.0 + .05 * (i % 2), -D + .19), .20, ("5FAE4A", "7CC45A")[i % 2], "m22_folhas", 10, (1, .8, .15)) for i in range(4)]
    for s in (1, -1): V = [(.35 + s * (1.32 - .5 * k + .04 * math.sin(k * 14)), y_, -D + .30 + .05 * math.sin(k * 25)) for k in np.linspace(0, 1, 14) for y_ in (1.35, 3.62)]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(13)]; poe(S, "m18_pano2", V, F, hexa("F2C14E"), True)
    L.tubo([(-1.2, 3.66, -D + .3), (1.9, 3.66, -D + .3)], .04, "8E5A34", "m16_madeira", 8); [L.bola((q_, 3.66, -D + .3), .08, "8E5A34", "m16_madeira", 10) for q_ in (-1.2, 1.9)]
    T = Lugar(S, (4.45, .06, .7), -1.35); T.caixa((0, .20, 0), (1.9, .40, .60), "8E5A34", "m16_madeira", .05); T.caixa((0, .98, 0), (1.75, 1.05, .16), "2A2E3E", "m16_plastico", .06); T.caixa((0, .99, .07), (1.58, .88, .04), "7FC8F0", "m22_tela", .02); T.tubo([(-.1, 1.5, 0), (-.45, 1.95, 0)], .012, "B8C0C8", "m16_metal", 5); T.tubo([(.1, 1.5, 0), (.4, 2.0, 0)], .012, "B8C0C8", "m16_metal", 5); T.bola((-.2, .95, .09), .22, "F0BE93", "m16_plastico", 14, (1, 1.1, .1)); pacote(T, .42, .62, .10, .8, "E2553F")
    E = Lugar(S, (1.95 + 1.0, 0, -D + .32)); [E.caixa((.5, y_, 0), (1.8, .08, .44), "8E5A34", "m16_madeira", .03) for y_ in (1.75, 2.45, 3.15)]; [pacote(E, -.16 + i * .44, 1.79, 0, .78, CORES[(i * 3 + 1) % 8]) for i in range(4)]; [pote(E, -.15 + i * .42, 2.49, 0, .15, .40, ("E0A050", "C8813E", "F2C14E")[i % 3], CORES[i]) for i in range(4)]; letra("PETISCOS DE HUMANO", 3.45, 3.52, -D + .14, 0, .0031, "FFF8E4")
    for i in range(3): x = 2.85 + i * .55; E.torno([(.10, 0), (.10, .05), (.03, .09), (.03, .18), (.12, .30), (.13, .42), (.10, .42), (.09, .30), (.01, .22)], (x - 2.95, 3.19, 0), "F2C84A", "m16_metal", 14)
    # escadinha, brinquedos, luminaria
    for i in range(3): L.caixa((-1.25 + .0, .12 + .0, -1.35 + 0), (.01, .01, .01), "FFFFFF", "m16_madeira", .002)
    bolota(L, 1.7, .06, .35, .13); bolota(L, -1.6, .06, 2.5, .11, "F08FA8"); osso(L, (1.0, .16, 2.55), .42, .075, "FFF3DC", "m16_plastico", giro(.6)); L.torno([(.24, 0), (.24, .04), (.05, .08), (.04, 1.5)], (-4.6, .06, -2.9), "E8C25A", "m16_metal", 14); L.torno([(.40, 1.45), (.24, 1.98), (.20, 1.98), (.36, 1.45)], (-4.6, .06, -2.9), "FFE2A0", "m16_luz", 20, tampa=False); vaso(L, 4.75, -3.3, "5FB3C4", 1.4); vaso(L, -4.7, 2.2, "E8694A", 1.3)
    L.caixa((-W + .3, 1.12, .6), (.10, 1.75, 1.15), "8E5A34", "m16_madeira", .05); L.caixa((-W + .36, .52, .6), (.05, .75, .60), "2E2430", "m16_borracha", .03); osso(L, (-W + .38, 1.55, .6), .5, .09, "FFF3DC", "m16_madeira", giro(pi / 2)); K_ = Lugar(S, (-W + .12, 0, 2.2 - 3.6), pi / 2); quadro(K_, 0, 2.5, .08, .9, .7, "FFF1DC", "BFE0F0"); osso(K_, (0, 2.5, .15), .5, .09, "E8A85A"); quadro(L, W - .14, 2.6, -1.9, .8, 1.0, "3F8FA8", "FBE0C0", -pi / 2)
    lamp(-4.4, 1.9, -2.2, "FFC070", 4.4, 1.6); lamp(3.3, 2.4, -2.4, "FFD28A", 4.0, .8); lamp(3.6, 1.0, 1.2, "8FD0FF", 2.6, .7); pocos(S, 14, (-3.5, 3.5), (.4, 4.8), ("E8A85A", "C98148"), tam=.04)


def interior(L, w, zf, tipo):
    for i in range(5): x = -w * .16 - w * .24 + i * w * .12; tipo(L, x, zf, i)
def bairro():
    """Rua das casinhas: calcada z 0..3, asfalto 3..8, casas em z -2.4, quarteirao do outro lado em z 12 (para a camera virada)."""
    S = "S_22_bairro"; L = Lugar(S, (0, 0, 0)); chao(S, 40, -40, 3.1, 8.6, "6E7480", "m22_asfalto", .0, 20); chao(S, 40, -40, -9, .1, "7CBB54", "m22_grama", .02, 24); chao(S, 40, -40, 11.6, 24, "7CBB54", "m22_grama", .02, 24)
    for i in range(50):
        for z0, k in ((.15, 3), (8.7, 3)): [caixa(S, (-25 + i + .5, .02, z0 + .5 + j * .97), (.97, .09, .94), ("D2B88C", "C4A678", "DCC59C")[(i * 2 + j) % 3], "m22_piso", .02) for j in range(k)]
        caixa(S, (-25 + i + .5, .035, 3.12), (.98, .13, .20), "DCC8A2", "m16_pedra", .04); caixa(S, (-25 + i + .5, .035, 8.56), (.98, .13, .20), "DCC8A2", "m16_pedra", .04)
        if i % 3 == 0 and abs(-25 + i - 6) > 2: caixa(S, (-24.5 + i, .012, 5.85), (1.4, .012, .16), "FFE9A8", "m16_plastico", .004)
    for i in range(7): caixa(S, (6.2, .014, 3.6 + i * .72), (2.3, .014, .40), "FFF8E8", "m16_plastico", .004); pata(L, (6.2, .03, 3.6 + i * .72), .10, "6E7480", "m16_plastico", True)
    def bisc(L, x, zf, i): osso(L, (x, .62 + .25 * (i % 2), zf + .16), .30, .06, "E8A85A")
    def roupa(L, x, zf, i): coleira(L, (x, 1.35 - .3 * (i % 2), zf + .14), .15, CORES[(i * 3) % 8])
    def pct(L, x, zf, i): pacote(L, x, .46, zf + .16, .62, CORES[(i * 3 + 2) % 8])
    def tosa(L, x, zf, i): L.torno([(.09, 0), (.10, .04), (.09, .28), (.04, .32), (.04, .40)], (x, .46, zf + .16), CORES[(i * 2 + 1) % 8], "m16_plastico", 12)
    N = [(-19.2, 4.0, 2.6, "8FC4E8", "3E6FC1", None, "BOLT"), (-14.6, 4.3, 3.3, "F6D08A", "C8443A", ("BISCOITARIA", ("E2553F", "FFF1DC"), "C8443A", bisc), None), (-9.9, 3.9, 2.6, "F2A0A8", "8E4A7A", None, "PIPOCA"), (-5.3, 4.2, 3.3, "9AD0B0", "2F7A6A", ("SALÃO DE HUMANOS", ("4FB3BF", "FFF1DC"), "2F7A8A", tosa), None), (-.7, 3.9, 2.6, "FFD9A0", "E8694A", None, "O CHEFE"), (3.9, 4.0, 3.3, "C8B4F0", "5A4AA0", ("COLEIRAS & CIA", ("B08AD8", "FFF1DC"), "5A4AA0", roupa), None), (8.6, 3.9, 2.6, "F6E08A", "4F9A4A", None, "THOR"), (13.2, 4.2, 3.3, "F4A878", "B0442E", ("PET SHOP DE GENTE", ("F2C14E", "FFF1DC"), "B0442E", pct), None), (17.9, 4.0, 2.6, "A8D8F0", "D8683A", None, "MEL")]
    for i, (x, w, h, c, te, loja, nome) in enumerate(N): casinha(Lugar(S, (x, .03, -2.6 - .25 * (i % 2))), w, h, 3.6, c, te, ("7A4A2E", "3E6FC1", "C8443A")[i % 3], nome, loja)
    for i, x in enumerate((-20, -14.8, -9.6, -4.2, 1.2, 6.6, 12, 17.4)): casinha(Lugar(S, (x, .03, 14.6), pi), 4.4, 2.7 + .5 * (i % 2), 3.4, CORES[(i * 3 + 1) % 8], ("C8443A", "3E6FC1", "4F9A4A", "8E4A7A")[i % 4], "7A4A2E", ("REX", "LULU", "FARO", "NINA")[i % 4])
    for i, x in enumerate((-16.9, -7.6, 1.6, 10.9, 20.2)): arvore(L, x, -4.7, 1.35 + .1 * (i % 2), sem=i)
    for x in (-19.0, -14.2, 1.6, 10.8, 19): poste22(L, x, 2.72)
    for x in (-12.3, 2.9, 9.4, 15.6): hidrante(L, x, 2.62)
    for x, c in ((-14.6, "E8694A"), (4.0, "4FB3BF"), (13.2, "8CC152")): banco22(L, x + 1.0, .75, c)
    for i, x in enumerate((-17.4, -12.2, -7.7, -3.1, 1.4, 6.2, 10.9, 15.7)): moita(L, x, .30, .55); i % 2 or (L.torno([(.05, 0), (.05, .75), (.01, .76)], (x + .75, .06, .5), "8E5A34", "m16_madeira", 8), L.caixa((x + .75, .92, .5), (.34, .26, .46), CORES[i], "m16_plastico", .10), osso(L, (x + .75, .92, .75), .18, .035))
    for x in (-12.9, 7.9): L.torno([(.24, 0), (.28, .62), (.30, .64), (.30, .70), (.01, .80)], (x, .06, 1.9), "4F9A4A", "m16_metal", 16); L.letreiro("COCÔ DE HUMANO", (x, .42, 2.22), .0015, "FFF8E4")
    L.tubo([(4.6, 0, 2.8), (4.6, 2.5, 2.8)], .05, "B8C0C8", "m16_metal", 8); L.caixa((4.6, 2.35, 2.84), (.72, .72, .06), "3E7FC1", "m16_plastico", .06); L.bola((4.6, 2.56, 2.89), .08, "FFFFFF", "m16_plastico", 8, (1, 1, .3)); L.caixa((4.6, 2.30, 2.89), (.12, .30, .03), "FFFFFF", "m16_plastico", .03); L.bola((4.76, 2.18, 2.89), .10, "FFFFFF", "m16_plastico", 10, (1.3, .7, .3)); L.tubo([(4.64, 2.36, 2.90), (4.74, 2.24, 2.90)], .01, "FFFFFF", "m16_plastico", 4)
    varal((-9.9, 4.6, -.6), (-.7, 4.6, -.6), .5, 9, S); varal((-.7, 4.6, -.6), (8.6, 4.6, -.6), .5, 9, S); flores(L, 40, (-20, 20), (-.6, .05)); pocos(S, 34, (-18, 18), (.4, 2.6), ("E8A85A", "C98148", "8CC152", "D6E84A"), tam=.04); tufos(L, 40, (-20, 20), (-.8, .02))
    ceu22()
def ceu22():
    C = "S_22_ceu"; L = Lugar(C, (0, 0, 0)); r = np.random.default_rng(6)
    for k in range(26): a = k * 2 * pi / 26; q = 44 + 6 * (k % 3); L.bola((q * math.sin(a), -3.5, q * math.cos(a)), 9 + 3 * (k % 4), ("7FBF6A", "93CC78", "6FB082")[k % 3], "m22_folhas", 18, (1.4, .72, 1))
    for k in range(12): a = k * .5236 + .2; q = 58; c = A([q * math.sin(a), 15 + 7 * r.random(), q * math.cos(a)]); [L.bola(tuple(c + A([math.cos(a) * j * 2.4, 1.1 * math.sin(j * 1.2 + 1.5), -math.sin(a) * j * 2.4])), 2.0 + 1.0 * math.sin((j + 2.5) * .6), "FFFFFF", "m16_luz" if False else "m22_tela", 14, (1.2, .8, 1)) for j in range(-2, 3)]


def parque():
    """Parque de humanos: gramado com caminho, arvores, bancos baixos, bebedouro duplo, brinquedos, lago e portal."""
    S = "S_22_parque"; L = Lugar(S, (0, 0, 0)); onda = lambda x, z: .0 if math.hypot(x, z - 1) < 9 else min(3.2, .05 * (math.hypot(x, z - 1) - 9) ** 1.45); chao(S, 34, -34, -30, 26, "7FC255", "m22_grama", .05, 46, onda)
    P = [(-13, 5.6), (-8, 4.4), (-3.5, 4.9), (1.5, 5.6), (6.5, 4.8), (13, 5.8)]; xs = np.linspace(-13, 13, 60); zs = np.interp(xs, [p[0] for p in P], [p[1] for p in P]); zs = np.convolve(np.pad(zs, 6, "edge"), np.ones(13) / 13, "valid")
    for i, (x, z) in enumerate(zip(xs, zs)): [caixa(S, (x + .1 * math.sin(i * 5 + j), .055, z + (j - 1) * .62), (.40, .06, .56), ("E8D0A0", "D8BC88", "F2E0B8")[(i + j) % 3], "m22_piso", .05, giro(.2 * math.sin(i * 3 + j))) for j in range(3)]
    livre = lambda x, z: math.hypot(x, z - 1) < 1.2 or abs(z - np.interp(x, xs, zs)) < 1.2
    for i, (x, z, e) in enumerate(((-7.4, -3.4, 1.5), (-3.2, -7.0, 1.7), (4.6, -6.2, 1.6), (8.4, -2.0, 1.45), (-11, .4, 1.6), (12, 1.6, 1.6), (0.8, -10.5, 1.9), (-9, 10.5, 1.6), (9.5, 10.0, 1.6), (-14, -8, 2.0), (14, -9, 2.0), (3.2, 13.5, 1.7))): arvore(L, x, z, e, sem=i, cor=(("5FAE4A", "7CC45A", "4C9640"), ("8CC152", "A6D468", "74A840"), ("F2A8B8", "F6C0CC", "E88CA4"))[i % 3])
    for x, z, a, c in ((-4.6, -1.7, .35, "E8694A"), (4.4, -1.9, -.35, "4FB3BF"), (-7.2, 2.4, .9, "F2C14E")): banco22(Lugar(S, (x, .06, z), a), 0, 0, c, 1.9)
    F = Lugar(S, (2.1, .06, -3.6)); F.torno([(.36, 0), (.38, .08), (.20, .14), (.18, .62), (.44, .74), (.46, .84), (.38, .84), (.32, .76), (.01, .74)], (0, 0, 0), "9AB0C8", "m16_pedra", 24); F.torno([(.36, 0), (.36, .03), (.01, .035)], (0, .77, 0), "8FD8F6", "m16_vidrop", 24); F.torno([(.32, 0), (.34, .24), (.28, .24), (.24, .16), (.01, .15)], (.85, 0, .2), "9AB0C8", "m16_pedra", 22); F.torno([(.27, 0), (.27, .02), (.01, .025)], (.85, .18, .2), "8FD8F6", "m16_vidrop", 20); F.tubo([(0, .8, 0), (0, 1.05, 0), (.14, 1.12, 0), (.22, 1.0, 0)], .03, "B8C0C8", "m16_metal", 8)
    # brinquedos de humano: pneu no cavalete, tunel, gangorra, escorregador
    T = Lugar(S, (-2.0, .06, -4.6), .3); [T.tubo([(s * .95, 0, 0), (s * .80, 2.1, 0)], .08, "C98A4A", "m16_madeira", 8) for s in (1, -1)]; T.tubo([(-.95, 2.1, 0), (.95, 2.1, 0)], .08, "C98A4A", "m16_madeira", 8); a = np.linspace(0, 2 * pi, 25); T.tubo([(.42 * math.cos(q), 1.05 + .42 * math.sin(q), 0) for q in a], .13, "3A3A4A", "m16_borracha", 10); T.tubo([(0, 1.5, 0), (0, 2.1, 0)], .02, "E8D2A0", "m16_pano", 5)
    G = Lugar(S, (7.0, .06, 1.4), -.7); [G.caixa((0, 1.0 - i * .19, .55 + i * .34), (.80, .06, .40), "F2C14E", "m16_plastico", .02, giro(.5, "x")) for i in range(6)]; G.caixa((0, 1.05, 0), (.85, .10, .85), "E2553F", "m16_plastico", .04); [G.tubo([(sx * .38, 0, sz * .38), (sx * .38, 1.65 if sz < 0 else 1.05, sz * .38)], .05, "3E7FC1", "m16_plastico", 8) for sx in (1, -1) for sz in (1, -1)]; [G.caixa((0, .2 + i * .22, -.44), (.70, .05, .07), "3E7FC1", "m16_plastico", .02) for i in range(4)]
    for i in range(7): a = np.linspace(0, pi, 12); L.tubo([(-6.6 + .0 * i + .62 * math.cos(q), .06 + .85 * math.sin(q), -.9 - .34 * i) for q in a], .17, CORES[i % 8], "m16_pano", 9)
    # lago com pato, portal, cerca, piquenique
    L.torno([(2.4, 0), (2.5, .05), (2.2, .07), (2.1, .03), (.01, .02)], (8.0, .05, -6.0), "E8D0A0", "m16_pedra", 40, None, oval=(1.3, .8)); L.torno([(2.1, 0), (.01, .01)], (8.0, .10, -6.0), "6FC4E8", "m16_vidrop", 40, None, oval=(1.3, .8))
    Q = Lugar(S, (-.4, .06, -12.6)); [Q.torno([(.26, 0), (.26, .2), (.18, .26), (.18, 3.0), (.26, 3.1), (.26, 3.25), (.01, 3.3)], (s * 2.6, 0, 0), "C98A4A", "m16_madeira", 16) for s in (1, -1)]; Q.caixa((0, 3.5, 0), (6.4, 1.0, .20), "E2553F", "m16_madeira", .10); Q.letreiro("PARQUE DE HUMANOS", (0, 3.47, .16), .0088, "FFF8E4"); [osso(Q, (s * 2.6, 4.2, 0), .7, .15, "FFF3DC", "m16_madeira") for s in (1, -1)]
    for i in range(46): x = -17 + i * .75; abs(x + .4) > 2.8 and (L.caixa((x, .60, -12.9), (.12, 1.2, .08), "FFF1DC", "m16_madeira", .03), L.bola((x, 1.24, -12.9), .08, "FFF1DC", "m16_madeira", 8))
    [L.caixa((s * 10.6, y, -12.9), (14.6, .10, .06), "FFF1DC", "m16_madeira", .02) for s in (1, -1) for y in (.4, .9)]
    for i in range(6): 
        for j in range(5): caixa(S, (-4.3 + i * .32 - .8, .075, 8.0 + j * .32), (.32, .03, .32), ("E2553F", "FFF8E8")[(i + j) % 2], "m16_pano", .006)
    tigela(L, -4.6, .09, 8.4, .20, "3E7FC1"); pacote(L, -3.8, .09, 8.8, .7, "F2C14E", ang=.4); [bolota(L, x, .06, z, .11, c) for x, z, c in ((1.9, 2.4, "D6E84A"), (-2.4, 2.9, "F08FA8"), (3.6, .6, "5E9FE0"), (-5.8, 6.8, "D6E84A"))]; osso(L, (-1.4, .13, .1), .40, .07, "FFF3DC", "m16_plastico", giro(.7)); [poste22(L, x, z) for x, z in ((-5.6, 6.6), (5.0, 6.9), (-1.2, -9.0))]; hidrante(L, 5.9, 3.0); hidrante(L, -8.6, 6.4)
    L.torno([(.24, 0), (.28, .62), (.30, .66), (.01, .74)], (-6.2, .06, -2.2), "3E7FC1", "m16_metal", 14); flores(L, 90, (-14, 14), (-9, 12), livre); tufos(L, 150, (-13, 13), (-9, 12), livre); [moita(L, x, z, e) for x, z, e in ((-9.5, -4.6, 1.3), (9.8, -4.0, 1.2), (-12, 3.6, 1.2), (6.2, -8.4, 1.4), (-5.6, -9.4, 1.4), (12.4, 6.8, 1.2), (3.4, -4.4, .9))]


def canil():
    """Area de resgate: corredor de caixas de transporte dos dois lados, balcao baixo e porta de saida acesa ao fundo."""
    S = "S_22_canil"; L = Lugar(S, (0, 0, 0)); W, D, H = 4.4, 7.0, 4.2; ladrilho(S, -W, W + .4, -D, 6.6, "8FA4C8", "6E84B0"); parede(L, -W, -D, W, -D, H, "4F6FA8", "C8D4EC"); parede(L, -W, 6.6, -W, -D, H, "4F6FA8", "C8D4EC"); parede(L, W, -D, W, 6.6, H, "4F6FA8", "C8D4EC"); grade("S_22_tetocanil", lambda u, v: (-W + 2 * W * u, H, -D + 13.6 * v), 4, 4, "3A4A80", "m18_papel", False); parede(L, W, 6.6, -W, 6.6, H, "4F6FA8", "C8D4EC"); L.caixa((0, 2.6, 6.48), (3.6, .9, .10), "F2C84A", "m16_madeira", .06); letra("SILÊNCIO: CÃES LATINDO", 0, 2.58, 6.41, pi, .0040, "3A3040"); pata(L, (-2.9, 2.6, 6.5), .28, "C8D4EC"); pata(L, (2.9, 2.6, 6.5), .28, "C8D4EC")
    for s in (1, -1):
        for i in range(6):
            for j in range(3):
                z = -D + 1.2 + i * 1.18; y = .08 + j * .92; c = CORES[(i * 3 + j * 5 + (s > 0)) % 8]; X = Lugar(S, (s * (W - .62), y, z), -s * pi / 2); X.caixa((0, .43, -.10), (1.04, .84, .90), c, "m16_plastico", .14); X.caixa((0, .43, .345), (.80, .62, .04), "1E2030", "m16_borracha", .08); [X.tubo([(-.32 + k * .128, .15, .39), (-.32 + k * .128, .71, .39)], .017, "D8DEE6", "m16_metal", 5) for k in range(6)]; X.tubo([(-.37, .43, .40), (.37, .43, .40)], .02, "D8DEE6", "m16_metal", 5); X.tubo([(-.16, .85, -.1), (-.12, .95, -.1), (.12, .95, -.1), (.16, .85, -.1)], .03, "3A4058", "m16_plastico", 6); X.caixa((.30, .80, .36), (.26, .11, .03), "FFF8E4", "m18_papel", .01)
                if (i * 2 + j) % 5 == 1: [X.bola((k * .10, .50, .372), .05, "FFF6C8", "m16_luz", 8, (1, 1, .3)) for k in (1, -1)]; [X.bola((k * .10, .50, .388), .024, "14141E", "m16_borracha", 6, (1, 1, .4)) for k in (1, -1)]
        L.caixa((s * (W - .62), .04, -D + 4.1), (1.1, .10, 7.4), "3A4A80", "m16_metal", .03)
    L.caixa((0, 1.35, -D + .13), (1.9, 2.55, .10), "FFE2A0", "m16_janela", .04); [L.caixa((s * 1.0, 1.35, -D + .2), (.14, 2.7, .18), "C8D4EC", "m16_metal", .04) for s in (1, 0, -1)]; L.caixa((0, 2.95, -D + .22), (1.7, .42, .12), "2FA05A", "m16_plastico", .06); letra("SAÍDA", 0, 2.93, -D + .30, 0, .0056, "F4FFE8"); L.caixa((0, 3.6, -D + .2), (5.6, .52, .12), "E2553F", "m16_madeira", .06); letra("CACHORROS PERDIDOS", 0, 3.58, -D + .28, 0, .0060, "FFF8E4")
    B = Lugar(S, (-2.0, .06, 3.9), .5); B.caixa((0, .40, 0), (1.7, .80, .7), "C9743A", "m16_madeira", .07); B.caixa((0, .84, 0), (1.9, .09, .86), "FFF1DC", "m16_pedra", .03); pata(B, (0, .42, .37), .2, "FFF1DC"); [B.caixa((.35, .90 + i * .022, 0), (.34, .02, .44), ("FFFFFF", "F7E6C4")[i % 2], "m18_papel", .004, giro(.1 * math.sin(i * 3))) for i in range(5)]; tigela(B, -.5, .89, 0, .13, "5E9FE0")
    for z in (-4.6, -1.2, 2.4): L.caixa((0, H - .16, z), (1.8, .10, .34), "4A5670", "m16_metal", .03); L.caixa((0, H - .23, z), (1.65, .05, .24), "E8F4FF", "m16_luz", .02); lamp(0, 3.3, z, "CFE0FF", 5.2, 1.1)
    lamp(0, 1.6, -D + 1.3, "FFC46A", 4.6, 2.2); L.caixa((2.55, .30, 3.6), (.5, .55, .5), "E8D2A0", "m18_papel", .03); vaso(L, 2.9, 5.0, "F2A93B", 1.2); [L.caixa((x, .30, z), (.62, .5, .5), "C99A62", "m16_papelao", .03, giro(a)) for x, z, a in ((2.7, 2.7, .3), (-2.75, 2.3, -.2))]; pocos(S, 18, (-2.3, 2.3), (-5, 5), ("E8A85A", "C98148", "C8D4EC"), tam=.04)
    L.torno([(.05, 0), (.05, 1.2)], (2.7, .06, 1.5), "C98A4A", "m16_madeira", 8); L.torno([(.18, 0), (.20, .22), (.02, .24)], (2.7, .06, 1.5), "5E9FE0", "m16_pano", 12)


def arena():
    """Campeonato: pista gramada com obstaculos, arquibancada em U, portico, podio e montanha de biscoito."""
    S = "S_22_arena"; L = Lugar(S, (0, 0, 0)); chao(S, 30, -30, -26, 22, "84C658", "m22_grama", .05, 30)
    for i in range(24): [caixa(S, (x, .055, -9 + i * .72), (.16, .04, .70), "FFF8E8", "m16_plastico", .01) for x in (-2.7, 2.7)]
    for lado, (x0, z0, ang, n) in enumerate(((-6.4, -1.0, pi / 2, 15), (6.4, -1.0, -pi / 2, 15), (0, -11.6, 0, 13))):
        B = Lugar(S, (x0, .06, z0), ang)
        for k in range(4): B.caixa((0, .28 + k * .48, -.5 - k * .95), (n, .56 + 0 * k, .95), ("E8D0A0", "F2E0B8")[k % 2], "m16_madeira", .04); B.caixa((0, .60 + k * .48, -.42 - k * .95), (n - .2, .07, .62), CORES[(k * 2 + lado * 3) % 8], "m16_plastico", .03)
        B.caixa((0, .55, .06), (n, .75, .12), ("3E7FC1", "E2553F", "F2A93B")[lado], "m18_papel", .03); [pata(B, (-n / 2 + 1 + i * 2, .55, .13), .20, "FFF8E4") for i in range(int(n / 2))]; [B.tubo([(x, 0, -4.4), (x, 4.6, -4.4)], .06, "FFF1DC", "m16_metal", 8) for x in (-n / 2, 0, n / 2)]
        for i in range(int(n)): x = -n / 2 + .5 + i; V = [(x - .42, 4.5, -4.4), (x + .42, 4.5, -4.4), (x, 3.75, -4.34)]; poe(S, "m18_pano2", [roda(v, B.em, B.ang) for v in V], [(0, 2, 1)], hexa(CORES[i % 8]))
        B.tubo([(-n / 2, 4.5, -4.4), (n / 2, 4.5, -4.4)], .02, "4A5670", "m16_pano", 5)
    Q = Lugar(S, (0, .06, -7.8)); [Q.torno([(.24, 0), (.24, .15), (.15, .2), (.15, 3.1), (.2, 3.2), (.01, 3.25)], (s * 3.0, 0, 0), "FFF1DC", "m16_madeira", 14) for s in (1, -1)]; Q.caixa((0, 3.55, 0), (7.0, 1.15, .22), "3E4FA8", "m16_madeira", .10); Q.letreiro("OBEDIÊNCIA HUMANA", (0, 3.76, .16), .0080, "FFF8E4"); Q.letreiro("GRANDE FINAL", (0, 3.26, .16), .0052, "FFD85A"); [osso(Q, (s * 3.0, 4.4, 0), .8, .17, "FFF3DC", "m16_madeira") for s in (1, -1)]
    P = Lugar(S, (0, .06, -5.6)); [P.caixa((x, h / 2, 0), (1.15, h, 1.0), c, "m16_madeira", .05) for x, h, c in ((0, .95, "F2C14E"), (-1.2, .62, "C8D4EC"), (1.2, .42, "D8965A"))]; [P.letreiro(t, (x, y, .52), .0070, "FFFFFF") for t, x, y in (("1", 0, .55), ("2", -1.2, .34), ("3", 1.2, .22))]
    for i in range(12): a = i * 2.4; [L.bola((s * 4.4 + .5 * math.cos(a) * math.sqrt(i / 12), .10, 5.6 + .5 * math.sin(a) * math.sqrt(i / 12)), .10, CORES[i % 8], "m16_pano", 8) for s in (1, -1)]
    [arvore(L, x, z, 1.9, sem=i) for i, (x, z) in enumerate(((-13, -10), (-14, 1), (13.5, -9), (14, 3), (-6, -18), (5, -18), (-13, 9), (13, 10)))]; tufos(L, 70, (-2.5, 2.5), (-7, 10)); flores(L, 24, (-5, 5), (-10.8, -10.2)); pocos(S, 20, (-2.4, 2.4), (-5, 8), ("E8A85A", "C98148", "F2C14E", "5E9FE0", "F08FA8"), tam=.035)


def soltas():
    n = lambda k: Lugar(k, (0, 0, 0)); q = n("biscoito"); osso(q, (0, 0, 0), .16, .040, "E8A85A"); [q.bola((x, .034, .008), .008, "8A5226", "m16_madeira", 6) for x in (-.05, 0, .05)]
    q = n("biscoitinho"); osso(q, (0, 0, 0), .055, .014, "E8A85A"); q = n("meio"); q.tubo([(-.075, 0, 0), (-.02, 0, 0)], [.036, .034], "E8A85A", "m18_biscoito", 10); [q.bola((-.08, s * .036, 0), .044, "E8A85A", "m18_biscoito", 10) for s in (1, -1)]; q.torno([(.034, 0), (.02, .008), (.01, .004)], (-.02, 0, 0), "C98148", "m18_biscoito", 10, giro(-pi / 2, "z"))
    q = n("tigela"); tigela(q, 0, 0, 0, .22, "3E7FC1"); q = n("tigela_v"); tigela(q, 0, 0, 0, .22, "E2553F"); q = n("pacote"); pacote(q, 0, 0, 0, 1.0, "E2553F"); q = n("pacote_b"); pacote(q, 0, 0, 0, 1.0, "4FB3BF"); q = n("bola"); bolota(q, 0, -.10, 0, .10); q = n("bola_g"); bolota(q, 0, 0, 0, .28, "E2553F")
    q = n("hidrante"); hidrante(q, 0, 0); q = n("moita"); moita(q, 0, 0, 1.0); q = n("banco"); banco22(q, 0, 0); q = n("arvore"); arvore(q, 0, 0, 1.3); q = n("flor"); flores(q, 14, (-.5, .5), (-.3, .3)); tufos(q, 12, (-.5, .5), (-.3, .3)); q = n("poste"); poste22(q, 0, 0); q = n("coleira_g"); coleira(q, (0, 0, 0), .20, "3F8FE0"); q = n("vaso"); vaso(q, 0, 0, "F2A93B", 1.0); q = n("almofada"); q.torno([(.42, 0), (.50, .06), (.48, .20), (.36, .23), (.28, .12), (.01, .11)], (0, 0, 0), "E8694A", "m16_pano", 26)
    # cama de rei do golden: dossel, colchao alto, travesseiros, escadinha
    q = n("cama_rei"); q.caixa((0, .30, 0), (2.6, .55, 2.9), "8E4A2E", "m16_madeira", .10); q.caixa((0, .72, .05), (2.45, .42, 2.75), "FFF6E8", "m16_pano", .18); q.caixa((0, .86, .45), (2.55, .30, 2.0), "B0365A", "m16_pano", .13); [q.caixa((s * .62, 1.05, -1.0), (1.0, .34, .55), "FFFFFF", "m16_pano", .15) for s in (1, -1)]; q.caixa((0, 1.25, -1.45), (2.7, 1.9, .16), "E8B23E", "m16_madeira", .10); pata(q, (0, 1.75, -1.34), .34, "B0365A", "m16_pano"); [q.torno([(.10, 0), (.10, 2.9), (.15, 3.0), (.01, 3.15)], (sx * 1.28, 0, sz * 1.42), "E8B23E", "m16_metal", 12) for sx in (1, -1) for sz in (1, -1)]; q.caixa((0, 2.95, 0), (2.8, .12, 3.05), "B0365A", "m16_pano", .05); [q.torno([(.06, 2.9), (.13, 2.5), (.10, 1.6), (.02, 1.6)], (sx * 1.18, 0, 1.40), "D8587E", "m16_pano", 10) for sx in (1, -1)]
    q = n("bandeja"); q.torno([(.46, 0), (.50, .03), (.44, .025), (.01, .02)], (0, 0, 0), "E8ECF2", "m16_metal", 28); q.torno([(.32, .03), (.36, .05), (.26, .05), (.01, .045)], (0, 0, 0), "FFFFFF", "m16_ceramica", 26); q.bola((0, .13, 0), .16, "A8562E", "m16_comida", 16, (1.2, .7, .9)); osso(q, (.16, .19, 0), .22, .035, "FFF6E8", "m16_ceramica"); [q.bola((.24 * math.cos(a), .09, .24 * math.sin(a)), .055, ("5FAE4A", "E2553F", "F2C14E")[i % 3], "m16_comida", 10) for i, a in enumerate(np.arange(9) * .698)]
    # caixa de transporte oca, de porta separada (origem na dobradica)
    q = n("caixa"); w, h, d, e = .94, .84, 1.05, .05
    for c, t in (((0, e / 2, 0), (w, e, d)), ((0, h - e / 2, 0), (w, e, d)), ((w / 2 - e / 2, h / 2, 0), (e, h, d)), ((-w / 2 + e / 2, h / 2, 0), (e, h, d)), ((0, h / 2, -d / 2 + e / 2), (w, h, e)), ((0, h - .10, d / 2), (w, .20, e)), ((0, .07, d / 2), (w, .14, e)), ((-w / 2 + .07, h / 2, d / 2), (.14, h, e)), ((w / 2 - .07, h / 2, d / 2), (.14, h, e))): q.caixa(c, t, "F2A93B" if c[2] == 0 else "E8923A", "m16_plastico", .02)
    [q.caixa((s * (w / 2 + .005), .46, .1 * k), (.03, .30, .05), "8A4A1E", "m16_borracha", .01) for s in (1, -1) for k in (-3, -1, 1, 3)]; q.tubo([(-.16, h, 0), (-.13, h + .11, 0), (.13, h + .11, 0), (.16, h, 0)], .032, "3A4058", "m16_plastico", 8); q.caixa((.2, h + .005, .30), (.34, .02, .22), "FFF8E4", "m18_papel", .005); q.caixa((0, .08, 0), (.80, .05, .90), "8FB8E8", "m16_pano", .02)
    q = n("porta"); [q.tubo([(.05 + k * .095, 0, 0), (.05 + k * .095, .52, 0)], .013, "D8DEE6", "m16_metal", 6) for k in range(7)]; [q.tubo([(0, y, 0), (.66, y, 0)], .017, "D8DEE6", "m16_metal", 6) for y in (0, .26, .52)]; q.caixa((.60, .26, .02), (.08, .14, .05), "E2553F", "m16_plastico", .02)
    # veiculos: frente = +x. bancos baixos, janelao para a cabeca ir para fora
    for nome, cor, cor2 in (("carro", "E2553F", "FFF1DC"), ("carro_b", "4FB3BF", "FFF1DC")):
        q = n(nome); q.caixa((0, .52, 0), (3.5, .46, 1.72), cor, "m16_plastico", .20); q.caixa((1.15, .74, 0), (1.15, .30, 1.60), cor, "m16_plastico", .14); q.caixa((-1.45, .78, 0), (.62, .34, 1.60), cor, "m16_plastico", .14); q.caixa((-.35, .56, 0), (1.72, .42, 1.40), "3A3040", "m16_borracha", .05); [q.caixa((x, .74, 0), (.42, .20, 1.24), "F2C98A", "m16_pano", .08) for x in (.10, -.80)]; [q.caixa((x - .25, 1.02, 0), (.16, .52, 1.24), "F2C98A", "m16_pano", .07) for x in (.10, -.80)]
        q.caixa((.62, 1.16, 0), (.06, .56, 1.46), "BFE4F4", "m16_vidro", .02, giro(-.35, "z")); q.tubo([(.52, .90, -.74), (.74 - .32, 1.46, -.70), (.42, 1.46, .70), (.52, .90, .74)], .035, cor2, "m16_metal", 7); a = np.linspace(0, 2 * pi, 21); q.tubo([(.42 + .06 * math.sin(b), 1.0 + .17 * math.sin(b), -.34 + .17 * math.cos(b)) for b in a], .024, "2A2A38", "m16_borracha", 7)
        for sx in (1.10, -1.12):
            for sz in (1, -1): q.torno([(.16, -.13), (.36, -.11), (.38, 0), (.36, .11), (.16, .13)], (sx, .38, sz * .80), "2A2A38", "m16_borracha", 24, giro(pi / 2, "x")); q.torno([(.20, -.15), (.18, .15), (.01, .16), (.01, -.16)], (sx, .38, sz * .82), "F4E7C2", "m16_metal", 16, giro(pi / 2, "x")); [q.bola((sx + .08 * math.cos(b), .38 + .08 * math.sin(b), sz * .98), .035, cor, "m16_plastico", 6) for b in (0, 2.1, 4.2)]
        [q.bola((1.70, .66, s * .55), .15, "FFF6D0", "m16_luz", 14, (.5, 1, 1)) for s in (1, -1)]; q.caixa((1.76, .40, 0), (.12, .14, 1.60), "D8DEE6", "m16_metal", .05); q.caixa((-1.76, .40, 0), (.12, .14, 1.60), "D8DEE6", "m16_metal", .05); q.bola((1.76, .62, 0), .10, "2A2024", "m16_borracha", 12, (.6, .8, 1.2)); osso(q, (1.80, .24, 0), .34, .05, "FFF3DC", "m16_plastico", giro(pi / 2)); [q.torno([(.15, 0), (.12, .14), (.01, .34)], (1.05, .85, s * .62), cor, "m16_plastico", 10, giro(.0), oval=(.4, 1)) for s in (1, -1)]
    q = n("van"); q.caixa((-.55, 1.35, 0), (3.5, 2.05, 1.95), "FFF6E4", "m16_plastico", .24); q.caixa((1.72, .98, 0), (1.35, 1.25, 1.85), "FFF6E4", "m16_plastico", .24); q.caixa((1.52, 1.78, 0), (.90, .66, 1.68), "5A7A9A", "m16_vidrop", .16); q.caixa((-.3, .72, 0), (4.2, .30, 2.0), "E2553F", "m16_plastico", .06); q.caixa((.0, .36, 0), (4.5, .24, 1.8), "3A4058", "m16_plastico", .08)
    for s in (1, -1):
        a = 0 if s > 0 else pi; M = Lugar("van", (-.55, 1.62, s * .985), a); M.caixa((0, 0, 0), (2.9, .72, .03), "3E7FC1", "m16_plastico", .02); MAPA.setdefault("van", []).append(["RESGATE DE CÃES", *roda((0, 0, .03), M.em, a), a]); pata(q, (-1.95, 2.2, s * .985), .16, "E2553F")
        for x in (1.55, -1.35): q.torno([(.18, -.14), (.42, -.12), (.44, 0), (.42, .12), (.18, .14)], (x, .44, s * .86), "2A2A38", "m16_borracha", 24, giro(pi / 2, "x")); q.torno([(.22, -.16), (.20, .16), (.01, .17), (.01, -.17)], (x, .44, s * .88), "D8DEE6", "m16_metal", 16, giro(pi / 2, "x"))
        q.bola((2.38, .92, s * .62), .16, "FFF6D0", "m16_luz", 14, (.5, 1, 1))
    q.bola((2.42, 1.10, 0), .15, "2A2024", "m16_borracha", 14, (.6, .8, 1.2)); q.caixa((2.38, .50, 0), (.14, .18, 1.75), "D8DEE6", "m16_metal", .06); q.caixa((.6, 2.48, 0), (.34, .16, 1.0), "E2553F", "m16_luz", .06); [q.caixa((-2.31, 1.35, s * .46), (.05, 1.6, .84), "F2E4C8", "m16_plastico", .03) for s in (1, -1)]; [q.caixa((-2.345, 1.75, s * .46), (.03, .56, .58), "2E2A3A", "m16_borracha", .05) for s in (1, -1)]; [q.tubo([(-2.37, 1.50, s * .46 - .2 + k * .2), (-2.37, 2.0, s * .46 - .2 + k * .2)], .016, "D8DEE6", "m16_metal", 5) for s in (1, -1) for k in range(3)]
    q = n("trofeu"); q.torno([(.24, 0), (.24, .10), (.20, .12), (.20, .22), (.07, .28), (.05, .44), (.10, .50), (.27, .66), (.32, .92), (.33, .98), (.29, .98), (.24, .72), (.01, .56)], (0, 0, 0), "F2C84A", "m16_metal", 28); [q.tubo([(s * .30, .90, 0), (s * .48, .88, 0), (s * .47, .68, 0), (s * .24, .62, 0)], .032, "F2C84A", "m16_metal", 8) for s in (1, -1)]; osso(q, (0, 1.05, 0), .34, .07, "FFE08A", "m16_metal"); q.caixa((0, .16, .20), (.22, .08, .02), "7A4A2E", "m16_madeira", .01)
    q = n("barreira"); [q.torno([(.16, 0), (.16, .05), (.05, .08), (.05, .95), (.08, 1.0), (.01, 1.04)], (s * .85, 0, 0), "FFF1DC", "m16_plastico", 12) for s in (1, -1)]; [q.caixa((-.68 + i * .272, .52, 0), (.272, .11, .10), ("E2553F", "FFF8E8")[i % 2], "m16_plastico", .03) for i in range(6)]
    q = n("arco"); a = np.linspace(0, 2 * pi, 33); q.tubo([(.80 * math.cos(b), 1.05 + .80 * math.sin(b), 0) for b in a], .10, "F2C14E", "m16_pano", 10); q.caixa((0, .10, 0), (1.0, .20, .5), "3E7FC1", "m16_madeira", .05)
    q = n("cone"); q.caixa((0, .03, 0), (.42, .06, .42), "E8692A", "m16_plastico", .02); q.torno([(.17, .05), (.05, .55), (.01, .56)], (0, 0, 0), "E8692A", "m16_plastico", 16); q.torno([(.135, .20), (.10, .34)], (0, 0, 0), "FFF8E8", "m16_plastico", 16, tampa=False)
    q = n("monte"); r = np.random.default_rng(3)
    for i in range(170): u = i / 170; h = 1.25 * u; rr = 1.15 * (1 - u) ** .75; a = i * 2.39996; osso(q, (rr * math.cos(a), .05 + h, rr * math.sin(a)), .20, .05, ("E8A85A", "D8944A", "F0BC74")[i % 3], g=giro(r.random() * 6) @ giro(r.uniform(-.7, .7), "z"))
    q = n("medalha"); q.torno([(.10, 0), (.10, .02), (.01, .025)], (0, 0, 0), "F2C84A", "m16_metal", 20, giro(pi / 2, "x")); q = n("frisbee"); q.torno([(.17, 0), (.19, .02), (.15, .05), (.01, .05)], (0, 0, 0), "E2553F", "m16_plastico", 22)
    q = n("mochila"); q.caixa((0, 0, -.02), (.46, .50, .24), "3F8FA8", "m16_pano", .09); q.caixa((0, -.10, -.16), (.34, .24, .09), "5FB3C4", "m16_pano", .04); q.tubo([(-.21, .22, 0), (0, .26, -.11), (.21, .22, 0)], .03, "2F6F84", "m16_pano", 8); [q.tubo([(s * .17, .22, .10), (s * .185, .30, .26), (s * .19, .20, .44), (s * .19, -.05, .45)], .030, "2F6F84", "m16_pano", 8) for s in (1, -1)]; osso(q, (0, -.10, -.215), .16, .030, "FFF3DC", "m16_plastico")
    q = n("prancheta"); q.caixa((0, 0, 0), (.26, .36, .02), "8E5A34", "m16_madeira", .01); q.caixa((0, -.01, .014), (.22, .29, .008), "FFFFFF", "m18_papel", .003); q = n("notinha"); q.caixa((0, 0, 0), (.17, .24, .006), "FFF8E4", "m18_papel", .002); pata(q, (0, .04, .005), .05, "E2553F"); q = n("microfone"); q.torno([(.02, 0), (.025, .2), (.05, .24), (.05, .30), (.01, .33)], (0, 0, 0), "3A4058", "m16_metal", 12); q = n("tv"); q.caixa((0, 1.5, -.3), (4.6, 3.0, .1), "FFD85A", "m22_tela", .02); [q.torno([(.02, 0), (.5, 2.6)], (0, 1.5, -.24), "FFE88A", "m22_tela", 3, giro(a_, "z"), oval=(1, .02)) for a_ in np.arange(8) * .785]
    q = n("pizza"); q.torno([(.44, 0), (.46, .02), (.45, .05), (.38, .055), (.01, .05)], (0, 0, 0), "E0A050", "m16_comida", 30); q.torno([(.385, .055), (.37, .066), (.01, .07)], (0, 0, 0), "FFD25A", "m16_comida", 30); [q.torno([(.055, 0), (.05, .014), (.01, .016)], (.27 * math.cos(a), .066, .27 * math.sin(a)), "C8402E", "m16_comida", 12) for a in np.arange(7) * .8976]; [q.torno([(.055, 0), (.05, .014), (.01, .016)], (.11 * math.cos(a), .068, .11 * math.sin(a)), "C8402E", "m16_comida", 12) for a in (0, 2.1, 4.2)]; q.torno([(.52, -.03), (.54, 0), (.01, 0)], (0, 0, 0), "E8D2A0", "m16_papelao", 4)
    q = n("fatia"); V = [(0, y, 0) for y in (0, .035)] + [(.24 * math.sin(a), y, .24 * math.cos(a)) for a in np.linspace(-.38, .38, 7) for y in (0, .035)]; F = [(1, 2 * i + 3, 2 * i + 5) for i in range(6)] + [(0, 2 * i + 4, 2 * i + 2) for i in range(6)] + [(0, 2, 3, 1), (14, 0, 1, 15)] + [(2 * i + 2, 2 * i + 4, 2 * i + 5, 2 * i + 3) for i in range(1, 6)]; poe(q.ob, "m16_comida", V, F, hexa("FFD25A")); q.tubo([(.245 * math.sin(a), .018, .245 * math.cos(a)) for a in np.linspace(-.40, .40, 7)], .030, "E0A050", "m16_comida", 8); [q.torno([(.036, 0), (.03, .012), (.01, .013)], (x, .035, z), "C8402E", "m16_comida", 10) for x, z in ((0, .11), (.045, .18), (-.05, .185))]
    q = n("regua"); q.caixa((0, .26, 0), (.13, .56, .025), "F2C84A", "m16_madeira", .012); [q.caixa((-.065 + (.045 if k % 5 == 0 else .025) / 2 + .005, .01 + k * .036, .014), (.045 if k % 5 == 0 else .025, .006, .004), "3A2A1A", "m16_madeira", .001) for k in range(1, 15)]
    q = n("lixeira"); q.torno([(.40, 0), (.46, .86), (.50, .88), (.50, .95), (.44, .95), (.40, .30), (.01, .28)], (0, 0, 0), "4F9A4A", "m16_plastico", 26); pata(q, (0, .50, .44), .16, "FFF1DC"); [q.bola((.24 * math.cos(a), .72, .24 * math.sin(a)), .15, ("E8D2A0", "E2553F", "5E9FE0", "F2C14E")[i % 4], "m18_papel", 8) for i, a in enumerate(np.arange(5) * 1.2566)]
    q = n("coleira_v"); coleira(q, (0, 0, 0), .17, "D8413A"); q = n("louca"); [q.torno([(.12, y), (.26, y + .03), (.25, y + .04), (.01, y + .015)], (.02 * math.sin(k * 5), 0, .02 * math.cos(k * 3)), ("FFFFFF", "BFE0F0", "FBE0C0")[k % 3], "m16_ceramica", 24) for k, y in enumerate(np.arange(14) * .055)]; [q.torno([(.07, 0), (.09, .16), (.08, .16), (.06, .02), (.01, .02)], (x, .83, z), c, "m16_ceramica", 16, giro(t, "z")) for x, z, c, t in ((-.06, .02, "E2553F", .2), (.10, -.04, "5E9FE0", -.25))]
    q = n("faixa"); q.torno([(.012, 0), (.012, .01)], (0, 0, 0), "FFFFFF", "m16_pano", 6)
    q = n("fogos"); q.bola((0, 0, 0), 1, "FFFFFF", "m16_luz", 6)


if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); MAPA["letreiros"].clear(); {"adocao": adocao, "lar": lar, "bairro": bairro, "parque": parque, "canil": canil, "arena": arena, "soltas": soltas}[q](); [k.append("S_22_" + q) for k in MAPA["letreiros"] if len(k) == 7]; exporta(q + "22"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + f"/{q}22_mapa.json", "w"))
