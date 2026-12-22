"""Salva o personagem e o monstro ja preparados (malha, materiais, ossos) em .blend reutilizaveis e faz a ficha visual.

blender -b --python-exit-code 1 -P salvar_personagens.py -- --saida /abs [--amostras 64]"""
import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import cena_perseguicao as cena, estudio, personalizar, recursos  # noqa: E402
from arkidia.estilos import ESTILOS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--saida", required=True)
ap.add_argument("--amostras", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
saida = os.path.abspath(a.saida)
os.makedirs(saida, exist_ok=True)
for nome, uid in (("LEO", cena.CORPO), ("SNATCHER", cena.MONSTRO)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs, ficha = recursos.importar(uid)
    if nome == "LEO":
        col, rig = personalizar.personalizar([o for o in objs if o.type == 'MESH'], ESTILOS["leo"])
        for o in objs:
            bpy.data.objects.remove(o)
        alt = 1.72
    else:
        col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(col)
        objs = recursos.soltar(objs, col)
        alt = cena.ALTURA_MONSTRO
        recursos.normalizar(objs, alt)
        for o in objs:                          # repouso em pe; a animacao original fica guardada no arquivo
            if o.type == 'ARMATURE':
                for ac in bpy.data.actions:
                    ac.use_fake_user = True
                o.animation_data_clear()
                for pb in o.pose.bones:
                    pb.matrix_basis.identity()
    for k in ("uid", "autor", "link", "licenca", "licenca_url"):
        col[k] = ficha[k]
    col.asset_mark()
    bpy.ops.file.pack_all()
    arq = os.path.join(saida, f"{nome}.blend")
    bpy.data.libraries.write(arq, {col, *bpy.data.actions}, fake_user=True, compress=True)
    with open(os.path.join(saida, f"{nome}.json"), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in ficha.items() if k not in ("arquivo", "previa", "nota")}, f, indent=2, ensure_ascii=False)
    cam = estudio.montar(a.amostras)
    for v, az in (("frente", -20), ("costas", 160)):
        estudio.foto(cam, os.path.join(saida, f"{nome}_{v}.png"), (540, 720), az, (0, 0, alt * .52), alt * 3.7)
    print("[ARKIDIA] salvo", nome, os.path.getsize(arq))
