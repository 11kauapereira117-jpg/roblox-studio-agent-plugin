"""Biblioteca de ambientes do motor longo V2: moveis com quina macia, cada peca com material 'tipo:COR'. Coordenadas do Godot (x, y para cima, z para a camera).
A luz que rebate (ceu, abajur, sol nas paredes) e calculada uma vez no Blender e guardada; o sol direto e as sombras das pessoas ficam para a hora do desenho."""
import bpy, math, random
from mathutils import Vector, Euler
R = random.Random(7); PECAS = []; FORA = []; LUZES = []                       # LUZES: enchimento suave extra (posicao, largura, fundo, forca)
V = lambda x, y, z: Vector((x, -z, y))


def lin(h): return [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4)] + [1]


def mat(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t, c = n.split(":")[:2]; N = m.node_tree.nodes; N.clear(); o = N.new("ShaderNodeOutputMaterial")
    b = N.new("ShaderNodeEmission" if t == "luz" else "ShaderNodeBsdfDiffuse"); b.inputs[0].default_value = lin(c)
    if t == "luz": b.inputs[1].default_value = 5
    m.node_tree.links.new(b.outputs[0], o.inputs[0]); return m


def fim(ob, n, bev=0, suave=True, sub=0):
    ob.data.materials.append(mat(n))
    if bev: b = ob.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; b.limit_method = "ANGLE"
    if sub: s = ob.modifiers.new("s", "SUBSURF"); s.levels = sub
    for p in ob.data.polygons: p.use_smooth = suave
    if bev: w = ob.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True
    PECAS.append(ob); return ob


def cx(p, t, n, rot=(0, 0, 0), bev=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(*p)); o = bpy.context.object; o.scale = (t[0], t[2], t[1]); o.rotation_euler = Euler((rot[0], -rot[2], rot[1])); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return fim(o, n, min(bev, min(t) * .45))


def fofo(p, t, n, rot=(0, 0, 0), k=.62):                     # almofada, colchao, travesseiro
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(*p)); o = bpy.context.object; o.scale = (t[0], t[2], t[1]); o.rotation_euler = Euler((rot[0], -rot[2], rot[1])); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("q", "BEVEL"); b.width = min(t) * k * .5; b.segments = 2; return fim(o, n, sub=2)


def cil(p, r1, r2, h, n, rot=(0, 0, 0), bev=.008, lados=28):
    bpy.ops.mesh.primitive_cone_add(vertices=lados, radius1=r1, radius2=r2, depth=h, location=V(*p)); o = bpy.context.object; o.rotation_euler = Euler((rot[0], -rot[2], rot[1])); return fim(o, n, min(bev, h * .3))


def bola(p, r, n, esc=(1, 1, 1), rug=0, sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=V(*p)); o = bpy.context.object; o.scale = (esc[0], esc[2], esc[1])
    if rug:
        for v in o.data.vertices: v.co *= 1 + rug * (math.sin(v.co.x / r * 5 + p[0] * 9) * math.sin(v.co.y / r * 6) + .6 * math.sin(v.co.z / r * 8 + p[2] * 5))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return fim(o, n)


def malha(vs, fs, n, bev=0):
    m = bpy.data.meshes.new("m"); m.from_pydata([V(*v) for v in vs], [], fs); m.update(); o = bpy.data.objects.new("m", m); bpy.context.collection.objects.link(o); return fim(o, n, bev)


def pano(x0, x1, y0, y1, z, n, ondas=7, fundo=.045):         # cortina com pregas
    vs, fs = [], []; A, B = 64, 8
    for j in range(B + 1):
        for i in range(A + 1): u, v = i / A, j / B; vs.append((x0 + (x1 - x0) * u, y1 + (y0 - y1) * v, z + fundo * math.sin(u * ondas * math.tau) * (.55 + .45 * v)))
    for j in range(B):
        for i in range(A): q = j * (A + 1) + i; fs.append((q, q + A + 1, q + A + 2, q + 1))
    o = malha(vs, fs, n); s = o.modifiers.new("g", "SOLIDIFY"); s.thickness = .012; return o


def moldura(x, y, z, w, h, arte, cor="madeira:7A4A32"):        # quadro na parede do fundo; arte = lista de formas chatas
    cx((x, y, z), (w, h, .04), cor, bev=.01); cx((x, y, z + .016), (w - .07, h - .07, .02), "liso:" + arte[0], bev=.002)
    for t, dx, dy, a, b, c in arte[1:]:
        if t == "o": cil((x + dx, y + dy, z + .028), a, a, .006, "liso:" + c, (math.pi / 2, 0, 0), 0, 32)
        else: malha([(x + dx - a, y + dy, z + .029), (x + dx + a, y + dy, z + .029), (x + dx, y + dy + b, z + .029)], [(0, 1, 2)], "liso:" + c)


