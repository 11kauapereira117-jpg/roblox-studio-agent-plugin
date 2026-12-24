"""Rocketbox (Microsoft, licenca MIT) -> biblioteca/gente: pessoa parada de bracos ao longo do corpo, esqueleto R15 e expressoes do rosto.

blender -b --python-exit-code 1 -P producao/preparar_gente.py -- PASTA_DO_AVATAR NOME [altura]"""
import glob
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pasta, nome, *resto = sys.argv[sys.argv.index("--") + 1:]
SAI = os.path.join(RAIZ, "biblioteca", "gente")
FORMAS = """AK_01_BrowDownLeft AK_02_BrowDownRight AK_03_BrowInnerUp AK_04_BrowOuterUpLeft AK_05_BrowOuterUpRight AK_07_CheekSquintLeft AK_08_CheekSquintRight AK_09_EyeBlinkLeft AK_10_EyeBlinkRight
AK_11_EyeLookDownLeft AK_12_EyeLookDownRight AK_13_EyeLookInLeft AK_14_EyeLookInRight AK_15_EyeLookOutLeft AK_16_EyeLookOutRight AK_17_EyeLookUpLeft AK_18_EyeLookUpRight AK_19_EyeSquintLeft AK_20_EyeSquintRight
AK_21_EyeWideLeft AK_22_EyeWideRight AK_25_JawOpen AK_30_MouthFrownLeft AK_31_MouthFrownRight AK_32_MouthFunnel AK_34_MouthLowerDownLeft AK_35_MouthLowerDownRight AK_38_MouthPucker AK_42_MouthShrugLower
AK_44_MouthSmileLeft AK_45_MouthSmileRight AK_46_MouthStretchLeft AK_47_MouthStretchRight AK_48_MouthUpperUpLeft AK_49_MouthUpperUpRight AK_50_NoseSneerLeft AK_51_NoseSneerRight""".split()

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(pasta + "/Export/*_facial.fbx")[0])
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
J = {b.name.replace("Bip01 ", ""): np.array(rig.matrix_world @ b.head_local) for b in rig.data.bones}
cima = J["Head"] - J["Pelvis"]
cima /= np.linalg.norm(cima)
esq = J["L Thigh"] - J["R Thigh"]
esq -= cima * esq.dot(cima)
esq /= np.linalg.norm(esq)
A = np.stack([esq, np.cross(cima, esq), cima])                               # esquerda = +X, frente = -Y, cima = +Z
me, n = ob.data, len(ob.data.vertices)
MW = np.array(ob.matrix_world)


def pontos(col):
    v = np.empty(n * 3)
    col.foreach_get("co", v)
    return (v.reshape(-1, 3) @ MW[:3, :3].T + MW[:3, 3]) @ A.T


blocos = me.shape_keys.key_blocks
V = pontos(blocos["Basis"].data)
D = {k.split("_", 2)[2]: pontos(blocos[k].data) - V for k in FORMAS}
J = {k: A @ v for k, v in J.items()}
esc = float(resto[0]) / np.ptp(V[:, 2]) if resto else 1.0
org = np.array([J["Pelvis"][0], J["Pelvis"][1], V[:, 2].min()])
V, J, D = (V - org) * esc, {k: (v - org) * esc for k, v in J.items()}, {k: v * esc for k, v in D.items()}

# pesos por osso original
W = {}
nomes = [g.name.replace("Bip01 ", "") for g in ob.vertex_groups]
for v in me.vertices:
    for g in v.groups:
        W.setdefault(nomes[g.group], np.zeros(n))[v.index] = g.weight
tot = sum(W.values())
W = {k: w / np.maximum(tot, 1e-9) for k, w in W.items()}


