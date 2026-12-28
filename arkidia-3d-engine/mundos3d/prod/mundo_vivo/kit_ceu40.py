"""Rua do Teo com terreno vazio, piscina gigante e onda (feito por programa).
V35=.../v35 FONTE24=F FONTE25=F blender -b --factory-startup --python-exit-code 1 -P kit_ceu40.py -- PASTA rua|pecas
rua   -> rua24.glb e predios25.glb: troca a rua do mundo "tardinha" (so no episodio que tiver estes arquivos em EP/lib). Rua reta em z, x +-3.1, calcada ate +-5.2, chao .062.
         Casa do Teo (azul) no fim, lado direito: centro z -9, porta para a rua em x 5.2. Terreno vazio: z -12.6 a -33, x +-15.
pecas -> ceu40.glb: piscina40 (raio 8, alto 3.2, origem no chao, agua em 2.75), transborda40 (lencol que sai da borda da frente), coroa40 (agua que sobe quando bate), rastro40 (agua que fica para tras na queda),
         onda40 (frente em z 0 andando para +z, 2.5 de altura, 10.2 de largura, 30 de agua atras), sombra40 (raio 1), saco40 (saco de pao), chinelo40."""
import os, sys, math
sys.path[:0] = [os.path.abspath(os.environ["V35"]), os.path.dirname(os.path.abspath(__file__))]
import kitbr35, forma17, kit24
from kitbr35 import *
from kit24 import sobrado, lixeira
from kit22 import arvore, moita
import bpy, bmesh
from mathutils import noise, Vector, Matrix
O = forma17.O; G = giro; MD, MT, PL, PP, RB, PN = "m16_madeira", "m16_metal", "m16_plastico", "m18_papel", "m22_reboco", "m16_pano"
BAND = [(0, 3, 4), (0, 1, 3), (1, 2, 3)]; CORES = ("E8574A", "F2B93B", "4F6FB0", "7CB85A", "F6F1E6")
LOTE = -12.6
def casa_teo(L):
    c = "8FC4E8"; H = L
    for a, b, d, e in ((-2.6, -.55, 0, 6.0), (.55, 2.6, 0, 6.0), (-.56, .56, 2.35, 3.05), (-.56, .56, 5.15, 6.0)): H.caixa(((a + b) / 2, (d + e) / 2, -.1), (b - a, e - d, .2), c, RB, .01)
    H.caixa((0, 3, -4.2), (5.2, 6, .2), c, RB, .01); [H.caixa((s * 2.55, 3, -2.2), (.12, 6, 4.2), c, RB, .01) for s in (-1, 1)]; H.caixa((0, 4.1, -2.0), (5, 2.2, .1), "F6E3B4", RB, .01); H.caixa((0, 1.2, -.04), (1.1, 2.35, .08), "B8482E", MD, .02); H.bola((.38, 1.15, .02), .05, "E8C860", MT, 10); H.caixa((0, 3.0, -1.1), (5.1, .1, 2.1), "C89A62", "m22_madeira38", .01)
    [H.caixa((s * 1.6, .45, .03), (2.0, .90, .06), "4F86B8", RB, .01) for s in (-1, 1)]
    for s in (-1, 1): H.caixa((s * .62, 4.1, .02), (.14, 2.2, .12), "FFF6E4", MD, .02); H.caixa((s * 1.7, 1.65, .02), (1.1, 1.1, .08), "FFF6E4", MD, .02); H.caixa((s * 1.7, 1.65, .06), (.94, .94, .05), "BCD6EA", "m16_vidrop", .005); [H.tubo([(s * 1.7 + q, 1.1, .14), (s * 1.7 + q, 2.2, .14)], .012, "3A3632", MT, 6) for q in (-.4, -.2, 0, .2, .4)]; H.caixa((s * 1.7, 4.2, .02), (1.0, 1.1, .08), "FFF6E4", MD, .02); H.caixa((s * 1.7, 4.2, .06), (.84, .94, .05), "FFD98A", "m16_janela", .005)
    H.caixa((0, 2.92, .62), (3.4, .14, 1.3), "FFF6E4", RB, .02)
    for x in np.linspace(-1.62, 1.62, 13): H.tubo([(x, 3.0, 1.2), (x, 3.86, 1.2)], .018, "3E6FB0", MT, 6)
    for s in (-1, 1): [H.tubo([(s * 1.64, 3.0, z), (s * 1.64, 3.86, z)], .018, "3E6FB0", MT, 6) for z in (.2, .55, .9)]; H.tubo([(s * 1.64, 3.88, 0), (s * 1.64, 3.88, 1.2)], .03, "3E6FB0", MT, 8)
    H.tubo([(-1.66, 3.88, 1.2), (1.66, 3.88, 1.2)], .03, "3E6FB0", MT, 8)
    for i in range(18): x = -2.75 + 5.5 * (i + .5) / 18; H.tubo([(x, 6.0, .35), (x, 7.3, -1.9), (x, 6.0, -4.4)], .17, ("C8603A", "B5532F", "D8764A")[(i * 7) % 3], "m16_ceramica", 7)
    H.torno([(.62, 0), (.70, .08), (.70, .82), (.76, .86), (.52, 1.06), (.01, 1.12)], (1.5, 6.6, -2.6), "3568B8", PL, 22)
    for i, k in enumerate(("E8574A", "F2C230", "E88AB0")): H.torno([(.10, 0), (.14, .22), (.12, .22), (.01, .20)], (-1.35 + .3 * i, 3.07, 1.0), "B5532F", "m16_ceramica", 14); H.bola((-1.35 + .3 * i, 3.38, 1.0), .15, k, "m22_folhas", 10)
