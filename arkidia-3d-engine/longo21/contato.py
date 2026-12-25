"""Contato do motor longo V2.1: acha onde um corpo encosta no outro, amassa os dois lados (planos para corpo com corpo, esferas para mao e braco) e reprova contato
fundo demais ou mao longe do corpo, tudo em numeros antes de desenhar. Serve para gente com gente, gente com bicho e gente com objeto."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cao import *
MOLE = {"cab": .55, "tor": .75, "cao": 1.0}                    # quem e mais mole cede mais


def bolas(at, j):
    """volumes do corpo: nome -> (centro, raio, moleza)"""
    if at.tipo == "coisa": return j["bolas"]
    if at.tipo == "cao":
        E = j["esc"]; H = j["cab"][1] / E; o = j["cab"][0]; c, Q = j["esp"][4]; Q = Q / E
        r = {"cab": (o + H @ V(0, -.012, .020) * E, .152 * E, .9), "foc": (o + H @ V(0, -.045, .150) * E, .070 * E, .5), "pesc": (c * .45 + o * .55 - Q[:, 1] * .02 * E, .108 * E, 1.0), "peito": (c + Q @ V(0, -.02, .05) * E, .128 * E, .9)}
        for i in (0, 1, 2, 3): r[f"cor{i}"] = (j["esp"][i][0], .125 * E, .9)
        return r
    L = at.c["larg"]; r = {"cab": (j["cab"][0], at.c["cab"], .6)}
    for i in (1, 3, 5): p, q = j["esp"][i]; r[f"tor{i}"] = (p, .150 * L, 1.0)
    return r


def bracos(j):                                                  # mao e antebraco: [ponto, raio]
    r = []
    for i in (0, 1): r += [(j["palma"][i], .040), (j["cot"][i] * .45 + j["pul"][i] * .55, .046), (j["cot"][i], .050)]
    return r


def marca(tudo, dono=None, vistos=None, folga=.10):
    """tudo: nome -> (ator, quadros). Escreve em cada quadro am/pl (corpo) e amc/plc (rosto). Devolve avisos."""
    erro = {}; nomes = list(tudo); n = len(next(iter(tudo.values()))[1])
    for i in range(n):
        ok = [k for k in nomes if vistos is None or vistos[k](tudo[k][1][i]["_t"])]; B = {k: bolas(tudo[k][0], tudo[k][1][i]["_j"]) for k in ok}; t = tudo[ok[0]][1][i]["_t"] if ok else 0; sai = {k: dict(am=[], pl=[], amc=[], plc=[]) for k in ok}
        for x, a in enumerate(ok):
            for b in ok[x + 1:]:
                for na, (ca, ra, ma) in B[a].items():
                    for nb, (cb, rb, mb) in B[b].items():
                        d = cb - ca; D = np.linalg.norm(d); fundo = ra + rb - D
                        if fundo <= -.004 or D < 1e-4: continue
                        u = d / D; ka = ma / max(1e-6, ma + mb); oa = ra - fundo * ka; ob = rb - fundo * (1 - ka)
                        lim = .34 * min(ra, rb)
                        if fundo > lim and not (na[:3] in ("tor", "cor", "pei", "pes") and nb[:3] in ("tor", "cor", "pei", "pes")): erro.setdefault((a, na, b, nb), []).append((t, fundo))
                        for k, c, r, o, v, nm in ((a, ca, ra, oa, u, na), (b, cb, rb, ob, -u, nb)):
                            p = [*map(float, c), r * 1.35, *map(float, v), float(o)]; sai[k]["plc" if nm == "cab" and tudo[k][0].tipo not in ("cao", "coisa") else "pl"].append((fundo, p))
        for a in ok:
            if tudo[a][0].tipo in ("cao", "coisa"): continue
            for p, r in bracos(tudo[a][1][i]["_j"]):
                for b in ok:
                    if b == a: continue
                    for nm, (c, R, m) in B[b].items():
                        D = np.linalg.norm(p - c)
                        if D < R + r: sai[b]["amc" if nm == "cab" and tudo[b][0].tipo not in ("cao", "coisa") else "am"].append((R + r - D, [*map(float, p), r]))
        for k in ok:
            q = tudo[k][1][i]
            for ch, mx in (("pl", 6), ("plc", 6), ("am", 12), ("amc", 12)):
                v = sorted(sai[k][ch], key=lambda z: -z[0]); u = []
                for _, z in v:
                    if z not in u: u.append(z)
                if u: q[ch] = [[round(y, 4) for y in z] for z in u[:mx]]
    return [f"{l[0][0]:.2f}-{l[-1][0]:.2f}s {k[0]}.{k[1]} x {k[2]}.{k[3]} afunda ate {max(x[1] for x in l) * 100:.0f} cm" for k, l in erro.items() if len(l) > 2]


def raiz(at, t, d): return rot(yaw=float(at.val("ang", t))).T @ un(V(*d))
def palma(at, t, l, alvo, normal, dedos, dur=.3, forma="aberta", est="macio", cot=None):      # palma encostada: alvo = ponto da superficie
    t, dur = at.no_corte(t, dur); n, d = un(V(*normal)), un(V(*dedos)); d = un(d - n * d.dot(n)); at.mao(t, l, V(*alvo) + n * .030 - d * .05, dur, forma, raiz(at, t + dur, d), raiz(at, t + dur, n), True, cot, est)


def na_bola(b, dire): c, r, _ = b; u = un(V(*dire)); return c + u * r, u


def encosta(a, na, b, nb, t, fundo=.03, eixo=(1, 0, 0), passos=6):
    """leva o corpo de A (canal pos) pelo eixo (que aponta de A para B) ate a bola na afundar `fundo` na bola nb de B; devolve a posicao nova. Ja conta o tronco que se inclina para a mao chegar"""
    guarda = list(a.k["pos"]); u = un(V(*eixo)); p = a.val("pos", t).copy(); cb, rb, _ = bolas(b, b.resolve(t))[nb]
    for _ in range(passos):
        a.crua(t - 2e-5, {"pos": p}); ca, ra, _ = bolas(a, a.resolve(t))[na]; d = cb - ca; k = d @ u; r2 = (d - u * k) @ (d - u * k); p = p + u * (k - math.sqrt(max(0, (ra + rb - fundo) ** 2 - r2)))
    a.k["pos"] = guarda; return p


def gruda(at, t0, t1, l, fn, dur=.35, forma="aberta", cot=None, fps=24, folga=.030, est="macio"):
    """mao chega em `dur` e fica presa numa superficie que se mexe: fn(t) -> (ponto da superficie, normal para fora, direcao dos dedos)"""
    def alvo(t): a, n, d = fn(t); n = un(V(*n)); d = un(V(*d)); d = un(d - n * d.dot(n)); return V(*a) + n * folga - d * .05, raiz(at, t, d), raiz(at, t, n)
    w, d, n = alvo(t0); at.mao(t0 - dur, l, w, dur, forma, d, n, True, cot, est); C = ("m" + l + "W", "d" + l, "n" + l); depois = {c: [q for q in at.k[c] if q[0] > t1 + 1e-6] for c in C}
    for c in C: at.k[c] = [q for q in at.k[c] if q[0] <= t0 + 1e-6]
    for i in range(1, round((t1 - t0) * fps) + 1):
        t = min(t1, t0 + i / fps)
        for c, v in zip(C, alvo(t)): at.k[c].append((t, np.array(v, float), "reto"))
    for c in C: at.k[c] += depois[c]


def zoom(at, t0, t1, l="d", p=(-.12, .96, .36), abre=True, antes=.3):
    """assinatura do poder: polegar e indicador abrem (cresce) ou fecham (diminui), com preparo"""
    F, A = [.72, .62, .95, .98, 0], [.02, .0, .95, .98, 1.0]; a, b = (F, A) if abre else (A, F); s = -1 if l == "d" else 1
    at.mao(t0 - antes, l, list(p), antes * .9, a, [.12, .80, .55], [s * .2, .5, -.8], cot=[s * .8, -.6, -.1]); at.faz(t0, t1 - t0, {"f" + l: b}); return at
