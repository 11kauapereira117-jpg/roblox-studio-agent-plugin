"""Lugares da V2.6: predios com fachada variada + ruas de tras + vida na calcada; padaria, escritorio com mais objetos. Uso igual ao kit25."""
import os, sys
AQ26 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ26 + "/../v25"]
import kit25 as K25
from kit25 import *
B_ = "FFF6E4"
def jan(T, x, y, z, w, h, estilo, barra, acesa, i):                        # janela com moldura, vidro recuado, peitoril e um detalhe por estilo
    T.caixa((x, y, z + .03), (w + .16, h + .16, .12), B_, "m16_madeira", .02); T.caixa((x, y, z + .075), (w, h, .05), "FFE08A" if acesa else ("5F9CCB", "7FB4DC", "4F86B8")[i % 3], "m22_tela", .01); T.caixa((x, y, z + .11), (.05, h, .05), B_, "m16_madeira", .01)
    T.caixa((x, y - h / 2 - .10, z + .13), (w + .28, .08, .26), B_, "m16_pedra", .02)
    if i % 4 == 1: T.caixa((x - w * .24, y + h * .1, z + .10), (w * .42, h * .8, .02), ("F2C0A0", "F6E2B8", "C8E0D0")[i % 3], "m16_pano", .01)
    if estilo == 1: [T.caixa((x + s * (w * .5 + .17), y, z + .06), (.24, h + .08, .07), barra, "m16_madeira", .02) for s in (1, -1)]
    if estilo == 2: T.caixa((x, y + h / 2 + .18, z + .22), (w + .3, .06, .46), barra, "m16_pano", .02, giro(.4, "x"))