def gira(a, b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


# bracos para baixo e dedos um pouco dobrados: transformacao por osso, misturada pelos pesos
T = {k: (np.eye(3), np.zeros(3)) for k in W}


def mov(R, p, q=None):
    """Gira em torno de p e leva p para q."""
    return R, (p if q is None else q) - R @ p


for l, s in (("L", 1), ("R", -1)):
    om, co, ma = J[f"{l} UpperArm"], J[f"{l} Forearm"], J[f"{l} Hand"]
    R1 = gira(co - om, (s * .13, .02, -1))
    co2 = om + R1 @ (co - om)
    R2 = gira(ma - co, (s * .05, -.10, -1))
    ma2 = co2 + R2 @ (ma - co)
    T[f"{l} UpperArm"], T[f"{l} Forearm"], T[f"{l} Hand"] = mov(R1, om), mov(R2, co, co2), mov(R2, ma, ma2)
    for k in W:
        if k.startswith(f"{l} Finger"):
            d = k[len(f"{l} Finger"):]
            base = f"{l} Finger{d[0]}"
            R, p, q = R2, ma, ma2
            for i, seg in enumerate([base, base + "1", base + "2"][:len(d) if len(d) > 1 and d[1] == "1" else 3 if len(d) > 1 else 1]):
                q = q + R @ (J[seg] - p)
                p = J[seg]
                eixo = Matrix.Rotation(np.radians(-s * (0 if d[0] == "0" else (6 + 3 * int(d[0]), 16, 12)[i])), 3, 'Y')
                R = np.array(eixo) @ R
            T[k] = mov(R, p, q)
    J[f"{l} Forearm"], J[f"{l} Hand"] = co2, ma2
V2 = sum(W[k][:, None] * (V @ T[k][0].T + T[k][1]) for k in W)

DE = {"Pelvis": "LowerTorso", "Spine": "UpperTorso", "Spine1": "UpperTorso", "Spine2": "UpperTorso", "Neck": "Head"}
for l, L in (("L", "Left"), ("R", "Right")):
    DE |= {f"{l} Clavicle": "UpperTorso", f"{l} UpperArm": L + "UpperArm", f"{l} Forearm": L + "LowerArm", f"{l} Hand": L + "Hand", f"{l} Thigh": L + "UpperLeg", f"{l} Calf": L + "LowerLeg", f"{l} Foot": L + "Foot", f"{l} Toe0": L + "Foot"}
OSSOS = ["LowerTorso", "UpperTorso", "Head"] + [L + p for L in ("Left", "Right") for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]
P = np.zeros((n, len(OSSOS)), np.float32)
for k, w in W.items():
    P[:, OSSOS.index(DE.get(k) or (("Left" if k[0] == "L" else "Right") + "Hand" if " Finger" in k else "Head"))] += w
jun = {"LowerTorso": J["Pelvis"], "UpperTorso": J["Spine"], "Head": J["Neck"]}
for l, L in (("L", "Left"), ("R", "Right")):
    jun |= {L + a: J[f"{l} {b}"] for a, b in (("UpperArm", "UpperArm"), ("LowerArm", "Forearm"), ("Hand", "Hand"), ("UpperLeg", "Thigh"), ("LowerLeg", "Calf"), ("Foot", "Foot"))}

tot_, mi, li = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.loops), np.int32)
me.polygons.foreach_get("loop_total", tot_), me.polygons.foreach_get("material_index", mi), me.loops.foreach_get("vertex_index", li)
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers.active.data.foreach_get("uv", uv)
mats = [m.name.split("_", 1)[1].split(".")[0] for m in me.materials]
os.makedirs(SAI, exist_ok=True)
np.savez_compressed(f"{SAI}/{nome}.npz", v=V2.astype(np.float32), tot=tot_, mi=mi, li=li, uv=uv, pesos=P.astype(np.float16), ossos=OSSOS, juntas=np.array([jun[o] for o in OSSOS], np.float32), mats=mats,
                    formas=list(D), delta=np.stack(list(D.values())).astype(np.float16), olhos=np.array([J["L Eye"] if "L Eye" in J else J["LEye"], J["REye"]], np.float32))
for f in glob.glob(pasta + "/Textures/*.tga"):
    q = os.path.basename(f)[:-4].split("_", 1)[1]                             # body_color, head_normal, opacity_color...
    if q in ("body_color", "body_normal", "head_color", "head_normal", "opacity_color"):
        im = bpy.data.images.load(f)
        lado = 1024 if "opacity" in q or "normal" in q else 2048
        if im.size[0] > lado:
            im.scale(lado, round(lado * im.size[1] / im.size[0]))
        fs = bpy.context.scene.render.image_settings
        fs.file_format, fs.color_mode, fs.quality = ('PNG', 'RGBA', 90) if "opacity" in q else ('JPEG', 'RGB', 90)
        bpy.context.scene.view_settings.view_transform = 'Raw' if "normal" in q else 'Standard'
        im.file_format = fs.file_format
        im.save(filepath=f"{SAI}/{nome}_{q}." + ("png" if "opacity" in q else "jpg"), quality=90)
print("[ARKIDIA] pessoa", nome, "vertices", n, "altura", round(float(np.ptp(V2[:, 2])), 3), "ombro", jun["LeftUpperArm"].round(3), "olhos", J["LEye"].round(3), "mats", mats)
