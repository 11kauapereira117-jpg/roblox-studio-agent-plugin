"""Acoes prontas para qualquer personagem. Cada acao poe a pose do quadro f; u vai de 0 a 1 dentro do plano.

parado, andar, correr, sentado e, para o monstro, rondar, apontar, tocar, encarar, vigiar. Gestos entram por cima: acenar, bater, medo, abracar..."""
import math
import os

from mathutils import Matrix, Vector

from .cena_aprovacao import LEO_INI, MAE_INI, I3, mistura
from .malha import smooth
from .movimento import Trajeto, rx, ry, rz

FPS = int(os.environ.get("ARKIDIA_FPS", 24))                         # quadros por segundo do roteiro; o passo e medido em quadros de 24
K24 = 24 / FPS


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


def trajeto(vel, passo, apoio, n, ini, fim, arranca=0):
    """arranca: quadros parado antes de disparar; os pes batem no lugar e ganham o chao aos poucos."""
    tj = Trajeto([(-40, 0), (arranca, 0), (arranca + 9, vel), (n + 40, vel)] if arranca else [(-40, vel), (n + 40, vel)], -40, n + 40)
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


def g_sorrateiro(t):
    """Maozinhas penduradas na frente do peito, de quem nao quer fazer barulho."""
    q = 5 * math.sin(t * 8)
    return {"L": (rx(-58 + q) @ ry(-24), rx(-78), rx(66 - q)), "R": (rx(-58 - q) @ ry(24), rx(-78), rx(66 + q))}


def g_segurar(t):
    """Duas maos levando um objeto na frente do corpo."""
    q = 1.5 * math.sin(t * 9)
    return {"L": (rz(-6) @ rx(-50 + q), rz(-24) @ rx(-30), I3), "R": (rz(6) @ rx(-50 + q), rz(24) @ rx(-30), I3)}


def g_sacola(t):
    q = 4 * math.sin(t * 8)
    return {"R": (rx(-30) @ ry(30), rx(-60), rx(14)), "L": (rx(-62 + q) @ ry(-26), rx(-74), rx(60))}


def g_psiu(t):
    """Dedo na boca."""
    return {"R": (rz(34) @ rx(-92), rz(28) @ rx(-74), rx(-6))}


def g_telefone(t):
    """Mao direita erguida ao lado do rosto, com o celular."""
    q = 2 * math.sin(t * 6)
    return {"R": (rx(-62 + q) @ ry(34), rz(6) @ rx(-88), rx(-6))}


def g_cabeca(t):
    """Maos na cabeca, desespero."""
    q = 3 * math.sin(t * 30)
    return {"L": (ry(-122 + q) @ rx(-24), ry(-62) @ rx(-20), I3), "R": (ry(122 - q) @ rx(-24), ry(62) @ rx(-20), I3)}


def g_freio(t):
    q = 6 * math.sin(t * 24) * math.exp(-t * 3)
    return {"L": (ry(-84 + q) @ rx(-20), rx(-16), rx(-30)), "R": (ry(84 - q) @ rx(-20), rx(-16), rx(-30))}


def g_fuga(t):
    """Bracos para cima, abanando."""
    q = 16 * math.sin(t * 22)
    return {"L": (ry(-150 + q) @ rx(-10), ry(-14 + q), I3), "R": (ry(150 + q) @ rx(-10), ry(14 + q), I3)}


def g_boca(t):
    """Maos em concha para chamar."""
    return {"L": (rz(-30) @ rx(-104), rz(-30) @ rx(-72), I3), "R": (rz(30) @ rx(-104), rz(30) @ rx(-72), I3)}


def g_comemorar(t):
    """Punhos para o alto, pulsando."""
    q = 12 * abs(math.sin(t * 9))
    return {"L": (ry(-138 - q) @ rx(-8), ry(-24 + q), I3), "R": (ry(138 + q) @ rx(-8), ry(24 - q), I3)}


