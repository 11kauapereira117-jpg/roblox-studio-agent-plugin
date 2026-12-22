"""Carrega modelos da biblioteca de originais e confere a licenca antes de combinar."""
import json
import os

import bpy
from mathutils import Matrix, Vector

from .movimento import endireitar

RAIZ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "originais")
COMBINAVEIS = {"by", "cc0"}               # ambas permitem adaptar, combinar e usar comercialmente


def importar(uid):
    """(objetos, ficha)"""
    pasta = os.path.join(RAIZ, uid)
    with open(os.path.join(pasta, "ficha.json"), encoding="utf-8") as f:
        ficha = json.load(f)
    if ficha["licenca_slug"] not in COMBINAVEIS:
        raise RuntimeError(f"Licenca nao permite combinar: {ficha['nome']}")
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(pasta, "modelo.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    formas = {pb.custom_shape for o in novos if o.type == 'ARMATURE' for pb in o.pose.bones if pb.custom_shape}
    for o in formas:
        novos.remove(o)
        for r in novos:
            if r.type == 'ARMATURE':
                for pb in r.pose.bones:
                    pb.custom_shape = None
        bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    return novos, ficha


def soltar(objs, col):
    """Tira malhas e esqueletos da hierarquia do glTF (mantendo a posicao) e apaga os vazios."""
    fica = [o for o in objs if o.type in ('MESH', 'ARMATURE')]
    mats = {o: o.matrix_world.copy() for o in fica}
    for o in fica:
        o.parent = None
        o.matrix_world = mats[o]
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    for o in objs:
        if o not in fica:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    return fica


def normalizar(objs, altura):
    """Em repouso: pes no chao, centralizado e com a altura pedida (m)."""
    for o in objs:
        if o.type == 'ARMATURE':
            o.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    rig = next((o for o in objs if o.type == 'ARMATURE'), None)
    if rig:
        R = endireitar(rig).to_4x4()
        for o in objs:
            o.matrix_world = R @ o.matrix_world
        bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs if o.type == 'MESH' for v in o.data.vertices]
    a, b = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max))
    k = altura / (b.z - a.z)
    T = Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)))
    for o in objs:
        o.matrix_world = T @ o.matrix_world
        if o.type == 'ARMATURE':
            o.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
