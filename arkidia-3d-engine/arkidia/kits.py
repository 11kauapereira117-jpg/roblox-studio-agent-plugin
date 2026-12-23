"""Pecas prontas (biblioteca/kits/*.blend, CC0) e materiais pintados para o visual rico.

peca(k, "Stall_Empty", (x, y, z), giro, esc, tom): coloca uma peca. tom = cor da parede, do telhado ou do pano ("5AA0A8"), ou {"MI_RoundTiles": "3F5FA0"}.
arte("calcada", "FFFFFF", 2.0): material pintado que se repete a cada 2 m, em qualquer peca de pecas.Kit.
No exportador, tudo o que usa a mesma textura vira uma malha so por trecho: a cor de cada peca vai nos vertices."""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

from .pintura import Tela, cor, mistura

PASTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "kits")
ONDE, _arte, _img = {}, {}, {}
TINGE = ("MI_Plaster", "MI_RoundTiles", "MI_Banner", "MI_Trim_Cloth", "MI_RedBrick")        # materiais que recebem "tom" quando ele e uma cor so
CINZA = ("T_RoundTiles_BaseColor", "T_Plaster_BaseColor", "T_RedBrick_BaseColor", "T_Trim_Cloth_BaseColor", "Leaves_NormalTree_C", "Leaves_TwistedTree_C")      # texturas sem cor propria: quem manda e o tom
PADRAO = {"MI_Plaster": "F0E2C4", "MI_RoundTiles": "D2603A", "MI_RedBrick": "D08A5A", "MI_Banner": "C8402E", "MI_Trim_Cloth": "E8D8B8", "MI_Vine": "8CC850", "Leaves_NormalTree": "7CC04A", "Leaves_TwistedTree": "F088B8"}


def limpar():
    ONDE.clear(), _arte.clear(), _img.clear()


def _indice():
    if not ONDE:
        for arq in sorted(os.listdir(PASTA)):
            if arq.endswith(".blend"):
                with bpy.data.libraries.load(os.path.join(PASTA, arq)) as (f, _):
                    ONDE.update({n: arq for n in f.meshes if n not in ONDE})
    return ONDE


def _neutra(im):
    """Tira a cor da textura e guarda a pintura (luz e sombra), com media clara."""
    p = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(p)
    p = p.reshape(-1, 4)
    l = p[:, :3] @ np.array([.35, .5, .15], np.float32)
    l = np.clip(.90 * (l / max(.05, np.median(l[p[:, 3] > .5]))) ** .9, 0, 1)
    p[:, :3] = l[:, None]
    im.pixels.foreach_set(p.ravel())
    im.pack()


def _tingir(m):
    """Cor do vertice x textura, no arranjo que o glTF entende."""
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if not p.inputs["Base Color"].is_linked:
        return
    im = p.inputs["Base Color"].links[0].from_socket
    x, v = nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeVertexColor")
    x.data_type, x.blend_type, v.layer_name = 'RGBA', 'MULTIPLY', "cor"
    x.inputs[0].default_value = 1
    nt.links.new(im, x.inputs[6]), nt.links.new(v.outputs[0], x.inputs[7]), nt.links.new(x.outputs[2], p.inputs["Base Color"])


def malha_de(nome):
    me = bpy.data.meshes.get(nome)
    if me is None or not me.get("kit"):
        arq = _indice().get(nome)
        if not arq:
            raise KeyError(f"peca {nome!r} nao existe em biblioteca/kits")
        with bpy.data.libraries.load(os.path.join(PASTA, arq)) as (_, t):
            t.meshes = [nome]
        me = t.meshes[0]
        me["kit"] = 1
        for i, m in enumerate(me.materials):                            # cada carga traz copia do material e da imagem: fica a primeira
            b = m.name.split(".")[0]
            v = bpy.data.materials.get("kit_" + b)
            if v is None:
                m.name = "kit_" + b
                v = m
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE':
                        q = n.image.name.split(".")[0]
                        if q not in _img:
                            _img[q] = n.image
                            if q in CINZA:
                                _neutra(n.image)
                        n.image = _img[q]
                _tingir(m)
            me.materials[i] = v
    return me


def peca(k, nome, loc=(0, 0, 0), giro=0, esc=1.0, tom=None, rot=None, brilho=1.0):
    o = bpy.data.objects.new(nome, malha_de(nome))
    o.location, o.parent = loc, k.pai
    o.rotation_euler = [math.radians(g) for g in rot] if rot else (0, 0, math.radians(giro))
    o.scale = esc if isinstance(esc, (tuple, list)) else (esc,) * 3
    t = {**PADRAO, **(tom if isinstance(tom, dict) else {n: tom for n in TINGE} if tom else {})}
    o["tons"] = [t.get(m.name[4:], "FFFFFF") for m in o.data.materials]
    o["brilho"] = brilho
    k.col.objects.link(o)
    return o


