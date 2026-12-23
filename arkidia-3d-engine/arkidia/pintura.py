"""Pincel de textura em numpy: tecido, costura, barra bordada, botao, remendo. Roupa rica com geometria simples.

A tela guarda RGB em sRGB 0..1, origem no canto de cima. As formas usam distancia ate a borda, entao ja saem com contorno suave."""
import math

import numpy as np


def cor(h, k=1.0):
    if not isinstance(h, str):
        return np.asarray(h, np.float32)
    return np.clip(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) * k, 0, 1)


def mistura(a, b, t):
    return cor(a) * (1 - t) + cor(b) * t


class Tela:
    def __init__(self, w, h, fundo="808080", semente=0):
        self.w, self.h = w, h
        self.p = np.empty((h, w, 3), np.float32)
        self.p[:] = cor(fundo)
        self.r = np.random.default_rng(semente)

    # ---- mascaras ----
    def _janela(self, x0, y0, x1, y1):
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(self.w, int(math.ceil(x1))), min(self.h, int(math.ceil(y1)))
        if x1 <= x0 or y1 <= y0:
            return None
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return slice(y0, y1), slice(x0, x1), X + .5, Y + .5

    def _por(self, j, d, c, alfa=1.0, modo="cobre"):
        """d: distancia ate a borda (negativa por dentro)."""
        a = (np.clip(.5 - d, 0, 1) * alfa)[..., None]
        q = self.p[j[0], j[1]]
        c = cor(c) if modo == "cobre" else q * cor(c)
        q[:] = q * (1 - a) + c * a

    def ret(self, x0, y0, x1, y1, c, r=0, alfa=1.0, modo="cobre", giro=0):
        g, cx, cy = math.radians(giro), (x0 + x1) / 2, (y0 + y1) / 2
        m = (abs(x1 - x0) + abs(y1 - y0)) if giro else 1
        j = self._janela(min(x0, x1) - m, min(y0, y1) - m, max(x0, x1) + m, max(y0, y1) + m)
        if not j:
            return
        X, Y = j[2] - cx, j[3] - cy
        X, Y = X * math.cos(g) + Y * math.sin(g), -X * math.sin(g) + Y * math.cos(g)
        qx, qy = np.abs(X) - abs(x1 - x0) / 2 + r, np.abs(Y) - abs(y1 - y0) / 2 + r
        self._por(j, np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r, c, alfa, modo)

    def disco(self, x, y, r, c, alfa=1.0, ry=None, modo="cobre"):
        ry = ry or r
        j = self._janela(x - r - 1, y - ry - 1, x + r + 1, y + ry + 1)
        if j:
            self._por(j, (np.hypot((j[2] - x) / r, (j[3] - y) / ry) - 1) * min(r, ry), c, alfa, modo)

    def linha(self, pts, larg, c, alfa=1.0, traco=None, modo="cobre"):
        """Linha quebrada; traco=(cheio, vazio) em pixels faz costura."""
        ini = 0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            if L < .01:
                continue
            j = self._janela(min(ax, bx) - larg - 1, min(ay, by) - larg - 1, max(ax, bx) + larg + 1, max(ay, by) + larg + 1)
            if j:
                t = ((j[2] - ax) * (bx - ax) + (j[3] - ay) * (by - ay)) / L
                u = np.clip(t, 0, L)
                d = np.hypot(j[2] - ax - (bx - ax) / L * u, j[3] - ay - (by - ay) / L * u) - larg / 2
                if traco:
                    f = np.mod(t + ini, sum(traco))
                    d = np.maximum(d, np.maximum(f - traco[0], -f))
                self._por(j, d, c, alfa, modo)
            ini += L

    def poli(self, pts, c, alfa=1.0, modo="cobre"):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        j = self._janela(min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1)
        if not j:
            return
        X, Y = j[2], j[3]
        dentro, d = np.zeros(X.shape, bool), np.full(X.shape, 1e9, np.float32)
        for (ax, ay), (bx, by) in zip(pts, [*pts[1:], pts[0]]):
            L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1
            t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L2, 0, 1)
            d = np.minimum(d, np.hypot(X - ax - (bx - ax) * t, Y - ay - (by - ay) * t))
            if ay != by:
                dentro ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        self._por(j, np.where(dentro, -d, d), c, alfa, modo)

    def estrela(self, x, y, r, c, n=5, dentro=.45, giro=-90, alfa=1.0):
        self.poli([(x + r * (1 if i % 2 == 0 else dentro) * math.cos(math.radians(giro + 180 * i / n)), y + r * (1 if i % 2 == 0 else dentro) * math.sin(math.radians(giro + 180 * i / n))) for i in range(2 * n)], c, alfa)

    def raio(self, x, y, r, c, alfa=1.0):
        self.poli([(x + r * a, y + r * b) for a, b in ((.15, -1), (-.55, .12), (-.06, .12), (-.2, 1), (.55, -.2), (.08, -.2), (.42, -1))], c, alfa)

    # ---- acabamentos ----
    def _nuvem(self, w, h, passo):
        """Ruido liso de media 0."""
        a = self.r.random((int(h / passo) + 3, int(w / passo) + 3)).astype(np.float32)
        y, x = np.arange(h) / passo, np.arange(w) / passo
        iy, ix = y.astype(int), x.astype(int)
        ty, tx = (y - iy)[:, None], (x - ix)[None]
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        g = lambda i, j: a[np.ix_(iy + i, ix + j)]
        return ((g(0, 0) * (1 - tx) + g(0, 1) * tx) * (1 - ty) + (g(1, 0) * (1 - tx) + g(1, 1) * tx) * ty).astype(np.float32) - .5

    def tecido(self, x, y, w, h, manchas=.10, trama=.035, passo=46):
        """Pano pintado a mao: manchas largas e trama fina."""
        q = self.p[y:y + h, x:x + w]
        h, w = q.shape[:2]
        k = 1 + self._nuvem(w, h, passo) * manchas * 2 + self._nuvem(w, h, passo / 4) * manchas
        k += trama * (self.r.random((h, w)) - .5) + trama * .5 * np.sin(np.arange(w) * 1.9)[None] * np.sin(np.arange(h) * 1.9)[:, None]
        q *= k[..., None]

    def sombra(self, x, y, w, h, topo=0.0, base=0.0, lados=0.0, faixa=.28):
        """Escurece as bordas de uma area, como sombra pintada."""
        q = self.p[y:y + h, x:x + w]
        h, w = q.shape[:2]
        v, u = np.linspace(0, 1, h, dtype=np.float32)[:, None], np.linspace(0, 1, w, dtype=np.float32)[None]
        k = 1 - topo * np.clip(1 - v / faixa, 0, 1) ** 2 - base * np.clip(1 - (1 - v) / faixa, 0, 1) ** 2 - lados * (np.clip(1 - u / faixa, 0, 1) ** 2 + np.clip(1 - (1 - u) / faixa, 0, 1) ** 2)
        q *= k[..., None]

    def dobras(self, x, y, w, h, n=5, forca=.16, vertical=True):
        """Vincos macios: uma linha escura e outra clara ao lado."""
        for _ in range(n):
            if vertical:
                a = x + self.r.uniform(.08, .92) * w
                pts = [(a, y + h * self.r.uniform(0, .5)), (a + self.r.uniform(-.06, .06) * w, y + h * self.r.uniform(.55, .8)), (a + self.r.uniform(-.1, .1) * w, y + h)]
            else:
                b, s = y + self.r.uniform(.1, .9) * h, self.r.choice((-1, 1))
                pts = [(x + w * (.5 - s * .5), b), (x + w * (.5 - s * .2), b + self.r.uniform(-.05, .08) * h), (x + w * (.5 + s * .12), b + self.r.uniform(-.02, .12) * h)]
            for L, a in ((11, forca * .35), (6, forca * .5), (2.6, forca)):
                self.linha(pts, L, (0, 0, 0), a)
            self.linha([(p[0] + (4 if vertical else 0), p[1] + (0 if vertical else 5)) for p in pts], 2.4, (1, 1, 1), forca * .55)

    def barra(self, x0, x1, y, h, c, d, desenho="zigue"):
        """Barra bordada horizontal: faixa da cor c com desenho da cor d."""
        self.ret(x0, y, x1, y + h, c)
        self.linha([(x0, y - 1), (x1, y - 1)], 2.5, (0, 0, 0), .35)
        m, p = y + h / 2, h * .9
        n = max(1, round((x1 - x0) / p))
        p = (x1 - x0) / n
        for i in range(n):
            a = x0 + i * p
            if desenho == "zigue":
                self.linha([(a, m + h * .24), (a + p / 2, m - h * .24), (a + p, m + h * .24)], h * .15, d)
            elif desenho == "losango":
                self.poli([(a + p * .12, m), (a + p / 2, m - h * .3), (a + p * .88, m), (a + p / 2, m + h * .3)], d)
            elif desenho == "ponto":
                self.disco(a + p / 2, m, h * .20, d)
            elif desenho == "onda":
                self.linha([(a + p * k / 6, m + h * .2 * math.sin(2 * math.pi * k / 6)) for k in range(7)], h * .15, d)
            elif desenho == "costura":
                self.linha([(a + p * .2, m), (a + p * .8, m)], h * .16, d)

    def remendo(self, x, y, t, c, linha="F4EBD8", giro=-8):
        self.ret(x - t * .54, y - t * .60, x + t * .54, y + t * .60, (0, 0, 0), 4, .25, giro=giro)
        self.ret(x - t * .5, y - t * .56, x + t * .5, y + t * .56, c, 3, giro=giro)
        g = math.radians(giro)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for k in range(4):
                u = (k + .5) / 4
                px, py = (a[0] + (b[0] - a[0]) * u) * t * .5, (a[1] + (b[1] - a[1]) * u) * t * .56
                dx, dy = (0, t * .11) if a[1] == b[1] else (t * .11, 0)
                r = lambda X, Y: (x + X * math.cos(g) - Y * math.sin(g), y + X * math.sin(g) + Y * math.cos(g))
                self.linha([r(px - dx, py - dy), r(px + dx, py + dy)], 2.6, linha)

    def botao(self, x, y, r, c):
        self.disco(x + 1, y + 2, r * 1.15, (0, 0, 0), .4)
        self.disco(x, y, r, c)
        self.disco(x - r * .25, y - r * .3, r * .45, (1, 1, 1), .45)
        self.disco(x, y, r * .28, cor(c, .45))


