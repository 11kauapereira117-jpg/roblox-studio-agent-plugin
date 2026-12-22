"""Personaliza um corpo blocky baixado: detecta as 15 partes R15, cria o esqueleto e acrescenta roupa, rosto e cabelo.

So acrescenta o que falta; a geometria do corpo continua sendo a do modelo original."""
import math
import os

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .estudio import cor
from .malha import Malha, prender

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
LADOS = (("Left", 1), ("Right", -1))
CAB_N, CAB_K = 2.9, 4.6                   # planta e perfil da cabeca classica
ALTURA = 1.72                             # metros

PROPS = ("piscar_L", "piscar_R", "olhos_feliz", "olhos_arregalar", "sobr_levantar", "sobr_bravo",
         "sobr_triste", "boca_sorriso", "boca_aberta", "boca_surpresa", "boca_triste")
EXPRESSOES = {
    "neutro": {},
    "feliz": {"boca_aberta": 1, "olhos_feliz": 1, "sobr_levantar": .5},
    "surpreso": {"boca_surpresa": 1, "olhos_arregalar": 1, "sobr_levantar": 1},
    "bravo": {"boca_triste": .8, "sobr_bravo": 1, "piscar_L": .25, "piscar_R": .25},
    "triste": {"boca_triste": 1, "sobr_triste": 1, "piscar_L": .15, "piscar_R": .15},
    "confiante": {"boca_sorriso": 1, "sobr_levantar": .2},
}


