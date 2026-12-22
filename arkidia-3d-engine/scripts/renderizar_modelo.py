"""Video de teste de um modelo importado: 5 s, 540x960, 24 FPS, usando uma animacao do proprio modelo.

blender -b /abs/modelo.blend --python-exit-code 1 -P renderizar_modelo.py -- --frames /abs/frames [--animacao NOME]
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import estudio  # noqa: E402
from arkidia.modelo import enquadrar, limites  # noqa: E402

FRAMES, FPS = 120, 24
ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True)
ap.add_argument("--animacao", default="")
ap.add_argument("--amostras", type=int, default=48)
ap.add_argument("--passo", type=int, default=1, help="so para previa local")
ap.add_argument("--escala", type=int, default=100)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
pasta = os.path.abspath(a.frames)
os.makedirs(pasta, exist_ok=True)
c = bpy.context.scene
objs = [o for o in c.objects if not o.hide_render or o.type == 'ARMATURE']
malhas = [o for o in objs if o.type == 'MESH']
if not malhas:
    raise RuntimeError("Modelo sem malha visivel")


def donos(ac):
    """[(objeto, slot)] que a acao anima."""
    out = []
    for o in objs:
        ad = o.animation_data
        if not ad:
            continue
        s = [t.action_slot for n in ad.nla_tracks for t in n.strips if t.action == ac]
        if s or ad.action == ac:
            out.append((o, s[0] if s else ad.action_slot))
    return out


acoes = {ac.name: ac for ac in bpy.data.actions if donos(ac)}
if a.animacao and a.animacao not in acoes:
    raise RuntimeError(f"Animacao inexistente. Disponiveis: {sorted(acoes)}")
nome = a.animacao or next((n for p in ("walk", "run", "attack", "idle") for n in acoes if p in n.lower()),
                          next(iter(acoes), ""))
if nome:
    ac = acoes[nome]
    alvos = donos(ac)
    for o in objs:
        for t in (o.animation_data.nla_tracks if o.animation_data else ()):
            t.mute = True
    for o, slot in alvos:
        o.animation_data.action = ac
        if slot:
            o.animation_data.action_slot = slot
    for camada in ac.layers:                       # repete a animacao ate completar 5 s
        for faixa in camada.strips:
            for bag in faixa.channelbags:
                for fc in bag.fcurves:
                    fc.modifiers.new('CYCLES')
print("[ARKIDIA] animacao:", nome or "nenhuma (so giro de camera)", "| disponiveis:", sorted(acoes))

# Enquadra pelo espaco ocupado durante todo o video.
amostra = []
for f in range(1, FRAMES + 1, 7):
    c.frame_set(f)
    amostra.append(limites(malhas))
l0 = Vector(min(p[0][i] for p in amostra) for i in range(3))
l1 = Vector(max(p[1][i] for p in amostra) for i in range(3))
enquadrar(objs, l0, l1)
cam = estudio.montar(a.amostras)
for f in range(1, FRAMES + 1):
    az = math.radians(-35 + 70 * (f - 1) / (FRAMES - 1))
    cam.location = (math.sin(az) * 7.2, -math.cos(az) * 7.2, 1.25)
    estudio.apontar(cam, (0, 0, .85))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
r = c.render
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps, r.fps_base = 540, 960, a.escala, FPS, 1
r.use_persistent_data = True
c.frame_start, c.frame_end, c.frame_step = 1, FRAMES, a.passo
r.filepath = os.path.join(pasta, "frame_")
bpy.ops.render.render(animation=True)
