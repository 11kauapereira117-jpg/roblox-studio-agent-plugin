"""Rua brasileira, onibus escolar e objetos de giz. blender -b --factory-startup --python-exit-code 1 -P kit24.py -- PASTA QUAL ; QUAL = rua soltas
Rua ao longo de x: calcada z -3.2..0, asfalto 0..9, calcada 9..12.2. Buraco sempre em qualquer ponto do asfalto (o material recorta). Frente do onibus = +z, origem no eixo de tras."""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + "/../v22", AQ + "/../v20"]
import kit20 as K20
from kit20 import *
from kit22 import moita, flores, tufos, mistura_, arvore
MAPA = K20.MAPA; CORES = ("F2A93B", "3FA9A0", "E8694A", "8CC152", "9B7AD0", "F2C14E", "4F8FD8", "EC7FA0")
FONTE = os.environ.get("FONTE24", "")


def escreve(ob, tx, em, tam, cor, g=None, fundo=.02, mat="m16_plastico"):
    """Letra em relevo de verdade (anda junto com o objeto)."""
    c = bpy.data.curves.new("t", "FONT"); c.body = tx; c.align_x = "CENTER"; c.align_y = "CENTER"; c.size = tam; c.extrude = fundo; c.resolution_u = 3
    if FONTE: c.font = bpy.data.fonts.load(FONTE, check_existing=True)
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = A([tuple(v.co) for v in m.vertices]); F = [tuple(p.vertices) for p in m.polygons]
    V = V @ g.T if g is not None else V; poe(ob, mat, V + A(em, float), F, hexa(cor)); bpy.data.objects.remove(o)


# ------------------------------------------------------------------ casas
def janela24(L, x, y, zf, w, h, cor, venez=None, flor=True):
    L.caixa((x, y, zf + .01), (w, h, .06), "35506E", "m16_janela" if (x * 7 + y) % 3 > 1.4 else "m16_ceramica", .02); L.caixa((x, y, zf + .05), (.05, h, .06), "FFF6E4", "m16_madeira", .01); L.caixa((x, y + h * .12, zf + .05), (w, .05, .06), "FFF6E4", "m16_madeira", .01)
    for s in (1, -1): L.caixa((x + s * w / 2, y, zf + .06), (.10, h + .14, .13), "FFF6E4", "m16_madeira", .02); L.caixa((x, y + s * h / 2, zf + .06), (w + .18, .10, .15), "FFF6E4", "m16_madeira", .02)
    if venez:
        for s in (1, -1): L.caixa((x + s * (w / 2 + w * .27), y, zf + .05), (w * .46, h + .05, .07), venez, "m16_madeira", .02); [L.caixa((x + s * (w / 2 + w * .27), y - h * .40 + i * h * .115, zf + .095), (w * .36, h * .07, .03), mistura_(venez, "FFFFFF", .22), "m16_madeira", .01) for i in range(8)]
    if flor: L.caixa((x, y - h / 2 - .16, zf + .20), (w + .1, .20, .26), "B8623A", "m16_ceramica", .04); [L.bola((x - w * .42 + i * w * .14, y - h / 2 - .02 + .03 * (i % 2), zf + .20 + .05 * (i % 2)), .10, (CORES[(i * 3 + int(x * 3)) % 8], "5FAE4A", "4C9640")[i % 3], "m22_folhas", 8) for i in range(7)]
def porta24(L, x, zf, cor, w=1.05, h=2.35):
    L.caixa((x, h / 2 + .14, zf + .02), (w, h, .10), cor, "m16_madeira", .03); [L.caixa((x + s * w * .22, .14 + h * v, zf + .08), (w * .34, h * .34, .04), mistura_(cor, "FFFFFF", .18), "m16_madeira", .03) for s in (1, -1) for v in (.28, .70)]; L.bola((x + w * .38, 1.15, zf + .12), .055, "F2C84A", "m16_metal", 10); [L.caixa((x + s * (w / 2 + .05), h / 2 + .14, zf + .05), (.13, h + .1, .16), "FFF6E4", "m16_madeira", .02) for s in (1, -1)]; L.caixa((x, h + .22, zf + .06), (w + .34, .16, .20), "FFF6E4", "m16_madeira", .03); L.caixa((x, .08, zf + .24), (w + .3, .14, .50), "C9BBA4", "m16_pedra", .03)
def telhado24(L, w, h, d, inc=.42, cor="C8603A"):
    n = int(w / .30)
    for i in range(n):
        x = -w / 2 - .12 + (i + .5) * (w + .24) / n; L.tubo([(x, h + .05, d / 2 + .42), (x, h + .05 + (d / 2 + .42) * inc, 0)], .115, (cor, mistura_(cor, "7A3020", .25), mistura_(cor, "FFC090", .18))[(i * 7) % 3], "m16_ceramica", 7); L.tubo([(x, h + .05 + (d / 2 + .42) * inc, 0), (x, h + .05, -d / 2 - .3)], .115, cor, "m16_ceramica", 5)
    L.caixa((0, h + .02 + (d / 2 + .42) * inc + .08, 0), (w + .3, .16, .24), mistura_(cor, "7A3020", .3), "m16_ceramica", .06); L.caixa((0, h - .02, d / 2 + .36), (w + .3, .12, .10), "FFF6E4", "m16_madeira", .03)
def sobrado(L, w, h, cor, barra, venez, porta, andares=1, topo="telha", nome=None, toldo_=None, sem=0):
    d = 4.4; zf = d / 2; L.caixa((0, h / 2, 0), (w, h, d), cor, "m22_reboco", .04); L.caixa((0, .45, 0), (w + .06, .90, d + .06), barra, "m22_reboco", .03); L.caixa((0, .93, 0), (w + .10, .08, d + .10), "FFF6E4", "m16_madeira", .02)
    for s in (1, -1): L.caixa((s * (w / 2 - .10), h / 2, zf + .03), (.24, h, .08), "FFF6E4", "m22_reboco", .02)
    r = np.random.default_rng(sem); lado = 1 if sem % 2 else -1; porta24(L, lado * w * .26, zf, porta); janela24(L, -lado * w * .20, 1.75, zf, 1.10, 1.15, cor, venez)
    if nome: L.caixa((-lado * w * .16, 2.78, zf + .12), (w * .62, .46, .12), toldo_[1], "m16_madeira", .06); L.escreve(nome, (-lado * w * .16, 2.77, zf + .20), .34, "FFF8E4")
    for a in range(1, andares):
        y = 1.75 + 2.55 * a; L.caixa((0, y - 1.05, zf + .06), (w + .10, .12, .18), "FFF6E4", "m16_madeira", .03); [janela24(L, s * w * .24, y, zf, .92, 1.12, cor, venez, s > 0) for s in (1, -1)]
        if a == 1 and w > 4: L.caixa((lado * w * .24, y - .76, zf + .42), (1.7, .10, .85), "FFF6E4", "m16_pedra", .03); [L.tubo([(lado * w * .24 + q, y - .72, zf + .80), (lado * w * .24 + q, y - .05, zf + .80)], .022, "2E3440", "m16_metal", 6) for q in np.linspace(-.8, .8, 11)]; L.tubo([(lado * w * .24 - .85, y - .04, zf + .80), (lado * w * .24 + .85, y - .04, zf + .80)], .04, "2E3440", "m16_metal", 8)
    if topo == "telha": telhado24(L, w, h, d)
    else:
        L.caixa((0, h + .28, zf - .10), (w + .12, .62, .28), mistura_(cor, "FFFFFF", .25), "m22_reboco", .04); L.caixa((0, h + .62, zf - .10), (w + .26, .10, .40), "FFF6E4", "m16_madeira", .03); L.torno([(.62, 0), (.70, .08), (.70, .82), (.76, .86), (.52, 1.06), (.01, 1.12)], (-lado * w * .22, h + .3, -.7), "3E7FD0", "m16_plastico", 24)     # caixa-d'agua azul
        L.tubo([(lado * w * .3, h, -.4), (lado * w * .3, h + 1.0, -.4)], .03, "9AA4AE", "m16_metal", 6); L.torno([(.02, 0), (.22, .04), (.36, .13)], (lado * w * .3, h + 1.0, -.3), "DDE3E8", "m16_metal", 18, giro(pi / 3, "x"), tampa=False)
    L.caixa((-lado * w * .44, 2.1, zf + .10), (.22, .34, .12), "8A929C", "m16_metal", .02); L.tubo([(-lado * w * .44, 2.3, zf + .09), (-lado * w * .44, h, zf + .09)], .02, "5A626C", "m16_metal", 5)
