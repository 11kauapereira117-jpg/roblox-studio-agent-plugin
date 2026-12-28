import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from estudio2 import *; D, O = sys.argv[-2:]
s = comeca(1400, 700, 10); ceu("BFD4E8", .55); luz("AREA", (-2, -3, 3.2), (0, 0, .8), 160, "FFE2BC", 1.4); luz("AREA", (2.6, 1.6, 2.4), (0, 0, 1), 130, "BFE4FF", 1.2)
objeto("chao", [(-9, -9, 0), (9, -9, 0), (9, 5, 0), (-9, 5, 0)], [(0, 1, 2, 3)], material("ch", .8, cor="C9B79C"), hx("C9B79C")); Q = []
def p0(x, g=0, **k): c = np.cos(np.radians(g)); s_ = np.sin(np.radians(g)); r = lambda a, b: (x + a * c - b * s_, a * s_ + b * c, 0); d = dict(raiz=(x, 0, -.012), gira=g, maoE=("p", (.06, -.05, -.31)), maoD=("p", (.06, -.05, -.31)), peE=(r(.095, 0), g + 12, 0, 0), peD=(r(-.095, 0), g - 12, 0, 0)); d.update(k); return d
A = [("TEO", 0, "riso", {}), ("TEO", 38, "surpresa", dict(maoE=("p", (.10, -.22, -.02)), dirE=((.2, -.3, 1), (.2, -1, 0)), dedosE=(.1, .1, .15, .1), abreE=1, abreD=1, maoD=("p", (.14, -.20, -.06)), dirD=((.3, -.3, 1), (.2, -1, 0)), dedosD=(.1, .1, .1, .1))), ("TEO", 150, "neutro", {}), ("DUDU", 0, "gargalha", {}), ("DUDU", -40, "desconfia", dict(maoE=("p", (.0, -.18, -.20)), dedosE=(1, 1, 1, .8))), ("DUDU", 180, "neutro", {})]
for i, (n, g, c, k) in enumerate(A): a = Ator(n, D); a.poe(p0(-1.55 + i * .62, g, **k), vetor(c))
camera((0, -6, .95), (0, 0, .58), 112); t = time.time(); tira(O + "/r1.png"); print("TEMPO", time.time() - t)
s.render.resolution_x = 1400; camera((-1.25, -3.2, .95), (-1.24, 0, .90), 150); tira(O + "/r2.png"); camera((.62, -3.2, 1.0), (.62, 0, .95), 150); tira(O + "/r3.png")
