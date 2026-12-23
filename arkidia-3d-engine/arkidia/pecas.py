"""Kit de cenario: materiais procedurais e pecas chanfradas reutilizaveis (geometria propria, sem licenca de terceiros).

Convencao: metros, frente = -Y. Toda peca aceita `pai` (um vazio) para girar ou mover o conjunto."""
import json
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import malha
from .estudio import cor

_mats = {}


def leve():
    return malha.LEVE


def limpar():
    _mats.clear()


# ---- Materiais ------------------------------------------------------------------------

def _no(nt, tipo, **k):
    n = nt.nodes.new("ShaderNode" + tipo)
    for a, v in k.items():
        setattr(n, a, v)
    return n


def _mistura(nt, fac, a, b, modo='MIX'):
    m = _no(nt, "Mix", data_type='RGBA', blend_type=modo)
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, m.inputs[i])
        else:
            m.inputs[i].default_value = v
    return m.outputs[2]


def _ruido(nt, vec, escala, det=4, esticar=None):
    n = _no(nt, "TexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = escala, det
    if esticar:
        mp = _no(nt, "Mapping")
        mp.inputs["Scale"].default_value = esticar
        nt.links.new(vec, mp.inputs[0])
        vec = mp.outputs[0]
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs[0]


def _faixa(nt, fac, *paradas):
    r = _no(nt, "ValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(paradas):
        e.new(.5)
    for q, (p, c) in zip(e, paradas):
        q.position, q.color = p, c if len(c) == 4 else (*c, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def _tom(c, k):
    return tuple(min(1, v * k) for v in c[:3]) + (1,)


def mat(tipo, hexa="FFFFFF", rug=.6, esc=1.0, hexb=None, forca=1.0):
    """tipo: liso, tecido, canelado, jeans, malha, pele, madeira, tijolo, reboco, laje, asfalto, metal, vidro, luz, listras, folha."""
    chave = (tipo, hexa, rug, esc, hexb, forca)
    if chave in _mats:
        return _mats[chave]
    m = _mats[chave] = bpy.data.materials.new(f"{tipo}_{hexa}")
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    c = cor(hexa)
    p.inputs["Base Color"].default_value = m.diffuse_color = c
    p.inputs["Roughness"].default_value = rug
    p.inputs["Specular IOR Level"].default_value = .4
    if tipo == "luz":
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = c, forca
        return m
    if malha.LEVE and tipo != "listras":                               # cor chapada: um calculo por ponto, sem ruido nem relevo
        p.inputs["Roughness"].default_value = .35 if tipo == "metal" else .12 if tipo == "vidro" else max(rug, .55)
        return m
    tc = _no(nt, "TexCoord")
    ob = tc.outputs["Object"]
    altura, dist, alt_f = None, .004, .5
    if tipo == "metal":
        p.inputs["Metallic"].default_value = .9
    if tipo == "vidro":
        p.inputs["Transmission Weight"].default_value, p.inputs["Roughness"].default_value = .85, .05
        return m
    if tipo == "pele":
        p.inputs["Subsurface Weight"].default_value = .22
        p.inputs["Subsurface Radius"].default_value = (.9, .32, .18)
        p.inputs["Subsurface Scale"].default_value = .06
    if tipo in ("liso", "pele", "metal", "folha"):
        base = _mistura(nt, _ruido(nt, ob, 2.2 * esc, 3), _tom(c, .86), _tom(c, 1.10))
        nt.links.new(base, p.inputs["Base Color"])
        altura, dist, alt_f = _ruido(nt, ob, 60 * esc, 2), .0015, .18
    elif tipo in ("tecido", "jeans", "malha"):
        g = _ruido(nt, ob, 5 * esc, 5)
        base = _mistura(nt, g, _tom(c, .74), _tom(c, 1.18))
        k = (420, 420, 60) if tipo == "jeans" else (260, 260, 260)
        fio = _ruido(nt, ob, 1, 1, k)
        base = _mistura(nt, .38 if tipo == "jeans" else .16, base, _faixa(nt, fio, (.35, (0, 0, 0)), (.7, (1, 1, 1))), 'SOFT_LIGHT')
        nt.links.new(base, p.inputs["Base Color"])
        p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = .25, .5
        dobra = _ruido(nt, ob, 7, 2, (1, 1, 2.2))
        s = _no(nt, "Math", operation='MULTIPLY_ADD')
        nt.links.new(fio, s.inputs[0])
        s.inputs[1].default_value = .10
        nt.links.new(dobra, s.inputs[2])
        altura, dist, alt_f = s.outputs[0], .016, .55
    elif tipo == "canelado":
        w = _no(nt, "TexWave", wave_type='BANDS', bands_direction='DIAGONAL')
        mp = _no(nt, "Mapping")
        mp.inputs["Scale"].default_value = (1, 1, 0)
        nt.links.new(ob, mp.inputs[0])
        nt.links.new(mp.outputs[0], w.inputs["Vector"])
        w.inputs["Scale"].default_value = 26 * esc
        nt.links.new(_mistura(nt, w.outputs[1], _tom(c, .55), _tom(c, 1.1)), p.inputs["Base Color"])
        altura, dist, alt_f = w.outputs[1], .006, .8
    elif tipo == "madeira":
        g = _ruido(nt, ob, 3 * esc, 6, (9, 9, .8) if forca == 1 else (.8, 9, 9) if forca == 2 else (9, .8, 9))
        base = _faixa(nt, g, (.30, _tom(c, .55)), (.48, c), (.62, _tom(c, .82)), (.75, _tom(c, 1.2)))
        nt.links.new(base, p.inputs["Base Color"])
        altura, dist, alt_f = g, .004, .45
    elif tipo in ("tijolo", "laje", "tabua"):
        sep, com = _no(nt, "SeparateXYZ"), _no(nt, "CombineXYZ")
        nt.links.new(ob, sep.inputs[0])
        if tipo == "tijolo":
            s = _no(nt, "Math", operation='ADD')
            nt.links.new(sep.outputs[0], s.inputs[0])
            nt.links.new(sep.outputs[1], s.inputs[1])
            nt.links.new(s.outputs[0], com.inputs[0])
            nt.links.new(sep.outputs[2], com.inputs[1])
        else:
            nt.links.new(sep.outputs[1 if tipo == "tabua" else 0], com.inputs[0])
            nt.links.new(sep.outputs[0 if tipo == "tabua" else 1], com.inputs[1])
        b = _no(nt, "TexBrick")
        larg, alt, junta = {"tijolo": (.30, .105, .010), "laje": (.62, .62, .010), "tabua": (1.5, .16, .004)}[tipo]
        for k, v in (("Scale", 1), ("Brick Width", larg * esc), ("Row Height", alt * esc), ("Mortar Size", junta),
                     ("Mortar Smooth", .3), ("Bias", 0), ("Color1", _tom(c, .74)), ("Color2", _tom(c, 1.16)),
                     ("Mortar", cor(hexb) if hexb else _tom(c, .42))):
            b.inputs[k].default_value = v
        if tipo == "laje":
            b.offset = 0
        nt.links.new(com.outputs[0], b.inputs[0])
        suj = _ruido(nt, ob, 1.3, 6)
        base = _mistura(nt, .55, b.outputs[0], _faixa(nt, suj, (.32, (.28, .26, .24)), (.62, (.62, .62, .62))), 'SOFT_LIGHT')
        if tipo == "tabua":
            v = _ruido(nt, ob, 2.5, 5, (10, .7, 1))
            base = _mistura(nt, .5, base, _faixa(nt, v, (.3, (.22, .2, .18)), (.7, (.72, .7, .68))), 'SOFT_LIGHT')
        nt.links.new(base, p.inputs["Base Color"])
        inv = _no(nt, "Math", operation='SUBTRACT')
        inv.inputs[0].default_value = 1
        nt.links.new(b.outputs[1], inv.inputs[1])
        altura, dist, alt_f = inv.outputs[0], .012 if tipo == "tijolo" else .005, .9
        r = _faixa(nt, suj, (.35, (rug * .55,) * 3), (.65, (rug,) * 3))
        nt.links.new(r, p.inputs["Roughness"])
    elif tipo in ("reboco", "asfalto"):
        g = _ruido(nt, ob, (1.6 if tipo == "reboco" else 2.2) * esc, 8)
        d = cor(hexb) if hexb else _tom(c, .66)
        nt.links.new(_faixa(nt, g, (.34, d), (.52, c), (.75, _tom(c, 1.12))), p.inputs["Base Color"])
        altura, dist, alt_f = _ruido(nt, ob, 16 if tipo == "reboco" else 70, 5), .012, .45
    elif tipo == "listras":
        sep = _no(nt, "SeparateXYZ")
        nt.links.new(ob, sep.inputs[0])
        s = _no(nt, "Math", operation='MULTIPLY')
        nt.links.new(sep.outputs[0], s.inputs[0])
        s.inputs[1].default_value = 1 / (.22 * esc)
        f = _no(nt, "Math", operation='FRACT')
        nt.links.new(s.outputs[0], f.inputs[0])
        g = _no(nt, "Math", operation='GREATER_THAN')
        nt.links.new(f.outputs[0], g.inputs[0])
        nt.links.new(_mistura(nt, g.outputs[0], c, cor(hexb or "F3E8D2")), p.inputs["Base Color"])
        altura, dist, alt_f = _ruido(nt, ob, 90, 2), .002, .4
    if altura is not None:
        bu = _no(nt, "Bump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = alt_f, dist
        nt.links.new(altura, bu.inputs["Height"])
        nt.links.new(bu.outputs["Normal"], p.inputs["Normal"])
    return m


# ---- Pecas basicas ----------------------------------------------------------------------

class Kit:
    """Cria pecas dentro de uma colecao."""

    def __init__(self, nome, pai=None):
        self.col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(self.col)
        self.pai = pai

    def grupo(self, loc=(0, 0, 0), giro=0, escala=1):
        o = bpy.data.objects.new("Grupo", None)
        o.location, o.rotation_euler.z, o.scale = loc, math.radians(giro), (escala,) * 3
        o.parent = self.pai
        self.col.objects.link(o)
        return o

    def dentro(self, vazio):
        k = Kit.__new__(Kit)
        k.col, k.pai = self.col, vazio
        return k

    def por(self, nome, bm, m, loc=(0, 0, 0), rot=(0, 0, 0), liso=35):
        me = bpy.data.meshes.new(nome)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for q in m if isinstance(m, (list, tuple)) else [m]:
            me.materials.append(q)
        me.shade_smooth()
        if liso:
            me.set_sharp_from_angle(angle=math.radians(liso))
        o = bpy.data.objects.new(nome, me)
        o.location, o.rotation_euler, o.parent = loc, [math.radians(g) for g in rot], self.pai
        self.col.objects.link(o)
        return o

    def caixa(self, c, d, m, ch=.012, rot=(0, 0, 0), seg=3, topo=1.0):
        """Caixa chanfrada: centro c, dimensoes d. topo < 1 afina em cima."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            k = topo if v.co.z > 0 else 1
            v.co = Vector((v.co.x * d[0] * k, v.co.y * d[1] * k, v.co.z * d[2]))
        if malha.LEVE:
            ch, seg = 0 if ch < .02 or min(d) < .05 else ch, 1
        ch = min(ch, min(d) * .45)
        if ch > 0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=ch, segments=seg, profile=.5, affect='EDGES')
        return self.por("Caixa", bm, m, c, rot, liso=50)

    def cilindro(self, c, r, h, m, r2=None, ch=.006, rot=(0, 0, 0), lados=32):
        if malha.LEVE:
            ch, lados = 0, min(lados, 14)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r, radius2=r if r2 is None else r2, depth=h)
        if ch:
            ed = [e for e in bm.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)]
            bmesh.ops.bevel(bm, geom=ed, offset=min(ch, r * .4, h * .4), segments=2, profile=.5, affect='EDGES')
        return self.por("Cilindro", bm, m, c, rot)

    def bola(self, c, r, m, amassar=0, semente=0, sub=3):
        sub = min(sub, 1 if (r if isinstance(r, (int, float)) else max(r)) < .22 else 2) if malha.LEVE else sub
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        rnd = random.Random(semente)
        fs = [(rnd.uniform(1, 3), rnd.uniform(0, 6)) for _ in range(3)]
        e = (r, r, r) if isinstance(r, (int, float)) else r
        for v in bm.verts:
            k = 1 + amassar * sum(math.sin(v.co[i] * f + q) for i, (f, q) in enumerate(fs)) / 3
            v.co = Vector(v.co[i] * e[i] * k for i in range(3))
        return self.por("Bola", bm, m, c, liso=0)

    def tubo(self, pts, r, m, fechado=False, lados=5, suave=True):
        lados = min(lados, 1) if malha.LEVE else lados
        cu = bpy.data.curves.new("Tubo", 'CURVE')
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', r, lados, True
        s = cu.splines.new('BEZIER' if suave else 'POLY')
        q = s.bezier_points if suave else s.points
        q.add(len(pts) - 1)
        for a, p in zip(q, pts):
            if suave:
                a.co, a.handle_left_type, a.handle_right_type = p, 'AUTO', 'AUTO'
            else:
                a.co = (*p, 1)
        s.use_cyclic_u = fechado
        cu.materials.append(m)
        o = bpy.data.objects.new("Tubo", cu)
        o.parent = self.pai
        self.col.objects.link(o)
        return o

    def anel(self, c, R, r, m, rot=(0, 0, 0)):
        o = self.tubo([(R * math.cos(a), R * math.sin(a), 0) for a in (i * math.pi / 8 for i in range(16))], r, m, True)
        o.location, o.rotation_euler = c, [math.radians(g) for g in rot]
        return o

    def folha(self, pts, m, espessura=.004):
        """Lamina: lista de linhas de pontos (grade)."""
        bm = bmesh.new()
        g = [[bm.verts.new(p) for p in l] for l in pts]
        for a, b in zip(g, g[1:]):
            for i in range(len(a) - 1):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        o = self.por("Lamina", bm, m, liso=0)
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness = espessura
        return o

    def texto(self, t, c, tam, m, rot=(90, 0, 0), prof=.012):
        cu = bpy.data.curves.new("Texto", 'FONT')
        cu.body, cu.size, cu.extrude, cu.bevel_depth = t, tam, prof, .002
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'
        cu.materials.append(m)
        o = bpy.data.objects.new("Texto", cu)
        o.location, o.rotation_euler, o.parent = c, [math.radians(g) for g in rot], self.pai
        self.col.objects.link(o)
        return o

    def luz(self, tipo, en, hexa, loc, alvo=None, **k):
        d = bpy.data.lights.new("Luz", tipo)
        d.energy, d.color = en, cor(hexa)[:3]
        for a, v in k.items():
            setattr(d, a, v)
        o = bpy.data.objects.new("Luz", d)
        o.location, o.parent = loc, self.pai
        if alvo is not None:
            o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        self.col.objects.link(o)
        return o

    # ---- Conjuntos -----------------------------------------------------------------------
    def janela(self, c, w, h, moldura, vidro, cortina=None, flores=None, folhas=(2, 2), arco=False):
        """Janela na parede cuja face externa esta em y = c[1] (olhando para -Y)."""
        x, y, z = c
        self.caixa((x, y + .02, z), (w, .02, h), vidro, 0)
        t = .055
        for s in (-1, 1):
            self.caixa((x + s * (w / 2 + t / 2), y - .02, z), (t, .10, h + 2 * t), moldura)
            self.caixa((x, y - .02, z + s * (h / 2 + t / 2)), (w, .10, t), moldura)
        for i in range(1, folhas[0]):
            self.caixa((x - w / 2 + w * i / folhas[0], y - .01, z), (.028, .05, h), moldura, .005)
        for i in range(1, folhas[1]):
            self.caixa((x, y - .01, z - h / 2 + h * i / folhas[1]), (w, .05, .028), moldura, .005)
        self.caixa((x, y - .07, z - h / 2 - .08), (w + .24, .20, .06), moldura, .014)
        self.caixa((x, y - .05, z + h / 2 + .12), (w + .20, .15, .10), moldura, .014)
        if cortina:
            for s in (-1, 1):
                l = [[(x + s * (w / 2 - w * .30 * i / 12), y + .008 - .006 * math.sin(i * 2.1), z + k * h / 2) for i in range(13)]
                     for k in (-1, 1)]
                self.folha(l, cortina)
        if flores:
            self.caixa((x, y - .17, z - h / 2 + .02), (w * .95, .17, .15), flores[0], .015)
            rnd = random.Random(int(abs(x * 100 + z * 77)))
            for i in range(int(w * 13)):
                px, py = x + rnd.uniform(-.46, .46) * w, y - .17 + rnd.uniform(-.07, .07)
                self.bola((px, py, z - h / 2 + .12 + rnd.uniform(0, .05)), rnd.uniform(.045, .07), flores[1], .2, i, 2)
                if i % 2:
                    self.bola((px + .02, py - .04, z - h / 2 + .19), .024, flores[2 + i % (len(flores) - 2)], 0, i, 2)

    def toldo(self, c, w, prof, m, alt=.42):
        x, y, z = c
        n = max(2, round(w / .22))
        l = []
        for k in range(7):
            u = k / 6
            l.append([(-w / 2 + w * i / (n * 4), -prof * u, -alt * (u ** 1.25)) for i in range(n * 4 + 1)])
        for d in (.10, .19):
            l.append([(-w / 2 + w * i / (n * 4), -prof - .004, -alt - (d if d < .15 else .10 + .08 * abs(math.sin(math.pi * i / 4)) ** .6))
                      for i in range(n * 4 + 1)])
        o = self.folha(l, m, .012)
        o.location = c
        for s in (-1, 1):
            self.tubo([(x + s * (w / 2 - .03), y, z - alt - .05), (x + s * (w / 2 - .03), y - prof, z - alt)], .012, mat("metal", "3A3A3C", .4), suave=False)

    def arvore(self, loc, h=2.6, verde=("5E8C3A", "76A544", "4C7A35"), sem=1, vaso=True):
        k = self.dentro(self.grupo(loc))
        rnd = random.Random(sem)
        tronco = mat("madeira", "6B4630", .8)
        k.tubo([(0, 0, 0), (.04, .02, h * .3), (-.03, 0, h * .55), (.02, 0, h * .75)], .075, tronco)
        for i in range(4):
            a = i * 1.7 + rnd.random()
            k.tubo([(0, 0, h * .48), (.22 * math.cos(a), .22 * math.sin(a), h * .62), (.45 * math.cos(a), .45 * math.sin(a), h * .75)], .032, tronco)
        for i in range(15):
            a, e = i * 2.4, rnd.random()
            r = .62 * math.sqrt(rnd.random())
            k.bola((r * math.cos(a), r * math.sin(a), h * (.72 + .30 * e)), rnd.uniform(.30, .46) * (1.15 - .4 * e),
                   mat("folha", verde[i % len(verde)], .65), .16, i + sem, 3)
        if vaso:
            for s in range(4):
                a = s * math.pi / 2
                k.caixa((.42 * math.cos(a), .42 * math.sin(a), .05), (.92 if s % 2 else .08, .08 if s % 2 else .92, .12), mat("reboco", "B9A48A", .8), .015)

    def poste(self, loc, h=3.1, giro=0, aceso=2.0):
        k = self.dentro(self.grupo(loc, giro))
        f = mat("liso", "22383A", .38)
        k.cilindro((0, 0, .09), .13, .18, f)
        k.cilindro((0, 0, .30), .085, .26, f, .05)
        k.cilindro((0, 0, h / 2), .038, h, f)
        k.cilindro((0, 0, h * .62), .055, .06, f)
        k.cilindro((0, 0, h + .02), .10, .05, f, .13)
        k.cilindro((0, 0, h + .20), .11, .30, mat("luz", "FFE2AE", .4, forca=aceso), .155)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            k.tubo([(.105 * math.cos(a), .105 * math.sin(a), h + .04), (.155 * math.cos(a), .155 * math.sin(a), h + .36)], .010, f, suave=False)
        k.cilindro((0, 0, h + .42), .20, .12, f, .05)
        k.bola((0, 0, h + .51), .035, f)

    def banco(self, loc, giro=0, larg=1.4, tabua="8A5531"):
        k = self.dentro(self.grupo(loc, giro))
        ferro, t = mat("liso", "22383A", .4), mat("madeira", tabua, .55, forca=2)
        for s in (-1, 1):
            x = s * larg * .38
            k.tubo([(x, -.20, 0), (x, -.19, .40), (x, .16, .42), (x, .26, .85)], .022, ferro, suave=False)
            k.tubo([(x, .24, 0), (x, .16, .42)], .022, ferro, suave=False)
        for i in range(4):
            k.caixa((0, -.17 + .105 * i, .45), (larg, .09, .035), t, .01)
        for i in range(3):
            k.caixa((0, .19 + .028 * i, .56 + .125 * i), (larg, .035, .10), t, .01, (-12, 0, 0))

    def caixote(self, loc, giro=0, itens=None, larg=.62):
        k = self.dentro(self.grupo(loc, giro))
        t = mat("madeira", "C98A4B", .7, forca=2)
        for s in (-1, 1):
            for i in range(3):
                k.caixa((0, s * .20, .06 + .10 * i), (larg, .022, .085), t, .006)
                k.caixa((s * larg / 2, 0, .06 + .10 * i), (.022, .40, .085), mat("madeira", "BC7E42", .7, forca=3), .006)
            for q in (-1, 1):
                k.caixa((s * (larg / 2 - .03), q * .18, .16), (.04, .03, .32), t, .006)
        k.caixa((0, 0, .02), (larg, .40, .02), t, .004)
        if itens:
            rnd = random.Random(int(loc[0] * 91 + loc[1] * 17))
            for i in range(5):
                for j in range(3):
                    k.bola((-.23 + .115 * i, -.12 + .12 * j, .27 + rnd.uniform(0, .05)), .064, itens[(i + j) % len(itens)], .05, i * j, 3)

    def quadro(self, c, w, h, moldura, fundo, rot=(0, 0, 0)):
        k = self.dentro(self.grupo(c))
        k.pai.rotation_euler = [math.radians(g) for g in rot]
        k.caixa((0, 0, 0), (w, .035, h), moldura, .012)
        k.caixa((0, -.018, 0), (w - .09, .01, h - .09), mat("liso", "F0E6D2", .8), .002)
        k.caixa((0, -.024, 0), (w - .19, .006, h - .19), fundo, .001)
        return k

    def carro(self, loc, giro, hexa="C8473A"):
        """Carro compacto original, cantos macios. Comprimento no eixo X local."""
        k = self.dentro(self.grupo(loc, giro))
        lat, vid, pr, cr = mat("liso", hexa, .22), mat("liso", "1D2B33", .08), mat("liso", "1B1B1E", .7), mat("metal", "D8D3C8", .25)
        k.caixa((0, 0, .50), (3.1, 1.42, .46), lat, .16, seg=6)
        k.caixa((-.12, 0, .93), (1.75, 1.24, .58), lat, .20, seg=6, topo=.82)
        k.caixa((-.12, 0, .93), (1.80, .98, .36), vid, .08, seg=4, topo=.84)
        k.caixa((-.12, 0, .93), (1.38, 1.27, .36), vid, .08, seg=4, topo=.84)
        k.caixa((-.12, 0, .93), (.07, 1.29, .44), lat, .02, topo=.88)
        for s in (-1, 1):
            k.caixa((s * 1.53, 0, .36), (.14, 1.36, .13), cr, .05)
            for q in (-1, 1):
                k.cilindro((s * .95, q * .66, .30), .30, .20, pr, ch=.05, rot=(90, 0, 0))
                k.cilindro((s * .95, q * .74, .30), .17, .06, cr, ch=.02, rot=(90, 0, 0))
                k.cilindro((s * 1.52, q * .50, .56), .10, .07, mat("luz", "FFF0CC" if s > 0 else "C23A2A", .3, forca=.7), ch=.02, rot=(0, 90, 0))


def ceu(paradas, nuvens=None, forca=1.0, claro=None):
    """Ceu em degrade com nuvens estilizadas. paradas: [(altura 0..1, hex)]."""
    w = bpy.data.worlds.new("Ceu")
    bpy.context.scene.world = w
    w["ceu"] = json.dumps(dict(paradas=[[p, *cor(h)[:3]] for p, h in paradas], nuvens=list(cor(nuvens)[:3]) if nuvens else None, forca=forca, claro=claro or forca))
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc, sep = _no(nt, "TexCoord"), _no(nt, "SeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    c = _faixa(nt, sep.outputs[2], *[(p, cor(h)) for p, h in paradas])
    if nuvens:
        div = _no(nt, "VectorMath", operation='DIVIDE')
        com = _no(nt, "CombineXYZ")
        s = _no(nt, "Math", operation='ADD')
        nt.links.new(sep.outputs[2], s.inputs[0])
        s.inputs[1].default_value = .16
        for i in range(3):
            nt.links.new(s.outputs[0], com.inputs[i])
        nt.links.new(tc.outputs["Generated"], div.inputs[0])
        nt.links.new(com.outputs[0], div.inputs[1])
        g = _ruido(nt, div.outputs[0], 1.5, 7, (1, 1.5, 0))
        c = _mistura(nt, _faixa(nt, g, (.50, (0, 0, 0)), (.60, (1, 1, 1))), c, cor(nuvens))
    nt.links.new(c, bg.inputs[0])
    bg.inputs[1].default_value = forca
    if claro:                                    # intensidade separada para iluminar, sem estourar o fundo
        lp, mx = _no(nt, "LightPath"), _no(nt, "Mix", data_type='FLOAT')
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        mx.inputs[2].default_value, mx.inputs[3].default_value = claro, forca
        nt.links.new(mx.outputs[0], bg.inputs[1])


def girar(o, eixo, g):
    o.matrix_world = Matrix.Rotation(math.radians(g), 4, eixo) @ o.matrix_world
