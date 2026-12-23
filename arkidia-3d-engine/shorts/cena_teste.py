"""Teste unico de direcao (videogame 3D cinematografico): protagonista numa rua, colosso entre os predios. Parametro visual: frames de referencia.
Arestas vivas, um material com relevo proprio para cada coisa, sol duro. Usa o motor, o figurino e o exportador como estao."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

from arkidia import criaturas, episodio, figurino, metropole, pecas
from arkidia.estudio import cor
from arkidia.acoes import chaves
from arkidia.malha import Malha
from arkidia.pecas import mat
from estilo import molde, por

_m = {}


def bruto(nome, c, c2, c3=None, esc=1.0, rel=3.0, dist=.05, rug=.85, spec=.4, est=None):
    """Superficie de tres tons com relevo: concreto, pedra, couro, osso, musgo, folhagem."""
    if nome not in _m:
        m = _m[nome] = bpy.data.materials.new(nome)
        m.use_nodes = True
        nt = m.node_tree
        p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        ob = pecas._no(nt, "TexCoord").outputs["Object"]
        g = pecas._ruido(nt, ob, esc, 6, est)
        nt.links.new(pecas._faixa(nt, g, (.34, cor(c2)), (.50, cor(c)), (.68, cor(c3 or c))), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rug, spec
        b = pecas._no(nt, "Bump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .8, dist
        nt.links.new(pecas._ruido(nt, ob, rel, 5, est), b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return _m[nome]


ASF = lambda: bruto("asfalto2", "5E616A", "4B4E56", "72757E", 1.6, 15, .075, .9)
PEDRA = lambda: mat("laje", "A79F93", .9, .62, "6B655C")
CONC = lambda: bruto("concreto2", "B9B3A6", "938D81", "CBC5B8", .8, 14, .012, .9)
TELHA = lambda: bruto("telha2", "A8492C", "7C3322", "C4633C", 1.6, 18, .01, .85)
FERRO = lambda: mat("liso", "22262B", .45)
VIDRO = lambda i=0: mat("liso", ("1F3B4A", "2A4A58", "182F3D")[i % 3], .06)
MAD = lambda c="6A4426": mat("madeira", c, .7, 1.2)

FACH = (("tijolo", "B5432A", "F0E6D2", "24483E"), ("reboco", "EDA92B", "F3EAD6", "3B4F86"), ("reboco", "2F9C88", "EFE7D5", "7A3B25"), ("tijolo", "CC6A32", "EADFC8", "2D4A66"),
        ("reboco", "E6D8B8", "A8603A", "2F6B4A"), ("reboco", "2F7FC4", "F1EBDD", "E0B040"), ("reboco", "D64F33", "F3E6CB", "2B3F52"), ("tijolo", "8E3A2E", "D8CDB8", "46635A"))
LOJA = ("PADARIA", "OFICINA", "MERCADO", "BARBEARIA", "LIVRARIA", "FARMÁCIA", "SAPATARIA", "BAR DO ZÉ")


def janela(k, x, z, w, h, mold, ven, i, balcao=False):
    k.caixa((x, .02, z), (w, .10, h), VIDRO(i), 0)
    for s in (-1, 1):
        k.caixa((x + s * (w / 2 + .07), -.07, z), (.14, .22, h + .28), mold, .012, seg=1)
        k.caixa((x + s * w * .27, .0, z), (w * .30, .09, h - .1), mat("tecido", ("E9DFC9", "C9B79A")[i % 2], .9), 0) if (i * 7) % 3 else None
    k.caixa((x, -.10, z + h / 2 + .16), (w + .50, .34, .18), mold, .012, seg=1)
    k.caixa((x, -.12, z - h / 2 - .12), (w + .46, .38, .12), mold, .012, seg=1)
    k.caixa((x, -.05, z), (.06, .06, h), mold, 0), k.caixa((x, -.05, z + h * .16), (w, .06, .06), mold, 0)
    if ven:
        for s in (-1, 1):
            c = x + s * (w * .5 + .14 + w * .24)
            k.caixa((c, -.07, z), (w * .46, .07, h + .1), ven, .01, seg=1)
            for q in range(6):
                k.caixa((c, -.115, z - h / 2 + .16 + (h - .3) * q / 5), (w * .36, .05, .07), ven, 0, (28, 0, 0))
    if balcao:
        lb, zb = w + 1.0, z - h / 2 - .16
        k.caixa((x, -.55, zb), (lb, 1.1, .18), CONC(), .015, seg=1)
        for s in (-1, 1):
            k.caixa((x + s * lb * .36, -.30, zb - .26), (.16, .55, .34), CONC(), .02, seg=1)
            k.caixa((x + s * lb / 2, -.55, zb + 1.0), (.05, 1.08, .05), FERRO(), 0)
        k.caixa((x, -1.06, zb + 1.0), (lb, .06, .06), FERRO(), 0), k.caixa((x, -1.06, zb + .2), (lb, .04, .04), FERRO(), 0)
        for q in range(int(lb / .16) + 1):
            k.caixa((x - lb / 2 + .16 * q, -1.06, zb + .58), (.028, .028, .86), FERRO(), 0)


def predio_longe(w, n, i, d=9):
    """Versao simples: volume, cornija, faixas de janela e terreo. Mesmas cores do predio detalhado."""
    def fn(k):
        _, c, cm, cv = FACH[i % len(FACH)]
        h, m = 3.9 + 3.15 * n, max(2, round(w / 2.7))
        par, mold, vid = mat("liso", c, .9), mat("liso", cm, .85), VIDRO()
        k.caixa((0, d / 2, h / 2), (w, d, h), par, 0), k.caixa((0, d / 2 - .1, h + .1), (w + .2, d + .5, .5), mold, 0), k.caixa((0, -.10, 3.8), (w, .4, .3), mold, 0)
        if i % 2:
            k.caixa((0, 1.4, h + 1.1), (w + .2, 3.4, .16), TELHA(), 0, (30, 0, 0))
        for q in range(n):
            for j in range(m):
                x, z = -w / 2 + .3 + (w - .6) * (j + .5) / m, 3.9 + 3.15 * q + 1.62
                k.caixa((x, -.03, z), (1.40, .12, 2.06), mold, 0), k.caixa((x, -.07, z), (1.10, .10, 1.76), vid, 0)
        k.caixa((0, -.03, 1.7), (w - 1, .12, 2.7), vid, 0), k.caixa((0, -.5, 3.1), (w * .7, 1.0, .12), mat("liso", cv, .85), 0, (18, 0, 0))
    return molde(("plonge", w, n, i), fn)


def predio(w, n, i, telhado=0, d=9):
    def fn(k):
        r = random.Random(i * 7 + n)
        tp, c, cm, cv = FACH[i % len(FACH)]
        par, mold, ven = mat(tp, c, .9, 1.0, "CDBFA8" if tp == "tijolo" else None), bruto("moldura" + cm, cm, cm, None, 2, 20, .006, .8), mat("madeira", cv, .75, 1.5)
        t0, a = 3.9, 3.15
        h = t0 + a * n
        k.caixa((0, d / 2, h / 2), (w, d, h), par, 0)
        for s in (-1, 1):                                                 # pilastras de canto
            k.caixa((s * (w / 2 - .22), -.05, h / 2), (.44, .20, h), mold if tp == "tijolo" else par, .015, seg=1)
        m = max(2, round(w / 2.7))
        for j in range(m):
            x = -w / 2 + .3 + (w - .6) * (j + .5) / m
            for q in range(n):
                janela(k, x, t0 + a * q + 1.62, 1.12, 1.78, mold, ven if i % 3 != 1 else None, i + j * 3 + q, i % 3 == 1 and (j + q) % 2 == 0)
                if (i + j * 2 + q * 5) % 7 == 0:                          # ar-condicionado
                    k.caixa((x, -.42, t0 + a * q + .28), (.86, .52, .52), mat("liso", "C9CCCB", .6), .03, seg=1)
                    k.cilindro((x + .1, -.69, t0 + a * q + .28), .19, .02, FERRO(), None, 0, (90, 0, 0), 14)
        k.caixa((0, -.10, t0 - .05), (w + .1, .44, .26), mold, .02, seg=1)
        k.caixa((0, -.12, h - .12), (w + .10, .50, .24), mold, .02, seg=1), k.caixa((0, -.22, h + .14), (w + .16, .80, .22), mold, .02, seg=1)
        for q in range(int(w / .42)):                                     # denticulos da cornija
            k.caixa((-w / 2 + .21 + .42 * q, -.30, h - .06), (.20, .34, .22), mold, 0)
        if telhado:
            L = 3.6
            for s, y0 in ((1, -.55), (-1, 0)):
                if s > 0:
                    k.caixa((0, y0 + L * .5 * .87, h + .28 + L * .25), (w + .3, L, .14), TELHA(), 0, (30, 0, 0))
                    for q in range(int((w + .3) / .27)):
                        x = -w / 2 - .02 + .27 * q
                        for u in range(6):                                # fiadas de telha
                            v = (u + .5) / 6
                            k.cilindro((x, y0 + L * v * .87, h + .37 + L * v * .5), .115, L / 6 + .05, TELHA(), .095, 0, (-60, 0, 0), 5)
            k.caixa((0, d * .66, h + 1.05), (w, d * .55, 2.1), par, 0)
        else:
            k.caixa((0, -.02, h + .62), (w, .24, .82), par, 0), k.caixa((0, -.03, h + 1.08), (w + .1, .40, .14), mold, .015, seg=1)
            k.cilindro((w * .22, 2.6, h + 1.7), 1.0, 1.9, bruto("agua", "4E7FA3", "3B647F", None, 2, 8, .01, .5), .92, .05, lados=20)
            k.caixa((-w * .25, 3, h + 1.1), (2.0, 2.2, 1.9), CONC(), .02, seg=1)
            k.tubo([(-w * .3, 1.2, h), (-w * .3, 1.2, h + 3.4)], .03, FERRO(), lados=2)
            for q in range(4):
                k.caixa((-w * .3, 1.2, h + 2.3 + .3 * q), (1.1 - .18 * q, .03, .03), FERRO(), 0)
        k.tubo([(w / 2 - .55, -.20, h - .2), (w / 2 - .55, -.20, .3)], .065, mat("metal", "8C8F8E", .5), lados=3, suave=False)
        # terreo: embasamento de pedra, porta, vitrine recuada, letreiro e toldo
        k.caixa((0, -.06, .32), (w, .30, .64), CONC(), .02, seg=1)
        k.caixa((-w * .16, -.02, 1.85), (w * .52, .20, 2.4), VIDRO(i), 0)
        for q in range(4):
            k.caixa((-w * .42 + w * .52 * q / 3, -.13, 1.85), (.09, .12, 2.5), ven, .01, seg=1)
        k.caixa((-w * .16, -.13, .66), (w * .52, .24, .16), ven, .01, seg=1), k.caixa((-w * .16, -.13, 2.5), (w * .52, .10, .08), ven, 0)
        for q in range(5):
            k.caixa((-w * .36 + w * .09 * q, -.0, 1.0), (.34, .16, .5), MAD(("8A5A30", "A8703C")[q % 2]), .01, seg=1)
        k.caixa((w * .30, -.09, 1.42), (1.30, .16, 2.75), mold, .02, seg=1), k.caixa((w * .30, -.16, 1.35), (1.02, .12, 2.5), MAD(cv), .02, seg=1)
        for q in (.72, 1.75):
            k.caixa((w * .30, -.23, q), (.70, .05, .78), MAD(cv), .02, seg=1)
        k.bola((w * .30 + .38, -.26, 1.25), .05, mat("metal", "D8B25A", .3), 0, 0, 1)
        k.caixa((-w * .16, -.20, 3.42), (w * .56, .14, .62), mat("madeira", cv, .6), .02, seg=1)
        k.texto(LOJA[i % 8], (-w * .16, -.29, 3.42), .40, mat("liso", "F3E9CF", .6))
        if i % 2 == 0:
            k.toldo((-w * .16, -.24, 3.0), w * .56, 1.45, mat("listras", cv, .85, 1.3, "EFE6D2"), .45)
        for x in (w * .30 - .95, w * .30 + .95):                          # vasos
            k.caixa((x, -.55, .28), (.42, .42, .56), bruto("vaso", "A5562F", "82401F", None, 3, 20, .01), .02, seg=1, topo=1.15)
            moita(k, (x, -.55, .78), .34, i)
    return molde(("p2", w, n, i, telhado), fn)


FOL = lambda i=0: bruto(f"folhas{i % 3}", ("4F8A2E", "5E9C33", "3E7A34")[i % 3], ("27521D", "315F1E", "1F4A20")[i % 3], ("86BF45", "97C94C", "6BA844")[i % 3], 6.5, 12, .06, .8)


def moita(k, c, r, i=0, sub=3):
    """Massa de folhas recortada: esfera quebrada por ruido celular, faces vivas."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        q = noise.noise(v.co * 2.6 + Vector((i * 3.1, i, 0))) * .34 + noise.cell(v.co * (10 if sub > 3 else 6) + Vector((i, 0, 0))) * .17
        v.co *= r * (1 + q)
    return k.por("Moita", bm, FOL(i), c, liso=12)


