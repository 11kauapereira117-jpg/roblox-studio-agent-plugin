"""Escola alagada, nuvem gigante e pecas (feito por programa). V35=.../v35 FONTE24=F blender -b --factory-startup --python-exit-code 1 -P kit_tempestade.py -- PASTA
temporal39.glb: mundo "escola39" = corredor x +-2.1, z -11.6 a 0 (chao .06, teto 3.3), porta da frente em z 0 (x +-1.5, alto 2.75), rua z 0 a 14, casas em volta, nuvem y 14 a 40, atras do telhado.
Pecas: jangada39 (duas carteiras viradas; origem na linha d'agua, tampo .13), carteira39, cadeira39, impressora39, sombrinha39, gravata39, mochila39_0..2, papel39, caderno39_0..2."""
import os, sys, math
sys.path[:0] = [os.path.abspath(os.environ["V35"])]
import kitbr35, forma17, kit24
from kitbr35 import *
from kit24 import sobrado
from kit22 import arvore
import bpy
from mathutils import noise, Vector
O = forma17.O; G = giro; MD, MT, PL, PP, RB = "m16_madeira", "m16_metal", "m16_plastico", "m18_papel", "m22_reboco"
def queda(S, x0, x1, y0, y1, zf, sai, eixo="z", s=1, n=26, m=26):            # lencol de agua: sai de y0 para fora e cai em y1. eixo z: cai para +z na frente de zf; eixo x: cai da parede x=zf para dentro (s = sinal)
    V, C, F = [], [], []
    for i in range(n + 1):
        for j in range(m + 1):
            u, v = i / n, j / m; d = sai * v ** .55 * (1 + .07 * math.sin(u * 9) + .05 * math.sin(u * 23 + 1)) + .03; y = y0 + (y1 - y0) * v ** 1.45 + .05 * (1 - v) * math.sin(u * 14); a = x0 + (x1 - x0) * (.5 + (u - .5) * (1 - .16 * math.sin(pi * v) + .10 * v)); V.append((a, y, zf + d) if eixo == "z" else (zf + s * d, y, a)); C.append((u, v, 0))
    for i in range(n):
        for j in range(m): k = i * (m + 1) + j; F.append((k, k + 1, k + m + 2, k + m + 1))
    poe(S, "m22_queda39", V, F, A(C, float), True)
def mesa(L, y, vira=1, x=0, z=0, cor="E2B878", an=0, larg=.70, fundo=.98, so=(-1, 1)):   # carteira: tampo, saia e pes de metal. vira=-1: de pernas para cima
    s = -vira; P = Lug(L.ob, roda((x, y, z), L.em, L.ang), L.ang + an); P.caixa((0, 0, 0), (larg, .040, fundo), cor, "m22_madeira38", .012); P.caixa((0, 0, 0), (larg + .018, .022, fundo + .018), "3E6FB0", PL, .008)
    for a in so:
        X = a * (larg / 2 - .06); Z = fundo / 2 - .09; P.tubo([(X, s * .02, -Z), (X, s * .60, -Z), (X, s * .66, -Z + .06), (X, s * .66, Z - .06), (X, s * .60, Z), (X, s * .02, Z)], .020, "8E99A6", "m22_metal38", 9)
        [P.caixa((X, s * .67, a_ * Z * .7), (.05, .03, .09), "2A2E38", "m16_borracha", .008) for a_ in (-1, 1)]
    if len(so) > 1: P.tubo([(-larg / 2 + .06, s * .30, -fundo / 2 + .09), (larg / 2 - .06, s * .30, -fundo / 2 + .09)], .016, "8E99A6", "m22_metal38", 8)
