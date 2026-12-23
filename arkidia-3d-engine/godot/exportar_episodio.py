"""Exporta um grupo (cenario + hora) de um episodio para o Godot.
blender -b -P exportar_episodio.py -- --roteiro roteiro.json --tempo tempo.json --grupo rua_noite --saida pasta"""
import argparse
import hashlib
import json
import os
import sys

import bpy

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]

ap = argparse.ArgumentParser()
for n in ("roteiro", "tempo", "grupo", "saida"):
    ap.add_argument("--" + n, required=True)
ap.add_argument("--planos", help="so estes planos, separados por virgula")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
rot = json.load(open(a.roteiro))
os.environ["ARKIDIA_FPS"] = str(rot.get("fps", 24))          # antes de carregar o motor
import exportar                      # noqa: E402
from arkidia import contato, episodio  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
if a.planos:
    rot["planos"] = [p for p in rot["planos"] if p["id"] in a.planos.split(",")]
tempo = {p["id"]: p for p in json.load(open(a.tempo))["planos"]}
musicas = [(tempo[i]["inicio"], c) for i, c, _ in rot["musica"]]
for p in rot["planos"]:
    toca = [a for a, c in musicas if a <= tempo[p["id"]]["inicio"] + 1e-6 and c and c.startswith(("danca", "disco"))]      # batida da musica no comeco do plano: a danca nao recomeca no corte
    p["batida"] = (tempo[p["id"]]["inicio"] - max(0, toca[-1] - .35)) * 124 / 60 if toca else tempo[p["id"]]["inicio"] * 124 / 60
    p["labios"] = tempo[p["id"]].get("labios", {})
t = episodio.Grupo(rot, {i: p["quadros"] for i, p in tempo.items()}, a.grupo)
fixa, marcas = exportar.exportar(t, a.grupo, a.saida, 1, t.fim)
json.dump([[p["id"], x, y] for x, y, p in t.lista], open(os.path.join(a.saida, "planos.json"), "w"))
json.dump({p["id"]: hashlib.sha256(fixa.encode() + b"".join(marcas[x - 1:y])).hexdigest()[:16] for x, y, p in t.lista}, open(os.path.join(a.saida, "digitais.json"), "w"))
json.dump(t.som, open(os.path.join(a.saida, "passos.json"), "w"))