def toldo24(L, x, y, z, w, cores, d=1.25, n=11):
    for i in range(n):
        a = x - w / 2 + (i + .5) * w / n; P = [(a - w / n / 2, a + w / n / 2, y - .42 * v ** 1.2, z + d * v) for v in np.linspace(0, 1, 6)]; V = [q for (p, s, yy, zz) in P for q in ((p, yy, zz), (s, yy, zz))]; poe(L.ob, "m16_pano", [roda(v, L.em, L.ang) for v in V], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::-1] for k in range(5)] + [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(5)], hexa(cores[i % 2])); L.bola((a, y - .46, z + d), w / n / 2, cores[i % 2], "m16_pano", 14, (1, .42, .14))
class Lug(Lugar):
    def escreve(s, tx, c, tam, cor): escreve(s.ob, tx, roda(c, s.em, s.ang), tam, cor, giro(s.ang), .025)
def pao(L, x, y, z, e, i):
    c = ("D9964A", "C27A34", "E8B56A")[i % 3]
    if i % 4 == 0: L.bola((x, y + .07 * e, z), .13 * e, c, "m16_comida", 12, (1.0, .72, 1.0))
    elif i % 4 == 1: L.bola((x, y + .06 * e, z), .11 * e, c, "m16_comida", 12, (2.0, .7, .8)); [L.caixa((x + q * .1 * e, y + .13 * e, z), (.03 * e, .02 * e, .10 * e), "F6DCA8", "m16_comida", .008) for q in (-1, 0, 1)]
    elif i % 4 == 2: L.torno([(.05 * e, .02 * e), (.13 * e, 0), (.17 * e, .05 * e), (.13 * e, .10 * e), (.05 * e, .08 * e)], (x, y, z), c, "m16_comida", 16); L.torno([(.06 * e, .085 * e), (.12 * e, .10 * e), (.155 * e, .07 * e)], (x, y, z), "F08FA8", "m16_ceramica", 16, tampa=False)
    else: L.torno([(.10 * e, 0), (.13 * e, .10 * e), (.15 * e, .13 * e), (.09 * e, .21 * e), (.01, .23 * e)], (x, y, z), ("8A4A2A", "F6E3C0")[i % 2], "m16_comida", 14); L.bola((x, y + .24 * e, z), .03 * e, "D8322F", "m16_ceramica", 8)
def lixeira(L, x, z, cor="3E8F5A", y=0): L.torno([(.24, 0), (.30, .72), (.33, .74), (.33, .80), (.26, .80), (.22, .10), (.01, .10)], (x, y, z), cor, "m16_metal", 20, onda=(.02, 16, lambda q: 1.0 if .05 < q < .7 else 0))


