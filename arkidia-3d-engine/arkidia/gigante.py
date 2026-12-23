"""Criatura gigante dancarina: modelo pronto (biblioteca/gigantes/<nome>.blend) com esqueleto humanoide, dancando com coreografia.py.

GIGA, GIGA#2...: cada uma com cor e enfeites proprios. O corpo e medido como gente de 1,7 m; "escala": 12 vira vinte metros.
cara(): palpebra, sobrancelha e boca por humor (feliz, serio, bravo, curioso), com piscada. bando(): plateia distante, malha leve sem ossos."""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

from . import malha
from .acoes import chaves

NOMES = ("GIGA",)
ARQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "gigantes", "bailao.blend")
# (textura, palpebra, chifre, crista)
CORES = (("5A2CA8", "FFF0CC", "FF6F61"), ("1578A0", "FFE3A0", "FFD23F"), ("B03A48", "FFF6E8", "4FD0C0"), ("B87818", "8A4A20", "E8508A"), ("B83A80", "FFF0CC", "7A4FE0"), ("2A8A58", "F8E8C0", "FF9A3C"), ("3A50B8", "E8F0FF", "FFC83C"))
# humor: palpebra de cima (0 aberta, 1 fechada), palpebra de baixo, sobrancelha (graus: + bravo; altura)
HUMOR = dict(feliz=(.14, .42, -12, .30), serio=(.50, .16, 6, 0), bravo=(.60, .34, 26, -.25), curioso=(0, 0, -8, .5))
FECHA, BAIXA = 72, 52                                                 # graus que cada palpebra percorre


def _carrega(leve=False):
    with bpy.data.libraries.load(ARQ) as (de, para):
        para.objects = ["GIGA_malha", "GIGA_rig"]
        para.images = [q for q in de.images if q.startswith("GIGA_cor")] if not bpy.data.images.get("GIGA_cor1") else []
    ob, rig = para.objects
    return ob, rig


def _linear(h):
    return (*[(v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))], 1)


def _pinta(ob, c):
    """Troca as cores da malha; materiais compartilhados entre criaturas da mesma cor."""
    for i, m in enumerate(ob.data.materials):
        base = m.name.split(".")[0]
        novo = bpy.data.materials.get(f"{base}_c{c}")
        if novo is None:
            novo = m.copy()
            novo.name = f"{base}_c{c}"
            t = novo.node_tree.nodes
            if "cor" in t:
                t["cor"].image = bpy.data.images[f"GIGA_cor{c}"]
            q = {"GIGA_palpebra": 0, "GIGA_chifre": 1, "GIGA_crista": 2}.get(base)
            if q is not None:
                next(n for n in t if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = _linear(CORES[c][q])
        ob.data.materials[i] = novo


class Gigante:
    def __init__(self, nome):
        from .movimento import Humanoide
        n = int(nome.split("#")[1]) - 1 if "#" in nome else 0
        ob, rig = _carrega()
        for o in (rig, ob):
            o.name = o.name.split(".")[0] + "_" + nome
            bpy.context.scene.collection.objects.link(o)
        _pinta(ob, n % len(CORES))
        rig.rotation_mode = 'XYZ'
        bpy.context.view_layer.update()
        self.h, self.n = Humanoide(rig, [ob]), n
        self.B = {b.name: (rig.matrix_world @ b.matrix_local).to_3x3().normalized() for b in rig.data.bones}

    def _osso(self, f, nome, R, loc=None):
        pb, B = self.h.rig.pose.bones[nome], self.B[nome]
        pb.rotation_quaternion = (B.inverted() @ R @ B).to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=f)
        if loc is not None:
            pb.location = B.inverted() @ Vector(loc)
            pb.keyframe_insert("location", frame=f)

    def cara(self, f, e, u, t):
        """humor: nome ou [[u, nome], ...] com passagem de .16; boca: 0 a 1 (ou chaves); olha: graus (lado, cima)."""
        hs = e.get("humor", "feliz")
        hs = [[0, hs]] if isinstance(hs, str) else hs
        v = list(HUMOR[hs[0][1]])
        for a, q in hs[1:]:
            k = min(1, max(0, (u - a) / .16))
            v = [x + (y - x) * k * k * (3 - 2 * k) for x, y in zip(v, HUMOR[q])]
        p = (t + 1.1 + .37 * self.n) % 2.7                                  # piscada
        v[0] = max(v[0], 1 - abs(p - .09) / .09) if p < .18 else v[0]
        boca = chaves(e["boca"], u) if "boca" in e else (.30 + .30 * math.sin(t * 13) if e["acao"] in ("coreo", "rebolar") else .05)
        lado, cima = chaves(e.get("olha", 0), u), chaves(e.get("olha_z", 0), u)
        rx = lambda g: Matrix.Rotation(math.radians(g), 3, 'X')
        self._osso(f, "Bico", rx(24 * boca))
        for s, l in ((1, "L"), (-1, "R")):
            self._osso(f, "Olho" + l, Matrix.Rotation(math.radians(lado), 3, 'Z') @ rx(-cima))
            self._osso(f, "PalpC" + l, rx(FECHA * v[0])), self._osso(f, "PalpB" + l, rx(-BAIXA * v[1]))
            self._osso(f, "Sobr" + l, Matrix.Rotation(math.radians(-s * v[2]), 3, 'Y'), (0, 0, .07 * v[3]))


