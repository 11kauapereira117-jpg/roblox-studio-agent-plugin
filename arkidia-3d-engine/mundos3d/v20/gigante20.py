"""Gigante da V2.0: o mesmo da V1.8, com o labio redondo fechado (a emenda aparecia no close). blender -b -P gigante20.py -- LIB"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v18", os.path.dirname(os.path.abspath(__file__)) + "/../v17"]
import numpy as np
import gigante18 as G
_t = G.tubo


def tubo(ob, P, r, *a, **k):
    if len(P) > 8 and np.allclose(P[0], P[-1]): P = list(P) + list(P[1:4])           # anel: passa por cima do proprio comeco
    return _t(ob, P, r, *a, **k)


G.tubo = tubo
if __name__ == "__main__":
    for k in range(G.N): G.mao(k, k / (G.N - 1))
    G.manga(); G.cabeca(); G.corpo(); G.exporta("gigante")
