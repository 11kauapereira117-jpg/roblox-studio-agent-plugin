"""A foto do avo: ele com o bone turquesa que hoje e do Teo, e o Teo pequeno no colo do abraco. blender -b -P foto2.py -- NPZ SAIDA.png"""
import sys, os; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]; from base_ import *; from mundo2 import rua; import rosto2; D, O = sys.argv[-2:]
s = comeca(560, 420, 24); E = rua(cor_sol="FFE2B0", f_sol=3.6); ceu("F0DDB8", 1.2); E["vive"](0); V, T = Ator("SEUPAULO", D), Ator("TEO", D)
f = dict(V.r.f); f.update(bone=1, oculos=None, cabelo="D8D5CE"); r = rosto2.Rosto(f); velho = V.r.fixas(); V.r = r; r.fixas(); r._fx += [q for q in velho if q[0] == "bigode"]
f = dict(T.r.f); f.update(bone=0, cab_tipo=None); T.r = rosto2.Rosto(f)
v = Papel("SEUPAULO", 1).fica(-.16, 0, 8, .1); q, _ = v.pose(1.); q["maoE"] = ("p", (.10, -.10, -.18)); q["maoD"] = ("p", (.02, -.02, -.262)); q["elastico"] = .6; q["cabeca"] = (4, 6, -9); q["dirmixE"] = q["dirmixD"] = None; V.poe(q, vetor(["riso", dict(abre=.2, palpE=.95, palpD=.95)]))
t = Papel("TEO", 1).fica(.24, -.14, -8, .1); q, _ = t.pose(1.); q["esc"] = (.74, .74, .74); q["esc_cab"] = (.86, .86, .86); q["raiz"] = q["raiz"] + np.array([0, 0, -.11]); q["maoE"] = ("p", (.10, -.05, .20)); q["maoD"] = ("p", (.02, -.02, -.2)); q["cabeca"] = (-4, -4, 9); q["dirmixE"] = q["dirmixD"] = None; T.poe(q, vetor("gargalha"))
camera((.05, -2.3, .80), (.03, 0, .74), 50, (0, 0, .8), 5); tira(O)