def poste(L, x, z, lado):
    L.tubo([(x, .1, z), (x, 7.0, z)], .11, "A09A8C", "m16_pedra", 12); L.caixa((x, 6.5, z), (1.7, .10, .10), "6A5A4C", MD, .01); [L.torno([(.05, 0), (.06, .05), (.03, .13)], (x + q, 6.55, z), "D8E0E6", "m16_ceramica", 10) for q in (-.7, -.25, .25, .7)]
    L.torno([(.001, 0), (.24, .0), (.26, .06), (.26, .66), (.20, .74), (.001, .76)], (x - lado * .36, 5.3, z), "8A929C", MT, 18); L.tubo([(x, 5.6, z), (x - lado * 1.0, 6.0, z)], .035, "7A828C", MT, 7); L.caixa((x - lado * 1.15, 5.98, z), (.50, .10, .22), "C8CDD4", MT, .03); L.caixa((x, 1.75, z + .12), (.30, .40, .02), "F2C230", PP, .004)
def rua():
    MAPA["lampadas"].clear(); O.clear(); S = "S_24_rua"; L = Lug(S, (0, 0, 0)); r = np.random.default_rng(40)
    q = lambda x0, x1, y, cor, mat, z0, z1: grade(S, lambda u, v: (x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * v), 1, 1, cor, mat, False)
    q(-3.1, 3.1, .06, "6E7482", "m24_asfalto", 16, LOTE + .6)
    for s in (-1, 1):
        a, b = sorted((s * 3.1, s * 5.4)); q(a, b, .18, "EDE4D0", "m24_calcada", 16, LOTE + .6)
        for i in range(19): L.caixa((s * 3.12, .10, 15 - 1.5 * i), (.20, .20, 1.46), ("D9D4C8", "C2BBAA")[i % 2], "m16_pedra", .02)
        for i in range(40): z = 15.4 - .7 * i; [L.caixa((s * (3.5 + .5 * j), .184, z), (.47, .012, .66), ("F1EADB", "4A5260")[int(math.sin(z * 1.1 + 1.7 * math.sin(j * 1.4)) < -.35)], "m22_piso", .003) for j in range(4)]
    for i in range(9): z = 13 - 3 * i; q(-.07, .07, .066, "F2C84A", "m24_asfalto", z, z - 1.5)
    for x, z, w, d in ((-1.4, 1.2, .8, .5), (1.5, -4.0, .9, .6), (-1.2, -8.2, 1.0, .5)): poe(S, "m24_asfalto", [(x + w * math.cos(k * pi / 6) * (.8 + .3 * r.random()), .064, z + d * math.sin(k * pi / 6) * (.8 + .3 * r.random())) for k in range(12)][::-1], [tuple(range(12))], hexa("555B68"))
    L.torno([(.001, .0), (.34, .0), (.36, .012), (.001, .014)], (.9, .062, -1.6), "4A505A", MT, 24); [L.caixa((.9, .078, -1.6 + .11 * k), (.44, .006, .03), "6A727E", MT, .002) for k in (-2, -1, 0, 1, 2)]
    # casas: a do Teo no fim, lado direito
    C = [("F6C65A", "C8763A", "3F7FA8", "3F7FA8"), ("F08A6A", "B8503A", "FFF6E4", "2F5A8A"), ("F6E3B4", "D09A3A", "B8482E", "B8482E"), ("F2A0B4", "B85A78", "FFF6E4", "4F6FB0"), ("A8D48A", "5F9A4A", "E8694A", "B8482E"), ("C8A8E0", "8A68A8", "FFF6E4", "4F6FB0")]
    NM = {0: ("PADARIA", "B8402F"), 3: ("BAR DO TONHO", "8A4A2E"), 4: ("AÇOUGUE", "2F5F9A"), 7: ("MERCADINHO", "2E7A4E")}; n = 0
    for z in (13.0, 7.4, 1.8, -3.6, -9.0):
        for s in (-1, 1):
            if s > 0 and z == -9.0: casa_teo(Lug(S, (5.4, .12, z), -pi / 2)); continue
            c = C[(n * 5 + 1) % 6]; an = 2 if n in (1, 2, 5, 8) else 1; nm = NM.get(n); sobrado(Lug(S, (s * 7.6, .12, z), -s * pi / 2), 5.3, 3.4 if an == 1 else 5.7, *c, an, "telha" if n % 3 else "laje", nm and nm[0], nm and (nm[1], nm[1]), n)
            if nm: kit24.toldo24(Lug(S, (s * 5.42, .12, z), -s * pi / 2), -s * .0, 2.52, .05, 3.0, (nm[1], "FFF6E4"), 1.1, 11)
            n += 1
    for z, s in ((9.8, 1), (4.6, -1), (-.9, 1), (-6.3, -1)): arvore(L, s * 4.75, z, .72, sem=int(z + 20)); L.torno([(.42, .16), (.44, .24), (.34, .24)], (s * 4.75, 0, z), "B8A890", "m16_pedra", 16, tampa=False)
    # postes e fios (gambiarra de verdade: cada fio com sua barriga)
    PZ = (12.0, 3.4, -5.0, -12.0)
    for s in (-1, 1):
        for z in PZ: poste(L, s * 3.45, z, s)
        for a, b in zip(PZ, PZ[1:]):
            for k, (dx, y, ba) in enumerate(((-.7, 6.68, .45), (-.25, 6.68, .55), (.25, 6.68, .40), (.7, 6.68, .6), (.05, 5.2, .75), (.12, 4.95, .55), (-.08, 4.8, 1.0))): L.tubo([(s * 3.45 + dx, y - 4 * ba * u * (1 - u), a + (b - a) * u) for u in np.linspace(0, 1, 13)], .014, "22252C", "m16_borracha", 5)
    for z, e in ((3.4, .8), (-5.0, 1.0)): L.tubo([(-3.45 + 6.9 * u, 6.0 - 4 * e * u * (1 - u), z) for u in np.linspace(0, 1, 17)], .014, "22252C", "m16_borracha", 5)
    for k, z in enumerate((7.5, 1.2)):
        for i in range(17): x = -5.0 + .60 * i; y = 5.0 - .85 * math.sin(pi * (i + .5) / 17); V = [(x, y, z), (x + .36, y, z), (x + .36, y - .44, z), (x + .18, y - .31, z), (x, y - .44, z)]; c = hexa(CORES[(i + k) % 5]); poe(S, PP, V, BAND, c); poe(S, PP, [(a, b, d - .004) for a, b, d in V], [f[::-1] for f in BAND], c)
        L.tubo([(-5.1 + 10.3 * u, 5.02 - .85 * math.sin(pi * u), z) for u in np.linspace(0, 1, 17)], .010, "F6F1E6", PN, 5)
    lixeira(L, 4.4, 5.2, "3E8F5A", .18); lixeira(L, -4.7, -1.2, "C8402F", .18)
    for x, z in ((4.9, 3.0), (-4.9, 8.6), (-4.95, -7.6)): [L.caixa((x, .32, z + .34 * i), (.30, .28, .30), "B5532F", "m16_ceramica", .03) for i in range(3)]; [L.bola((x, .62, z + .34 * i), .20, ("E8574A", "F2C230", "E88AB0")[i], "m22_folhas", 10) for i in range(3)]
    for i in range(2): x = -4.35; z = 2.2 + 1.1 * i; L.torno([(.001, .42), (.17, .42), (.18, .45), (.001, .46)], (x, .18, z), "F2F2EE", PL, 18); [L.tubo([(x + .10 * a, .60, z + .10 * b), (x + .16 * a, .18, z + .16 * b)], .016, "F2F2EE", PL, 6) for a in (-1, 1) for b in (-1, 1)]; L.caixa((x - .17, .98, z), (.03, .62, .36), "F2F2EE", PL, .02)
    L.torno([(.001, .70), (.36, .70), (.37, .73), (.001, .74)], (-4.35, .18, 2.75), "F2C230", PL, 24); L.torno([(.05, 0), (.04, .70)], (-4.35, .18, 2.75), "F2C230", PL, 12)
    # terreno vazio
    grade(S, lambda u, v: (-30 + 60 * u, .05 + .10 * noise.noise((u * 9, v * 8, 0)) * min(1, v * 6), LOTE + .6 - 26 * v), 40, 24, lambda u, v: "9C7A50" if noise.noise((u * 14, v * 9, 3)) > .02 else "7FA050", "m24_terra")
    for s in (-1, 1):
        for i in range(11):
            h = (1.6 if i > 2 else .5 + .3 * i) - .12 * (i % 3 == 0); L.caixa((s * (3.4 + .86 * i + (1.9 if s > 0 else 0)), h / 2, LOTE + .1), (.85, h, .18), "B8603F", "m22_tijolo38", .01)
    for i in range(70):
        x = r.uniform(-14, 14); z = LOTE - 1 - r.uniform(0, 18); h = r.uniform(.25, .6); [poe(S, "m22_folhas", [(x + math.cos(a) * .05, .05, z + math.sin(a) * .05), (x - math.cos(a) * .05, .05, z - math.sin(a) * .05), (x + math.cos(a + 1) * .22, h, z + math.sin(a + 1) * .22)], [(0, 1, 2), (2, 1, 0)], hexa(("6E9A44", "8AB054")[k % 2])) for k, a in enumerate(np.linspace(0, 6, 7))]
    P = Lug(S, (-4.6, 0, LOTE + .75), .25); [P.caixa((s * .95, .9, 0), (.10, 1.8, .10), "8A5A34", "m22_madeira38", .01) for s in (-1, 1)]; P.caixa((0, 1.55, .06), (2.5, 1.15, .06), "FFF6E4", MD, .02); P.escreve("TERRENO VAZIO", (0, 1.78, .10), .29, "B8382E"); P.escreve("vende-se", (0, 1.34, .10), .26, "2A2430")
    for x, z in ((-9, -20), (9.5, -24), (-6, -31), (5, -31)): arvore(L, x, z, 1.3, sem=int(x + 30))
    exporta("rua24"); O.clear(); L = Lug("S_25_predios", (0, 0, 0))
    L.caixa((0, 2, -62), (150, 14, 40), "7FA05A", "m22_grama", .2)
    for i in range(130):                                                    # morro de casinhas atras do terreno
        a = r.uniform(-1, 1); k = r.uniform(0, 1); x = a * 46; z = -40 - 22 * k; y = 1.0 + 13 * k * (1 - .45 * a * a) + r.uniform(-.4, .4); w, h = r.uniform(3.0, 4.6), r.uniform(3.0, 4.6); c = C[r.integers(6)][0] if r.random() < .72 else "C27A58"
        L.caixa((x, y, z), (w, h + 3, 3.4), c, RB, .02); L.caixa((x, y + h / 2 + 1.55, z), (w + .3, .16, 3.7), "C9C2B4", RB, .02); [L.caixa((x + d * w * .24, y + h * .28 + .4, z + 1.72), (.8, .9, .04), "3A4A5A", PL, .01) for d in (-1, 1)]
        if i % 3 == 0: L.torno([(.5, 0), (.56, .75), (.001, .95)], (x + .5, y + h / 2 + 1.6, z), "3568B8", PL, 12)
    exporta("predios25")
