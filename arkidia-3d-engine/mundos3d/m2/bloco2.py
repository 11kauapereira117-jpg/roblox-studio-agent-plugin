"""CORPO EM BLOCO do motor 2 (bloco seco, mao sem dedos, cabeca pequena quase cilindrica). Mesmo esqueleto do gente2: toda a atuacao continua valendo. python bloco2.py SAIDA"""
import sys, os, numpy as np
import gente2 as G
from gente2 import OSSOS, I, hx, sm, loft, fio, FICHA
X, Y, Z = np.eye(3); S = .205; SA = .150                                    # lado do tronco/perna e lado do braco
RUGA = 0.                                                                   # 1 = dobras em ripa de antes; 0 = roupa lisa de brinquedo
def caixa(a, b, z0, z1, cx, cy, r=.012, n=64, m=14, e=14, incl=None):          # bloco de quina curta com aneis para dobrar
    q = np.linspace(0, np.pi / 2, 5); zz = np.r_[z0 + r * (1 - np.cos(q)), np.linspace(z0 + r, z1 - r, m)[1:-1], z1 - r * (1 - np.cos(q[::-1]))]; k = np.r_[r * (1 - np.sin(q)), np.zeros(m - 2), r * (1 - np.sin(q[::-1]))]; return loft(np.c_[np.full(len(zz), cx), np.full(len(zz), cy), zz], a / 2 - k, b / 2 - k, (X, Y), n, e)