def g_pensar(t):
    """Mao no queixo, outro braco dobrado embaixo."""
    q = 3 * math.sin(t * 5)
    return {"R": (rz(30) @ rx(-66), rz(26) @ rx(-100 + q), rx(-6)), "L": (rx(-24) @ ry(-10), rz(-40) @ rx(-76), I3)}


def g_ombros(t):
    """Sei la: bracos abertos e maos para cima."""
    q = 6 * math.sin(t * 6)
    return {"L": (rx(-16) @ ry(-30 - q), rx(-78) @ ry(-22), rx(-24)), "R": (rx(-16) @ ry(30 + q), rx(-78) @ ry(22), rx(-24))}


def g_guarda(t):
    """Punhos prontos na frente do peito."""
    q = 1.2 * math.sin(t * 3)
    return {"L": (rx(-46 + q) @ ry(-10), rz(-50) @ rx(-52), I3), "R": (rx(-60 - q) @ ry(10), rz(50) @ rx(-52), I3)}


def g_cochichar(t):
    """Mao em concha ao lado da boca."""
    q = 2 * math.sin(t * 7)
    return {"R": (rx(-74 + q) @ ry(26), rz(12) @ rx(-96), rx(-4))}


def g_empurrar(t):
    """Palmas a frente: para tras!"""
    q = 9 * max(0, math.sin(t * 7))
    return {"L": (rx(-76 - q) @ ry(-10), rx(-22 + q), rx(-44)), "R": (rx(-76 - q) @ ry(10), rx(-22 + q), rx(-44))}


def g_cobrir(t):
    """Maos tapando os ouvidos."""
    q = 2.5 * math.sin(t * 26)
    return {"L": (ry(-104 + q) @ rx(-10), ry(-128), I3), "R": (ry(104 - q) @ rx(-10), ry(128), I3)}


def g_puxar(t):
    """Chama com a mao: vem!"""
    b = .5 + .5 * math.sin(t * 9)
    return {"R": (rx(-70 + 10 * b) @ ry(12), rx(-20 - 66 * b), rx(-20 * b))}


def g_celular(t):
    """Celular na frente do peito, olhando a tela."""
    q = 1.5 * math.sin(t * 5)
    return {"R": (rx(-34 + q) @ ry(6), rz(24) @ rx(-74), rx(4))}


def g_tocar(t):
    """Celular numa mao e dedo da outra tocando a tela."""
    q = 9 * max(0, math.sin(t * 9))
    return {"R": (rx(-34) @ ry(6), rz(24) @ rx(-74), rx(4)), "L": (rx(-42 - q * .3) @ ry(-4), rz(-38) @ rx(-62 - q), rx(-6))}


def g_cruzar(t):
    """Bracos cruzados."""
    q = 1 * math.sin(t * 3)
    return {"L": (rx(-36 + q) @ ry(-4), rz(-72) @ rx(-46), I3), "R": (rx(-46 - q) @ ry(4), rz(72) @ rx(-46), I3)}


def g_bolso(t):
    """Maos no cos da calca, desleixado."""
    return {"L": (rx(10) @ ry(-13), rx(-26) @ ry(12), I3), "R": (rx(10) @ ry(13), rx(-26) @ ry(-12), I3)}


def g_cintura(t):
    return {"L": (rx(14) @ ry(-44), ry(80) @ rx(-14), I3), "R": (rx(14) @ ry(44), ry(-80) @ rx(-14), I3)}


def g_testa(t):
    """Palma na testa: nao acredito."""
    q = 2 * math.sin(t * 3)
    return {"R": (rx(-98 + q) @ ry(14), rz(24) @ rx(-94), rx(-10))}


def g_mao(t):
    """Pede a palavra: um braco erguido reto."""
    q = 3 * math.sin(t * 4)
    return {"R": (ry(164 + q) @ rx(-6), ry(8), I3)}


