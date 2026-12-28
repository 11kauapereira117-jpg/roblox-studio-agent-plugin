"""Cidade das nuvens (feito por programa). V35=.../v35 FONTE24=F FONTE25=F blender -b --factory-startup --python-exit-code 1 -P kit_cidade39.py -- PASTA
cidade39.glb
Mundo "praca39" (dia) e "praca39f" (temporal), chao .06: fonte em (0,0) raio 1.5; palco x +-3.2, z -7.4 a -4.6, piso 1.30; poste (4.2, 1.5); casas ao fundo z -13; lado z+ : casa do Teo (centro x -4, fachada z 10.5 olhando para -z, varanda y 3.0, z 9.3 a 10.5, x -5.6 a -2.4; janela do quarto x -4) e casa da vizinha (centro x 3, laje y 3.5, antena em (3.6, 3.5, 11.6)).
Mundo "quarto39": x +-2.6, z -2.2 a 2.4 (aberto na frente), cama x 1.0 a 2.4, armario fundo x -2.2 a -.7 (portas soltas: portaarm39), janela x .35 z -2.2.
Mundo "escola39d": escola de dia, sem agua. Nuvens: nuvinha39 (raio .34), nuvemm39 (1.0), nuvemg39 (3.6 x 1.2); chuva: chuvinha39 (r .27 h .62), chuvam39 (r .75 h 1.9), chuvag39 (3.0 x 1.4 h 1.9), origem no alto."""
import os, sys, math
sys.path[:0] = [os.path.abspath(os.environ["V35"]), os.path.dirname(os.path.abspath(__file__))]
import kit_tempestade as T39
from kit_tempestade import *
import bmesh
from mathutils import Matrix
def nuvem_(nome, sx, sy, sz, n, e, sem, vox):
    r = np.random.default_rng(sem); bm = bmesh.new(); B = []
    for i in range(n): a = r.uniform(0, 2 * pi); q = r.uniform(0, 1) ** .6; alto = r.uniform(0, 1) * (1 - q); B.append((math.cos(a) * sx * q, sy * 1.5 * alto, math.sin(a) * sz * q, e * r.uniform(.75, 1.2)))
    for x, y, z, k in list(B):
        for _ in range(5): v = r.normal(size=3); v[1] = abs(v[1]) * .8 - .1; v /= np.linalg.norm(v); B.append((x + v[0] * k, y + v[1] * k * .9, z + v[2] * k, k * r.uniform(.34, .55)))
    for x, y, z, k in B: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=k, matrix=Matrix.Translation((x, y, z)))
    me = bpy.data.meshes.new("n"); bm.to_mesh(me); o = bpy.data.objects.new("n", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; bpy.context.view_layer.update(); k = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    P = [v.co.copy() for v in k.vertices]; N = [v.normal.copy() for v in k.vertices]; F = [tuple(p.vertices) for p in k.polygons]; V = []; f = .9 / e; lo, hi = min(p.y for p in P), max(p.y for p in P)
    for p, q in zip(P, N): d = e * .16 * (1 - 2 * abs(noise.noise(p * f + Vector((3.1, 7.7, 1.3))))) + e * .08 * (1 - 2 * abs(noise.noise(p * f * 2.4))); c = p + q * d; c.y = max(c.y, -.25 * e + .05 * e * noise.noise(p * f)); V.append(tuple(c))
    poe(nome, "m22_nuvinha39", V, F, A([(max(0, min(1, (v[1] - lo) / (hi - lo))),) * 3 for v in V], float), True); print("nuvem", nome, len(V))
def chuva_(nome, rx, rz, h, n, sem):                                          # riscos soltos: cada um com sua fase; o material faz cair
    r = np.random.default_rng(sem); V, F, C = [], [], []
    for i in range(n):
        a = r.uniform(0, 2 * pi); q = r.uniform(0, 1) ** .5; x, z = math.cos(a) * rx * q, math.sin(a) * rz * q; f, vel = r.uniform(0, 1), r.uniform(.6, 1)
        for g_ in (0, pi / 2):
            w = .0045 if h < 1 else .008; dx, dz = math.cos(g_) * w, math.sin(g_) * w; k = len(V); V += [(x - dx, 0, z - dz), (x + dx, 0, z + dz), (x + dx, -h, z + dz), (x - dx, -h, z - dz)]; C += [(0, f, vel)] * 2 + [(1, f, vel)] * 2; F += [(k, k + 1, k + 2, k + 3)]
    poe(nome, "m22_chuvinha39", V, F, A(C, float), False)
def praca():
    S = "S_39_praca"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(3)
    L.caixa((0, .0, 0), (80, .10, 80), "6A6F7A", "m24_asfalto", .01)
    for i in range(-15, 16):                                                 # piso da praca: pedra portuguesa em ondas
        for j in range(-13, 13): L.caixa((i * .62, .055, j * .62), (.60, .05, .60), "F1EADB" if math.sin(i * .62 * 1.1 + 1.6 * math.sin(j * .62 * .9)) > -.15 else "4A5260", "m22_piso", .006)
    L.torno([(1.72, .0), (1.72, .50), (1.66, .58), (1.46, .58), (1.42, .50), (1.42, .10)], (0, .06, 0), "E9DFC6", "m16_pedra", 40, tampa=False); L.torno([(.001, .10), (1.44, .10)], (0, .10, 0), "4E8FA0", "m16_ceramica", 40)
    L.torno([(.30, .1), (.22, .30), (.16, .8), (.20, 1.0), (.74, 1.10), (.80, 1.20), (.72, 1.20), (.18, 1.12), (.12, 1.5), (.14, 1.62), (.40, 1.70), (.42, 1.78), (.10, 1.76), (.06, 2.0), (.001, 2.06)], (0, .1, 0), "F3EBD8", "m16_pedra", 36)
    # palco
    P = Lug(S, (0, 0, -6)); P.caixa((0, 1.24, 0), (6.4, .12, 2.9), "A8703F", "m22_madeira38", .01); P.caixa((0, .62, 1.40), (6.4, 1.14, .06), "B8382E", "m16_pano", .02); [P.caixa((x, .62, 0), (.06, 1.14, 2.8), "8A2F22", "m16_pano", .02) for x in (-3.15, 3.15)]
    for i in range(16): P.caixa((-3.0 + .4 * i, 1.02, 1.45), (.36, .30, .02), ("F2C230", "FFF6E4")[i % 2], "m16_pano", .01)
    [P.tubo([(x, 1.2, z), (x, 4.6, z)], .05, "C9D0D8", MT, 10) for x in (-3.1, 3.1) for z in (-1.3,)]; P.caixa((0, 4.3, -1.3), (6.6, .95, .12), "2F5F86", PL, .04); P.escreve("GRANDE FESTA DA FONTE", (0, 4.30, -1.22), .42, "F2C230"); P.caixa((0, 2.5, -1.36), (6.1, 2.6, .05), "D8483E", "m16_pano", .02); [P.caixa((-2.9 + .58 * i, 2.5, -1.32), (.10, 2.6, .05), "B8382E", "m16_pano", .02) for i in range(11)]
    for i in range(3): P.caixa((-3.75, .22 + .38 * i, -.5 + 0 * i), (.9 - .28 * i, .34, 1.2), "8A5A34", "m22_madeira38", .01)
    # postes com luz e bandeirinhas
    for x, z in ((4.2, 1.5), (-4.6, -1.6), (-4.6, 4.2), (6.2, -4.2)):
        L.tubo([(x, 0, z), (x, 4.0, z)], .075, "2F4A46", MT, 12); L.torno([(.16, 0), (.18, .10), (.09, .30)], (x, .05, z), "2F4A46", MT, 16); L.bola((x, 4.15, z), .20, "FFF0C8", "m16_luz", 16)
    for k, (a, b) in enumerate((((-4.6, -1.6), (6.2, -4.2)), ((-4.6, 4.2), (4.2, 1.5)), ((-4.6, -1.6), (4.2, 1.5)))):
        for i in range(22): u = (i + .5) / 22; x, z = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; y = 3.95 - .8 * math.sin(pi * u); c = hexa(("E8574A", "F2B93B", "4F6FB0", "7CB85A", "F6F1E6")[(i + k) % 5]); V = [(x - .15, y, z), (x + .15, y, z), (x + .15, y - .34, z), (x, y - .24, z), (x - .15, y - .34, z)]; poe(S, PP, V, [(0, 3, 4), (0, 1, 3), (1, 2, 3)], c); poe(S, PP, [(p, q, w - .004) for p, q, w in V], [(4, 3, 0), (3, 1, 0), (3, 2, 1)], c)
    # casas em volta
    C = [("F6C65A", "C8763A", "3F7FA8", "3F7FA8"), ("F08A6A", "B8503A", "FFF6E4", "2F5A8A"), ("8FC4E8", "4F86B8", "F2C14E", "8A4A2E"), ("F2A0B4", "B85A78", "FFF6E4", "4F6FB0"), ("F6E3B4", "D09A3A", "B8482E", "B8482E"), ("A8D48A", "5F9A4A", "E8694A", "B8482E")]; NM = {1: ("PASTELARIA", "B8402F"), 4: ("FARMÁCIA", "2F5F9A"), 6: ("PREFEITURA", "2F5F86"), 9: ("AÇOUGUE", "8A4A2E")}
    Q = [(-14.5, -13, 0), (-8.7, -13, 0), (-2.9, -13, 0), (2.9, -13, 0), (8.7, -13, 0), (14.5, -13, 0), (-13.5, -6, pi / 2), (-13.5, 0, pi / 2), (-13.5, 6, pi / 2), (13.5, -6, -pi / 2), (13.5, 0, -pi / 2), (13.5, 6, -pi / 2), (-15.5, 14, pi), (-9.9, 14, pi), (9.0, 14, pi), (14.8, 14, pi)]
    for i, (x, z, a) in enumerate(Q): nm = NM.get(i); an = 1 + (i * 5) % 2; sobrado(Lug(S, (x, .05, z), a), 5.4, 3.4 if an == 1 else 5.7, *C[(i * 5 + 1) % 6], an, "telha" if i % 3 else "laje", nm and nm[0], nm and (nm[1], nm[1]), i)
    for x, z in ((-7.6, -4.4), (8.0, -7.0), (-8.2, 6.2), (8.6, 5.2)): arvore(L, x, z, 1.25, sem=int(x + 20))
    for i in range(40): a = i * 2 * pi / 40; x, z = math.cos(a) * 34, math.sin(a) * 34; h = 7 + 5 * r.random(); L.caixa((x, h / 2, z), (5, h, 5), C[i % 6][0], RB, .02, G(-a)) ; [L.caixa((x * .92, 1.6 + 2.2 * q, z * .92), (.9, 1.2, .9), "3A4A5A", PL, .01, G(-a)) for q in range(int(h / 2.4))]
    # casa do Teo (olha para -z)
    H = Lug(S, (-4, .05, 10.6), pi); c = "8FC4E8"
    for a, b, d, e in ((-2.6, -.55, 0, 6.0), (.55, 2.6, 0, 6.0), (-.56, .56, 2.35, 3.05), (-.56, .56, 5.15, 6.0)): H.caixa(((a + b) / 2, (d + e) / 2, -.1), (b - a, e - d, .2), c, RB, .01)
    H.caixa((0, 3, -2.2), (5.2, 6, .2), c, RB, .01); [H.caixa((s * 2.55, 3, -1.2), (.12, 6, 2.2), c, RB, .01) for s in (-1, 1)]; H.caixa((0, 4.1, -2.0), (5, 2.2, .1), "F6E3B4", RB, .01); H.caixa((0, 1.2, -.04), (1.1, 2.35, .08), "B8482E", MD, .02); H.bola((.38, 1.15, .02), .05, "E8C860", MT, 10); H.caixa((0, 3.0, -1.1), (5.1, .1, 2.1), "C89A62", "m22_madeira38", .01)
    for s in (-1, 1): H.caixa((s * .62, 4.1, .02), (.14, 2.2, .12), "FFF6E4", MD, .02); H.caixa((s * 1.7, 1.55, .02), (1.1, 1.1, .08), "FFF6E4", MD, .02); H.caixa((s * 1.7, 1.55, .06), (.94, .94, .05), "BCD6EA", "m16_vidrop", .005); H.caixa((s * 1.7, 4.2, .02), (1.0, 1.1, .08), "FFF6E4", MD, .02); H.caixa((s * 1.7, 4.2, .06), (.84, .94, .05), "FFD98A", "m16_janela", .005)
    H.caixa((0, 2.92, .62), (3.4, .14, 1.3), "FFF6E4", RB, .02)
    for x in np.linspace(-1.62, 1.62, 13): H.tubo([(x, 3.0, 1.2), (x, 3.86, 1.2)], .018, "3E6FB0", MT, 6)
    for s in (-1, 1): [H.tubo([(s * 1.64, 3.0, z), (s * 1.64, 3.86, z)], .018, "3E6FB0", MT, 6) for z in (.2, .55, .9)]; H.tubo([(s * 1.64, 3.88, 0), (s * 1.64, 3.88, 1.2)], .03, "3E6FB0", MT, 8)
    H.tubo([(-1.66, 3.88, 1.2), (1.66, 3.88, 1.2)], .03, "3E6FB0", MT, 8)
    for i in range(18): x = -2.75 + 5.5 * (i + .5) / 18; H.tubo([(x, 6.0, .35), (x, 7.1, -1.6)], .17, ("C8603A", "B5532F", "D8764A")[(i * 7) % 3], "m16_ceramica", 7)
    # casa da vizinha: terrea, com laje, varal e antena
    N = Lug(S, (3, .05, 10.6), pi); N.caixa((0, 1.7, -1.4), (5.2, 3.4, 2.8), "F2A0B4", RB, .02); N.caixa((0, 3.47, -1.4), (5.5, .12, 3.1), "FFF6E4", RB, .02); N.caixa((-1.2, 1.15, .04), (1.0, 2.2, .08), "FFF6E4", MD, .02); [N.caixa((x, 1.6, .03), (1.3, 1.1, .08), "FFF6E4", MD, .02) for x in (.9,)]; N.caixa((.9, 1.6, .07), (1.14, .94, .05), "FFD98A", "m16_janela", .005)
    [N.caixa((.35 + .37 * i, .25, .35), (.26, .30, .26), "B5532F", "m16_ceramica", .03) for i in range(4)]; [N.bola((.35 + .37 * i, .55, .35), .17, ("E8574A", "F2C230", "E88AB0", "F6F1E6")[i], "m22_grama", 10) for i in range(4)]
    N.tubo([(-.6, 3.5, -1.0), (-.6, 5.3, -1.0)], .030, "8E99A6", MT, 8); [N.tubo([(-.6 - w, 5.3 - .16 * i, -1.0), (-.6 + w, 5.3 - .16 * i, -1.0)], .014, "8E99A6", MT, 6) for i, w in enumerate((.32, .44, .56, .68))]
    N.torno([(.001, 0), (.75, .0), (.78, .75), (.60, .92), (.001, .95)], (-1.8, 3.53, -2.0), "3F7FC8", PL, 24)
def quarto():
    S = "S_39_quarto"; L = Lug(S, (0, 0, 0))
    for i in range(18): L.caixa((-2.6 + .30 * i, .0, .2), (.29, .06, 5.2), ("C08A54", "B57F4A", "C99560")[i % 3], "m22_madeira38", .004)
    p = "8CC6D8"; [L.caixa(((a + b) / 2, (c + d) / 2, -2.28), (b - a, d - c, .12), p, RB, .004) for a, b, c, d in ((-2.7, -.25, 0, 3), (.95, 2.7, 0, 3), (-.25, .95, 0, 1.0), (-.25, .95, 2.3, 3))]; [L.caixa((s * 2.68, 1.5, .1), (.12, 3, 4.8), p, RB, .004) for s in (-1, 1)]; L.caixa((0, .09, -2.2), (5.3, .14, .04), "FFF6E4", MD, .01)
    for x in (-.28, .98): L.caixa((x, 1.65, -2.2), (.09, 1.4, .14), "FFF6E4", MD, .01)
    for y in (.97, 2.33): L.caixa((.35, y, -2.18), (1.4, .09, .20), "FFF6E4", MD, .01)
    L.caixa((.35, 1.65, -3.6), (6, 4, .05), "A8DCF4", "m16_luz", .01); [L.bola((x, y, -3.4), e, "FFFFFF", "m16_luz", 14, (1.6, .8, .2)) for x, y, e in ((.0, 1.95, .22), (.3, 2.02, .26), (.9, 1.6, .16))]
    # cama
    L.caixa((1.75, .28, -.95), (1.30, .30, 2.1), "8A5A34", "m22_madeira38", .03); L.caixa((1.75, .50, -.90), (1.22, .24, 1.96), "F6F1E6", "m16_pano", .07); L.caixa((1.75, .60, -.50), (1.28, .16, 1.30), "E8574A", "m16_pano", .06); L.caixa((1.75, .70, -1.60), (.80, .16, .42), "FFF6E4", "m16_pano", .07); L.caixa((1.75, .75, -2.05), (1.34, .90, .08), "8A5A34", "m22_madeira38", .03)
    # armario aberto na frente
    A_ = Lug(S, (-1.45, 0, -1.90)); [A_.caixa((s * .78, 1.12, 0), (.06, 2.2, .60), "D8A864", "m22_madeira38", .01) for s in (-1, 1)]; A_.caixa((0, 2.24, 0), (1.66, .07, .66), "C08A54", "m22_madeira38", .01); A_.caixa((0, .10, 0), (1.56, .12, .60), "C08A54", "m22_madeira38", .01); A_.caixa((0, 1.12, -.29), (1.56, 2.2, .03), "6A4426", MD, .004); A_.caixa((0, 1.55, 0), (1.5, .04, .54), "C08A54", MD, .004)
    M = Lug(S, (2.30, 0, 1.15), -pi / 2); M.caixa((0, .74, 0), (1.2, .05, .55), "D8A864", "m22_madeira38", .01); [M.caixa((s * .55, .36, 0), (.05, .72, .5), "C08A54", MD, .01) for s in (-1, 1)]; M.caixa((-.2, 1.02, -.12), (.62, .42, .05), "23262C", PL, .02); M.caixa((-.2, 1.02, -.09), (.56, .36, .01), "5FB8D8", "m16_luz", .004)
    for i, (x, y, w, h, c) in enumerate(((-2.0 + 3.75, 2.05, .7, .9, "F2C230"), (-.0 - .55 + .02, 2.72, .1, .1, p))): L.caixa((x, y, -2.20), (w, h, .02), c, PP, .004)
    L.bola((1.75, 2.10, -2.17), .22, "E8574A", PP, 20, (1, 1, .06)); L.escreve("GOL", (1.75, 1.74, -2.185), .17, "2A2430"); L.caixa((-.2, .045, .7), (2.0, .03, 1.5), "F2B93B", "m16_pano", .01); L.caixa((-.2, .05, .7), (1.7, .03, 1.2), "E8574A", "m16_pano", .01)
    Q = Lug("S_39_quartot", (0, 0, 0)); Q.caixa((0, 3.05, .1), (5.5, .1, 5), "F6F1E6", RB, .004)
def aulafundo():                                                              # parede de tras da sala do mundo "aula" (z 5.3), para filmar a turma de frente
    S = "S_39_aulafundo"; L = Lug(S, (0, 0, 5.36), pi); L.caixa((0, 2.4, 0), (9.6, 4.8, .12), "F0C25E", PP, .004); L.caixa((0, .55, .08), (9.6, 1.1, .06), "3F8E86", MD, .01); L.caixa((0, 1.12, .10), (9.6, .09, .12), "FFF1DC", MD, .01); L.caixa((0, 2.75, .08), (3.6, 1.5, .05), "8A5A34", MD, .02); L.caixa((0, 2.75, .11), (3.4, 1.3, .03), "4F86B8", PP, .004); L.escreve("FEIRA DE CIÊNCIAS", (0, 3.05, .13), .32, "FFF6E4"); L.escreve("HOJE", (0, 2.50, .13), .40, "F2C230")
    for s in (-1, 1): L.caixa((s * 3.2, 1.0, .25), (1.7, 1.9, .40), "C08A54", "m22_madeira38", .02); [L.caixa((s * 3.2 - .65 + .19 * i, .62 + .72 * j, .42), (.14, .42 + .05 * (i % 3), .12), ("E2574C", "3E7FC1", "F2A02E", "4FA04A", "9B6AD8")[(i + j) % 5], PP, .01) for i in range(8) for j in range(2)]; L.bola((s * 3.2, 2.2, .25), .24, "4F86D8" if s > 0 else "E2574C", PL, 18); [L.caixa((s * (2.35 + .9 * j), 3.2, .08), (.62, .46, .02), ("FFF6E8", "FFE3EA")[j], PP, .004) for j in (0, 1)]
def pecas_():
    V, F, C = [], [], []
    for i in range(13):
        for j in range(15): u, v = i / 12, j / 14; a = u * pi * 2; q = .15 + .10 * v * v; V.append((math.cos(a) * q * 1.4, -1.45 * v, math.sin(a) * q)); C.append((.5, v, 0))
    for i in range(12):
        for j in range(14): k = i * 15 + j; F.append((k, k + 1, k + 16, k + 15))
    poe("cachoeira39", "m22_queda39", V, F, A(C, float), True)
    nuvem_("nuvinha39", .24, .10, .19, 12, .13, 5, .022); nuvem_("nuvemm39", .75, .26, .55, 18, .36, 8, .05); nuvem_("nuvemg39", 1.55, .34, .62, 26, .52, 12, .08)
    chuva_("chuvinha39", .26, .22, .62, 46, 1); chuva_("chuvam39", .80, .62, 1.95, 130, 2); chuva_("chuvag39", 1.75, .85, 1.95, 260, 3)
    L = Lug("portaarm39", (0, 0, 0)); L.caixa((.39, 1.1, 0), (.77, 2.06, .05), "E2B878", "m22_madeira38", .015); L.caixa((.39, 1.1, .03), (.58, 1.80, .02), "D8A864", "m22_madeira38", .01); L.bola((.68, 1.1, .06), .035, "8E99A6", MT, 10)      # dobradica em x 0
    for i, (c, d) in enumerate((("F6F1E6", "E8574A"), ("4F86D8", "F2C230"), ("E8574A", "FFFFFF"), ("F2C230", "4F6FB0"))):      # cueca: frente e verso, com bolinhas
        n = "cueca39_%d" % i; L = Lug(n, (0, 0, 0)); L.caixa((0, .11, 0), (.40, .07, .09), d, "m16_pano", .02); V = [(-.20, .08), (.20, .08), (.215, -.03), (.075, -.17), (-.075, -.17), (-.215, -.03)]
        for z, s in ((.045, 1), (-.045, -1)): poe(n, "m16_pano", [(a, b, z + s * .015 * math.cos(a * 7)) for a, b in V], [tuple(range(6))[::-1] if s > 0 else tuple(range(6))], hexa(c)); [L.bola((x, y, z + s * .012), .020, d, "m16_pano", 8, (1, 1, .3)) for x, y in ((-.11, .02), (0, .04), (.11, .02), (-.05, -.06), (.05, -.06), (0, -.12))]
        poe(n, "m16_pano", [(a, b, z) for a, b in V for z in (.045, -.045)], [(2 * j, 2 * j + 1, 2 * ((j + 1) % 6) + 1, 2 * ((j + 1) % 6)) for j in (1, 3, 5)] , hexa(c)); poe(n, "m16_pano", [(a, b, z * .98) for a, b in V for z in (.045, -.045)], [(2 * j, 2 * j + 1, 2 * ((j + 1) % 6) + 1, 2 * ((j + 1) % 6))[::-1] for j in (1, 3, 5)], hexa(c))
    L = Lug("saco39", (0, 0, 0)); L.caixa((0, .0, 0), (.50, .50, .50), "F1EADB", PP, .05); L.escreve("MERCADO", (0, .17, .252), .075, "D8322F"); [L.caixa((s * .10, .02, .25), (.09, .10, .008), "1E1A20", PP, .02) for s in (-1, 1)]; [L.tubo([(s * .16 - .07, .24, 0), (s * .16 - .05, .37, 0), (s * .16 + .05, .37, 0), (s * .16 + .07, .24, 0)], .016, "F1EADB", PL, 7) for s in (-1, 1)]
    L = Lug("esponja39", (0, 0, 0)); L.caixa((0, 0, .03), (.26, .16, .08), "F2C230", "m22_reboco", .02); L.caixa((0, 0, -.025), (.26, .16, .03), "3E8F5A", "m22_grama", .01)
    L = Lug("coxinha39", (0, 0, 0)); L.torno([(.001, 0), (.085, .008), (.115, .050), (.110, .10), (.075, .16), (.030, .215), (.008, .25), (.001, .255)], (0, 0, 0), "D9913E", "m22_reboco", 20); [L.bola((.10 * math.cos(q * 2.4) * (1 - .2 * (q % 3)), .03 + .045 * (q % 4), .10 * math.sin(q * 2.4) * (1 - .2 * (q % 3))), .012, "B8702A", "m22_reboco", 5) for q in range(22)]
    L = Lug("bandeja39", (0, 0, 0)); L.caixa((0, 0, 0), (.95, .025, .55), "C8CDD4", MT, .01); [L.caixa((0, .03, s * .27), (.95, .06, .015), "C8CDD4", MT, .005) for s in (-1, 1)]; [L.caixa((s * .47, .03, 0), (.015, .06, .55), "C8CDD4", MT, .005) for s in (-1, 1)]
    def placa(n, li, w=1.5, h=.8, c="2E3A34", b="8A5A34"):
        L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (w, h, .05), b, MD, .02); L.caixa((0, 0, .022), (w - .08, h - .08, .02), c, PP, .004); [L.escreve(t, (0, y, .040), e, k) for t, y, e, k in li]
    import json                                                             # texto das placas e do episodio: fica num arquivo privado (PLACAS39=arquivo.json: {"placaa39": [[texto, altura, tamanho, cor], ..]}); sem ele saem placas neutras
    TX = json.load(open(os.environ["PLACAS39"])) if os.environ.get("PLACAS39") else {}
    for n, li, r in (("placaa39", [["PROMOÇÃO", .03, .24, "F2C230"]], ()), ("placab39", [["ABERTO", .03, .26, "F2C230"]], ()), ("placac39", [["OFERTA", .02, .28, "D8322F"]], (1.35, .8, "FFF1C8", "D8322F"))): placa(n, TX.get(n, li), *r)
    L = Lug("guardanapo39", (0, 0, 0)); [grade("guardanapo39", (lambda u, v, s=s: (.24 * ((u if s > 0 else 1 - u) - .5), .03 * math.sin((u if s > 0 else 1 - u) * 7) * math.cos(v * 5) + s * .001, .24 * (.5 - v))), 8, 8, "FFFFFF", PP) for s in (1, -1)]
    def controle(n, costas):
        L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (.095, .30, .042), "2A2E38", PL, .015)      # em pe, frente para +z
        if not costas: L.bola((0, .115, .024), .016, "E8322F", "m16_luz", 10, (1, 1, .5)); [L.caixa((-.026 + .026 * i, .075 - .034 * j, .024), (.018, .020, .010), ("C8CDD4", "F2C230", "4F86D8", "5FB85A")[(i + j) % 4], PL, .004) for i in range(3) for j in range(6)]
        else: L.caixa((0, -.05, .022), (.074, .150, .004), "08080A", PP, .002); [L.caixa((x, -.05, .025), (.004, .15, .008), "4A505C", PL, .001) for x in (-.037, 0, .037)]; [L.tubo([(x + .007 * math.cos(q * .9), -.122 + .0022 * q, .027 + .003 * math.sin(q * .9)) for q in range(12)], .0022, "C8CDD4", MT, 4) for x in (-.019, .019)]
    controle("controle39", 0); controle("controleab39", 1); L = Lug("tampac39", (0, 0, 0)); L.caixa((0, 0, 0), (.076, .152, .010), "2A2E38", PL, .004)
    L = Lug("caixasom39", (0, 0, 0)); L.caixa((0, .45, 0), (.55, .90, .42), "23262C", PL, .03); [L.torno([(.001, -.02), (.05, -.015), (.12 * k, .0), (.17 * k, .03), (.19 * k, .03)], (0, 0, 0), "5A626C", "m16_borracha", 24) if 0 else L.bola((0, y, .20), .20 * k, "5A626C", "m16_borracha", 24, (1, 1, .16)) for y, k in ((.30, 1.0), (.68, .62))]; [L.bola((0, y, .235), .08 * k, "C8CDD4", MT, 14, (1, 1, .3)) for y, k in ((.30, 1), (.68, .8))]
    L = Lug("mic39", (0, 0, 0)); L.tubo([(0, -.12, 0), (0, .08, 0)], .020, "23262C", PL, 12); L.bola((0, .12, 0), .045, "B8BEC6", MT, 16); L.torno([(.030, .0), (.030, .018)], (0, .075, 0), "F2C230", MT, 14)
    L = Lug("pastel39", (0, 0, 0)); n = 24                                   # pastel gigante de meio metro
    V = [(-.62, -.30), (.62, -.30), (.62, .30), (-.62, .30)]; f = lambda u, v, s: ((u - .5) * 1.30, (v - .5) * .74, s * .16 * (max(0, 1 - (2 * u - 1) ** 6) * max(0, 1 - (2 * v - 1) ** 6)) ** .7 + .012 * math.sin(u * 25) * math.cos(v * 17)); [grade("pastel39", (lambda u, v, s=s: f(u if s > 0 else 1 - u, v, s)), 26, 16, "D98E36", "m22_reboco") for s in (1, -1)]
    for i in range(27):                                                       # beirada marcada com o garfo e bolhas da fritura
        x = -.61 + i * .047; [L.caixa((x, y_, .034), (.014, .070, .018), "A8601E", "m22_reboco", .004) for y_ in (-.325, .325)]
    for i in range(14): y_ = -.29 + i * .045; [L.caixa((x, y_, .034), (.070, .014, .018), "A8601E", "m22_reboco", .004) for x in (-.605, .605)]
    [L.bola((.46 * math.sin(q * 2.4), .20 * math.sin(q * 1.7 + 1), .125), .030 + .012 * (q % 3), "EDB05A", "m22_reboco", 7) for q in range(13)]
    [L.caixa((-.62 + .062 * i, y, 0), (.016, .06, .04), "B8782E", RB, .004) for i in range(21) for y in (-.345, .345)]
    L = Lug("mesafesta39", (0, 0, 0)); L.caixa((0, .74, 0), (1.5, .05, .80), "FFF6E4", "m16_pano", .02); [L.caixa((0, .52, s * .40), (1.5, .42, .02), "E8574A", "m16_pano", .008) for s in (-1, 1)]; [L.caixa((s * .75, .52, 0), (.02, .42, .80), "E8574A", "m16_pano", .008) for s in (-1, 1)]; [L.tubo([(x, .0, z), (x, .72, z)], .025, "8E99A6", MT, 8) for x in (-.62, .62) for z in (-.3, .3)]
    L.torno([(.001, 0), (.24, 0), (.24, .14), (.17, .14), (.17, .26), (.001, .26)], (-.35, .77, 0), "F6C8D4", "m16_pano", 24); [L.bola((.2 + .13 * (i % 4), .81, -.18 + .16 * (i // 4)), .045, ("6A3A24", "F2C230", "E88AB0")[i % 3], "m16_pano", 10) for i in range(12)]; [L.torno([(.02, 0), (.045, .13)], (.62, .77, -.2 + .2 * i), "F2922A", "m16_vidrop", 10) for i in range(3)]
    L = Lug("barraca39", (0, 0, 0)); [L.caixa((x, 1.0, z), (.06, 2.0, .06), "8A5A36", MD, .01) for x in (-.8, .8) for z in (-.55, .55)]; L.caixa((0, .10, 0), (1.7, .16, 1.2), "8A5A36", "m22_madeira38", .02); L.caixa((0, .55, .56), (1.7, .72, .06), "D8402F", MD, .02); L.escreve("ESPETINHO", (0, .60, .60), .25, "FFF6E4"); L.caixa((0, .93, .46), (1.74, .06, .42), "C08A54", "m22_madeira38", .01); L.caixa((0, .30, -.20), (.60, .40, .40), "4F86B8", PL, .04)
    for i in range(10): x = -.85 + .19 * i; [grade("barraca39", (lambda u, v, x=x, s=s: (x + .19 * (u if s > 0 else 1 - u) - .095 + 0, 2.18 - .28 * abs(2 * v - 1) - (0 if s > 0 else .006), -.80 + 1.60 * (1 - v))), 1, 6, ("D8402F", "FFF6E4")[i % 2], "m16_pano") for s in (1, -1)]
    L.caixa((.35, 1.00, .46), (.70, .10, .30), "2A2E38", MT, .02); L.caixa((.35, 1.05, .46), (.62, .02, .24), "F2702A", "m16_luz", .004); [[L.tubo([(.10 + .1 * i, 1.10, .30), (.10 + .1 * i, 1.10, .68)], .006, "E2B878", MD, 5)] + [L.caixa((.10 + .1 * i, 1.105, .38 + .065 * j), (.05, .05, .055), ("8A4A2E", "A85A34")[j % 2], "m16_comida", .012) for j in range(4)] for i in range(6)]
    for i, (c, d) in enumerate((("4F86D8", "F2C230"), ("E8574A", "FFF6E4"), ("5FB85A", "E88AB0"))):      # peixe de papel colorido
        n = "peixe39_%d" % i; V = [(-.24, 0), (-.10, .10), (.08, .09), (.17, 0), (.28, .10), (.28, -.10), (.08, -.09), (-.10, -.10)]; [poe(n, PP, [(a, .012 * s, b) for a, b in V], [tuple(q[::s]) for q in ((0, 1, 7), (1, 2, 6, 7), (2, 3, 6), (3, 4, 5))], hexa(c)) for s in (1, -1)]; L = Lug(n, (0, 0, 0)); L.bola((-.14, .013, .025), .018, "1E1A20", PP, 8, (1, .2, 1)); [L.caixa((-.03 + .05 * j, .013, 0), (.012, .004, .14), d, PP, .001) for j in range(3)]
    L = Lug("casinha39", (0, 0, 0)); [L.caixa((x, 1.1, z), s, "F6C65A", RB, .01) for x, z, s in ((-1.45, 0, (.1, 2.2, 2.4)), (1.45, 0, (.1, 2.2, 2.4)), (0, -1.2, (3.0, 2.2, .1)))]; L.caixa((-1.0, 1.1, 1.2), (.9, 2.2, .1), "F6C65A", RB, .01); L.caixa((1.0, 1.1, 1.2), (.9, 2.2, .1), "F6C65A", RB, .01); L.caixa((0, .45, 1.2), (1.2, .9, .1), "F6C65A", RB, .01); L.caixa((0, .05, 0), (3, .1, 2.4), "C08A54", MD, .01); L.caixa((0, .93, 1.2), (1.3, .08, .2), "FFF6E4", MD, .01)
    L.caixa((0, .60, .1), (1.4, .60, .80), "F6F1E6", "m16_ceramica", .10); L.caixa((0, .86, .1), (1.2, .10, .62), "A8DCF4", "m16_ceramica", .02); [L.bola((-.5 + .11 * i, .93 + .03 * (i % 3), .1 + .2 * math.sin(i * 2.3)), .09, "FFFFFF", "m16_pano", 10) for i in range(10)]
    L = Lug("telhado39", (0, 0, 0)); [L.tubo([(-1.65 + .22 * (i + .5), .0, s * 1.45), (-1.65 + .22 * (i + .5), .75, 0)], .13, ("C8603A", "B5532F", "D8764A")[(i * 7) % 3], "m16_ceramica", 7) for i in range(15) for s in (-1, 1)]; [L.tubo([(-1.65, .02, z), (1.65, .02, z)], .05, "8A5A34", MD, 6) for z in (-1.3, 1.3)]; L.tubo([(-1.7, .80, 0), (1.7, .80, 0)], .12, "B5532F", "m16_ceramica", 10)
    L = Lug("vulcao39", (0, 0, 0)); L.caixa((0, .02, 0), (.55, .04, .45), "C08A54", MD, .01); L.torno([(.22, .03), (.15, .14), (.08, .27), (.06, .30), (.04, .26), (.001, .24)], (0, 0, 0), "8A5A3A", RB, 18); [L.tubo([(.05 * math.cos(q), .30, .05 * math.sin(q)), (.11 * math.cos(q), .18, .11 * math.sin(q)), (.17 * math.cos(q), .08, .17 * math.sin(q))], .020, "E8452A", "m16_luz", 7) for q in (.4, 1.9, 3.6, 5.1)]
    L = Lug("planeta39", (0, 0, 0)); L.caixa((0, .02, 0), (.55, .04, .45), "2F4668", MD, .01); L.bola((0, .24, 0), .10, "F2C230", "m16_plastico", 16); [L.bola((.23 * math.cos(q), .24, .19 * math.sin(q)), e, c, PL, 12) for q, e, c in ((.5, .05, "4F86D8"), (2.4, .06, "E8574A"), (4.2, .045, "7CB85A"))]; L.tubo([(0, .03, 0), (0, .2, 0)], .01, "8E99A6", MT, 6)
    for n, t, c in (("nota10_39", "10", "2E9A4E"), ("nota7_39", "7", "D8702A")): L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (.36, .46, .012), "FBF8EE", PP, .004); L.escreve(t, (0, .02, .010), .26, c); [L.caixa((0, -.13 - .035 * i, .008), (.26, .008, .002), "9AA8C0", PP, .001) for i in range(2)]
    L = Lug("cartaz39", (0, 0, 0)); L.caixa((0, 0, 0), (1.5, 1.0, .03), "FBF8EE", PP, .006); L.escreve("COMO A CHUVA", (0, .34, .020), .17, "2F5F9A"); L.escreve("SE FORMA", (0, .17, .020), .17, "2F5F9A"); [L.bola((x, -.05, .02), e, "8FB4D8", PP, 14, (1.3, .8, .05)) for x, e in ((-.35, .13), (-.18, .16), (.0, .12))]; [L.caixa((-.40 + .10 * i, -.27 - .05 * (i % 2), .02), (.016, .09, .006), "4F86D8", PP, .002) for i in range(5)]; L.bola((.42, -.10, .02), .14, "F2C230", PP, 16, (1, 1, .05)); L.caixa((0, -.43, .02), (1.3, .06, .006), "4F86D8", PP, .002)
    L = Lug("chapeup39", (0, 0, 0)); L.torno([(.245, 0), (.250, .10), (.250, .12)], (0, 0, 0), "FFFFFF", "m16_pano", 28); [L.bola((.15 * math.cos(q * 2 * pi / 7), .20, .15 * math.sin(q * 2 * pi / 7)), .135, "FFFFFF", "m16_pano", 14) for q in range(7)]; L.bola((0, .24, 0), .17, "FFFFFF", "m16_pano", 16)
    L = Lug("cartola39", (0, 0, 0)); L.torno([(.33, 0), (.33, .02), (.235, .03), (.225, .30), (.001, .31)], (0, 0, 0), "3A3148", "m16_pano", 28); L.torno([(.242, .035), (.240, .085)], (0, 0, 0), "F2C230", "m16_pano", 28, tampa=False)
    L = Lug("vassoura39", (0, 0, 0)); L.tubo([(0, 0, 0), (0, 1.25, 0)], .018, "C89058", "m22_madeira38", 8); L.caixa((0, -.03, 0), (.32, .09, .08), "D8483E", PL, .015); L.caixa((0, -.14, 0), (.32, .16, .06), "F2C230", "m22_corda38", .02)
    L = Lug("gota39", (0, 0, 0)); L.torno([(.001, 0), (.055, .015), (.075, .07), (.055, .14), (.020, .23), (.001, .28)], (0, 0, 0), "9AD0F0", "m16_vidrop", 16)
    L = Lug("fita39", (0, 0, 0)); L.caixa((0, 0, 0), (2.6, .16, .02), "E8322F", "m16_pano", .004); L.bola((0, 0, .03), .13, "E8322F", "m16_pano", 12, (1.4, 1, .4))
    # agua da fonte: coroa que sobe e cai
    V, F, C = [], [], []; n = 28; m = 14
    for i in range(n + 1):
        for j in range(m + 1): u, v = i / n, j / m; a = u * 2 * pi; q = .10 + 1.15 * v; y = 1.9 * (1 - (2.1 * v - .55) ** 2) + .1; V.append((math.cos(a) * q, y, math.sin(a) * q)); C.append((.5, v, 0))
    for i in range(n):
        for j in range(m): k = i * (m + 1) + j; F.append((k, k + 1, k + m + 2, k + m + 1))
    poe("jato39", "m22_queda39", V, F, A(C, float), True)
if __name__ == "__main__": MAPA["lampadas"].clear(); O.clear(); praca(); quarto(); aulafundo(); pecas_(); exporta("cidade39")
