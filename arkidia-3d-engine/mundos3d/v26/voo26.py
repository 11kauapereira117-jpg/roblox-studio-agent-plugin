"""Perda e volta da gravidade da V2.6: antes de subir o corpo desequilibra; ao descer freia, encosta e assenta. Chaves para "livre"."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../v25")
from voo25 import boia
def voo(x, z, t0, alto, giro=0, incl=0, rola=0, dur=1.3, dx=0, dz=0, vira=0, y0=.82, fim=6, tropeco=.30):
    """tropeco = segundos de desequilibrio no chao (tomba para tras, joga o peso para a frente) antes de os pes sairem."""
    q = tropeco; K = [[t0, x, y0, z, giro, 0, 0]]
    if q: K += [[t0 + .45 * q, x - .03 * dx, y0 + .015, z, giro - 6, -13, 9], [t0 + q, x + .04 * dx, y0 + .06, z + .03 * dz, giro + 5, 12, -8]]
    d = dur - q if dur > q + .4 else dur; a = t0 + q; K += [[a + .28 * d, x + .14 * dx, y0 + .13 * alto, z + .12 * dz, giro + .2 * vira, .3 * incl - 9, .3 * rola + 9], [a + .62 * d, x + .5 * dx, y0 + .56 * alto, z + .5 * dz, giro + .6 * vira, .8 * incl + 6, .85 * rola - 7], [a + d, x + dx, y0 + alto, z + dz, giro + vira, incl, rola]]
    return [[round(v, 3) for v in k] for k in K] + boia(x + dx, y0 + alto, z + dz, giro + vira, incl, rola, a + d + .6, max(fim, a + d + 2))
def desce(x, y, z, giro=0, incl=0, rola=0, t0=0, dur=1.6, y0=.82):
    """Desce rapido no alto, freia perto do chao, encosta na ponta do pe e recupera o equilibrio."""
    h = y - y0; return [[round(v, 3) for v in k] for k in ([[min(0, t0 - .5), x, y + .06, z, giro - 5, incl, rola - 6]] if t0 > 0 else []) + [[t0, x, y, z, giro, incl, rola], [t0 + .34 * dur, x, y0 + h * .46, z, giro + 6, incl * .55, rola * .6], [t0 + .68 * dur, x, y0 + h * .12, z, giro, incl * .15 - 5, rola * .2], [t0 + .88 * dur, x, y0 + .03, z, giro, 7, -4], [t0 + dur, x, y0, z, giro, 9, 3], [t0 + dur + .22, x, y0, z, giro, -4, -2], [t0 + dur + .45, x, y0, z, giro, 0, 0]]]
