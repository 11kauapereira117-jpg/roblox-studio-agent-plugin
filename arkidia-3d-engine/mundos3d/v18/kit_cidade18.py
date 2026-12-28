"""Cidade da geladeira V1.8: rua estreita entre casas de comida e embalagem, teto decorado, porta com prateleiras e cozinha la fora.
blender -b --factory-startup --python-exit-code 1 -P kit_cidade18.py -- PASTA -> cidade18.glb + cidade18_mapa.json. Miolo: x -11..11, y 0..20, z -25..13.6 (porta)."""
import os, sys, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v17"]
import kit_geladeira as K
from kit_geladeira import *
K.MAPA.update(lampadas=[]); MAPA = K.MAPA; Y = .06; PAPEL = "m18_papel"
luzinha = lambda L, c, cor, alc, f: MAPA["lampadas"].append([*(roda(c, L.em, L.ang) if L else c), cor, alc, f])
QUENTE = "FFB55E"


def arco(c, r, a0, a1, n=14): return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(a0, a1, n)]


def recorte(L, P, z, cor, mat=PAPEL, esp=.03):
    """Desenho chapado impresso na embalagem (poligono em x, y), na face da frente."""
    P = [(p[0], p[1]) for p in P]; ar = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); P = P if ar > 0 else P[::-1]; poe(L.ob, mat, [roda((x, y, z), L.em, L.ang) for x, y in P], [tuple(range(len(P)))], hexa(cor), False)


def toldo(L, x, y, z, w, cores, prof=.95, n=7):
    for i in range(n):
        u = (i + .5) / n - .5; c = cores[i % len(cores)]; a = w / n; V = []
        for k in range(6): t = k / 5; V += [(x + u * w - a / 2, y - .42 * t - .10 * t * t, z + prof * t), (x + u * w + a / 2, y - .42 * t - .10 * t * t, z + prof * t)]
        for k in range(6): q = math.pi * k / 5; V += [(x + u * w - a / 2 * math.cos(q), y - .52 - .17 * math.sin(q), z + prof), (x + u * w - a / 2 * math.cos(q), y - .52, z + prof)]
        poe(L.ob, "m18_pano2", [roda(v, L.em, L.ang) for v in V], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(5)] + [(12 + 2 * k, 12 + 2 * k + 2, 12 + 2 * k + 3, 12 + 2 * k + 1) for k in range(5)], hexa(c), True)
    L.tubo([(x - w / 2, y + .02, z), (x + w / 2, y + .02, z)], .05, "E8E2D4", "m16_plastico", 8)


def vitrine(L, x, z, w, h, y=.75):
    L.caixa((x, y + h / 2, z), (w + .20, h + .20, .16), "FFF6E4", "m16_plastico", .05); L.caixa((x, y + h / 2, z + .05), (w, h, .14), "FFC766", "m16_janela", .02); L.caixa((x, y - .16, z + .16), (w + .36, .14, .34), "FFF6E4", "m16_plastico", .05)
    for i in range(max(2, int(w / .42))): L.bola((x - w / 2 + .24 + i * .42, y + .04, z + .22), .15, ("E4574C", "F3A23C", "8CC152", "E77FA8")[i % 4], "m16_casca", 10)


def vaso(L, x, z, cor="E4574C", e=1.0):
    L.torno([(.17 * e, 0), (.24 * e, .34 * e), (.27 * e, .36 * e), (.27 * e, .44 * e), (.02, .42 * e)], (x, 0, z), cor, "m16_ceramica", 16)
    for i in range(9): a = i * 2.4; q = .19 * e * math.sqrt(i / 9); L.bola((x + q * math.cos(a), (.56 + .10 * (i % 3)) * e, z + q * math.sin(a)), .13 * e, ("5DA644", "7BC057", "4C8F3A")[i % 3], "m16_comida", 8)


