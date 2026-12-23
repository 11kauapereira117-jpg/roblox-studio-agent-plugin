"""Personagens no padrao da direcao artistica: corpo em blocos chanfrados (malha propria), roupa em pecas 3D,
cabelo esculpido e rosto desenhado por expressao. Usa o mesmo esqueleto do motor, entao serve para movimento.py."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import malha
from . import personalizar as P0
from .malha import Malha, catmull, smooth
from .pecas import mat

# meia largura x, meia profundidade y, z inicial, z final
CAB = (.262, .235, 1.205, 1.665)
TOR = (.285, .160, .60, 1.215)
BRA = dict(x=.418, w=.122, d=.140, z0=.595, z1=1.205)
PER = dict(x=.1435, w=.1405, d=.152, z0=.0, z1=.625)


def _anel(c, a, b, r, n=5):
    """Retangulo arredondado no plano XY, sentido anti-horario."""
    r = min(r, a, b)
    out = []
    for qx, qy, g in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            t = math.radians(g + 90 * i / n)
            out.append(Vector((c[0] + qx * (a - r) + r * math.cos(t), c[1] + qy * (b - r) + r * math.sin(t), c[2])))
    return out


def bloco(m, x, y, a, b, z0, z1, peso, r=.035, q=.022, idx=0, passo=.025, forma=None):
    """Bloco vertical chanfrado com aneis suficientes para dobrar. forma(t)->(ka, kb) modela a silhueta."""
    peso = peso if callable(peso) else (lambda z, w=peso: w)
    if malha.LEVE:                                                    # dois aneis por canto e tres pontos por quina
        n = max(1, round((z1 - z0 - 2 * q) / max(passo, .05)))
        seq = [(z0, q), (z0 + q * .3, q * .3), (z0 + q, 0), *((z0 + q + (z1 - z0 - 2 * q) * i / n, 0) for i in range(1, n)), (z1 - q, 0), (z1 - q * .3, q * .3), (z1, q)]
        ant = None
        for z, s in seq:
            ka, kb = forma((z - z0) / (z1 - z0)) if forma else (1, 1)
            ids = [m.add(p, peso(z)) for p in _anel((x, y, z), a * ka - s, b * kb - s, max(.004, r - s * .5), 2)]
            for i in range(len(ids)) if ant else ():
                m.face((ant[i], ant[(i + 1) % 12], ids[(i + 1) % 12], ids[i]), idx)
            if ant is None:
                m.face(tuple(reversed(ids)), idx)
            ant = ids
        m.face(tuple(ant), idx)
        return
    zs, ins = [], []
    for i in range(4):
        t = math.radians(90 * i / 3)
        zs.append(z0 + q * (1 - math.sin(t)))
        ins.append(q * (1 - math.cos(t)))
    n = max(1, int((z1 - z0 - 2 * q) / passo))
    for i in range(1, n):
        zs.append(z0 + q + (z1 - z0 - 2 * q) * i / n)
        ins.append(0)
    zs += [z1 - (z - z0) for z in reversed(zs[:4])]
    ins += list(reversed(ins[:4]))
    # zs[:4] sai do canto (inset 0) para a tampa: ordena para subir da tampa ate o corpo
    base = sorted(zip(zs[:4], ins[:4]))
    corpo = list(zip(zs[4:-4], ins[4:-4]))
    ant = None
    base = [(z0 + q * (1 - math.cos(math.radians(30 * i))), q * (1 - math.sin(math.radians(30 * i)))) for i in range(4)]
    seq = base + corpo + [(z1 - (z - z0), s) for z, s in reversed(base)]
    for k, (z, s) in enumerate(seq):
        ka, kb = forma((z - z0) / (z1 - z0)) if forma else (1, 1)
        ids = [m.add(p, peso(z)) for p in _anel((x, y, z), a * ka - s, b * kb - s, max(.004, r - s * .5))]
        N = len(ids)
        if ant:
            for i in range(N):
                m.face((ant[i], ant[(i + 1) % N], ids[(i + 1) % N], ids[i]), idx)
        else:
            m.face(tuple(reversed(ids)), idx)
        ant = ids
    m.face(tuple(ant), idx)


def casca(m, a, b, z0, z1, abre, peso, r=.05, idx=0, linhas=22):
    linhas = min(linhas, 7) if malha.LEVE else linhas
    """Peca aberta na frente (jaqueta, casaco). abre(t) = meia abertura em x para t de 0 (barra) a 1 (gola)."""
    ant = None
    for j in range(linhas + 1):
        t = j / linhas
        z = z0 + (z1 - z0) * t
        topo = max(0, (t - .93) / .07)
        aa, bb = a - .02 * topo ** 2, b - .02 * topo ** 2
        o = abre(t)
        pts = [Vector((o + (aa - r - o) * i / 8, -bb, z)) for i in range(8)]
        anel = _anel((0, 0, z), aa, bb, r, 6)
        dir_, tras = anel[21:28], anel[:14]                        # canto frente-direita, depois costas ate frente-esquerda
        pts += dir_ + tras + anel[14:21]
        pts += [Vector((-(o + (aa - r - o) * (7 - i) / 8), -bb, z)) for i in range(8)]
        ids = [m.add(p, peso) for p in pts]
        if ant:
            for i in range(len(ids) - 1):
                m.face((ant[i], ant[i + 1], ids[i + 1], ids[i]), idx)
        ant = ids


def _bvh(m):
    return BVHTree.FromPolygons(m.v, [list(f) for f in m.f])


def _peso_braco(l):
    cot, pul = BRA["z0"] + .315, BRA["z0"] + .10

    def f(z):
        u, h = smooth(cot - .05, cot + .05, z), 1 - smooth(pul - .015, pul + .015, z)
        return {l + "UpperArm": u, l + "LowerArm": (1 - u) * (1 - h), l + "Hand": (1 - u) * h}
    return f


def _peso_perna(l):
    j, t = .335, .105

    def f(z):
        u, h = smooth(j - .05, j + .05, z), 1 - smooth(t - .012, t + .012, z)
        return {l + "UpperLeg": u, l + "LowerLeg": (1 - u) * (1 - h), l + "Foot": (1 - u) * h}
    return f


class _Parte:
    def __init__(self, a, b):
        self.a, self.b = Vector(a), Vector(b)
        self.c = (self.a + self.b) / 2


def _partes():
    P = {"LowerTorso": _Parte((-TOR[0], -TOR[1], TOR[2]), (TOR[0], TOR[1], .74)),
         "UpperTorso": _Parte((-TOR[0], -TOR[1], .74), (TOR[0], TOR[1], TOR[3])),
         "Head": _Parte((-CAB[0], -CAB[1], CAB[2]), (CAB[0], CAB[1], CAB[3]))}
    for l, s in P0.LADOS:
        for n, z0, z1 in (("UpperArm", .91, 1.205), ("LowerArm", .695, .91), ("Hand", .595, .695)):
            P[l + n] = _Parte((s * BRA["x"] - BRA["w"], -BRA["d"], z0), (s * BRA["x"] + BRA["w"], BRA["d"], z1))
        for n, z0, z1 in (("UpperLeg", .335, .625), ("LowerLeg", .105, .335), ("Foot", 0, .105)):
            P[l + n] = _Parte((s * PER["x"] - PER["w"], -PER["d"], z0), (s * PER["x"] + PER["w"], PER["d"], z1))
    return P


class Personagem:
    def __init__(self, cfg):
        self.cfg, self.nome = cfg, cfg["nome"]
        self.col = bpy.data.collections.new(self.nome)
        bpy.context.scene.collection.children.link(self.col)
        self.rig = P0.esqueleto(self.col, self.nome, _partes())
        self.B = {b.name: b.matrix_local.to_3x3() for b in self.rig.data.bones}
        self.pele = mat("pele", cfg["pele"], .48)
        self._cabeca()
        self._corpo()
        getattr(self, "_roupa_" + cfg["roupa"])()
        self._cabelo()
        self.rostos = {}

    def _ob(self, m, nome, mats, ang=42):
        o = m.objeto(f"{self.nome}_{nome}", mats, self.col, self.rig)
        o.data.set_sharp_from_angle(angle=math.radians(ang))
        return o

    # ---- Corpo base
    def _cabeca(self):
        a, b, z0, z1 = CAB
        m = Malha()
        H = {"Head": 1.0}
        bloco(m, 0, 0, a, b, z0, z1, H, r=.115, q=.060, passo=.02,
              forma=lambda t: (1 + .015 * math.sin(math.pi * t), 1 + .015 * math.sin(math.pi * t)))
        P0._cab.update(c=Vector((0, 0, (z0 + z1) / 2)), r=Vector((a, b, (z1 - z0) / 2)), bvh=_bvh(m))
        self.cabeca = dict(P0._cab)
        bloco(m, 0, 0, .12, .11, z0 - .05, z0 + .03, {"UpperTorso": .5, "Head": .5}, r=.08, q=.01)
        self._ob(m, "Cabeca", [self.pele], 60)

    def _corpo(self):
        c = self.cfg
        m = Malha()

        def pt(z):
            u = smooth(.70, .78, z)
            return {"UpperTorso": u, "LowerTorso": 1 - u}
        bloco(m, 0, 0, TOR[0], TOR[1], TOR[2] + .02, TOR[3], pt, r=.045, q=.03, idx=0)
        self._ob(m, "Camisa", [mat("malha", c["camisa"], .8)])
        m = Malha()
        for l, s in P0.LADOS:
            x, w, d = s * BRA["x"], BRA["w"], BRA["d"]
            bloco(m, x, 0, w - .008, d - .010, BRA["z0"], BRA["z0"] + .16, _peso_braco(l), r=.045, q=.032)
            # polegar discreto: le a mao sem perder o bloco
            bloco(m, x - s * .035, -d + .002, .036, .020, BRA["z0"] + .035, BRA["z0"] + .110, {l + "Hand": 1.0}, r=.016, q=.014)
        self._ob(m, "Maos", [self.pele])
        m = Malha()
        for l, s in P0.LADOS:
            bloco(m, s * BRA["x"], 0, BRA["w"], BRA["d"], BRA["z0"] + .11, BRA["z1"], _peso_braco(l), r=.04, q=.034)
        self._ob(m, "Mangas", [self.pele if c.get("curta") else mat(c.get("tec_manga", "tecido"), c["manga"], .8)])
        m = Malha()
        for l, s in P0.LADOS:
            x, w, d = s * PER["x"], PER["w"], PER["d"]
            bloco(m, x, 0, w, d, .085, PER["z1"] + .03, _peso_perna(l), r=.035, q=.02)
        bloco(m, 0, 0, TOR[0] + .004, TOR[1] + .004, TOR[2] - .005, .735, {"LowerTorso": 1.0}, r=.045, q=.02)
        self._ob(m, "Calca", [mat("jeans", c["calca"], .85)])
        m = Malha()                                                   # tenis: sola, corpo, biqueira, cadarco
        for l, s in P0.LADOS:
            x, w = s * PER["x"], PER["w"]
            F = {l + "Foot": 1.0}
            bloco(m, x, -.012, w + .004, .182, 0, .040, F, r=.05, q=.010, idx=1, passo=.01)
            bloco(m, x, -.010, w - .003, .172, .034, .128, F, r=.05, q=.026, idx=0, passo=.02)
            bloco(m, x, -.152, w - .012, .034, .036, .086, F, r=.03, q=.018, idx=1, passo=.02)
            for i in range(3):
                bloco(m, x, -.150 + .026 * i, .058, .007, .090 + .013 * i, .104 + .013 * i, F, r=.005, q=.004, idx=1, passo=.01)
            for q in (-1, 1):
                bloco(m, x + q * (w - .004), .03, .006, .060, .058, .080, F, r=.005, q=.004, idx=2, passo=.01)
        self._ob(m, "Tenis", [mat("tecido", c["tenis"], .6), mat("liso", "F2EADB", .5), mat("liso", c["detalhe"], .5)])

    def _barra(self, m, idx, cor_i=0, jeans=True):
        for l, s in P0.LADOS:
            bloco(m, s * PER["x"], 0, PER["w"] + .006, PER["d"] + .007, .108, .158, _peso_perna(l), r=.035, q=.010, idx=idx, passo=.012)

    def _punhos(self, m, idx, z=.115, h=.052, f=.006):
        for l, s in P0.LADOS:
            z0 = BRA["z0"] + z
            bloco(m, s * BRA["x"], 0, BRA["w"] + f, BRA["d"] + f, z0, z0 + h, _peso_braco(l), r=.04, q=.012, idx=idx, passo=.012)

    # ---- Roupas
    def _roupa_jaqueta(self):
        c, U = self.cfg, {"UpperTorso": 1.0}
        jaq = mat("tecido", c["manga"], .72)
        rib, creme, zp = mat("canelado", c["detalhe"], .8), mat("tecido", "EFE2C8", .8), mat("metal", "D9C28C", .3)

        def abre(t):
            return .070 + .055 * t ** 2 + .035 * smooth(.75, 1, t)
        a, b = TOR[0] + .016, TOR[1] + .020
        m = Malha()
        casca(m, a, b, .745, TOR[3] + .012, abre, U)
        o = self._ob(m, "Jaqueta", [jaq])
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness, s.offset, s.use_rim = .022, 0, True
        m = Malha()
        casca(m, a + .006, b + .006, .695, .765, lambda t: .068, {"UpperTorso": .5, "LowerTorso": .5}, linhas=4)
        o = self._ob(m, "Barra", [rib])
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness, s.offset = .024, 0
        m = Malha()
        for q in (-1, 1):                                          # ziper, lapela, bolsos
            m.caminho([(q * abre(t), -b - .012, .70 + (TOR[3] - .69) * t) for t in (0, .33, .66, 1)], [(0, .007), (1, .007)], U, 0, 8, 26)
            x0 = abre(1)
            pts = [(q * (x0 - .008), -b - .014, 1.195), (q * (x0 + .062), -b - .024, 1.192), (q * (x0 + .066), -b - .026, 1.125),
                   (q * (abre(.75) + .012), -b - .020, 1.050)]
            fr = [m.add(p, U) for p in pts]
            tr = [m.add(Vector(p) + Vector((0, .022, 0)), U) for p in pts]
            m.face(fr, 1)
            for i in range(4):
                j = (i + 1) % 4
                m.face((fr[i], fr[j], tr[j], tr[i]), 1)
            m.caminho([(q * .165, -b - .010, .80), (q * .215, -b - .010, .885)], [(0, .008), (1, .008)], U, 2, 8, 6)
        # gola em anel atras do pescoco
        m.caminho([(-.150, -b + .02, 1.205), (-.31, .10, 1.245), (-.12, .30, 1.27), (.12, .30, 1.27), (.31, .10, 1.245), (.150, -b + .02, 1.205)],
                  [(0, .020), (.5, .040), (1, .020)], U, 1, 12, 40, up=(0, 0, 1))
        bloco(m, -.185, -b - .012, .040, .007, 1.030, 1.105, U, r=.012, q=.004, idx=2)      # emblema bordado
        self._ob(m, "Detalhes", [zp, rib, creme])
        m = Malha()
        self._punhos(m, 0)
        for l, s in P0.LADOS:
            for z, i in ((1.040, 1), (1.005, 2)):
                bloco(m, s * BRA["x"], 0, BRA["w"] + .004, BRA["d"] + .004, z, z + .026, _peso_braco(l), r=.04, q=.006, idx=i, passo=.01)
        self._barra(m, 3)
        for q in (-1, 1):                                          # passantes e bolsos da calca
            bloco(m, q * .15, -TOR[1] - .008, .010, .006, .675, .735, {"LowerTorso": 1.0}, r=.004, q=.003, idx=3, passo=.02)
        self._ob(m, "Faixas", [rib, mat("tecido", c["detalhe"], .7), creme, mat("jeans", c["calca_clara"], .85)])
        if c.get("mochila"):
            self._mochila()

    def _mochila(self):
        U, m = {"UpperTorso": 1.0}, Malha()
        y = TOR[1] + .14
        bloco(m, 0, y, .215, .105, .72, 1.20, U, r=.07, q=.06, idx=0)
        bloco(m, 0, y + .10, .165, .045, .76, .95, U, r=.04, q=.035, idx=0)
        bloco(m, 0, y + .012, .222, .108, 1.03, 1.055, U, r=.07, q=.008, idx=1, passo=.01)
        m.caminho([(-.06, y, 1.19), (-.05, y, 1.28), (.05, y, 1.28), (.06, y, 1.19)], [(0, .012), (1, .012)], U, 1, 8, 14)
        for q in (-1, 1):
            x = q * .205
            m.caminho([(x, TOR[1] + .03, 1.17), (x, .10, 1.31), (x, -.16, 1.31), (x, -TOR[1] - .062, 1.14), (x, -TOR[1] - .058, 1.0),
                       (x, -TOR[1] - .046, .84)], [(0, .032), (1, .032)], U, 1, 12, 36, achatar=.38, up=(0, 1, 0))
            bloco(m, x, -TOR[1] - .060, .040, .013, .955, .995, U, r=.008, q=.005, idx=2, passo=.02)
        self._ob(m, "Mochila", [mat("tecido", self.cfg["mochila"], .75), mat("tecido", "6B3F25", .7), mat("metal", "D9C28C", .3)])

    def _roupa_cardiga(self):
        c, U = self.cfg, {"UpperTorso": 1.0}
        la, cla = mat("canelado", c["manga"], .9, .8), mat("malha", c["detalhe"], .85)
        a, b = TOR[0] + .016, TOR[1] + .020

        def abre(t):
            return .045 + .10 * smooth(.35, 1, t)
        m = Malha()
        casca(m, a, b, .625, TOR[3] + .010, abre, {"UpperTorso": .7, "LowerTorso": .3})
        o = self._ob(m, "Cardiga", [la])
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness, s.offset = .026, 0
        m = Malha()
        for q in (-1, 1):
            m.caminho([(q * abre(t), -b - .012, .625 + (TOR[3] - .625) * t) for t in (0, .25, .5, .75, 1)], [(0, .019), (1, .019)], U, 0, 10, 26, achatar=.7)
            bloco(m, q * .185, -b - .016, .062, .010, .70, .82, U, r=.012, q=.006, idx=0)
        for i in range(3):
            m.superelipsoide((-.052, -b - .032, .70 + .085 * i), .012, .006, .012, 2, U, 1, 14, 8)
        for i in range(17):                                         # colar
            t = -1 + 2 * i / 16
            m.superelipsoide((.135 * t, -TOR[1] - .010 + .02 * abs(t) ** 3, 1.120 + .085 * t * t), .0125, .0125, .0125, 2, U, 1, 12, 8)
        self._punhos(m, 0, .105, .062, .007)
        self._ob(m, "Detalhes", [cla, mat("liso", "F6EBD6", .25)])

    def _roupa_camiseta(self):
        """Manga curta e estampa: listras, bolso ou coracao. Com jardineira, peitilho e alcas por cima."""
        c, U = self.cfg, {"UpperTorso": 1.0}
        cor_m, est = mat("malha", c["manga"], .8), mat("tecido", c["detalhe"], .75)
        m = Malha()
        for l, s in P0.LADOS:
            bloco(m, s * BRA["x"], 0, BRA["w"] + .012, BRA["d"] + .012, 1.0, BRA["z1"] + .010, _peso_braco(l), r=.045, q=.034)
            bloco(m, s * BRA["x"], 0, BRA["w"] + .017, BRA["d"] + .017, .985, 1.015, _peso_braco(l), r=.045, q=.010, idx=1, passo=.012)
        if c.get("estampa") == "listras":
            for i in range(3):
                bloco(m, 0, 0, TOR[0] + .005, TOR[1] + .005, .84 + .11 * i, .885 + .11 * i, U, r=.045, q=.006, idx=1, passo=.02)
        elif c.get("estampa") == "sol":
            for i in range(9):
                a = i * math.pi * 2 / 9
                r = .095 if i else 0
                m.superelipsoide((r * math.cos(a), -TOR[1] - .004, 1.0 + r * math.sin(a)), .032 if i else .066, .010, .032 if i else .066, 2, U, 1, 18, 10)
        self._ob(m, "Camiseta", [cor_m, est])
        if c.get("jardineira"):
            m, j = Malha(), mat("jeans", c["calca"], .85)
            bloco(m, 0, -TOR[1] - .010, .185, .016, .70, 1.02, U, r=.03, q=.010, idx=0)
            bloco(m, 0, -TOR[1] - .026, .095, .010, .84, .95, U, r=.02, q=.006, idx=0)
            for s in (-1, 1):
                m.caminho([(s * .150, -TOR[1] - .016, 1.00), (s * .165, -TOR[1] - .010, 1.18), (s * .165, 0, 1.232), (s * .15, TOR[1] + .012, 1.16), (s * .06, TOR[1] + .014, .76)],
                          [(0, .030), (1, .030)], U, 0, 10, 30, achatar=.35, up=(0, 0, 1))
                m.superelipsoide((s * .150, -TOR[1] - .032, .985), .022, .010, .022, 2, U, 1, 16, 8)
            self._ob(m, "Jardineira", [j, mat("metal", "F2C14B", .3)])
        if c.get("barriga"):
            m = Malha()
            m.superelipsoide((0, -TOR[1] + .015, .86), .225, .125, .185, 2.4, {"UpperTorso": .75, "LowerTorso": .25}, 0, 36, 22)
            self._ob(m, "Barriga", [mat("malha", c["camisa"], .8)])

    # ---- Cabelo: volumes fechados unidos por remesh, com sulcos
    def _cabelo(self):
        c, H = self.cfg, {"Head": 1.0}
        m = Malha()

        def vol(x, y, z, rx, ry, rz, n=2.6):
            r = P0._cab["r"]
            m.superelipsoide(P0.mundo((x, y, z)), rx * r.x, ry * r.y, rz * r.z, n, H, 0, 40, 26)
        for v in c["volumes"]:
            vol(*v)
        for pts, r, ach in c["mechas"]:
            m.caminho([P0.mundo(p) for p in pts], [(0, r * .9), (.35, r), (.75, r * .72), (1, .012)], H, seg=12, count=20, achatar=ach, up=(0, 0, 1))
        cor_c = mat("liso", c["cor_cabelo"], c.get("rug_cabelo", .34))
        o = m.objeto(self.nome + "_Cabelo", [cor_c], self.col)
        bpy.context.view_layer.objects.active = o
        r = o.modifiers.new("Unir", 'REMESH')
        r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', .0075, True
        s = o.modifiers.new("Alisar", 'SMOOTH')
        s.factor, s.iterations = .5, 5
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
        o.data = me
        me.shade_smooth()
        P0.prender(o, self.rig, H)
        for v in c.get("enfeites", ()):
            e = Malha()
            e.superelipsoide(P0.mundo(v[:3]), *[k * .25 for k in v[3:6]], 2, H, 0, 24, 14)
            self._ob(e, "Enfeite", [mat("liso", v[6], .3)])

    # ---- Pose: rotacoes em eixos do personagem
    def posar(self, poses, loc=(0, 0, 0), giro=0):
        for pb in self.rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            M = poses.get(pb.name, Matrix.Identity(3))
            B = self.B[pb.name]
            pb.rotation_quaternion = (B.inverted() @ M @ B).to_quaternion()
        self.rig.location, self.rig.rotation_euler.z = loc, math.radians(giro)
        bpy.context.view_layer.update()

    def ponto(self, osso, fim=False):
        pb = self.rig.pose.bones[osso]
        return self.rig.matrix_world @ (pb.tail if fim else pb.head)

    # ---- Rosto
    def rosto(self, nome):
        self.rostos[nome] = Rosto(self).desenhar(nome)
        return self


class Rosto:
    """Tracos e formas 2D (-1..1) projetados na cabeca, em camadas."""

    def __init__(self, p):
        self.p, self.n, self.objs = p, 0, []
        c = p.cfg
        P0._cab.update(p.cabeca)                                     # a medida e a desta cabeca: com adulto em cena, os olhos da crianca sumiam
        self.preto = mat("liso", "15100F", .45)
        self.branco = mat("liso", "FBF6EC", .35)
        self.boca = mat("liso", "4A1418", .5)
        self.lingua = mat("liso", "D9615F", .4)
        self.sobr = mat("liso", c["sobrancelha"], .5)
        self.agua = mat("lagrima", "8FD0F2", .08)
        self.agua.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.25, .6, .9, 1)
        self.agua.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25
        self.rubor = mat("liso", c.get("rubor", "E58A6C"), .6)

    def _pt(self, x, z, camada):
        return P0.frente(x, z, .006 + .0045 * camada)

    def _novo(self, m, mt):
        self.n += 1
        o = m.objeto(f"{self.p.nome}_Rosto_{self.n}", [mt], self.p.col, self.p.rig)
        self.objs.append(o)
        return o

    def forma(self, borda, mt, camada, centro=None):
        """Preenche um contorno estrelado em torno do centro."""
        m, H = Malha(), {"Head": 1.0}
        cx, cz = centro or (sum(p[0] for p in borda) / len(borda), sum(p[1] for p in borda) / len(borda))
        o, ant, N = m.add(self._pt(cx, cz, camada), H), None, len(borda)
        for r in range(1, 7):
            k = r / 6
            ids = [m.add(self._pt(cx + (x - cx) * k, cz + (z - cz) * k, camada), H) for x, z in borda]
            for i in range(N):
                j = (i + 1) % N
                m.face((o, ids[i], ids[j]) if ant is None else (ant[i], ids[i], ids[j], ant[j]))
            ant = ids
        return self._novo(m, mt)

    def elipse(self, cx, cz, rx, rz, mt, camada, corte=None, inc=0):
        """corte: (altura, inclinacao) da palpebra que corta por cima, em unidades do olho."""
        b = []
        for i in range(56):
            a = 2 * math.pi * i / 56
            x, z = math.cos(a), math.sin(a)
            if corte:
                z = min(z, corte[0] + corte[1] * x)
            b.append((cx + rx * x, cz + rz * z + inc * x))
        return self.forma(b, mt, camada, (cx, cz - (.3 * rz if corte else 0)))

    def traco(self, pts, larg, mt, camada, ponta=.25):
        """Linha suave por pontos, com pontas afinadas."""
        m, H, N = Malha(), {"Head": 1.0}, 40
        L = [(i, *q) for i, q in enumerate(pts)]
        c = [catmull_livre(pts, i / N) for i in range(N + 1)]
        ant = None
        for i, (x, z) in enumerate(c):
            a, b = c[max(0, i - 1)], c[min(N, i + 1)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            d = math.hypot(dx, dz) or 1
            t = i / N
            w = larg / 2 * (ponta + (1 - ponta) * min(1, math.sin(math.pi * t) * 2.2))
            ids = [m.add(self._pt(x - dz / d * w * k, z + dx / d * w * k, camada), H) for k in (-1, 0, 1)]
            if ant:
                for q in range(2):
                    m.face((ant[q], ant[q + 1], ids[q + 1], ids[q]))
            ant = ids
        return self._novo(m, mt)

    def boca_aberta(self, cima, baixo, camada, dentes=.0, dentes_b=0, lingua=.35):
        """cima/baixo: pontos (x, z) da esquerda para a direita."""
        N = 26
        s = [catmull_livre(cima, i / N) for i in range(N + 1)]
        b = [catmull_livre(baixo, i / N) for i in range(N + 1)]

        def faixa(t0, t1, mt, cam, i0=0, i1=N, curva=0):
            m, H, ant = Malha(), {"Head": 1.0}, None
            for i in range(i0, i1 + 1):
                e = curva * math.sin(math.pi * (i - i0) / (i1 - i0))
                u0, u1 = (t0 - e if curva else t0), t1
                ids = [m.add(self._pt(*(s[i][k] + (b[i][k] - s[i][k]) * (u0 + (u1 - u0) * j / 6) for k in (0, 1)), cam), H) for j in range(7)]
                if ant:
                    for j in range(6):
                        m.face((ant[j], ids[j], ids[j + 1], ant[j + 1]))
                ant = ids
            self._novo(m, mt)
        faixa(0, 1, self.boca, camada)
        if lingua:
            faixa(1 - lingua * .25, 1, self.lingua, camada + 1, 5, N - 5, lingua)
        if dentes:
            faixa(0, dentes, self.branco, camada + 2, 2, N - 2)
        if dentes_b:
            faixa(1 - dentes_b, 1, self.branco, camada + 2, 4, N - 4)
        self.traco(cima, .035, self.preto, camada + 3, 1)
        self.traco(baixo, .035, self.preto, camada + 3, 1)

    def gota(self, x, z, r, esticar=1.6):
        m = Malha()
        c = self._pt(x, z, 1)
        k = P0._cab["r"].z
        st = [(0, .001), (.35, r * .55), (.7, r), (.9, r * .75), (1, .002)]
        m.caminho([c + Vector((0, -r * .15, r * esticar * 1.2)), c + Vector((0, -r * .2, 0)), c + Vector((0, -r * .15, -r * esticar))], st, {"Head": 1.0}, 0, 14, 16, achatar=.7, up=(0, 1, 0))
        self._novo(m, self.agua)

    def fio(self, x, z0, z1, larg=.075):
        m, H, ant, N = Malha(), {"Head": 1.0}, None, 30
        for i in range(N + 1):
            t = i / N
            w = larg * (.55 + .30 * t + .12 * math.sin(t * 9)) / 2 * (1 if t < .9 else math.sqrt(max(0, 1 - ((t - .9) / .1) ** 2)) + .02)
            cx = x + .012 * math.sin(t * 7)
            ids = [m.add(self._pt(cx + w * k, z0 + (z1 - z0) * t, 2 + 3.0 * (1 - k * k)), H) for k in (-1, -.6, 0, .6, 1)]
            if ant:
                for q in range(4):
                    m.face((ant[q], ant[q + 1], ids[q + 1], ids[q]))
            ant = ids
        self._novo(m, self.agua)

    # ---- Expressoes (s = +1 lado esquerdo do personagem, direita da imagem)
    def desenhar(self, nome, **k):
        getattr(self, nome)(**k)
        return self.objs

    def _oval(self, corte=None, rx=.088, rz=.165, cz=.04, brilho=(-.028, .075), px=0, piscar=0):
        ab = 1 - .93 * piscar
        rx, rz, brilho = rx * (1 + .25 * piscar), rz * ab, (brilho[0], brilho[1] * ab)
        for s in (-1, 1):
            c = (corte[0], corte[1] * s) if corte else None
            self.elipse(s * .335 + px, cz, rx, rz, self.preto, 1, c)
            self.elipse(s * .335 + brilho[0] + px, cz + brilho[1] * (.4 if corte else 1), rx * .34, rz * .27, self.branco, 2)
            self.elipse(s * .335 + .03 + px, cz - .085 * ab, rx * .17, rz * .12, self.branco, 2)

    def alegre(self, piscar=0, boca=1, sobr=0, olhar=0):
        self._oval(piscar=piscar, px=olhar)
        for s in (-1, 1):
            self.traco([(s * .20, .30 + sobr + (.03 if s > 0 else 0)), (s * .335, .37 + sobr + (.04 if s > 0 else 0)), (s * .49, .31 + sobr + (.03 if s > 0 else 0))], .052, self.sobr, 1, .4)
        self.boca_aberta([(-.24, -.27), (0, -.305), (.26, -.25)], [(-.24, -.27), (-.15, -.28 - .19 * boca), (.03, -.305 - .24 * boca), (.18, -.27 - .18 * boca), (.26, -.25)], 1, .24, 0, .42)
        self.traco([(.225, -.215), (.27, -.235), (.30, -.285)], .026, self.preto, 1, .3)

    def pavor(self, olhar=(.32, .22), piscar=0, boca=1, sobr=0):
        ab = 1 - .92 * piscar
        for s in (-1, 1):
            rx, rz = (.205, .235 * ab) if s > 0 else (.190, .215 * ab)
            cx, cz = s * .345, .09
            self.elipse(cx, cz, rx + .026, rz + .026, self.preto, 1)
            self.elipse(cx, cz, rx, rz, self.branco, 2)
            self.elipse(cx + olhar[0] * rx, cz + olhar[1] * rz, .043, .050 * ab, self.preto, 3)
            self.elipse(cx + olhar[0] * rx - .013, cz + olhar[1] * rz + .018 * ab, .013, .014 * ab, self.branco, 4)
            self.traco([(s * .15, .52 + sobr), (s * .30, .505 + sobr), (s * .52, .36 + sobr)], .060, self.sobr, 2, .35)
            self.traco([(cx - .15, cz - rz - .055), (cx, cz - rz - .088), (cx + .13, cz - rz - .060)], .018, self.preto, 1, .1)
        self.boca_aberta([(-.235, -.40), (-.13, -.275), (0, -.30), (.13, -.265), (.245, -.38)],
                         [(-.235, -.40), (-.215, -.40 - .22 * boca), (-.05, -.38 - .32 * boca), (.10, -.38 - .295 * boca), (.225, -.40 - .20 * boca), (.245, -.38)], 1, .24, .13, .34)
        self.gota(-.66, .34, .013)
        self.gota(.68, .10, .011)
        self.gota(-.60, -.12, .008)

    def triste(self, piscar=0, boca=0, sobr=0, lagrima=1):
        self._oval((.42, -.42), .098, .150, .01, (-.030, .06), piscar=piscar)
        d = .11 * piscar
        for s in (-1, 1):
            self.traco([(s * .19, .13 - d), (s * .30, .115 - d), (s * .46, .02 - d * .3)], .036, self.preto, 3, .5)       # palpebra
            self.traco([(s * .16, .335 + sobr), (s * .28, .31 + sobr * .8), (s * .47, .17 + sobr * .2)], .058, self.sobr, 1, .4)
            self.traco([(s * .25, -.175), (s * .33, -.195), (s * .42, -.17)], .016, self.preto, 1, .1)
            self.fio(s * .345, -.115, -.115 - (.505 if s > 0 else .385) * lagrima, .080)
        self.traco([(-.175 - .03 * boca, -.475 - .03 * boca), (-.10, -.395 + .02 * boca), (0, -.385 - .015 * boca), (.09, -.40 + .02 * boca), (.175 + .03 * boca, -.485 - .03 * boca)], .046, self.preto, 3, .5)
        self.traco([(-.05, -.51), (0, -.525), (.05, -.51)], .022, self.preto, 1, .2)

    def consolo(self, sobr=0, boca=0):
        for s in (-1, 1):
            self.traco([(s * .20, .015), (s * .27, -.055), (s * .36, -.065), (s * .47, .005)], .046, self.preto, 1, .5)
            for k in (0, 1):
                self.traco([(s * (.42 + .055 * k), -.04 + .035 * k), (s * (.50 + .055 * k), -.075 + .045 * k)], .026, self.preto, 1, .3)
            self.traco([(s * .17, .30 + sobr), (s * .30, .285 + sobr * .8), (s * .48, .17 + sobr * .3)], .050, self.sobr, 1, .4)
            self.elipse(s * .56, -.24, .115, .062, self.rubor, .3)
        self.traco([(-.13 - .03 * boca, -.375 + .02 * boca), (-.05, -.415 - .02 * boca), (.05, -.415 - .02 * boca), (.13 + .03 * boca, -.370 + .02 * boca)], .042, self.preto, 1, .5)
        self.gota(.36, -.20, .013)


def _atento(self, piscar=0, boca=1, olhar=0):
    """Percebeu algo: olhos ovais maiores, sobrancelhas altas, boca pequena."""
    self._oval(None, .098, .190, .05, (-.03, .085), olhar, piscar)
    for s in (-1, 1):
        self.traco([(s * .19, .39), (s * .33, .43), (s * .49, .34)], .052, self.sobr, 1, .4)
    self.boca_aberta([(-.085, -.40), (-.04, -.345), (.04, -.345), (.085, -.40)],
                     [(-.085, -.40), (-.06, -.40 - .07 * boca), (.06, -.40 - .07 * boca), (.085, -.40)], 1, 0, 0, 0)


Rosto.atento = _atento


def catmull_livre(pts, t):
    """Catmull-Rom 2D passando por todos os pontos."""
    n = len(pts) - 1
    if n == 1:
        return tuple(pts[0][k] + (pts[1][k] - pts[0][k]) * t for k in (0, 1))
    u = min(n - 1e-6, max(0, t * n))
    i = int(u)
    f = u - i
    p = [pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n, i + 2)]]
    return tuple(.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * f + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * f * f
                       + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * f ** 3) for k in (0, 1))


# ---- Fichas dos personagens (originais do ARKIDIA) ----------------------------------------------

LEO = {
    "nome": "LEO", "pele": "E9AE82", "sobrancelha": "2E1A10", "cor_cabelo": "4B2816",
    "roupa": "jaqueta", "camisa": "F1E7D3", "manga": "23385C", "calca": "3D6796", "calca_clara": "8FB2D0",
    "tenis": "C23B2C", "detalhe": "C8402F",
    "volumes": [(0, .02, .80, 1.10, 1.12, .42), (0, .30, .35, 1.12, .92, .80), (0, .62, -.05, 1.02, .56, .62),
                (.98, .05, .30, .15, .42, .42), (-.98, .05, .30, .15, .42, .42)],
    "mechas": [                                   # franja lateral cheia, com pontas viradas
        ([(-.45, -.10, 1.10), (-.10, -.90, 1.40), (.40, -1.30, 1.10), (.60, -1.16, .48)], .072, .62),
        ([(-.45, -.10, 1.10), (.25, -.75, 1.45), (.90, -1.15, 1.12), (1.02, -.98, .34)], .074, .62),
        ([(-.40, .05, 1.12), (.50, -.45, 1.46), (1.18, -.70, 1.0), (1.22, -.55, .16)], .072, .62),
        ([(-.45, -.15, 1.10), (-.35, -1.0, 1.38), (.02, -1.34, 1.02), (.16, -1.16, .52)], .068, .62),
        ([(-.50, -.15, 1.08), (-.62, -.98, 1.34), (-.42, -1.30, .98), (-.28, -1.15, .56)], .062, .62),
        ([(-.50, -.10, 1.08), (-.95, -.78, 1.30), (-.92, -1.18, .90), (-.72, -1.12, .46)], .064, .62),
        ([(-.55, .0, 1.06), (-1.16, -.45, 1.20), (-1.26, -.80, .70), (-1.10, -.76, .18)], .064, .62),
        ([(-.50, .45, .98), (-.45, .10, 1.24), (-.15, -.40, 1.28), (.25, -.75, 1.12)], .062, .5),
        ([(-.10, .65, .98), (.05, .40, 1.26), (.50, .0, 1.28), (.85, -.38, 1.06)], .062, .5),
        ([(-.6, .5, .85), (-1.0, .55, 1.0), (-1.28, .60, .62), (-1.24, .62, .15)], .062, .7),
        ([(.6, .5, .85), (1.0, .55, 1.0), (1.28, .60, .62), (1.24, .62, .15)], .062, .7),
        ([(.0, .8, .9), (.0, 1.35, 1.0), (.05, 1.62, .55), (.05, 1.50, .15)], .075, .7),
        ([(.45, .8, .6), (.55, 1.25, .55), (.6, 1.45, .1), (.55, 1.25, -.45)], .070, .7),
        ([(-.45, .8, .6), (-.55, 1.25, .55), (-.6, 1.45, .1), (-.55, 1.25, -.45)], .070, .7),
        ([(0, .8, .4), (0, 1.3, .3), (0, 1.40, -.2), (0, 1.15, -.75)], .078, .7)],
}

HELENA = {
    "nome": "HELENA", "pele": "E3A47A", "sobrancelha": "3A1C12", "cor_cabelo": "7A3219", "rubor": "DD7F62",
    "roupa": "cardiga", "camisa": "F3E4CB", "manga": "3F7F74", "tec_manga": "malha", "calca": "4A3B52", "calca_clara": "6B5A76",
    "tenis": "B9694A", "detalhe": "2F645C",
    "volumes": [(0, .02, .82, 1.10, 1.12, .40), (0, .32, .30, 1.13, .92, .85), (0, .62, -.10, 1.05, .56, .70),
                (.02, .55, 1.42, .52, .55, .48, 2.1),
                (1.03, -.18, .05, .13, .40, .78), (-1.03, -.18, .05, .13, .40, .78)],
    "mechas": [
        ([(.10, -.15, 1.12), (-.35, -1.05, 1.34), (-.85, -1.22, .92), (-1.12, -.86, .22)], .080, .55),
        ([(.10, -.05, 1.12), (-.70, -.70, 1.38), (-1.22, -.72, .85), (-1.20, -.52, -.10)], .076, .55),
        ([(.10, -.15, 1.12), (.55, -1.05, 1.30), (.98, -1.15, .90), (1.12, -.84, .26)], .076, .55),
        ([(.10, -.05, 1.12), (.80, -.65, 1.36), (1.24, -.70, .85), (1.20, -.50, -.10)], .074, .55),
        ([(.10, -.25, 1.12), (.02, -1.1, 1.30), (-.45, -1.32, .98), (-.72, -1.12, .52)], .060, .55),
        ([(-.45, .55, 1.40), (-.30, .05, 1.60), (.30, .05, 1.62), (.50, .55, 1.44)], .036, .8),
        ([(-.45, .60, 1.25), (-.20, .0, 1.36), (.30, .0, 1.38), (.50, .60, 1.28)], .036, .8)],
    "enfeites": [(1.10, -.42, -.55, .07, .07, .07, "F6EBD6"), (-1.10, -.42, -.55, .07, .07, .07, "F6EBD6")],
}
FICHAS = {"LEO": LEO, "HELENA": HELENA}

NINO = {
    "nome": "NINO", "pele": "C98A5E", "sobrancelha": "D8D2C8", "cor_cabelo": "DAD5CC", "roupa": "cardiga", "camisa": "F6F1E6", "manga": "D9A441",
    "tec_manga": "malha", "calca": "4B3A2E", "calca_clara": "6A5444", "tenis": "3A2A22", "detalhe": "B9802B",
    "volumes": [(0, .30, .10, 1.12, .92, .62), (0, .62, -.05, 1.02, .56, .62), (.99, .10, .10, .13, .55, .50), (-.99, .10, .10, .13, .55, .50),
                (0, -1.06, -.26, .40, .12, .10), (0, .05, 1.10, 1.16, 1.20, .16), (0, .10, 1.36, .98, 1.02, .24)],
    "mechas": [([(-.04, -1.10, -.20), (-.26, -1.16, -.28), (-.46, -1.08, -.42)], .034, .8), ([(.04, -1.10, -.20), (.26, -1.16, -.28), (.46, -1.08, -.42)], .034, .8),
               ([(-.80, -1.10, 1.05), (0, -1.46, 1.02), (.80, -1.10, 1.05)], .050, .5)],
}

BIA = {
    "nome": "BIA", "pele": "8A5636", "sobrancelha": "1C100B", "cor_cabelo": "23130E", "rubor": "B5583F", "roupa": "jaqueta", "camisa": "FBE3A6", "manga": "8C4FA3",
    "calca": "D9784E", "calca_clara": "F0A97C", "tenis": "F2EADB", "detalhe": "F2B632", "mochila": "2F8A73",
    "volumes": [(0, .02, .82, 1.09, 1.10, .38), (0, .32, .30, 1.10, .90, .82), (0, .60, -.05, 1.0, .52, .62),
                (.86, .35, 1.28, .50, .46, .46, 2.1), (-.86, .35, 1.28, .50, .46, .46, 2.1), (1.0, -.05, .30, .13, .40, .50), (-1.0, -.05, .30, .13, .40, .50)],
    "mechas": [([(0, -.15, 1.12), (-.45, -1.05, 1.28), (-.82, -1.18, .92), (-1.08, -.86, .36)], .072, .55), ([(0, -.15, 1.12), (.45, -1.05, 1.28), (.82, -1.18, .92), (1.08, -.86, .36)], .072, .55),
               ([(0, -.2, 1.12), (-.12, -1.1, 1.28), (-.40, -1.28, .98), (-.52, -1.16, .60)], .056, .55), ([(0, -.2, 1.12), (.12, -1.1, 1.28), (.40, -1.28, .98), (.52, -1.16, .60)], .056, .55)],
    "enfeites": [(.86, -.02, 1.02, .16, .16, .16, "F2B632"), (-.86, -.02, 1.02, .16, .16, .16, "F2B632")],
}
FICHAS.update(NINO=NINO, BIA=BIA)


def _vazio(self, piscar=0, boca=1, olhar=0):
    """A mae falsa: olhos fundos, ponto vermelho aceso e sorriso largo demais."""
    brasa = mat("luz", "FF2A16", forca=14)
    for s in (-1, 1):
        self.elipse(s * .335, .05, .125, .205 * (1 - .9 * piscar), self.preto, 1)
        if piscar < .5:
            self.elipse(s * .335 + olhar, .05, .030, .036, brasa, 3)
        self.traco([(s * .17, .36), (s * .33, .39), (s * .50, .37)], .040, self.sobr, 1, .4)
    e = .34 + .22 * boca
    self.boca_aberta([(-e, -.20), (-.20, -.36), (0, -.40), (.20, -.36), (e, -.20)],
                     [(-e, -.20), (-.24, -.40 - .22 * boca), (0, -.44 - .26 * boca), (.24, -.40 - .22 * boca), (e, -.20)], 1, .46, .40, 0)


def _alivio(self, piscar=0, boca=.6, olhar=0):
    """Chorando de alegria: olhos marejados, sobrancelha para cima no meio e sorriso."""
    self._oval(None, .092, .155, .02, (-.03, .07), olhar, piscar)
    for s in (-1, 1):
        self.traco([(s * .17, .36), (s * .30, .33), (s * .48, .21)], .054, self.sobr, 1, .4)
        self.gota(s * .40, -.20, .013)
    self.boca_aberta([(-.20, -.30), (0, -.335), (.20, -.30)], [(-.20, -.30), (-.13, -.32 - .13 * boca), (0, -.34 - .17 * boca), (.13, -.32 - .13 * boca), (.20, -.30)], 1, .22, 0, .4)


def _duvida(self, piscar=0, boca=.3, olhar=0):
    """Desconfiado: uma sobrancelha baixa, outra alta, boca torta."""
    self._oval((.55, .18), .090, .160, .03, (-.028, .065), olhar, piscar)
    self.traco([(-.49, .30), (-.33, .28), (-.17, .21)], .056, self.sobr, 1, .4)
    self.traco([(.17, .34), (.33, .45), (.50, .39)], .056, self.sobr, 1, .4)
    self.traco([(-.17, -.36 - .03 * boca), (-.04, -.35), (.08, -.37), (.19, -.31 + .03 * boca)], .044, self.preto, 1, .5)


Rosto.vazio, Rosto.alivio, Rosto.duvida = _vazio, _alivio, _duvida


# ---- Figurantes: silhuetas e cores bem diferentes entre si ----------------------------------------------
def _cachos(cor_c, r=.34):
    """Black power: volumes grandes em volta da cabeca."""
    return dict(cor_cabelo=cor_c, mechas=[], volumes=[(0, .10, 1.05, 1.32, 1.15, .72), (.95, .12, .55, .55, .95, .85), (-.95, .12, .55, .55, .95, .85), (0, .85, .45, 1.25, .75, 1.05)])


_CURTO = [(0, .02, .86, 1.07, 1.09, .32), (0, .34, .34, 1.09, .86, .76), (.99, .08, .34, .11, .36, .36), (-.99, .08, .34, .11, .36, .36)]

TUTA = {                                                             # padeiro bigodudo e barrigudo
    "nome": "TUTA", "pele": "F0BE98", "sobrancelha": "5A2E14", "cor_cabelo": "7A3E1A", "roupa": "camiseta", "curta": True, "barriga": True, "estampa": None,
    "camisa": "FFF6E6", "manga": "FFF6E6", "calca": "C23B4E", "calca_clara": "E07A86", "tenis": "3A2A24", "detalhe": "C23B4E", "volumes": _CURTO, "mechas": [],
    "enfeites": [(.24, -1.06, -.42, .34, .13, .13, "7A3E1A"), (-.24, -1.06, -.42, .34, .13, .13, "7A3E1A"), (.50, -1.02, -.36, .15, .10, .11, "7A3E1A"), (-.50, -1.02, -.36, .15, .10, .11, "7A3E1A"),
                 (0, -1.08, -.20, .15, .14, .12, "E8A47C")]}
ROSA = {                                                             # avo de coque branco e pantufa
    "nome": "ROSA", "pele": "E9B48E", "sobrancelha": "CFC8C0", "cor_cabelo": "E9E4DE", "rubor": "E88A7A", "roupa": "cardiga", "camisa": "FFE3EC", "manga": "FF7FA5", "tec_manga": "malha",
    "calca": "7A4FB0", "calca_clara": "A98ADB", "tenis": "FF9EBB", "detalhe": "D9487A", "volumes": [*_CURTO, (0, .30, 1.55, .58, .58, .52, 2.1)], "mechas": [],
    "enfeites": [(0, .30, 1.20, .62, .62, .12, "FFD23F")]}
IARA = {                                                             # menina de black power e jardineira
    "nome": "IARA", "pele": "7A4A2C", "sobrancelha": "1C100B", "rubor": "A8553A", "roupa": "camiseta", "curta": True, "jardineira": True, "camisa": "FFD23F", "manga": "FFD23F",
    "calca": "3E7FD0", "calca_clara": "7FB2EE", "tenis": "FF4F6D", "detalhe": "FF8A3C", **_cachos("2A1710"),
    "enfeites": [(.62, -.62, 1.28, .34, .22, .26, "FF4F6D"), (.98, -.50, 1.06, .22, .18, .30, "FF4F6D"), (.80, -.60, 1.20, .12, .14, .12, "FFD23F")]}
CHICO = {                                                            # entregador de bone verde
    "nome": "CHICO", "pele": "A8683F", "sobrancelha": "20130C", "cor_cabelo": "20130C", "roupa": "camiseta", "curta": True, "estampa": "listras", "camisa": "2FA86B", "manga": "2FA86B",
    "calca": "4A4F63", "calca_clara": "7C829B", "tenis": "FFD23F", "detalhe": "FFF3DF", "volumes": _CURTO, "mechas": [],
    "enfeites": [(0, .04, .92, 1.17, 1.08, .52, "1F9A5C"), (0, -1.22, .80, .92, .62, .075, "157A48"), (0, .04, 1.48, .10, .10, .06, "FFF3DF")]}
PAI = {                                                              # pai de bigode, camisa azul
    "nome": "PAI", "pele": "D99A6C", "sobrancelha": "2A170E", "cor_cabelo": "2F1B10", "roupa": "jaqueta", "camisa": "FFF3DF", "manga": "2F7FB8", "calca": "6B5236", "calca_clara": "9A7F5C",
    "tenis": "5A3A2C", "detalhe": "1F5E8C", "volumes": _CURTO, "mechas": [([(.55, -.20, 1.10), (.10, -.95, 1.36), (-.55, -1.12, 1.16), (-1.02, -.70, .70)], .085, .62), ([(.60, -.05, 1.12), (.95, -.60, 1.24), (1.12, -.62, .72)], .07, .6)],
    "enfeites": [(.22, -1.05, -.40, .32, .11, .11, "2F1B10"), (-.22, -1.05, -.40, .32, .11, .11, "2F1B10")]}
FICHAS.update(TUTA=TUTA, ROSA=ROSA, IARA=IARA, CHICO=CHICO, PAI=PAI)
