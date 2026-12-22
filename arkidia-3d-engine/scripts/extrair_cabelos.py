"""Extrai do OverScore Proxy 1.5 (CC0) so os cabelos usados, ja com modificadores aplicados.

blender -b proxy_1.5.blend --python-exit-code 1 -P extrair_cabelos.py -- /abs/cabelos_cc0.blend
"""
import sys

import bpy

NOMES = ("Pixie Cut", "Layered Wavy Hair", "Short Curls", "Curtain Bangs", "Feathered Short Cut")


def mostrar(l):
    l.exclude = l.hide_viewport = l.collection.hide_viewport = False
    for k in l.children:
        mostrar(k)


mostrar(bpy.context.view_layer.layer_collection)
for n in NOMES:
    bpy.data.objects[n].hide_viewport = False
    bpy.data.objects[n].hide_set(False)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
out = set()
for n in NOMES:
    me = bpy.data.meshes.new_from_object(bpy.data.objects[n].evaluated_get(dg))
    me.name = "CC0_" + n
    me.materials.clear()
    ob = bpy.data.objects.new("CC0_" + n, me)
    out.add(ob)
    print("[ARKIDIA]", n, len(me.vertices), [tuple(round(f(v.co[i] for v in me.vertices), 2) for f in (min, max)) for i in range(3)])
base = [v.co for v in bpy.data.objects["Base Model"].data.vertices if v.co.z > 4.2]
print("[ARKIDIA] cabeca base", [(round(min(v[i] for v in base), 2), round(max(v[i] for v in base), 2)) for i in range(3)])
bpy.data.libraries.write(sys.argv[-1], out, fake_user=True, compress=True)
