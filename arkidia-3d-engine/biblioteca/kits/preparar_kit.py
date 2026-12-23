"""Pasta de glTF de um pacote CC0 -> um arquivo biblioteca/kits/NOME.blend, com uma malha por peca e as texturas de cor reduzidas.

blender -b --python-exit-code 1 -P preparar_kit.py -- saida.blend LADO_DA_TEXTURA pasta [pasta...]"""
import glob
import os
import sys

import bpy
import numpy as np

saida, lado, *pastas = sys.argv[sys.argv.index("--") + 1:]
lado = int(lado)
bpy.ops.wm.read_factory_settings(use_empty=True)
mats, pecas, tris = {}, [], 0
for arq in sorted(a for p in pastas for a in glob.glob(glob.escape(p) + "/**/*.gltf", recursive=True) + glob.glob(glob.escape(p) + "/**/*.glb", recursive=True)):
    nome = os.path.splitext(os.path.basename(arq))[0]
    if nome in bpy.data.objects or nome in {o.name for o in pecas}:
        continue
    antes = set(bpy.data.objects)
    try:
        bpy.ops.import_scene.gltf(filepath=arq)
    except RuntimeError:                                                # peca com arquivo faltando no pacote
        print("PULOU", nome)
        continue
    novos = [o for o in bpy.data.objects if o not in antes]
    obs = [o for o in novos if o.type == 'MESH' and not o.name.startswith("Icosphere")]
    if not obs:
        continue
    soltos = [q.name for q in novos if q.type != 'MESH']                 # guardados por nome: a uniao apaga objetos
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.hide_set(False)
        o.select_set(True)
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        while len(o.data.uv_layers) > 1:
            o.data.uv_layers.remove(o.data.uv_layers[-1])
        if o.data.uv_layers:
            o.data.uv_layers[0].name = "UVMap"
        vivos = [i for i, m in enumerate(o.data.materials) if m and m.name.split(".")[0].endswith("_Vertex")]
        cs = o.data.color_attributes[0] if vivos and o.data.color_attributes else None
        v = None
        if cs:                                                          # so nestes materiais a cor do vertice e cor de verdade (livros, pocoes); nos outros e mascara
            v = np.empty(len(cs.data) * 4, np.float32)
            cs.data.foreach_get("color", v)
            v = v.reshape(-1, 4)
            if cs.domain == 'POINT':
                li = np.empty(len(o.data.loops), np.int32)
                o.data.loops.foreach_get("vertex_index", li)
                v = v[li]
            for q in o.data.polygons:
                if q.material_index not in vivos:
                    v[q.loop_start:q.loop_start + q.loop_total] = 1
        for c in list(o.data.color_attributes):
            o.data.color_attributes.remove(c)
        t = o.data.color_attributes.new("tom", 'FLOAT_COLOR', 'CORNER')
        t.data.foreach_set("color", (v if v is not None else np.ones((len(o.data.loops), 4), np.float32)).ravel())
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.make_single_user(object=True, obdata=True)
    bpy.ops.object.join() if len(obs) > 1 else None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o = bpy.context.view_layer.objects.active
    for i, m in enumerate(o.data.materials):                            # o mesmo material se repete em cada arquivo: fica um so
        n = m.name.split(".")[0]
        o.data.materials[i] = mats.setdefault(n, m)
    for q in soltos:
        if q in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[q])
    o.name = o.data.name = nome
    tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    pecas.append(o)
for m in mats.values():                                                 # so a cor: relevo e brilho custam tempo e quase nao aparecem no celular
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img = None
    if p.inputs["Base Color"].is_linked:
        fila = [p.inputs["Base Color"].links[0].from_node]
        while fila and not img:
            n = fila.pop()
            img = n.image if n.type == 'TEX_IMAGE' else None
            fila += [l.from_node for i in n.inputs for l in i.links]
    img = img if img and img.size[0] else None                          # alguns pacotes citam arquivo que nao veio
    cor, forca, alfa = tuple(p.inputs["Base Color"].default_value), p.inputs["Emission Strength"].default_value, p.inputs["Alpha"].is_linked
    ec = tuple(p.inputs["Emission Color"].default_value)
    eimg = None
    if p.inputs["Emission Color"].is_linked and p.inputs["Emission Color"].links[0].from_node.type == 'TEX_IMAGE':
        eimg = p.inputs["Emission Color"].links[0].from_node.image
        eimg = eimg if eimg and eimg.size[0] else None
    nt.nodes.clear()
    s, p = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], s.inputs[0])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value, p.inputs["Base Color"].default_value = .85, .2, cor
    if img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs[0], p.inputs["Base Color"])
        if alfa:
            nt.links.new(t.outputs[1], p.inputs["Alpha"])
            m["recorte"] = 1
    if eimg or (max(ec[:3]) > 0 and forca > 0 and not img):
        p.inputs["Emission Strength"].default_value, p.inputs["Emission Color"].default_value = 1.5, ec
        if eimg and img:
            nt.links.new(t.outputs[0], p.inputs["Emission Color"])
    m.use_fake_user = False
bpy.ops.outliner.orphans_purge(do_recursive=True)
for i in bpy.data.images:
    if i.size[0] > lado:
        i.scale(lado, max(1, round(i.size[1] * lado / i.size[0])))
    i.pack()
bpy.data.libraries.write(saida, set(pecas), path_remap='NONE', compress=True)
print("KIT", os.path.basename(saida), len(pecas), "pecas", tris, "triangulos", len(mats), "materiais", [(i.name, *i.size) for i in bpy.data.images], os.path.getsize(saida) // 1024, "KB")
