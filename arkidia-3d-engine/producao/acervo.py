"""Acervo de som: os efeitos sintetizados, os gravados (biblioteca/som, todos CC0) e as musicas por emocao.

SONS = {nome: (funcao da duracao restante, volume)}; musica(clima, duracao) serve tanto os climas gravados como os do motor."""
import functools
import os

import numpy as np
import soundfile as sf
import som_jovem as j
from scipy.signal import resample_poly
from som_jovem import SR, T, fil, hz, q, ruido, sala

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI) + "/biblioteca/som"


@functools.lru_cache(64)
def ler(arq):
    x, sr = sf.read(arq)
    return resample_poly(x, SR // 300, sr // 300, axis=0)


def gravado(nome):
    def f(d):
        x = ler(f"{PASTA}/efeitos/{nome}.ogg")
        if nome.startswith("amb_"):                                       # fundo continuo: repete e entra e sai macio
            n = int(d * SR)
            x = np.tile(x, n // len(x) + 1)[:n].copy()
            k = min(n // 3, int(.25 * SR))
            if k:
                x[:k] *= np.linspace(0, 1, k)
                x[-k:] *= np.linspace(1, 0, k)
        return x
    return f


def fase(f):
    return 2 * np.pi * np.cumsum(f) / SR


def subida(d=1.6):
    t = T(d)
    u = t / d
    return (fil(ruido(len(t)), "bandpass", (500, 5000)) * u ** 3 + .35 * np.sin(fase(90 + 520 * u ** 2)) * u ** 2) * np.minimum(1, (d - t) / .02)


def estrondo(d=1.8):
    t = T(d)
    return np.tanh(2.2 * np.sin(fase(34 + 70 * q(t, 14))) * q(t, 2.6)) + .5 * fil(ruido(len(t)), "lowpass", 900) * q(t, 9)


def estalo():
    t = T(.09)
    return np.sin(fase(380 + 900 * t / .09)) * q(t, 34)


def boing():
    t = T(.75)
    return np.sin(fase(190 + 120 * np.sin(2 * np.pi * 9 * t) * q(t, 4) + 60 * t)) * q(t, 4.2)


def trombone():
    s = []
    for m, d in ((58, .30), (57, .30), (56, .30), (55, .95)):
        t = T(d)
        f = hz(m) * (1 + (.022 * np.sin(2 * np.pi * 5.6 * t) if d > .5 else 0))
        s.append(sum(np.sin(k * fase(f * np.ones(len(t)))) / k for k in range(1, 7)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .06) * (1 - .3 * t / d))
    return sala(fil(np.concatenate(s), "lowpass", 1700), .7, .18)


def ba_dum_tss():
    x = np.zeros(int(1.3 * SR))
    for t0, f in ((0, 170), (.17, 130)):
        t = T(.2)
        y = np.sin(fase(f + 80 * q(t, 30))) * q(t, 16) + .5 * fil(ruido(len(t)), "bandpass", (1200, 6000)) * q(t, 30)
        x[int(t0 * SR):int(t0 * SR) + len(y)] += y
    t = T(.9)
    x[int(.38 * SR):int(.38 * SR) + len(t)] += .7 * fil(ruido(len(t)), "highpass", 5000) * q(t, 5)
    return x


def desliza(a, b, d):
    t = T(d)
    f = a * (b / a) ** (t / d)
    return (np.sin(fase(f * (1 + .012 * np.sin(2 * np.pi * 7 * t)))) + .15 * fil(ruido(len(t)), "bandpass", (1500, 5000))) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .08)


def corrida(d):
    """Pezinhos de desenho animado: arranque e disparada."""
    d = min(d, 1.5)
    x, t0, k = np.zeros(int((d + .2) * SR)), 0, 0
    while t0 < d:
        t = T(.06)
        y = np.sin(fase(420 + 260 * (k % 2) - 900 * t)) * q(t, 60)
        x[int(t0 * SR):int(t0 * SR) + len(y)] += y
        t0 += max(.055, .13 - .02 * k)
        k += 1
    return x


def erro():
    t = T(.42)
    return fil(np.sign(np.sin(2 * np.pi * 116 * t)) + np.sign(np.sin(2 * np.pi * 123 * t)), "lowpass", 1500) * (((t < .17) | (t > .22)) * 1.0) * np.minimum(1, (.42 - t) / .03)


def estatico(d):
    t = T(min(d, .9))
    return fil(ruido(len(t)), "bandpass", (900, 7000)) * (.4 + .6 * (np.sin(2 * np.pi * 13 * t) * np.sin(2 * np.pi * 31 * t) > -.2)) * np.minimum(1, (t[-1] - t) / .05)


def foto():
    x = np.zeros(int(.35 * SR))
    for t0 in (0, .11):
        y = fil(ruido(int(.03 * SR)), "bandpass", (1500, 9000)) * q(T(.03), 110)
        x[int(t0 * SR):int(t0 * SR) + len(y)] += y
    return x


def fogo(d):
    x = .35 * fil(ruido(int(d * SR)), "lowpass", 700)
    for t0 in j.RND.uniform(0, max(.1, d - .05), int(d * 16) + 1):
        y = fil(ruido(int(.02 * SR)), "highpass", 1500) * q(T(.02), 240) * j.RND.uniform(.3, 1.4)
        i = int(t0 * SR)
        y = y[:len(x) - i]
        x[i:i + len(y)] += y
    return x


def chuva(d):
    return fil(ruido(int(d * SR)), "bandpass", (1200, 8500)) * .5 + fil(ruido(int(d * SR)), "bandpass", (300, 900)) * .25


def vento_longo(d):
    t = T(d)
    return fil(ruido(len(t)), "bandpass", (180, 900)) * (.55 + .45 * np.sin(2 * np.pi * .33 * t + 1)) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3)


def zumbido(d):
    """Fundo grave de lugar fechado e estranho: duas notas quase iguais batendo devagar."""
    t = T(d)
    return (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 55.7 * t) + .5 * np.sin(2 * np.pi * 110.4 * t) + .5 * fil(ruido(len(t)), "lowpass", 220)) * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4)


