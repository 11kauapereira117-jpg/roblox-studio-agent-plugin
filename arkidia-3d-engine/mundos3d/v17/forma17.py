"""forma17.py: ferramentas de modelagem de qualquer kit de cenario (as mesmas do episodio da pia, agora reaproveitaveis). Kit novo: from forma17 import *; desenhar; exporta(NOME).
Coordenadas do palco: x direita, y cima, z para a camera. Cor em hex por vertice; mat = nome do material do palco."""
import sys, math, os
import bpy, numpy as np
O = {}; rnd = np.random.default_rng(4); A = np.array
hexa = lambda c: tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def poe(ob, mat, v, f, cor, liso=False):
    q = O.setdefault((ob, mat, liso), [[], [], [], 0]); v = np.asarray(v, float); c = np.asarray(cor, float); c = np.broadcast_to(c, (len(v), 3)) if c.ndim == 1 else c
    q[0].append(v); q[2].append(c); q[1] += [tuple(i + q[3] for i in x) for x in f]; q[3] += len(v)


def giro(a, eixo="y"):
    c, s = math.cos(a), math.sin(a); return A([[c, 0, s], [0, 1, 0], [-s, 0, c]]) if eixo == "y" else A([[c, -s, 0], [s, c, 0], [0, 0, 1]]) if eixo == "z" else A([[1, 0, 0], [0, c, -s], [0, s, c]])


def caixa(ob, c, t, cor, mat="pc_fosco", b=.05, g=None):
    h = A(t) / 2; b = min(b, *(h * .49)); V, ix = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = A([sx, sy, sz])
                for e in range(3): p = s * (h - b); p[e] = s[e] * h[e]; ix[sx, sy, sz, e] = len(V); V.append(p)
    F = []
    for e in range(3):
        u, w = (e + 1) % 3, (e + 2) % 3
        for s in (-1, 1):
            q = []
            for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0, 0, 0]; k[e], k[u], k[w] = s, a_, b_; q.append(ix[(*k, e)])
            F.append(q if s > 0 else q[::-1])
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                k0, k1 = [0, 0, 0], [0, 0, 0]; k0[e], k1[e] = -1, 1
                for k in (k0, k1): k[u], k[w] = a_, b_
                q = [ix[(*k0, u)], ix[(*k1, u)], ix[(*k1, w)], ix[(*k0, w)]]; F.append(q if a_ * b_ > 0 else q[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): q = [ix[sx, sy, sz, e] for e in range(3)]; F.append(q if sx * sy * sz > 0 else q[::-1])
    V = A(V); F = [q if np.dot(np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[1]]), sum(V[i] for i in q)) > 0 else q[::-1] for q in F]      # toda face olha para fora: quina fechada
    V = V @ g.T if g is not None else V; poe(ob, mat, V + A(c, float), F, hexa(cor) if isinstance(cor, str) else cor)


def torno(ob, perfil, em, cor, mat="pc_fosco", n=32, g=None, oval=(1, 1), onda=None, tampa=True):
    k = len(perfil); an = np.arange(n) * 2 * np.pi / n; V = []; C = []; c0 = hexa(cor) if isinstance(cor, str) else cor
    for i, p in enumerate(perfil):
        r = p[0] * (1 + (onda[0] * np.cos(an * onda[1]) * onda[2](p[1]) if onda else 0)); V += list(np.c_[r * np.cos(an) * oval[0], np.full(n, p[1]), r * np.sin(an) * oval[1]]); C += [hexa(p[2]) if len(p) > 2 else c0] * n
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k - 1) for j in range(n)]
    if tampa: F += [tuple(range(n)), tuple((k - 1) * n + j for j in range(n))[::-1]]
    V = A(V); V = V @ g.T if g is not None else V; poe(ob, mat, V + A(em, float), F, A(C), True)


def tubo(ob, P, r, cor, mat="pc_fosco", n=12):
    P = A(P, float); k = len(P); r = np.broadcast_to(r, k); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); V = []
    for i in range(k):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); an = np.arange(n) * 2 * np.pi / n; V += list(P[i] + r[i] * (np.cos(an)[:, None] * u + np.sin(an)[:, None] * w))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    poe(ob, mat, V, F, hexa(cor) if isinstance(cor, str) else cor, True)


F0 = "A_pia"


def grade(ob, f, nu, nv, cor, mat, liso=True):
    """Superficie f(u, v) -> [x, y, z], u e v de 0 a 1. cor = hex ou funcao(u, v)."""
    V = []; C = []
    for i in range(nu + 1):
        for j in range(nv + 1): V.append(f(i / nu, j / nv)); C.append(hexa(cor(i / nu, j / nv)) if callable(cor) else hexa(cor))
    poe(ob, mat, V, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], A(C), liso)


def bola(ob, em, r, cor, mat="m16_plastico", n=20, oval=(1, 1, 1), g=None):
    q = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1); torno(ob, [(max(.002, math.cos(a)) * r * oval[0], math.sin(a) * r * oval[1]) for a in q], em, cor, mat, n, g, (1, oval[2] / oval[0]))


def exporta(nome):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    nomes = {}
    for (ob, mat, liso), (V, F, C, _) in O.items(): nomes.setdefault(ob, []).append((mat, liso, np.concatenate(V), F, np.concatenate(C)))
    tot = 0
    for ob, L in nomes.items():
        me = bpy.data.meshes.new(ob); V = np.concatenate([q[2] for q in L]); C = np.concatenate([q[4] for q in L]); F = []; mi = []; li = []; k = 0; ms = []
        for mat, liso, v, f, _ in L:
            if mat not in ms: ms.append(mat)
            F += [tuple(i + k for i in x) for x in f]; mi += [ms.index(mat)] * len(f); li += [liso] * len(f); k += len(v)
        me.from_pydata(np.c_[V[:, 0], -V[:, 2], V[:, 1]].tolist(), [], F); me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", li)
        for m in ms: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        a = me.color_attributes.new("cor", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel()); me.color_attributes.active_color = a; me.update()
        o = bpy.data.objects.new(ob, me); bpy.context.scene.collection.objects.link(o); me.calc_loop_triangles(); tot += len(me.loop_triangles)
    s = sys.argv[sys.argv.index("--") + 1]; os.makedirs(s, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=s + "/" + nome + ".glb", export_format="GLB", export_yup=True, export_apply=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_texcoords=False, export_animations=False)
    print(nome, len(nomes), "objetos", tot, "triangulos", os.path.getsize(s + "/" + nome + ".glb") // 1024, "KB")
