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
import numpy as np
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


def matriz(m):
    return lista(m @ EIXO.inverted())


class Rostos:
    """Uma malha por expressao, no repouso da cabeca. Os quadros so dizem qual usar e onde: expressao repetida nao ocupa nada."""

    def __init__(self):
        self.ids, self.objs = {}, []

    def usar(self, nome, at):
        """[id, matriz] do rosto atual do ator."""
        k = (nome, at.ultimo)
        if k not in self.ids:
            self.ids[k] = len(self.objs)
            self.objs.append(self.unir(at.objs, len(self.objs)))
        pb = at.rig.pose.bones["Head"]
        return [self.ids[k], matriz(at.rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted())]

    @staticmethod
    def unir(objs, n):
        bm, mats = bmesh.new(), []
        for o in objs:
            k = len(bm.faces)
            bm.from_mesh(o.data)
            m = o.data.materials[0]
            if m not in mats:
                mats.append(m)
            bm.faces.ensure_lookup_table()
            for q in bm.faces[k:]:
                q.material_index = mats.index(m)
        me = bpy.data.meshes.new(f"rosto_{n:04d}")
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        return bpy.data.objects.new(me.name, me)


def juntar(objs, bloco=8.0):
    """Une as pecas paradas do cenario por material e por trecho de 8 m: centenas de chamadas de desenho viram dezenas.
    A coordenada original de cada peca vai nas UVs, para a textura continuar identica."""
    dg = bpy.context.evaluated_depsgraph_get()
    grupos, fora = {}, []
    for o in objs:
        animado, q = False, o
        while q:
            animado, q = animado or bool(q.animation_data) or q.type == 'ARMATURE', q.parent
        mats = [m for m in getattr(o.data, "materials", ())]
        if o.type not in ('MESH', 'CURVE', 'FONT') or animado or not mats or any(m is None or any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) for m in mats):
            fora.append(o)
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        M = ev.matrix_world.copy()
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        co = co.reshape(-1, 3)
        for nome, cols in (("a", (0, 1)), ("b", (2, 2))):
            uv = me.uv_layers.get(nome) or me.uv_layers.new(name=nome)
            uv.data.foreach_set("uv", co[idx][:, cols].astype(np.float32).ravel())
        while len(me.uv_layers) > 2:
            me.uv_layers.remove(next(u for u in me.uv_layers if u.name not in "ab"))
        me.transform(M)
        if M.determinant() < 0:
            me.flip_normals()
        c = M @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
        for i, m in enumerate(mats):
            k = (m.name, math.floor(c.x / bloco), math.floor(c.y / bloco))
            bm = grupos.setdefault(k, (m, bmesh.new()))[1]
            a = len(bm.faces)
            bm.from_mesh(me)
            if len(mats) > 1:
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[f for f in bm.faces[a:] if f.material_index != i], context='FACES')
            for f in (bm.faces if len(mats) > 1 else ()):
                f.material_index = 0
        ev.to_mesh_clear()
    novos = []
    for (nome, x, y), (m, bm) in grupos.items():
        me = bpy.data.meshes.new(f"junto_{len(novos)}")
        bm.to_mesh(me)
        bm.free()
        for q in me.polygons:
            q.material_index = 0
        me.materials.append(m)
        o = bpy.data.objects.new(f"junto_{len(novos)}", me)
        bpy.context.scene.collection.objects.link(o)
        novos.append(o)
    return novos, fora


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


def tamanho(d):
    if d.type == 'SUN':
        return [math.degrees(d.angle)] * 2
    if d.type != 'AREA':
        return [d.shadow_soft_size] * 2
    if d.shape == 'DISK':
        return [d.size * math.sqrt(math.pi) / 2] * 2               # quadrado de mesma area
    return [d.size, d.size_y if d.shape == 'RECTANGLE' else d.size]


