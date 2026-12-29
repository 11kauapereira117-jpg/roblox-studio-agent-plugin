"""Pecas do teste: coisas que se mexem com borrao, figurantes de outra cor, bigorna gigante, bichos, quarto e porta furada."""
import sys; from base_ import *; import estudio2 as E2
from mundo2 import *; from mirante2 import bola, monte, casa; from arraial2 import caixas
from gente2 import FICHA
RX_ = lambda a: rot(np.radians(a), (1., 0, 0)); RY_ = lambda a: rot(np.radians(a), (0, 1., 0)); RZ_ = lambda a: rot(np.radians(a), (0, 0, 1.))
class Move:                                                                  # grupo de objetos que anda, gira e estica com borrao
    def __init__(s, fn, piv=(0, 0, 0)):
        antes = set(bpy.data.objects); fn(); bpy.context.view_layer.update(); s.L = []; s.p = np.asarray(piv, float)
        for o in [o for o in bpy.data.objects if o not in antes and o.type == "FONT"]: me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n = bpy.data.objects.new(o.name + "m", me); bpy.context.collection.objects.link(n); n.matrix_world = o.matrix_world.copy(); o.hide_render = True
        bpy.context.view_layer.update()
        for o in [o for o in bpy.data.objects if o not in antes and o.type == "MESH"]:
            v = np.array([(o.matrix_world @ q.co)[:] for q in o.data.vertices]); o.matrix_world = __import__("mathutils").Matrix(); s.L.append((o, v))
    def poe(s, d=(0, 0, 0), M=None, ver=True):
        M = np.eye(3) if M is None else M
        for o, v in s.L:
            z = (v - s.p) @ np.asarray(M).T + s.p + np.asarray(d, float)
            if E2.ADIANTE[0]: E2.FUTURO[o.name] = z.astype(np.float32); continue
            o.hide_render = not ver
            if not ver: continue
            me = o.data; me.vertices.foreach_set("co", z.astype(np.float32).ravel()); f = E2.FUTURO.get(o.name)
            if f is not None: a = me.attributes.get("velocity") or me.attributes.new("velocity", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", ((f - z) * 48).ravel().astype(np.float32))
            me.update()
def some(at, sim=True):
    for o in at.o.values(): o.hide_render = True
GENTE = {"RITA": ("JANA", dict(pele="F0C3A0", cabelo="B5481E", blusa="3FA65A", calca="F2F0E8", tenis="E4483E")), "LIA": ("JANA", dict(pele="C98E66", cabelo="2A1A3A", blusa="E0559A", calca="2F6FB5", tenis="FFC928")),
 "BENTO": ("DUDU", dict(pele="F0C6A2", cabelo="D9A034", blusa="C93A34", calca="4A4038", tenis="F4F2EA")), "TIAO": ("DUDU", dict(pele="7A4A30", cabelo="15100E", blusa="6D4FC2", calca="E3B04B", tenis="2E9E8F")),
 "NICO": ("SEUPAULO", dict(pele="EBC2A0", cabelo="5A3420", blusa="F08A2C", calca="33456B", tenis="7A4A2E")), "DUDU": ("DUDU", {}), "JANA": ("JANA", {}), "SEUPAULO": ("SEUPAULO", {})}
def pessoa(n, D):
    b, c = GENTE[n]; a = Ator(b, D); a.nome = n; v = dict(a.f); a.f.update(c)
    for p in a.c.P:
        for k in c:
            if isinstance(v.get(k), str) and np.ndim(p["cor"]) == 1 and np.allclose(p["cor"], hx(v[k]), atol=.004): p["cor"] = hx(c[k]); break
    a.r = Rosto(a.f); return a
from rosto2 import Rosto
class Fig:                                                                   # figurante: ator + papel que so aparece nos planos pedidos
    def __init__(s, n, D, x, y, g, sem=1., **k): s.a = pessoa(n, D); s.p = Papel(GENTE[n][0], sem, 1.6).fica(x, y, g, .11); s.p.em(0, **k); s.x = (x, y)
    def olha(s, *K): s.p.k["olhar"] = list(K); return s
    def vive(s, t, pulo=0.):
        q, c = s.p.pose(t); z = abs(np.sin(t * 9 + s.p.sem * 2)) * pulo
        if z: q["raiz"] = q["raiz"] + np.array([0, 0, z]); q["peE"][0] = q["peE"][0] + np.array([0, 0, z]); q["peD"][0] = q["peD"][0] + np.array([0, 0, z])
        s.a.poe(q, c)
SUSTO = dict(cara="susto", maoE=("p", (.13, -.10, .20), None), maoD=("p", (.13, -.10, .20), None), dedosE=(0, 0, 0, 0), dedosD=(0, 0, 0, 0))
APONTA = dict(cara="surpresa", maoD=("p", (.06, -.14, .22), None), dedosD=(0, 1, 1, .8), maoE=("p", (-.10, -.16, .12), None))
CABECA = dict(cara="medo", maoE=("p", (-.02, -.10, .24), None), maoD=("p", (-.02, -.10, .24), None))
FESTA = dict(cara="gargalha", maoE=("p", (.09, -.06, .25), None), maoD=("p", (.09, -.06, .25), None))
def bigorna():                                                               # 2,7 m de largura, base em z=0
    m = material("aco", .34, verniz=.35, grao=.12, esc=30, relevo=.2); c = "59626E"
    caixa("bg", (0, 0, .17), (1.55, 1.0, .34), c, "aco", .07); caixa("bg", (0, 0, .42), (1.10, .74, .20), c, "aco", .07); caixa("bg", (0, 0, .72), (.70, .52, .56), c, "aco", .06); caixa("bg", (0, 0, 1.02), (1.15, .72, .18), c, "aco", .06); caixa("bg", (.05, 0, 1.33), (1.75, .84, .50), "6B7683", "aco", .06); caixa("bg", (.05, 0, 1.585), (1.60, .74, .02), "8C98A6", "aco", .006)
    tubo("bgc", [(-.70, 0, 1.36), (-1.10, 0, 1.40), (-1.50, 0, 1.48), (-1.78, 0, 1.56)], [.25, .22, .13, .03], "6B7683", "aco", 28, 30); texto("bgt", "1 TON", (.05, -.425, 1.33), .30, "FFD23F")
def bicho(c, tipo, x=0, y=0, z=0):                                           # gato ou cachorro em bloco, olhando para a frente (-y)
    e = "2A1A16"; caixa("bi", (x, y + .13, z + .16), (.15, .30, .15), c, "blusa", .03); caixa("bi", (x, y - .06, z + .28), (.21, .17, .18), c, "blusa", .035); [caixa("bi", (x + a, y + b, z + .05), (.05, .05, .11), c, "blusa", .012) for a in (-.045, .045) for b in (.02, .24)]
    for s in (-1, 1): bola("bi", (x + s * .050, y - .147, z + .295), (.031, .012, .036), "FFFFFF", "plastico", 16); bola("bi", (x + s * .047, y - .158, z + .295), (.016, .008, .024), e, "plastico", 14)
    if tipo == "gato": [bola("bi", (x + s * .070, y - .05, z + .385), (.034, .022, .055), c, "blusa", 12) for s in (-1, 1)]; tubo("bi", [(x, y + .27, z + .20), (x + .05, y + .36, z + .34), (x - .02, y + .38, z + .48)], .020, c, "blusa"); bola("bi", (x, y - .150, z + .252), (.013, .010, .010), "F08AA0", "plastico", 10)
    else: [caixa("bi", (x + s * .115, y - .05, z + .27), (.035, .09, .15), "7A4A2A", "blusa", .012) for s in (-1, 1)]; caixa("bi", (x, y - .165, z + .235), (.11, .08, .075), "F4E6D0", "blusa", .02); bola("bi", (x, y - .212, z + .262), (.024, .016, .018), e, "plastico", 12); caixa("bi", (x + .01, y - .19, z + .185), (.045, .03, .06), "F2657F", "plastico", .01)
class Po:                                                                    # bolas de poeira que nascem, crescem e somem
    def __init__(s, n=14, cor="F3E4C8", nome="po"): emite(nome, cor, .12); s.b = [Move(lambda: bola(nome, (0, 0, 0), 1., cor, nome, 14)) for _ in range(n)]; s.r = np.random.default_rng(3).uniform(-1, 1, (n, 3))
    def anel(s, t, t0, o, R=1.6, tam=.30, d=.8):                                # estouro em volta de o
        for i, b in enumerate(s.b): u = (t - t0) / d; ok = 0 <= u < 1; a = i * 2 * np.pi / len(s.b) + s.r[i, 0] * .3; k = tam * (1 + .4 * s.r[i, 1]) * np.sin(np.pi * np.clip(u, 0, 1) ** .45) if ok else 0; b.poe(np.asarray(o) + np.array([np.cos(a), np.sin(a), 0]) * R * (1 - (1 - min(max(u, 0), 1)) ** 3) + [0, 0, k * .5], np.eye(3) * max(k, 1e-4), ok)
    def rastro(s, t, o, d, L=.7, tam=.13, vel=2.6, ini=-9):                       # sai de o na direcao d
        for i, b in enumerate(s.b): u = (t * vel + i / len(s.b)) % 1; ok = t > ini; k = tam * (.35 + 1.1 * u) * (1 - u) ** .5 * 1.5; b.poe(np.asarray(o) + np.asarray(d) * L * u + s.r[i] * [.08, .10, .02] * (1 + u) + [0, 0, k * .6 + .16 * u], np.eye(3) * max(k, 1e-4), ok)
def papel_(at, o, sx, sy, sz, ang):                                          # vira folha de papel: achata o fundo, estica e deita (ang -90 = de costas no chao)
    R = RX_(ang); o = np.asarray(o, float); at.corta = lambda v: ((v - o) * [sx, sy, sz]) @ R.T + o + [0, 0, .012]
def chapado(n, pts, z, cor, mat): p = np.asarray(pts, float); m = len(p); return objeto(n, np.r_[np.c_[p, np.full(m, z)], [[0, 0, z]]], [(i, (i + 1) % m, m, m) for i in range(m)], MAT[mat], hx(cor), liso=False)
def sombra(): 
    m = bpy.data.materials.new("sombra"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.01, .006, .02, 1); b.inputs["Alpha"].default_value = .5; b.inputs["Specular IOR Level"].default_value = 0; MAT["sombra"] = m
# ---- silhueta do Teo (bracos para cima) para o buraco da porta: metade direita, espelhada
SIL = [(0, 1.16), (.125, 1.16), (.150, 1.10), (.150, .93), (.115, .90), (.175, .84), (.225, .90), (.30, 1.10), (.42, 1.06), (.375, .82), (.30, .66), (.225, .58), (.215, .40), (.285, .10), (.31, .02), (.10, .02), (.075, .12), (.03, .33), (0, .34)]
def porta(n, x, y, l, h, cor, furo, esp=.05):
    cu = bpy.data.curves.new(n, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = esp / 2; cu.bevel_depth = .006
    P = [[(-l / 2, 0), (l / 2, 0), (l / 2, h), (-l / 2, h)]] + ([[(a, b + .10) for a, b in SIL] + [(-a, b + .10) for a, b in SIL[-2:0:-1]]] if furo else [])
    for p in P:
        s = cu.splines.new("POLY"); s.points.add(len(p) - 1); s.use_cyclic_u = True
        for q, (a, b) in zip(s.points, p): q.co = (a, b, 0, 1)
    ob = bpy.data.objects.new(n, cu); bpy.context.collection.objects.link(ob); ob.rotation_euler = (np.pi / 2, 0, 0); ob.location = (x, y, 0); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); mw = ob.matrix_world.copy(); bpy.data.objects.remove(ob); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); me.transform(mw); v = np.array([q.co[:] for q in me.vertices]); pinta(o, v, cor); me.materials.clear(); me.materials.append(MAT["madeira"]); return o
