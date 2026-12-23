"""Musicas e efeitos do perfil jovem/adulto (TikTok e Facebook). Tudo sintetizado aqui: sem amostras de terceiros.

musica(clima, d): malandro (boom bap 92), corre (eletronica 126), tensao_comica (cordas curtas 104), festa (batida brasileira 130)."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
RND = np.random.default_rng(22)


def T(d):
    return np.arange(max(1, int(d * SR))) / SR


def q(t, k):
    return np.exp(-t * k)


def fil(x, tipo, f, o=2):
    return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x)


def ruido(n):
    return RND.standard_normal(n)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def bumbo(d=.34, f=46):
    t = T(d)
    return np.tanh(1.7 * np.sin(2 * np.pi * (f * t + 3.0 * (1 - q(t, 36)))) * q(t, 8)) + .25 * fil(ruido(len(t)), "highpass", 2500) * q(t, 260)


def caixa(d=.20, claro=1.0):
    t = T(d)
    return .55 * np.sin(2 * np.pi * 188 * t) * q(t, 30) + claro * fil(ruido(len(t)), "bandpass", (1300, 8500)) * q(t, 22) * .55


def palma():
    t = T(.22)
    e = sum((t >= a) * q((t - a).clip(0), 90 if a < .02 else 24) for a in (0, .009, .019, .028))
    return fil(ruido(len(t)), "bandpass", (900, 5200)) * e * .5


def prato(d=.05, k=80):
    t = T(d)
    return fil(ruido(len(t)), "highpass", 7800) * q(t, k)


def oitocentos(f, d):
    t = T(d)
    return np.tanh(1.8 * np.sin(2 * np.pi * f * t + 1.6 * (1 - q(t, 40)))) * np.minimum(1, (d - t) / .04).clip(0) * np.minimum(1, t / .004)


def tecla(f, d=.9):
    t = T(d)
    return np.sin(2 * np.pi * f * t + 1.3 * np.sin(2 * np.pi * f * 2 * t) * q(t, 7)) * q(t, 4.2) * np.minimum(1, t / .004)


def corda(f, d=.32):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * h * t) * a * q(t, 9 + 5 * h) for h, a in ((1, 1), (2, .55), (3, .32), (4, .16))) * np.minimum(1, t / .003)


def synth(f, d, k=7, corte=3000):
    t = T(d)
    s = sum(((f * r * t) % 1) * 2 - 1 for r in (1, 1.007, .994)) / 3
    return fil(s, "lowpass", corte) * q(t, k) * np.minimum(1, (d - t) / .01).clip(0)


def sala(x, tam=.8, mix=.2):
    t = T(tam)
    n = len(x) + len(t)
    r = [np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(fil(v / np.sqrt((v ** 2).sum()), "lowpass", 5200), n), n) for v in (ruido(len(t)) * q(t, 6 / tam) for _ in "LR")]
    y = np.stack(r, 1) * mix
    y[:len(x)] += x[:, None]
    return y


BPM = {"malandro": 92, "corre": 126, "tensao_comica": 104, "festa": 130}


def musica(clima, d):
    p = 60 / BPM[clima] / 4                                                 # semicolcheia
    x, amb = np.zeros((int((d + 3) * SR), 2)), np.zeros(int((d + 3) * SR))

    def por(s, t, g, pan=.5, eco=0):
        i = int(t * SR)
        if i >= len(x):
            return
        s = s[:len(x) - i]
        x[i:i + len(s)] += s[:, None] * np.array([1 - pan, pan]) * 2 * g
        if eco:
            amb[i:i + len(s)] += s * g * eco
    n = int(d / p) + 1
    for i in range(n):
        s, c = i % 16, i // 16
        t = i * p + (p * .20 if clima == "malandro" and i % 2 else 0)
        entra = i >= 0
        if clima == "malandro":
            raiz = (45, 41, 43, 40)[c % 4]
            if s in (0, 7, 10):
                por(bumbo(), t, .50)
            if s in (4, 12):
                por(caixa(.2, .8), t, .34, .5, .3)
            if s % 2 == 0 or (s == 15 and c % 2):
                por(prato(.05, 90), t, .10 if s % 4 else .06, .64)
            if s in (0, 7, 10):
                por(oitocentos(hz(raiz - 12 + (0 if s < 10 else 7)), p * (6 if s == 0 else 3)), t, .23)
            if s in (0, 6, 11):
                for k in (12, 15 if raiz in (45, 40) else 16, 19, 22):
                    por(tecla(hz(raiz + k), .8), t + .004 * k / 12, .060 if s == 0 else .042, .38, .5)
            m = {2: 24, 3: 27, 5: 31, 8: 29, 13: 27, 14: 24}.get(s)
            if m and c % 2:
                por(corda(hz(45 + m), .4), t, .070, .66, .5)
        elif clima == "corre":
            raiz = (38, 38, 41, 36)[c % 4]
            if s % 4 == 0:
                por(bumbo(.26, 50), t, .52)
            if s in (4, 12):
                por(palma(), t, .42, .5, .3)
            por(prato(.04, 110 if s % 4 != 2 else 34), t, .13 if s % 4 == 2 else .055, .6)
            if s % 4:
                por(synth(hz(raiz - (0 if s % 8 < 6 else -12)), p * .95, 9, 700), t, .27)
            a = (0, 7, 12, 15, 12, 7, 19, 15)[i % 8]
            por(synth(hz(raiz + 24 + a), .16, 18, 3600), t, .062, .3 + .4 * (i % 2), .7)
            if s in (0, 6, 12):
                for k in (24, 27, 31):
                    por(synth(hz(raiz + k), .30, 8, 2300), t, .038, .5, .6)
        elif clima == "tensao_comica":
            raiz = (45, 45, 44, 45)[c % 4]
            if s in (0, 8):
                por(corda(hz(raiz - 12 + (0 if s == 0 else 7)), .5), t, .32, .45, .2)
                por(bumbo(.2, 60), t, .20)
            m = {0: 24, 3: 27, 4: 28, 6: 31, 10: 30, 11: 28, 14: 27}.get(s) if c % 2 == 0 else {0: 33, 2: 31, 4: 28, 7: 27, 8: 24, 12: 23}.get(s)
            if m:
                por(corda(hz(raiz + m), .28), t, .17, .6, .5)
            if s % 4 == 2:
                por(prato(.05, 70), t, .09, .66)
            if s in (4, 12):
                por(caixa(.07, .5), t, .16, .4, .3)
        else:                                                               # festa: levada brasileira sincopada
            raiz = (45, 45, 48, 43)[c % 4]
            if s in (0, 3, 8, 11):
                por(bumbo(.30, 48), t, .50 if s in (0, 8) else .36)
            if s in (3, 6, 10, 12, 15):
                por(palma() if s in (6, 12) else caixa(.10, .7), t, .34 if s in (6, 12) else .20, .5, .2)
            por(prato(.04, 100), t, .10 if s % 2 else .06, .62)
            if s in (0, 3, 6, 8, 11):
                por(oitocentos(hz(raiz - 12), p * 2.2), t, .20)
            m = {0: 24, 2: 24, 3: 27, 6: 31, 8: 29, 10: 27, 11: 24, 14: 22}.get(s)
            if m:
                por(synth(hz(45 + m), .22, 9, 4200), t, .10, .42, .6)
                por(corda(hz(57 + m), .25), t, .05, .64, .6)
            if s in (2, 10):
                for k in (24, 27 if raiz == 45 else 28, 31):
                    por(synth(hz(raiz + k), .2, 9, 2600), t, .045, .5, .6)
    x += sala(amb, 1.1, .30)[:len(x)] - amb[:, None]
    e, a = np.ones(len(x)), int(d * SR)
    e[a:] = 0
    e[max(0, a - 1400):a] = np.linspace(1, 0, min(1400, a))
    x = np.tanh(x * 1.1) * e[:, None]
    ref = np.sqrt((x[:a] ** 2).mean()) if a else 1
    return x * (.155 / max(ref, 1e-4))


# ---- efeitos: funcao(d) devolve mono ou estereo -------------------------------------------------------------------
def sobe(a, b, d, k=1.0):
    t = T(d)
    return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** ((t / d) ** k)) / SR)


def clonar(d):
    t = T(.62)
    z = sobe(220, 1500, .20, .7)
    x = np.zeros(len(t))
    x[:len(z)] = z * np.linspace(.1, .5, len(z))
    for j, m in enumerate((81, 88, 93)):
        i = int((.17 + .045 * j) * SR)
        s = corda(hz(m), .40)
        x[i:i + len(s)] += s[:len(x) - i] * .5
    b = fil(ruido(len(t)), "bandpass", (500, 3800)) * np.exp(-((t - .19) / .06) ** 2) * .6
    return sala(x + b + .7 * np.sin(2 * np.pi * 62 * t) * (t > .18) * q((t - .18).clip(0), 16), .8, .3)


def plim(d):
    x = np.zeros(int(.9 * SR))
    for j, m in enumerate((84, 91)):
        s = corda(hz(m), .7)
        x[int(.07 * j * SR):][:len(s)] += s[:len(x) - int(.07 * j * SR)]
    return sala(x, .9, .35)


def risca(d):
    t = T(.36)
    f = 900 + 700 * np.sin(2 * np.pi * 5.5 * t) - 1300 * t
    return fil(((np.cumsum(f) / SR) % 1 * 2 - 1) * .5 + ruido(len(t)) * .5, "bandpass", (600, 4200)) * np.minimum(1, t / .01) * q(t, 5)


def cliques(tempos, f=2300, k=160):
    x = np.zeros(int((max(tempos) + .1) * SR))
    for a in tempos:
        t = T(.05)
        i = int(a * SR)
        x[i:i + len(t)] += (np.sin(2 * np.pi * f * t) + .6 * ruido(len(t))) * q(t, k)
    return x


def celular(d):
    x = np.zeros(int(min(d, 1.6) * SR) + SR)
    for r in range(2):
        for j, m in enumerate((76, 83, 80, 88, 83, 80)):
            i = int((r * .72 + j * .095) * SR)
            s = corda(hz(m + 12), .22)
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s
    n = int(d * SR)
    x[n:] = 0
    return sala(x[:n], .4, .2)


def game(d):
    t = T(d)
    x = np.zeros(len(t))
    for i in range(int(d / .125)):
        s = np.sign(np.sin(2 * np.pi * hz((72, 79, 84, 76, 83, 88, 79, 91)[i % 8]) * T(.09))) * q(T(.09), 22)
        a = int(i * .125 * SR)
        x[a:a + len(s)] += s[:len(x) - a] * .5
        if i % 5 == 3:
            z = np.sign(sobe(900, 120, .13)) * q(T(.13), 12)
            x[a:a + len(z)] += z[:len(x) - a] * .7
    return fil(x, "lowpass", 3800)


def ambiente(faixa, d, onda=.3):
    t = T(d + .1)
    x = np.stack([fil(ruido(len(t)), "bandpass", faixa) for _ in "LR"], 1)
    x /= np.abs(x).max()
    return x * (1 + onda * np.sin(2 * np.pi * .7 * t))[:, None] * np.minimum(1, np.minimum(t, t[-1] - t) / .06)[:, None]


def cidade(d):
    x = ambiente((90, 700), d) * .9
    if d > 1.2:
        x[int(.7 * SR):][:int(.13 * SR)] += buzina(0)[:int(.13 * SR), None][:len(x[int(.7 * SR):][:int(.13 * SR)])] * .12
    return x


def buzina(d):
    t = T(.34)
    s = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (415, 523)) * .4
    return fil(s, "lowpass", 2600) * np.minimum(1, np.minimum(t, .34 - t) / .01) * ((t < .11) | (t > .17))


def vozerio(d):
    t = T(d + .1)
    x = np.zeros((len(t), 2))
    for i in range(9):
        f = RND.uniform(300, 1500)
        e = fil(np.abs(ruido(len(t))), "lowpass", 6)
        x += (fil(ruido(len(t)), "bandpass", (f, f * 1.5)) * (e / max(1e-6, e.max())))[:, None] * RND.uniform(.2, 1, 2)
    return x / np.abs(x).max() * np.minimum(1, np.minimum(t, t[-1] - t) / .06)[:, None]


def motor(a, b, d, asp=.3):
    t = T(d)
    f = np.cumsum(a + (b - a) * (t / d)) / SR
    s = sum(((f * h) % 1 * 2 - 1) / h for h in (1, 2, 3)) * (.75 + .25 * np.sin(2 * np.pi * f / 2)) + asp * ruido(len(t))
    e = np.exp(-((t - d * .55) / (d * .5)) ** 2)
    return fil(s, "lowpass", 1500) * e * .5


def piscina(d):
    x = ambiente((500, 3200), d, .6) * .5
    n = len(x)
    for _ in range(int(d * 9)):
        s = sobe(RND.uniform(500, 900), RND.uniform(1000, 1700), .05) * q(T(.05), 50)
        i = RND.integers(0, max(1, n - len(s)))
        x[i:i + len(s)] += (s * .3)[:, None] * RND.uniform(.3, 1, 2)
    return x


def moedas(d):
    x = np.zeros(int(.9 * SR))
    for i in range(12):
        s = sum(np.sin(2 * np.pi * f * T(.16)) for f in RND.uniform(3200, 7800, 3)) * q(T(.16), 32) * .3
        a = int(i * .055 * SR)
        x[a:a + len(s)] += s[:len(x) - a]
    return x


def caixa_reg(d):
    x = np.zeros(int(.8 * SR))
    c = cliques((0, .05), 1500, 90)
    x[:len(c)] += c
    s = corda(hz(100), .6) + .7 * corda(hz(105), .6)
    x[int(.09 * SR):][:len(s)] += s
    return sala(x, .5, .2)


def impacto_leve(d):
    t = T(.7)
    return sala(np.sin(2 * np.pi * (44 * t + 2.2 * (1 - q(t, 26)))) * q(t, 6) + .3 * fil(ruido(len(t)), "lowpass", 900) * q(t, 20), .9, .3)


def marteladas(d):
    x = np.zeros(int(.55 * SR))
    for a in (0, .26):
        t = T(.2)
        x[int(a * SR):][:len(t)] += (sum(np.sin(2 * np.pi * f * t) for f in (900, 1730, 2650)) * .4 + ruido(len(t)) * q(t, 90)) * q(t, 30)
    return sala(x, .4, .2)


def varre(d=.30, grave=0):
    t = T(d)
    x = np.zeros(len(t))
    for f in np.geomspace(300, 3600, 7):
        c = .15 + .7 * (np.log(f / 300) / np.log(12))
        x += fil(ruido(len(t)), "bandpass", (f * .75, f * 1.35)) * np.exp(-((t / d - c) / .20) ** 2)
    return np.stack([x * np.linspace(1, .4, len(t)), x * np.linspace(.4, 1, len(t))], 1) * .7


def bip(freqs, passo, dur=.09):
    x = np.zeros(int((len(freqs) * passo + dur) * SR))
    for i, f in enumerate(freqs):
        s = np.sin(2 * np.pi * f * T(dur)) * np.minimum(1, (dur - T(dur)) / .02)
        x[int(i * passo * SR):][:len(s)] += s
    return x


def piados(d):
    """Passaros ao longe: assobios curtos espalhados."""
    x = np.zeros(int(max(.4, d) * SR) + SR)
    for t in np.sort(RND.uniform(0, max(.3, d), int(d * 2) + 1)):
        for j in range(RND.integers(2, 5)):
            u, f = T(.07), RND.uniform(2600, 4200)
            i = int((t + .11 * j) * SR)
            x[i:i + len(u)] += np.sin(2 * np.pi * (f * u + 2600 * u ** 2)) * np.sin(np.pi * u / .07)
    return x[:int(max(.4, d) * SR)]


def magico(d):
    """Brilhos soltos no ar do salao de magia."""
    x = np.zeros(int(max(.4, d) * SR) + 2 * SR)
    for t in np.sort(RND.uniform(0, max(.3, d), int(d * 3) + 1)):
        y = corda(hz(int(RND.choice((84, 88, 91, 95, 96, 100)))), .8)
        x[int(t * SR):int(t * SR) + len(y)] += y * RND.uniform(.3, 1)
    return x[:int(max(.4, d) * SR)]


def aplauso(d):
    d = min(max(.6, d), 2.2)
    x = np.zeros(int(d * SR) + SR)
    for t in RND.uniform(0, d, int(d * 60)):
        y = fil(ruido(900), "bandpass", (900, 3600)) * q(T(900 / SR), 160)
        x[int(t * SR):int(t * SR) + len(y)] += y * RND.uniform(.3, 1)
    return x[:int(d * SR)]


SONS = {                                                        # nome: (funcao da duracao restante, volume)
    "clonar": (clonar, .46), "plim": (plim, .20), "risca": (risca, .24), "tecla": (lambda d: cliques((0, .09)), .16), "celular": (celular, .24), "game": (game, .075),
    "cidade": (cidade, .13), "buzina": (buzina, .14), "multidao": (vozerio, .15), "murmurio": (vozerio, .10), "moto": (lambda d: motor(105, 80, d), .34), "motor": (lambda d: motor(48, 62, d), .34),
    "piscina": (piscina, .15), "moedas": (moedas, .22), "caixa_reg": (caixa_reg, .28), "impacto_leve": (impacto_leve, .55), "susto_leve": (impacto_leve, .42), "martelo": (marteladas, .30),
    "pano": (lambda d: fil(ruido(int(.2 * SR)), "bandpass", (700, 3500)) * np.sin(np.pi * T(.2) / .2) ** 2, .16), "janela": (lambda d: fil(ruido(int(.35 * SR)), "bandpass", (300, 1500)) * np.sin(np.pi * T(.35) / .35), .22),
    "suspiro": (lambda d: fil(ruido(int(.55 * SR)), "bandpass", (500, 1700)) * np.sin(np.pi * T(.55) / .55) ** 2, .14), "campainha": (lambda d: sala(bip((880, 698), .22, .4) * .5, .7, .3), .22),
    "chute": (lambda d: np.sin(2 * np.pi * (70 * T(.18) + 3 * (1 - q(T(.18), 40)))) * q(T(.18), 20) + .5 * ruido(int(.18 * SR)) * q(T(.18), 90), .55),
    "apito": (lambda d: np.sin(2 * np.pi * 2350 * T(.35) + 5 * np.sin(2 * np.pi * 34 * T(.35))) * np.minimum(1, (.35 - T(.35)) / .03), .10), "escritorio": (lambda d: cliques(tuple(np.sort(RND.uniform(0, max(.3, d), int(d * 7) + 2))), 1900, 200), .06),
    "vento_curto": (lambda d: varre(.4), .20), "desbloqueio": (lambda d: bip((1320, 1760), .06, .07), .12), "coracao_bip": (lambda d: bip((1000, 1000), .28, .11), .11), "scratch": (risca, .20),
    "brilho": (lambda d: sala(sum(np.pad(corda(hz(m), .5), (2400 * i, 14400 - 2400 * i)) for i, m in enumerate((84, 88, 91, 96, 100))), 1.0, .4), .10),
    "passos_piso": (lambda d: cliques(tuple(np.arange(.1, max(.2, d), .38)), 240, 60), .22), "porta": (impacto_leve, .30),
    "sino": (lambda d: sala(sum(np.pad(corda(hz(m), .9), (9600 * i, 28800 - 9600 * i)) for i, m in enumerate((88, 84, 86, 79))), 1.1, .4), .16),
    "feitico": (lambda d: sala(sum(np.pad(corda(hz(m), .35), (1500 * i, 12000 - 1500 * i)) for i, m in enumerate((72, 76, 79, 84, 88, 91, 96))), 1.2, .5), .16),
    "magico": (magico, .05), "passaros": (piados, .05), "monitor": (lambda d: bip((980,) * max(1, int(d / .95)), .95, .07), .035), "folha": (lambda d: fil(ruido(int(.28 * SR)), "highpass", 2200) * np.sin(np.pi * T(.28) / .28) ** 2, .10),
    "palmas": (lambda d: aplauso(d), .16)}


def ligacao(x):
    """Voz do outro lado da ligacao, ainda clara: o chefe tambem aparece em cena."""
    y = fil(fil(x, "highpass", 260), "lowpass", 5200)
    return y * np.abs(x).max() / max(1e-6, np.abs(y).max())