def g_explicar(t):
    """Fala com uma mao, palma para cima, em ritmo de conversa."""
    q = 10 * math.sin(t * 6.5) * (.6 + .4 * math.sin(t * 2.1))
    return {"R": (rx(-30 + q * .5) @ ry(12), rx(-66 + q) @ ry(8), rx(-14))}


def g_bandeja(t):
    """Bandeja apoiada na mao ao lado do ombro."""
    return {"R": (rx(-46) @ ry(20), rx(-70), rx(30))}


def g_caixa(t):
    """Duas maos por baixo de uma caixa."""
    return {"L": (rx(-34) @ ry(4), rz(-6) @ rx(-52), rx(-4)), "R": (rx(-34) @ ry(-4), rz(6) @ rx(-52), rx(-4))}


GESTOS = {k[2:]: v for k, v in globals().items() if k.startswith("g_")}


def _alem(a, b, w):
    """Mistura que aceita passar do ponto (w > 1) e recuar (w < 0): e o que da peso ao gesto."""
    q = a.to_quaternion().rotation_difference(b.to_quaternion())
    v, ang = q.to_axis_angle()
    ang = ang - 2 * math.pi if ang > math.pi else ang
    return a @ (a.inverted() @ Matrix.Rotation(ang * w, 3, v) @ a) if abs(ang) > 1e-4 else a


def impulso(s):
    """Antecipacao, chegada e assentamento de um gesto; s em segundos desde o comeco dele."""
    if s < 0:
        return 0
    if s < .12:
        return -.16 * math.sin(math.pi * s / .12)
    return smooth(.12, .27, s) * (1 + .11 * math.sin(math.pi * min(1, max(0, s - .24) / .26)))


def susto(e, t):
    """Tranco do corpo quando algo acontece: 0 a 1 em um decimo de segundo, solta em meio segundo."""
    s = t - e["susto"] if "susto" in e else -1
    return smooth(0, .10, s) * math.exp(-max(0, s - .12) * 5) if s > 0 else 0


def _gestos(br, e, u, t):
    g = e.get("gesto")
    if g and "ataque" in e:
        w, m = impulso(t - e["ataque"]), GESTOS[g](t)
        for l in m:
            br[l] = tuple(_alem(a, b, w) for a, b in zip(br[l], m[l]))
        return br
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
    s, peso = susto(e, t), e.get("peso", 0)
    br = _gestos({l: (rx(2 * resp - 16 * s) @ ry(-q * (4 + resp + 24 * s)), rx(-9 - 2 * resp - 34 * s), rx(-4)) for l, q in (("L", 1), ("R", -1))}, e, u, t)
    pes = {}
    for l in "LR":
        y, z = h.tornozelo(l, .04 if l == "L" else -.03, 0)
        pes[l] = (h.p("pe" + l).x, y, z, 0, True)
    if s or peso:                                                    # troca o peso de perna, respira pelo peito e recua no susto
        b = math.sin(t * 1.35 + k)
        h.aplicar(f, (.030 * peso * b, .055 * s, -.014 - .007 * resp - .040 * s), rz(v * .12) @ ry(2.4 * peso * b) @ rx(inc * .3 - 3 * s),
                  rz(v * .25 + treme) @ ry(-3.2 * peso * b) @ rx(inc * .7 + 1.9 * resp - 11 * s), rz(v * .63 + treme) @ rx(p - inc * .4 - 1.4 * resp + 7 * s) @ ry(2.4 * math.sin(t * .9 + k)), br, pes)
        return 0
    h.aplicar(f, (.012 * math.sin(t * 1.1 + k), 0, -.012 - .005 * resp), rz(v * .12) @ rx(inc * .3), rz(v * .25 + treme) @ rx(inc * .7 + 1.2 * resp),
              rz(v * .63 + treme) @ rx(p - inc * .4 - resp) @ ry(2 * math.sin(t * .9 + k)), br, pes)
    return 0


