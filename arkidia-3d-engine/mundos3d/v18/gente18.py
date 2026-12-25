"""Moradores-comida da V1.8, sobre o mesmo corpo aprovado. blender -b -P gente18.py -- SAIDA NOME...
Cabeca nova = funcao em CABECAS; o rosto (olhos, boca, piscada) e o mesmo de todo mundo. Tons mais apagados que o heroi."""
import os, sys, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v17"]
import gente17 as G
from gente17 import *
E = G.ELENCO; f_ = lambda pele, casaco, calca, sapato, cab, *x, cabc="8A6A4E", olho=1.0: dict(pele=pele, casaco=casaco, calca=calca, sapato=sapato, x=["=" + cab, *x, "mao"], cabc=cabc, olho=olho)
NOVOS = {"ALFACE": f_("CFE0A8", "7D9C8C", "5B6470", "4A4A50", "alface", "suspensorio", cabc="6E9A48"), "PAO": f_("EBCB98", "8C6F9C", "5A5468", "4A3E3A", "pao", "avental", cabc="A5672F"), "COGUMELO": f_("EADCC6", "6F86A6", "4E5262", "3E3A3C", "cogumelo", "listra", cabc="A8483C"),
         "BROCOLIS": f_("B9CF86", "B07A62", "56606C", "4A4448", "brocolis", "bolsa", cabc="4E8646"), "CENOURA": f_("DB8D50", "5F8E92", "57565E", "3C3A40", "cenoura", "suspensorio", cabc="5E9A4C"), "TOMATE": f_("CC6654", "86936E", "5C5664", "44403E", "tomate", "avental", cabc="5E8E46"), "QUEIJO": f_("DDB565", "7C6E9A", "4F5566", "413C42", "queijo", "listra", cabc="A8483C"), "UVA": f_("A98AC0", "7E9A78", "565A66", "413E46", "uva", "babador", cabc="6E4C90")}
E.update(NOVOS); TB = lambda p: K.rigido(p, "cabeca"); C0 = Z0 + .0


def gira(H, fx, fy=None, z0=C0, n=48, m=26, dy=0):
    """Cabeca de revolucao: fx(u) raio em x, fy(u) raio em y, u 0..1 de baixo para cima."""
    fy = fy or (lambda u: fx(u) * .96); an = np.arange(n) * 2 * np.pi / n; L = np.array([(fx(u) * np.cos(b), dy + fy(u) * np.sin(b), z0 + H * u) for u in (1 - np.cos(np.linspace(0, np.pi, m))) / 2 for b in an])
    return L, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]


ovo = lambda u: .214 * np.sin(np.arccos(np.clip(1 - 2 * u, -1, 1))) * (1 + .10 * (1 - 2 * u))


def folha(a, z0, comp, larg, abre, cai, onda, sem=0, nu=16, nv=17):
    """Folha crespa: nasce no angulo a, sobe, abre e cai. Duas faces."""
    P = []; r = np.array([np.cos(a), np.sin(a), 0]); t = np.array([-np.sin(a), np.cos(a), 0])
    for i in range(nu):
        u = i / (nu - 1); c = r * (.10 + abre * u ** 1.3) + np.array([0, 0, z0 + comp * (u - cai * u ** 3)]); w = larg * (.30 + 1.25 * u ** .55 * max(0, 1 - max(0, u - .72) / .30) ** .42)
        for j in range(nv): v = 2 * j / (nv - 1) - 1; fr = onda * abs(v) ** 1.5 * (.3 + u) * np.sin(v * 9 + u * 11 + sem) + onda * 1.1 * u ** 4 * np.sin(v * 13 + sem); P.append(c + t * v * w * .5 + r * (fr - .05 * v * v * larg * 4 * (1 - u)) + np.array([0, 0, fr * .7]))
    P = np.array(P); F = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]; k = len(P); v = np.abs(np.tile(np.linspace(-1, 1, nv), nu)); u = np.repeat(np.linspace(0, 1, nu), nv)
    n = np.cross(P[nv] - P[0], P[1] - P[0]); n = n / (np.linalg.norm(n) + 1e-9) * .004; return np.concatenate([P, P + n]), F + [tuple(q + k for q in f[::-1]) for f in F], np.tile(np.clip(.30 + .75 * v + .35 * u, 0, 1), 2)


def bolas(por, L, cor_, mat="m16_comida", n=10):
    for i, (p, r) in enumerate(L): v, F = gira(2 * r, lambda u: r * np.sin(np.arccos(np.clip(1 - 2 * u, -1, 1))), lambda u: r * np.sin(np.arccos(np.clip(1 - 2 * u, -1, 1))), 0, n, 8); por((v + np.array(p) - [0, 0, r], F), cor_[i % len(cor_)], mat, TB)


