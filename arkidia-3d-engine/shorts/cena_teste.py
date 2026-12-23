"""Teste unico de direcao (videogame 3D cinematografico): protagonista numa rua, colosso entre os predios. Parametro visual: frames de referencia.
Arestas vivas, um material com relevo proprio para cada coisa, sol duro. Usa o motor, o figurino e o exportador como estao."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from arkidia import criaturas, episodio, figurino, metropole, pecas
from arkidia.estudio import cor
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


ASF = lambda: bruto("asfalto2", "44474E", "33363C", "565960", 1.6, 15, .075, .9)
PEDRA = lambda: mat("laje", "A79F93", .9, .62, "6B655C")
CONC = lambda: bruto("concreto2", "B9B3A6", "938D81", "CBC5B8", .8, 14, .012, .9)
TELHA = lambda: bruto("telha2", "A8492C", "7C3322", "C4633C", 1.6, 18, .01, .85)
FERRO = lambda: mat("liso", "22262B", .45)
VIDRO = lambda i=0: mat("liso", ("1F3B4A", "2A4A58", "182F3D")[i % 3], .06)
MAD = lambda c="6A4426": mat("madeira", c, .7, 1.2)

FACH = (("tijolo", "9C4530", "F0E6D2", "24483E"), ("reboco", "D9A03C", "F3EAD6", "3B4F86"), ("reboco", "4C8C7E", "EFE7D5", "7A3B25"), ("tijolo", "B5663C", "EADFC8", "2D4A66"),
        ("reboco", "E6D8B8", "A8603A", "2F6B4A"), ("reboco", "3F78A8", "F1EBDD", "E0B040"), ("reboco", "BF5136", "F3E6CB", "2B3F52"), ("tijolo", "7A3A30", "D8CDB8", "46635A"))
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
    x.ratio = red
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    me.shade_smooth()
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


class Machado(criaturas.Criatura):
    """Colosso de 27 m: magro, curvado, braços longos, lascas de basalto nas costas e um crescente de osso na testa."""

    def montar(self):
        r, C, O, R = random.Random(5), COURO(), OSSO(), ROCHA()
        c = self.junta("corpo", (0, 0, 0))
        P = [((0, 2.4, 12.6), 2.0, (0, 1.6, 15.2), 1.45), ((0, 1.6, 15.2), 1.45, (0, -.8, 18.6), 2.7), ((0, -.8, 18.6), 2.7, (0, -2.2, 20.4), 2.3), ((0, -2.2, 20.4), 1.9, (0, -6.2, 21.2), 1.35)]
        for s in (-1, 1):
            P += [((s * 1.2, -2.4, 19.6), 1.55, (s * 4.6, -2.4, 20.4), 1.55), ((s * 1.3, -3.2, 18.6), 1.25, (s * 2.5, -2.4, 17.4), .9), ((s * .9, 1.2, 14.4), .8, (s * 2.3, -.4, 18), 1.0), ((s * 1.0, 2.2, 12.6), 1.5, (s * 2.4, 2.5, 12.4), 1.5)]
            for q in range(5):                                            # costelas a mostra
                z = 17.6 - .62 * q
                P.append(((s * 2.95 - s * .22 * q, -.4 + .3 * q, z + .7), .30, (s * .75, -3.62 + .46 * q, z - .35), .27))
        carne(c, P, C, .17, .22, 1.0, .30)
        for j in range(9):                                                # lascas de basalto na espinha
            u = j / 8
            y, z, t = -3.6 + 6.0 * u, 22.6 + 1.4 * math.sin(u * 2.2) - 6.0 * u ** 2, 1.6 + 3.6 * math.sin(math.pi * min(1, .25 + u * .8))
            for x in (-.9, 0, .9):
                tt = t * (1 if x == 0 else .6) * r.uniform(.85, 1.15)
                espinho(c, (x, y, z - .8), (x * 2.3 + r.uniform(-.3, .3), y + tt * .55, z + tt * .85), .62 * r.uniform(.8, 1.2), R, 5, seg=3, chato=.55)
        for s in (-1, 1):
            for j in range(9):
                x, y = s * r.uniform(3.4, 6.2), r.uniform(-3.4, -.6)
                espinho(c, (x, y, 21.0), (x + s * r.uniform(.4, 1.6), y + r.uniform(0, 1.4), 22.3 + r.uniform(0, 2.0)), r.uniform(.45, .8), R, 5, seg=3, chato=.7)
            cipos(c, (s * 4.6, -3.1, 20.4), (.9, .6, .4), 26, 3.0, s + 4)
        cipos(c, (0, -4.0, 20.6), (1.2, .7, .4), 26, 2.2, 9)
        cipos(c, (0, 1.2, 12.4), (1.5, 1.1, .4), 30, 2.8, 12)
        # pernas de passada, fincadas na rua
        for s in (-1, 1):
            p = self.junta("perna" + ("E" if s < 0 else "D"), (0, 0, 0), "corpo")
            q, jo, to, pe = (s * 2.2, 2.4, 12.4), (s * 3.5, -1.2 - s * .8, 7.4), (s * 3.2, 3.0 - s * .6, 3.4), (s * 3.3, .6 - s * 1.0, .7)
            carne(p, [(q, 1.55, jo, 1.05), ((s * 2.9, 2.4, 11), 1.0, (s * 3.4, .4, 8), .7), (jo, 1.0, to, .62), ((s * 3.6, .6, 7), .7, (s * 3.3, 2.6, 4.6), .4), (to, .66, pe, .74)]
                  + [(pe, .62, (pe[0] + x, pe[1] - 2.0 + abs(x) * .3, .42), .38) for x in (-1.1, 0, 1.1)] + [(pe, .5, (pe[0], pe[1] + 1.5, .4), .3)], C, .15, .16, 1.3, .32, s + 2)
            for x in (-1.1, 0, 1.1):
                espinho(p, (pe[0] + x, pe[1] - 2.0 + abs(x) * .3, .5), (pe[0] + x * 1.25, pe[1] - 3.7, .02), .34, O, 6, (0, 0, .3))
            espinho(p, (jo[0], jo[1] - .5, jo[2] - .2), (jo[0] + s * .3, jo[1] - 1.7, jo[2] + 1.9), .6, R, 5, seg=3)
            cipos(p, (jo[0], jo[1] + .3, jo[2]), (.5, .5, .5), 16, 2.0, s + 20)
        # bracos: um agarra a cornija, o outro desce para a rua
        for s, om, co, mao, dir_ in ((-1, (-5.0, -2.4, 20.2), (-9.4, -5.0, 19.2), (-7.7, -11.6, 15.6), (.55, -.1, -1)), (1, (5.0, -2.4, 20.2), (6.4, -.6, 13.2), (4.0, -7.4, 8.4), (-.12, -.62, -.8))):
            b = self.junta("braco" + ("E" if s < 0 else "D"), (0, 0, 0), "corpo")
            om, co, mao, d = Vector(om), Vector(co), Vector(mao), Vector(dir_).normalized()
            m1, m2 = om.lerp(co, .35), co.lerp(mao, .30)
            lado = Vector((0, 1, 0)) if s < 0 else Vector((1, 0, 0))
            PP = [(om, 1.35, co, .78), (m1 + Vector((s * .4, -.4, 0)), .95, om.lerp(co, .8), .6), (co, .92, mao, .66), (m2 + Vector((0, 0, .35)), 1.05, co.lerp(mao, .75), .55), (mao, .75, mao + d * .9, .95)]
            pontas = []
            for j in range(4):
                a = mao + d * .8 + lado * (.62 * (j - 1.5))
                e = a + d * (2.0 + .35 * (j in (1, 2))) + lado * .28 * (j - 1.5) + Vector((-s * .25, -.35, .25))
                f = e + (d * 1.0 + Vector((s * .30, .25, -1.0))).normalized() * 1.7
                PP += [(a, .44, e, .36), (e, .38, f, .26)]
                pontas.append((f, e))
            pol = mao + d * .5 - lado * 1.0
            PP.append((pol, .36, pol + d * 1.2 - lado * .8, .24))
            pontas.append((pol + d * 1.2 - lado * .8, pol))
            carne(b, PP, C, .125, .14, 1.4, .30, s + 5)
            for f, e in pontas:
                espinho(b, f - (f - e).normalized() * .25, f + (f - e).normalized() * 1.75 + Vector((s * .1, .15, -.1)), .34, O, 6, seg=5)
            for j in range(5):                                            # lascas no antebraco
                p = co.lerp(mao, .08 + .13 * j) + Vector((s * .25, .3, .4))
                espinho(b, p, p + (co - mao).normalized() * 1.1 + Vector((s * .5, .5, .9)), .34, R, 5, seg=3, chato=.6)
            cipos(b, co, (.45, .45, .4), 18, 2.6, s + 30)
            cipos(b, co.lerp(mao, .5), (.5, 1.2, .25), 16, 1.7, s + 40)
        # cabeca
        h = self.junta("cabeca", (0, -7.0, 21.6), "corpo")
        carne(h, [((0, 1.6, .2), 1.35, (0, -1.0, .1), 1.75), ((0, -1.0, -.1), 1.5, (0, -4.0, -.95), .80), ((-1.0, -.9, -.4), .95, (-.55, -3.6, -.8), .5), ((1.0, -.9, -.4), .95, (.55, -3.6, -.8), .5),
                  ((-1.9, -1.0, 1.0), .52, (-.25, -2.9, .62), .42), ((1.9, -1.0, 1.0), .52, (.25, -2.9, .62), .42), ((-1.7, -.3, -.5), .6, (-1.3, 1.2, -1.2), .6), ((1.7, -.3, -.5), .6, (1.3, 1.2, -1.2), .6)], C, .095, .10, 2.2, .40, 3)
        for s in (-1, 1):
            h.bola((s * 1.10, -2.02, .10), (.66, .55, .52), mat("liso", "07090A", .6), 0, 0, 3)
            h.bola((s * 1.12, -2.34, .10), (.44, .30, .37), mat("luz", "FF8A10", .5, forca=2.6), 0, 0, 3)
            h.bola((s * 1.13, -2.625, .10), (.065, .06, .30), mat("liso", "0A0504", .3), 0, 0, 2)
            for j in range(3):                                            # olhos menores
                h.bola((s * (1.62 + .13 * j), -1.45 + .42 * j, -.30 - .22 * j), .13 - .02 * j, mat("luz", "FF9A1C", .5, forca=4.0), 0, 0, 2)
            for j in range(9):                                            # dentes de cima, irregulares
                u = j / 8
                p = Vector((s * (.18 + .98 * u ** .7), -4.60 + 3.0 * u ** 1.5, -1.45 + .22 * u))
                espinho(h, p, p + Vector((s * .05, -.10, -(.95 if j in (1, 3) else .55) * r.uniform(.8, 1.15))), .15, O, 5, (0, -.05, 0), 3)
            # crescente de osso em forma de lamina; o lado direito esta quebrado
            quebra = .66 if s > 0 else 1.0
            L = [Vector((s * x, y, z)) for x, y, z in ((0, -1.9, 1.35), (1.5, -1.5, 1.75), (3.0, -.7, 2.6), (4.2, .2, 4.0), (4.9, 1.0, 5.9), (4.8, 1.5, 7.9), (4.1, 1.7, 9.4))]
            lar, bm, ant = (.55, .95, 1.15, 1.05, .85, .52, .04), bmesh.new(), None
            nn, sub = (5 if s > 0 else 7), 4
            for j in range((nn - 1) * sub + 1):
                u = j / sub
                i0 = min(int(u), 5)
                p = [L[max(0, min(6, i0 + w))] for w in (-1, 0, 1, 2)]
                v = u - i0
                pos = .5 * (2 * p[1] + (p[2] - p[0]) * v + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * v * v + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * v ** 3)
                t = (p[2] - p[1]).lerp(p[3] - p[2] if p[3] != p[2] else p[2] - p[1], v).normalized()
                fr = (Vector((0, -1, 0)) - t * -t.y).normalized()
                up = t.cross(fr).normalized() * s
                e = (lar[i0] * (1 - v) + lar[i0 + 1] * v) * (1 + .10 * (j % 2)) * (r.uniform(.74, .86) if j % 5 == 3 else 1)
                q = e * .62
                an = [bm.verts.new(pos + w) for w in (up * -e, up * -e * .25 + fr * q, up * e * .45 + fr * q * .55, up * e, up * e * .3 - fr * q * .6, up * -e * .5 - fr * q * .6)]
                if ant:
                    for w in range(6):
                        bm.faces.new((ant[w], ant[(w + 1) % 6], an[(w + 1) % 6], an[w]))
                else:
                    bm.faces.new(an)
                ant = an
            bm.faces.new(ant)
            h.por("Lamina", bm, O, liso=20)
            for j in range(5):                                            # lascas soltas na borda da lamina
                p = L[min(j + 1, nn - 1)]
                espinho(h, p, p + Vector((s * r.uniform(.5, 1.1), .3, r.uniform(-.5, .5))), .30, O, 5, seg=3, chato=.5)
        carne(h, [((0, -.6, -1.3), .8, (0, -3.7, -1.35), .5)], mat("liso", "3A0F12", .5), .12, .05, 2, .5)
        cipos(h, (0, 1.2, -1.0), (1.1, .5, .5), 40, 2.6, 50, .12)
        j_ = self.junta("mand", (0, -.3, -1.5), "cabeca")
        carne(j_, [((-1.15, .2, 0), .52, (-.45, -3.5, -.55), .36), ((1.15, .2, 0), .52, (.45, -3.5, -.55), .36), ((-.45, -3.5, -.55), .40, (.45, -3.5, -.55), .40), ((0, -.4, -.35), .5, (0, -3.2, -.6), .4)], C, .09, .08, 2.4, .42, 8)
        carne(j_, [((0, -.6, .15), .36, (0, -2.9, -.08), .26)], mat("liso", "A3322C", .4), .08, .04, 2, .5)
        for s in (-1, 1):
            for j in range(7):
                u = j / 6
                p = Vector((s * (.16 + .86 * u ** .7), -3.72 + 2.7 * u ** 1.4, -.28 + .30 * u))
                espinho(j_, p, p + Vector((0, -.10, (.95 if j in (0, 2) else .5) * r.uniform(.85, 1.1))), .14, O, 5, seg=3)
            espinho(j_, (s * .35, -3.7, -.8), (s * .5, -4.1, -2.3), .26, O, 5, seg=4)

    def pose(self, fr, u, t, e):
        resp = math.sin(t * 1.4)
        self.por(fr, "corpo", (0, 0, 0))
        self.por(fr, "cabeca", (0, 0, .08 * resp), (e.get("cabeca", 0) + resp, e.get("tomba", 0), e.get("vira", 0)), 1.38)
        self.por(fr, "mand", rot=(e.get("boca", 16) + 2 * resp, 0, 0))
        for n in ("perna", "braco"):
            for s in "ED":
                self.por(fr, n + s)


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
        for y in range(-20, 96, 2):
            k.caixa((s * 4.80, y + 1, .01), (.26, 1.97, .34), CONC(), .025, seg=1)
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
            por(k, predio(w, n, i, t), (s * 7.55, y + w / 2, .12), -90 * s if s < 0 else -90)
            y += w + .04
    for j in range(34):                                                    # cidade ao fundo e morro arborizado
        x, y, n = r.uniform(-75, 75), r.uniform(84, 130), r.randrange(4, 9)
        if abs(x) > 9:
            metropole.predio(k, (x, y, r.uniform(-3, 4)), r.uniform(-15, 15), 9, 9, n, j, False, False)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=50, y_segments=24, size=1)
    for v in bm.verts:
        x, y = v.co.x * 190, v.co.y * 60
        v.co = Vector((x, y, 34 * max(0, 1 - (y / 60) ** 2) * (.75 + .5 * noise.noise(Vector((x * .013, y * .02, 3)))) - 1))
    mo = k.por("Morro", bm, bruto("morro", "5E8A34", "3C6424", "7DA243", 1.3, 3, .2), (0, 190, 0), liso=0)
    for j in range(330):
        x, y = r.uniform(-120, 120), r.uniform(-50, 5)
        z = 34 * max(0, 1 - (y / 60) ** 2) * (.75 + .5 * noise.noise(Vector((x * .013, y * .02, 3)))) - 1
        por(k, arvore(j, 2), (x, 190 + y, z - 1), j * 50, r.uniform(1.2, 2.2))
    for s, y, i in ((-1, 11.5, 0), (1, 13.5, 1), (1, 47, 0), (1, 41, 1), (-1, 44, 2), (-1, 33, 1), (1, 52, 2)):
        por(k, arvore(i), (s * 5.55, y, .14), y * 40, 1.0)
        k.caixa((s * 5.55, y, .16), (1.1, 1.1, .05), bruto("terra", "5B4330", "3E2D20", None, 2, 8, .05), 0)
    for s, ys in ((1, (17, 31, 45, 59)), (-1, (10.2, 24.4, 52))):
        for y in ys:
            poste(k, s * 5.25, y, s)
    for q in (-1, -.4, .4, 1):                                             # fiacao
        for a, b in ((17, 31), (31, 45)):
            k.tubo([(5.25 + q, a + (b - a) * u / 6, 8.8 - 1.3 * 4 * (u / 6) * (1 - u / 6)) for u in range(7)], .022, FERRO(), lados=1)
    for x, y, g, c in ((-3.2, 9.0, 90, "2C5D8F"), (3.25, 8.6, -90, "D9A21B"), (3.55, 26, -90, "2C5D8F"), (2.2, 19.5, 58, "E4E1D8"), (-3.5, 17.5, 97, "2F6B4A")):
        carro(k, x, y, g, c)
    te, cc = mat("tijolo", "9C4530", .9, 1, "CDBFA8"), CONC()
    for j in range(70):                                                    # entulho da cornija agarrada
        q = r.random()
        t = r.uniform(.10, .55) * (1.5 if j % 9 == 0 else 1)
        k.caixa((-6.9 + 6.2 * q ** 1.6 + r.uniform(-.3, .3), 27.4 + r.gauss(0, 2.4), t * .3 + (.15 if q < .3 else 0)), (t * 1.4, t, t * .8), (te, cc, te)[j % 3], .02, [r.uniform(0, 360) for _ in range(3)], 1)
    for j in range(18):                                                    # pedacos ainda caindo
        t = r.uniform(.12, .5)
        k.caixa((r.uniform(-6.9, -5.2), 27.4 + r.gauss(0, 1.8), r.uniform(4, 13)), (t * 1.5, t, t), (te, cc)[j % 2], .02, [r.uniform(0, 360) for _ in range(3)], 1)
    k.luz('SUN', 4.6, "FFE9C4", (6.0, -10, 11.5), (0, 0, 0), angle=.008)
    pecas.ceu([(0, "D5E9F2"), (.10, "A5D2EC"), (.35, "5CA6DE"), (1, "2467B4")], "FFFFFF", 1.0, .85)
    aj = dict(metropole.AR, exposicao=-.32, rebate="B9C2CC", ambiente=.42, sombra=120, acab=dict(brilho=.06, limiar=1.3, vinheta=.20, sat=1.16))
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
    criaturas.ESPECIES["MACHADO"] = Machado
    episodio.CENARIOS["shortrua"] = shortrua
    episodio.ATOR["shortrua_dia"] = ((0, "FFE6C8", 1), (0, "FFFFFF", 1))