def andar(h, f, u, t, e, est):
    tj, q = est["tj"], (f - est["f0"]) * K24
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
    tj, q = est["tj"], (f - est["f0"]) * K24
    c, a = (max(-1, min(1, ciclo(tj, x) / .72)) for x in (q, q - 2))
    voo = abs(math.sin(math.pi * q / 7.5))
    v, g = chaves(e.get("vira", 0), u), -9 * c
    ar = 1 - smooth(e["arranca"] - 1, e["arranca"] + 7, q) if e.get("arranca") else 0          # recua o tronco antes de disparar
    br = {}
    for l, k in (("L", 1), ("R", -1)):
        b = max(-1, min(1, k * (a + c) / 2))
        br[l] = (rx(44 * b - 4) @ ry(-k * 8), rx(-84 + 12 * b), rx(-6))
    h.aplicar(f, (0, -tj(q), .02 - .055 * voo), rz(g) @ ry(2.5 * a) @ rx(4.5), rz(-g * 1.8 + v * .3) @ ry(-3 * a) @ rx(8.5 - 17 * ar), rz(g * .6 + v * .7) @ rx(-7 + 3 * abs(c)),
              _gestos(br, e, u, t), {l: tj.pe(h, l, q, .13, 48) for l in "LR"})
    return tj(q)


class PontaPes:
    """Passos exagerados na ponta dos pes: joelho alto, pausa em cada apoio, calcanhar nunca encosta."""
    def __init__(self, n, vel, passo):
        self.v, self.T = vel, passo
        self.apoios = {l: [((k * 2 + (l == "R")) * passo, (k * 2 + (l == "R") + 1.25) * passo, 0) for k in range(int(n / passo / 2) + 1)] for l in "LR"}

    def __call__(self, q):
        k = q / self.T                                                 # avanca em degraus suaves, um por passo
        return self.v * self.T * (k - .10 * math.sin(TAU * k))

    def pe(self, h, l, q):
        c = (q / self.T - (l == "R")) / 2
        k, a = math.floor(c), c % 1
        s = lambda j: self.v * self.T * (2 * j + (l == "R") + .75)
        y, z = h.tornozelo(l, s(k), -40)
        x = h.p("pe" + l).x * .62
        if a < .60:
            return x, y, z, -40, True
        w = (a - .60) / .40
        e = smooth(0, 1, w)
        y1, z1 = h.tornozelo(l, s(k + 1), -40)
        return x, y + (y1 - y) * e, z + .20 * math.sin(math.pi * w) ** .8, -40 - 14 * math.sin(math.pi * w), False


TAU = 2 * math.pi


def ponta_pes(h, f, u, t, e, est):
    tj, q = est["tj"], (f - est["f0"]) * K24
    k = q / tj.T
    b, v = math.sin(math.pi * k), chaves(e.get("vira", 0), u)
    olha = 26 * math.sin(t * 2.3 + est["fase"]) * e.get("espia", 1)
    br = _gestos({l: (rx(-20), rx(-30), I3) for l in "LR"}, e if e.get("gesto") else dict(e, gesto="sorrateiro"), u, t)
    pes = {l: tj.pe(h, l, q) for l in "LR"}
    h.aplicar(f, (.045 * b, -tj(q), .055 - .03 * abs(math.cos(math.pi * k))), rz(-6 * b) @ ry(4 * b) @ rx(5), ry(-7 * b) @ rz(5 * b + v * .3) @ rx(9), rz(olha + v * .7) @ rx(-10 + chaves(e.get("cabeca", 0), u)) @ ry(3 * b), br, pes)
    return tj(q)


