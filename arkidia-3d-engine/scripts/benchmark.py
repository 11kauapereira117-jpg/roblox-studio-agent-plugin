"""Mede um perfil de render em quadros seguidos da mesma cena.

blender -b [--gpu-backend vulkan] --python-exit-code 1 -P benchmark.py -- --perfil cycles_rapido --saida /abs
  [--trecho corredor --inicio 61 --quadros 48 --passo 1]
Grava frames/ e resultado.json (media por quadro por etapa, memoria e aparelho)."""
import argparse
import json
import os
import resource
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import acabamento, cena_aprovacao as cena, pecas, perfis  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--perfil", choices=list(perfis.PERFIS), required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--trecho", choices=cena.ORDEM, default="corredor")
ap.add_argument("--inicio", type=int, default=61)
ap.add_argument("--quadros", type=int, default=48)
ap.add_argument("--passo", type=int, default=1)
ap.add_argument("--dispositivo", choices=("CPU", "CUDA", "OPTIX"), default="CPU")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
pasta = os.path.join(os.path.abspath(a.saida), "frames")
os.makedirs(pasta, exist_ok=True)
ini = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
pecas.limpar()
t = cena.TRECHOS[a.trecho]()
acab = perfis.aplicar(a.perfil, t.ajustes, a.dispositivo)
montagem, linhas = time.time() - ini, []
for i in range(a.quadros):
    t0 = time.time()
    t.preparar(a.inicio + i * a.passo)
    p = time.time() - t0
    m = acabamento.renderizar(os.path.join(pasta, f"frame_{i + 1:04d}.png"), **acab)
    linhas.append(dict(m, pose=p, total=time.time() - t0))
aparelho = a.dispositivo
if perfis.PERFIS[a.perfil]["motor"] == "EEVEE":
    import gpu
    aparelho = gpu.platform.renderer_get()
uso = resource.getrusage(resource.RUSAGE_SELF)
quente = linhas[1:] or linhas                        # o primeiro quadro inclui compilacao e carga
r = dict(perfil=a.perfil, trecho=a.trecho, quadros=a.quadros, resolucao=perfis.PERFIS[a.perfil]["tam"], aparelho=aparelho,
         nucleos=os.cpu_count(), montagem=round(montagem, 1), primeiro=round(linhas[0]["total"], 2),
         media={k: round(sum(x[k] for x in quente) / len(quente), 3) for k in linhas[0]},
         memoria_mb=uso.ru_maxrss // 1024, cpu_por_segundo=round((uso.ru_utime + uso.ru_stime) / (time.time() - ini), 2))
json.dump(r, open(os.path.join(os.path.abspath(a.saida), "resultado.json"), "w"), indent=1)
print("[ARKIDIA] benchmark", json.dumps(r))