def fosco(nome, hexa=None, imagem=None, rug=.88, grao=.35, escala=38, brilho=.25):
    """Material fosco com grao de tecido; sem coat nem brilho plastico."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs["Roughness"].default_value = rug
    p.inputs["Specular IOR Level"].default_value = brilho
    if imagem:
        im = bpy.data.images.load(imagem, check_existing=True)
        im.pack()
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = im, 'EXTEND'
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = m.diffuse_color = cor(hexa)
    if grao:
        uv = nt.nodes.new("ShaderNodeUVMap" if imagem else "ShaderNodeTexCoord")
        no = nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = escala, 3
        bu = nt.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = grao, .006
        if imagem:
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (4, 1, 1)
            nt.links.new(uv.outputs[0], mp.inputs[0])
            nt.links.new(mp.outputs[0], no.inputs["Vector"])
        else:
            nt.links.new(uv.outputs["Object"], no.inputs["Vector"])
        nt.links.new(no.outputs[0], bu.inputs["Height"])
        nt.links.new(bu.outputs["Normal"], p.inputs["Normal"])
    return m


# ---- Deteccao das partes ------------------------------------------------------------

class Parte:
    def __init__(self, bm, verts):
        self.idx = [v.index for v in verts]
        self.a = Vector(min(v.co[i] for v in verts) for i in range(3))
        self.b = Vector(max(v.co[i] for v in verts) for i in range(3))
        self.c = (self.a + self.b) / 2


def _soltas(bm):
    falta, out = set(bm.verts), []
    while falta:
        pilha, comp = [falta.pop()], []
        while pilha:
            v = pilha.pop()
            comp.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o in falta:
                    falta.remove(o)
                    pilha.append(o)
        out.append(comp)
    return out


def detectar_r15(bm):
    """{nome R15: Parte} a partir da posicao dos segmentos soltos. Frente = -Y, esquerda do avatar = +X."""
    ps = [Parte(bm, c) for c in _soltas(bm)]
    if len(ps) != 15:
        raise RuntimeError(f"Corpo com {len(ps)} segmentos; a articulacao automatica exige os 15 do R15")
    larg = max(p.b.x for p in ps)
    centro = sorted((p for p in ps if abs(p.c.x) < .1 * larg), key=lambda p: p.c.z)
    if len(centro) != 3:
        raise RuntimeError("Tronco e cabeca nao identificados")
    out = dict(zip(("LowerTorso", "UpperTorso", "Head"), centro))
    for l, s in LADOS:
        lado = sorted((p for p in ps if p.c.x * s >= .1 * larg), key=lambda p: abs(p.c.x))
        if len(lado) != 6:
            raise RuntimeError("Bracos e pernas nao identificados")
        for grupo, nomes in ((lado[:3], ("Foot", "LowerLeg", "UpperLeg")), (lado[3:], ("Hand", "LowerArm", "UpperArm"))):
            for p, n in zip(sorted(grupo, key=lambda p: p.c.z), nomes):
                out[l + n] = p
    return out


# ---- Esqueleto ----------------------------------------------------------------------

def esqueleto(col, nome, P):
    arm = bpy.data.armatures.new(nome + "_Esqueleto")
    rig = bpy.data.objects.new(nome + "_Rig", arm)
    col.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')

    def osso(n, h, t, pai=None, deforma=True):
        b = arm.edit_bones.new(n)
        b.head, b.tail = h, t
        b.align_roll((0, -1, 0))
        b.use_deform = deforma
        if pai:
            b.parent = arm.edit_bones[pai]

    def junta(cima, baixo):               # meio da sobreposicao entre dois segmentos
        return (P[cima].a.z + P[baixo].b.z) / 2
    q, cin, pes = P["LowerTorso"].a.z, junta("UpperTorso", "LowerTorso"), P["Head"].a.z
    osso("HumanoidRootPart", (0, 0, q), (0, 0, q + .08), deforma=False)
    osso("LowerTorso", (0, 0, q), (0, 0, cin), "HumanoidRootPart")
    osso("UpperTorso", (0, 0, cin), (0, 0, pes), "LowerTorso")
    osso("Head", (0, 0, pes), (0, 0, P["Head"].b.z), "UpperTorso")
    for l, _ in LADOS:
        for (c, b, f), pai in ((("UpperArm", "LowerArm", "Hand"), "UpperTorso"),
                               (("UpperLeg", "LowerLeg", "Foot"), "LowerTorso")):
            x = P[l + c].c.x
            topo = P[l + c].b.z - (.40 * (P[l + c].b.x - P[l + c].a.x) if "Arm" in c else .05)
            zs = [topo, junta(l + c, l + b), junta(l + b, l + f), P[l + f].a.z]
            for i, n in enumerate((c, b, f)):
                osso(l + n, (x, 0, zs[i]), (x, 0, zs[i + 1]), pai if i == 0 else l + (c, b)[i - 1])
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in PROPS:
        rig[p] = 0.0
        rig.id_properties_ui(p).update(min=0.0, max=1.0)
    rig.hide_render = True
    arm.display_type = 'WIRE'
    return rig


# ---- Corpo --------------------------------------------------------------------------

def vestir(nome, bm, P, mats, col, rig):
    """Mantem a malha original; cria UV de roupa por membro, material e peso rigido por parte."""
    uv = bm.loops.layers.uv.new("Roupa")
    dono = {i: n for n, p in P.items() for i in p.idx}
    membro = {}
    for n in P:
        lado = next((l for l, _ in LADOS if n.startswith(l)), "")
        membro[n] = "Head" if n == "Head" else "torso" if "Torso" in n else \
            lado + ("braco" if "Arm" in n or "Hand" in n else "perna")
    cx = {}
    for n, m in membro.items():
        a, b = cx.get(m, (P[n].a.copy(), P[n].b.copy()))
        cx[m] = (Vector(map(min, a, P[n].a)), Vector(map(max, b, P[n].b)))
    ordem = ["pele", "torso", "braco", "perna"]
    for f in bm.faces:
        parte = dono[f.verts[0].index]
        m = membro[parte]
        f.smooth = True
        f.material_index = 0 if m == "Head" else ordem.index(next(o for o in ordem if m.endswith(o)))
        if m == "Head":
            continue
        a, b = cx[m]
        w, d, h = b.x - a.x, b.y - a.y, b.z - a.z
        larg = [w, d, w, d, w]
        n = f.normal
        topo = n.z > .72 and max(v.co.z for v in f.verts) > b.z - .05 * h
        c = 4 if topo else (0 if n.y < 0 else 2) if abs(n.y) >= abs(n.x) else 1 if n.x > 0 else 3
        for lp in f.loops:
            p = lp.vert.co - a
            x = (p.x, p.y, w - p.x, d - p.y, p.x)[c]
            x = min(larg[c] * .996, max(larg[c] * .004, x))
            v = p.y / d if topo else 1 - p.z / h
            lp[uv].uv = ((sum(larg[:c]) + x) / sum(larg), 1 - min(.998, max(.002, v)))
    me = bpy.data.meshes.new(nome + "_Corpo")
    bm.to_mesh(me)
    for k in ordem:
        me.materials.append(mats[k])
    ob = bpy.data.objects.new(nome + "_Corpo", me)
    col.objects.link(ob)
    prender(ob, rig, [{dono[i]: 1.0} for i in range(len(me.vertices))])
    wn = ob.modifiers.new("Normais", 'WEIGHTED_NORMAL')
    wn.weight, wn.keep_sharp = 100, True


# ---- Cabeca: tudo e projetado na malha real --------------------------------------------

_cab = {}


def _medir_cabeca(bm, P):
    p = P["Head"]
    idx = set(p.idx)
    faces = [[v.index for v in f.verts] for f in bm.faces if f.verts[0].index in idx]
    _cab.update(c=p.c.copy(), r=(p.b - p.a) / 2, bvh=BVHTree.FromPolygons([v.co.copy() for v in bm.verts], faces))


def _g(p):
    a = (abs(p.x) ** CAB_N + abs(p.y) ** CAB_N) ** (CAB_K / CAB_N) + abs(p.z) ** CAB_K
    return a ** (1 / CAB_K)


def mundo(p):
    """Coordenadas da cabeca (-1..1) para metros."""
    return Vector(p[i] * _cab["r"][i] + _cab["c"][i] for i in range(3))


def frente(x, z, fora=.012):
    o = mundo((x, -4, z))
    hit = _cab["bvh"].ray_cast(o, Vector((0, 1, 0)))[0]
    if hit is None:
        raise RuntimeError("Rosto fora da cabeca")
    return hit - Vector((0, fora * _cab["r"].y, 0))


def _driver(k, rig, prop):
    fc = k.driver_add("value")
    fc.driver.type = 'SCRIPTED'
    v = fc.driver.variables.new()
    v.name = "p"
    v.targets[0].id = rig
    v.targets[0].data_path = f'["{prop}"]'
    fc.driver.expression = "p"


def _decalque(nome, fn, formas, mats, col, rig):
    """fn(forma) -> Malha. formas: {propriedade: forma}; a primeira e a base."""
    base = next(iter(formas))
    ob = fn(formas[base]).objeto(nome, mats, col, rig)
    ob.shape_key_add(name="Base")
    for prop, forma in list(formas.items())[1:]:
        k = ob.shape_key_add(name=prop)
        for i, v in enumerate(fn(forma).v):
            k.data[i].co = v
        _driver(k, rig, prop)


def _disco(cx, cz, f, fora=.012, seg=28, aneis=5, n=2.0):
    """Forma f = (meia largura, meia altura, curva, inclinacao, dx, dz)."""
    m = Malha()
    w, h, curva, inc, dx, dz = f

    def pt(a, b):
        x = cx + dx + w * a
        return frente(x, cz + dz + h * b + curva * (1 - a * a) + inc * a, fora)
    o = m.add(pt(0, 0), {"Head": 1.0})
    prev = None
    for r in range(1, aneis + 1):
        cur = []
        for k in range(seg):
            t = 2 * math.pi * k / seg
            c, s = math.cos(t), math.sin(t)
            c, s = (math.copysign(abs(q) ** (2 / n), q) for q in (c, s))
            cur.append(m.add(pt(c * r / aneis, s * r / aneis), {"Head": 1.0}))
        for k in range(seg):
            j = (k + 1) % seg
            m.face((o, cur[k], cur[j]) if prev is None else (prev[k], cur[k], cur[j], prev[j]))
        prev = cur
    return m


BOCA_Z = -.40
# meia largura, canto, topo, base, dentes, lingua, arredondar
BOCAS = {"base": (.17, .0, .011, -.013, 0, 0, 0), "boca_sorriso": (.22, .060, -.004, -.034, 0, 0, 0),
         "boca_aberta": (.23, .055, .030, -.190, .24, .30, 0), "boca_surpresa": (.095, 0, .10, -.13, 0, 0, 1),
         "boca_triste": (.16, -.045, .022, -.004, 0, 0, 0)}


def _boca(f):
    larg, canto, topo, base, dentes, lingua, red = f
    m, nx = Malha(), 32
    linhas = [dentes * j / 3 for j in range(4)] + [dentes + (1 - lingua - dentes) * j / 5 for j in range(1, 6)]
    linhas += [1 - lingua + lingua * j / 3 for j in range(1, 4)]
    ids = []
    for i in range(nx + 1):
        a = -math.cos(math.pi * i / nx)
        par, eli = 1 - a * a, math.sqrt(max(0, 1 - a * a))
        k = par + (eli - par) * red
        # Linha com espessura quase constante ate a ponta.
        esp = .006 * (1 - red) * min(1, 6 * eli)
        s, b = canto + (topo - canto) * k + esp, canto + (base - canto) * k - esp
        ids.append([m.add(frente(larg * a, BOCA_Z + s + (b - s) * t), {"Head": 1.0}) for t in linhas])
    for i in range(nx):
        for j in range(len(linhas) - 1):
            mat = 1 if j < 3 else 2 if j >= 8 and 8 <= i < nx - 8 else 0
            m.face((ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]), mat)
    return m


def rosto(nome, cfg, col, rig):
    preto = fosco(nome + "_Traco", cfg.get("traco", "17171B"), rug=.6, grao=0)
    branco = fosco(nome + "_Branco", "F4F2EC", rug=.6, grao=0)
    lingua = fosco(nome + "_Lingua", "B6474C", rug=.7, grao=0)
    iris = fosco(nome + "_Iris", cfg["iris"], rug=.6, grao=0)
    pelo = fosco(nome + "_Pelo", cfg["sobrancelha"], rug=.8, grao=0)
    w, h = cfg.get("olho", (.085, .150))
    for l, s in (("L", 1), ("R", -1)):
        cx, cz = s * .30, .02
        p = f"piscar_{l}"
        def olho(kw, kh, dz, dx=0, fora=.012):
            return {"base": (w * kw, h * kh, 0, 0, s * dx, dz), p: (w * kw * 1.15, .012 * kh, -.03, 0, 0, -.03),
                    "olhos_feliz": (w * kw * 1.25, .016 * kh, .075, 0, 0, -.03),
                    "olhos_arregalar": (w * kw * 1.12, h * kh * 1.2, 0, 0, s * dx, dz * 1.2)}
        _decalque(f"{nome}_Olho_{l}", lambda f: _disco(cx, cz, f), olho(1, 1, 0), [preto], col, rig)
        # Metade inferior levemente colorida: da vida sem virar olho saltado.
        _decalque(f"{nome}_Iris_{l}", lambda f: _disco(cx, cz, f, .014), olho(.66, .42, -h * .42), [iris], col, rig)
        _decalque(f"{nome}_Reflexo_{l}", lambda f: _disco(cx, cz, f, .016),
                  {"base": (w * .26, h * .20, 0, 0, -.022, h * .46), p: (.001, .001, 0, 0, 0, -.03),
                   "olhos_feliz": (.001, .001, 0, 0, 0, .03),
                   "olhos_arregalar": (w * .28, h * .22, 0, 0, -.024, h * .56)}, [branco], col, rig)
        if cfg.get("cilios"):
            _decalque(f"{nome}_Cilio_{l}", lambda f: _disco(cx, cz, f, .013, n=3),
                      {"base": (w * .62, .016, .012, s * .040, s * w * .72, h * .80),
                       p: (w * .5, .012, 0, -s * .02, s * w * 1.1, -.045),
                       "olhos_feliz": (w * .4, .012, 0, -s * .03, s * w * 1.2, -.04),
                       "olhos_arregalar": (w * .62, .016, .012, s * .04, s * w * .8, h * 1.0)}, [preto], col, rig)
        q = cfg.get("sobr", (.135, .021))
        ex = cfg.get("sobr_extra", (0, 0))[0 if s > 0 else 1]
        b = (q[0], q[1], .020, -s * .012, s * .01, .275 + ex)
        _decalque(f"{nome}_Sobrancelha_{l}", lambda f: _disco(cx, cz, f, .013, n=3.5),
                  {"base": b, "sobr_levantar": (q[0], q[1], .035, -s * .012, s * .01, .36 + ex),
                   "sobr_bravo": (q[0], q[1] * 1.1, .0, s * .055, -s * .01, .205),
                   "sobr_triste": (q[0], q[1], .010, -s * .060, 0, .275)}, [pelo], col, rig)
    _decalque(nome + "_Boca", _boca, {"base": BOCAS["base"], **{k: v for k, v in BOCAS.items() if k != "base"}},
              [preto, branco, lingua], col, rig)


# ---- Cabelo importado ---------------------------------------------------------------

def cabelo(nome, cfg, mat, col, rig):
    """Cabelo do OverScore Proxy (CC0) ajustado a cabeca blocky, mais mechas facetadas."""
    arq = os.path.join(ASSETS, "overscore_proxy", "cabelos_cc0.blend")
    alvo = "CC0_" + cfg["cabelo"]
    with bpy.data.libraries.load(arq) as (de, para):
        if alvo not in de.meshes:
            raise RuntimeError(f"{alvo} nao existe em {arq}")
        para.meshes = [alvo]
    me = para.meshes[0].copy()
    bpy.data.meshes.remove(para.meshes[0])
    fora = []
    ex, ey, ez = cfg.get("cab_escala", (1, 1, 1))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    for v in bm.verts:
        p = Vector((v.co.x / .235 * ex, (v.co.y + .10) / .265 * ey, (v.co.z - 4.605) / .305 * ez))
        g = _g(p)
        lim = 1.075
        if g < lim:                       # empurra para fora da cabeca em vez de atravessar
            p *= (lim + .03 * g) / max(g, .2)
        elif g > cfg.get("cab_max", 9):   # recolhe coques e pontas que saem da silhueta
            p *= cfg["cab_max"] / g
        if cfg.get("sem_costeleta") and p.y < .25 and p.z < .15:
            fora.append(v)
        v.co = mundo(p)
    bmesh.ops.delete(bm, geom=fora, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    me.name = nome + "_Cabelo"
    me.materials.append(mat)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(24))
    ob = bpy.data.objects.new(nome + "_Cabelo", me)
    col.objects.link(ob)
    prender(ob, rig, {"Head": 1.0})
    if cfg.get("mechas"):
        m, esc = Malha(), _cab["r"].x / .62
        for pts, r, ach in cfg["mechas"]:
            m.caminho([mundo(p) for p in pts], [(0, r * esc * .7), (.3, r * esc), (.7, r * esc * .72), (1, .002)],
                      {"Head": 1.0}, seg=6, count=9, achatar=ach, up=(0, 1, .2))
        ob = m.objeto(nome + "_Mechas", [mat], col, rig)
        ob.data.set_sharp_from_angle(angle=math.radians(24))


# ---- Montagem --------------------------------------------------------------------------

def personalizar(malhas, cfg):
    """malhas: objetos importados do corpo. Devolve (colecao, rig). Remove os objetos originais da cena."""
    nome = cfg["nome"]
    col = bpy.data.collections.new(nome)
    bpy.context.scene.collection.children.link(col)
    bm = bmesh.new()
    for o in malhas:
        t = o.data.copy()
        t.transform(o.matrix_world)
        bm.from_mesh(t)
        bpy.data.meshes.remove(t)
    for lay in list(bm.loops.layers.uv):
        bm.loops.layers.uv.remove(lay)
    diag = max(max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=diag * 2e-5)
    zs = [v.co.z for v in bm.verts]
    xs, ys = ([v.co[i] for v in bm.verts] for i in (0, 1))
    k, base = ALTURA / (max(zs) - min(zs)), Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    for v in bm.verts:
        v.co = (v.co - base) * k
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    bm.verts.index_update()
    P = detectar_r15(bm)
    rig = esqueleto(col, nome, P)
    mats = {p: fosco(f"{nome}_{p}", imagem=os.path.join(ASSETS, "texturas", f"{cfg['roupa']}_{p}.png"))
            for p in ("torso", "braco", "perna")}
    mats["pele"] = fosco(nome + "_Pele", cfg["pele"], rug=.82, grao=.10, escala=150)
    _medir_cabeca(bm, P)
    vestir(nome, bm, P, mats, col, rig)
    bm.free()
    rosto(nome, cfg, col, rig)
    cabelo(nome, cfg, fosco(nome + "_CabeloMat", cfg["cor_cabelo"], rug=.8, grao=.22, escala=60, brilho=.3), col, rig)
    expressao(rig, cfg.get("expressao", "neutro"))
    return col, rig


def expressao(rig, nome):
    for p in PROPS:
        rig[p] = float(EXPRESSOES[nome].get(p, 0))
    rig.update_tag()
