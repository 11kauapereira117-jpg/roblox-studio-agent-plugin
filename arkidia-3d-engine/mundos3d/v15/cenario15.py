"""Leva para o WORLDS 3D um cenario inteiro da biblioteca do motor Blender (feira, floresta, castelo, vila, escola, hospital...), sem mudar aquele motor.
blender -b --factory-startup --python-exit-code 1 -P cenario15.py -- PASTA feira_dia floresta_dia ...     cada um vira PASTA/S_feira_dia.glb
Na cena: iniciar([..., "S_feira_dia"]) e cena(["S_feira_dia"]). Chao em y = .062; frente do Blender (-y) vira +z."""
import json, os, sys, time
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A + "/../.."]
import bpy, numpy as np
from arkidia import kits, malha, tinta, episodio, reinos
LADO = 512                                                                 # textura maior que isto nao aparece no celular
malha.LEVE = "rico"; chapado0 = tinta.chapado


def lisa(m):
    """Cor unica de qualquer material que nao seja pintado (vidro, luz e brilho inclusive)."""
    c = chapado0(m)
    if c or m is None: return c
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if p and p.inputs["Emission Strength"].default_value: return tuple(p.inputs["Emission Color"].default_value)
    e = next((n for n in m.node_tree.nodes if n.type == 'EMISSION'), None) if m.node_tree else None
    return tuple(e.inputs[0].default_value) if e else tuple(p.inputs["Base Color"].default_value) if p else tuple(m.diffuse_color)


def aceso():
    m = bpy.data.materials.get("aceso") or bpy.data.materials.new("aceso"); m.use_nodes = True; return m


def mapa(L, arq):
    """Chao livre em celulas de 20 cm, nas coordenadas da cena (x, z = -y): 1 = algo entre 10 e 70 cm, 2 = ate 1,8 m, 4 = ate 3 m. Figurante, ator e camera usam."""
    x0, z0, w, h, P = -14.0, -28.0, 140, 220, .2; g = np.zeros((h, w), np.uint8); r = np.random.default_rng(1)
    for o in L:
        d = o.data; v = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", v); v = v.reshape(-1, 3); t = np.empty(len(d.loop_triangles) * 3, np.int32); d.loop_triangles.foreach_get("vertices", t); T = v[t.reshape(-1, 3)]
        T = T[(T[:, :, 2].max(1) > .10) & (T[:, :, 2].min(1) < 3) & (T[:, :, 0].max(1) > x0) & (T[:, :, 0].min(1) < -x0) & (-T[:, :, 1].min(1) > z0) & (-T[:, :, 1].max(1) < z0 + h * P)]
        if not len(T): continue
        lado = np.linalg.norm(np.stack([T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], T[:, 2] - T[:, 1]]), axis=2).max(0); n = np.clip((lado / .10) ** 2, 3, 40000).astype(int); i = np.repeat(np.arange(len(T)), n); a, b = r.random((2, len(i))); k = a + b > 1; a[k], b[k] = 1 - a[k], 1 - b[k]
        p = T[i, 0] + a[:, None] * (T[i, 1] - T[i, 0]) + b[:, None] * (T[i, 2] - T[i, 0]); c, l = ((p[:, 0] - x0) / P).astype(int), ((-p[:, 1] - z0) / P).astype(int); q = (c >= 0) & (c < w) & (l >= 0) & (l < h)
        for bit, za, zb in ((1, .10, .70), (2, .70, 1.8), (4, 1.8, 3.0)): f = q & (p[:, 2] > za) & (p[:, 2] <= zb); np.bitwise_or.at(g, (l[f], c[f]), bit)
    os.makedirs(os.path.dirname(arq), exist_ok=True); json.dump(dict(x0=x0, z0=z0, passo=P, linhas=["".join(map(str, l)) for l in g]), open(arq, "w")); return round(float((g & 3 == 0).mean()) * 100)


def fazer(nome, saida):
    t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); kits.limpar(); tinta.chapado = chapado0
    cen, hora = nome.rsplit("_", 1); getattr(reinos, "RICOS", {}).get(cen, episodio.CENARIOS.get(cen))(hora); bpy.context.view_layer.update()
    tinta.chapado = lambda m: None if kits.e_arte(m) else lisa(m); g = {}; tinta.material(); aceso(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); fora = 0
    for o in list(bpy.context.scene.objects):
        if o.type not in ("MESH", "CURVE", "FONT", "SURFACE", "META") or o.hide_render: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        if me is None or not len(me.polygons): fora += 1; continue
        mats = [q.material for q in o.material_slots] or [None]                # do objeto original: a copia avaliada some e derruba o Blender
        if any(m is None for m in mats): fora += 1; ev.to_mesh_clear(); continue
        M = ev.matrix_world.copy(); novos = kits.preparar(me, o, mats, M); novos = [aceso() if m.name.startswith("luz") else n for m, n in zip(mats, novos)]
        kits.juntar(g, me, novos, M, 26.0); ev.to_mesh_clear()
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
    L = [kits.unir(m, ps, i) for i, (m, ps) in enumerate(g.values())]; tri = 0
    for i, o in enumerate(L):
        o.name = o.data.name = f"S_{nome}__{i}"; o.select_set(True); a = o.data.color_attributes["cor"]; c = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get("color", c); c = np.clip(c, 0, 1)
        a.data.foreach_set("color", np.where(np.arange(len(c)) % 4 == 3, 1, c ** (1 / 2.1))); o.data.color_attributes.active_color = a; o.data.calc_loop_triangles(); tri += len(o.data.loop_triangles)
    livre = mapa(L, f"{A}/mapas/S_{nome}.json")
    for im in bpy.data.images:
        if max(im.size) > LADO: im.scale(*[max(1, round(x * LADO / max(im.size))) for x in im.size]); im.pack()
    bpy.ops.export_scene.gltf(filepath=f"{saida}/S_{nome}.glb", export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False, export_yup=True, export_image_format="WEBP", export_image_quality=82)
    print("CENARIO", nome, len(L), "malhas", tri, "triangulos", os.path.getsize(f"{saida}/S_{nome}.glb") >> 10, "KB", fora, "fora", livre, "% de chao livre", round(time.time() - t, 1), "s", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(a[0], exist_ok=True)
    for n in a[1:]: fazer(n, a[0])
