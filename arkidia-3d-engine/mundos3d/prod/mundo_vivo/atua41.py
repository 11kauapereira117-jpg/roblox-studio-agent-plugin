"""Atuacao exagerada, camera em toda direcao e ceu cheio (v41). No ep.py: from atua41 import *  (depois de vivo). Prova: python3 atua41.py
Tempos em segundos do plano; a = duracao do plano; s = 1 ou -1 (espelha, para duas pessoas nunca iguais). Passar tudo por vida(corpo, a)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vivo import *
from nuvem39 import ciclo
def A_(eo, ez, ec, do=None, dz=None, dc=None, m=-10): return dict(E=B(eo, ez, c=ec, m=m), D=B(eo if do is None else do, -(ez if dz is None else dz), c=ec if dc is None else dc, m=m))
VIVA = A_(-158, 34, -14); CEU = A_(-20, 34, -70, -160, 22, -10); TORCE = A_(-70, 30, -112); BARRIGA = A_(-34, 14, -96, m=0); LARGO = A_(-70, 78, -22); CAIDO = A_(6, 16, -6); VENTO = A_(48, 52, -14); PEGA = A_(-128, 24, -40)
SENTA = dict(q=(0, .47, 0), pE=(.13, 0, .30, 0, 6), pD=(-.13, 0, .28, 0, -6))
P = lambda **k: k                                                           # uma pose
def S(*L): return [ps(t, **d) for t, d in L]                                # S((tempo, P(torso=..., **VIVA)), ...)
def K(nome, f, t, a, sombra=False): return peca(nome, quadros(lambda s: f(t + s), 0, a), sombra)      # objeto por funcao do TEMPO DO FILME -> [x,y,z,giro,incl,rola,escala]: continua certo em qualquer corte
def corre(ate, passo=.17, br=0, s0=1):                                      # corrida desesperada; br 1/2 = abaixa o braco D/E (o do lado do amigo), para nao tapar rosto
    L = []
    for i in range(int((ate + .5) / passo) + 2):
        s = s0 * (-1) ** i; L.append(ps(round(-.2 + passo * i, 3), torso=(17, 9 * s, 5 * s), cab=(-12, -7 * s, -5 * s), q=(.02 * s, .60 + .02 * (i % 2), 0), E=(B(-62 - 24 * s, 6, c=-78, m=-10) if br == 2 else B(-126 - 26 * s, 34, c=-40 - 20 * s, m=-10)), D=(B(-62 + 24 * s, -6, c=-78, m=-10) if br == 1 else B(-126 + 26 * s, -34, c=-40 + 20 * s, m=-10)), pE=(.15, .24 if s > 0 else 0, .26 * s, 30 if s < 0 else -10, 6), pD=(-.15, .24 if s < 0 else 0, -.26 * s, 30 if s > 0 else -10, -6)))
    return L
def ri(a, s=1, p=.24): return ciclo([P(torso=(-14, 0, 5 * s), cab=(-20, 0, 8 * s), q=(0, .62, 0), **BARRIGA), P(torso=(22, 0, -5 * s), cab=(10, 0, -8 * s), q=(0, .55, 0), **BARRIGA)], p, a + .5)      # chora de rir, mao na barriga
def vibra(a, s=1, p=.20): return ciclo([P(torso=(-8, 0, 7 * s), cab=(-14, 0, 6 * s), q=(0, .74, 0), pE=(.17, .14, .05, 10, 8), pD=(-.17, .12, .02, 10, -8), **VIVA), P(torso=(12, 0, -7 * s), cab=(4, 0, -6 * s), q=(0, .54, 0), **TORCE)], p, a + .5)      # pula comemorando
def treme_(a, s=1, br=PROT, y=.50): return ciclo([P(torso=(12, 0, 4 * s), cab=(6, 5, 0), q=(.012, y, 0), **br), P(torso=(14, 0, -4 * s), cab=(8, -5, 0), q=(-.012, y - .015, 0), **br)], .11, a + .5)      # treme de medo
def olha_ceu(t0, s=1): return S((-.2, P(torso=(6, 0, 3 * s), cab=(6, 8 * s, 4 * s), **AP)), (t0, P(torso=(12, 0, 0), cab=(12, 0, 0), q=(0, .57, 0), **AP)), (t0 + .2, P(torso=(-16, 0, 5 * s), cab=(-30, 0, 6 * s), q=(0, .62, -.05), **ALTOS)), (t0 + .6, P(torso=(-12, 0, -5 * s), cab=(-32, 0, -6 * s), q=(0, .57, -.06), **CABE)), (t0 + 1.3, P(torso=(-14, 0, 4 * s), cab=(-30, 0, 4 * s), q=(0, .55, -.06), **CABE)))
def paga(tq=.45): return S((-.2, P(torso=(4, 0, 2), cab=(12, 6, 0), D=B(-62, -14, c=-76, m=0), E=B(-20, 20, c=-40))), (tq - .18, P(torso=(-4, 0, 4), cab=(8, 6, 0), D=B(-64, -14, c=-78, m=0), E=B(-110, 34, c=-70, m=0))), (tq, P(torso=(10, 0, -3), cab=(17, 6, 0), q=(0, .59, 0), D=B(-60, -14, c=-78, m=0), E=B(-60, -4, c=-84, m=0))), (tq + .2, P(torso=(-4, 0, 4), cab=(2, 4, 6), D=B(-60, -16, c=-74, m=0), E=B(-120, 50, c=-60, m=0))), (tq + .6, P(torso=(-7, 0, -3), cab=(-6, 8, -6), D=B(-58, -18, c=-74, m=0), E=CINT["E"])), (tq + 1.4, P(torso=(-3, 0, 4), cab=(-2, 6, 6), D=B(-60, -16, c=-76, m=0), E=CINT["E"])))      # aperta COMPRAR em tq; tela virada para a lente
def tela(nome, e=.85, r=(0, 180, 0)): return [[nome, "maoD", [0, -.27, .07], list(r), e, -1, 99]]      # celular na mao com a tela legivel (camera de frente)
def sentado(a, s=1, p=.5): return ciclo([P(torso=(16, 6 * s, 3 * s), cab=(6, -8 * s, 0), **A_(-48, 10, -58), **SENTA), P(torso=(10, -6 * s, -4 * s), cab=(-6, 10 * s, 6 * s), **A_(-40, 24, -84), **SENTA)], p, a + .5)
def abaixa(t0, s=1): return S((-.2, P(torso=(8, 0, 0), cab=(-6, 0, 0), **A_(-46, 14, -60), **SENTA)), (t0, P(torso=(-8, 0, 4 * s), cab=(-14, 0, 0), **ALTOS, **SENTA)), (t0 + .2, P(torso=(52, 0, 8 * s), cab=(16, 0, 10 * s), **CABE, **SENTA)), (t0 + .6, P(torso=(48, 0, -4 * s), cab=(4, 10 * s, 0), **CABE, **SENTA)), (t0 + 1.2, P(torso=(18, 0, 6 * s), cab=(-10, 0, -6 * s), **CABE, **SENTA)))      # sentado, algo passa por cima
def pulo(h, s=1): return [ps(-.2, torso=(-4, 0, 0), cab=(-14, 0, 0), q=(0, .58, 0), **ALTOS), ps(h, torso=(-6, 0, 0), cab=(-16, 0, 0), q=(0, .55, 0), **CABE), ps(h + .14, torso=(8, 0, 12 * s), q=(0, 1.25, .10), **RIND, pE=(.26, .66, .12, 20, 10), pD=(-.26, .58, .0, 24, -12)), ps(h + .36, torso=(14, 0, -8 * s), cab=(-8, 0, 0), q=(0, .74, .16), **RIND, pE=(.22, .14, .2, 0, 12), pD=(-.22, .08, .06, 0, -14)), ps(h + .52, torso=(30, 0, 4 * s), cab=(-20, 0, 0), q=(0, .38, .18), **FO), ps(h + 1.2, torso=(10, 0, -4 * s), cab=(-12, 0, 0), q=(0, .57, .16), **ALTOS)]      # o chao pula quando algo enorme bate em h
def ceu(t, a, n=3, z=-15):                                                  # move: encomendas de paraquedas descendo ao fundo, continuas entre cortes (kit gigantes41)
    R = {}
    for i in range(n): x0, z0 = ((-3.4, z), (3.0, z - 4), (.4, z - 9))[i]; R["PA%d" % i] = K("para41_%d" % i, lambda s, i=i, x0=x0, z0=z0: [x0 + .5 * math.sin(s * 1.3 + i * 2), 4.2 + (31 * i / 7 + 400 - .85 * s) % 9.5, z0, 25 * s + 90 * i, 0, 9 * math.sin(s * 1.3 + i * 2 + 1.2), 1.15], t, a)
    return R
if __name__ == "__main__":
    from vida import vida
    for L in (corre(1), corre(1, br=1), ri(1), vibra(1), treme_(1), olha_ceu(.3), paga(.6), sentado(1), abaixa(.2), pulo(.3)):
        T = [q["t"] if isinstance(q, dict) else q[0] for q in L]; assert all(b - a > .02 for a, b in zip(T, T[1:])), T; assert vida(L, 1)
    assert len(ceu(10, 1)) == 3; print("ATUACAO 41 OK")
