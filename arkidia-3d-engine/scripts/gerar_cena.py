"""Monta, valida e (opcional) renderiza a cena de 10 s.

blender -b --python-exit-code 1 -P gerar_cena.py -- --saida /abs [--inicio 1 --fim 240 --passo 1 --amostras 64]
Com --so-blend grava apenas a cena e as fichas."""
import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import cena_perseguicao as cena  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--saida", required=True)
ap.add_argument("--inicio", type=int, default=1)
ap.add_argument("--fim", type=int, default=240)
ap.add_argument("--passo", type=int, default=1)
ap.add_argument("--amostras", type=int, default=64)
ap.add_argument("--escala", type=int, default=100)
ap.add_argument("--so-blend", action="store_true")
ap.add_argument("--validar", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
saida = os.path.abspath(a.saida)
os.makedirs(os.path.join(saida, "frames"), exist_ok=True)
r = cena.montar(a.amostras)
c = bpy.context.scene
print("[ARKIDIA] distancia final heroi-monstro: %.2f m" % (cena.ATRAS - r["tm"](240) + r["th"](240)))
if a.validar:
    # Medido na malha final, frame a frame: penetracao no chao, deslizamento do pe de apoio e movimento.
    erros, ant = [], {}
    pior = {}
    for f in range(1, cena.FRAMES + 1):
        c.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for nome, h, tj, col in (("heroi", r["heroi"], r["th"], r["corpo"]), ("monstro", r["monstro"], r["tm"], r["monstro_col"])):
            z = min((o.matrix_world @ v.co).z for o in (x.evaluated_get(dg) for x in col.objects if x.type == 'MESH')
                    for v in o.data.vertices)
            pior[nome + "_abaixo_do_chao"] = min(pior.get(nome + "_abaixo_do_chao", 0), z)
            rig = h.rig.evaluated_get(dg)
            for l in "LR":
                apoio = next((p for p in tj.apoios[l] if p[0] + 4 <= f <= p[0] + .5 * (p[1] - p[0])), None)
                y = (rig.matrix_world @ rig.pose.bones[h.o["pe" + l]].head).y
                k = (nome, l)
                if apoio and k in ant and ant[k][0] == apoio:
                    if abs(y - ant[k][1]) > .01:
                        print(f"[ARKIDIA] deslize {nome} {l} frame {f}: {y - ant[k][1]:.3f} apoio {apoio}")
                    pior[nome + "_deslize"] = max(pior.get(nome + "_deslize", 0), abs(y - ant[k][1]))
                ant[k] = (apoio, y)
    print("[ARKIDIA] validacao", json.dumps({k: round(v, 4) for k, v in pior.items()}))
    for k, v in pior.items():
        if (k.endswith("chao") and v < -.03) or (k.endswith("deslize") and v > .01):
            erros.append(f"{k}={v:.3f} m")
    if erros:
        raise RuntimeError("Movimento reprovado: " + "; ".join(erros))
if a.so_blend:
    c.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(saida, "cena.blend"), compress=True)
    print("[ARKIDIA] cena.blend salvo")
else:
    c.frame_start, c.frame_end, c.frame_step = a.inicio, a.fim, a.passo
    c.render.resolution_percentage = a.escala
    c.render.filepath = os.path.join(saida, "frames", "frame_")
    bpy.ops.render.render(animation=True)
