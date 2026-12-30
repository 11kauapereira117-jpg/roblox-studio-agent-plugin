"""SIMPLES 4: bonecos de bloco liso (mao = ponta do braco, sem dedos; olho pequeno; tudo fosco) para o mesmo esqueleto. chama limpa() ANTES de criar qualquer boneco."""
import turma4 as T4, numpy as np, bloco2 as B2
from gestos4 import *; from ual4 import Ual, rz; import rosto2; from corpo2 import Corpo; from gente2 import I as OI
def limpa(): [liso(n, r, e) for n, r, e in (("pele", .85, .12), ("blusa", .9, .10), ("calca", .9, .10), ("malha", .9, .10), ("tenis", .8, .15), ("borracha", .8, .15), ("cabelo", .75, .15), ("bone", .85, .12))]
FORA = ("dedo", "cad", "cord", "puxador", "bolso", "num")
def bloco(P, J):
    O = []
    for p in P:
        n = p["nome"]
        if n.startswith(FORA): continue
        p = dict(p); p.pop("tubo", None); w = np.array(p["w"], float); l = n.rstrip("0123456789_")[-1:]
        if n[:4] == "maob":
            z = J["mao" + l][2]; a = B2.SA * .90; v, f = B2.caixa(a, a, z - .088, z + .02, J["mao" + l][0], 0, .020, 44, 6, 8); w = np.zeros((len(v), w.shape[1])); w[:, OI["mao" + l]] = 1; p.update(v=v, f=f)
        for k, b in ((("manga", "anteb", "lista"), ("ante", "braco", "clav")), (("calca", "perna"), ("canela", "coxa", "bacia"))):       # dobra seca, de bloco, em vez de borracha
            if n[:-1] in k:
                i, *r = [OI[x + l] if x != "bacia" else OI[x] for x in b]; s_ = w[:, [i, *r]].sum(1) + 1e-9; e = w[:, i] / s_; e2 = np.clip((e - .5) * 2.4 + .5, 0, 1); q = w[:, r].sum(1) + 1e-9; w[:, r] *= ((1 - e2) * s_ / q)[:, None]; w[:, i] = e2 * s_
        p["w"] = w; O.append(p)
    return O
class RostoS(rosto2.Rosto):
    def pecas(s, q):
        q = list(q); q[rosto2.CH.index("corado")] = 0; O = super().pecas(q)
        for p in O:
            if p["nome"][:-1] in ("olho", "brilho"):
                g = 1 if p["nome"][-1] == "E" else -1; k = .80; c = np.array([g * s.ex, 0, s.ez + s.cx[2]]); v = p["v"].copy(); v[:, [0, 2]] = (v[:, [0, 2]] - c[[0, 2]]) * k + c[[0, 2]]; p["v"] = v - [0, .0012, 0]
            if p["nome"][:-1] == "sobr": m = p["v"].mean(0); p["v"] = (p["v"] - m) * [.85, 1, .72] + m
        return O
def troca(a): a.c = Corpo(a.f, a.c.J, bloco(a.c.P, a.c.J)); a.r = RostoS(a.f); return a      # Ator ou pessoa()
if not hasattr(T4, "_leve"):
    T4._leve = T4.corpo_leve; T4.Rosto = RostoS
    def _l(b, c): f, J, P = T4._leve(b, c); return f, J, bloco(P, J)
    T4.corpo_leve = _l
CHAO = lambda x: .02 if abs(x) > 3.05 else -.07                              # altura real do piso: calcada e asfalto
class Trilha:                                                                # sequencia de movimentos do pacote: [(t0, nome, giro, ritmo)]; anda de verdade e emenda um no outro com passo
    def __init__(s, U, corpo, x, y, L, k=1., em=.34): s.U, s.c, s.L, s.k, s.em = U, corpo, L, k, em; s.p = [np.array([x, y], float) / k]; [s.p.append(s.anda(i, L[i + 1][0])) for i in range(len(L) - 1)]; s.z = CHAO(x) / k
    def anda(s, i, t): t0, n, g, r, *_ = s.L[i]; return s.p[i] + (rz(g) @ np.array([0, -s.U.vel(n, s.c.J) * r * (t - t0), 0]))[:2]
    def um(s, i, q, t):
        t0, n, g, r, *f = s.L[i]; f = f[0] if f else 0.; v = s.U.vel(n, s.c.J); q = dict(q); s.U.poe(q, s.c, n, (t - t0) * r + f, s.p[i] - (rz(g) @ np.array([0, -v * f, 0]))[:2], g); d = np.array([0, 0, s.z]); q["raiz"] = q["raiz"] + d
        for l in "ED": q["pe" + l][0] = q["pe" + l][0] + d
        return q
    def poe(s, q, t):
        i = max([j for j, z in enumerate(s.L) if t >= z[0]] or [0]); b = s.um(i, q, t); u = (t - s.L[i][0]) / s.em
        if i == 0 or u >= 1: return b
        a = s.um(i - 1, q, min(t, s.L[i][0])); e = u * u * (3 - 2 * u); mi = lambda x, y, w: np.asarray(x, float) * (1 - w) + np.asarray(y, float) * w; dg = (b["gira"] - a["gira"] + 180) % 360 - 180; o = dict(b); o["gira"] = a["gira"] + dg * e
        for n in ("raiz", "bacia", "cintura", "peito", "cabeca", "cotovE", "cotovD", "joelhoE", "joelhoD", "dedosE", "dedosD"): o[n] = mi(a[n], b[n], e)
        for l, x in (("E", 0.), ("D", .45)):                                 # um pe de cada vez, levantando
            o["mao" + l] = ("p", mi(a["mao" + l][1], b["mao" + l][1], e)); o["dir" + l] = tuple(mi(p, r, e) for p, r in zip(a["dir" + l], b["dir" + l])); w = np.clip((u - x) / .55, 0, 1); w = w * w * (3 - 2 * w); A, B = a["pe" + l], b["pe" + l]; D = np.linalg.norm((B[0] - A[0])[:2]) + abs(dg) * .002
            o["pe" + l] = [mi(A[0], B[0], w) + [0, 0, np.sin(np.pi * w) * min(.06, D * .5)], A[1] + ((B[1] - A[1] + 180) % 360 - 180) * w, mi(A[2], B[2], w), 0]
        return o
    def onde(s, t): i = max([j for j, z in enumerate(s.L) if t >= z[0]] or [0]); return s.anda(i, t) * s.k
def vive_pac(T, t):                                                          # figurante com trilha: ato(t0).tr = Trilha(...)
    for g in T.g:
        A = max((a for a in g.atos if t >= a.t0 - 1e-6), key=lambda a: a.t0, default=None)
        if A is not None and getattr(A, "tr", None) is not None and not getattr(A, "_l", 0): A._l = 1; f = A.p.pose; A.p.pose = lambda t, f=f, A=A: (lambda r: (A.tr.poe(r[0], t), r[1]))(f(t))
    T.vive(t)
