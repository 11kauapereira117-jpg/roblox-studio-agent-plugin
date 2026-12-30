"""Teste de 5 s: maos fechadas, revela o relogio, susto, desconfia. blender -b -P susto5.py -- PASTA|confere "quadros"|a-b[:passo] [escala] [amostras]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sala import *; from pegada import dobra, CY
A = sys.argv[sys.argv.index("--") + 1:]; SAI = A[0]; FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, 149
sala(); luz()
B = Boneco("nino", "E8B48E", "E3A93C", "4568A8", "7A4A34", "A6502B"); K = B.alvo["maoD"]; r = vazio("relogio", (0, CY, PT + RR), K); r.rotation_euler = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1))).to_euler(); mt = despertador(r)     # o relogio mora na palma direita
T1, T2, T3 = 36, 72, 102
ga, gb = dobra(RR)
def D_(f, c, F=(.95, -.25, 0), N=(0, 0, 1)): F = Vector(F).normalized(); N = Vector(N); N = (N - F * N.dot(F)).normalized(); B.pega(f, "D", Vector(c) - N * (PT + RR) - F * (CY - PL / 2), F, N)      # c = centro do relogio
def E_(f, p, F, N): B.pega(f, "E", p, F, N)
def T_(f, tr=None, ca=None, qu=None): tr is not None and B.osso(f, "tronco", tr); ca is not None and B.osso(f, "cabeca", ca); qu is not None and B.osso(f, "quadril", loc=qu)
def cl(f, e, d): B.osso(f, "clavE", (0, 0, e)); B.osso(f, "clavD", (0, 0, -d))
B.dedos(0, "D", ga, gb, (66, 34, 24)); NC = (0, .71, .704); FC = (.942, -.241, .233); TC = Vector(FC).cross(Vector(NC)).normalized(); cob = dict(F=Vector((-.95, .10, .02)) - TC * .20, N=-TC)      # maos em concha: uma embaixo, outra por cima
def polo(f, e, d): poe(B.alvo["maoPE"], f, (e[0], e[1], e[2])); poe(B.alvo["maoPD"], f, (-d[0], d[1], d[2]))      # para onde aponta cada cotovelo
polo(0, (2.0, -1.0, .40), (1.25, -1.16, -1.0)); polo(50, (2.0, -1.0, .40), (1.25, -1.16, -1.0)); polo(64, (1.7, -1.0, -.6), (1.25, -.9, -1.2)); polo(77, (1.7, -1.0, -.6), (1.25, -.9, -1.2)); polo(84, (2.0, -.8, -.4), (1.4, -.9, -1.0)); polo(101, (2.0, -.8, -.4), (1.4, -.9, -1.0)); polo(102, (2.2, -.5, .1), (1.6, -.9, -.8)); polo(108, (2.2, -.5, .1), (1.6, -.9, -.8)); polo(118, (2.2, -.5, .1), (1.6, -.8, -.9))
# 1. maos fechadas no peito, corpo inclinado, olhar nas maos
C0 = Vector((-.005, -.592, 1.340)); CB = TC * .250 + Vector(NC) * .092 + Vector((.062, 0, 0))
T_(0, (9, 4, 0), (13, -4, 5), (0, -.02, 0)); T_(20, (10.5, 5, 0), (16, -6, 7), (0, -.03, 0)); T_(35, (9.5, 4, 0), (14, -5, 6), (0, -.02, 0)); cl(0, 0, 0); cl(18, 2, 2); cl(35, 0, 0)
for f, dz in ((0, 0), (18, .018), (35, .004)): c = C0 + Vector((0, 0, dz)); D_(f, c, FC, NC); E_(f, c + CB, **cob)
B.dedos(0, "E", 28, 52, (20, 30, 0)); B.rosto_em(0, "sorri", olha=(0, -.016), sob=(-.004, 0)); B.rosto_em(16, "sorri", "piscada", olha=(0, -.016)); B.rosto_em(20, "sorri", olha=(0, -.016), sob=(.002, .05))
# 2. antecipa apertando, abre devagar e revela; sobrancelhas sobem
C1 = Vector((-.09, -.60, 1.47)); D_(40, C0 + Vector((0, .01, -.012)), FC, NC); D_(50, C0 + Vector((-.01, 0, .02)), FC, (0, .55, .83)); E_(40, C0 + CB + Vector((0, .01, -.012)) + TC * .004, **cob); D_(63, C1 + Vector((0, 0, .012))); D_(69, C1); D_(71, C1)
E_(52, C0 + CB + Vector((.13, -.06, .05)), (-.85, -.15, .30), (-.25, .70, -.55)); E_(65, (.44, -.54, 1.36), (-.10, -.88, .40), (-.72, .32, .60)); E_(70, (.46, -.53, 1.32), (-.12, -.90, .34), (-.70, .30, .62)); E_(71, (.46, -.53, 1.32), (-.12, -.90, .34), (-.70, .30, .62))
B.dedos(40, "E", 30, 54, (20, 30, 0)); B.dedos(63, "E", 6, 10, (4, 8, 0), 7); B.dedos(70, "E", 12, 16, (8, 12, 0), 6)
T_(40, (11, 5, 0), (16, -5, 6)); T_(63, (6, 2, 0), (15, -9, -4)); T_(69, (7, 2, 0), (16, -8, -3)); T_(72, (7, 2, 0), (16, -8, -3), (0, -.02, 0)); cl(40, 0, 0); cl(58, 3, 2); cl(70, 0, 0)
B.rosto_em(42, "sorri", "piscada", olha=(0, -.014)); B.rosto_em(45, "sorri", olha=(-.004, -.014)); B.rosto_em(57, "oh", olha=(-.005, -.013), sob=(.020, .06), tam=1.10); B.rosto_em(62, "oh", olha=(-.005, -.013), sob=(.032, .12), tam=1.16)
# 3. toca: encolhe 3 quadros, recua tronco e cabeca, passa do ponto e assenta
C2 = Vector((-.45, -.65, 1.505)); D_(74, C1); D_(77, C1 + Vector((.02, .02, -.05))); D_(84, C2 + Vector((-.01, .05, .03)), (.88, -.42, .08), (0, .05, 1)); D_(91, C2, (.88, -.40, .10)); D_(101, C2 + Vector((0, 0, .006)), (.88, -.40, .10))
E_(77, (.44, -.50, 1.28), (-.12, -.85, .45), (-.70, .30, .60)); E_(84, (.60, -.42, 1.97), (.28, -.05, 1), (-.12, -1, -.05)); E_(91, (.66, -.41, 1.91), (.24, -.08, 1), (-.12, -1, -.08)); E_(101, (.66, -.41, 1.92), (.24, -.08, 1), (-.12, -1, -.08))
B.dedos(76, "E", 24, 24, (14, 16, 0), 2); B.dedos(83, "E", 0, 2, (-4, 0, 0), 13); B.dedos(91, "E", 5, 7, (2, 4, 0), 11)
T_(74, (7, 2, 0), (16, -8, -3), (0, -.02, 0)); T_(77, (12, 2, 0), (20, -6, -2), (0, -.09, 0)); T_(84, (-17, -5, 0), (-11, 8, 8), (0, .03, .05)); T_(91, (-12, -4, 0), (-3, 9, 6), (0, -.03, .035)); T_(96, (-12.2, -4, 0), (-5, 6, 8), (0, -.028, .035)); T_(101, (-12.5, -4, 0), (-4, 9, 6), (0, -.028, .035)); cl(77, -2, -2); cl(84, 12, 9); cl(91, 8, 6); cl(101, 8, 6)
for l, g in (("E", 1), ("D", -1)): p = B.alvo["pe" + l]; poe(p, 77, (g * .255, 0, .10)); poe(p, 80, (g * .29, .06 if l == "E" else .14, .17 if l == "D" else .11)); poe(p, 84, (g * .33, .02 if l == "E" else .20, .10)); poe(p, 101, (g * .33, .02 if l == "E" else .20, .10)); poe(p, 102, (g * .30, 0, .10))
B.rosto_em(74, "oh", olha=(-.006, -.010), sob=(.036, .14), tam=1.28); B.rosto_em(79, "grito", olha=(-.008, -.004), sob=(.046, .14), tam=1.34); B.rosto_em(94, "grito", olha=(-.010, -.004), sob=(.040, .14), tam=1.26)
# 4. aproxima do rosto, desconfiado, pisca e olha para a camera
Q0 = Vector((-.11, -.685, 1.545)); Q1 = Vector((-.10, -.70, 1.66)); FQ = (.968, -.048, .247); F0 = (.95, -.08, .28)
D_(102, Q0, F0); D_(105, Q0 + Vector((0, 0, -.008)), F0); D_(118, Q1 + Vector((.01, 0, .018)), FQ); D_(125, Q1, FQ); D_(149, Q1 + Vector((0, 0, -.008)), FQ)
E_(102, (.70, -.28, .98), (-.10, -.75, -.60), (-.95, .10, .05)); E_(149, (.70, -.28, .985), (-.10, -.75, -.60), (-.95, .10, .05)); B.dedos(101, "E", 5, 7, (2, 4, 0), 11); B.dedos(102, "E", 24, 28, (14, 16, 0), 2)
T_(102, (3.5, 0, 0), (-3, 4, 2), (0, 0, 0)); T_(105, (2.5, 0, 0), (-5, 4, 1)); T_(118, (6, -2, 0), (13, -7, 8)); T_(125, (5, -2, 0), (11, -5, 7)); T_(130, (5, -2, 0), (12, -5, 7)); T_(139, (3, 0, 0), (0, 17, -6)); T_(145, (3, 0, 0), (2, 14, -5)); T_(149, (3, 0, 0), (2, 14, -5)); cl(102, 2, 2); cl(118, 0, 4); cl(134, 2, 5); cl(149, 0, 4)
de = dict(E=(.012, -.12), D=(-.012, -.30))
B.rosto_em(102, "torta", olha=(-.014, -.004), sob=(.020, .15), tam=1.10); B.rosto_em(112, "torta", olha=(-.018, -.006), sobs=de, tam=1.06, aperta=.72); B.rosto_em(131, "torta", "piscada", sob=(-.006, 0)); B.rosto_em(134, "torta", olha=(.012, .002), sobs=dict(E=(.034, .06), D=(-.012, -.26)), tam=1.06, aperta=.80)
for f in range(0, 150): u = .5 - .5 * cos(2 * pi * f / 62); B.osso(f, "tronco", esc=(1 + .010 * u, 1, 1 + .028 * u))                                # respira
# alarme: treme o relogio junto com a mao que segura
for f in range(T2, 150): k = (1 if f < T3 else .45); s_ = 1 if f % 2 else -1; poe(mt, f, rot=(0, 20 * s_, 0)); t = B.treme["D"]; poe(t, f, (.007 * k * s_, 0, .004 * k * (1 if f % 4 < 2 else -1)), (0, 2.6 * k * s_, 0))
poe(mt, 0, rot=(0, 0, 0)); poe(B.treme["D"], 0, (0, 0, 0), (0, 0, 0)); poe(mt, T2 - 1, rot=(0, 0, 0)); poe(B.treme["D"], T2 - 1, (0, 0, 0), (0, 0, 0))
def suaviza(ids, seco=()):                                                       # sai e chega suave; os cortes e o tremor sao secos
    for i in ids:
        if not i.animation_data or not i.animation_data.action: continue
        for ly in i.animation_data.action.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "CONSTANT" if i in seco or "hide" in fc.data_path or k.co.x in (T3 - 1,) else "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
rosto = [o for d in (B.olho, B.bri, B.fecho) for o in d.values()]
suaviza(list(bpy.data.objects), [mt, B.treme["D"]] + rosto)
def cam(n, f, p0, p1, a0, a1, lente, foco, fst):
    c = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); c.lens = lente; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.dof.use_dof = True; c.dof.aperture_fstop = fst; fo = vazio("foco" + n, foco); c.dof.focus_object = fo
    for ff, p, a in ((f[0], p0, a0), (f[1], p1, a1)): o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); o.keyframe_insert("location", frame=ff); o.keyframe_insert("rotation_euler", frame=ff)
    curvas([o], "LINEAR"); return o
CAM = [cam("c1", (0, T1), (.34, -2.35, 2.42), (.30, -2.15, 2.34), (-.01, -.40, 1.60), (-.01, -.40, 1.59), 42, (0, -.72, 1.45), .7),
       cam("c2", (T1, T2), (-.34, -1.98, 1.72), (-.30, -1.78, 1.70), (.02, -.35, 1.50), (.02, -.35, 1.51), 40, (-.08, -.60, 1.42), .45),
       cam("c3", (T2, T3), (-.62, -2.95, 1.02), (-.57, -2.74, 1.04), (.03, 0, 1.70), (.03, 0, 1.72), 34, (0, -.35, 1.8), .9),
       cam("c4", (T3, 149), (1.25, -2.45, 2.12), (1.12, -2.22, 2.11), (-.12, -.20, 1.98), (-.15, -.20, 1.97), 49, (0, -.36, 2.1), .7)]
def dentro(b, v):                                                                # conta entradas e saidas em 3 direcoes: certo mesmo em dobra de pano
    n = 0
    for r_ in ((.31, .17, .93), (-.82, .41, .39), (.23, -.95, .21)):
        r_ = Vector(r_).normalized(); p = v.copy(); w = 0
        for _ in range(40):
            h, nn, _i, _d = b.ray_cast(p, r_)
            if h is None: break
            w += 1 if nn.dot(r_) > 0 else -1; p = h + r_ * 1e-5
        n += w > 0
    return n >= 2
GANCHO = None
def confere(L):                                                                  # contato e atravessamento em cada quadro
    from mathutils.bvhtree import BVHTree; import numpy as np
    rel = [o for o in bpy.data.objects if o.name.split(".")[0] in ("rel", "sino")]; ruim = 0
    def ml(o, dg): e = o.evaluated_get(dg); M = e.matrix_world; return [M @ v.co for v in e.data.vertices], e
    def fundo(V, e): n = 0; m = 0; perto = 9; Mi = e.matrix_world.inverted()                                              # quanto entra no objeto fechado
    for f in L:
        sc.frame_set(f); GANCHO and GANCHO(); dg = bpy.context.evaluated_depsgraph_get(); X = {}; ONDE = {}
        def entra(V, o, fica=None):
            e = o.evaluated_get(dg); M = e.matrix_world; I = M.inverted(); b = BVHTree.FromPolygons([M @ v.co for v in e.data.vertices], [p.vertices for p in e.data.polygons if fica is None or all(i in fica for i in p.vertices)]); mx, mn = 0, 9
            for v in V:
                q, nn, _, d = b.find_nearest(v)
                if (v - q).dot(nn) < 0 and d > max(mx, .003) and dentro(b, v): mx = d; d > .01 and ONDE.__setitem__(o.name, [round(z, 2) for z in v] + [round((v - B.rig.pose.bones["mao" + ("E" if v.x > 0 else "D")].head).length, 2)])
                mn = min(mn, d)
            return mx, mn
        MD, _ = ml(B.maos["D"], dg); ME, _ = ml(B.maos["E"], dg); gr = {g.index: g.name for g in B.maos["D"].vertex_groups}; po = {}
        for v, w in zip(MD, B.maos["D"].data.vertices):
            n = gr[max(w.groups, key=lambda z: z.weight).group]; k = "polegar" if n[:3] == "pol" else "dedo" + n[1] if n[0] == "d" else "palma"; po.setdefault(k, []).append(v)
        c = {k: entra(V, [o for o in rel if o.name[:3] == "rel"][0]) for k, V in po.items() if k != "x"}; gr2 = {l: {g.index: g.name for g in B.maos[l].vertex_groups} for l in "ED"}; solta = lambda l, V: [v for v, w in zip(V, B.maos[l].data.vertices) if not any(gr2[l][z.group][:4] == "ante" and z.weight > .02 for z in w.groups)]; HD, HE = solta("D", MD), solta("E", ME); X["entra no relogio"] = max(entra(HD, o)[0] for o in rel); X["E no relogio"] = max(entra(HE, o)[0] for o in rel); X["mao com mao"] = entra(HE, B.maos["D"])[0]
        corpo = [o for o in bpy.data.objects if o.name.split(".")[0] in ("peitilho", "cos", "rosto", "cabelo", "topete")]; G = {g.index: g.name for g in B.tr.vertex_groups}; TR = None; [X.__setitem__(f"mao{l} na blusa", entra([v for v in V if (v - B.rig.pose.bones["mao" + l].head).length > .14], B.tr)[0]) for l, V in (("D", HD), ("E", HE))]; [X.__setitem__(f"mao{l} em {o.name}", entra(V, o)[0]) for l, V in (("D", HD), ("E", HE)) for o in corpo]; vr = [v for o in rel for v in ml(o, dg)[0]]; X["relogio no corpo"] = max(entra(vr, o)[0] for o in corpo + [B.tr])
        VB, _ = ml(B.tr, dg); ant = [v for v, w in zip(VB, B.tr.data.vertices) if sum(z.weight for z in w.groups if G[z.group][:4] == "ante") > .6]; [X.__setitem__(f"antebraco{q} em {o.name}", entra([v for v in ant if (v.x > 0) == (q == "E")], o)[0]) for o in corpo for q in "ED"]
        es = [e_.calc_length() for e_ in ()]; p = B.rig.pose.bones; al = max((p["mao" + l].head - (B.rig.matrix_world.inverted() @ B.alvo["mao" + l].matrix_world.translation)).length for l in "ED"); cot = [round(p["ante" + l].head.z - p["braco" + l].head.z, 2) for l in "ED"]
        solto = {k: round(c[k][1] * 100, 1) for k in c if c[k][1] > .006}; mau = {k: round(v * 100, 1) for k, v in X.items() if v > .010}
        if GANCHO: return sum(max(0, v - .006) for v in X.values()) + sum(max(0, v[1] - .006) for v in c.values()) + 3 * max(0, al - .005)
        if solto or mau or al > .012: ruim += 1
        print("CONF", f, "OK" if not (solto or mau or al > .012) else "RUIM", "solto(cm)", solto, "entra(cm)", mau, "alcance %.1f" % (al * 100), "cotovelo", cot, "punho dobra", [round(math.degrees((p["mao" + l].tail - p["mao" + l].head).angle(p["ante" + l].tail - p["ante" + l].head))) for l in "DE"], "onde", ONDE)
    print("CONF TOTAL", len(L), "quadros,", ruim, "ruins")
s = sc; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = int(A[3]) if len(A) > 3 else 5; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.render.use_persistent_data = True; s.cycles.seed = 3
s.render.resolution_x, s.render.resolution_y = 1080, 1920; s.render.resolution_percentage = int(100 * float(A[2] if len(A) > 2 else 1)); s.render.image_settings.file_format = "PNG"; s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("NT", 1))
import time; L = [int(x) for x in A[1].split()] if " " in A[1] or A[1].isdigit() else (lambda a, p: range(a[0], a[1] + 1, p))([int(x) for x in A[1].split(":")[0].split("-")], int((A[1] + ":1").split(":")[1])); T = time.time(); n = 0
if SAI == "confere": confere(list(L)); sys.exit()
if SAI == "busca": exec(open(A[4]).read()); sys.exit()
os.makedirs(SAI, exist_ok=True)
for f in L:
    arq = f"{os.path.abspath(SAI)}/{f:05d}.png"
    if os.path.exists(arq): continue
    s.frame_set(f); s.camera = CAM[(f >= T1) + (f >= T2) + (f >= T3)]; s.render.filepath = arq; bpy.ops.render.render(write_still=True); n += 1
print("FILMOU", n, "quadros", round((time.time() - T) / max(1, n), 2), "s/quadro")