def arvore(i, sub=4):
    def fn(k):
        r, t = random.Random(i), bruto("tronco", "6B4A30", "46301F", "86603E", 2.5, 6, .06, .9, .3, (3, 3, .6))
        k.tubo([(0, 0, 0), (.10, .05, 1.2), (.02, .1, 2.5), (.2, 0, 3.6)], .16, t, lados=2)
        for j in range(5):
            a = j * 1.26 + i
            p = Vector((math.cos(a) * 1.05, math.sin(a) * 1.05, 3.6 + .5 * (j % 2)))
            k.tubo([(.05, .08, 2.3), p * .5 + Vector((0, 0, 1.4)), p], .07, t, lados=1)
            moita(k, p, r.uniform(.85, 1.15), i + j, sub)
        for j in range(5):
            moita(k, (r.uniform(-.6, .6), r.uniform(-.6, .6), 4.3 + .28 * j), r.uniform(.7, 1.05), i + j + 5, sub)
    return molde(("arv2", i % 3, sub), fn)


def poste(k, x, y, s):
    c = CONC()
    k.cilindro((x, y, 4.6), .17, 9.2, c, .12, 0, lados=10)
    k.caixa((x, y, 8.5), (2.3, .12, .14), MAD("5A402A"), .01, seg=1)
    for q in (-1, -.4, .4, 1):
        k.cilindro((x + q, y, 8.68), .06, .22, mat("liso", "D8D5CC", .3), .04, 0, lados=8)
    k.cilindro((x - s * .32, y, 7.5), .28, .85, mat("metal", "7E8584", .55), None, .03, lados=14)
    k.tubo([(x, y, 6.9), (x - s * .9, y, 7.35), (x - s * 1.9, y, 7.4)], .045, FERRO(), lados=2)
    k.caixa((x - s * 2.1, y, 7.36), (.75, .26, .14), mat("liso", "5D6468", .5), .03, seg=1)


