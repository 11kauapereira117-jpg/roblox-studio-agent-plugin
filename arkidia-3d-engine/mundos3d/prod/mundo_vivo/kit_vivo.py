"""Lugares e moveis soltos do padrao MUNDO VIVO (feito por programa, sem arquivo de terceiros).
V35=.../v35 FONTE24=F FONTE25=F blender -b --factory-startup --python-exit-code 1 -P kit_vivo.py -- PASTA padaria|feira|moveis
padaria -> padaria.glb (mundo "mercado35"); feira -> rua24.glb e predios25.glb (mundo "tardinha", ladeira de 13 graus depois de z -6); moveis -> moveis37.glb (barracas, carrinho, bancos, rachadura37, torrao37, empilha37 + garfo37).
Copiar o .glb para EP/lib/ e por o nome em `kits`."""
import os, sys, math
from math import sin, cos
sys.path[:0] = [os.path.abspath(os.environ["V35"])]
import kitbr35 as BR
from kitbr35 import *
import kit24, forma17
from kit24 import sobrado, toldo24, lixeira
O = forma17.O; G = giro; INC = math.tan(math.radians(13)); Z0 = -6.0
BAND = [(0, 3, 4), (0, 1, 3), (1, 2, 3)]
hz = lambda z: max(0, (Z0 - z) * INC)
def toldo24(L, x, y, z, w, cores, d=1.25, n=11):                               # pano inteiro dos dois lados: avesso com pontos proprios (faces coladas somem na exportacao)
    for i in range(n):
        a = x - w / 2 + (i + .5) * w / n; q = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(5)]
        for dy, fa in ((0, [f[::-1] for f in q]), (-.006, q)):
            V = [(p, y + dy - .42 * v ** 1.2, z + d * v) for v in np.linspace(0, 1, 6) for p in (a - w / n / 2, a + w / n / 2)]; poe(L.ob, "m16_pano", [kit24.roda(v, L.em, L.ang) for v in V], fa, hexa(cores[i % 2]))
def bandeira(ob, V, cor):
    for f in (BAND, [q[::-1] for q in BAND]): poe(ob, "m18_papel", [(a, b, c + (.004 if f is BAND else 0)) for a, b, c in V], f, cor)
