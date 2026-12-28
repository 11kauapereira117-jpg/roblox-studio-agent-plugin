"""exemplo38.py SAIDA.json shorts|youtube : exemplo aprovado (nota 8,5) de agua, coisa que boia, gente em cima, queda, materiais molhados e os dois formatos com cameras proprias. Copiar a FORMA, nunca a historia."""
import json, math, os, random, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/../prod/mundo_vivo"]; H = "youtube" in sys.argv[2:]
from vivo import *
from camera35 import *
from cinema35 import *
from testes35 import K0
from boia38 import *
from vida import vida
NV, DUR = .44, 8.8; BATE, CAI, ORA = 2.92, 4.66, 6.42; CXC = (-1.95, .10); GO = [[BATE, *CXC, .95], [CAI, 1.95, .12, .30]]; E = []; R = random.Random(5)
# a balsa anda para a esquerda empurrada; o tranco da onda empurra de volta; no fim desliza
def anda(t): return .52 - .26 * cl(t / 2.7) * 1.0 + .30 * sm((t - 3.25) / 1.1) - .95 * sm((t - 4.1) / 2.4)
FX = anda; FZ = lambda t: .05 - .55 * sm((t - 5.0) / 3.4); JF = balsa(FX, FZ, (.80, .62), GO, DUR, NV, rap=5.6, mola=.11, ganho=1.7); TOPO = .150
M = {}
def em_J(nome, p, gi=0, e=1): return peca(nome, quadros(lambda t: [*preso(JF, p, gi)(t), e], -.1, DUR), True)
M["JAN"] = em_J("jangada38", (0, 0, 0)); M["PANO"] = em_J("pano38", (-.46, 1.84, -.60)); M["BALDE"] = em_J("balde38", (.40, TOPO, -.55), 20); M["LAMP"] = em_J("lampiao38", (-.42, TOPO, .58), 0)
# o caixote cai de verdade, bate, estoura e as laranjas boiam
def cx(t):
    k = BATE - t; T0 = 1.02; y = NV + .30 + 4.9 * min(max(k, 0), T0) ** 2 + (2.6 * (k - T0) if k > T0 else 0) - (1.5 * (t - BATE) if t > BATE else 0); return [CXC[0], y, CXC[1], 24 + 30 * k, 14 * k, 9 - 10 * k, 1 if t < BATE + .06 else .001]
M["CAIXA"] = peca("caixote38", quadros(cx, -.1, DUR), True)
CACOS = []
for i in range(9):
    vy, gi = 3.3 + R.random() * 1.6, (R.uniform(-200, 200), R.uniform(-420, 420), R.uniform(-420, 420))
    for n in range(40):                                                     # dois pedacos boiando nunca ocupam o mesmo lugar: muda a direcao ate sobrar .7 m entre eles
        an = i * .74 + .3 + (n + 1) // 2 * .17 * (-1) ** n; p = [CXC[0] + .3 * math.cos(an), NV + .32, CXC[1] + .3 * math.sin(an)]; K, _ = boia(p, [1.5 * math.cos(an) + .3, vy, 1.2 * math.sin(an) + .5], BATE + .05, GO, NV - .01, .035, DUR + .2, gi, .9, True, balsa_=JF)
        if all(math.hypot(a[1] - b[1], a[3] - b[3]) > .7 for L in CACOS for a, b in zip(K, L) if a[0] > BATE + .7): break
    else: continue                                                          # sem lugar livre: este pedaco nao entra
    CACOS.append(K); M["K%d" % i] = peca("caco38_%d" % (i % 5), [[-9, *p, 0, 0, 0, .001], [BATE + .049, *p, 0, 0, 0, .001]] + K, True)
