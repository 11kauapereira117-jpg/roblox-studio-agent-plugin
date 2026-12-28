"""ATUACAO do motor 2. Cada parte do corpo segue seus alvos com MASSA propria (recua antes, passa do ponto, assenta); o olho vai primeiro, a cabeca atras, o tronco por ultimo.
Papel(nome).k["canal"] = [(t, valor[, tempo do gesto])]. Canais: raiz gira bacia cintura peito inclina(cabeca) ombroE/D cotovE/D dedosE/D abreE/D incha mole tam; maos: maoE/D = (t, (espaco, ponto, (dedos,palma)|None)); pes: passo(); olhar; cara."""
import numpy as np
from corpo2 import eu, un
from rosto2 import vetor, CH
MASSA = dict(raiz=(2.1, .72, -.15), gira=(1.7, .85, -.1), bacia=(2.0, .62, -.3), cintura=(2.2, .60, -.35), peito=(2.4, .55, -.45), inclina=(2.9, .50, -.35), ombro=(3.2, .55, -.3), cotov=(2.0, .8, 0), mao=(3.0, .62, -.30), dir=(2.8, .60, -.2), dedos=(4.4, .62, -.25), abre=(4.4, .6, 0), incha=(2.6, .38, -.1), mole=(3, .3, 0), olho=(9, .95, 0), cab=(2.5, .62, -.22), cara=(4.6, .72, -.12), sobr=(5.6, .60, -.18))
_C = {}
def degrau(m, dur):                                                          # resposta 0->1 de uma parte com massa m a um pedido que leva "dur" s
    c = (m, round(dur, 3))
    if c in _C: return _C[c]
    f, z, r = m; p = 1 / 240; k1, k2, k3 = z / (np.pi * f), 1 / (2 * np.pi * f) ** 2, r * z / (2 * np.pi * f); N = 1200; y = yd = xa = 0.; S = np.zeros(N + 1)
    for i in range(N):
        u = min(1, i * p / max(dur, 1e-3)); x = u * u * (3 - 2 * u); xd = (x - xa) / p; xa = x; y += p * yd; yd += p * (x + k3 * xd - y - k1 * yd) / max(k2, 1.1 * (p * p / 4 + p * k1 / 2)); S[i + 1] = y
    _C[c] = S; return S
def d_(m, dur, t):
    if t <= 0: return 0.
    S = degrau(m, dur); q = t * 240; i = int(q); return 1. if i >= 1199 else S[i] + (S[i + 1] - S[i]) * (q - i)
def pesos(K, t, m, dur=.12):                                                 # peso de cada chave neste instante (soma 1)
    n = len(K); g = [1.] + [d_(m, K[i][2] if len(K[i]) > 2 and K[i][2] else dur, t - K[i][0]) for i in range(1, n)] + [0.]; return [g[i] - g[i + 1] for i in range(n)]
