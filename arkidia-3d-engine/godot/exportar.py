"""Exporta um trecho aprovado do motor Blender para o Godot, sem alterar o motor.

blender -b -P exportar.py -- --trecho corredor --saida /abs/cena [--inicio 1 --fim 120]
Gera cena.glb (cenario, esqueletos e animacao), rosto.glb (um rosto por quadro), shaders/ e cena.json (camera, luzes, nevoa)."""
import argparse
import hashlib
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
from arkidia import acoes, cena_aprovacao, kits, malha, perfis, tinta  # noqa: E402

EIXO = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))      # Z para cima -> Y para cima
FPS = acoes.FPS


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
        k = (getattr(at, "familia", nome), at.ultimo)              # clones da mesma ficha dividem os rostos
        if k not in self.ids:
            self.ids[k] = len(self.objs)
            self.objs.append(self.unir(at.objs, len(self.objs)))
        pb = at.rig.pose.bones["Head"]
        return [self.ids[k], matriz(at.rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted())]

    @staticmethod
    def unir(objs, n):
        if objs[0].get("pronto"):                                    # arkidia/gente.py: malha inteira, com as proprias normais
            o = bpy.data.objects.new(f"rosto_{n:04d}", objs[0].data.copy())
            o.data.name = o.name
            return o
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
        o = bpy.data.objects.new(me.name, me)
        tinta.unificar(o)
        return o


def _medidas(me, mats):
    """Cor chapada nos vertices e a coordenada original da peca nas UVs a e b."""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    idx = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", idx)
    co = co.reshape(-1, 3)
    flat = tinta.pintar(me, mats)
    for nome, cols in (("a", (0, 1)), ("b", (2, 2))):
        uv = me.uv_layers.get(nome) or me.uv_layers.new(name=nome)
        uv.data.foreach_set("uv", co[idx][:, cols].astype(np.float32).ravel())
    while len(me.uv_layers) > 2:
        me.uv_layers.remove(next(u for u in me.uv_layers if u.name not in "ab"))
    return flat


def juntar(objs, bloco=8.0):
    """Une as pecas paradas do cenario por material e por trecho de 8 m: centenas de chamadas de desenho viram dezenas.
    A coordenada original de cada peca vai nas UVs, para a textura continuar identica."""
    dg = bpy.context.evaluated_depsgraph_get()
    grupos, fora, ricos = {}, [], {}
    bloco = 24.0 if malha.LEVE else bloco
    for o in objs:
        animado, q = False, o
        while q:
            animado, q = animado or bool(q.animation_data) or q.type == 'ARMATURE', q.parent
        mats = [m for m in getattr(o.data, "materials", ())]
        rico = malha.LEVE == "rico" and o.type == 'MESH' and not animado and mats and any(kits.e_arte(m) for m in mats) and all(kits.e_arte(m) or tinta.chapado(m) for m in mats)
        if not rico and (o.type not in ('MESH', 'CURVE', 'FONT') or animado or not mats or any(m is None or any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) for m in mats)):
            fora.append(o)
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        M = ev.matrix_world.copy()
        if rico:
            kits.juntar(ricos, me, kits.preparar(me, o, mats, M), M, bloco)
            ev.to_mesh_clear()
            continue
        flat = _medidas(me, mats)
        me.transform(M)
        if M.determinant() < 0:
            me.flip_normals()
        c = M @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
        for i, m in enumerate(mats):
            if flat[i]:
                m = tinta.material()
            k = (m.name, math.floor(c.x / bloco), math.floor(c.y / bloco))
            bm = grupos.setdefault(k, (m, bmesh.new()))[1]
            if len(mats) > 1:                                          # face nova pode ocupar a vaga de uma apagada: marca as antigas em vez de contar
                for f in bm.faces:
                    f.tag = True
            bm.from_mesh(me)
            if len(mats) > 1:
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if not f.tag and f.material_index != i], context='FACES')
            for f in (bm.faces if len(mats) > 1 else ()):
                f.material_index = 0
        ev.to_mesh_clear()
    novos = [kits.unir(m, ps, i) for i, (m, ps) in enumerate(ricos.values())]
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


