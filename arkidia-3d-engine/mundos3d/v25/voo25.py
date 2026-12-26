"""Perda de gravidade: chaves prontas para "livre" (t, x, y do meio do corpo, z, giro, inclina, rola). Pe no chao = y .82."""
import math
def voo(x, z, t0, alto, giro=0, incl=0, rola=0, dur=1.3, dx=0, dz=0, vira=0, y0=.82, fim=6):
    """Sai do chao: puxao leve, desequilibra, acelera e depois fica boiando ate `fim`."""
    K = [[t0, x, y0, z, giro, 0, 0], [t0 + .22 * dur, x + .05 * dx, y0 + .07 * alto, z + .05 * dz, giro + .1 * vira, .35 * incl - 6, .4 * rola + 7], [t0 + .55 * dur, x + .35 * dx, y0 + .40 * alto, z + .35 * dz, giro + .5 * vira, .8 * incl, .8 * rola - 6], [t0 + dur, x + dx, y0 + alto, z + dz, giro + vira, incl, rola]]
    return [[round(v, 3) for v in k] for k in K + boia(x + dx, y0 + alto, z + dz, giro + vira, incl, rola, t0 + dur + .7, fim)]
def boia(x, y, z, giro=0, incl=0, rola=0, t0=0, fim=6, f=0, a=.09, t=.75):
    """Boiando no ar sem ponto fixo (f = fase, para cada um ter o seu tempo)."""
    n = max(2, int((fim - t0) / t) + 1); return [[round(t0 + i * t, 3), round(x + a * .6 * math.sin(i * 1.3 + f), 3), round(y + a * math.sin(i * 1.9 + f * 2), 3), round(z + a * .5 * math.cos(i * 1.1 + f), 3), round(giro + 9 * math.sin(i * .9 + f), 1), round(incl + 8 * math.sin(i * 1.5 + f), 1), round(rola + 9 * math.cos(i * 1.2 + f), 1)] for i in range(n)]
def desce(x, y, z, giro=0, incl=0, rola=0, t0=0, dur=1.6, y0=.82):
    """Volta controlada: desce, endireita, encosta e assenta."""
    return [[t0, x, y, z, giro, incl, rola], [t0 + .5 * dur, x, y0 + (y - y0) * .45, z, giro, incl * .4, rola * .3], [t0 + .9 * dur, x, y0 + .06, z, giro, 3, 0], [t0 + dur, x, y0, z, giro, 0, 0]]