def sacada(T, x, y, z, w, cor, i):
    T.caixa((x, y - .06, z + .46), (w, .14, .96), B_, "m16_pedra", .03); [T.caixa((x + q, y + .32, z + .90), (.045, .62, .045), "39424F", "m16_metal", .008) for q in np.linspace(-w / 2 + .05, w / 2 - .05, max(5, int(w / .22)))]; T.caixa((x, y + .64, z + .90), (w, .07, .09), "39424F", "m16_metal", .02)
    [T.caixa((x + s * w / 2, y + .32, z + .46), (.05, .62, .9), cor, "m16_plastico", .01) for s in (1, -1)]; T.caixa((x, y + .92, z + .02), (w * .62, 1.72, .08), B_, "m16_madeira", .02); T.caixa((x, y + .90, z + .06), (w * .52, 1.60, .05), "4F7FA8", "m22_tela", .01)
    if i % 2: T.torno([(.10, 0), (.15, .24), (.12, .24)], (x + w * .34, y + .02, z + .62), "C8693F", "m16_ceramica", 10); T.bola((x + w * .34, y + .42, z + .62), .24, ("5FAE4A", "4C9640")[i % 4 // 2], "m22_folhas", 9)
    else: [T.caixa((x - w * .3 + .24 * k, y + .44, z + .96), (.20, .34 + .06 * (k % 2), .02), CORES[(i + k * 3) % 8], "m16_pano", .01) for k in range(3)]     # roupa secando
def torre26(L, x, z, w, h, d, cor, barra, ang, topo, est, frente=True):
    T = Lug(L.ob, (x, 0, z), ang); zf = d / 2; T.caixa((0, h / 2, 0), (w, h, d), cor, "m22_reboco", .10); cl = mistura_(cor, "FFFFFF", .30); es = mistura_(cor, "2A2E4A", .22)
    [T.caixa((s * (w / 2 - .06), h / 2, zf), (.30, h, .22), cl, "m22_reboco", .04) for s in (1, -1)]
    if est == 1: T.caixa((0, h / 2, zf + .05), (w * .30, h, .16), es, "m16_ceramica", .03)
    n = max(2, int(w / 1.55)); r = np.random.default_rng(int(abs(x) * 7 + h)); P = np.arange(4.0, h - 1.0, 2.35)
    for j, y in enumerate(P):
        if est != 1: T.caixa((0, y - 1.10, 0), (w + .16, .14, d + .16), barra if est else cl, "m22_reboco", .03)
        for i in range(n):
            px = -w / 2 + (i + .5) * w / n
            if frente and (i + (j if est == 2 else 0)) % (2 if est == 2 else 3) == (1 if est else 0): sacada(T, px, y - .72, zf, min(1.55, w / n - .15), barra, i + j)
            else: jan(T, px, y, zf, .82, 1.20, est, barra, r.random() < .16, i + j)
        for s in (1, -1): [T.caixa((s * (w / 2 + .02), y, q), (.10, 1.15, .85), B_, "m16_madeira", .02) for q in (-d * .22, d * .22)]; [T.caixa((s * (w / 2 + .06), y, q), (.05, 1.0, .70), "6FA6D2", "m22_tela", .01) for q in (-d * .22, d * .22)]
    # terreo de loja: porta, vitrine e toldo
    T.caixa((0, 1.35, zf + .05), (w - .3, 2.5, .14), es, "m16_madeira", .04); T.caixa((-w * .2, 1.35, zf + .13), (w * .48, 1.7, .06), "8FD0F0", "m22_tela", .02); T.caixa((w * .28, 1.2, zf + .13), (1.0, 2.2, .08), barra, "m16_madeira", .03); toldo24(T, 0, 2.95, zf + .05, w - .2, (barra, B_), .9, 9)
    # telhado
    T.caixa((0, h + .16, 0), (w + .36, .36, d + .36), barra, "m22_reboco", .06); T.caixa((0, h + .36, 0), (w - .2, .06, d - .2), mistura_(barra, "8A8478", .55), "m16_pedra", .02)
    if topo == 1: T.torno([(.9, 0), (1.0, .1), (1.0, 1.1), (.8, 1.4), (.01, 1.5)], (w * .18, h + .3, 0), "3E7FD0", "m16_plastico", 22); T.caixa((-w * .28, h + .8, -.4), (1.2, .9, 1.2), "F4E6C8", "m22_reboco", .05)
    elif topo == 2: T.tubo([(0, h, 0), (0, h + 2.6, 0)], .05, "B8C0C8", "m16_metal", 7); T.bola((0, h + 2.6, 0), .12, "E2333A", "m16_luz", 10); [T.caixa((s * w * .28, h + .62, .5), (.9, .55, .7), "D8DEE4", "m16_metal", .04) for s in (1, -1)]; [T.torno([(.24, 0), (.22, .02), (.02, .03)], (s * w * .28, h + .91, .5), "5A626C", "m16_metal", 14) for s in (1, -1)]
    else:                                                                   # horta e varal na cobertura
        T.caixa((w * .2, h + 1.0, -.6), (1.5, 1.3, 1.5), "F4E6C8", "m22_reboco", .05); T.caixa((w * .2, h + 1.72, -.6), (1.8, .14, 1.8), "C8603A", "m16_ceramica", .04); [(T.caixa((-w * .32 + .95 * k, h + .55, .9), (.8, .30, .5), "8A5A34", "m16_madeira", .03), T.bola((-w * .32 + .95 * k, h + .85, .9), .33, ("5FAE4A", "7CC45A", "4C9640")[k % 3], "m22_folhas", 9, (1.1, .7, .7))) for k in range(3)]
PREDIOS26 = [(-25, 5, 14.6, "F2A07A", "B8583A", 1, 0), (-18.5, 5.4, 10.4, "8FC4E8", "3F6FA0", 2, 2), (-12, 5, 16.8, "F6D88A", "C07A34", 0, 1), (-1.5, 5.2, 11.4, "EFA39A", "A8483E", 1, 2), (5, 5.4, 14.4, "9AD8C0", "3F8478", 2, 0), (12, 5, 11.0, "C8B4EC", "6F58A4", 0, 1), (18.5, 5.4, 16.6, "F6C65A", "B8682E", 1, 0), (25, 5, 12.6, "8FC4E8", "4F86B8", 2, 2)]
def predios():
    S = "S_25_predios"; L = Lug(S, (0, 0, 0))
    for i, (x, w, h, c, b, t, e) in enumerate(PREDIOS26): torre26(L, x, -15.5 - (i % 2), w, h, 4.6, c, b, 0, t, e)
    for i, (x, w, h, c, b, t, e) in enumerate(PREDIOS26): torre(L, x + 3, 24, w, h * .85, 4.6, c, b, pi, t)
    # quarteirao de tras visto do alto: rua, calcadas, telhados e arvores no lugar do vazio bege
    grade(S, lambda u, v: (-60 + 120 * u, .02, -11 - 60 * v), 1, 1, "8CC07A", "m22_grama", False)
    for z in (-21.5, -34.0, -47): grade(S, lambda u, v, z=z: (-60 + 120 * u, .05, z - 4.2 * v), 1, 1, "68707E", "m24_asfalto", False); [caixa(S, (-55 + 3.6 * i, .06, z - 2.1), (1.7, .02, .14), "F6F1E0", "m16_ceramica", .004) for i in range(31)]
    for x in (-8.2, 8.6, 29): grade(S, lambda u, v, x=x: (x - 1.6 + 3.2 * u, .055, -11 - 60 * v), 1, 1, "727A88", "m24_asfalto", False)
    r = np.random.default_rng(26)
    for j, z in enumerate((-29.8, -42.5, -56)):
        for i in range(17):
            x = -56 + i * 7 + r.uniform(-.6, .6); w, h, d = r.uniform(4.4, 5.8), r.uniform(3.2, 7.5) + 2.5 * j, 5.2; c = CORES[(i * 3 + j) % 8] if i % 3 else "FFF1DC"
            if min(abs(x - q) for q in (-8.2, 8.6, 29)) < 4.2: L.bola((x, 1.6, z), 1.7, "5FAE4A", "m22_folhas", 10); continue
            caixa(S, (x, h / 2, z), (w, h, d), mistura_(c, "FFFFFF", .15), "m22_reboco", .05); caixa(S, (x, h + .12, z), (w + .5, .28, d + .5), ("C8603A", "B8543A", "5F86A8", "D8784A")[(i + j) % 4], "m16_ceramica", .05); [caixa(S, (x + q * w * .26, y, z + d / 2 + .03), (.8, .95, .08), ("4F7FA8", "FFE08A")[(i + int(y)) % 5 == 0], "m22_tela", .01) for q in (-1, 1) for y in np.arange(1.5, h - .6, 2.1)]
            if i % 3 == 0: L.torno([(.7, 0), (.75, .9), (.4, 1.1), (.01, 1.12)], (x + 1, h + .2, z), "3E7FD0", "m16_plastico", 14)
    # vida na calcada: bancas, bicicletario, canteiros, placas
    for x, c, t in ((-22.0, "E2574C", "FRUTAS"), (15.8, "3FA9A0", "JORNAL")):
        Q = Lug(S, (x, .16, -2.35)); Q.caixa((0, .55, 0), (1.7, .95, .7), "A8683C", "m16_madeira", .04); [Q.tubo([(s * .8, 0, .3), (s * .8, 2.15, .3)], .035, B_, "m16_madeira", 7) for s in (1, -1)]; toldo24(Q, 0, 2.25, -.35, 1.9, (c, B_), .95, 7); [Q.bola((-.68 + .17 * (k % 9), 1.08 + .10 * (k // 9), .16 - .20 * (k // 9)), .085, ("E2333A", "F2A02A", "8CC152")[(k % 9) // 3], "m16_comida", 8) for k in range(27)]; Q.caixa((0, .62, .37), (1.2, .34, .03), c, "m16_madeira", .03); Q.escreve(t, (0, .61, .40), .22, "FFF8E4")
    for x in (-18.0, -8.9, 2.2, 7.4, 20.4): Q = Lug(S, (x, .14, -.62)); Q.caixa((0, .18, 0), (1.7, .36, .55), "C8B8A0", "m16_pedra", .05); [Q.bola((-.66 + .22 * k, .46 + .05 * (k % 2), .05 * (k % 3 - 1)), .16, ("4C9640", "5FAE4A", CORES[(k + int(x)) % 8])[k % 3], "m22_folhas", 8) for k in range(7)]
    # padaria: cestos de pao, bolos, precos e lousa de verdade
    X0, Z = 3.4, -3.35; cx = 7.0
    for i in range(4):
        Q = Lug(S, (X0 + .55 + i * .95, .80, Z - .72)); Q.torno([(.24, 0), (.31, .20), (.33, .20), (.27, .02), (.01, .02)], (0, 0, 0), "B8803E", "m16_madeira", 18); [Q.tubo([(-.14 + .09 * k, .06, .04 * (k % 2)), (-.20 + .12 * k, .62, -.06 + .04 * (k % 3))], .052, ("D9964A", "C27A34")[k % 2], "m16_comida", 9) for k in range(4)] if i % 2 else [Q.bola((.13 * math.cos(k * 1.3), .20 + .05 * (k % 2), .13 * math.sin(k * 1.3)), .095, ("E8B56A", "D9964A")[k % 2], "m16_comida", 10, (1.1, .75, 1)) for k in range(6)]
        Q.caixa((0, .09, .34), (.24, .14, .02), "2E4A3E", "m18_papel", .005); Q.escreve(("R$2", "R$5", "R$3", "R$7")[i], (0, .09, .355), .10, "FFFFFF")
    for k, (x, c) in enumerate(((5.1, "F08FA8"), (8.35, "8A4A2A"))): Q = Lug(S, (x, 1.21, -6.36)); Q.torno([(.16, 0), (.04, .03), (.04, .16), (.30, .19), (.30, .21), (.01, .21)], (0, 0, 0), B_, "m16_ceramica", 20); Q.torno([(.24, .21), (.25, .43), (.22, .46), (.01, .46)], (0, 0, 0), c, "m16_comida", 24); [Q.bola((.18 * math.cos(q), .49, .18 * math.sin(q)), .035, "FFF6E4", "m16_ceramica", 8) for q in np.arange(8) * pi / 4]; Q.bola((0, .50, 0), .045, "D8322F", "m16_ceramica", 8)
    Q = Lug(S, (9.0, 2.45, -8.40)); Q.caixa((0, 0, 0), (1.5, 1.1, .06), "2E4A3E", "m18_papel", .02); [Q.caixa((0, s * .57, .02), (1.6, .07, .08), "8A4A2E", "m16_madeira", .01) for s in (1, -1)]; [Q.escreve(t, (0, .33 - .24 * k, .05), .15, "FFF6E4") for k, t in enumerate(("CARDÁPIO", "PÃO 0,50", "SONHO 4,00", "BOLO 6,00"))]
def escritorio():
    K25.escritorio(); L = Lug("S_25_escritorio", (0, 0, 0))
    for s, x in ((1, 5.24), (-1, -5.24)):                                   # parede lateral: prateleira de pastas e relogio
        for j, y in enumerate((1.7, 2.35)): L.caixa((x, y, -1.2), (.34, .06, 2.6), "B8804A", "m16_madeira", .02); [L.caixa((x, y + .24, -2.35 + .17 * i), (.28, .40 + .03 * (i % 3), .13), CORES[(i * 2 + j) % 8], "m18_papel", .01) for i in range(14) if (i + j) % 6 != 5]
    K_ = Lug("S_25_escritorio", (2.95, 1.9, -3.86)); K_.caixa((0, 0, 0), (1.5, 1.1, .05), "D8A878", "m16_madeira", .02); [K_.caixa((-.5 + .33 * (i % 4), .28 - .34 * (i // 4), .04), (.24, .24, .01), ("FFF3A0", "F8C8D4", "BFE4F8", "C8E8B8")[(i * 3) % 4], "m18_papel", .003, giro(.12 * (-1) ** i, "z")) for i in range(12)]
    C_ = Lug("S_25_escritorio", (-3.0, .06, -3.55)); C_.caixa((0, .45, 0), (.9, .9, .5), "8E5A34", "m16_madeira", .04); C_.caixa((-.15, 1.15, 0), (.42, .5, .38), "E2453A", "m16_plastico", .06); C_.caixa((-.15, 1.05, .20), (.26, .2, .04), "22262F", "m16_plastico", .02); [C_.torno([(.05, 0), (.06, .10), (.05, .10)], (.2 + .12 * (k % 2), .9, -.05 + .14 * (k // 2)), "FFFFFF", "m16_ceramica", 12) for k in range(4)]
    for x in (-4.9, 4.9): L.torno([(.24, 0), (.30, .42), (.26, .42)], (x, .06, -3.5), "F4E6C8", "m16_ceramica", 18); [L.bola((x + .25 * math.cos(k * 1.7), .85 + .22 * (k % 4), -3.5 + .22 * math.sin(k * 1.7)), .24, ("4C9640", "5FAE4A")[k % 2], "m22_folhas", 9, (1, .7, 1)) for k in range(8)]
if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); globals()[q](); [k.append("S_25_" + q) for k in MAPA["letreiros"] if len(k) == 7]; exporta(q + "25"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + f"/{q}25_mapa.json", "w"))
