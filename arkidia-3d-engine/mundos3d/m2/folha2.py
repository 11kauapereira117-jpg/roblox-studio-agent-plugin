"""TESTE 1: folha de personagens, expressoes e maos. blender -b -P folha2.py -- NPZ SAIDA"""
import sys, os; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]; from base_ import *; from mundo2 import rua; D, O = sys.argv[-2:]
s = comeca(1100, 620, 6); E = rua(cor_sol="FFF1DC", f_sol=4.0); ceu("A9D2F5", 1.4); E["vive"](1.); luz("AREA", (.2, -3, 2.2), (0, 0, .7), 55, "FFF3E2", 2.2)
for n, x, y, g, c, k in (("TEO", -.42, -.2, 10, "malandro", dict(maoE=("p", (.05, -.20, .14)), dirE=((.1, -.1, 1), (0, -1, 0)), dedosE=(.02, .02, .02, .0), abreE=1)), ("DUDU", .42, -.1, -10, "riso", dict(maoD=("p", (.10, -.10, .22)), dirD=((.2, 0, 1), (0, -1, 0)), dedosD=(1, 1, 1, .1))), ("JANA", -1.22, .05, 18, "surpresa", dict(maoE=("p", (-.06, -.18, .15)), dedosE=(.3, .3, .3, .2))), ("SEUPAULO", 1.28, .05, -18, "desconfia", dict(maoD=("p", (-.13, -.20, -.14)), maoE=("p", (-.13, -.20, -.10)), dedosE=(.8, .8, .8, .6), dedosD=(.8, .8, .8, .6)))):
    a = Papel(n, 1).fica(x, y, g, .10); q, _ = a.pose(1.); q["dirmixE"] = q["dirmixD"] = None; q["maoE"] = q["maoD"] = ("p", (.02, -.02, -.262)); q.update(k); q["cabeca"] = (0, -g * .3, 4); Ator(n, D).poe(q, vetor(c))
camera((.0, -2.75, .62), (.0, 0, .62), 33, (0, -.1, .8), 5); tira(O + "/b1.png")
for o in bpy.data.objects:
    if o.name.split("_")[0] in ("TEO", "DUDU", "JANA", "SEUPAULO"): o.hide_render = True
s.render.resolution_x = s.render.resolution_y = 275
T = Ator("TEO", D); U = Ator("DUDU", D)
for i, (A, n, c, m, cab) in enumerate(((T, "TEO", "susto", 1, (-6, 0, 0)), (T, "TEO", "choro", 2, (10, 0, 7)), (T, "TEO", "bravo", 3, (5, 8, 0)), (T, "TEO", "gargalha", 0, (-10, 0, -8)), (U, "DUDU", "medo", 1, (4, -10, 0)), (U, "DUDU", "desconfia", 3, (2, 14, -8)), (U, "DUDU", "triste", 0, (12, 0, 8)), (U, "DUDU", "alivio", 2, (-8, 0, 6)))):
    a = Papel(n, 1).fica(0, -1.2, 0, .1); q, _ = a.pose(1.); q["dirmixE"] = q["dirmixD"] = None; q["maoE"] = q["maoD"] = {0: ("p", (.02, -.03, -.26)), 1: ("p", (.04, -.17, .10)), 2: ("p", (-.10, -.17, .02)), 3: ("p", (.10, -.05, -.20))}[m]; q["cabeca"] = cab; q["dedosE"] = q["dedosD"] = {1: (0, 0, 0, 0), 3: (1, 1, 1, .8)}.get(m, (.4, .4, .4, .3))
    for B in (T, U):
        if B is not A: [setattr(o, "hide_render", True) for o in B.o.values()]
    A.poe(q, vetor(c)); camera((.12, -2.55, .92), (0, -1.2, .82), 58, (0, -1.35, .9), 4); tira(O + "/c%d.png" % i)