DX = .62                                                                     # centro da porta
def quarto():
    mats(); w_ = bpy.context.scene.world.node_tree; L = w_.links.new; tc = no_(w_, "ShaderNodeTexCoord"); sp = no_(w_, "ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); rp = no_(w_, "ShaderNodeValToRGB"); L(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].color = (*hx("CFEAF5"), 1); e[1].position = .55; e[1].color = (*hx("3E95E0"), 1); L(rp.outputs[0], w_.nodes["Background"].inputs[0]); w_.nodes["Background"].inputs[1].default_value = .9
    H, Y0, PA, PB = 2.7, 1.25, "3F78C9", "F2E6CC"; l, h = 1.02, 1.66
    [caixa("tab", (x, -.9, -.012), (.236, 4.4, .024), ["B9763F", "A9683A", "C48147", "B06E3C"][i % 4], "madeira", .004, seg=1) for i, x in enumerate(np.arange(-1.95, 2.1, .24))]
    xa, xb = DX - l / 2, DX + l / 2
    for a, b, z0, z1 in ((-2.05, xa, 0, H), (xb, 2.05, 0, H), (xa, xb, h, H)): caixa("par", ((a + b) / 2, Y0 + .06, (z0 + z1) / 2), (b - a, .12, z1 - z0), PA, "reboco", .002)
    for x in (-2.05, 2.05): caixa("lado", (x + np.sign(x) * .05, -.9, H / 2), (.1, 4.4, H), PA, "reboco", .002); caixa("rl", (x - np.sign(x) * .015, -.9, .07), (.03, 4.4, .14), PB, "madeira", .006)
    caixa("teto", (0, -.9, H + .04), (4.3, 4.4, .08), "F6EAD2", "reboco", .002); [caixa("viga", (0, y, H - .05), (4.1, .10, .12), "8A5230", "madeira", .012) for y in (-1.6, -.5, .6)]
    for a, b in ((-2.05, xa - .06), (xb + .06, 2.05)): caixa("rf", ((a + b) / 2, Y0 - .015, .07), (b - a, .03, .14), PB, "madeira", .006)
    [caixa("lst", (x, Y0 - .003, 1.35), (.07, .008, 2.4), "5B93DE", "pano", .001) for x in np.arange(-1.95, 2.0, .22) if not xa - .1 < x < xb + .1]
    for x in (xa - .03, xb + .03): caixa("bt", (x, Y0 - .02, h / 2 + .03), (.09, .07, h + .06), PB, "madeira", .010)
    caixa("bt", (DX, Y0 - .02, h + .04), (l + .16, .08, .10), PB, "madeira", .010)
    # cama, janela, estante de brinquedo, cartazes, tapete, cadeira, bola, roupa espalhada
    caixa("cama", (-1.45, .35, .17), (1.0, 1.6, .22), "9A5A30", "madeira", .02); caixa("cab", (-1.45, 1.15, .42), (1.04, .08, .72), "B06A38", "madeira", .03); caixa("col", (-1.45, .32, .33), (.95, 1.5, .14), "FFF6E6", "pano", .05); caixa("colc", (-1.45, .05, .40), (1.0, 1.0, .09), "FFC928", "pano", .035); [caixa("cl", (-1.45, y, .447), (1.0, .10, .006), "F0483E", "pano", .002) for y in (-.3, -.02, .26)]; caixa("tra", (-1.45, .90, .46), (.60, .28, .15), "FFFFFF", "pano", .06)
    from lugar2 import janela_i, moldura; janela_i(-1.25, 1.62, .62, .66, Y0 - .005, "FFF1CF", 1.7, "F0483E")
    for x, z, l_, h_, c, d in ((-.42, 1.85, .30, .38, "FFC928", "E0559A"), (-.10, 1.50, .24, .30, "FFF4DC", "18A999"), (1.62, 1.75, .34, .42, "FFF4DC", "F08A2C")): moldura(x, z, l_, h_, Y0 - .02, c, d)
    girado("tap", [(.001, .012), (.80, .012), (.82, .006), (.82, .001)], (.05, -.45, 0), "F0483E", "pano", 60); girado("tap", [(.001, .017), (.62, .017), (.63, .012)], (.05, -.45, 0), "FFF4DC", "pano", 60); girado("tap", [(.001, .021), (.42, .021), (.43, .016)], (.05, -.45, 0), "18A999", "pano", 60)
    caixa("com", (1.72, .75, .34), (.52, .80, .68), "18A999", "madeira", .02); [caixa("gav", (1.45, .75, z), (.02, .70, .17), "2BC0AE", "madeira", .01) for z in (.14, .34, .54)]; [bola("pu", (1.43, .75, z), .022, "FFC928", "plast2", 12) for z in (.14, .34, .54)]; bola("bol", (1.66, .62, .82), .14, "F08A2C", "plast2", 26); girado("vs", [(.01, .69), (.07, .69), (.09, .80), (.06, .90), (.01, .90)], (1.72, .98, 0), "E0559A"); folhas("vf", (1.72, .98, 1.02), .17, 120, .07, ["3F8E46", "63B056"], .8, 4)
    emite("lampq", "FFD9A0", 6); tubo("fio", [(-.45, -.5, H), (-.45, -.5, 2.22)], .007, "2B2E33"); girado("lus", [(.03, 2.25), (.07, 2.23), (.22, 2.06), (.225, 2.05), (.20, 2.06), (.03, 2.20)], (-.45, -.5, 0), "FFC928", "plast2"); bola("lam", (-.45, -.5, 2.08), .06, "FFFFFF", "lampq", 14)
    luz("AREA", (-1.4, -2.2, 2.1), (0, -.2, .7), 62, "FFE2BA", .9); luz("AREA", (1.6, -1.9, 1.6), (0, -.2, .7), 24, "A9C4FF", 1.2); luz("AREA", (-1.0, .9, 2.2), (.1, -.5, .8), 34, "FFB46A", .6)
    # rua do lado de fora da porta: caminho, casas, igreja enfeitada, morro, gente
    luz("SUN", (-2.5, -2.0, 4.5), (0, 0, 0), 4.2, "FFE6BE", .03); objeto("grm", [(-14, 1.38, -.03), (14, 1.38, -.03), (14, 40, -.03), (-14, 40, -.03)], [(0, 1, 2, 3)], MAT["pano"], hx("6DB54A")); caixa("cam", (DX, 9, -.028), (1.15, 15.2, .03), "F0D9AE", "concreto", .004); [caixa("camb", (DX + s * .62, 9, 0), (.10, 15.2, .09), "FFFFFF", "concreto", .012) for s in (-1, 1)]
    casa(DX - 1.75, 4.6, 1.5, 2.3, 1.4, "F4B942", "2F7FA8", [(.35, 1.45, 0), (-.3, .5, 1)], 3); casa(DX + 1.80, 5.0, 1.6, 2.1, 1.4, "E9785F", "3C8A63", [(-.38, 1.35, 0), (.3, .5, 1)], 7)
    iy = 14.; caixa("ig", (DX, iy, 1.6), (3.0, 1.6, 3.2), "FFF6E4"); caixa("igt", (DX, iy - .82, 2.1 + 1.5), (1.3, .4, 1.9), "FFF6E4"); caixa("igp", (DX, iy - .84, .8), (.9, .06, 1.6), "E4483E", "madeira"); girado("igc", [(.95, 4.5), (.90, 4.7), (.3, 5.6), (.04, 6.3), (.001, 6.4)], (DX, iy - .8, 0), "2E8FA8", "plast2", 28); bola("ros", (DX, iy - 1.02, 3.7), (.34, .05, .34), "FFC928", "plast2", 24)
    texto("cst", "CASAMENTO", (DX, 6.0, 1.92), .30, "FFFFFF"); caixa("fxc", (DX, 6.06, 1.92), (2.1, .05, .52), "E0559A", "pano", .02); [tubo("pc", [(DX + s * 1.12, 6.08, 0), (DX + s * 1.12, 6.08, 2.25)], .035, "FFF4DC", "madeira") for s in (-1, 1)]
    monte("mt", -7, 34, -1, 13, 8, "7DBE6A", "4E9A52", 3); monte("mt", 8, 36, -1, 12, 10, "86C574", "4B9350", 5); [folhas("arv", (DX + x, y, 1.3), .62, 420, .15, ["3F8E46", "63B056", "2F7A3E"], .9, i + 3) for i, (x, y) in enumerate(((-2.2, 8.5), (2.3, 9.2)))]; emite("nuv", "FFF6EC", .6)
    for x, y, z, s in ((-2.0, 40, 13, 1.7), (4.5, 44, 17, 2.0)): [bola("nu", (x + a * 2 * s, y, z + (1 - abs(a)) * .5 * s), np.array([1., .7, .7]) * s * (1 - .5 * abs(a)), "FFFFFF", "nuv", 16) for a in np.linspace(-1, 1, 6)]
def relogio(x, y, z, r=.17):                                                 # despertador; devolve grupos: corpo e ponteiros
    def corpo():
        bola("rc", (x, y, z), (r, .075, r), "F0483E", "plast2", 40); bola("rc", (x, y - .050, z), (r * .86, .045, r * .86), "FFFBEF", "plast2", 40)
        for i in range(12): a = i * np.pi / 6; k = i % 3 == 0; caixa("rt", (x + np.sin(a) * r * .66, y - .084, z + np.cos(a) * r * .66), (.018 if k else .010, .012, .018 if k else .010), "23232B", "plastico", .003)
        for s in (-1, 1): bola("rs", (x + s * r * .55, y, z + r * 1.05), (r * .36, r * .30, r * .28), "FFC928", "plast2", 22); tubo("rp", [(x + s * r * .55, y, z - r * .75), (x + s * r * .78, y, z - r * 1.18)], .016, "FFC928", "plast2")
        tubo("ra", [(x - .05, y, z + r * 1.28), (x - .03, y, z + r * 1.52), (x + .03, y, z + r * 1.52), (x + .05, y, z + r * 1.28)], .011, "FFC928", "plast2")
    return Move(corpo, (x, y, z - r)), Move(lambda: caixa("ph", (x, y - .098, z + r * .20), (.020, .010, r * .46), "23232B", "plastico", .004), (x, y, z)), Move(lambda: caixa("pm", (x, y - .108, z + r * .30), (.014, .010, r * .68), "E4483E", "plastico", .004), (x, y, z))
def roda():                                                                  # pernas em roda: 5 pernas girando em volta do quadril (eixo x)
    for i in range(5):
        a = i * 2 * np.pi / 5; n = set(bpy.data.objects); caixa("rl", (0, 0, -.16), (.165, .15, .26), "33456B", "calca", .03); caixa("rb", (0, 0, -.285), (.17, .16, .05), "F6F4EC", "malha", .012); caixa("rt", (0, -.035, -.345), (.165, .235, .085), "F4F2EA", "tenis", .025); caixa("rs", (0, -.035, -.392), (.172, .245, .028), "12A894", "borracha", .008)
        for o in set(bpy.data.objects) - n: v = np.array([q.co[:] for q in o.data.vertices]) @ RX_(np.degrees(a)).T; o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())

PERNA = ("calca", "perna", "bainha", "tenis", "sola", "cad0", "cad1", "cad2", "bico", "meia", "quadril_", "biqueira")