POSES = (("coreo", dict(passo="aponta"), .5), ("coreo", dict(passo="joelho"), 1.0), ("rebolar", {}, .4), ("coreo", dict(passo="lado"), 1.5))
_blocos = {}


def _livres(n, semente=5):
    """Lugares de pe no chao da cidade, longe das paredes: mede o cenario com raios de cima para baixo."""
    r, dg, cena = [], bpy.context.evaluated_depsgraph_get(), bpy.context.scene
    sr = random.Random(semente)
    chao = lambda x, y: (lambda q: q[0] and q[1].z < .7)(cena.ray_cast(dg, Vector((x, y, 90)), Vector((0, 0, -1))))
    for _ in range(9000):
        if len(r) >= n:
            break
        x, y = sr.uniform(-78, 78), sr.uniform(-26, 95)
        esc = sr.uniform(4.2, 7.0)
        if (abs(x) < 22 and y < 20) or (abs(x - 11) < 9 and y < -8) or any((x - a) ** 2 + (y - b) ** 2 < (.50 * (esc + c)) ** 2 for a, b, c in r):
            continue
        if all(chao(x + dx * esc * .30, y + dy * esc * .26) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            r.append((x, y, esc))
    return r


def bando(nome):
    """BANDO.0 a BANDO.3: plateia de criaturas em malha leve, ja em pose; o bloco inteiro pula na batida (episodio._objeto)."""
    from . import acoes
    j = int(nome.split(".")[1])
    if not _blocos:
        lug = _livres(170)
        moldes = []
        for k, (ac, ex, bat) in enumerate(POSES):
            for c in range(len(CORES)):
                if k and c > 6:
                    continue
                g = Gigante(f"GIGA#{c + 1}") if k == 0 else moldes[c][0]
                if k == 0:
                    moldes.append((g, []))
        for g, ms in moldes:
            for ac, ex, bat in POSES:
                e = dict(ex, acao=ac, em=[0, 0])
                acoes.CORPO[ac](g.h, 1, 0, 0, e, dict(f0=1, fase=0, k0=bat))
                g.cara(1, dict(e, humor="feliz"), 0, 0)
                bpy.context.scene.frame_set(1)
                ob = next(o for o in g.h.rig.children if o.type == 'MESH')
                d = ob.modifiers.new("d", 'DECIMATE')
                d.ratio = .34
                me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                ob.modifiers.remove(d)
                ms.append(me)
        for g, _ in moldes:
            rig = g.h.rig
            for o in list(rig.children):
                bpy.data.objects.remove(o)
            bpy.data.objects.remove(rig)
        import bmesh
        sr = random.Random(3)
        for q in range(4):
            bm, mats = bmesh.new(), []
            for i, (x, y, esc) in enumerate(lug[q::4]):
                me = moldes[(i * 3 + q) % len(moldes)][1][(i + q) % 4]
                n0 = len(bm.verts)
                nf = len(bm.faces)
                bm.from_mesh(me)
                bm.verts.ensure_lookup_table(), bm.faces.ensure_lookup_table()
                M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.atan2(x - 5, 22 + y) * -1 + sr.uniform(-.25, .25), 4, 'Z') @ Matrix.Scale(esc, 4)
                bmesh.ops.transform(bm, matrix=M, verts=bm.verts[n0:])
                for fc in bm.faces[nf:]:
                    m = me.materials[fc.material_index]
                    if m not in mats:
                        mats.append(m)
                    fc.material_index = mats.index(m)
            me = bpy.data.meshes.new(f"BANDO_{q}")
            bm.to_mesh(me)
            for m in mats:
                me.materials.append(m)
            _blocos[q] = me
        print("[ARKIDIA] plateia:", len(lug), "criaturas,", sum(len(m.polygons) for m in _blocos.values()), "faces")
    o = bpy.data.objects.new(nome, _blocos[j])
    bpy.context.scene.collection.objects.link(o)
    return o
