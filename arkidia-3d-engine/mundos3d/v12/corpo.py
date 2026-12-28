"""WORLDS 3D V1.2: corpo de malha unica (ombro, manga, quadril e perna emendados) que dobra por dentro. Usa as MESMAS fichas de gente.py: identidade igual.
blender -b -P corpo.py -- SAIDA [NOME ...]  -> SAIDA/atores.bin + atores.json   (sem nome: todo o ELENCO)
Pose de repouso em A (bracos 38 graus, pernas 9): a emenda sai limpa no sovaco. Os pesos saem da posicao, sem pintura a mao."""
import json, math, os, sys, time
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, ".."))
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import gente as G
from forma import Malha, Q, V, cor, girar, limpar

AB, AP = 38, 9
OSSOS = ["bacia", "cintura", "torso", "pescoco", "cabeca"] + [o + l for l in "ED" for o in ("ombro", "uarm", "cotov", "farm", "mao", "viril", "coxa", "joelho", "canela", "pe")]
I = {k: i for i, k in enumerate(OSSOS)}
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
J = {k: V(*v) for k, v in G.J.items()}


def pecas(m):
    """Desfaz a Malha em pedacos: (vertices, faces, cor, material)."""
    r, n, k = [], 0, 0; F = sorted(range(len(m.f)), key=lambda i: m.f[i][0])
    fim = np.cumsum([len(v) for v in m.v]); dono = np.searchsorted(fim, [f[0] for f in m.f], side="right")
    for i, v in enumerate(m.v):
        a = fim[i] - len(v); q = np.where(dono == i)[0]
        r.append([np.array(v), [tuple(x - a for x in m.f[j]) for j in q], np.array(m.c[i]), [m.m[j] for j in q]])
    return r


def fundir(ps, voxel, lisa=6, casca=None):
    """Une volumes fechados numa pele so e alisa as emendas. casca = espessura dada a pedaco aberto (cabelo)."""
    obs = []
    for v, f, *_ in ps:
        d = bpy.data.meshes.new("t"); d.from_pydata(v.tolist(), [], f); d.validate(); o = bpy.data.objects.new("t", d); bpy.context.collection.objects.link(o)
        b = bmesh.new(); b.from_mesh(d); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); aberto = any(e.is_boundary for e in b.edges)
        if aberto and not casca: bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary])
        bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(d); b.free()
        if aberto and casca: s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = casca; s.offset = -1
        obs.append(o)
    dg = bpy.context.evaluated_depsgraph_get(); vs, fs, n = [], [], 0
    for o in obs:
        d = o.evaluated_get(dg).to_mesh(); c = np.empty(len(d.vertices) * 3); d.vertices.foreach_get("co", c); vs.append(c.reshape(-1, 3)); fs += [tuple(i + n for i in p.vertices) for p in d.polygons]; n += len(vs[-1])
    d = bpy.data.meshes.new("u"); d.from_pydata(np.vstack(vs).tolist(), [], fs); u = bpy.data.objects.new("u", d); bpy.context.collection.objects.link(u)
    r = u.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    if lisa: k = u.modifiers.new("k", "SMOOTH"); k.factor = .5; k.iterations = lisa
    dg = bpy.context.evaluated_depsgraph_get(); e = u.evaluated_get(dg).to_mesh(); c = np.empty(len(e.vertices) * 3); e.vertices.foreach_get("co", c); f = [tuple(p.vertices) for p in e.polygons]
    for o in obs + [u]: bpy.data.objects.remove(o)
    return c.reshape(-1, 3), f


def tira(v, f, x, y, z0):
    """Abre a jaqueta na frente com corte reto."""
    d = bpy.data.meshes.new("t"); d.from_pydata(v.tolist(), [], f); b = bmesh.new(); b.from_mesh(d)
    for s in (-1, 1): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(s * x, 0, 0), plane_no=(1, 0, 0))
    bmesh.ops.delete(b, geom=[q for q in b.faces if abs(q.calc_center_median().x) < x and q.calc_center_median().y < y and q.calc_center_median().z > z0], context="FACES")
    b.to_mesh(d); b.free(); c = np.array([p.co[:] for p in d.vertices]); return c, [tuple(p.vertices) for p in d.polygons]