def carro(k, x, y, giro, c):
    """Seda de linhas retas: perfil lateral extrudado, vidros embutidos, rodas em caixa escura. Frente = +X local."""
    g = k.dentro(k.grupo((x, y, 0), giro))
    lat, vid, pr, cr = mat("liso", c, .28), VIDRO(), mat("liso", "141517", .8), mat("metal", "B9BDBE", .3)

    def perfil(pts, larg, m, topo=0, ch=.03):
        bm = bmesh.new()
        zs = [z for _, z in pts]
        lados = [[bm.verts.new((px, s * (larg / 2 - topo * (pz - min(zs)) / (max(zs) - min(zs))), pz)) for px, pz in pts] for s in (-1, 1)]
        bm.faces.new(lados[0]), bm.faces.new(lados[1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((lados[0][i], lados[0][j], lados[1][j], lados[1][i]))
        if ch:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=ch, segments=2, profile=.5, affect='EDGES')
        return g.por("Lataria", bm, m, liso=30)
    perfil([(-2.15, .34), (2.12, .34), (2.18, .62), (2.08, .84), (.95, .99), (-1.45, 1.03), (-2.16, .98), (-2.22, .62)], 1.78, lat, .05)
    perfil([(-1.62, 1.0), (1.02, .97), (.28, 1.50), (-1.08, 1.52)], 1.60, lat, .16)
    perfil([(-1.50, 1.05), (-.36, 1.05), (-.36, 1.43), (-1.05, 1.43)], 1.625, vid, .125, 0)
    perfil([(-.26, 1.05), (.82, 1.04), (.27, 1.42), (-.26, 1.43)], 1.625, vid, .125, 0)
    for (x0, z0), (x1, z1) in (((.98, 1.02), (.34, 1.46)), ((-1.60, 1.04), (-1.13, 1.47))):      # para-brisa e vidro traseiro
        bm = bmesh.new()
        n = Vector((z1 - z0, 0, -(x1 - x0))).normalized() * (.035 if x0 > 0 else -.035)
        q = [[bm.verts.new(Vector(v) + n * e) for v in ((x0, -.70, z0), (x0, .70, z0), (x1, .60, z1), (x1, -.60, z1))] for e in (1, -1)]
        bm.faces.new(q[0]), bm.faces.new(q[1])
        for i in range(4):
            bm.faces.new((q[0][i], q[0][(i + 1) % 4], q[1][(i + 1) % 4], q[1][i]))
        g.por("Vidro", bm, vid, liso=0)
    for s in (-1, 1):
        for xx in (1.36, -1.36):
            g.cilindro((xx, s * .80, .36), .43, .20, pr, None, 0, (90, 0, 0), 20)
            g.cilindro((xx, s * .84, .33), .33, .20, mat("asfalto", "1E1F22", .95), None, .03, (90, 0, 0), 22)
            g.cilindro((xx, s * .945, .33), .20, .03, cr, None, .008, (90, 0, 0), 10)
            g.cilindro((xx, s * .965, .33), .06, .03, pr, None, 0, (90, 0, 0), 8)
        g.caixa((.86, s * .96, 1.06), (.16, .20, .13), lat, .02, seg=1)
        for xx in (-.30, .62):
            g.caixa((xx - .25, s * .885, .86), (.20, .03, .035), cr, 0)
        for xx in (-.31, .92, -1.18):
            g.caixa((xx, s * .884, .68), (.012, .012, .52), pr, 0)
        g.caixa((2.13, s * .62, .70), (.10, .40, .17), mat("liso", "EDEFEA", .12), .02, seg=1)
        g.caixa((-2.18, s * .66, .78), (.08, .34, .17), mat("liso", "A8160F", .2), .02, seg=1)
    g.caixa((2.16, 0, .70), (.06, .78, .15), pr, .01, seg=1), g.caixa((2.17, 0, .44), (.14, 1.72, .17), pr, .03, seg=1), g.caixa((-2.20, 0, .46), (.14, 1.72, .18), pr, .03, seg=1)
    for xx in (2.25, -2.28):
        g.caixa((xx, 0, .47), (.02, .44, .12), mat("liso", "E8E8E2", .5), 0)


# ---- colosso: ossos com musculos, pele esculpida por ruido, uma malha por junta ------------------------------------
COURO = lambda: bruto("couro", "2F4A50", "192C32", "4B6B66", 1.3, 3.2, .16, .6, .5)
OSSO = lambda: bruto("osso", "B8A578", "77633F", "D6C79C", 1.1, 3.2, .10, .7, .4)
ROCHA = lambda: bruto("rocha", "565A58", "2B302F", "7E857A", .5, 1.6, .20, .92, .3)
MUSGO = lambda: bruto("musgo", "47602A", "26361A", "6F8638", 1.2, 3, .10, .95, .2)


FACETADO = True                                                           # pele em facetas: videogame, nao massinha


def carne(k, partes, m, vox=.17, rel=.20, fio=1.0, red=.34, sem=0):
    """partes: (a, ra, b, rb). Une por voxel, esculpe sulcos no sentido do osso e reduz a malha."""
    bm = bmesh.new()
    eixos = []
    for a, ra, b, rb in partes:
        a, b = Vector(a), Vector(b)
        z = b - a
        eixos.append((a, b, z.normalized() if z.length else Vector((0, 0, 1))))
        q = z.to_track_quat('Z', 'Y').to_matrix().to_4x4() if z.length else Matrix()
        t = bmesh.new()
        for p, r in ((a, ra), (b, rb)):
            bmesh.ops.create_icosphere(t, subdivisions=3, radius=r, matrix=Matrix.Translation(p) @ q)
        ge = bmesh.ops.convex_hull(t, input=t.verts[:])
        bmesh.ops.delete(t, geom=list({g for g in ge["geom_interior"] + ge["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
        me = bpy.data.meshes.new("t")
        t.to_mesh(me), t.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    o = k.por("Carne", bm, m, liso=0)
    for tipo, kw in (('REMESH', dict(mode='VOXEL', voxel_size=vox)), ('SMOOTH', dict(factor=.5, iterations=4))):
        x = o.modifiers.new(tipo, tipo)
        for a, v in kw.items():
            setattr(x, a, v)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    nor = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, nor):
        p = v.co
        e = min(eixos, key=lambda s: (p - s[0] - s[2] * max(0, min((s[1] - s[0]).length, (p - s[0]).dot(s[2])))).length)[2]
        al = p.dot(e)
        q = (p - e * al) * 1.15 * fio + e * al * .22 + Vector((sem * 7.3, 0, 0))
        sulco = 1 - 2 * abs(noise.noise(q))                              # crista viva entre feixes de musculo
        v.co = p + n * rel * (sulco ** 3 * .9 - .45 + .55 * noise.noise(p * .8) + .22 * noise.noise(p * 3.1))
    x = o.modifiers.new("Red", 'DECIMATE')
    x.ratio = red * (.045 if FACETADO else 1)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    me.shade_flat() if FACETADO else me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(38))
    me.materials.clear(), me.materials.append(m)
    return o


def espinho(k, a, b, r, m, lados=6, curva=(0, 0, 0), seg=5, chato=1.0):
    """Ponta facetada e curva: garra, dente, chifre, lasca."""
    a, b, c = Vector(a), Vector(b), Vector(curva)
    bm, ant = bmesh.new(), None
    x = (b - a).normalized().orthogonal().normalized()
    y = (b - a).normalized().cross(x)
    for i in range(seg):
        u = i / seg
        ce, rr = a.lerp(b, u) + c * math.sin(math.pi * u), r * (1 - u) ** .8
        an = [bm.verts.new(ce + x * rr * math.cos(j * math.tau / lados) + y * rr * chato * math.sin(j * math.tau / lados)) for j in range(lados)]
        if ant:
            for j in range(lados):
                bm.faces.new((ant[j], ant[(j + 1) % lados], an[(j + 1) % lados], an[j]))
        else:
            bm.faces.new(an)
        ant = an
    p = bm.verts.new(b)
    for j in range(lados):
        bm.faces.new((ant[j], ant[(j + 1) % lados], p))
    return k.por("Ponta", bm, m, liso=28)


def cipos(k, centro, raio, n, tam, sem=0, larg=.10):
    r = random.Random(sem)
    for j in range(int(n * 2.2)):
        p = Vector(centro) + Vector([r.gauss(0, 1) * q for q in raio])
        l = r.uniform(.45, 1.2) * tam
        espinho(k, p, p + Vector((r.uniform(-.25, .25) * l, r.uniform(-.2, .1) * l, -l)), larg * r.uniform(.5, 1.0), (MUSGO(), ROCHA(), MUSGO())[j % 3], 4, (r.uniform(-.3, .3), r.uniform(-.3, .1), 0), 4)


def lasca(k, c, w, d, h, m, sem, rot=(0, 0, 0)):
    """Laje de pedra facetada, fincada pela base em c."""
    r, bm = random.Random(sem), bmesh.new()
    aneis = []
    for z, q in ((0, 1.0), (h * .45, r.uniform(.92, 1.08)), (h * .82, r.uniform(.70, .86)), (h, r.uniform(.34, .55))):
        dx, dy = r.uniform(-.10, .10) * w, r.uniform(-.12, .12) * d
        aneis.append([bm.verts.new((dx + x * w * q * r.uniform(.88, 1.1), dy + y * d * q * r.uniform(.85, 1.1), z + (r.uniform(-.09, .09) * h if z else 0))) for x, y in ((-.5, -.3), (-.2, -.5), (.32, -.46), (.5, -.1), (.4, .4), (-.3, .5))])
    for A, B in zip(aneis, aneis[1:]):
        for i in range(6):
            bm.faces.new((A[i], A[(i + 1) % 6], B[(i + 1) % 6], B[i]))
    bm.faces.new(aneis[0]), bm.faces.new(aneis[-1])
    return k.por("Lasca", bm, m, c, rot, liso=12)


PELE = lambda: bruto("pele_c", "2FA08C", "1F7F74", "4CB99B", .55, 2.4, .07, .72, .4)
VENTRE = lambda: bruto("ventre_c", "A9CF8E", "86B878", "C6DFA4", .6, 2.4, .06, .75, .35)
PEDRA_C = lambda: bruto("pedra_c", "A88F6C", "7E6A52", "C9B189", .6, 2.2, .12, .92, .3)
TUFO = lambda j=0: bruto(f"tufo{j % 2}", ("7FB83A", "A3CF45")[j % 2], ("4F8A2A", "76A834")[j % 2], ("A6D655", "C7E46A")[j % 2], 1.0, 5, .03, .8)


def tufos(k, pts, tam, larg, sem=0, dire=(0, -.25, -1)):
    """Folhas largas em leque, poucas e grandes, que leem de longe."""
    r = random.Random(sem)
    for j, p in enumerate(pts):
        p, d = Vector(p), Vector(dire) + Vector((r.uniform(-.45, .45), r.uniform(-.3, .3), r.uniform(-.1, .35)))
        l = tam * r.uniform(.7, 1.25)
        espinho(k, p, p + d.normalized() * l, larg * r.uniform(.8, 1.2), TUFO(j), 4, (d.x * .2, -.18 * l, .16 * l), 4, .32)


class Machado(criaturas.Criatura):
    """Colosso-morro (uns 50 m com escala 1.8): crista de lajes com jardim, olhos grandes de palpebra movel, maos de pedra.
    Pedra e plantas sao so desta criatura; as proximas tem marca propria."""

    L = 8.6                                                              # braco e antebraco

    def montar(self):
        r, C, V, R = random.Random(5), PELE(), VENTRE(), PEDRA_C()
        osso = bruto("dente_c", "EADFBE", "C9B88C", "F6EED6", 1.2, 4, .03, .7)
        c = self.junta("corpo", (0, 0, 0))
        P = [((0, 3.0, 10), 2.9, (0, 1.6, 14), 3.6), ((0, 1.6, 14), 3.6, (0, -1.2, 18), 4.1), ((0, -1.2, 18), 3.6, (0, -5.0, 20.2), 2.5)]
        for s in (-1, 1):
            P += [((s * 1.5, -2.0, 18.8), 2.8, (s * 5.7, -2.4, 19.0), 2.5), ((s * 1.6, 2.6, 10.6), 2.2, (s * 2.8, 2.6, 10.2), 2.2)]
        carne(c, P, C, .24, .13, .6, .16)
        carne(c, [((0, .1, 11.6), 2.8, (0, -2.0, 15.6), 3.2), ((0, -2.0, 15.6), 3.2, (0, -3.6, 18.2), 2.4)], V, .24, .08, .6, .16, 4)
        for j in range(8):                                                # lombada: a cidade achava que era um morro
            u = j / 7
            for x in (-1.9, 0, 1.9):
                lasca(c, (x + r.uniform(-.4, .4), -3.2 + 6.6 * u, 21.2 - 6.5 * u ** 2 - abs(x) * .35), 2.2, 1.5, r.uniform(2.0, 3.4) * (1.3 if x == 0 else .9), R, j * 9 + int(x * 5), (-14 - 26 * u, x * 9, r.uniform(-20, 20)))
        for s in (-1, 1):                                                 # ombreiras de pedra com mato em cima
            for j, (x, y, h) in enumerate(((4.2, -2.6, 1.7), (5.9, -3.0, 2.5), (7.3, -2.2, 1.6), (5.6, -.8, 2.2))):
                lasca(c, (s * x, y, 20.3 - .22 * (x - 4)), 2.3, 2.0, h, R, j + 40 + s, (r.uniform(-8, 8), s * (x - 4.6) * 11, r.uniform(0, 60)))
            for j in range(5):
                moita(c, (s * r.uniform(3.8, 7.4), r.uniform(-3.4, -.6), 21.6 + r.uniform(0, .7)), r.uniform(.6, 1.0), j + 3, 2)
            tufos(c, [(s * r.uniform(3.6, 8.0), -4.4 + r.uniform(-.3, .5), 19.9 + r.uniform(-.8, .5)) for _ in range(16)], 2.7, .42, 7 + s)
        tufos(c, [(r.uniform(-3, 3), -5.6 + abs(r.uniform(-1, 1)), 18.9 + r.uniform(-.4, .4)) for _ in range(16)], 2.6, .42, 21)
        for s in (-1, 1):
            n = "E" if s < 0 else "D"
            p = self.junta("perna" + n)
            q, jo, to, pe = (s * 2.8, 2.6, 10.4), (s * 4.3, -.6, 6.0), (s * 4.1, 1.4, 2.4), (s * 4.3, -1.2, .9)
            carne(p, [(q, 2.4, jo, 1.8), (jo, 1.8, to, 1.45), (to, 1.4, pe, 1.3)] + [(pe, 1.0, (pe[0] + x, pe[1] - 1.7, .7), .8) for x in (-1.2, 0, 1.2)], C, .24, .12, .7, .16, s + 2)
            lasca(p, (jo[0], jo[1] - 1.2, jo[2] - .6), 2.2, 1.0, 2.3, R, 60 + s, (24, 0, 0))
            tufos(p, [(jo[0] + r.uniform(-1.4, 1.4), jo[1] - 1.0, jo[2] - .6) for _ in range(8)], 2.0, .36, 30 + s)
            # braco modelado para baixo (-Z): a pose liga ombro, cotovelo e mao, e a mao fica onde apoiou
            b, f, m = self.junta("braco" + n), self.junta("ante" + n), self.junta("mao" + n)
            carne(b, [((0, 0, 0), 2.3, (0, 0, -self.L), 1.7)], C, .22, .10, .8, .17, s + 5)
            carne(f, [((0, 0, 0), 1.8, (0, 0, -self.L), 1.5)], C, .22, .10, .8, .17, s + 8)
            for j in range(4):
                lasca(f, (s * 1.0, .4, -.4 - 1.9 * j), 1.7 - .12 * j, 1.3, 1.9 - .2 * j, R, 80 + j + s, (0, s * 62, r.uniform(0, 40)))
            tufos(b, [(r.uniform(-1.4, 1.4), -1.6, -r.uniform(.5, 6)) for _ in range(9)], 2.3, .40, 50 + s)
            tufos(f, [(r.uniform(-1.2, 1.2), -1.4, -r.uniform(.5, 5)) for _ in range(9)], 2.3, .40, 54 + s)
            d = Vector((-s * .10, -.95, -.10)).normalized()
            PP = [((0, 0, 0), 1.7, d * 1.0, 1.7)]
            for j in range(4):
                a = d * 1.3 + Vector((.98 * (j - 1.5), 0, -.1))
                e = a + d * (1.5 + .3 * (j in (1, 2))) + Vector((.16 * (j - 1.5), 0, .15))
                g = e + Vector((.05 * (j - 1.5), -1.0, -.85))
                PP += [(a, .66, e, .60), (e, .60, g, .50)]
                lasca(m, g + Vector((0, -.25, .05)), .74, .42, 1.15, R, 70 + j, (118, 0, 0))
            carne(m, PP, C, .20, .10, .8, .17, s + 11)
        # cabeca: bloco largo, cara limpa, crista em degraus com a parte alta fora do centro
        h = self.junta("cabeca", (0, -7.0, 21.2), "corpo")
        carne(h, [((-2.0, .2, 1.2), 2.5, (2.0, .2, 1.2), 2.5), ((-2.5, -1.0, -.6), 1.8, (2.5, -1.0, -.6), 1.8), ((-1.3, -2.7, -.55), 1.30, (1.3, -2.7, -.55), 1.30), ((0, .5, -1), 2.2, (0, 2.0, -.6), 2.0)], C, .17, .07, .7, .20, 3)
        carne(h, [((-1.15, -3.15, -.75), 1.02, (1.15, -3.15, -.75), 1.02)], V, .14, .04, .8, .25, 6)
        carne(h, [((-2.3, -1.0, -1.9), .95, (2.3, -1.0, -1.9), .95), ((-1.1, -2.7, -1.9), .8, (1.1, -2.7, -1.9), .8)], mat("liso", "3B1622", .7), .16, .02, 1, .2)
        for s in (-1, 1):
            h.bola((s * .52, -4.13, -.42), (.20, .12, .15), mat("liso", "173A36", .7), 0, 0, 2)
            o = Vector((s * 2.0, -2.05, 1.45))
            m = Vector((-.10, -.80, -.46)).normalized()
            h.bola(o, 1.12, mat("liso", "F4DD96", .35), 0, 0, 4)
            ol = self.junta("olho" + ("E" if s < 0 else "D"), tuple(o), "cabeca")
            ol.bola(m * .42, .90, mat("luz", "F2A019", .4, forca=.75), 0, 0, 4)
            ol.bola(m * .86, (.34, .50, .62), mat("liso", "0C0A10", .12), 0, 0, 3)
            ol.bola(m * 1.24 + Vector((.22, 0, .26)), .15, mat("luz", "FFFFFF", .4, forca=1.6), 0, 0, 2)
            pa = self.junta("palp" + ("E" if s < 0 else "D"), tuple(o), "cabeca")      # palpebra movel e sobrancelha de laje
            criaturas.metade(pa, (1.24, 1.24, 1.24), .40, True, C, mat("liso", "1F7F74", .8), seg=20)
            lasca(self.junta("sobr" + ("E" if s < 0 else "D"), tuple(o), "cabeca"), (-1.35, -.62, 1.02), .85, .9, 2.8, R, 90 + s, (0, 90, 0))
        for j, (x, y, z, w, l, g) in enumerate(((0, -2.75, 1.0, 1.15, 1.5, 48), (0, -3.45, .45, .85, .95, 62), (-3.75, -1.7, .1, 1.3, 1.5, 30), (3.75, -1.7, .1, 1.3, 1.5, 30), (-3.6, -2.2, -1.1, 1.0, 1.1, 24), (3.6, -2.2, -1.1, 1.0, 1.1, 24))):
            lasca(h, (x, y, z), w, .5, l, R, 200 + j, (-g, 0, (0 if not x else 40 if x > 0 else -40)))      # placas de pedra no focinho e nas bochechas
        for j, (x, y, z, n, i) in enumerate(((-1.55, -3.55, -1.35, .85, 0), (1.45, -3.6, -1.35, .7, 1), (.55, -3.95, -1.4, .5, 2))):
            espinho(h, (x, y, z), (x, y - .08, z - n), .30, osso, 5, seg=3)
        alt = (1.8, 2.9, 4.4, 5.2, 4.0, 3.0, 2.1, 1.4)
        for j, q in enumerate(alt):
            x = -3.5 + 1.0 * j
            for fila, (y, e) in enumerate(((-.9, .62), (.4, 1.0), (1.7, .74))):
                lasca(h, (x + r.uniform(-.25, .25) + .3 * fila, y, 2.6 - .10 * (x ** 2) * .6), r.uniform(1.35, 1.75), 1.5, q * e * r.uniform(.92, 1.08), R, 100 + j * 3 + fila, (-9 + 5 * fila, x * 6.0, r.uniform(-24, 24)))
        for j in range(15):                                               # jardim da crista
            i = r.randrange(8)
            f = r.choice((0, 2))
            moita(h, (-3.5 + i + r.uniform(-.4, .4), (-1.15, 0, 1.9)[f], 2.5 + alt[i] * (.62, 1, .74)[f] * r.uniform(.45, .95)), r.uniform(.42, .85), j, 2)
        por(h, arvore(1, 3), (-.75, .6, 6.5), 20, .80), por(h, arvore(2, 3), (1.7, .7, 5.0), 130, .62), por(h, arvore(0, 3), (-2.4, .8, 4.0), 200, .55)
        for s in (-1, 1):
            tufos(self.junta("franja" + ("E" if s < 0 else "D"), (s * 4.0, -.4, 2.0), "cabeca"), [(s * r.uniform(-.4, .5), r.uniform(-1.2, 1.2), r.uniform(-1.8, .4)) for _ in range(9)], 2.5, .42, 61 + s, (0, -.1, -1))
        for j in range(16):                                               # flores: pontos de cor quente
            i = r.randrange(8)
            h.bola((-3.5 + i + r.uniform(-.4, .4), -1.75 + r.uniform(-.2, .2), 2.8 + alt[i] * r.uniform(.1, .5)), .22, mat("liso", ("F7C62F", "F2645A", "FFF1DE")[j % 3], .7), 0, 0, 1)
        jm = self.junta("mand", (0, -.2, -1.7), "cabeca")
        carne(jm, [((-2.3, -.4, -.7), 1.25, (2.3, -.4, -.7), 1.25), ((-1.25, -2.5, -.85), .95, (1.25, -2.5, -.85), .95), ((-2.3, -.6, -.5), 1.15, (-1.25, -2.5, -.8), .95), ((2.3, -.6, -.5), 1.15, (1.25, -2.5, -.8), .95)], C, .17, .06, .8, .20, 8)
        for x, n in ((-.95, .75), (1.0, .95)):
            espinho(jm, (x, -3.05, -.15), (x * 1.05, -3.15, -.15 + n), .32, osso, 5, seg=3)
        tufos(self.junta("barba", (0, -2.7, -1.5), "mand"), [(r.uniform(-1.7, 1.7), r.uniform(-.3, .4), 0) for _ in range(16)], 2.7, .42, 71)
        for j in range(12):                                               # pedras que estavam so pousadas em cima
            lasca(self.junta(f"solta{j}"), (0, 0, -.5), r.uniform(.7, 1.5), r.uniform(.6, 1.1), r.uniform(.8, 1.5), R, 300 + j, (r.uniform(0, 90), 0, 0))

        # encostas que escondem o corpo enquanto ela dorme: so pedra e mato por fora. Desabam uma a uma.
        for j, (x, y, w, h, q) in enumerate(self.ENCOSTA):
            k = self.junta(f"encosta{j}", (x, y, 0))
            r2, bm = random.Random(40 + j), bmesh.new()
            bmesh.ops.create_grid(bm, x_segments=13, y_segments=9, size=1)
            for v in bm.verts:
                a, b_ = v.co.x, v.co.y
                g = max(0, 1 - math.hypot(a, b_) ** 1.5)
                v.co = Vector((a * w, b_ * w * .55, h * g ** .8 * (1 + .30 * noise.noise(Vector((a * 2.4 + j * 5, b_ * 2.4, 1)))) - 1.5))
            k.por("Encosta", bm, bruto("encosta", "6E9A3A", "4C7429", "93B84C", .6, 2.4, .12, .95), liso=0)
            for i in range(12):
                a, b_ = r2.uniform(-.62, .62), r2.uniform(-.75, -.05)
                z = h * max(0, 1 - math.hypot(a, b_) ** 1.5) ** .8
                if i % 3:
                    lasca(k, (a * w, b_ * w * .55, z - 1.2), r2.uniform(1.6, 3.0), 1.6, r2.uniform(2.2, 4.2), R, 400 + 20 * j + i, (r2.uniform(-22, 4), a * 34, r2.uniform(-30, 30)))
                else:
                    moita(k, (a * w, b_ * w * .55, z), r2.uniform(.8, 1.5), i, 2)
            por(k, arvore(j % 3, 2), (r2.uniform(-.2, .2) * w, -.10 * w, h * .86), j * 70, .8), por(k, arvore((j + 1) % 3, 2), (r2.uniform(-.5, .5) * w, -.2 * w, h * .50), j * 40, .62)

    # x, y, largura, altura, segundo do filme em que desaba
    ENCOSTA = ((0, -3.5, 12.5, 18.5, 4.55), (-8.5, -1, 11, 15.5, 4.95), (8.5, -1, 11, 16.5, 5.15), (-16, 1, 11, 11, 5.6), (16, 1, 11, 10, 5.75))

    def pose(self, fr, u, t, e):
        """Tudo com chaves [[u, valor], ...]: sobe, curva, rola (tronco); cabeca, vira, tomba; boca; palpE/D (24 aberta, 84 fechada); olhar [lado, altura];
        maoE/D (ponto de apoio, medidas da criatura). treme: forca do tremor. solta: segundo em que as pedras rolam."""
        v = lambda n, d=0, q=0: chaves(e.get(n, d), max(0, u - q))
        T = e.get("t0", 0) + t
        resp, tr = math.sin(T * 1.5), v("treme") * math.sin(T * 47)
        rot = [v("curva") + .7 * resp, v("rola") + .5 * math.sin(T * .8), .25 * tr]
        M = Matrix.Translation((0, 3 + v("frente"), 10 + v("sobe") + .10 * resp + .05 * tr)) @ Euler([math.radians(g) for g in rot]).to_matrix().to_4x4() @ Matrix.Translation((0, -3, -10))
        self.por(fr, "corpo", M.translation, rot)
        c, cv = v("cabeca") + .8 * math.sin(T * 1.5 - .6), v("vira")
        self.por(fr, "cabeca", (0, v("pesco"), .08 * resp), (c, v("tomba"), cv), 1.30)
        self.por(fr, "mand", rot=(v("boca", 6) + 1.2 * resp, 0, 0))
        g = .10                                                            # as folhas chegam depois da cabeca
        da, dv = v("cabeca", 0, g) - v("cabeca"), v("vira", 0, g) - cv
        self.por(fr, "barba", rot=(-.6 * c + 1.6 * da + 2 * math.sin(T * 2.1), 1.2 * dv + 2 * math.sin(T * 1.7), 0))
        for s, n in ((-1, "E"), (1, "D")):
            self.por(fr, "franja" + n, rot=(-.8 * c + 1.4 * da + 2.5 * math.sin(T * 1.9 + s), 1.2 * dv, 0))
            pis = max((max(0, 1 - abs(T - q) / .13) for q in e.get("pisca", [])), default=0)
            p = v("palp" + n, 20)
            p += (86 - p) * min(1, pis * 1.3)
            self.por(fr, "palp" + n, rot=(p, 6 * s, 0), esc=1.16)
            self.por(fr, "sobr" + n, rot=(8 + .22 * (p - 24) + v("sobr" + n), 6 * s, 0))
            ol = [chaves([[a, q[i]] for a, q in e["olhar"]], u) for i in (0, 1)] if "olhar" in e else (0, 0)
            self.por(fr, "olho" + n, rot=(-ol[1], 0, ol[0]))
            self.por(fr, "perna" + n)
            om = M @ Vector((s * 5.8, -2.4, 19.0))
            mao = Vector([chaves([[a, q[i]] for a, q in e["mao" + n]], u) for i in range(3)]) if "mao" + n in e else Vector((s * 9.2, -10, 10))
            co, pu = criaturas.ik(om, mao, self.L, self.L, Vector((s * 1.0, .75, .15)))
            self.segmento(fr, "braco" + n, om, co), self.segmento(fr, "ante" + n, co, pu)
            self.por(fr, "mao" + n, pu, (v("punho" + n), 0, 0))
        ini = e.get("solta")
        for j, (x, _, w, h, q0) in enumerate(self.ENCOSTA):
            q = max(0, T - q0)
            tre = .10 * v("treme") * math.sin(T * 41 + j) if T < q0 else 0
            sm = min(1, q / 1.7)
            self.por(fr, f"encosta{j}", (tre + (.8 if x > 0 else -.8 if x < 0 else 0) * q, 0, -2.4 * q * q), (6 * sm, (10 if x > 0 else -10 if x < 0 else 3) * sm, 0), .001 if T >= 6.58 else 1)
        for j in range(12):                                               # queda livre a partir da crista e dos ombros
            r = random.Random(j)
            q = t - ini - r.uniform(0, 1.1) if ini is not None else -1
            if q < 0:
                self.por(fr, f"solta{j}", (0, 0, -20), esc=.001)
                continue
            a = Vector((r.uniform(-7, 7), r.uniform(-9, -5), r.uniform(21, 25) + v("sobe")))
            self.por(fr, f"solta{j}", a + Vector((r.uniform(-1.5, 1.5) * q, -2.2 * q, 1.0 * q - 2.72 * q * q)), (260 * q * r.uniform(.5, 1), 190 * q, 0))

    def baques(self, e, n):
        return [(round(q * criaturas.FPS), f) for q, f in e.get("baque", [])]


class Gaivotas(criaturas.Criatura):
    """Bando que circula a montanha e debanda quando ela mexe. Batem asa e apontam para onde voam."""

    def montar(self):
        av, ci = mat("liso", "F2F3F0", .8), mat("liso", "8E959C", .8)
        for j in range(14):
            b = self.junta(f"b{j}")
            b.caixa((0, 0, 0), (.24, .95, .20), av, 0, topo=.6), b.caixa((0, -.55, 0), (.12, .24, .08), mat("liso", "E8A32C", .6), 0)
            for s, n in ((-1, "E"), (1, "D")):
                a = self.junta(f"b{j}{n}", (s * .08, 0, .06), f"b{j}")
                a.caixa((s * .50, 0, 0), (1.0, .42, .05), av, 0), a.caixa((s * 1.15, .06, 0), (.42, .28, .05), ci, 0)

    def onde(self, j, T, medo):
        r = random.Random(j)
        R, h, w = r.uniform(11, 22), r.uniform(28, 46), r.uniform(.28, .42) * (1 if j % 3 else -1)
        a = r.uniform(0, math.tau) + w * T
        p = Vector((3 + R * math.cos(a), 56 + .5 * R * math.sin(a), h + math.sin(T * .9 + j)))
        q = max(0, T - medo - r.uniform(0, .45))
        return p + Vector((math.cos(a) * 9 + (4 if j % 2 else -4), -7, 5)) * q * min(1, q * 1.6), q

    def pose(self, fr, u, t, e):
        T, medo = e.get("t0", 0) + t, e.get("medo", 99)
        for j in range(14):
            p, q = self.onde(j, T, medo)
            d = self.onde(j, T + .05, medo)[0] - p
            self.por(fr, f"b{j}", p, (math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))) * -.5, 0, math.degrees(math.atan2(d.x, -d.y))), 1.0)
            w = math.sin(T * (17 if q else 8.5) + j * 1.7)
            for s, n in ((-1, "E"), (1, "D")):
                self.por(fr, f"b{j}{n}", rot=(0, -s * (8 + 34 * w), 0))


