import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + "/cenas2"]; from base_ import *; from mundo2 import rua; D, O = sys.argv[-2:]
s = comeca(760, 760, 8); E = rua(cor_sol="FFF1DC", f_sol=4.0); ceu("A9D2F5", 1.35); E["vive"](1.)
for n, x, y, g, c, k in (("TEO", 0, -.1, 12, "malandro", dict(maoE=("p", (.03, -.24, -.10)), cotovE=(1, .4, -.4))), ("DUDU", 1.08, .1, -14, "riso", dict(maoD=("p", (.08, -.12, .27)), cotovD=(1, .3, .0))), ("JANA", -1.05, .15, 22, "surpresa", {}), ("SEUPAULO", 2.0, .9, -30, "desconfia", {})):
    a = Papel(n, 1).fica(x, y, g, .11); q, _ = a.pose(1.); q["dirmixE"] = q["dirmixD"] = None; q["maoE"] = q["maoD"] = ("p", (.01, -.02, -.283)); q.update(k); q["cabeca"] = (0, -g * .3, 5); Ator(n, D).poe(q, vetor(c))
camera((.05, -2.3, .52), (.05, 0, .66), 30, (0, -.1, .8), 4); tira(O + "/b1.png"); camera((.35, -1.5, 1.0), (.03, -.1, .90), 62, (0, -.25, 1.), 2.8); tira(O + "/b2.png")