def caixinha(em, ang, w, d, h, cor, cor2, nome, arte, ob, andares=True):
    """Predio de caixinha: impressao diferente em cada um, bico dobrado, sacadas, toldo e vitrine acesa."""
    L = Lugar(ob, em, ang); L.caixa((0, h / 2, 0), (w, h, d), cor, PAPEL, .09); zf = d / 2 + .012; L.caixa((0, .30, 0), (w + .10, .60, d + .10), cor2, PAPEL, .06)
    t = d * .42; hw, hd = w / 2, d / 2; V = [(-hw, h, hd), (hw, h, hd), (hw, h, -hd), (-hw, h, -hd), (-hw, h + t, 0), (hw, h + t, 0), (-hw + d * .30, h + t * .55, 0), (hw - d * .30, h + t * .55, 0)]
    poe(ob, PAPEL, [roda(v, em, ang) for v in V], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 7), (2, 5, 7), (5, 1, 7), (3, 0, 6), (0, 4, 6), (4, 3, 6)], hexa(cor2), False); L.caixa((0, h + t + .28, 0), (w, .66, .15), cor2, PAPEL, .05); L.caixa((0, h + t + .28, 0), (w - .1, .08, .19), "FFFFFF", PAPEL, .02)
    y0 = h * .47
    if arte == "vaca":
        r = np.random.default_rng(int(h * 10))
        for i in range(11): x, y = r.uniform(-w * .42, w * .42), r.uniform(1.0, h - .3); recorte(L, [(x + (.34 + .16 * math.sin(k * 1.7 + i)) * math.cos(a) * (1 if abs(x) < w * .3 else .5), y + (.28 + .10 * math.cos(k * 2.3)) * math.sin(a)) for k, a in enumerate(np.arange(12) * math.pi / 6)], zf + .001 * i, "3A3550")
    if arte == "morango":
        for i, (x, y, e) in enumerate(((-.28 * w, h * .80, .52), (.24 * w, h * .66, .66), (-.22 * w, h * .50, .44))):
            recorte(L, [(x + e * math.sin(a) * (.95 + .10 * math.cos(a)), y - e * .12 + e * 1.1 * (math.cos(a) * .85 - .25 * abs(math.sin(a / 2)) + .1)) for a in np.linspace(0, 6.1, 20)], zf + .002, "E23B47"); [recorte(L, [(x + e * q, y + e * .82), (x + e * (q + .22), y + e * 1.18), (x + e * (q + .34), y + e * .74)], zf + .004, "4FA04A") for q in (-.50, -.16, .18)]; [recorte(L, [(x + e * a + .03 * math.cos(k), y + e * b + .05 * math.sin(k)) for k in np.arange(6)], zf + .005, "FFE08A") for a, b in ((-.3, .2), (.1, .35), (.35, .05), (-.05, -.1), (.12, -.45), (-.25, -.3))]
    if arte == "onda":
        for q, c in ((.36, cor2), (.29, "FFFFFF"), (.24, cor2)): x = np.linspace(-hw + .05, hw - .05, 24); recorte(L, [(a, .55) for a in x[::-1]] + [(a, h * q + .22 * math.sin(a * 2.4 + q * 9)) for a in x], zf + .002 + (.36 - q) * .02, c)
    if arte == "sol":
        for k in range(12): a = k * math.pi / 6; recorte(L, [(1.25 * math.cos(a - .11), h * .60 + 1.25 * math.sin(a - .11)), (1.75 * math.cos(a), h * .60 + 1.75 * math.sin(a)), (1.25 * math.cos(a + .11), h * .60 + 1.25 * math.sin(a + .11))], zf + .002, "FFD76A")
        recorte(L, arco((0, h * .60), 1.12, 0, 6.1, 22), zf + .003, "F58A2E"); recorte(L, arco((0, h * .60), .92, 0, 6.1, 22), zf + .004, "FFB04A"); [recorte(L, [(.10 * math.cos(a), h * .60 + .10 * math.sin(a)), (.82 * math.cos(a - .20), h * .60 + .82 * math.sin(a - .20)), (.82 * math.cos(a + .20), h * .60 + .82 * math.sin(a + .20))], zf + .005, "FFDE9A") for a in np.arange(8) * math.pi / 4]
    if arte == "listra":
        for k in range(5): x = -hw + (k + .5) * w / 5; recorte(L, [(x - w / 22, .6), (x + w / 22, .6), (x + w / 22, h - .06), (x - w / 22, h - .06)], zf + .002, cor2)
    porta(L, -w * .24, d / 2 + .02, "C4473E" if cor2 not in ("D8453F", "E2574C") else "2F8F86", 1.0, 1.85); vitrine(L, w * .22, d / 2 + .02, w * .40, 1.05); toldo(L, 0, 2.72, d / 2 + .05, w * .98, (cor2, "FFF6E4")); luzinha(L, (0, 2.1, d / 2 + 1.0), QUENTE, 4.2, 1.5)
    colunas = max(2, int(w / 1.55))
    if andares:
        for y in np.arange(3.9, h - .7, 1.85):
            for i in range(colunas):
                x = (i - (colunas - 1) / 2) * (w / colunas); s = (i * 7 + int(y * 3)) % 5
                if arte in ("morango", "sol") and h * .42 < y < h * .82 and s < 4: continue
                janela(L, x, y, d / 2 + .03, .66, .86, acesa=s != 0, moldura="FFF6E4")
                if s in (1, 3): L.caixa((x, y - .62, d / 2 + .20), (1.05, .20, .36), cor2, "m16_madeira", .04); [L.bola((x - .38 + .19 * q, y - .46, d / 2 + .26), .11, ("E4574C", "FFC64F", "E77FA8", "5DA644")[(q + s) % 4], "m16_comida", 8) for q in range(5)]
            for lado in (1, -1):
                for zz in (-d * .24, d * .24): janela(L, lado * (w / 2 + .03), y, zz, .60, .80, lado=lado * math.pi / 2, acesa=(int(y * 5) + (zz > 0) + lado) % 3 != 0, moldura="FFF6E4")
    L.placa((0, h + t * .30, hd * .72 + .08), w * .74); L.letreiro(nome, (0, 3.06, d / 2 + .10), .0088 * min(1.15, w / 3.2), "FFF6E4"); vaso(L, w * .5 + .28, d / 2 + .35, cor2)


def sardinha(em, ang, ob):
    """Lata de sardinha virada cinema: tampa enrolada faz o letreiro aceso."""
    L = Lugar(ob, em, ang); w, h, d = 5.0, 3.5, 2.6; n = 40; P = []
    for a in np.linspace(0, 2 * math.pi, n, False): e = 2 / 5; P.append((w / 2 * abs(math.cos(a)) ** e * (1 if math.cos(a) > 0 else -1), h / 2 + h / 2 * abs(math.sin(a)) ** e * (1 if math.sin(a) > 0 else -1)))
    def anel(k0, z0, k1, z1, cor, mat): V = [roda((x * k, h / 2 + (y - h / 2) * k, z), em, ang) for k, z in ((k0, z0), (k1, z1)) for x, y in P]; poe(ob, mat, V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], hexa(cor), True)
    anel(1, -d / 2, 1, d / 2, "E8B23E", "m16_metal"); [anel(1.015, z, 1.015, z + .10, "C98A28", "m16_metal") for z in (-.8, 0, .8)]; anel(1.0, d / 2, 1.05, d / 2 + .06, "F6E3B0", "m16_metal"); anel(1.05, d / 2 + .06, .93, d / 2 + .06, "F6E3B0", "m16_metal"); anel(.93, d / 2 + .06, .90, d / 2 - .55, "B4392F", "m16_metal")
    recorte(L, [(x * .92, h / 2 + (y - h / 2) * .92) for x, y in P], d / 2 - .50, "7E2430", "m16_pano")
    for i in range(9): x = -w * .40 + i * w * .10; L.caixa((x, h * .52, d / 2 - .42 + .05 * (i % 2)), (w * .10, h * .74, .10), ("C93A3E", "A92C34")[i % 2], "m16_pano", .04)                              # cortina
    for s in (-1, 1): L.torno([(.05, 0), (.42, .5), (.46, 1.1), (.22, 1.8), (.42, 2.15), (.02, 1.95)], (s * .85, .55, d / 2 - .22), "7FA9C4", "m16_metal", 16, None, oval=(.5, .35)); L.bola((s * .85 + .0, 1.20 + .1, d / 2 - .02), .10, "FFFFFF", "m16_plastico", 10); L.bola((s * .85, 1.30, d / 2 + .06), .05, "1C1A22", "m16_plastico", 8)      # duas sardinhas no palco
    q = np.linspace(0, 5.2 * math.pi, 60); R = .50 - .022 * q; V = [roda((x, h + .42 + r * math.sin(a), d / 2 - .5 + r * math.cos(a)), em, ang) for r, a in zip(R, q) for x in (-w * .44, w * .44)]; poe(ob, "m16_metal", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(59)] + [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(59)], hexa("F2D48A"), False)
    L.caixa((0, h + 1.62, d / 2 - .30), (w * .92, 1.10, .30), "1F2B5E", "m16_plastico", .10); L.letreiro("CINE SARDINHA", (0, h + 1.62, d / 2 - .10), .0098, "FFE7A0"); [L.bola((-w * .43 + i * w * .86 / 15, h + 1.62 + s * .46, d / 2 - .10), .075, "FFD36A" if (i + (s > 0)) % 2 else "FF8A5A", "m18_led", 8) for i in range(16) for s in (1, -1)]
    [L.caixa((0, .10 + .10 * k, d / 2 + .65 - .22 * k), (3.0 - .4 * k, .14, .5), "F6E7C6", "m16_plastico", .04) for k in range(3)]; luzinha(L, (0, 2.2, d / 2 + .9), "FFC46A", 5.0, 2.0)


