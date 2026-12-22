"""Renderiza um quadro-chave da direcao artistica.

blender -b --python-exit-code 1 -P render_quadros.py -- --quadro rua --saida /abs [--escala 100 --amostras 256 --blend]
Variavel ARKIDIA_OIDN: caminho do oidnDenoise (opcional)."""
import argparse
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import acabamento, pecas, quadros  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--quadro", choices=list(quadros.QUADROS), required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--escala", type=int, default=100)
ap.add_argument("--amostras", type=int, default=256)
ap.add_argument("--blend", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
saida = os.path.abspath(a.saida)
os.makedirs(saida, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
pecas.limpar()
aj = quadros.QUADROS[a.quadro]()
acabamento.configurar(1080 * a.escala // 100, 1920 * a.escala // 100, a.amostras, aj["exposicao"], aj["look"])
if a.blend:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(saida, a.quadro + ".blend"), compress=True)
acabamento.renderizar(os.path.join(saida, a.quadro + ".png"), **aj["acab"])
