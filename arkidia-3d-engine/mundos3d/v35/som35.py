"""som35.py: som da V3.0 + sons e trilha ORIGINAIS da V3.5 (tudo calculado aqui, sem gravacao de terceiros). fecha: python3 som35.py CENAS.json PASTA FONTE SAIDA [NARRACAO]
Novos: portal_abre, portal_ronco, portal_fecha, bolo_cai, chinelada, choro35 (trilha curta: violao, cavaquinho e pandeiro; muda em T_VIRA e para em T_PARA)."""
import json, os, sys
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + "/../v30"]
import fecha30
from som28 import S, H, SR, filtro, T_, R_, ru, osc, _sala, _iguala
T_VIRA, T_PARA, T_FIM = map(float, os.environ.get("CHORO35", "2.2,7.42,8.4").split(","))   # segundos: vira, para, acaba
def portal_abre(): t = T_(1.5); f = 60 + 210 * np.exp(-t * 5); return H.est(_sala(1.1 * np.tanh(2.4 * osc(f)) * np.exp(-t * 3.2) + .9 * ru(351, t, 500, 6500) * np.minimum(t * 40, 1) * np.exp(-t * 4) + sum(.10 * osc(q * (1 + .012 * np.sin(2 * np.pi * 5 * t))) for q in (880, 1318, 1760, 2637)) * np.exp(-t * 2.2), 1.0, .3))
def portal_ronco(): t = T_(3.0); m = .6 + .4 * np.sin(2 * np.pi * 3.1 * t); return H.est((.6 * osc(62 + 3 * np.sin(2 * np.pi * .8 * t)) + .25 * osc(124.6) * m + .5 * ru(352, t, 180, 1100) * m) * np.minimum(t * 5, 1) * np.minimum((3 - t) * 3, 1))
def portal_fecha(): t = T_(.75); a = np.minimum(t / .42, 1); x = ru(353, t, 300, 5000) * a ** 3 * (t < .42) + .5 * osc(90 + 500 * a ** 2) * a ** 2 * (t < .42); u = np.maximum(0, t - .42); return H.est(x + 1.2 * osc(420 * np.exp(-u * 18) + 60) * np.exp(-u * 16) * (t >= .42))
def bolo_cai(): t = T_(.8); r = 1.2 * osc(62 + 120 * np.exp(-t * 30)) * np.exp(-t * 13) + 1.0 * ru(354, t, 250, 2600) * np.exp(-t * 14); g = sum(ru(355 + k, np.maximum(0, t - a), 500, 3000) * np.exp(-np.maximum(0, t - a) * 40) * (t > a) * .4 for k, a in enumerate((.10, .17, .26))); return H.est(r + g)
def chinelada(): t = T_(.5); return H.est(1.3 * ru(359, t, 700, 5200) * np.exp(-t * 60) + .9 * osc(210 + 160 * np.exp(-t * 40)) * np.exp(-t * 24) + .3 * ru(360, np.maximum(0, t - .02), 300, 1500) * np.exp(-t * 22))
def corda(f, d, br=.5, sem=1):                                              # corda dedilhada
    n = int(SR / f); r = R_(sem); b = filtro(r.uniform(-1, 1, n * 3), "lowpass", 1200 + 5200 * br)[n:2 * n]; m = int(d * SR); k = m // n + 2; L = [b]
    for _ in range(k): b = (.5 * (b + np.roll(b, 1))) * (.9965 if f < 200 else .990); L.append(b)
    x = np.concatenate(L)[:m]; return x * np.minimum((d - np.arange(m) / SR) * 30, 1)