# ---------- pose em A e pesos
def abre(p, l, perna=False):
    s = 1 if l == "E" else -1; o = J[("coxa" if perna else "uarm") + l]
    return (np.asarray(p) - o) @ girar("Y", -s * (AP if perna else AB)).T + o


def tenda(W, w, a, m, b, k=1.0):
    """w 0 -> osso a, .5 -> osso do meio, 1 -> osso b."""
    W[:, I[a]] += k * np.clip(1 - 2 * w, 0, 1); W[:, I[m]] += k * (1 - np.abs(2 * w - 1)); W[:, I[b]] += k * np.clip(2 * w - 1, 0, 1)


def peso_torso(p, k=1.0):
    W = np.zeros((len(p), len(OSSOS))); tenda(W, sm(.60, .86, p[:, 2]), "bacia", "cintura", "torso", k); return W


def eixo(p, l, perna):
    s = 1 if l == "E" else -1; a = math.radians(AP if perna else AB); d = V(s * math.sin(a), 0, -math.cos(a)); q = p - J[("coxa" if perna else "uarm") + l]; t = q @ d
    return t, np.linalg.norm(q - t[:, None] * d, axis=1)


def peso_cima(p):
    W = peso_torso(p)
    for l, s in (("E", 1), ("D", -1)):
        t, r = eixo(p, l, False); w = sm(-.07, .11, t) * (1 - sm(.115, .185, r)) * (p[:, 0] * s > .02); X = np.zeros_like(W); c = sm(.23 - .07, .23 + .07, t)
        tenda(X, c, "uarm" + l, "cotov" + l, "farm" + l); K = 1 - np.clip(2 * w, 0, 1); M = 1 - np.abs(2 * w - 1); B = np.clip(2 * w - 1, 0, 1)
        W = W * K[:, None] + X * B[:, None]; W[:, I["ombro" + l]] += M
    return W


def peso_baixo(p):
    W = peso_torso(p)
    for l, s in (("E", 1), ("D", -1)):
        t, r = eixo(p, l, True); w = sm(-.06, .11, t) * sm(-.012, .045, p[:, 0] * s); X = np.zeros_like(W); c = sm(.275 - .075, .275 + .075, t)
        tenda(X, c, "coxa" + l, "joelho" + l, "canela" + l); K = 1 - np.clip(2 * w, 0, 1); M = 1 - np.abs(2 * w - 1); B = np.clip(2 * w - 1, 0, 1)
        W = W * K[:, None] + X * B[:, None]; W[:, I["viril" + l]] += M
    return W


def rigido(p, o):
    W = np.zeros((len(p), len(OSSOS))); W[:, I[o]] = 1; return W


def saia_peso(p):
    W = peso_torso(p); w = .55 * sm(.62, .40, -p[:, 2] * -1 if False else p[:, 2]) if False else .55 * (1 - sm(.40, .62, p[:, 2])); e = sm(-.10, .10, p[:, 0])
    W *= (1 - w)[:, None]; W[:, I["coxaE"]] += w * e; W[:, I["coxaD"]] += w * (1 - e); return W


def topete(m, c, c2):
    """Cabelo do Tel na V1.2: volume esculpido, gomos largos penteados para o lado, a mecha azul no gomo da frente."""
    C, R, E = G.C, G.R, G.E; m.bola(R * 1.085, c, "cabelo", E, 30, 20, em=C + V(0, .010, .012), tirar=lambda p: p[2] < (.46 if p[1] < -.18 else -.02 if p[1] < .22 else -.60))
    def gomo(x, y, z, dx, dy, dz, r, cc=c):
        a = C + V(x, y, z); d = V(dx, dy, dz); m.tubo([a - d * .35, a, a + d * .55 + V(0, 0, .02), a + d], [r * .55, r, r * .86, r * .16], cc, "cabelo", 12, .82, 5)
    for x, y, z, *q in ((.20, -.10, .17, -.11, -.10, .02, .070), (.155, -.17, .205, -.15, -.09, .035, .078), (-.02, -.19, .225, -.15, -.05, .02, .078), (-.13, -.15, .205, -.12, -.04, -.035, .072),   # franja
                        (.13, -.03, .27, -.13, -.09, .07, .088), (-.01, -.02, .29, -.15, -.05, .055, .092), (-.13, .0, .26, -.12, -.03, .01, .084),                                    # topo
                        (.12, .10, .25, -.09, .08, .05, .085), (-.02, .13, .25, -.10, .09, .03, .085), (-.15, .11, .20, -.09, .06, -.02, .078),                                       # coroa
                        (.225, -.04, .10, .035, -.04, -.10, .056), (-.225, -.04, .10, -.035, -.04, -.10, .056),                                                                       # costeleta
                        (.13, .22, -.03, .04, .04, -.13, .070), (.0, .245, -.05, .0, .035, -.14, .074), (-.13, .22, -.03, -.04, .04, -.13, .070)): gomo(x, y, z, *q)
    gomo(.095, -.200, .245, -.215, -.095, .050, .074, c2)


