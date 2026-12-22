"""Acoes prontas para qualquer personagem. Cada acao poe a pose do quadro f; u vai de 0 a 1 dentro do plano.

parado, andar, correr, sentado e, para o monstro, rondar, apontar, tocar, encarar, vigiar. Gestos entram por cima: acenar, bater, medo, abracar..."""
import math

from mathutils import Matrix, Vector

from .cena_aprovacao import LEO_INI, MAE_INI, I3, mistura
from .malha import smooth
from .movimento import Trajeto, rx, ry, rz

FPS = 24


def chaves(v, u):
    """Valor em u de um numero ou de uma lista [[u, valor], ...], com suavizacao entre as chaves."""
    if not isinstance(v, list):
        return v
    r = v[0][1]
    for (a, x), (b, y) in zip(v, v[1:]):
        if u >= b:
            r = y
        elif u > a:
            r = x + (y - x) * smooth(a, b, u) if isinstance(x, (int, float)) else x
    return r


def trajeto(vel, passo, apoio, n, ini, fim):
    tj = Trajeto([(-40, vel), (n + 40, vel)], -40, n + 40)
    t, l = -38, "R"
    while t < n + 38:
        tj.pisar(l, t, t + apoio, ini=ini, fim=fim)
        t, l = t + passo, "L" if l == "R" else "R"
    return tj


def ciclo(tj, t):
    from .cena_perseguicao import ciclo as c
    return c(tj, t)


# ---- gestos: braco (ombro, cotovelo, mao) de cada lado, em graus; t em segundos
def g_acenar(t):
    o = math.sin(t * 15)
    return {"R": (ry(138) @ rx(-14), ry(26 + 17 * o), ry(9 * o))}


def g_bater(t):
    b = max(0, math.sin(t * 17)) if (t % 1.3) < .74 else 0
    return {"R": (rx(-78) @ ry(-4), rx(-62 + 34 * b), rx(-8 + 12 * b))}


def g_medo(t):
    q = 2.5 * math.sin(t * 38)
    return {"L": (rx(-62 + q) @ ry(-22), rx(-62), rx(20)), "R": (rx(-50 - q) @ ry(26), rx(-78), rx(22))}


def g_abracar(t):
    a = 1.5 * math.sin(t * 2.2)
    return {"L": (rz(-8) @ rx(-80 + a), rz(-45) @ rx(-10), rz(-14)), "R": (rz(8) @ rx(-72 - a), rz(45) @ rx(-10), rz(14))}


def g_abertos(t):
    a = 3 * math.sin(t * 5)
    return {"L": (rx(-38) @ ry(-46 + a), rx(-22), I3), "R": (rx(-38) @ ry(46 - a), rx(-22), I3)}


def g_apontar(t):
    return {"R": (rx(-88) @ ry(6), rx(-3), I3)}


def g_dar(t):
    """Mao estendida para segurar outra mao."""
    return {"R": (rx(-46 + 1.5 * math.sin(t * 2.4)) @ ry(4), rx(-16), I3)}


def g_dar_esq(t):
    return {"L": (rx(-46 + 1.5 * math.sin(t * 2.4)) @ ry(-4), rx(-16), I3)}


def g_boca(t):
    """Maos em concha para chamar."""
    return {"L": (rz(-30) @ rx(-104), rz(-30) @ rx(-72), I3), "R": (rz(30) @ rx(-104), rz(30) @ rx(-72), I3)}


GESTOS = {k[2:]: v for k, v in globals().items() if k.startswith("g_")}


def _gestos(br, e, u, t):
    g = e.get("gesto")
    if g:
        w = smooth(e.get("g0", 0) - 1e-4, e.get("g0", 0) + .18, u) if "g0" in e else 1
        for l, m in GESTOS[g](t).items():
            br[l] = tuple(mistura(a, b, w) for a, b in zip(br[l], m))
    return br


def parado(h, f, u, t, e, est):
    v, p = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u)
    resp, k = math.sin(t * 3.1 + est["fase"]), est["fase"]
    treme = e.get("treme", 0) * math.sin(t * 40)
    inc = chaves(e.get("inclina", 0), u)
    br = _gestos({l: (rx(2 * resp) @ ry(-q * (4 + resp)), rx(-9 - 2 * resp), rx(-4)) for l, q in (("L", 1), ("R", -1))}, e, u, t)
    pes = {}
    for l in "LR":
        y, z = h.tornozelo(l, .04 if l == "L" else -.03, 0)
        pes[l] = (h.p("pe" + l).x, y, z, 0, True)
    h.aplicar(f, (.012 * math.sin(t * 1.1 + k), 0, -.012 - .005 * resp), rz(v * .12) @ rx(inc * .3), rz(v * .25 + treme) @ rx(inc * .7 + 1.2 * resp),
              rz(v * .63 + treme) @ rx(p - inc * .4 - resp) @ ry(2 * math.sin(t * .9 + k)), br, pes)
    return 0


def andar(h, f, u, t, e, est):
    tj, q = est["tj"], f - est["f0"]
    c, a = (max(-1, min(1, ciclo(tj, x) / .40)) for x in (q, q - 2))
    v, g = chaves(e.get("vira", 0), u), -7 * c
    br = {}
    for l, k in (("L", 1), ("R", -1)):
        b = k * (a + c) / 2
        br[l] = (rx(27 * b) @ ry(-k * 4), rx(-14 - 13 * max(0, -b)), rx(-5 + 5 * b))
    h.aplicar(f, (0, -tj(q), -.016 - .020 * abs(c)), rz(g) @ ry(2.6 * a) @ rx(1.5), rz(-g * 1.9 + v * .3) @ ry(-3.6 * a) @ rx(1.5),
              rz(g * .7 + v * .7) @ rx(1.6 * abs(c) - 2) @ ry(3 * math.sin(q * .11)), _gestos(br, e, u, t), {l: tj.pe(h, l, q, .055) for l in "LR"})
    return tj(q)


