"""Elenco do futebol (V2.7). blender -b -P gente27.py -- SAIDA NOME..."""
import os, sys
A27 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A27 + "/../v26", A27 + "/../v25", A27 + "/../v24", A27 + "/../v23"]
import gente26 as G26
from gente26 import *
bloco = G26.bloco26; b27 = G26.b_
AM, VD, RX, BR = "FFC61A", "1F9A50", "7A3FC0", "FFF8EA"
def jog(pele, cor, manga, calcao, meia, cab, extra, num="10"): return P_(pele, cor, pele, "24202E", cab, ["curta24:" + manga, "calcao27:" + calcao, "meia27:" + meia, f"numero27:{num}:{'FFFFFF' if cor != AM else VD}", *extra, "mao"])
E.update({"JOG10": jog("F0B98E", AM, VD, VD, BR, "4A2A1C", ["gola27:" + VD, "peruca27", "costura27", "remendo27"], "10"),
          "ADV1": jog("8A5A3E", RX, "5E2C9C", BR, RX, "1E1614", ["gola27:" + BR, "crespo24"], "5"), "ADV2": jog("E3B08A", RX, "5E2C9C", BR, RX, "B8622A", ["gola27:" + BR, "espetado24", "bigode17"], "8"), "ADV3": jog("C48A62", RX, "5E2C9C", BR, RX, "2A1A14", ["gola27:" + BR, "curto"], "3"),
          "GOLEIRO": jog("E8B896", "FF6A2A", "D84E12", "2A2440", "FF6A2A", "2A1A14", ["gola27:2A2440", "faixa27", "curto", "luva27", "costura27"], "1"),
          "JUIZ": P_("E0A680", "23212E", "E0A680", "1C1A24", "3A3038", ["curta24:14D0C0", "calcao27:23212E", "meia27:14D0C0", "gola27:14D0C0", "apito27", "careca24", "bigode17", "mao"]),
          "EMPRESARIO": H("E3B08A", "33306A", "2A2856", "1C1A24", "2A1A14", ["curto", "social25:FFC61A", "oculos24", "bigode17", "mao"]),
          "NINO": P_("B97A52", "2FB8A8", "5A6A92", "F2EDE0", CAB_, ["curta24:1F9A8C", "cacheado25", "mao"])})
# Gente pequena em versao anime: olho grande e colorido, cabelo marcado, uniforme do time (bloquinho continua sendo so deles)
FORA = ("curta24", "calc", "berm", "short", "polo24", "bermuda24", "chinelo24", "motorista24", "avental", "listra", "bolsa", "gola", "suspensorio", "colar24", "social25", "raio24", "mao", "sofa", "estampa", "cachecol", "faixa", "touca_", "jaleco", "fofa", "capuz", "camisa", "colete", "bata", "laco_p", "casaco", "xadrez")
MINI = {"CAUA": ("FF7A1A", "FFFFFF", "10", "7A3E12"), "SEUGERALDO": ("F2C84A", "2F8A56", "51", "3E8A5A"), "VIZINHA": ("F2C84A", "2F8A56", "7", "8A3E9A"), "PROFMAT": ("F2C84A", "2F8A56", "3", "2E6FB8"), "MOCO": ("F2C84A", "2F8A56", "8", "2E8AC8"), "MOCA": ("F2C84A", "2F8A56", "5", "B8445A"), "CIDA": ("F2C84A", "2F8A56", "0", "6A5AC8"), "CARTEIRO": ("F2C84A", "2F8A56", "1", "C87A1E"), "PADEIRO": ("F2C84A", "2F8A56", "0", "3E6FB8"), "MOTORISTA": ("F2C84A", "2F8A56", "11", "5A3E9A"), "PROFA": ("F2C84A", "2F8A56", "5", "2E9A8A"),
        "NINO": ("2FC0AE", "FFFFFF", "7", "7A3E12"), "ALUNO4": ("8FD0C8", "4A6A8A", "3", "3E8A3A"), "ALUNA1": ("FF8A5A", "2A2440", "8", "B8447A"), "ALUNO2": ("FF8A5A", "2A2440", "3", "3E6FB8"), "ALUNA3": ("FF6A2A", "2A2440", "1", "2E9A5A")}
