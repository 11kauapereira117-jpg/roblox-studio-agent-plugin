"""Elenco jovem e adulto: o mesmo padrao aprovado de figurino.py em proporcoes adultas, com rosto de comedia sarcastica.

O corpo e desenhado nas medidas de sempre e depois esticado osso a osso (_mapa): pernas longas, cabeca menor, ombros e cintura.
Assim esqueleto, movimentos, contato e exportacao continuam os mesmos. Fichas por roupa: o clone e sempre o Lucas com outra vida."""
import math

import bpy
from mathutils import Vector

from . import figurino, malha
from . import personalizar as P0
from .cena_aprovacao import Ator
from .figurino import BRA, CAB, PER, TOR, Personagem, Rosto, _bvh, _peso_braco, _peso_perna, bloco, casca
from .malha import Malha, smooth
from .pecas import mat

U, H, Q = {"UpperTorso": 1.0}, {"Head": 1.0}, {"LowerTorso": 1.0}


def _mapa(osso, v, gordo=1.0):
    """Medida antiga -> medida adulta, uma transformacao simples por osso."""
    x, y, z = v
    s = 1 if x >= 0 else -1
    if osso == "Head":
        return Vector((x * .80, y * .82 - .004, 1.572 + (z - 1.205) * .80))
    if osso == "UpperTorso":
        return Vector((x * .91 * gordo, y * .88 * (1 + (gordo - 1) * 1.6), 1.062 + (z - .74) * .98))
    if osso == "LowerTorso":
        return Vector((x * .82 * gordo, y * .84 * (1 + (gordo - 1) * 1.6), .93 + (z - .625) * 1.15))
    if "Arm" in osso or "Hand" in osso:
        k = .345 + .26 * (gordo - 1)
        zz = 1.20 + (z - .91) * 1.075 if "Upper" in osso else .945 + (z - .695) * 1.186 if "Lower" in osso else .845 + (z - .595) * 1.0
        e = .74 if "Hand" not in osso else .70
        return Vector((s * (k + (abs(x) - .418) * e), y * .76, zz))
    if "UpperLeg" in osso:
        return Vector((x * .82 * gordo, y * .84, .50 + (z - .335) * 1.483))
    if "LowerLeg" in osso:
        return Vector((s * (.1175 * gordo + (abs(x) - .1435) * .78), y * .80, .105 + (z - .105) * 1.717))
    return Vector((s * (.1175 * gordo + (abs(x) - .1435) * .80), y * .90, z))                 # pes