sua = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
class Papel:
    def __init__(s, nome, sem=0, energia=1.):
        s.nome, s.sem, s.en = nome, sem, energia; s.k = {"cara": [(0, "neutro")], "olhar": [(0, (0, -4, 1))], "maoE": [(0, ("p", (.05, -.03, -.31), None))], "maoD": [(0, ("p", (.05, -.03, -.31), None))], "dedosE": [(0, (.25, .32, .38, .25))], "dedosD": [(0, (.25, .32, .38, .25))]}; s.pes = {"E": [], "D": []}; s.corre_ = []; s.extra = []; s.pisca_ = []; s.lado = {"E": 1., "D": -1.}; s.h = {}
    def fica(s, x, y, g=0, ab=.095, avan=0):
        s.k["raiz"] = [(0, (x, y, -.014))]; s.k["gira"] = [(0, (g,))]; c, q = np.cos(np.radians(g)), np.sin(np.radians(g))
        for l, sg in s.lado.items(): dx, dy = sg * ab, (-avan if l == "E" else avan); s.pes[l] = [(-9, .1, (x + dx * c - dy * q, y + dx * q + dy * c, 0), g + sg * 14, 0)]
        return s
    def em(s, t, **q):                                                       # q: canal=valor ; valor em tupla; dur= tempo do gesto
        dur = q.pop("dur", None)
        for c, v in q.items():
            L = s.k.setdefault(c, []); v = (v,) if np.isscalar(v) and not isinstance(v, str) else v
            if not L and t > 0: L.append((0, tuple(0. for _ in v)))
            L.append((t, v, dur)); L.sort(key=lambda z: z[0])
        return s
    def passo(s, t, l, x, y, g=0, dur=.26, alto=.07): s.pes[l].append((t, dur, (x, y, 0), g, alto)); s.pes[l].sort(key=lambda z: z[0]); return s
    def corre(s, t0, t1, caminho, passada=.50, tipo="corre"): s.corre_.append(dict(a=t0, b=t1, c=caminho, p=passada, tipo=tipo)); return s   # caminho(t) -> (x, y)
    def v(s, c, t, pad, m=None):
        K = s.k.get(c); 
        if not K: return np.asarray(pad, float)
        m = MASSA[m or c.rstrip("ED")]; return sum(w * np.asarray(k[1], float) for w, k in zip(pesos(K, t, m), K) if abs(w) > 1e-6)
    def pe(s, l, t):
        L = s.pes[l]; i = max(j for j, z in enumerate(L) if t >= z[0]); a = L[i]; at = np.asarray(a[2], float)
        if i == 0 or t >= a[0] + a[1]:
            ap = max(0, 1 - (t - a[0] - a[1]) / .07) if i else 0; return [at, a[3], -9 * ap, 0]
        b = L[i - 1]; u = (t - a[0]) / a[1]; e = u * u * (3 - 2 * u); z = np.sin(np.pi * u ** .85) * a[4]; return [np.asarray(b[2]) + (at - np.asarray(b[2])) * e + [0, 0, z], b[3] + (a[3] - b[3]) * e, 38 * np.sin(np.pi * min(1, u * 1.5)) * (1 - u) - 14 * sua(.6, 1, u), 0]
    def pose(s, t):
        r1, r2, r3 = np.sin(t * 1.9 + s.sem), np.sin(t * .83 + s.sem * 2.1), np.sin(t * .47 + s.sem * 3.3); en = s.en; q = {}
        q["raiz"] = s.v("raiz", t, (0, 0, -.014)) + np.array([.010 * r3, .004 * r2, .0025 * r1]) * en; q["gira"] = float(s.v("gira", t, (0,))[0]); q["bacia"] = s.v("bacia", t, (0, 0, 0)) + np.array([0, 1.2 * r2, 1.6 * r3]) * en; q["cintura"] = s.v("cintura", t, (0, 0, 0)) + np.array([.5 * r1, 0, -1.5 * r3]) * en; q["peito"] = s.v("peito", t, (0, 0, 0)) + np.array([1.0 * r1, .8 * r2, 0]) * en
        for l in "ED":
            q["ombro" + l] = s.v("ombro" + l, t, (0, 0)) + np.array([1.6 * r1 * en, 0]); q["cotov" + l] = s.v("cotov" + l, t, (.55, .75, -.6)); q["dedos" + l] = np.clip(s.v("dedos" + l, t, 0) + .03 * np.sin(t * 1.3 + np.arange(4) * .9 + s.sem) * en, -.1, 1.1); q["abre" + l] = float(s.v("abre" + l, t, (0,))[0]); K = s.k["mao" + l]; w = pesos(K, t, MASSA["mao"], .16); q["mao" + l] = ("mix", [(a, k[1][0], k[1][1]) for a, k in zip(w, K) if abs(a) > 1e-5]); wd = pesos([(k[0] + (.03 if i else 0), 0, k[2] if len(k) > 2 else None) for i, k in enumerate(K)], t, MASSA["dir"], .16); q["dirmix" + l] = [(a, k[1][0], k[1][2] if len(k[1]) > 2 else None) for a, k in zip(wd, K) if abs(a) > 1e-5]; q["pe" + l] = s.pe(l, t)
        q["incha"] = float(s.v("incha", t, (0,))[0]); q["mole"] = s.v("mole", t, (0, 0, 0)); q["elastico"] = float(s.v("elast", t, (0,), "dedos")[0]); q["elastico_perna"] = float(s.v("elastp", t, (0,), "dedos")[0]); q["tam_mao"] = 1.
        for c in s.corre_:
            w = sua(c["a"] - .10, c["a"] + .12, t) * (1 - sua(c["b"] - .12, c["b"] + .12, t))
            if w > 0: s.ciclo(q, c, t, w)
        for f in s.extra: f(q, t)
        # olhar: para onde (mundo) -> angulos no espaco do peito; olho rapido, cabeca com atraso
        Rp = eu([0, q["gira"], 0]) @ eu(q["bacia"]) @ eu(q["cintura"]) @ eu(q["peito"]); alt = s.alt if hasattr(s, "alt") else .98; oh = q["raiz"] + Rp @ np.array([0, 0, 0]) + np.array([0, 0, alt]) + Rp @ np.array([0, -.05, .1]); K = s.k["olhar"]
        def ang(p): p = p(t) if callable(p) else p; d = un(Rp.T @ (np.asarray(p, float) - oh)); return np.degrees(np.array([np.arctan2(d[0], -d[1]), np.arcsin(np.clip(-d[2], -1, 1))]))      # [vira, abaixa]
        A = [ang(k[1]) for k in K]; oo = sum(w * a for w, a in zip(pesos([(k[0],) for k in K], t, MASSA["olho"], .03), A)); hh = sum(w * a for w, a in zip(pesos([(k[0] + (.07 if i else 0), 0, k[2] if len(k) > 2 else None) for i, k in enumerate(K)], t, MASSA["cab"], .16), A)); f = float(s.v("segue", t, (.72,), "cotov")[0]) if "segue" in s.k else .72
        inc = s.v("inclina", t, (0, 0, 0)); cy, cp = np.clip(hh * f, [-72, -34], [72, 34]); q["cabeca"] = np.array([cp, cy, 0]) + inc + np.array([.7 * r1, .8 * r3, 1.2 * r2]) * en
        sac = np.array([np.sin(np.floor(t * 1.7 + s.sem) * 12.9898), np.sin(np.floor(t * 1.7 + s.sem) * 78.233)]) * 1.3 * en; res = oo + sac - q["cabeca"][[1, 0]]; ox, oz = np.clip(res[0] / 30, -1, 1), np.clip(-res[1] / 24, -1, 1)
        # rosto: sobrancelha chega antes da boca
        K = s.k["cara"]; V = np.array([vetor(k[1]) for k in K]); wb = np.array(pesos(K, t, MASSA["sobr"], .09)); wm = np.array(pesos([(k[0] + (.035 if i else 0), 0, k[2] if len(k) > 2 else None) for i, k in enumerate(K)], t, MASSA["cara"], .12)); c = dict(zip(CH, wm @ V)); b = dict(zip(CH, wb @ V))
        for n in CH:
            if n[:3] in ("sob", "ang", "pal", "til"): c[n] = b[n]
        c["abre"] = max(0, c["abre"]); c["olhox"], c["olhoz"] = ox, oz; c["treme"] = max(0, c["treme"]); tr = c["treme"]; c["sorri"] += .10 * tr * np.sin(t * 47) ; c["abre"] += .025 * tr * np.sin(t * 39 + 1) * (c["abre"] > .03); c["lagrima"] = np.clip(c["lagrima"], 0, 1.2)
        for l in "ED": c["palp" + l] += .10 * max(0, -oz) - .05 * max(0, oz); c["sob" + l] += .12 * oz
        ps = list(s.pisca_) + [k[0] - .02 for k in s.k["olhar"][1:]]; n = 0; tt = .9 + s.sem % 1.7
        while tt < t + 1: ps.append(tt); n += 1; tt += 2.0 + 1.5 * abs(np.sin(n * 7.7 + s.sem))
        pk = max([0] + [np.interp(t - z, [0, .055, .085, .20], [0, 1, 1, 0]) for z in ps if -.01 < t - z < .21])
        for l in "ED": c["palp" + l] = c["palp" + l] + (1.0 - c["palp" + l]) * pk; c["baixo" + l] = c["baixo" + l] * (1 - pk) + .02 * pk
        return q, [c[n] for n in CH]
    def fase(s, c, t):                                                       # distancia ja andada, com cache
        k = id(c)
        if k not in s.h: T = np.linspace(c["a"] - .3, c["b"] + .3, 900); P = np.array([c["c"](x) for x in T], float); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.h[k] = (T, P, D)
        T, P, D = s.h[k]; return float(np.interp(t, T, D)), T, P, D
    def ciclo(s, q, c, t, w):
        d, T, P, D = s.fase(c, t); co = c["tipo"] == "corre"; L = c["p"] * 2; ph = d / L; apo = .34 if co else .60; em_ = lambda x: np.array([np.interp(x, D, P[:, 0]), np.interp(x, D, P[:, 1])]); vel = (np.interp(t + .04, T, D) - np.interp(t - .04, T, D)) / .08; ac = (np.interp(t + .10, T, D) - 2 * d + np.interp(t - .10, T, D)) / .01; pos = em_(d); dr = em_(d + .03) - em_(d - .03); g = np.degrees(np.arctan2(dr[0], -dr[1])) if np.linalg.norm(dr) > 1e-6 else q["gira"]; at = lambda a, b: a + (b - a) * w
        i = 1. if co else .42; sob = -np.cos(4 * np.pi * ph - (.9 if co else .5)); q["raiz"] = at(np.asarray(q["raiz"]), np.array([pos[0], pos[1], (-.035 + .038 * sob) if co else (-.022 + .012 * sob)])); q["gira"] = at(q["gira"], g); a = 2 * np.pi * ph; m = min(1, vel / (1.2 if co else .5)); lean = 11 * i * m + np.clip(ac * 1.6, -20, 14) * i
        q["bacia"] = at(q["bacia"], np.array([lean * .45 + 2 * np.cos(2 * a), 13 * i * np.sin(a) * m, 5 * i * np.cos(a) * m])); q["cintura"] = at(q["cintura"], np.array([lean * .25, -10 * i * np.sin(a - .3) * m, -4 * i * np.cos(a - .2) * m])); q["peito"] = at(q["peito"], np.array([lean * .30 + 3 * i * np.cos(2 * a - .8), -15 * i * np.sin(a - .55) * m, -2 * i * np.cos(a) * m]))
        for l, sg in s.lado.items():
            u = ph + (0 if l == "E" else .5); n = np.floor(u); u -= n; off = 0 if l == "E" else .5; f0 = (n + apo / 2 - off) * L; ld = np.array([np.cos(np.radians(g)), np.sin(np.radians(g))]) * sg * (.055 if co else .075); fr = np.array([np.sin(np.radians(g)), -np.cos(np.radians(g))])
            if u < apo: k = u / apo; x = em_(f0) + ld; z = 0; pit = (-13 * (1 - k / .22) if k < .22 else 46 * sua(.50, 1, k)) * i ** .5
            else: k = (u - apo) / (1 - apo); e = k ** 1.15; e = e * e * (3 - 2 * e) * .75 + e * .25; x = em_(f0) + (em_(f0 + L) - em_(f0)) * e + ld; z = ((.215 * np.sin(np.pi * k ** .62) ** 1.2 + .03 * np.sin(np.pi * k)) if co else .055 * np.sin(np.pi * k ** .8)) * m; pit = (46 * (1 - sua(0, .75, k)) + (46 * np.sin(np.pi * min(1, k * 1.25)) if co else 0) - 13 * sua(.75, 1, k)) * i ** .5
            o = q["pe" + l]; q["pe" + l] = [at(np.asarray(o[0], float), np.array([x[0], x[1], z])), at(o[1], g + sg * 5), at(o[2], pit), 0]
            b = -sg * np.sin(a - .35) * m; 
            if c.get("bracos", 1):
                h = np.array([.055 - .055 * max(0, b), -.13 - .17 * b, -.17 + .11 * abs(b) + .05 * max(0, b)]) if co else np.array([.055, -.035 - .10 * b, -.305 + .02 * abs(b)]); q["mao" + l] = ("mix", [(a_ * (1 - w), e_, v_) for a_, e_, v_ in q["mao" + l][1]] + [(w, "p", h)]); q["dirmix" + l] = [(a_ * (1 - w), e_, v_) for a_, e_, v_ in q["dirmix" + l]] + [(w, "p", None)]; q["dedos" + l] = at(q["dedos" + l], np.array([.8, .85, .9, .7]) if co else np.array([.3, .38, .45, .3])); q["cotov" + l] = at(q["cotov" + l], np.array([.35, 1.0, -.3]))
        q["mole"] = at(np.asarray(q["mole"], float), np.array([.006 * np.sin(a - 1), .010 * m * i + .008 * np.cos(2 * a), -.014 * sob * i]))
