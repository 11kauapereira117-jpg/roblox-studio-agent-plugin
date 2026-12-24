"""Pessoas de proporcao real (perfil ARKIDIA HORROR): malhas Rocketbox (MIT) de biblioteca/gente, no mesmo esqueleto dos outros atores.

O rosto e a propria malha deformada por expressoes; cada combinacao usada vira um rosto do rosto.glb, com as normais iguais as do pescoco."""
import os

import bpy
import numpy as np
from mathutils import Vector

from . import figurino
from .adulto import AtorAdulto

PASTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "gente")


def _r(**k):
    """Nome sem lado vale para os dois lados."""
    return k


# expressao: pesos das formas; as assimetricas dao vida
CARAS = {
    "neutro": _r(BrowInnerUp=.05),
    "sorriso": _r(MouthSmile=1.0, CheekSquint=.8, EyeSquint=.3, BrowInnerUp=.35, BrowOuterUp=.25, JawOpen=.06),
    "surpreso": _r(BrowInnerUp=.8, BrowOuterUp=.8, EyeWide=.8, JawOpen=.22),
    "chocado": _r(BrowInnerUp=1, BrowOuterUp=.55, EyeWide=1, JawOpen=.62, MouthStretch=.7, MouthFrown=.35, MouthLowerDown=.5),
    "medo": _r(BrowInnerUp=1, BrowDown=.25, EyeWide=1, JawOpen=.20, MouthStretch=.75, MouthFrown=.5, MouthLowerDown=.35),
    "grito": _r(BrowInnerUp=.75, BrowDown=.5, EyeWide=.7, JawOpen=.95, MouthStretch=.55, MouthUpperUp=.6, MouthLowerDown=.7, NoseSneer=.5),
    "bravo": _r(BrowDown=1, NoseSneer=.7, EyeSquint=.35, MouthFrown=.5, MouthUpperUp=.35, JawOpen=.12),
    "esforco": _r(BrowDown=.85, BrowInnerUp=.5, NoseSneer=.7, CheekSquint=.7, EyeSquint=.3, MouthStretch=.9, MouthUpperUp=.5, MouthLowerDown=.7, JawOpen=.16),
    "triste": _r(BrowInnerUp=1, BrowDown=.2, MouthFrown=.85, MouthShrugLower=.5, EyeSquint=.3),
    "desconfiado": _r(BrowDown=.55, EyeSquint=.55, MouthFrown=.3, BrowOuterUpRight=.6),
    "falando": _r(BrowInnerUp=.2, JawOpen=.10),
    "vidrado": _r(EyeWide=.75, MouthSmile=.35),
}
CARAS |= {"tedio": CARAS["neutro"], "sarcasmo": CARAS["desconfiado"], "risada": CARAS["sorriso"] | {"JawOpen": .4}, "indignado": CARAS["bravo"], "cansado": CARAS["triste"], "vergonha": CARAS["triste"], "genial": CARAS["surpreso"]}
ELENCO = {"LUCAS_R": dict(arquivo="lucas", escala=.97), "PAI_R": dict(arquivo="pai", escala=1.02, sem_mechas=1), "MENINO_R": dict(arquivo="menino", escala=.86), "MENINA_R": dict(arquivo="menina", escala=.84)}
figurino.FICHAS.update({n: dict(nome=n, gente=True, adulto=True, **k) for n, k in ELENCO.items()})


def material(nome, parte, pele=False):
    m = bpy.data.materials.new(f"gente_{nome}_{parte}")
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ext = "png" if parte == "opacity" else "jpg"
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f"{PASTA}/{nome}_{parte}_color.{ext}", check_existing=True)
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = .52 if pele else .82, .35 if pele else .2
    if parte == "opacity":
        nt.links.new(t.outputs[1], p.inputs["Alpha"])
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 1.0, .02
        return m
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f"{PASTA}/{nome}_{parte}_normal.jpg", check_existing=True)
    t.image.colorspace_settings.name = 'Non-Color'
    q = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t.outputs[0], q.inputs["Color"])
    nt.links.new(q.outputs[0], p.inputs["Normal"])
    return m