def dancar(h, f, u, t, e, est):
    """estilo: animado (bom), duro (pessimo), robo, junto (passo lateral com bracos para cima)."""
    k = t * e.get("bpm", 120) / 60 + e.get("fase", 0)
    b, b2, est_ = math.sin(math.pi * k), abs(math.sin(math.pi * k)), e.get("estilo", "animado")
    px = {l: h.p("pe" + l).x * 1.25 for l in "LR"}
    v = chaves(e.get("vira", 0), u)
    if est_ == "animado":
        q = {l: max(0, s * b) for l, s in (("L", 1), ("R", -1))}
        br = {l: (ry(-s * (78 + 62 * q[l])) @ rx(-28), ry(-s * 50) @ rx(-30 - 30 * b2), rx(20 * b)) for l, s in (("L", 1), ("R", -1))}
        qd, g, tr, cb, az = (.10 * b, 0, -.085 * b2), rz(16 * b) @ ry(-9 * b), rz(-22 * b + v * .3) @ ry(12 * b) @ rx(4), ry(-14 * b) @ rz(8 * b + v * .7) @ rx(-6 * b2), {l: .15 * q[l] for l in "LR"}
    elif est_ == "duro":                                             # so os cotovelos mexem, fora do ritmo
        c = math.sin(math.pi * k * 1.31 + 1)
        br = {"L": (rx(-16 + 16 * c) @ ry(-30), rx(-92 + 26 * c), rx(-20)), "R": (rx(-16 - 16 * c) @ ry(30), rx(-92 - 26 * c), rx(-20))}
        qd, g, tr, cb, az = (.022 * c, 0, -.02 - .03 * abs(c)), rz(4 * c), rz(-4 * c + v * .3) @ rx(-3), rz(v * .7) @ rx(5 * c) @ ry(5 * c), {"L": 0, "R": 0}
    elif est_ == "robo":
        c = max(-1, min(1, 3.2 * b))
        br = {"L": (rx(-88 if c > 0 else -10) @ ry(-14), rx(-10 if c > 0 else -88), I3), "R": (rx(-10 if c > 0 else -88) @ ry(14), rx(-88 if c > 0 else -10), I3)}
        qd, g, tr, cb, az = (0, 0, -.03), rz(14 * c), rz(12 * c), rz(-30 * c + v), {"L": 0, "R": 0}
    else:                                                            # desengoncado: joelhos moles, bracos de macarrao
        c, d = math.sin(math.pi * k * .5), math.sin(math.pi * k * 1.5 + .6)
        br = {"L": (ry(-70 + 62 * d) @ rx(-40 * c), ry(-40 * d) @ rx(-50), rx(50 * d)), "R": (ry(105 + 44 * c) @ rx(-34 * d), ry(60 * c) @ rx(-30), rx(-50 * c))}
        qd, g, tr, cb, az = (.09 * d, .03 * c, -.10 - .07 * d), rz(18 * d) @ ry(8 * c), rz(-26 * d + v * .3) @ ry(14 * c) @ rx(8 * c), ry(-18 * c) @ rz(v * .7) @ rx(8 * d), {"L": .17 * max(0, c), "R": .17 * max(0, -c)}
    pes = {}
    for l in "LR":
        y, z = h.tornozelo(l, .03 if l == "L" else -.03, -18 if az[l] > .02 else 0)
        pes[l] = (px[l], y, z + az[l], -18 if az[l] > .02 else 0, az[l] <= .02)
    h.aplicar(f, qd, g, tr, cb, br, pes)
    return 0


def freio(h, f, u, t, e, est):
    """Vinha correndo e trava: derrapa com o corpo para tras."""
    w = math.exp(-t * 7)
    d = .55 * (1 - w)
    br = _gestos({l: (I3, I3, I3) for l in "LR"}, dict(gesto=e.get("gesto", "freio")), u, t)
    pes = {}
    for l, a in (("L", .20), ("R", -.12)):
        y, z = h.tornozelo(l, d + a, 22 * w)
        pes[l] = (h.p("pe" + l).x * 1.2, y, z, 22 * w, True)
    inc = chaves(e.get("inclina", 0), u)
    h.aplicar(f, (0, -d + .10 * w, -.05 - .05 * w), rx(-12 * w), rx(-14 * w - 6 + inc), rx(8 + chaves(e.get("cabeca", 0), u) + 1.5 * math.sin(t * 34)) @ rz(chaves(e.get("vira", 0), u)), br, pes)
    return d


