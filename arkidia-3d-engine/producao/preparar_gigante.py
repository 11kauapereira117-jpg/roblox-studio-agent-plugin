"""Transforma o Owlbear (Spinnee, CC BY 4.0) no Bailao: esqueleto humanoide, olhos com palpebras, chifres, crista e sete cores.
blender -b --python-exit-code 1 -P producao/preparar_gigante.py -- SAIDA.blend"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=RAIZ + "/biblioteca/monstro/owlbear-b073d249/modelo.blend", load_ui=False, use_scripts=False)
rig0 = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
rig0.data.pose_position = 'REST'
bpy.context.view_layer.update()
partes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig0]
Z = [(o.matrix_world @ v.co).z for o in partes for v in o.data.vertices]
K, Z0, DY = 1.7 / (max(Z) - min(Z)), min(Z), -.60


def n(p):
    return Vector((p[0] * K, p[1] * K + DY, (p[2] - Z0) * K))


DE = [("Hip", "Hips"), ("Tail", "Hips"), ("_root", "Hips"), ("Spine1", "Spine"), ("Spine2", "Spine1"), ("Spine3", "Spine2"), ("Neck", "Neck"), ("Head", "Head"), ("Vision", "Head"), ("Eye", "Head"), ("Jaw", "Bico"), ("Tongue", "Bico")]
for l in ("Left", "Right"):
    DE += [(f"Shoulder_{l}", l + "Arm"), (f"Elbow_{l}", l + "ForeArm"), (f"Hand_{l}", l + "Hand"), (f"Leg_{l}", l + "UpLeg"), (f"Knee_{l}", l + "Leg"), (f"Ankle_{l}", l + "Leg"), (f"Foot_{l}", l + "Foot")]


def novo(nome):
    if "Finger" in nome or "Toe" in nome:
        return ("Left" if "Left" in nome else "Right") + ("Hand" if "Finger" in nome else "Foot")
    return next(b for a, b in DE if nome.startswith(a))


V, F, UV, W, MI = [], [], [], [], []
for o in partes:
    if o.name == "Object_7":                                              # olhos pequenos do original dao lugar aos novos
        continue
    base, me, uv = len(V), o.data, o.data.uv_layers.active.data
    for v in me.vertices:
        V.append(n(o.matrix_world @ v.co))
        w = {}
        for g in v.groups:
            q = novo(o.vertex_groups[g.group].name)
            w[q] = w.get(q, 0) + g.weight
        W.append(w)
    for p in me.polygons:
        F.append([base + i for i in p.vertices])
        UV.append([tuple(uv[i].uv) for i in p.loop_indices])
        MI.append(1 if o.name == "Object_9" else 0)

J = {b.name: n(rig0.matrix_world @ b.head_local) for b in rig0.data.bones}
j = lambda t: next(v for k, v in J.items() if k.startswith(t))
OLHO, RO = Vector((.108, -.655, 1.392)), .100
ossos = [("Hips", None, j("Hip")), ("Spine", "Hips", j("Spine1")), ("Spine1", "Spine", j("Spine2")), ("Spine2", "Spine1", j("Spine3")), ("Neck", "Spine2", j("Neck")), ("Head", "Neck", j("Head")), ("Bico", "Head", j("Jaw_1"))]
for s, l in ((1, "Left"), (-1, "Right")):
    ossos += [(l + "Arm", "Spine2", j("Shoulder_" + l)), (l + "ForeArm", l + "Arm", j("Elbow_" + l)), (l + "Hand", l + "ForeArm", j("Hand_" + l)),
              (l + "UpLeg", "Hips", j("Leg_" + l)), (l + "Leg", l + "UpLeg", j("Knee_" + l)), (l + "Foot", l + "Leg", j("Foot_" + l))]
    c = Vector((s * OLHO.x, OLHO.y, OLHO.z))
    ossos += [("Olho" + l[0], "Head", c), ("PalpC" + l[0], "Head", c), ("PalpB" + l[0], "Head", c), ("Sobr" + l[0], "Head", c + Vector((0, -.08, .10)))]


# ---- pecas novas: cada uma com o osso e o material dela
def peca(verts, faces, osso, m):
    b = len(V)
    V.extend(Vector(v) for v in verts)
    W.extend({osso: 1} for _ in verts)
    for f in faces:
        F.append([b + i for i in f]), UV.append([(0, 0)] * len(f)), MI.append(m)


def calota(c, r, ang, R, osso, m, aneis=6, lados=20):
    """Pedaco de esfera de abertura ang (graus) em volta do eixo -Y girado por R."""
    vs, fs = [c + R @ Vector((0, -r, 0))], []
    for i in range(1, aneis + 1):
        a = math.radians(ang) * i / aneis
        vs += [c + R @ Vector((r * math.sin(a) * math.cos(t), -r * math.cos(a), r * math.sin(a) * math.sin(t))) for t in (2 * math.pi * q / lados for q in range(lados))]
    q = lambda i, k: 1 + (i - 1) * lados + k % lados
    fs += [(0, q(1, k), q(1, k + 1)) for k in range(lados)] + [(q(i, k), q(i + 1, k), q(i + 1, k + 1), q(i, k + 1)) for i in range(1, aneis) for k in range(lados)]
    peca(vs, fs, osso, m)


def chifre(pts, raios, osso, m, lados=8):
    vs, fs = [], []
    for i, (p, r) in enumerate(zip(pts, raios)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((0, 1, .01))).normalized()
        b = d.cross(a)
        vs += [p + (a * math.cos(t) + b * math.sin(t)) * r for t in (2 * math.pi * k / lados for k in range(lados))]
    fs = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(len(pts) - 1) for k in range(lados)]
    peca(vs, fs + [tuple(range(lados))[::-1], tuple((len(pts) - 1) * lados + k for k in range(lados))], osso, m)


OLHO_M, IRIS, PUPILA, BRILHO, PELE, CHIFRE, ANEL, CRISTA = range(2, 10)
for s, l in ((1, "L"), (-1, "R")):
    c = Vector((s * OLHO.x, OLHO.y, OLHO.z))
    R = Matrix.Rotation(math.radians(s * 9), 3, 'Z')
    calota(c, RO, 180, R, "Olho" + l, OLHO_M, 10)
    calota(c, RO * 1.012, 38, R, "Olho" + l, IRIS, 4), calota(c, RO * 1.024, 20, R, "Olho" + l, PUPILA, 3)
    calota(c, RO * 1.034, 8, R @ Matrix.Rotation(math.radians(-15), 3, 'X') @ Matrix.Rotation(math.radians(-14), 3, 'Z'), "Olho" + l, BRILHO, 2, 10)
    cima = Matrix.Rotation(math.radians(-150), 3, 'X')                     # repouso: aberta, recolhida para tras
    calota(c, RO * 1.085, 88, cima, "PalpC" + l, PELE, 7), calota(c, RO * 1.070, 88, cima.inverted(), "PalpB" + l, PELE, 7)
    # sobrancelha: tres penas em leque
    for k in range(3):
        a = Vector((s * (.035 + .062 * k), -.712 + .018 * k, 1.492 + .010 * k))
        chifre([a, a + Vector((s * .055, -.012, .022 + .012 * k)), a + Vector((s * .125, .012, .050 + .030 * k))], [.024, .022, .002], "Sobr" + l, CRISTA, 6)
    # chifre longo em S, com aneis
    pts, rs = [], []
    for i in range(15):
        u = i / 14
        pts.append(Vector((s * (.150 + .30 * math.sin(u * 1.75) + .02 * u), -.44 + .10 * math.sin(u * 3.0), 1.50 + .10 * u + .42 * u ** 2.0)))
        rs.append(.066 * (1 - u) ** .75 + .003)
    chifre(pts, rs, "Head", CHIFRE, 10)
    for i in (2, 4, 6, 8):
        chifre([pts[i], pts[i].lerp(pts[i + 1], .45)], [rs[i] * 1.14, rs[i] * 1.10], "Head", ANEL, 10)
# crista: espinhos da testa ate a cauda, sobre a superficie das costas
from mathutils.bvhtree import BVHTree
arv = BVHTree.FromPolygons(V, [f for f, m in zip(F, MI) if m == 0])
for i in range(9):                                                      # para antes da cauda: mais abaixo o espinho atravessa o corpo
    u = i / 10
    a = math.radians(66 - 118 * u)
    centro = Vector((0, -.22 + .20 * min(1, u * 1.6), 1.36 - .45 * u))
    d = Vector((0, math.cos(a), math.sin(a)))
    h = arv.ray_cast(centro + d * 1.2, -d)[0] or centro + d * .3
    t = (.15 + .22 * math.sin(math.pi * min(1, .18 + u * .9)))
    osso = "Head" if u < .16 else "Neck" if u < .28 else "Spine2" if u < .55 else "Spine1" if u < .75 else "Spine" if u < .9 else "Hips"
    tr = Vector((0, d.z, -d.y)) * -1
    chifre([h - d * .05, h + d * t * .5 + tr * .02, h + d * t + tr * t * -.35], [.070 * (.6 + t), .046 * (.6 + t), .003], osso, CRISTA, 6)

me = bpy.data.meshes.new("GIGA_malha")
me.from_pydata(V, [], F)
ul = me.uv_layers.new(name="UVMap").data
for p, uv, m in zip(me.polygons, UV, MI):
    p.material_index, p.use_smooth = m, m not in (CRISTA,)
    for i, q in zip(p.loop_indices, uv):
        ul[i].uv = q
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index >= 2])
bm.to_mesh(me)
ob = bpy.data.objects.new("GIGA_malha", me)
arm = bpy.data.armatures.new("GIGA_rig")
rig = bpy.data.objects.new("GIGA_rig", arm)
for o in (ob, rig):
    bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for nome, pai, p in ossos:
    b = arm.edit_bones.new(nome)
    b.head, b.tail = p, p + Vector((0, -.05, 0) if nome[:4] in ("Olho", "Palp", "Sobr", "Bico") else (0, 0, .1))
    b.parent = arm.edit_bones[pai] if pai else None
bpy.ops.object.mode_set(mode='OBJECT')
for nome, *_ in ossos:
    ob.vertex_groups.new(name=nome)
for i, w in enumerate(W):
    t = sum(w.values()) or 1
    for q, x in w.items():
        ob.vertex_groups[q].add([i], x / t, 'REPLACE')
ob.parent = rig
ob.modifiers.new("Armature", 'ARMATURE').object = rig

# ---- cores: penas em degrade de tres tons; bico, garras e pernas ficam dourados
src = bpy.data.images["Image_0"]
A = np.empty(len(src.pixels), np.float32)
src.pixels.foreach_get(A)
A = A.reshape(src.size[1], src.size[0], 4)
rgb = A[..., :3]
mx, mn = rgb.max(-1), rgb.min(-1)
sat = (mx - mn) / np.maximum(mx, 1e-4)
lum = rgb @ np.array([.3, .59, .11], np.float32)
yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]] / A.shape[0]
ouro = np.clip((sat - .50) / .18, 0, 1) * (rgb[..., 0] > rgb[..., 2] * 1.7) * np.clip((rgb[..., 1] / np.maximum(rgb[..., 0], 1e-3) - .52) / .10, 0, 1)
hexa = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 1 for i in (0, 2, 4)], np.float32)
CORES = [("2A1560", "7A3FD0", "E3B4FF"), ("0E3560", "1E9CC8", "B8F4F0"), ("6A1830", "F0605A", "FFD0B0"), ("7A3A08", "F2AE2A", "FFF0B0"), ("641650", "EE5FA8", "FFD0E8"), ("15503A", "3FBF7A", "E0FFC0"), ("22306E", "5A78EE", "D8E4FF")]
x = np.clip((lum - .06) / .55, 0, 1) ** .72
for i, (a, b, c) in enumerate(CORES):
    a, b, c = map(hexa, (a, b, c))
    t = x[..., None]
    p = np.where(t < .5, a + (b - a) * t * 2, b + (c - b) * (t * 2 - 1))
    g = np.clip(rgb * np.array([1.5, 1.35, .9]) + .06, 0, 1)
    q = np.ones_like(A)
    q[..., :3], q[..., 3] = p * (1 - ouro[..., None]) + g * ouro[..., None], A[..., 3]
    im = bpy.data.images.new(f"GIGA_cor{i}", src.size[0], src.size[1], alpha=True)
    im.pixels.foreach_set(q.astype(np.float32).ravel())
    if i:
        im.scale(512, 512)
    im.pack()
    im.use_fake_user = True


def simples(nome, cor, rug=.7):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs
    p["Base Color"].default_value = (*[((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in map(float, hexa(cor))], 1)
    p["Roughness"].default_value = rug
    return m


def textura(nome, corta):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    t = m.node_tree
    p = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED')
    p.inputs["Roughness"].default_value = .85
    im = t.nodes.new('ShaderNodeTexImage')
    im.name, im.image = "cor", bpy.data.images["GIGA_cor0"]
    t.links.new(im.outputs["Color"], p.inputs["Base Color"])
    if corta:
        k = t.nodes.new('ShaderNodeMath')
        k.operation, k.inputs[1].default_value = 'GREATER_THAN', .5
        t.links.new(im.outputs["Alpha"], k.inputs[0]), t.links.new(k.outputs[0], p.inputs["Alpha"])
    else:
        nn, nm = t.nodes.new('ShaderNodeTexImage'), t.nodes.new('ShaderNodeNormalMap')
        nn.image = bpy.data.images["Image_2"]
        nn.image.colorspace_settings.name = 'Non-Color'
        t.links.new(nn.outputs["Color"], nm.inputs["Color"]), t.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m


for m in (textura("GIGA_pele", False), textura("GIGA_asa", True), simples("GIGA_olho", "FFF6D8", .25), simples("GIGA_iris", "FFA51E", .3), simples("GIGA_pupila", "160A1E", .15), simples("GIGA_brilho", "FFFFFF", .2),
          simples("GIGA_palpebra", "5A2CA8"), simples("GIGA_chifre", "FFF0CC", .55), simples("GIGA_anel", "D9A860", .6), simples("GIGA_crista", "FF6F61", .6)):
    me.materials.append(m)
for o in [q for q in bpy.data.objects if q not in (ob, rig)]:
    bpy.data.objects.remove(o)
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.data.libraries.write(out, {ob, rig, *[bpy.data.images[f"GIGA_cor{i}"] for i in range(len(CORES))]}, compress=True, fake_user=True)
print("GIGA", len(V), "vertices", len(F), "faces", round(os.path.getsize(out) / 1e6, 1), "MB")