# ---- materiais pintados -----------------------------------------------------------------------

def _voltas(x, y, r, w, h):
    return [(x + a, y + b) for a in (-w, 0, w) for b in (-h, 0, h) if -r < x + a < w + r and -r < y + b < h + r]


def _calcada(t, r):
    w, n = t.w, 8
    t.p[:] = cor("6A5F5A")
    for j in range(n):
        x, lin = r.uniform(0, w / n), []
        while x < w + w / n * .4:
            L = r.uniform(.85, 1.35) * w / n
            lin.append((x, L))
            x += L
        f = w / (lin[-1][0] + lin[-1][1] - lin[0][0])
        for x, L in lin:
            x, L = (x - lin[0][0]) * f, L * f
            c = mistura(("C9B79C", "B7A690", "A99CA0", "D3C2A4", "9FA0AA")[r.integers(5)], "8F8078", r.uniform(0, .35))
            y, h = j * w / n, w / n
            for a, b in _voltas(x + L / 2 + (j % 2) * w / n / 2, y + h / 2, L, w, w):
                g = r.uniform(-1.5, 1.5)
                t.ret(a - L / 2 + 3, b - h / 2 + 3, a + L / 2 - 2, b + h / 2 - 1, c * .66, 14, giro=g), t.ret(a - L / 2 + 3, b - h / 2 + 2, a + L / 2 - 4, b + h / 2 - 6, c, 14, giro=g)
                t.ret(a - L / 2 + 8, b - h / 2 + 5, a + L / 2 - 12, b - h / 2 + 11, c * 1.16, 3, .7, giro=g)


def _tabua(t, r):
    n = 6
    for i in range(n):
        x0, L = i * t.w / n, t.w / n
        c = mistura("B07A48", "8A5530", r.uniform(0, 1))
        t.ret(x0, 0, x0 + L, t.h, c)
        for _ in range(9):
            x = x0 + r.uniform(.06, .94) * L
            t.linha([(x, 0), (x + r.uniform(-5, 5), t.h * .3), (x + r.uniform(-5, 5), t.h * .7), (x, t.h)], r.uniform(1.2, 3), c * r.uniform(.62, .85), .8)
        t.linha([(x0 + 4, 0), (x0 + 4, t.h)], 4, c * 1.28, .8), t.linha([(x0 + L, 0), (x0 + L, t.h)], 6, "3A2214")
        y = r.uniform(.1, .9) * t.h
        t.linha([(x0, y), (x0 + L, y)], 5, "3A2214"), t.disco(x0 + L * .25, y + 14, 4, "3A2214"), t.disco(x0 + L * .75, y + 14, 4, "3A2214")


def _grama(t, r):
    t.p[:] = cor("6FA83E")
    t.tecido(0, 0, t.w, t.h, .22, 0, 128)
    for i in range(1700):
        x, y, L = r.uniform(0, t.w), r.uniform(0, t.h), r.uniform(9, 24)
        c, d = mistura("4E8A34", "B4D860", r.uniform(0, 1) ** 1.3), r.uniform(-6, 6)
        for a, b in _voltas(x, y, 30, t.w, t.h):
            t.linha([(a, b), (a + d, b - L)], 3, c, .75)


def _livros(t, r):
    t.p[:] = cor("2A1A14")
    for j in range(2):
        y0, x = j * t.h / 2, 2
        t.ret(0, y0 + t.h / 2 - 22, t.w, y0 + t.h / 2, "8A5530"), t.linha([(0, y0 + t.h / 2 - 21), (t.w, y0 + t.h / 2 - 21)], 3, "C98A50")
        while x < t.w - 14:
            L, h = min(r.uniform(16, 40), t.w - x - 2), r.uniform(.60, .88) * (t.h / 2 - 24)
            c, y = cor(("C8402E", "2E7D8A", "3F5FA8", "E0A030", "6A3F8A", "3F8A52", "D8C8A0", "8A3048")[r.integers(8)]), y0 + t.h / 2 - 22
            t.ret(x, y - h, x + L, y, c, 3), t.linha([(x + 3, y - h + 3), (x + 3, y)], 3, c * 1.3), t.linha([(x + L - 2, y - h + 3), (x + L - 2, y)], 4, c * .55)
            for q in (.15, .78):
                t.ret(x, y - h + h * q, x + L, y - h + h * q + 7, "E8C060" if r.random() < .7 else c * .6)
            if r.random() < .4:
                t.disco(x + L / 2, y - h * .5, L * .24, "E8C060")
            x += L + (r.uniform(8, 26) if r.random() < .12 else 0)


