"""blender -b --factory-startup --python-exit-code 1 -P assar.py -- cozinha|avenida PASTA dia,tarde [lado] [amostras]  (copia da V2 com lugares ao ar livre)
Exporta NOME.glb (com o segundo mapa) e NOME_HORA.png: a luz que rebate no ambiente, sem o sol direto."""
import bpy, sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lugares, lugares2, moveis as M
a = sys.argv[sys.argv.index("--") + 1:]; nome, sai, horas = a[0], a[1], a[2].split(","); L = int(a[3]) if len(a) > 3 else 2048; N = int(a[4]) if len(a) > 4 else 96; t0 = time.time()
# sol: rotacao do Godot (x, y), cor, forca | ceu: cor, forca
HORAS = {"dia": ((-.62, 2.72), "FFE9C4", 3.4, "BFD9F2", 2.6, 14, "FFF1DC", 95), "tarde": ((-.36, 2.60), "FFB066", 3.4, "D9B6C4", 1.5, 34, "FFD9C0", 52)}
bpy.ops.wm.read_factory_settings(use_empty=True); getattr(lugares, nome)(); C = bpy.context
def junta(l, nome_):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in l]; C.view_layer.objects.active = l[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); C.object.name = nome_; return C.object
if M.FORA: junta(M.FORA, "fora")
o = junta(M.PECAS, "dentro")
me = o.data; [me.uv_layers.remove(u) for u in list(me.uv_layers)]; me.uv_layers.new(name="a"); me.uv_layers.new(name="luz"); me.uv_layers.active_index = 1
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0012, area_weight=.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT"); print("pecas", len(M.PECAS), "faces", len(me.polygons), round(time.time() - t0, 1), "s")
im = bpy.data.images.new("luz", L, L, float_buffer=True)
for s in o.material_slots: n = s.material.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; s.material.node_tree.nodes.active = n
sc = C.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = N; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 5; sc.render.bake.margin = 6; sc.cycles.use_denoising = False
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; fundo = w.node_tree.nodes["Background"]; sl = bpy.data.lights.new("sol", "SUN"); so = bpy.data.objects.new("sol", sl); C.collection.objects.link(so); sl.angle = .03
al = bpy.data.lights.new("enche", "AREA"); ao = bpy.data.objects.new("enche", al); C.collection.objects.link(ao); al.shape = "RECTANGLE"; al.size, al.size_y = 5.6, 4.2; ao.location = (0, -.15, 2.70)      # enchimento suave: teto claro, como em estudio
import numpy as np
EX = []
for p_, a_, b_, w_ in M.LUZES: l_ = bpy.data.lights.new("extra", "AREA"); ob = bpy.data.objects.new("extra", l_); C.collection.objects.link(ob); l_.shape = "RECTANGLE"; l_.size, l_.size_y = a_, b_; ob.location = M.V(*p_); EX.append((l_, w_))
from mathutils import Matrix, Euler
def assa(filtro): bpy.ops.object.bake(type="DIFFUSE", pass_filter=filtro, use_clear=True); p = np.empty(L * L * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(L, L, 4)[..., :3].copy()
RUA = {"dia": ((-.86, 2.45), "FFEBCB", 3.2, "BFDCF6", 1.15, 0, "FFF1DC", 0), "tarde": ((-.50, 2.36), "FFB066", 3.2, "D8B4B8", .95, 0, "FFD9C0", 0)}      # ao ar livre: so ceu e sol
if nome in ("avenida", "quintal"): HORAS = RUA
for h in horas:
    r, cs, fs, cc, fc, ab, ca, fa = HORAS[h]; G = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); so.rotation_euler = (G @ (Matrix.Rotation(r[1], 3, "Y") @ Matrix.Rotation(r[0], 3, "X"))).to_euler(); sl.color = M.lin(cs)[:3]; sl.energy = fs; fundo.inputs[0].default_value = M.lin(cc); fundo.inputs[1].default_value = fc
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION": n.inputs[1].default_value = ab
    al.color = M.lin(ca)[:3]; al.energy = fa; sl.energy = 0; [(setattr(l_, 'energy', w_ * fa / 95), setattr(l_, 'color', M.lin(ca)[:3])) for l_, w_ in EX]; x = assa({"DIRECT", "INDIRECT"}); al.energy = 0; sl.energy = fs; [setattr(l_, 'energy', 0) for l_, w_ in EX]; fundo.inputs[1].default_value = 0;
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION": n.inputs[1].default_value = 0
    x += assa({"INDIRECT"}); np.save(f"{sai}/{nome}_{h}.npy", x[::-1]); print(h, "luz media", x.mean((0, 1)), round(time.time() - t0, 1), "s")
for m in bpy.data.materials: [m.node_tree.nodes.remove(n) for n in list(m.node_tree.nodes) if n.type == "TEX_IMAGE"]
bpy.ops.export_scene.gltf(filepath=f"{sai}/{nome}.glb", use_selection=False, export_yup=True, export_apply=True, export_lights=False, export_cameras=False); print("total", round(time.time() - t0, 1), "s")
