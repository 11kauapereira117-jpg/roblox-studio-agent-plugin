"""Monta o episodio: quadros dos grupos na ordem do roteiro + narracao, efeitos, musica e legendas -> MP4.

Todos os sons sao sintetizados aqui (numpy): sem amostras de terceiros, sem direitos a pagar.
python montar.py roteiro.json pasta saida.mp4"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import som_jovem  # noqa: E402

SR = 48000
PERFIS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "perfis")
RND = np.random.default_rng(7)
FONTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fontes")


def filtro(x, tipo, f, o=2):
    return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x)


def T(d):
    return np.arange(int(d * SR)) / SR


def queda(t, k):
    return np.exp(-t * k)


def sala(x, tam=.9, mix=.25):
    """Reverberacao simples: ruido que morre, em estereo."""
    t = T(tam)
    r = [filtro(RND.standard_normal(len(t)) * queda(t, 6 / tam), "lowpass", 4200) for _ in "LR"]
    n = len(x) + len(t)
    X = np.fft.rfft(x, n)
    y = np.stack([np.fft.irfft(X * np.fft.rfft(q / np.sqrt((q ** 2).sum()), n), n) for q in r], 1)
    y *= mix
    y[:len(x)] += x[:, None]
    return y


def batida(n=3):
    x = np.zeros(int(1.2 * SR))
    for i in range(n):
        t = T(.22)
        g = (np.sin(2 * np.pi * (96 + 70 * queda(t, 60)) * t) * queda(t, 26) + .5 * filtro(RND.standard_normal(len(t)), "bandpass", (260, 1500)) * queda(t, 70)) * (1 - .12 * i)
        a = int((i * .235 + .01) * SR)
        x[a:a + len(t)] += g
    return sala(x, .7, .3)


def faisca():
    t = T(.24)
    x = np.sign(np.sin(2 * np.pi * 118 * t)) * .25 * queda(t, 14) + filtro(RND.standard_normal(len(t)), "highpass", 2600) * (RND.random(len(t)) > .7) * queda(t, 24) * .8
    x[:200] += np.sin(np.arange(200) * .22) * .9
    return sala(x, .4, .15)


def grave(d=2.6):
    t = T(d)
    e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .7).clip(0)
    x = sum(np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * .7 * t)) * a for f, a in ((41, 1), (55, .7), (82.4, .5), (123.5, .22)))
    return sala((x + .6 * filtro(RND.standard_normal(len(t)), "lowpass", 130, 3) * 3) * e * .5, 1.2, .2)


def passo_gigante():
    t = T(.9)
    x = np.sin(2 * np.pi * (34 * t + 3.4 * (1 - queda(t, 14)))) * queda(t, 5.5) + filtro(RND.standard_normal(len(t)), "lowpass", 240, 3) * queda(t, 9) * 1.6
    return sala(x, 1.1, .3)


def passo(forte=.6):
    t = T(.12)
    x = (np.sin(2 * np.pi * 88 * t) * queda(t, 42) + filtro(RND.standard_normal(len(t)), "bandpass", (500, 3200)) * queda(t, 60) * .7) * forte
    return sala(x, .6, .3)


def susto():
    t = T(1.5)
    x = sum(np.sin(2 * np.pi * f * (1 + .004 * np.sin(2 * np.pi * 9 * t)) * t) for f in (233, 247, 349, 370, 523, 554, 784)) / 7
    x = x * queda(t, 3.2) + np.sin(2 * np.pi * (46 * t + 2.2 * (1 - queda(t, 18)))) * queda(t, 4) * 1.1 + filtro(RND.standard_normal(len(t)), "highpass", 1800) * queda(t, 22) * .35
    return sala(x, 1.3, .35)


def rosnado(d=1.5):
    t = T(d)
    f = 58 + 14 * np.sin(2 * np.pi * .8 * t)
    v = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 23 * t))
    x = filtro(v + .8 * RND.standard_normal(len(t)), "bandpass", (70, 520)) * np.sin(np.pi * t / d) ** .7
    return sala(x * .9, 1.2, .35)


def coracao(d=2.0):
    x = np.zeros(int(d * SR))
    for k in np.arange(0, d - .4, .52):
        for a, g in ((0, 1), (.17, .7)):
            t = T(.2)
            i = int((k + a) * SR)
            x[i:i + len(t)] += (np.sin(2 * np.pi * (48 + 26 * queda(t, 40)) * t) * queda(t, 19) * g)[:len(x) - i]
    return sala(x * 1.2, .3, .1)


def vento(d=.42):
    t = T(d)
    r = RND.standard_normal(len(t))
    m = t / d
    x = filtro(r, "bandpass", (300, 1100)) * (1 - m) + filtro(r, "bandpass", (1100, 4200)) * m
    return sala(x * np.sin(np.pi * m) ** 2 * .7, .4, .15)


def grilos(d):
    t = T(d)
    x = sum(np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * r * t) > .1) * (np.sin(2 * np.pi * p * t + q) > .2) * .16 for f, r, p, q in ((4300, 31, 1.3, 0), (4720, 27, .9, 2)))
    x = filtro(x, "bandpass", (3500, 5500)) + .5 * filtro(RND.standard_normal(len(t)), "lowpass", 420) * .25
    return np.stack([x, np.roll(x, 900)], 1)


def passaros(d):
    x = np.zeros((int(d * SR), 2))
    k = .1
    while k < d - .3:
        for j in range(RND.integers(2, 5)):
            t = T(.075)
            f = RND.uniform(2700, 4200)
            i = int((k + j * .1) * SR)
            s = np.sin(2 * np.pi * (f * t + RND.uniform(-5000, 7000) * t * t)) * np.sin(np.pi * t / .075) * .3
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s[:, None] * np.array([RND.uniform(.3, 1), RND.uniform(.3, 1)])
        k += RND.uniform(.45, .9)
    return x + filtro(RND.standard_normal(len(x)), "bandpass", (200, 900))[:, None] * .05


def toque(d):
    """Celular chamando: dois toques e pausa, com a vibracao."""
    x = np.zeros(int((d + .3) * SR))
    t = T(.42)
    for i in np.arange(0, d, 1.5):
        for j, a in enumerate((0, .5)):
            s = sum(np.sin(2 * np.pi * f * t) * (.6 if f > 1500 else 1) for f in (880, 1108.7, 1760)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.minimum(1, (.42 - t) / .08)
            s = s + .8 * np.sin(2 * np.pi * 95 * t)
            k = int((i + a) * SR)
            s = s[:max(0, len(x) - k)]
            x[k:k + len(s)] += s * .16
    return sala(filtro(x, "lowpass", 5200), .6, .18)


def tv(d):
    """Televisao ao longe."""
    x = filtro(filtro(RND.normal(0, 1, int(d * SR)), "bandpass", (300, 1900)), "lowpass", 1500)
    t = T(d)[:len(x)]
    return x * (.35 + .65 * np.abs(np.sin(t * 7.3) * np.sin(t * 2.1 + 1))) * .5


def _varre(a, b, d, k=1.0):
    """Tom que desliza de a ate b Hz."""
    t = T(d)
    return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** ((t / d) ** k)) / SR)


def ronco():
    """Gigante dormindo: puxa o ar, solta com assobio."""
    t = T(1.25)
    x = filtro(np.sign(np.sin(2 * np.pi * np.cumsum(38 + 8 * np.sin(2 * np.pi * 1.1 * t)) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 17 * t)) + RND.standard_normal(len(t)) * .6, "bandpass", (55, 420)) * np.sin(np.pi * t / 1.25) ** 1.5
    t2 = T(.9)
    y = filtro(RND.standard_normal(len(t2)), "bandpass", (500, 1500)) * np.sin(np.pi * t2 / .9) ** 2 * .35
    return sala(np.concatenate([x, y]), 1.6, .4)


def metal(fs, k, ruido=.4, d=1.6):
    t = T(d)
    x = sum(np.sin(2 * np.pi * f * t + i) * queda(t, k * (1 + .25 * i)) / (1 + .3 * i) for i, f in enumerate(fs))
    return x / len(fs) * 2 + filtro(RND.standard_normal(len(t)), "highpass", 2500) * queda(t, 90) * ruido


def panela():
    """Cai, quica e roda ate parar."""
    x = np.zeros(int(2.2 * SR))
    for a, g in ((0, 1), (.39, .55), (.62, .34), (.78, .22), (.89, .16), (.97, .12), (1.04, .09), (1.10, .07)):
        m = metal([f * (1 + RND.uniform(-.01, .01)) for f in (412, 987, 1530, 2210, 3170, 4480)], 5, .6, 1.1) * g
        i = int(a * SR)
        x[i:i + len(m)] += m[:len(x) - i]
    return sala(x, 1.4, .3)


def talher(g=(1, .4, .2)):
    x = np.zeros(int(1.4 * SR))
    for i, q in enumerate(g):
        m = metal([f * (1 + .01 * i) for f in (2380, 3910, 5640, 7850)], 11, .3, .7) * q
        a = int(.13 * i * (1 - .12 * i) * SR)
        x[a:a + len(m)] += m
    return sala(x, .5, .2)


def talheres(d):
    """Mesa cheia: pratos e talheres espalhados."""
    x = np.zeros((int((d + 1) * SR), 2))
    for a in np.arange(.05, d, .31):
        m = talher((RND.uniform(.3, 1),))[:int(.5 * SR)] * RND.uniform(.3, .7)
        i = int((a + RND.uniform(0, .15)) * SR)
        x[i:i + len(m)] += m[:len(x) - i]
    return x


def pedra():
    t = T(1.3)
    return sala(filtro(RND.standard_normal(len(t)) * (RND.random(len(t)) > .6), "bandpass", (60, 700)) * np.sin(np.pi * t / 1.3) * 2.4 + np.sin(2 * np.pi * 36 * t) * np.sin(np.pi * t / 1.3) * .6, 1.2, .3)


def rugido():
    d = 1.9
    t = T(d)
    f = 92 * (1 - .45 * t / d) * (1 + .05 * np.sin(2 * np.pi * 27 * t))
    v = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * k) / SR + k)) for k in (1, 1.013, 1.49, .5))
    r = RND.standard_normal(len(t))
    x = filtro(v, "bandpass", (70, 900)) + .7 * filtro(v + 2 * r, "bandpass", (500, 2400)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t))
    return sala(np.tanh(x * 1.2) * np.minimum(1, t / .10) * np.minimum(1, (d - t) / .7), 2.2, .5)


def relogio(d):
    x = np.zeros(int((d + .2) * SR))
    for i, a in enumerate(np.arange(0, d, .5)):
        t = T(.05)
        k = int(a * SR)
        x[k:k + len(t)] += (np.sin(2 * np.pi * (2300 if i % 2 else 1750) * t) * queda(t, 130) + .4 * RND.standard_normal(len(t)) * queda(t, 300))[:len(x) - k]
    return sala(x, .5, .25)


def dedos(d):
    """Unhas andando no tapete."""
    x = np.zeros(int((d + .2) * SR))
    for a in np.arange(.02, d * .62, .078):
        t = T(.03)
        k = int((a + RND.uniform(0, .02)) * SR)
        x[k:k + len(t)] += filtro(RND.standard_normal(len(t)), "bandpass", (900, 3800)) * queda(t, 170) * RND.uniform(.5, 1)
    return sala(x, .35, .25)


def queda_livre():
    return sala(_varre(1900, 260, .62, .8) * np.linspace(.2, 1, int(.62 * SR)), .4, .15)


def freada():
    t = T(.34)
    return sala((np.sign(np.sin(2 * np.pi * np.cumsum(980 - 500 * t + 30 * np.sin(2 * np.pi * 70 * t)) / SR)) * .4 + filtro(RND.standard_normal(len(t)), "bandpass", (900, 2600)) * .5) * np.sin(np.pi * t / .34), .3, .15)


def bocada():
    t = T(.5)
    x = filtro(RND.standard_normal(len(t)), "lowpass", 900) * queda(t, 26) * 2 + np.sin(2 * np.pi * (58 * t + 3 * (1 - queda(t, 26)))) * queda(t, 9)
    g = _varre(150, 420, .16) * np.sin(np.pi * T(.16) / .16)
    return sala(np.concatenate([x, np.zeros(int(.10 * SR)), g * .8]), .5, .2)


def arroto():
    d = .62
    t = T(d)
    f = 74 + 26 * np.sin(np.pi * t / d) + 9 * np.sin(2 * np.pi * 13 * t)
    v = filtro(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .5 * RND.standard_normal(len(t)), "bandpass", (120, 900))
    return sala(v * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .16), .5, .25)


def pezinho(d):
    x = np.zeros((int((d + .5) * SR), 2))
    for a in np.arange(0, d, .419):
        p = passo(.9)
        i = int(a * SR)
        x[i:i + len(p)] += p[:len(x) - i]
    return x


def pizzicato():
    """Passo na ponta dos pes."""
    f = hz([62, 65, 67, 69][RND.integers(4)])
    t = T(.22)
    return sala(sum(np.sin(2 * np.pi * f * h * t) * queda(t, 20 + 9 * h) / h for h in (1, 2, 3, 4)) * .8, .5, .25)


def palmas():
    x = np.zeros(int(.5 * SR))
    for a in (0, .011, .023):
        t = T(.16)
        i = int(a * SR)
        x[i:i + len(t)] += filtro(RND.standard_normal(len(t)), "bandpass", (900, 3400)) * queda(t, 32)
    return sala(x, .6, .3)


def telefone(x):
    x = filtro(filtro(x, "highpass", 420, 4), "lowpass", 3000, 4)
    return np.tanh(x * 2.6) * .55


def coro(x):
    """Muitas vozes ao mesmo tempo."""
    n = int(1.2 * SR)
    r = np.zeros((len(x) + n, 2))
    for i, k in enumerate((1, .84, 1.12, .92, 1.22, .76, 1.05, .88)):
        y = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
        a, p = int(RND.uniform(0, .10) * SR), .5 + .4 * (-1) ** i * (i / 8)
        m = min(len(y), len(r) - a)
        r[a:a + m] += y[:m, None] * np.array([1 - p, p]) * .55
    return r + sala(r.mean(1), 2.2, .5)[:len(r)] * .4


def nota(f, d, tipo="piano"):
    t = T(d)
    if tipo == "piano":
        x = sum(np.sin(2 * np.pi * f * h * t * (1 + .0003 * h * h)) * a * queda(t, 2.2 + 1.3 * h) for h, a in ((1, 1), (2, .45), (3, .22), (4, .1)))
        return x * np.minimum(1, t / .004)
    x = sum(np.sin(2 * np.pi * f * h * t + 2.2 * np.sin(2 * np.pi * (4.6 + q) * t) * .12 + q) / h ** 1.5 for h in (1, 2, 3) for q in (0, 1.7))
    return x * .4 * np.minimum(1, t / (d * .3)) * np.minimum(1, (d - t) / (d * .3)).clip(0)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


CLIMAS = {                                              # acordes, tempo da nota, melodia (graus do acorde)
    "misterio": ([(50, 57, 62, 65), (46, 53, 58, 62), (48, 55, 60, 63), (45, 52, 57, 61)], .30, (0, 2, 3, 2, 1, 2, 3, 1), 2),
    "alegre": ([(53, 60, 65, 69), (48, 55, 64, 67), (50, 57, 62, 65), (46, 58, 62, 65)], .19, (0, 2, 3, 1, 2, 3, 2, 1), 1),
    "tensao": ([(38, 45, 50, 51), (39, 46, 51, 52)], .15, (0, 0, 1, 0, 0, 1, 0, 3), 0),
    "travesso": ([(50, 57, 62, 65), (49, 57, 61, 64)], .22, (0, 3, 1, 3, 2, 3, 1, 2), 1),
    "jantar": ([(53, 60, 64, 69), (50, 57, 65, 69), (55, 58, 62, 65), (48, 58, 64, 67)], .24, (3, 1, 2, 1, 3, 2, 1, 2), 1),
    "ternura": ([(53, 60, 69, 72), (52, 60, 67, 72), (50, 57, 65, 69), (46, 58, 65, 70)], .30, (0, 1, 2, 3, 2, 1, 2, 3), 1),
}


def batidao(clima, d):
    """Climas com bateria: disco (124 bpm) e perseguicao (168 bpm)."""
    disco = clima == "disco"
    b = 60 / (124 if disco else 168)
    x = np.zeros((int((d + 2) * SR), 2))
    baixo = (45, 45, 57, 45, 48, 48, 60, 50) if disco else (38, 38, 39, 38, 41, 38, 39, 37)
    mel = (69, 72, 76, 74, 72, 69, 67, 69) if disco else (74, 0, 75, 0, 74, 0, 80, 79)

    def bota(s, t, g, pan=.5):
        i = int(t * SR)
        s = s[:max(0, len(x) - i)]
        x[i:i + len(s)] += s[:, None] * np.array([1 - pan, pan]) * 2 * g
    for i in range(int(d / b * 2) + 1):                                # colcheias
        t = i * b / 2
        if i % 2 == 0:
            q = T(.26)
            bota(np.sin(2 * np.pi * (47 * q + 2.6 * (1 - queda(q, 34)))) * queda(q, 11), t, .55)
        if i % 4 == 2:
            q = T(.18)
            bota(filtro(RND.standard_normal(len(q)), "bandpass", (1000, 4200)) * queda(q, 24), t, .30 if disco else .22)
        q = T(.10)
        bota(filtro(RND.standard_normal(len(q)), "highpass", 7000) * queda(q, 26 if i % 2 else 70), t, .16 if i % 2 else .08, .62)
        q = T(b * .46)
        f = hz(baixo[i % 8])
        bota(filtro(np.sign(np.sin(2 * np.pi * f * q)) + np.sin(2 * np.pi * f * q), "lowpass", 900) * np.minimum(1, (len(q) / SR - q) / .03) * queda(q, 4), t, .15)
        if mel[i % 8]:
            q = T(b * .7)
            f = hz(mel[i % 8] + (0 if disco else -12))
            bota(filtro(sum(np.sign(np.sin(2 * np.pi * f * k * q)) for k in (1, 1.006)), "lowpass", 3200) * queda(q, 9), t, .055, .36)
    e = np.ones(len(x))
    n = int(d * SR)
    e[n:] = 0
    e[max(0, n - 700):n] = np.linspace(1, 0, min(700, n))
    return x * e[:, None]


def pista(clima, d):
    """Musica original da pista de danca, 124 bpm em compassos de 4: bumbo, palmas, baixo em oitavas, guitarra picada, metais e refrao.
    danca: alegre, La menor - Fa - Do - Sol. danca_torta: mesma batida com melodia que escorrega e acentos fora do lugar."""
    torta, b = clima == "danca_torta", 60 / 124
    x, sr = np.zeros((int((d + 2) * SR), 2)), np.random.default_rng(7)

    def bota(s, t, g, pan=.5):
        i = int(t * SR)
        s = s[:max(0, len(x) - i)]
        x[i:i + len(s)] += s[:, None] * np.array([1 - pan, pan]) * 2 * g

    def serra(f, n, k=6):
        q = np.arange(n) / SR
        return sum(np.sin(2 * np.pi * f * h * q * (1 + .0012 * (h % 2))) / h for h in range(1, k + 1))

    def env(n, ataque, cai, solta=.03):
        q = np.arange(n) / SR
        return np.minimum(1, q / ataque) * np.exp(-q * cai) * np.minimum(1, (n / SR - q) / solta).clip(0)
    q = T(.30)
    bumbo = np.tanh(1.6 * np.sin(2 * np.pi * (46 * q + 3.4 * (1 - np.exp(-q * 32)))) * np.exp(-q * 9)) + .25 * filtro(sr.standard_normal(len(q)), "highpass", 3000) * np.exp(-q * 160)
    q = T(.22)
    ru = filtro(sr.standard_normal(len(q)), "bandpass", (900, 5200))
    palma = ru * (np.exp(-q * 26) + .7 * (q > .012) * np.exp(-(q - .012).clip(0) * 60) + .6 * (q > .024) * np.exp(-(q - .024).clip(0) * 26))
    q = T(.16)
    chim = filtro(sr.standard_normal(len(q)), "highpass", 7500)
    aberto, fechado = chim * np.exp(-q * 17), chim * np.exp(-q * 75)
    q = T(.12)
    sino = (np.sign(np.sin(2 * np.pi * 562 * q)) + np.sign(np.sin(2 * np.pi * 845 * q))) * np.exp(-q * 30)
    acordes = ((45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (55, 59, 62))) if not torta else ((45, (57, 60, 63)), (46, (58, 61, 64)), (45, (57, 60, 63)), (44, (56, 59, 62)))
    # refrao em colcheias, 4 compassos (0 = pausa); a segunda volta responde mais agudo
    refrao = ((76, 0, 76, 74, 72, 0, 69, 72, 74, 0, 74, 72, 69, 0, 65, 69, 76, 0, 76, 79, 76, 0, 72, 76, 74, 74, 0, 71, 74, 0, 0, 0),
              (81, 0, 79, 76, 0, 76, 79, 0, 81, 0, 79, 77, 0, 72, 77, 0, 79, 0, 76, 72, 0, 76, 79, 0, 79, 77, 76, 74, 71, 0, 0, 0)) if not torta else \
             ((69, 0, 0, 75, 74, 0, 68, 0, 70, 0, 76, 0, 0, 75, 0, 70, 69, 69, 0, 0, 63, 0, 74, 0, 68, 0, 0, 71, 0, 74, 73, 0),) * 2
    for i in range(int(d / b * 2) + 1):                                    # colcheias
        t, c, m = i * b / 2, i // 8, i % 8
        baixo, ac = acordes[c % 4]
        if i % 2 == 0:
            bota(bumbo, t, .50)
        if i % 4 == 2:
            bota(palma, t, .34), bota(palma, t + .008, .10, .8)
        if torta and m in (3, 6):
            bota(sino, t, .055, .7)
        elif not torta and m in (0, 3, 5) and c % 2:
            bota(sino, t, .030, .68)
        bota(aberto if i % 2 else fechado, t, .17 if i % 2 else .08, .62), bota(fechado, t + b / 4, .06, .4)
        f, n = hz(baixo - 12 + 12 * (i % 2)), int(b * .44 * SR)
        bota(np.tanh(1.5 * filtro(serra(f, n, 8), "lowpass", 720) * env(n, .004, 5)), t, .24)
        if m in (1, 3, 4, 7) if not torta else m in (0, 3, 4):             # guitarra picada
            n = int(.09 * SR)
            bota(filtro(sum(serra(hz(a + 12), n, 7) for a in ac), "bandpass", (700, 4500)) * env(n, .002, 26, .02), t, .075, .3)
        if m == 0:                                                         # cordas de fundo
            n = int(b * 4 * SR)
            bota(filtro(sum(serra(hz(a + 12) * k, n, 4) for a in ac for k in (.997, 1.003)), "lowpass", 2400) * env(n, .12, .3, .15), t, .016, .5)
        nota_ = refrao[(c // 4) % 2][i % 32]
        if nota_:
            n = int(b * .62 * SR)
            q = np.arange(n) / SR
            fz = hz(nota_) * (1 + (.05 * np.exp(-q * 14) if torta else -.035 * np.exp(-q * 40)))
            fase = 2 * np.pi * np.cumsum(fz) / SR
            s = sum(np.sin(fase * h) / h ** .8 for h in range(1, 8)) + .5 * sum(np.sin(fase * 1.005 * h) / h for h in range(1, 6))
            bota(filtro(s, "lowpass", 3600) * env(n, .010, 5), t, .050, .58)
    n = int(d * SR)
    x[n:] = 0
    x[max(0, n - 700):n] *= np.linspace(1, 0, min(700, n))[:, None]
    return np.tanh(x * 1.05) * .9


def musica(clima, d):
    if clima in ("disco", "perseguicao"):
        return batidao(clima, d)
    ac, passo_, mel, oit = CLIMAS[clima]
    x = np.zeros(int((d + 3) * SR))
    comp = passo_ * 8
    for c in range(int(np.ceil(d / comp))):
        a = ac[c % len(ac)]
        for f in a:
            s = nota(hz(f), comp * 1.35, "cordas") * .10
            i = int(max(0, c * comp - comp * .15) * SR)
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s
        for k, g in enumerate(mel):
            s = nota(hz(a[g] + 12 * oit), 1.4) * (.16 if k % 4 == 0 else .10)
            if clima == "tensao":
                s = filtro(s, "lowpass", 900) * 2.6
            i = int((c * comp + k * passo_ + RND.uniform(0, .008)) * SR)
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s
    e = np.ones(len(x))
    n, z = int(d * SR), int(.5 * SR)
    e[n:] = 0
    e[max(0, n - z):n] = np.linspace(1, 0, min(z, n))
    e[:z // 2] *= np.linspace(0, 1, z // 2)
    return sala(filtro(x, "highpass", 45) * e, 1.8, .30)


def trilha_auto(rot, tempo, eventos, perfil, saida, pos):
    """Diretor de som: narracao, dialogos, musica e efeitos em faixas separadas; a voz abre espaco, o susto cala a musica um instante antes."""
    import acervo
    fps, lugar = tempo["fps"], {p["id"]: p["cena"] for p in rot["planos"]}
    dur = tempo["total"] / fps + rot.get("fim_preto", 0)
    N = int(dur * SR) + SR
    F = {k: np.zeros((N, 2)) for k in ("narracao", "dialogos", "musica", "efeitos")}

    def por(b, x, t, g=1.0):
        i = max(0, int(t * SR))
        x = (x if x.ndim == 2 else np.stack([x, x], 1))[:max(0, N - i)]
        F[b][i:i + len(x)] += x * g
    m = perfil["som"]
    for q in tempo["planos"]:
        for f in q["falas"]:
            x = sf.read(f"{sys.argv[2]}/falas/{f['arquivo']}")[0]
            if not f.get("pronta"):
                x = np.tanh(x * (.17 / np.sqrt((x[np.abs(x) > .02] ** 2).mean())))
            if rot["vozes"][f["quem"]].get("efeito") == "ligacao":
                x = som_jovem.ligacao(x)
            por("narracao" if f["quem"] == "narrador" else "dialogos", x, q["inicio"] + f["t"])
        for fr, tipo in eventos.get(q["id"], [])[:14]:
            if tipo == "monstro":
                por("efeitos", passo_gigante(), q["inicio"] + fr / fps, .45)
            else:                                                        # passo gravado conforme o piso, cada um um pouco diferente
                cen = lugar[q["id"]].split("_")[0]
                x, v = acervo.tocar("passo_madeira" if cen in ("ap", "dormitorio", "loja", "magia") else "passo_chao", 1)
                x = np.asarray(x)
                k = 1 + .10 * np.sin(fr * 12.9898 + len(cen))
                i = np.arange(0, len(x) - 1, k)
                por("efeitos", x[i.astype(int)], q["inicio"] + fr / fps, v * (.75 if tipo == "pe" else .5))
    for t, nome, g, d in pos["sons"]:
        x, v = acervo.tocar(nome, d or 3)
        por("efeitos", np.asarray(x), t, v * g)
    ini = {q["id"]: q["inicio"] for q in tempo["planos"]}
    for k, (pid, clima, g) in enumerate(rot["musica"]):
        a, b = ini[pid], ini[rot["musica"][k + 1][0]] if k + 1 < len(rot["musica"]) else tempo["total"] / fps
        if clima:                                                        # uma emocao entra enquanto a outra sai
            a0 = max(0, a - .35)
            x = (batidao if clima == "disco" else pista if clima.startswith("danca") else acervo.musica)(clima, b - a0 + .35).copy()
            n = min(len(x) // 2, int(.7 * SR))
            if a0 > 0:
                x[:n] *= np.sin(np.linspace(0, np.pi / 2, n))[:, None]
            if k + 1 < len(rot["musica"]):
                x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None]
            por("musica", x, a0, g * m.get("musica", 1))
    porta = np.ones(N)
    for a, b in pos.get("crescendos", []):                               # a musica cresce ate a revelacao
        i, j = int(a * SR), min(N, int(b * SR))
        porta[i:j] = np.maximum(porta[i:j], np.linspace(1, 1.55, max(0, j - i)))
    for t, d in pos.get("cortes", []):                                   # pausa comica ou antes da virada: a musica some e volta
        i, j, r = int(max(0, t) * SR), min(N, int((t + d) * SR)), int(.05 * SR)
        porta[i:j] = np.minimum(porta[i:j], np.maximum(.08, 1 - np.arange(max(0, j - i)) / r))
    for t, d in pos["silencios"]:                                        # silencio curto: a imagem respira antes da revelacao
        a, b, r = int(max(0, t) * SR), int((t + d) * SR), int(.06 * SR)
        porta[a:b] = np.minimum(porta[a:b], .06)
        porta[max(0, a - r):a] = np.minimum(porta[max(0, a - r):a], np.linspace(1, .06, r)[-len(porta[max(0, a - r):a]):] if a else 1)
        porta[b:b + r] = np.minimum(porta[b:b + r], np.linspace(.06, 1, r)[:len(porta[b:b + r])])
    e = np.sqrt(filtro(((F["narracao"] + F["dialogos"]) ** 2).mean(1), "lowpass", 4, 1).clip(0))
    e = np.minimum(1, e / .07)
    F["musica"] *= (porta * (1 - (1 - m["musica_sob_a_voz"]) * e))[:, None]
    F["efeitos"] *= (1 - (1 - m["efeitos_sob_a_voz"]) * e)[:, None]
    if rot.get("narracao_inteira"):                                      # narracao continua: durante a fala o efeito fica 9 dB abaixo da voz
        env = lambda y: np.sqrt(filtro((y ** 2).mean(1), "lowpass", 5, 1).clip(1e-10))
        v, x = env(F["narracao"] + F["dialogos"]), env(F["efeitos"])
        teto = np.where(v > .02, np.minimum(1, v * .35 / x), 1.0)
        F["efeitos"] *= filtro(teto, "lowpass", 8, 1).clip(0, 1)[:, None]
    n = int(dur * SR)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    for k in F:
        F[k] = F[k][:n]
        sf.write(f"{saida[:-4]}_faixa_{k}.flac", np.clip(F[k], -1, 1), SR, subtype="PCM_16")
    return np.tanh(sum(F.values()) * 1.15)


def trilha_jovem(rot, tempo, eventos, perfil, saida):
    """Quatro faixas separadas (narracao, dialogos, musica, efeitos), voz sempre na frente. Devolve a mistura."""
    fps = tempo["fps"]
    dur = tempo["total"] / fps + rot.get("fim_preto", 0)
    N = int(dur * SR) + SR
    F = {k: np.zeros((N, 2)) for k in ("narracao", "dialogos", "musica", "efeitos")}

    def por(b, x, t, g=1.0):
        i = max(0, int(t * SR))
        x = (x if x.ndim == 2 else np.stack([x, x], 1))[:max(0, N - i)]
        F[b][i:i + len(x)] += x * g
    P, m = {p["id"]: p for p in rot["planos"]}, perfil["som"]
    ant = None
    for q in tempo["planos"]:
        p, t0, d = P[q["id"]], q["inicio"], q["quadros"] / fps
        for f in q["falas"]:
            x = sf.read(f"{sys.argv[2]}/falas/{f['arquivo']}")[0]
            v = np.sqrt((x[np.abs(x) > .02] ** 2).mean())
            x = np.tanh(x * (.17 / v))                                      # todas as vozes no mesmo volume
            if rot["vozes"][f["quem"]].get("efeito") == "ligacao":
                x = som_jovem.ligacao(x)
            por("narracao" if f["quem"] == "narrador" else "dialogos", x, t0 + f["t"])
        for n, s in p.get("sons", []):
            if n == "grilos":
                por("efeitos", grilos(d), t0, .14)
            else:
                fx, g = som_jovem.SONS[n] if n in som_jovem.SONS else (lambda _: talher(), .30)
                por("efeitos", fx(max(.1, d - s)), t0 + s, g)
        for fr, _ in eventos.get(q["id"], [])[:14]:
            por("efeitos", passo(), t0 + fr / fps, .10)
        if ant and ant != p["cena"]:
            por("efeitos", som_jovem.varre(), t0 - .16, m["corte"])
        ant = p["cena"]
    ini = {q["id"]: q["inicio"] for q in tempo["planos"]}
    for k, (pid, clima, g) in enumerate(rot["musica"]):
        a, b = ini[pid], ini[rot["musica"][k + 1][0]] if k + 1 < len(rot["musica"]) else tempo["total"] / fps
        if clima:
            por("musica", som_jovem.musica(clima, b - a), a, g)
    fala = F["narracao"] + F["dialogos"]
    e = np.sqrt(filtro((fala ** 2).mean(1), "lowpass", 4, 1).clip(0))
    e = np.minimum(1, e / .07)
    F["musica"] *= (1 - (1 - m["musica_sob_a_voz"]) * e)[:, None]
    F["efeitos"] *= (1 - (1 - m["efeitos_sob_a_voz"]) * e)[:, None]
    n = int(dur * SR)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    for k in F:
        F[k] = F[k][:n]
        sf.write(f"{saida[:-4]}_faixa_{k}.flac", np.clip(F[k], -1, 1), SR, subtype="PCM_16")
    return np.tanh(sum(F.values()) * 1.15)


def trilha(rot, tempo, eventos):
    dur = tempo["total"] / tempo["fps"] + rot.get("fim_preto", 0)
    N = int(dur * SR) + SR
    voz, efe, mus = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))

    def por(b, x, t, g=1.0):
        i = int(t * SR)
        x = x if x.ndim == 2 else np.stack([x, x], 1)
        x = x[:max(0, N - i)]
        b[i:i + len(x)] += x * g
    P = {p["id"]: p for p in rot["planos"]}
    ant = None
    for q in tempo["planos"]:
        p, t0, d = P[q["id"]], q["inicio"], q["quadros"] / tempo["fps"]
        for f in q["falas"]:
            x, ef = sf.read(f"{sys.argv[2]}/falas/{f['arquivo']}")[0], rot["vozes"][f["quem"]].get("efeito")
            por(voz, {None: lambda y: y, "telefone": telefone, "coro": coro}[ef](x), t0 + f["t"], 1.0)
        for s in p.get("pisca", []):
            por(efe, faisca(), t0 + s, .34)
        for n, s in p.get("sons", []):
            fx, g = {"batida": (batida, .95), "grave": (lambda: grave(d + .5), .30), "susto": (susto, .42), "rosnado": (rosnado, .42), "coracao": (lambda: coracao(d), .75),
                     "grilos": (lambda: grilos(d), .16), "passaros": (lambda: passaros(d), .22), "passos_rapidos": (None, 0),
                     "ronco": (ronco, .60), "panela": (panela, .80), "pedra": (pedra, .55), "rugido": (rugido, .85), "talher": (talher, .60), "talheres": (lambda: talheres(d), .22),
                     "relogio": (lambda: relogio(d), .42), "dedos": (lambda: dedos(d), .75), "queda": (queda_livre, .22), "impacto": (passo_gigante, .95), "freada": (freada, .30), "bocada": (bocada, .95),
                     "arroto": (arroto, .50), "pezinho": (lambda: pezinho(d), .50), "disco": (palmas, .40), "silencio": (None, 0),
                     "toque": (lambda: toque(d - s), .55), "tv": (lambda: tv(d), .10)}[n]
            if fx:
                por(efe, fx(), t0 + s, g)
        for fr, tipo in eventos.get(q["id"], []):
            por(efe, {"monstro": passo_gigante, "ponta": pizzicato}.get(tipo, passo)(), t0 + fr / tempo["fps"], {"monstro": .55, "ponta": .10}.get(tipo, .34))
        if ant and ant != p["cena"] or p.get("zoom"):
            por(efe, vento(), max(0, t0 - .2), .20)
        ant = p["cena"]
    m = rot["musica"]
    ini = {q["id"]: q["inicio"] for q in tempo["planos"]}
    for k, (pid, clima, g) in enumerate(m):
        a = ini[pid]
        b = ini[m[k + 1][0]] if k + 1 < len(m) else tempo["total"] / tempo["fps"]
        if clima:
            por(mus, musica(clima, b - a), a, g)
    e = np.sqrt(filtro((voz ** 2).mean(1), "lowpass", 5, 1).clip(0))
    duck = 1 / (1 + 5.0 * np.minimum(.25, e))
    fala = np.minimum(1, e / .06)                                        # a voz manda: efeito forte abaixa enquanto alguem fala
    forte = np.sqrt(filtro((efe ** 2).mean(1), "lowpass", 8, 1).clip(1e-12))
    baixa = np.minimum(1, .055 / forte) * fala + (1 - fala)
    x = voz * 1.1 + efe * (baixa * (.55 + .45 * duck))[:, None] + mus * duck[:, None]
    return np.tanh(x * 1.25)[:int(dur * SR)]


def frases(tempo, letras=42):
    """[(inicio, fim, texto)] em blocos curtos, para a legenda separada do YouTube."""
    r = []
    for q in tempo["planos"]:
        for f in q["falas"]:
            b = []
            for w in f["palavras"]:
                if b and (sum(len(x[0]) + 1 for x in b) + len(w[0]) > letras or b[-1][0][-1] in ".!?"):
                    r.append((q["inicio"] + f["t"] + b[0][1], q["inicio"] + f["t"] + w[1], " ".join(x[0] for x in b)))
                    b = []
                b.append(w)
            r.append((q["inicio"] + f["t"] + b[0][1], q["inicio"] + f["t"] + b[-1][2], " ".join(x[0] for x in b)))
    return r


def srt(tempo, arq):
    def h(t):
        c = round(t * 1000)
        return f"{c // 3600000:02d}:{c // 60000 % 60:02d}:{c // 1000 % 60:02d},{c % 1000:03d}"
    open(arq, "w").write("\n".join(f"{i}\n{h(a)} --> {h(b)}\n{t}\n" for i, (a, b, t) in enumerate(frases(tempo), 1)))


def ass_adulto(tempo, arq, tam, L):
    """Legenda pequena, branca e discreta: poucas palavras por vez, sombra suave, dentro da area segura."""
    W, H = tam
    n, fino = round(W * L["tamanho"]), L.get("contorno", 0)                    # contorno: preto, fino e nitido (perfis novos)
    r = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: L,{L['fonte']},{n},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,{W * fino:.1f},0,2,{round(W * .13)},{round(W * .13)},{round(H * L['altura'])},1",
         f"Style: S,{L['fonte']},{n},&H50000000,&H50000000,&H58000000,&H00000000,0,0,0,0,100,100,0,0,1,{W * .0052:.1f},0,2,{round(W * .13)},{round(W * .13)},{round(H * L['altura'])},1",
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    def h(t):
        c = round(t * 100)
        return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"
    B = []
    for q in tempo["planos"]:
        for f in q["falas"]:
            t0, blocos = q["inicio"] + f["t"], [[]]
            for w in f["palavras"]:
                b = blocos[-1]
                if b and (len(b) == L["palavras"] or sum(len(x[0]) + 1 for x in b) + len(w[0]) > L["letras"] or b[-1][0][-1] in ".,!?:" or fino and w[1] - b[-1][2] > .20):
                    blocos.append([])
                blocos[-1].append(w)
            for i in range(len(blocos) - 1, 0, -1):                          # palavrinha sozinha no fim do bloco vai para o seguinte
                a = blocos[i - 1]
                if len(a) > 2 and len(a[-1][0]) <= 3 and a[-1][0][-1] not in ".,!?:" and sum(len(x[0]) + 1 for x in blocos[i]) + len(a[-1][0]) <= L["letras"] + 3:
                    blocos[i].insert(0, a.pop())
            B += [(t0 + b[0][1], t0 + b[-1][2], " ".join(x[0] for x in b)) for b in blocos]
    for i, (a, b, t) in enumerate(B):
        prox = B[i + 1][0] if i + 1 < len(B) else b + .3
        b = prox if prox - b < .35 else b + .12
        t = t.rstrip(".,:")
        r.append(f"Dialogue: 0,{h(a)},{h(b)},S,,0,0,0,,{{\\blur{W * .0045:.1f}}}{t}")
        r.append(f"Dialogue: 1,{h(a)},{h(b)},L,,0,0,0,,{t}")
    open(arq, "w").write("\n".join(r) + "\n")


def ass_pop(tempo, arq, tam, L):
    """Legenda animada: uma ou duas palavras por vez, grandes, com contorno, entrando com um salto. Palavra forte em cor."""
    import lexico
    W, H = tam
    n = round(min(W, H) * L["tamanho"])
    r = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: P,{L['fonte']},{n},&H00FFFFFF,&H00FFFFFF,&H00180C08,&H70000000,0,0,0,0,100,100,1,0,1,{n * .085:.1f},{n * .045:.1f},5,20,20,20,1",
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    def h(t):
        c = round(t * 100)
        return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"
    quente, frio, B = {"susto", "luta", "pressa", "raiva", "vitoria"}, {"medo", "magia", "misterio", "tristeza"}, []
    for q in tempo["planos"]:
        for f in q["falas"]:
            g = [[]]
            for w in f["palavras"]:
                b = g[-1]
                if b and (len(b) >= L["palavras"] or sum(len(x[0]) + 1 for x in b) + len(w[0]) > L["letras"] or b[-1][0][-1] in ".,!?:;"):
                    g.append([])
                g[-1].append(w)
            B += [(q["inicio"] + f["t"] + b[0][1], q["inicio"] + f["t"] + b[-1][2], " ".join(x[0] for x in b), f["quem"]) for b in g]
    for i, (a, b, t, quem) in enumerate(B):
        prox = B[i + 1][0] if i + 1 < len(B) else b + .3
        b = prox if prox - b < .30 else b + .10
        t = t.strip(".,:;\"'").upper().replace("{", "").replace("}", "")
        if not t:
            continue
        e = lexico.emocao(t)
        cor = "&H3CE0FF&" if e in quente else "&HFFE65A&" if e in frio else "&HFFFFFF&" if quem == "narrador" else "&HB8F0B4&"
        k = min(1, L["letras"] * 1.12 / max(1, len(t))) * (1.12 if e in quente else 1)
        s0, s1, s2 = round(72 * k), round(112 * k), round(100 * k)
        gira = (-2.5, 2, 0, 1.5, -1.5)[i % 5] if e else 0
        r.append(f"Dialogue: 0,{h(a)},{h(b)},P,,0,0,0,,{{\\pos({W // 2},{round(H * (1 - L['altura']))})\\frz{gira}\\c{cor}\\fscx{s0}\\fscy{s0}\\t(0,70,\\fscx{s1}\\fscy{s1})\\t(70,140,\\fscx{s2}\\fscy{s2})}}{t}")
    open(arq, "w").write("\n".join(r) + "\n")


def ass(tempo, arq, tam):
    """A palavra falada em destaque e com um pequeno salto. Em pe: ate 3 palavras grandes. Deitado: ate 5, menores, embaixo."""
    W, H = tam
    deitado = W > H
    npal, nlet, larg = (5, 27, 40) if deitado else (3, 14, 12.8)
    if deitado:
        W = H * .56                                                       # medidas da letra tiradas da altura
    est = f"Style: L,Lilita One,{round(W * .128)},&H00FFFFFF,&H00FFFFFF,&H00140A06,&H78000000,0,0,0,0,100,100,1,0,1,{W * .0125:.1f},{W * .005:.1f},2,{round(W * .055)},{round(W * .055)},{round(H * (.060 if deitado else .215))},1"
    W = tam[0]
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         est, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    def h(t):
        c = round(t * 100)
        return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"
    for q in tempo["planos"]:
        for f in q["falas"]:
            t0, blocos = q["inicio"] + f["t"], [[]]
            for w in f["palavras"]:
                b = blocos[-1]
                if b and (len(b) == npal or sum(len(x[0]) + 1 for x in b) + len(w[0]) > nlet or b[-1][0][-1] in ".,!?"):
                    blocos.append([])
                blocos[-1].append(w)
            cor = "&H4FC3FF&" if f["quem"] == "narrador" else "&HC9A6FF&"
            for b in blocos:
                k = min(1, larg / max(len(x[0]) for x in b))              # palavra comprida encolhe para caber na tela
                g, m = round(112 * k), round(104 * k)
                for i, w in enumerate(b):
                    fim = b[i + 1][1] if i + 1 < len(b) else w[2]
                    tx = " ".join((f"{{\\c{cor}\\fscx{g}\\fscy{g}\\t(0,90,\\fscx{m}\\fscy{m})}}{x[0].upper()}{{\\r}}" if j == i else x[0].upper()) for j, x in enumerate(b))
                    L.append(f"Dialogue: 0,{h(t0 + w[1])},{h(t0 + fim)},L,,0,0,0,,{tx}")
    open(arq, "w").write("\n".join(L) + "\n")


def juntar(d, fps, n):
    """Quadros JPEG de um plano -> plano.mkv quase sem perda, bem menor para guardar e baixar."""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", d + "/%05d.jpg", "-frames:v", str(n), "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-g", "24", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", d + "/parcial.mkv"], check=True)
    os.replace(d + "/parcial.mkv", d + "/plano.mkv")


def medir(v):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_packets", "-of", "csv=p=0", v], capture_output=True, text=True, check=True)
    return tuple(int(x) for x in r.stdout.strip().split(","))


def main():
    rot, pasta, saida = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
    tempo = json.load(open(pasta + "/tempo.json"))
    lista, eventos = [], {}
    onde = json.load(open(pasta + "/quadros.json"))                      # {plano: pasta dos quadros}
    for q in tempo["planos"]:                                            # confere todos os quadros antes de exportar
        v = onde[q["id"]] + "/plano.mkv"
        if not os.path.isfile(v):                                        # quadros soltos: vira um video do plano, igual aos que ja vem prontos
            falta = [f for f in range(1, q["quadros"] + 1) if not os.path.isfile(f"{onde[q['id']]}/{f:05d}.jpg")]
            if falta:
                raise SystemExit(f"plano {q['id']}: faltam {len(falta)} de {q['quadros']} quadros")
            juntar(onde[q["id"]], tempo["fps"], q["quadros"])
        lista.append((v, q["quadros"]))
        eventos[q["id"]] = json.load(open(onde[q["id"]] + "/passos.json"))
    perfil = json.load(open(f"{PERFIS}/{rot['perfil']}.json")) if rot.get("perfil") else None
    if perfil and perfil.get("pos"):
        import pos
        plano_pos = rot.get("pos") or pos.planejar(rot, tempo, perfil)        # o perfil 2D ja traz os sons com hora marcada
        json.dump(plano_pos, open(pasta + "/pos.json", "w"), ensure_ascii=False, indent=1)
        x = trilha_auto(rot, tempo, eventos, perfil, saida, plano_pos)
    else:
        plano_pos = None
        x = trilha_jovem(rot, tempo, eventos, perfil, saida) if perfil else trilha(rot, tempo, eventos)
    sf.write(pasta + "/trilha.wav", x, SR)
    with ThreadPoolExecutor(4) as ex:                                    # cada plano tem de ter exatamente os seus quadros
        medidas = list(ex.map(lambda v: medir(v[0]), lista))
    ruins = [v for (v, n), m in zip(lista, medidas) if m[2] != n or m[:2] != medidas[0][:2]]
    if ruins:
        raise SystemExit("planos com quadros a mais ou a menos: " + ", ".join(ruins))
    W, H = medidas[0][:2]
    n = sum(m[2] for m in medidas)
    if plano_pos:
        videos = pos.aplicar(tempo, plano_pos["efeitos"], {q["id"]: v for q, (v, _) in zip(tempo["planos"], lista)}, f"{pasta}/pos_{W}x{H}", (W, H))
        lista = [(videos[q["id"]], q["quadros"]) for q in tempo["planos"]]
    open(pasta + "/planos.txt", "w").write("".join(f"file '{os.path.abspath(v)}'\n" for v, _ in lista))
    srt(tempo, saida[:-4] + ".srt")
    if perfil:
        (ass_pop if perfil["legenda"].get("estilo") == "pop" else ass_adulto)(tempo, pasta + "/legendas.ass", (W, H), perfil["legenda"])
    else:
        ass(tempo, pasta + "/legendas.ass", (W, H))
    fps, preto = tempo["fps"], rot.get("fim_preto", 0)
    if n > 4000 and not preto:                                           # video longo: quatro pedacos gravados ao mesmo tempo e colados sem perda
        partes, ac, x = [[] for _ in range(4)], 0, 0
        for v, k in lista:
            partes[min(3, (ac + k // 2) * 4 // n)].append((v, ac, k))
            ac += k

        def pedaco(i):
            open(f"{pasta}/parte{i}.txt", "w").write("".join(f"file '{os.path.abspath(v)}'\n" for v, _, _ in partes[i]))
            z = partes[i][0][1]
            return subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{pasta}/parte{i}.txt", "-an", "-vf",
                                   f"setpts=(N+{z})/{fps}/TB,ass={pasta}/legendas.ass:fontsdir={FONTES},setpts=N/{fps}/TB,format=yuv420p", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "20", "-r", str(fps), "-profile:v", "high",
                                   "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "12288", f"{pasta}/parte{i}.mp4"]).returncode
        with ThreadPoolExecutor(4) as ex:
            if any(ex.map(pedaco, range(4))):
                raise SystemExit("falha ao gravar um pedaco")
        open(pasta + "/partes.txt", "w").write("".join(f"file '{os.path.abspath(pasta)}/parte{i}.mp4'\n" for i in range(4)))
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", pasta + "/partes.txt", "-i", pasta + "/trilha.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,alimiter=limit=0.7:level=false",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(tempo["total"] / fps), saida])
    else:
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", pasta + "/planos.txt", "-i", pasta + "/trilha.wav", "-vf",
                              f"setpts=N/{fps}/TB,ass={pasta}/legendas.ass:fontsdir={FONTES},tpad=stop_duration={preto}:color=black,format=yuv420p", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000",
                              "-c:v", "libx264", "-preset", "veryfast" if W > H else "faster", "-crf", "18" if W > H else "16", "-r", str(fps), "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                              "-t", str(tempo["total"] / fps + preto), saida])
    if r.returncode:
        raise SystemExit("falha no FFmpeg")
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_name,width,height,nb_read_frames", "-of", "json", saida], capture_output=True, text=True, check=True)
    v, a = json.loads(r.stdout)["streams"][:2]
    if (v["codec_name"], v["width"], v["height"], int(v["nb_read_frames"]), a["codec_name"]) != ("h264", W, H, n + round(preto * fps), "aac"):
        raise SystemExit(f"video final fora do padrao: {v} {a}")
    print(f"[ARKIDIA] {saida}: {n} quadros + {preto} s de fecho, {os.path.getsize(saida) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
