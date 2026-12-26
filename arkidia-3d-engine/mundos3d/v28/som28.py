"""som28.py: som da V2.7 + EFEITOS CONHECIDOS (o tipo que todo mundo reconhece). Gravacoes CC0 em som/ (fontes no LEIA.md) e classicos refeitos aqui; nenhum audio de meme com dono.
Uso com parcimonia: no maximo 1 a cada 8 s, sempre depois da fala, no lugar de outro efeito e nunca junto (LIMITE; o diretor28.py confere)."""
import os, sys
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v27"]
import som27
from som27 import S, H, SR, filtro, T_, R_, ru, osc
LIMITE = 8.0; GRAVADOS = ["risada_plateia", "risadinha", "oooh_plateia", "aplauso", "grilos", "suspense", "acertou", "sanfona"]
_g = lambda n: (lambda: H.est(sf.read(f"{AQUI}/som/{n}.ogg")[0]))


def _iguala(x): x = np.asarray(x); return x * .9 / max(1e-6, np.abs(x).max())
def _sala(x, d=1.0, g=.25, seed=5):                                        # eco curto de sala: tira a cara de som de computador
    r = R_(seed); n = int(d * SR); i = filtro(r.normal(0, 1, n), "bandpass", (180, 3800)) * np.exp(-np.arange(n) / SR * 6.5 / d); m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(i, m), m); z = np.zeros(m); z[:len(x)] = x; return z + g * y / (np.abs(y).max() + 1e-9) * np.abs(x).max()
def bum_choque():                                                           # batida grave e seca da revelacao
    t = T_(1.1); x = np.tanh(3.2 * osc(47 + 95 * np.exp(-t * 26)) * np.exp(-t * 3.6)) + .5 * ru(281, t, 120, 1400) * np.exp(-t * 60); return H.est(_sala(x, 1.3, .30))
def _trompa(f, d, treme=0.0, desce=0.0):
    t = T_(d); fr = f * (1 - desce * t / d) * (1 + treme * np.sin(2 * np.pi * 6.2 * t) * np.minimum(t * 3, 1)); p = 2 * np.pi * np.cumsum(fr) / SR; wa = .35 + .65 * np.sin(np.pi * np.minimum(t / d, 1)) ** .7
    return sum(np.sin(k * p) / k ** 1.05 * np.exp(-((k * f - 900 * wa - 250) / 900.0) ** 2) for k in range(1, 15)) * np.minimum(t * 28, 1) * np.minimum((d - t) * 14, 1)
def deu_ruim(): return H.est(_sala(np.concatenate([_trompa(293.7, .30), _trompa(277.2, .30), _trompa(261.6, .30), _trompa(246.9, .95, .022, .05)]), .7, .18))
def tum_dum_tss():                                                          # fecho de piada: dois tambores e prato
    n = int(1.7 * SR); x = np.zeros(n)
    for a, f, g in ((0, 150, .8), (.17, 105, 1.0)):
        t = T_(.5); y = g * (osc(f + 70 * np.exp(-t * 40)) * np.exp(-t * 13) + .35 * ru(int(f), t, 300, 2600) * np.exp(-t * 55)); k = int(a * SR); x[k:k + len(y)] += y
    t = T_(1.25); y = (.55 * ru(283, t, 3200, 9500) + .12 * sum(osc(q + 0 * t) for q in (3170, 4230, 5390))) * np.exp(-t * 3.8) * np.minimum(t * 400, 1); k = int(.42 * SR); x[k:k + len(y)] += y[:n - k]; return H.est(_sala(x, .5, .12))
def disco_risca():                                                          # tudo para: agulha arrastada no disco
    t = T_(.62); v = np.interp(t, [0, .10, .20, .34, .62], [1, -1.6, 1.9, -1.1, 0]); p = np.cumsum(v) / SR; r = R_(284); m = filtro(r.normal(0, 1, SR), "bandpass", (400, 3600)); i = ((p + .35) * SR * 1.1).astype(int) % SR; return H.est(np.tanh(2.2 * m[i] * np.abs(v) ** .7) * np.minimum((.62 - t) * 12, 1))
def errou(): t = T_(.75); x = np.sign(osc(155 + 0 * t)) + np.sign(osc(164 + 0 * t)); return H.est(filtro(x, "bandpass", (110, 2400)) * np.minimum(t * 90, 1) * np.minimum((.75 - t) * 25, 1))
def mola_boing(): t = T_(.9); f = 190 + 120 * np.exp(-t * 5) * np.sin(2 * np.pi * (15 - 6 * t) * t); return H.est((osc(f) + .4 * osc(2 * f) + .2 * osc(3.02 * f)) * np.exp(-t * 4.6) * np.minimum(t * 200, 1))
CRIADOS = [bum_choque, deu_ruim, tum_dum_tss, disco_risca, errou, mola_boing]; FAMOSOS = GRAVADOS + [f.__name__ for f in CRIADOS]
S.PROPRIOS.update({**{n: _g(n) for n in GRAVADOS}, **{f.__name__: (lambda f=f: _iguala(f())) for f in CRIADOS}})
# que efeito cabe em cada emocao (o diretor escolhe; nunca automatico)
COMBINA = {"vergonha28": ["grilos", "oooh_plateia"], "sarcasmo": ["tum_dum_tss", "risada_plateia"], "indignado28": ["disco_risca", "errou"], "surpresa28": ["bum_choque"], "medo28": ["suspense"], "derrota": ["deu_ruim"], "vitoria": ["aplauso", "acertou"]}
