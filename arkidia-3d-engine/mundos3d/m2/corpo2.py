"""Esqueleto do motor 2: uma pose vira posicao de cada ponto da pele. Pe e mao vao EXATAMENTE onde a pose manda (braco e perna se dobram para chegar la).
Angulos em graus: [frente+, vira para a esquerda dele+, tomba para a esquerda dele+]."""
import numpy as np
from gente2 import OSSOS, I, PAI
X, Y, Z = np.eye(3); PREGA = [1.]                                            # 0 = roupa lisa, sem ruga na dobra
def rot(e, w):
    w = np.asarray(w, float); w = w / (np.linalg.norm(w) + 1e-12); c, s = np.cos(e), np.sin(e); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def eu(a): p, y, r = np.radians(a); return rot(y, Z) @ rot(r, Y) @ rot(p, X)
def un(v): return v / (np.linalg.norm(v) + 1e-12)
def base(a, b): a = un(a); b = un(b - a * (a @ b)); return np.stack([a, b, np.cross(a, b)], 1)
def junta2(o, alvo, A, B, polo, elast=0.):                                  # dobra de duas partes; elast deixa esticar
    d = alvo - o; n = np.linalg.norm(d); e = d / (n + 1e-9); m = (A + B) * .9985; k = 1.
    if n > m:
        if elast > 0: k = 1 + (n / m - 1) * elast
        n = min(n, m * k)
    A, B = A * k, B * k; n = max(n, abs(A - B) + .02); c = np.clip((A * A + n * n - B * B) / (2 * A * n), -1, 1); q = un(polo - e * (e @ polo)); j = o + e * A * c + q * A * np.sqrt(1 - c * c); return j, o + e * n, k