class RuaViva(criaturas.Criatura):
    """Arvores e carros da mesma rua, soltos para reagir: vento leve sempre, balanco quando o chao treme."""
    ARV = ((-1, 13.5, 0), (1, 15.5, 1), (1, 47, 0), (1, 36, 1), (-1, 44, 2), (-1, 30, 1), (1, 53, 2), (-1, 52, 0))
    CAR = ((-3.2, 9.0, 90, "2C5D8F"), (3.25, 8.6, -90, "D9A21B"), (3.55, 26, -90, "2C5D8F"), (2.2, 19.5, 58, "E4E1D8"), (-3.5, 17.5, 97, "2F6B4A"))

    def montar(self):
        for j, (s, y, i) in enumerate(self.ARV):
            por(self.junta(f"a{j}", (s * 5.55, y, .14)), arvore(i, 4 if y < 14 else 3), (0, 0, 0), y * 40, 1.0)
        for j, (x, y, g, c) in enumerate(self.CAR):
            carro(self.junta(f"c{j}", (x, y, 0)), 0, 0, g, c)

    def pose(self, fr, u, t, e):
        T = e.get("t0", 0) + t
        A = sum(f * min(1, (T - q) / .08) * math.exp(-(T - q) / d) for q, f, d in e.get("tremores", []) if T > q)
        for j in range(len(self.ARV)):
            self.por(fr, f"a{j}", rot=(.7 * math.sin(T * 1.6 + j) + 2.0 * A * math.sin(T * 23 + j), .9 * math.sin(T * 1.3 + j * 2) + 2.6 * A * math.sin(T * 19 + j * 2), 0))
        for j in range(len(self.CAR)):
            self.por(fr, f"c{j}", (0, 0, .07 * A * abs(math.sin(T * 21 + j))), (1.2 * A * math.sin(T * 21 + j), 1.6 * A * math.sin(T * 17 + j), 0))


