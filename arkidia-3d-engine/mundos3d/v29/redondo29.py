"""Corpo redondo V2.9: o redondo27.py (intocado) lido e ajustado em memoria. Cabelo = UM volume continuo, ombro que nasce do pescoco, manga justa, pescoco sem fresta, nariz menor."""
import os
import numpy as np
A29 = os.path.dirname(os.path.abspath(__file__)); fonte = open(A29 + "/../v27/redondo27.py").read()
def troca(a, b, n=1):
    global fonte
    assert fonte.count(a) == n, (a[:70], fonte.count(a)); fonte = fonte.replace(a, b)
# ombro: o tronco desce em rampa ate o braco, sem prateleira
troca("[1.06, .358, .205], [1.13, .372, .188], [1.175, .335, .168], [1.215, .225, .145], [1.245, .13, .115], [1.29, .105, .10], [1.32, .10, .095]", "[1.04, .324, .206], [1.09, .312, .194], [1.13, .284, .178], [1.165, .236, .162], [1.20, .178, .142], [1.23, .136, .122], [1.26, .118, .110], [1.36, .114, .108]")
# manga da camisa: justa, nasce dentro do tronco
troca("[(zu - .175, .116), (zu - .15, .122), (zu - .05, .126), (zu + .01, .112), (zu + .050, .074), (zu + .068, .01)]", "[(zu - .200, .100), (zu - .18, .104), (zu - .08, .102), (zu - .01, .093), (zu + .030, .066), (zu + .048, .01)]")
troca(".119 * np.cos(u), .119 * np.sin(u), zu - .165)", ".102 * np.cos(u), .102 * np.sin(u), zu - .192)"); troca("], .012, 8)[:2]; por((K.abre(an[0], l), an[1]), gola, \"pano17\", W)", "], .008, 8)[:2]; por((K.abre(an[0], l), an[1]), gola, \"pano17\", W)") if fonte.count("], .012, 8)[:2]; por((K.abre(an[0], l), an[1]), gola, \"pano17\", W)") == 1 else None
troca("(zu - .28, .092), (zu - .08, .114), (zu + .01, .106), (zu + .055, .070), (zu + .072, .01)", "(zu - .28, .084), (zu - .08, .098), (zu - .01, .091), (zu + .030, .066), (zu + .048, .01)")
troca("(zu - .08, .090), (zu + .0, .085), (zu + .040, .050), (zu + .055, .01)", "(zu - .08, .082), (zu + .0, .072), (zu + .030, .044), (zu + .042, .01)")
troca("x = ox - s * .045\n        bra", "x = ox - s * .080\n        bra"); troca("x = J[\"uarm\" + l][0] - s * .045", "x = J[\"uarm\" + l][0] - s * .080")
troca("W = dobra(l, False); x = ox", "W = junta29(l); x = ox")
# pescoco: vai ate dentro da cabeca e estica entre os dois
troca("tronco(.004, 1.235, 1.31, m=10); por((v, F), f[\"pele\"], \"pele15\", lambda p: K.rigido(p, \"torso\"))", "tronco(-.004, 1.215, 1.36, m=16); por((v, F), f[\"pele\"], \"pele15\", pescoco29)")
troca("(.150 * np.cos(u), .128 * np.sin(u) - .008, 1.228 + .018 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 41)], .024, 10)", "((suave(1.222, 1) + .003) * np.cos(u), (suave(1.222, 2) + .003) * np.sin(u), 1.222 + .012 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 41)], .019, 10)")
# rosto: nariz menor, orelha de uma peca so
troca("ng = f.get(\"nariz\", 1.0)", "ng = .74 * f.get(\"nariz\", 1.0)")
troca("; por(bola((s * (HX * .985 + .014), .000, Z0 + .235), .020, .028, .040), nz, \"pele15\", TB)", "")
troca("(HX * raio(.80) * 1.03 * np.cos(u), HY * raio(.80) * 1.03 * np.sin(u), Z0 + .425)", "((HX * raio(.76) + .030) * np.cos(u), (HY * raio(.76) + .030) * np.sin(u), Z0 + .392)"); troca("], .026, 10)[:2], a[0], \"pano17\", TB)", "], .021, 10)[:2], a[0], \"pano17\", TB)")
troca("por(tubo([(-.13, -.10, 1.235), (-.10, y(-.10, 1.15), 1.15), (0, y(0, 1.05) - .01, 1.05), (.10, y(.10, 1.15), 1.15), (.13, -.10, 1.235)], .0085, 6)", "por(tubo([(.105 * u, y(.105 * u, 1.05 + .160 * abs(u) ** 1.4) - .006, 1.05 + .160 * abs(u) ** 1.4) for u in np.linspace(-1, 1, 25)], .0085, 6)")
troca("hx(f[\"calca\"] if terno else short), hx(cor_)); por(", "hx(f[\"calca\"] if terno else short), hx(cor_)); c = np.where((z > 1.222)[:, None], hx(f[\"pele\"]), c); por(")
exec(compile(fonte, "redondo29", "exec"))


