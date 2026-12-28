"""Ajudantes do padrao MUNDO VIVO (ver MUNDO_VIVO.md). No ep.py: from vivo import * (pasta prod/mundo_vivo no caminho).
Regra fisica: queda em tamanho real -> contato -> crescimento ancorado no contato -> consequencia -> reacao."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "v35"))
from presets35 import *
from direcao35 import solta, desliza, junta
CH, FPS, INC = .062, 30, math.tan(math.radians(13)); AN = math.radians(13)
lerp = lambda a, b, u: a + (b - a) * u; cl = lambda u: max(0, min(1, u)); sm = lambda u: (lambda v: v * v * (3 - 2 * v))(cl(u))
hz = lambda z: max(0, (-6 - z) * INC)                                       # altura da rua "tardinha" com a ladeira
def quadros(f, a, b): return [[round(i / FPS, 4), *[round(v, 4) for v in f(i / FPS)]] for i in range(int((a - .1) * FPS), int((b + .1) * FPS) + 1)]
def cresce(t, toca, dur, vezes, k=2.2): return 1.0 if t < toca else vezes ** (1 - (1 - cl((t - toca) / dur)) ** k)      # so depois do contato; explode e assenta
def arrancos(t, toca, tamanhos=(3.4, 6.8, 10.6), passo=.49):                 # coisa PESADA cresce aos trancos: cada arranco e uma pancada no chao (som grave + impacto na camera + rachadura maior)
    e = 1.0
    for i, e1 in enumerate(tamanhos):
        k = t - toca - i * passo
        if k >= 0: e = e + (e1 - e) * (1 - (1 - cl(k / .24)) ** 3) if i == 0 else tamanhos[i - 1] + (e1 - tamanhos[i - 1]) * (1 - (1 - cl(k / .24)) ** 3); e *= 1 - .035 * math.exp(-(k - .2) * 9) * math.sin((k - .2) * 26) if k > .2 else 1
    return e
def racha(ts, x, z, e, giro=0, chao=None, incl=0):                          # rachadura37 abre no instante ts embaixo do peso
    y = (CH if chao is None else chao) + .006; f = lambda t, q: [t, x, y, z, giro, incl, 0, q]; return peca("rachadura37", [f(-9, .001), f(ts, .001), f(ts + .07, e), f(99, e)])
def treme(t, perto, forca=.05): return forca * cl(perto) * abs(math.sin(t * 8.5))      # altura somada ao que esta em volta; perto = 1 ao lado, 0 longe
def queda(t, chao, alto):                                                   # altura acima do apoio: gravidade de verdade ate o instante do contato
    k = chao - t; T = math.sqrt(2 * alto / 9.8); return 0 if k <= 0 else alto if k > T else alto - 4.9 * (T - k) ** 2
def apoia(z, raio):                                                         # centro de uma bola gigante encostada na rua: ladeira, pe da ladeira e plano. Nunca somar quique nem folga
    return CH + (hz(z) + raio / math.cos(AN) if z < -6 else max(raio, (-6 - z) * INC + raio / math.cos(AN))) - .008 * raio / .15
def rola(z0, t0, vel, raio, a, b, passo=120):                               # {quadro: (z, graus)}: gira exatamente o que anda, mesmo enquanto cresce. vel(t) e raio(t) sao funcoes
    R = {}; s = g = 0.0
    for i in range(int(a * passo), int(b * passo) + 1):
        t = i / passo; v = vel(t) if t >= t0 else 0; s += v / passo; g += v / passo / raio(t); R[i] = (z0 + s * (math.cos(AN) if z0 + s < -6 else 1), math.degrees(g))
    return lambda t: R[max(int(a * passo), min(int(b * passo), round(t * passo)))]
def B(ox, oz, oy=0, c=-60, m=-20): return ((ox, oy, oz), (c, 0, 0), (m, 0, 0))      # braco: ombro para frente (-) e para fora, cotovelo, mao
def corta(M, t): return {k: dict(v, chaves=[[round(q[0] - t, 4), *q[1:]] for q in v["chaves"]]) for k, v in M.items()}      # tempo do filme -> tempo do plano
def corta_c(K, t0): return sorted([[round(a - t0, 3), q] for a, q in K], key=lambda q: q[0])
arco = lambda a, b, u, h: [lerp(x, y, u) + (4 * h * u * (1 - u) if i == 1 else 0) for i, (x, y) in enumerate(zip(a, b))]
def trilho(P):                                                              # P = [(t, (x,y,z), altura do arco ate o proximo)]: objeto jogado de um ponto ao outro
    def f(t):
        if t <= P[0][0]: return list(P[0][1])
        for (a, p, h), (b, q, _) in zip(P, P[1:]):
            if t <= b: return arco(p, q, (t - a) / (b - a), h)
        return list(P[-1][1])
    return f
ALTOS = dict(E=B(-60, 40, c=-60, m=-30), D=B(-60, -40, c=-60, m=-30)); RIND = dict(E=B(-20, 122, c=-34, m=-30), D=B(-20, -122, c=-34, m=-30)); AP = dict(E=B(20, 30, c=-12, m=-50), D=B(20, -30, c=-12, m=-50))
PROT = dict(E=((-112, 0, -4), (-88, 0, -34), (0, 0, 0)), D=((-112, 0, 4), (-88, 0, 34), (0, 0, 0)))
FO = dict(E=((-62, 0, 10), (-30, 0, -10), (-40, 0, 0)), D=((-62, 0, -10), (-30, 0, 10), (-40, 0, 0)))      # bracos fazendo forca para baixo/frente
EMP = dict(E=((-92, 0, 6), (-12, 0, 0), (-40, 0, 0)), D=((-86, 0, -8), (-16, 0, 0), (-40, 0, 0))); CABE = dict(E=B(-118, 34, c=-108, m=0), D=B(-118, -34, c=-108, m=0))
CINT = dict(E=((14, 0, 38), (-74, 0, -69), (17, 0, -29)), D=((12, 0, -36), (-71, 0, 62), (17, 0, 29))); APON = lambda a=-92: dict(E=B(a, 6, c=-8, m=0), D=((12, 0, -36), (-71, 0, 62), (17, 0, 29)))
PASSOS = lambda z=0, a=.16: dict(pE=(a, 0, .10 + z, 0, 12), pD=(-a, 0, -.12 + z, 0, -14))
def agacha(ts, dur=99, treme=1, y=.40, br=FO):                                # agacha, puxa, treme de forca
    P = [ps(ts - .5, torso=(16, 0, 0), cab=(6, 0, 0), q=(0, .54, 0), **br, **PASSOS()), ps(ts, torso=(34, 0, 0), cab=(-6, 0, 0), q=(0, y, -.05), **br, **PASSOS())]
    for i in range(int(min(dur, 2) / .16)): s = (-1) ** i * treme; P.append(ps(ts + .16 * (i + 1), torso=(32 - 3 * s, 0, 3 * s), cab=(-10, 0, 5 * s), q=(.01 * s, y + .015 * s, -.07), **br, **PASSOS()))
    return P
def cai_sentado(t0, z=-.45): return [ps(t0, torso=(20, 0, 0), q=(0, .46, 0), **FO), ps(t0 + .14, torso=(-18, 0, 0), cab=(12, 0, 0), q=(0, .60, z * .4), gira=(-10, 0, 0), **RIND, pE=(.15, .16, .10, -20, 10), pD=(-.15, .10, .04, -14, -12)), ps(t0 + .40, torso=(10, 0, 0), cab=(16, 0, 0), q=(0, .10, z), gira=(-14, 0, 0), E=B(20, 34, c=-10, m=-50), D=B(20, -34, c=-10, m=-50), pE=(.18, .05, z + .58, -16, 10), pD=(-.18, .02, z + .56, -10, -12)), ps(t0 + .62, torso=(-4, 0, 0), cab=(-10, 0, 4), q=(0, .115, z), gira=(-12, 0, 0), **AP, pE=(.18, 0, z + .58, -8, 10), pD=(-.18, 0, z + .56, -8, -12)), ps(t0 + 1.3, torso=(4, 0, 0), cab=(-6, 0, -4), q=(0, .10, z), gira=(-12, 0, 0), **AP, pE=(.18, 0, z + .58, -8, 10), pD=(-.18, 0, z + .56, -8, -12))]
def espanto(t0, s=1): return [ps(t0 - .3, cab=(4, 0, 0), **AP), ps(t0, torso=(8, 0, 0), cab=(10, 0, 0), q=(0, .58, 0), **AP), ps(t0 + .18, torso=(-10, 0, 4 * s), cab=(-10, 0, 0), q=(0, .63, 0), **ALTOS), ps(t0 + .45, torso=(-2, 0, -3 * s), cab=(-4, 0, 5 * s), **CABE), ps(t0 + 1.1, torso=(4, 0, 4 * s), cab=(-4, 0, -6 * s), **CABE)]
def bravo(t0, a=-92): return [ps(t0 - .3, torso=(-4, 0, 0), cab=(-4, 0, 0), **CINT), ps(t0, torso=(-10, 0, 0), cab=(-8, 0, 0), E=B(-130, 20, c=-70, m=0), D=CINT["D"]), ps(t0 + .16, torso=(16, 0, 0), cab=(4, 0, 0), q=(0, .59, .05), **APON(a)), ps(t0 + .42, torso=(8, 0, 3), cab=(-2, 0, 5), **APON(a + 12)), ps(t0 + .62, torso=(16, 0, 0), cab=(5, 0, -4), q=(0, .59, .05), **APON(a - 4)), ps(t0 + 1.2, torso=(8, 0, -3), cab=(0, 0, 4), **APON(a + 6))]
def ombros(t0): return [ps(t0 - .3, **AP), ps(t0, torso=(4, 0, 0), cab=(4, 0, 0), **AP), ps(t0 + .20, torso=(-6, 0, 4), cab=(2, 0, 12), q=(0, .625, 0), E=B(-34, 46, c=-86, m=-50), D=B(-34, -46, c=-86, m=-50)), ps(t0 + .62, torso=(-4, 0, -4), cab=(0, 0, -12), q=(0, .60, 0), E=B(-38, 56, c=-80, m=-50), D=B(-38, -56, c=-80, m=-50)), ps(t0 + 1.1, torso=(6, 0, 3), cab=(-4, 0, 8), E=B(-30, 40, c=-60, m=-30), D=B(-30, -40, c=-60, m=-30))]
CK = "cozinha35"; CR = (.10, 1.3, .3)
def recua(t0, z=-.30, s=1, sobe=.55):                                       # susto de corpo inteiro: encolhe, salta para tras, assenta com o braco na frente
    return [ps(t0 - .3), ps(t0, torso=(10, 0, 0), cab=(12, 0, 0), q=(0, .59, .02)), ps(t0 + .22, torso=(-12, 0, 5 * s), cab=(-4, 0, -4 * s), q=(0, sobe + .09, z * .5), gira=(-7, 0, 4 * s), E=B(-44, 46, c=-40, m=-20), D=B(-44, -46, c=-40, m=-20), pE=(.17, .12, z * .5 + .10, 12, 10), pD=(-.17, .07, z * .5, 0, -12)), ps(t0 + .52, torso=(6, 0, -5 * s), cab=(4, 0, 4 * s), q=(0, .55, z), gira=(-3, 0, 0), **PROT, pE=(.18, 0, z + .16, 0, 12), pD=(-.18, 0, z - .14, 0, -14)), ps(t0 + .95, torso=(-6, 0, 3 * s), cab=(-10, 0, 0), q=(0, .585, z), gira=(-3, 0, 0), **ALTOS, pE=(.18, 0, z + .16, 0, 12), pD=(-.18, 0, z - .14, 0, -14)), ps(t0 + 1.6, torso=(-2, 0, 0), cab=(-12, 0, 0), q=(0, .60, z), gira=(-3, 0, 0), **ALTOS, pE=(.18, 0, z + .16, 0, 12), pD=(-.18, 0, z - .14, 0, -14))]
def COR(*a): (t0, x0, z0), (t1, x1, z1) = a[0], a[1]; q = .5 / (t1 - t0); return [[-.5, x0 - (x1 - x0) * q, z0 - (z1 - z0) * q]] + [list(v) for v in a]      # entra no plano ja correndo
def ve_fora(gente, onde):                                                 # quem olha para alguem que nao esta no plano olha para o ponto onde a pessoa ficou (senao o plano inteiro falha)
    for q in gente.values():
        for o in q.get("olha", []):
            if isinstance(o[1], str) and "." in o[1] and o[1].split(".")[0] not in gente: o[1] = onde[o[1].split(".")[0]]
    return gente
if __name__ == "__main__":                                                  # prova rapida, sem desenhar
    assert abs(queda(1.0, 1.0, .9)) < 1e-9 and queda(.2, 1.0, .9) == .9 and queda(.9, 1.0, .9) < .5
    assert cresce(.9, 1, 1, 10) == 1 and abs(cresce(2.1, 1, 1, 10) - 10) < 1e-6
    for i in range(400):
        z = -14 + i * .05; r = 1.5; y = apoia(z, r); d = min(y - CH if z > -6 - r else 9, (y - CH - (-6 - z) * INC) * math.cos(AN)); assert -.12 < d - r < .01, (z, d - r)      # encosta em todo ponto da rua
    assert arrancos(.9, 1) == 1 and abs(arrancos(4, 1) - 10.6) < .01 and max(abs(arrancos(1 + (i + 1) / 60, 1) - arrancos(1 + i / 60, 1)) for i in range(120)) < 1.2
    f = rola(-14, 0, lambda t: 3, lambda t: 1.5, 0, 3); assert abs(math.radians(f(3)[1]) * 1.5 - 9) < .1
    for K in (recua(.3), espanto(.3), bravo(.3), ombros(.3), agacha(.6), cai_sentado(.3)): T = [q[0] for q in K]; assert all(b - a > .02 for a, b in zip(T, T[1:])), T
    print("MUNDO VIVO OK")