def tor(ob, R, y, e, cores, n=120, m=14, alto=1.0, mat=PL):                # rolo de ar da piscina: gomos com costura
    V, F, C = [], [], []
    for i in range(n):
        a = 2 * pi * i / n; g = 1 - .06 * (abs(math.sin(a * 16)) < .16)
        for j in range(m): b = 2 * pi * j / m; q = R + e * g * math.cos(b); V.append((math.cos(a) * q, y + e * g * alto * math.sin(b), math.sin(a) * q)); C.append(hexa(cores[int(a * 16 / pi) % len(cores)]))
    for i in range(n):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j))
    poe(ob, mat, V, F, A(C, float), True)
def lencol(ob, a0, a1, r0, r1, y0, y1, n, m, sobe=0, bico=0.0, sem=0, mat="m22_queda39"):    # agua em volta do circulo, de r0,y0 (v=0) a r1,y1 (v=1)
    V, F, C = [], [], []
    for i in range(n + 1):
        u = i / n; a = a0 + (a1 - a0) * u; k = .5 + .5 * noise.noise((math.cos(a) * 3 + sem, math.sin(a) * 3, sem)); k2 = noise.noise((math.cos(a) * 9 + sem, math.sin(a) * 9, sem))
        for j in range(m + 1):
            v = j / m; f = 1 + bico * (1.5 * k - .6 + .5 * k2); q = r0 + (r1 - r0) * v * (f if sobe else 1) + .10 * k2 * v; y = y0 + (y1 - y0) * f * (1 - (1 - v) ** 1.7) if sobe else y0 + (y1 - y0) * v ** 1.6 + .35 * math.sin(min(1, v * 4) * pi / 2) * (1 - v); V.append((math.cos(a) * q, y, math.sin(a) * q)); C.append((.5 if abs(a1 - a0) > 6.2 else u, v, 0))
    for i in range(n):
        for j in range(m): k = i * (m + 1) + j; F.append((k, k + 1, k + m + 2, k + m + 1))
    poe(ob, mat, V, F, A(C, float), True)
