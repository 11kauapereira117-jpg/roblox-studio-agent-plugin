"""Pecas novas da V1.2. blender -b -P pecas12.py -- SAIDA"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from forma import Malha, V, contato, limpar, objeto, salvar
limpar(); L = []
m = Malha(); r = 5.2                                                       # coxinha gigante: gota empanada, 14 m de altura
p = [(0, 1.6), (.25, 2.9), (.9, 4.1), (2.0, 5.0), (3.4, 5.35), (4.8, 5.1), (6.2, 4.3), (7.6, 3.25), (9.0, 2.25), (10.4, 1.45), (11.8, .92), (13.0, .60), (13.7, .34), (14.0, .05)]
z = np.linspace(0, 14, 90); q = np.interp(z, [a for a, _ in p], [b for _, b in p]); q = np.convolve(np.pad(q, 4, "edge"), np.hanning(9) / np.hanning(9).sum(), "valid")
m.aneis([(a, b, b, .25 * math.sin(a * .30), 0) for a, b in zip(z, q)], "D98A36", "casca", seg=110); v = m.v[0]; n = v * (1, 1, 0); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-6
def grao(v, f, s): return np.sin(v[:, 0] * f + s) * np.sin(v[:, 1] * f * 1.13 + s * 2) * np.sin(v[:, 2] * f * .93 + s * 3)
v += n * (.16 * grao(v, 1.3, 1) + .10 * grao(v, 3.1, 2) + .07 * grao(v, 6.7, 5))[:, None]; L.append(objeto("coxinha", m))
m = Malha(); m.torno([(0, .085), (.01, .09), (.24, .115), (.25, .11)], "C2392F", em=(0, 0, 0), seg=20); [m.caixa((.022, .006, .20), "EDE6D8", b=.002, em=(.105 * math.sin(a), -.105 * math.cos(a), .02), R=np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])) for a in np.arange(8) * math.pi / 4]
rr = np.random.default_rng(3); [m.bola(.032 + .012 * rr.random(), "F0E2B8", em=(*(rr.normal(0, .045, 2)), .25 + .05 * rr.random()), seg=8, an=6) for _ in range(34)]; L.append(objeto("pipoca", m))
m = Malha(); m.bola(.028, "F0E2B8", seg=8, an=6); L.append(objeto("grao", m))
contato(L[:1], 2.0, 10, .5); contato(L[1:2], .08, 10, .5); salvar(sys.argv[sys.argv.index("--") + 1] + "/pecas12.glb"); print("FEITO")
