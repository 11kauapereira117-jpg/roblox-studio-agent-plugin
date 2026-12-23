"""Visual em blocos: cor chapada em cada vertice e um material so, para o Godot desenhar o cenario ou a pessoa em poucas chamadas."""
import bpy
import numpy as np

from . import malha


def chapado(m):
    """Cor unica, opaca e sem brilho proprio: devolve a cor; senao, None."""
    if not malha.LEVE or m is None or m.name.startswith("luz") or not m.node_tree:
        return None
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p or any(i.is_linked for i in p.inputs) or p.inputs["Transmission Weight"].default_value or p.inputs["Alpha"].default_value < 1:
        return None
    if p.inputs["Emission Strength"].default_value and max(p.inputs["Emission Color"].default_value[:3]) > 0:
        return None
    return tuple(p.inputs["Base Color"].default_value)


def material():
    m = bpy.data.materials.get("tinta")
    if m is None:
        m = bpy.data.materials.new("tinta")
        m.use_nodes = True
        n = m.node_tree.nodes.new("ShaderNodeVertexColor")
        n.layer_name = "cor"
        p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = .8, .2
        m.node_tree.links.new(n.outputs[0], p.inputs["Base Color"])
    return m


def pintar(me, mats):
    """Grava a cor de cada face nos vertices. Devolve [cor ou None] por material."""
    flat = [chapado(m) for m in mats]
    if any(flat):
        for u in list(me.color_attributes):
            me.color_attributes.remove(u)
        t = me.color_attributes.new("cor", 'FLOAT_COLOR', 'CORNER')
        mi, tot = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", mi)
        me.polygons.foreach_get("loop_total", tot)
        cs = np.array([c or (1, 1, 1, 1) for c in flat], np.float32)
        t.data.foreach_set("color", cs[np.repeat(np.minimum(mi, len(mats) - 1), tot)].ravel())
    return flat


def unificar(o):
    """Pessoa ou objeto: as partes chapadas passam a usar um material so."""
    mats = list(o.data.materials)
    flat = pintar(o.data, mats)
    if not any(flat):
        return
    resto = [m for m, c in zip(mats, flat) if not c]
    novo = [material(), *resto]
    onde = [0 if c else 1 + resto.index(m) for m, c in zip(mats, flat)]
    mi = np.empty(len(o.data.polygons), np.int32)
    o.data.polygons.foreach_get("material_index", mi)
    o.data.materials.clear()
    for m in novo:
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", np.array(onde, np.int32)[mi])
    o.data.update()
