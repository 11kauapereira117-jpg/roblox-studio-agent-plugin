"""Elenco V3.1: cabeca 1/4 do corpo, braco e perna de volume limpo que nascem dentro do tronco, tecido liso fosco, uma silhueta por pessoa. blender -b -P gente31.py -- SAIDA NOME...
Pessoa nova = uma linha em T31. corpo = (meio-ombro, meio-peito, meio-cintura, fundo, barriga, meio-quadril); perna = (coxa, joelho, barra, altura da barra); braco = (ombro, cotovelo, punho).
Pecas: moletom jaqueta:HEX camisa:HEX listra:HEX mochila:HEX curta(manga) cinto:HEX | cabelo: jogado coque cacho | oculos:HEX brinco:HEX bigode"""
import os, sys, json
A31 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A31 + "/../v30"] + [A31 + "/../v%d" % i for i in (29, 28, 27, 26, 25, 24, 23)]
import gente30 as G30
from gente30 import *
bola, membro, maos, HH, HX, HY, Z0, PX = (getattr(R29, k) for k in "bola membro maos HH HX HY Z0 PX".split())
TOPO, CAB, OL, DZ, DO = 1.231, .76, .62, -.048, .046                                             # altura do pescoco, tamanho da cabeca, tamanho do olho
PN, CB = "pano31", "cabelo31"
T31 = {
 "TEO": dict(pele="E3A97E", cor="C8553A", calca="35415F", sapato="EFE9DC", cabelo="3B241B", corpo=(.262, .218, .188, .138, .0, .168), perna=(.090, .074, .066, .075), braco=(.066, .058, .050), L=["moletom", "jogado"], iris="4A3020"),
 "CAMILA": dict(pele="9A6243", cor="3F6590", calca="6E2F46", sapato="E9C46A", cabelo="231614", corpo=(.236, .192, .152, .128, .0, .166), perna=(.092, .098, .124, .055), braco=(.058, .053, .049), L=["jaqueta:E9B44C", "coque", "brinco:E9C46A"], iris="2E1C14"),
 "DUDU": dict(pele="CF9468", cor="6F8F58", calca="B49A6C", sapato="3C3440", cabelo="8A5A30", corpo=(.300, .275, .285, .190, .055, .215), perna=(.128, .128, .134, .330), braco=(.076, .054, .045), L=["curta", "camisa:F1E8D6", "mochila:3F4A66", "cacho", "oculos:2A2430", "meia:F1E8D6"], iris="3E5A7A")}
sm3 = lambda t: t * t * (3 - 2 * t)
def forma(f):
    o, p, c, fu, ba, q = f["corpo"]; H = np.array([.545, .60, .66, .74, .86, .98, 1.08, 1.145, 1.185, 1.215, 1.240, 1.27, 1.31]); X = np.array([.05, q * .92, q, (q + c) / 2, c, (c + p) / 2 + .01, p + .012, o * .99, o * .80, o * .50, .092, .080, .078]); Y = np.array([.04, fu * .92, fu, fu * .98, fu, fu * 1.02, fu * .98, fu * .84, fu * .74, fu * .66, .088, .078, .076])
    d = np.linspace(-.022, .022, 9); s = lambda z, A: np.mean([np.interp(np.asarray(z, float) + k, H, A) for k in d], 0)
    return lambda z: s(z, X), lambda z: s(z, Y), lambda z: ba * np.exp(-((np.asarray(z, float) - .80) / .11) ** 2)
def anel(fx, fy, fb, z0, z1, fo=0, n=60, m=36, e=2.25, tampa=True):
    a = np.arange(n) * 2 * np.pi / n; x, y = np.cos(a), np.sin(a); g = (abs(x) ** e + abs(y) ** e) ** (-1 / e); P = []
    for z in np.linspace(z0, z1, m): k = fo(z) if callable(fo) else fo; P.append(np.c_[x * g * (fx(z) + k), y * g * (fy(z) + k) - fb(z) * np.clip(-y, 0, 1), np.full(n, z)])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + ([tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))] if tampa else []); return np.concatenate(P), F