def espuma(ob, bolas, vox, cor=(.95,), e=.10, sem=1):                      # massa de espuma: bolas fundidas e rugosas, sombra na base
    bm = bmesh.new(); [bmesh.ops.create_icosphere(bm, subdivisions=2, radius=k, matrix=Matrix.Translation(p)) for *p, k in bolas]; me = bpy.data.meshes.new("e"); bm.to_mesh(me); o = bpy.data.objects.new("e", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; bpy.context.view_layer.update(); k = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = []; C = []; ys = [v.co.y for v in k.vertices]; lo, hi = min(ys), max(ys)
    for v in k.vertices: d = e * (.8 * noise.noise(v.co * 2.6 + Vector((sem, 0, 0))) + .8 * abs(noise.noise(v.co * 7.5)) + .5 * abs(noise.noise(v.co * 15))); c = v.co + v.normal * d; V.append(tuple(c)); C.append((.55 + .45 * (c.y - lo) / (hi - lo + 1e-6) + .25 * (d / e),) * 3)
    poe(ob, RB, V, [tuple(p.vertices) for p in k.polygons], np.clip(A(C, float), 0, 1) * A([.93, .98, 1.0]), True); print(ob, "espuma", len(V))
def pingos(ob, n, r0, r1, y0, y1, e0, e1, sem):                             # gotas soltas, esticadas para cima, mais ralas e menores no alto
    r = np.random.default_rng(sem); L = Lug(ob, (0, 0, 0))
    for i in range(n): k = r.random() ** 1.6; a = r.uniform(0, 2 * pi); q = r0 + (r1 - r0) * (r.random() ** .6 * .7 + .3 * k); e = (e0 + (e1 - e0) * r.random() ** 2.2) * (1 - .45 * k); L.bola((math.cos(a) * q, y0 + (y1 - y0) * k, math.sin(a) * q), e, "DDF0FA", "m22_gota38", 7, (1, r.uniform(1.2, 2.4), 1))
def pecas():
    MAPA["lampadas"].clear(); O.clear(); r = np.random.default_rng(4); n = "piscina40"; R = 7.4; a1, a2, br = "2F7BE0", "F2C230", "F6F1E6"
    tor(n, R, .56, .60, (a1, a1, br, br)); tor(n, R + .04, 1.58, .60, (a2,)); tor(n, R, 2.60, .60, ("E8463C", "E8463C", br, br))
    grade(n, lambda u, v: (R * u * math.cos(2 * pi * (1 - v)), .10 + .14 * math.sin(u * 9 * pi) * u, R * u * math.sin(2 * pi * (1 - v))), 24, 72, lambda u, v: "3F8FEA" if int(v * 24) % 2 else "5AA5F2", PL)      # fundo, visto de baixo
    grade(n, lambda u, v: (R * u * math.cos(2 * pi * v), .30, R * u * math.sin(2 * pi * v)), 4, 72, "2A6FC0", PL)
    grade(n, lambda u, v: (R * u * math.cos(2 * pi * v), 2.72 + .10 * math.sin(u * 13 + v * 25) * u, R * u * math.sin(2 * pi * v)), 30, 90, "3FA0E0", "m22_agua38")
    L = Lug(n, (0, 0, 0))
    for k in range(10):                                                     # peixinhos e estrelas do brinquedo, estampados no rolo do meio
        a = 2 * pi * k / 10 + .16; P = Lug(n, (math.sin(a) * (R + .60), 1.58, math.cos(a) * (R + .60)), a)
        if k % 2: P.bola((0, 0, .02), .36, "E8463C", PL, 16, (1.35, .85, .22)); P.caixa((-.55, 0, .02), (.30, .42, .06), "E8463C", PL, .05, G(pi / 4, "z")); P.bola((.26, .10, .10), .07, "FFFFFF", PL, 10); P.bola((.28, .10, .15), .035, "1E1A20", PL, 8)
        else: [P.caixa((0, 0, .02), (.82, .25, .07), a1, PL, .05, G(q * pi / 3, "z")) for q in range(3)]
    T = Lug(n, (0, 0, 0)); T.caixa((0, 2.25, R + .80), (3.4, 1.9, .08), "FFF1C8", PP, .05); T.caixa((0, 2.25, R + .85), (3.2, 1.7, .03), "E8322F", PP, .03); T.escreve("SÓ R$", (0, 2.72, R + .89), .52, "FFF1C8"); T.escreve("9,99", (0, 1.98, R + .89), 1.05, "F2C230"); [T.tubo([(s * 1.4, 3.1, R + .72), (s * 1.1, 3.35, R + .2)], .04, "F6F1E6", PN, 6) for s in (-1, 1)]
    B = Lug(n, (2.4, 2.86, 2.4)); [B.torno([(.62, -.18), (.80, -.12), (.86, 0), (.80, .12), (.62, .18), (.54, 0), (.62, -.18)], (0, 0, 0), "F2922A", PL, 30, tampa=False)]; B.tubo([(0, .1, .7), (0, .55, .85), (0, .80, .80)], [.20, .15, .15], "F2922A", PL, 12); B.bola((0, .92, .86), .25, "F2922A", PL, 16); B.caixa((0, .88, 1.13), (.18, .08, .22), "E8463C", PL, .03); [B.bola((s * .13, 1.0, 1.05), .045, "1E1A20", PL, 8) for s in (-1, 1)]      # boia de pato
    lencol("transborda40", pi / 2 - 1.05, pi / 2 + 1.05, R + .1, R + 3.4, 3.15, .0, 70, 22, sem=2); lencol("transborda40", pi / 2 - .9, pi / 2 + .9, R + .1, R + 2.5, 3.30, .0, 60, 20, sem=5)
    lencol("coroa40", 0, 2 * pi, 6.7, 8.9, .0, 2.5, 220, 26, 1, .20, 1); lencol("coroa40", 0, 2 * pi, 5.6, 6.4, .0, 3.3, 180, 26, 1, .24, 4)
    pingos("coroa40", 1100, 5.6, 10.2, 1.0, 7.6, .05, .19, 2)
    lencol("rastro40", 0, 2 * pi, 6.6, 6.2, .0, 1.15, 200, 18, 1, .45, 7); lencol("rastro40", 0, 2 * pi, 4.6, 3.8, .0, 1.5, 140, 18, 1, .5, 9)
    pingos("rastro40", 420, .5, 6.9, .8, 6.5, .04, .15, 5)
    # onda: perfil que enrola, frente de espuma, lencol comprido atras
    n = "onda40"; W = 5.15; NU = 60; cr = lambda x: 2.35 + .55 * noise.noise((x * .55, 1.3, 0)) + .25 * noise.noise((x * 1.7, 5.1, 0)); av = lambda x: .75 * noise.noise((x * .45, 9.2, 0))
    def tras(u, v):                                                         # da crista (v=0) ate 30 m atras
        x = -W + 2 * W * u; d = 30 * v ** 2.2; h = .50 + (cr(x) - .50) * math.exp(-(d / 1.9) ** 1.25) + .16 * math.sin(d * 1.1 + x * .8) * math.exp(-d / 9) * min(1, d); return (x, h, av(x) - .10 - d)
    grade(n, tras, NU, 70, "3FA0E0", "m22_agua38")
    PF = [(-.10, 1.0), (.22, 1.03), (.46, .95), (.56, .80), (.46, .66), (.24, .50), (.10, .34), (.12, .18), (.34, .05), (.62, -.02)]   # (para a frente, altura)
    V, F, C = [], [], []; M = 28
    for i in range(NU + 1):
        x = -W + 2 * W * i / NU
        for j in range(M + 1): v = j / M * (len(PF) - 1); a = min(int(v), len(PF) - 2); u = v - a; u = u * u * (3 - 2 * u) * .35 + u * .65; z, y = PF[a][0] + (PF[a + 1][0] - PF[a][0]) * u, PF[a][1] + (PF[a + 1][1] - PF[a][1]) * u; V.append((x, y * cr(x), av(x) + z * 1.35)); C.append((.5, .18 + .62 * j / M, 0))
    f = [(k, k + 1, k + M + 2, k + M + 1) for i in range(NU) for j in range(M) for k in (i * (M + 1) + j,)]; poe(n, "m22_queda39", V, f, A(C, float), True)
    poe(n, "m22_agua38", [(a, b - .02, c - .07) for a, b, c in V], f, hexa("3FA0E0"), True)
    B_ = []
    for i in range(420): x = r.uniform(-W, W); k = r.random(); B_.append((x, cr(x) * (.97 + .05 * r.random()), av(x) + .25 + .5 * k, .05 + .13 * r.random() ** 2))       # espuma da crista
    espuma(n, B_, .038, e=.05, sem=3)
    for k in range(46): x = r.uniform(-W, W); d = 1.5 + r.random() ** 1.5 * 12; y = tras((x + W) / (2 * W), (d / 30) ** (1 / 2.2))[1]; a = r.uniform(0, 3); w = r.uniform(.25, .8); poe(n, RB, [(x + w * math.cos(q) * (.7 + .5 * r.random()), y + .03, -d + .45 * w * math.sin(q) * (.7 + .5 * r.random())) for q in np.linspace(0, 2 * pi, 13)[:-1]][::-1], [tuple(range(12))], (.95, .95, .95))
    # saco de pao, chinelo
    L = Lug("saco40", (0, 0, 0)); L.caixa((0, 0, 0), (.30, .34, .18), "C89A62", PP, .03); L.caixa((0, .19, 0), (.32, .05, .20), "B5854C", PP, .02); L.escreve("PÃO", (0, -.02, .10), .13, "8A3A22"); [L.bola((-.09 + .06 * i, .24 + .02 * (i % 2), .02 * (-1) ** i), .055, "D9964A", "m22_reboco", 12, (.9, 1.9, .9)) for i in range(4)]
    for nm, li in (("celpis40", (("PISCINA", .072, .040, "2A2430"), ("R$ 9,99", .012, .046, "D8322F"), ("COMPRADO!", -.066, .030, "FFFFFF"))), ("celpao40", (("PÃO", .072, .060, "2A2430"), ("R$ 5,00", .012, .044, "2E7A4E"), ("PAGAR", -.066, .044, "FFFFFF")))):      # tela virada para +z
        L = Lug(nm, (0, 0, 0)); L.caixa((0, 0, 0), (.20, .34, .022), "23262C", PL, .012); L.caixa((0, 0, .012), (.18, .31, .004), "F6F6FA", PP, .003); L.caixa((0, .132, .015), (.18, .046, .004), "F2A81E", PP, .001); L.caixa((0, -.066, .015), (.165, .062, .004), "2E9A4E", PP, .002); [escreve(nm, a, (0, b, .018), c, d, None, .001, PP) for a, b, c, d in li]
    L = Lug("carro40", (0, 0, 0)); co = "F2B93B"                             # carrinho antigo arredondado; frente +z
    L.bola((0, .62, 0), .5, co, PL, 28, (1.55, .72, 3.3)); L.bola((0, 1.02, -.12), .5, co, PL, 28, (1.28, .98, 1.75)); [L.bola((s * .10, 1.06, -.12), .5, "BFE0EC", "m16_vidrop", 24, (1.10, .72, 1.45)) for s in (-1, 1)]; L.bola((0, 1.05, -.06), .5, "BFE0EC", "m16_vidrop", 24, (1.0, .72, 1.84))
    [L.bola((s * .66, .42, z), .5, "D89A22", PL, 20, (.42, .70, .98)) for s in (-1, 1) for z in (-1.02, 1.02)]; [L.torno([(.001, -.09), (.22, -.09), (.29, -.06), (.29, .06), (.22, .09), (.001, .09)], (s * .72, .29, z), "1C1E22", "m16_borracha", 24, G(pi / 2, "z")) for s in (-1, 1) for z in (-1.02, 1.02)]; [L.torno([(.001, -.11), (.15, -.11), (.15, .11), (.001, .11)], (s * .72, .29, z), "D8DCE2", MT, 18, G(pi / 2, "z")) for s in (-1, 1) for z in (-1.02, 1.02)]
    [L.bola((s * .52, .66, 1.42), .13, "FFF3C8", PL, 14, (1, 1, .6)) for s in (-1, 1)]; [L.caixa((0, .36, z), (1.5, .09, .08), "D8DCE2", MT, .03) for z in (-1.66, 1.66)]; L.caixa((0, .50, 1.66), (.46, .15, .02), "F6F6F6", PP, .01)
    L = Lug("chinelo40", (0, 0, 0)); L.caixa((0, 0, 0), (.13, .030, .30), "E8463C", "m16_borracha", .014); L.caixa((0, .018, 0), (.12, .010, .28), "F6D8D0", "m16_borracha", .004); [L.tubo([(0, .02, .08), (s * .035, .065, .03), (s * .055, .02, -.05)], .011, "F2C230", "m16_borracha", 7) for s in (-1, 1)]
    exporta("ceu40")
if __name__ == "__main__": globals()[sys.argv[sys.argv.index("--") + 2]]()