def mel(em, ang, ob, r=1.75, h=4.6):
    """Pote de mel que brilha por dentro: a lanterna do bairro."""
    L = Lugar(ob, em, ang); L.torno([(r * .82, 0), (r * .96, .14), (r * 1.03, h * .35), (r, h * .78), (r * .80, h * .90), (r * .78, h * .97)], (0, 0, 0), "FFA51E", "m18_mel", 44); L.torno([(r * .92, h * .93), (r * .95, h * .95), (r * .95, h * 1.10), (r * .88, h * 1.14), (.02, h * 1.15)], (0, 0, 0), "C93A3E", "m16_pano", 44, onda=(.05, 11, lambda y: 1.0 if y < h * 1.0 else .4)); L.torno([(r * .82, h * .905), (r * .86, h * .925), (r * .82, h * .945)], (0, 0, 0), "F6E7C6", "m16_pano", 30, tampa=False)
    a = np.linspace(-.80, .80, 20); V = [(math.sin(b) * (r * 1.04 + .03), y, math.cos(b) * (r * 1.04 + .03)) for b in a for y in (h * .50, h * .78)]; poe(ob, PAPEL, [roda(v, em, ang) for v in V], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(19)], hexa("FFF3D6"), True); L.letreiro("MEL", (0, h * .64, r * 1.04 + .07), .0125, "B4551C")
    porta(L, 0, r * .98, "7E4A2A", .95, 1.65); L.tubo([(r * .4, h * 1.12, 0), (r * .75, h * 1.42, .2), (r * 1.25, h * 1.72, .3)], .10, "B07A4C", "m16_madeira", 10); [L.torno([(.18, 0), (.42, .07), (.18, .14)], (r * (1.18 + .055 * k), h * (1.68 + .037 * k), .28 + .01 * k), "C98A4C", "m16_madeira", 14, giro(-.75, "z")) for k in range(5)]; luzinha(L, (0, 1.9, r + 1.2), "FF9E2E", 6.0, 2.6)


def queijaria(em, ang, ob):
    """Cunha de queijo de tres andares: cada buraco e uma janela acesa."""
    L = Lugar(ob, em, ang); w, d, h = 4.6, 3.6, 5.6; hw, hd = w / 2, d / 2; V = [(-hw, 0, hd), (hw, 0, hd), (hw, 0, -hd), (-hw, 0, -hd), (-hw, h, hd), (hw, h * .46, hd), (hw, h * .46, -hd), (-hw, h, -hd)]
    poe(ob, "m16_queijo", [roda(v, em, ang) for v in V], [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], hexa("F6B93A"), False); poe(ob, "m16_casca", [roda(v, em, ang) for v in ((-hw - .1, h + .02, hd + .12), (hw + .12, h * .46 + .0, hd + .12), (hw + .12, h * .46 + .0, -hd - .1), (-hw - .1, h + .02, -hd - .1), (-hw - .1, h + .26, hd + .12), (hw + .12, h * .46 + .24, hd + .12), (hw + .12, h * .46 + .24, -hd - .1), (-hw - .1, h + .26, -hd - .1))], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], hexa("D8453F"), False)
    for x, y, r in ((-1.45, 4.1, .46), (-.35, 3.45, .36), (-1.5, 2.75, .34), (.75, 2.75, .40), (-.45, 2.35, .24), (1.65, 1.95, .27)): L.torno([(r * 1.16, 0), (r * 1.16, .10), (r * .98, .12), (r * .98, .02)], (x, y, hd - .02), "E09A24", "m16_queijo", 24, giro(math.pi / 2, "x"), tampa=False); L.torno([(r, 0), (r, .03), (.01, .04)], (x, y, hd), "FFD98A", "m16_janela", 22, giro(math.pi / 2, "x")); L.caixa((x, y, hd + .06), (.05, r * 1.9, .05), "FFF6E4", "m16_plastico", .01); L.caixa((x, y, hd + .06), (r * 1.9, .05, .05), "FFF6E4", "m16_plastico", .01)
    porta(L, -1.2, hd, "2F8F86", .95, 1.65); vitrine(L, .85, hd, 1.7, .85, .70); toldo(L, .85, 2.12, hd + .02, 2.2, ("D8453F", "FFF6E4"), .75, 6); L.letreiro("HOTEL QUEIJO", (-.2, 5.05, hd + .32), .0082, "FFF1C8"); L.caixa((-.2, 5.05, hd + .15), (2.9, .62, .22), "7E2C46", "m16_plastico", .08); L.tubo([(-1.5, 4.9, hd), (-1.5, 5.1, hd + .1)], .05, "7E8B94", "m16_metal", 6); luzinha(L, (0, 1.9, hd + 1.0), QUENTE, 4.5, 1.6); vaso(L, 2.55, hd + .3, "3E7FC1")


def padaria(em, ang, ob, r=1.7, h=3.7):
    """Copinho de iogurte com tampa de aluminio dobrada e colher de escorregador."""
    L = Lugar(ob, em, ang); L.torno([(r * .74, 0), (r * .78, .06), (r * .98, h), (r * 1.10, h + .02), (r * 1.10, h + .14), (r * .94, h + .14), (r * .90, h - .25), (.02, h - .22)], (0, 0, 0), "F2F0EA", "m16_plastico", 44); L.torno([(r * .795, .55), (r * .925, h * .86)], (0, 0, 0), "F08FB0", PAPEL, 44, tampa=False); L.torno([(r * .80, .55), (r * .845, h * .36)], (0, 0, 0), "D94A7C", PAPEL, 44, tampa=False, onda=(.012, 9, lambda y: 1.0)); L.torno([(r * .90, h - .18), (r * .55, h + .30), (r * .22, h + .75), (.02, h + .95)], (0, 0, 0), "FBE4EC", "m16_comida", 36, onda=(.10, 7, lambda y: 1.0)); L.bola((0, h + 1.05, 0), .34, "D92F3C", "m18_calda", 18)
    G = giro(-.75, "x"); L.torno([(r * 1.12, 0), (r * 1.14, .05), (.02, .07)], (0, h + 1.05, -r * .72), "E4EAF0", "m16_metal", 44, G, onda=(.03, 24, lambda y: 1.0)); porta(L, 0, r * .84, "3E7FC1", .95, 1.65); [vitrine(L, s * r * .56, r * .62, .62, .72, .80) for s in ()]
    [janela(L, s * r * .66, h * .32, r * .60, .55, .66, s * .85, True, "FFF6E4") for s in (1, -1)]; [janela(L, math.sin(q) * r * .93, h * .66, math.cos(q) * r * .93, .50, .60, q, True, "FFF6E4") for q in (-.95, .95)]; toldo(L, 0, 2.30, r * .84, 2.0, ("D94A7C", "FFF6E4"), .8, 7); L.letreiro("IOGURTERIA", (0, h * .80, r * .97), .0078, "FFFFFF"); luzinha(L, (0, 1.8, r + 1.0), QUENTE, 4.2, 1.5); vaso(L, 1.35, r + .15, "F2A93B"); vaso(L, -1.35, r + .15, "3E7FC1", .85)