def longo(m, c, c2):
    """Cabelo comprido repartido: casca, franja em dois lados e mechas que descem atras."""
    C, R, E = G.C, G.R, G.E; m.bola(R * 1.085, c, "cabelo", E, 30, 20, em=C + V(0, .010, .012), tirar=lambda p: p[2] < (.50 if p[1] < -.15 else -.35))
    for i in range(11):
        a = np.radians(-105 + i * 21); d = V(np.sin(a), np.cos(a), 0); m.tubo([C + d * R * .98 + V(0, 0, .10), C + d * R * 1.07 + V(0, .01, -.12), C + d * R * 1.0 + V(0, .02, -.36)], [.07, .082, .045], c, "cabelo", 12, .8)
    for s in (-1, 1):
        for x, z, dx, dz, r in ((.03, .245, .12, -.075, .060), (.09, .235, .135, -.115, .062), (.16, .19, .085, -.16, .060)): a = C + V(s * x, G.rosto_y(min(x, .2), min(z, .22)) - .012, z); m.tubo([a - V(s * dx * .3, -.05, -.03), a, a + V(s * dx * .6, .02, dz * .5), a + V(s * dx, .06, dz)], [r * .6, r, r * .85, r * .3], c, "cabelo", 12, .7, 5)


# ---------- uma ficha -> partes prontas [v, f, cor(n,3), material, pesos]
def ator(nome, f, det=1.0):
    cap = {}; antes = G.objeto, G.contato
    G.objeto = lambda n, m, lugar=(0, 0, 0): cap.__setitem__(n.split("__")[1], m); G.contato = lambda *a, **k: None
    velho = G.cabelo; G.cabelo = lambda m, t, c, c2, sem=1: topete(m, c, c2) if t == "tel" else longo(m, c, c2) if t == "longo" else velho(m, t, c, c2, sem)
    barba = f.get("barba"); f = {**f, "barba": None}
    try: G.ficha(nome, **f)
    finally: G.objeto, G.contato = antes; G.cabelo = velho
    T = {k: pecas(m) for k, m in cap.items() if m.n}; S = []; g = f.get("gordo", 1.0); jaq = f.get("jaqueta"); manga = f.get("manga", 1); saia = f.get("saia"); vx = .0125 / det
    por = lambda p, W, mat=None: S.append([p[0], p[1], p[2], mat or p[3][0] if len(set(p[3])) < 2 else p[3], W(p[0]) if callable(W) else W])
    def cheio(vf, c, mat, W): S.append([vf[0], vf[1], np.broadcast_to(cor(c) if isinstance(c, str) else c, (len(vf[0]), 3)).copy(), mat, W(vf[0])])
    tor = T["torso"]; cm = jaq or f["camisa"]; e = .020 if jaq else .002
    pr = [(.60, .15, .10), (.62, .178, .118), (.70, .186, .126), (.82, .196, .132), (.93, .208, .134), (.99, .212, .130), (1.035, .196, .120), (1.075, .150, .100), (1.115, .092, .080), (1.125, .03, .03)]
    pr = [(z, a * (1 + (g - 1) * (1 if z < .95 else .4)) + e, b * (1 + (g - 1) * (1.5 if z < .95 else .5)) + e) for z, a, b in pr]
    if jaq: pr = [(.632, pr[1][1] - .03, pr[1][2] - .03), (.640, pr[1][1] + .012, pr[1][2] + .012), (.665, pr[2][1] + .008, pr[2][2] + .008)] + pr[2:]
    C = Malha(); C.aneis(pr, cm, e=3.0, seg=30); L = [pecas(C)[0]]; Bz = []
    for l in "ED":
        u, fa, h = (J[k + l] for k in ("uarm", "farm", "mao")); m = Malha(); G.capsula(m, u + V(0, 0, -.022 if manga else -.09), V(0, 0, h[2] + .012), .080 + .012 * (g - 1), .066, cm, seg=20); q = pecas(m)[0]; q[0] = abre(q[0], l)
        if manga: L.append(q)
        else:
            Bz.append(q); m = Malha(); m.aneis([(.885, .070, .070), (.89, .096, .096), (.93, .096, .096), (1.02, .088, .088), (1.075, .064, .064), (1.095, .02, .02)], cm, em=(u[0], 0, 0), seg=20); q = pecas(m)[0]; q[0] = abre(q[0], l); L.append(q)
    vf = fundir(L, vx, 7)
    if jaq: vf = tira(*vf, .083, -.02, .60)
    cheio(vf, cm, "tecido", peso_cima)
    for q in Bz: cheio(fundir([q], vx * 1.1, 3), f["pele"], "pele", peso_cima)
    # calca (ou perna de fora) numa peca so
    L = []
    if not saia:
        C = Malha(); C.aneis([(.50, .12, .08), (.53, .165 * g, .108 * g), (.60, .186 * g, .126 * g), (.655, .184 * g, .124 * g), (.665, .15 * g, .10 * g)], f["calca"], e=3.0, seg=28); L.append(pecas(C)[0])
    for l in "ED":
        q, k = J["coxa" + l], J["canela" + l]; m = Malha(); r = 1 + (g - 1) * .3; G.capsula(m, q + V(0, 0, -.01), V(0, 0, .13), .098 * r, .078, f["calca"], seg=20); x = pecas(m)[0]; x[0] = abre(x[0], l, True); L.append(x)
    if saia: [cheio(fundir([x], vx * 1.1, 3), f["pele"], "pele", peso_baixo) for x in L]
    else: cheio(fundir(L, vx, 7), f["calca"], "jeans", peso_baixo)
    # o que fica igual: camisa por dentro, ziper, gola, avental, listras...
    pula = 1 if jaq else 0; listras = 3 if f.get("listra") else 0
    for i, p in enumerate(tor):
        z = p[0][:, 2]
        if i == 0:
            if not jaq: continue
            fr = [q for q in p[1] if p[0][list(q)].mean(0)[1] < 0 and abs(p[0][list(q)].mean(0)[0]) < (.150 if p[0][list(q)].mean(0)[2] < 1.0 else .110)]; p = [p[0], fr, p[2], ["fosco"] * len(fr)]     # por baixo da jaqueta so existe o que aparece
        if i == 1 + listras and not saia: continue                          # cos da calca: ja fundido
        if jaq and i in (3 + listras, 4 + listras): continue                # casca antiga da jaqueta
        if jaq and np.ptp(z) < .06 and abs(p[0][:, 0].mean()) > .10 and z.mean() < .85: continue      # risco de bolso: ficava solto no ar
        mt = "tecido" if p[3][0] == "fosco" else p[3][0]
        if i == 2 + listras: mt = "pele"
        if saia and z.min() < .40: p[0][:, :2] *= .93
        if saia and z.min() < .40 or f.get("avental") and z.min() < .46: S.append([p[0], p[1], p[2], mt, saia_peso(p[0])]); continue
        if 1 <= i <= listras: p[0][:, :2] *= 1.012
        S.append([p[0], p[1], p[2], mt, peso_torso(p[0])])
    for l in "ED":
        for i, p in enumerate(T["farm" + l][1:]): S.append([abre(p[0], l), p[1], p[2], "tecido", rigido(p[0], "farm" + l)])
        q = [[abre(p[0], l), *p[1:]] for p in T["mao" + l]]; vf = fundir(q, .0062 / det, 3); cheio(vf, f["pele"], "pele", lambda p: rigido(p, "mao" + l))
        for i, p in enumerate(T["canela" + l][1:]): S.append([abre(p[0] * V(1, 1, 1), l, True), p[1], p[2], "jeans", rigido(p[0], "canela" + l)])
        for p in T["pe" + l]: S.append([abre(p[0], l, True), p[1], p[2], "liso" if p[2][0].mean() > .6 else "tecido", rigido(p[0], "pe" + l)])
    # cabeca: cranio, orelhas e nariz numa pele so; cabelo em volume unico, mecha separada
    cab = T["cabeca"]; pele = [cab[0], cab[1], cab[3], cab[5]]; cheio(fundir(pele, .0095 / det, 3), f["pele"], "rosto", lambda p: rigido(p, "cabeca"))
    for p in (cab[2], cab[4]): S.append([p[0], p[1], p[2], "pele", rigido(p[0], "cabeca")])
    if barba:                                                                # barba com espaco para a boca aparecer
        m = Malha(); m.bola(G.R * V(1.05, 1.06, 1.05), barba, "cabelo", G.E, 60, 44, em=G.C + V(0, -.002, -.012), tirar=lambda p: p[2] > (-.22 if abs(p[0]) < .46 and p[1] < 0 else -.02) or p[1] > .45 or p[1] < 0 and (p[0] / .40) ** 2 + ((p[2] + .47) / .20) ** 2 < 1)
        q = pecas(m)[0]; ce = J["cabeca"]; q[0] = ce + (q[0] - ce) * G.CAB * f.get("tcab", 1.0); usados = sorted({i for x in q[1] for i in x}); mp = {a: b for b, a in enumerate(usados)}; cab.append([q[0][usados], [tuple(mp[i] for i in x) for x in q[1]], q[2][usados], q[3]])
    fios = {}
    for p in cab[6:]:
        if p[3][0] == "cabelo": fios.setdefault(next((k for k in fios if np.abs(np.array(k) - p[2][0]).max() < .09), tuple(p[2][0])), []).append(p)
        else: S.append([p[0], p[1], p[2], "tecido" if p[3][0] == "fosco" else p[3][0], rigido(p[0], "cabeca")])
    for c, ps in fios.items(): cheio(fundir(ps, (.0085 if len(ps) < 60 else .010) / det, 2, casca=.035), np.array(c), "cabelo", lambda p: rigido(p, "cabeca"))
    # o rosto (olho, sobrancelha, boca) e PINTADO pelo material "rosto" direto no cranio: qualquer expressao, sem peca solta nem emenda
    return S


