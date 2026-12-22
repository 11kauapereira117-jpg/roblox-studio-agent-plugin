"""Tabela 3D do ruido Perlin do Blender (mesma funcao de dispersao), periodica a cada 16 celulas. Evita recalcular por pixel."""
import numpy as np

CELULAS, POR_CELULA = 16, 8


def _dispersar(x, y, z):
    u = np.uint32

    def rot(v, k):
        return (v << u(k)) | (v >> u(32 - k))
    with np.errstate(over="ignore"):
        s = u(0xdeadbeef + (3 << 2) + 13)
        a, b, c = s + x.astype(u), s + y.astype(u), s + z.astype(u)
        for p, q, k in ((2, 1, 14), (0, 2, 11), (1, 0, 25), (2, 1, 16), (0, 2, 4), (1, 0, 14), (2, 1, 24)):
            v = [a, b, c]
            v[p] = (v[p] ^ v[q]) - rot(v[q], k)
            a, b, c = v
    return c


def tabela():
    n = CELULAS * POR_CELULA
    e = (np.arange(n) + .5) / POR_CELULA
    z, y, x = np.meshgrid(e, e, e, indexing="ij")
    i = [np.floor(v).astype(np.int64) for v in (x, y, z)]
    f = [(v - q).astype(np.float32) for v, q in zip((x, y, z), i)]
    t = [v * v * v * (v * (v * 6 - 15) + 10) for v in f]
    soma = np.zeros((n, n, n), np.float32)
    for k in range(8):
        d = [k & 1, k >> 1 & 1, k >> 2 & 1]
        h = _dispersar(*[(q + o) % CELULAS for q, o in zip(i, d)]) & 15
        px, py, pz = (v - o for v, o in zip(f, d))
        u = np.where(h < 8, px, py)
        v = np.where(h < 4, py, np.where((h == 12) | (h == 14), px, pz))
        g = np.where(h & 1, -u, u) + np.where(h & 2, -v, v)
        w = 1
        for q, o in zip(t, d):
            w = w * (q if o else 1 - q)
        soma += g * w
    return .9820 * soma


def gravar(arq):
    tabela().astype(np.float16).tofile(arq)