IRIS27 = {}
for n_, (c1, c2, nu_, ir_) in MINI.items():
    o = E[n_]; x = [q for q in o["x"] if not q.startswith(FORA)]
    if n_ in ("MOCO", "ALUNO4", "PROFMAT"): x = [q for q in x if q not in ("curto", "espetado24")] + ["anime27"]
    E["T_" + n_] = P_(o["pele"], c1, o["pele"], "2A2838" if n_ != "CAUA" else "E8372E", o["cabc"], ["curta24:" + c1, "calcao27:" + c2, "meia27:" + ("FFFFFF" if c2 != "FFFFFF" else c1), f"numero27:{nu_}:{'FFFFFF' if c1 in ('FF7A1A', '2FC0AE', 'FF6A2A', 'FF8A5A') else c2}", "gola27:" + ("FFFFFF" if c2 == "FFFFFF" else c2), *x, "mao"]); E["T_" + n_]["olho"] = 1.0; IRIS27["T_" + n_] = ir_
E["T_CAUA"]["x"].insert(-1, "bracadeira27")
def digito(d, x0, y, z0, z1, w, por, cor, tr, s):
    e = w * .27; m = (z0 + z1) / 2; B = lambda x, za, zb, lw: por(b27(lw, .018, za, zb, .004, 2, (x0 + s * x, y)), cor, "pano17", tr); h = w / 2 - e / 2
    seg = {"0": "abcdef", "7": "abc", "1": "bc", "3": "abgcd", "5": "afgcd", "8": "abcdefg"}[d]
    for q in seg:
        if q == "a": B(0, z1 - e, z1, w)
        elif q == "d": B(0, z0, z0 + e, w)
        elif q == "g": B(0, m - e / 2, m + e / 2, w)
        else: B(h if q in "bc" else -h, m if q in "bf" else z0, z1 if q in "bf" else m, e)
