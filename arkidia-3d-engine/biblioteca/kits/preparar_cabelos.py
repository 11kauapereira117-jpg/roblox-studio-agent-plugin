"""Cabelos em mechas do VRoid Project (CC0, opengameart.org/content/vroid-studio-cc0-models) -> biblioteca/kits/cabelos.npz.

blender -b -P preparar_cabelos.py -- pasta_com_glb saida.npz
Cada cabelo fica nas medidas da cabeca (-1..1, frente = -Y), com cada mecha numerada: arkidia/avatar.py levanta as pontas e pinta com as cores da pessoa."""
import sys

import bpy
import numpy as np

pasta, saida = sys.argv[sys.argv.index("--") + 1:][:2]
D = {}
for nome, arq, ratio in (("repicado", "HairSample_Male", .55), ("marias", "HairSample_Female", .45), ("solto", "AvatarSample_F", .45), ("lateral", "AvatarSample_G", .40)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"{pasta}/{arq}.glb")
    bpy.context.view_layer.update()
    ro = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("Face")][0]
    z = [(ro.matrix_world @ v.co).z for v in ro.data.vertices]
    y = [(ro.matrix_world @ v.co).y for v in ro.data.vertices]
    cab = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("Hair")]
    nuca = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("Body")][0]
    V, F, U, I = [], [], [], []
    for o, so in [(q, None) for q in cab] + [(nuca, "HairBack")]:
        if so and not any(so in m.name for m in o.data.materials):
            continue
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.shape_key_clear() if o.data.shape_keys else None
        d = o.modifiers.new("d", 'DECIMATE')
        d.ratio = ratio if not so else 1
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        M = o.matrix_world
        ok = {i for i, m in enumerate(o.data.materials) if (so in m.name if so else not (arq.startswith("AvatarSample") and m.name.endswith("_03")))}       # fora: orelhas e fita
        uv, pai, base = me.uv_layers[0].data, {}, len(V)
        topo = max(z)

        def raiz(i):
            while pai.setdefault(i, i) != i:
                pai[i] = pai[pai[i]]
                i = pai[i]
            return i
        novo = {}
        for p in me.polygons:
            if p.material_index not in ok:
                continue
            ids = []
            for li, vi in zip(p.loop_indices, p.vertices):
                u = uv[li].uv
                k = (vi, round(u.x, 3), round(u.y, 3))
                if k not in novo:
                    c = M @ me.vertices[vi].co
                    novo[k] = len(V)
                    V.append((-c.x / .104, -(c.y - (max(y) - .115)) / .115, (c.z - (min(z) + .125)) / .125))
                    U.append((u.x, u.y))
                    I.append(vi)
                ids.append(novo[k])
            for a, b in zip(p.vertices, list(p.vertices)[1:]):
                pai[raiz(a)] = raiz(b)
            F += [(ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)]
        for n in range(base, len(V)):
            I[n] = raiz(I[n]) + (100000 if so else 0)
    ilha = np.unique(I, return_inverse=True)[1]
    D |= {nome + "_v": np.array(V, np.float32), nome + "_f": np.array(F, np.int32), nome + "_u": np.array(U, np.float32), nome + "_i": ilha.astype(np.int16)}
    v = D[nome + "_v"]
    print("CABELO", nome, len(V), "vertices", len(F), "triangulos", ilha.max() + 1, "mechas", v.min(0).round(2), v.max(0).round(2))
np.savez_compressed(saida, **D)
