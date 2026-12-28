"""Fundo de capa: nuvem gigante com rosto bravo, raios e mar. blender -b -P fundo_tempestade.py -- SAIDA.png [largura] [amostras] [camada: tudo|ceu|mar]"""
import bpy, math, random, sys, bmesh
from mathutils import Vector, noise
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; W = int(a[1]) if len(a) > 1 else 1920; N = int(a[2]) if len(a) > 2 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(7)
HZ = .63; F = 35 / 36                                                        # altura do horizonte na folha; lente
def px(u, v, y): return Vector(((u - .5) / F * y, y, 1.4 + (HZ - v) * 9 / 16 / F * y))      # ponto da folha (0..1) a uma distancia
def mat(n, cor, rug=.9, emi=0, metal=0, sss=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
    if emi:                                                                  # cor viva para a camera, forte so para iluminar em volta
        b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*cor, 1); t = m.node_tree; lp = t.nodes.new("ShaderNodeLightPath"); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = emi; mr.inputs[4].default_value = 1.0; t.links.new(lp.outputs["Is Camera Ray"], mr.inputs[0]); t.links.new(mr.outputs[0], b.inputs["Emission Strength"])
    return m
def nuvem(n, bolas, voxel, rel, cor, liso=0):
    mb = bmesh.new()
    for c, r in bolas:
        q = bmesh.ops.create_icosphere(mb, subdivisions=3, radius=r)["verts"]; bmesh.ops.translate(mb, verts=q, vec=c)
    me = bpy.data.meshes.new(n); mb.to_mesh(me); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m2; NN = [v.normal.copy() for v in m2.vertices]
    for v, nn in zip(m2.vertices, NN):                                       # couve-flor: gomos em tres tamanhos
        d = sum((.62 - noise.voronoi(v.co / (rel * e))[0][0]) * rel * e * .62 for e in (1, .45, .2)); v.co += nn * d
    for p in m2.polygons: p.use_smooth = True
    s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = 2; o.data.materials.clear(); o.data.materials.append(cor); return o
def fita(n, uv, y, m, fundo=.25):
    P = [px(u, v, y) for u, v in uv]; mb = bmesh.new(); f = mb.faces.new([mb.verts.new(p) for p in P]); me = bpy.data.meshes.new(n); mb.to_mesh(me); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); o.data.materials.append(m); k = o.modifiers.new("k", "SOLIDIFY"); k.thickness = fundo; k.offset = 0; return o
R = random.uniform; Y = 34.0
NV = mat("nuvem", (.075, .115, .27)); ES = mat("escura", (.045, .07, .19))
B = []
for i in range(46):                                                          # corpo atras de tudo, de ponta a ponta
    u = i / 45; B.append((px(-.12 + 1.24 * u, .10 + R(-.10, .13), Y + 9 + R(-1, 2)), R(2.4, 4.0)))
nuvem("fundo", B, .34, 1.9, ES)
B = []                                                                       # cabeca no meio
for i in range(70):
    t = R(0, 6.283); q = math.sqrt(R(0, 1)); B.append((px(.495 + .27 * q * math.cos(t), .37 + .27 * q * math.sin(t), Y + 3.4 + 1.8 * q), R(1.5, 2.6)))
for i in range(26): t = i / 26 * 6.283; B.append((px(.495 + .31 * math.cos(t), .35 + .27 * math.sin(t), Y + 4.0 + R(-.6, .6)), R(1.5, 2.5)))
nuvem("cabeca", B, .24, 1.5, NV)
OL = mat("olho", (1.0, .60, .01), .5, 9); NC = mat("nucleo", (1, .84, .10), .5, 9); PT = mat("buraco", (.002, .003, .012), 1); PT.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
for s in (-1, 1):
    X = lambda d: .495 + s * d
    fita("cova", [(X(.075), .435), (X(.060), .375), (X(.120), .325), (X(.220), .262), (X(.232), .33), (X(.205), .415), (X(.140), .458)], Y - .1, PT)
    fita("olho", [(X(.090), .420), (X(.082), .383), (X(.135), .345), (X(.205), .298), (X(.210), .345), (X(.185), .398), (X(.138), .430)], Y - .5, OL)
    fita("nucleo", [(X(.118), .405), (X(.122), .376), (X(.150), .358), (X(.176), .345), (X(.174), .376), (X(.150), .402)], Y - .8, NC)
    B = []
    for i in range(13): k = i / 12; B.append((px(X(.045 + .205 * k), .345 - .125 * k + R(-.008, .008), Y - 1.2 + R(-.2, .2)), .95 + .45 * math.sin(k * 3.14) + R(-.1, .15)))     # sobrancelha brava
    nuvem("sobr%d" % s, B, .16, .8, ES)
    B = [(px(X(.17 + .11 * math.cos(q * .5)), .50 + .035 * math.sin(q * 1.9), Y - .3), R(.8, 1.2)) for q in range(7)]; nuvem("boch%d" % s, B, .17, .9, NV)