def sussurro(d):
    d = min(d, 1.1)
    t = T(d)
    return fil(ruido(len(t)), "bandpass", (1800, 6500)) * (np.sin(2 * np.pi * 4.3 * t) * np.sin(2 * np.pi * 1.7 * t + 1)) ** 2 * np.minimum(1, (d - t) / .1)


def telefone_toca():
    t = T(1.1)
    return (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1108 * t)) * ((t % .1) < .06) * ((t < .42) | (t > .6)) * np.minimum(1, (1.1 - t) / .05)


def urro(k=1.0, d=1.6):
    """Voz de criatura: serra grave com formantes que abrem e fecham. k: tamanho (1 gigante, 3 pequena)."""
    t = T(d)
    f = (44 + 26 * np.sin(np.pi * t / d)) * k * (1 + .05 * fil(ruido(len(t)), "lowpass", 30))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x = fil(s, "bandpass", (90 * k ** .5, 420 * k ** .5)) + .7 * fil(s + .3 * ruido(len(t)), "bandpass", (500 * k ** .5, 1300 * k ** .5)) * np.sin(np.pi * t / d)
    return sala(np.tanh(2.4 * x) * np.minimum(1, t / .12) * np.minimum(1, (d - t) / .45), 1.6, .3)


def _antigos():
    import montar as m                                                    # efeitos do primeiro perfil
    return {"batida": (lambda d: m.batida(), .55), "susto": (lambda d: m.susto(), .34), "coracao": (lambda d: m.coracao(min(d, 3)), .55), "relogio": (lambda d: m.relogio(min(d, 4)), .30),
            "ronco": (lambda d: m.ronco(), .36), "bocada": (lambda d: m.bocada(), .50), "arroto": (lambda d: m.arroto(), .36), "pedra": (lambda d: m.pedra(), .36), "freada": (lambda d: m.freada(), .22),
            "impacto": (lambda d: m.passo_gigante(), .62), "queda_livre": (lambda d: m.queda_livre(), .22), "tv": (lambda d: m.tv(min(d, 3)), .10), "grilos": (lambda d: m.grilos(d), .14)}


NOVOS = {
    "subida": (lambda d: subida(), .22), "estrondo": (lambda d: estrondo(), .50), "estalo": (lambda d: estalo(), .24), "boing": (lambda d: boing(), .24), "trombone": (lambda d: trombone(), .13),
    "ba_dum_tss": (lambda d: ba_dum_tss(), .30), "queda_apito": (lambda d: desliza(1500, 260, .85), .11), "sobe_apito": (lambda d: desliza(300, 1700, .55), .11), "corre_desenho": (corrida, .20),
    "erro": (lambda d: erro(), .11), "acerto": (lambda d: j.bip((988, 1319), .09, .16), .14), "estatico": (estatico, .13), "foto": (lambda d: foto(), .26), "fogo": (fogo, .14), "chuva": (chuva, .09),
    "vento_longo": (vento_longo, .16), "zumbido": (zumbido, .045), "sussurro": (sussurro, .14), "telefone_toca": (lambda d: telefone_toca(), .09), "rugido": (lambda d: urro(), .46), "gemido": (lambda d: urro(2.2, .8), .28),
}
VOLUME = {"amb_": .10, "explosao": .50, "trovao": .42, "gongo": .30, "ar_": .24, "passo_": .30, "vidro": .34, "porta": .40, "soco": .55, "pancada": .55, "sin": .22}
GRAVADOS = sorted(f[:-4] for f in os.listdir(PASTA + "/efeitos") if f.endswith(".ogg"))
CLIMAS = sorted(f[:-4] for f in os.listdir(PASTA + "/musica") if f.endswith(".ogg"))
GANHO = {"medo": .62, "tensao": .60, "misterio": .60, "calmo": .62, "sonho": .70}
SONS = {**j.SONS, **NOVOS, **{n: (gravado(n), next((v for k, v in VOLUME.items() if n.startswith(k)), .34)) for n in GRAVADOS}}