def livros(x, y, z, n, cores="C8483C E8A93A 3E7C86 F0E4C8 5A4A8A D9773F 2F5D50".split()):
    for i in range(n): w = R.uniform(.026, .046); h = R.uniform(.17, .25); cx((x + w / 2, y + h / 2, z), (w - .003, h, .15), "liso:" + R.choice(cores), (0, 0, R.choice([0, 0, 0, .10]) if i == n - 1 else 0), .004); x += w
    return x


def planta(x, y, z, k=1.0, vaso="C4643F"):
    cil((x, y + .13 * k, z), .10 * k, .14 * k, .26 * k, "liso:" + vaso); cil((x, y + .255 * k, z), .125 * k, .125 * k, .02, "liso:4A3226", bev=0)
    for i in range(11):
        a = i * 2.4; L = (.38 + .22 * R.random()) * k; q = .30 + .55 * R.random(); vs, fs = [], []; w = .055 * k
        for s in range(7):
            u = s / 6; r = L * u * math.cos(1.25 - q * u * 1.3); h = y + .25 * k + L * (u * 1.15 - .55 * q * u * u); lw = w * math.sin(math.pi * min(1, u * .92 + .08)) + .003
            for e in (-1, 0, 1): vs.append((x + math.cos(a) * r - math.sin(a) * lw * e, h + (.012 if e == 0 else 0), z + math.sin(a) * r + math.cos(a) * lw * e))
        for s in range(6):
            for e in (0, 1): q0 = s * 3 + e; fs.append((q0, q0 + 1, q0 + 4, q0 + 3))
        malha(vs, fs, "folha:" + R.choice(["3F8A4E", "2F6F45", "5BA257"]))


