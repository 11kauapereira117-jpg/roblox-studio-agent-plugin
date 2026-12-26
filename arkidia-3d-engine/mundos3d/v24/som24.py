"""som24.py: som da V2.3 + rua, giz e onibus. Le `magia`, `furo`, `onibus` e `filhos` do plano e poe sozinho o risco, o nascer e o apagar. Tudo sintetizado aqui (sem licenca de terceiros)."""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v23"]
import som23, som20
S, H, SR, filtro, T_, R_, ru, osc = som20.S, som20.H, som20.SR, som20.filtro, som20.T_, som20.R_, som23.ru, som23.osc


def risca_giz():                                                            # giz no asfalto: atrito granulado em tres idas e vindas
    t = T_(.62); g = .35 + .65 * np.abs(np.sin(2 * np.pi * 2.5 * t)) ** .7; gr = filtro(np.abs(R_(5).normal(0, 1, len(t))), "lowpass", 90); return H.est((ru(3, t, 1500, 5200) * .8 + ru(4, t, 600, 1400) * .5) * g * (gr / gr.max()) ** 1.5 * np.sin(np.pi * t / .62) ** .5)
def nasce_giz():                                                            # po que sobe e vira coisa: brilho curto + corpo grave
    t = T_(.85); f = 380 + 900 * (t / .85) ** 1.5; return H.est(.35 * osc(f) * np.exp(-((t - .28) / .2) ** 2) + .30 * osc(f * 1.5) * np.exp(-((t - .34) / .18) ** 2) + .5 * ru(6, t, 900, 5200) * np.exp(-((t - .22) / .13) ** 2) + 1.0 * osc(58 + 70 * np.exp(-np.maximum(0, t - .38) * 18)) * (t > .38) * np.exp(-np.maximum(0, t - .38) * 9))
def some_giz(): t = T_(.6); return H.est(.6 * ru(7, t, 1000, 5600) * np.exp(-t * 6) + .35 * osc(900 * np.exp(-t * 3.2)) * np.exp(-t * 6))
def freio_mao():                                                            # catraca: seis dentes e a trava
    t = T_(.55); x = np.zeros(len(t))
    for i in range(7): a = .03 + .045 * i; u = np.maximum(0, t - a); x += (t > a) * (.8 * ru(10 + i, t, 1400, 5000) * np.exp(-u * 190) + .5 * np.sin(2 * np.pi * (620 + 30 * i) * u) * np.exp(-u * 90))
    u = np.maximum(0, t - .36); return H.est(x + (t > .36) * (1.1 * np.sin(2 * np.pi * 170 * u) * np.exp(-u * 26) + .8 * ru(20, t, 700, 3000) * np.exp(-u * 70)))
def pneu():                                                                 # freada curta
    t = T_(.55); f = 880 + 60 * np.sin(2 * np.pi * 31 * t) - 220 * t; return H.est((np.tanh(3 * osc(f)) * .3 + ru(21, t, 800, 2600) * .8) * np.minimum(t * 30, 1) * np.exp(-t * 4.2))
def lataria():                                                              # onibus balancando: mola e chapa reclamando
    t = T_(.9); f = 210 + 90 * np.sin(2 * np.pi * 1.3 * t) + 12 * np.sin(2 * np.pi * 23 * t); return H.est(np.tanh(2 * osc(f)) * .28 * np.sin(np.pi * t / .9) ** 1.5 + .5 * filtro(np.tanh(3 * osc(f * 2.7)), "bandpass", (500, 2200)) * np.sin(np.pi * t / .9) ** 3)
def tombo_bus(): t = T_(1.1); return H.est(1.2 * np.tanh(2.4 * osc(42 + 75 * np.exp(-t * 13))) * np.exp(-t * 5) + .9 * ru(22, t, 180, 1100) * np.exp(-t * 12) + .5 * ru(23, t, 900, 4200) * np.exp(-t * 7) + .35 * (np.sin(2 * np.pi * 312 * t) + np.sin(2 * np.pi * 487 * t)) * np.exp(-t * 9))
def helice():                                                               # laco de 1 s: 9 batidas de pa
    t = T_(1.0); p = (t * 9) % 1; return H.est((ru(24, t, 90, 900) * 1.0 + osc(74 + 0 * t) * .8) * np.exp(-p * 5) + .12 * osc(230 + 0 * t))
