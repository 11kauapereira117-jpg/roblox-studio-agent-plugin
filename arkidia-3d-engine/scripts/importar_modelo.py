"""Importa o glTF/GLB baixado, verifica e salva um .blend reutilizavel com previas.

blender -b --python-exit-code 1 -P importar_modelo.py -- --saida /abs
Le /abs/ficha.json; grava modelo.blend, previa_*.png e relatorio.json. Requer python3-numpy.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia import estudio  # noqa: E402
from arkidia.modelo import enquadrar, limites  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--saida", required=True)
ap.add_argument("--amostras", type=int, default=48)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
saida = os.path.abspath(a.saida)
ficha = json.load(open(os.path.join(saida, "ficha.json"), encoding="utf-8"))
R15 = ("head uppertorso lowertorso leftupperarm leftlowerarm lefthand rightupperarm rightlowerarm righthand "
       "leftupperleg leftlowerleg leftfoot rightupperleg rightlowerleg rightfoot").split()

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=ficha["arquivo"])
objs = [o for o in cena.objects]
auxiliares = {pb.custom_shape for o in objs if o.type == 'ARMATURE' for pb in o.pose.bones if pb.custom_shape}
for o in auxiliares:            # formas de osso criadas pelo importador: nao fazem parte do modelo
    o.hide_render = True
objs = [o for o in objs if o not in auxiliares]
malhas = [o for o in objs if o.type == 'MESH']
rigs = [o for o in objs if o.type == 'ARMATURE']
graves, avisos = [], []
if not malhas:
    graves.append("nenhuma malha importada")


# ---- Geometria
geo = {"triangulos": 0, "faces_degeneradas": 0, "vertices_soltos": 0, "arestas_nao_manifold": 0, "sem_material": 0}
for o in malhas:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    geo["triangulos"] += sum(len(f.verts) - 2 for f in bm.faces)
    geo["faces_degeneradas"] += sum(f.calc_area() < 1e-12 for f in bm.faces)
    geo["vertices_soltos"] += sum(not v.link_faces for v in bm.verts)
    geo["arestas_nao_manifold"] += sum(len(e.link_faces) > 2 for e in bm.edges)
    bm.free()
    geo["sem_material"] += not any(o.data.materials)
    if any(not math.isfinite(c) for v in o.data.vertices for c in v.co):
        graves.append(f"{o.name}: coordenadas invalidas")
    if o.matrix_world.determinant() < 0:
        avisos.append(f"{o.name}: escala negativa (normais podem inverter)")
for k in ("faces_degeneradas", "vertices_soltos", "arestas_nao_manifold", "sem_material"):
    if geo[k]:
        avisos.append(f"{k}: {geo[k]}")

# ---- Texturas
imagens = [i for i in bpy.data.images if i.source == 'FILE']
sem_dados = [i.name for i in imagens if not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
if sem_dados:
    graves.append(f"texturas ausentes: {sem_dados}")

# ---- Articulacao
art = {"esqueletos": len(rigs), "ossos": sum(len(r.data.bones) for r in rigs), "vertices_sem_peso": 0,
       "partes_r15": 0}
for o in malhas:
    mod = next((m for m in o.modifiers if m.type == 'ARMATURE'), None)
    if mod:
        if mod.object is None:
            graves.append(f"{o.name}: modificador sem esqueleto")
            continue
        ossos = {b.name for b in mod.object.data.bones}
        validos = {g.index for g in o.vertex_groups if g.name in ossos}
        art["vertices_sem_peso"] += sum(sum(g.weight for g in v.groups if g.group in validos) < 1e-3
                                        for v in o.data.vertices)
if art["vertices_sem_peso"]:
    avisos.append(f"vertices sem peso: {art['vertices_sem_peso']}")
nomes = {"".join(c for c in n.lower() if c.isalpha()) for n in
         [b.name for r in rigs for b in r.data.bones] + [o.name for o in objs]}
art["partes_r15"] = sum(any(n.startswith(p) for n in nomes) for p in R15)
if ficha["categoria"] in ("personagem", "zumbi", "monstro", "criatura") and not rigs:
    avisos.append("sem esqueleto: so pode ser animado como peca rigida ou apos rigging")

# ---- Animacoes: cada uma deve carregar, mover e manter a malha sob controle
base0, base1 = limites(malhas) if malhas else (Vector(), Vector((1, 1, 1)))
diag = max((base1 - base0).length, 1e-6)
animacoes = []
for ac in list(bpy.data.actions):
    ini, fim = ac.frame_range
    alvos = []
    for o in objs:
        ad = o.animation_data
        if not ad:
            continue
        donos = [s.action_slot for t in ad.nla_tracks for s in t.strips if s.action == ac]
        if ad.action == ac or donos:
            alvos.append((o, ad.action, ad.action_slot, donos[0] if donos else ad.action_slot))
    mudos = []
    for o, _, _, slot in alvos:
        for t in o.animation_data.nla_tracks:
            mudos.append((t, t.mute))
            t.mute = True
        o.animation_data.action = ac
        if slot:
            o.animation_data.action_slot = slot
    move, pior = 0.0, 0.0
    ref = None
    for i in range(5):
        cena.frame_set(int(ini + (fim - ini) * i / 4))
        pose = [(r.matrix_world @ b.head).copy() for r in rigs for b in r.pose.bones] or \
               [o.matrix_world.translation.copy() for o in malhas]
        pose += [o.matrix_world @ Vector(o.bound_box[6]) for o in malhas]
        ref = ref or pose
        move = max(move, max((p - q).length for p, q in zip(pose, ref)) / diag)
        l0, l1 = limites(malhas)
        pior = max(pior, (l1 - l0).length / diag)
    for o, ant, slot, _ in alvos:
        o.animation_data.action = ant
        if ant and slot:
            o.animation_data.action_slot = slot
    for t, m in mudos:
        t.mute = m
    animacoes.append({"nome": ac.name, "frames": [round(ini), round(fim)], "move": move > 1e-3, "alvos": len(alvos)})
    if not alvos:
        avisos.append(f"animacao sem alvo: {ac.name}")
    elif not math.isfinite(pior) or pior > 6:
        avisos.append(f"animacao {ac.name} deforma demais ({pior:.1f}x)")
    ac.use_fake_user = True
cena.frame_set(0)

if ficha.get("animacoes") and not animacoes:
    graves.append(f"o Sketchfab informa {ficha['animacoes']} animacoes, nenhuma importada")

# ---- Colecao reutilizavel, com a atribuicao dentro do arquivo
col = bpy.data.collections.new(ficha["nome"][:60])
cena.collection.children.link(col)
for o in objs:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
for k in ("uid", "autor", "link", "licenca", "licenca_url"):
    col[k] = ficha[k]
col.asset_mark()
bpy.data.texts.new("CREDITOS").write(f"{ficha['nome']} por {ficha['autor']}\n{ficha['link']}\n{ficha['licenca']} "
                                    f"{ficha['licenca_url']}\nvia Sketchfab\n")
bpy.ops.file.pack_all()
blend = os.path.join(saida, "modelo.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

# ---- Previas (so para as fotos: o modelo salvo mantem escala e posicao originais)
previas = []
if malhas:
    enquadrar(objs, *limites(malhas))
    cam = estudio.montar(a.amostras)
    for nome, az in (("frente", -25), ("costas", 155)):
        arq = os.path.join(saida, f"previa_{nome}.png")
        estudio.foto(cam, arq, (480, 640), az, (0, 0, .85), 6.0)
        previas.append(arq)

faltando = [p for p in [blend, *previas] if not os.path.isfile(p) or os.path.getsize(p) < 1000]
if faltando:
    graves.append(f"arquivos nao gerados: {faltando}")
rel = {"aprovado": not graves, "graves": graves, "avisos": avisos, "altura_m": round((base1 - base0).z, 3),
       "geometria": geo, "texturas": len(imagens), "materiais": len([m for m in bpy.data.materials if m.users]),
       "articulacao": art, "animacoes": animacoes}
json.dump(rel, open(os.path.join(saida, "relatorio.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("[ARKIDIA] relatorio", json.dumps(rel, ensure_ascii=False))
if graves:
    raise SystemExit(1)
