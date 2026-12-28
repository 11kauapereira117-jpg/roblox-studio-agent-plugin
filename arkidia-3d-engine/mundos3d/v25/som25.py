"""som25.py: som da V2.4 + elo que rompe, perda de gravidade, papel, carimbo, sofa, agua, buzina e latido. Tudo sintetizado aqui (sem licenca de terceiros)."""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v24"]
import som24, som20, som21
S, H, SR, filtro, T_, R_, ru, osc = som24.S, som24.H, som24.SR, som24.filtro, som24.T_, som24.R_, som24.ru, som24.osc
def _p(x, t, f0, f1): return np.exp(-((t - f0) / f1) ** 2)


def elo_rompe():                                                            # elastico que estica, arrebenta e recolhe
    t = T_(.62); u = np.maximum(0, t - .10); return H.est(.35 * osc(240 + 900 * t / .10) * (t < .10) * (t / .10) ** 2 + (t >= .10) * (1.1 * osc(110 + 420 * np.exp(-u * 34)) * np.exp(-u * 15) + .9 * ru(40, t, 1200, 6000) * np.exp(-u * 85) + .35 * osc(620 * np.exp(-u * 5) + 90) * np.exp(-u * 9)))
def sem_peso():                                                             # gravidade indo embora: tom que sobe com tremor e ar
    t = T_(1.35); f = 150 + 560 * (t / 1.35) ** 1.7; e = np.minimum(t * 12, 1) * np.minimum((1.35 - t) * 3.2, 1); return H.est((.55 * osc(f + 9 * np.sin(2 * np.pi * 6.5 * t)) + .25 * osc(f * 1.5) + .30 * ru(41, t, 500, 2600) * (t / 1.35)) * e)
def sem_volta():                                                            # o contrario: desce e assenta
    t = T_(1.35); f = 150 + 560 * (1 - t / 1.35) ** 1.7; e = np.minimum(t * 12, 1) * np.minimum((1.35 - t) * 5, 1); return H.est((.55 * osc(f + 7 * np.sin(2 * np.pi * 6 * t)) + .25 * osc(f * 1.5) + .2 * ru(42, t, 500, 2200)) * e)
def carimbo25(): t = T_(.28); return H.est(1.1 * osc(95 + 120 * np.exp(-t * 50)) * np.exp(-t * 20) + .8 * ru(43, t, 700, 3600) * np.exp(-t * 75))
def papel25(): t = T_(1.1); g = np.abs(np.sin(2 * np.pi * 7 * t)) ** 2; return H.est(ru(44, t, 1800, 6500) * (.25 + .75 * g) * np.sin(np.pi * t / 1.1) ** .7)
def sofa25(): t = T_(.6); return H.est(1.0 * osc(62 + 60 * np.exp(-t * 18)) * np.exp(-t * 9) + .55 * ru(45, t, 150, 900) * np.exp(-t * 11) + .16 * osc(330 + 60 * np.sin(2 * np.pi * 9 * t)) * _p(0, t, .22, .09))
def splash25(): t = T_(1.5); return H.est(1.0 * ru(46, t, 350, 5200) * np.minimum(t * 60, 1) * np.exp(-t * 3.6) + .9 * osc(70 + 90 * np.exp(-t * 16)) * np.exp(-t * 10) + sum(.22 * osc(500 + 420 * i % 700 + 700 * np.maximum(0, t - a)) * (t > a) * np.exp(-np.maximum(0, t - a) * 24) for i, a in enumerate((.35, .5, .62, .8, .95, 1.15))))
def buzina25(): t = T_(.42); e = ((t < .14) | (t > .20)) * np.minimum((.42 - t) * 20, 1) * np.minimum(t * 60, 1); return H.est(np.tanh(1.5 * (osc(415 + 0 * t) + osc(523 + 0 * t))) * e)
def moita25(): t = T_(.5); return H.est(ru(47, t, 1400, 5600) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.exp(-t * 6))
def latido25():                                                             # latidinho de cachorro pequeno, duas vezes
    t = T_(.55); x = np.zeros(len(t))
    for a in (.02, .27): u = np.maximum(0, t - a); x += (t > a) * np.tanh(3 * osc(430 + 420 * np.exp(-((u - .04) / .035) ** 2))) * np.exp(-u * 20) * np.minimum(u * 90, 1)
    return H.est(filtro(x, "bandpass", (350, 3200)) + .25 * ru(48, t, 700, 3000) * (np.abs(x) > .15) * .5)
MEUS = [elo_rompe, sem_peso, sem_volta, carimbo25, papel25, sofa25, splash25, buzina25, moita25, latido25]
S.PROPRIOS.update({f.__name__: f for f in MEUS}); som20.AMB.update({k: v for k, v in {"rua25": som20.AMB["rua"], "praca": som20.AMB["rua"], "sala": som20.AMB.get("casa", []), "apto": som20.AMB.get("casa", []), "escritorio": som20.AMB.get("casa", []), "academia": som20.AMB.get("casa", [])}.items()})