def tocar(nome, d):
    if nome not in SONS:
        SONS.update({k: v for k, v in _antigos().items() if k not in SONS})
    f, g = SONS[nome]
    return f(max(.1, d)), g


def musica(clima, d):
    """Trecho de d segundos: comeca sempre no inicio da faixa e emenda a volta sem buraco."""
    if clima not in CLIMAS:
        return j.musica(clima, d)
    x, n = ler(f"{PASTA}/musica/{clima}.ogg"), int(d * SR)
    k, r = int(1.2 * SR), np.zeros((n + 1, 2))
    i, rampa = 0, np.sqrt(np.linspace(0, 1, k))[:, None]
    while i < n:
        y = x.copy()
        y[-k:] *= rampa[::-1]
        if i:
            y[:k] *= rampa
        y = y[:n - i]
        r[i:i + len(y)] += y
        i += len(x) - k
    f = min(n // 3, int(.5 * SR))
    r[n - f:n] *= np.linspace(1, 0, f)[:, None]
    r[:f // 4] *= np.linspace(0, 1, f // 4)[:, None] if f >= 4 else 1
    return r[:n] * GANHO.get(clima, .66)


def lapis(d):
    """Lapis no papel: riscos curtos de vai e vem."""
    t = T(min(d, 4))
    return fil(ruido(len(t)), "bandpass", (1800, 6500)) * np.abs(np.sin(2 * np.pi * 4.6 * t + 1.2 * np.sin(2 * np.pi * 1.3 * t))) ** 1.5 * np.minimum(1, (t[-1] - t) / .05)


def espada():
    t = T(1.1)
    x = sum(np.sin(2 * np.pi * f * t) * q(t, k) for f, k in ((2210, 4), (3370, 5), (4820, 7), (6130, 9)))
    return sala(x * np.minimum(1, t / .015) + .8 * fil(ruido(len(t)), "highpass", 4500) * q(t, 18), .8, .25)


SONS.update(lapis=(lapis, .10), espada=(lambda d: espada(), .10))


def borracha(d):
    """Borracha esticando: rangido que sobe com a tensao."""
    d = min(d, 2.5)
    t = T(d)
    f = 150 + 330 * (t / d) ** 1.6 + 26 * np.sin(2 * np.pi * 7 * t)
    return fil(np.sign(np.sin(fase(f))) * (.45 + .55 * np.abs(np.sin(2 * np.pi * (9 + 10 * t / d) * t))), "bandpass", (350, 2600)) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .02)


def ganido(k=1.0):
    t = T(.34)
    f = (620 + 420 * np.sin(np.pi * t / .34)) * k
    return sala(sum(np.sin(n * fase(f)) / n ** 1.5 for n in range(1, 5)) * np.sin(np.pi * t / .34) ** .7, .5, .12)


def latido():
    t = T(.17)
    f = 330 + 330 * np.sin(np.pi * t / .17)
    return sala(np.tanh(2.2 * sum(np.sin(n * fase(f)) / n for n in range(1, 7)) + .5 * fil(ruido(len(t)), "bandpass", (600, 3000))) * np.sin(np.pi * t / .17) ** .6, .5, .12)


SONS.update(borracha=(borracha, .10), ganido=(lambda d: ganido(), .13), latido=(lambda d: latido(), .22), rosnadinho=(lambda d: urro(3.2, min(d, 1.4)), .20))


def assobio():
    """Assobio de quem disfarca: cinco notas curtas com vibrato e ar."""
    r = np.zeros(int(1.7 * SR))
    for t0, a, d in ((0, 1175, .20), (.24, 1397, .16), (.44, 1568, .30), (.82, 1318, .18), (1.04, 1175, .46)):
        t = T(d)
        s = np.sin(fase(a * (1 + .012 * np.sin(2 * np.pi * 6 * t)) - 90 * np.exp(-t * 40))) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05)
        i = int(t0 * SR)
        r[i:i + len(s)] += s
    return r


SONS.update(assobio=(lambda d: assobio(), .07))
