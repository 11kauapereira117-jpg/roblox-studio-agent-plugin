"""Exporta um trecho aprovado do motor Blender para o Godot, sem alterar o motor.

blender -b -P exportar.py -- --trecho corredor --saida /abs/cena [--inicio 1 --fim 120]
Gera cena.glb (cenario, esqueletos e animacao), rosto.glb (um rosto por quadro), shaders/ e cena.json (camera, luzes, nevoa)."""
import argparse
import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import materiais  # noqa: E402
import ruido  # noqa: E402
from arkidia import cena_aprovacao, perfis  # noqa: E402

EIXO = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))      # Z para cima -> Y para cima
FPS = cena_aprovacao.FPS


def lista(m):
    return [round(v, 6) for c in (EIXO @ m).col for v in c[:3]]


def rosto(f, objs, rig):
    """Todas as pecas do rosto do quadro f numa malha so, no espaco do esqueleto."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm, mats, inv = bmesh.new(), [], rig.matrix_world.inverted()
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.transform(inv @ ev.matrix_world)
        n = len(bm.faces)
        bm.from_mesh(me)
        ev.to_mesh_clear()
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        bm.faces.ensure_lookup_table()
        for q in bm.faces[n:]:
            q.material_index = mats.index(m)
    me = bpy.data.meshes.new(f"rosto_{f:04d}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    o.matrix_world = rig.matrix_world.copy()
    return o


def paineis(alvo, minimo=10):
    """Superficies acesas grandes (janela, letreiro) viram luz de area: no Cycles elas iluminam, no Godot quase nao.
    Devolve [(dados, matriz)]. Potencia de um painel = pi * area * brilho."""
    r = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.data.materials or not o.data.materials[0].name.startswith("luz_"):
            continue
        p = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
        fino = min(range(3), key=lambda i: o.dimensions[i])
        w, h = (o.dimensions[i] for i in range(3) if i != fino)
        watts = math.pi * w * h * p["Emission Strength"].default_value
        if watts < minimo or o.dimensions[fino] > .3 * min(w, h):
            continue
        x, y = (o.matrix_world.to_3x3().col[i].normalized() for i in range(3) if i != fino)
        centro = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
        z = x.cross(y)
        if z.dot(alvo - centro) > 0:                          # a luz sai por -Z
            y, z = -y, -z
        m = Matrix((x, y, z)).transposed().to_4x4()
        m.translation = centro - z * (o.dimensions[fino] / 2 + .06)
        r.append((dict(nome="Painel " + o.name, tipo="AREA", watts=watts, cor=list(p["Emission Color"].default_value)[:3], tamanho=[w, h]), m))
    return r


def glb(arq, objs, **k):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=arq, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_cameras=False, export_lights=False, **k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trecho", choices=cena_aprovacao.ORDEM, default="corredor")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--inicio", type=int, default=1)
    ap.add_argument("--fim", type=int, default=cena_aprovacao.POR_TRECHO)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.context.scene
    c.render.fps, c.frame_start, c.frame_end = FPS, a.inicio, a.fim
    t = cena_aprovacao.TRECHOS[a.trecho]()
    print("[ARKIDIA] instancias", perfis.instanciar())
    os.makedirs(os.path.join(a.saida, "shaders"), exist_ok=True)

    nevoa = None
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0]
              and o.data.materials[0].name.startswith("Neblina")]:
        v = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'VOLUME_SCATTER').inputs
        nevoa = dict(densidade=v["Density"].default_value, cor=list(v["Color"].default_value)[:3], anisotropia=v["Anisotropy"].default_value)
        bpy.data.objects.remove(o)

    ruido.gravar(os.path.join(a.saida, "ruido.bin"))
    luzes = [o for o in bpy.data.objects if o.type == 'LIGHT']
    t.preparar(a.inicio)
    bpy.context.view_layer.update()
    extras = paineis(c.camera.matrix_world.translation)
    col = bpy.data.collections.new("ROSTOS")
    c.collection.children.link(col)
    quadros, rostos, vivos = [], [], set()
    for f in range(a.inicio, a.fim + 1):
        t.preparar(f)
        bpy.context.view_layer.update()
        cam = c.camera
        d = cam.data
        quadros.append(dict(f=f, plano=[p[2] for p in t.planos].index(cam), camera=lista(cam.matrix_world), fov=round(2 * math.degrees(math.atan(d.sensor_height / 2 / d.lens)), 4),
                            lente=d.lens, foco=d.dof.focus_distance, abertura=d.dof.aperture_fstop, luzes=[lista(o.matrix_world) for o in luzes] + [lista(m) for _, m in extras]))
        for at in t.atores.values():
            if at.objs:
                rostos.append(rosto(f, at.objs, at.rig))
                vivos.update(at.objs)
    fixos = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT', 'ARMATURE', 'EMPTY') and "_Rosto_" not in o.name and o not in rostos]
    for o in rostos:
        col.objects.link(o)

    def tamanho(d):
        if d.type != 'AREA':
            return [d.shadow_soft_size] * 2
        if d.shape == 'DISK':
            return [d.size * math.sqrt(math.pi) / 2] * 2               # quadrado de mesma area
        return [d.size, d.size_y if d.shape == 'RECTANGLE' else d.size]
    json.dump(dict(trecho=a.trecho, fps=FPS, ajustes=t.ajustes, nevoa=nevoa, quadros=quadros,
                   luzes=[dict(nome=o.name, tipo=o.data.type, watts=o.data.energy, cor=list(o.data.color), tamanho=tamanho(o.data)) for o in luzes] + [e for e, _ in extras]),
              open(os.path.join(a.saida, "cena.json"), "w"))
    usados = {m for o in fixos + rostos if o.type in ('MESH', 'CURVE', 'FONT') for m in o.data.materials if m}
    familias, tabela = {}, {}
    for m in sorted(usados, key=lambda q: q.name):
        s = materiais.traduzir(m)
        if s:
            cod, par = materiais.familia(s)
            n = familias.setdefault(cod, f"familia_{len(familias)}")
            open(os.path.join(a.saida, "shaders", n + ".gdshader"), "w").write(cod)
            tabela[m.name] = dict(shader=n, valores=par)
    json.dump(tabela, open(os.path.join(a.saida, "materiais.json"), "w"))
    feitos = len(tabela)
    glb(os.path.join(a.saida, "rosto.glb"), rostos, export_animations=False)
    c.frame_set(a.inicio)
    for o in rostos:
        bpy.data.objects.remove(o)
    glb(os.path.join(a.saida, "cena.glb"), fixos, export_animations=True, export_animation_mode='SCENE', export_force_sampling=True, export_frame_range=True,
        export_anim_slide_to_zero=True, export_optimize_animation_size=False)
    print(f"[ARKIDIA] exportado {a.trecho}: {len(fixos)} objetos, {feitos} de {len(usados)} materiais traduzidos em {len(familias)} shaders (os demais usam imagens), "
          f"{len(luzes)} luzes + {len(extras)} paineis acesos, {len(quadros)} quadros, {time.time() - t0:.0f} s")


main()