class Corpo:
    def __init__(s, f, J, P):
        s.f, s.J, s.P = f, J, P; s.dd = {l: un(J["mao" + l] - J["braco" + l]) for l in "ED"}; s.lb = [np.linalg.norm(J["ante" + l] - J["braco" + l]) for l in "E"] + [np.linalg.norm(J["maoE"] - J["anteE"])]; s.lp = [np.linalg.norm(J["canelaE"] - J["coxaE"]), np.linalg.norm(J["peE"] - J["canelaE"])]
        for p in P: p["o"] = np.nonzero(p["w"].max(0) > 1e-4)[0]; p["w_"] = p["w"][:, p["o"]]
    def pose(s, q):
        s.q = q; J = s.J; M = {}; T = {}; g = q.get; esc = np.array(g("esc", (1, 1, 1.)), float)
        def liga(n, R): a = PAI[n]; T[n] = T[a] + M[a] @ (J[n] - J[a]); M[n] = R
        Rr = eu([0, g("gira", 0), 0]); Rb = Rr @ eu(g("bacia", (0, 0, 0))); E = np.diag(esc); T["bacia"] = np.asarray(g("raiz", (0, 0, 0)), float) + J["bacia"] * [1, 1, 1]; M["bacia"] = Rb @ E
        Rc = Rb @ eu(g("cintura", (0, 0, 0))); liga("cintura", Rc @ E); Rp = Rc @ eu(g("peito", (0, 0, 0))); liga("peito", Rp @ E); Rn = Rp @ eu(np.array(g("cabeca", (0, 0, 0)), float) * .35); liga("pescoco", Rn); Rh = Rp @ eu(g("cabeca", (0, 0, 0))); liga("cabeca", Rh @ np.diag(g("esc_cab", (1, 1, 1.))))
        T["cabeca"] = T["cabeca"] + Rp @ np.array([0, 0, .055 * g("incha", 0.)]); s.R = dict(peito=Rp, cabeca=Rh, bacia=Rb, raiz=Rr); s.T = T; s.M = M
        for l, sg in (("E", 1.), ("D", -1.)):
            sob, fre = g("ombro" + l, (0, 0)); Rcl = Rp @ rot(np.radians(-sg * sob), Y) @ rot(np.radians(sg * fre), -Z); T["clav" + l] = T["peito"] + M["peito"] @ (J["clav" + l] - J["peito"]); M["clav" + l] = Rcl @ E; liga("braco" + l, Rcl)
            inf = g("incha", 0.); T["braco" + l] = T["braco" + l] + Rp @ np.array([sg * .085 * inf, 0, .01 * inf]); o = T["braco" + l]; h = g("mao" + l); D_ = {"m": np.eye(3), "p": Rp, "c": Rh}                      # "m" mundo, "p" a partir do ombro no espaco do peito, "c" cabeca, "mix" soma pesada de alvos
            def onde(esp, v): v = np.asarray(v(), float) if callable(v) else np.asarray(v, float); return v if esp == "m" else (o + Rp @ (v * [sg, 1, 1])) if esp == "p" else T["cabeca"] + Rh @ (v * [sg, 1, 1])
            if h[0] == "mix": esp = max(h[1], key=lambda z: z[0])[1]; alvo = sum(w_ * onde(e_, v_) for w_, e_, v_ in h[1])
            else: esp = h[0]; alvo = onde(*h)
            pol = Rp @ (np.asarray(g("cotov" + l, (.55, .75, -.6)), float) * [sg, 1, 1]); j, w, k = junta2(o, alvo, *s.lb, pol, g("elastico", 0.)); dd = s.dd[l]
            fi = g("gordo", 1.) ; est = np.eye(3) + (k - 1) * np.outer(dd, dd) + (k ** -.42 * fi - 1) * (np.eye(3) - np.outer(dd, dd)); f0 = base(dd, Y); d1, d2 = un(j - o), un(w - j); R1 = base(d1, pol if abs(d1 @ un(pol)) < .99 else Y) @ f0.T; R2 = base(d2, pol if abs(d2 @ un(pol)) < .99 else Y) @ f0.T
            n0 = -np.cross(dd, Y) * sg; n0 = un(n0); of, on = g("dir" + l, (None, None)); ref = Rp if esp != "m" else np.eye(3); ref = Rh if esp == "c" else ref
            a = d2 if of is None else un(ref @ (np.asarray(of, float) * ([sg, 1, 1] if esp != "m" else 1))); b = R2 @ n0 if on is None else ref @ (np.asarray(on, float) * ([sg, 1, 1] if esp != "m" else 1)); mx = g("dirmix" + l)
            if mx: a = b = 0; ma = lambda e_, v_: D_[e_] @ (np.asarray(v_, float) * ([sg, 1, 1] if e_ != "m" else 1)); a = un(sum(w_ * (d2 if z is None else ma(e_, z[0])) for w_, e_, z in mx)); b = un(sum(w_ * (R2 @ n0 if z is None else ma(e_, z[1])) for w_, e_, z in mx))
            if abs(un(b) @ a) > .97: b = R2 @ n0
            Rm = base(a, b) @ base(dd, n0).T; z = R2.T @ Rm; ang = np.arctan2(dd @ np.array([z[2, 1] - z[1, 2], z[0, 2] - z[2, 0], z[1, 0] - z[0, 1]]), np.trace(z) - dd @ z @ dd + 1e-9); R2t = R2 @ rot(np.clip(ang, -2.4, 2.4) * .5, dd)
            M["braco" + l] = R1 @ est; T["ante" + l] = j; M["ante" + l] = R2t @ est; T["mao" + l] = w; tm = g("tam_mao", 1.); M["mao" + l] = Rm * tm
            ax = un(np.cross(dd, n0)); cu = g("dedos" + l, (.25, .3, .35, .25)); ab = g("abre" + l, .0)
            for i, k_ in enumerate("123"):
                Ra = Rm @ rot(np.radians((1 - i) * 13 * ab) * -1, n0 if sg > 0 else -n0) @ rot(np.radians(82 * cu[i] - 6), ax); liga("d" + k_ + "a" + l, Ra * tm); liga("d" + k_ + "b" + l, Ra @ rot(np.radians(88 * cu[i]), ax) * tm)
            Ra = Rm @ rot(np.radians(62 * cu[3] - 18 * ab), un(ax * .55 + dd * .8 * (1 if np.cross(dd, -Y) @ n0 > 0 else -1))); liga("pola" + l, Ra * tm); liga("polb" + l, Ra @ rot(np.radians(48 * cu[3]), un(ax * .7 + dd * .6 * (1 if np.cross(dd, -Y) @ n0 > 0 else -1))) * tm)
            # perna
            liga("coxa" + l, Rb); T["coxa" + l] = T["coxa" + l] + Rb @ np.array([sg * .05 * inf, 0, -.04 * inf]); pe = g("pe" + l); pt = np.asarray(pe[0], float); yaw, pit, bico = pe[1], pe[2], pe[3]; Rf = eu([0, yaw, 0]) @ rot(np.radians(pit), X); pol = np.asarray(g("joelho" + l), float) if "joelho" + l in q else eu([0, yaw * .7 + g("gira", 0) * .3, 0]) @ np.array([sg * .16, -1, .1]); o = T["coxa" + l]
            alvo = pt + np.array([0, 0, J["peE"][2]]) if pit == 0 else pt + eu([0, yaw, 0]) @ np.array([0, -.075, .03]) + Rf @ (J["pe" + l] - J["bico" + l]) if pit > 0 else pt + eu([0, yaw, 0]) @ np.array([0, .05, 0]) + Rf @ np.array([0, -.05, J["peE"][2]])   # pit>0: levanta o calcanhar sobre o bico
            j, w, k = junta2(o, alvo, *s.lp, pol, g("elastico_perna", 0.)); d0 = -Z; f0 = base(d0, -Y); est = np.eye(3) + (k - 1) * np.outer(Z, Z); M["coxa" + l] = base(j - o, pol) @ f0.T @ est; T["canela" + l] = j; M["canela" + l] = base(w - j, pol) @ f0.T @ est; T["pe" + l] = w; M["pe" + l] = Rf; liga("bico" + l, Rf @ rot(np.radians(-(pit if pit > 0 else 0) + bico), X))
        s.dobra = {}
        for l in "ED":
            for t_, a, b, d in (("braco", "braco", "ante", s.dd[l]), ("perna", "coxa", "canela", -Z)): u = un(M[a + l] @ d); v = un(M[b + l] @ d); s.dobra[l, t_] = (np.arccos(np.clip(u @ v, -1, 1)), un(v - u + 1e-9 * Y), T[b + l])
        if "mundo" in q:                                                     # vira o boneco inteiro no ar: (giro 3x3, pivo, destino)
            A, pv, de = q["mundo"]; A = np.asarray(A, float); mv = lambda p: A @ (p - pv) + de; T.update({n: mv(p) for n, p in T.items()}); M.update({n: A @ m for n, m in M.items()}); s.R = {n: A @ m for n, m in s.R.items()}; s.dobra = {n: (a, A @ d, mv(c)) for n, (a, d, c) in s.dobra.items()}
        s.G = np.stack([np.c_[M[n], T[n] - M[n] @ J[n]] for n in OSSOS]); s.falta = max(np.linalg.norm(np.zeros(1)), 0); return s
    def infla(s, p):                                                         # encher de ar: tronco vira bola, bracos e pernas viram linguica, tudo por pontos e sem degrau
        k = s.q.get("incha", 0.); v = p["v"]; n = p["nome"]
        if k < .003: return v
        J = s.J; h = J["bacia"][2]
        cost = n.split("_")[0] in ("num", "num2", "gola", "golab", "bolso", "ziper", "puxador", "cord", "botao")
        if n in ("tronco", "barra", "quadril") or cost:
            c = np.array([0, -.015, h + .195]); d = v - c; r = np.linalg.norm(d, axis=1)[:, None]; e = d / r; R = .335 * s.f["lar"] ** .4 + .006 * cost; topo = np.clip((v[:, 2] - J["pescoco"][2] + .06) / .06, 0, 1)[:, None]; al = c + e * R * [1, .96, .90]; return v + (al - v) * k * (.94 - .55 * topo) if n != "quadril" else v * [1, 1, 1] + [0, 0, .0]
        for l in "ED":
            if n in ("manga" + l, "anteb" + l, "punho" + l, "lista" + l): o, d, g = J["braco" + l], s.dd[l], .62
            elif n in ("calca" + l, "perna" + l, "bainha" + l): o, d, g = J["coxa" + l], np.array([0, 0, -1.]), .75
            elif n == "mao" + l: o, d, g = J["mao" + l], s.dd[l], .45
            else: continue
            u = (v - o) @ d; r = v - o - np.outer(u, d); L_ = .30; b = np.exp(-((u / L_ - .42) / .42) ** 2) if g > .5 else 1.0; return v + r * (k * g * (.35 + .75 * b))[:, None] if g > .5 else v + r * k * g
        return v
    def pele(s, p, forma=None):
        v0 = s.infla(p) if forma is None else forma; G = np.tensordot(p["w_"], s.G[p["o"]], 1); v = np.einsum("nij,nj->ni", G[:, :, :3], v0) + G[:, :, 3]
        if "tubo" in p:                                                      # pano junta em pregas do lado de dentro da dobra
            a, dentro, c = s.dobra[p["tubo"]]
            if a > .25 and PREGA[0]:
                r = v - c; d = np.linalg.norm(r, axis=1); k = np.exp(-(d / .075) ** 2) * min(a, 2.2) * .5; lado = r @ dentro; eixo = v0 @ (s.dd[p["tubo"][0]] if p["tubo"][1] == "braco" else -Z)
                q = np.sin(eixo * 330) * .0042 + np.sin(eixo * 210 + 1) * .002; c0 = v - (r - np.outer(r @ dentro, dentro)); n_ = r / (d[:, None] + 1e-6); v = v + n_ * (k * q * np.clip(.35 + lado / .05, 0, 1.2))[:, None]
        return v
