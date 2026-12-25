"""Lugares do motor longo V2.1 (episodio do tamanho das coisas): cozinha da familia e avenida. Usa as pecas de ../longo2/moveis.py sem altera-las."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../longo2")); from moveis import *
import moveis as M
R = random.Random(11)
CUBO = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def cx(p, t, n, rot=(0, 0, 0), bev=.012):                    # caixa sem quina macia fica de face reta: piso e parede com desenho certo
    o = M.cx(p, t, n, rot, bev)
    if not bev:
        for q in o.data.polygons: q.use_smooth = False
    return o


def caixas(l, n, bev=0):                                      # muitas caixas numa malha so: janela, moldura, faixa (rapido de montar e de desenhar)
    vs, fs = [], []
    for (x, y, z), (a, b, c) in l:
        k = len(vs); vs += [(x + a * (i - .5), y + b * (j - .5), z + c * (q - .5)) for i in (0, 1) for j in (0, 1) for q in (0, 1)]; fs += [tuple(k + i for i in f) for f in CUBO]
    o = malha(vs, fs, n, bev); import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    for p in o.data.polygons: p.use_smooth = bool(bev)
    return o


def casa(pa, ba, piso, cortina, faixa=.92):
    """casca de comodo com janela no fundo, porta na esquerda e corredor: mesma planta do quarto, outras cores e materiais"""
    X0, X1, Z0, Z1, H = -3.1, 3.1, -2.2, 2.5, 2.75; w = "liso:F8F0DF"; cx((0, -.05, .15), (6.2, .1, 4.7), piso, bev=0); cx((0, H + .05, .15), (6.4, .1, 4.9), "liso:F6EBD6", bev=0)
    def parede(a, b, fixo, eixo, furos):
        def bl(u0, u1, y0, y1, n, f=0, e=.12):
            if u1 - u0 < .01 or y1 - y0 < .01: return
            s = -1 if fixo < 0 else 1; c = fixo + s * (e / 2 - f); cx(((u0 + u1) / 2, (y0 + y1) / 2, c) if eixo == "x" else (c, (y0 + y1) / 2, (u0 + u1) / 2), (u1 - u0, y1 - y0, e) if eixo == "x" else (e, y1 - y0, u1 - u0), n, bev=.008 if f else 0)
        cortes = sorted({a, b, *[q for f in furos for q in f[:2]]})
        for u0, u1 in zip(cortes, cortes[1:]):
            f = next((f for f in furos if f[0] <= u0 and u1 <= f[1]), None)
            for y0, y1 in ([(0, H)] if not f else [(0, f[2]), (f[3], H)]):
                bl(u0, u1, y0, min(y1, faixa), ba); bl(u0, u1, max(y0, faixa), y1, pa)
                if y0 == 0 and y1 > .5: bl(u0, u1, 0, .12, w, .03); bl(u0, u1, faixa - .02, faixa + .04, w, .03)
            if not f or f[3] < H - .1: bl(u0, u1, H - .10, H, w, .05)
    parede(X0, X1, Z0, "x", [[.35, 1.95, 1.0, 2.25]]); parede(X0, X1, Z1, "x", []); parede(Z0 - .12, Z1 + .12, X1, "z", []); parede(Z0 - .12, Z1 + .12, X0, "z", [[-.35, .60, 0, 2.10]]); j, z = 1.15, Z0 - .04
    for a in ((j, 2.27, .06, 1.72, .10), (j, .98, .06, 1.80, .14)): cx((a[0], a[1], z + a[2]), (a[3], .09, a[4]), w)
    for x in (.33, 1.15, 1.97): cx((x, 1.62, z + (.06 if x != 1.15 else 0)), (.08, 1.28, .10), w)
    cx((j, 1.66, z), (1.6, .04, .05), w); cil((j, 2.42, Z0 + .13), .016, .016, 2.1, "metal:B98A4A", (0, 0, math.pi / 2)); pano(.12, 2.18, 1.98, 2.41, Z0 + .13, cortina, 15, .035)
    for zz in (-.39, .64): cx((X0, 1.05, zz), (.20, 2.14, .09), w)
    cx((X0, 2.14, .125), (.20, .10, 1.12), w); cx((-4.0, -.05, .2), (1.7, .1, 3.4), "piso:CF9259", bev=0); cx((-4.75, 1.35, .2), (.1, 2.8, 3.4), "parede:E9D3A6", bev=0)
    for zz in (-1.45, 1.85): cx((-4.0, 1.35, zz), (1.7, 2.8, .1), "parede:E9D3A6", bev=0)
    cx((-4.0, 2.75, .2), (1.7, .1, 3.4), "liso:F6EBD6", bev=0); cx((-4.67, 1.5, .15), (.03, .55, .42), "madeira:7A4A32"); cx((-4.655, 1.5, .15), (.02, .47, .34), "liso:8FC1C9"); LUZES.append(((-3.95, 2.66, .2), 1.4, 3.0, 9))


def la_fora():
    d = len(PECAS); cx((2, -.6, -9), (40, .1, 13), "folha:7DB356", bev=0)
    for i, (x, zz, r) in enumerate([(-1.5, -6, .8), (0, -6.6, 1.0), (1.3, -6, .75), (3.4, -6.4, 1.1), (4.8, -6, .8), (-3, -7, 1.2)]): bola((x, -.1, zz), r, "folha:" + ["4F9450", "3F8048"][i % 2], (1.15, .85, 1), .05)
    cx((3.3, .9, -11), (4.4, 3.4, 2), "parede:F4E6CB"); malha([(.8, 2.6, -9.7), (5.8, 2.6, -9.7), (5.8, 3.9, -11.2), (.8, 3.9, -11.2)], [(0, 1, 2, 3)], "liso:C9593A"); [cx((x, 1.2, -9.97), (.7, .9, .05), "liso:4F8FA6") for x in (2.2, 4.2)]; FORA.extend(PECAS[d:]); del PECAS[d:]


def cozinha():
    casa("liso:F2D79A", "azulejo:F7F1E2", "ladrilho:D79A72", "tecido:E4573D", 1.0); w, me, V1 = "liso:F8F0DF", "metal:C9CDD6", "madeira:2F8F86"
    # bancada: portas, tampo, pia embaixo da janela, fogao com coifa
    for x0, x1 in ((-2.95, -.80), (-.10, 1.98)):
        cx(((x0 + x1) / 2, .46, -1.90), (x1 - x0, .80, .56), V1); cx(((x0 + x1) / 2, .04, -1.92), (x1 - x0, .09, .48), "liso:3A2A34"); cx(((x0 + x1) / 2, .885, -1.885), (x1 - x0 + .02, .055, .64), "madeira:D89A58", bev=.014); n = round((x1 - x0) / .52); q = (x1 - x0) / n
        for i in range(n): xx = x0 + q * (i + .5); cx((xx, .37, -1.612), (q - .05, .54, .025), "madeira:38A399"); cx((xx, .755, -1.612), (q - .05, .16, .025), "madeira:38A399"); [cil((xx, y, -1.585), .016, .016, .11, "metal:E0B04E", (0, 0, math.pi / 2)) for y in (.60, .755)]
    cx((1.12, .915, -1.86), (.74, .02, .42), me, bev=.006); cx((1.12, .922, -1.86), (.62, .015, .32), "metal:7F8794", bev=.004); cil((1.12, 1.04, -2.06), .018, .018, .26, me); cil((1.12, 1.17, -1.98), .016, .016, .20, me, (math.pi / 2, 0, 0)); cil((1.12, 1.12, -1.89), .016, .016, .09, me)
    cx((-.45, .45, -1.88), (.66, .90, .60), "liso:F4EEE2", bev=.02); cx((-.45, .40, -1.575), (.52, .42, .02), "liso:2B2A3C", bev=.01); cil((-.45, .67, -1.55), .014, .014, .46, me, (0, 0, math.pi / 2)); cx((-.45, .912, -1.88), (.64, .02, .56), "liso:2B2A3C", bev=.006)
    [cil((-.45 + a, .93, -1.88 + b), .085, .085, .018, "metal:55566A") for a in (-.16, .16) for b in (-.13, .13)]; [cil((-.45 + a, .80, -1.572), .026, .026, .03, "liso:E4573D", (math.pi / 2, 0, 0)) for a in (-.21, -.07, .07, .21)]
    cx((-.45, 1.80, -2.0), (.74, .14, .40), me, bev=.02); cx((-.45, 2.25, -2.06), (.34, .84, .26), me, bev=.01); cil((-.29, 1.01, -2.0), .095, .105, .13, "metal:D8433B"); cil((-.29, 1.08, -2.0), .108, .108, .012, "metal:B93329"); bola((-.29, 1.10, -2.0), .018, "liso:2B2A3C", sub=2); cil((-.62, .975, -1.74), .11, .085, .05, "liso:33324A"); cil((-.62, .975, -1.56), .014, .014, .20, "liso:33324A", (math.pi / 2, 0, 0))
    # armario de cima, prateleira com potes, fatiadora de pao, vaso
    cx((-2.12, 1.86, -2.02), (1.60, .72, .34), V1); [cx((-2.65 + i * .53, 1.86, -1.84), (.48, .64, .025), "madeira:38A399") for i in range(3)]; [cil((-2.47 + i * .53, 1.62, -1.815), .015, .015, .10, "metal:E0B04E") for i in range(3)]
    for i, (c, k) in enumerate((("E4573D", 1.0), ("F0B93A", .86), ("3E7C86", .72))): cil((-1.30 + i * .19, .98 + .06 * k, -2.0), .075 * k, .075 * k, .16 * k, "liso:" + c); cil((-1.30 + i * .19, .98 + .15 * k, -2.0), .080 * k, .080 * k, .025, "madeira:B9793F")
    cx((-1.90, 1.01, -1.95), (.34, .20, .19), "metal:E26A4A", bev=.05); [cx((-1.90, 1.115, -1.95 + a), (.22, .012, .03), "liso:2B2A3C", bev=.002) for a in (-.04, .04)]; cx((-1.90, 1.15, -1.99), (.17, .10, .024), "liso:D9A15C", bev=.012)
    cx((-2.62, .945, -1.86), (.40, .05, .30), "madeira:B9793F"); bola((-2.70, 1.03, -1.84), .062, "liso:D8433B", sub=2); bola((-2.57, 1.03, -1.90), .06, "liso:7DB356", sub=2); bola((-2.60, 1.03, -1.77), .055, "liso:F0B93A", sub=2); planta(1.76, .91, -1.98, .46, "E4573D"); cil((.42, 1.03, -2.0), .05, .05, .20, "liso:8FC1C9"); [cil((.42 + a, 1.16, -2.0 + b), .007, .007, .20, "madeira:C98A4E", (b * 4, 0, -a * 5), 0, 8) for a, b in ((.02, 0), (-.02, .01), (0, -.02))]
    # geladeira redonda, imas, pinguim em cima
    G = 2.60; cx((G, .98, -1.74), (.86, 1.80, .74), "metal:D8433B", bev=.09); cx((G, 1.30, -1.352), (.80, 1.06, .05), "metal:E2503F", bev=.05); cx((G, .42, -1.352), (.80, .62, .05), "metal:E2503F", bev=.05); [cil((G - .33, y, -1.30), .018, .018, h, me) for y, h in ((1.12, .34), (.58, .22))]
    for a, b, c, t in ((.10, 1.55, "F0E4C8", .16), (.22, 1.28, "8FC1C9", .12), (-.06, 1.24, "F0B93A", .10)): cx((G + a, b, -1.322), (t, t * 1.2, .008), "liso:" + c, (0, 0, R.uniform(-.15, .15)), .002); bola((G + a, b + t * .5, -1.314), .016, "liso:3E7C86", sub=2)
    cil((G - .1, 1.97, -1.74), .16, .13, .16, "tecido:E8C98A"); planta(G + .2, 1.88, -1.70, .55, "F0E4C8")
    # relogio, quadros, prateleira da direita, aparador atras da camera
    cil((-1.05, 2.02, -2.17), .0, .0, .001, w); cil((3.06, 2.02, .1), .20, .20, .05, "madeira:7A4A32", (0, 0, math.pi / 2)); cil((3.03, 2.02, .1), .17, .17, .03, w, (0, 0, math.pi / 2)); cx((3.012, 2.07, .1), (.01, .11, .018), "liso:2B2A3C", bev=0); cx((3.012, 2.02, .06), (.01, .018, .09), "liso:2B2A3C", bev=0)
    cx((2.99, 1.72, 1.62), (.20, .035, .86), "madeira:B9793F"); [cil((2.99, 1.80, 1.32 + i * .2), .06, .07, .13, "liso:" + c) for i, c in enumerate(("E4573D", "F6EBD6", "3E7C86", "F0B93A"))]
    cx((.9, .44, 2.24), (1.9, .84, .46), "madeira:9C5F38", bev=.02); [cx((.9 + a, .44, 1.995), (.42, .70, .02), "madeira:B4713F") for a in (-.69, -.23, .23, .69)]; [cil((.45 + i * .26, 1.0, 2.40), .12, .12, .02, "liso:" + c, (1.35, 0, 0)) for i, c in enumerate(("F6EBD6", "8FC1C9", "F6EBD6", "E8A93A"))]; planta(1.70, .86, 2.24, .6, "3E7C86"); moldura_f(-1.2, 1.65); planta(-2.68, 0, 2.0, 1.15, "E4573D")
    # pendente sobre a mesa e lixeira
    cil((0, 2.58, .30), .008, .008, .34, "liso:2B2A3C"); cil((0, 2.34, .30), .27, .07, .17, "metal:2F8F86"); bola((0, 2.29, .30), .08, "luz:FFE7C0", sub=2); cil((-1.05, .20, -1.42), .13, .15, .38, "metal:F0B93A", bev=.01); la_fora()


# ------------------------------------------------------------------ avenida: corre no eixo z, predios dos dois lados, praca do edificio no fundo (z = -66)
TINTAS = "E8875C F2C66B 7FB6A8 E3D3B4 C95F52 8FA9D6 F0B08A 9CC27A D99AA8 E9DDBF 6FA7B8 EFC98E".split()


def arvore(x, z, k=1.0, cor="5BA257"):
    cil((x, .95 * k, z), .16 * k, .10 * k, 1.9 * k, "madeira:7A4F38", bev=0, lados=12); cx((x, .10, z), (1.3, .20, 1.3), "liso:CDBFA9", bev=.03); cx((x, .16, z), (1.08, .14, 1.08), "folha:6B4A36", bev=0)
    d = len(PECAS)
    for a, b, c, r in ((0, 2.6, 0, .95), (.55, 2.25, .3, .68), (-.55, 2.3, -.25, .70), (.1, 3.25, .1, .62)): bola((x + a * k, b * k, z + c * k), r * k, "folha:" + cor, (1, .88, 1), .07)
    FORA.extend(PECAS[d:]); del PECAS[d:]


def predio(s, z0, z1, h, cor, i):
    """predio de rua: s = lado (-1 esquerda, 1 direita); loja embaixo, janelas com moldura, peitoril, sacadas, cornija e caixa d'agua"""
    F = 11.0 * s; D = 9.0; m = (z0 + z1) / 2; L = z1 - z0; x = F + s * D / 2; cr = "liso:F6EBD6"; fr = lambda d: F - s * d
    cx((x, h / 2 + 1.9, m), (D, h - 3.8 + .2, L), "fachada:" + cor, bev=0); cx((x, 1.9, m), (D, 3.8, L), "liso:" + ["5C4A5E", "7A4A42", "3F6470", "8A6A4A"][i % 4], bev=0); an = round((h - 4.2) / 3.0); n = max(2, round(L / 2.7)); q = L / n; mol, vid, pei = [], [], []
    for a in range(an):
        y = 5.35 + a * 3.0
        for c in range(n):
            z = z0 + q * (c + .5); mol.append(((fr(.03), y, z), (.12, 1.86, 1.38))); vid.append(((fr(.07), y, z), (.08, 1.62, 1.14))); mol.append(((fr(.10), y, z), (.06, 1.62, .07))); mol.append(((fr(.10), y + .22, z), (.06, .06, 1.14))); pei.append(((fr(.14), y - 1.0, z), (.34, .12, 1.62)))
            if (a * 5 + c * 3 + i) % 4 == 0: vid.append(((fr(.075), y - .45, z - .25), (.09, .5, .5))); pei.append(((fr(.24), y - .86, z), (.24, .20, 1.2)))
            if (a * 5 + c * 3 + i) % 4 == 0: [bola((fr(.26), y - .70, z + e), .17, "folha:" + ("E4573D" if (a + c) % 2 else "5BA257"), sub=1) for e in (-.42, 0, .42)]
    caixas(mol, cr); caixas(vid, "vidro:5F9DBD"); caixas(pei, "liso:E9DCC2"); cx((fr(-.1), 3.95, m), (.9, .30, L), cr, bev=.04); cx((x, h + .20, m), (D + .9, .42, L + .1), cr, bev=.06); cx((x, h + .62, m), (D - .4, .5, L - .8), "fachada:" + cor, bev=0)
    if i % 2: cil((x, h + 1.9, m + 1), .95, .95, 1.6, "madeira:9C6A48", bev=0); cil((x, h + 3.0, m + 1), 1.1, .1, .7, "liso:C9593A", bev=0); [cil((x + a, h + .9, m + 1 + b), .07, .07, .9, "liso:3A2A34", bev=0, lados=6) for a in (-.6, .6) for b in (-.6, .6)]
    # loja: vitrine, porta, toldo listrado e placa redonda com desenho
    cz = "E4573D 2F8F86 E8A93A 3D5FA8 C8483C 5BA257".split()[i % 6]; nz = 2 if L > 11 else 1; wz = L / nz
    for k in range(nz):
        zc = z0 + wz * (k + .5); caixas([((fr(.04), 1.62, zc - wz * .12), (.16, 2.30, wz * .56)), ((fr(.04), 1.40, zc + wz * .32), (.16, 2.74, 1.34))], "liso:" + cz); caixas([((fr(.10), 1.66, zc - wz * .12), (.10, 1.98, wz * .52)), ((fr(.10), 1.50, zc + wz * .32), (.10, 2.30, 1.06))], "vidro:7DB4C8")
        vs = [(fr(0), 3.62, zc - wz * .46), (fr(0), 3.62, zc + wz * .46), (fr(1.7), 2.92, zc + wz * .46), (fr(1.7), 2.92, zc - wz * .46), (fr(1.7), 2.62, zc + wz * .46), (fr(1.7), 2.62, zc - wz * .46)]; o = malha(vs, [(0, 1, 2, 3), (3, 2, 4, 5)], "toldo:" + cz); g = o.modifiers.new("g", "SOLIDIFY"); g.thickness = .05
        cx((fr(.75), 4.55, zc + wz * .40), (1.3, .06, .06), "liso:3A2A34", bev=0); cil((fr(1.0), 4.02, zc + wz * .40), .46, .46, .10, "liso:" + cz, (math.pi / 2, 0, 0), .02); cil((fr(1.0), 4.02, zc + wz * .40), .34, .34, .13, cr, (math.pi / 2, 0, 0), .01); bola((fr(1.0), 4.02, zc + wz * .40), .19, "liso:" + cz, (1, .8 if k else 1.1, .42), sub=2)