def quarto():
    X0, X1, Z0, Z1, H = -3.1, 3.1, -2.2, 2.5, 2.75; pa, ba = "parede:9FA6DC", "painel:F2E2C4"
    cx((0, -.05, .15), (6.2, .1, 4.7), "piso:CF9259", bev=0); cx((0, H + .05, .15), (6.4, .1, 4.9), "liso:F6EBD6", bev=0)
    def parede(a, b, fixo, eixo, furos):                       # furos: [ini, fim, y0, y1]; metade de baixo com painel
        def bl(u0, u1, y0, y1, n, f=0, e=.12):
            if u1 - u0 < .01 or y1 - y0 < .01: return
            s = -1 if fixo < 0 else 1; c = fixo + s * (e / 2 - f)
            cx(((u0 + u1) / 2, (y0 + y1) / 2, c) if eixo == "x" else (c, (y0 + y1) / 2, (u0 + u1) / 2), (u1 - u0, y1 - y0, e) if eixo == "x" else (e, y1 - y0, u1 - u0), n, bev=.008 if f else 0)
        cortes = sorted({a, b, *[q for f in furos for q in f[:2]]})
        for u0, u1 in zip(cortes, cortes[1:]):
            f = next((f for f in furos if f[0] <= u0 and u1 <= f[1]), None)
            for y0, y1 in ([(0, H)] if not f else [(0, f[2]), (f[3], H)]):
                bl(u0, u1, y0, min(y1, .92), ba); bl(u0, u1, max(y0, .92), y1, pa)
                if y0 == 0 and y1 > .5:
                    bl(u0, u1, 0, .13, "liso:F6EBD6", .03); bl(u0, u1, .90, .96, "liso:F6EBD6", .035); n = max(1, round((u1 - u0) / .62)); w = (u1 - u0) / n
                    for i in range(n):
                        for v0, v1, y2, y3 in ((.07, w - .07, .20, .225), (.07, w - .07, .805, .83), (.07, .095, .20, .83), (w - .095, w - .07, .20, .83)): bl(u0 + i * w + v0, u0 + i * w + v1, y2, y3, ba, .014)
            bl(u0, u1, H - .10, H, "liso:F6EBD6", .05) if not f or f[3] < H - .1 else None
    parede(X0, X1, Z0, "x", [[.35, 1.95, 1.0, 2.25]]); parede(X0, X1, Z1, "x", []); parede(Z0 - .12, Z1 + .12, X1, "z", []); parede(Z0 - .12, Z1 + .12, X0, "z", [[-.35, .60, 0, 2.10]])
    # janela
    w = "liso:F8F0DF"; j, z = 1.15, Z0 - .04
    for a in ((j, 2.27, .06, 1.72, .10), (j, .98, .06, 1.80, .14)): cx((a[0], a[1], z + a[2]), (a[3], .09, a[4]), w)
    for x in (.33, 1.15, 1.97): cx((x, 1.62, z + (.06 if x != 1.15 else 0)), (.08, 1.28, .10), w)
    cx((j, 1.66, z), (1.6, .04, .05), w)
    cil((j, 2.42, Z0 + .13), .016, .016, 2.3, "metal:B98A4A", (0, 0, math.pi / 2)); pano(-.02, .42, .72, 2.41, Z0 + .13, "tecido:E2683F"); pano(1.90, 2.32, .72, 2.41, Z0 + .13, "tecido:E2683F")
    # porta: batente e corredor atras dela
    for zz in (-.39, .64): cx((X0, 1.05, zz), (.20, 2.14, .09), w)
    cx((X0, 2.14, .125), (.20, .10, 1.12), w)
    cx((-4.0, -.05, .2), (1.7, .1, 3.4), "piso:CF9259", bev=0); cx((-4.75, 1.35, .2), (.1, 2.8, 3.4), "parede:E9D3A6", bev=0); cx((-4.0, 1.35, -1.45), (1.7, 2.8, .1), "parede:E9D3A6", bev=0); cx((-4.0, 1.35, 1.85), (1.7, 2.8, .1), "parede:E9D3A6", bev=0); cx((-4.0, 2.75, .2), (1.7, .1, 3.4), "liso:F6EBD6", bev=0)
    cx((-4.68, .06, .2), (.03, .13, 3.3), w); cx((-4.67, 1.5, .15), (.03, .55, .42), "madeira:7A4A32"); cx((-4.655, 1.5, .15), (.02, .47, .34), "liso:8FC1C9")
    LUZES.append(((-3.95, 2.66, .2), 1.4, 3.0, 9))
    # cama
    B = 2.05; cx((B, .20, -1.15), (1.95, .22, 1.35), "madeira:8A5232"); [cx((B + a, .06, -1.15 + b), (.09, .14, .09), "madeira:6E3F27") for a in (-.88, .88) for b in (-.58, .58)]
    cx((3.03, .55, -1.15), (.09, .95, 1.42), "madeira:8A5232", bev=.03); fofo((B, .40, -1.15), (1.90, .24, 1.30), "tecido:F4EAD8", k=.7); fofo((B - .30, .475, -1.12), (1.36, .17, 1.42), "xadrez:2F5F9E", k=.8); fofo((B + .30, .545, -1.12), (.26, .10, 1.40), "tecido:F4EAD8", k=.9)
    fofo((2.74, .60, -1.15), (.40, .17, .82), "tecido:FFF6E6", (0, 0, .30), .95)
    # escrivaninha
    D = -1.35; cx((D, .735, -1.82), (1.55, .05, .66), "madeira:C98A4E", bev=.015); cx((D + .52, .42, -1.82), (.44, .58, .58), "madeira:B9793F"); [cx((D + .52, .57 - i * .185, -1.525), (.38, .155, .02), "madeira:D49A5E") for i in range(3)]; [bola((D + .52, .57 - i * .185, -1.505), .018, "metal:8F6B38", sub=2) for i in range(3)]
    for zz in (-1.55, -2.09): cx((D - .72, .36, zz), (.06, .72, .06), "madeira:B9793F")
    cil((D - .60, .775, -1.98), .085, .075, .03, "metal:3F7F78"); cil((D - .60, .93, -1.98), .011, .011, .30, "metal:3F7F78"); cil((D - .54, 1.10, -1.95), .115, .045, .15, "metal:3F7F78", (0, 0, .35)); bola((D - .555, 1.06, -1.95), .045, "luz:FFD9A0", sub=2)
    livros(D + .28, .76, -1.98, 7); cil((D + .10, .81, -2.0), .042, .046, .10, "liso:E8A93A"); [cil((D + .10 + a, .89, -2.0 + b), .006, .006, .16, "liso:" + c, (b * 4, 0, a * 5), 0, 8) for a, b, c in ((.012, .01, "C8483C"), (-.014, 0, "3E7C86"), (.0, -.016, "F0B93A"))]
    # prateleira, quadros, relogio
    cx((-1.35, 1.72, -2.09), (1.35, .035, .22), "madeira:8A5232"); [cx((-1.35 + a, 1.64, -2.12), (.03, .13, .15), "madeira:8A5232") for a in (-.5, .5)]; x = livros(-1.95, 1.738, -2.09, 11); planta(-.86, 1.738, -2.08, .42, "F0E4C8"); bola((-1.28, 1.83, -2.07), .09, "bolafut:F6F1E6")
    moldura(-.42, 1.72, -2.185, .52, .68, ["20284E", ("o", .0, .12, .13, 0, "F0B93A"), ("t", 0, -.22, .11, .30, "E9E2D0"), ("t", -.12, -.24, .05, .10, "C8483C"), ("t", .12, -.24, .05, .10, "C8483C")]); moldura(2.62, 1.75, -2.185, .56, .44, ["F0E4C8", ("t", -.08, -.15, .16, .20, "3E7C86"), ("t", .10, -.15, .13, .14, "2F5D50"), ("o", .13, .09, .045, 0, "E2683F")])
    # guarda-roupa na parede da camera, comoda e planta: aparecem no contraplano
    cx((1.9, 1.0, 2.2), (1.5, 2.0, .58), "madeira:9C5F38", bev=.02); [cx((1.9 + a, 1.02, 1.895), (.70, 1.82, .03), "madeira:B4713F") for a in (-.365, .365)]; [cil((1.9 + a, 1.0, 1.87), .012, .012, .16, "metal:B98A4A", (math.pi / 2, 0, 0)) for a in (-.06, .06)]
    cx((-1.2, .42, 2.24), (1.3, .80, .48), "madeira:C98A4E", bev=.02); [cx((-1.2 + a, .22 + b * .25, 1.99), (.58, .21, .02), "madeira:D49A5E") for a in (-.31, .31) for b in range(3)]; planta(-1.62, .82, 2.24, .7); livros(-1.1, .82, 2.24, 5); moldura_f(-1.2, 1.65)
    planta(-2.72, 0, -1.72, 1.25); planta(2.75, 0, 1.0, 1.0, "3E7C86")
    # tapete, cesto, papel amassado, violao, bola
    cil((.15, .008, .35), 1.25, 1.25, .016, "tapete:20407A", bev=.004, lados=72); cil((-.36, .15, -1.86), .11, .135, .30, "metal:3F7F78", bev=.01); [bola((-.36 + a, .30 + c, -1.86 + b), .055, "liso:FFF6E6", rug=.16, sub=2) for a, b, c in ((0, 0, .02), (.05, .04, 0), (-.05, .03, .01))]; bola((-.02, .05, -1.62), .05, "liso:FFF6E6", rug=.16, sub=2)
    G = 0.0; bola((.10, .30, -2.02), .19, "madeira:D08A45", (1, 1, .28)); bola((.10, .56, -2.05), .145, "madeira:D08A45", (1, 1, .32)); cil((.10, .34, -1.965), .055, .055, .012, "liso:3A2218", (math.pi / 2, 0, 0), 0); cx((.10, .88, -2.075), (.045, .56, .03), "madeira:6E3F27", (-.05, 0, 0)); cx((.10, 1.19, -2.095), (.075, .13, .03), "madeira:6E3F27")
    # luminaria do teto e tomada
    cil((0, 2.62, .2), .008, .008, .26, "liso:3A2218"); cil((0, 2.42, .2), .24, .10, .18, "tecido:F6E3B8"); bola((0, 2.38, .2), .07, "luz:FFE7C0", sub=2)
    # la fora (paisagem: luz simples, fora do mapa de luz)
    dentro = len(PECAS)
    cx((2, -.6, -9), (40, .1, 13), "folha:7DB356", bev=0)
    for i, (x, zz, r) in enumerate([(-1.5, -6, .8), (0, -6.6, 1.0), (1.3, -6, .75), (3.4, -6.4, 1.1), (4.8, -6, .8), (-3, -7, 1.2)]): bola((x, -.1, zz), r, "folha:" + ["4F9450", "3F8048"][i % 2], (1.15, .85, 1), .05)
    cx((3.3, .9, -11), (4.4, 3.4, 2), "parede:F4E6CB"); malha([(.8, 2.6, -9.7), (5.8, 2.6, -9.7), (5.8, 3.9, -11.2), (.8, 3.9, -11.2)], [(0, 1, 2, 3)], "liso:C9593A"); [cx((x, 1.2, -9.97), (.7, .9, .05), "liso:4F8FA6") for x in (2.2, 4.2)]
    FORA.extend(PECAS[dentro:]); del PECAS[dentro:]


def moldura_f(x, y): cx((x, y, 2.47), (.75, .52, .04), "madeira:7A4A32"); cx((x, y, 2.452), (.66, .43, .02), "liso:F6EBD6", bev=.002); [cil((x + a, y + b, 2.44), r, r, .006, "liso:" + c, (math.pi / 2, 0, 0), 0) for a, b, r, c in ((-.12, .02, .12, "E2683F"), (.10, -.05, .09, "3E7C86"))]