class Adulto(Personagem):
    _mapa = staticmethod(_mapa)

    def __init__(self, cfg):
        super().__init__(cfg)
        self.gordo = cfg.get("gordo", 1.0)
        for o in list(self.col.objects):
            if o.type == 'MESH':
                self.esticar(o)
        arm = self.rig.data
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        novo = {}
        for b in arm.edit_bones:
            n = "LowerTorso" if b.name == "HumanoidRootPart" else b.name
            novo[b.name] = self._mapa(n, b.head, self.gordo), self._mapa(n, b.tail, self.gordo)
        for b in arm.edit_bones:
            b.head, b.tail = novo[b.name]
            b.align_roll((0, -1, 0))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.B = {b.name: b.matrix_local.to_3x3() for b in arm.bones}
        self.cabeca = dict(P0._cab)
        self._juntar()

    def _juntar(self):
        """Uma malha so por pessoa: clones custam um objeto cada, com a malha dividida entre todos."""
        obs = [o for o in self.col.objects if o.type == 'MESH']
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:
            bpy.context.view_layer.objects.active = o
            for m in list(o.modifiers):
                if m.type != 'ARMATURE':
                    bpy.ops.object.modifier_apply(modifier=m.name)
            o.select_set(True)
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = o.data.name = self.nome + "_Corpo"
        o.select_set(False)

    def esticar(self, o):
        gs = [g.name for g in o.vertex_groups]
        for v in o.data.vertices:
            p, t = Vector(), 0
            for g in v.groups:
                p += self._mapa(gs[g.group], v.co, self.gordo) * g.weight
                t += g.weight
            v.co = p / t
        o.data.update()

    # ---- corpo ------------------------------------------------------------------------------------
    def _cabeca(self):
        a, b, z0, z1 = CAB
        m = Malha()
        # queixo mais estreito que a testa: tira a cara de cubo infantil
        bloco(m, 0, 0, a, b, z0, z1, H, r=.120, q=.062, passo=.02, forma=lambda t: (.86 + .15 * smooth(0, .55, t), .93 + .07 * smooth(0, .4, t)))
        P0._cab.update(c=Vector((0, 0, (z0 + z1) / 2)), r=Vector((a, b, (z1 - z0) / 2)), bvh=_bvh(m))
        bloco(m, 0, .01, .125, .12, z0 - .10, z0 + .05, lambda z: {"UpperTorso": 1 - smooth(z0 - .08, z0, z), "Head": smooth(z0 - .08, z0, z)}, r=.08, q=.01)
        c = P0.frente(0, -.10, 0)
        m.superelipsoide((c.x, c.y - .012, c.z + .012), .034, .036, .046, 2.4, H, 0, 24, 16, taper=-.15)          # nariz
        for s in (-1, 1):
            m.superelipsoide((s * (a - .004), .015, z0 + .215), .030, .044, .062, 2.4, H, 0, 20, 14)              # orelhas
        self._ob(m, "Cabeca", [self.pele], 60)

    def _corpo(self):
        c = self.cfg
        nu, curta, shorts = c.get("sem_camisa"), c.get("curta"), c.get("shorts")

        def pt(z):
            u = smooth(.70, .78, z)
            return {"UpperTorso": u, "LowerTorso": 1 - u}
        m = Malha()
        bloco(m, 0, 0, TOR[0], TOR[1], TOR[2] + .02, TOR[3], pt, r=.055, q=.045, forma=lambda t: (.93 + .10 * smooth(.35, .8, t), .94 + .08 * smooth(.3, .75, t)))
        if c.get("barriga"):
            m.superelipsoide((0, -TOR[1] + .035, .885), .265, .100, .230, 2.7, {"UpperTorso": .6, "LowerTorso": .4}, 0, 40, 24)
        self._ob(m, "Camisa", [self.pele if nu else mat("malha", c["camisa"], .85)])
        m = Malha()
        for l, s in P0.LADOS:
            x, z0, W = s * BRA["x"], BRA["z0"], {l + "Hand": 1.0}
            bloco(m, x, 0, .066, .098, z0 + .052, z0 + .150, lambda z, l=l: {l + "Hand": 1 - smooth(.70, .75, z), l + "LowerArm": smooth(.70, .75, z)}, r=.032, q=.022)
            for i in range(4):                                                                                    # quatro dedos e polegar
                bloco(m, x - s * .010 * (1 - abs(i - 1.5) / 3), -.072 + .048 * i, .032, .0215, z0 - .032 + .012 * abs(i - 1.3), z0 + .075, W, r=.016, q=.014, passo=.02)
            bloco(m, x - s * .030, -.108, .028, .024, z0 + .020, z0 + .110, W, r=.016, q=.016, passo=.02)
        self._ob(m, "Maos", [self.pele])
        m = Malha()
        fb = lambda t: (.80 + .16 * smooth(0, .75, t), .80 + .17 * smooth(0, .75, t))
        for l, s in P0.LADOS:
            bloco(m, s * BRA["x"], 0, BRA["w"], BRA["d"], BRA["z0"] + .10, BRA["z1"], _peso_braco(l), r=.05, q=.034, forma=fb)
        self._ob(m, "Mangas", [self.pele if curta or nu else mat(c.get("tec_manga", "tecido"), c["manga"], .8)])
        if curta and not nu:
            m = Malha()
            for l, s in P0.LADOS:
                bloco(m, s * BRA["x"], 0, BRA["w"] + .014, BRA["d"] + .014, .985, BRA["z1"] + .010, _peso_braco(l), r=.05, q=.034)
                bloco(m, s * BRA["x"], 0, BRA["w"] + .018, BRA["d"] + .018, .975, .998, _peso_braco(l), r=.05, q=.008, idx=1, passo=.012)
            self._ob(m, "MangaCurta", [mat("malha", c["manga"], .85), mat("canelado", c["detalhe"], .8)])
        m = Malha()
        cal = mat(c.get("tec_calca", "jeans"), c["calca"], .85)
        for l, s in P0.LADOS:
            x, w, d = s * PER["x"], PER["w"], PER["d"]
            if shorts:
                bloco(m, x, 0, w * .90, d * .86, .085, .50, _peso_perna(l), r=.04, q=.02, idx=1, forma=lambda t: (.84 + .16 * t, .84 + .16 * t))
                bloco(m, x, 0, w + .004, d + .012, .365, PER["z1"] + .03, _peso_perna(l), r=.04, q=.02)
                bloco(m, x, 0, w * .86, d * .82, .10, .17, _peso_perna(l), r=.04, q=.01, idx=2, passo=.02)       # meia
            else:
                bloco(m, x, 0, w, d, .085, PER["z1"] + .03, _peso_perna(l), r=.045, q=.02, forma=lambda t: (.90 + .10 * smooth(.2, .8, t), .88 + .12 * smooth(.2, .8, t)))
                if c.get("cargo"):
                    bloco(m, x + s * (w - .004), 0, .016, .075, .335, .445, _peso_perna(l), r=.012, q=.008)
                    bloco(m, x + s * (w + .004), 0, .016, .080, .425, .455, _peso_perna(l), r=.012, q=.006, passo=.01)
                bloco(m, x, 0, w * .95, d * .95, .108, .140, _peso_perna(l), r=.04, q=.012, passo=.012)
        bloco(m, 0, 0, TOR[0] + .004, TOR[1] + .004, TOR[2] - .005, .735, Q, r=.05, q=.02)
        self._ob(m, "Calca", [cal, self.pele, mat("malha", c.get("meia", "F2EFE8"), .9)])
        m = Malha()
        bloco(m, 0, 0, TOR[0] + .010, TOR[1] + .010, .700, .730, Q, r=.05, q=.006, passo=.01)                      # cinto
        bloco(m, 0, -TOR[1] - .014, .030, .006, .696, .734, Q, r=.005, q=.003, idx=1, passo=.02)
        if not shorts:
            self._ob(m, "Cinto", [mat("liso", c.get("cinto", "1C1A1C"), .5), mat("metal", "C9C6BE", .3)])
        m = Malha()                                                                                               # tenis robusto: sola dupla, biqueira, lingua, cadarco
        for l, s in P0.LADOS:
            x, w, F = s * PER["x"], PER["w"], {l + "Foot": 1.0}
            bloco(m, x, -.020, w + .006, .200, 0, .030, F, r=.06, q=.010, idx=1, passo=.01)
            bloco(m, x, -.018, w + .001, .195, .026, .052, F, r=.06, q=.008, idx=2, passo=.01)
            bloco(m, x, -.014, w - .006, .184, .046, .128, F, r=.055, q=.030, idx=0, passo=.02)
            bloco(m, x, -.170, w - .016, .032, .046, .092, F, r=.03, q=.018, idx=1, passo=.02)
            bloco(m, x, -.075, .070, .075, .10, .140, F, r=.03, q=.014, idx=1, passo=.02)
            for i in range(4):
                bloco(m, x, -.150 + .028 * i, .062, .007, .100 + .012 * i, .114 + .012 * i, F, r=.005, q=.004, idx=1, passo=.01)
            for q in (-1, 1):
                bloco(m, x + q * (w - .006), .02, .007, .075, .064, .084, F, r=.006, q=.004, idx=2, passo=.01)
        self._ob(m, "Tenis", [mat("tecido", c["tenis"], .6), mat("liso", c.get("sola", "F2EADB"), .5), mat("liso", c["detalhe"], .5)])

    # ---- roupas ------------------------------------------------------------------------------------
    def _roupa_adulta(self):
        for r in self.cfg.get("pecas", ()):
            n, *k = r if isinstance(r, (list, tuple)) else (r,)
            getattr(self, "_p_" + n)(*k)

    def _aberta(self, cor, tec, abre, z0=.70, folga=(.016, .020)):
        a, b = TOR[0] * 1.03 + folga[0], TOR[1] * 1.02 + folga[1]
        m = Malha()
        casca(m, a, b, z0, TOR[3] + .012, abre, U)
        o = self._ob(m, "Casaco", [mat(tec, cor, .78)])
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness, s.offset, s.use_rim = .024, 0, True
        return a, b

    def _p_sobrecamisa(self, cor, forro):
        """Jaqueta aberta de corte reto, com capuz do moletom por fora."""
        abre = lambda t: .085 + .045 * t ** 2 + .02 * smooth(.8, 1, t)
        a, b = self._aberta(cor, "tecido", abre)
        m = Malha()
        for q in (-1, 1):
            m.caminho([(q * abre(t), -b - .012, .70 + (TOR[3] - .70) * t) for t in (0, .33, .66, 1)], [(0, .008), (1, .008)], U, 0, 8, 26)
            bloco(m, q * .195, -b - .012, .062, .010, .985, 1.085, U, r=.012, q=.006, idx=1)
            bloco(m, q * .195, -b - .020, .064, .010, 1.062, 1.092, U, r=.010, q=.005, idx=1, passo=.01)
            m.superelipsoide((q * .195, -b - .032, 1.074), .010, .006, .010, 2, U, 0, 14, 8)
        self._ob(m, "Vista", [mat("metal", "BFB8A8", .35), mat("tecido", cor, .7)])
        m = Malha()
        self._punhos(m, 0, .118, .050, .004)
        self._ob(m, "Punhos", [mat("canelado", cor, .8)])
        self._p_capuz(forro)

    def _p_capuz(self, cor):
        m = Malha()
        m.caminho([(-.115, -TOR[1] - .030, 1.165), (-.30, .02, 1.235), (-.20, .30, 1.225), (0, .34, 1.150), (.20, .30, 1.225), (.30, .02, 1.235), (.115, -TOR[1] - .030, 1.165)],
                  [(0, .026), (.3, .052), (.5, .075), (.7, .052), (1, .026)], U, 0, 16, 44, up=(0, 0, 1))
        for q in (-1, 1):
            m.caminho([(q * .062, -TOR[1] - .044, 1.165), (q * .058, -TOR[1] - .058, 1.08), (q * .060, -TOR[1] - .052, 1.00)], [(0, .007), (1, .007)], U, 1, 8, 14)
        self._ob(m, "Capuz", [mat("malha", cor, .9), mat("tecido", "F4EFE4", .8)])

    def _p_bolso(self, cor):
        m = Malha()
        bloco(m, 0, -TOR[1] - .012, .165, .018, .745, .875, U, r=.03, q=.012)
        self._ob(m, "Bolso", [mat("malha", cor, .9)])

    def _p_corrente(self):
        m = Malha()
        for i in range(23):
            t = -1 + 2 * i / 22
            m.superelipsoide((.120 * t, -TOR[1] - .020 + .02 * abs(t) ** 3, 1.085 + .105 * t * t), .0085, .0085, .0085, 2, U, 0, 10, 6)
        self._ob(m, "Corrente", [mat("metal", "D9D6CF", .2)])

    def _p_gola(self, cor, aberta=1):
        """Colarinho de polo ou camisa e vista com botoes."""
        m, y = Malha(), -TOR[1] - .010
        m.caminho([(-.10, y + .01, 1.185), (-.21, .06, 1.222), (0, .20, 1.235), (.21, .06, 1.222), (.10, y + .01, 1.185)], [(0, .020), (.5, .026), (1, .020)], U, 0, 12, 30, up=(0, 0, 1))
        for q in (-1, 1):
            pts = [(q * .018, y - .012, 1.195), (q * .125, y - .006, 1.205), (q * .110, y - .022, 1.120), (q * .045, y - .022, 1.105 + .02 * aberta)]
            f = [m.add(p, U) for p in pts]
            t = [m.add(Vector(p) + Vector((0, .016, 0)), U) for p in pts]
            m.face(f, 0), m.face(list(reversed(t)), 0)
            for i in range(4):
                j = (i + 1) % 4
                m.face((f[i], f[j], t[j], t[i]), 0)
        bloco(m, 0, y, .022, .007, .76, 1.13, U, r=.004, q=.003, passo=.04)
        for i in range(4):
            m.superelipsoide((0, y - .010, .80 + .095 * i), .009, .004, .009, 2, U, 1, 12, 6)
        self._ob(m, "Gola", [mat("tecido", cor, .75), mat("liso", "F7F2E6", .3)])

    def _p_gravata(self, cor):
        m, y = Malha(), -TOR[1] - .022
        bloco(m, 0, y - .012, .026, .014, 1.125, 1.175, U, r=.010, q=.008, passo=.02)
        bloco(m, 0, y - .004 - (.045 if self.cfg.get("barriga") else 0), .036, .008, .93 if self.cfg.get("barriga") else .80, 1.135, U, r=.008, q=.006, passo=.03, forma=lambda t: (1.12 - .50 * t if t > .12 else .4 + 5 * t, 1))
        self._ob(m, "Gravata", [mat("tecido", cor, .55)])

    def _p_terno(self, cor):
        abre = lambda t: .030 + .105 * smooth(.30, 1, t)
        a, b = self._aberta(cor, "tecido", abre, .66)
        m = Malha()
        for q in (-1, 1):
            pts = [(q * .040, -b - .016, .865), (q * .125, -b - .020, 1.05), (q * .185, -b - .018, 1.12), (q * .120, -b - .020, 1.135), (q * .150, -b - .006, 1.205), (q * .118, -b - .004, 1.20), (q * .062, -b - .010, 1.02)]
            f = [m.add(p, U) for p in pts]
            t = [m.add(Vector(p) + Vector((0, .018, 0)), U) for p in pts]
            m.face(f, 0), m.face(list(reversed(t)), 0)
            for i in range(len(pts)):
                j = (i + 1) % len(pts)
                m.face((f[i], f[j], t[j], t[i]), 0)
            bloco(m, q * .190, -b - .010, .060, .008, .765, .790, U, r=.006, q=.004, idx=0, passo=.01)
        bloco(m, -.190, -b - .008, .048, .007, 1.020, 1.034, U, r=.004, q=.003, idx=1, passo=.01)
        bloco(m, -.195, -b - .012, .030, .006, 1.030, 1.062, U, r=.004, q=.003, idx=1, passo=.01)
        m.superelipsoide((.022, -b - .022, .845), .012, .007, .012, 2, U, 2, 14, 8)
        self._ob(m, "Lapela", [mat("liso", cor, .45), mat("tecido", "F7F2E6", .8), mat("liso", "15131A", .3)])

    def _p_avental(self, cor, texto=None):
        m, y = Malha(), -TOR[1] - .020
        bloco(m, 0, y, .190, .009, .70, 1.06, U, r=.02, q=.006, passo=.04)
        bloco(m, 0, y - .006, .255, .010, .600, .80, {"LowerTorso": .7, "UpperTorso": .3}, r=.03, q=.006, passo=.04)
        bloco(m, 0, y - .018, .120, .008, .745, .835, U, r=.015, q=.006, passo=.04)
        for q in (-1, 1):
            m.caminho([(q * .165, y, 1.05), (q * .175, y + .02, 1.19), (q * .13, .04, 1.245), (q * .02, TOR[1] + .03, 1.16)], [(0, .016), (1, .016)], U, 0, 8, 22, achatar=.4, up=(0, 1, 0))
        self._ob(m, "Avental", [mat("tecido", cor, .8)])
        if texto:
            self._p_letra(texto, 0, .945, .085, "FFFFFF", 0, .032)

    def _p_colete(self, cor, faixa="E8EDF0"):
        a, b = self._aberta(cor, "tecido", lambda t: .035 + .06 * t)
        m = Malha()
        for z in (.80, .93):
            casca(m, a + .010, b + .010, z, z + .045, lambda t: .05, U, linhas=3)
        for q in (-1, 1):
            m.caminho([(q * .185, -b - .010, .93), (q * .18, -b - .012, 1.10), (q * .185, -.05, 1.245), (q * .185, b + .010, 1.10), (q * .185, b + .014, .93)], [(0, .020), (1, .020)], U, 0, 8, 30, achatar=.3, up=(1, 0, 0))
        self._ob(m, "Faixas", [mat("luz", faixa, .4, forca=.35)])

    def _p_jaleco(self):
        a, b = self._aberta("F4F6F7", "tecido", lambda t: .05 + .06 * t ** 2, .64)
        m = Malha()
        m.caminho([(-.10, -b - .01, 1.19), (-.13, -b - .028, 1.05), (0, -b - .05, .95), (.13, -b - .028, 1.05), (.10, -b - .01, 1.19)], [(0, .009), (1, .009)], U, 0, 10, 30)
        m.superelipsoide((.03, -b - .050, .945), .026, .012, .026, 2, U, 1, 18, 10)
        bloco(m, .19, -b - .012, .05, .008, .98, 1.06, U, r=.006, q=.004, idx=2)
        self._ob(m, "Esteto", [mat("liso", "22303A", .4), mat("metal", "CFD3D6", .25), mat("tecido", "E2E8EC", .8)])

    def _p_letra(self, texto, x, z, tam, cor, costas=0, fora=.014, osso="UpperTorso"):
        """Texto bordado no peito ou nas costas, preso ao osso."""
        cu = bpy.data.curves.new("Letra", 'FONT')
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.resolution_u = texto, tam, .003, 'CENTER', 'CENTER', 3
        o = bpy.data.objects.new("Letra", cu)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        s = -1 if costas else 1
        for v in me.vertices:
            v.co = Vector((x + s * v.co.x, -s * (TOR[1] * 1.02 + fora + v.co.z), z + v.co.y))
        me.materials.clear()
        me.materials.append(mat("liso", cor, .5))
        o = bpy.data.objects.new(f"{self.nome}_Letra", me)
        self.col.objects.link(o)
        P0.prender(o, self.rig, {osso: 1.0})

    # ---- cabeca: bones, capacetes, oculos
    def _cx(self, p):
        return P0.mundo(p)

    def _vol(self, m, x, y, z, rx, ry, rz, n=2.6, idx=0):
        r = P0._cab["r"]
        m.superelipsoide(P0.mundo((x, y, z)), rx * r.x, ry * r.y, rz * r.z, n, H, idx, 40, 24)

    def _p_bone(self, cor, aba, texto=None):
        m = Malha()
        self._vol(m, 0, .10, .82, 1.13, 1.16, .50, 2.5, 0)
        self._vol(m, 0, -1.16, .66, .86, .66, .060, 2.4, 1)
        self._vol(m, 0, .10, 1.33, .09, .09, .05, 2, 1)
        self._ob(m, "Bone", [mat("tecido", cor, .8), mat("tecido", aba, .8)])
        if texto:
            r, c = P0._cab["r"], P0._cab["c"]
            self._p_letra(texto, 0, c.z + .95 * r.z, .095, "FFFFFF", 0, r.y * 1.075 - TOR[1] * 1.02 + .004, "Head")

    def _p_capacete_moto(self, cor, faixa):
        m = Malha()
        self._vol(m, 0, .10, .26, 1.30, 1.32, 1.34, 2.8, 0)
        self._vol(m, 0, -.42, .22, 1.10, .92, .44, 2.8, 1)
        for q in (-1, 1):
            self._vol(m, q * .30, .10, .30, .10, 1.36, 1.38, 2.8, 2)
        self._ob(m, "Capacete", [mat("liso", cor, .18), mat("liso", "0E1116", .04), mat("liso", faixa, .25)])

    def _p_capacete_obra(self, cor):
        m = Malha()
        self._vol(m, 0, .02, .90, 1.16, 1.18, .62, 2.3, 0)
        self._vol(m, 0, -.06, .70, 1.34, 1.42, .06, 2.4, 0)
        self._vol(m, 0, .02, .98, .16, 1.12, .62, 2.3, 0)
        self._ob(m, "Capacete", [mat("liso", cor, .3)])

    def _p_touca(self):
        m = Malha()
        self._vol(m, 0, .04, .98, 1.10, 1.12, .34, 3.2, 0)
        for i in range(8):
            a = i * math.pi / 4
            self._vol(m, .55 * math.cos(a), .04 + .55 * math.sin(a), 1.62, .62, .62, .50, 2.1, 0)
        self._ob(m, "Touca", [mat("tecido", "FBFAF6", .9)])

    def _p_oculos(self, lente="0E1014", aro="15161A"):
        m, r = Malha(), P0._cab["r"]
        for s in (-1, 1):
            c = P0.frente(s * .36, .10, .05)
            if lente:
                m.superelipsoide((c.x, c.y - .004, c.z), .068, .010, .050, 4, H, 0, 28, 12)
                m.superelipsoide((c.x, c.y + .003, c.z), .076, .009, .058, 4, H, 1, 28, 12)
            else:                                                     # de grau: so a armacao, para os olhos aparecerem
                volta = [math.radians(a) for a in range(0, 361, 15)]
                quad = lambda v, r: math.copysign(abs(v) ** .5, v) * r
                m.caminho([(c.x + quad(math.cos(a), .074), c.y - .006, c.z + quad(math.sin(a), .058)) for a in volta], [(0, .0065), (1, .0065)], H, 1, 8, 72)
            m.caminho([(s * .160, -r.y * .98, c.z + .02), (s * (r.x + .016), -r.y * .70, c.z + .02), (s * (r.x + .016), .02, c.z + .02)], [(0, .008), (1, .008)], H, 1, 8, 16)
        c = P0.frente(0, .12, .07)
        m.superelipsoide((c.x, c.y, c.z), .022, .009, .010, 3, H, 1, 16, 8)
        self._ob(m, "Oculos", [mat("liso", lente or "0E1014", .06), mat("liso", aro, .3)])

    def _p_fone(self, cor):
        m, r = Malha(), P0._cab["r"]
        z = P0._cab["c"].z
        m.caminho([(-r.x * 1.16, .02, z + .02), (-r.x * 1.25, .02, z + r.z * 1.75), (r.x * 1.25, .02, z + r.z * 1.75), (r.x * 1.16, .02, z + .02)], [(0, .020), (1, .020)], H, 0, 12, 36, up=(0, 1, 0))
        for s in (-1, 1):
            m.superelipsoide((s * (r.x + .040), .02, z), .034, .070, .078, 2.6, H, 0, 28, 16)
            m.superelipsoide((s * (r.x + .066), .02, z), .014, .046, .052, 2.4, H, 1, 24, 12)
        self._ob(m, "Fone", [mat("liso", "17181C", .4), mat("luz", cor, forca=1.2)])

    def _p_bigode(self, cor):
        m = Malha()
        for s in (-1, 1):
            m.caminho([P0.frente(s * .02, -.245, .05), P0.frente(s * .22, -.24, .07), P0.frente(s * .40, -.37, .04)], [(0, .020), (.4, .024), (1, .006)], H, 0, 10, 18, achatar=.7)
        self._ob(m, "Bigode", [mat("liso", cor, .6)])

    def _p_barba(self, cor):
        """Barba cheia que acompanha o queixo; a boca fica livre."""
        m = Malha()
        self._vol(m, 0, -.10, -.86, .94, .98, .30, 2.6, 0)
        for q in (-1, 1):
            self._vol(m, q * .925, -.16, -.30, .095, .46, .80, 2.6, 0)
        self._ob(m, "Barba", [mat("tecido", cor, .9)])

    def _p_chapeu_mago(self, cor):
        m = Malha()
        self._vol(m, 0, .02, .74, 1.62, 1.62, .07, 2.2, 0)
        self._vol(m, 0, .02, .86, 1.12, 1.14, .14, 2.3, 1)
        r = P0._cab["r"].x                                              # cone macio que dobra para tras
        m.caminho([P0.mundo(q) for q in ((0, .02, .84), (0, .06, 1.45), (0, .24, 2.10), (.10, .62, 2.62))], [(0, 1.08 * r), (.35, .70 * r), (.7, .34 * r), (1, .05 * r)], H, 0, 28, 26, up=(0, 1, 0))
        self._ob(m, "Chapeu", [mat("tecido", cor, .85), mat("tecido", "D9B26A", .7)])

    def _p_colar_flor(self):
        m = Malha()
        for i in range(18):
            a = 2 * math.pi * i / 18
            m.superelipsoide((.165 * math.sin(a), -.02 - .175 * math.cos(a), 1.215 - .085 * max(0, math.cos(a))), .034, .034, .028, 2.2, U, i % 3, 14, 10)
        self._ob(m, "ColarFlor", [mat("liso", c, .6) for c in ("FF5A7A", "FFD24A", "FFF6EA")])


