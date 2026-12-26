"""Elenco jovem V3.0: corpo redondo e proporcional (nada de bloco), roupa lisa, cabelo de volume unico. blender -b -P gente30.py -- SAIDA NOME...
Pessoa nova = uma linha em T30: pele, roupa, calca, sapato, cabelo, [pecas], (largura, fundo), iris, olho, extra.
Pecas: calcas longa terno aberta=HEX saia=HEX manga=HEX gola=HEX meia=HEX calcao=HEX | cabelo: curto topete cachos arrepiado calvo longo longo_cacho rabo | bigode oculos:HEX"""
import os, sys, json
A30 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A30 + "/../v29", A30 + "/../v28", A30 + "/../v27", A30 + "/../v26", A30 + "/../v25", A30 + "/../v24", A30 + "/../v23"]
import gente29 as G29
from gente29 import *
src = R29.fonte[R29.fonte.index("def gigante("):R29.fonte.index("def maos(")]
def troca(a, b, n=1):
    global src
    assert src.count(a) == n, (a[:80], src.count(a)); src = src.replace(a, b)
troca('terno = "terno" in L; ', 'terno = "terno" in L; calcas = terno or "calcas" in L; longa = terno or "longa" in L; ')
troca('hx(f["calca"] if terno else short), hx(cor_)); c = np', 'hx(f["calca"] if calcas else short), hx(cor_)); c = np.where(((abs(v[:, 0]) < .30 * suave(z, 1)) & (v[:, 1] < 0) & (z > .655) & (z < 1.19))[:, None], hx(op["aberta"]), c) if "aberta" in op else c; c = np')
troca('"1C1A24" if terno else gola', '"2A2430" if calcas else gola')
troca('cor_ if terno else f["pele"], "pano17" if terno else "pele15", W)', 'mg if longa else f["pele"], "pano17" if longa else "pele15", W)')
troca("        if not terno:\n", "        if not longa:\n"); troca('por((K.abre(mn[0], l), mn[1]), cor_, "pano17", W)', 'por((K.abre(mn[0], l), mn[1]), mg, "pano17", W)')
troca('"FFFFFF", "pano17", W)\n        px', '"FFFFFF" if terno else gola, "pano17", W)\n        px')
troca('f["calca"] if terno else f["pele"], "pano17" if terno else "pele15", WL)', 'f["calca"] if calcas else f["pele"], "pano17" if calcas else "pele15", WL)'); troca("        if terno: ca = ", "        if calcas: ca = ")
troca('"pano17", WL); an = tubo([(px + .150', '"pano17", WL); gola_ = op.get("anel", gola); an = tubo([(px + .150'); troca('for u in np.linspace(0, 2 * np.pi, 37)], .010, 8)[:2]; por((K.abre(an[0], l, True), an[1]), gola,', 'for u in np.linspace(0, 2 * np.pi, 37)], .010, 8)[:2]; por((K.abre(an[0], l, True), an[1]), gola_,'); troca('short if meia != short else "FFFFFF"', 'op.get("anel", short if meia != short else "FFFFFF")')
troca('q not in ("terno", "remendo", "apito")', 'q not in ("terno", "remendo", "apito", "calcas", "longa")')
exec(compile(src, "gigante30", "exec"), R29.__dict__)
_pen = R29.penteado
def penteado30(q, c, por, *a, **k):
    HX, HY, Z0, sv = R29.HX, R29.HY, R29.Z0, R29.sv
    if q == "heroi":                                                        # topete jogado de lado, volume que sobe na frente e desce para a nuca
        def lh(w): f = R29.frente(w); return (.27 + (.415 - .27) * sv(f) + .040 * np.cos(w + .5) * f) if np.sin(w) < .10 else .27 - .16 * sv(min(1, (np.sin(w) - .10) / .55))
        return R29.volume(por, c, R29.casca_redonda, lh, lambda w, t: .030 + (.150 * sv(R29.frente(w)) * (.72 + .28 * np.cos(w + .3)) + .030) * np.sin(np.pi * min(1, .20 + .80 * t)) * (.74 + .26 * np.cos(6 * w + 5.0 * t)), TB)
    if q not in ("longo", "longo_cacho", "rabo"): return _pen(q, c, por, *a, **k)
    ca = q == "longo_cacho"
    def li(w): f = R29.frente(w); la = .27; return la + (.430 - la) * sv(f) + .055 * np.cos(w - .45) * f if np.sin(w) < .10 else la - .12 * sv(min(1, (np.sin(w) - .10) / .55))
    R29.volume(por, c, R29.casca_redonda, li, lambda w, t: .030 + (.040 * R29.ONDA(w, t) if ca else .012 * (.5 + .5 * np.cos(5 * w + 2.4 * t))) * R29.fecha(t) + .060 * sv(R29.frente(w)) * np.sin(np.pi * t) * (.7 + .3 * np.cos(w - .45)) + (.030 if ca else .012) * t, TB)
    for s_ in (1, -1): por(R29.bola((s_ * (HX * 1.0 + .012), -.012, Z0 + .165), .020, .020, .026), "E8C25A", "m16_metal", TB)
    if q == "rabo":
        por(tubo([(0, HY * .80, Z0 + .43), (.0, HY * 1.25, Z0 + .47), (.03, HY * 1.62, Z0 + .34), (.03, HY * 1.60, Z0 + .10), (.0, HY * 1.42, Z0 - .10)], [.050, .078, .100, .082, .012], 18)[:2], c, "m16_cabelo", TB); por(tubo([(.052 * np.cos(u), HY * 1.02, Z0 + .45 + .052 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 19)], .018, 8)[:2], "FF8FB0", "pano17", TB); return
    n, m = 60, 26; W = np.linspace(-.30, np.pi + .30, n); P = []                # cortina de cabelo atras e dos lados, uma malha so
    for lado in (1, 0):
        for t in np.linspace(0, 1, m):
            z = Z0 + .40 - t * (.62 if not ca else .56)
            for w in W:
                b = min(1, (min(w + .30, np.pi + .30 - w)) / .35); e = (.040 + (.036 * (.5 + .5 * np.cos(9 * w + 11 * t)) if ca else .010 * np.cos(7 * w + 2 * t))) * np.sqrt(max(0, b)) * np.sqrt(max(0, 1 - max(0, t - .72) ** 2 / .0785)) + .004; r = (1.00 - .16 * max(0, 1 - t / .22) ** 2 + .05 * t + (.14 * np.sin(np.pi * min(1, t * 1.05)) if ca else .05 * np.sin(np.pi * t))); P.append((HX * r * np.cos(w) + lado * e * np.cos(w), HY * r * np.sin(w) + lado * e * np.sin(w) + .01, z))
    g = lambda s, i, j: s * m * n + i * n + j; F = [(g(0, i, j), g(0, i + 1, j), g(0, i + 1, j + 1), g(0, i, j + 1)) for i in range(m - 1) for j in range(n - 1)] + [(g(1, i, j), g(1, i, j + 1), g(1, i + 1, j + 1), g(1, i + 1, j)) for i in range(m - 1) for j in range(n - 1)]
    F += [(g(0, m - 1, j), g(1, m - 1, j), g(1, m - 1, j + 1), g(0, m - 1, j + 1)) for j in range(n - 1)] + [(g(0, i, 0), g(1, i, 0), g(1, i + 1, 0), g(0, i + 1, 0)) for i in range(m - 1)] + [(g(0, i, n - 1), g(0, i + 1, n - 1), g(1, i + 1, n - 1), g(1, i, n - 1)) for i in range(m - 1)]
    P = np.array(P); u = .5 + .5 * np.cos(9 * np.tile(W, m * 2) + 11 * np.tile(np.repeat(np.linspace(0, 1, m), n), 2)); por((P, F), np.clip(hx(c) * (.80 + (.36 if ca else .18) * u[:, None]), 0, 1), "m16_cabelo", TB)