def escurece(S, raios, alcance=.15, forca=.62):
    """Sombra de contato gravada: muitos raios e media com os vizinhos, sem manchas."""
    P = S; vs = np.vstack([s[0] for s in P]); fs, n = [], 0
    for s in P: fs += [tuple(i + n for i in q) for q in s[1]]; n += len(s[0])
    t = BVHTree.FromPolygons(vs.tolist(), fs); i = np.arange(raios) + .5; ph = np.arccos(1 - 2 * i / raios); th = np.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]
    for s in P:
        m = bpy.data.meshes.new("n"); m.from_pydata(s[0].tolist(), [], s[1]); m.polygons.foreach_set("use_smooth", [True] * len(s[1])); N = np.array([q.normal[:] for q in m.vertices]); o = np.zeros(len(s[0]))
        for j, (p, nn) in enumerate(zip(s[0], N)):
            w = Vector(p + nn * alcance * .04); b = c = 0
            for d in D:
                a = d @ nn
                if a < .1: continue
                c += a; k = t.ray_cast(w, Vector(d), alcance)[3]
                if k is not None: b += a * (1 - k / alcance)
            o[j] = b / max(c, 1e-6)
        E = np.array([tuple(q.vertices) for q in m.edges]) if len(m.edges) else np.zeros((0, 2), int)
        for _ in range(4):
            u, c = o.copy(), np.ones(len(o))
            for a, b in ((0, 1), (1, 0)): np.add.at(u, E[:, a], o[E[:, b]]); np.add.at(c, E[:, a], 1)
            o = u / c
        q = 1 - forca * np.clip(o * 1.35, 0, 1); s[2] = np.array(s[2]) * np.c_[q ** .72, q, q ** 1.06]