def exportar(t, nome, saida, inicio, fim):
    """t: Trecho com atores, planos, ajustes e preparar(f). Opcional t.extra(f): campos a mais do quadro (pulso, poeira)."""
    t0 = time.time()
    c = bpy.context.scene
    c.render.fps, c.frame_start, c.frame_end = FPS, inicio, fim
    perfis.instanciar()
    os.makedirs(os.path.join(saida, "shaders"), exist_ok=True)
    nevoa = None
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0]
              and o.data.materials[0].name.startswith("Neblina")]:
        v = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'VOLUME_SCATTER').inputs
        nevoa = dict(densidade=v["Density"].default_value, cor=list(v["Color"].default_value)[:3], anisotropia=v["Anisotropy"].default_value)
        bpy.data.objects.remove(o)
    ruido.gravar(os.path.join(saida, "ruido.bin"))
    luzes = [o for o in bpy.data.objects if o.type == 'LIGHT']
    t.preparar(inicio)
    bpy.context.view_layer.update()
    extras = paineis(c.camera.matrix_world.translation) if getattr(t, "usar_paineis", True) else []
    fixos = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT', 'ARMATURE', 'EMPTY') and "_Rosto_" not in o.name]
    juntos, soltos = juntar(fixos)                                 # antes do laco: cada quadro avalia dezenas de objetos, nao milhares
    usados = {m for o in fixos if o.type in ('MESH', 'CURVE', 'FONT') for m in o.data.materials if m}
    total = len(fixos)
    for o in set(fixos) - set(soltos):
        if not o.children:
            bpy.data.objects.remove(o)
    quadros, rostos = [], Rostos()
    for f in range(inicio, fim + 1):
        t.preparar(f)
        bpy.context.view_layer.update()
        cam = c.camera
        d = cam.data
        q = dict(f=f, plano=[p[2] for p in t.planos].index(cam), camera=lista(cam.matrix_world), fov=round(2 * math.degrees(math.atan(d.sensor_height / 2 / d.lens)), 4),
                 lente=d.lens, foco=d.dof.focus_distance, abertura=d.dof.aperture_fstop, luzes=[lista(o.matrix_world) for o in luzes] + [lista(m) for _, m in extras],
                 watts=[round(o.data.energy, 4) for o in luzes] + [e["watts"] for e, _ in extras],
                 rostos=[rostos.usar(n, at) for n, at in t.atores.items() if at.objs and at.rig.matrix_world.translation.z > -50])
        if hasattr(t, "extra"):
            q.update(t.extra(f))
        quadros.append(q)
    json.dump(dict(trecho=nome, fps=FPS, ajustes=t.ajustes, nevoa=nevoa, quadros=quadros, ceu=json.loads(c.world["ceu"]) if c.world and "ceu" in c.world else None,
                   luzes=[dict(nome=o.name, tipo=o.data.type, cor=list(o.data.color), tamanho=tamanho(o.data), sombra=o.data.use_shadow,
                               abertura=math.degrees(o.data.spot_size) / 2 if o.data.type == 'SPOT' else 0) for o in luzes] + [dict(e, sombra=True) for e, _ in extras]),
              open(os.path.join(saida, "cena.json"), "w"))
    usados |= {m for o in rostos.objs for m in o.data.materials if m}
    familias, tabela = {}, {}
    for m in sorted(usados, key=lambda q: q.name):
        s = materiais.traduzir(m)
        if s:
            cod, par = materiais.familia(s)
            n = familias.setdefault(cod, f"familia_{len(familias)}")
            open(os.path.join(saida, "shaders", n + ".gdshader"), "w").write(cod)
            tabela[m.name] = dict(shader=n, valores=par)
    json.dump(tabela, open(os.path.join(saida, "materiais.json"), "w"))
    col = bpy.data.collections.new("ROSTOS")
    c.collection.children.link(col)
    for o in rostos.objs:
        col.objects.link(o)
    glb(os.path.join(saida, "rosto.glb"), rostos.objs, export_animations=False)
    for o in rostos.objs:
        bpy.data.objects.remove(o)
    c.frame_set(inicio)
    glb(os.path.join(saida, "cenario.glb"), juntos, export_animations=False)
    for o in juntos:
        bpy.data.objects.remove(o)
    glb(os.path.join(saida, "cena.glb"), [o for o in soltos if o.type != 'EMPTY' or o.children or o.animation_data], export_animations=True, export_animation_mode='SCENE',
        export_force_sampling=True, export_frame_range=True, export_anim_slide_to_zero=True, export_optimize_animation_size=False)
    print(f"[ARKIDIA] exportado {nome}: {total} objetos em {len(juntos) + len(soltos)}, {len(tabela)} de {len(usados)} materiais traduzidos em {len(familias)} shaders "
          f"(os demais usam imagens), {len(luzes)} luzes + {len(extras)} paineis acesos, {len(quadros)} quadros, {len(rostos.ids)} rostos, {time.time() - t0:.0f} s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trecho", choices=cena_aprovacao.ORDEM, default="corredor")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--inicio", type=int, default=1)
    ap.add_argument("--fim", type=int, default=cena_aprovacao.POR_TRECHO)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    exportar(cena_aprovacao.TRECHOS[a.trecho](), a.trecho, a.saida, a.inicio, a.fim)


if __name__ == "__main__":
    main()