def motor_bus(): t = T_(1.0); return H.est(sum(np.sin(2 * np.pi * 34 * k * t) / k ** .8 for k in range(1, 9)) * (.75 + .25 * np.sin(2 * np.pi * 17 * t)) + .3 * ru(25, t, 150, 900))
def ima_puxa(): t = T_(1.3); f = 70 + 150 * (t / 1.3) ** 2; return H.est((np.tanh(2 * osc(f)) + .5 * osc(f * 3.02) * (1 + .5 * np.sin(2 * np.pi * 14 * t))) * np.sin(np.pi * t / 1.3) ** .8)
def lata(): t = T_(.7); return H.est(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((523, .8, 9), (1180, .7, 11), (1873, .5, 14), (2710, .4, 18), (3890, .25, 24))) + .7 * ru(26, t, 900, 5000) * np.exp(-t * 60))
def esguicho(): t = T_(1.2); return H.est(ru(27, t, 500, 4200) * np.minimum(t * 14, 1) * np.exp(-t * 1.7) * (.75 + .25 * np.sin(2 * np.pi * 13 * t)) + .3 * osc(300 + 160 * np.sin(2 * np.pi * 7 * t)) * np.exp(-t * 3))
def tombo_bici(): t = T_(.30); return H.est(1.0 * osc(75 + 90 * np.exp(-t * 34)) * np.exp(-t * 17) + .6 * ru(28, t, 700, 3200) * np.exp(-t * 55) + .25 * np.sin(2 * np.pi * 1560 * t) * np.exp(-t * 26))
def trombinha():                                                            # comentario comico curto: duas notas de surdina caindo
    t = T_(.85); x = np.zeros(len(t))
    for a, d, f0, f1 in ((0, .26, 294, 288), (.30, .52, 220, 196)): u = np.clip((t - a) / d, 0, 1); f = f0 + (f1 - f0) * u + 5 * np.sin(2 * np.pi * 6 * t) * u; x += (t >= a) * (t < a + d) * np.sin(np.pi * u) ** .5 * np.tanh(2.2 * osc(f) + .6 * osc(f * 2))
    return H.est(filtro(x, "lowpass", 1700))


MEUS = (risca_giz, nasce_giz, some_giz, freio_mao, pneu, lataria, tombo_bus, helice, motor_bus, ima_puxa, lata, esguicho, tombo_bici, trombinha)
S.PROPRIOS.update({f.__name__: f for f in MEUS}); som20.AMB.update({"rua": [("passaros", .010), ("murmurio", .008)]}); _antes = som20.automatica


def automatica(C):
    F, A = _antes(C); P = C["planos"]
    for i, p in enumerate(P):
        t0 = p["t"]; z = (P[i + 1]["t"] if i + 1 < len(P) else C["dur"]) - t0
        for q in p.get("magia", {}).values():
            a, b = q.get("risca", (-9, -8)); s = max(0, a)
            while s < min(b, z) - .12: F.append([t0 + s, "risca_giz", .34, .5, .92 + .16 * ((s * 7.3) % 1)]); s += .46
            if "esfrega" in q:
                for k in range(int(min(z, q["esfrega"][1]) / .34)): F.append([t0 + max(0, q["esfrega"][0]) + .34 * k, "risca_giz", .22, .5, .62])
            for k, n, v in (("nasce", "nasce_giz", .42), ("apaga", "some_giz", .40)):
                if k in q and 0 <= q[k][0] < z: F.append([t0 + q[k][0], n, v])
        if any(f[0] == "rotor24" for f in p.get("filhos", [])): A.append(["helice", .13, t0, t0 + z])
        if isinstance(p.get("onibus"), dict) and "mola" in p["onibus"]: F.append([t0 + .12, "lataria", .16])
    return F, A


som20.automatica = automatica; montar = som20.montar