def constroi(nome):
    f = dict(FICHA[nome]); L = {"TEO": 1, "DUDU": 1.13, "JANA": .92, "SEUPAULO": 1.06}[nome]; h = 2 * S * {"SEUPAULO": 1.18}.get(nome, 1); W = 2 * S * L; T = 2 * S; D = S * (1.0 + .25 * (nome == "DUDU")); B = .045 * (nome == "DUDU"); P = []; nb = len(OSSOS); f.update(bloco=1)
    J = {"bacia": (0, 0, h), "cintura": (0, 0, h + .10), "peito": (0, 0, h + .22), "pescoco": (0, 0, h + T - .005), "cabeca": (0, 0, h + T + .012)}
    for l, s in (("E", 1), ("D", -1)):
        ax = s * (W / 2 + SA / 2 - .004); zo = h + T - .062; J.update({"clav" + l: (s * .06, 0, zo), "braco" + l: (ax, 0, zo), "ante" + l: (ax, 0, zo - .136), "mao" + l: (ax, 0, zo - .268)}); lx = s * W / 4; J.update({"coxa" + l: (lx, 0, h - .015), "canela" + l: (lx, 0, h * .52), "pe" + l: (lx, 0, .07), "bico" + l: (lx, -.09, .03)})
        for d, y in (("1", .05), ("2", 0), ("3", -.05)): J["d" + d + "a" + l] = (ax, -y * .84, zo - .333); J["d" + d + "b" + l] = (ax, -y * .84, zo - .366)
        J["pola" + l] = (ax - s * .008, -.054, zo - .290); J["polb" + l] = (ax - s * .012, -.084, zo - .314)
    J = {k: np.array(v, float) for k, v in J.items()}
    def add(n, vf, w, mat, cor, **k):
        n += '_%d' % len(P) if any(p['nome'] == n for p in P) else ''; P.append(dict(nome=n, v=vf[0], f=vf[1], w=w / np.maximum(w.sum(1, keepdims=True), 1e-9), mat=mat, cor=hx(cor), **k))
    def W0(v): return np.zeros((len(v), nb))
    def wt(v): w = W0(v); z = v[:, 2] - h; a = sm(.03, .13, z); b = sm(.15, .26, z); w[:, I["bacia"]] = 1 - a; w[:, I["cintura"]] = a * (1 - b); w[:, I["peito"]] = a * b; return w
    fy = lambda x, z: -(D / 2 + B * np.exp(-((z - h - .13) / .12) ** 2) * np.clip(1 - (x / (W / 2)) ** 4, 0, 1))     # frente do tronco
    v, F = caixa(W, D, h - .004, h + T, 0, 0, .034, 88, 34, 8); fr = v[:, 1] < -D * .3; v[fr, 1] += (fy(v[fr, 0], v[fr, 2]) + D / 2); an = v[:, 2] - h; ru = RUGA * .0016 * np.sin(an * 95 + 3 * np.sin(v[:, 0] * 9)) * np.exp(-((an - .10) / .07) ** 2); v[:, 1] += np.sign(v[:, 1]) * ru; add("tronco", (v, F), wt(v), "blusa", f["blusa"])
    def chapa(n, pts, cor, mat="blusa", e=.007, k=10):                       # recorte costurado na frente do tronco (gola, bolso, ziper)
        pts = np.asarray(pts, float); m = len(pts); c = pts.mean(0); V = []
        for esc, al in ((1, .001), (1, e * .7), (.965, e)):
            q = c + (pts - c) * esc; V.append(np.c_[q[:, 0], [fy(a, b) - al for a, b in q], q[:, 1]])
        V = np.concatenate(V); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(2) for j in range(m)]; V = np.r_[V, [[c[0], fy(*c) - e, c[1]]]]; F += [(2 * m + j, 2 * m + (j + 1) % m, 3 * m, 3 * m) for j in range(m)]; add(n, (V, np.array(F)), wt(V), mat, cor)
    ret = lambda x0, x1, z0, z1: [(x0 + (x1 - x0) * u, z0) for u in np.linspace(0, 1, 9)[:-1]] + [(x1, z0 + (z1 - z0) * u) for u in np.linspace(0, 1, 9)[:-1]] + [(x1 + (x0 - x1) * u, z1) for u in np.linspace(0, 1, 9)[:-1]] + [(x0, z1 + (z0 - z1) * u) for u in np.linspace(0, 1, 9)[:-1]]
    z1 = h + T; C2 = {"TEO": "F6F4EC", "DUDU": "B9551C", "JANA": "7A4FA0", "SEUPAULO": "F2EFE6"}[nome]
    if nome == "TEO":
        chapa("ziper", ret(-.008, .008, h + .03, z1 - .07), "F6F4EC", "malha", .005); chapa("puxador", ret(-.007, .007, z1 - .125, z1 - .090), "C9CDD2", "plastico", .011)
        for s in (1, -1): chapa("gola", [(s * a, z1 - b) for a, b in ((.006, .098), (.035, .070), (.086, .046), (.118, .012), (.085, .004), (.045, .004), (.02, .03), (.006, .05))][::s], "F6F4EC", "blusa", .013); chapa("bolso", ret(*sorted((s * .052, s * .150)), h + .072, h + .084), "078077", "blusa", .006); [chapa("cord", ret(*sorted((s * .026, s * .033)), z1 - .175 - .02 * (s > 0), z1 - .078), "F6F4EC", "malha", .016)]
    elif nome == "SEUPAULO":
        for s in (1, -1): chapa("gola", [(s * a, z1 - b) for a, b in ((.004, .055), (.05, .075), (.095, .03), (.09, .004), (.045, .004), (.004, .035))][::s], C2, "blusa", .012)
        [chapa("botao", [(.008 * np.cos(q), z1 - .10 - .07 * i + .008 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 13)[:-1]], "F6F4EC", "plastico", .007) for i in range(5)]; chapa("bolso", ret(.045, .145, h + .20, h + .30), "6C95BA", "blusa", .006)
    else:
        z_ = h + .22; chapa("num", ret(-W * .30, W * .30, z_ - .012, z_ + .012), C2, "blusa", .004); chapa("num2", ret(-W * .30, W * .30, z_ + .030, z_ + .040), "F6F4EC", "blusa", .004)
    vb = caixa(W + .006, D + .008, h - .012, h + .024, 0, 0, .008, 88, 4); fr = vb[0][:, 1] < -D * .3; vb[0][fr, 1] += fy(vb[0][fr, 0], vb[0][fr, 2]) + D / 2; add("barra", vb, wt(vb[0]), "malha", {"TEO": "F6F4EC"}.get(nome, C2 if nome != "SEUPAULO" else f["blusa"]))
    n = 12; q = np.linspace(0, 2 * np.pi, n); vb = loft(np.c_[q * 0, q * 0, z1 + .002 + .010 * np.sin(q)], .066 + .012 * np.cos(q), .066 + .012 * np.cos(q), (X, Y), 40, 2.4, False); add("golab", vb, wt(vb[0]), "malha", C2); vb = loft(np.c_[np.zeros(4), np.zeros(4), np.linspace(z1 - .02, z1 + .05, 4)], np.full(4, .055), np.full(4, .055), (X, Y), 30, 2.2); w = W0(vb[0]); w[:, I["pescoco"]] = 1; add("pescoco", vb, w, "pele", f["pele"])
    vb = caixa(W - .008, S - .006, h - .055, h + .012, 0, 0, .012, 72, 5); w = W0(vb[0]); w[:, I["bacia"]] = 1; add("quadril", vb, w, "calca", f["calca"])
    curta = nome != "TEO"
    for l, s in (("E", 1), ("D", -1)):
        ax, zo = J["braco" + l][0], J["braco" + l][2]; ze = J["ante" + l][2]; zp = J["mao" + l][2]; a = SA
        def wb(v, mao=True): z = v[:, 2]; e = 1 - sm(ze - .045, ze + .045, z); m = 1 - sm(zp - .012, zp + .012, z); w = W0(v); q = sm(zo - .01, zo + .07, z) * .35; w[:, I["mao" + l]] = m; w[:, I["ante" + l]] = (1 - m) * e; w[:, I["braco" + l]] = (1 - m) * (1 - e) * (1 - q); w[:, I["clav" + l]] = (1 - m) * (1 - e) * q; return w
        z2 = ze + .010 if curta else zp + .018; vb = caixa(a, a, z2, z1 - .002, ax, 0, .030, 64, 30, 7); zz = vb[0][:, 2]; ru = RUGA * .0020 * np.sin(zz * 120 + 2 * np.sin(vb[0][:, 0] * 14)) * np.exp(-((zz - ze) / .05) ** 2); vb[0][:, 1] += np.sign(vb[0][:, 1]) * ru; add("manga" + l, vb, wb(vb[0]), "blusa", f["blusa"], tubo=(l, "braco"))
        if not curta:
            for zc in (z1 - .118,): vb = caixa(a + .004, a + .004, zc - .017, zc + .017, ax, 0, .003, 64, 5, 7); add("lista" + l, vb, wb(vb[0]), "blusa", "F6F4EC")
            vb = caixa(a + .006, a + .006, zp + .006, zp + .036, ax, 0, .008, 64, 4, 7); add("punho" + l, vb, wb(vb[0]), "malha", "F6F4EC")
        else: vb = caixa(a + .006, a + .006, z2 - .003, z2 + .020, ax, 0, .007, 64, 4, 7); add("punho" + l, vb, wb(vb[0]), "malha", C2 if nome != "SEUPAULO" else f["blusa"]); vb = caixa(a * .93, a * .93, zp - .01, z2 + .03, ax, 0, .012, 64, 14, 7); add("anteb" + l, vb, wb(vb[0]), "pele", f["pele"])
        vb = caixa(.086, .132, zp - .074, zp + .02, ax, 0, .020, 56, 6, 5); w = W0(vb[0]); w[:, I["mao" + l]] = 1; add("maob" + l, vb, w, "pele", f["pele"])
        for d in "123":                                                      # tres dedos grossos de duas partes
            c = J["d" + d + "a" + l]; m_ = J["d" + d + "b" + l][2]; vb = caixa(.056, .0405, c[2] - .066 - .006 * (d == "2"), c[2] + .018, c[0], c[1], .017, 36, 16, 3.4); e = 1 - sm(m_ - .010, m_ + .010, vb[0][:, 2]); w = W0(vb[0]); w[:, I["d" + d + "b" + l]] = e; w[:, I["d" + d + "a" + l]] = 1 - e; add("dedo" + d + l, vb, w, "pele", f["pele"])
        p0, p1 = J["pola" + l], J["polb" + l]; dr = (p1 - p0) / np.linalg.norm(p1 - p0); u = np.linspace(-.022, .066, 18); k = np.sqrt(np.clip(1 - np.abs((u - .022) / .0445) ** 5, 0, 1)); V, F = loft(p0 + np.outer(u, dr), .0225 * k + .0005, .0235 * k + .0005, (X, np.cross(X, dr) * -1), 30, 3); e = sm(.026, .050, (V - p0) @ dr); w = W0(V); w[:, I["polb" + l]] = e; w[:, I["pola" + l]] = 1 - e; add("dedop" + l, (V, F), w, "pele", f["pele"])
        lx, jo = J["coxa" + l][0], J["canela" + l][2]; pw = W / 2 - .003; berm = nome in ("DUDU", "JANA"); zb = jo - .015 if berm else .072
        def wp(v): z = v[:, 2]; e = 1 - sm(jo - .05, jo + .05, z); w = W0(v); q = sm(h - .06, h + .02, z) * .6; w[:, I["canela" + l]] = e; w[:, I["coxa" + l]] = (1 - e) * (1 - q); w[:, I["bacia"]] = (1 - e) * q; return w
        vb = caixa(pw, S - .004, zb, h + .004, lx, 0, .022, 64, 30, 9); zz = vb[0][:, 2]; ru = RUGA * .0022 * np.sin(zz * 130 + 2 * np.sin(vb[0][:, 0] * 14)) * (np.exp(-((zz - jo) / .05) ** 2) + np.exp(-((zz - zb - .03) / .03) ** 2)); vb[0][:, 1] += np.sign(vb[0][:, 1]) * ru; add("calca" + l, vb, wp(vb[0]), "calca", f["calca"], tubo=(l, "perna")); vb = caixa(pw + .005, S + .002, zb - .002, zb + .024, lx, 0, .006, 64, 4); add("bainha" + l, vb, wp(vb[0]), "calca", "4A6190" if nome == "TEO" else f["calca"])
        if berm: vb = caixa(pw * .9, S * .9, .06, zb + .03, lx, 0, .012, 64, 12); add("perna" + l, vb, wp(vb[0]), "pele", f["pele"])
        def wpe(v): w = W0(v); e = 1 - sm(-.085, -.045, v[:, 1]); w[:, I["bico" + l]] = e; w[:, I["pe" + l]] = 1 - e; return w
        for n_, z0, zf, o, c, m_ in (("tenis", .018, .092, 0, f["tenis"], "tenis"), ("sola", 0, .026, .008, f["sola"], "borracha")): vb = caixa(pw + .004 + o, S + .034 + o, z0, zf, lx, -.014, .016 if n_ == "tenis" else .007, 64, 8, 9); add(n_ + l, vb, wpe(vb[0]), m_, c)
        for i in range(3): yy = -.052 - .022 * i; vb = fio([(lx - .036, yy, .092), (lx, yy, .097), (lx + .036, yy, .092)], [.006, .006], 10, 8, .7); add("cad%d%s" % (i, l), vb, wpe(vb[0]), "malha", f["sola"])
        vb = caixa(pw * .60, .008, .018, .050, lx, -(S / 2 + .029), .003, 24, 4); add("bicot" + l, vb, wpe(vb[0]), "tenis", f["sola"])
    return f, J, P
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in FICHA: f, J, P = constroi(n); np.savez_compressed(f"{sys.argv[1]}/{n}.npz", ficha=np.array(f, object), juntas=np.array(J, object), pecas=np.array(P, object)); print(n, len(P))