def avenida():
    cx((0, -.05, -5), (14.1, .1, 126), "asfalto:6A6E80", bev=0)
    for s in (-1, 1): cx((s * 9.0, .02, -5), (4.0, .28, 126), "calcada:DCCFBA", bev=0); cx((s * 7.05, .03, -5), (.24, .30, 126), "liso:F1E8D8", bev=.03)
    cx((0, .02, -76), (46, .28, 18), "calcada:E6D8BE", bev=0); cx((0, -.2, -5), (90, .1, 190), "folha:8DB36A", bev=0)
    for s in (-1, 1):
        z = -64 if s < 0 else -62; i = 0 if s < 0 else 5
        while z < 50: L = [13, 10.5, 12, 14, 11][(i * 3) % 5]; predio(s, z, z + L, [16.2, 13.2, 19.2, 13.2, 22.2, 16.2, 10.2][(i * 4 + 1) % 7], TINTAS[(i * 5) % 12], i); z += L; i += 1
        for k in range(9): zz = -55 + k * 12.5 + (4 if s > 0 else 0); arvore(s * 8.1, zz, 1.0 + .12 * math.sin(k * 3), ["5BA257", "7DB356", "4F9450"][k % 3])
        for k in range(8):                                     # postes, bancos, lixeiras, hidrantes
            zz = -49 + k * 12.5 + (4 if s > 0 else 0); xx = s * 7.7; cil((xx, 2.6, zz), .09, .06, 5.0, "metal:3A5A5E", bev=0, lados=10); cil((xx, .35, zz), .16, .12, .5, "metal:3A5A5E", bev=0, lados=10); cil((xx - s * .6, 5.05, zz), .045, .045, 1.3, "metal:3A5A5E", (0, 0, math.pi / 2), 0, 8); cil((xx - s * 1.15, 4.92, zz), .26, .10, .22, "metal:3A5A5E", bev=0, lados=14); bola((xx - s * 1.15, 4.80, zz), .15, "liso:FFF1C8", sub=2)
            if k % 2: b = zz + 2.2; cx((s * 8.4, .60, b), (.5, .07, 1.7), "madeira:C98A4E"); cx((s * 8.62, .95, b), (.07, .42, 1.7), "madeira:C98A4E"); [cx((s * 8.4, .37, b + a), (.42, .44, .08), "metal:3A5A5E", bev=0) for a in (-.7, .7)]
            else: cil((s * 7.8, .62, zz + 1.6), .24, .28, .92, "metal:2F8F86", lados=16); cil((s * 7.8, 1.1, zz + 1.6), .30, .30, .06, "metal:3A5A5E", lados=16)
            if k % 3 == 0: h = zz - 1.8; cil((s * 7.55, .48, h), .13, .11, .62, "liso:E4573D", lados=14); bola((s * 7.55, .82, h), .13, "liso:E4573D", sub=2); cil((s * 7.55, .58, h), .06, .06, .42, "liso:F0B93A", (0, 0, math.pi / 2), 0, 10)
        for zz in (-22.6, 11.4): cil((s * 7.4, 1.9, zz), .08, .08, 3.6, "metal:3A2A34", bev=0, lados=8); cx((s * 7.4 - s * .2, 3.4, zz), (.34, .95, .34), "metal:F0B93A", bev=.03); [cil((s * 7.4 - s * .2, 3.68 - j * .28, zz + .18), .10, .10, .05, "liso:" + c, (math.pi / 2, 0, 0), 0, 12) for j, c in enumerate(("E4573D", "F0B93A", "5BA257"))]
    # praca do edificio: canteiros, bandeirinhas; fundo de cidade em tons claros
    for s in (-1, 1): cx((s * 9.6, .45, -60), (3.2, .6, 1.4), "liso:F1E8D8", bev=.05); [bola((s * 9.6 + a, .85, -60), .42, "folha:" + c, sub=2) for a, c in ((-1.1, "5BA257"), (-.35, "E4573D"), (.35, "5BA257"), (1.1, "F0B93A"))]
    d = len(PECAS)
    for i, (x, zz, wd, h) in enumerate(((-34, -104, 14, 34), (-18, -112, 12, 46), (-4, -118, 13, 38), (9, -110, 11, 52), (24, -106, 15, 36), (40, -112, 13, 44), (-24, 96, 14, 36), (-8, 104, 13, 48), (8, 98, 12, 40), (24, 104, 14, 52))): cx((x, h / 2, zz), (wd, h, 10), "fachada:" + ["A9BEDC", "B8C6DE", "C2CBE0"][i % 3], bev=0)
    for x, y, zz, k in ((-46, 62, -150, 1.5), (30, 74, -160, 1.9), (70, 50, -120, 1.3), (-90, 58, -80, 1.6), (-4, 88, -150, 1.2), (60, 66, 110, 1.7), (-40, 72, 120, 1.6), (4, 60, 130, 1.3)):
        for a, b, r in ((-9, 0, 4.6), (-3, 2.4, 6.2), (4, 1.0, 5.4), (10, -.4, 3.8)): bola((x + a * k, y + b * k, zz), r * k, "nuvem:FFFFFF", (1.15, .72, .8), 0, 3)
    FORA.extend(PECAS[d:]); del PECAS[d:]
