"""Cena de teste de 10 s: o personagem caminha, desconfia, se assusta e corre do monstro."""
import math
import random

import bpy
from mathutils import Vector

from . import estudio, personalizar, recursos
from .estilos import ESTILOS
from .malha import catmull, lerp, smooth
from .movimento import Humanoide, Trajeto, rx, ry, rz

CORPO, MONSTRO, ARVORES = ("7ab606770b6547e898a0102250ec6d3d", "d21dc0fbad3146db97fc490a74e29188",
                           "40510061c9814223b204f03941e4c589")
FRAMES, FPS = 240, 24
NEVOA, ALCANCE = "1B2838", 11.0
X_MONSTRO, ATRAS, ALTURA_MONSTRO = 1.3, 7.2, 2.6


def tr(t, *k):
    return catmull(k, t)[0]


def nevoa(mat):
    """Neblina por distancia no proprio material: nao gera ruido como a volumetrica."""
    nt = mat.node_tree
    saida = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    if not saida.inputs[0].links:
        return
    orig = saida.inputs[0].links[0].from_socket
    cam = nt.nodes.new("ShaderNodeCameraData")
    ex = nt.nodes.new("ShaderNodeMath")
    ex.operation, ex.inputs[1].default_value = 'DIVIDE', ALCANCE
    q = nt.nodes.new("ShaderNodeMath")
    q.operation = 'MULTIPLY'
    neg = nt.nodes.new("ShaderNodeMath")
    neg.operation, neg.inputs[1].default_value = 'MULTIPLY', -1
    e = nt.nodes.new("ShaderNodeMath")
    e.operation = 'EXPONENT'
    em, mix = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
    em.inputs[0].default_value = estudio.cor(NEVOA)
    nt.links.new(cam.outputs["View Distance"], ex.inputs[0])
    nt.links.new(ex.outputs[0], q.inputs[0])
    nt.links.new(ex.outputs[0], q.inputs[1])
    nt.links.new(q.outputs[0], neg.inputs[0])
    nt.links.new(neg.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(orig, mix.inputs[2])
    nt.links.new(mix.outputs[0], saida.inputs[0])


# ---- Trajetos ------------------------------------------------------------------------

def trajeto_heroi():
    tj = Trajeto([(0, .031), (80, .031), (98, 0), (144, 0), (156, .098), (240, .098)], -12, 262)
    lado = "R"
    for k in range(-1, 7):                          # caminhada: um passo a cada 13 frames
        tj.pisar(lado, 13 * k, 13 * k + 16.5)
        lado = "L" if lado == "R" else "R"
    fim = tj(98)
    tj.pisar(lado, 90, 129, fim + .035, 10, 0)
    lado = "L" if lado == "R" else "R"
    tj.pisar(lado, 101, 129, fim - .035, 4, 0)
    tj.pisar("L", 135, 146, fim + .03, 0, 40)       # salto do susto
    tj.pisar("R", 135.5, 150.5, fim - .05, 0, 45)
    t, lado = 151.5, "L"
    while t < 262:                                  # corrida
        tj.pisar(lado, t, t + 6, ini=8, fim=48)
        t, lado = t + 7.5, "R" if lado == "L" else "L"
    return tj


def trajeto_monstro():
    tj = Trajeto([(0, .042), (124, .042), (134, 0), (146, 0), (160, .130), (240, .130)], -30, 270)
    t, lado = -28, "R"
    while t < 118:
        tj.pisar(lado, t, t + 22, ini=6, fim=30)
        t, lado = t + 17, "L" if lado == "R" else "R"
    tj.pisar(lado, 125, 149 if lado == "R" else 157, tj(134) + .22, 4, 34)
    lado = "L" if lado == "R" else "R"
    ps = tj.apoios[lado][-1]
    tj.apoios[lado][-1] = (ps[0], 157 if lado == "L" else 149, *ps[2:])
    t = 157 if lado == "L" else 157
    lado = "R"
    while t < 270:
        tj.pisar(lado, t, t + 7.5, ini=8, fim=40)
        t, lado = t + 9, "R" if lado == "L" else "L"
    return tj


# ---- Atuacao -------------------------------------------------------------------------

def ciclo(tj, t):
    """(-1..1): +1 quando o pe esquerdo esta a frente e o direito atras."""
    def s(l):
        ps = tj.apoios[l]
        for i, p in enumerate(ps):
            if p[0] <= t <= p[1]:
                return p[2]
            if i + 1 < len(ps) and p[1] < t < ps[i + 1][0]:
                return lerp(p[2], ps[i + 1][2], smooth(p[1], ps[i + 1][0], t))
        return 0
    return s("L") - s("R")


def heroi(h, tj, f):
    anda = 1 - smooth(82, 98, f)
    corre = smooth(145, 157, f)
    c = max(-1, min(1, ciclo(tj, f) / lerp(.42, .72, corre)))
    ant = ciclo(tj, f - 2) / lerp(.42, .72, corre)
    atraso = max(-1, min(1, ant))
    olha = tr(f, (98, 0), (103, .10), (113, 1), (126, 1), (133, .55), (146, .15), (154, 0))
    olha2 = tr(f, (188, 0), (195, 1), (203, 1), (211, 0))
    susto = tr(f, (126, 0), (130, -.35), (134, 1.1), (139, .95), (146, .6), (156, 0))
    pulo = max(0, math.sin(math.pi * (f - 129) / 6)) if 129 < f < 135 else 0
    treme = math.sin(f * 2.3) * smooth(134, 137, f) * (1 - smooth(146, 154, f))
    resp = math.sin(f * .16) * (1 - anda) * (1 - corre)
    voo = abs(math.sin(math.pi * (f - 154.5) / 7.5)) if corre else 0
    z = -.020 * anda - .018 * abs(c) * anda - .012 + .004 * resp
    z += -.05 * tr(f, (126, 0), (129, 1), (131, 0), (135, .6), (142, .35), (150, .5), (160, 0)) + .09 * pulo
    z += corre * (-.035 + .055 * (1 - voo))
    y = -tj(f) + .03 * susto
    guin = -7 * c * anda - 9 * c * corre
    inc = 2 * anda + 13 * corre - 6 * susto + 2 * smooth(98, 106, f) * (1 - smooth(126, 132, f))
    giro = rz(guin + 12 * olha + 5 * olha2) @ ry(2.5 * atraso * (anda + corre)) @ rx(inc * .35)
    tronco = rz(-guin * 1.8 + 16 * olha + 12 * olha2) @ ry(-3 * atraso * (anda + corre)) @ rx(inc * .65 + 1.0 * resp)
    cab = rz(guin * .6 + 20 * olha + 20 * olha2 + 2 * treme) @ rx(-inc * .55 - 4 * susto + 3 * abs(c) * corre) \
        @ ry(4 * smooth(98, 104, f) * (1 - olha))
    bracos = {}
    for l, k in (("L", 1), ("R", -1)):
        bal = k * lerp(ant, c, .5)                  # braco oposto a perna do mesmo lado
        bal = max(-1, min(1, bal))
        r = rx(26 * bal * anda + (44 * bal - 4) * corre - 34 * max(0, susto) * (1 - corre)) \
            @ ry(-k * (3 + 2 * resp + 26 * max(0, susto) * (1 - corre) + 5 * corre))
        cot = 12 + 10 * anda * max(0, -bal) + (72 + 12 * -bal) * corre + 74 * max(0, susto) * (1 - corre) + 3 * treme
        bracos[l] = (r, rx(-cot), rx(-6 * corre - 8 * max(0, susto)))
    pes = {l: tj.pe(h, l, f, lerp(.05, .13, corre), 48 * corre) for l in "LR"}
    h.aplicar(f, (0, y, z), giro, tronco, cab, bracos, pes)
    # rosto
    piscar = max(max(0, 1 - abs(f - b) / 2.2) for b in (24, 66, 100, 122, 172, 226))
    medo = smooth(127, 132, f)
    vals = {"piscar_L": piscar, "piscar_R": piscar, "olhos_arregalar": medo, "sobr_levantar": medo * (1 - .5 * corre),
            "sobr_triste": .5 * corre, "sobr_bravo": .35 * smooth(98, 104, f) * (1 - medo),
            "boca_sorriso": .7 * (1 - smooth(92, 100, f)), "boca_surpresa": medo * (.8 + .2 * math.sin(f * .7)),
            "boca_triste": .6 * smooth(98, 104, f) * (1 - medo)}
    for p, v in vals.items():
        h.rig[p] = float(max(0, min(1, v)))
        h.rig.keyframe_insert(f'["{p}"]', frame=f)


def monstro(h, tj, f):
    corre = smooth(146, 160, f)
    para = smooth(124, 134, f) * (1 - corre)
    passo = lerp(.72, 1.15, corre)
    c = max(-1, min(1, ciclo(tj, f) / passo))
    grito = tr(f, (130, 0), (138, 1), (146, .9), (156, 0))
    alcance = tr(f, (146, 0), (160, 1), (240, 1))
    tique = math.sin(f * .9) * math.sin(f * .23) * (1 - .5 * corre)
    guin = -10 * c * (1 - para)
    inc = 16 - 22 * grito + 12 * corre
    giro = rz(guin) @ ry(4 * c * (1 - para)) @ rx(inc * .3)
    tronco = rz(-guin * 1.7) @ ry(-6 * c * (1 - para) + 4 * tique) @ rx(inc * .8)
    cab = ry(16 * tique + 10 * (1 - corre)) @ rz(-7 * (1 - corre) + 6 * tique) @ rx(-inc * .7 - 16 * grito)
    bracos = {}
    for l, k in (("L", 1), ("R", -1)):
        b = k * c * (1 - para)
        ergue = 72 * alcance + 14 * grito
        r = rx(20 * b * (1 - alcance) - ergue + 12 * b * alcance) @ ry(-k * (6 + 34 * grito + 4 * alcance))
        bracos[l] = (r, rx(-24 - 26 * grito + 14 * alcance - 10 * abs(b)), rx(-14 + 30 * alcance + 8 * tique))
    pes = {l: tj.pe(h, l, f, lerp(.07, .16, corre), 30 * corre) for l in "LR"}
    z = -.06 - .03 * abs(c) - .05 * corre - .03 * para
    h.aplicar(f, (0, -tj(f), z), giro, tronco, cab, bracos, pes)


# ---- Montagem ------------------------------------------------------------------------

def cenario(col, y0, y1):
    objs, ficha = recursos.importar(ARVORES)
    arv = [o for o in recursos.soltar(objs, col) if "m_" not in o.name.lower()]
    for o in list(col.objects):
        if o not in arv:
            bpy.data.objects.remove(o)
    modelos = []
    for o in arv:
        me = o.data
        me.transform(o.matrix_world)
        p = [v.co for v in me.vertices]
        z = min(v.z for v in p)
        pe = [v for v in p if v.z < z + 1.2]
        base = Vector((sum(v.x for v in pe) / len(pe), sum(v.y for v in pe) / len(pe), z + .35))
        for v in me.vertices:
            v.co = (v.co - base) * .33
        modelos.append(me)
        bpy.data.objects.remove(o)
    rnd = random.Random(7)
    y = y0
    while y < y1:
        for lado in (-1, 1):
            for faixa in ((2.1, 3.0), (3.6, 5.2), (5.8, 8.0)):
                o = bpy.data.objects.new("Arvore", rnd.choice(modelos))
                o.location = (lado * rnd.uniform(*faixa), y + rnd.uniform(-.8, .8), 0)
                o.rotation_euler.z = rnd.uniform(0, 6.28)
                o.scale = (rnd.uniform(.8, 1.25),) * 3
                col.objects.link(o)
        y += 1.9
    me = bpy.data.meshes.new("Chao")
    me.from_pydata([(-40, -60, 0), (40, -60, 0), (40, 60, 0), (-40, 60, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("Chao")
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = .95, .1
    tc, no, rp, bu = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB",
                                                "ShaderNodeBump"))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.5, 6
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .35, estudio.cor("2E2A26"), .68, estudio.cor("6A5E4C")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = .5, .04
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    nt.links.new(no.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], p.inputs["Base Color"])
    nt.links.new(no.outputs[0], bu.inputs["Height"])
    nt.links.new(bu.outputs["Normal"], p.inputs["Normal"])
    me.materials.append(m)
    col.objects.link(bpy.data.objects.new("Chao", me))
    return ficha


def luzes(col, cam):
    def luz(nome, tipo, en, h, loc, alvo, pai=None, **k):
        d = bpy.data.lights.new(nome, tipo)
        d.energy, d.color = en, estudio.cor(h)[:3]
        for a, v in k.items():
            setattr(d, a, v)
        o = bpy.data.objects.new(nome, d)
        col.objects.link(o)
        o.location = loc
        estudio.apontar(o, alvo)
        o.parent = pai
    luz("Lua", 'SUN', 2.6, "A9C4FF", (3, 6, 7), (0, 0, 0), angle=.03)
    luz("Lua_frente", 'SUN', .9, "B9CCFF", (-4, -5, 6), (0, 0, 0), angle=.3)
    luz("Lanterna", 'AREA', 70, "FFD9A8", (-1.1, 1.3, 0), (0, -.3, -4.6), pai=cam, shape='DISK', size=.9)
    w = bpy.data.worlds.new("Noite")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    lp, mix = w.node_tree.nodes.new("ShaderNodeLightPath"), w.node_tree.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value, mix.inputs[7].default_value = estudio.cor("52688C"), estudio.cor(NEVOA)
    w.node_tree.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    w.node_tree.links.new(mix.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.0


def montar(amostras):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.context.scene
    col = bpy.data.collections.new("CENARIO")
    c.collection.children.link(col)
    fichas = []
    objs, fc = recursos.importar(CORPO)
    fichas.append(fc)
    cp, rig = personalizar.personalizar([o for o in objs if o.type == 'MESH'], ESTILOS["leo"])
    for o in objs:
        bpy.data.objects.remove(o)
    hh = Humanoide(rig, [o for o in cp.objects if o.name.endswith("_Corpo")])
    cm = bpy.data.collections.new("MONSTRO")
    c.collection.children.link(cm)
    objs, fc = recursos.importar(MONSTRO)
    fichas.append(fc)
    objs = recursos.soltar(objs, cm)
    for a in list(bpy.data.actions):
        a.use_fake_user = True                      # a animacao original continua no arquivo
    recursos.normalizar(objs, ALTURA_MONSTRO)
    rm = next(o for o in objs if o.type == 'ARMATURE')
    hm = Humanoide(rm, [o for o in objs if o.type == 'MESH'])
    rm.hide_render = True
    for cc, tag in ((cp, "personagem"), (cm, "monstro")):
        cc.asset_mark()
        cc["credito"] = fichas[0 if tag == "personagem" else 1]["link"]
    th, tm = trajeto_heroi(), trajeto_monstro()
    for f in range(1, FRAMES + 1):
        heroi(hh, th, f)
        monstro(hm, tm, f)
    # O monstro corre deslocado para o lado: os dois ficam visiveis.
    lateral = bpy.data.objects.new("MONSTRO_Posicao", None)
    cm.objects.link(lateral)
    lateral.location = (X_MONSTRO, ATRAS, 0)
    for o in objs:
        if o.parent is None:
            o.parent = lateral
    fichas.append(cenario(col, -th(240) - 9, ATRAS + 16))

    d = bpy.data.cameras.new("Camera")
    d.sensor_fit, d.sensor_height, d.lens = 'VERTICAL', 24, 36
    cam = bpy.data.objects.new("Camera", d)
    col.objects.link(cam)
    c.camera = cam
    luzes(col, cam)
    for f in range(1, FRAMES + 1):
        media = sum(-th(f + k) for k in range(-6, 7)) / 13
        dist = tr(f, (1, 4.6), (92, 4.3), (112, 3.6), (134, 3.5), (152, 4.9), (200, 5.2), (240, 4.8))
        x = tr(f, (1, -.35), (92, -.25), (112, -.45), (140, -.45), (160, -.5), (240, -.45))
        tremor = smooth(148, 158, f)
        cam.location = (x + .015 * tremor * math.sin(f * .83), media - dist,
                        tr(f, (1, 1.25), (112, 1.2), (150, 1.0), (240, .85)) + .018 * tremor * math.sin(f * .84 * 2))
        estudio.apontar(cam, (tr(f, (1, 0), (98, .05), (112, .26), (150, .38), (240, .42)), media, tr(f, (1, 1.0), (150, 1.08), (240, 1.12))))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    for m in bpy.data.materials:
        if m.users and m.use_nodes:
            nevoa(m)
    r = c.render
    r.engine, c.cycles.device, c.cycles.samples = 'CYCLES', 'CPU', amostras
    c.cycles.use_adaptive_sampling, c.cycles.adaptive_threshold = True, .02
    c.cycles.use_denoising, c.cycles.use_animated_seed = False, True
    c.cycles.max_bounces, c.cycles.diffuse_bounces, c.cycles.glossy_bounces = 6, 1, 1
    c.cycles.transparent_max_bounces, c.cycles.sample_clamp_indirect = 8, 2
    r.use_persistent_data = True
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGB'
    r.resolution_x, r.resolution_y, r.fps, r.fps_base = 540, 960, FPS, 1
    c.frame_start, c.frame_end = 1, FRAMES
    c.view_settings.view_transform, c.view_settings.look = 'Standard', 'None'
    c.view_settings.exposure = .75
    return dict(heroi=hh, monstro=hm, th=th, tm=tm, corpo=cp, monstro_col=cm, fichas=fichas)
