"""Estudio do motor 2 (dentro do Blender, Cycles no processador): materiais, luz, camera e troca da malha a cada quadro."""
import bpy, numpy as np, sys, os
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from gente2 import hx
from corpo2 import Corpo
from rosto2 import Rosto, vetor, CH
MAT = {}; PASSO_B = .5; CINE = [False]                                       # CINE: tinta de roupa e madeira pintada a mao + sombra de canto (ligar antes de comeca)
def no_(t, tipo, **k):
    n = t.nodes.new(tipo)
    for a, b in k.items():
        if a[0] == "_": n.inputs[a[1:].replace("_", " ")].default_value = b
        else: setattr(n, a, b)
    return n
def material(nome, rug=.6, sss=0, brilho=0, verniz=0, grao=0, esc=300, relevo=.1, trama=None, cor=None, transm=0, mancha=0, faixa=None):
    if nome in MAT: return MAT[nome]
    if CINE[0] and nome in LISO: rug, verniz = LISO[nome]; sss = .12 if nome == "pele" else 0; brilho = grao = mancha = 0; trama = None      # boneco liso, de brinquedo: sem grao, sem pelo, sem trama
    m = bpy.data.materials.new(nome); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; L = t.links.new; i = b.inputs; i["Roughness"].default_value = rug; i["Coat Weight"].default_value = verniz; i["Sheen Weight"].default_value = brilho; i["Transmission Weight"].default_value = transm
    if sss: i["Subsurface Weight"].default_value = sss; i["Subsurface Radius"].default_value = (1, .35, .2); i["Subsurface Scale"].default_value = .012
    if cor is None: a = no_(t, "ShaderNodeAttribute", attribute_name="cor"); sai = a.outputs["Color"]
    else: a = no_(t, "ShaderNodeRGB"); a.outputs[0].default_value = (*hx(cor), 1); sai = a.outputs[0]
    tc = no_(t, "ShaderNodeAttribute", attribute_name="rep"); 
    if mancha: n = no_(t, "ShaderNodeTexNoise", _Scale=mancha, _Detail=6.); L(tc.outputs["Vector"], n.inputs["Vector"]); r = no_(t, "ShaderNodeMapRange", _From_Min=.3, _From_Max=.7, _To_Min=1 - .012 * min(mancha, 24), _To_Max=1.05); L(n.outputs[0], r.inputs[0]); x = no_(t, "ShaderNodeVectorMath", operation="SCALE"); L(sai, x.inputs[0]); L(r.outputs[0], x.inputs["Scale"]); sai = x.outputs[0]
    pi = PINTA.get(nome) if CINE[0] else None
    if pi:                                                                   # dobra e desgaste pintados: veios largos escuros e claros que seguem a peca
        (ex, ey, ez), dist, esc_, claro, altura = pi; mp = no_(t, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (ex, ey, ez); L(tc.outputs["Vector"], mp.inputs[0]); nn = no_(t, "ShaderNodeTexNoise", _Scale=1., _Detail=4., _Roughness=.55, _Distortion=dist); L(mp.outputs[0], nn.inputs["Vector"]); cr = no_(t, "ShaderNodeValToRGB"); L(nn.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .30; e[0].color = (esc_,) * 3 + (1,); e[1].position = .72; e[1].color = (claro,) * 3 + (1,); z = e.new(.47); z.color = (.86,) * 3 + (1,); x = no_(t, "ShaderNodeVectorMath", operation="MULTIPLY"); L(sai, x.inputs[0]); L(cr.outputs[0], x.inputs[1]); sai = x.outputs[0]; BP = no_(t, "ShaderNodeBump", _Strength=.9, _Distance=altura); L(nn.outputs[0], BP.inputs["Height"])
    if CINE[0] and nome not in LISO and nome not in ("agua", "vidro", "dente"):                   # canto e emenda escurecem, puxando para o quente
        ao = no_(t, "ShaderNodeAmbientOcclusion"); ao.samples = 3; ao.inputs["Distance"].default_value = .07; cr = no_(t, "ShaderNodeValToRGB"); ao.inputs["Distance"].default_value = .045 if nome in LISO else .07; L(ao.outputs["AO"], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .25; e[0].color = ((.42, .22, .22, 1) if nome in LISO else (.20, .10, .09, 1)); e[1].position = .80; e[1].color = (1, 1, 1, 1); x = no_(t, "ShaderNodeVectorMath", operation="MULTIPLY"); L(sai, x.inputs[0]); L(cr.outputs[0], x.inputs[1]); sai = x.outputs[0]
    L(sai, i["Base Color"])
    if pi and altura: L(BP.outputs[0], i["Normal"])
    if grao or trama:
        n = no_(t, "ShaderNodeTexWave", _Scale=esc, wave_type="BANDS") if trama else no_(t, "ShaderNodeTexNoise", _Scale=esc, _Detail=3.); L(tc.outputs["Vector"], n.inputs["Vector"]); bu = no_(t, "ShaderNodeBump", _Strength=grao or trama, _Distance=relevo * .01); L(n.outputs[0], bu.inputs["Height"]); pi and altura and L(BP.outputs[0], bu.inputs["Normal"]); L(bu.outputs[0], i["Normal"])
    if faixa:                                                               # faixa pintada: conta da linha feita na tinta, borda sempre lisa
        ax, az, z0, mei = faixa; d = no_(t, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); d.inputs[1].default_value = (ax, 0, az); L(tc.outputs['Vector'], d.inputs[0]); q = no_(t, 'ShaderNodeMath', operation='SUBTRACT'); L(d.outputs['Value'], q.inputs[0]); q.inputs[1].default_value = z0; e = no_(t, 'ShaderNodeMath', operation='ABSOLUTE'); L(q.outputs[0], e.inputs[0]); r = no_(t, 'ShaderNodeMapRange', _From_Min=mei - .0006, _From_Max=mei + .0006, _To_Min=1., _To_Max=0.); L(e.outputs[0], r.inputs[0]); x = no_(t, 'ShaderNodeMix', data_type='RGBA'); L(r.outputs[0], x.inputs[0]); L(sai, x.inputs[6]); x.inputs[7].default_value = (*hx('F4F2EA'), 1); L(x.outputs[2], i['Base Color'])
    MAT[nome] = m; return m
LISO = dict(pele=(.42, .10), blusa=(.50, .06), calca=(.55, .04), malha=(.50, .06), bone=(.48, .08), tenis=(.38, .15), borracha=(.4, .1), cabelo=(.40, .15))
PINTA = dict(madeira=((2.2, 26, 26), 2.2, .30, 1.35, .004), madeira_v=((26, 26, 2.2), 2.2, .30, 1.35, .004), reboco=((3, 3, 3), 1.0, .62, 1.12, .004), pano=((9, 9, 3), 1.5, .60, 1.15, .006), telha=((12, 5, 12), 1., .5, 1.2, .004), concreto=((5, 5, 5), 1.5, .5, 1.2, .006))
def olho_mat(iris):
    n = "olho_" + iris
    if n in MAT: return MAT[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .06; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .02; a = no_(t, "ShaderNodeAttribute", attribute_name="cor"); t.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Emission Strength"].default_value = .10; t.links.new(a.outputs["Color"], b.inputs["Emission Color"]); MAT[n] = m; return m
def base_mats():
    material("pele", .56, sss=.35, grao=.18, esc=420, relevo=.06, mancha=18); material("blusa", .88, brilho=.35, trama=.55, esc=95, relevo=.16); material("calca", .9, brilho=.3, trama=.55, esc=120, relevo=.14); material("malha", .85, brilho=.3, trama=.45, esc=260, relevo=.12); material("tenis", .55, grao=.15, esc=500, relevo=.05); material("borracha", .45); material("cabelo", .62, trama=.22, esc=120, relevo=.08); material("bone", .85, brilho=.4, grao=.4, esc=800, relevo=.10, faixa=(1, 0, 0, .017)); material("fosco", .5); material("dente", .22, verniz=.5); material("plastico", .25, verniz=.6); material("agua", .03, transm=.85, verniz=1)
def objeto(nome, v, f, mat, cor, rep=None, liso=True):
    me = bpy.data.meshes.new(nome); ob = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(ob); encha(ob, v, f, cor, rep, liso); me.materials.append(mat); return ob
ADIANTE, FUTURO = [False], {}
def encha(ob, v, f, cor, rep=None, liso=True):
    me = ob.data; v = np.asarray(v, np.float32); f = np.asarray(f, np.int32)
    if ADIANTE[0]: FUTURO[ob.name] = v; return                                # passada adiantada: so guarda onde cada ponto vai estar (borrao de movimento)
    if len(me.vertices) != len(v) or len(me.polygons) != len(f):
        me.clear_geometry(); tri = f.shape[1] == 3; F = [tuple(dict.fromkeys(int(k) for k in q)) for q in f]; me.from_pydata(v.tolist(), [], F); me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), liso)); me.attributes.new("cor", "FLOAT_COLOR", "POINT"); me.attributes.new("rep", "FLOAT_VECTOR", "POINT"); me.attributes["rep"].data.foreach_set("vector", np.asarray(v if rep is None else rep, np.float32).ravel())
    else: me.vertices.foreach_set("co", v.ravel())
    c = np.ones((len(v), 4), np.float32); c[:, :3] = cor; me.attributes["cor"].data.foreach_set("color", c.ravel()); z = FUTURO.get(ob.name)
    if FUTURO: a = me.attributes.get("velocity") or me.attributes.new("velocity", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", (((z - v) if z is not None and len(z) == len(v) else v * 0) * 24 / PASSO_B).ravel().astype(np.float32))
    me.update()
class Ator:
    def __init__(s, nome, dados):
        z = np.load(f"{dados}/{nome}.npz", allow_pickle=True); s.nome = nome; s.f = z["ficha"].item(); s.c = Corpo(s.f, z["juntas"].item(), list(z["pecas"])); s.r = Rosto(s.f); s.o = {}; s.pc = {}
        for p in s.c.P:
            if p["nome"] == "tronco" and s.f["faixa"]:                       # faixa diagonal branca do Teo
                if s.f.get("bloco"): break
                p["mat"] = "blusa_faixa"; material("blusa_faixa", .82, brilho=.35, grao=.35, esc=650, relevo=.10, faixa=(.62, 1, s.c.J["bacia"][2] + .185, .021))
    def poe(s, q, cara, pre=""):
        s.c.pose(q); J = s.c.J["cabeca"]; O = [(p["nome"], s.c.pele(p), p["f"], p["mat"], p["cor"], p["v"]) for p in s.c.P]; G = s.c.G; from_ = __import__("gente2").I["cabeca"]; H = G[from_]; am = np.asarray(q.get("mole", (0, 0, 0)), float); cont = {}
        for p in s.r.pecas(cara):
            v = p["v"]; cor = p["cor"]
            if p["mat"] == "cabelo" and "sobr" not in p["nome"]: k = np.clip((np.abs(v - [0, 0, .136]).max(1) - .115) / .08, 0, 1.2)[:, None]; v = v + k * am
            if "uv" in p:
                u = p["uv"]; ox, oz, pu = p["olhar"]; d = np.hypot((u[:, 0] - ox * .42) * .82, (u[:, 1] - oz * .42) * 1.02); w = hx("F7F5F0"); ir = hx(s.f["iris"]); d2 = np.hypot(u[:, 0] - ox * .42 + .16, u[:, 1] - oz * .42 - .22); cor = np.repeat(w[None], len(u), 0) * (1 - .25 * np.clip(u[:, 1], 0, 1) ** 2)[:, None]; m = lambda a: np.clip((a - d) / .035 + .5, 0, 1)[:, None]; cor = cor * (1 - m(.53)) + ir * .35 * m(.53); cor = cor * (1 - m(.47)) + (ir * (1.0 + 1.4 * np.clip(-(u[:, 1] - oz * .42), 0, 1))[:, None]) * m(.47); cor = cor * (1 - m(.27 * pu)) + .003 * m(.27 * pu); b = np.clip((.105 - d2) / .03 + .5, 0, 1)[:, None]; cor = cor * (1 - b) + b * 1.3
            n = p["nome"]; cont[n] = cont.get(n, 0) + 1; n = f"{n}_{cont[n]}"; O.append((n, (v + J) @ H[:, :3].T + H[:, 3], p["f"], p["mat"], cor, v)); s.pc[n] = p
        vis = set()
        for n, v, f, m, c, r in O:
            vis.add(n); ob = s.o.get(n)
            if getattr(s, "corta", None): v = s.corta(v)                        # ex.: metade do corpo ainda do outro lado do portal
            if ob is None: s.o[n] = objeto(s.nome + "_" + n, v, f, olho_mat(s.f["iris"]) if m == "olho" else MAT[m], c, r); s.o[n].hide_render = False
            else: encha(ob, v, f, c, r); ob.hide_render = False
        for n, ob in s.o.items():
            if n not in vis: ob.hide_render = True
def comeca(w=540, h=960, am=24, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = am; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_prefilter = "FAST"; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 3; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.cycles.seed = 3
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_persistent_data = True; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Punchy"; s.view_settings.exposure = .42; CINE[0] and (setattr(s.view_settings, "look", "None"), setattr(s.view_settings, "view_transform", "Standard"), setattr(s.view_settings, "look", "None"), setattr(s.view_settings, "exposure", -.38)); s.render.image_settings.file_format = "PNG"; s.render.fps = fps; MAT.clear(); base_mats(); c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(c); s.camera = c; w_ = bpy.data.worlds.new("w"); s.world = w_; w_.use_nodes = True; return s
def ceu(cor, f): b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (*hx(cor), 1); b.inputs[1].default_value = f; z = bpy.context.scene.world.node_tree.nodes.get('azul'); z and setattr(z.outputs[0], 'default_value', (*hx(cor), 1))
def luz(tipo, onde, para, f, cor="FFFFFF", tam=1.):
    from mathutils import Vector
    d = bpy.data.lights.new("luz", tipo); d.energy = f; d.color = hx(cor); 
    if tipo == "SUN": d.angle = tam
    elif tipo == "AREA": d.size = tam
    else: d.shadow_soft_size = tam
    o = bpy.data.objects.new("luz", d); bpy.context.collection.objects.link(o); o.location = onde; o.rotation_euler = (Vector(para) - Vector(onde)).to_track_quat("-Z", "Y").to_euler(); return o
CAM = [None, None]
def camera(onde, para, mm=50, foco=None, f=2.8, tomba=0):
    from mathutils import Vector, Quaternion
    if ADIANTE[0]: CAM[1] = (onde, para, mm, tomba); return
    c = bpy.context.scene.camera; c.location = onde; q = (Vector(para) - Vector(onde)).to_track_quat("-Z", "Y"); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = q @ Quaternion((0, 0, 1), np.radians(tomba)); c.data.lens = mm; c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 36; c.data.clip_start = .02; c.data.dof.use_dof = foco is not None
    if foco is not None: c.data.dof.focus_distance = max(.05, float(np.linalg.norm(np.asarray(foco) - np.asarray(onde)))); c.data.dof.aperture_fstop = f
def quadro_vivo(fn, t, passo=.5):                                            # filma com obturador aberto: onde tudo esta agora e meio quadro depois
    s = bpy.context.scene; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .55; s.render.motion_blur_position = "START"; c = s.camera; c.animation_data_clear(); c.data.animation_data_clear(); s.frame_set(1); FUTURO.clear(); CAM[1] = None; ADIANTE[0] = True; fn(t + passo / 24); ADIANTE[0] = False; fn(t)
    if CAM[1]:
        from mathutils import Vector, Quaternion
        o, p, mm, tb = CAM[1]; o0, q0 = Vector(c.location), Quaternion(c.rotation_quaternion); q1 = (Vector(p) - Vector(o)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), np.radians(tb)); q1 = q0.slerp(q1, 1) if q0.dot(q1) >= 0 else -q1; c.keyframe_insert("location", frame=1); c.keyframe_insert("rotation_quaternion", frame=1); c.location = o0 + (Vector(o) - o0) / passo; c.rotation_quaternion = q0 + (q1 - q0) * (1 / passo); c.keyframe_insert("location", frame=2); c.keyframe_insert("rotation_quaternion", frame=2); s.frame_set(1)
def tira(arq): s = bpy.context.scene; s.render.filepath = arq; bpy.ops.render.render(write_still=True)