R29.__dict__["penteado"] = penteado30
def saia(por, c, z1=.43):
    n, m = 56, 20; a = np.arange(n) * 2 * np.pi / n; P = []
    for z in np.linspace(.70, z1, m):
        k = 1 + .42 * ((.70 - z) / .27) ** 1.1; f = (abs(np.cos(a)) ** 2.2 + abs(np.sin(a)) ** 2.2) ** (-1 / 2.2); o = 1 + .022 * np.cos(10 * a) * (.70 - z) / .27; rx, ry = R29.suave(max(z, .66), 1) + .012, R29.suave(max(z, .66), 2) + .012; P += list(np.c_[np.cos(a) * f * rx * k * .93 * o, np.sin(a) * f * ry * k * 1.05 * o, np.full(n, z)])
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)] + [tuple((m - 1) * n + j for j in range(n))[::-1]]
    def w(p): W = np.zeros((len(p), len(K.OSSOS))); k = .92 * (1 - K.sm(.50, .69, p[:, 2])); s = K.sm(-.12, .12, p[:, 0]); W[:, K.OSSOS.index("torso")] = 1 - k; W[:, K.OSSOS.index("coxaE")] = k * s; W[:, K.OSSOS.index("coxaD")] = k * (1 - s); return W
    por((np.array(P), F), c, "pano17", w)