def correr(h, f, u, t, e, est):
    tj, q = est["tj"], f - est["f0"]
    c, a = (max(-1, min(1, ciclo(tj, x) / .72)) for x in (q, q - 2))
    voo = abs(math.sin(math.pi * q / 7.5))
    v, g = chaves(e.get("vira", 0), u), -9 * c
    br = {}
    for l, k in (("L", 1), ("R", -1)):
        b = max(-1, min(1, k * (a + c) / 2))
        br[l] = (rx(44 * b - 4) @ ry(-k * 8), rx(-84 + 12 * b), rx(-6))
    h.aplicar(f, (0, -tj(q), .02 - .055 * voo), rz(g) @ ry(2.5 * a) @ rx(4.5), rz(-g * 1.8 + v * .3) @ ry(-3 * a) @ rx(8.5), rz(g * .6 + v * .7) @ rx(-7 + 3 * abs(c)),
              _gestos(br, e, u, t), {l: tj.pe(h, l, q, .13, 48) for l in "LR"})
    return tj(q)


MOVER = {"andar": lambda n, e: trajeto(e.get("vel", .0285), 13, 16.5, n, 16, 38), "correr": lambda n, e: trajeto(e.get("vel", .098), 7.5, 6, n, 8, 48),
         "rondar": lambda n, e: trajeto(e.get("vel", .034), 20, 25, n, 6, 30)}


def sentado(at, f, u, t, e, est):
    base = dict(LEO_INI if at.p.nome == "LEO" else MAE_INI)
    v, p, inc = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u), chaves(e.get("inclina", 0), u)
    resp = math.sin(t * 3 + est["fase"])
    treme = e.get("treme", 0) * math.sin(t * 40)
    base["UpperTorso"] = rz(v * .22 + treme) @ rx(4 + inc + .8 * resp)
    base["Head"] = rz(v * .78 + treme) @ rx(p - 2 - .8 * resp)
    if at.p.nome != "LEO":
        base["Head"] = rz(e.get("ajuste", 0)) @ base["Head"]
    return base


def deitado(at, f, u, t, e, est):
    """De brucos, apoiado nos cotovelos, olhando para a frente."""
    v, p, resp = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u), math.sin(t * 3.4 + est["fase"])
    q = e.get("treme", 0) * math.sin(t * 40)
    return {"LowerTorso": rx(88), "UpperTorso": rx(3 + .8 * resp) @ rz(q), "Head": rx(-85 + p) @ rz(v + q),
            "LeftUpperArm": rx(-158) @ ry(-10), "LeftLowerArm": rx(-14), "LeftHand": rx(6), "RightUpperArm": rx(-158) @ ry(10), "RightLowerArm": rx(-14), "RightHand": rx(6),
            "LeftUpperLeg": rx(3) @ ry(-4), "LeftLowerLeg": rx(4), "LeftFoot": rx(30), "RightUpperLeg": rx(3) @ ry(4), "RightLowerLeg": rx(6), "RightFoot": rx(30)}


# ---- monstro: mesmas formas de cena_perseguicao, com alvo do braco
def bicho(h, f, u, t, e, est):
    ac, tj = e["acao"], est.get("tj")
    q = f - est["f0"]
    c = max(-1, min(1, ciclo(tj, q) / .72)) if tj else 0
    tique = math.sin(t * 21) * math.sin(t * 5.5) * e.get("tique", .5)
    v, p, inc = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u), chaves(e.get("inclina", 14), u)
    resp = math.sin(t * 2.2)
    g = -10 * c
    br = {}
    for l, k in (("L", 1), ("R", -1)):
        b = k * c
        br[l] = (rx(20 * b - 6 + 2 * resp) @ ry(-k * (8 + resp)), rx(-26 - 10 * abs(b)), rx(-12 + 8 * tique))
    if ac in ("apontar", "tocar"):
        w = smooth(e.get("g0", 0), e.get("g0", 0) + .3, u)
        l = e.get("braco", "R")
        k = 1 if l == "L" else -1
        alvo = (ry(-k * e.get("abre", 78)) @ rx(-12 + resp), rx(-6), rx(4)) if ac == "apontar" else (ry(-k * e.get("abre", 96)) @ rx(-24 + resp), rx(-20), rx(16))
        br[l] = tuple(mistura(a, b, w) for a, b in zip(br[l], alvo))
    elif ac == "encarar":
        w = chaves(e.get("ergue", 1), u)
        for l, k in (("L", 1), ("R", -1)):
            br[l] = tuple(mistura(a, b, w) for a, b in zip(br[l], (rx(-34 + 3 * resp) @ ry(-k * 42), rx(-58 + 8 * tique), rx(20))))
    baixa = chaves(e.get("baixa", 0), u)
    pes = {}
    for l in "LR":
        if tj:
            pes[l] = tj.pe(h, l, q, .08)
        else:
            y, z = h.tornozelo(l, .22 if l == "L" else -.24, 0)
            pes[l] = (h.p("pe" + l).x * 1.15, y, z, 0, True)
    h.aplicar(f, (0, -(tj(q) if tj else 0), -.07 - .03 * abs(c) - baixa), rz(g + v * .1) @ rx(inc * .3), rz(-g * 1.7 + v * .3) @ ry(3 * tique) @ rx(inc * .8),
              rz(v * .6) @ ry(8 * tique) @ rx(p - inc * .7), br, pes)
    return tj(q) if tj else 0


CORPO = {"parado": parado, "andar": andar, "correr": correr}
