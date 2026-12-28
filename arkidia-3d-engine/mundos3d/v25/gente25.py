"""Elenco da V2.5 sobre o corpo aprovado: CAUA (casa), CAUA_T (trabalho) e sombras (qualquer morador vira S_NOME). blender -b -P gente25.py -- SAIDA NOME..."""
import os, sys, json
A25 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A25 + "/../v24", A25 + "/../v23"]
import gente23, gente24 as G24
from gente24 import *
CAB_ = "2A1A14"
E.update({"CAUA": P_("B97A52", "F28A2E", "5E6B8C", "F2EDE0", CAB_, ["curta24:D8701E", "sofa25", "cacheado25", "bermudao25:6E7BA0", "mao"]),
          "CAUA_T": H("B97A52", "F4F6FA", "2E3A58", "2A2220", CAB_, ["cacheado25", "social25:F28A2E", "cracha25", "mao"]),
          "PROFMAT": H("E8BE98", "4F8A6A", "5A4A3E", "3A2A22", "8A5A34", ["curto", "bigode17", "oculos24", "social25:C8443A", "mao"])})
ESC25 = dict(pele="646A7C", casaco="4D5263", calca="3B3F4D", sapato="2C2F3A", cabc="2E313D")
def sombra(n, *mais, tira=()):
    f = dict(E[n]); f.update(ESC25); f["x"] = [":".join([x.split(":")[0]] + ["525870"] * x.count(":")) for x in f["x"] if x.split(":")[0] not in tira] + list(mais); return f
def lisas(): pass
CORES25 = {}
E.update({"S_CAUA": sombra("CAUA", tira=("sofa25",)), "S_CAUA_T": sombra("CAUA", "social25:E2463C", "cracha25", tira=("sofa25", "curta24", "bermudao25")), "S_NAMORADA": sombra("MOCA", "laco25:F08FB4", "brinco24"),
          "S_PREFEITO": sombra("PREFEITO"), "S_PADEIRO": sombra("PADEIRO"), "S_PROFMAT": sombra("PROFMAT", tira=("social25",)), "S_VIZINHA": sombra("VIZINHA"), "S_CIDA": sombra("CIDA"), "S_MOCO": sombra("MOCO")})

E["S_NAMORADA"]["cabc"] = "8A5578"


def veste25(nome, f, por):
    T = TB; tr = barra; q = nome.split(":"); n = q[0]; c = f["cabc"]; topo = Z0 + ch
    if n == "cacheado25":                                                   # cachos volumosos com franja caindo de lado: silhueta que a sombra repete
        cabelo_base(por, c, T, .28, .0); L_ = []
        for i in range(46): a = i * 2.4; z = (i + .5) / 46; R_ = np.sqrt(1 - (z * .97) ** 2); x, y = .215 * R_ * np.cos(a), .205 * R_ * np.sin(a) + .03; hz = Z0 + .24 + .27 * z; (y < -.07 and hz < topo - .06) or L_.append(((x, y, hz), .066 + .012 * (i % 3)))
        L_ += [((-.13 + .065 * i, FC + .015 - .012 * (i % 2), topo - .005 - .012 * i), .058) for i in range(5)] + [((.05, .02, topo + .115), .06), ((.11, .0, topo + .10), .05), ((-.03, .03, topo + .12), .05)]
        bolas(por, L_, [c, c if f["pele"] == ESC25["pele"] else "3E2820"], "m16_cabelo", 10)
    elif n == "bermudao25":
        for l, s in (("E", 1), ("D", -1)): v, F = bloco(pw + .045, pd + .045, .30, .640, .034, 9, (J["coxa" + l][0], 0)); por((K.abre(v, l, True), F), q[1], "pano17", lambda p, l=l: K.rigido(p, "coxa" + l))
    elif n == "sofa25":                                                     # camiseta com um sofa bordado
        por(bloco(.20, .02, .84, .90, .012, 4, (0, FR - .010)), "FFF3DC", "pano17", tr); por(bloco(.17, .018, .89, .955, .012, 4, (0, FR - .008)), "FFF3DC", "pano17", tr); [por(bloco(.035, .024, .84, .925, .010, 3, (s * .105, FR - .012)), "FFF3DC", "pano17", tr) for s in (1, -1)]
    elif n == "social25":                                                   # gola, gravata e botoes
        g = "5E657E" if f["pele"] == ESC25["pele"] else "FFFFFF"
        for s in (1, -1): v, F = bloco(.135, .036, zt - .085, zt - .003, .012, 4, (s * .078, FR - .022)); por((v, F), g, "pano17", tr)
        por(bloco(.062, .040, zt - .085, zt - .030, .012, 4, (0, FR - .030)), q[1], "pano17", tr); P = [(-.026, zt - .08), (.026, zt - .08), (.046, zt - .30), (0, zt - .365), (-.046, zt - .30)]; k = 5; V_ = np.array([(x, y, z) for y in (FR - .034, FR + .01) for x, z in P]); F = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]; F += [f_[::-1] for f_ in F]; por((V_, F), q[1], "pano17", tr)
    elif n == "cracha25":
        por(tubo([(-.13, FR - .010, zt), (-.15, FR - .020, zt - .16), (-.145, FR - .020, zt - .19)], .010, 6)[:2], "4F8FD8", "pano17", tr); por(bloco(.105, .014, zt - .33, zt - .19, .010, 3, (-.145, FR - .022)), "FFFFFF", "m16_plastico", tr); por(bloco(.052, .016, zt - .275, zt - .22, .010, 3, (-.145, FR - .025)), "F28A2E", "m16_plastico", tr)
    elif n == "laco25":
        for s in (1, -1): por(mecha((-.10, -.10, topo + .10), (-.10 + s * .09, -.13, topo + .19), (-.10 + s * .19, -.11, topo + .11), .080), q[1], "pano17", T)
        bolas(por, [((-.10, -.13, topo + .11), .045)], [q[1]], "pano17", 10)
    else: return False
    return True


v24_ = G.veste; G.veste = lambda n, f, por: None if veste25(n, f, por) else v24_(n, f, por)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc="C9CFE2" if n.startswith("S_") else E[n]["cabc"], tcab=G5.ESC, iris="1A1C26" if n.startswith("S_") else "4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