RL = []
for i in range(16):
    an = i * .3927 + .1; f_ = .6 + 1.3 * R.random(); p = [CXC[0] + .22 * math.cos(an), NV + .25, CXC[1] + .22 * math.sin(an)]; K, tq = boia(p, [1.35 * f_ * math.cos(an) + .55, 3.6 + 2.6 * R.random(), 1.35 * f_ * math.sin(an) + .35], BATE + .06, GO, NV, .078, DUR + .2, (300, R.uniform(-500, 500), 200), .75, balsa_=JF); M["R%d" % i] = peca("laranja38", [[-9, *p, 0, 0, 0, .001], [BATE + .059, *p, 0, 0, 0, .001]] + K, True)
    if tq and i % 2 == 0 and abs(min(K, key=lambda q: abs(q[0] - tq))[1] - JF(tq)[0]) > 1.35: RL.append([round(tq, 3), round(min(K, key=lambda q: abs(q[0] - tq))[1], 2), round(min(K, key=lambda q: abs(q[0] - tq))[3], 2), .16])
for n, (x, z, gi, q) in enumerate(((-3.35, -1.9, 62, "jardineira38"), (3.2, -2.3, -58, "jardineira38"), (3.35, .9, -84, "jardineira38"))): M["V%d" % n] = fixo(q, [x, .15, z], gi)
AGUA = lambda **x: dict(nome="agua38", nivel=NV, golpes=GO, molha=dict(JAN=[[0, .0], [BATE + .45, .0], [BATE + .75, .85], [DUR, .7]]), boias=[["JAN", 1.06, .84, .9]], respingos=[[BATE, *CXC, 1.0], [CAI, 1.95, .12, .62]] + RL, **{**dict(n=430, z=0.0), **x})
FORA = {}
def pl(t, c, gente, rosto, fx=None, **x):
    s = math.copysign(1, math.cos(math.radians(c["az"]))); L = dict(luzes35=[dict(em=[rosto[0] - .9, rosto[1] + .5, rosto[2] + 2.0 * s], cor="FFE6C4", forca=2.1, alcance=5.5, sombra=False)], calma35=1.0)
    E.append(lente(dict(t=round(t, 3), mundo="tardinha", camera=c, gente=ve_fora(gente, FORA), move=corta(M, t), nivel="A", fx=[fx or AGUA()], **L, **x)))
def cam2(v, h): return dirige(*(h if H else v)[0], **(h if H else v)[1])
sec = lambda q, em, gi, corpo, sente, olha, **x: g(q, em, gi, corpo=corpo, faz=[[0, "solto"]], sente=sente, olha=olha, **x)
FORA.update(T=[.6, 1.6, .1], D=[1.9, 1.3, .4])
# ---------- poses
CAP = [ps(-.2, torso=(-7, 6, 2), cab=(-6, 6, 0), q=(-.02, .615, 0), D=B(-104, -16, c=-6, m=0), E=CINT["E"], pE=(.17, 0, .14, 0, 12), pD=(-.17, 0, -.10, 0, -16)), ps(.55, torso=(-4, 4, -2), cab=(-8, 4, 3), q=(.02, .605, .02), D=B(-98, -12, c=-10, m=0), E=CINT["E"], pE=(.17, 0, .14, 0, 12), pD=(-.17, 0, -.10, 0, -16)), ps(1.15, torso=(-9, 8, 2), cab=(-4, 8, -3), q=(-.02, .618, 0), D=B(-108, -18, c=-4, m=0), E=CINT["E"], pE=(.17, 0, .14, 0, 12), pD=(-.17, 0, -.10, 0, -16)), ps(2.0, torso=(-7, 6, 0), cab=(-6, 6, 0), D=B(-102, -16, c=-8, m=0), E=CINT["E"], pE=(.17, 0, .14, 0, 12), pD=(-.17, 0, -.10, 0, -16))]
BT = (.10, .10); GT = -78                                                     # de frente para onde a balsa vai; a camera fica de lado
def T_(K, t0, ate, em=None): em = em or (JF(t0)[0] + BT[0], JF(t0)[2] + BT[1]); return [round(v, 3) for v in em], em_cima(vida(K, ate), JF, em, GT, TOPO - .062, BT, t0, ate)
def teo(K, t0, ate, sente, olha, **x): em, k = T_(K, t0, ate); return sec("TEOHN35", em, GT, k, sente, olha, sem_vida=1, **x)
def EMPU(ate):                                                               # inclina o corpo inteiro, perna de tras esticada, passo curto e pesado
    P = []
    for i in range(int(ate / .32) + 3): s = (-1) ** i; P.append(ps(-.3 + .32 * i, torso=(34 + 5 * s, 3 * s, 3 * s), cab=(-26 - 3 * s, 0, 4 * s), q=(.02 * s, .53 - .02 * s, .02 * s), gira=(12, 0, 0), **EMP, pE=(.17, .05 * max(0, s), -.14 - .018 * s, 10 * max(0, -s), 10), pD=(-.17, .05 * max(0, -s), -.30 + .018 * s, 10 * max(0, s), -12)))
    return P
