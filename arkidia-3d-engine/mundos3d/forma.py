"""WORLDS 3D: formas redondas com cor e sombra de contato gravadas nos vertices (nada de cubo cru, nada de textura pesada).
Malha() junta primitivas; objeto() cria o objeto do Blender. Frente do boneco = -Y, Z para cima, 1 unidade = 1 m da cidade."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

Q = [1.0]                                                                 # detalhe da malha: 1 perto da camera, .6 para figurantes
qs = lambda n, m=6: max(m, int(round(n * Q[0])))
V = lambda *a: np.array(a, float)


TOM = [.74, .88]                                                          # paleta do mundo: saturacao e brilho de TODA cor escrita em hexadecimal


def cor(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); y = c @ (.21, .72, .07)
    return (y + (c - y) * TOM[0]) * TOM[1]


def girar(eixo, graus):
    return np.array(Matrix.Rotation(math.radians(graus), 3, eixo))


class Malha:
    def __init__(s):
        s.v, s.f, s.c, s.m, s.n = [], [], [], [], 0

    def por(s, v, f, c, mat="fosco", R=None, em=(0, 0, 0)):
        v = np.asarray(v, float)
        if R is not None:
            v = v @ np.asarray(R).T
        v = v + np.array(em, float)
        c = cor(c) if isinstance(c, str) else np.asarray(c)
        s.v.append(v); s.c.append(np.broadcast_to(c, (len(v), 3)).copy())
        s.f += [tuple(i + s.n for i in q) for q in f]; s.m += [mat] * len(f); s.n += len(v)
        return s

    def aneis(s, an, c, mat="fosco", e=2.0, seg=18, R=None, em=(0, 0, 0), vao=0, tampa=True, onda=(0, 0)):
        """Torno: an = [(z, rx, ry[, x, y])]; e = expoente da secao (2 redondo, 3 a 4 almofadado); vao = abertura na frente em graus."""
        seg = seg if onda[1] else qs(seg)
        g = np.linspace(-90 + vao / 2, 270 - vao / 2, seg + 1) if vao else np.arange(seg) * 360 / seg - 90
        a = np.radians(g); n = len(a)
        k = (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (-1 / e) * (1 + onda[0] * np.cos(onda[1] * a))
        v = [np.c_[(q[3] if len(q) > 3 else 0) + q[1] * k * np.cos(a), (q[4] if len(q) > 4 else 0) + q[2] * k * np.sin(a), np.full(n, q[0])] for q in an]
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(an) - 1) for j in range(n - (1 if vao else 0))]
        v = np.vstack(v)
        if tampa and not vao:
            f += [tuple(range(n))[::-1], tuple((len(an) - 1) * n + j for j in range(n))]
        return s.por(v, f, c, mat, R, em)

    def torno(s, perfil, c, mat="fosco", **k):
        return s.aneis([(z, r, r) for z, r in perfil], c, mat, **k)

    def bola(s, r, c, mat="fosco", e=2.0, seg=16, an=10, R=None, em=(0, 0, 0), tirar=None, ruido=0):
        seg, an = qs(seg), qs(an, 5)
        rx, ry, rz = (r, r, r) if np.isscalar(r) else r
        t, a = np.meshgrid(np.linspace(0, math.pi, an + 1), np.arange(seg) * 2 * math.pi / seg, indexing="ij")
        p = np.c_[(np.sin(t) * np.cos(a)).ravel(), (np.sin(t) * np.sin(a)).ravel(), np.cos(t).ravel()]
        p /= (np.abs(p) ** e).sum(1)[:, None] ** (1 / e)
        if ruido:
            p *= (1 + ruido * (np.sin(7 * p[:, 0] + 2) * np.sin(6 * p[:, 1] + 1) + .6 * np.sin(13 * p[:, 2] + 9 * p[:, 0])))[:, None]
        f = [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(an) for j in range(seg)]
        if tirar is not None:
            f = [q for q in f if not tirar(p[list(q)].mean(0))]
        return s.por(p * (rx, ry, rz), f, c, mat, R, em)

    def caixa(s, d, c, mat="fosco", b=.12, R=None, em=(0, 0, 0)):
        """Caixa de cantos bem arredondados; em = centro da base."""
        x, y, z = d; b = min(b, z / 2.05, x / 2.05, y / 2.05)
        fina = b <= .06; passos = (0, 90) if fina else (0, 30, 60, 90)      # quina pequena: chanfro simples, 5x menos faces
        def anel(z0, rec):
            r = max(b - rec, .001); pts = []
            for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
                for i in passos:
                    t = math.radians(a0 + i); pts.append((cx * (x / 2 - b) + r * math.cos(t), cy * (y / 2 - b) + r * math.sin(t), z0))
            return pts
        zs = [(b - b * math.cos(t), b - b * math.sin(t)) for t in np.radians([0, 90] if fina else [0, 30, 60, 90])]
        an = [anel(a, r) for a, r in zs] + [anel(z - a, r) for a, r in zs[::-1]]
        n = 4 * len(passos); v = np.vstack(an)
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(an) - 1) for j in range(n)]
        f += [tuple(range(n))[::-1], tuple((len(an) - 1) * n + j for j in range(n))]
        return s.por(v, f, c, mat, R, em)

    def tubo(s, pts, r, c, mat="fosco", seg=8, achata=1.0, suave=3):
        """Tubo por pontos com raio variavel (mechas, alcas, fios)."""
        seg, suave = qs(seg, 5), max(1, round(suave * min(1, Q[0] * 1.2)))
        p = np.array(pts, float); r = np.full(len(p), r) if np.isscalar(r) else np.array(r, float)
        if suave > 1 and len(p) > 2:
            t = np.arange(len(p)); u = np.linspace(0, len(p) - 1, (len(p) - 1) * suave + 1); q = []
            for x in u:
                i = min(int(x), len(p) - 2); w = x - i; a, b, c0, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
                q.append(.5 * (2 * b + (c0 - a) * w + (2 * a - 5 * b + 4 * c0 - d) * w * w + (3 * b - a - 3 * c0 + d) * w ** 3))
            r = np.interp(u, t, r); p = np.array(q)
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        n = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < .9 else (1, 0, 0)); v = []
        for i in range(len(p)):
            n = n - d[i] * n.dot(d[i]); n /= np.linalg.norm(n) + 1e-9; b = np.cross(d[i], n)
            for j in range(seg):
                a = 2 * math.pi * j / seg; v.append(p[i] + r[i] * (math.cos(a) * n + achata * math.sin(a) * b))
        f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(p) - 1) for j in range(seg)]
        f += [tuple(range(seg))[::-1], tuple((len(p) - 1) * seg + j for j in range(seg))]
        return s.por(v, f, c, mat)

    def junta(s, o, R=None, em=(0, 0, 0), e=1.0):
        v = np.vstack(o.v) * e
        if R is not None:
            v = v @ np.asarray(R).T
        s.v.append(v + np.array(em, float)); s.c.append(np.vstack(o.c)); s.f += [tuple(i + s.n for i in q) for q in o.f]; s.m += o.m; s.n += len(v)
        return s


MATS = {}


def material(n):
    if n not in MATS:
        MATS[n] = bpy.data.materials.new(n)
    return MATS[n]


def objeto(nome, m, lugar=(0, 0, 0)):
    """m em coordenadas do mundo; a origem do objeto vai para `lugar` (a junta)."""
    v = np.vstack(m.v) - np.array(lugar, float)
    d = bpy.data.meshes.new(nome); d.from_pydata(v.tolist(), [], m.f)
    nomes = sorted(set(m.m))
    for x in nomes:
        d.materials.append(material(x))
    d.polygons.foreach_set("material_index", [nomes.index(x) for x in m.m]); d.polygons.foreach_set("use_smooth", [True] * len(m.f))
    d.set_sharp_from_angle(angle=math.radians(50))
    a = d.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[np.vstack(m.c), np.ones(m.n)].ravel()); d.color_attributes.active_color = a
    o = bpy.data.objects.new(nome, d); o.location = lugar; bpy.context.collection.objects.link(o)
    return o


def contato(objs, alcance=.5, raios=14, forca=.75, outros=(), chao=None):
    """Sombra de contato (AO) gravada na cor: custo zero no desenho."""
    vs, fs, n = [], [], 0
    for o in [*objs, *outros]:
        x = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", x); vs.append(x.reshape(-1, 3) + np.array(o.location))
        fs += [tuple(i + n for i in p.vertices) for p in o.data.polygons]; n += len(vs[-1])
    t = BVHTree.FromPolygons(np.vstack(vs).tolist(), fs)
    r = random.Random(3); D = []
    while len(D) < raios:
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); D.append(d)
    for o, x in zip(objs, vs):
        a = o.data.color_attributes["Color"]; c = np.empty(len(x) * 4); a.data.foreach_get("color", c); c = c.reshape(-1, 4)
        grande = {k for p in o.data.polygons if o.data.materials[p.material_index].name in ("parede", "telha", "pedra") for k in p.vertices}   # faces enormes: canto escondido nao pode escurecer a parede toda
        for i, p in enumerate(o.data.vertices):
            nn = p.normal; b = 0.0; w = Vector(x[i]) + nn * alcance * .03
            for d in D:
                e = d if d.dot(nn) > 0 else -d
                k = t.ray_cast(w, (e + nn * .3).normalized(), alcance)[3]
                if k is not None:
                    b += (1 - k / alcance)
            q = 1 - forca * min(1, b / raios * 1.5); q = max(q, .80) if i in grande else q; c[i, :3] *= (q ** .75, q, q ** 1.08) if q > 0 else 0
        a.data.foreach_set("color", c.ravel())


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()


def salvar(arq):
    # o modo Compatibility do Godot mostra a cor do vertice como sRGB: converter aqui, uma vez so
    for d in bpy.data.meshes:
        a = d.color_attributes["Color"]; c = np.empty(len(a.data) * 4); a.data.foreach_get("color", c); c = np.clip(c, 0, 1)
        a.data.foreach_set("color", np.where(np.arange(len(c)) % 4 == 3, c, c ** (1 / 2.1)))
    bpy.ops.export_scene.gltf(filepath=arq, export_format="GLB", export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_texcoords=False, export_animations=False, export_yup=True)
