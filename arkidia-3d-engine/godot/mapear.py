"""Mapa permanente de um cenario, para a direcao automatica (producao/direcao.py) posicionar atores e camera sem abrir o Blender.

blender -b -P mapear.py -- cenario_hora saida.json [rico]     (refazer so quando o cenario mudar; rico = visual aprovado, arquivo rico_CENARIO_dia.json)
Cada celula de 10 cm e um digito hexadecimal: 1 = algo entre 5 e 70 cm, 2 = entre 70 cm e 1,7 m, 4 = entre 1,7 e 2,8 m, 8 = sem chao.
chao: altura do piso em cm, de 20 em 20 cm."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import episodio, malha, quadros, reinos  # noqa: E402

P = .1
FAIXAS = ((1, (.14, .25, .40, .55)), (2, (.75, .95, 1.15, 1.35, 1.55)), (4, (1.75, 1.95, 2.2, 2.45, 2.7)))
LIMITES = {"cidade": (-6, 6, -16, 34), "rua": (-3, 6, -6, 20), "corredor": (-1.6, 1.6, -4.6, 9), "sala": (-3, 3, -5.4, 2.4), "quarto": (-2.3, 2.4, -3.4, 2), "cozinha": (-4.7, 4.7, -3.6, 1.9), "jantar": (-4, 4, -4, 4),
           "ap": (-4, 4, -5, 4.5), "loja": (-7.2, 7.2, -8, 9.2), "restaurante": (-5.2, 5.2, -4.2, 5.2), "quadra": (-10, 10, -15, 15), "escritorio": (-6.2, 6.2, -5.2, 5.4), "concessionaria": (-7, 7, -8, 6), "mansao": (-11, 11, -11, 13), "avenida": (-9.2, 9.2, -24, 26),
           "escola": (-4.6, 4.6, -4.6, 5.2), "magia": (-5.2, 5.2, -6.2, 6.2), "hospital": (-6.2, 6.2, -5, 5.2), "floresta": (-6, 6, -11, 14), "praca": (-9, 9, -11, 14), "nave": (-3.2, 3.2, -11, 11), "caverna": (-6, 6, -10, 12), "dormitorio": (-3.3, 3.3, -5.4, 3.4), "praia": (-9, 9, -14, 12), "ilha": (-9, 9, -9, 9), "feira": (-9, 9, -12, 14), "castelo": (-9, 9, -14, 14)}


def main():
    nome, saida, *vis = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cen, hora = nome.split("_")
    quadros.PALCO = True
    if vis:
        malha.LEVE = vis[0]
    (reinos.RICOS.get(cen) if vis == ["rico"] and cen in reinos.RICOS else episodio.CENARIOS[cen])(hora)
    dg = bpy.context.evaluated_depsgraph_get()
    x0, x1, y0, y1 = LIMITES[cen]
    V, F = [], []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or not o.data.polygons or o.name.startswith("Neblina") or o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("Neblina"):
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if max(b.x for b in bb) < x0 - 1 or min(b.x for b in bb) > x1 + 1 or max(b.y for b in bb) < y0 - 1 or min(b.y for b in bb) > y1 + 1 or min(b.z for b in bb) > 3:
            continue
        ev = o.evaluated_get(dg)
        me, n = ev.to_mesh(), len(V)
        V += [o.matrix_world @ v.co for v in me.vertices]
        F += [tuple(n + i for i in f.vertices) for f in me.polygons]
        ev.to_mesh_clear()
    b = BVHTree.FromPolygons(V, F)
    nx, ny = round((x1 - x0) / P), round((y1 - y0) / P)
    M, Z = np.zeros((ny, nx), int), np.zeros((ny, nx), int)
    for j in range(ny):
        for i in range(nx):
            q = Vector((x0 + (i + .5) * P, y0 + (j + .5) * P, 0))
            h = b.ray_cast(q + Vector((0, 0, .22)), Vector((0, 0, -1)), .45)
            piso = max(0, h[0].z) if h[0] is not None else 0                # calcada alta: as faixas contam a partir dela
            for bit, zs in FAIXAS:
                if any(b.find_nearest(q + Vector((0, 0, z + piso)), .075)[0] is not None for z in zs):
                    M[j, i] |= bit
            if h[0] is None:
                M[j, i] |= 8
            else:
                Z[j, i] = round(h[0].z * 100)
    json.dump(dict(cena=nome, x0=x0, y0=y0, passo=P, linhas=["".join("%x" % v for v in r) for r in M],
                   chao=[[int(v) for v in r] for r in Z[::2, ::2]]), open(saida, "w"))
    print("[ARKIDIA] piso (cm: celulas)", dict(zip(*[x.tolist() for x in np.unique(Z[M == 0], return_counts=True)])))
    livre = (M == 0).mean()
    print(f"[ARKIDIA] mapa {nome}: {nx}x{ny}, {livre:.0%} livre, {math.prod(M.shape)} celulas")


main()