# ---- Rosto: olhos com palpebra e iris, sobrancelha marcada. Expressoes contidas, de comedia seca ----------------

def _r(palp=.62, incl=0, sobr=(.40, .43, .36), sobr2=None, boca="reta", px=0.0, pz=0.0, abre=1.0, iris=.078):
    """palp: altura da palpebra (1 = aberta, 0 = meio). sobr: altura da sobrancelha (dentro, meio, fora); sobr2: a do outro lado."""
    return dict(palp=palp, incl=incl, sobr=sobr, sobr2=sobr2 or sobr, tipo=boca, px=px, pz=pz, abre=abre, iris=iris)


CARAS = {
    "neutro": _r(.55),
    "tedio": _r(.18, sobr=(.33, .34, .30), boca="reta"),
    "sarcasmo": _r(.34, sobr=(.30, .31, .27), sobr2=(.42, .52, .42), boca="torto"),
    "sorriso": _r(.60, sobr=(.42, .47, .39), boca="sorriso"),
    "risada": _r(.30, sobr=(.46, .52, .42), boca="risada"),
    "genial": _r(.80, sobr=(.50, .57, .46), boca="torto", iris=.082),
    "surpreso": _r(1.3, sobr=(.58, .64, .52), boca="oh", abre=1.16, iris=.066),
    "chocado": _r(1.4, sobr=(.64, .68, .50), boca="grito", abre=1.28, iris=.050),
    "bravo": _r(.40, -.42, sobr=(.17, .29, .42), boca="dentes"),
    "indignado": _r(.75, -.20, sobr=(.24, .36, .45), sobr2=(.36, .54, .52), boca="fala"),
    "desconfiado": _r(.10, sobr=(.24, .27, .28), sobr2=(.38, .46, .38), boca="reta"),
    "cansado": _r(.02, .22, sobr=(.40, .36, .24), boca="triste"),
    "vergonha": _r(.70, .16, sobr=(.54, .50, .36), boca="amarelo"),
    "falando": _r(.55, sobr=(.40, .45, .37), boca="fala"),
    "dormindo": _r(-1.2, sobr=(.38, .40, .34), boca="sorriso"),
}


