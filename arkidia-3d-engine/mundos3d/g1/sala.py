"""Quarto de dia, claro e cheio, no estilo de referencias/gelo: parede listrada clara, janela, quadros, estante, cama, luminaria. sala() cria tudo; luz() acende sem estourar."""
from boneco import *
import random
def cx(n, c, t, h, r=.03, rot=0, **k): o = bloco(n, t[0], t[1], 0, t[2], mat(h, **k), min(r, t[0] / 2.1, t[1] / 2.1, t[2] / 2.1)); o.location = (c[0], c[1], c[2]); o.rotation_euler = (0, 0, math.radians(rot)); return o
def quadro(x, z, w, h, y, fundo, D, mold="8A5636"):
    cx("moldura", (x, y, z), (w, .07, h), mold, .025); cx("tela", (x, y - .035, z + .06), (w - .12, .03, h - .12), fundo, .004)
    for n, (a, b, r, c) in enumerate(D): bola("arte", (x + a, y - .052 - n * .002, z + h / 2 + b), (r if isinstance(r, float) else r[0], .004, r if isinstance(r, float) else r[1]), mat(c))
def sala():
    Y = 2.7
    for i in range(24): cx("papel", (-4.6 + i * .4, Y + .1, 0), (.4, .1, 8), "EADFCB" if i % 2 else "DCE3D2", .001)
    cx("chao", (0, 0, -.12), (12, 9, .12), "B98A5E", .01); [cx("tabua", (0, -2.2 + i * .42, -.004), (12, .405, .01), c, .004) for i, c in enumerate(["C39468", "BA8A5C", "C79A6E", "B58557"] * 3)]; cx("rodape", (0, Y, 0), (12, .08, .22), "F1EADD", .02)
    for i, (r, c) in enumerate(((1.45, "E9A08C"), (1.18, "F1E3C6"), (.90, "8FC1B5"), (.60, "F1E3C6"), (.32, "E9A08C"))): bola("tapete", (0, .1, .004 + i * .004), (r, r * .8, .022), mat(c, .9, .4), n=40)
    cx("jan", (-1.75, Y, 1.55), (1.5, .10, 1.75), "F4EFE4", .03); cx("vidro", (-1.75, Y - .04, 1.65), (1.3, .04, 1.55), "A9CFE6", .005, luz=.55); [bola("nuv", (-1.75 + a, Y - .07, 2.55 + b), (r, .004, r * .5), mat("EAF2F6", .8, luz=.5)) for a, b, r in ((-.2, .1, .22), (.02, .04, .2), (.3, -.3, .2))]; bola("morro", (-1.9, Y - .068, 1.62), (.6, .004, .32), mat("86B96B", luz=.3)); cx("trav", (-1.75, Y - .07, 1.65), (.06, .05, 1.55), "F4EFE4", .01); cx("trav", (-1.75, Y - .07, 2.38), (1.3, .05, .06), "F4EFE4", .01); cx("varao", (-1.75, Y - .14, 3.42), (2.2, .06, .06), "9A6A42", .025)
    for x0 in (-2.62, -.98):
        for i in range(5): tubo("cort", [(x0 + i * .085, Y - .14, 3.42), (x0 + i * .085 + .01, Y - .15, 1.2)], .058, mat("7FB5AC", .85, .3), n=14)
    quadro(.62, 2.55, .62, .52, Y, "BFE0EA", ((-.05, -.10, (.22, .10), "5E9E6A"), (.12, .08, .055, "E9B44C"))); quadro(.10, 2.12, .40, .48, Y, "F3DFC4", ((0, -.02, (.10, .13), "D77A61"), (0, .10, (.05, .06), "6B4A35"))); quadro(1.30, 2.28, .50, .66, Y, "D9D0EA", ((0, -.08, (.13, .10), "8069A8"), (0, .08, .08, "F0C9A0")), "6E8C7E")
    cx("est", (2.45, Y - .22, 0), (1.35, .42, 2.05), "A06B43", .03); random.seed(5)
    for k in range(3):
        cx("prat", (2.45, Y - .40, .20 + k * .62), (1.2, .12, .53), "6F4830", .01); x = 1.92
        while x < 2.95: w = random.uniform(.06, .11); h = random.uniform(.30, .46); cx("livro", (x + w / 2, Y - .47, .21 + k * .62), (w, .14, h), random.choice(["C9665A", "5E8FB8", "E0B45C", "79A88B", "8E78B5", "F0E6D4", "D98F6A"]), .012); x += w + .008
    cx("vaso", (2.1, Y - .30, 2.05), (.24, .24, .22), "D98F6A", .04); [tubo("folha", [(2.1, Y - .30, 2.22), (2.1 + .16 * cos(a), Y - .30 + .12 * sin(a), 2.50), (2.1 + .30 * cos(a), Y - .30 + .2 * sin(a), 2.55 + .06 * sin(3 * a))], lambda u: .045 * sin(pi * min(.97, u + .08)) + .006, mat("5E9E5B", .6)) for a in (i * .9 for i in range(7))]; bola("globo", (2.75, Y - .32, 2.27), .19, mat("5E9CC4", .45)); cx("globob", (2.75, Y - .32, 2.05), (.2, .2, .05), "9A6A42", .02)
    cx("cama", (-2.55, 1.2, .1), (1.5, 2.6, .42), "9A6A42", .06); cx("colch", (-2.55, 1.15, .46), (1.42, 2.5, .30), "F1EADD", .10, trama=.3); cx("cober", (-2.55, .7, .55), (1.50, 1.7, .26), "D98474", .11, trama=.4); cx("trave", (-2.55, 2.28, 0), (1.56, .14, 1.35), "9A6A42", .06); cx("fronha", (-2.55, 2.0, .74), (1.0, .42, .26), "F4F0E6", .12)
    [cx("faixa", (-2.55, .05 + i * .36, .585), (1.515, .10, .235), "F1D9A8", .04) for i in range(4)]
    cx("criado", (-1.35, 2.25, 0), (.62, .55, .78), "A9744B", .04); cx("gav", (-1.35, 1.97, .42), (.48, .03, .24), "C08A5C", .012); bola("pux", (-1.35, 1.94, .54), .03, mat("E3C27A", .35)); tubo("abj0", [(-1.35, 2.25, .78), (-1.35, 2.25, 1.10)], .035, mat("E3C27A", .35)); tubo("abaj", [(-1.35, 2.25, 1.05), (-1.35, 2.25, 1.42)], lambda u: .24 - .09 * u, mat("F4D9A4", .8, luz=.55), n=28)
    bola("bolaj", (1.55, 1.35, .22), .22, mat("6FA8C9", .45)); bola("bolaj2", (1.55, 1.35, .22), (.224, .06, .224), mat("F1E3C6", .45)); cx("caixa", (1.25, 2.2, 0), (.62, .5, .42), "7FB5AC", .04); [bola("urso", c, r, mat("B07C50", .9, .5)) for c, r in (((1.18, 2.12, .60), (.17, .15, .19)), ((1.18, 2.08, .86), .13), ((1.07, 2.10, .97), .05), ((1.29, 2.10, .97), .05))]; bola("foc", (1.18, 1.965, .83), (.055, .04, .04), mat("E8CFA6", .9)); [bola("ou", (1.18 + g * .045, 1.955, .90), .014, mat("0B0908", .4)) for g in (1, -1)]
    for i in range(11): u = i / 10; bola("lam", (-.75 + 3.3 * u, Y - .10, 3.36 - .22 * sin(pi * u)), .036, mat("FFE0A0", luz=1.6), n=14)
    tubo("fio", [(-.75 + 3.3 * u, Y - .08, 3.40 - .22 * sin(pi * u)) for u in (i / 20 for i in range(21))], .007, mat("6E6052"), n=6)