def rua():
    S = "S_24_rua"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(24)
    grade(S, lambda u, v: (-46 + 92 * u, .06, 9 - 9 * v), 1, 1, "68707E", "m24_asfalto", False)
    for i in range(24): x = -44 + i * 3.8; poe(S, "m24_asfalto", [(x, .066, 4.58), (x + 1.9, .066, 4.58), (x + 1.9, .066, 4.42), (x, .066, 4.42)], [(0, 1, 2, 3)], hexa("F2C84A"))
    for x, z, w, d in ((-13.5, 6.9, 1.7, 1.1), (9.4, 2.0, 2.1, .9), (17, 6.2, 1.2, 1.6)): poe(S, "m24_asfalto", [(x - w, .064, z + d), (x + w * .9, .064, z + d * .8), (x + w, .064, z - d), (x - w * .8, .064, z - d * .9)], [(0, 1, 2, 3)], hexa("555C6A"))    # remendos
    for x in (-19.0, 13.5): [poe(S, "m24_asfalto", [(x, .067, .55 + i * 1.02), (x + 2.6, .067, .55 + i * 1.02), (x + 2.6, .067, .05 + i * 1.02), (x, .067, .05 + i * 1.02)], [(0, 1, 2, 3)], hexa("F4F1E6")) for i in range(9)]
    for z0, z1, m in ((-3.3, -.12, -1), (9.12, 12.3, 1)):
        grade(S, lambda u, v: (-46 + 92 * u, .17, z1 + (z0 - z1) * v), 1, 1, "F4F0E4", "m24_calcada", False)
        for i in range(62): caixa(S, (-46 + 1.5 * i + .75, .09, (0 if m < 0 else 9)), (1.47, .20, .24), ("D9D4C8", "C8C2B4")[i % 2], "m16_pedra", .03)
    for x in (-16, 6.2, 21): caixa(S, (x, .10, .12), (.9, .10, .10), "2A2E38", "m16_metal", .02); [caixa(S, (x - .35 + .14 * i, .062, .34), (.05, .012, .34), "3A404C", "m16_metal", .005) for i in range(6)]
    # fileira de ca: x centro, largura, altura, cor, barra, veneziana, porta, andares, topo, nome
    N = [(-30.2, 5.4, 5.6, "8CC9B4", "4F8F86", "FFF6E4", "B8482E", 2, "telha", None), (-24.6, 5.2, 3.3, "F6C65A", "C8763A", "3F7FA8", "3F7FA8", 1, "telha", ("BARBEARIA", "2F5F9A")), (-19.1, 5.2, 5.8, "F08A6A", "B8503A", "FFF6E4", "2F7A6A", 2, "laje", None), (-13.6, 5.2, 3.4, "9CC8EC", "4F86B8", "F2C14E", "8A4A2E", 1, "telha", ("ARMARINHO", "B8486A")),
         (13.6, 5.4, 5.7, "F2A0B4", "B85A78", "FFF6E4", "4F6FB0", 2, "telha", None), (19.3, 5.4, 3.4, "A8D48A", "5F9A4A", "E8694A", "B8482E", 1, "laje", ("PAPELARIA", "4F6FB0")), (25.0, 5.4, 5.8, "F6D88A", "D09A3A", "3FA9A0", "3FA9A0", 2, "telha", None), (30.8, 5.4, 3.4, "C8B4EC", "7F68B0", "FFF6E4", "E8694A", 1, "telha", None)]
    for i, (x, w, h, c, b, v, p, a, tp, nm) in enumerate(N): sobrado(Lug(S, (x, .12, -5.6)), w, h, c, b, v, p, a, tp, nm and nm[0], nm, i)
    N2 = [(-27, 5.6, 5.6, "F6C65A", "C8763A", "3FA9A0", "B8482E", 2, "telha", None), (-21.2, 5.4, 3.4, "EC9FB4", "B85A78", "FFF6E4", "2F7A6A", 1, "telha", ("SORVETERIA", "D84A78")), (-15.6, 5.4, 5.8, "8FC4E8", "4F86B8", "F2C14E", "8A4A2E", 2, "laje", None), (-10, 5.4, 3.4, "F2976A", "B8603A", "FFF6E4", "3F7FA8", 1, "telha", None), (-4.4, 5.4, 5.6, "A8D8B4", "5F9A7A", "E8694A", "B8482E", 2, "telha", ("FLORICULTURA", "3E8F5A")), (1.2, 5.4, 3.4, "F6E08A", "D0A03A", "4F8FD8", "4F6FB0", 1, "telha", None), (6.8, 5.4, 5.8, "C8B4EC", "7F68B0", "FFF6E4", "E8694A", 2, "laje", ("CHAVEIRO", "3A4A78")), (12.4, 5.4, 3.4, "F08A6A", "B8503A", "3FA9A0", "3FA9A0", 1, "telha", None), (18, 5.4, 5.6, "9CD4DC", "4F96A0", "FFF6E4", "B8482E", 2, "telha", None), (23.6, 5.4, 3.4, "F2C0A0", "C07A50", "5F9A4A", "5F9A4A", 1, "telha", None)]
    for i, (x, w, h, c, b, v, p, a, tp, nm) in enumerate(N2): sobrado(Lug(S, (x, .12, 14.6), pi), w, h, c, b, v, p, a, tp, nm and nm[0], nm, i + 1)
    # ---- padaria aberta: x 3.4..10.6, frente em z -3.3, fundo em z -8.3
    X0, X1, Z, D, H = 3.4, 10.6, -3.35, 5.2, 3.5; cx = (X0 + X1) / 2; w = X1 - X0
    for x, z, a, b, c in ((cx, Z - D, w, .2, "FBE3B4"), (X0, Z - D / 2, .2, D, "F6D49A"), (X1, Z - D / 2, .2, D, "F6D49A")): caixa(S, (x, H / 2 + .12, z), (a, H, b), c, "m22_reboco", .02)
    for i in range(12):
        for j in range(9): caixa(S, (X0 + .3 + i * .6, .13, Z - .3 - j * .6), (.585, .08, .585), ("F4EBDA", "C8583A")[(i + j) % 2], "m22_piso", .01)
    [caixa(S, (X0 + .15 + .30 * i, .75 + .3 * j, Z - D + .12), (.285, .285, .03), ("FFFFFF", "9FD0E8")[(i + j) % 2], "m16_ceramica", .01) for i in range(24) for j in range(4)]
    caixa(S, (cx, H + .14, Z - D / 2), (w + .1, .16, D), "FFF6E4", "m22_reboco", .02); caixa(S, (cx, H + .55, Z + .02), (w + .3, .95, .26), "C8443A", "m16_madeira", .08); caixa(S, (cx, H + .55, Z + .16), (w - .1, .74, .04), "E2574C", "m16_madeira", .05); escreve(S, "PADARIA PÃO QUENTE", (cx, H + .54, Z + .20), .52, "FFF3D0", None, .03); toldo24(L, cx, H - .02, Z + .10, w + .1, ("E2574C", "FFF6E4"), 1.15, 13)
    for x in (X0, X0 + 4.15, X1 - 1.45, X1): caixa(S, (x, H / 2 + .1, Z), (.18, H, .24), "8A4A2E", "m16_madeira", .03)
    caixa(S, (X0 + 2.07, .42, Z), (4.0, .62, .26), "8A4A2E", "m16_madeira", .04); caixa(S, (X0 + 2.07, .76, Z - .30), (4.0, .08, .95), "FFF6E4", "m16_pedra", .02); caixa(S, (X0 + 2.07, 1.45, Z - .45), (3.8, .05, .55), "FFF6E4", "m16_madeira", .02)
    for j, (y, z, n) in enumerate(((.80, Z - .12, 11), (.80, Z - .48, 11), (1.48, Z - .42, 12))): [pao(L, X0 + .35 + i * 3.45 / (n - 1), y, z + .04 * (i % 2), 1.15, i + j) for i in range(n)]
    B = Lug(S, (cx - .6, .14, Z - 3.05)); B.caixa((0, .52, 0), (3.9, 1.02, .78), "B8683A", "m16_madeira", .06); B.caixa((0, 1.07, 0), (4.1, .10, .92), "FFF6E4", "m16_pedra", .03); [B.caixa((-1.55 + i * .78, .52, .40), (.66, .74, .05), "D08A52", "m16_madeira", .03) for i in range(5)]; [pao(B, -1.5 + i * .34, 1.13, .05, 1.0, i * 3) for i in range(5)]; B.caixa((1.25, 1.30, .05), (.55, .38, .42), "4A5670", "m16_metal", .05); B.caixa((1.25, 1.53, -.02), (.42, .22, .06), "9FE0B0", "m22_tela", .02)
    for y in (1.75, 2.4, 3.0): caixa(S, (cx - 1.1, y, Z - D + .32), (4.4, .07, .42), "8A4A2E", "m16_madeira", .02); [pao(L, cx - 3.1 + i * .37, y + .035, Z - D + .34, 1.25, i + int(y * 5)) for i in range(12)]
    # geladeira com ima vermelho
    G = Lug(S, (9.55, .14, Z - D + .62)); G.caixa((0, 1.18, 0), (1.30, 2.30, .92), "E8F4F2", "m16_ceramica", .12); G.caixa((0, .74, .47), (1.22, 1.34, .08), "F6FCFA", "m16_ceramica", .05); G.caixa((0, 1.87, .47), (1.22, .82, .08), "F6FCFA", "m16_ceramica", .05); [G.tubo([(-.46, y0, .53), (-.46, y0, .62), (-.46, y1, .62), (-.46, y1, .53)], .035, "B8C4CC", "m16_metal", 8) for y0, y1 in ((.85, 1.28), (1.60, 1.98))]
    for x, y, c, a in ((.36, 1.02, "FFF3A0", .1), (-.02, .55, "BFE4F8", -.08), (.38, .5, "F8C8D4", .05)): G.caixa((x, y, .52), (.28, .30, .012), c, "m18_papel", .004, giro(a, "z")); G.bola((x, y + .13, .535), .035, CORES[int(x * 9 + 9) % 8], "m16_plastico", 10, (1, 1, .5))
    for x, z in ((X0 + .5, Z - 2.0),): L.torno([(.05, 0), (.36, .02), (.06, .06), (.05, .72), (.52, .76), (.52, .80), (.01, .81)], (x + .4, .14, z), "C8443A", "m16_metal", 22)
    caixa(S, (X0 + .13, 2.2, Z - 2.6), (.05, 1.1, 1.5), "2E4A3E", "m18_papel", .02); [lamp(x, 2.9, Z - 2.2, "FFC878", 5.0, 1.5) for x in (cx - 2, cx + 2)]; [(L.tubo([(x, H, Z - 2.0), (x, 2.85, Z - 2.0)], .015, "3A2A24", "m16_metal", 5), L.torno([(.30, 0), (.10, .22), (.02, .24)], (x, 2.65, Z - 2.0), "F2C14E", "m16_metal", 18), L.bola((x, 2.66, Z - 2.0), .11, "FFE9A8", "m16_luz", 10)) for x in (cx - 1.9, cx, cx + 1.9)]
    # ---- casa do Seu Geraldo: x -10.9..-3.7, muro baixo com vao de portao em x -7.3 (o portao e solto), jardim e casa recuada
    sobrado(Lug(S, (-7.3, .12, -8.6)), 6.8, 3.5, "FFE0A8", "E08A4A", "4F9A7A", "4F9A7A", 1, "telha", None, None, 1); grade(S, lambda u, v: (-10.9 + 7.2 * u, .14, -3.5 - 3.0 * v), 1, 1, "7CBB54", "m22_grama", False); [caixa(S, (-6.0 + .06 * math.sin(i * 3), .16, -3.8 - i * .52), (1.0, .06, .44), "D8CDB8", "m16_pedra", .05) for i in range(6)]
    for x0, x1 in ((-10.9, -7.35), (-4.65, -3.65)): m = (x0 + x1) / 2; caixa(S, (m, .62, -3.38), (x1 - x0, 1.02, .24), "FFE9C4", "m22_reboco", .03); caixa(S, (m, 1.16, -3.38), (x1 - x0 + .06, .10, .34), "E08A4A", "m16_ceramica", .03)
    for x in (-7.25, -4.75): caixa(S, (x, .98, -3.38), (.34, 1.75, .36), "E08A4A", "m22_reboco", .04); L.bola((x, 2.0, -3.38), .20, "FFE9C4", "m16_pedra", 14)
    flores(L, 46, (-10.6, -7.6), (-5.4, -3.8)); [moita(L, x, z, .5) for x, z in ((-10.2, -5.6), (-8.4, -5.8), (-4.2, -4.6))]
    for i, (x, z, e) in enumerate(((-1.6, -4.6, 1.35), (1.9, -5.4, 1.5), (-33.5, -4.5, 1.5), (-10.6, -7.4, 1.0))): arvore(L, x, z, e, sem=i, cor=(("5FAE4A", "7CC45A", "4C9640"), ("F2B23A", "F6C85A", "E89A2A"), ("8CC152", "A6D468", "74A840"))[i % 3])
    grade(S, lambda u, v: (-3.6 + 6.9 * u, .14, -3.35 - 5.5 * v), 1, 1, "7CBB54", "m22_grama", False); [moita(L, x, -6.6, .8, ("4C9640", "5FAE4A", "3F8A44")) for x in (-3.0, -1.2, .6, 2.6)]; flores(L, 34, (-3.4, 3.2), (-5.6, -3.7), sem=11); tufos(L, 40, (-3.4, 3.2), (-5.8, -3.5)); caixa(S, (.2, .55, -3.9), (1.9, .08, .5), "B8683A", "m16_madeira", .03); [caixa(S, (.2 + s * .75, .33, -3.9), (.10, .42, .42), "4A5670", "m16_metal", .02) for s in (1, -1)]; caixa(S, (.2, .95, -4.14), (1.9, .40, .07), "B8683A", "m16_madeira", .03)
    # arvores na calcada, postes com fios, orelhao, lixeiras, placa de onibus, vasos
    for i, (x, z, e) in enumerate(((-22.0, -.95, 1.1), (-11.6, -.95, 1.15), (12.0, -.95, 1.15), (22.4, -.95, 1.1), (-24, 10.4, 1.1), (24, 10.4, 1.1))): caixa(S, (x, .19, z), (1.1, .06, 1.1), "8A5A3A", "m16_pedra", .02); arvore(L, x, z, e, sem=i + 5, cor=(("5FAE4A", "7CC45A", "4C9640"), ("EC8FB0", "F6B0C8", "DC7098"), ("8CC152", "A6D468", "74A840"))[i % 3])
    pz = (-26, -15.2, -3.2, 10.9, 24)
    for x in pz: L.torno([(.17, 0), (.15, .3), (.11, 6.6), (.01, 6.62)], (x, .15, -.5), "B8B4AC", "m16_pedra", 12); L.caixa((x, 6.1, -.5), (.12, .12, 1.7), "7A5A3E", "m16_madeira", .02); [L.torno([(.05, 0), (.07, .06), (.03, .16)], (x, 6.15, -.5 + q), "E8E4DA", "m16_ceramica", 8) for q in (-.7, 0, .7)]; L.tubo([(x, 5.0, -.5), (x, 5.35, .4), (x, 5.35, 1.0)], .04, "6A727C", "m16_metal", 7); L.caixa((x, 5.32, 1.1), (.26, .10, .52), "4A525C", "m16_metal", .04)
    for a, b in zip(pz, pz[1:]): [L.tubo([(a + (b - a) * u, 6.3 - .9 * 4 * u * (1 - u), -.5 + q) for u in np.linspace(0, 1, 12)], .014, "2A2E38", "m16_borracha", 4) for q in (-.7, 0, .7)]
    O_ = Lug(S, (-1.9, .16, -2.6)); O_.torno([(.09, 0), (.06, .1), (.06, 1.5)], (0, 0, 0), "4A5670", "m16_metal", 10); O_.bola((0, 1.75, 0), .52, "F2862A", "m16_plastico", 22, (1, 1.05, .8)); O_.bola((0, 1.70, .16), .42, "5A3A2A", "m16_plastico", 18, (1, 1, .72)); O_.caixa((0, 1.55, .42), (.24, .34, .10), "3E7FC1", "m16_metal", .03)
    [lixeira(L, x, z, c, .16) for x, z, c in ((-12.9, -2.7, "3E8F5A"), (12.6, -2.8, "D8A53A"), (-20.0, 11.4, "3E7FC1"))]
    L.tubo([(-20.4, .15, -.45), (-20.4, 2.8, -.45)], .05, "4A5670", "m16_metal", 8); caixa(S, (-20.4, 2.7, -.40), (.80, .80, .06), "3E7FC1", "m16_plastico", .06); escreve(S, "ÔNIBUS", (-20.4, 2.7, -.36), .20, "FFFFFF")
    for i, x in enumerate((3.0, 11.0, -13.0, -23.4, 16.5)): vaso(L, x, -2.75, CORES[i * 2 % 8], 1.05)
    for i in range(5):                                                      # bandeirinhas atravessando a rua
        x0 = -30 + i * 13.5; Q = [(x0 + 2.4 * u, 5.7 - 1.0 * 4 * u * (1 - u), -3.4 + 16 * u) for u in np.linspace(0, 1, 25)]; L.tubo(Q, .012, "FFF6E4", "m16_pano", 4)
        for k, (a, b) in enumerate(zip(Q, Q[1:])): c = A(a) * .5 + A(b) * .5; poe(S, "m18_pano2", [tuple(c + A([0, 0, -.19])), tuple(c + A([0, 0, .19])), tuple(c + A([0, -.42, .19])), tuple(c + A([0, -.28, 0])), tuple(c + A([0, -.42, -.19]))], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], hexa(CORES[(k + i) % 8]))
    pocos(S, 60, (-20, 20), (-2.9, -.4), ("8CC152", "C98148", "E8C25A", "D8CDB8"), r, .035); [L.bola((r.uniform(-24, 24), .20, r.uniform(9.4, 12)), .05, "8CC152", "m22_folhas", 6, (1.6, .3, 1)) for _ in range(40)]
    # ceu: morro com casinhas coloridas e nuvens
    C = "S_24_ceu"; M = Lug(C, (0, 0, 0)); g = np.random.default_rng(8)
    for k in range(24): a = k * 2 * pi / 24; q = 62 + 8 * (k % 3); M.bola((q * math.sin(a), -6, q * math.cos(a)), 14 + 5 * (k % 4), ("6FB56A", "8CC87A", "5FA47A")[k % 3], "m22_folhas", 18, (1.4, .95, 1))
    for k in range(150): a = g.uniform(-.75, .75) + (pi if k % 3 else 0); q = g.uniform(44, 52); y = 1 + 8.5 * g.random() * (1 - (abs(a % pi - (0 if a % pi < 1.5 else pi)) / 1.2) ** 2); h = g.uniform(2.4, 3.6); p = (q * math.sin(a), y, q * math.cos(a)); caixa(C, p, (g.uniform(2.4, 4), h, 3), CORES[k % 8] if k % 4 else "FFF1DC", "m22_reboco", .05, giro(a)); caixa(C, (p[0], y + h / 2 + .15, p[2]), (4.0, .3, 3.4), "C8603A", "m16_ceramica", .05, giro(a)); caixa(C, (p[0] - 1.52 * math.sin(a), y + .2, p[2] - 1.52 * math.cos(a)), (.8, .9, .1), "4A6A8A", "m16_ceramica", .02, giro(a))
    for k in range(13): a = k * .4833 + .2; q = 88; c = A([q * math.sin(a), 26 + 13 * g.random(), q * math.cos(a)]); [M.bola(tuple(c + A([math.cos(a) * j * 3.6, 1.5 * math.sin(j * 1.2 + 1.5), -math.sin(a) * j * 3.6])), 3.0 + 1.5 * math.sin((j + 2.5) * .6), "FFFFFF", "m22_tela", 14, (1.2, .8, 1)) for j in range(-2, 3)]