def mola(K, t, f=2.6, z=.62, r=-.35, passo=1 / 120):                         # segue os alvos com massa: r<0 recua antes de ir (antecipacao), z<1 passa do ponto e assenta
    K = sorted(K, key=lambda k: k[0]); V = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in K]); tk = np.array([k[0] for k in K]); k1, k2, k3 = z / (np.pi * f), 1 / (2 * np.pi * f) ** 2, r * z / (2 * np.pi * f); N = int(np.ceil(max(t) / passo)) + 2; y = V[0].copy(); yd = y * 0; xa = V[0]; S = np.zeros((N, V.shape[1]))
    for i in range(N):
        a = i * passo; j = max(0, np.searchsorted(tk, a, "right") - 1); x = V[j]
        if j > 0:
            rp = K[j][2] if len(K[j]) > 2 else .10; u = min(1, (a - tk[j]) / rp); u = u * u * (3 - 2 * u); x = V[j - 1] * (1 - u) + x * u
        xd = (x - xa) / passo; xa = x; k2s = max(k2, 1.1 * (passo * passo / 4 + passo * k1 / 2)); y = y + passo * yd; yd = yd + passo * (x + k3 * xd - y - k1 * yd) / k2s; S[i] = y
    q = np.asarray(t) / passo; i = np.clip(q.astype(int), 0, N - 2); u = (q - i)[:, None]; return S[i] * (1 - u) + S[i + 1] * u
