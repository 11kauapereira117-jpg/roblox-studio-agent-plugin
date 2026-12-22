"""Limites e enquadramento de modelos importados."""
import bpy
from mathutils import Vector


def limites(malhas):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    av = [o.evaluated_get(dg) for o in malhas]
    pts = [o.matrix_world @ Vector(c) for o in av for c in o.bound_box]
    return Vector(min(p[i] for p in pts) for i in range(3)), Vector(max(p[i] for p in pts) for i in range(3))


def enquadrar(objs, l0, l1, altura=1.7):
    """Prende o modelo a um vazio que o apoia no chao, centralizado e na altura pedida."""
    raiz = bpy.data.objects.new("Enquadramento", None)
    bpy.context.scene.collection.objects.link(raiz)
    d = l1 - l0
    esc = altura / max(d.z, .6 * max(d.x, d.y), 1e-6)
    for o in objs:
        if o.parent is None:
            o.parent = raiz
    raiz.scale = (esc,) * 3
    raiz.location = (-(l0.x + l1.x) / 2 * esc, -(l0.y + l1.y) / 2 * esc, -l0.z * esc)
    return raiz
