"""Elenco da V2.4 sobre o corpo aprovado: MIGUEL, MOTORISTA, SEUGERALDO, VIZINHA, PROFA e alunos. blender -b -P gente24.py -- SAIDA NOME..."""
import os, sys, json
A24 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A24 + "/../v20"]
import gente20 as G20
from gente20 import *
P_ = lambda *x, **k: dict(H(*x), manga=x[0], **k)      # camiseta: o braco e pele; a manga curta vem na peca "curta24"
E.update({"MIGUEL": P_("E8B088", "4FAE4A", "4A5C8A", "F2EDE0", "3A2418", ["curta24:3F9A3C", "raio24", "espetado24", "mao"]),
          "MOTORISTA": H("B97F58", "26386E", "1E2A50", "20222A", "2A2220", ["curto", "quepe24", "bigode17", "motorista24", "mao"]),
          "SEUGERALDO": P_("D9A684", "D8705A", "D9A684", "D9A684", "E9E6E0", ["curta24:C45C48", "polo24", "bermuda24:B8A070", "chinelo24", "careca24", "mao"]),
          "VIZINHA": P_("8A5A3E", "E0A03A", "4F7F92", "E9DCC8", "2E1E1A", ["curta24:C98A2A", "crespo24", "brinco24", "mao"]),
          "PROFA": H("E3BB9A", "7A5AA0", "3E4258", "4A3A44", "8A4A2E", ["coque17", "oculos24", "colar24", "mao"]),
          "ALUNA1": P_("F0C8A4", "E87FA0", "4F6FB0", "FFFFFF", "7A4426", ["curta24:D0648A", "longo17", "mao"]), "ALUNO2": P_("7E5238", "4F9FD8", "3E4652", "F2EDE0", "241814", ["curta24:3F86BC", "curto", "mao"]),
          "ALUNA3": P_("C99570", "F2C14E", "5A4A7A", "E8694A", "1E1614", ["curta24:D0A030", "crespo24", "mao"]), "ALUNO4": P_("F2D2B4", "E8694A", "4A5670", "F2EDE0", "C87A3A", ["curta24:C45038", "espetado24", "mao"])})
(bw, bd), (pw, pd) = M["braco"], M["perna"]