def fosco(hexa):
    """Tinta do rosto quase sem brilho: de lado, o reflexo da pele apagava olhos, boca e sobrancelhas."""
    m = mat("liso", hexa, .951)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .02
    return m


class RostoAdulto(Rosto):
    def __init__(self, p):
        super().__init__(p)
        self.preto, self.boca, self.lingua, self.sobr = fosco("15100F"), fosco("4A1418"), fosco("D9615F"), fosco(p.cfg["sobrancelha"])
        P0._cab.update(p.cabeca)

    def _novo(self, m, mt):
        o = super()._novo(m, mt)
        self.p.esticar(o)
        return o

    def desenhar(self, nome, piscar=0, boca=0, olhar=0):
        k = CARAS[nome]
        bco, iris = fosco("F6F2EA"), fosco(self.p.cfg.get("iris", "4A2A16"))
        pele, cz, rx, rz = self.p.pele, .085, .168, .150 * k["abre"]
        for s in (-1, 1):
            alt = k["palp"] * (1 - piscar) - 1.0 * piscar
            c = (alt, k["incl"] * -s)
            if alt > -.95:
                self.elipse(s * .36, cz, rx + .020, rz + .018, self.preto, 1, c if alt < 1 else None)
                self.elipse(s * .36, cz, rx, rz, bco, 2, c if alt < 1 else None)
                ix, iz, ri = s * .36 + k["px"] + olhar, cz + k["pz"] - (.02 if alt < .3 else 0), k["iris"]
                for r, mt, cam in ((ri, iris, 3), (ri * .58, self.preto, 4)):
                    z = 1.12
                    lim = min(1, ((cz + rz * alt) - iz) / (r * z)) if alt < 1 else 1
                    if lim > -.8:
                        self.elipse(ix, iz, r, r * z, mt, cam, (lim, k["incl"] * -s * rz / rx * .9) if lim < 1 else None)
                if alt > .30:
                    self.elipse(ix - .026, iz + min(.030, rz * alt * .35), ri * .24, ri * .26, bco, 5)
            zt = cz + rz * max(-.55, min(1, alt))
            w = rx * math.sqrt(max(.35, 1 - max(-.5, min(.93, alt)) ** 2))
            i = k["incl"] * rz * -1
            self.traco([(s * (.36 - w - .012), zt - .010 - i * .9), (s * .36, zt + (.030 if alt >= 1 else .012)), (s * (.36 + w + .040), zt - .006 + i * .9)], .046, self.preto, 6, .5)      # palpebra
            if alt < .5:
                self.traco([(s * (.36 - w * .8), zt + .070 - i), (s * .36, zt + .095), (s * (.36 + w * .9), zt + .060 + i)], .014, self.sobr, 1, .1)              # dobra
            a, b, c3 = k["sobr"] if s < 0 else k["sobr2"]
            self.traco([(s * .165, a), (s * .33, b), (s * .55, c3)], .082, self.sobr, 2, .45)
        self._boca(k["tipo"], boca)

    def _boca(self, tipo, b):
        """b: abertura de 0 a 1 (fala ou emocao)."""
        z = -.44
        if b > .14 and tipo in ("reta", "torto", "sorriso", "triste", "amarelo", "fala"):
            t = .05 if tipo in ("torto", "sorriso", "amarelo") else 0
            w = .165 + .03 * (1 - b)
            self.boca_aberta([(-w, z + t * .6), (-.05, z + .045), (.05, z + .045), (w, z + t)], [(-w, z + t * .6), (-.09, z - .05 - .15 * b), (.05, z - .06 - .17 * b), (w, z + t)], 1, .20 if b > .35 else 0, 0, .34 if b > .4 else 0)
            return
        if tipo == "reta":
            self.traco([(-.15, z), (0, z + .012), (.15, z - .004)], .040, self.preto, 1, .5)
        elif tipo == "torto":
            self.traco([(-.16, z - .010), (-.02, z - .018), (.12, z + .022), (.215, z + .085)], .042, self.preto, 1, .5)
            self.traco([(.225, z + .12), (.262, z + .085), (.255, z + .035)], .020, self.preto, 1, .2)
        elif tipo == "sorriso":
            self.traco([(-.21, z + .055), (-.10, z - .015), (.06, z - .020), (.21, z + .060)], .042, self.preto, 1, .5)
        elif tipo == "triste":
            self.traco([(-.16, z - .050), (0, z + .020), (.16, z - .055)], .042, self.preto, 1, .5)
        elif tipo == "amarelo":                                     # sorriso sem graca, dentes cerrados
            self.boca_aberta([(-.23, z + .05), (0, z + .045), (.23, z + .06)], [(-.23, z + .05), (-.12, z - .05), (.12, z - .05), (.23, z + .06)], 1, .98, 0, 0)
            self.traco([(-.19, z + .012), (0, z), (.19, z + .016)], .012, self.preto, 4, .5)
        elif tipo == "dentes":
            h = .05 + .10 * b
            self.boca_aberta([(-.22, z), (0, z + .05), (.22, z)], [(-.22, z), (-.17, z - .05 - h), (.17, z - .05 - h), (.22, z)], 1, .36, .22, 0)
        elif tipo == "oh":
            h = .055 + .07 * b
            self.boca_aberta([(-.075, z), (0, z + .055), (.075, z)], [(-.075, z), (-.05, z - h), (.05, z - h), (.075, z)], 1, 0, 0, 0)
        elif tipo == "grito":
            h = .16 + .14 * b
            self.boca_aberta([(-.17, z), (0, z + .085), (.17, z)], [(-.17, z), (-.14, z - h), (.14, z - h), (.17, z)], 1, .15, 0, .36)
        elif tipo == "risada":
            h = .15 + .10 * b
            self.boca_aberta([(-.27, z + .09), (0, z + .05), (.27, z + .10)], [(-.27, z + .09), (-.15, z - h), (.15, z - h), (.27, z + .10)], 1, .26, 0, .4)
        else:
            self.traco([(-.14, z), (0, z + .01), (.14, z)], .040, self.preto, 1, .5)