# ------------------------------------------------------------------ objetos
def bici(n, cor, quadrada=False):
    L = Lug(n, (0, 0, 0))
    for z in (-.62, .62):
        if quadrada: q = .33; L.tubo([(0, .34 + y, z + x) for x, y in ((-q, -q), (q, -q), (q, q), (-q, q), (-q, -q))], .055, "2A2E38", "m16_borracha", 8); [L.bola((0, .34 + y, z + x), .075, "2A2E38", "m16_borracha", 8) for x, y in ((-q, -q), (q, -q), (q, q), (-q, q))]; [L.tubo([(0, .34, z), (0, .34 + y, z + x)], .012, "D8DEE6", "m16_metal", 5) for x in (-q, 0, q) for y in (-q, 0, q) if x or y]
        else: a = np.linspace(0, 2 * pi, 29); L.tubo([(0, .36 + .34 * math.sin(b), z + .34 * math.cos(b)) for b in a], .045, "2A2E38", "m16_borracha", 8); [L.tubo([(0, .36, z), (0, .36 + .33 * math.sin(b), z + .33 * math.cos(b))], .009, "D8DEE6", "m16_metal", 4) for b in a[:-1:3]]
        L.bola((0, .35, z), .06, "B8C4CC", "m16_metal", 10)
    if not quadrada or True:
        P = {"tras": (0, .35, -.62), "pe": (0, .33, -.08), "sel": (0, .88, -.22), "cab": (0, .92, .42), "fr": (0, .35, .62)}
        for a, b in (("tras", "pe"), ("pe", "sel"), ("sel", "tras"), ("sel", "cab"), ("cab", "pe"), ("cab", "fr")): L.tubo([P[a], P[b]], .036, cor, "m16_metal", 8)
        L.tubo([(0, .92, .42), (0, 1.12, .36)], .03, "B8C4CC", "m16_metal", 8); L.tubo([(-.30, 1.16, .22), (-.18, 1.14, .38), (.18, 1.14, .38), (.30, 1.16, .22)], .03, "B8C4CC", "m16_metal", 8); [L.tubo([(s * .30, 1.16, .24), (s * .31, 1.16, .10)], .042, "4A2A1E", "m16_borracha", 8) for s in (1, -1)]; L.bola((0, .96, -.24), .13, "4A2A1E", "m16_borracha", 12, (.8, .45, 1.35)); L.tubo([(-.14, .33, -.08), (.14, .33, -.08)], .025, "B8C4CC", "m16_metal", 6); L.caixa((0, .98, .62), (.42, .28, .30), "D8A85A", "m16_papelao", .05)
