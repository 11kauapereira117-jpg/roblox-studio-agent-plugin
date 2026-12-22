"""Grava personagens e cenarios da direcao artistica como .blend reutilizaveis (colecoes marcadas como asset).

blender -b --python-exit-code 1 -P salvar_kit.py -- --saida /abs"""
import argparse
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import figurino, pecas, quadros  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--saida", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
saida = os.path.abspath(a.saida)
os.makedirs(saida, exist_ok=True)


def novo():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pecas.limpar()


def gravar(nome, blocos):
    for b in blocos:
        if isinstance(b, bpy.types.Collection):
            b.asset_mark()
    arq = os.path.join(saida, nome + ".blend")
    bpy.data.libraries.write(arq, set(blocos), fake_user=True, compress=True)
    antes = {b.name for b in blocos if isinstance(b, bpy.types.Collection)}
    with bpy.data.libraries.load(arq) as (de, _):         # confere que o arquivo reabre com tudo
        if not antes <= set(de.collections):
            raise RuntimeError(f"{arq} incompleto")
    print("[ARKIDIA] kit", nome, os.path.getsize(arq) // 1024, "KB")


for nome, ficha in figurino.FICHAS.items():
    novo()
    p = figurino.Personagem(ficha)
    for e in ("alegre", "pavor", "triste", "consolo"):    # todas as expressoes; so a primeira fica visivel
        p.rosto(e)
        sub = bpy.data.collections.new(f"{nome}_{e}")
        p.col.children.link(sub)
        for o in p.rostos[e]:
            p.col.objects.unlink(o)
            sub.objects.link(o)
        sub.hide_render = sub.hide_viewport = e != "alegre"
    gravar(nome, [p.col])
novo()
k = pecas.Kit("MONSTRO")
quadros.monstro(k, (0, 0, 0), 0)
bpy.ops.file.pack_all()
gravar("MONSTRO", [k.col])
for nome, fn in quadros.QUADROS.items():
    novo()
    fn()
    bpy.ops.file.pack_all()
    fora = {"LEO", "HELENA"}
    gravar("CENARIO_" + nome, [c for c in bpy.context.scene.collection.children if c.name not in fora] + [bpy.context.scene.world])