# ---- Elenco -----------------------------------------------------------------------------------------------------

_CABELO = dict(rug_cabelo=.55,                                                       # degrade baixo nos lados e topete texturizado
    volumes=[(0, .12, .90, 1.035, .98, .26), (0, .58, .30, 1.03, .54, .62), (.955, .22, .50, .085, .70, .40, 3.6), (-.955, .22, .50, .085, .70, .40, 3.6), (0, -.10, 1.08, .86, .86, .24, 2.3), (0, .74, .86, .97, .40, .36)],
    mechas=[([(-.62, .30, 1.10), (-.72, -.60, 1.50), (-.56, -1.18, 1.46), (-.30, -1.22, 1.02)], .082, .7),
            ([(-.30, .30, 1.15), (-.34, -.62, 1.66), (-.12, -1.26, 1.58), (.16, -1.26, 1.06)], .088, .7),
            ([(.05, .30, 1.15), (.06, -.62, 1.72), (.30, -1.24, 1.62), (.56, -1.18, 1.10)], .088, .7),
            ([(.38, .30, 1.12), (.44, -.55, 1.66), (.72, -1.10, 1.50), (.92, -.98, .98)], .082, .7),
            ([(.66, .32, 1.05), (.82, -.35, 1.44), (1.02, -.72, 1.20), (1.06, -.62, .74)], .066, .7),
            ([(-.80, .35, 1.02), (-.96, -.30, 1.34), (-1.02, -.74, 1.10), (-.92, -.86, .82)], .062, .7),
            ([(-.45, .95, .95), (-.45, .50, 1.42), (-.30, .05, 1.48), (-.05, -.30, 1.42)], .078, .6),
            ([(.30, .95, .95), (.34, .50, 1.46), (.50, .05, 1.50), (.70, -.30, 1.32)], .078, .6),
            ([(0, 1.02, .80), (0, .92, 1.28), (.05, .55, 1.40), (.15, .2, 1.40)], .078, .6)])