def tom(c, mat):
    c = np.clip(c, 0, 1); c = c * (1 - .30 * c.max(1)[:, None] ** 2); return c ** (1 / (1.22 if mat in ("pele", "rosto") else 1.62))      # branco nao estoura; pele nao desbota


def empacota(S, buf):
    """Junta por material, quebra a normal onde a quina e viva e grava os vetores no eixo do Godot (x, z, -y)."""
    sup = {}
    for s in S:
        d = bpy.data.meshes.new("e"); d.from_pydata(s[0].tolist(), [], s[1]); d.polygons.foreach_set("use_smooth", [True] * len(s[1])); d.set_sharp_from_angle(angle=math.radians(58)); d.calc_loop_triangles()
        nl = len(d.loops); vi = np.empty(nl, int); d.loops.foreach_get("vertex_index", vi); no = np.empty(nl * 3); d.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
        tr = np.empty(len(d.loop_triangles) * 3, int); d.loop_triangles.foreach_get("loops", tr)
        k = np.c_[vi, (no * 200).round().astype(int)]; _, um, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = s[0][vi[um]]; W = s[4][vi[um]]
        b = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, b, 1); w /= w.sum(1)[:, None] + 1e-9
        uv = s[5][vi[um]] if len(s) > 5 else v[:, [0, 2]]; uv2 = np.c_[v[:, 1], np.zeros(len(v))]; mat = s[3] if isinstance(s[3], str) else s[3][0]
        sup.setdefault(mat, []).append((v[:, [0, 2, 1]] * (1, 1, -1), no[um][:, [0, 2, 1]] * (1, 1, -1), tom(s[2][vi[um]], mat), uv, uv2, b, w, inv[tr].reshape(-1, 3)[:, [0, 2, 1]]))
    r = []
    for mat, L in sup.items():
        n = 0; ix = []
        for q in L: ix.append(q[7] + n); n += len(q[0])
        z = [np.vstack([q[i] for q in L]) for i in range(7)]; c = np.c_[z[2], np.ones(n)]; item = {"mat": mat, "n": n, "i": sum(x.size for x in ix)}
        for nome, x, t in (("v", z[0], "f4"), ("no", z[1], "f4"), ("c", c, "f4"), ("uv", z[3], "f4"), ("uv2", z[4], "f4"), ("b", z[5], "i4"), ("w", z[6], "f4"), ("ix", np.vstack(ix), "i4")):
            item[nome] = buf[0]; y = x.astype("<" + t).tobytes(); buf[1].append(y); buf[0] += len(y)
        r.append(item)
    return r