def soltas():
    # ---- onibus escolar: carroceria vazada (por dentro existe chao, bancos, volante, freio)
    n = "onibus24"; L = Lug(n, (0, 0, 0)); Y = "FFC21E"; Y2 = "F2A90A"; W = 1.36; Z0, Z1 = -1.95, 6.35
    L.caixa((0, .66, 2.2), (2.6, .16, Z1 - Z0 - .1), "5A6270", "m16_borracha", .03)
    for s in (1, -1):
        for a, b, y0, y1 in ((Z0, -.72, .42, 1.62), (-.72, .72, 1.02, 1.62), (.72, 3.9, .42, 1.62), (3.9, 5.32, 1.02, 1.62), (5.32, Z1, .42, 1.62)) if s > 0 else ((Z0, -.72, .42, 1.62), (-.72, .72, 1.02, 1.62), (.72, 3.9, .42, 1.62), (3.9, 5.05, 1.02, 1.62)): L.caixa((s * W, (y0 + y1) / 2, (a + b) / 2), (.13, y1 - y0, b - a + .01), Y, "m16_plastico", .025)
        for y, h, c in ((1.30, .10, "2A2E38"), (.98, .06, "2A2E38"), (1.66, .10, "2A2E38")): L.caixa((s * (W + .04), y, 2.0 if s < 0 else 2.2), (.08, h, 6.1 + (1.9 if s > 0 else 0)), c, "m16_borracha", .015)
        L.caixa((s * W, 2.82, 2.2), (.13, .34, Z1 - Z0), Y, "m16_plastico", .04); [L.caixa((s * W, 2.16, z), (.12, 1.05, .13), Y2, "m16_plastico", .03) for z in ((-1.88, -.62, .64, 1.90, 3.16, 4.42, 5.12, 6.28) if s < 0 else (-1.88, -.62, .64, 1.90, 3.16, 4.42, 6.28))]
        for z in (0, 4.62): a = np.linspace(0, pi, 15); L.tubo([(s * (W + .03), .50 + .66 * math.sin(b), z + .68 * math.cos(b)) for b in a], .06, "2A2E38", "m16_borracha", 8)
        escreve(n, "ESCOLAR", (s * (W + .085), 1.13 if False else 1.48, 2.3), .30, "2A2E38", giro(s * pi / 2), .012); L.bola((s * .92, 1.02, Z1 + .16), .20, "FFF6D8", "m16_luz", 16, (1, 1, .45)); L.torno([(.24, 0), (.24, .08), (.18, .10)], (s * .92, 1.02, Z1 + .04), "C8CED6", "m16_metal", 20, giro(pi / 2, "x")); L.bola((s * .92, 1.42, Z1 + .10), .10, "F2862A", "m16_luz", 12, (1.2, .8, .5)); L.caixa((s * 1.08, 1.2, Z0 - .05), (.24, .40, .08), "D8322F", "m16_luz", .04)
        L.tubo([(s * W, 2.3, Z1 - .1), (s * (W + .34), 2.35, Z1 + .16)], .03, "2A2E38", "m16_metal", 6); L.caixa((s * (W + .36), 2.12, Z1 + .18), (.24, .46, .08), "2A2E38", "m16_plastico", .05)
    # teto arredondado
    a = np.linspace(0, pi, 15); V = [((W + .06) * math.cos(b), 2.96 + .42 * math.sin(b), z) for z in (Z0 - .02, 2.2, Z1 + .06) for b in a]; F = [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(2) for j in range(14)]; poe(n, "m16_plastico", V, F + [f[::-1] for f in F], hexa(Y), True); [poe(n, "m16_plastico", [V[k + j] for j in range(15)], [tuple(range(15)), tuple(range(15))[::-1]], hexa(Y)) for k in (0, 30)]
    L.caixa((0, 1.0, Z1), (2.7, 1.30, .16), Y, "m16_plastico", .06); L.caixa((0, 2.94, Z1), (2.7, .34, .18), Y, "m16_plastico", .06); escreve(n, "ESCOLAR", (0, 2.95, Z1 + .11), .27, "2A2E38"); [L.caixa((s * 1.24, 2.2, Z1), (.17, 1.2, .15), Y2, "m16_plastico", .04) for s in (1, -1)]; L.caixa((0, 1.0, Z1 + .09), (1.15, .46, .08), "3A404C", "m16_metal", .04); [L.caixa((0, .86 + .12 * i, Z1 + .14), (1.05, .04, .03), "C8CED6", "m16_metal", .01) for i in range(3)]; L.caixa((0, .50, Z1 + .12), (2.75, .24, .24), "3A404C", "m16_borracha", .06)
    L.caixa((0, 1.05, Z0), (2.7, 1.32, .14), Y, "m16_plastico", .06); L.caixa((0, 2.90, Z0), (2.7, .30, .14), Y, "m16_plastico", .05); [L.caixa((x, 2.2, Z0), (.15, 1.2, .13), Y2, "m16_plastico", .04) for x in (-1.26, 0, 1.26)]; L.caixa((0, .50, Z0 - .08), (2.7, .22, .20), "3A404C", "m16_borracha", .05); escreve(n, "TURMA DA MANHÃ", (0, 1.32, Z0 - .10), .22, "2A2E38", giro(pi)); [L.torno([(.11, 0), (.10, .06), (.01, .08)], (x, 3.02, Z1 + .06), c, "m16_luz", 12, giro(pi / 2, "x")) for x, c in ((-.95, "F2862A"), (.95, "F2862A"))]
    # por dentro
    for i in range(4):
        for s in (1, -1): z = -.95 + i * 1.22; L.caixa((s * .80, 1.12, z), (.92, .16, .52), "3F6FB8", "m16_pano", .06); L.caixa((s * .80, 1.55, z - .28), (.92, .90, .13), "4F82CC", "m16_pano", .06); L.caixa((s * .80, 2.02, z - .28), (.94, .08, .15), "FFC21E", "m16_plastico", .03); L.tubo([(s * .80, .72, z), (s * .80, 1.05, z)], .05, "9AA4AE", "m16_metal", 7)
    [L.tubo([(s * .40, 2.72, Z0 + .1), (s * .40, 2.72, 4.6)], .025, "D8DEE6", "m16_metal", 7) for s in (1, -1)]; [L.tubo([(-.42, .74, z), (-.42, 2.72, z)], .028, "F2C84A", "m16_metal", 7) for z in (3.55, 4.55)]
    L.caixa((.62, 1.05, 4.45), (.72, .16, .60), "3A404C", "m16_pano", .06); L.caixa((.62, 1.55, 4.14), (.72, .95, .14), "3A404C", "m16_pano", .07); L.caixa((0, 1.30, 5.95), (2.5, .50, .62), "4A5262", "m16_plastico", .10); a = np.linspace(0, 2 * pi, 25); gv = giro(-.9, "x"); L.tubo([tuple(A([.62, 1.66, 5.42]) + gv @ A([.30 * math.cos(b), .30 * math.sin(b), 0])) for b in a], .035, "20242C", "m16_borracha", 8); [L.tubo([(.62, 1.66, 5.42), tuple(A([.62, 1.66, 5.42]) + gv @ A([.30 * math.cos(b), .30 * math.sin(b), 0]))], .022, "20242C", "m16_borracha", 6) for b in (0, 2.1, 4.2)]; L.tubo([(.62, 1.64, 5.42), (.62, 1.3, 5.75)], .04, "20242C", "m16_metal", 7); [L.torno([(.09, 0), (.09, .03), (.01, .03)], (x, 1.56, 5.75), "FFF6E4", "m22_tela", 12) for x in (.4, .62, .84)]; L.caixa((-.35, 1.62, 5.95), (.22, .16, .10), "E2574C", "m16_pano", .04); L.bola((-.35, 1.78, 5.95), .09, "F2C84A", "m16_plastico", 12)
    caixa("freio24", (0, .26, 0), (.07, .52, .07), "20242C", "m16_metal", .02); bola("freio24", (0, .56, 0), .085, "E2453A", "m16_plastico", 14)
    n = "rodabus24"; g = giro(pi / 2, "z"); torno(n, [(.30, -.17), (.48, -.17), (.52, -.12), (.52, .12), (.48, .17), (.30, .17)], (0, 0, 0), "23262E", "m16_borracha", 30, g); torno(n, [(.02, -.13), (.28, -.15), (.31, -.18), (.31, .18), (.28, .15), (.02, .13)], (0, 0, 0), "D8DEE6", "m16_metal", 24, g); [bola(n, (s * .16, .18 * math.sin(b), .18 * math.cos(b)), .035, "6A727C", "m16_metal", 8) for s in (1, -1) for b in np.arange(6) * pi / 3]; [caixa(n, (0, .52 * math.sin(b), .52 * math.cos(b)), (.30, .03, .07), "14161C", "m16_borracha", .01, giro(-b, "x")) for b in np.arange(18) * pi / 9]
    # ---- poco: raio 1, parede em camadas, 16 m de fundo que some no escuro
    n = "poco24"; f = np.random.default_rng(5).uniform(0, 6.28, 4)
    def par(u, v): a = u * 2 * pi; y = -(v ** 1.35) * 16; q = 1.035 + .035 * math.sin(a * 5 + v * 9 + f[0]) + .03 * math.sin(a * 9 - v * 17 + f[1]) * min(1, v * 8) - .10 * v; return (q * math.cos(a), y + .05, q * math.sin(a))
    COR = lambda u, v: ("50586A" if v < .045 else ("C9A06A" if v < .14 + .02 * math.sin(u * 31) else ("A8623E" if v < .30 + .02 * math.sin(u * 25) else ("7F4A5A" if v < .46 else ("4F3A78" if v < .66 else "2A2A66"))))); grade(n, par, 72, 46, COR, "m24_terra"); grade(n, lambda u, v: par(1 - u, v), 72, 46, COR, "m24_terra"); caixa(n, (0, -15.9, 0), (2.4, .1, 2.4), "0A0A1C", "m24_terra", .01)
    for i in range(70): a = i * 2.4; v = .05 + .5 * ((i * .618) % 1); p = par(a / 2 / pi % 1, v); e = .05 + .07 * ((i * .37) % 1); bola(n, p, e, ("D8C4A0", "B88A62", "8A7A9A")[i % 3], "m24_terra", 7, (1, .7, 1))
    for i in range(9): a = i * .7 + .3; p = par(a / 2 / pi % 1, .08 + .02 * (i % 3)); tubo(n, [p, (p[0] * .93, p[1] - .25, p[2] * .93), (p[0] * .90, p[1] - .7 - .3 * (i % 2), p[2] * .92)], [.03, .02, .006], "8A5A3A", "m24_terra", 5)
    n = "borda24"
    for i in range(34): a = i * 2 * pi / 34; q = 1.03 + .02 * math.sin(i * 5); e = .055 + .035 * ((i * .618) % 1); caixa(n, (q * math.cos(a), .055, q * math.sin(a)), (.10, .05, e * 2.2), ("5A6272", "68707E", "4E5564")[i % 3], "m16_pedra", .02, giro(-a) @ giro(-.35 - .2 * (i % 2), "z"))
    # ---- coisas de giz
    n = "giz24"; torno(n, [(.040, 0), (.046, .01), (.046, .30), (.036, .32), (.01, .325)], (0, 0, 0), "FFFFFF", "m18_papel", 14)
    n = "borracha24"; caixa(n, (0, 0, 0), (.30, .13, .17), "4F82CC", "m16_pano", .03); caixa(n, (0, -.08, 0), (.30, .06, .17), "FFF6E4", "m16_pano", .02)
    bici("bici24", "E2453A"); bici("bici24b", "3FA9A0"); bici("bici24q", "4F8FD8", True)
    n = "lavadora24"; L = Lug(n, (0, 0, 0)); [L.caixa((s * .56, .75, 0), (.14, 1.5, 1.0), "F2F6F8", "m16_ceramica", .05) for s in (1, -1)]; L.caixa((0, 1.36, 0), (1.26, .30, 1.0), "F2F6F8", "m16_ceramica", .05); L.caixa((0, .12, 0), (1.26, .26, 1.0), "F2F6F8", "m16_ceramica", .05); L.caixa((0, .75, -.45), (1.2, 1.4, .10), "DDE6EA", "m16_ceramica", .03)
    m = 28; a = np.arange(m) * 2 * pi / m; V = []
    for b in a: k = max(abs(math.cos(b)), abs(math.sin(b))); V += [(.41 * math.cos(b), .72 + .41 * math.sin(b), .47), (.53 * math.cos(b) / k, .72 + .53 * math.sin(b) / k, .47)]
    poe(n, "m16_ceramica", V, [(2 * i, 2 * i + 1, 2 * ((i + 1) % m) + 1, 2 * ((i + 1) % m)) for i in range(m)], hexa("F2F6F8")); L.torno([(.40, .0), (.47, .0), (.47, .06), (.40, .06)], (0, .72, .46), "B8C4CC", "m16_metal", 32, giro(pi / 2, "x"), tampa=False); L.torno([(.40, 0), (.40, .80), (.02, .82)], (0, .72, .44), "8A96A4", "m16_metal", 28, giro(-pi / 2, "x"), tampa=False); L.torno([(.38, 0), (.38, .78), (.02, .80)], (0, .72, .44), "8A96A4", "m16_metal", 28, giro(-pi / 2, "x"), tampa=False); L.caixa((-.30, 1.38, .51), (.42, .16, .04), "BFD8E8", "m16_ceramica", .02); [L.torno([(.075, 0), (.07, .06), (.01, .065)], (x, 1.38, .50), c, "m16_plastico", 14, giro(pi / 2, "x")) for x, c in ((.14, "4F8FD8"), (.40, "E8694A"))]; [L.caixa((x, .71, .54), (.10, .14, .05), "D8322F", "m16_metal", .02) for x in (-.52,)]
    for i, c in enumerate(("E2574C", "4F8FD8", "F2C14E", "FFFFFF")): n = f"roupa24_{i}"; grade(n, lambda u, v: ((u - .5) * .62, .07 * math.sin(u * 9 + i) + .05 * math.sin(v * 7), (v - .5) * .56), 8, 8, c, "m18_pano2"); grade(n, lambda u, v: ((.5 - u) * .62, .07 * math.sin((1 - u) * 9 + i) + .05 * math.sin(v * 7) - .012, (v - .5) * .56), 8, 8, c, "m18_pano2")
    n = "agua24"; torno(n, [(.38, 0), (.375, .04), (.01, .05)], (0, 0, 0), "8FD8F6", "m16_vidrop", 24)
    n = "escada24"; [(tubo(n, [(s * .55, 0, 0), (s * .50, 6.2, 0)], .085, "E0A050", "m16_madeira", 10), bola(n, (s * .50, 6.2, 0), .10, "C87A34", "m16_madeira", 10), torno(n, [(.13, 0), (.12, .16), (.09, .2)], (s * .55, 0, 0), "4A3A34", "m16_borracha", 12), [torno(n, [(.10, 0), (.10, .05)], (s * (.55 - .05 * y / 6.2), y, 0), "C87A34", "m16_madeira", 12) for y in np.arange(.7, 6, .75)]) for s in (1, -1)]
    # helicoptero bolinha
    n = "heli24"; L = Lug(n, (0, 0, 0)); L.bola((0, 1.25, .2), 1.0, "4FC0B4", "m16_plastico", 28, (.95, .92, 1.18)); L.bola((0, 1.38, .62), .82, "BFEAF8", "m16_vidrop", 24, (.98, .86, 1.0)); L.tubo([(0, 1.45, -.7), (0, 1.62, -1.9), (0, 1.78, -2.9)], [.34, .19, .11], "4FC0B4", "m16_plastico", 14); L.caixa((0, 2.15, -2.95), (.09, .85, .52), "F2C14E", "m16_plastico", .04, giro(-.3, "x")); L.caixa((0, 1.80, -2.7), (1.0, .07, .34), "F2C14E", "m16_plastico", .03); L.torno([(.26, 0), (.20, .16), (.07, .20), (.07, .46)], (0, 2.08, .05), "4A5262", "m16_metal", 16)
    for s in (1, -1): L.tubo([(s * .72, .10, -.95), (s * .72, .08, .9), (s * .72, .22, 1.25)], .06, "4A5262", "m16_metal", 9); [L.tubo([(s * .72, .10, z), (s * .48, .62, z)], .045, "4A5262", "m16_metal", 7) for z in (-.45, .6)]; L.caixa((s * .93, 1.05, -.25), (.05, .32, .60), "F2C14E", "m16_plastico", .02)
    n = "rotor24"; [caixa(n, (0, 0, 0), (5.0, .045, .26), "3A404C", "m16_plastico", .02, giro(b)) for b in (0, pi / 2)]; [caixa(n, tuple(giro(b) @ A([2.35, 0, 0])), (.30, .05, .27), "F2C14E", "m16_plastico", .02, giro(b)) for b in (0, pi / 2, pi, -pi / 2)]; bola(n, (0, .04, 0), .16, "8A929C", "m16_metal", 12)
    n = "rotorc24"; [caixa(n, (0, 0, 0), (.04, 1.0, .11), "3A404C", "m16_plastico", .01, giro(b, "x")) for b in (0, pi / 2)]
    # ima em ferradura: pontas para +x, no plano xy, altura 1
    a = np.linspace(pi / 2, 3 * pi / 2, 17); n = "ima24"; P = [(.02, .82, 0)] + [(-.04 + .34 * math.cos(b), .50 + .32 * math.sin(b), 0) for b in a] + [(.02, .18, 0)]
    for (p0, c, m, k) in ((None, "E2332A", "m16_plastico", 0),):
        V = []; U = [(p[0] + (.30 if i in (0, len(P) - 1) else 0), p[1], 0) for i, p in enumerate(P)]; T_ = np.gradient(A(U), axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; an = np.arange(20) * 2 * pi / 20
        for p, t in zip(U, T_): nrm = A([-t[1], t[0], 0]); V += [tuple(A(p) + nrm * .150 * abs(math.cos(b)) ** .5 * (1 if math.cos(b) > 0 else -1) + A([0, 0, .150 * abs(math.sin(b)) ** .5 * (1 if math.sin(b) > 0 else -1)])) for b in an]
        k = len(U); poe(n, m, V, [(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(k - 1) for j in range(20)] + [tuple(range(20))[::-1], tuple((k - 1) * 20 + j for j in range(20))], hexa(c), True)
    [(caixa(n, (.42, y, 0), (.24, .315, .315), "E4E9EE", "m16_metal", .04), caixa(n, (.30, y, 0), (.03, .325, .325), "FFF6E4", "m16_plastico", .01)) for y in (.82, .18)]; escreve(n, "N", (.10, .82, .152), .17, "FFFFFF", None, .006); escreve(n, "S", (.10, .18, .152), .17, "FFFFFF", None, .006)
    # coisas de metal
    L = Lug("lixeira24", (0, 0, 0)); lixeira(L, 0, 0, "9AA8B4"); L = Lug("tampa24", (0, 0, 0)); L.torno([(.34, 0), (.34, .04), (.20, .12), (.05, .15), (.05, .2), (.01, .21)], (0, 0, 0), "8A98A4", "m16_metal", 20)
    L = Lug("panela24", (0, 0, 0)); L.torno([(.24, 0), (.28, .04), (.29, .28), (.31, .30), (.27, .30), (.25, .06), (.01, .05)], (0, 0, 0), "C8D0D8", "m16_metal", 24); [L.tubo([(s * .29, .22, -.07), (s * .38, .23, 0), (s * .29, .22, .07)], .02, "2A2E38", "m16_borracha", 6) for s in (1, -1)]
    L = Lug("frigideira24", (0, 0, 0)); L.torno([(.24, 0), (.31, .07), (.29, .07), (.23, .02), (.01, .02)], (0, 0, 0), "3A404C", "m16_metal", 24); L.tubo([(.30, .05, 0), (.72, .10, 0)], .032, "C8443A", "m16_plastico", 8)
    n = "portao24"; L = Lug(n, (0, 0, 0)); [L.tubo([(-1.15, y, 0), (1.15, y, 0)], .045, "2F7A6A", "m16_metal", 8) for y in (.12, 1.55)]; [L.tubo([(x, .12, 0), (x, 1.55 + .28 * math.cos(x * 1.3), 0)], .032, "3A8F7C", "m16_metal", 7) for x in np.linspace(-1.12, 1.12, 11)]; [L.bola((x, 1.60 + .28 * math.cos(x * 1.3), 0), .06, "F2C84A", "m16_metal", 9) for x in np.linspace(-1.12, 1.12, 11)]; [L.tubo([(x + .16 * math.cos(b), .85 + .16 * math.sin(b), .02) for b in np.linspace(0, 2 * pi, 17)], .022, "F2C84A", "m16_metal", 6) for x in (-.6, 0, .6)]; L.caixa((0, .85, .04), (.46, .24, .03), "FFF6E4", "m16_ceramica", .03); escreve(n, "Nº 42", (0, .85, .06), .15, "2F5F9A")
    n = "celular24"; caixa(n, (0, 0, 0), (.13, .26, .03), "2A2E38", "m16_plastico", .012); caixa(n, (0, 0, .016), (.11, .22, .006), "7FC8F0", "m22_tela", .002)
    n = "folha24"; caixa(n, (0, 0, 0), (.62, .012, .82), "FFFFFF", "m18_papel", .003); [caixa(n, (0, .009, -.26 + i * .085), (.52, .004, .008), "8FB4E8", "m18_papel", .001) for i in range(8)]; escreve(n, "REDAÇÃO", (0, .012, -.33), .10, "D8322F", giro(-pi / 2, "x"), .002)
    n = "cone24"; torno(n, [(.26, .05), (.20, .06), (.05, .72), (.01, .73)], (0, 0, 0), "F2862A", "m16_plastico", 18); caixa(n, (0, .03, 0), (.56, .06, .56), "F2862A", "m16_plastico", .02); torno(n, [(.155, .26), (.112, .43)], (0, 0, 0), "FFFFFF", "m16_plastico", 18, tampa=False)
    bola("gude24", (0, 0, 0), .10, "4FD0C0", "m16_ceramica", 16); tubo("gude24", [(.085 * math.cos(b), .055 * math.sin(2 * b), .085 * math.sin(b)) for b in np.linspace(0, 5, 14)], .02, "FFFFFF", "m16_ceramica", 5)
    bola("grao24", (0, 0, 0), 1.0, "FFFFFF", "m24_grao", 6); caixa("lascaf24", (0, 0, 0), (1, .45, .8), "68707E", "m16_pedra", .12); caixa("lascaf24", (0, -.30, 0), (.8, .2, .6), "B88A5A", "m16_pedra", .08)
    n = "rabisco24"; caixa(n, (0, 0, 0), (4.62, 1.97, .14), "24523F", "m18_papel", .01); escreve(n, "DESENHE SEU", (0, .42, .075), .72, "F4F2E6", None, .004, "m18_papel"); escreve(n, "FIM DE SEMANA", (0, -.36, .075), .66, "FFE08A", None, .004, "m18_papel")


if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); {"rua": rua, "soltas": soltas}[q](); exporta(q + "24"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + f"/{q}24_mapa.json", "w"))