def gente(f, por):
    fx, fy, fb = forma(f); L = dict((q.split(":") + [""])[:2] for q in f["L"]); cor, cal = hx(f["cor"]), hx(f["calca"]); o = f["corpo"][0]; esc = lambda c, k=.80: np.clip(hx(c) * k if isinstance(c, str) else c * k, 0, 1)
    frente = lambda x, z, k=0: -float((fy(z) + fb(z)) * (1 - min(.97, abs(x) / float(fx(z))) ** 2.25) ** (1 / 2.25)) - k
    por(anel(fx, fy, fb, .545, .70), cal, PN, barra); por(anel(fx, fy, fb, 1.20, 1.31, -.006, m=8), f["pele"], "pele15", lambda p: K.rigido(p, "torso"))
    curto = .725 if "jaqueta" in L else .635; por(anel(fx, fy, fb, curto, 1.238, lambda z: .010 + .010 * np.exp(-((z - curto - .03) / .03) ** 2)), cor, PN, barra)
    if "jaqueta" in L:                                                      # jaqueta curta aberta por cima da blusa
        v, F = anel(fx, fy, fb, .69, 1.236, .006); por((v, F), L["jaqueta"], PN, barra); g = lambda s: [(s * (.050 + .035 * t), frente(.050 + .035 * t, .75 + .43 * t, .016), .75 + .43 * t) for t in np.linspace(0, 1, 13)]
        z = np.linspace(.735, 1.19, 16); a = np.linspace(-1, 1, 7); P = [((.052 + .018 * (q - .735)) * u, frente((.052 + .018 * (q - .735)) * u, q, .0235), q) for q in z for u in a]; por((np.array(P), [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(15) for j in range(6)]), L["jaqueta"], PN, barra)
        for s in (1, -1): por(tubo([(s * .058, frente(.058, 1.09, .026), 1.09), (s * .088, frente(.088, 1.155, .026), 1.155), (s * .100, -.055, 1.222), (s * .055, .078, 1.248), (0, .092, 1.250)], [.014, .032, .034, .032, .030], 14, .5)[:2], esc(cor, .86), PN, barra); por(tubo([(s * .125 + q, frente(.125 + q * s, 1.01, .014), 1.01) for q in np.linspace(-.040, .040, 7)], .011, 8)[:2], esc(cor, .86), PN, barra)
    if "moletom" in L:                                                      # capuz caido nas costas, cordao e bolso
        a = np.linspace(-np.pi * .5 - 2.15, -np.pi * .5 + 2.15, 41) + np.pi; por(tubo([(.118 * np.cos(u), .010 + .112 * np.sin(u), 1.222 + .022 * max(0, np.sin(u))) for u in a], .020 + .040 * np.clip(np.sin(a), 0, 1) ** 1.2 + .010, 16)[:2], esc(cor, .92), PN, barra)
        por(bola((0, .150, 1.135), .125, .062, .098), esc(cor, .92), PN, barra)
        for s in (1, -1): por(tubo([(s * .045, frente(.045, 1.185, .016), 1.185), (s * .048, frente(.048, 1.12, .018), 1.12), (s * .046, frente(.046, 1.05 - .02 * s, .018), 1.05 - .02 * s)], .0062, 8)[:2], "F1E8D6", PN, barra)
        z = np.linspace(.700, .815, 9); a = np.linspace(-1, 1, 15); lar = lambda q: .128 - .045 * sm3(np.clip((q - .725) / .09, 0, 1)); por((np.array([(lar(q) * u, frente(lar(q) * u, q, .010 + .017 * (1 - abs(u) ** 6)), q) for q in z for u in a]), [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(8) for j in range(14)]), esc(cor, .93), PN, barra)
        a = np.linspace(0, 2 * np.pi, 49); e = 2.25; g = (abs(np.cos(a)) ** e + abs(np.sin(a)) ** e) ** (-1 / e); por(tubo([((fx(.645) + .012) * k * np.cos(u), (fy(.645) + .012) * k * np.sin(u), .645) for u, k in zip(a, g)], .015, 10)[:2], esc(cor, .80), PN, barra)
    if "camisa" in L:                                                       # camisa aberta com camiseta clara por baixo e gola
        z = np.linspace(.640, 1.21, 20); a = np.linspace(-1, 1, 9); la = lambda q: .040 + .055 * (q - .64) / .57; por((np.array([(la(q) * u, frente(la(q) * u, q, .0225), q) for q in z for u in a]), [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(19) for j in range(8)]), L["camisa"], PN, barra)
        for s in (1, -1): por(tubo([(s * .092, frente(.092, 1.13, .022), 1.13), (s * .112, frente(.112, 1.185, .016), 1.185), (s * .100, -.045, 1.236), (s * .05, .088, 1.250), (0, .096, 1.250)], [.010, .028, .030, .026, .024], 14, .5)[:2], esc(cor, 1.10), PN, barra)
    if "mochila" in L:
        c = hx(L["mochila"]); y0 = float(fy(.95)); v, F = bola((0, y0 + .075, .93), .178, .092, .215, 34, 22); u = (v - [0, y0 + .075, .93]) / [.178, .092, .215]; v = [0, y0 + .075, .93] + np.sign(u) * abs(u) ** .62 * [.178, .092, .215]; por((v, F), c, PN, barra); v, F = bola((0, y0 + .165, .85), .115, .035, .085, 26, 14); por((v, F), esc(c, 1.25), PN, barra)
        for s in (1, -1): por(tubo([(s * .165, float(fy(.76)) * .5, .76), (s * .172, frente(.172, .84, .018), .84), (s * .165, frente(.165, 1.0, .020), 1.0), (s * .158, frente(.158, 1.12, .022), 1.12), (s * .150, -.02, 1.205), (s * .145, fy(1.10) + .02, 1.12)], .021, 12, .42)[:2], c, PN, barra)
    JO, zo = J["uarmE"][0], J["uarmE"][2]; ro, rc, rp = f["braco"]; lx = f["corpo"][5] * .54
    for l, s in (("E", 1), ("D", -1)):
        zm = J["mao" + l][2]; W = dobra(l, False); x = s * JO; dx = s * (o - DO - JO); A = lambda vf, c, mt, W=W, l=l: por((K.abre(vf[0], l) + [dx, 0, DZ], vf[1]), c, mt, W, K.abre(vf[0], l))
        capa = [(zo + ro * np.sin(q), ro * np.cos(q)) for q in np.linspace(0, np.pi / 2 - .05, 10)]                                             # ombro = meia esfera centrada na junta: gira sem estufar nem abrir
        braco = [(zm + .012, rp), (zm + .05, rp + .004), (zo - .23, rc), (zo - .10, (ro + rc) / 2 + .004)] + capa
        if "curta" in L:
            A(membro(x, [(zm - .010, rp * .84), (zm + .05, rp * .92), (zo - .23, rc * .92), (zo - .08, rc)] + [(zo, rc), (zo + rc * .9, .01)], 26, 34), f["pele"], "pele15"); A(membro(x, [(zo - .175, ro + .014), (zo - .165, ro + .016), (zo - .06, ro + .006)] + capa, 30, 30), cor, PN); A(tubo([(x + (ro + .012) * np.cos(u), (ro + .012) * np.sin(u), zo - .172) for u in np.linspace(0, 2 * np.pi, 33)], .007, 8)[:2], esc(cor, .85), PN)
        else:
            A(membro(x, [(zm - .010, rp * .74), (zm + .06, rp * .78)], 22, 6), f["pele"], "pele15"); A(membro(x, braco, 30, 40), cor, PN); A(membro(x, [(zm + .006, rp * .92), (zm + .010, rp + .001), (zm + .040, rp + .003), (zm + .046, rp * .9)], 28, 12), esc(cor, .82), PN)
        cx, jo, ba, zb = f["perna"]; px = s * PX; WL = dobra(l, True); dl = s * (lx - PX); B = lambda vf, c, mt, W=WL, l=l: por((K.abre(vf[0], l, True) + [dl, 0, 0], vf[1]), c, mt, W, K.abre(vf[0], l, True))
        if zb > .2:
            B(membro(px, [(.075, .046), (.13, .050), (.23, .066), (.33, .062), (.42, .07), (.50, .06)], 24, 26), f["pele"], "pele15"); B(membro(px, [(.07, .054), (.12, .055), (.185, .064), (.19, .066), (.215, .066), (.22, .05)], 24, 22), L.get("meia") or "F1E8D6", PN)
        B(membro(px, [(zb, ba * .93), (zb + .006, ba), (zb + .03, ba), (max(zb + .05, .34), jo), (.55, cx), (.62, cx * .97), (.67, cx * .6), (.69, .01)], 32, 40), cal, PN); B(tubo([(px + ba * np.cos(u), ba * np.sin(u), zb + .022) for u in np.linspace(0, 2 * np.pi, 33)], .005, 6)[:2], esc(cal, .84), PN)
        n = 34; aa = np.arange(n) * 2 * np.pi / n; Q = []; H_ = [(.018, 1.0), (.045, 1.0), (.072, .95), (.098, .82), (.122, .66), (.135, .58)]; R_ = lambda vf, c, mt="sapato31", l=l: por((K.abre(vf[0], l, True) + [dl, 0, 0], vf[1]), c, mt, lambda p, l=l: K.rigido(p, "pe" + l)); fo = lambda y: -.015 + np.where(y < 0, .185, .092) * y
        for z, k in H_: fr = np.clip((z - .045) / .09, 0, 1); Q += [(px + .076 * k * np.cos(w) * (1 - .10 * (np.sin(w) > .3)), (-.015 + (.185 * (1 - .55 * fr) if np.sin(w) < 0 else .092) * k * np.sin(w)), z) for w in aa]
        malha = lambda Q, m: (np.array(Q), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))])
        R_(malha(Q, len(H_)), f["sapato"]); R_(malha([(px + k * .081 * np.cos(w), -.015 + k * (.191 if np.sin(w) < 0 else .097) * np.sin(w), z) for z, k in ((0, .95), (.006, 1.0), (.024, 1.0), (.030, .96)) for w in aa], 4), "F6F1E6" if f["sapato"] != "EFE9DC" else "C9BFAE")
    def mao(v): v = np.array(v, float); c_ = np.array([np.sign(v[:, 0].mean()) * (JO - .045), 0, J["maoE"][2] - .02]); return c_ + (v - c_) * .86      # mao menor em volta do punho
    maos(dict(f, pele=f["pele"]), lambda vf, c, mt, W: por((mao(vf[0]) + [np.sign(np.mean(vf[0][:, 0])) * (o - DO - JO + .045), 0, DZ], vf[1]), c, mt, W, vf[0]))
    f["cabc"] = f["cabelo"]; TBc = lambda c: c
    R29.rosto(dict(f, nariz=.78), por, [q for q in f["L"] if q.split(":")[0] in ("oculos", "bigode")]); HX, HY, Z0, fr, sv = R29.HX, R29.HY, R29.Z0, R29.frente, R29.sv; c = f["cabelo"]
    liso = lambda w, t: .5 + .5 * np.cos(4 * w + 3 * t)
    if "jogado" in L:
        R29.volume(por, c, R29.casca_redonda, lambda w: (.29 + .115 * sv(fr(w)) + .045 * np.cos(w + .5) * fr(w)) if np.sin(w) < .1 else .29 - .15 * sv(min(1, (np.sin(w) - .1) / .55)), lambda w, t: .026 + (.095 * sv(fr(w)) * (.70 + .30 * np.cos(w + .3)) + .020) * np.sin(np.pi * min(1, .2 + .8 * t)) * (.86 + .14 * liso(w, t)), TB)
    if "coque" in L:
        R29.volume(por, c, R29.casca_redonda, lambda w: (.24 + .165 * sv(fr(w)) + .02 * np.cos(w)) if np.sin(w) < .1 else .24 - .12 * sv(min(1, (np.sin(w) - .1) / .5)), lambda w, t: .018 + .016 * np.sin(np.pi * t), TB); P = (0, .10, Z0 + HH + .085); bolas(por, [((P[0] + .080 * np.cos(i * 2.4) * np.sqrt(1 - (1 - 2 * (i + .5) / 26) ** 2), P[1] + .080 * np.sin(i * 2.4) * np.sqrt(1 - (1 - 2 * (i + .5) / 26) ** 2), P[2] + .070 * (1 - 2 * (i + .5) / 26)), .066) for i in range(26)], [c], "m16_cabelo", 14); por(tubo([(.080 * np.cos(u), .075 + .080 * np.sin(u), Z0 + HH + .018) for u in np.linspace(0, 2 * np.pi, 25)], .024, 10)[:2], "C8553A", PN, TB)
    if "cacho" in L:
        R29.volume(por, c, R29.casca_redonda, lambda w: (.29 + .11 * sv(fr(w))) if np.sin(w) < .1 else .29 - .15 * sv(min(1, (np.sin(w) - .1) / .55)), lambda w, t: .040 + (.030 + .040 * sv(fr(w))) * np.sin(np.pi * min(1, .25 + .75 * t)) + .026 * np.sin(7 * w + 1.5) * np.cos(11 * t + 2 * np.sin(3 * w)) * (1 - t ** 3), TB)
    if "brinco" in L:
        for s in (1, -1): por(tubo([(s * (HX + .012), -.008 + .034 * np.cos(u), Z0 + .135 + .034 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 25)], .0075, 8)[:2], L["brinco"], "m16_metal", TB)
