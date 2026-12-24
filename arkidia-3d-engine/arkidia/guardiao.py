"""Guardioes: os monstros de estimacao do perfil ARKIDIA HORROR. Geometria propria; uma receita por criatura.

Corpo de uma pele so (capsulas fundidas), esqueleto igual ao das pessoas (todas as acoes servem) mais dedos em garra, dois olhos que
brilham e palpebras que dao a expressao. humor: feroz, atento, terno, triste, medo, sereno. garra: 0 (aberta) a 1 (fechada)."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from .acoes import chaves
from .encenar import kv
from .pecas import mat

# palpebra de cima e de baixo (0 aberta, 1 fechada), inclinacao (graus, + bravo)
HUMOR = dict(sereno=(.30, .16, -4), atento=(.05, .05, 2), feroz=(.38, 0, 24), terno=(.34, .34, -14), triste=(.46, .06, -24), medo=(0, 0, -16))
RECEITAS = {
    # alto, magro, bracos ate o joelho, orelhas em lamina para tras, juba rasgada e coleira
    "SOMBRA": dict(alt=2.42, cor="0D0D13", juba="08080B", olho="F4F8FF", forca=1.25, magro=1.0, braco=1.0, orelha="lamina", coleira="8E1F1B"),
    # largo e pesado, galhada, musgo
    "MUSGO": dict(alt=2.05, cor="3C4632", juba="59653C", olho="FFC46B", forca=1.1, magro=1.75, braco=.92, orelha="galhada", coleira="3A2A1C"),
    # pequeno, palido, orelhas enormes caidas
    "BRUMA": dict(alt=1.02, cor="8C8796", juba="B9B3C2", olho="BFE8FF", forca=1.1, magro=1.35, braco=.80, orelha="caida", coleira="2F5C73"),
    # vermelho ferrugem, chifres curvos
    "FERRUGEM": dict(alt=1.72, cor="5B4A3A", juba="2B2119", olho="FFE9B0", forca=1.1, magro=1.30, braco=1.0, orelha="chifre", coleira="22252B"),
}
OSSOS = ["LowerTorso", "UpperTorso", "Head"] + [L + p for L in ("Left", "Right") for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]


def _pai(o):
    if o in ("UpperTorso",) or "UpperLeg" in o:
        return "LowerTorso"
    if o == "Head" or "UpperArm" in o:
        return "UpperTorso"
    return o.replace("LowerArm", "UpperArm").replace("Hand", "LowerArm").replace("LowerLeg", "UpperLeg").replace("Foot", "LowerLeg")


CLASSES = {}                                                           # desenho proprio: receita com a chave da classe (fera.py)


class Guardiao:
    def __new__(cls, nome):
        r = RECEITAS[nome.split("#")[0]]
        return object.__new__(next((c for k, c in CLASSES.items() if k in r), cls))

    def __init__(self, nome):
        from .movimento import Humanoide
        self.nome, self.r = nome, RECEITAS[nome.split("#")[0]]
        r = self.r
        self.e = r["alt"] / 2.42
        g, b = r["magro"], r["braco"]
        V = Vector
        lar = .25 * (1 + (g - 1) * .75)
        J = dict(LowerTorso=V((0, .02, 1.16)), UpperTorso=V((0, .02, 1.25)), Head=V((0, -.03, 1.98)))
        for s, L in ((1, "Left"), (-1, "Right")):
            J |= {L + "UpperArm": V((s * lar, .03, 1.88)), L + "LowerArm": V((s * (lar + .09), .06, 1.88 - .60 * b)), L + "Hand": V((s * (lar + .10), .01, 1.88 - 1.17 * b)),
                  L + "UpperLeg": V((s * .105 * g ** .6, .02, 1.12)), L + "LowerLeg": V((s * .125 * g ** .6, -.02, .60)), L + "Foot": V((s * .125 * g ** .6, .05, .10))}
        self.J, self.dedos = J, {}
        cap = []                                                       # (osso, a, b, raio a, raio b)
        c = lambda o, p, q, ra, rb: cap.append((o, V(p), V(q), ra, rb))
        c("LowerTorso", (-.07 * g, .02, 1.14), (.07 * g, .02, 1.14), .085 * g, .085 * g)
        c("UpperTorso", (0, .03, 1.20), (0, .05, 1.48), .072 * g, .092 * g)
        c("UpperTorso", (0, .05, 1.50), (0, .04, 1.78), .115 * g, .150 * g)                 # caixa do peito
        for s in (-1, 1):
            c("UpperTorso", (s * .05 * g, .0, 1.52), (s * .09 * g, .02, 1.76), .085 * g, .105 * g)
            c("UpperTorso", (0, .05, 1.86), (s * lar, .03, 1.885), .070 * g, .062 * g)        # ombros
            for i in range(5):                                                               # costelas a mostra
                z = 1.50 + .062 * i
                c("UpperTorso", (s * .020 * g, -.082 * g - .004 * i, z - .02), (s * .150 * g, .00, z + .022), .011, .013)
        for i in range(9):                                                                   # espinha
            z = 1.18 + .09 * i
            c("UpperTorso", (0, .115 * g + .035 * math.sin(i * .4), z), (0, .150 * g + .04 * math.sin(i * .4), z - .03), .020, .008)
        c("UpperTorso", (0, .05, 1.86), (0, .00, 1.98), .068 * g ** .5, .050 * g ** .5)
        c("Head", (0, -.01, 1.96), (0, -.055, 2.10), .050 * g ** .5, .056 * g ** .5)
        hc = self.hc = V((0, -.085, 2.215))                                                   # centro da cabeca
        c("Head", hc + V((0, .055, .055)), hc + V((0, .02, .035)), .118, .122)
        c("Head", hc + V((0, -.01, -.01)), hc + V((0, -.035, -.135)), .098, .046)              # rosto afinando no queixo
        for s in (-1, 1):
            c("Head", hc + V((s * .070, -.055, -.035)), hc + V((s * .035, -.055, -.115)), .036, .026)
            c("Head", hc + V((s * .012, -.118, .068)), hc + V((s * .105, -.060, .088)), .016, .014)   # arcada sobre os olhos
        for s, L in ((1, "Left"), (-1, "Right")):
            a, m, h_ = J[L + "UpperArm"], J[L + "LowerArm"], J[L + "Hand"]
            c(L + "UpperArm", a, a.lerp(m, .45), .062 * g ** .8, .050 * g ** .8), c(L + "UpperArm", a.lerp(m, .45), m, .050 * g ** .8, .034 * g ** .6)
            c(L + "LowerArm", m, m.lerp(h_, .30), .038 * g ** .6, .048 * g ** .7), c(L + "LowerArm", m.lerp(h_, .30), h_, .048 * g ** .7, .027 * g ** .5)
            pal = h_ + V((0, -.004, -.10))
            c(L + "Hand", h_, pal, .030 * g ** .4, .040 * g ** .4)
            for i in range(4):                                                               # quatro dedos longos; palma virada para dentro
                y = (i - 1.5) * .042 * g ** .3
                q = [pal + V((0, y, -.01)), pal + V((-s * .010, y * 1.5, -.125)), pal + V((-s * .030, y * 1.85, -.225)), pal + V((-s * .052, y * 1.95, -.315))]
                c(L + "Hand", pal + V((0, y * .6, .05)), q[0], .020, .019)
                c(L + "Dedos1", q[0], q[1], .0185, .0145), c(L + "Dedos2", q[1], q[2], .0150, .0110), c(L + "Dedos2", q[2], q[3], .0110, .0025)
            self.dedos[L] = (pal + V((0, 0, -.01)), pal + V((-s * .010, 0, -.125)))
            pol = [h_ + V((-s * .004, -.025, -.045)), pal + V((-s * .030, -.085, -.050)), pal + V((-s * .050, -.105, -.130))]
            c(L + "Hand", pol[0], pol[1], .021, .015), c(L + "Hand", pol[1], pol[2], .014, .003)
            a, m, h_ = J[L + "UpperLeg"], J[L + "LowerLeg"], J[L + "Foot"]
            c(L + "UpperLeg", a, a.lerp(m, .4), .078 * g ** .8, .070 * g ** .8), c(L + "UpperLeg", a.lerp(m, .4), m, .070 * g ** .8, .042 * g ** .6)
            c(L + "LowerLeg", m, m.lerp(h_, .3), .044 * g ** .6, .056 * g ** .7), c(L + "LowerLeg", m.lerp(h_, .3), h_, .056 * g ** .7, .033 * g ** .5)
            for i in (-1, 0, 1):
                p = V((h_.x + i * .035, -.10, .032))
                c(L + "Foot", h_ + V((0, 0, -.03)), p, .036, .028), c(L + "Foot", p, p + V((i * .018, -.10, -.022)), .024, .006)
            c(L + "Foot", h_ + V((0, 0, -.02)), h_ + V((0, .06, -.062)), .034, .028)
        E = lambda *p: hc + V(p)
        for s in (-1, 1):
            if r["orelha"] == "lamina":
                q = [E(s * .075, .02, .115), E(s * .135, .10, .235), E(s * .150, .22, .330), E(s * .120, .36, .360)]
                w = (.036, .030, .018, .003)
            elif r["orelha"] == "chifre":
                q = [E(s * .085, -.02, .12), E(s * .19, .00, .19), E(s * .22, -.05, .30), E(s * .14, -.12, .37)]
                w = (.040, .034, .022, .004)
            elif r["orelha"] == "caida":
                q = [E(s * .085, .02, .11), E(s * .24, .06, .16), E(s * .34, .08, -.02), E(s * .33, .06, -.22)]
                w = (.040, .056, .060, .012)
            else:
                q = [E(s * .075, .02, .12), E(s * .20, .06, .28), E(s * .36, .04, .36), E(s * .42, -.02, .54)]
                w = (.034, .028, .022, .005)
                c("Head", q[1], q[1] + V((s * .03, -.10, .15)), .020, .004), c("Head", q[2], q[2] + V((s * .13, -.05, .03)), .018, .004), c("Head", q[2], q[2] + V((-s * .03, .02, .17)), .017, .004)
            for i in range(3):
                c("Head", q[i], q[i + 1], w[i], w[i + 1])
        rnd = random.Random(7)
        juba = []
        for i in range(420):                                                                  # juba rasgada: nuca, ombros e costas
            u = (i / 419) ** .9
            x = rnd.uniform(-1, 1) * (.055 + .21 * math.sin(math.pi * min(1, u * 1.2)) ** .8) * g ** .7
            p = V((x, .045 + .085 * g * math.sqrt(max(0, 1 - (abs(x) / (.30 * g)) ** 2)) + .02 * u, 2.25 - .66 * u))
            t = rnd.uniform(.13, .30) * (1.15 - .45 * u)
            juba.append(("Head" if p.z > 2.06 else "UpperTorso", p, p + V((x * .45 + rnd.uniform(-.05, .05), t * rnd.uniform(.22, .55), -t)), rnd.uniform(.009, .017), .0012))
        for i in range(70 if nome.startswith("SOMBRA") else 210):                              # tanga de pelo rasgado; os outros tem pelo tambem no peito e nas costas
            a = rnd.uniform(0, 2 * math.pi)
            alto = 0 if i < 70 else rnd.uniform(.08, .62)
            q = Vector((math.sin(a), math.cos(a), 0))
            r_ = (.105 + .05 * min(1, alto * 2)) * g ** .85
            p = V((q.x * r_ * 1.25, .03 + q.y * r_, 1.15 + alto + rnd.uniform(-.03, .04)))
            t = rnd.uniform(.16, .34) if i < 70 else rnd.uniform(.10, .20)
            juba.append(("LowerTorso" if i < 70 else "UpperTorso", p, p + q * t * rnd.uniform(.10, .28) + V((0, 0, -t)), rnd.uniform(.012, .022), .0015))
        self.col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(self.col)
        self._rig()
        pele = mat("pele", r["cor"], .66, 2.2)
        self.corpo = self._pele(cap, .0115, pele)
        self._pesar(self.corpo, cap)
        o = self._espinhos(juba, mat("liso", r["juba"], .75))
        self._pesar(o, juba, 1)
        self._olhos(pele)
        self._coleira()
        self.rig.scale = (self.e,) * 3
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        self._aplicar_escala()
        self.h = Humanoide(self.rig, [self.corpo])
        self.B = {b.name: (self.rig.matrix_world @ b.matrix_local).to_3x3().normalized() for b in self.rig.data.bones}

    def _aplicar_escala(self):
        """Escala nas medidas, nao no objeto: o roteiro usa a escala do objeto."""
        S = Matrix.Scale(self.e, 4)
        self.rig.scale = (1, 1, 1)
        self.rig.data.transform(S)
        for o in self.col.objects:
            if o.type == 'MESH':
                o.data.transform(S)

    # ---- montagem
    def _rig(self):
        arm = bpy.data.armatures.new(self.nome + "_Rig")
        self.rig = bpy.data.objects.new(self.nome + "_Rig", arm)
        self.col.objects.link(self.rig)
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode='EDIT')

        def osso(n, a, b, pai):
            q = arm.edit_bones.new(n)
            q.head, q.tail = a, b
            q.align_roll((0, -1, 0))
            if pai:
                q.parent = arm.edit_bones[pai]
        prox = {"UpperArm": "LowerArm", "LowerArm": "Hand", "UpperLeg": "LowerLeg", "LowerLeg": "Foot"}
        for o in OSSOS:
            f = next((o.replace(a, c) for a, c in prox.items() if a in o), None)
            osso(o, self.J[o], self.J[f] if f else self.J[o] + Vector((0, 0, .15 if "Torso" in o or o == "Head" else -.10)), _pai(o) if o != "LowerTorso" else None)
        for L, (a, b) in self.dedos.items():
            osso(L + "Dedos1", a, b, L + "Hand")
            osso(L + "Dedos2", b, b + Vector((0, 0, -.10)), L + "Dedos1")
        self.olho = {s: self.hc + Vector((s * .058, -.086, .024)) for s in (1, -1)}
        for s, l in ((1, "L"), (-1, "R")):
            for n in ("Olho", "PalpC", "PalpB"):
                osso(n + l, self.olho[s], self.olho[s] + Vector((0, 0, .05)), "Head")
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rig.rotation_mode = 'XYZ'

    def _novo(self, nome, bm, mats):
        me = bpy.data.meshes.new(f"{self.nome}_{nome}")
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        me.shade_smooth()
        o = bpy.data.objects.new(me.name, me)
        self.col.objects.link(o)
        o.parent = self.rig
        o.modifiers.new("Rig", 'ARMATURE').object = self.rig
        return o

    @staticmethod
    def _capsula(bm, a, b, ra, rb, seg=12):
        d = b - a
        M = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=ra, radius2=rb, depth=d.length, matrix=M)
        for p, r in ((a, ra), (b, rb)):
            if r > .006:
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))

    def _pele(self, cap, passo, m):
        bm = bmesh.new()
        for _, a, b, ra, rb in cap:
            self._capsula(bm, a, b, max(ra, .0075), max(rb, .0065))
        o = self._novo("Corpo", bm, [m])
        o.modifiers.clear()
        q = o.modifiers.new("r", 'REMESH')
        q.mode, q.voxel_size, q.use_smooth_shade = 'VOXEL', passo, True
        q = o.modifiers.new("s", 'SMOOTH')
        q.factor, q.iterations = .5, 5
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
        o.data = me
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v, n = v.reshape(-1, 3), np.empty(len(me.vertices) * 3, np.float32)
        me.vertex_normals.foreach_get("vector", n)
        s = lambda k, f: np.sin(v @ np.array(k) * f)
        fio = s((.4, .2, 1), 95) * s((1, .3, -.2), 70) * .0016 + s((.9, 1.1, .35), 31) * s((-.7, .5, 1), 23) * .0016       # musculo e tendao
        v += n.reshape(-1, 3) * fio[:, None]
        me.vertices.foreach_set("co", v.ravel())
        me.update()
        me.shade_smooth()
        o.modifiers.new("Rig", 'ARMATURE').object = self.rig
        return o

    def _espinhos(self, juba, m):
        bm = bmesh.new()
        for _, a, b, ra, rb in juba:
            d, aneis = b - a, []
            L = d.length
            x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 * L else Vector((0, 1, 0))).normalized()
            y = d.cross(x).normalized()
            for i in range(5):                                         # mecha unica, curva, que afina ate a ponta
                u = i / 4
                c = a + d * u + Vector((0, .10 * L * math.sin(math.pi * u), .16 * L * math.sin(math.pi * u)))
                r = ra * .72 * (1 - u) ** .7 * (1 + .5 * u) + rb * .4
                aneis.append([bm.verts.new(c + (x * math.cos(k * math.pi / 2) * 1.35 + y * math.sin(k * math.pi / 2) * .7) * r) for k in range(4)])
            for p, q in zip(aneis, aneis[1:]):
                for k in range(4):
                    bm.faces.new((p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]))
        return self._novo("Juba", bm, [m])

    def _pesar(self, o, cap, duro=0):
        """Peso pela capsula mais proxima, com passagem macia entre vizinhos."""
        me = o.data
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        os_ = sorted({c[0] for c in cap})
        d = np.full((len(v), len(os_)), 9.0)
        for n, a, b, ra, rb in cap:
            a, e = np.array(a), np.array(b - a)
            u = np.clip((v - a) @ e / (e @ e), 0, 1)
            k = np.linalg.norm(v - a - u[:, None] * e, axis=1) - (ra + (rb - ra) * u)
            i = os_.index(n)
            d[:, i] = np.minimum(d[:, i], k)
        w = np.exp(-(d - d.min(1, keepdims=True)) / (.004 if duro else .016))
        w[w < .05] = 0
        w /= w.sum(1, keepdims=True)
        for i, n in enumerate(os_):
            g = o.vertex_groups.new(name=n)
            for j in np.nonzero(w[:, i])[0]:
                g.add([int(j)], float(w[j, i]), 'REPLACE')

    def _rigida(self, o, osso):
        o.vertex_groups.new(name=osso).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')

    def _olhos(self, pele):
        R = .040
        luz, preto = mat("luz", self.r["olho"], forca=self.r["forca"]), mat("liso", "050507", .9)
        for s, l in ((1, "L"), (-1, "R")):
            c = self.olho[s]
            E = Matrix.Translation(c) @ Matrix.Diagonal((1.0, .80, 1.12, 1))
            for nome, r, m, meia in (("Olho", R, luz, 0), ("PalpC", R * 1.13, pele, 1), ("PalpB", R * 1.10, pele, -1)):
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=r)
                if meia:
                    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=meia > 0, clear_outer=meia < 0)
                bm.transform(E)
                self._rigida(self._novo(nome + l, bm, [m]), nome + l)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=R * 1.22)              # orbita escura em volta
            bm.transform(Matrix.Translation(c + Vector((0, .022, 0))) @ Matrix.Diagonal((1.08, .7, 1.18, 1)))
            self._rigida(self._novo("Orbita" + l, bm, [preto]), "Head")

    def _coleira(self):
        g = self.r["magro"] ** .5
        bm = bmesh.new()
        N, n = 40, 8
        c, R = Vector((0, .008, 1.965)), .076 * g + .012 * (g - 1) * 6
        an = [[bm.verts.new(c + Vector(((R + .010 * math.cos(b)) * math.cos(a), (R + .010 * math.cos(b)) * math.sin(a), .021 * math.sin(b) - .03 * math.sin(a) * -1 - .01))) for b in [2 * math.pi * j / n for j in range(n)]] for a in [2 * math.pi * i / N for i in range(N)]]
        for i in range(N):
            for j in range(n):
                bm.faces.new((an[i][j], an[(i + 1) % N][j], an[(i + 1) % N][(j + 1) % n], an[i][(j + 1) % n]))
        self._rigida(self._novo("Coleira", bm, [mat("tecido", self.r["coleira"], .7)]), "UpperTorso")
        bm = bmesh.new()
        p = c + Vector((0, -R - .016, -.075))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=.030, radius2=.030, depth=.007, matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=.007, radius2=.007, depth=.03, matrix=Matrix.Translation(p + Vector((0, 0, .036))))
        self._rigida(self._novo("Medalha", bm, [mat("metal", "D9B25A", .32)]), "UpperTorso")

    # ---- expressao e garras
    def _osso(self, f, nome, R):
        pb, B = self.h.rig.pose.bones[nome], self.B[nome]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (B.inverted() @ R @ B).to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=f)

    def cara(self, f, e, u, t):
        """humor: nome ou [[segundo, nome], ...]; garra: numero ou chaves em segundos (ou por mao: garraL, garraR)."""
        hs = e.get("humor", "sereno")
        hs = [[0, hs]] if isinstance(hs, str) else hs
        v = list(HUMOR[hs[0][1]])
        for a, q in hs[1:]:
            k = min(1, max(0, (t - a) / .12))
            v = [x + (y - x) * k * k * (3 - 2 * k) for x, y in zip(v, HUMOR[q])]
        p = (t + 1.3 + sum(map(ord, self.nome)) * .37) % 3.4                      # piscada lenta, de bicho
        if p < .26 and not e.get("vidrado"):
            v[0] = max(v[0], 1 - abs(p - .13) / .13)
        rx = lambda g: Matrix.Rotation(math.radians(g), 3, 'X')
        for s, l in ((1, "L"), (-1, "R")):
            y = Matrix.Rotation(math.radians(s * v[2]), 3, 'Y')
            self._osso(f, "PalpC" + l, y @ rx(-80 + 170 * v[0])), self._osso(f, "PalpB" + l, y @ rx(80 - 170 * v[1]))
        for s, L in ((1, "Left"), (-1, "Right")):
            g = kv(e.get("garra" + L[0], e.get("garra", .25)), t) + .05 * math.sin(t * 5 + s)
            for n, a in (("Dedos1", -14 + 78 * g), ("Dedos2", -8 + 84 * g)):
                self._osso(f, L + n, Matrix.Rotation(math.radians(s * a), 3, 'Y'))