def despertador(pai):
    m = mat("3E9CA3", .38, brilho=.15); g = mat("D9A441", .32, brilho=.2)
    def disco(n, r, y0, y1, mm, rr): o = bloco(n, 2 * r, 2 * r, y0, y1, mm, rr, e=2, pai=pai, rz=rr); [setattr(v, "co", (v.co.x, v.co.z, v.co.y)) for v in o.data.vertices]; o.data.flip_normals(); return o
    disco("rel", .245, -.10, .10, m, .035); disco("mostra", .205, -.112, -.08, mat("F1EADA", .6), .008)
    for i in range(12): a = pi * i / 6; L = .028 if i % 3 else .04; o = bloco("tic", .016 if i % 3 else .024, .008, 0, L, mat("3A3430", .6), .003, pai=pai); o.location = (.170 * sin(a), -.114, .170 * cos(a)); o.rotation_euler = (0, a + pi, 0)
    pt = []
    for w, L, a in ((.026, .10, -.9), (.018, .145, .35)): o = bloco("pont", w, .010, -.02, L, mat("3A3430", .6), .004, pai=pai); o.location = (0, -.121, 0); o.rotation_euler = (0, a, 0); pt.append(o)
    bola("pino", (0, -.126, 0), (.022, .01, .022), g, pai)
    for s in (1, -1): o = bola("sino", (0, 0, 0), (.105, .105, .080), g, pai); o.location = (s * .125, 0, .245); o.rotation_euler = (0, s * .5, 0); tubo("pe", [(s * .11, 0, -.20), (s * .17, 0, -.285)], .024, g, pai)
    mt = vazio("martelo", (0, 0, .20), pai); tubo("mh", [(0, 0, 0), (0, 0, .15)], .012, mat("3A3430", .5), mt); bola("mb", (0, 0, .16), .036, mat("3A3430", .5), mt); return mt, pt
def luz(exp=0., sol=2.6):
    s = bpy.context.scene; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = cor("D3DEEA"); b.inputs[1].default_value = .62
    def lp(t, p, a, e, c, tam): d = bpy.data.lights.new(t, t); d.energy = e; d.color = cor(c)[:3]; o = bpy.data.objects.new(t, d); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); (setattr(d, "angle", tam) if t == "SUN" else setattr(d, "size", tam)); return o
    lp("SUN", (-3.2, -3.6, 5.0), (0, .3, 1), sol, "FFE3BC", .09); lp("AREA", (2.6, .9, 2.9), (0, 0, 1.7), 38, "FFC79A", 1.2); lp("AREA", (2.4, -3.2, 2.2), (0, 0, 1.5), 34, "E8EEFF", 2.4)
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - High Contrast"; s.view_settings.exposure = exp