def mechas(w, h, raiz, meio, ponta, brilho, semente=0, faixas=9):
    """Textura de cabelo: fios verticais, raiz escura, ponta clara e faixas da cor de destaque."""
    r = np.random.default_rng(semente)
    t = Tela(w, h, meio, semente)
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    p = cor(raiz) * np.clip(1 - v / .35, 0, 1) + cor(meio) * np.clip(np.minimum(v / .35, (1 - v) / .55 + .0), 0, 1) + cor(ponta) * np.clip((v - .45) / .55, 0, 1)
    fio = np.zeros(w, np.float32)
    for f, a in ((7, .16), (19, .12), (53, .07)):
        fio += a * np.interp(np.arange(w) * f / w, np.arange(f + 1), np.append(q := r.uniform(-1, 1, f), q[0]))
    t.p[:] = np.broadcast_to(p, t.p.shape) * (1 + fio)[None, :, None]
    for i in range(faixas):
        x, a, b = (i + r.uniform(.2, .8)) * w / faixas, r.uniform(.12, .45), r.uniform(.8, 1.02)
        L, d = w * r.uniform(.012, .030), r.uniform(-.02, .02) * w
        t.poli([(x, a * h), (x + L + d * .5, (a + b) / 2 * h), (x + d, b * h), (x - L * .6 + d * .5, (a + b) / 2 * h)], brilho)
    return t
