"""Teste de 5 s: menino segura o despertador, ele dispara, susto. blender -b -P susto5.py -- PASTA "quadros"|a-b[:passo] [escala] [amostras]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sala import *
A = sys.argv[sys.argv.index("--") + 1:]; SAI = A[0]; FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, 149
sala(); luz()
B = Boneco("nino", "E8B48E", "E3A93C", "5C86B4", "7A4A34", "A6502B"); r = vazio("relogio", (0, -.56, 1.30)); mt, pt = despertador(r)
for l, g in (("E", 1), ("D", -1)): m = B.alvo["mao" + l]; m.parent = r; m.location = (g * .345, -.02, -.02); B.alvo["maoP" + l].location = (g * 1.9, .7, .5)
T0, T1, T2, T3 = 0, 40, 72, 114                                                  # cortes: calmo / dispara (close) / pulo / rosto   (1,3 s cada, ritmo da referencia)
S = 47                                                                          # quadro em que dispara
# calmo: olha o relogio, inclina a cabeca, sorri
B.rosto_em(0, "sorri", olha=(.0, -.014), sob=(.0, 0)); B.osso(0, "cabeca", (12, 0, 5)); B.osso(0, "tronco", (3, 0, 0), esc=(1, 1, 1)); B.osso(0, "quadril", loc=(0, 0, 0)); poe(r, 0, (0, -.58, 1.24), (-14, 0, 0)); poe(r, 8, (0, -.58, 1.27), (-10, 0, -4))
B.osso(12, "cabeca", (10, 0, -9)); B.rosto_em(24, "sorri", "piscada", olha=(0, -.014)); B.rosto_em(28, "sorri", olha=(.004, -.014), sob=(.012, .1)); B.osso(27, "cabeca", (13, 0, -7)); poe(r, 27, (0, -.58, 1.29), (-13, 0, 5))
# dispara: treme, olhos abrem um instante antes do corpo
for f in range(S, 150): k = 1 if f < 116 else .55; a = (1 if f % 2 else -1) * k; poe(mt, f, rot=(0, 26 * a, 0))
B.rosto_em(S + 3, "oh", olha=(0, -.012), sob=(.030, .12), tam=1.25); B.osso(S + 3, "cabeca", (13, 0, -7)); B.osso(S + 9, "cabeca", (2, 0, 0)); B.osso(S + 3, "tronco", (3, 0, 0)); B.osso(S + 10, "tronco", (-5, 0, 0))
base = {S: (0, -.58, 1.29)}
# pulo: abaixa 3 quadros, sobe rapido, segura a pose, assenta
P = T2
B.osso(P - 1, "quadril", loc=(0, 0, 0)); B.osso(P + 4, "quadril", loc=(0, -.13, 0)); B.osso(P + 11, "quadril", loc=(0, .30, -.10)); B.osso(P + 19, "quadril", loc=(0, -.10, -.06)); B.osso(P + 25, "quadril", loc=(0, -.03, -.05))
B.osso(P, "tronco", (-5, 0, 0)); B.osso(P + 4, "tronco", (9, 0, 0)); B.osso(P + 11, "tronco", (-15, 0, 0)); B.osso(P + 20, "tronco", (-10, 0, 0)); B.osso(P, "cabeca", (4, 0, 0)); B.osso(P + 4, "cabeca", (12, 0, 0)); B.osso(P + 11, "cabeca", (-9, 0, 9)); B.osso(P + 21, "cabeca", (4, 0, 7))
for l, g in (("E", 1), ("D", -1)):
    p = B.alvo["pe" + l]; poe(p, P + 5, (g * .255, 0, .10)); poe(p, P + 11, (g * .40, .10, .36)); poe(p, P + 18, (g * .33, .06, .10)); poe(p, P + 36, (g * .33, .06, .10)); q = B.alvo["mao" + l]; poe(q, P + 4, (g * .345, -.02, -.02)); poe(q, T3 - 1, (g * .345, -.02, -.02) if l == "D" else (1.60, .10, .74)); poe(q, T3, (g * .345, -.02, -.02))
poe(B.alvo["maoE"], P + 11, (1.62, .16, .76))
B.rosto_em(P + 4, "oh", "aberto", sob=(.026, .1), tam=1.2); B.rosto_em(P + 6, "grito", sob=(.044, .14), tam=1.32); B.rosto_em(P + 34, "grito", sob=(.040, .14), tam=1.25)
C = {S: (0, -.58, 1.29), P: (0, -.58, 1.29), P + 4: (0, -.57, 1.13), P + 11: (-.66, -.46, 1.62), P + 20: (-.64, -.48, 1.42), T3 - 1: (-.64, -.48, 1.43)}
# rosto: abraca o relogio, boca torta, olha de lado para a camera, pisca
B.rosto_em(T3, "torta", sob=(.022, .30), olha=(0, -.012), tam=1.08); B.osso(T3 - 1, "tronco", (-10, 0, 0)); B.osso(T3, "tronco", (0, 0, 0)); B.osso(T3 - 1, "cabeca", (4, 0, 7)); B.osso(T3, "cabeca", (10, 0, 8)); B.osso(T3 - 1, "quadril", loc=(0, -.03, -.05)); B.osso(T3, "quadril", loc=(0, 0, 0)); C.update({T3: (0, -.56, 1.34), 149: (0, -.55, 1.36)})
B.osso(T3 + 12, "cabeca", (10, 0, 8)); B.osso(T3 + 18, "cabeca", (-1, 0, -8)); B.rosto_em(T3 + 14, "torta", "piscada", sob=(.02, .3)); B.rosto_em(T3 + 17, "sorri", sob=(.020, .30), olha=(0, .004), tam=1.05); B.osso(T3 + 34, "cabeca", (0, 0, -9))
import random; random.seed(2); ks = sorted(C)
for f in range(S, 150):                                                         # o tremor do despertador soma ao caminho (rapido e suave)
    i = max(k for k in ks if k <= f); j = min([k for k in ks if k > f] or [i]); u = (f - i) / (j - i) if j > i else 0; e = 1 - (1 - u) ** 4; q = [a + (b - a) * e for a, b in zip(C[i], C[j])]; k = .012 if f < T3 else .005; s_ = 1 if f % 2 else -1; poe(r, f, (q[0] + k * s_, q[1], q[2] + k * .6 * random.uniform(-1, 1)), (-12 if f < P + 4 else -4, k * 260 * s_, 0))
poe(r, S - 1, (0, -.58, 1.29), (-13, 0, 5))
obs = list(bpy.data.objects); curvas(obs, troca=(r, mt)); [curvas([o], "CONSTANT") for o in ()]
def cam(n, f, p0, p1, a0, a1, lente, foco, fst):
    c = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); c.lens = lente; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.dof.use_dof = True; c.dof.aperture_fstop = fst; fo = vazio("foco" + n, foco); c.dof.focus_object = fo; o["foco"] = fo.name
    for ff, p, a in ((f[0], p0, a0), (f[1], p1, a1)): o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); o.keyframe_insert("location", frame=ff); o.keyframe_insert("rotation_euler", frame=ff)
    curvas([o], "LINEAR"); m = sc.timeline_markers.new(n, frame=f[0]); m.camera = o; return o
CAM = [cam("c1", (T0, T1), (.55, -5.0, 1.95), (.50, -4.75, 1.93), (0, 0, 1.52), (0, 0, 1.54), 48, (0, -.4, 1.6), .35), cam("c2", (T1, T2), (.16, -2.55, 1.98), (.12, -2.40, 1.96), (0, -.2, 1.62), (0, -.2, 1.64), 42, (0, -.66, 1.3), .10), cam("c3", (T2, T3), (-.85, -3.95, .72), (-.80, -3.75, .72), (-.02, 0, 1.32), (-.02, 0, 1.34), 31, (0, -.4, 1.7), .5), cam("c4", (T3, 149), (-.42, -3.1, 1.95), (-.36, -2.85, 1.96), (0, 0, 1.86), (0, 0, 1.90), 48, (0, -.35, 2.1), .42)]
fo = bpy.data.objects[CAM[1]["foco"]]; poe(fo, S, (0, -.66, 1.3)); poe(fo, S + 7, (0, -.36, 2.1)); curvas([fo])       # no close o foco passa do relogio para o susto no rosto
s = sc; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = int(A[3]) if len(A) > 3 else 24; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.render.use_persistent_data = True; s.cycles.seed = 3
s.render.resolution_x, s.render.resolution_y = 1080, 1920; s.render.resolution_percentage = int(100 * float(A[2] if len(A) > 2 else 1)); s.render.image_settings.file_format = "PNG"; s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("NT", 1))
if SAI.endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI)); sys.exit()
import time; os.makedirs(SAI, exist_ok=True); L = [int(x) for x in A[1].split()] if " " in A[1] or A[1].isdigit() else (lambda a, p: range(a[0], a[1] + 1, p))([int(x) for x in A[1].split(":")[0].split("-")], int((A[1] + ":1").split(":")[1])); T = time.time(); n = 0
for f in L:
    arq = f"{os.path.abspath(SAI)}/{f:05d}.png"
    if os.path.exists(arq): continue
    s.frame_set(f); s.camera = CAM[(f >= T1) + (f >= T2) + (f >= T3)]; s.render.filepath = arq; bpy.ops.render.render(write_still=True); n += 1
print("FILMOU", n, "quadros", round((time.time() - T) / max(1, n), 2), "s/quadro")