_a30 = K.ator
def ator31(n, f, d=1.0):
    if n not in T31: return _a30(n, f, d)
    f = dict(T31[n]); S = []; ca, o = K.OSSOS.index("cabeca"), np.array([0, 0, TOPO])
    def por(vf, c, mat, W, ref=None, uv=None):                              # ref = a mesma peca antes de ir para o ombro ou quadril estreito: e nela que o peso das juntas e calculado
        c = hx(c) if isinstance(c, str) else np.asarray(c); v = np.array(vf[0], float); w = W(v if ref is None else np.array(ref, float)) if callable(W) else W; u = v[:, [0, 2]].copy(); k = (w[:, ca] > .99)[:, None]
        S.append([np.where(k, o + (v - o) * CAB, v), vf[1], np.broadcast_to(c, (len(v), 3)).copy(), {"m16_cabelo": CB, "pano17": PN}.get(mat, mat), w, u])
    gente(f, por); return S
K.ator = ator31
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0; N = a[1:]
    K.exportar(a[0], {n: dict(pele=T31[n]["pele"], cabc=T31[n]["cabelo"], tcab=1.0, iris=T31[n]["iris"]) for n in N}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in N:
        g = j["gente"][n]; c = T31[n]["corpo"]; g["junta"] = {k: ([np.sign(v[0]) * (c[0] - DO), v[1] + DZ, *v[2:]] if k[:-1] in ("uarm", "farm", "mao") else [np.sign(v[0]) * c[5] * .54, *v[1:]] if k[:-1] in ("coxa", "canela", "pe") else v) for k, v in j["junta"].items()}; g["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; g["olho"] = OL; g["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