def choro35():
    n = int(T_FIM * SR); X = np.zeros(n); bt = 60 / 126; hz = lambda m: 440 * 2 ** ((m - 69) / 12); k0 = [0]
    def poe(t, y, g):
        i = int(t * SR); j = min(n, i + len(y)); X[i:j] += g * y[:max(0, j - i)]
    A = [(48, (64, 67, 72)), (45, (64, 67, 73)), (50, (65, 69, 74)), (43, (65, 67, 71))]
    for i in range(5): poe(i * bt * .98, corda(hz((45, 45, 46, 46, 47)[i]), .5, .2, i), .55); poe(i * bt * .98 + bt / 2, corda(hz((69, 72, 70, 73, 71)[i]), .22, .5, 20 + i), .30)      # suspense de fininho
    t = T_VIRA; c = 0
    while t < T_PARA - .05:
        b, ac = A[(c // 2) % 4]; poe(t, corda(hz(b if c % 2 == 0 else b + 7), .55, .18, 40 + c), .62)                                          # baixo do violao
        for q, g in ((.25, .20), (.5, .30), (.75, .22)):                    # cavaquinho sincopado
            if t + q * bt < T_PARA: [poe(t + q * bt + .006 * z, corda(hz(m), .20, .75, 80 + c + z), g * .5) for z, m in enumerate(ac)]
        for q, g in ((0, .22), (.25, .08), (.5, .12), (.75, .10)):          # pandeiro
            if t + q * bt < T_PARA: u = T_(.09); poe(t + q * bt, ru(400 + c, u, 5000, 11000) * np.exp(-u * 55), g)
        me = (76, 79, 81, 79, 77, 74, 71, 72, 76, 74, 72, 69)[c % 12]; poe(t + (bt / 2 if c % 3 else 0), corda(hz(me), .42, .6, 160 + c), .34); t += bt; c += 1
    return H.est(_iguala(_sala(X, .5, .10)))
C_DUR, C_VAZIO0, C_VAZIO1 = map(float, os.environ.get("CARINHO35", "60,-1,-1").split(","))      # duracao; trecho em que a musica respira (so o fundo)
def carinho35():                                                            # violao dedilhado com fundo macio: comeca leve, cresce, respira no trecho vazio e fecha em repouso
    n = int(C_DUR * SR); X = np.zeros(n); F_ = np.zeros(n); bt = 60 / 76; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def poe(Y, t, y, g):
        i = int(t * SR); j = min(n, i + len(y))
        if i < n: Y[i:j] += g * y[:j - i]
    A = [(48, 55, 60, 64, 67), (43, 55, 59, 62, 67), (45, 52, 57, 60, 64), (41, 53, 57, 60, 65), (48, 55, 60, 64, 67), (40, 55, 59, 64, 67), (41, 53, 57, 60, 69), (43, 50, 55, 59, 62)]; me = (76, None, 74, 72, 71, None, 72, None, 69, 72, 71, 67, 69, None, 67, None, 76, 77, 76, 72, 74, 71, 67, None, 69, 72, 77, 76, 74, None, 71, None); t = 0; c = 0
    while t < C_DUR - 3:
        a = A[c % 8]; v = C_VAZIO0 <= t < C_VAZIO1; g = .55 + .45 * min(1, t / (C_DUR * .5))
        for q, m in enumerate((0, 2, 3, 4, 3, 2, 4, 3)):
            if not v or q == 0: poe(X, t + q * bt / 2 + .004 * (q % 3), corda(hz(a[m]), 1.9, .22 if m else .12, 900 + c * 9 + q), (.42 if m == 0 else .27) * g)
        for q in range(4):
            m = me[(c * 4 + q) % 32]
            if m and not v and c > 1 and t + q * bt < C_DUR - 4: u = T_(1.7); poe(X, t + q * bt + .01, osc(hz(m) + 1.1 * np.sin(2 * np.pi * 4.6 * u) * np.minimum(u, 1)) * np.minimum(u * 18, 1) * np.exp(-u * 1.9) + .16 * osc(hz(m) * 2.001 + 0 * u) * np.exp(-u * 5), .13 * g)
        u = T_(4 * bt + 1.4); e = np.minimum(u / 1.1, 1) * np.minimum((4 * bt + 1.4 - u) / 1.4, 1)
        for m in a[1:]: poe(F_, t, sum(osc(hz(m) * d + 0 * u) for d in (.998, 1.0, 1.003)) * e, .020 * g)
        t += 4 * bt; c += 1
    u = T_(3.0); [poe(X, C_DUR - 3 + .05 * i, corda(hz(m), 2.9, .2, 1300 + i), .34) for i, m in enumerate((48, 55, 60, 64, 72))]
    return H.est(_iguala(_sala(X + F_, .9, .22)))
def panela35(): t = T_(5.0); r = R_(361); b = np.zeros(len(t)); [b.__setitem__(slice(i, i + 900), b[i:i + 900] + osc(r.uniform(260, 620) * (1 + np.arange(900) / 2200))[:900] * np.exp(-np.arange(900) / 210) * r.uniform(.2, .7)) if i + 900 < len(b) else None for i in r.integers(0, len(b) - 901, 150)]; return H.est((b + .10 * ru(362, t, 1500, 7000)) * np.minimum(t * 4, 1) * np.minimum((5 - t) * 3, 1))
def louca35(): t = T_(.9); return H.est(sum(np.exp(-np.maximum(0, t - a) * 14) * (t > a) * sum(osc(f * k_ + 0 * t) for k_ in (1, 2.31, 3.87)) * .3 for a, f in ((0, 1180), (.09, 1430), (.17, 980), (.30, 1610), (.42, 1250))) + .4 * ru(363, t, 2500, 9000) * np.exp(-t * 12))
def bipe35(): t = T_(.16); return H.est(osc(1480 + 0 * t) * np.minimum(t * 200, 1) * np.exp(-t * 16))
def clique35(): t = T_(.22); return H.est(ru(364, t, 1800, 9000) * (np.exp(-t * 90) + .8 * np.exp(-np.abs(t - .09) * 160)))
def some35(): t = T_(2.2); return H.est(sum(osc(f * (1 + .10 * t) + 0 * t) * np.exp(-np.maximum(0, t - a) * 2.4) * (t > a) for a, f in ((0, 660), (.12, 880), (.24, 1108), (.38, 1318), (.55, 1760))) * .25 + .22 * ru(365, t, 3000, 9000) * np.exp(-t * 1.8) * np.minimum(t * 4, 1))
DIRETO = ("choro35", "carinho35")
S.PROPRIOS.update({f.__name__: (lambda f=f: f() if f.__name__ in DIRETO else _iguala(f())) for f in (carinho35, panela35, louca35, bipe35, clique35, some35, portal_abre, portal_ronco, portal_fecha, bolo_cai, chinelada, choro35)})
if __name__ == "__main__":
    fecha30.fecha24.E.update(json.load(open(sys.argv[1])).get("estilo_legenda", {})); fecha30.fecha21.legenda = fecha30.fecha24.legenda; fecha30.fecha21.main(*sys.argv[1:])