MOVER = {"ponta_pes": lambda n, e: PontaPes(n, e.get("vel", .022), e.get("passo", 9)), "andar": lambda n, e: trajeto(e.get("vel", .0285), 13, 16.5, n, 16, 38), "correr": lambda n, e: trajeto(e.get("vel", .098), 7.5, 6, n, 8, 48, e.get("arranca", 0)),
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


MESA_Z = -.113                                                        # altura do corpo na cadeira da sala de jantar


def mesa(at, f, u, t, e, est):
    """Sentado a mesa. fazer: comer, rir, regra (dedo em riste), servir, susto, gelo, procurar."""
    v, p, k = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u), t * 1.1 + est["fase"] * .37
    fz, resp = e.get("fazer", "comer"), math.sin(t * 3 + est["fase"])
    P = {"LowerTorso": I3, "UpperTorso": rz(v * .22) @ rx(5 + resp), "Head": rz(v * .78) @ rx(p + 2 - resp)}
    ped = 9 * math.sin(t * 5 + est["fase"]) if fz in ("comer", "rir") else 0
    for l, s in (("Left", 1), ("Right", -1)):
        P[l + "UpperLeg"], P[l + "LowerLeg"], P[l + "Foot"] = rx(-90) @ rz(s * 3), rx(80 + s * ped), rx(8)
        P[l + "UpperArm"], P[l + "LowerArm"], P[l + "Hand"] = rx(-52) @ ry(-s * 10), rz(-s * 16) @ rx(-38), I3
    if fz == "comer":
        w = smooth(0, .28, k % 1) * (1 - smooth(.55, .85, k % 1))
        P["RightUpperArm"], P["RightLowerArm"] = rz(16 * w) @ rx(-52 - 22 * w) @ ry(10), rz(16 + 20 * w) @ rx(-38 - 66 * w)
        P["UpperTorso"], P["Head"] = P["UpperTorso"] @ rx(5 - 3 * w), P["Head"] @ rx(8 - 9 * w)
    elif fz == "rir":
        q = abs(math.sin(t * 11))
        P["UpperTorso"], P["Head"] = P["UpperTorso"] @ rx(-9 + 5 * q), P["Head"] @ rx(-9 + 6 * q) @ ry(5 * math.sin(t * 3))
        P["LeftUpperArm"], P["RightUpperArm"] = rx(-46 + 5 * q) @ ry(-14), rx(-46 - 5 * q) @ ry(14)
    elif fz == "regra":
        q = math.sin(t * 12) * (1 if t < 1.1 else .2)
        P["RightUpperArm"], P["RightLowerArm"], P["RightHand"] = rx(-70) @ ry(24), rx(-88 + 9 * q), rx(-6)
        P["UpperTorso"], P["Head"] = P["UpperTorso"] @ rx(7), P["Head"] @ rx(-2 + 3 * q)
    elif fz == "servir":
        q = math.sin(t * 3)
        P["RightUpperArm"], P["RightLowerArm"] = rx(-80 + 4 * q) @ ry(6), rx(-14 + 6 * q)
        P["UpperTorso"] = P["UpperTorso"] @ rx(10)
    elif fz == "largar":                                             # o garfo escapa da mao
        w = smooth(e.get("g0", .3), e.get("g0", .3) + .16, u)
        P["RightUpperArm"], P["RightLowerArm"], P["RightHand"] = rx(-60 + 10 * w) @ ry(12 + 34 * w), rx(-52 + 26 * w), rx(-30 * w)
        P["Head"], P["UpperTorso"] = P["Head"] @ rz(-26 * w) @ rx(12 * w), P["UpperTorso"] @ rz(-10 * w)
    elif fz == "gelo":                                               # todos param e olham
        P["RightUpperArm"], P["RightLowerArm"] = rz(12) @ rx(-68) @ ry(10), rz(24) @ rx(-74)
        P["UpperTorso"], P["Head"] = rz(v * .22) @ rx(5), rz(v * .78) @ rx(p)
    elif fz == "procurar":                                           # debruca para o lado e olha para baixo
        w = smooth(e.get("g0", 0), e.get("g0", 0) + .5, u)
        P["UpperTorso"] = ry(52 * w) @ rx(20 * w + 4)
        P["Head"] = ry(24 * w) @ rx(24 * w)
        P["RightUpperArm"], P["RightLowerArm"] = ry(-20 * w) @ rx(-40 + 20 * w), rx(-30 + 20 * w)
        P["LeftUpperArm"], P["LeftLowerArm"] = rx(-62) @ ry(-6), rx(-24)
    return P