BR, PR = "FFF8EA", "2A2430"
T30 = {
 "TEO": ("EDB78E", "E8552E", "33406E", BR, "4A2A1C", ["heroi", "calcas", "longa", "aberta=FFF8EA", "gola=FFF8EA"], (.80, .86), "6A4526", .86),
 "TEO_F": ("EDB78E", "263A78", "263A78", PR, "4A2A1C", ["heroi", "terno"], (.80, .86), "6A4526", .86),
 "CAMILA": ("A9714B", "7A3F9E", "2E3450", "F2C14E", "2A1712", ["longo_cacho", "calcas", "longa", "aberta=F2E6D0", "gola=F2C14E"], (.71, .80), "3A2418", .90),
 "CAMILA_F": ("A9714B", "B8283E", "B8283E", "E8C25A", "2A1712", ["longo_cacho", "saia=B8283E", "manga=B8283E", "gola=E8C25A", "calcao=B8283E", "meia=A9714B"], (.71, .80), "3A2418", .90),
 "JULIA": ("F2C6A4", "F4EFE4", "7FC4B4", "B8683A", "8A3F22", ["longo", "saia=5FA89A", "longa", "gola=7FC4B4", "calcao=5FA89A", "meia=F2C6A4"], (.69, .78), "3E7A5A", .92),
 "JULIA_F": ("F2C6A4", "5FC4AE", "5FC4AE", "F4EFE4", "8A3F22", ["longo", "saia=5FC4AE", "manga=5FC4AE", "gola=F4EFE4", "calcao=5FC4AE", "meia=F2C6A4"], (.69, .78), "3E7A5A", .92),
 "JULIA_S": ("F2C6A4", "5FC4AE", "5FC4AE", "F4EFE4", "8A3F22", ["longo", "manga=5FC4AE", "gola=F4EFE4", "calcao=5FC4AE", "meia=F2C6A4", "anel=F2C6A4"], (.69, .78), "3E7A5A", .92),
 "DUDU": ("D9A077", "5E8F4A", "B8A27A", "3A3038", "C08A3A", ["cachos", "calcas", "gola=F2E6D0", "manga=5E8F4A", "oculos:3A3038"], (.86, .92), "4A6A8A", .84),
 "DUDU_F": ("D9A077", "7A2438", "2A2430", PR, "C08A3A", ["cachos", "terno", "oculos:3A3038"], (.86, .92), "4A6A8A", .84),
 "BRUNA": ("F0C09A", "E07A9A", "3E5A8A", BR, "D8A548", ["longo", "calcas", "longa", "aberta=FFF8EA", "gola=FFF8EA"], (.69, .78), "3E6FA8", .92),
 "BRUNA_F": ("F0C09A", "D8568A", "D8568A", BR, "D8A548", ["longo", "saia=D8568A", "manga=D8568A", "gola=FFF8EA", "calcao=D8568A", "meia=F0C09A"], (.69, .78), "3E6FA8", .92),
 "NAMORADO": ("C88F66", "3E3A5A", "2A2430", PR, "1E1614", ["arrepiado", "terno"], (.94, .96), "3A2A1E", .80),
 "PORTEIRO": ("8A5A3E", "5A7488", "33384A", PR, "8A8A90", ["calvo", "bigode", "calcas", "gola=33384A"], (.92, 1.08), "2A1A14", .80),
 "X1": ("C99A72", "4F7F9E", "6A6258", BR, "3A2418", ["curto", "calcas", "longa", "aberta=E8DCC4", "gola=E8DCC4"], (.82, .88), "4A3020", .84),
 "X2": ("7A4A30", "D8A33E", "3A4460", BR, "1A1210", ["longo_cacho", "calcas", "gola=FFF8EA"], (.71, .80), "2A1A14", .90),
 "X3": ("F0C8A8", "8A6AA8", "4A5A7A", "3A3038", "2A2030", ["longo", "calcas", "longa", "gola=E8DCF0"], (.70, .79), "3A5A7A", .90),
 "X4": ("9A6646", "A8583E", "3E4A3E", BR, "1E1614", ["cachos", "calcas", "gola=F2E6D0"], (.84, .90), "3A2418", .84),
 "X5": ("E8B48E", "C8C0B0", "5A4A6A", "3A3038", "6A3A20", ["rabo", "calcas", "longa", "gola=8A7AA0"], (.70, .79), "4A6A3A", .90),
 "X6": ("D8A880", "4A6A5A", "4A4238", PR, "9A9AA0", ["curto", "bigode", "calcas", "longa", "aberta=E8E0D0", "gola=E8E0D0"], (.90, .98), "4A3020", .78),
 "X1_F": ("C99A72", "33384A", "33384A", PR, "3A2418", ["curto", "terno"], (.82, .88), "4A3020", .84),
 "X2_F": ("7A4A30", "D8932E", "D8932E", BR, "1A1210", ["longo_cacho", "saia=D8932E", "manga=D8932E", "gola=FFF8EA", "calcao=D8932E", "meia=7A4A30"], (.71, .80), "2A1A14", .90),
 "X3_F": ("F0C8A8", "6A4A9E", "6A4A9E", BR, "2A2030", ["longo", "saia=6A4A9E", "manga=6A4A9E", "gola=E8DCF0", "calcao=6A4A9E", "meia=F0C8A8"], (.70, .79), "3A5A7A", .90),
 "X4_F": ("9A6646", "3E5A4A", "2A2430", PR, "1E1614", ["cachos", "terno"], (.84, .90), "3A2418", .84)}
