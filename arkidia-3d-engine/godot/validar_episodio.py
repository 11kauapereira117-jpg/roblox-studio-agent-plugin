"""Contato fisico de um grupo: membros atravessando o cenario, o chao ou outro corpo, em quadros espalhados por plano.
Aceita os mesmos argumentos de exportar_episodio.py e --planos 01,02 (opcional)."""
import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ap = argparse.ArgumentParser()
for n in ("roteiro", "tempo", "grupo"):
    ap.add_argument("--" + n, required=True)
ap.add_argument("--planos")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
rot = json.load(open(a.roteiro))
os.environ["ARKIDIA_FPS"] = str(rot.get("fps", 24))          # antes de carregar o motor
from arkidia import contato, episodio  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
if a.planos:                                       # monta so o que vai conferir
    rot["planos"] = [p for p in rot["planos"] if p["id"] in a.planos.split(",")]
tempo = {p["id"]: p for p in json.load(open(a.tempo))["planos"]}
for p in rot["planos"]:
    p["labios"] = tempo[p["id"]].get("labios", {})
t = episodio.Grupo(rot, {i: p["quadros"] for i, p in tempo.items()}, a.grupo)
ruim = False
for x, y, p in t.lista:
    if not p.get("atores"):
        continue
    t.nome = f"{a.grupo} plano {p['id']}"
    t.piso = {n: 0 if e.get("modo") == "moto" else e.get("z", 0) for n, e in p["atores"].items() if not isinstance(e.get("z", 0), list)}       # a rua fica 7 cm abaixo da calcada; na moto o z e o do banco
    t.funde = [set(q) for q in p.get("funde", [])]
    try:
        contato.validar(t, [x, x + (y - x) // 3, x + 2 * (y - x) // 3, y])
    except RuntimeError as e:
        ruim = True
        print("[ARKIDIA] REPROVADO", t.nome, e)
sys.exit(int(ruim))
