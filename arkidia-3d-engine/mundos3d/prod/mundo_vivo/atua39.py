"""Atuacao fisica reutilizavel (v39): corpo que responde ao que balanca embaixo dele, desespero, proa que bate na agua. Prova: python3 atua39.py
surfa(JF, t0, ate, ...)  pessoa em pe numa coisa que balanca: joelho, quadril e bracos saem da inclinacao REAL da balsa
desespero(ate)           quem esta com agua na cintura e grita por socorro
proa(JF, a, b)           respingos (fx agua38) quando a frente da balsa desce na agua + esteira dos lados
QUEDAS                   pe das cascatas do mundo escola39 (fx tempestade39 "quedas"): gota, nevoa
Rostos exagerados: berro39 panico39 pavor39 uau39 choro39."""
import math, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../v35")]
from presets35 import ps
from vivo import B
cl_ = lambda v, a, b: max(a, min(b, v))
QUEDAS = [[1.45, -5.5, .8], [-1.45, -7.2, .9], [1.45, -9.0, .7], [0, -10.8, 1.7]]      # [x, z, largura]
QUEDAS_FORA = [[-5.0, 1.55, 1.3], [5.0, 1.55, 1.2], [-10.2, 1.4, 1.1], [7.6, 1.4, 1.1]]
def surfa(JF, t0, ate, forte=1.0, s0=1, quase=(), passo=.10, fecha=0.0):
    """JF(t do filme) = (x, y, z, inclina, rola). quase = instantes do plano em que ele quase cai (joelho dobra fundo, um pe sai do chao, bracos em helice). fecha 0..1 = encolhido de medo."""
    P = []; n = int((ate + .5) / passo) + 2
    for i in range(n):
        t = -.2 + passo * i; T = t0 + t; a, b = JF(T)[3:5]; a1, b1 = JF(T + .06)[3:5]; a0, b0 = JF(T - .06)[3:5]; va, vb = (a1 - a0) / .12, (b1 - b0) / .12
        w = 2 * math.pi * 1.55 * t + (0 if s0 > 0 else math.pi); l = cl_(-1.1 * b - .16 * vb, -26, 26) + 9 * forte * math.sin(w); f = cl_(-1.0 * a - .14 * va, -24, 24) + 5 * forte * math.sin(w * .77 + 1.1)
        k = max([math.exp(-((t - q) / .17) ** 2) for q in quase] or [0]); s = 1 if l >= 0 else -1; hel = 38 * k * math.sin(2 * math.pi * 4.2 * t)
        dob = cl_(.035 + .0034 * (abs(l) + abs(f)) * forte + .012 * math.sin(w * 2) + .13 * k, .01, .22); lado = cl_(l / 26, -1, 1)
        E_ = B(-30 - 1.1 * f + hel - 50 * k, 84 - 46 * lado - 26 * k * s - 40 * fecha, c=-26 - 30 * max(0, lado) - 40 * fecha, m=-30); D_ = B(-30 - 1.1 * f - hel - 50 * k, -84 - 46 * lado - 26 * k * s + 40 * fecha, c=-26 - 30 * max(0, -lado) - 40 * fecha, m=-30)
        pe = .15 * k; ab = .22 + .02 * abs(lado)
        P.append(ps(round(t, 3), torso=(8 + .8 * f + 10 * k, 5 * lado, -.95 * l), cab=(-6 - .55 * f, 0, .8 * l), q=(.055 * lado, .615 - dob, -.05 * cl_(f / 20, -1, 1)), E=E_, D=D_, pE=(ab, pe if s > 0 else 0, .13 + (.12 * k if s > 0 else 0), -18 * k if s > 0 else 0, 18), pD=(-ab, pe if s < 0 else 0, -.12 - (.12 * k if s < 0 else 0), 16 * k if s < 0 else 0, -20)))
    return P
def desespero(ate, s0=1, passo=.17, agua=.60):                                # agua na cintura: pula para nao afundar, bate um braco na agua, o outro pede socorro
    P = []
    for i in range(int((ate + .5) / passo) + 2):
        s = s0 * (-1) ** i; u = (i % 4) / 3; P.append(ps(round(-.2 + passo * i, 3), torso=(12 + 6 * s, 10 * s, 7 * s), cab=(-24 - 5 * s, -6 * s, -6 * s), q=(.03 * s, agua - .02 + .035 * (i % 2), .02), E=B(-150 - 16 * s, 26 + 14 * s, c=-18 - 20 * (i % 2), m=-10), D=B(-150 + 22 * s, -26 + 14 * s, c=-18 - 20 * ((i + 1) % 2), m=-10), pE=(.16, .05 * (i % 2), .10, 0, 12), pD=(-.16, .05 * ((i + 1) % 2), -.12, 0, -14)))
    return P
def proa(JF, a, b, frente=.50, lado=.62, limiar=.16):
    R = []; ult = -9; X = lambda t: JF(t); passo = 1 / 30; t = a
    while t < b:
        x, y, z, i, r = X(t); x1, y1, z1, i1, r1 = X(t + passo); vx, vz = (x1 - x) / passo, (z1 - z) / passo; v = math.hypot(vx, vz)
        if v < 14 and v > .5 and t - ult > .20:
            ux, uz = vx / v, vz / v; hy = lambda q: q[1] - math.sin(math.radians(q[3])) * frente * (1 if vz >= 0 else -1); d = (hy(X(t + passo)) - hy(X(t))) / passo; F = cl_(.05 + .035 * v + .5 * max(0, -d - limiar), .06, .26); s = 1 if len(R) % 2 else -1; R.append([round(t, 3), round(x + ux * frente + uz * lado * .6 * s, 3), round(z + uz * frente - ux * lado * .6 * s, 3), round(F, 3)]); ult = t
        t += passo
    return R[:9]
if __name__ == "__main__":
    JF = lambda t: (0, .6, 2 * t, 9 * math.sin(5 * t), 11 * math.sin(4 * t)); K = surfa(JF, 0, 2, quase=[1.0]); y = [q[1]["quadril"][1] for q in K]; assert max(y) - min(y) > .08 and min(y) > .30 and len({q[0] for q in K}) == len(K); assert proa(JF, 0, 2) and desespero(1); print("ATUACAO 39 OK")