MAOS = lambda t0, ate: [[-.2, ate + .1, "E", dict(move="JAN", de=[1.06, .10, -.12])], [-.2, ate + .1, "D", dict(move="JAN", de=[1.06, .10, .34])]]
xD = lambda t: JF(t)[0] + 1.78
def dudu(t0, ate, sente, olha): return sec("DUDUN35", [[round(q, 2), round(xD(t0 + q), 3), .16] for q in [i * .2 for i in range(-1, int(ate / .2) + 3)]], -90, EMPU(ate), sente, olha, toca=MAOS(t0, ate))
CX_ = dict(move="CAIXA", de=[0, 0, 0])
# 0  capitao: rente a agua
t, a = 0, 1.92
c = cam2((([(0), 0, 0],), {}), ((0,), {})) if 0 else cam2((((.94, 1.36, .10), 4.35), dict(az=-38, el=1.5, lente=24, movs=[mov(1.05, 1.5, "a balsa passa pela lente e o capitao cresce", alvo=(.88, 1.40, .10), vista=4.0, az=-30)], foco=["T.cabeca"], faixa=1.5)),
         (((.95, 1.46, .10), 3.25), dict(az=-30, el=2, lente=24, movs=[mov(1.05, 1.5, "a balsa passa pela lente e o capitao cresce", alvo=(.78, 1.52, .10), vista=2.8, az=-22)], foco=["T.cabeca"], faixa=1.5)))
pl(t, c, dict(T=teo(CAP, t, a, [[0, "orgulhoso"], [.62, "riso", .1], [1.10, "sarcasmo", .1]], [[0, [-6, 2.0, 1.5]], [.62, "D.cabeca", .12], [1.12, "lente", .1]], maos=[[0, "relax", "aponta"]]), D=dudu(t, a, [[0, "forca"], [.70, "indignado", .1], [1.35, "forca", .1]], [[0, [-1, .8, .2]], [.66, "T.cabeca", .12], [1.35, [-1, .8, .2], .12]])), (.6, 1.7, .1))
# 1  a sombra passa; olha para cima
t, a = 1.92, .72
OLHA = [ps(-.2, torso=(-7, 6, 0), cab=(-6, 6, 0), D=B(-102, -16, c=-8, m=0), E=CINT["E"]), ps(.10, torso=(-5, 4, 0), cab=(-2, 2, 0), D=B(-90, -16, c=-20, m=0), E=CINT["E"]), ps(.30, torso=(-10, 0, 3), cab=(-26, 0, 6), q=(0, .60, -.02), D=B(-60, -22, c=-44, m=-10), E=B(-16, 24, c=-40)), ps(.55, torso=(-14, 0, 2), cab=(-30, 0, 2), q=(0, .575, -.06), E=B(-34, 40, c=-84, m=-30), D=B(-64, -34, c=-70, m=-30)), ps(1.0, torso=(-14, 0, 2), cab=(-30, 0, 0), q=(0, .57, -.06), E=B(-38, 40, c=-86, m=-30), D=B(-68, -34, c=-72, m=-30))]
x0 = JF(2.3)[0] + BT[0]
c = cam2((((x0 - .04, 1.70, .12), 1.40), dict(az=-44, el=-6, lente=50, movs=[mov(.42, .4, "ele entende o que vem caindo", alvo=(x0 - .02, 1.78, .12), vista=1.16, el=-9)], foco=["T.cabeca"], faixa=.6)),
         (((x0 + .26, 1.70, .12), 1.5), dict(az=-44, el=-6, lente=50, movs=[mov(.42, .4, "ele entende o que vem caindo", alvo=(x0 + .22, 1.78, .12), vista=1.28, el=-9)], foco=["T.cabeca"], faixa=.6)))
