"""Medidas na malha final: pe deslizando, corpo abaixo do chao e penetracao em outro corpo ou no cenario."""
import json

import numpy as np

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LIM_DESLIZE, LIM_CHAO, LIM_CENARIO, LIM_CORPOS = .012, -.03, .035, .06


def _malha(o, dg):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    M = ev.matrix_world
    v = [M @ q.co for q in me.vertices]
    p = [tuple(f.vertices) for f in me.polygons]
    if M.determinant() < 0:
        p = [tuple(reversed(f)) for f in p]
    ev.to_mesh_clear()
    return v, p


class Solido:
    def __init__(self, nome, v, p):
        self.nome, self.v = nome, v
        self.bvh = BVHTree.FromPolygons(v, p)
        self.lo = Vector([min(q[i] for q in v) for i in range(3)])
        self.hi = Vector([max(q[i] for q in v) for i in range(3)])

    def fundo(self, p):
        """Profundidade de p dentro do solido (0 = fora)."""
        if any(p[i] <= self.lo[i] or p[i] >= self.hi[i] for i in range(3)):
            return 0
        n = 0                                       # paridade em tres direcoes: confirma que esta dentro
        for d in (Vector((.31, .17, .93)), Vector((-.83, .41, .37)), Vector((.23, -.91, .34))):
            o, c = p.copy(), 0
            for _ in range(24):
                h = self.bvh.ray_cast(o, d)
                if h[0] is None:
                    break
                c += 1
                o = h[0] + d.normalized() * 1e-5
            n += c % 2
        return self.bvh.find_nearest(p)[3] if n >= 2 else 0


def _partes(v, p):
    """Separa pecas soltas: cada bloco fechado vira um solido."""
    pai = list(range(len(v)))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    for f in p:
        for i in f[1:]:
            pai[raiz(i)] = raiz(f[0])
    gr = {}
    for f in p:
        gr.setdefault(raiz(f[0]), []).append(f)
    for fs in gr.values():
        ids = sorted({i for f in fs for i in f})
        k = {i: n for n, i in enumerate(ids)}
        yield [v[i] for i in ids], [tuple(k[i] for i in f) for f in fs]


def _longe(x, y):
    def cx(ms):
        v = np.array([tuple(q) for _, v, _ in ms for q in v])
        return v.min(0), v.max(0)
    (a, b), (c, d) = cx(x), cx(y)
    return bool((a > d).any() or (c > b).any())


def validar(t, frames):
    c = bpy.context.scene
    corpos = {n: [o for o in a.p.col.objects if o.type == 'MESH' and o not in a.objs and "_Rosto_" not in o.name] for n, a in t.atores.items()}
    if "MONSTRO" in bpy.data.collections:
        corpos["MONSTRO"] = [o for o in bpy.data.collections["MONSTRO"].objects if o.type == 'MESH']
    c.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    cen = []
    for col in t.kits:
        for o in col.all_objects:
            if o.type == 'MESH' and o.data.polygons and not o.name.startswith("Neblina") \
                    and not (o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("Neblina")):
                v, p = _malha(o, dg)
                for vv, pp in _partes(v, p):
                    s = Solido(o.name, vv, pp)
                    if s.hi.z > .05 and s.lo.z < 2.8 and min(s.hi - s.lo) > .004:
                        cen.append(s)
    pior, ant = {}, {}

    def nota(k, x, f, onde):
        if x > pior.get(k, (0,))[0]:
            pior[k] = (round(x, 4), f, onde)
    for f in frames:
        c.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ms = {n: [(o.name, *_malha(o, dg)) for o in os] for n, os in corpos.items()}
        ms = {n: q for n, q in ms.items() if max(v[0].z for _, v, _ in q if v) > -50}       # quem esta guardado fora de cena nao conta
        for n, lista in ms.items():
            pts = [(nome, q) for nome, v, _ in lista for q in v[::3]]
            nota(n + " abaixo do chao", getattr(t, "piso", {}).get(n, 0) - min(q.z for _, q in pts), f, "")
            lo = Vector([min(q[i] for _, q in pts) for i in range(3)])
            hi = Vector([max(q[i] for _, q in pts) for i in range(3)])
            for s in cen:
                if any(s.lo[i] > hi[i] or s.hi[i] < lo[i] for i in range(3)):
                    continue
                for nome, q in pts:
                    d = s.fundo(q)
                    if d:
                        nota(n + " x cenario", d, f, f"{nome} em {s.nome} {tuple(round(x, 2) for x in q)}")
        ns = list(ms)
        for i, a in enumerate(ns):
            for b in ns[i + 1:]:
                if {a, b} in getattr(t, "funde", ()) or _longe(ms[a], ms[b]):        # duplicacao em andamento, ou longe demais para encostar
                    continue
                for x, y in ((a, b), (b, a)):
                    sol = [Solido(nome, vv, pp) for nome, v, p in ms[y] for vv, pp in _partes(v, p) if len(vv) > 30]
                    for nome, v, _ in ms[x]:
                        for q in v[::3]:
                            for s in sol:
                                d = s.fundo(q)
                                if d:
                                    nota(f"{x} x {y}", d, f, f"{nome} em {s.nome} {tuple(round(z, 2) for z in q)}")
        for n, h, tj in t.pes:
            rig = h.rig.evaluated_get(dg)
            for l in "LR":
                ap = next((q for q in tj.apoios[l] if q[0] + 4 <= f <= q[0] + .5 * (q[1] - q[0])), None)
                y = (rig.matrix_world @ rig.pose.bones[h.o["pe" + l]].head).y
                k = (n, l)
                if ap and k in ant and ant[k][0] == ap and ant[k][2] == f - 1:
                    nota(n + " deslize", abs(y - ant[k][1]), f, l)
                ant[k] = (ap, y, f)
    print("[ARKIDIA] medidas", t.nome, json.dumps(pior, ensure_ascii=False, indent=1))
    lim = (("deslize", LIM_DESLIZE), ("chao", -LIM_CHAO), ("cenario", LIM_CENARIO), (" x ", LIM_CORPOS))
    ruins = [f"{k}: {v}" for k, v in pior.items() if v[0] > next(x for s, x in lim if s in k)]
    if ruins:
        raise RuntimeError("Movimento reprovado: " + "; ".join(ruins))
    print("[ARKIDIA] validacao ok", t.nome)