def veste27(nome, f, por):
    T = TB; tr = barra; q = nome.split(":"); n = q[0]; c = f["cabc"]; topo = Z0 + ch; CT_ = -FR
    if n == "calcao27":
        for l, s in (("E", 1), ("D", -1)): v, F = bloco(pw + .048, pd + .050, .375, .640, .034, 9, (J["coxa" + l][0], 0)); por((K.abre(v, l, True), F), q[1], "pano17", lambda p, l=l: K.rigido(p, "coxa" + l)); v, F = bloco(pw + .056, pd + .058, .375, .400, .010, 3, (J["coxa" + l][0], 0)); por((K.abre(v, l, True), F), "FFFFFF" if q[1] != BR else RX, "pano17", lambda p, l=l: K.rigido(p, "coxa" + l))
        por(bloco(tw + .016, td + .018, .600, .655, .02, 3), q[1], "pano17", tr)
    elif n == "meia27":
        for l, s in (("E", 1), ("D", -1)):
            x = J["coxa" + l][0]; W = lambda p, l=l: K.rigido(p, "canela" + l); v, F = bloco(pw + .020, pd + .022, .085, .300, .030, 7, (x, 0)); por((K.abre(v, l, True), F), q[1], "pano17", W); v, F = bloco(pw + .034, pd + .036, .262, .300, .014, 3, (x, 0)); por((K.abre(v, l, True), F), VD if q[1] == BR else "FFFFFF", "pano17", W)
            for i in range(3):
                for k in (1, -1): v, F = bloco(.045, .045, -.018, .012, .006, 2, (x + k * pw * .28, -.10 + .10 * i)); por((K.abre(v, l, True), F), "F4F0E4", "m16_plastico", lambda p, l=l: K.rigido(p, "pe" + l))
    elif n == "gola27": a = np.linspace(0, 2 * np.pi, 40); por(tubo([(.196 * np.cos(u), -.004 + .172 * np.sin(u), zt + .002) for u in a], .024, 8)[:2], q[1], "pano17", tr); por(bloco(tw + .010, td + .010, .625, .655, .012, 3), q[1], "pano17", tr)
    elif n == "numero27":
        for s, y, z0, z1, w in ((-1, CT_ + .006, .690, 1.000, .175), (1, FR - .006, .780, .945, .115)):
            if len(q[1]) == 1: digito(q[1], 0, y, z0, z1, w, por, q[2], tr, s)
            else: digito(q[1][0], -s * w * .72, y, z0, z1, w, por, q[2], tr, s); digito(q[1][1], s * w * .72, y, z0, z1, w, por, q[2], tr, s)
    elif n == "peruca27":                                                   # peruca de novelo: disfarce feito a mao
        cabelo_base(por, c, T, .28, .0); L_ = []
        for i in range(40): a = i * 2.4; z = (i + .5) / 40; R_ = np.sqrt(1 - (z * .97) ** 2); x, y = .22 * R_ * np.cos(a), .21 * R_ * np.sin(a) + .02; hz = Z0 + .25 + .27 * z; (y < -.07 and hz < topo - .05) or L_.append(((x, y, hz), .070 + .014 * (i % 3)))
        L_ += [((-.15 + .06 * i, FC + .012, topo + .005 - .02 * abs(i - 2.5) * .5), .062) for i in range(6)]; bolas(por, L_, [c, "5E3626"], "m16_cabelo", 10)
    elif n == "costura27":                                                  # costura no rosto e na camisa: por fora ja da para desconfiar
        P = [(.225, FC - .004, Z0 + .10 + .055 * i) for i in range(4)]; [por(tubo([(p[0] - .022, p[1], p[2]), (p[0] + .022, p[1], p[2] + .008)], .006, 6)[:2], "5A3A2A", "pano17", T) for p in P]; por(tubo([(.225, FC - .004, Z0 + .08), (.225, FC - .004, Z0 + .29)], .005, 6)[:2], "5A3A2A", "pano17", T)
        for i in range(5): por(tubo([(.165, FR - .008, .70 + .05 * i), (.205, FR - .008, .706 + .05 * i)], .006, 6)[:2], "FFFFFF", "pano17", tr)
    elif n == "remendo27": por(bloco(.095, .014, .685, .770, .010, 3, (-.155, FR - .008)), "FFE27A", "pano17", tr); [por(tubo([(-.155 + a * .055, FR - .016, .728 + b * .05), (-.155 + a * .035, FR - .016, .728 + b * .03)], .005, 6)[:2], VD, "pano17", tr) for a in (1, -1) for b in (1, -1)]
    elif n == "luva27":
        for l, s in (("E", 1), ("D", -1)): m = J["mao" + l]; v, F = bloco(bw + .075, bd + .075, m[2] - .150, m[2] + .095, .040, 6, (J["uarm" + l][0], 0)); por((K.abre(v, l, False), F), "FFFFFF", "m16_borracha", lambda p, l=l: K.rigido(p, "farm" + l)); v, F = bloco(bw + .085, bd + .085, m[2] + .075, m[2] + .110, .020, 3, (J["uarm" + l][0], 0)); por((K.abre(v, l, False), F), "2A2440", "m16_borracha", lambda p, l=l: K.rigido(p, "farm" + l))
    elif n == "faixa27": a = np.linspace(0, 2 * np.pi, 33); por(tubo([(.222 * np.cos(u), .212 * np.sin(u), Z0 + .315) for u in a], .024, 8)[:2], "FFFFFF", "pano17", T)
    elif n == "bracadeira27": v, F = bloco(bw + .050, bd + .050, zt - .19, zt - .12, .012, 3, (J["uarmE"][0], 0)); por((K.abre(v, "E", False), F), "FFE05A", "pano17", lambda p: K.rigido(p, "uarmE"))
    elif n == "anime27":                                                    # cabelo de anime: mechas grandes em ponta e franja repartida
        cabelo_base(por, c, T); c2 = np.clip(hx(c) * 1.35 + .03, 0, 1)
        for i in range(17): a = -.45 + i * (np.pi + .9) / 16; x, y = np.cos(a), np.sin(a); por(mecha((x * .10, y * .10, topo + .0), (x * .20, y * .19, topo + .10 + .03 * (i % 3)), (x * (.31 + .03 * (i % 2)), y * .30, topo + .02 + .06 * (i % 3)), .070), (c, c2)[i % 3 == 0], "m16_cabelo", T)
        for x0, x1, z1 in ((-.11, -.205, -.120), (-.06, -.125, -.085), (-.01, -.040, -.110), (.05, .055, -.080), (.10, .135, -.115), (.13, .210, -.140)): por(mecha((x0, FC + .09, topo + .015), ((x0 + x1) / 2, FC - .055, topo + .055), (x1, FC - .020, topo + z1), .052), c, "m16_cabelo", T)
        for i in range(5): por(mecha((-.08 + .04 * i, .0, topo), (-.12 + .06 * i, -.02, topo + .13), (-.17 + .09 * i, .02, topo + .17 - .02 * abs(i - 2)), .060), (c, c2)[i % 2], "m16_cabelo", T)
    elif n == "apito27":
        por(tubo([(-.12, FR - .006, zt), (-.05, FR - .020, zt - .14), (.05, FR - .020, zt - .14), (.12, FR - .006, zt)], .008, 6)[:2], "FFFFFF", "pano17", tr); por(bloco(.060, .035, zt - .19, zt - .135, .014, 3, (0, FR - .026)), "FFC61A", "m16_plastico", tr); por(bloco(.095, .012, .86, .95, .008, 3, (-.135, FR - .006)), "14D0C0", "pano17", tr)
    else: return False
    return True
