"""Ajudas comuns das cenas: dois atores com alvo um no outro, figurantes e camera por chaves."""
import numpy as np
from estudio2 import *; from atua2 import Papel, sua; from corpo2 import eu, un, rot
def cabeca_de(at): return lambda t: at.c.T["cabeca"] + at.c.R["cabeca"] @ np.array([0, -.13, .15]) if hasattr(at.c, "T") else np.array([0, 0, 1.])
def mistura(K, t):                                                           # camera: chaves (t, dict) com aceleracao e freada
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: u = (t - a) / (b - a); u = u * u * u * (u * (6 * u - 15) + 10); return {k: np.asarray(x[k], float) * (1 - u) + np.asarray(y[k], float) * u for k in x}
    return K[-1][1]
def mao_cam(t, f=.0035): return np.array([np.sin(t * 1.3) + .5 * np.sin(t * 2.9 + 1), .3 * np.sin(t * 1.1), .7 * np.sin(t * 1.7 + 2) + .3 * np.sin(t * 3.7)]) * f     # respiracao da camera, nunca tremor
def varre(dados, x, y, g=0):                                                 # figurante: varre a calcada
    a = Ator("JANA", dados); p = Papel("JANA", 2.2, .6).fica(x, y, g, .10, .06); p.em(0, bacia=(6, 0, 0), peito=(14, 0, 0), cara="leve"); p.k["olhar"] = [(0, (x + np.sin(np.radians(g)) * .7, y - np.cos(np.radians(g)) * .7, .1)), (3.4, (0, -1, .9)), (4.9, (x, y - .7, .1))]
    cabo = objeto("vass", *__import__("gente2").fio([(0, 0, 0), (0, 0, .55), (0, 0, 1.1)], [.011, .011], 10, 8, 1), MAT["madeira"], hx("C79A5E")); from mundo2 import caixa; esc = caixa("vassp", (0, 0, .0), (.26, .06, .12), "C7503E", "pano", .02)
    def vive(t):
        s_ = np.sin(t * 2.6); G = eu([0, g, 0]); o = np.array([x, y, 0]); pe = o + G @ np.array([-.12 + .24 * s_, -.42, .06]); tp = o + G @ np.array([.04 - .06 * s_, -.17, .93]); d = un(tp - pe); q, _ = p.pose(t); q["maoE"] = ("m", pe + d * .80); q["maoD"] = ("m", pe + d * .52); q["dirmixE"] = q["dirmixD"] = None; q["dedosE"] = q["dedosD"] = (.8, .8, .8, .7); q["peito"] = q["peito"] + np.array([0, 9 * s_, 0]); q["bacia"] = q["bacia"] + np.array([0, 6 * s_, 3 * s_]); q["raiz"] = q["raiz"] + np.array([.03 * s_, 0, 0]); a.poe(q, p.pose(t)[1])
        from mathutils import Vector; e = Vector(d).to_track_quat("Z", "Y"); cabo.rotation_mode = esc.rotation_mode = "QUATERNION"; cabo.location = esc.location = pe; cabo.rotation_quaternion = e; esc.rotation_quaternion = e
    return vive
def senta(dados, x, y, g):                                                   # figurante: Seu Paulo na mesa, le o jornal, espia a cena e balanca a cabeca
    a = Ator("SEUPAULO", dados); p = Papel("SEUPAULO", 1.1, .7).fica(x, y, g, .12); p.k["raiz"] = [(0, (x, y, -.27))]; r = eu([0, g, 0]); o = np.array([x, y, 0]); W = lambda v: o + r @ np.array(v, float)
    for l, sg in (("E", 1), ("D", -1)): p.pes[l] = [(-9, .1, W((sg * .12, -.42, 0)), g + sg * 8, 0)]; p.em(0, **{"mao" + l: ("p", (-.02, -.30, -.10), ((-.2, -1, .35), (-1, 0, 0))), "dedos" + l: (.6, .6, .6, .6)})
    p.k["olhar"] = [(0, W((0, -.5, .75))), (2.6, (0, -.6, .8)), (4.4, W((0, -.5, .75))), (7.5, (0, -.6, .8)), (9.5, W((0, -.5, .75)))]; p.em(0, cara="neutro", cintura=(6, 0, 0)); p.em(2.7, cara="malandro", inclina=(0, 0, 7)); p.em(4.5, cara="neutro", inclina=(0, 0, 0)); u, w = np.meshgrid(np.linspace(-1, 1, 24), np.linspace(-1, 1, 12)); V = np.stack([u * .21, .05 * np.abs(u) ** 1.4 - .05, w * .14], -1).reshape(-1, 3); ob = objeto("jornal", V, [(i * 24 + j, i * 24 + j + 1, (i + 1) * 24 + j + 1, (i + 1) * 24 + j) for i in range(11) for j in range(23)], MAT["papel"], hx("E9E3D2"))
    def vive(t):
        q, c = p.pose(t); a.poe(q, c); h = (a.c.T["maoE"] + a.c.T["maoD"]) / 2; ob.rotation_mode = "XYZ"; ob.location = h + r @ np.array([0, -.06, .03]); ob.rotation_euler = (-.35 + .02 * np.sin(t * 1.7), 0, np.radians(g))
    return vive
