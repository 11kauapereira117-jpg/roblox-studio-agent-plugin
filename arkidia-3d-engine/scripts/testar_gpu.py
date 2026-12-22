"""Renderiza uma imagem minima para provar que a placa funciona. Argumento: eevee, OPTIX ou CUDA."""
import os
import sys
import tempfile

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import perfis  # noqa: E402

modo = sys.argv[-1]
c = bpy.context.scene
c.render.resolution_x = c.render.resolution_y = 128
c.render.filepath = os.path.join(tempfile.mkdtemp(), "teste.png")
if modo == "eevee":
    c.render.engine, c.eevee.taa_render_samples = 'BLENDER_EEVEE', 4
else:
    c.render.engine, c.cycles.samples = 'CYCLES', 4
    nome = perfis.ligar_gpu(modo)
    perfis.ruido_integrado(True)
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(c.render.filepath)
if max(im.pixels[:]) < .05:
    raise RuntimeError("Imagem preta")
if modo == "eevee":
    import gpu
    nome = f"{gpu.platform.backend_type_get()} {gpu.platform.vendor_get()} {gpu.platform.renderer_get()}"
print("[ARKIDIA]", modo, nome)