pl(t, c, dict(T=teo(OLHA, t, a, [[0, "sarcasmo"], [.22, "surpreso", .06], [.50, "medo", .08]], [[0, [-6, 2.0, 1.5]], [.16, CX_, .1]]), D=dudu(t, a, [[0, "forca"], [.40, "surpreso", .06]], [[0, [-1, .8, .2]], [.36, CX_, .1]])), (x0, 1.75, .1), sombra_=0)
# 2  de lado e aberto: bate, coroa de agua, a onda chega e levanta a proa
t, a = 2.64, 1.12
ENC = [ps(-.2, torso=(-14, 0, 2), cab=(-28, 0, 0), q=(0, .57, -.06), **ALTOS), ps(.18, torso=(8, 0, 0), cab=(6, 0, 0), q=(0, .53, 0), **PROT), ps(.44, torso=(16, 0, 0), cab=(14, 0, 0), q=(0, .48, 0), **PROT), ps(.66, torso=(10, 0, 5), cab=(-4, 0, -4), q=(.02, .52, .02), E=B(-40, 70, c=-30, m=-30), D=B(-40, -70, c=-30, m=-30), pE=(.20, 0, .20, 0, 14), pD=(-.20, 0, -.18, 0, -18)), ps(.90, torso=(22, 0, -5), cab=(-8, 0, 4), q=(-.03, .50, .05), E=B(-64, 84, c=-20, m=-40), D=B(-28, -96, c=-20, m=-40), pE=(.20, 0, .22, 0, 14), pD=(-.20, 0, -.20, 0, -18)), ps(1.4, torso=(24, 0, 5), cab=(-10, 0, -4), q=(.03, .49, .05), E=B(-30, 100, c=-20, m=-40), D=B(-70, -80, c=-20, m=-40), pE=(.20, 0, .22, 0, 14), pD=(-.20, 0, -.20, 0, -18))]
c = cam2((((-.62, 1.60, .10), 6.3), dict(az=8, el=5, lente=24, movs=[mov(.55, .5, "a onda anda ate a balsa", alvo=(-.12, 1.45, .10), vista=5.3)], foco=[[-.6, 1.1, .1]], faixa=3.2, impacto=[[BATE - t, .9, .95]])),
         (((-.20, 1.30, .10), 3.3), dict(az=6, el=5, lente=24, movs=[mov(.55, .5, "a onda anda ate a balsa", alvo=(.10, 1.28, .10), vista=3.05)], foco=[[-.6, 1.1, .1]], faixa=3.2, impacto=[[BATE - t, .9, .95]])))
