"""Exporta um grupo (cenario + hora) de um episodio para o Godot.
blender -b -P exportar_episodio.py -- --roteiro roteiro.json --tempo tempo.json --grupo rua_noite --saida pasta"""
import argparse
import json
import os
import sys

import bpy

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import exportar                      # noqa: E402
from arkidia import contato, episodio  # noqa: E402

ap = argparse.ArgumentParser()
for n in ("roteiro", "tempo", "grupo", "saida"):
    ap.add_argument("--" + n, required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
t = episodio.Grupo(json.load(open(a.roteiro)), {p["id"]: p["quadros"] for p in json.load(open(a.tempo))["planos"]}, a.grupo)
exportar.exportar(t, a.grupo, a.saida, 1, t.fim)
json.dump([[p["id"], x, y] for x, y, p in t.lista], open(os.path.join(a.saida, "planos.json"), "w"))
json.dump(t.som, open(os.path.join(a.saida, "passos.json"), "w"))
