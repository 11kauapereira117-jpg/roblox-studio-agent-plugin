"""Sombra, desenho novo: ombros enormes, bracos longos com maos pesadas, pelo em mechas grossas e uma mandibula que some quando ela esta calma.

Mesma interface de guardiao.Guardiao (humor, garra, acao "cena") mais "boca": 0 fechada a 1 aberta, numero ou chaves em segundos."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import guardiao
from .encenar import kv
from .guardiao import Guardiao
from .pecas import mat

V = Vector
BASE = dict(alt=2.42, fera=1, cor="15141C", juba="0C0B12", juba2="24222F", olho="F4F8FF", forca=1.5, garra="CFC6B4", dente="EFE7D6", coleira="A3211C", cab=1.0, mao=1.0, ombro=1.0, olho_r=.040, tufos=230, tufo=1.0, contorno=0)
guardiao.RECEITAS.update({
    "SOMBRA_A": BASE | dict(magro=1.0),
    "SOMBRA_B": BASE | dict(alt=2.62, cab=1.32, mao=1.38, ombro=1.22, olho_r=.045, tufos=250, tufo=1.25, cor="131019", juba="0A0810", juba2="2B2140"),
    "SOMBRA_C": BASE | dict(alt=2.55, cab=1.30, mao=1.45, ombro=1.15, olho_r=.056, tufos=95, tufo=2.0, cor="1B1830", juba="1B1830", juba2="2C2750", garra="F2E9D2", contorno=.011),
})


class Fera(Guardiao):
    def __init__(self, nome):
        from .movimento import Humanoide
        self.nome, self.r = nome, guardiao.RECEITAS[nome.split("#")[0]]
        r, m_, k, o_ = self.r, self.r["mao"], self.r["cab"], self.r["ombro"]
        self.e, self.k = r["alt"] / 2.42, k
        lar = .33 * o_
        J = dict(LowerTorso=V((0, .06, 1.06)), UpperTorso=V((0, .06, 1.16)), Head=V((0, -.07, 1.86)))
        for s, L in ((1, "Left"), (-1, "Right")):
            J |= {L + "UpperArm": V((s * lar, .03, 1.80)), L + "LowerArm": V((s * (lar + .13), .08, 1.22)), L + "Hand": V((s * (lar + .16), .0, .66)),
                  L + "UpperLeg": V((s * .12, .04, 1.03)), L + "LowerLeg": V((s * .17, -.03, .56)), L + "Foot": V((s * .17, .06, .10))}
        self.J, self.dedos, cap, garras, tufos = J, {}, [], [], []
        c = lambda o, p, q, ra, rb: cap.append((o, V(p), V(q), ra, rb))
        c("LowerTorso", (-.07, .06, 1.05), (.07, .06, 1.05), .11, .11)
        c("UpperTorso", (0, .06, 1.12), (0, .06, 1.40), .095, .14)
        c("UpperTorso", (0, .05, 1.44), (0, .05, 1.70), .18, .22 * o_ ** .5)
        for s in (-1, 1):
            c("UpperTorso", (s * .09, -.02, 1.50), (s * .15 * o_, .0, 1.72), .12, .14)
            c("UpperTorso", (s * .08, .08, 1.80), (s * lar, .03, 1.80), .15, .125)
        c("UpperTorso", (0, .10, 1.82), (0, -.06, 1.92), .15, .10)
        hc = self.hc = V((0, -.17, 1.98)) + V((0, -.05, .06)) * (k - 1) * 2
        h = lambda x, y, z: hc + V((x, y, z)) * k
        c("Head", (0, .02, 1.88), h(0, .06, 0), .10, .12 * k)
        c("Head", h(0, .06, .06), h(0, -.03, .055), .135 * k, .130 * k)
        c("Head", h(0, -.06, -.005), h(0, -.155, -.022), .095 * k, .062 * k)                   # focinho curto e largo
        for s in (-1, 1):
            c("Head", h(s * .075, -.02, .0), h(s * .045, -.135, -.022), .070 * k, .048 * k)
            c("Head", h(s * .016, -.150, .080), h(s * .125, -.075, .125), .026 * k, .022 * k)    # arcada pesada
        q = []                                                                                 # mandibula, em separado
        for s in (-1, 1):
            q.append(("Queixo", h(s * .105, .035, -.050), h(s * .092, -.07, -.105), .040 * k, .036 * k))
            q.append(("Queixo", h(s * .092, -.07, -.105), h(s * .035, -.165, -.108), .036 * k, .034 * k))
        q.append(("Queixo", h(-.035, -.165, -.108), h(.035, -.165, -.108), .036 * k, .036 * k))
        q.append(("Queixo", h(0, -.02, -.105), h(0, -.13, -.118), .055 * k, .045 * k))
        for s, L in ((1, "Left"), (-1, "Right")):
            a, m, p = J[L + "UpperArm"], J[L + "LowerArm"], J[L + "Hand"]
            c(L + "UpperArm", a, a.lerp(m, .45), .105, .085), c(L + "UpperArm", a.lerp(m, .45), m, .085, .058)
            c(L + "LowerArm", m, m.lerp(p, .35), .062, .088), c(L + "LowerArm", m.lerp(p, .35), p, .088 * m_ ** .5, .050 * m_ ** .6)
            pal = p + V((0, -.004, -.12)) * m_
            c(L + "Hand", p, pal, .052 * m_, .066 * m_)
            for i in range(4):
                y = (i - 1.5) * .058
                t = [pal + V((0, y, -.02)) * m_, pal + V((-s * .012, y * 1.45, -.150)) * m_, pal + V((-s * .045, y * 1.75, -.255)) * m_]
                c(L + "Hand", pal + V((0, y * .7, .05)) * m_, t[0], .034 * m_, .034 * m_)
                c(L + "Dedos1", t[0], t[1], .032 * m_, .027 * m_), c(L + "Dedos2", t[1], t[2], .027 * m_, .022 * m_)
                garras.append((L + "Dedos2", t[2] + V((0, 0, .012)), t[2] + V((-s * .055, y * .15, -.125)) * m_, .0215 * m_, .001))
            self.dedos[L] = (pal + V((0, 0, -.02)) * m_, pal + V((-s * .012, 0, -.150)) * m_)
            d = [p + V((-s * .01, -.03, -.05)) * m_, pal + V((-s * .035, -.115, -.05)) * m_, pal + V((-s * .055, -.135, -.12)) * m_]
            c(L + "Hand", d[0], d[1], .036 * m_, .028 * m_), c(L + "Hand", d[1], d[2], .027 * m_, .021 * m_)
            garras.append((L + "Hand", d[2] + V((0, 0, .01)), d[2] + V((-s * .02, .0, -.095)) * m_, .020 * m_, .001))
            a, m, p = J[L + "UpperLeg"], J[L + "LowerLeg"], J[L + "Foot"]
            c(L + "UpperLeg", a, a.lerp(m, .4), .115, .105), c(L + "UpperLeg", a.lerp(m, .4), m, .105, .062)
            c(L + "LowerLeg", m, m.lerp(p, .3), .064, .070), c(L + "LowerLeg", m.lerp(p, .3), p, .070, .044)
            c(L + "Foot", p + V((0, 0, -.03)), p + V((0, .06, -.052)), .045, .040)
            for i in (-1, 0, 1):
                t = V((p.x + i * .055, -.13, .040))
                c(L + "Foot", p + V((0, 0, -.03)), t, .046, .038)
                garras.append((L + "Foot", t + V((0, .0, -.004)), t + V((i * .02, -.115, -.030)), .024, .002))
        for s in (-1, 1):                                                                      # orelhas em lamina; a direita e rasgada
            t = [h(s * .085, .04, .13), h(s * .155, .10, .25), h(s * .185, .20, .36), h(s * .165, .32, .44)][:4 if s > 0 else 3]
            w = [.050 * k, .042 * k, .026 * k, .003]
            for i in range(len(t) - 1):
                c("Head", t[i], t[i + 1], w[i], w[i + 1] if s > 0 or i < 1 else .008)
        # ---- pelo: mechas grossas que descem como chama
        rnd = random.Random(11)
        N, T = r["tufos"], r["tufo"]
        fio = lambda o, p, d, w: tufos.append((o, V(p), V(p) + V(d) * 1.35, w * .74 * T ** .8, .0012))
        for i in range(N):
            u, a = i / N, rnd.uniform(-1, 1)
            z = 1.98 - .95 * u ** .9
            lx = (.10 + (lar - .02) * math.sin(math.pi * min(1, .12 + u * .95)) ** .7) * a
            y = .10 + .15 * math.sqrt(max(0, 1 - a * a)) * (1 - .3 * u)
            t = rnd.uniform(.20, .38) * T ** .6 * (1 - .25 * u)
            fio("UpperTorso", (lx, y, z), (lx * .5 + rnd.uniform(-.05, .05), t * rnd.uniform(.35, .7), -t * rnd.uniform(.6, 1)), rnd.uniform(.026, .042))
        for i in range(int(N * .30)):                                                           # gola de pelo na frente e no peito
            a = rnd.uniform(-1, 1)
            t = rnd.uniform(.14, .24) * T ** .5
            fio("UpperTorso", (a * .24 * o_, -.09 - .06 * (1 - a * a), rnd.uniform(1.52, 1.84)), (a * .10, -t * .28, -t), rnd.uniform(.024, .036))
        for i in range(int(N * .16)):                                                           # nuca e topete
            u, a = rnd.random(), rnd.uniform(-1, 1)
            t = rnd.uniform(.16, .28) * k * T ** .4
            p = h(a * .10, .02 + .14 * u, .185 - .12 * u - .05 * abs(a))
            fio("Head", p, (a * .10, t, t * (.45 - .8 * u)), rnd.uniform(.022, .034) * k)
        for s, L in ((1, "Left"), (-1, "Right")):
            for o, f, n, r0, tt in (("UpperArm", "LowerArm", .22, .085, .20), ("LowerArm", "Hand", .20, .075, .20), ("UpperLeg", "LowerLeg", .13, .09, .17)):
                p, q_ = J[L + o], J[L + f]
                for i in range(int(N * n)):
                    u, a = rnd.random(), rnd.uniform(0, 2 * math.pi)
                    e = V((math.cos(a), math.sin(a), 0))
                    if o == "LowerArm" and e.y < -.2:
                        continue
                    t = tt * rnd.uniform(.7, 1.2) * T ** .5
                    fio(L + o, p.lerp(q_, u) + e * r0 * (1 - .35 * u), e * t * .45 + V((0, 0, -t)), rnd.uniform(.020, .032))
        for i in range(int(N * .28)):
            a = rnd.uniform(0, 2 * math.pi)
            e, t = V((math.cos(a), math.sin(a), 0)), rnd.uniform(.20, .36) * T ** .4
            fio("LowerTorso", V((0, .05, rnd.uniform(1.0, 1.12))) + e * .13, e * t * .3 + V((0, 0, -t)), rnd.uniform(.028, .042))
        # ---- montagem
        self.col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(self.col)
        self._rig()
        pele = mat("pele", r["cor"], .60, 2.2)
        self.corpo = self._pele(cap, .0135, pele)
        self._pesar(self.corpo, cap)
        o = self._pele(q, .0105, pele)
        o.name = nome + "_Mandibula"
        self._rigida(o, "Queixo")
        corte = int(len(tufos) * .8)
        rnd.shuffle(tufos)
        for parte, cor in ((tufos[:corte], r["juba"]), (tufos[corte:], r["juba2"])):
            self._pesar(self._mechas(parte, mat("liso", cor, .58)), parte, 1)
        self._pesar(self._pontas("Garras", garras, mat("liso", r["garra"], .35)), garras, 1)
        self._boca(h, k)
        self._olhos(pele)
        self._coleira()
        if r["contorno"]:
            from .estilizado import contornar
            for o in self.col.objects:
                if o.type == 'MESH' and not any(x in o.name for x in ("Olho", "Palp", "Orbita", "Dentes", "Garganta")):
                    contornar(o, r["contorno"] * (.5 if "Garras" in o.name else 1))
        bpy.context.view_layer.update()
        self._aplicar_escala()
        self.h = Humanoide(self.rig, [self.corpo])
        self.B = {b.name: (self.rig.matrix_world @ b.matrix_local).to_3x3().normalized() for b in self.rig.data.bones}

    def _rig(self):
        super()._rig()
        bpy.ops.object.mode_set(mode='EDIT')
        eb = self.rig.data.edit_bones
        q = eb.new("Queixo")
        q.head = self.hc + V((0, .045, -.045)) * self.k
        q.tail = q.head + V((0, 0, .05))
        q.align_roll((0, -1, 0))
        q.parent = eb["Head"]
        self.olho = {s: self.hc + V((s * .075, -.128, .062)) * self.k for s in (1, -1)}
        for n, p in (("PresasC", eb["Head"]), ("PresasB", q)):            # os dentes recolhem quando ela esta calma
            z = eb.new(n)
            z.head, z.tail = q.head, q.tail
            z.align_roll((0, -1, 0))
            z.parent = p
        for s, l in ((1, "L"), (-1, "R")):
            for n in ("Olho", "PalpC", "PalpB"):
                eb[n + l].head = self.olho[s]
                eb[n + l].tail = self.olho[s] + V((0, 0, .05))
        bpy.ops.object.mode_set(mode='OBJECT')

    def _mechas(self, tufos, m):
        """Mecha gorda e chata, como lingua de fogo: engorda no meio, curva e termina em ponta."""
        bm = bmesh.new()
        for _, a, b, ra, rb in tufos:
            d = b - a
            L = d.length
            x = d.cross(V((0, 0, 1)) if abs(d.z) < .92 * L else V((0, 1, 0))).normalized()
            y = d.cross(x).normalized()
            fora = -y if y.z < 0 else y
            an = []
            for i in range(7):
                u = i / 6
                c = a + d * u + fora * (.20 * L * math.sin(math.pi * u) - .06 * L * u * u)
                w = ra * (.7 + 1.0 * math.sin(math.pi * min(1, u * .8 + .12))) * (1 - u) ** .62 + rb
                an.append([bm.verts.new(c + (x * math.cos(j * math.pi / 3) * 1.25 + y * math.sin(j * math.pi / 3) * .60) * w) for j in range(6)])
            for p, q in zip(an, an[1:]):
                for j in range(6):
                    bm.faces.new((p[j], p[(j + 1) % 6], q[(j + 1) % 6], q[j]))
            bm.faces.new(an[0]), bm.faces.new(an[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._novo("Pelo", bm, [m])

    def _pontas(self, nome, cs, m):
        bm = bmesh.new()
        for _, a, b, ra, rb in cs:
            d = b - a
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=ra, radius2=rb, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
        return self._novo(nome, bm, [m])

    def _boca(self, h, k):
        """Dentes tortos em arco, presos no cranio e na mandibula; no fundo, a mesma luz fria dos olhos."""
        rnd = random.Random(3)
        cima, baixo = [], []
        for i in range(15):
            a = math.radians(-78 + 156 * i / 14)
            x, y = .098 * math.sin(a), -.075 - .108 * math.cos(a)
            t = rnd.uniform(.034, .056) * (1.35 if i in (4, 10) else 1)
            cima.append(("Head", h(x, y, -.040), h(x * .96, y + .004, -.048 - t), .0125 * k, .0008))
            if i < 14:
                a += math.radians(5.5)
                x, y = .088 * math.sin(a), -.068 - .100 * math.cos(a)
                t = rnd.uniform(.028, .050) * (1.4 if i in (3, 10) else 1)
                baixo.append(("Queixo", h(x, y, -.092), h(x * 1.02, y, -.076 + t), .0125 * k, .0008))
        m = mat("liso", self.r["dente"], .3)
        self._rigida(self._pontas("DentesC", cima, m), "PresasC")
        self._rigida(self._pontas("DentesB", baixo, m), "PresasB")
        for osso, z, r_ in (("Head", -.052, (.074, .092, .022)), ("Queixo", -.088, (.074, .092, .020))):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
            bm.transform(Matrix.Translation(h(0, -.065, z)) @ Matrix.Diagonal((*(x * k for x in r_), 1)))
            self._rigida(self._novo("Garganta", bm, [mat("luz", "7C1A22" if osso == "Queixo" else "3A0D14", forca=.5)]), osso)

    def _olhos(self, pele):
        R, luz = self.r["olho_r"] * self.k ** .5, mat("luz", self.r["olho"], forca=self.r["forca"])
        for s, l in ((1, "L"), (-1, "R")):
            c = self.olho[s]
            E = Matrix.Translation(c + V((-s * .004, .016, 0)))
            for nome, r, m, meia in (("Olho", R, luz, 0), ("PalpC", R * 1.14, pele, 1), ("PalpB", R * 1.10, pele, -1)):
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=r)
                if meia:
                    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=meia > 0, clear_outer=meia < 0)
                bm.transform(E)
                self._rigida(self._novo(nome + l, bm, [m]), nome + l)

    def _coleira(self):
        bm = bmesh.new()
        N, n, c = 48, 10, V((0, -.045, 1.87))
        R = .155 + .02 * (self.r["ombro"] - 1)
        incl = Matrix.Rotation(math.radians(32), 3, 'X')
        an = [[bm.verts.new(c + incl @ V(((R + .013 * math.cos(b)) * math.cos(a), (R + .013 * math.cos(b)) * math.sin(a), .030 * math.sin(b)))) for b in [2 * math.pi * j / n for j in range(n)]] for a in [2 * math.pi * i / N for i in range(N)]]
        for i in range(N):
            for j in range(n):
                bm.faces.new((an[i][j], an[(i + 1) % N][j], an[(i + 1) % N][(j + 1) % n], an[i][(j + 1) % n]))
        self._rigida(self._novo("Coleira", bm, [mat("tecido", self.r["coleira"], .7)]), "UpperTorso")
        bm = bmesh.new()
        p = c + incl @ V((0, -R - .012, -.02)) + V((0, -.012, -.050))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=.040, radius2=.040, depth=.010, matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        self._rigida(self._novo("Medalha", bm, [mat("metal", "E0B24F", .32)]), "UpperTorso")

    def cara(self, f, e, u, t):
        super().cara(f, e, u, t)
        hs = e.get("humor", "sereno")
        hs = [[0, hs]] if isinstance(hs, str) else hs
        v, b0 = list(guardiao.HUMOR[hs[0][1]]), .85 * (hs[0][1] == "feroz")
        for a, q in hs[1:]:
            k = min(1, max(0, (t - a) / .10))
            v, b0 = [x + (y - x) * k for x, y in zip(v, guardiao.HUMOR[q])], b0 + (.85 * (q == "feroz") - b0) * k
        p = (t + 1.3 + sum(map(ord, self.nome)) * .37) % 3.4
        if p < .26 and not e.get("vidrado"):
            v[0] = max(v[0], 1 - abs(p - .13) / .13)
        rx = lambda g: Matrix.Rotation(math.radians(g), 3, 'X')
        for s, l in ((1, "L"), (-1, "R")):                              # aqui a inclinacao positiva desce para o focinho: brava
            y = Matrix.Rotation(math.radians(-s * v[2] * 1.15), 3, 'Y')
            self._osso(f, "PalpC" + l, y @ rx(-80 + 170 * v[0])), self._osso(f, "PalpB" + l, y @ rx(80 - 170 * v[1]))
        b = kv(e.get("boca", b0), t)
        self._osso(f, "Queixo", rx(46 * b))
        z = (1 - min(1, b * 4)) * .075 * self.k * self.e
        for n, s in (("PresasC", 1), ("PresasB", -1)):
            pb = self.h.rig.pose.bones[n]
            pb.location = self.B[n].inverted() @ V((0, 0, s * z))
            pb.keyframe_insert("location", frame=f)


guardiao.CLASSES["fera"] = Fera