DS = [ps(-.2, torso=(30, 0, 0), cab=(-22, 0, 0), q=(0, .53, 0), gira=(10, 0, 0), **EMP), ps(.24, torso=(26, 0, 0), cab=(-20, 0, 0), q=(0, .53, 0), gira=(8, 0, 0), **EMP), ps(.46, torso=(-10, 0, 5), cab=(-6, 0, -5), q=(0, .60, -.10), gira=(-6, 0, 0), **ALTOS), ps(.78, torso=(6, 0, 0), cab=(12, 0, 0), q=(0, .55, -.14), **PROT), ps(1.4, torso=(10, 0, -3), cab=(12, 0, 4), q=(0, .54, -.14), **PROT)]
pl(t, c, dict(T=teo(ENC, t, a, [[0, "medo"], [.34, "forca", .06], [.62, "grito", .08]], [[0, CX_], [.5, [-3, 1.0, .3], .1]]), D=sec("DUDUN35", [round(xD(t), 3), .16], -90, DS, [[0, "medo"], [.3, "susto", .06]], [[0, CX_]], toca=MAOS(t, .22))), (.5, 1.6, .1))
# 3  em cima da onda: a proa sobe, ele danca com os bracos, perde, voa de costas e senta na agua
t, a = 3.76, 1.82; em, _ = T_(CAP, t, .1); f0 = CAI - t
EQ = [ps(-.2, torso=(24, 0, 5), cab=(-10, 0, -4), q=(.03, .49, .05), E=B(-30, 100, c=-20, m=-40), D=B(-70, -80, c=-20, m=-40), pE=(.20, 0, .22, 0, 14), pD=(-.20, 0, -.20, 0, -18)), ps(.16, torso=(-6, 0, -12), cab=(-4, 0, 10), q=(-.05, .50, .02), E=B(-104, 60, c=-16, m=-40), D=B(-10, -116, c=-16, m=-40), pE=(.20, 0, .22, 0, 14), pD=(-.20, 0, -.20, 0, -18)), ps(.36, torso=(-16, 0, 12), cab=(6, 0, -12), q=(.05, .56, -.06), E=B(20, 112, c=-16, m=-40), D=B(-112, -56, c=-16, m=-40), pE=(.20, .16, .26, -20, 14), pD=(-.20, .05, -.34, 12, -18)), ps(.54, torso=(-24, 0, -4), cab=(16, 0, 6), q=(0, .57, -.18), E=B(-120, 60, c=-14, m=-40), D=B(-120, -60, c=-14, m=-40), pE=(.20, .26, .30, -34, 14), pD=(-.20, .02, -.24, 14, -18)), ps(1.9, torso=(-24, 0, -4), cab=(16, 0, 6), q=(0, .57, -.18), E=B(-120, 60, c=-14, m=-40), D=B(-120, -60, c=-14, m=-40), pE=(.20, .26, .30, -34, 14), pD=(-.20, .02, -.24, 14, -18))]
ts = .54; K = [q for q in em_cima(vida(EQ, a), JF, em, GT, TOPO - .062, BT, t, a) if q[0] <= ts]; b = K[-1][1]; Zf = -(1.95 - em[0]) / math.sin(math.radians(78)) * 1.0; SEN = lambda tt, y, **q: ps(tt, q=(0, y, Zf), pE=(.18, .02 + max(0, y - .1) * .8, Zf + .58, -14, 10), pD=(-.18, max(0, y - .1) * .8, Zf + .55, -12, -12), **q)
v0 = 1.3; T_v = f0 - ts                                                     # voo: parabola do quadril ate a agua
alvo = SEN(f0 + .02, .34, gira=(-20, 0, 0), torso=(-2, 0, 0), cab=(14, 0, 0), E=B(-122, 50, c=-14, m=-40), D=B(-122, -50, c=-14, m=-40))[1]
n = max(3, int(T_v * 30))
for i in range(1, n + 1):
    u = i / n; d = {k_: [lerp(x, y, u) for x, y in zip(b[k_], alvo[k_])] for k_ in b}; arc = 4 * .16 * u * (1 - u)
    for k_ in ("quadril", "peE", "peD"): d[k_][1] += arc + (.10 * math.sin(math.pi * u) if k_ != "quadril" else 0)
    K.append([round(ts + T_v * u, 4), d])