def moveis():
    # rachadura no asfalto: tiras escuras finas, deitadas
    r = np.random.default_rng(12); Lug("rachadura37", (0, 0, 0))
    for i in range(9):
        a_ = i * 2 * pi / 9 + r.uniform(-.25, .25); p = np.array([.05 * cos(a_), .05 * sin(a_)]); la = .040; ts = [p]
        for k in range(5): a_ += r.uniform(-.5, .5); p = p + r.uniform(.12, .24) * np.array([cos(a_), sin(a_)]); ts.append(p)
        for k in range(5):
            d_ = ts[k + 1] - ts[k]; n_ = np.array([-d_[1], d_[0]]) / np.linalg.norm(d_); w0, w1 = la * (1 - k / 5), la * (1 - (k + 1) / 5)
            poe("rachadura37", "m22_reboco", [(q[0], 0, q[1]) for q in (ts[k] - n_ * w0, ts[k] + n_ * w0, ts[k + 1] + n_ * w1, ts[k + 1] - n_ * w1)], [(0, 1, 2, 3)], hexa("34373F")); poe("rachadura37", "m22_reboco", [(q[0], .001, q[1]) for q in (ts[k] - n_ * w0, ts[k] + n_ * w0, ts[k + 1] + n_ * w1, ts[k + 1] - n_ * w1)], [(3, 2, 1, 0)], hexa("34373F"))
    L = Lug("torrao37", (0, 0, 0)); L.caixa((0, .05, 0), (.34, .12, .26), "6A6E78", "m24_asfalto" if 0 else "m22_reboco", .03, G(.4))
    # empilhadeira: frente = +z, banco no meio, mastro na frente; garfo separado
    L = Lug("empilha37", (0, 0, 0)); am, pr_, ci = "F2A81E", "23262C", "8A929C"
    L.caixa((0, .42, -.18), (.92, .40, 1.34), am, "m16_plastico", .06); L.caixa((0, .74, -.66), (.92, .44, .42), am, "m16_plastico", .08); L.caixa((0, .66, -.12), (.52, .12, .46), pr_, "m22_couro", .05); L.caixa((0, .92, -.36), (.52, .46, .10), pr_, "m22_couro", .04)
    L.caixa((0, .80, .40), (.80, .36, .14), pr_, "m16_plastico", .03); L.tubo([(0, .96, .36), (0, 1.02, .22)], .022, pr_, "m16_metal", 8); L.torno([(.12, 0), (.14, .012), (.12, .024), (.10, .012), (.12, 0)], (0, 1.02, .20), pr_, "m16_plastico", 22)
    L.torno([(.001, 0), (.030, 0), (.030, .012), (.001, .013)], (.26, .985, .40), "D8DCE2", "m16_metal", 18)
    [L.tubo([(x, .62, .34), (x, 1.98, .22), (x, 1.98, -.66), (x, .90, -.80)], .028, pr_, "m16_metal", 8) for x in (-.42, .42)]; [L.caixa((0, 2.0, z), (.88, .03, .06), pr_, "m16_metal", .008) for z in (-.60, -.40, -.20, 0, .18)]
    [L.caixa((x, 1.10, .58), (.07, 2.1, .09), ci, "m16_metal", .01) for x in (-.26, .26)]; [L.caixa((0, y, .58), (.56, .07, .07), ci, "m16_metal", .01) for y in (.18, 1.15, 2.1)]
    [L.torno([(.001, -.10), (.20, -.10), (.24, -.07), (.24, .07), (.20, .10), (.001, .10)], (x, .24, z), "1C1E22", "m16_plastico", 26, G(pi / 2, "z")) for x in (-.48, .48) for z in (-.62, .34)]; [L.torno([(.001, -.112), (.11, -.112), (.11, .112), (.001, .112)], (x, .24, z), "F4EFE4", "m16_metal", 18, G(pi / 2, "z")) for x in (-.48, .48) for z in (-.62, .34)]
    [L.bola((x, .84, .49), .055, "FFF3C8", "m16_plastico", 12, (1, 1, .5)) for x in (-.30, .30)]; L.torno([(.001, 0), (.05, 0), (.045, .09), (.001, .10)], (0, 2.015, -.2), "F2602A", "m16_vidrop", 14)
    L = Lug("garfo37", (0, 0, 0)); [L.caixa((x, .035, .48), (.13, .05, 1.0), "5A6069", "m16_metal", .012) for x in (-.24, .24)]; [L.caixa((x, .36, .02), (.13, .70, .06), "5A6069", "m16_metal", .012) for x in (-.24, .24)]; [L.caixa((0, y, -.02), (.80, .09, .05), "5A6069", "m16_metal", .012) for y in (.20, .62)]
    # barracas soltas: origem no chao, no meio
    for i, (c, f) in enumerate((("D8402F", "F2922A"), ("3568B8", "D8362A"), ("F2B930", "7FB43C"))):
        n = "barraca37_%d" % i; L = Lug(n, (0, 0, 0)); r = np.random.default_rng(i)
        [L.caixa((x, 1.05, z), (.05, 2.1, .05), "8A5A36", "m16_madeira", .008) for x in (-.78, .78) for z in (-.48, .48)]; L.caixa((0, .74, .02), (1.62, .06, 1.02), "A8703F", "m16_madeira", .01); L.caixa((0, .52, .52), (1.62, .40, .03), c, "m16_madeira", .01)
        toldo24(L, 0, 2.26, -.62, 1.8, (c, "FFF6E4"), 1.35, 9)
        for x in (-.52, 0, .52):
            L.caixa((x, .83, .05), (.48, .14, .86), "C08A54", "m16_madeira", .012)
            [L.bola((x - .17 + .085 * (k % 5), .915 + .02 * (k % 2), -.30 + .10 * (k // 5)), .050, mistura_(f, "FFFFFF", .16 * r.random()), "m16_plastico", 9) for k in range(35)]
    for i, c in enumerate(("D8362A", "7FB43C", "F2C230")): Lug("fruta37_%d" % i, (0, 0, 0)).bola((0, 0, 0), .058, c, "m16_plastico", 14)
    L = Lug("caixote37", (0, 0, 0)); [L.caixa((0, .05 + .09 * k, z), (.50, .07, .02), "C08A54", "m16_madeira", .004) for k in range(3) for z in (-.17, .17)]; [L.caixa((x, .05 + .09 * k, 0), (.02, .07, .34), "A8703F", "m16_madeira", .004) for k in range(3) for x in (-.25, .25)]; L.caixa((0, .01, 0), (.50, .02, .34), "9A6A42", "m16_madeira", .004)
    # carrinho de supermercado: frente = +z, cabo em -z
    L = Lug("carrinho37", (0, 0, 0)); ar = "C8CED6"; t_ = lambda P, r=.008, c=ar: L.tubo(P, r, c, "m16_metal", 7)
    for y, a, b0, b1 in ((.95, .27, -.42, .46), (.78, .25, -.38, .44), (.61, .23, -.34, .42), (.48, .21, -.30, .40)): t_([(-a, y, b0), (a, y, b0), (a, y, b1), (-a, y, b1), (-a, y, b0)], .011 if y > .9 else .006)
    for k in range(9): u = -1 + k / 4; t_([(.27 * u, .95, .46), (.21 * u, .48, .40), (.21 * u, .48, -.30), (.27 * u, .95, -.42)], .005)
    for k in range(9): w = k / 8; [t_([(s_ * .27, .95, -.42 + .88 * w), (s_ * .21, .48, -.30 + .70 * w)], .005) for s_ in (-1, 1)]
    for s_ in (-1, 1): t_([(s_ * .25, 1.02, -.56), (s_ * .25, .90, -.42), (s_ * .20, .16, -.30), (s_ * .20, .14, .42)], .014, "8A929C"); [(L.torno([(.001, -.014), (.055, -.014), (.055, .014), (.001, .014)], (s_ * .20, .058, z), "2A2C30", "m16_plastico", 16, G(pi / 2, "z"))) for z in (-.28, .40)]
    t_([(-.26, 1.02, -.56), (.26, 1.02, -.56)], .020, "D8362A")
    L = Lug("banco37", (0, 0, 0)); L.torno([(.001, .66), (.17, .66), (.18, .69), (.17, .73), (.001, .735)], (0, 0, 0), "C8402F", "m22_couro", 24); L.torno([(.025, .02), (.025, .66)], (0, 0, 0), "B8BEC6", "m16_metal", 12); L.torno([(.001, 0), (.17, .002), (.16, .02), (.03, .035)], (0, 0, 0), "B8BEC6", "m16_metal", 24)
    L = Lug("mesinha37", (0, 0, 0)); L.torno([(.001, .70), (.36, .70), (.37, .72), (.36, .745), (.001, .746)], (0, 0, 0), "FFF6E4", "m16_pedra", 32); L.torno([(.03, .02), (.03, .70)], (0, 0, 0), "3A3E46", "m16_metal", 12); L.torno([(.001, 0), (.22, .002), (.20, .025), (.03, .05)], (0, 0, 0), "3A3E46", "m16_metal", 24)
    L = Lug("xicara37", (0, 0, 0)); L.torno([(.001, 0), (.05, .003), (.055, .010), (.03, .008), (.026, .012), (.040, .060), (.036, .060), (.024, .016), (.001, .014)], (0, 0, 0), "FFFFFF", "m16_ceramica", 20)
    L = Lug("paofr37", (0, 0, 0)); L.bola((0, 0, 0), .040, "D9964A", "m22_reboco", 14, (1.9, .85, 1)); L.caixa((0, .032, 0), (.09, .008, .012), "F3D9A0", "m22_reboco", .003, G(.3))
def padaria():
    S = "S_35_mercado"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(37); BR.piso(L, -4.0, 4.0, -4.0, 3.6, "F4E6C4", "B5573A", .50, True)
    L.caixa((0, 1.7, -4.05), (8.2, 3.4, .12), "F2D8A0", "m22_reboco", .004); L.caixa((4.05, 1.7, 0), (.12, 3.4, 8), "F2D8A0", "m22_reboco", .004); L.caixa((-4.05, 1.7, -2.6), (.12, 3.4, 2.8), "F2D8A0", "m22_reboco", .004)
    [L.caixa((-3.9 + .30 * i, .22 + .30 * j, -3.97), (.285, .285, .03), ("FFFFFF", "E9B24A")[(i + j) % 2], "m16_ceramica", .01) for i in range(27) for j in range(4)]
    L.caixa((0, 2.92, -3.92), (4.6, .62, .10), "8A2F22", "m16_madeira", .04); escreve(S, "PADARIA PÃO DOURADO", (0, 2.92, -3.85), .33, "FFE9B0", None, .02)
    for y in (1.55, 2.05): 
        L.caixa((-.3, y, -3.78), (5.0, .05, .42), "8A4A2E", "m16_madeira", .015); L.caixa((-.3, y + .05, -3.58), (5.0, .07, .02), "B8683A", "m16_madeira", .005)
        for i in range(26): L.bola((-2.7 + .19 * i, y + .08, -3.76 + .05 * (i % 2)), .062, mistura_("D9964A", "A8602A", r.random() * .7), "m22_reboco", 10, (1.0, .85, 1.9))
    for x, t in ((-3.1, ("COXINHA", "R$ 6,00")), (3.1, ("PINGADO", "R$ 4,00"))): L.caixa((x, 2.25, -3.93), (1.15, .95, .04), "2E3A34", "m18_papel", .01); escreve(S, t[0], (x, 2.42, -3.90), .19, "FFF6E4", None, .004, "m18_papel"); escreve(S, t[1], (x, 2.10, -3.90), .20, "F2C230", None, .004, "m18_papel")
    # balcao com vitrine de salgados: z -1.75
    B = Lug(S, (.2, 0, -1.75)); B.caixa((0, .36, 0), (4.6, .62, .70), "8A2F22", "m16_madeira", .03); [B.caixa((-2.0 + .57 * i, .36, .36), (.48, .48, .02), "A8402F", "m16_madeira", .02) for i in range(8)]; B.caixa((0, 1.18, -.04), (4.66, .05, .72), "FFF6E4", "m16_pedra", .015); [B.caixa((x, .92, z), (.03, .50, .03), "B8BEC6", "m16_metal", .004) for x in (-2.28, -.76, .76, 2.28) for z in (-.32, .32)]; B.caixa((0, .69, 0), (4.5, .03, .64), "E6E0D0", "m16_metal", .005)
    for i in range(18): x = -2.1 + .245 * i; k = i // 6; [B.torno([(.01, 0), (.045, .010), (.055, .040), (.040, .080), (.014, .115), (.002, .128)], (x, .71, z), "D9913E", "m22_reboco", 12) if k == 0 else B.bola((x, .75, z), .055, "E3A652", "m22_reboco", 10, (1.4, .8, 1)) if k == 1 else B.torno([(.05, 0), (.055, .03), (.03, .05), (.001, .052)], (x, .71, z), "C9772E", "m22_reboco", 12) for z in (.20, .02, -.16)]
    M_ = Lug(S, (1.9, 1.205, -1.80)); M_.caixa((0, .22, 0), (.62, .40, .40), "C8CCD2", "m16_metal", .03); M_.caixa((0, .40, .19), (.50, .08, .05), "2A2C30", "m16_plastico", .01); M_.torno([(.09, 0), (.12, .20), (.001, .21)], (-.12, .42, 0), "8A5A36", "m16_vidrop", 18); [M_.torno([(.02, 0), (.02, .06)], (x, .10, .22), "3A3E46", "m16_metal", 10) for x in (-.14, .14)]
    for x in (-1.6, 0, 1.6): L.tubo([(x, 3.4, -1.2), (x, 2.62, -1.2)], .012, "3A2A24", "m16_metal", 6); L.torno([(.04, .20), (.10, .17), (.26, .0), (.24, .0), (.09, .15)], (x, 2.45, -1.2), "C8402F", "m16_metal", 24, tampa=False); L.bola((x, 2.50, -1.2), .06, "FFF2C8", "m16_luz", 12)
    # bandeirinhas e porta da rua a esquerda
    for i in range(22): x = -3.8 + .36 * i; y = 3.08 - .16 * math.sin(math.pi * ((i % 11) / 10)); bandeira(S, [(x, y, -.6), (x + .22, y, -.6), (x + .22, y - .26, -.6), (x + .11, y - .18, -.6), (x, y - .26, -.6)], hexa(("E8574A", "F2B93B", "4F6FB0", "7CB85A")[i % 4]))
    L.caixa((3.6, .95, -2.9), (.75, 1.8, .7), "D8362A", "m16_plastico", .04); L.caixa((3.6, 1.05, -2.54), (.60, 1.35, .02), "BFE0EC", "m16_vidrop", .01); [L.torno([(.035, 0), (.035, .12), (.014, .17), (.014, .20)], (3.38 + .11 * i, .48 + .42 * j, -2.50), ("F2922A", "7CB85A", "5A3A26")[(i + j) % 3], "m16_plastico", 10) for i in range(5) for j in range(3)]
    U = Lug("S_35_mercadot", (0, 0, 0)); U.caixa((0, 3.45, 0), (8.2, .1, 8.2), "F6EAD0", "m22_reboco", .004)
def feira():
    kit24.rua(); [O.pop(k) for k in list(O) if k[0] == "S_24_rua"]; MAPA["lampadas"].clear(); S = "S_24_rua"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(5); FU = -44.0
    # asfalto com paralelepipedo claro nas bordas: plano ate z -6, ladeira depois
    q = lambda x0, x1, dy, cor, mat, zs: grade(S, lambda u, v: (x0 + (x1 - x0) * u, .06 + dy + hz(zs[0] + (zs[1] - zs[0]) * v), zs[0] + (zs[1] - zs[0]) * v), 1, 1, cor, mat, False)
    for zs in ((14, Z0), (Z0, FU)): q(-3.1, 3.1, 0, "707684", "m24_asfalto", zs); q(-5.2, -3.1, .12, "EDE4D0", "m24_calcada", zs); q(3.1, 5.2, .12, "EDE4D0", "m24_calcada", zs)
    q(-30, -5.2, .0, "9CB870", "m22_grama", (14, FU)); q(5.2, 30, .0, "9CB870", "m22_grama", (14, FU))
    for i in range(38): z = 13 - 1.5 * i; [L.caixa((s * 3.12, .10 + hz(z), z), (.20, .20, 1.46), ("D9D4C8", "C2BBAA")[i % 2], "m16_pedra", .02, G(math.atan(INC) if z < Z0 else 0, "x")) for s in (-1, 1)]
    for i in range(18): z = 11 - 3 * i; q(-.07, .07, .006, "F2C84A", "m24_asfalto", (z, z - 1.5)) if not (z > Z0 > z - 1.5) else None
    C = [("F6C65A", "C8763A", "3F7FA8", "3F7FA8"), ("F08A6A", "B8503A", "FFF6E4", "2F5A8A"), ("8FC4E8", "4F86B8", "F2C14E", "8A4A2E"), ("F2A0B4", "B85A78", "FFF6E4", "4F6FB0"), ("F6E3B4", "D09A3A", "B8482E", "B8482E"), ("C8A8E0", "8A68A8", "FFF6E4", "4F6FB0"), ("A8D48A", "5F9A4A", "E8694A", "B8482E")]
    NM = {1: ("PASTELARIA", "B8402F"), 3: ("AÇOUGUE", "2F5F9A"), 6: ("BAR DO ZÉ", "8A4A2E"), 8: ("FARMÁCIA", "B8402F")}
    for i in range(18):
        s = -1 if i % 2 else 1; z = 7.5 - 5.5 * (i // 2); c = C[(i * 3) % 7]; a = 1 + (i * 5) % 3 // 1 if i > 3 else 2; a = min(2, a); nm = NM.get(i)
        sobrado(Lug(S, (s * 7.4, .10 + hz(z + 2.4), z), -s * pi / 2), 5.2, 3.4 if a == 1 else 5.7, *c, a, "telha" if i % 3 else "laje", nm and nm[0], nm and (nm[1], nm[1]), i); L.caixa((s * 7.4, hz(z) / 2 - .2, z), (4.5, max(.1, hz(z) + .6), 5.3), "B8A890", "m22_reboco", .01)
    # varais de bandeirinha atravessando a rua
    for k, z in enumerate((-12.5, -18, -25)):
        for i in range(24): x = -4.9 + .42 * i; y = 4.7 + hz(z) - .9 * math.sin(math.pi * (i + .5) / 24); bandeira(S, [(x, y, z), (x + .28, y, z), (x + .28, y - .34, z), (x + .14, y - .24, z), (x, y - .34, z)], hexa(("E8574A", "F2B93B", "4F6FB0", "7CB85A", "F6F1E6")[(i + k) % 5]))
    # barracas fixas na calcada, dos dois lados
    for k in range(16):
        s = -1 if k % 2 else 1; z = 4.6 - 3.1 * (k // 2)
        if s > 0 and -23 < z < -16: continue
        c, f = (("D8402F", "F2922A"), ("3568B8", "D8362A"), ("F2B930", "7FB43C"), ("7A3E8A", "F2C230"))[(k * 3) % 4]; B = Lug(S, (s * 3.95, .14 + hz(z), z), -s * pi / 2)
        [B.caixa((x, 1.05, w), (.05, 2.1, .05), "8A5A36", "m16_madeira", .008) for x in (-.95, .95) for w in (-.45, .45)]; B.caixa((0, .74, 0), (2.0, .06, .95), "A8703F", "m16_madeira", .01); B.caixa((0, .46, .46), (2.0, .52, .03), c, "m16_madeira", .01); toldo24(B, 0, 2.26, -.6, 2.2, (c, "FFF6E4"), 1.35, 11)
        for x in (-.66, 0, .66): [B.bola((x - .20 + .1 * (j % 5), .82 + .02 * (j % 2), -.32 + .13 * (j // 5)), .062, mistura_(f if x else "E8C060", "FFFFFF", .15 * r.random()), "m16_plastico", 8) for j in range(30)]
    # fachada do mercado, no alto da ladeira
    X_ = Lug(S, (4.95, hz(-19.5), -19.5), -pi / 2); X_.caixa((0, 1.75, -.30), (6.4, 3.7, .5), "F1EADB", "m22_reboco", .03); X_.caixa((0, 1.25, -.03), (3.6, 2.4, .06), "3A4A5A", "m16_vidrop", .01); X_.caixa((0, 3.25, .02), (6.6, .95, .22), "C8402F", "m16_plastico", .05); X_.caixa((0, 2.72, .06), (6.6, .10, .26), "F2C230", "m16_plastico", .02); X_.escreve("MERCADO DO BAIRRO", (0, 3.26, .15), .50, "FFF6E4")
    for z, s in ((5.5, 1), (-8, -1), (-15, 1)): L.tubo([(s * 3.4, hz(z), z), (s * 3.4, 6.2 + hz(z), z)], .08, "8A8478", "m16_pedra", 10); L.caixa((s * 3.4, 5.8 + hz(z), z), (1.3, .08, .08), "6A5A4C", "m16_madeira", .01)
    exporta("rua24"); O.clear(); L = Lug("S_25_predios", (0, 0, 0))
    for i in range(60): a = r.uniform(-1, 1); x = a * 42; z = -48 - r.uniform(0, 16); y = 8 + (1 - abs(a)) * 5 * r.random() + (-48 - z) * -.25; w, h = r.uniform(2.6, 4.2), r.uniform(2.6, 5.5); L.caixa((x, y, z), (w, h, 3), C[r.integers(7)][0], "m22_reboco", .02); L.caixa((x, y + h / 2 + .1, z), (w + .3, .2, 3.3), "B8583A", "m16_telha" if 0 else "m22_reboco", .02); [L.caixa((x + d * w * .25, y + h * .12, z + 1.52), (.6, .8, .04), "3A4A5A", "m16_plastico", .01) for d in (-1, 1)]
    L.caixa((0, 3, -58), (110, 10, 22), "7FA05A", "m22_grama", .2); exporta("predios25")
if __name__ == "__main__":
    q = sys.argv[sys.argv.index("--") + 2]; MAPA["lampadas"].clear(); O.clear(); globals()[q]()
    if q == "padaria": exporta("padaria")
    if q == "moveis": exporta("moveis37")
