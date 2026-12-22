"""Renderiza ou valida o teste de 15 s (360 frames).

blender -b --python-exit-code 1 -P gerar_aprovacao.py -- --trecho rua --saida /abs [--inicio 1 --fim 120 --passo 1]
Frames por trecho: 1 a 120. Saida: frames/frame_0001.png ... frame_0360.png na ordem do video.
--validar mede apoio dos pes, chao e penetracao entre corpos e objetos em vez de renderizar."""
import argparse
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import acabamento, cena_aprovacao as cena, contato, pecas  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--trecho", choices=cena.ORDEM, required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--inicio", type=int, default=1)
ap.add_argument("--fim", type=int, default=cena.POR_TRECHO)
ap.add_argument("--passo", type=int, default=1)
ap.add_argument("--escala", type=int, default=100)
ap.add_argument("--amostras", type=int, default=40)
ap.add_argument("--validar", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
pasta = os.path.join(os.path.abspath(a.saida), "frames")
os.makedirs(pasta, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
pecas.limpar()
t = cena.TRECHOS[a.trecho]()
if a.validar:
    contato.validar(t, range(a.inicio, a.fim + 1, a.passo))
else:
    aj = t.ajustes
    acabamento.configurar(720 * a.escala // 100, 1280 * a.escala // 100, a.amostras, aj["exposicao"], aj["look"])
    r = bpy.context.scene.render
    r.fps, r.use_motion_blur, r.motion_blur_shutter = cena.FPS, True, .35
    base = cena.ORDEM.index(a.trecho) * cena.POR_TRECHO
    for f in range(a.inicio, a.fim + 1, a.passo):
        t.preparar(f)
        acabamento.renderizar(os.path.join(pasta, "frame_%04d.png" % (base + f)), **aj["acab"])