AG = lambda x=0: dict(E=B(-34 - x, 74, c=-26, m=-30), D=B(-30 - x, -74, c=-26, m=-30))
dep = vida([SEN(f0 - .3, .34, gira=(-20, 0, 0), torso=(-2, 0, 0), cab=(14, 0, 0), E=B(-122, 50, c=-14, m=-40), D=B(-122, -50, c=-14, m=-40)), SEN(f0 + .01, .34, gira=(-20, 0, 0), torso=(-2, 0, 0), cab=(14, 0, 0), E=B(-122, 50, c=-14, m=-40), D=B(-122, -50, c=-14, m=-40)), SEN(f0 + .16, .07, gira=(-14, 0, 0), torso=(20, 0, 0), cab=(18, 0, 0), **AG(30)), SEN(f0 + .40, .15, gira=(-12, 0, 0), torso=(-4, 0, 0), cab=(-12, 0, 0), **AG()), SEN(f0 + .80, .11, gira=(-12, 0, 0), torso=(6, 0, 3), cab=(6, 0, -4), **AG(10)), SEN(3, .12, gira=(-12, 0, 0), torso=(4, 0, 0), cab=(4, 0, 0), **AG())], a)
K += [q for q in dep if q[0] > f0 + .02]
FD = [ps(-.2, torso=(10, 0, -3), cab=(12, 0, 4), q=(0, .54, -.14), **PROT), ps(.35, torso=(-4, 0, 0), cab=(-6, 0, 0), q=(0, .60, -.10), **ALTOS), ps(f0, torso=(-12, 0, 6), cab=(0, 14, -6), q=(.04, .60, -.16), **ALTOS), ps(f0 + .16, torso=(18, -14, 8), cab=(16, -10, 0), q=(.06, .52, -.16), **PROT), ps(f0 + .55, torso=(4, 0, 0), cab=(4, 0, 0), q=(0, .59, -.14), **PROT), ps(2.2, torso=(4, 0, 0), cab=(2, 0, 0), q=(0, .60, -.14), **AP)]
c = cam2((((em[0] + .20, 1.34, .12), 3.9), dict(az=-26, el=3, lente=24, movs=[mov(f0, .36, "ele cai de costas na agua", alvo=(1.42, 1.10, .16), vista=3.7, az=-16)], foco=["T.cabeca"], faixa=2.2, impacto=[[f0, .55, .9]])),
         (((em[0] + .30, 1.24, .12), 2.9), dict(az=-26, el=3, lente=24, movs=[mov(f0, .36, "ele cai de costas na agua", alvo=(1.70, 1.02, .16), vista=2.6, az=-14)], foco=["T.cabeca"], faixa=2.2, impacto=[[f0, .55, .9]])))
pl(t, c, dict(T=sec("TEOHN35", em, GT, K, [[0, "grito"], [.34, "medo", .06], [f0, "susto", .04], [f0 + .5, "indignado", .1]], [[0, [-3, 1.1, .3]], [f0 + .3, "lente", .12]], sem_vida=1), D=sec("DUDUN35", [2.30, -.95], -52, FD, [[0, "medo"], [f0, "surpreso", .05], [f0 + .5, "gargalhada", .1]], [[0, "T.cabeca"]])), (1.0, 1.4, .1))
# 4  close molhado: silencio, a laranja cai no bone, o Dudu ri atras
t, a = 5.58, 1.62; TS = [1.95, .12]; GS = -28; o0 = ORA - t
SN = lambda tt, y=.12, **q: ps(tt, q=(0, y, 0), gira=(-10, 0, 0), pE=(.19, 0, .58, -10, 12), pD=(-.19, 0, .55, -8, -14), **q)
DE = dict(E=B(-16, 44, c=-52, m=-30), D=B(-16, -44, c=-52, m=-30))
KS = [SN(-.2, torso=(8, 0, 0), cab=(10, 0, 0), **DE), SN(.22, .135, torso=(-5, 0, 0), cab=(-6, 0, 2), E=B(-20, 52, c=-58, m=-30), D=B(-20, -52, c=-58, m=-30)), SN(.56, .105, torso=(10, 0, 0), cab=(9, 0, 0), **DE), SN(.70, torso=(4, 0, 0), cab=(-3, 5, 3), **DE), SN(o0 - .02, torso=(2, 0, 0), cab=(-3, 4, 3), **DE), SN(o0 + .07, .10, torso=(8, 0, 0), cab=(13, 0, -5), **DE), SN(o0 + .24, .12, torso=(0, 0, 0), cab=(-6, 0, 4), E=B(-26, 50, c=-56, m=-30), D=B(-26, -50, c=-56, m=-30)), SN(o0 + .50, torso=(5, -8, 2), cab=(2, -16, 3), **DE), SN(2.2, torso=(5, -8, 2), cab=(3, -18, 3), **DE)]
GD = []
for i in range(9): s = (-1) ** i; GD.append(ps(-.2 + .25 * i, torso=(22 + 9 * s, 0, 4 * s), cab=(-14 + 8 * s, 0, 5 * s), q=(0, .56 + .02 * s, 0), E=CINT['E'], D=CINT['D']))
bone = [1.95 - .06, 1.09, .16]
LQ = [[-9, bone[0], 4, bone[2], 0, 0, 0, .001], [t, bone[0], 4, bone[2], 0, 0, 0, .001]] + [[round(ORA - .5 + i / 30, 3), bone[0] + .05 * (1 - i / 15), bone[1] + 1.225 * (1 - (i / 15) ** 2), bone[2], 0, 30 * i, 0, 1] for i in range(16)]
KQ, tq = boia(bone, [-.62, 2.1, .75], ORA + .034, GO, NV, .078, DUR + .2, (0, 420, 200), .75, balsa_=JF); M["LQ"] = peca("laranja38", LQ + KQ, True)
c = cam2((((1.87, .98, .10), 1.55), dict(az=-24, el=3, lente=50, movs=[mov(o0 + .5, .45, "a risada do amigo aparece", alvo=(1.97, 1.02, .0), vista=1.95, az=-20)], foco=["T.cabeca"], faixa=1.2)),
         (((2.15, .98, .10), 1.32), dict(az=-24, el=3, lente=50, movs=[mov(o0 + .5, .45, "a risada do amigo aparece", alvo=(2.27, .98, .0), vista=1.62, az=-20)], foco=["T.cabeca"], faixa=1.2)))