_SOB = dict(volumes=[(0, .58, .30, 1.03, .54, .62), (.955, .22, .40, .085, .70, .34, 3.6), (-.955, .22, .40, .085, .70, .34, 3.6)], mechas=[])      # o que aparece debaixo de bone e touca
_LUCAS = dict(pele="D9A078", sobrancelha="23140E", cor_cabelo="2E1A12", iris="5A3318", roupa="adulta", **_CABELO)


def _ficha(nome, base=_LUCAS, **k):
    return dict(base, nome=nome, adulto=True, **k)


ELENCO = {}
for _n, _k in {
    # o Lucas de casa: sobrecamisa grafite, moletom creme, cargo e corrente
    "LUCAS": dict(camisa="EFE6D6", manga="31363F", calca="6E6A55", tec_calca="tecido", cargo=1, tenis="F0EDE6", detalhe="E2572B", pecas=[("sobrecamisa", "31363F", "EFE6D6"), "corrente"]),
    "LOJA": dict(camisa="C8352B", manga="C8352B", curta=1, calca="23262E", tec_calca="tecido", tenis="1E2026", detalhe="F3C23C", pecas=[("gola", "F3C23C"), ("avental", "23262E", "LOJÃO"), ("bone", "C8352B", "F3C23C", "L")]),
    "PIZZA": dict(camisa="F4F0E6", manga="D8432C", calca="2B2E36", tec_calca="tecido", tenis="2B2E36", detalhe="F4F0E6", pecas=[("sobrecamisa", "D8432C", "F4F0E6"), ("bone", "D8432C", "F4F0E6", "P")]),
    "MOTO": dict(camisa="3A3D45", manga="1C1D22", calca="2C3440", tenis="3A2A22", detalhe="E8A32B", pecas=[("sobrecamisa", "1C1D22", "3A3D45"), ("capacete_moto", "E8A32B", "15161A")]),
    "FUT": dict(camisa="F2C22E", manga="F2C22E", curta=1, shorts=1, meia="1F5FA8", calca="1F5FA8", tec_calca="malha", tenis="E9502C", detalhe="1E8A4C", pecas=[("letra", "10", 0, .97, .20, "1E8A4C"), ("letra", "10", 0, .96, .34, "1E8A4C", 1)]),
    "FUT2": dict(camisa="2E5FC2", manga="2E5FC2", curta=1, shorts=1, meia="F4F4F4", calca="F4F4F4", tec_calca="malha", tenis="15171C", detalhe="F4F4F4", pecas=[("letra", "7", 0, .97, .20, "FFFFFF"), ("letra", "7", 0, .96, .34, "FFFFFF", 1)]),
    "SOCIAL": dict(camisa="A9C4E2", manga="A9C4E2", calca="3A4254", tec_calca="tecido", tenis="4A2E20", detalhe="6B4630", sola="2A1C16", pecas=[("gola", "A9C4E2")]),
    "SOCIAL2": dict(camisa="6E2436", manga="6E2436", calca="1F2026", tec_calca="tecido", tenis="1B1B1F", detalhe="3A3A40", sola="101014", pecas=[("gola", "6E2436"), ("oculos", None, "1B1B1F")]),
    "EMPRESA": dict(camisa="F5F3EE", manga="222B45", calca="222B45", tec_calca="tecido", tenis="17171B", detalhe="2A2A30", sola="0E0E12", pecas=[("terno", "222B45"), ("gola", "F5F3EE", 0), ("gravata", "C23A34")]),
    "CHEF": dict(camisa="F7F6F1", manga="F7F6F1", calca="3B3E46", tec_calca="tecido", tenis="1E1F24", detalhe="C23A34", pecas=[("gola", "F7F6F1", 0), ("avental", "C23A34"), "touca"]),
    "OBRA": dict(camisa="8C98A4", manga="8C98A4", curta=1, calca="4A5A74", tenis="A06A34", detalhe="3A2A20", sola="3A2A20", pecas=[("colete", "F07A1E"), ("capacete_obra", "F5C32C")]),
    "MEDICO": dict(camisa="4FA6A0", manga="F4F6F7", calca="4FA6A0", tec_calca="tecido", tenis="F4F6F7", detalhe="4FA6A0", pecas=["jaleco"]),
    "DJ": dict(camisa="1B1B22", manga="6B3FA8", calca="22242C", tec_calca="tecido", cargo=1, tenis="F4F0E6", detalhe="35D0C4", pecas=[("sobrecamisa", "6B3FA8", "1B1B22"), ("fone", "35D0C4"), ("oculos",)]),
    "PRAIA": dict(sem_camisa=1, shorts=1, camisa="D9A078", manga="D9A078", meia="D9A078", calca="F0653A", tec_calca="tecido", tenis="2B8C8A", detalhe="F4F0E6", pecas=[("oculos",)]),
    "PRAIA2": dict(camisa="1F9C97", manga="1F9C97", curta=1, shorts=1, meia="D9A078", calca="F2D9A8", tec_calca="tecido", tenis="8A5A3A", detalhe="F7C948", pecas=[("gola", "1F9C97"), "colar_flor", ("oculos",)]),
    "MOLETOM": dict(camisa="4C5A8C", manga="4C5A8C", tec_manga="malha", calca="8B8F98", tec_calca="malha", tenis="F0EDE6", detalhe="E8EDF5", pecas=[("capuz", "4C5A8C"), ("bolso", "4C5A8C")]),
    "MOLETOM2": dict(camisa="3E7A56", manga="3E7A56", tec_manga="malha", calca="2A2C33", tec_calca="malha", tenis="D8D2C6", detalhe="F1E9D8", pecas=[("capuz", "3E7A56"), ("bolso", "3E7A56"), ("bone", "2A2C33", "2A2C33")]),
}.items():
    _cob = any((q if isinstance(q, str) else q[0]) in ("bone", "touca", "capacete_obra", "capacete_moto") for q in _k.get("pecas", ()))
    ELENCO[_n] = _ficha(_n, corte="coberto" if _cob else "franja", **{**(_SOB if _cob else {}), **_k})