class Corpo:
    """Malha separada em corpo (com esqueleto) e cabeca (rigida, trocada por expressao)."""
    def __init__(self, cfg, nome):
        self.cfg, self.nome, self.gordo = cfg, nome, 1.0
        z = np.load(f"{PASTA}/{cfg['arquivo']}.npz")
        self.v, self.tot, self.mi, self.li, self.uv = z["v"].astype(np.float64), z["tot"], z["mi"], z["li"], z["uv"].reshape(-1, 2)
        self.pesos, self.ossos = z["pesos"].astype(np.float32), [str(x) for x in z["ossos"]]
        self.delta = dict(zip([str(x) for x in z["formas"]], z["delta"].astype(np.float64)))
        mats = [str(x) for x in z["mats"]]
        if cfg.get("sem_mechas"):                                      # so o cabelo pintado na malha: as laminas soltas ficavam escuras
            q = self.mi != mats.index("opacity")
            k = np.repeat(q, self.tot)
            self.tot, self.mi, self.li, self.uv = self.tot[q], self.mi[q], self.li[k], self.uv[k]
        self.ini = np.cumsum(self.tot) - self.tot
        self.dono = np.repeat(np.arange(len(self.tot)), self.tot)
        so_cab = self.pesos[:, self.ossos.index("Head")] > .995
        self.f_cab = np.minimum.reduceat(so_cab[self.li], self.ini)
        livre = so_cab.copy()                                          # a borda com o corpo nao se mexe: sem fresta no pescoco
        livre[np.unique(self.li[~self.f_cab[self.dono]])] = False
        self.delta = {k: d * livre[:, None] for k, d in self.delta.items()}
        if "opacity" in mats:                                          # vira para fora toda lamina de cabelo: a de costas saia preta ou brilhando
            q = np.flatnonzero((self.mi == mats.index("opacity")) & (self.tot == 3))
            i = self.ini[q][:, None] + np.arange(3)
            P = self.v[self.li[i]]
            m = P.mean(1)
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            i = i[(n * (m - (m.mean(0) - (0, 0, .06)))).sum(1) < 0]
            self.li[i], self.uv[i] = self.li[i[:, ::-1]], self.uv[i[:, ::-1]]
        self.mechas = np.unique(self.li[(self.mi == mats.index("opacity"))[self.dono]]) if "opacity" in mats else np.zeros(0, int)
        self.mats = [material(cfg["arquivo"], q, q == "head") for q in mats]
        self.col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(self.col)
        arm = bpy.data.armatures.new(nome + "_Rig")
        self.rig = bpy.data.objects.new(nome + "_Rig", arm)
        self.col.objects.link(self.rig)
        J = dict(zip(self.ossos, z["juntas"]))
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        for o in self.ossos:
            b = arm.edit_bones.new(o)
            b.head = J[o]
            filho = {"UpperArm": "LowerArm", "LowerArm": "Hand", "UpperLeg": "LowerLeg", "LowerLeg": "Foot"}
            f = next((o.replace(a, c) for a, c in filho.items() if a in o), None)
            b.tail = J[f] if f else Vector(J[o]) + Vector((0, 0, .15 if o in ("LowerTorso", "UpperTorso", "Head") else -.08))
            b.align_roll((0, -1, 0))
        for o in self.ossos[1:]:
            arm.edit_bones[o].parent = arm.edit_bones["LowerTorso" if o in ("UpperTorso",) or "UpperLeg" in o else "UpperTorso" if o == "Head" or "UpperArm" in o else o.replace("LowerArm", "UpperArm").replace("Hand", "LowerArm").replace("LowerLeg", "UpperLeg").replace("Foot", "LowerLeg")]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rig.rotation_mode = 'XYZ'
        self.B = {b.name: b.matrix_local.to_3x3() for b in arm.bones}
        o = self.malha(nome + "_Corpo", self.v, ~self.f_cab)
        for i, q in enumerate(self.ossos):
            g = o.vertex_groups.new(name=q)
            for j, k in enumerate(self.usados):
                if self.pesos[k, i] > .004:
                    g.add([j], float(self.pesos[k, i]), 'REPLACE')
        o.parent = self.rig
        o.modifiers.new("Rig", 'ARMATURE').object = self.rig

    def normais(self, v):
        """Media por vertice, com o corpo inteiro: a emenda entre cabeca e corpo nao aparece."""
        a, b, c = v[self.li[self.ini]], v[self.li[self.ini + 1]], v[self.li[self.ini + 2]]
        nf = np.cross(b - a, c - a)
        n = np.zeros_like(v)
        np.add.at(n, self.li, nf[self.dono])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        q = self.mechas                                                # laminas de cabelo dobradas anulavam a normal e brilhavam: normal da cabeca
        if len(q):
            r = v[q] - (v[self.li[self.f_cab[self.dono]]].max(0) * (0, 0, 1) + v[q].mean(0) * (1, 1, 0) - (0, 0, .13))
            n[q] = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
        return n

    def malha(self, nome, v, faces):
        q = faces[self.dono]
        li, tot, mi = self.li[q], self.tot[faces], self.mi[faces]
        self.usados, inv = np.unique(li, return_inverse=True)
        me = bpy.data.meshes.new(nome)
        me.vertices.add(len(self.usados)), me.loops.add(len(li)), me.polygons.add(len(tot))
        me.vertices.foreach_set("co", v[self.usados].astype(np.float32).ravel())
        me.loops.foreach_set("vertex_index", inv.astype(np.int32))
        me.polygons.foreach_set("loop_start", (np.cumsum(tot) - tot).astype(np.int32))
        us = np.unique(mi)
        for i in us:
            me.materials.append(self.mats[i])
        me.polygons.foreach_set("material_index", np.searchsorted(us, mi).astype(np.int32))
        me.update(calc_edges=True)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", self.uv[q].ravel())
        me.shade_smooth()
        me.normals_split_custom_set(self.normais(v)[li].astype(np.float32))
        o = bpy.data.objects.new(nome, me)
        self.col.objects.link(o)
        return o

    posar, ponto = figurino.Personagem.posar, figurino.Personagem.ponto