class Digital:
    """Impressao digital da IMAGEM de cada quadro: so entra o que aparece nele. Mexer no motor ou noutro personagem nao invalida um plano pronto."""

    def __init__(self, soltos):
        self.objs, self.malhas, self.mats = [o for o in soltos if o.type != 'EMPTY'], {}, {}

    def material(self, m):
        if m is None:
            return "-"
        if m.name not in self.mats:
            x = [materiais.traduzir(m) or ""]
            if not x[0]:
                for n in sorted(m.node_tree.nodes, key=lambda n: n.name):
                    x += [n.type, *(repr([round(v, 5) for v in i.default_value] if hasattr(i.default_value, "__len__") and not isinstance(i.default_value, str) else i.default_value)
                                    for i in n.inputs if hasattr(i, "default_value"))]
                    if n.type == 'TEX_IMAGE' and n.image:
                        v = np.empty(len(n.image.pixels), np.float32)
                        n.image.pixels.foreach_get(v)
                        x.append(hashlib.sha256(v.tobytes()).hexdigest())
                x += sorted(f"{q.from_node.name}.{q.from_socket.name}>{q.to_node.name}.{q.to_socket.name}" for q in m.node_tree.links)
            self.mats[m.name] = hashlib.sha256("|".join(x).encode()).hexdigest()
        return self.mats[m.name]

    def malha(self, o, dg=None):
        """Forma e materiais de um objeto."""
        if o.type == 'ARMATURE':
            return "osso"
        k = o.name if dg or o.modifiers else o.data.name
        if k not in self.malhas:
            h, ev = hashlib.sha256(), o.evaluated_get(dg) if dg and o.type != 'MESH' else o
            me = ev.to_mesh() if ev is not o else o.data
            for col, campo, n, tipo in ((me.vertices, "co", 3, np.float32), (me.loops, "vertex_index", 1, np.int32), (me.polygons, "loop_total", 1, np.int32),
                                        (me.polygons, "material_index", 1, np.int32), (me.polygons, "use_smooth", 1, bool), *((u.data, "uv", 2, np.float32) for u in me.uv_layers)):
                v = np.empty(len(col) * n, tipo)
                col.foreach_get(campo, v)
                h.update((np.round(v, 4) + 0.0 if tipo is np.float32 else v).tobytes())
            for t in me.color_attributes:
                if t.name == "cor":
                    v = np.empty(len(t.data) * 4, np.float32)
                    t.data.foreach_get("color", v)
                    h.update(np.round(v, 4).tobytes())
            for g in me.vertices if o.vertex_groups else ():
                h.update(repr([(o.vertex_groups[w.group].name, round(w.weight, 3)) for w in g.groups]).encode())
            h.update(repr([(q.type, round(getattr(q, "width", 0), 4), getattr(q, "segments", 0), getattr(q, "levels", 0)) for q in o.modifiers]).encode())
            for m in me.materials:
                h.update(self.material(m).encode())
            if ev is not o:
                ev.to_mesh_clear()
            self.malhas[k] = h.hexdigest()
        return self.malhas[k]

    def fixa(self, juntos, *resto):
        """O que vale para todos os quadros: cenario parado, projeto Godot, nevoa, ceu e cores."""
        h = hashlib.sha256(json.dumps(resto, sort_keys=True).encode())
        for x in sorted(self.malha(o) for o in juntos):
            h.update(x.encode())
        cor = f"cor_{resto[0].split('_')[0]}.json"
        for n in sorted(os.listdir(AQUI + "/projeto")):
            if os.path.isfile(f"{AQUI}/projeto/{n}") and (not n.startswith("cor_") or n == cor):
                h.update(n.encode() + open(f"{AQUI}/projeto/{n}", "rb").read())
        h.update(open(AQUI + "/ruido.py", "rb").read())
        return h.hexdigest()

    def quadro(self, q, luzes, rostos):
        dg, x = bpy.context.evaluated_depsgraph_get(), []
        for o in self.objs:
            M = o.matrix_world
            if M.translation.z < -50:
                continue
            m = [v for c in M.col for v in c]
            if o.type == 'ARMATURE':
                m += [v for b in o.pose.bones for c in b.matrix.col for v in c]
            x.append(self.malha(o, dg) + (np.round(np.array(m), 3) + 0.0).astype(np.float32).tobytes().hex())
        d = {k: v for k, v in q.items() if k not in ("f", "plano", "luzes", "watts", "rostos")}
        lz = [[{k: v for k, v in l.items() if k != "nome"}, [round(v, 3) + 0.0 for v in m], w] for l, m, w in zip(luzes, q["luzes"], q["watts"]) if w > 0]
        rs = [[rostos[i], [round(v, 3) + 0.0 for v in m]] for i, m in q["rostos"]]
        d["camera"] = [round(v, 4) + 0.0 for v in d["camera"]]
        return hashlib.sha256((json.dumps([d, lz, rs], sort_keys=True) + "".join(sorted(x))).encode()).digest()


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
    quadros, rostos, dig, marcas = [], Rostos(), Digital(soltos), []
    dl = [dict(nome=o.name, tipo=o.data.type, cor=list(o.data.color), tamanho=tamanho(o.data), sombra=o.data.use_shadow,
               abertura=math.degrees(o.data.spot_size) / 2 if o.data.type == 'SPOT' else 0) for o in luzes] + [dict(e, sombra=True) for e, _ in extras]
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
        marcas.append(dig.quadro(q, dl, {i: dig.malha(rostos.objs[i]) for i, _ in q["rostos"]}))
    ceu = json.loads(c.world["ceu"]) if c.world and "ceu" in c.world else None
    json.dump(dict(trecho=nome, fps=FPS, ajustes=t.ajustes, nevoa=nevoa, quadros=quadros, ceu=ceu, luzes=dl), open(os.path.join(saida, "cena.json"), "w"))
    fixa = dig.fixa(juntos, nome, FPS, t.ajustes, nevoa, ceu)
    usados |= {m for o in rostos.objs for m in o.data.materials if m}
    familias, tabela = {}, {}
    for m in sorted(usados, key=lambda q: q.name):
        s = None if m.name == "tinta" or tinta.chapado(m) else materiais.traduzir(m)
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
    return fixa, marcas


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