ELENCO["CHEFE"] = dict(nome="CHEFE", corte="calvo", adulto=True, pele="C98A66", sobrancelha="3A2C24", cor_cabelo="4A3A30", iris="3A2A1E", roupa="adulta", gordo=1.16, barriga=1, camisa="E9E2CF", manga="E9E2CF", curta=1,
                       calca="5A4634", tec_calca="tecido", tenis="2E1F18", detalhe="B8863A", sola="1C130F", cinto="2A1A12", volumes=[(.985, .18, .10, .10, .60, .40), (-.985, .18, .10, .10, .60, .40), (0, .72, .05, .98, .36, .46)], mechas=[],
                       pecas=[("gola", "E9E2CF", 0), ("gravata", "2F6B5A"), ("bigode", "4A3A30")])
# gente da cidade: vizinhos adultos, com cores e cabelos proprios
ELENCO["VENDEDORA"] = dict(nome="VENDEDORA", corte="coque", adulto=True, pele="8E5A3C", sobrancelha="1C120D", cor_cabelo="1E120D", iris="2A170E", roupa="adulta", camisa="F5F3EE", manga="8A2F4A", calca="2A2630", tec_calca="tecido", tenis="1B1B1F", detalhe="3A3A40",
                           volumes=[(0, .06, .88, 1.08, 1.10, .36), (0, .55, .20, 1.10, .66, .86), (1.02, .16, .0, .16, .60, .92), (-1.02, .16, .0, .16, .60, .92), (0, .70, 1.30, .50, .50, .46, 2.1)], mechas=[],
                           pecas=[("terno", "8A2F4A"), ("gola", "F5F3EE", 0)])