sys.path.insert(0, A27); import redondo27 as R27
RED = {"JOG10": (["cachos", "costura", "remendo", "calcao=" + VD, "meia=" + BR, "gola=" + VD, "manga=" + AM, "num=" + VD], "10", 1.25), "ADV1": (["curto", "calcao=" + BR, "meia=" + RX, "gola=" + BR, "manga=5E2C9C"], "5", 1.15), "ADV2": (["arrepiado", "bigode:.03", "calcao=" + BR, "meia=" + RX, "gola=" + BR, "manga=5E2C9C"], "8", 1.3), "ADV3": (["topete", "calcao=" + BR, "meia=" + RX, "gola=" + BR, "manga=5E2C9C"], "3", 1.0),
       "GOLEIRO": (["curto", "faixa:FFFFFF", "calcao=2A2440", "meia=FF6A2A", "gola=2A2440", "manga=D84E12"], "1", 1.35), "JUIZ": (["calvo", "bigode", "apito", "calcao=23212E", "meia=14D0C0", "gola=14D0C0", "manga=14D0C0"], "", 1.4), "EMPRESARIO": (["topete", "bigode:.05", "oculos:E8C25A", "terno"], "", 1.3)}
for n_, (L_, num_, nz_) in RED.items(): E[n_].update(red=L_, num=num_, nariz=nz_, olho=1.0, barriga={"JUIZ": .085, "EMPRESARIO": .065, "ADV2": .035, "JOG10": .03}.get(n_, 0.0))
antes_ = K.ator
def ator27(n, f, d=1.0):
    if n not in RED: return antes_(n, f, d)
    f = E[n]; S = []
    def por(vf, c, mat, W, uv=None): c = hx(c) if isinstance(c, str) else np.asarray(c); S.append([vf[0], vf[1], np.broadcast_to(c, (len(vf[0]), 3)).copy(), mat, W(vf[0]) if callable(W) else W] + ([uv] if uv is not None else []))
    R27.gigante(f, por, f["num"], digito); R27.maos(f, por, "FFFFFF" if n == "GOLEIRO" else None); return S
K.ator = ator27
v25_ = G.veste; G.veste = lambda n, f, por: None if veste27(n, f, por) else v25_(n, f, por)
if __name__ == "__main__":
    for n_ in IRIS27: print(n_, E[n_]["x"]) if "-v" in sys.argv else None
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=1.0 if n in RED else .80 if n in IRIS27 else G5.ESC, iris={"JOG10": "7A4A22", "GOLEIRO": "2E7A5A", "ADV2": "3E6FA8", "EMPRESARIO": "4E7A3A"}.get(n, IRIS27.get(n, "5A3420"))) for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