def cabeca(q, f, por):
    pele = f["pele"]; c = f["cabc"]
    if q == "alface":
        por(gira(.47, ovo), pele, "rosto5", TB); a0, b0 = hx("EEF2C0"), hx("8FC24C"); s = 0
        for n, z0, comp, larg, ab, cai, on in ((7, .20, .27, .27, .19, .42, .026), (6, .28, .31, .26, .15, .26, .030), (5, .33, .36, .24, .08, .10, .030)):
            for i in range(n):
                a = np.pi / 2 + (i + .5 * (n % 2)) * 2 * np.pi / n + s
                if z0 < .32 and np.sin(a) < -.45: continue                    # frente livre: rosto a mostra
                v, F, w = folha(a, C0 + z0, comp, larg, ab, cai, on, i * 2.1 + n); por((v, F), a0 * (1 - w[:, None]) + b0 * w[:, None], "m16_comida", TB)
            s += .4
    if q == "pao":
        a = np.linspace(0, 2 * np.pi, 56, False); X = .222 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .55; Y = .20 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .60; X = X * (1 + .16 * np.clip((Y - .03) / .12, 0, 1)); Y = Y + .035 * np.clip((Y - .05) / .1, 0, 1) * (np.abs(X) > .06); n = 56; V_ = []
        for k, y in ((.02, -.175), (.6, -.183), (.93, -.180), (1.0, -.160), (1.0, .160), (.93, .180), (.6, .183), (.02, .175)): V_ += [(x * k, y, C0 + .225 + z * k) for x, z in zip(X, Y)]
        por((np.array(V_), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(7) for j in range(n)]), pele, "rosto5", TB)
        for y in np.linspace(-.150, .150, 7): por(tubo([(x * 1.00, y, C0 + .225 + z * 1.00) for x, z in zip(np.r_[X, X[:1]], np.r_[Y, Y[:1]])], .034, 8)[:2], hx(c) * (.9 + .1 * np.cos(y * 30)), "m16_casca", TB)
        por(bloco(.13, .10, C0 + .455, C0 + .50, .018, 3, (.02, -.03)), "F0D27A", "m16_plastico", TB)                                                              # manteiga derretendo
    if q == "cogumelo":
        por(gira(.44, lambda u: .205 * min(1, (max(u, 0) * 9) ** .5) * (1 - .12 * u) * (1 if u < .97 else .3)), pele, "rosto5", TB); H = .27; v, F = gira(H, lambda u: .345 * (max(0, 1 - u) ** .55 if u > .12 else .60 + .40 * (u / .12) ** .5 * .93), None, C0 + .30, 48, 26); por((v, F), c, "m16_casca", TB)
        P = []; r = np.random.default_rng(2)
        for i in range(15): a = i * 2.4; u = .22 + .70 * (i / 15); R = .345 * (1 - u) ** .55; P.append(((R * np.cos(a), R * .96 * np.sin(a), C0 + .30 + H * u), .022 + .018 * r.random()))
        bolas(por, P, ["EADCC6"])
    if q == "brocolis":
        por(gira(.46, lambda u: .200 * min(1, (max(u, 0) * 8) ** .5) * (1 - .06 * u) * (1 if u < .97 else .4)), pele, "rosto5", TB); P = []; r = np.random.default_rng(4)
        for i in range(70):
            k = np.sqrt((i + .5) / 70); a = i * 2.39996; p = np.array([.235 * k * np.cos(a), .225 * k * np.sin(a) + .01, C0 + .40 + .20 * np.sqrt(1 - .92 * k * k)]); p[2] -= .07 * (k > .8) * (np.sin(a) > -.35); P.append((p, .062 + .026 * r.random()))
        bolas(por, P, [c, "5E9650", "42763E"])
    if q == "cenoura":
        v, F = gira(.56, lambda u: (.09 + .150 * min(1, u * 2.2) ** .75) * min(1, (max(u, 0) * 14) ** .5) * (1 if u < .93 else (max(0, 1 - u) / .07) ** .5)); por((v, F), pele, "rosto5", TB)
        for u, a0, a1 in ((.86, -2.6, -1.9), (.80, -.9, -.3), (.14, -1.9, -1.1), (.72, .4, 1.6), (.5, 1.2, 2.4)): R = .09 + .150 * min(1, u * 2.2) ** .75; por(tubo([(R * 1.0 * np.cos(a), R * .96 * np.sin(a), C0 + .56 * u) for a in np.linspace(a0, a1, 8)], .0065, 6)[:2], "A85F2C", "pano17", TB)
        for i in range(11): a = i * 2.4; por(tubo(curva((.02 * np.cos(a), .02 * np.sin(a), C0 + .53), (.07 * np.cos(a), .07 * np.sin(a), C0 + .74), (.17 * np.cos(a), .17 * np.sin(a), C0 + .80 + .06 * (i % 3))), [.020, .022, .026, .030, .033, .033, .028, .018, .004], 8)[:2], ("5E9A4C", "78B05C")[i % 2], "m16_cabelo", TB)
    if q == "tomate":
        v, F = gira(.40, lambda u: .262 * (max(0, 1 - (2 * u - 1) ** 2)) ** .42, lambda u: .235 * (max(0, 1 - (2 * u - 1) ** 2)) ** .42, C0, 60); an = np.arctan2(v[:, 1], v[:, 0]); k = 1 + .035 * np.cos(an * 6) * np.clip((v[:, 2] - C0 - .22) / .18, 0, 1); v[:, 0] *= k; v[:, 1] *= k; por((v, F), pele, "rosto5", TB)
        for i in range(6): a = i * np.pi / 3 + .3; por(mecha((0, 0, C0 + .395), (.11 * np.cos(a), .11 * np.sin(a), C0 + .455), (.225 * np.cos(a), .215 * np.sin(a), C0 + .385), .046), c, "m16_cabelo", TB)
        por(tubo(curva((0, 0, C0 + .40), (.0, .0, C0 + .49), (.05, 0, C0 + .53)), .022, 8)[:2], "6E8A4A", "m16_cabelo", TB)
    if q == "queijo":
        v, F = bloco(.42, .385, C0, C0 + .40, .035, 20); v = v.copy(); t = np.clip((v[:, 2] - C0) / .40, 0, 1); v[:, 2] += (v[:, 0] / .42 + .5) * .13 * t; por((v, F), pele, "rosto5", TB)
        for x, y, z, r in ((-.155, -.192, .335, .030), (.165, -.192, .40, .026), (.170, -.192, .055, .024), (-.212, .06, .22, .050), (-.212, -.08, .11, .030), (.212, .03, .30, .055), (.212, .10, .12, .034)): v, F = gira(2 * r, lambda u: r * np.sin(np.arccos(np.clip(1 - 2 * u, -1, 1))), None, 0, 16, 8); v = v * ([1, .22, 1] if abs(y) > .19 else [.22, 1, 1]) + [x, y, C0 + z - r]; por((v, F), "B98A38", "pano17", TB)
        v, F = bloco(.445, .41, C0 + .385, C0 + .43, .018, 10); v = v.copy(); v[:, 2] += (v[:, 0] / .42 + .5) * .13; por((v, F), c, "m16_casca", TB)
        for i in range(3): v, F = bloco(.05, .05, 0, .10, .012, 3); por((v + [.13 - i * .10, -.02, C0 + .52 - i * .03], F), ("7D9C8C", "D8C8A0", "7D9C8C")[i], "pano17", TB)
    if q == "uva":
        por(gira(.46, ovo), pele, "rosto5", TB); P = []
        for i in range(46):
            k = np.sqrt((i + .5) / 46); a = i * 2.39996; p = np.array([.215 * k * np.cos(a), .205 * k * np.sin(a) + .015, C0 + .37 + .17 * np.sqrt(1 - .9 * k * k)]); p[2] -= (.13 if i % 2 else .05) * (k > .72) * (np.sin(a) > -.45); P.append((p, .056))
        bolas(por, P, [c, "7E5AA2", "5E3E80"], "m16_casca"); por(tubo(curva((0, 0, C0 + .56), (.0, .0, C0 + .66), (.07, 0, C0 + .69)), .016, 8)[:2], "7A6A3E", "m16_cabelo", TB); v, F, w = folha(.5, C0 + .53, .10, .20, .16, .4, .010, 2); por((v, F), "6E9A50", "m16_comida", TB)


velha = G.veste; G.veste = lambda n, f, por: cabeca(n[1:], f, por) if n[0] == "=" else velha(n, f, por)
antiga = G.gente


def gente(nome):
    f = E[nome]
    if f["x"][0][0] != "=": return antiga(nome)
    guarda, G.cranio = G.cranio, lambda *a: (np.zeros((3, 3)) + [[0, 0, C0 + .1], [.001, 0, C0 + .1], [0, .001, C0 + .1]], [(0, 1, 2)])      # o cranio padrao sai; entra a comida
    S = antiga(nome); G.cranio = guarda; return S


K.ator = lambda n, f, d=1.0: gente(n)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=G5.ESC, iris="4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