for n_, (pe, ro, cl, sa, cb, L_, kk, ir, ol) in T30.items(): E[n_] = P_(pe, ro, cl, sa, cb, ["mao"]); E[n_].update(red=[q for q in L_ if not q.startswith("saia")] + (["anel=" + pe] if any(q.startswith("saia") for q in L_) else []), num="", nariz=.80, olho=ol * .90, barriga=.05 if n_ == "PORTEIRO" else 0.0, k30=kk, saia=next((q[5:] for q in L_ if q.startswith("saia=")), None)); RED[n_] = (L_, "", .8)
_a29 = K.ator
def ator30(n, f, d=1.0):
    if n not in T30: return _a29(n, f, d)
    f = E[n]; S = []; kx, ky = f["k30"]
    def por(vf, c, mat, W, uv=None): c = hx(c) if isinstance(c, str) else np.asarray(c); S.append([vf[0], vf[1], np.broadcast_to(c, (len(vf[0]), 3)).copy(), mat, W(vf[0]) if callable(W) else W] + ([uv] if uv is not None else []))
    R29.gigante(f, por, "", None); R29.maos(f, por, None)
    if f["saia"]: saia(por, f["saia"])
    cb = K.OSSOS.index("cabeca")
    for q in S:                                                             # corpo mais estreito; pescoco faz a passagem; cabeca inteira
        v = np.array(q[0], float); w = np.asarray(q[4])[:, cb]; z = K.sm(1.25, 1.36, v[:, 2]) if (w > .01).any() and (w < .99).any() else w; v[:, 0] *= kx * (1 - z) + z; v[:, 1] *= ky * (1 - z) + z; q[0] = v
    return S
K.ator = ator30
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0; N = a[1:]
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=1.0, iris=T30[n][7]) for n in N}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in N:
        g = j["gente"][n]; g["junta"] = {k: ([v[0] * T30[n][6][0], *v[1:]] if k not in ("cabeca",) else v) for k, v in j["junta"].items()}; g["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; g["olho"] = E[n]["olho"]; g["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
