"""Ferramentas de malha procedural (sem numpy: o Blender do Ubuntu nao o inclui)."""
import math

import bmesh
import bpy
from mathutils import Vector


LEVE = False          # visual em blocos: menos segmentos em tudo. Ligado por Grupo quando o roteiro pede "visual": "blocos"


def smooth(a, b, x):
    """Smoothstep de 0 (x<=a) a 1 (x>=b)."""
    if a == b:
        return float(x >= b)
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def catmull(stations, x):
    """Interpola linhas (x, v1, v2, ...) com hermite cubica sem ultrapassar os extremos."""
    if x <= stations[0][0]:
        return stations[0][1:]
    if x >= stations[-1][0]:
        return stations[-1][1:]
    i = max(k for k in range(len(stations) - 1) if stations[k][0] <= x)
    p, q = stations[i], stations[i + 1]
    h = q[0] - p[0]
    t = (x - p[0]) / h
    out = []
    for c in range(1, len(p)):
        def slope(k):
            if k in (0, len(stations) - 1):
                return 0.0
            d0 = (stations[k][c] - stations[k - 1][c]) / (stations[k][0] - stations[k - 1][0])
            d1 = (stations[k + 1][c] - stations[k][c]) / (stations[k + 1][0] - stations[k][0])
            return 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)
        m0, m1 = slope(i) * h, slope(i + 1) * h
        out.append((2*t**3 - 3*t*t + 1) * p[c] + (t**3 - 2*t*t + t) * m0
                   + (-2*t**3 + 3*t*t) * q[c] + (t**3 - t*t) * m1)
    return tuple(out)


def superpoint(theta, a, b, n):
    c, s = math.cos(theta), math.sin(theta)
    e = 2.0 / n
    return (a * math.copysign(abs(c) ** e, c), b * math.copysign(abs(s) ** e, s))


class Malha:
    """Acumula vertices, faces, material por face e pesos por osso."""

    def __init__(self):
        self.v, self.f, self.m, self.w = [], [], [], []

    def add(self, co, w):
        self.v.append(Vector(co))
        self.w.append(w)
        return len(self.v) - 1

    def face(self, idx, mat=0):
        self.f.append(tuple(idx))
        self.m.append(mat)

    def loft(self, rings, seg=28):
        """rings: (centro, eixo_u, eixo_v, a, b, n, pesos, material)."""
        prev = None
        for c, u, v, a, b, n, w, mat in rings:
            cur = []
            for k in range(seg):
                x, y = superpoint(2 * math.pi * k / seg, a, b, n)
                cur.append(self.add(Vector(c) + u * x + v * y, w))
            if prev:
                for k in range(seg):
                    j = (k + 1) % seg
                    self.face((prev[k], prev[j], cur[j], cur[k]), mat)
            else:
                first = cur
            prev = cur
        for ring, r in ((first, rings[0]), (prev, rings[-1])):
            o = self.add(r[0], r[6])
            for k in range(seg):
                self.face((ring[k], ring[(k + 1) % seg], o), r[7])

    def tubo(self, origem, eixo, u, v, stations, pesos, mats=None, seg=28, passo=0.008,
             tampa=(True, True)):
        """Tubo reto. stations: (t, a, b, n); pesos(t)->dict; mats(t)->indice."""
        mats = mats or (lambda t: 0)
        t0, t1 = stations[0][0], stations[-1][0]
        count = max(2, int((t1 - t0) / passo))
        rings = []

        def ring(t, k, dt):
            a, b, n = catmull(stations, t)
            rings.append((origem + eixo * (t + dt), u, v, a * k, b * k, n, pesos(t), mats(t)))
        if tampa[0]:
            r = min(stations[0][1:3])
            for i in range(6):
                q = math.radians(8 + i * 14)
                ring(t0, math.sin(q), -r * math.cos(q))
        for i in range(count + 1):
            ring(lerp(t0, t1, i / count), 1.0, 0.0)
        if tampa[1]:
            r = min(stations[-1][1:3])
            for i in range(5, -1, -1):
                q = math.radians(8 + i * 14)
                ring(t1, math.sin(q), r * math.cos(q))
        self.loft(rings, seg)

    def caminho(self, pts, raios, w, mat=0, seg=16, count=22, achatar=1.0, up=(0, 0, 1)):
        if LEVE:
            seg, count = max(5, seg // 2), max(3, count // 3)
        """Tubo ao longo de uma bezier (pts de controle); raios: (t, r)."""
        pts = [Vector(p) for p in pts]

        def bez(t):
            q = pts
            while len(q) > 1:
                q = [q[i].lerp(q[i + 1], t) for i in range(len(q) - 1)]
            return q[0]
        rings = []
        for i in range(count + 1):
            t = i / count
            d = (bez(min(1, t + .01)) - bez(max(0, t - .01))).normalized()
            u = d.cross(Vector(up))
            u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0))
            v = u.cross(d).normalized()
            r = max(catmull(raios, t)[0], 4e-4)
            rings.append((bez(t), u, v, r, r * achatar, 2, w(t) if callable(w) else w, mat))
        self.loft(rings, seg)

    def superelipsoide(self, c, rx, ry, rz, n, w, mat=0, seg=48, lat=30, taper=0.0):
        if LEVE:
            seg, lat = max(8, seg // 3), max(5, lat // 3)
        rings = []
        for i in range(lat + 1):
            p = lerp(-math.pi / 2 * .985, math.pi / 2 * .985, i / lat)
            z = math.copysign(abs(math.sin(p)) ** (2 / n), p)
            k = max(0.0, 1 - abs(z) ** n) ** (1 / n)
            tx = 1 - taper * smooth(.2, -1, z)
            rings.append((Vector(c) + Vector((0, 0, z * rz)), Vector((1, 0, 0)),
                          Vector((0, 1, 0)), rx * k * tx, ry * k, n, w, mat))
        self.loft(rings, seg)

    def objeto(self, nome, materiais, col, rig=None):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for mat in materiais:
            me.materials.append(mat)
        me.polygons.foreach_set("material_index", self.m)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        ob = bpy.data.objects.new(nome, me)
        col.objects.link(ob)
        if rig:
            prender(ob, rig, self.w)
        return ob


def prender(ob, rig, pesos):
    """Pesa a malha nos ossos e adiciona o modificador Armature."""
    if isinstance(pesos, dict):
        pesos = [pesos] * len(ob.data.vertices)
    grupos = {}
    for i, w in enumerate(pesos):
        for osso, val in w.items():
            if val > 1e-4:
                g = grupos.get(osso) or grupos.setdefault(osso, ob.vertex_groups.new(name=osso))
                g.add((i,), val, 'REPLACE')
    ob.parent = rig
    mod = ob.modifiers.new("Esqueleto", 'ARMATURE')
    mod.object = rig
    return ob