ASSENTO = .510                                                        # altura da coxa de quem senta nos moveis de metropole.py (tampo a .385)


def sentar(at, f, u, t, e, est):
    """Adulto sentado. modo: mesa, jogar, largado, dirigir, moto, sol, digitar. Gestos entram por cima."""
    v, p, inc = chaves(e.get("vira", 0), u), chaves(e.get("cabeca", 0), u), chaves(e.get("inclina", 0), u)
    m, resp, tr = e.get("modo", "mesa"), math.sin(t * 2.8 + est["fase"]), e.get("treme", 0) * math.sin(t * 40)
    q = math.sin(t * 23) * math.sin(t * 7 + 1)                         # dedos e solavancos
    lean, cox, can, abre, pe = {"mesa": (6, -88, 86, 4, 2), "jogar": (12, -88, 82, 9, 6), "largado": (-13, -88, 62, 8, 14), "dirigir": (-9, -84, 44, 5, 12),
                                "moto": (27, -66, 88, 20, -14), "sol": (-47, -90, 4, 4, 20), "digitar": (8, -88, 88, 5, 0)}[m]
    br = {"mesa": ((-50, 10), (16, -40)), "jogar": ((-30 + 2 * q, 6), (34, -66 + 2 * q)), "largado": ((-24, 14), (30, -30)), "dirigir": ((-62, 4), (6, -20 + 2 * q)),
          "moto": ((-65.3, -3.6), (7.6, -20.7)), "sol": ((8, 12), (4, -24)), "digitar": ((-40, 8), (14, -52 + 5 * q))}[m]
    b = {l: (rx(br[0][0] + resp * .6) @ ry(-s * br[0][1]), rz(-s * br[1][0]) @ rx(br[1][1]), rx(14 if m == "moto" else -6)) for l, s in (("L", 1), ("R", -1))}
    if m == "largado":
        b["R"] = (ry(74) @ rx(-10), ry(8) @ rx(-24), rx(-10))           # braco no encosto do sofa
    if m == "sol" and not e.get("gesto"):
        b = {l: (ry(-s * 128) @ rx(-24), ry(-s * 96) @ rx(-10), I3) for l, s in (("L", 1), ("R", -1))}     # maos atras da cabeca
    b = _gestos(b, e, u, t)
    P = {"LowerTorso": rx(-8 if m == "sol" else 0), "UpperTorso": rz(v * .22 + tr) @ rx(lean + inc + .8 * resp + (1.2 * q if m in ("moto", "jogar") else 0)),
         "Head": rz(v * .78 + tr) @ rx(p - lean * .55 - inc * .4 - .8 * resp)}
    for l, s in (("Left", 1), ("Right", -1)):
        P[l + "UpperLeg"], P[l + "LowerLeg"], P[l + "Foot"] = rx(cox) @ rz(s * abre), rx(can + (3 * q if m == "jogar" else 0)), rx(pe)
        P[l + "UpperArm"], P[l + "LowerArm"], P[l + "Hand"] = b[l[0]]
    return P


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


CORPO = {"ponta_pes": ponta_pes, "dancar": dancar, "freio": freio, "parado": parado, "andar": andar, "correr": correr}