AG4 = AGUA(pinga=[["T", "cabeca", [0, .02, .10], 7], ["T", "maoE", [0, -.04, 0], 3], ["T", "maoD", [0, -.04, 0], 3]]); AG4["respingos"] = AG4["respingos"] + [[round(tq, 3), *[round(v, 2) for v in min(KQ, key=lambda q: abs(q[0] - tq))[1:4:2]], .18]]
pl(t, c, dict(T=sec("TEOHN35", TS, GS, KS, [[0, "indignado"], [o0, "susto", .04], [o0 + .3, "indignado", .1]], [[0, "lente"], [o0 + .42, "D.cabeca", .12]]), D=sec("DUDUN35", [2.60, -.62], -34, GD, [[0, "surpreso"], [.34, "gargalhada", .1]], [[0, "T.cabeca"]])), (1.5, 1.2, .1), fx=AG4)
# 5  de cima: a rua virou rio, o Dudu roubou a balsa e a pose
t, a = 7.20, 1.6; BD = (.12, .12); emD = (JF(t)[0] + BD[0], JF(t)[2] + BD[1]); FORA.update(D=[emD[0], 1.6, emD[1]])
KD = em_cima(vida(CAP, a), JF, emD, -40, TOPO - .062, BD, t, a)
ACE = [SN(-.2, torso=(4, 0, 0), cab=(-8, 0, 0), **AG()), SN(.4, torso=(-4, 0, 3), cab=(-12, 0, 3), E=B(-60, 40, c=-70, m=-30), D=B(-60, -40, c=-70, m=-30)), SN(.75, .10, torso=(14, 0, 0), cab=(8, 0, 0), E=B(-74, 40, c=-10, m=0), D=B(-74, -40, c=-10, m=0)), SN(1.8, torso=(8, 0, 0), cab=(-6, 0, 0), **AG())]
CELB = [ps(-.2 + .2 * i, torso=(10 * (i % 2) - 4, 0, 5 * (-1) ** i), cab=(-6, 0, 6 * (-1) ** i), q=(0, .58 + .04 * (i % 2), 0), **(ALTOS if i % 2 else RIND)) for i in range(11)]; CR_ = [ps(-.2, torso=(-6, 0, 0), cab=(6, 0, 0), **CINT), ps(.5, torso=(-4, 0, 2), cab=(4, 0, 14), **CINT), ps(1.0, torso=(-4, 0, -2), cab=(4, 0, -14), **CINT), ps(1.9, torso=(-4, 0, 2), cab=(6, 0, 10), **CINT)]
c = cam2((((.80, .95, -.7), 6.6), dict(az=-6, el=36, lente=24, movs=[mov(.9, 1.6, "a rua inteira aparece", alvo=(.78, 1.10, -1.0), vista=7.2, el=29)], foco=[[.6, .8, -.2]], faixa=5.0)),
         (((.55, .80, -.40), 4.0), dict(az=-10, el=26, lente=24, movs=[mov(.9, 1.6, "a rua inteira aparece", alvo=(.45, 1.0, -.9), vista=4.7, el=21)], foco=[[.6, .8, -.2]], faixa=5.0)))