def nuvem(i):
    """Volume barato: poucas bolas de 320 faces, base reta, uma malha por molde."""
    def fn(k):
        r, m = random.Random(i), mat("liso", "D3DEEE", .95)
        for j in range(9):
            x = (j - 4) * .60
            q = 1.12 - abs(x) * .27 + r.uniform(-.12, .16)
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
            for v in bm.verts:
                v.co = v.co * q * (1 + .16 * noise.noise(v.co * 1.9 + Vector((j, i, 0))))
                v.co.z = max(v.co.z, -.30 * q)
            k.por("N", bm, m, (x + r.uniform(-.1, .1), r.uniform(-.35, .35), q * .34), liso=0)
    return molde(("nuvem2", i), fn)


def shortrua(hora):
    k, r = pecas.Kit("RUA_TESTE"), random.Random(2)
    k.caixa((0, 60, -.45), (500, 500, .3), bruto("mato", "6B8F3A", "4B6B28", "88A94A", .3, 3, .08), 0)
    k.caixa((0, 40, -.10), (9.4, 120, .2), ASF(), 0)
    am, br = bruto("tinta_a", "E8B71E", "C79A1A", None, 3, 26, .02, .8), bruto("tinta_b", "E9E6DB", "BDB9AC", None, 3, 26, .02, .8)
    for y in range(-16, 90, 4):
        k.caixa((0, y + 1, .003), (.20, 2.1, .010), am, 0)
    for s in (-1, 1):
        k.caixa((s * 4.1, 40, .002), (.13, 120, .010), br, 0)
        k.caixa((s * 6.2, 40, .0), (2.7, 120, .30), PEDRA(), 0)
        for y in range(-10, 18, 2):
            k.caixa((s * 4.80, y + 1, .01), (.26, 1.97, .34), CONC(), .025, seg=1)
        k.caixa((s * 4.80, 57, .01), (.26, 78, .34), CONC(), 0)
        for y in (3, 19, 35, 51):
            k.caixa((s * 4.45, y, .004), (.55, .9, .012), FERRO(), 0)      # bocas de lobo
    for x in range(-4, 5):
        k.caixa((x * .98, 9.2, .004), (.56, 2.8, .012), br, 0)
    for _ in range(16):                                                    # remendos e trincas do asfalto
        a, x, y = r.uniform(0, 6), r.uniform(-3.6, 3.6), r.uniform(-1, 30)
        for q in range(5):
            a += r.uniform(-.8, .8)
            k.caixa((x, y, .002), (r.uniform(.5, 1.0), .022, .008), mat("liso", "1D1F23", 1), 0, (0, 0, math.degrees(a)))
            x, y = x + .6 * math.cos(a), y + .6 * math.sin(a)
    for x, y, w in ((-2.4, 4.5, 2.2), (2.3, 14, 2.8)):
        k.caixa((x, y, .001), (w, 1.7, .008), bruto("remendo", "2F3237", "26292D", None, 1, 30, .03, .95), 0)
    E = [(7.6, 3, 0, 1), (8.4, 4, 1, 0), (7.0, 2, 2, 1), (8.4, 3, 4, 0), (7.6, 4, 7, 0), (8.4, 3, 5, 1), (7.0, 4, 3, 0), (8.4, 3, 6, 1), (7.6, 5, 1, 0), (8.4, 4, 2, 0)]
    D = [(8.4, 4, 3, 0), (7.0, 3, 5, 1), (8.4, 4, 6, 0), (7.6, 3, 2, 1), (8.4, 4, 0, 0), (7.0, 3, 1, 1), (8.4, 4, 4, 0), (7.6, 3, 7, 1), (8.4, 5, 5, 0), (7.6, 4, 6, 0)]
    for s, lst in ((-1, E), (1, D)):
        y = -9.0 if s < 0 else -11
        for w, n, i, t in lst:
            por(k, predio(w, n, i, t) if y < 17 else predio_longe(w, n, i), (s * 7.55, y + w / 2, .12), -90 * s if s < 0 else -90)
            y += w + .04
    for j in range(12):                                                    # quarteiroes em volta do colosso: so a versao simples
        for q, x in enumerate((-46, -34, -21.5, 21.5, 34, 46)):
            y = 38 + 9.5 * j
            if y < 110:
                por(k, predio_longe(8.4, 3 + (j * 3 + q * 2) % 2 + (q in (0, 5)), (j * 5 + q * 3) % 8), (x, y, 0), 90 if x < 0 else -90)
    for q, (w, n, i) in enumerate(((8.4, 3, 1), (7.6, 2, 5), (8.4, 3, 3), (7.6, 2, 6))):                                   # fim da rua, aos pes dele
        por(k, predio_longe(w, n, i), (-12.4 + 8.2 * q, 57, 0), 0)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=50, y_segments=24, size=1)
    for v in bm.verts:
        x, y = v.co.x * 190, v.co.y * 60
        v.co = Vector((x, y, 34 * max(0, 1 - (y / 60) ** 2) * (.75 + .5 * noise.noise(Vector((x * .013, y * .02, 3)))) - 1))
    mo = k.por("Morro", bm, bruto("morro", "5E8A34", "3C6424", "7DA243", 1.3, 3, .2), (0, 190, 0), liso=0)
    for j in range(110):
        x, y = r.uniform(-120, 120), r.uniform(-50, 5)
        z = 34 * max(0, 1 - (y / 60) ** 2) * (.75 + .5 * noise.noise(Vector((x * .013, y * .02, 3)))) - 1
        por(k, arvore(j, 1), (x, 190 + y, z - 1), j * 50, r.uniform(1.2, 2.2))
    for s, y, i in ((-1, 13.5, 0), (1, 15.5, 1), (1, 47, 0), (1, 36, 1), (-1, 44, 2), (-1, 30, 1), (1, 53, 2), (-1, 52, 0)):
        k.caixa((s * 5.55, y, .16), (1.1, 1.1, .05), bruto("terra", "5B4330", "3E2D20", None, 2, 8, .05), 0)
    for s, ys in ((1, (17, 31, 45)), (-1, (10.2, 24.4, 52))):
        for y in ys:
            poste(k, s * 5.25, y, s)
    for q in (-1, -.4, .4, 1):                                             # fiacao
        for a, b in ((17, 31), (31, 45)):
            k.tubo([(5.25 + q, a + (b - a) * u / 6, 8.8 - 1.3 * 4 * (u / 6) * (1 - u / 6)) for u in range(7)], .022, FERRO(), lados=1)
    for j, (x, y, z, e, g) in enumerate(((-62, 230, 62, 17, 10), (70, 250, 74, 20, -8), (8, 290, 104, 25, 4), (-120, 300, 112, 24, 0), (128, 310, 126, 26, 12), (-40, 330, 160, 24, 0), (75, 330, 180, 22, 5), (20, 260, 42, 18, 0))):
        por(k, nuvem(j % 3), (x, y, z), g, e)
    k.luz('SUN', 4.6, "FFE9C4", (6.0, -10, 11.5), (0, 0, 0), angle=.008)
    pecas.ceu([(0, "BFE6F5"), (.12, "7CC4F0"), (.38, "2F8FE6"), (1, "1457BE")], None, 1.0, 1.0)
    aj = dict(metropole.AR, exposicao=-.18, rebate="C6CCDA", ambiente=.60, sombra=130, acab=dict(brilho=.05, limiar=1.4, vinheta=.14, sat=1.34))
    return aj, metropole._luzes(k), None


