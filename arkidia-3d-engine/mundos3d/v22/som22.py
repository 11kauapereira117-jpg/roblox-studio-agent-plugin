"""som22.py: som da V2.1 + mundo dos cachorros. Le `caes`, `guias` e `puxado` do plano e poe sozinho: latido no tom da raca, patas no ritmo da corrida, lambida, tranco da coleira.
Latidos gravados em v22/som (CC0). Desliga por plano com `mudo: true` no cachorro."""
import math, os, sys
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v21", AQUI + "/../v20"]
import som21, som20
S, H, SR, filtro = som20.S, som20.H, som20.SR, som20.filtro; T_, R_ = som20.T_, som20.R_


def grava(n):
    def f():
        x, r = sf.read(AQUI + "/som/" + n + ".ogg"); return H.est(np.interp(np.arange(int(len(x) * SR / r)) * r / SR, np.arange(len(x)), x))
    return f


def lambida():
    t = T_(.24); r = R_(41); return H.est(filtro(r.normal(0, 1, len(t)), "bandpass", (700, 3000)) * np.sin(np.pi * t / .24) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 34 * t)) + .5 * np.sin(2 * np.pi * np.cumsum(380 + 900 * t / .24) / SR) * np.exp(-((t - .17) / .03) ** 2))


def quica():
    t = T_(.22); return H.est(np.sin(2 * np.pi * np.cumsum(150 + 190 * np.exp(-t * 60)) / SR) * np.exp(-t * 24) + .25 * filtro(R_(42).normal(0, 1, len(t)), "bandpass", (900, 3200)) * np.exp(-t * 90))


def argolinha():
    t = T_(.30); return H.est(sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0, t - a) * k) * (t > a) for f, a, k in ((3120, 0, 24), (4630, .02, 30), (3890, .07, 26), (5240, .10, 34))))


def grade():
    t = T_(.55); return H.est(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((610, 11), (1240, 14), (1985, 17), (2870, 22))) + .8 * filtro(R_(43).normal(0, 1, len(t)), "bandpass", (500, 4000)) * np.exp(-t * 45))


def motor():
    t = T_(3.0); f = 62 + 3 * np.sin(2 * np.pi * t / 3); p = 2 * np.pi * np.cumsum(f) / SR; return H.est(np.tanh(2.2 * (np.sin(p) + .5 * np.sin(2 * p + .4) + .3 * np.sin(3 * p))) + .25 * filtro(R_(44).normal(0, 1, len(t)), "bandpass", (200, 1400)))


def croc():
    t = T_(.26); r = R_(45); e = sum(np.exp(-np.maximum(0, t - a) * 95) * (t > a) * g for a, g in ((0, 1), (.045, .6), (.10, .8), (.16, .4))); return H.est(filtro(r.normal(0, 1, len(t)), "bandpass", (1100, 5200)) * e)


S.PROPRIOS.update({f.__name__: f for f in (lambida, quica, argolinha, grade, motor, croc)}); S.PROPRIOS.update({n: grava(n) for n in ("cao_a", "cao_b", "cao_c", "cao_fino", "rosna", "choro", "aplauso")})
som20.AMB.update({"adocao": [("murmurio", .022), ("passaros", .004)], "lar": [("relogio", .008), ("passaros", .005)], "bairro": [("passaros", .014), ("murmurio", .010)], "parque": [("passaros", .020), ("murmurio", .008)], "canil": [("amb_sombrio", .014), ("neon", .005)], "arena": [("murmurio", .030), ("multidao", .022)]})
som21.PASSO.update({"lar": "passo_madeira"})
TOM = {"CHIHUAHUA": 1.62, "PUG": 1.25, "SALSICHA": 1.3, "BULLDOG": .86, "GOLDEN": .92, "HUSKY": .88, "POODLE": 1.15, "DALMATA": .95, "PASTOR": .76, "ROTTWEILER": .60}      # tom do latido por raca
PATA = {"CHIHUAHUA": (.095, 2.1, .035), "PUG": (.12, 1.8, .035), "PASTOR": (.17, 1.0, .06), "ROTTWEILER": (.19, .85, .07)}
_antes = som20.automatica


def automatica(C):
    F, A = _antes(C); P = C["planos"]; r = R_(5)
    for q in F:                                                             # passo dentro de casa e no assoalho
        if q[1] == "passo_chao" and next((p for p in reversed(P) if p["t"] <= q[0] + 1e-6), P[0]).get("mundo") == "lar": q[1] = "passo_madeira"
    for i, p in enumerate(P):
        t0 = p["t"]; z = P[i + 1]["t"] if i + 1 < len(P) else C["dur"]; poe = lambda s, n, v, *q: t0 <= t0 + s < z and F.append([t0 + s, n, v, *q])
        for j, (k, c) in enumerate(p.get("caes", {}).items()):
            if c.get("mudo"): continue
            perto = 1 if c.get("foco") else .35; T = TOM.get(c["r"], 1)
            for m, (s, f) in enumerate(c.get("late", [])): poe(s, "cao_fino" if c["r"] == "CHIHUAHUA" and m % 3 == 1 else "cao_" + "abc"[(m + j) % 3], (.20 + .12 * f) * perto, .5, T * (.96 + .08 * r.random()) * (.62 if c["r"] == "CHIHUAHUA" and m % 3 == 1 else 1))
            for a, b in c.get("lambe", []):
                s = a
                while s < min(b, z - t0): poe(s, "lambida", .10, .5, .95 + .15 * r.random()); s += .22
            em = c.get("em", [])
            if c.get("foco") and em and isinstance(em[0], list):
                d_, tm, v = PATA.get(c["r"], (.14, 1.4, .045))
                for a, b in zip(em, em[1:]):
                    if math.dist(a[1:3], b[1:3]) < .25: continue
                    s = max(0, a[0])
                    while s < min(b[0], z - t0): poe(s, "madeira" if p.get("mundo") == "lar" else "passo_chao", v, .5, tm * (.92 + .16 * r.random())); s += d_
        for g in p.get("gente", {}).values():
            if "puxado" in g:
                poe(max(0, g["puxado"].get("t", 0)), "argolinha", .05)
                for q in g["puxado"].get("trancos", []): poe(q[0] if isinstance(q, list) else q, "argolinha", .07); poe(q[0] if isinstance(q, list) else q, "pano", .14)
    return F, A


som20.automatica = automatica; montar = som20.montar; SR = som20.SR
