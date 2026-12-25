"""som23.py: som da V2.2 + gigante. Le `colosso` e `monstro` do plano e poe sozinho o passo gigante no quadro em que o pe toca o chao. Tudo sintetizado aqui (sem licenca de terceiros)."""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v22"]
import som22, som20
S, H, SR, filtro, T_, R_ = som20.S, som20.H, som20.SR, som20.filtro, som20.T_, som20.R_
ru = lambda k, t, a, b: filtro(R_(k).normal(0, 1, len(t)), "bandpass", (a, b))
osc = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)


def passo_gigante():                                                        # peso (queda de 85 para 38 Hz), estalo que o celular consegue tocar e poeira
    t = T_(.9); return H.est(1.1 * np.tanh(2.2 * osc(38 + 47 * np.exp(-t * 16))) * np.exp(-t * 6.5) + .9 * ru(61, t, 140, 700) * np.exp(-t * 15) + .28 * ru(62, t, 900, 3800) * np.exp(-np.maximum(0, t - .03) * 7) * (t > .03))


def tombo_gigante():
    t = T_(2.2); return H.est(1.2 * np.tanh(3 * osc(32 + 60 * np.exp(-t * 9))) * np.exp(-t * 2.6) + 1.1 * ru(63, t, 110, 800) * np.exp(-t * 6) + .5 * ru(64, t, 500, 3000) * np.exp(-t * 2.4) * (.6 + .4 * np.sin(2 * np.pi * 17 * t)))


def _voz(f, t, F, k, sopro):                                                # garganta: serra + sopro passando por formantes
    p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(p * n) / n for n in range(1, 24)) + sopro * R_(k).normal(0, 1, len(t)); return sum(g * filtro(x, "bandpass", (a, b)) for a, b, g in F)


def inspira(): t = T_(.95); return H.est(ru(65, t, 500, 3600) * (t / .95) ** 1.6 * (.8 + .2 * np.sin(2 * np.pi * 9 * t)) + .35 * _voz(120 + 90 * t, t, ((300, 900, 1),), 66, .3) * (t / .95) ** 2)
def espirro(): t = T_(1.5); e = np.exp(-t * 4.2); return H.est(1.3 * _voz(150 - 60 * np.minimum(t * 2, 1), t, ((280, 900, 1.2), (1200, 2600, .7)), 67, 1.4) * e + 1.0 * ru(68, t, 1200, 6500) * np.exp(-t * 5) + .9 * osc(45 + 60 * np.exp(-t * 14)) * np.exp(-t * 5) + .35 * ru(69, t, 200, 1500) * np.exp(-t * 2))
def rugido():
    t = T_(1.7); e = np.minimum(t * 7, 1) * np.clip((1.7 - t) / .6, 0, 1); f = (62 + 26 * np.sin(np.pi * np.minimum(t / 1.5, 1))) * (1 + .07 * np.sin(2 * np.pi * 23 * t)); return H.est(np.tanh(2.0 * _voz(f, t, ((90, 420, 1.2), (480, 1100, .9), (1500, 2800, .35)), 70, .9)) * e * (.72 + .28 * np.sin(2 * np.pi * 27 * t)))
def mordida(): t = T_(.4); return H.est(osc(70 + 90 * np.exp(-t * 30)) * np.exp(-t * 13) + .9 * ru(71, t, 900, 4200) * np.exp(-t * 48) + .6 * ru(72, t, 300, 1200) * np.exp(-np.maximum(0, t - .05) * 30) * (t > .05))
def enxame():                                                               # milhares de pes e maos trocando de lugar
    t = T_(1.6); r = R_(73); x = np.zeros(len(t))
    for i in range(260): s = int(r.random() ** .8 * 1.42 * SR); n = int(.05 * SR); u = np.arange(n) / SR; x[s:s + n] += (r.random() * .7 + .3) * np.sin(2 * np.pi * (240 + 900 * r.random()) * u) * np.exp(-u * 90)
    return H.est(x + .25 * ru(74, t, 500, 3000) * np.sin(np.pi * t / 1.6))
def brilho(): t = T_(1.0); return H.est(sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0, t - a) * 7) * (t > a) for f, a in ((1047, 0), (1319, .06), (1568, .12), (2093, .18))))
def gritaria():                                                             # muitas vozinhas agudas descendo
    t = T_(1.5); r = R_(75); x = np.zeros(len(t))
    for i in range(16): a = r.random() * .35; f = (420 + 520 * r.random()) * (1 + .25 * np.sin(np.pi * np.clip((t - a) / 1.0, 0, 1))) * (1 + .02 * np.sin(2 * np.pi * (5 + 3 * r.random()) * t)); x += _voz(f, t, ((700, 1300, 1), (1800, 3000, .5)), 80 + i, .2) * (t > a) * np.exp(-np.maximum(0, t - a - .5) * 3.2)
    return H.est(x)
def ronco(): t = T_(1.1); return H.est(_voz(74 + 8 * np.sin(2 * np.pi * 1 * t), t, ((200, 700, 1), (900, 1700, .4)), 97, .8) * np.sin(np.pi * t / 1.1) ** 2 * (.5 + .5 * np.sin(2 * np.pi * 24 * t)))


S.PROPRIOS.update({f.__name__: f for f in (passo_gigante, tombo_gigante, inspira, espirro, rugido, mordida, enxame, brilho, gritaria, ronco)})
som20.AMB.update({"vale": [("passaros", .010), ("murmurio", .014)], "floresta": [("passaros", .018)], "muralha": [("murmurio", .024), ("multidao", .014)]})
_antes = som20.automatica


def curva(K, s):
    a = K[0]
    for b in K[1:]:
        if s <= b[0]: u = max(0, min(1, (s - a[0]) / max(1e-6, b[0] - a[0]))); return [x + (y - x) * u for x, y in zip(a[1:3], b[1:3])]
        a = b
    return a[1:3]


def automatica(C):
    F, A = _antes(C); P = C["planos"]
    for i, p in enumerate(P):
        t0 = p["t"]; z = P[i + 1]["t"] if i + 1 < len(P) else C["dur"]; c = p.get("colosso"); vo = max(.05, min(.34, 11 / p["camera"]["vista"] ** .85)) if isinstance(p["camera"].get("vista"), (int, float)) else .15
        if not c: continue
        em = c.get("em", [0, 0, 0]); cao = c.get("forma", 0) == 1; q = c.get("D" if cao else "H", {})
        if isinstance(em[0], list) and (q.get("anda") or cao):
            f = q.get("fase0", 0.0); ps = q.get("passo", 7.0); ps = ps if isinstance(ps, (int, float)) else 7.0; s = 0.0; a = curva(em, 0)
            while s < z - t0:
                s += 1 / 60; b = curva(em, s); g = f + math.dist(a, b) / (52.0 if cao else 4 * ps * 1.4); a = b
                for k, tom in ((0, 1.0), (.5, .93)):
                    if math.floor(g + k) > math.floor(f + k): F.append([t0 + s, "passo_gigante", 1.9 * max(.16, vo) * (.8 if cao else 1), .5, tom * (1.12 if cao else 1)])
                f = g
    return F, A


som20.automatica = automatica; montar = som20.montar
