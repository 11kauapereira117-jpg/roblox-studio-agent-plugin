"""Base estilizada (Blender Human Base Meshes, CC0) -> biblioteca/gente/base_estilo.npz. Uma vez so.

blender -b -P producao/preparar_estilizado.py -- pacote.blend"""
import os
import sys

import bpy
import numpy as np

arq = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
nomes = {"m": "GEO-body_male_stylized", "f": "GEO-body_female_stylized", "dentes": "Jaw - Stylized "}
nomes |= {k + "_olho" + l: nomes[k] + ".eye." + l for k in "mf" for l in "LR"}
with bpy.data.libraries.load(arq) as (a, b):
    tem = [n for n in a.objects if n in nomes.values() or n.strip() == "Jaw - Stylized"]
    b.objects = tem
r = {}
for k, n in nomes.items():
    o = next(q for q in b.objects if q.type == 'MESH' and q.name.strip() == n.strip())
    me = o.data
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", li)
    r[k + "_v"], r[k + "_li"] = v.reshape(-1, 3), li
    r[k + "_tot"] = np.array([p.loop_total for p in me.polygons], np.int8)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    r[k + "_uv"] = uv.reshape(-1, 2)
    r[k + "_set"] = np.array([x.value for x in me.attributes['.sculpt_face_set'].data], np.int16)
    print(k, len(r[k + "_v"]), r[k + "_v"].min(0).round(3), r[k + "_v"].max(0).round(3), "uv", uv.reshape(-1, 2).min(0), uv.reshape(-1, 2).max(0), len(np.unique(r[k + "_set"])))
    if k == "dentes":
        for s in np.unique(r[k + "_set"]):
            i = np.unique(li[np.repeat(r[k + "_set"] == s, r[k + "_tot"])])
            print("  ", s, len(i), r[k + "_v"][i].min(0).round(3), r[k + "_v"][i].max(0).round(3))
m = r["m_v"]
lab = np.unique(r["m_li"][np.repeat(np.isin(r["m_set"], (47, 48)), r["m_tot"])])
print("mesma malha m/f:", (r["m_li"] == r["f_li"]).all() if len(r["m_li"]) == len(r["f_li"]) else False)
np.savez_compressed(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca/gente/base_estilo.npz"), **r)