def junta29(l):                                                             # cotovelo dobra num trecho maior; o alto do ombro cede um pouco ao tronco
    o = K.OSSOS.index("torso")
    def w(p):
        W = np.zeros((len(p), len(K.OSSOS))); t, _ = K.eixo(p, l, False); K.tenda(W, K.sm(.23 - .088, .23 + .088, t), "uarm" + l, "cotov" + l, "farm" + l); k = .45 * (1 - K.sm(-.045, .055, t)); W *= (1 - k)[:, None]; W[:, o] += k; return W
    return w
def pescoco29(p): W = np.zeros((len(p), len(K.OSSOS))); k = K.sm(1.235, 1.33, p[:, 2]); W[:, K.OSSOS.index("cabeca")] = k; W[:, K.OSSOS.index("torso")] = 1 - k; return W


def volume(por, c, casca, linha, grosso, T, n=88, m=40, mat="m16_cabelo"):
    """Cabelo numa malha so. casca(w, h) -> ponto da cabeca (h 0..1 da raiz ao topo); linha(w) -> altura da raiz; grosso(w, t) -> espessura. A borda nasce colada e engorda, como massa de modelar."""
    P = []; a = np.arange(n) * 2 * np.pi / n
    for t in np.linspace(0, 1, m):
        for w in a: e = grosso(w, t) * np.sqrt(min(1, .02 + t * 5.5)); x, y, z = casca(w, linha(w), t); k = np.hypot(x, y) + 1e-6; q = np.sin(t * np.pi / 2); d = np.sqrt(max(0, 1 - q ** 2.4)); P.append((x + e * d * np.cos(w), y + e * d * np.sin(w), z + e * q ** 1.6))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple((m - 1) * n + j for j in range(n))]; P = np.array(P); c = hx(c) if isinstance(c, str) else c
    g = np.array([grosso(w, t) for t in np.linspace(0, 1, m) for w in a]); g = (g - g.min()) / (np.ptp(g) + 1e-6); por((P, F), np.clip(c * (.80 + .42 * g[:, None]), 0, 1), mat, T)     # fundo da onda mais escuro: le como mecha sem peca solta
frente = lambda w: np.clip((-np.sin(w) + .15) / .85, 0, 1)
sv = lambda k: k * k * (3 - 2 * k)
def casca_redonda(w, b, t): h = b + (HH - .004 - b) * np.sin(t * np.pi / 2); r = raio(min((h + .012) / HH, .995)) * np.cos(t * np.pi / 2) ** .0 if t < 1 else .02; return HX * r * np.cos(w), HY * r * np.sin(w), Z0 + h
fecha = lambda t: 1 - min(1, t) ** 3                                          # onda some no alto: sem bico
ONDA = lambda w, t: .5 + .5 * np.cos(8 * w + 2.2 * np.sin(9.0 * t + 1.0 * np.sin(3 * w)))
LADO = .27                                                                  # raiz do lado acima da orelha
def penteado(q, c, por, casca=casca_redonda, T=TB, alto=.40, nuca=.12):
    def li(a, b, o=0, k=0):
        la = a * LADO / .40; return lambda w: (la + (a - la) * sv(frente(w)) if np.sin(w) < .10 else la + (b - la) * sv(min(1, (np.sin(w) - .10) / .55))) + o * np.cos(k * w)
    if q == "cachos": volume(por, c, casca, li(alto, nuca, .020, 8), lambda w, t: .050 + .046 * ONDA(w, t) * fecha(t) + .034 * np.sin(np.pi * min(1, t * 1.1)) + .020 * t, T)
    elif q == "curto": volume(por, c, casca, li(alto, nuca - .01, .008, 7), lambda w, t: .024 + .020 * (.5 + .5 * np.cos(7 * w + 3.0 * t)) * fecha(t) + .058 * sv(frente(w)) * np.sin(np.pi * t) ** 2 + .012 * t, T)
    elif q == "topete": volume(por, c, casca, li(alto, nuca - .02, .006, 5), lambda w, t: .028 + .105 * sv(frente(w)) * np.sin(np.pi * min(1, .25 + t * .8)) * (.80 + .20 * np.cos(5 * w + 3 * t)), T)
    elif q == "arrepiado":
        volume(por, c, casca, li(alto, nuca - .01, .010, 6), lambda w, t: .030 + (.095 * sv(frente(w)) + .045) * np.sin(np.pi * min(1, .15 + .85 * t)) * (.55 + .45 * np.cos(6 * w + 1.2 * t)), T)
    elif q == "calvo":                                                      # faixa unica de orelha a orelha pela nuca
        for r_, h in ((.066, .29),): por(tubo([(HX * raio(h / HH + .08) * 1.03 * np.cos(w), HY * raio(h / HH + .08) * 1.03 * np.sin(w), Z0 + h - .04 * np.sin(w)) for w in np.linspace(-.30, np.pi + .30, 41)], r_ * np.clip(np.sin(np.linspace(.12, np.pi - .12, 41)) ** .7, .05, 1), 18)[:2], c, "m16_cabelo", T)
