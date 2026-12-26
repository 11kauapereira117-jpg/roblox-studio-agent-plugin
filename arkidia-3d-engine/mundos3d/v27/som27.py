"""som27.py: som da V2.5 + estadio. Torcida, apito, chute, cabecada, rede, gol, passo pesado, alavanca, chuva por dentro. Tudo sintetizado aqui."""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v25"]
import som25
from som25 import S, H, SR, filtro, T_, R_, ru, osc, som20


def _torcida(d, seed, vozes=70, f0=(130, 330), sobe=0.0):                   # muita gente junta: vogais cantadas fora de fase, sem chiado
    t = T_(d); r = R_(seed); x = np.zeros(len(t))
    for i in range(vozes):
        f = r.uniform(*f0) * (1 + sobe * t / d) * (1 + .018 * np.sin(2 * np.pi * r.uniform(.4, 2.2) * t + r.uniform(0, 6.3))); a = .45 + .55 * np.sin(2 * np.pi * r.uniform(.15, .7) * t + r.uniform(0, 6.3)) ** 2; p = 2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6.3); x += a * (np.sin(p) + .55 * np.sin(2 * p) + .38 * np.sin(3 * p) + .2 * np.sin(4 * p))
    x = filtro(x / np.sqrt(vozes), "bandpass", (180, 1500)); return t, x
def torcida27(): t, x = _torcida(6.0, 71); k = int(.5 * SR); y = x.copy(); w = np.linspace(0, 1, k); y[:k] = x[:k] * w + x[-k:] * (1 - w); return H.est(y[:-k] * .5)
def grito_gol(): t, x = _torcida(3.4, 72, 90, (200, 460), .10); return H.est(1.5 * x * np.minimum(t * 9, 1) * np.exp(-np.maximum(0, t - 1.4) * 1.3))
def uuuh(): t, x = _torcida(1.9, 73, 60, (150, 300), -.28); return H.est(1.3 * x * np.minimum(t * 7, 1) * np.minimum((1.9 - t) * 1.6, 1))
def apito27():                                                              # apito de juiz: bolinha batendo dentro
    t = T_(.62); e = (np.minimum(t * 60, 1) * np.minimum((.62 - t) * 14, 1)) * (.62 + .38 * np.sin(2 * np.pi * 34 * t)); return H.est((.55 * osc(2150 + 30 * np.sin(2 * np.pi * 34 * t)) + .30 * osc(2420 + 0 * t) + .10 * ru(74, t, 2000, 5000)) * e * .8)
def chute27(): t = T_(.36); return H.est(1.3 * np.tanh(2 * osc(72 + 190 * np.exp(-t * 48))) * np.exp(-t * 15) + .7 * ru(75, t, 500, 3200) * np.exp(-t * 70))
def cabecada27(): t = T_(.50); return H.est(1.2 * np.tanh(1.8 * osc(95 + 160 * np.exp(-t * 34))) * np.exp(-t * 11) + .45 * osc(310 + 120 * np.exp(-t * 20)) * np.exp(-t * 17) + .6 * ru(76, t, 700, 3500) * np.exp(-t * 85))
def rede27(): t = T_(.75); return H.est(1.1 * ru(77, t, 900, 4200) * np.minimum(t * 40, 1) * np.exp(-t * 8) * (.6 + .4 * np.sin(2 * np.pi * 26 * t)) + .5 * osc(85 + 0 * t) * np.exp(-t * 14))
def alavanca27(): t = T_(.42); return H.est(sum((t > a) * np.exp(-np.maximum(0, t - a) * 55) * (.8 * osc(190 + 60 * i + 0 * t) + .6 * ru(78 + i, t, 900, 3600)) for i, a in enumerate((.0, .11, .24))))
def chuva27():
    t = T_(2.6); r = R_(79); x = np.zeros(len(t))
    for a in np.sort(r.uniform(0, 2.4, 46)): u = np.maximum(0, t - a); f = r.uniform(520, 1250); x += (t > a) * r.uniform(.3, 1) * osc(f + 900 * u) * np.exp(-u * 38)
    return H.est(.7 * x + .10 * ru(80, t, 500, 2400))
def corre27():                                                              # passinhos rapidos de gente pequena na madeira
    t = T_(1.2); r = R_(81); x = np.zeros(len(t))
    for a in np.arange(0, 1.12, .085) + r.uniform(0, .03, 14)[:len(np.arange(0, 1.12, .085))]: u = np.maximum(0, t - a); x += (t > a) * r.uniform(.5, 1) * (osc(150 + 0 * t) + .5 * ru(82, t, 500, 1800)) * np.exp(-u * 60)
    return H.est(x)
MEUS = [torcida27, grito_gol, uuuh, apito27, chute27, cabecada27, rede27, alavanca27, chuva27, corre27]
S.PROPRIOS.update({f.__name__: f for f in MEUS})
som20.AMB.update({"estadio": [("torcida27", .070)], "tarde": [("torcida27", .075)], "tunel": [("torcida27", .026)], "grama": [("torcida27", .024)], "vestiario": [("amb_fundo", .010)], "oficina": [("murmurio", .008)], **{k: [("torcida27", .010), ("murmurio", .008)] for k in ("torso", "peito", "cabeca", "pernas", "pe")}})
