"""TESTE 4 (15 s): O ULTIMO PASTEL. Cobica, fingimento, maos sorrateiras, a sombra enorme na parede... e quem leva o pastel e um pombo."""
from estudio2 import *; from corpo2 import eu; from atua2 import sua
from gente2 import loft, fio, curva
MX, MY, MZ = 3.05, .74, .666
def pombo():
    P = []; X, Y, Z = np.eye(3); cz = hx("8E97A3")
    x, r = curva([0, .1, .3, .55, .8, 1], np.array([[.002], [.022], [.046], [.050], [.030], [.010]]), 26); yy = np.interp(x, [0, 1], [-.070, .125]); zz = np.interp(x, [0, .3, .6, 1], [.098, .085, .078, .070]); v, F = loft(np.c_[yy * 0, yy, zz], r[:, 0], r[:, 0] * .95, (X, Z), 26, 2.1); k = np.clip((-.02 - v[:, 1]) / .05, 0, 1)[:, None]; P.append(("corpo", v, F, cz * (1 - k) + k * hx("3F7F74")))
    q = np.linspace(.02, np.pi - .02, 14); v, F = loft(np.c_[q * 0, -.078 - .028 * -np.cos(q) * -1, .150 + q * 0], .0265 * np.sin(q), .0265 * np.sin(q), (X, Z), 20, 2); P.append(("cab", v, F, hx("5F6D7E"))); v, F = fio([(0, -.050, .092), (0, -.066, .122), (0, -.076, .150)], [.034, .027, .021], 14, 16, 1); P.append(("cabp", v, F, hx("4F8F6E")))
    v, F = fio([(0, -.100, .150), (0, -.115, .146), (0, -.128, .138)], [.0085, .0065, .002], 10, 10, .8); P.append(("cabbico", v, F, hx("3A3532")))
    for g in (1, -1): q = np.linspace(.02, np.pi - .02, 9); v, F = loft(np.c_[g * (.0205 - .005 * np.cos(q)), q * 0 - .086, q * 0 + .156], .0088 * np.sin(q), .0088 * np.sin(q), (Y, Z), 16, 2); P.append(("cabolho", v, F, hx("E87A22"))); v, F = loft(np.c_[g * (.0235 - .004 * np.cos(q)), q * 0 - .087, q * 0 + .156], .0048 * np.sin(q), .0048 * np.sin(q), (Y, Z), 14, 2); P.append(("cabolho2", v, F, hx("0A0808")))
    for g in (1, -1):
        n = 24; u = np.linspace(0, 1, n); V = np.concatenate([np.c_[g * (.046 + .004 * np.sin(np.pi * w)) * np.ones(n), -.045 + .165 * u, .118 - .055 * w * np.sin(np.pi * np.clip(u * .85 + .10, 0, 1)) - .035 * u] for w in np.linspace(0, 1, 8)]); FF = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(7) for j in range(n - 1)]; P.append(("asa" + ("E" if g > 0 else "D"), V, FF, np.where((np.abs(V[:, 1] - .045) < .008)[:, None] | (np.abs(V[:, 1] - .080) < .008)[:, None], hx("2D3036"), hx("A9B1BB"))))
        P.append(("perna" + ("E" if g > 0 else "D"), *fio([(g * .018, .010, .050), (g * .018, .014, .022), (g * .018, .004, .004)], [.0052, .0042], 10, 8, 1), hx("D9566A"))); [P.append(("perna" + ("E" if g > 0 else "D"), *fio([(g * .018, .004, .004), (g * .018 + a, -.022, .003)], [.0036, .0022], 8, 6, 1), hx("D9566A"))) for a in (-.012, 0, .012)]
    v, F = loft(np.c_[np.zeros(8), np.linspace(.095, .175, 8), np.linspace(.074, .058, 8)], np.linspace(.024, .034, 8), np.full(8, .0045), (X, Z), 16, 3); P.append(("rabo", v, F, hx("4A515C"))); return P
class Pombo:
    def __init__(s, sombra=None): s.p = pombo(); s.o = []; s.m = sombra
    def poe(s, pos, g, cab=(0, 0, 0), baixa=0, asa=0, bate=0, corpo=0, esc=1., plano=None):   # cab = angulos ; asa 0 fechada, 1 aberta
        G = eu([corpo, g, 0]); piv = np.array([0, -.052, .100]); C = eu([baixa * 95 + cab[0], cab[1], cab[2]])
        for i, (n, v, F, c) in enumerate(s.p):
            v = v.copy()
            if n[:3] == "cab": v = (v - piv) @ C.T + piv + [0, -.012 * baixa, -.018 * baixa]
            if n[:3] == "asa" and asa > .01: sg = 1 if n[3] == "E" else -1; w = np.clip((.118 - v[:, 2]) / .07, 0, 1); ab = np.array([sg * .045, -.01, .115]); esp = np.c_[sg * (.045 + .24 * w), v[:, 1] * (1 + .5 * w) - .02 - .03 * w, .118 + .015 * np.sin(w * 3)]; a = bate * (.55 + .45 * w); r = esp - ab; e = np.c_[r[:, 0] * np.cos(a), r[:, 1], r[:, 2] + np.abs(r[:, 0]) * np.sin(a)] + ab; v = v * (1 - asa) + e * asa
            v = (v * esc) @ G.T + pos
            if plano is not None: v[:, 1] = plano - .0005 * i
            if len(s.o) <= i: s.o.append(objeto("pb" + n, v, F, s.m or MAT["pano"], c))
            else: encha(s.o[i], v, F, c)
            s.o[i].hide_render = False
        s.G, s.C, s.pos = G, C, np.asarray(pos); b = (np.array([0, -.124, .139]) - piv) @ C.T + piv + [0, -.012 * baixa, -.018 * baixa]; return (b * esc) @ G.T + pos
    def some(s): [setattr(o, "hide_render", True) for o in s.o]
def pastel():
    n, m = 48, 14; th = np.linspace(0, np.pi, n); V = []
    for lado in (1, -1):
        for i in range(m): w = i / (m - 1); r = 1 - .22 * w ** 1.6 - .78 * max(0, (w - .3) / .7); b = .021 * np.clip(np.sin(th) / .30, 0, 1) ** .5 * np.sin(np.pi * min(1, w * 1.05)) ** .7 * (1 + .12 * np.sin(th * 5 + 1) + .08 * np.sin(th * 11)); cr = .0035 * np.cos(th * 34) * (w < .12); V.append(np.c_[np.cos(th) * .085 * r, -(np.sin(th) * .070 * r - .025), lado * (b + .002) + cr])
    F = []
    for q in (0, 1): F += [tuple((q * m + i + a) * n + j + c for a, c in ((0, 0), (0, 1), (1, 1), (1, 0))) for i in range(m - 1) for j in range(n - 1)]
    V = np.concatenate(V); C = hx("DC9A43") * (1 + .25 * np.sin(V[:, 0] * 160 + 2) * np.sin(V[:, 1] * 190))[:, None]; o = objeto("pastel", V, F, MAT["massa"], C); return lambda c, M: encha(o, V @ np.asarray(M).T + c, F, C, V)