def ovo18(em, ang, r, cor, chapeu, pint, ob):
    K.ovo(em, ang, r, cor, chapeu, ob); L = Lugar(ob, em, ang); f = lambda a: r * math.cos(a) * (1 - .10 * math.sin(a)); y0 = r * 1.22; rr = np.random.default_rng(int(r * 100))
    for i in range(16): a, b = rr.uniform(-.55, .45), rr.uniform(0, 6.28); q = f(a) * 1.0; L.bola((q * math.cos(b), y0 + r * 1.28 * math.sin(a), q * math.sin(b)), .17 * rr.uniform(.7, 1.3), pint, "m16_casca", 10, (1, 1, 1)) if abs(math.sin(b) - 1) > .25 else None
    luzinha(L, (0, 1.7, r + 1.1), QUENTE, 4.0, 1.3); vaso(L, r * 1.05, r * 1.05, "D94A7C", .9)


def pudim(em, ang, ob):
    """Prefeitura-pudim: calda escorrendo, relogio, cereja e escadaria. Fecha o fundo da rua."""
    L = Lugar(ob, em, ang); L.torno([(3.6, 0), (4.7, .30), (4.9, .52), (4.75, .56), (3.4, .34), (.02, .32)], (0, 0, 0), "F7F1E6", "m16_ceramica", 60); L.torno([(3.95, .40), (4.0, .47), (3.1, .50), (.02, .5)], (0, 0, 0), "A8501C", "m18_calda", 48, onda=(.07, 7, lambda y: 1.0)); H = 4.7
    L.torno([(3.25, .45), (3.28, .65), (2.95, 2.4), (2.55, H - .3), (2.40, H - .06), (2.1, H + .03), (1.0, H - .02), (.02, H - .05)], (0, 0, 0), "FFCB62", "m18_pudim", 60, onda=(.030, 20, lambda y: 1.0 if y < H - .4 else .4))
    n = 60; an = np.arange(n) * 2 * np.pi / n; pin = [max(0, math.sin(a * 5 + .6)) ** 3 * (1.0 + .9 * math.sin(a * 2.3 + 1)) + .25 for a in an]; V = [(2.44 * k * math.cos(a), y, 2.44 * k * math.sin(a)) for k, y in ((.02, H + .08), (.55, H + .09), (.92, H + .06)) for a in an]; V += [((2.52 + .30 * u * p * .55) * math.cos(a), H - .06 - p * u * 1.7, (2.52 + .30 * u * p * .55) * math.sin(a)) for u in (.0, .4, .75, 1.0) for a, p in zip(an, pin)]
    poe(ob, "m18_calda", [roda(v, em, ang) for v in V], [((i + 1) * n + j, i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n)[::-1] for i in range(6) for j in range(n)] + [((i + 1) * n + j, i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for i in range(6) for j in range(n)], hexa("9A3F12"), True)
    L.bola((0, H + .75, 0), .72, "D92F3C", "m18_calda", 26); L.tubo([(0, H + 1.35, 0), (.15, H + 1.95, 0), (.62, H + 2.4, .1)], .07, "5DA644", "m16_comida", 8); zf = 2.92
    L.torno([(.88, 0), (.88, .16), (.76, .18), (.02, .18)], (0, 3.35, 2.50), "FFF6E4", "m16_ceramica", 36, giro(math.pi / 2, "x")); [L.caixa((.60 * math.sin(a), 3.35 + .60 * math.cos(a), 2.71), (.06, .13, .04), "3A2A3E", "m16_plastico", .01, giro(-a, "z")) for a in np.arange(12) * math.pi / 6]; L.caixa((.13, 3.55, 2.73), (.07, .50, .04), "C93A3E", "m16_plastico", .02, giro(-.55, "z")); L.caixa((-.14, 3.42, 2.74), (.07, .36, .04), "3A2A3E", "m16_plastico", .02, giro(1.1, "z"))
    porta(L, 0, 3.12, "8E2F3E", 1.35, 1.9); [L.torno([(.24, 0), (.18, .12), (.16, 2.2), (.25, 2.35)], (s * 1.10, .42, 3.45), "FFF6E4", "m16_ceramica", 16) for s in (1, -1)]; L.caixa((0, 2.92, 3.42), (2.9, .30, .85), "FFF6E4", "m16_ceramica", .08); L.letreiro("PREFEITURA", (0, 2.92, 3.87), .0062, "8E2F3E"); [L.caixa((0, .08 + .12 * k, 5.35 - .42 * k), (3.4 - .3 * k, .16, .6), ("F6E7C6", "EBD5A4")[k % 2], "m18_biscoito", .05) for k in range(4)]
    [janela(L, math.sin(q) * 2.98, 1.75, math.cos(q) * 2.98, .62, .85, q, True, "FFF6E4") for q in (-1.05, -.62, .62, 1.05)]; luzinha(L, (0, 2.2, 5.2), "FFC46A", 6.0, 1.3)


def brocolis(em, e, ob, sem=0):
    r = np.random.default_rng(sem); x, y, z = em; tubo(ob, [(x, y, z), (x + .05, y + .8 * e, z), (x, y + 1.6 * e, z)], [.34 * e, .28 * e, .38 * e], "A9CF72", "m16_comida", 12); [tubo(ob, [(x, y + 1.0 * e, z), (x + .55 * e * math.cos(a), y + 1.75 * e, z + .55 * e * math.sin(a))], [.17 * e, .24 * e], "9CC565", "m16_comida", 8) for a in np.arange(4) * 1.57 + sem]
    for i in range(30): a = i * 2.4; q = 1.0 * math.sqrt((i + .5) / 30); bola(ob, (x + q * e * math.cos(a), y + (2.0 + .85 * math.sqrt(1 - .85 * q * q)) * e, z + q * e * math.sin(a)), (.36 + .10 * r.random()) * e, ("3F8E46", "52A650", "2F7A3E")[i % 3], "m16_comida", 9)


def poste18(em, ang, ob="S_18_rua", cor="FF9E2E"):
    """Cenoura fincada com rodela de fruta acesa pendurada."""
    L = Lugar(ob, em, ang); L.torno([(.05, 0), (.13, .22), (.18, 1.0), (.23, 2.0), (.28, 2.85), (.24, 3.08), (.10, 3.15), (.02, 3.15)], (0, 0, 0), "F2792B", "m16_casca", 20, onda=(.05, 5, lambda y: abs(math.sin(y * 6)))); [L.tubo([(0, 3.05, 0), (.18 * math.cos(q), 3.5, .18 * math.sin(q)), (.50 * math.cos(q), 3.75 + .16 * (i % 2), .50 * math.sin(q))], [.055, .05, .015], "4FA04A", "m16_comida", 7) for i, q in enumerate(np.arange(8) * .785)]
    L.tubo([(0, 2.70, .10), (0, 3.02, .55), (0, 2.92, .92)], .04, "4A4E66", "m16_metal", 8); L.tubo([(0, 2.92, .92), (0, 2.62, .92)], .015, "4A4E66", "m16_metal", 5); rodela(ob, roda((0, 2.18, .92), em, ang), .42, cor, ang); luzinha(L, (0, 2.1, 1.1), cor, 4.2, 1.2)


def rodela(ob, em, r, cor, ang=0, tomba=0):
    """Rodela de fruta citrica acesa por dentro (vitral)."""
    L = Lugar(ob, em, ang); g = giro(math.pi / 2 + tomba, "x"); c = mistura(cor, "FFFFFF", .55); cx = "%02x%02x%02x" % tuple(int(q * 255) for q in c)
    L.torno([(r * .93, -.07 * r - .02), (r, -.05 * r), (r, .05 * r), (r * .93, .07 * r + .02), (r * .88, .05 * r), (r * .88, -.05 * r)], (0, 0, 0), cor, "m16_casca", 32, g, tampa=False); L.torno([(r * .90, -.03 * r), (r * .90, .03 * r)], (0, 0, 0), cx, "m18_vitral", 32, g)
    for i in range(9):
        a0, a1 = i * 2 * math.pi / 9 + .07, (i + 1) * 2 * math.pi / 9 - .07; am = (a0 + a1) / 2; P = [(.13 * r * math.cos(am), .13 * r * math.sin(am))] + [(.82 * r * math.cos(a), .82 * r * math.sin(a)) for a in np.linspace(a0, a1, 7)]
        for s in (1, -1): V = [roda(tuple(g @ A([x, s * .055 * r, y])), em, ang) for x, y in P]; f = tuple(range(8)); poe(ob, "m18_vitral", V, [f, f[::-1]], hexa(cor), False)


def varal(a, b, folga, n, ob, cores=("FFC24A", "FF7A5A", "8EDB6A", "FF9ECb".upper(), "FFE39A")):
    """Fio de luzinhas cruzando a rua."""
    a, b = A(a, float), A(b, float); P = [a * (1 - u) + b * u - A([0, folga * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, n * 2 + 1)]; tubo(ob, P, .022, "2A2A44", "m16_borracha", 5)
    for i in range(1, n * 2, 2): p = P[i]; bola(ob, p - A([0, .16, 0]), .125, cores[(i // 2) % len(cores)], "m18_led", 10, (1, 1.15, 1)); torno(ob, [(.05, 0), (.06, .07), (.02, .08)], tuple(p - A([0, .06, 0])), "3A3A58", "m16_metal", 8)


def carro(em, ang, ob="S_18_rua"):
    """Carrinho de caixinha de suco com rodas de biscoito."""
    L = Lugar(ob, em, ang); L.caixa((0, .78, 0), (1.25, .80, 2.5), "2FA6A0", PAPEL, .12); L.caixa((0, 1.42, -.25), (1.12, .66, 1.35), "F6E7C6", PAPEL, .12); L.caixa((0, 1.45, .44), (.94, .46, .06), "FFD98A", "m16_janela", .02); [L.caixa((s * .57, 1.45, -.25), (.05, .42, 1.0), "FFD98A", "m16_janela", .02) for s in (1, -1)]
    for s in (1, -1):
        for z in (.82, -.82): L.torno([(.40, -.12), (.43, 0), (.40, .12), (.02, .13)], (s * .66, .40, z), "B9743A", "m18_biscoito", 22, giro(-s * math.pi / 2, "z")); L.bola((s * .80, .40, z), .13, "FFF1D0", "m16_plastico", 10)
        L.bola((s * .40, .86, 1.24), .19, "FFF3C8", "m18_led", 14); L.torno([(.21, 0), (.23, .04), (.21, .08)], (s * .40, .86, 1.20), "E8E2D4", "m16_metal", 18, giro(math.pi / 2, "x"), tampa=False)
    L.tubo([(-.42, 1.72, -.6), (-.42, 2.45, -.6), (-.10, 2.85, -.45)], .07, "E2574C", "m16_plastico", 10); L.caixa((0, .52, 1.30), (1.15, .16, .14), "E8E2D4", "m16_metal", .05); recorte(L, arco((0, .78), .22, 0, 6.1, 16), 1.262, "F58A2E")


def quitanda(em, ang, ob="S_18_rua"):
    L = Lugar(ob, em, ang); L.caixa((0, .52, 0), (2.5, 1.0, 1.0), "B9743A", "m16_madeira", .05); toldo(L, 0, 2.75, -.42, 2.9, ("D8453F", "FFF6E4", "2F8F86", "FFF6E4"), 1.35, 8); [L.tubo([(s * 1.2, .2, -.42), (s * 1.2, 2.75, -.42)], .06, "8D5B34", "m16_madeira", 8) for s in (1, -1)]; [L.tubo([(s * 1.2, .8, .42), (s * 1.2, 2.24, .80)], .045, "8D5B34", "m16_madeira", 8) for s in (1, -1)]
    for k, (cor, mt) in enumerate((("E4423C", "m16_casca"), ("7DBB3C", "m16_casca"), ("F58A2E", "m16_casca"), ("8A4FA8", "m16_casca"))):
        x = -.90 + k * .60; L.caixa((x, 1.12, .12), (.54, .24, .72), "D9A05A", "m16_madeira", .03); [L.bola((x - .16 + .16 * (i % 3), 1.30 + .09 * (i // 6), -.12 + .17 * (i // 3 % 3)), .105, cor, mt, 9) for i in range(9)]
    L.letreiro("QUITANDA", (0, 2.50, .96), .0050, "8E2F3E"); luzinha(L, (0, 2.0, .9), QUENTE, 3.6, 1.2)


def rua18():
    R = "S_18_rua"; r = np.random.default_rng(8); grade("S_18_piso", lambda u, v: (11.6 - 23.2 * u, .02, -25.5 + 39.2 * v), 24, 40, "5FA8C8", "m18_vidro", False)
    for i, z in enumerate(np.arange(-20.5, 12.9, .82)):                       # paralelepipedo de biscoito, meio torto, com vao de geada
        for x in np.arange(-2.94, 3.0, .98):
            x += .49 * (i % 2) - .24
            if math.hypot(x, z + 1.0) < 3.15 or abs(x) > 3.2: continue
            if r.random() < .045: continue
            caixa("S_18_piso", (x + r.uniform(-.03, .03), .030 + r.uniform(0, .018), z + r.uniform(-.03, .03)), (.89, .07, .73), ("D08A48", "BE763A", "DDA05C", "C9824A")[int(r.random() * 4)], "m18_biscoito", .035, giro(r.uniform(-.05, .05)))
    a = np.linspace(0, 2 * np.pi, 97)
    for r0, r1, c, m, y in ((0, 2.85, "7DB83A", "m18_kiwi", .066), (2.85, 3.04, "8A5A34", "m16_casca", .070)): poe("S_18_piso", m, [(q * math.cos(b), y, -1.0 + q * math.sin(b)) for b in a for q in (max(r0, .001), r1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(96)], hexa(c), False)
    for s in (1, -1):                                                        # meio-fio de wafer e canteiro de acucar
        for i, z in enumerate(np.arange(-20.3, 12.8, 1.35)):
            if abs(z + 1) < 2.2: continue
            caixa(R, (s * 3.52, .13, z), (.40, .22, 1.27), ("F7DDB0", "E2574C", "F7DDB0", "8E5A34")[i % 4], "m18_biscoito", .07)
    for x, z, an in ((-3.6, 6.9, 1.57), (3.6, 7.5, -1.57), (-3.6, -2.2, 1.57), (3.6, -1.6, -1.57), (-3.4, -11.0, .9), (3.4, -11.0, -.9)): poste18((x, Y, z), an, cor=("FF9E2E", "B6E03A", "FF6E5A")[int(abs(z)) % 3])
    carro((2.5, Y, -6.9), .30); quitanda((-3.5, Y, -7.0), 1.05)
    for x, z, an in ((-3.3, 2.3, 1.4), (3.3, 3.2, -1.4)): L = Lugar(R, (x, Y, z), an); L.caixa((0, .44, 0), (1.9, .20, .62), "F6B93A", "m16_queijo", .07); L.caixa((0, .88, -.27), (1.9, .62, .15), "F6B93A", "m16_queijo", .06); [L.caixa((s * .70, .18, 0), (.22, .36, .52), "D9922A", "m16_queijo", .05) for s in (1, -1)]
    L = Lugar(R, (3.1, Y, 11.4), -2.4); L.torno([(.30, 0), (.34, .06), (.34, 1.05), (.26, 1.25), (.02, 1.34)], (0, 0, 0), "D8453F", "m16_metal", 24); L.caixa((0, .98, .33), (.34, .06, .06), "3A2A3E", "m16_plastico", .02)                                  # caixa de correio
    for i in range(150):                                                     # miudezas coloridas pelo chao
        x, z = r.uniform(-8.5, 8.5), r.uniform(-15, 12.5); q = i % 6; e = .07 + .07 * r.random()
        if math.hypot(x, z + 1) < 2.6 and q not in (1, 2): continue
        if q == 0: bola(R, (x, .07 + e * .95, z), e * 1.2, ("7DBB3C", "E4423C")[i % 2], "m16_casca", 10)
        elif q == 1: caixa(R, (x, .10, z), (e * 1.5, .06, e * 1.1), "C98A4C", "m18_biscoito", .02, giro(r.random() * 3))
        elif q == 2: tubo(R, [(x, .11, z), (x + e * 2 * math.cos(i), .11, z + e * 2 * math.sin(i))], .034, ("F06A8A", "4FB4E0", "FFD04A", "FFFFFF", "9B6AD8")[i % 5], "m16_plastico", 7)
        elif q == 3: torno(R, [(e * 2.0, 0), (e * 1.8, .03), (e * 1.0, .055), (.01, .06)], (x, .072, z), "BFE6FF", "m16_vidrop", 14, None, (1, .8))
        elif q == 4: caixa(R, (x, .07 + e * .6, z), (e * 1.7, e * 1.3, e * 1.5), "BFE6FF", "m16_gelo", .03, giro(r.random() * 3))
        else: bola(R, (x, .07 + e * .5, z), e * .75, "FFFFFF", "m16_comida", 8, (1, .7, 1))
    for i in range(30):                                                      # neve fofa encostada nas paredes
        s = 1 if i % 2 else -1; z = -22 + i * 1.15; e = r.uniform(.9, 1.9); bola("S_18_casca", (s * r.uniform(10.2, 11.2), .0, z), e, "DCEBFF", "m16_comida", 16, (1.1, .55, 1.3))


def casca18():
    """Paredes, prateleira de cima, teto com rodelas acesas, estalactites e varais."""
    F = "S_18_casca"; T = "S_18_teto"; W = 11.6; grade(F, lambda u, v: (-W + 2 * W * u, -1 + 22 * v, -25.5), 24, 22, "2E6FA8", "m18_parede", False)
    for s in (1, -1):
        grade(F, lambda u, v: (s * W, -1 + 22 * (v if s > 0 else 1 - v), -25.5 + 39 * u), 38, 22, "2B6AA6", "m18_parede", False)
        for y in (6.2, 12.6): caixa(F, (s * (W - .25), y, -6), (.5, .55, 38), "7FC4E0", "m16_plastico", .16)
        for z in np.arange(-22, 13, 4.4): caixa(F, (s * (W - .12), 10, z), (.35, 21, .8), "3A7DB8", "m18_parede", .15)
    for x in np.arange(-10, 11, 2.5): caixa(F, (x, 10, -25.3), (.5, 21, .45), "3A7DB8", "m18_parede", .18)
    for i in range(6): caixa(F, (-2.75 + i * 1.1, 17.2, -25.0), (.7, 2.4, .35), "1B3E74", "m16_plastico", .12)
    caixa(T, (0, 20.4, -6), (2 * W, .5, 39), "3E86C4", "m18_parede", .1); [caixa(T, (0, 20.0, z), (2 * W, .42, .55), "8FD0E8", "m16_plastico", .14) for z in np.arange(-22, 13, 3.4)]
    caixa(T, (0, 19.75, 5.0), (6.2, .55, 2.0), "EAF6FF", "m16_plastico", .2); caixa("luz18", (0, 0, 0), (5.6, .30, 1.5), "FFF3D0", "m18_led", .12)
    r = np.random.default_rng(6)
    for i in range(60): x, z, h = r.uniform(-11, 11), r.uniform(-24, 12.5), r.uniform(.4, 1.7) * (1.5 if i % 5 == 0 else 1); torno(T, [(.02, -h), (.10, -h * .55), (.24, 0)], (x, 20.15, z), "C6EBFF", "m16_gelo", 8)
    for x, z, y, e, c in ((-3.6, 6.5, 12.6, 1.45, "FF9A2A"), (4.0, 2.5, 13.6, 1.25, "B6E03A"), (-.6, -2.5, 14.6, 1.7, "FF6E5A"), (-5.8, -5.5, 13.0, 1.2, "FFD23A"), (5.4, -8.5, 14.0, 1.5, "FF9A2A"), (-1.8, -13, 15.0, 1.4, "B6E03A"), (6.4, 9.4, 14.4, 1.0, "FF6E5A")): tubo(T, [(x, 20.2, z), (x, y + e, z)], .035, "2A2A44", "m16_borracha", 5); rodela(T, (x, y, z), e, c, .5 * math.sin(x * 3), .12)
    for a, b, f, n in (((-5.2, 5.6, 9.0), (4.9, 5.4, 7.0), .9, 13), ((-4.8, 5.8, 3.4), (4.8, 6.6, 1.6), 1.0, 13), ((-4.8, 6.6, -2.6), (4.8, 5.8, -3.8), 1.0, 13), ((-4.8, 5.6, -8.0), (4.8, 6.2, -9.2), .9, 12)): varal(a, b, f, n, "S_18_teto")


def gigantes18():
    G = "S_18_fundo"
    L = Lugar(G, (0, Y, 0)); L.torno([(1.5, 0), (1.65, .2), (1.65, 7.4), (1.5, 8.3), (.72, 10.2), (.68, 10.8), (.85, 10.82), (.85, 11.7), (.45, 11.9), (.28, 13.2), (.02, 13.3)], (-8.6, 0, -21.0), "D8322F", "m16_plastico", 40); L.torno([(1.68, 2.2), (1.68, 6.2)], (-8.6, 0, -21.0), "FFF1D0", PAPEL, 40, tampa=False); MAPA["letreiros"].append(["MOLHO", -8.6, 4.3, -19.25, 0, .013, "C93A3E"])
    L.torno([(1.4, 0), (1.55, .2), (1.55, 8.0), (.9, 9.8), (.62, 10.4), (.62, 11.5), (.75, 11.5), (.75, 12.4), (.02, 12.5)], (8.8, 0, -21.5), "3FA9D8", "m16_vidrop", 36); L.torno([(1.58, 3.0), (1.58, 6.0)], (8.8, 0, -21.5), "F6E7C6", PAPEL, 36, tampa=False)
    for i in range(38): a, y = i * 2.4, (i % 19) / 19; q = 1.55 * math.sqrt(1 - .75 * y) * (.6 + .4 * ((i * 7) % 5) / 4); bola(G, (9.3 + q * math.cos(a), .5 + 3.0 * y, -14.6 + q * math.sin(a)), .54, ("7B3FA0", "9556BE", "66308C")[i % 3], "m16_casca", 14)
    for x, z, e in ((-9.6, -15.5, 1.5), (-9.9, -12.8, 1.1), (9.9, -11.4, .95), (-9.7, 12.0, 1.0), (9.9, 1.2, .9), (-10.0, 1.0, 1.05), (10.0, 7.0, 1.0)): brocolis((x, .0, z), e, G, int(abs(z)))
    for x, z, e in ((-9.8, -8.8, 1.0), (9.7, -4.6, .9)): torno(G, [(.02, 0), (.55 * e, .35 * e), (1.0 * e, 1.5 * e), (.92 * e, 2.1 * e), (.35 * e, 2.4 * e), (.02, 2.42 * e)], (x, .02, z), "E4323C", "m16_morango", 24); [tubo(G, [(x, 2.4 * e, z), (x + .7 * e * math.cos(a), 2.5 * e, z + .7 * e * math.sin(a)), (x + 1.05 * e * math.cos(a), 2.2 * e, z + 1.05 * e * math.sin(a))], [.16, .13, .02], "4FA04A", "m16_comida", 6) for a in np.arange(6) * 1.05]


def porta18():
    """Porta: origem na dobradica, folha para -x, prateleiras para dentro (-z)."""
    P = "porta18"; w, h, y0 = 22.6, 25.0, 10.2; L = Lugar(P, (0, 0, 0)); L.caixa((-w / 2, y0, 1.0), (w + .3, h, 1.8), "E9F1F6", "m16_plastico", .5); L.caixa((-w / 2, y0, -.05), (w - 1.6, h - 2.2, .5), "3A7DB8", "m18_parede", .3); L.caixa((-w / 2, y0, .02), (w - .5, h - 1.0, .35), "9FB8C8", "m16_borracha", .2)
    cores = ("D8322F", "F6B93A", "4FA04A", "3FA9D8", "F08FB0", "F7F1E6", "F2792B", "7B3FA0"); r = np.random.default_rng(1)
    for j, y in enumerate((-1.0, 6.4, 13.4)):
        L.caixa((-w / 2, y, -1.55), (w - 2.4, .5, 2.7), "7FC4E0", "m16_vidrop", .15); L.caixa((-w / 2, y + 1.25, -2.85), (w - 2.4, 1.5, .28), "A8DDF0", "m16_vidrop", .12); [L.caixa((x, y + 1.0, -1.6), (.35, 2.0, 2.6), "7FC4E0", "m16_plastico", .1) for x in (-1.6, -w + 1.6)]; x = -3.0; i = 0
        while x > -w + 2.4:
            k = (i * 3 + j) % 5; c = cores[(i * 5 + j * 3) % 8]; q = .85 + .25 * r.random(); t = .8 + .3 * r.random()
            if k == 0: L.torno([(q, 0), (q * 1.05, .15), (q * 1.05, 2.6 * t), (q * .42, 3.7 * t), (q * .40, 4.4 * t), (q * .52, 4.42 * t), (q * .52, 4.9 * t), (.02, 4.92 * t)], (x, y + .25, -1.5), c, "m16_plastico", 24); L.torno([(q * 1.07, .8), (q * 1.07, 2.1 * t)], (x, y + .25, -1.5), "FFF6E4", PAPEL, 24, tampa=False)
            elif k == 1: L.torno([(q * .95, 0), (q * 1.05, .12), (q * 1.05, 2.3 * t), (q * .85, 2.6 * t), (q * .85, 2.7 * t)], (x, y + .25, -1.5), c, "m16_geleia", 24); L.torno([(q * .93, 2.65 * t), (q * .95, 3.1 * t), (.02, 3.15 * t)], (x, y + .25, -1.5), "F6E3B0", "m16_metal", 28, onda=(.02, 22, lambda y: 1.0))
            elif k == 2: L.caixa((x, y + .25 + 1.9 * t, -1.5), (1.7, 3.8 * t, 1.5), c, PAPEL, .08); L.caixa((x, y + .25 + 4.1 * t, -1.5), (1.7, .5, .15), "FFF6E4", PAPEL, .05); recorte(L, arco((-x, y + 2.3 * t), .55, 0, 6.1, 18), .0, "FFF6E4") if False else L.bola((x, y + 2.2 * t, -2.25), .5, "FFF6E4", PAPEL, 14, (1, 1, .12))
            elif k == 3: L.torno([(q * .7, 0), (q * .75, .1), (q, 2.0 * t), (q * 1.08, 2.02 * t), (q * 1.08, 2.15 * t), (.02, 2.2 * t)], (x, y + .25, -1.5), c, "m16_plastico", 24)
            else: L.torno([(q * .9, 0), (q, .12), (q, 3.0 * t), (q * .8, 3.2 * t), (.02, 3.2 * t)], (x, y + .25, -1.5), c, "m16_metal", 26); L.torno([(q * 1.015, .7), (q * 1.015, 2.3 * t)], (x, y + .25, -1.5), "FFF6E4", PAPEL, 26, tampa=False)
            x -= 2.25 + .25 * r.random(); i += 1


def fora18():
    """Cozinha de manha cedo, longe e fora de foco."""
    G = "S_18_fora"; f = "m18_fundo"; cx = lambda c, t, cor, b=.8: caixa(G, c, t, cor, f, b)
    for s in (1, -1): caixa(G, (s * 13.0, 10, 14.0), (2.6, 60, 1.6), "E9F1F6", "m16_plastico", .5)
    caixa(G, (0, 22.4, 14.0), (28, 3.6, 1.6), "E9F1F6", "m16_plastico", .5); caixa(G, (0, -1.6, 14.0), (28, 2.6, 1.6), "E9F1F6", "m16_plastico", .5)
    cx((0, 100, 150), (420, 360, 2), "F2A65E"); [cx((x, 100, 148.4), (3.2, 360, .6), "EB9850", .1) for x in np.arange(-150, 151, 13)]; cx((0, -46, 80), (320, 2, 160), "9A5A3C")
    cx((-44, 44, 146), (74, 62, 3), "FFF3DC"); caixa(G, (-44, 44, 144.4), (66, 54, 1), "FFE9B0", "m18_janelao", .2); caixa(G, (-44, 26, 143.8), (66, 18, .6), "BFE6A8", "m18_janelao", .2); cx((-44, 44, 143), (3, 54, 1.4), "FFF3DC", .3); cx((-44, 44, 143), (66, 3, 1.4), "FFF3DC", .3); cx((-82, 44, 142), (12, 70, 3), "D8453F"); cx((-6, 44, 142), (12, 70, 3), "D8453F"); cx((-44, 78, 141), (92, 9, 4), "B4342F")
    cx((52, -16, 128), (110, 58, 40), "1F8A86"); cx((52, 15, 126), (116, 4, 46), "FFF1DC"); [cx((52 - 42 + i * 28, -16, 107), (24, 46, 2), "2AA39C", .8) for i in range(4)]; [cx((52 - 42 + i * 28 + 8, 0, 105.4), (2.4, 9, 1.6), "FFD98A", .5) for i in range(4)]
    cx((58, 66, 136), (96, 4, 18), "8D5B34"); q = Lugar(G, (0, 0, 0))
    for i, (x, c, h) in enumerate(((22, "D8322F", 13), (36, "FFF1D0", 18), (52, "3FA9D8", 11), (66, "F6B93A", 16), (82, "4FA04A", 12), (96, "F08FB0", 15))): q.torno([(5, 0), (6, 1), (6, h - 3), (4, h), (4, h + 1.5), (.1, h + 1.6)], (x, 68, 134), c, f, 20)
    q.torno([(7, 0), (9, 2), (9.4, 12), (8.4, 15), (2, 17), (2, 19), (.1, 19.4)], (34, 17, 122), "E2574C", f, 24); q.torno([(6, 0), (8, 10), (8.4, 10.4), (.1, 9.6)], (74, 17, 118), "FFF6E4", f, 24); [q.bola((74 + 4 * math.cos(a), 28.5, 118 + 4 * math.sin(a)), 4.2, c, f, 14) for a, c in ((0, "E4423C"), (2.1, "F58A2E"), (4.2, "7DBB3C"))]


# esquerda (da porta para o fundo) e direita; rua estreita: o quadro em pe so mostra 5 a 6 metros de cada lado
if __name__ == "__main__":
    sardinha((-6.0, Y, 9.0), 1.80, "S_18_a"); mel((-5.7, Y, 4.4), 1.55, "S_18_b"); caixinha((-6.1, Y, .2), 1.45, 3.2, 3.0, 8.4, "FFB7C9", "D94A7C", "MORANGO", "morango", "S_18_c"); queijaria((-6.2, Y, -4.6), 1.20, "S_18_d"); ovo18((-5.7, Y, -9.4), .85, 1.5, "BFE3E0", "7FC4BE", "FFF6E4", "S_18_e")
    caixinha((6.0, Y, 9.6), -1.85, 3.0, 3.0, 5.6, "FFE3A8", "F2792B", "SUCO", "sol", "S_18_f"); padaria((5.7, Y, 5.4), -1.60, "S_18_g"); caixinha((6.2, Y, .8), -1.45, 3.4, 3.0, 9.6, "35B5A8", "1F6E86", "INTEGRAL", "onda", "S_18_h"); K.pote((5.9, Y, -4.2), -1.15, 1.65, 4.7, "D8322F", "F6E3B0", "GELEIA", "S_18_i"); ovo18((5.7, Y, -9.0), -.85, 1.45, "F7C9A0", "E2574C", "C46A3A", "S_18_j")
    pudim((0, Y, -15.4), 0, "S_18_k"); caixinha((-5.2, Y, -19.6), .22, 3.4, 3.0, 12.4, "F7F3EA", "3E5FC1", "LEITE", "vaca", "S_18_l"); caixinha((5.0, Y, -19.8), -.22, 3.4, 3.0, 14.6, "E2574C", "8E2F3E", "TOMATE", "listra", "S_18_m"); caixinha((-.6, Y, -22.8), 0, 3.2, 2.6, 16.6, "9B7AD8", "5B3F9E", "UVA", "onda", "S_18_n")
    rua18(); casca18(); gigantes18(); porta18(); fora18(); K.soltas()
    for x, y, c, f in ((-6, 9.0, "FFB55E", 3.4), (5, 4.0, "FF8A5A", 2.6), (0, 15.5, "7FC8FF", 3.0), (7, 14, "FF9ECB", 2.4), (-8, 3.0, "8EDB9A", 2.0)): MAPA["lampadas"].append([x, y, 9.4, c, 9.0, f])
    exporta("cidade18"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + "/cidade18_mapa.json", "w")); print("lampadas", len(MAPA["lampadas"]))