pl(t, c, dict(T=sec("TEOHN35", [1.75, .40], -118, ACE, [[0, "indignado"], [.4, "bravo", .1]], [[0, "D.cabeca"]]), D=sec("DUDUN35", [round(v, 3) for v in emD], -40, KD, [[0, "orgulhoso"], [.75, "sarcasmo", .1]], [[0, [-6, 2.2, 4]], [.75, "T.cabeca", .15]], sem_vida=1, maos=[[0, "relax", "aponta"]]), B=sec("BRUNAN35", [1.02, -3.3], 6, CELB, [[0, "surpreso"], [.3, "gargalhada", .1]], [[0, "T.cabeca"], [.8, "D.cabeca", .15]]), P=sec("SEUPAULON35", [2.35, -2.5], -24, CR_, [[0, "indignado"], [.6, "triste", .15]], [[0, "D.cabeca"], [.6, "T.cabeca", .15]])), (.6, 1.4, -.2), fx=AGUA(n=600))
for i, p in enumerate(E):
    ate = (E[i + 1]["t"] if i + 1 < len(E) else DUR) - p["t"]; p.pop("sombra_", 0)
    for k_, q in p["gente"].items():
        if k_ == "T": q["molha"] = [[0, 0 if p["t"] < 5 else 1]] if not 3.7 < p["t"] < 3.8 else [[0, 0], [f0, 0], [f0 + .14, 1], [9, 1]]
        if k_ == "D": q["molha"] = [[0, 0 if p["t"] < 3 else .5]] if not 3.7 < p["t"] < 3.8 else [[0, 0], [f0 + .1, 0], [f0 + .4, .5], [9, .5]]
        if q.get("corpo") and not q.pop("sem_vida", 0): q["corpo"] = vida(q["corpo"], ate)
som = dict(auto=False, ambiente=[], musica=[[0, 2.55, "scheming_weasel", .13], [2.92, 5.5, "run_amok", .15], [5.62, DUR, "hyperfun", .13]], silencio=[], sons=[[.05, "esguicho", .16, .5, .7], [.95, "madeira", .16, .5, .8], [2.14, "ar_longo", .36, .4, .8], [2.42, "susto_leve", .24, .5, 1.0], [BATE, "tombo_gigante", .60, .3, .9], [BATE + .01, "agua_cai", .70, .3, .8], [BATE + .05, "madeira", .60, .3, 1.0], [3.30, "agua_cai", .34, .5, .6], [3.42, "madeira", .36, .5, .7], [4.05, "mola", .24, .5, .9], [CAI, "agua_cai", .75, .65, 1.0], [CAI + .02, "plop_grave", .5, .65, .8], [ORA, "plop", .60, .5, 1.1], [ORA + .02, "acertou", .30, .5, 1.1], [round(tq, 2), "plop", .34, .4, .9], [7.25, "trombinha", .20, .3, 1.0]])
d = dict(pele="fosca", formato="youtube" if H else "shorts", cenarios=["feira"], dur=DUR, kits=K0 + KITS35 + ["pecas38"], porta=[[0, 0]], planos=fecha_plano(E), voz=[0] * int(DUR * 30 + 1), legendas=[], som=som, olhar=[], regra=dict(diz="a onda sobe a balsa", prova=["move"]), estilo_legenda={"fonte": "FredokaForte", "tam": 92, "realce": "76E6BC", "contorno": "111111", "margem": 330})
json.dump(d, open(sys.argv[1], "w"), ensure_ascii=False)
B_ = [JF(i / 30) for i in range(264)]; print("ok", len(E), "planos; balsa sobe ate", round(max(q[1] for q in B_) - NV, 2), "inclina", round(min(q[4] for q in B_)), round(max(q[4] for q in B_)), "em", [i / 30 for i in range(264) if B_[i][4] == min(q[4] for q in B_)][:1])