def _arcano(t, r):
    """Piso de pedra escura com frisos dourados."""
    w = t.w
    t.p[:] = cor("3B3560")
    for i in range(2):
        for j in range(2):
            x, y, c = i * w / 2, j * w / 2, mistura("4A4478", "35305A", (i + j) % 2)
            t.ret(x + 3, y + 3, x + w / 2 - 3, y + w / 2 - 3, c, 4), t.linha([(x + 9, y + w / 2 - 9), (x + 9, y + 9), (x + w / 2 - 9, y + 9)], 4, c * 1.3, .8)
            m = (x + w / 4, y + w / 4)
            if (i + j) % 2:
                t.poli([(m[0], m[1] - w * .17), (m[0] + w * .17, m[1]), (m[0], m[1] + w * .17), (m[0] - w * .17, m[1])], "D8A840"), t.poli([(m[0], m[1] - w * .14), (m[0] + w * .14, m[1]), (m[0], m[1] + w * .14), (m[0] - w * .14, m[1])], c), t.estrela(m[0], m[1], w * .07, "E8C060", 8, .4)
            else:
                t.disco(m[0], m[1], w * .13, "8A78C0"), t.disco(m[0], m[1], w * .11, c)
    t.tecido(0, 0, w, w, .10, .02, 64)


def _vitral(t, r):
    w, h = t.w, t.h
    t.p[:] = cor("1A1426")
    cs = ("3FC8D8", "F0B040", "E85A6A", "7A5AE0", "4FC87A", "F07A3A", "5A8AF0")
    n, a = 7, w / 7
    b = a * .62
    for j in range(-1, int(h / b) + 2):
        for i in range(n + 1):
            x, y = (i + (j % 2) / 2) * a, j * b
            c = cor(cs[(i + 2 * j) % 7] if (i * 3 + j) % 4 else "FFE9B0") * r.uniform(.72, 1.05)
            t.poli([(x, y - b + 4), (x + a / 2 - 3, y), (x, y + b - 4), (x - a / 2 + 3, y)], c), t.poli([(x - a * .1, y - b * .5), (x + a * .16, y - b * .1), (x - a * .02, y + b * .2)], (1, 1, 1), .28)
    for q, c in ((.33, "F0C050"), (.29, "1A1426"), (.27, "5AD0E8"), (.17, "1A1426"), (.15, "FFE9A0")):
        t.disco(w / 2, h * .32, w * q, c)
    for i in range(12):
        g = i * math.pi / 6
        t.disco(w / 2 + w * .22 * math.cos(g), h * .32 + w * .22 * math.sin(g), w * .038, cs[i % 7])
    t.estrela(w / 2, h * .32, w * .15, "F07A3A", 8, .42), t.disco(w / 2, h * .32, w * .05, "7A5AE0")
    for x0, x1, y0, y1 in ((0, w, 0, 14), (0, w, h - 14, h), (0, 14, 0, h), (w - 14, w, 0, h), (0, w, h * .62, h * .62 + 10)):
        t.ret(x0, y0, x1, y1, "2A2038")


def _pano(t, r):
    n = 4
    for i in range(n * 2):
        t.ret(i * t.w / n / 2, 0, (i + 1) * t.w / n / 2, t.h, "FFFFFF" if i % 2 else "FFF0D8")
        if i % 2 == 0:
            t.ret(i * t.w / n / 2, 0, (i + 1) * t.w / n / 2, t.h, (1, 1, 1), modo="tinge")
    t.tecido(0, 0, t.w, t.h, .08, .03, 64)


def _folhas(t, r):
    t.p[:] = cor("5E8A3A")
    for q, c0, c1 in ((420, "3E6A2C", "5E9A3A"), (420, "5E9A3A", "8CC24E"), (240, "8CC24E", "C6E678")):
        for i in range(q):
            x, y, L, g = r.uniform(0, t.w), r.uniform(0, t.h), r.uniform(12, 22), r.uniform(0, 6.3)
            c = mistura(c0, c1, r.uniform(0, 1))
            for a, b in _voltas(x, y, 30, t.w, t.h):
                d, e = (math.cos(g) * L, math.sin(g) * L), (-math.sin(g) * L * .4, math.cos(g) * L * .4)
                t.poli([(a - d[0], b - d[1]), (a + e[0], b + e[1]), (a + d[0], b + d[1]), (a - e[0], b - e[1])], c)