def exportar(sai, fichas, det):
    """fichas {nome: ficha}; det(nome) -> detalhe da malha."""
    t = time.time(); buf = [0, []]; idx = {"ossos": OSSOS, "junta": {k: [v[0], v[2], -v[1]] for k, v in J.items()}, "ab": AB, "ap": AP, "gente": {}}
    for n, f in fichas.items():
        d = det(n); Q[0] = 1.0 if d >= 1 else .74; S = ator(n, f, d); escurece(S, 40 if d >= 1 else 24); r = empacota(S, buf); idx["gente"][n] = {"sup": r, "iris": [float(x) ** (1 / 1.45) for x in cor(f.get("iris", "5A3420"))], "pele": [float(x) ** (1 / 1.45) for x in cor(f["pele"])], "sobr": [float(x) ** (1 / 1.45) for x in cor(f.get("cabc", "3A2418") if f.get("cab") != "careca" else "8A8178")], "grossa": f.get("sobr", 1.0), "k": G.CAB * f.get("tcab", 1.0)}
        print(n, sum(x["n"] for x in r), "vertices", round(time.time() - t, 1), "s", flush=True); limpar()
    open(f"{sai}/atores.bin", "wb").write(b"".join(buf[1])); json.dump(idx, open(f"{sai}/atores.json", "w"))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; limpar(); os.makedirs(a[0], exist_ok=True); L = {k: f for k, f in G.ELENCO.items() if (k in a[1:] if a[1:] else k != "GIGANTE")}
    exportar(a[0], L, lambda n: 1.0 if n == "TEL" else .72)