ELENCO["GARCOM"] = dict(nome="GARCOM", corte="curto", adulto=True, pele="E8B690", sobrancelha="6A4424", cor_cabelo="8A5A30", iris="3F5A4A", roupa="adulta", camisa="F7F5EF", manga="F7F5EF", calca="1D1D22", tec_calca="tecido", tenis="15151A", detalhe="2A2A30",
                        volumes=[(0, .04, .88, 1.06, 1.08, .34), (0, .50, .30, 1.07, .70, .72)], mechas=[([(-.5, 0, 1.1), (-.1, -1.0, 1.45), (.5, -1.2, 1.2), (.9, -.95, .7)], .08, .7), ([(-.6, .1, 1.1), (-.6, -.8, 1.4), (-.1, -1.2, 1.3), (.4, -1.15, .9)], .08, .7)],
                        pecas=[("gola", "F7F5EF", 0), ("gravata", "15151A"), ("avental", "15151A")])
figurino.FICHAS.update(ELENCO)


class AtorAdulto:
    """Mesma interface de cena_aprovacao.Ator. Clones da mesma ficha dividem malhas e rostos: so o esqueleto e proprio."""
    def __init__(self, ficha, nome, fichas):
        self.familia = ficha
        self.g = fichas.setdefault(ficha, dict(rostos={}, base=None))
        if self.g["base"] is None:
            self.p = self.g["base"] = self._molde()[0](figurino.FICHAS[ficha])
        else:
            self.p = _copia(self.g["base"], nome)
        self.rig, self.objs, self.ultimo = self.p.rig, [], None

    humanoide, chave = Ator.humanoide, Ator.chave

    @staticmethod
    def _molde():
        if malha.LEVE:
            from . import avatar, blocos
            return (avatar.Avatar, avatar.RostoAvatar) if malha.LEVE == "rico" else (blocos.Bloco, blocos.RostoBloco)
        return Adulto, RostoAdulto

    def rosto(self, nome, **k):
        self.ultimo = (nome, *sorted(k.items()))
        if self.ultimo not in self.g["rostos"]:
            r = self._molde()[1](self.g["base"])
            r.desenhar(nome, **k)
            self.g["rostos"][self.ultimo] = r.objs
        self.objs = self.g["rostos"][self.ultimo]


class _copia:
    def __init__(self, b, nome):
        self.nome, self.cfg, self.B, self.pele, self.gordo = nome, b.cfg, b.B, b.pele, b.gordo
        self.col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(self.col)
        self.rig = b.rig.copy()
        self.rig.name = nome + "_Rig"
        self.rig.animation_data_clear()
        self.col.objects.link(self.rig)
        for o in b.col.objects:
            if o.type == 'MESH' and "_Rosto_" not in o.name:
                q = o.copy()
                self.col.objects.link(q)
                q.parent = self.rig
                for m in q.modifiers:
                    if m.type == 'ARMATURE':
                        m.object = self.rig

    posar, ponto = Personagem.posar, Personagem.ponto