_PINTA = dict(calcada=_calcada, tabua=_tabua, grama=_grama, livros=_livros, arcano=_arcano, vitral=_vitral, folhas=_folhas)
_KIT = dict(tijolo="Floor_Brick", tijolinho="Floor_RedBrick", pedra="Floor_UnevenBrick", reboco="Wall_Plaster_Straight", telha="Roof_2x4_RoundTile")
_NOKIT = dict(tijolo="MI_Brick", tijolinho="MI_RedBrick", pedra="MI_UnevenBrick", reboco="MI_Plaster", telha="MI_RoundTiles")


def arte(tipo, tom="FFFFFF", passo=2.0, brilho=1.0, luz=0, liso=.85):
    """Material com textura pintada que se repete a cada `passo` metros. luz > 0: aceso (vitral)."""
    ch = (tipo, tom, passo, brilho, luz, liso)
    if ch in _arte:
        return _arte[ch]
    if tipo in _KIT:
        malha_de(_KIT[tipo])
        im = next(n.image for n in bpy.data.materials["kit_" + _NOKIT[tipo]].node_tree.nodes if n.type == 'TEX_IMAGE')
    elif tipo in _img:
        im = _img[tipo]
    else:
        t = Tela(512, 1024 if tipo == "vitral" else 512, "808080", 7)
        _PINTA[tipo](t, np.random.default_rng(11))
        im = _img[tipo] = bpy.data.images.new("arte_" + tipo, t.w, t.h)
        px = np.ones((t.h, t.w, 4), np.float32)
        px[..., :3] = np.clip(t.p[::-1], 0, 1)
        im.pixels.foreach_set(px.ravel())
        im.pack()
    nome = f"arte_{tipo}" + (f"_luz{luz}" if luz else "") + (f"_l{liso}" if liso != .85 else "")
    base = bpy.data.materials.get(nome)
    if base is None:
        base = bpy.data.materials.new(nome)
        base.use_nodes = True
        nt = base.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        p = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = liso, .2 if liso > .5 else .6
        nt.links.new(n.outputs[0], p.inputs["Base Color"])
        if luz:
            nt.links.new(n.outputs[0], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = luz
        _tingir(base)
    m = base.copy()                                                     # a copia so guarda cor e passo; o exportador troca pela base
    m.name = nome + "_v"
    m["base"], m["tom"], m["passo"], m["brilho"] = nome, tom, passo, brilho
    _arte[ch] = m
    return m


# ---- exportacao -------------------------------------------------------------------------------

def linear(h):
    c = cor(h)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def e_arte(m):
    return m is not None and ("base" in m or m.name.startswith("kit_"))


def preparar(me, o, mats, M):
    """Grava em `me` a cor (tom x sombra de contato) e, nas artes, a UV por projecao. Devolve o material comum de cada indice."""
    n = len(me.loops)
    li, mi, tot = np.empty(n, np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
    me.loops.foreach_get("vertex_index", li)
    me.polygons.foreach_get("material_index", mi)
    me.polygons.foreach_get("loop_total", tot)
    co, no = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.polygons) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    me.polygons.foreach_get("normal", no)
    co, mi_l, no = co.reshape(-1, 3)[li], np.repeat(mi, tot), np.repeat(no.reshape(-1, 3), tot, 0)
    base = me.color_attributes.get("tom")
    c = np.ones((n, 4), np.float32)
    if base:
        base.data.foreach_get("color", c.reshape(-1))
    tons = o.get("tons")
    from . import tinta
    for i, m in enumerate(mats):
        t, q = (tons[i] if tons else m.get("tom", "FFFFFF")), mi_l == i
        ch = tinta.chapado(m)
        c[q, :3] *= ch[:3] if ch and t == "FFFFFF" else linear(t) * o.get("brilho", 1.0) * m.get("brilho", 1.0)
    z = co[:, 2] if abs(M.col[2][2]) > .5 else co[:, 2] * 0
    h = z.max() - z.min()
    if h > .25:                                                         # sombra pintada: mais escuro junto ao chao
        c[:, :3] *= (.70 + .30 * np.clip((z - z.min()) / min(h, 1.6), 0, 1) ** .7)[:, None]
    for u in list(me.color_attributes):
        me.color_attributes.remove(u)
    me.color_attributes.new("cor", 'FLOAT_COLOR', 'CORNER').data.foreach_set("color", c.ravel())
    if "base" in mats[0] or any("base" in m for m in mats):
        uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        w = np.zeros((n, 2), np.float32)
        uv.data.foreach_get("uv", w.reshape(-1))
        e, p = np.array(M.to_scale(), np.float32), np.array(M.translation, np.float32)
        q, a = co * e + p, np.abs(no)
        eixo = a.argmax(1)
        u = np.where(eixo == 0, q[:, 1], q[:, 0])
        v = np.where(eixo == 2, q[:, 1], q[:, 2])
        for i, m in enumerate(mats):
            if "base" in m:
                s = mi_l == i
                if m.get("inteira"):                                    # a imagem cobre a peca toda
                    r = np.ptp(q[s], 0)
                    for eixo_, d in ((0, q[:, 0 if r[0] >= r[1] else 1]), (1, q[:, 2])):
                        w[s, eixo_] = (d[s] - d[s].min()) / max(1e-6, d[s].max() - d[s].min())
                else:
                    w[s] = np.stack([u, v], 1)[s] / m["passo"]
        uv.data.foreach_set("uv", w.ravel())
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(next(u for u in me.uv_layers if u.name != "UVMap"))
    return [tinta.material() if tinta.chapado(m) else bpy.data.materials[m["base"]] if "base" in m else m for m in mats]


def juntar(grupos, me, mats, M, bloco):
    """Guarda em grupos[(material, trecho)] as faces de cada material, ja no mundo. Unir por listas e bem mais rapido que bmesh e conserva as normais."""
    nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons)
    co, li, no, uv, c = np.empty(nv * 3, np.float32), np.empty(nl, np.int32), np.empty(nl * 3, np.float32), np.zeros(nl * 2, np.float32), np.empty(nl * 4, np.float32)
    mi, tot = np.empty(nf, np.int32), np.empty(nf, np.int32)
    me.vertices.foreach_get("co", co), me.loops.foreach_get("vertex_index", li), me.corner_normals.foreach_get("vector", no)
    me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("loop_total", tot), me.color_attributes["cor"].data.foreach_get("color", c)
    if me.uv_layers:
        me.uv_layers[0].data.foreach_get("uv", uv)
    A = np.array(M, np.float32)
    co = co.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
    no = no.reshape(-1, 3) @ np.linalg.inv(A[:3, :3])
    no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9
    uv, c, dono, meio = uv.reshape(-1, 2), c.reshape(-1, 4), np.repeat(np.minimum(mi, len(mats) - 1), tot), (co.min(0) + co.max(0)) / 2
    if np.linalg.det(A[:3, :3]) < 0:                                    # peca espelhada: inverte a ordem dos cantos
        ini = np.repeat(np.cumsum(tot) - tot, tot)
        idx = 2 * ini + np.repeat(tot, tot) - 1 - np.arange(nl)
        li, no, uv, c = li[idx], no[idx], uv[idx], c[idx]
    for i, m in enumerate(mats):
        q = dono == i
        if q.any():
            us, inv = np.unique(li[q], return_inverse=True)
            k = (m.name, math.floor(meio[0] / bloco), math.floor(meio[1] / bloco))
            grupos.setdefault(k, (m, []))[1].append((co[us], inv.astype(np.int32), tot[np.minimum(mi, len(mats) - 1) == i], no[q], uv[q], c[q]))


def unir(m, ps, n):
    me = bpy.data.meshes.new(f"rico_{n}")
    soma = np.cumsum([0] + [len(p[0]) for p in ps])
    co, li, tot = np.concatenate([p[0] for p in ps]), np.concatenate([p[1] + s for p, s in zip(ps, soma)]), np.concatenate([p[2] for p in ps])
    me.vertices.add(len(co)), me.loops.add(len(li)), me.polygons.add(len(tot))
    me.vertices.foreach_set("co", co.ravel()), me.loops.foreach_set("vertex_index", li.astype(np.int32)), me.polygons.foreach_set("loop_start", (np.cumsum(tot) - tot).astype(np.int32))
    me.materials.append(m)
    me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([p[4] for p in ps]).ravel())
    me.color_attributes.new("cor", 'FLOAT_COLOR', 'CORNER').data.foreach_set("color", np.concatenate([p[5] for p in ps]).ravel())
    me.shade_smooth()
    me.normals_split_custom_set(np.concatenate([p[3] for p in ps]))
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    return o