def veste24(nome, f, por):
    T = TB; tr = barra; q = nome.split(":"); n = q[0]; c = f["cabc"]; topo = Z0 + ch
    if n == "curta24":
        for l, s in (("E", 1), ("D", -1)): zb = zt - .008; v, F = bloco(bw + .034, bd + .034, zb - .235, zb + .006, .032, 8, (J["uarm" + l][0], 0)); por((K.abre(v, l, False), F), q[1], "pano17", lambda p, l=l: K.rigido(p, "uarm" + l))
        a = np.linspace(0, 2 * np.pi, 40); por(tubo([(.190 * np.cos(u), -.004 + .165 * np.sin(u), zt - .002) for u in a], .020, 8)[:2], q[1], "pano17", tr)
    elif n == "bermuda24":
        for l, s in (("E", 1), ("D", -1)): v, F = bloco(pw + .040, pd + .040, .335, .640, .030, 9, (J["coxa" + l][0], 0)); por((K.abre(v, l, True), F), q[1], "pano17", lambda p, l=l: K.rigido(p, "coxa" + l))
        por(bloco(tw + .020, td + .020, .600, .665, .02, 3), "6A4A30", "m16_madeira", tr); por(bloco(.07, .03, .612, .655, .01, 2, (0, FR - .015)), "E8C25A", "m16_metal", tr)
    elif n == "chinelo24":
        for l, s in (("E", 1), ("D", -1)):
            x = J["coxa" + l][0]; W = lambda p, l=l: K.rigido(p, "pe" + l)
            v, F = bloco(pw + .045, pd + .11, -.002, .030, .012, 3, (x, -.018)); por((K.abre(v, l, True), F), "3F7FC1", "m16_borracha", W)
            for k in (1, -1): v, F = tubo([(x + k * (pw / 2 + .004), .02, .04), (x + k * .05, -.10, .128), (x, -.155, .118)], .014, 8)[:2]; por((K.abre(v, l, True), F), "FFFFFF", "m16_borracha", W)
    elif n == "raio24":
        P = [(.02, 1.00), (-.09, .82), (-.015, .82), (-.05, .66), (.10, .87), (.02, .87), (.07, 1.00)]; k = len(P); V_ = np.array([(x, y, z) for y in (FR - .030, FR + .02) for x, z in P]); F = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]; F += [f_[::-1] for f_ in F[:2]]; por((V_, F), "FFE05A", "pano17", tr)
    elif n == "polo24":
        for s in (1, -1): v, F = bloco(.150, .035, zt - .085, zt - .005, .012, 4, (s * .085, FR - .022)); por((v, F), "F6E6D0", "pano17", tr)
        por(bloco(.055, .018, zt - .25, zt - .06, .008, 4, (0, FR - .012)), "F6E6D0", "pano17", tr); bolas(por, [((0, FR - .026, zt - .11 - .06 * i), .012) for i in range(3)], ["8A5A3A"], "m16_plastico", 8); por(bloco(tw + .018, td + .018, .80, .85, .012, 3), "F6E6D0", "pano17", tr); por(bloco(tw + .022, td + .022, .74, .765, .010, 2), "3F6FA8", "pano17", tr)
    elif n == "motorista24":
        for s in (1, -1): v, F = bloco(.14, .035, zt - .08, zt - .005, .012, 4, (s * .080, FR - .022)); por((v, F), "E8EEF6", "pano17", tr); por(bloco(.15, .020, zt - .27, zt - .16, .008, 3, (s * .135, FR - .012)), "1E2C5A", "pano17", tr); por(bloco(.17, .17, zt - .012, zt + .016, .012, 3, (s * .235, 0)), "F2C84A", "pano17", tr)
        por(bloco(.070, .024, zt - .36, zt - .05, .012, 6, (0, FR - .018)), "10183A", "pano17", tr); por(bloco(.10, .014, zt - .20, zt - .165, .006, 2, (.135, FR - .026)), "F2C84A", "m16_metal", tr)
    elif n == "quepe24":
        v, F = gira(.15, lambda u: .225 + .055 * u if u < .9 else .20, None, Z0 + ch - .055, 40, 14); por((v, F), "26386E", "pano17", T); por(gira(.05, lambda u: max(.004, .272 * (1 - u ** 2.2)), None, topo + .070, 40, 8), "2C407C", "pano17", T); a = np.linspace(0, 2 * np.pi, 41); por(tubo([(.238 * np.cos(u), .238 * np.sin(u), topo - .025) for u in a], .024, 8)[:2], "10183A", "m16_plastico", T)
        a = np.linspace(-2.55, -.59, 17); P = [(r * np.cos(u), r * 1.02 * np.sin(u), topo - .045 - z) for r, z in ((.225, 0), (.335, .035), (.335, .050), (.225, .018)) for u in a]; m = 17; F = [(i * m + j, i * m + j + 1, ((i + 1) % 4) * m + j + 1, ((i + 1) % 4) * m + j) for i in range(4) for j in range(m - 1)]; por((np.array(P), F + [f_[::-1] for f_ in F]), "10183A", "m16_plastico", T); bolas(por, [((0, -.262, topo + .035), .034)], ["F2C84A"], "m16_metal", 12)
    elif n == "espetado24":
        cabelo_base(por, c, T); r = np.random.default_rng(4)
        for i in range(20): a = -2.75 + i * .285; k = i % 3; x, y = .165 * np.cos(a), .150 * np.sin(a); por(mecha((x * .75, y * .75, topo - .03), (x * 1.05, y * 1.05, topo + .08 + .02 * k), (x * 1.55, y * 1.5 - .02, topo + .07 + .045 * k), .055), c, "m16_cabelo", T)
        for x in (-.10, 0, .09): por(mecha((x, FC + .07, topo + .0), (x + .02, FC - .04, topo + .07), (x + .07, FC - .055, topo - .02), .050), c, "m16_cabelo", T)
    elif n == "crespo24":
        cabelo_base(por, c, T, .30, .0); L_ = []
        for i in range(60): a = i * 2.4; z = (i + .5) / 60; R_ = np.sqrt(1 - (z * .98) ** 2); x, y = .235 * R_ * np.cos(a), .225 * R_ * np.sin(a) + .035; hz = Z0 + .17 + .33 * z; (y < -.08 and hz < topo - .05) or L_.append(((x, y, hz), .072))
        bolas(por, L_, [c, "3A2620"], "m16_cabelo", 9); a = np.linspace(0, np.pi, 21); por(tubo([(.255 * np.cos(u), -.02, Z0 + .20 + .30 * np.sin(u)) for u in a], .024, 8)[:2], "E8694A" if f["casaco"] != "F2C14E" else "3FA9A0", "pano17", T)
    elif n == "brinco24": [por(tubo([(s * .235, .0 + .035 * np.cos(u), Z0 + .05 + .035 * np.sin(u)) for u in np.linspace(0, 6.28, 17)], .008, 6)[:2], "F2C84A", "m16_metal", T) for s in (1, -1)]
    elif n == "oculos24":
        for s in (1, -1): por(tubo([(s * .083 + .070 * np.cos(u), FC - .014, Z0 + .195 + .058 * np.sin(u)) for u in np.linspace(0, 6.284, 25)], .009, 8)[:2], "C8443A", "m16_plastico", T); por(tubo([(s * .153, FC - .010, Z0 + .20), (s * .205, .02, Z0 + .205)], .008, 6)[:2], "C8443A", "m16_plastico", T)
        por(tubo([(-.014, FC - .016, Z0 + .20), (.014, FC - .016, Z0 + .20)], .008, 6)[:2], "C8443A", "m16_plastico", T)
    elif n == "colar24": bolas(por, [((.17 * np.sin(u), FR - .012 + .05 * (1 - np.cos(u)), zt - .02 - .10 * np.cos(u)), .020) for u in np.linspace(-1.3, 1.3, 13)], ["F6E6C8"], "m16_ceramica", 10)
    elif n == "careca24":
        for s in (1, -1):
            for i in range(5): por(mecha((s * .19, -.02 + .05 * i, Z0 + .20), (s * .245, -.02 + .05 * i, Z0 + .22), (s * (.24 + .015 * (i % 2)), .0 + .05 * i, Z0 + .10), .042), c, "m16_cabelo", T)
            por(mecha((s * .006, FC - .012, Z0 + .108), (s * .080, FC - .055, Z0 + .118), (s * .160, FC - .010, Z0 + .072), .036), c, "m16_cabelo", T); por(mecha((s * .03, FC - .008, Z0 + .262), (s * .08, FC - .028, Z0 + .285), (s * .14, FC - .006, Z0 + .262), .020), c, "m16_cabelo", T)
        for i in range(4): por(mecha((-.12 + .02 * i, .06 - .05 * i, topo + .005), (0, .06 - .05 * i, topo + .035), (.13, .05 - .05 * i, topo - .005), .022), c, "m16_cabelo", T)
        por(bloco(.30, .06, topo - .02, topo + .1, .03, 3, (0, .19)), c, "m16_cabelo", T)
    else: return False
    return True


v20_ = G.veste; G.veste = lambda n, f, por: None if veste24(n, f, por) else v20_(n, f, por)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=G5.ESC, iris="4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