def _cabelo_mechas(self):
    """Cabelo em laminas facetadas (sem massa unica arredondada)."""
    if not self.cfg.get("laminas"):
        return _antigo(self)
    c, H, r = self.cfg, {"Head": 1.0}, random.Random(4)
    a, b, z0, z1 = figurino.CAB
    m = Malha()
    figurino.bloco(m, 0, .030, a + .016, b - .010, z0 + .23, z1 + .022, H, r=.09, q=.05)
    figurino.bloco(m, 0, .11, a + .014, b - .105, z0 + .09, z0 + .30, H, r=.07, q=.03)
    def mecha(p, d, l, w):
        p, d = Vector(p), Vector(d).normalized()
        x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
        n = x.cross(d)
        an = []
        for u, q, e in ((0, .75, 0), (.4, 1, .16), (.75, .62, .10)):
            ce = p + d * l * u + n * l * e
            an.append([m.add(ce + v, H) for v in (x * w * q, n * w * .55 * q, -x * w * q, -n * w * .45 * q)])
        t = m.add(p + d * l, H)
        m.face(tuple(reversed(an[0])))
        for A, B in zip(an, an[1:]):
            for i in range(4):
                m.face((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]))
        for i in range(4):
            m.face((an[-1][i], an[-1][(i + 1) % 4], t))
    for fila, (z, n, l) in enumerate(((z1 + .03, 9, .22), (z1 + .0, 12, .24), (z1 - .07, 14, .22), (z1 - .14, 15, .20), (z1 - .21, 14, .19), (z1 - .28, 12, .17))):
        for j in range(n):                                                 # costas e lados, em camadas
            g = math.radians(-8 + 196 * (j + .5 * (fila % 2)) / (n - 1))
            k_ = (.45, .85, 1, 1, 1, 1)[fila]
            mecha((math.cos(g) * a * 1.02 * k_, .02 + math.sin(g) * b * 1.0 * k_, z), (math.cos(g) * .62 + r.uniform(-.25, .25), math.sin(g) * .62, -.85 if fila else -.1 + r.uniform(0, .3)), l * r.uniform(.85, 1.2), .058)
    for j in range(8):                                                     # topo e franja
        x = -a * .9 + 1.8 * a * j / 7
        mecha((x * .8, -b * .15, z1 + .02), (x * .8 + .10, -.8, .42), .23, .055)
        mecha((x, -b * .80, z1 + .012), (x * .9 + .12, -.55, -.62), .17, .050)
    self._ob(m, "Cabelo", [bruto("cabelo" + c["cor_cabelo"], c["cor_cabelo"], "28160D", "482B1B", 5, 40, .002, .6, .4)], 20)


_antigo = figurino.Personagem._cabelo


def registrar():
    figurino.Personagem._cabelo = _cabelo_mechas
    figurino.FICHAS["KAU"] = dict(nome="KAU", laminas=True, pele="B97A50", sobrancelha="22140C", cor_cabelo="3A2114", roupa="jaqueta", camisa="E9E3D2", manga="B5231D", detalhe="E3D7BC",
                                  calca="2B4470", calca_clara="5272A6", tenis="E8E4DA", mochila="27435C", volumes=[], mechas=[])
    criaturas.ESPECIES.update(MACHADO=Machado, GAIVOTAS=Gaivotas, RUA=RuaViva)
    episodio.CENARIOS["shortrua"] = shortrua
    episodio.ATOR["shortrua_dia"] = ((0, "FFE6C8", 1), (0, "FFFFFF", 1))