class Pessoa(AtorAdulto):
    def __new__(cls, ficha, nome, familias):
        if figurino.FICHAS[ficha]["gente"] == "estilo":                 # pessoas estilizadas (estilizado.py)
            from .estilizado import PessoaE
            return PessoaE(ficha, nome, familias)
        return object.__new__(cls)

    def __init__(self, ficha, nome, familias):
        self.familia = nome
        self.p = Corpo(figurino.FICHAS[ficha], nome)
        self.rig, self.objs, self.ultimo, self.feitos = self.p.rig, [], None, {}

    def pesos(self, nome, piscar=0, boca=0, olhar=0):
        w = {}

        def soma(k, x):
            for q in ([k] if k in self.p.delta else [k + "Left", k + "Right"]):
                w[q] = w.get(q, 0) + x
        for k, x in CARAS[nome].items():
            soma(k, x)
        if boca:
            w["JawOpen"] = max(w.get("JawOpen", 0), .55 * boca) if "JawOpen" in w else .55 * boca
            soma("MouthFunnel", .25 * boca)
        if piscar:
            for l in ("Left", "Right"):
                w["EyeWide" + l] = w.get("EyeWide" + l, 0) * (1 - piscar)
                w["EyeSquint" + l] = w.get("EyeSquint" + l, 0) * (1 - piscar)
                w["EyeBlink" + l] = piscar
        o = max(-1, min(1, olhar * 8))                                # + olha para a esquerda dele
        if o:
            for k, x in (("EyeLookOutLeft", o), ("EyeLookInRight", o), ("EyeLookInLeft", -o), ("EyeLookOutRight", -o)):
                w[k] = max(0, x)
        return w

    def rosto(self, nome, **k):
        self.ultimo = (nome, *sorted(k.items()))
        if self.ultimo not in self.feitos:
            v = self.p.v.copy()
            for q, x in self.pesos(nome, **k).items():
                v += self.p.delta[q] * x
            o = self.p.malha(f"{self.p.nome}_Rosto_{len(self.feitos)}", v, self.p.f_cab)
            o["pronto"] = 1
            self.feitos[self.ultimo] = [o]
        self.objs = self.feitos[self.ultimo]
