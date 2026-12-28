"""Nuvem da mentira e montagem guiada pela narracao (v39). Prova: python3 nuvem39.py
nuvem(chave, tipo, pos, nasce, some, e, chove)  nuvem que estoura no lugar, respira, e a chuva que cai so embaixo dela.
   tipo: nuvinha39 (garoa, mentira pequena) nuvemm39 (chuva forte) nuvemg39 (com raio). pos = [x,y,z] ou funcao(t) -> [x,y,z] (segue a pessoa).
   Devolve {chave: (peca, funcao(t) -> [x,y,z,giro,incl,rola,escala])}; virar `move` com peca(q, quadros(f, 0, dur), False).
ciclo(poses, passo, ate)   poses em roda, para ninguem ficar parado enquanto fala
Tempo(palavras)            t.ini("frase") = instante do corte na palavra; t.acha anda so para a frente
legendas(W, i, fim, cortes) blocos de 2 a 5 palavras que quebram na pontuacao e no corte, com *destaque*"""
import math, os, re, sys, unicodedata
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../v35")]
from presets35 import ps
ss = lambda v: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, v)))
CHUVA = {"nuvinha39": ("chuvinha39", .04), "nuvemm39": ("chuvam39", .12), "nuvemg39": ("chuvag39", .16)}
def pop(t, t0, d=.32): return .001 if t < t0 else (lambda u: ss(u) * (1 + .25 * math.sin(u * math.pi)))(min(1, (t - t0) / d))
def nuvem(k, tipo, pos, nasce=-9, some=99, e=1.0, chove=None):
    q, dy = CHUVA[tipo]; P = pos if callable(pos) else (lambda t: pos); c0 = nasce + .28 if chove is None else chove
    f = lambda t: pop(t, nasce) * (1 - ss((t - some) / .7)) * (1 + .035 * math.sin(t * 5.2)) * e
    return {k: (tipo, lambda t: [P(t)[0] + .02 * math.sin(t * 2.1), P(t)[1] + .03 * math.sin(t * 2.9), P(t)[2], 8 * math.sin(t * .9), 0, 3 * math.sin(t * 2.2), max(.001, f(t))]),
            k + "c": (q, lambda t: [P(t)[0], P(t)[1] - dy * e, P(t)[2], 0, 0, 0, max(.001, e * ss((t - c0) / .18) * (1 - ss((t - some) / .3)))])}
def ciclo(L, passo=.55, ate=9, ini=-.2): return [ps(round(ini + passo * i, 3), **L[i % len(L)]) for i in range(int((ate - ini) / passo) + 2)]
limpa = lambda s: "".join(q for q in unicodedata.normalize("NFD", s.lower()) if q.isalnum())
class Tempo:
    def __init__(s, W, i=0): s.W, s.i = W, i
    def acha(s, frase, anda=False):
        f = [limpa(q) for q in frase.split()]; k = next((k for k in range(s.i, len(s.W)) if [limpa(q[0]) for q in s.W[k:k + len(f)]] == f), None); assert k is not None, "nao achei: " + frase
        if anda: s.i = k
        return k
    def ini(s, frase, antes=.04): return s.W[s.acha(frase)][1] - antes
def legendas(W, i, fim, cortes=(), letras=23):
    R = []; pt = ".,!?:"
    while i < len(W) and W[i][1] < fim:
        j = i; tx = W[i][0]
        while j + 1 < len(W) and tx[-1] not in pt and j - i < 4 and len(tx) + len(W[j + 1][0]) < letras and not any(abs(W[j + 1][1] - c - .04) < .03 for c in cortes): j += 1; tx += " " + W[j][0]
        P = tx.split(); m = max(range(len(P)), key=lambda n: (len(limpa(P[n])), n)); c = re.match(r"^(.*?)([.,!?:]*)$", P[m]); P[m] = f"*{c[1]}*{c[2]}"; prox = W[j + 1][1] if j + 1 < len(W) else fim
        R.append([round(W[i][1], 2), round(min(prox - .01, W[j][2] + .35, fim - .02), 2), " ".join(P)]); i = j + 1
    return R
if __name__ == "__main__":
    N = nuvem("N", "nuvinha39", lambda t: [t, 2, 0], nasce=.5, some=2); assert N["N"][1](0)[6] < .01 < .9 < N["N"][1](1.5)[6] and N["Nc"][1](.6)[6] < .01 and N["N"][1](3)[6] < .01 and N["N"][1](1)[0] > .9
    W = [["Bom", 0, .2], ["dia,", .2, .5], ["gente", .6, .9], ["boa.", .9, 1.2]]; L = legendas(W, 0, 2); assert [q[2] for q in L] == ["Bom *dia*,", "*gente* boa."] and abs(Tempo(W).ini("gente boa") - .56) < 1e-6; print("NUVEM 39 OK")