def porta(L, z, lado, nome, cor="2F6FA8", aberta=0):
    P = Lug(L.ob, (lado * 2.10, 0, z), -lado * pi / 2); P.caixa((0, 1.18, .03), (1.22, 2.30, .10), "F2EAD8", MD, .02); P.caixa((0, 1.14, .075), (1.02, 2.14, .06), cor, MD, .02); P.caixa((0, 1.62, .11), (.46, .50, .03), "BFD8E4", "m22_tela", .01); [P.caixa((0, 1.62, .13), t, "F2EAD8", MD, .004) for t in ((.03, .5, .015), (.46, .03, .015))]
    P.caixa((0, .42, .11), (.80, .60, .02), mistura_(cor, "FFFFFF", .16), MD, .01); P.bola((.40, 1.12, .14), .045, "D8C070", MT, 12); P.caixa((0, 2.55, .04), (1.22, .42, .09), "F2EAD8", MD, .02); P.caixa((0, 2.55, .08), (1.06, .30, .03), "18303E", "m16_vidrop", .005)
    P.caixa((.98, 1.95, .05), (.50, .22, .04), "F2C230", PP, .008); P.escreve(nome, (.98, 1.95, .075), .115, "2A2430")
def corredor():
    S = "S_39_escola"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(39); X, Z0 = 2.10, -11.6
    for i in range(7):
        for j in range(20): L.caixa((-1.8 + .6 * i, .02, -.3 - .6 * j), (.592, .08, .592), ("C9C2B0", "A8B4AE")[(i + j) % 2], "m22_piso", .004)
    for s in (-1, 1):
        L.caixa((s * (X + .06), 1.65, Z0 / 2), (.12, 3.4, -Z0), "F3E4BE", RB, .004); L.caixa((s * (X - .005), .68, Z0 / 2), (.03, 1.30, -Z0), "4E8FA0", RB, .004); L.caixa((s * (X - .02), 1.35, Z0 / 2), (.05, .07, -Z0), "FFF6E4", MD, .01)
    L.caixa((0, 1.65, Z0 - .06), (4.4, 3.4, .12), "F3E4BE", RB, .004); L.caixa((0, .68, Z0 + .02), (4.2, 1.30, .04), "4E8FA0", RB, .004); L.caixa((0, 2.15, Z0 + .03), (2.1, 1.2, .06), "FFF6E4", MD, .02); L.caixa((0, 2.15, Z0 + .07), (1.9, 1.0, .03), "BCD6EA", "m22_tela", .005); [L.caixa((q, 2.15, Z0 + .10), (.05, 1.0, .03), "FFF6E4", MD, .005) for q in (-.48, 0, .48)]
    for z, s, n, c in ((-2.4, 1, "DIRETORIA", "8A3E34"), (-5.6, 1, "SALA 5B", "2F6FA8"), (-9.0, 1, "SALA 6B", "2F6FA8"), (-3.6, -1, "SALA 5A", "2F6FA8"), (-7.2, -1, "SALA 6A", "2F6FA8"), (-10.4, -1, "CIÊNCIAS", "3E8F5A")): porta(L, z, s, n, c)
    S_ = "S_39_quedas"; queda(S_, -5.95, -5.05, 2.55, .56, 2.02, .62, "x", -1); queda(S_, -7.7, -6.7, 2.55, .56, -2.02, .62, "x", 1); queda(S_, -9.4, -8.6, 2.55, .56, 2.02, .55, "x", -1); queda(S_, -.95, .95, 2.62, .56, Z0 + .1, .7)
    # mural de cortica, cartazes, bebedouro, extintor, relogio, faixa
    M = Lug(S, (-2.08, 0, -1.55), pi / 2); M.caixa((0, 2.05, .02), (1.7, 1.0, .06), "8A5A34", MD, .02); M.caixa((0, 2.05, .05), (1.56, .86, .03), "C89A62", PP, .005)
    for i in range(8): M.caixa((-.60 + .40 * (i % 4), 2.24 - .40 * (i // 4), .075), (.27, .32, .008), ("FFF8EA", "F2C14E", "8CD0F0", "F2A0B4", "A8D48A")[i % 5], PP, .002, G(.08 * math.sin(i * 3), "z")); M.bola((-.60 + .40 * (i % 4), 2.37 - .40 * (i // 4), .085), .016, "D8483E", PL, 8)
    Q = Lug(S, (-2.08, 0, -5.4), pi / 2); Q.caixa((0, 2.15, .03), (1.5, .62, .03), "FFF6E4", PP, .004); Q.escreve("SILÊNCIO", (0, 2.24, .055), .26, "B8382E"); Q.escreve("NÃO CORRA", (0, 2.00, .055), .13, "2A2430")
    Q = Lug(S, (2.08, 0, -4.0), -pi / 2); Q.torno([(.001, 0), (.085, .01), (.09, .05), (.09, .42), (.05, .50), (.03, .56), (.001, .57)], (0, 1.25, .13), "D8322F", PL, 20); Q.tubo([(.03, 1.80, .13), (.12, 1.76, .16), (.13, 1.45, .17)], .014, "22262C", "m16_borracha", 7); Q.caixa((0, 2.15, .03), (.28, .28, .02), "D8322F", PP, .004)
    Q = Lug(S, (2.08, 0, -7.3), -pi / 2); Q.caixa((0, 2.10, .03), (1.6, .9, .03), "F6F1E6", PP, .004); Q.escreve("FEIRA DE", (0, 2.32, .055), .20, "2F5F9A"); Q.escreve("CIÊNCIAS", (0, 2.08, .055), .24, "D8483E"); Q.escreve("tema: o clima", (0, 1.84, .055), .13, "3E8F5A")
    for z in (-3.0, -6.6, -10.0): L.caixa((0, 3.20, z), (.30, .07, 1.3), "FFF6E4", MT, .02); L.caixa((0, 3.155, z), (.20, .03, 1.2), "FFF3D2", "m16_luz", .01)
    for k, z in enumerate((-2.0, -5.0, -8.3)):                               # bandeirinhas de papel
        for i in range(12): x = -1.95 + .33 * i; y = 3.05 - .28 * math.sin(pi * (i + .5) / 12); V = [(x, y, z), (x + .24, y, z), (x + .24, y - .27, z), (x + .12, y - .19, z), (x, y - .27, z)]; c = hexa(("E8574A", "F2B93B", "4F6FB0", "7CB85A", "F6F1E6")[(i + k) % 5]); poe(S, PP, V, [(0, 3, 4), (0, 1, 3), (1, 2, 3)], c); poe(S, PP, [(a, b, z - .004) for a, b, _ in V], [(4, 3, 0), (3, 1, 0), (3, 2, 1)], c)
    T = Lug("S_39_teto", (0, 0, 0)); T.caixa((0, 3.38, Z0 / 2), (4.5, .14, -Z0 + .2), "E9DFC6", RB, .004)
def fachada():
    S = "S_39_escola"; L = Lug(S, (0, 0, 0)); W, H = 12.0, 6.9; cr, bz = "F2D9A0", "3F7F98"
    pedaco = lambda x0, x1, y0, y1, c=cr: L.caixa(((x0 + x1) / 2, (y0 + y1) / 2, .18), (x1 - x0, y1 - y0, .36), c, RB, .01)
    pedaco(-W, -1.55, 0, H); pedaco(1.55, W, 0, H); pedaco(-1.56, 1.56, 2.85, H)
    for s in (-1, 1): L.caixa((s * (W + 1.55) / 2, .62, .24), (W - 1.55, 1.24, .36), bz, RB, .01); L.caixa((s * 1.62, 1.42, .34), (.26, 2.9, .44), "FFF6E4", RB, .02)
    L.caixa((0, 3.42, .30), (2 * W + .1, .18, .52), "FFF6E4", RB, .02); L.caixa((0, 2.94, .62), (4.2, .16, 1.3), "FFF6E4", RB, .03); L.caixa((0, 3.62, .95), (6.6, .74, .16), "2F5F86", PL, .04); L.escreve("ESCOLA MUNICIPAL", (0, 3.76, 1.04), .30, "FFF6E4"); L.escreve("CÉU ABERTO", (0, 3.44, 1.04), .26, "F2C230")
    for i, x in enumerate((-10.2, -7.6, -5.0, -2.4, 2.4, 5.0, 7.6, 10.2)):
        for y in ((5.15,) if abs(x) < 3 else (2.15, 5.15)):
            L.caixa((x, y, .37), (1.72, 1.32, .10), "FFF6E4", MD, .02); L.caixa((x, y, .41), (1.52, 1.12, .06), "2A4A62" if (i + int(y)) % 3 else "FFD98A", "m16_vidrop" if (i + int(y)) % 3 else "m16_janela", .005); [L.caixa((x + q, y, .46), (.05, 1.12, .05), "3E6FB0", MT, .008) for q in (-.38, 0, .38)]; L.caixa((x, y, .46), (1.52, .05, .05), "3E6FB0", MT, .008); L.caixa((x, y - .72, .48), (1.86, .10, .28), "FFF6E4", RB, .02)
    for x0, x1, y, sa in ((-5.7, -4.3, 4.75, 1.0), (4.35, 5.65, 4.75, 1.0), (-10.8, -9.6, 4.75, .9), (7.0, 8.2, 4.75, .9)): queda("S_39_quedas", x0, x1, y, .56, .5, sa)
    L.caixa((0, H + .10, .0), (2 * W + .5, .22, 1.0), "FFF6E4", RB, .03)
    n = 46
    for i in range(n): x = -W - .1 + (2 * W + .2) * (i + .5) / n; L.tubo([(x, H + .20, .62), (x, H + 1.75, -3.4)], .30, ("C8603A", "B5532F", "D8764A")[(i * 7) % 3], "m16_ceramica", 7)
    L.caixa((0, 3.4, -6.0), (2 * W, 6.8, .3), cr, RB, .01) if 0 else None
    L.tubo([(3.9, .1, 2.6), (3.9, 7.9, 2.6)], .055, "C9D0D8", MT, 10); L.bola((3.9, 7.95, 2.6), .10, "F2C84A", MT, 12)
    f = lambda c, a, b, d: poe(S, "m16_pano", [(3.95 + p, 7.15 + q + .10 * math.sin(p * 4.2), 2.6 + d + .14 * math.sin(p * 4.2)) for p, q in zip(a, b)], [tuple(range(len(a)))], hexa(c))
    grade(S, lambda u, v: (3.95 + 1.9 * u, 6.55 + 1.25 * v + .10 * math.sin(u * 8), 2.6 + .16 * math.sin(u * 8)), 16, 4, "2E9A4E", "m16_pano"); grade(S, lambda u, v: (3.95 + 1.9 * u, 6.55 + 1.25 * (1 - v) + .10 * math.sin(u * 8), 2.595 + .16 * math.sin(u * 8)), 16, 4, "2E9A4E", "m16_pano")
    LZ = lambda u, v, k: (4.90 + k * .78 * (u - .5) * 2 * (1 - abs(2 * v - 1)), 7.175 + k * .5 * (2 * v - 1) + .10 * math.sin((4.90 + k * .78 * (u - .5) * 2 * (1 - abs(2 * v - 1)) - 3.95) / 1.9 * 8), 2.612 + .16 * math.sin((4.90 + k * .78 * (u - .5) * 2 * (1 - abs(2 * v - 1)) - 3.95) / 1.9 * 8)); grade(S, lambda u, v: LZ(u, v, 1), 12, 12, "F2D03A", "m16_pano"); L.bola((4.90, 7.175 + .10 * math.sin(4), 2.62 + .16 * math.sin(4)), .24, "2F4FA0", "m16_pano", 16, (1, 1, .10))
def rua():
    S = "S_39_escola"; L = Lug(S, (0, 0, 0)); C = [("F6C65A", "C8763A", "3F7FA8", "3F7FA8"), ("F08A6A", "B8503A", "FFF6E4", "2F5A8A"), ("8FC4E8", "4F86B8", "F2C14E", "8A4A2E"), ("F2A0B4", "B85A78", "FFF6E4", "4F6FB0"), ("F6E3B4", "D09A3A", "B8482E", "B8482E"), ("A8D48A", "5F9A4A", "E8694A", "B8482E")]
    L.caixa((0, .0, 9), (70, .10, 40), "6A6F7A", "m24_asfalto", .01); L.caixa((0, .06, 1.3), (30, .16, 2.0), "E8E0CE", "m24_calcada", .02)
    NM = {0: ("PADARIA", "B8402F"), 3: ("BAZAR", "2F5F9A"), 5: ("AÇOUGUE", "8A4A2E")}
    for i, (x, z, a) in enumerate(((-16.2, -1.6, 0), (16.2, -1.6, 0), (-22, -1.8, 0), (22, -1.8, 0), (-28, -1.6, 0), (28, -1.6, 0), (-14.5, 19, pi), (-8.7, 19, pi), (-2.9, 19, pi), (2.9, 19, pi), (8.7, 19, pi), (14.5, 19, pi))): nm = NM.get(i % 6); an = 1 + (i * 5) % 2; sobrado(Lug(S, (x, .1, z), a), 5.4, 3.4 if an == 1 else 5.7, *C[(i * 5 + 1) % 6], an, "telha" if i % 3 else "laje", nm and nm[0], nm and (nm[1], nm[1]), i)
    for x, z in ((-12.8, 3.4), (12.9, 3.2)): arvore(L, x, z, 1.5, sem=int(x + 20))
    for x in (-7.2, 9.2):
        L.tubo([(x, 0, 3.0), (x, 7.4, 3.0)], .10, "8A8478", "m16_pedra", 10); L.caixa((x, 6.9, 3.0), (1.7, .10, .10), "6A5A4C", MD, .01); [L.torno([(.05, 0), (.07, .05), (.03, .12)], (x + q, 6.95, 3.0), "8FB0A8", "m16_ceramica", 10) for q in (-.7, 0, .7)]
        L.tubo([(x, 6.0, 3.0), (x, 6.3, 3.9), (x, 6.25, 4.3)], .035, "8A929C", MT, 8); L.caixa((x, 6.20, 4.4), (.26, .10, .50), "FFE9B8", "m16_luz", .03)
    for q in (-.7, 0, .7):
        for a, b in ((-28, -7.2), (-7.2, 9.2), (9.2, 30)): L.tubo([(a + (b - a) * u + (q if a != -28 else 0), 7.05 - 2.2 * u * (1 - u), 3.0 + q * .2) for u in np.linspace(0, 1, 13)], .014, "22242C", "m16_borracha", 4)
def nuvem():
    r = np.random.default_rng(11); B = []
    D = lambda: (r.uniform(0, 2 * pi), r.uniform(0, 1) ** .6)
    for i in range(64): a, q = D(); B.append((math.cos(a) * 34 * q, 17.4 + r.uniform(-.8, 1.0), -24 + math.sin(a) * 14 * q, r.uniform(2.8, 4.4)))       # base larga, atras da escola e avancando por cima do telhado
    for i in range(60): a, q = D(); B.append((math.cos(a) * 24 * q - 1, 22.5 + r.uniform(-1.4, 2.6), -27 + math.sin(a) * 9 * q, r.uniform(3.2, 5.0)))
    for i in range(46): a, q = D(); B.append((math.cos(a) * 15 * q - 3, 29 + r.uniform(-2, 3.2), -29 + math.sin(a) * 7 * q, r.uniform(3.0, 5.0)))
    for i in range(26): a, q = D(); B.append((math.cos(a) * 9 * q - 4, 36 + r.uniform(-2, 2.4), -30 + math.sin(a) * 5 * q, r.uniform(2.6, 4.0)))
    for i in range(14): B.append((r.choice((-1, 1)) * r.uniform(28, 40), 21 + r.uniform(-2, 3), -30 + r.uniform(-5, 5), r.uniform(2.0, 3.4)))
    for x, y, z, e in list(B):                                               # filhotes por cima de cada bola: vira couve-flor, nunca pedra
        for _ in range(7): v = r.normal(size=3); v[1] = abs(v[1]) * .8 - .15; v /= np.linalg.norm(v); B.append((x + v[0] * e * 1.0, y + v[1] * e * .95, z + abs(v[2]) * e * .85, e * r.uniform(.30, .52)))
    V, F, _ = [], [], 0; import bmesh; bm = bmesh.new()
    from mathutils import Matrix
    for x, y, z, e in B: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=e, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1.12, .86, 1.05, 1)))
    me = bpy.data.meshes.new("n"); bm.to_mesh(me); o = bpy.data.objects.new("n", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .40; bpy.context.view_layer.update(); k = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = [v.co.copy() for v in k.vertices]; N = [v.normal.copy() for v in k.vertices]; F = [tuple(p.vertices) for p in k.polygons]; V = []
    for p, n in zip(P, N):                                                   # gomos de couve-flor em tres tamanhos
        d = 0
        for f, a in ((.30, .55), (.75, .42), (1.5, .20)): d += a * (1 - 2 * abs(noise.noise(p * f + Vector((3.1, 7.7, 1.3)))) ) * .8
        q = p + n * d; q.y = max(q.y, 14.2 + .5 * noise.noise(p * .35)); V.append(tuple(q))
    print("nuvem", len(V)); poe("S_39_nuvem", "m22_nuvem39", V, F, (1, 1, 1), True)
def pecas():
    L = Lug("jangada39", (0, 0, 0)); mesa(L, .11, -1, -.375, 0, "E2B878", so=(-1,)); mesa(L, .11, -1, .375, 0, "D8A864", so=(1,))      # so as pernas de fora viram grade; no meio, amarra de corda
    for z in (-.36, 0, .36): L.tubo([(-.13, .10, z), (-.10, .145, z), (.10, .145, z + .03), (.13, .10, z + .03)], .018, "D9C08A", "m22_corda38", 8)
    L.tubo([(.52, .10, -.40), (.55, 2.02, -.44)], .022, "C89058", "m22_madeira38", 10); L.caixa((.552, 2.06, -.44), (.30, .09, .08), "D8483E", PL, .015); L.caixa((.552, 2.16, -.44), (.28, .13, .06), "F2C230", "m22_corda38", .02)      # mastro = vassoura
    for y in (.20, .30): L.tubo([(.50, y, -.46), (.56, y, -.36), (.62, y, -.42), (.50, y, -.46)], .014, "D9C08A", "m22_corda38", 6)
    for q, c in ((0, "FFF6E4"), (.004, "FFF6E4")): grade("jangada39", (lambda u, v, q=q: (.53 - .62 * (u if q else 1 - u), 1.92 - .46 * v, -.44 - .05 * math.sin((u if q else 1 - u) * 5) + q)), 12, 5, c, "m16_pano")
    P = Lug("jangada39", (.22, 1.70, -.475)); P.bola((0, .03, 0), .075, "2A2430", PP, 14)
    for s in (-1, 1): P.bola((s * .028, .04, .062), .017, "FFF6E4", PP, 8); L.tubo([(.22 - s * .11, 1.58, -.455), (.22 + s * .11, 1.66, -.455)], .014, "2A2430", PP, 6)
    L.caixa((0, .03, 0), (1.36, .11, .84), "4F86B8", "m16_pano", .05)       # colchonete embaixo: por isso boia
    L = Lug("carteira39", (0, 0, 0)); mesa(L, .0, 1); L.caixa((.1, .035, .1), (.30, .02, .22), "F6F1E6", PP, .004, G(.2))
    L = Lug("cadeira39", (0, 0, 0)); L.caixa((0, .0, 0), (.44, .05, .42), "D8743A", PL, .02); L.caixa((0, .42, -.20), (.42, .26, .05), "D8743A", PL, .02); [L.tubo([(s * .19, .50, -.20), (s * .19, .0, -.20), (s * .19, -.42, -.21)], .017, "8E99A6", MT, 8) for s in (-1, 1)]; [L.tubo([(s * .19, .0, .18), (s * .19, -.42, .19)], .017, "8E99A6", MT, 8) for s in (-1, 1)]
    L = Lug("impressora39", (0, 0, 0)); L.caixa((0, .13, 0), (.56, .24, .42), "E6DFCC", PL, .04); L.caixa((0, .265, -.03), (.48, .05, .32), "CFC6B0", PL, .02); L.caixa((0, .15, .205), (.42, .05, .03), "2A2E38", PL, .008); L.caixa((0, .10, .26), (.38, .02, .16), "CFC6B0", PL, .008); L.caixa((0, .39, -.14), (.36, .28, .008), "FFFFFF", PP, .002, G(-.22, "x")); L.caixa((0, .125, .30), (.30, .006, .20), "FFFFFF", PP, .002, G(.25, "x")); [L.caixa((.15 + .045 * i, .235, .175), (.03, .02, .03), ("4CAF50", "F2C230", "D8322F")[i], "m16_luz", .005, G(.5, "x")) for i in range(3)]; L.caixa((-.16, .20, .212), (.14, .05, .008), "2F5F86", PP, .002)
    L = Lug("sombrinha39", (0, 0, 0)); n = 8                                 # aberta, cabo para baixo; origem na mao
    for i in range(n):
        a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; f = lambda u, v: (lambda a, q: (math.cos(a) * q * .62 * (1 - .07 * math.sin(pi * u) * v), .74 + .20 * math.cos(v * 1.35) - .03 * math.sin(pi * u) * v * 0 + .0, math.sin(a) * q * .62 * (1 - .07 * math.sin(pi * u) * v)))(a0 + (a1 - a0) * u, math.sin(v * 1.35) / math.sin(1.35)); c = ("E8574A", "F6F1E6")[i % 2]
        grade("sombrinha39", lambda u, v: f(1 - u, v), 5, 7, c, "m16_pano"); grade("sombrinha39", lambda u, v: tuple(A(f(u, v)) - A([0, .006, 0])), 5, 7, mistura_(c, "3A2A30", .25), "m16_pano"); L.tubo([(0, .92, 0), tuple(A(f(0, .55)) - A([0, .012, 0])), tuple(A(f(0, 1)) - A([0, .008, 0]))], .006, "5A626C", MT, 5)
    L.tubo([(0, -.02, 0), (0, .98, 0)], .011, "5A626C", MT, 8); L.tubo([(0, .02, 0), (0, -.08, 0), (.03, -.12, 0), (.07, -.10, 0)], .017, "8A4A2E", MD, 8)
    L = Lug("gravata39", (0, 0, 0)); L.caixa((0, 0, 0), (.055, .05, .022), "8A2A34", "m16_pano", .008); V = [(-.022, -.02, .008), (.022, -.02, .008), (.045, -.24, .012), (0, -.29, .012), (-.045, -.24, .012)]; poe("gravata39", "m16_pano", V, [(4, 3, 2, 1, 0)], hexa("A8323E")); poe("gravata39", "m16_pano", [(a, b, c - .012) for a, b, c in V], [(0, 1, 2, 3, 4)], hexa("8A2A34"))
    for i, (c, d) in enumerate((("D8483E", "F2C230"), ("4F6FB0", "E8894A"), ("7A5AA0", "F1EADB"))): L = Lug("mochila39_%d" % i, (0, 0, 0)); L.caixa((0, 0, 0), (.34, .42, .20), c, "m16_pano", .07); L.caixa((0, -.07, .11), (.25, .20, .06), d, "m16_pano", .03); L.tubo([(-.05, .20, 0), (-.03, .26, 0), (.03, .26, 0), (.05, .20, 0)], .012, d, "m16_pano", 7); [L.tubo([(s * .10, .17, -.09), (s * .13, .05, -.16), (s * .11, -.16, -.10)], .018, d, "m16_pano", 7) for s in (-1, 1)]
    L = Lug("papel39", (0, 0, 0)); [grade("papel39", (lambda u, v, s=s: (.21 * ((u if s > 0 else 1 - u) - .5), .03 * math.sin((u if s > 0 else 1 - u) * 5) + s * .001, .29 * (.5 - v))), 6, 3, "FBF8EE", PP) for s in (1, -1)]
    for i, c in enumerate(("E8574A", "3FA05A", "F2B93B")): L = Lug("caderno39_%d" % i, (0, 0, 0)); L.caixa((0, 0, 0), (.20, .025, .27), c, PP, .004); L.caixa((.004, 0, 0), (.19, .018, .262), "FBF8EE", PP, .002); [L.tubo([(-.10, .016 * math.cos(q), z), (-.112, 0, z)], .003, "8E99A6", MT, 4) for z in np.linspace(-.12, .12, 10) for q in (0, pi)]
if __name__ == "__main__": MAPA["lampadas"].clear(); O.clear(); corredor(); fachada(); rua(); nuvem(); pecas(); exporta("temporal39")
