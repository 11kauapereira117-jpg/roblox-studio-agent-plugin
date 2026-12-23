"""Contato fisico de um grupo: membros atravessando o cenario, o chao ou outro corpo, em quadros espalhados por plano.
Aceita os mesmos argumentos de exportar_episodio.py e --planos 01,02 (opcional)."""
import argparse
import json
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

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
bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = 1080, 1920


def olho(p, quadros):
    """O que a camera enxerga do assunto: rosto fora do quadro ou tapado por alguma coisa na maior parte do plano."""
    cena, nome = bpy.context.scene, p.get("cam", {}).get("foco")
    h = t.h.get(nome) if isinstance(nome, str) else None
    if h is None or "cabeca" not in h.o or p["atores"].get(nome, {}).get("salto"):
        return []
    antes, fora, tapado = cena.camera, 0, 0
    for f in quadros:
        cena.camera = next(cam for a, b, cam in t.planos if a <= f <= b)
        cena.frame_set(f)
        o = h.o["cabeca"]
        M = h.rig.matrix_world @ h.rig.pose.bones[o].matrix @ h.rig.data.bones[o].matrix_local.inverted()
        c = cena.camera.matrix_world.translation
        topo = h.rig.data.bones[o].head_local
        q = M @ (topo + Vector((0, -.22, .24)))
        v = world_to_camera_view(cena, cena.camera, q)
        fora += not (.06 < v.x < .94 and .30 < v.y < 1.0 and v.z > 0)
        dg = bpy.context.evaluated_depsgraph_get()
        for ponto in ((-.12, -.24, .28), (.12, -.24, .28), (0, -.24, .12)):          # olhos e boca
            d = M @ (topo + Vector(ponto)) - c
            r, o0, falta = d.normalized(), c + d.normalized() * .06, d.length - .10
            while falta > 0:
                bate, onde, _, _, ob, _ = cena.ray_cast(dg, o0, r, distance=falta)
                if not bate or not (ob.name.startswith(nome + "_") or any(m.material and "vidro" in m.material.name.lower() for m in ob.material_slots)):
                    break
                falta -= (onde - o0).length + .01                                       # cabelo, oculos e a propria mao nao contam
                o0 = onde + r * .01
            if falta > 0 and bate:
                tapado += 1
                break
    cena.camera, n = antes, len(quadros)
    return ([f"rosto de {nome} fora do quadro em {fora} de {n} amostras"] if fora * 2 >= n else []) + ([f"rosto de {nome} tapado em {tapado} de {n} amostras"] if tapado * 4 >= n else [])


for x, y, p in t.lista:
    if not p.get("atores"):
        continue
    t.nome = f"{a.grupo} plano {p['id']}"
    t.piso = {n: 0 if e.get("modo") == "moto" else e.get("z", 0) for n, e in p["atores"].items() if not isinstance(e.get("z", 0), list)}       # a rua fica 7 cm abaixo da calcada; na moto o z e o do banco
    t.funde = [set(q) for q in p.get("funde", [])]
    for m in olho(p, [x + round((y - x) * k) for k in (.05, .2, .35, .5, .65, .8, .95)]) if rot.get("legenda") == "adulto" else []:
        ruim = True
        print("[ARKIDIA] REPROVADO", t.nome, m)
    try:
        contato.validar(t, [x, x + (y - x) // 3, x + 2 * (y - x) // 3, y])
    except RuntimeError as e:
        ruim = True
        print("[ARKIDIA] REPROVADO", t.nome, e)
sys.exit(int(ruim))