# boca virada para baixo: as pontas aparecem dos dois lados do Teo
n = 24; A_ = [(2 * i / n - 1) for i in range(n + 1)]; g = lambda k: 1 - abs(k) ** 6
fita("boca", [(.495 + .205 * k, .425 + .150 * k * k - .014 * g(k)) for k in A_] + [(.495 + .205 * k, .470 + .118 * k * k + .014 * g(k)) for k in reversed(A_)], Y - 3.4, PT)
def raio(uv, y, larg, prof=2):
    P = [Vector(p) for p in uv]
    for e in (.022, .012, .006):
        Q = [P[0]]
        for p, q in zip(P, P[1:]): d = q - p; Q += [(p + q) / 2 + Vector((-d.y, d.x)).normalized() * R(-e, e), q]
        P = Q
    c = bpy.data.curves.new("raio", "CURVE"); c.dimensions = "3D"; c.bevel_depth = larg; sp = c.splines.new("POLY"); sp.points.add(len(P) - 1)
    for i, p in enumerate(P): sp.points[i].co = (*px(p.x, p.y, y), 1); sp.points[i].radius = 1.15 - .75 * i / len(P)
    o = bpy.data.objects.new("raio", c); S.collection.objects.link(o); c.materials.append(RA)
    if prof:
        for k in (.3, .5, .72):
            i = int(len(P) * k); s = random.choice((-1, 1)); q = P[i]; l = R(.05, .10) * (.6 if prof == 1 else 1); raio([q, q + Vector((s * l * .7, l * .8)), q + Vector((s * l * 1.0, l * 1.9))], y, larg * .42, prof - 1)
RA = mat("raio", (1.0, .80, .12), .5, 26)
for uv, y, l in ((((.235, .22), (.205, .33), (.228, .42), (.212, .62)), 26, .042), (((.775, .24), (.800, .33), (.772, .44), (.79, .62)), 26, .042), (((.075, -.02), (.045, .16), (.080, .30), (.060, .60)), 30, .055), (((.945, -.02), (.975, .15), (.930, .30), (.955, .60)), 30, .055)): raio(uv, y, l)
# mar
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); O = bpy.context.object; k = O.modifiers.new("o", "OCEAN"); k.geometry_mode = "GENERATE"; k.repeat_x = 3; k.repeat_y = 3; k.spatial_size = 26; k.viewport_resolution = k.resolution = 18; k.wave_scale = .50; k.choppiness = 1.5; k.wind_velocity = 9; k.wave_scale_min = .02; k.random_seed = 4; k.time = 2.2; k.use_foam = True; k.foam_layer_name = "espuma"; k.foam_coverage = .16; O.location = (-39, 1.2, 0)
m = mat("agua", (.004, .085, .16), .07); t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = .9
at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "espuma"; rp = t.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .25; rp.color_ramp.elements[1].position = .8; mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.004, .10, .19, 1); mx.inputs[7].default_value = (.62, .84, .95, 1); t.links.new(at.outputs["Fac"], rp.inputs[0]); t.links.new(rp.outputs[0], mx.inputs[0]); t.links.new(mx.outputs[2], b.inputs["Base Color"])
ge = t.nodes.new("ShaderNodeNewGeometry"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.1; mr.inputs[2].default_value = .55; mr.inputs[3].default_value = .0; mr.inputs[4].default_value = .55; t.links.new(ge.outputs["Position"], sx.inputs[0]); t.links.new(sx.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (.0, .42, .50, 1)      # crista verde-agua acesa
O.data.materials.append(m)
for p in O.data.polygons: p.use_smooth = True
def luz(tp, loc, alvo, cor, w, tam=8):
    l = bpy.data.lights.new("l", tp); l.energy = w; l.color = cor
    if tp == "AREA": l.size = tam
    o = bpy.data.objects.new("l", l); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
C = px(.5, .33, Y)
luz("AREA", (-26, 12, 34), C, (.42, .72, 1.0), 17000, 9); luz("AREA", (28, 14, 26), C, (1.0, .66, .16), 9000, 9); luz("AREA", (0, 16, 1.5), px(.5, .5, Y), (.10, .85, .95), 4200, 10); luz("AREA", (0, 60, 36), C, (.55, .75, 1), 42000, 18); luz("AREA", (0, -3, 9), (0, 9, 0), (.35, .75, 1), 500, 8)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.020, .032, .11, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45
c = bpy.data.cameras.new("c"); c.lens = 35; c.sensor_width = 36; c.shift_y = (HZ - .5) * 9 / 16; o = bpy.data.objects.new("c", c); S.collection.objects.link(o); o.location = (0, 0, 1.4); o.rotation_euler = (math.pi / 2, 0, 0); S.camera = o; c.clip_end = 400
S.render.engine = "CYCLES"; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.sample_clamp_indirect = 4; S.render.resolution_x = W; S.render.resolution_y = W * 9 // 16; S.view_settings.view_transform = "Standard"; S.view_settings.exposure = .60; S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
