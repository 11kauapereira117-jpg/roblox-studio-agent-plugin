"""Corpo ARREDONDADO dos gigantes (V2.7). Os pequenos seguem de bloco; o gigante e boneco macio: cabeca ovalada, nariz, orelha, ombro caido, braco e perna que afinam.
Mesmas juntas do corpo de bloco: toda pose, camera e contato continua valendo. Ficha com "red" = lista de pecas."""
import numpy as np
import gente15 as G15
import gente17 as G17
from gente17 import K, V, J, M, hx, barra, dobra, tubo, mecha
from gente18 import gira, bolas, TB
HX, HY, HH = .262, .240, .535; ZT = M["topo"]; Z0 = ZT - .004; PX = J["coxaE"][0]
PERFIL = np.array([[.545, .05, .04], [.56, .17, .13], [.60, .250, .180], [.68, .288, .210], [.80, .300, .222], [.95, .322, .220], [1.06, .358, .205], [1.13, .372, .188], [1.175, .335, .168], [1.215, .225, .145], [1.245, .13, .115], [1.29, .105, .10], [1.32, .10, .095]])
BAR = [0.0]
def suave(z, c): d = np.linspace(-.028, .028, 9); z = np.asarray(z, float); return np.mean([np.interp(z + q, PERFIL[:, 0], PERFIL[:, c]) for q in d], 0) + BAR[0] * (.45 if c == 1 else 1) * np.exp(-((z - .80) / .135) ** 2)
def tronco(folga=0, z0=.545, z1=1.30, n=56, m=44, e=2.3):
    a = np.arange(n) * 2 * np.pi / n; P = []
    for z in np.linspace(z0, z1, m):
        x, y = np.cos(a), np.sin(a); f = (abs(x) ** e + abs(y) ** e) ** (-1 / e); P += list(np.c_[x * f * (suave(z, 1) + folga), y * f * (suave(z, 2) + folga), np.full(n, z)])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]; return np.array(P), F
def cola(vf, s=-1, e=2.3):
    """Leva uma chapa plana (y perto de 0) para a curva do peito (s=-1) ou das costas (s=1)."""
    v = np.array(vf[0], float); rx, ry = suave(v[:, 2], 1), suave(v[:, 2], 2); v[:, 1] = s * (ry * (1 - np.clip(abs(v[:, 0]) / rx, 0, .97) ** e) ** (1 / e) + s * v[:, 1] ); return v, vf[1]
def membro(x, L, n=24, m=30, achata=1.0, dy=None):
    L = np.array(L, float); z = np.linspace(L[0, 0], L[-1, 0], m); zz = z if L[0, 0] < L[-1, 0] else z; o = np.argsort(L[:, 0]); d = np.linspace(-.016, .016, 5); r = np.mean([np.interp(z + q, L[o, 0], L[o, 1]) for q in d], 0)
    r[0] = max(.004, L[0, 1]); r[-1] = max(.004, L[-1, 1]); a = np.arange(n) * 2 * np.pi / n; y = np.interp(z, L[o, 0], L[o, 2]) if L.shape[1] > 2 else 0 * z
    P = np.concatenate([np.c_[x + r[i] * np.cos(a), y[i] + r[i] * achata * np.sin(a), np.full(n, z[i])] for i in range(m)]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]; return P, F
def bola(p, rx, ry=None, rz=None, n=22, m=14):
    ry = ry or rx; rz = rz or rx; a = np.arange(n) * 2 * np.pi / n; b = np.linspace(-np.pi / 2 + .02, np.pi / 2 - .02, m); P = [(p[0] + rx * np.cos(q) * np.cos(w), p[1] + ry * np.cos(q) * np.sin(w), p[2] + rz * np.sin(q)) for q in b for w in a]
    return np.array(P), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
def raio(u): return np.sin(np.arccos(np.clip(1 - 2 * u, -1, 1))) ** .84 * (1 + .075 * np.sin(np.pi * np.clip(1 - u * 1.9, 0, 1)) - .03 * u)
def pele_cab(x, z): u = np.clip((z - Z0 + .012) / HH, .02, .98); k = np.clip(abs(x) / (HX * raio(u)), 0, .97); return -HY * raio(u) * np.sqrt(1 - k * k)     # y da face
def cab(folga=1.0, n=64, m=44): return gira(HH, lambda u: HX * raio(u) * folga, lambda u: HY * raio(u) * folga, Z0 - .012, n, m)
def calota(c, por, linha=.355, nuca=.10, g=.030):
    """Cabelo liso que encosta na cabeca redonda; linha = altura da franja, nuca = ate onde desce atras."""
    n, m = 64, 18; P = []; a = np.arange(n) * 2 * np.pi / n
    for t in np.linspace(0, 1, m):
        for w in a:
            y = np.sin(w); k = np.clip((-y + .15) / .75, 0, 1); k = k * k * (3 - 2 * k); b = nuca + (linha - nuca) * k; h = b + (HH + g * .6 - b) * np.sin(t * np.pi / 2); u = np.clip((h + .012) / (HH + g), 0, 1); r = raio(min(u, .995)) if t < 1 else .02; e = g * min(1, .25 + t * 5); P.append(((HX * r + e * (r > .1)) * np.cos(w), (HY * r + e * (r > .1)) * np.sin(w), Z0 + h))
    por((np.array(P), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple((m - 1) * n + j for j in range(n))]), c, "m16_cabelo", TB)
def noz(w, h, r=.98): return HX * raio(h) * r * np.cos(w), HY * raio(h) * r * np.sin(w), Z0 - .012 + HH * h
def penteado(q, c, por):
    c2 = np.clip(hx(c) * 1.25 + .02, 0, 1); T = TB
    if q == "cachos":
        calota(c, por, .40, .12); L = []
        for i in range(120):
            h = .30 + .72 * ((i + .5) / 120); w = i * 2.39996; y = np.sin(w); lim = .30 + .50 * np.clip((-y + .1) / .8, 0, 1)
            if h > lim: x, y, z = noz(w, min(h, .985), 1.02); L.append(((x, y, z + (.02 if h > .9 else 0)), .058 + .012 * (i % 3)))
        L += [((-.17 + .057 * i, pele_cab(-.17 + .057 * i, Z0 + .43) - .006, Z0 + .435 - .012 * (i % 2)), .044) for i in range(7)]; bolas(por, L, [c, c2, c], "m16_cabelo", 12)
    elif q in ("curto", "arrepiado"):
        calota(c, por, .405, .11)
        for i in range(9):
            x = -.19 + .047 * i; y = pele_cab(x * .9, Z0 + .43) + .01; alto = .075 if q == "arrepiado" else .03; por(mecha((x * .8, y + .10, Z0 + .50), (x, y - .035, Z0 + .52 + alto), ((x * 1.15 + (.03 if q == "curto" else 0)), y - .030, Z0 + .43 + (.10 if q == "arrepiado" else 0) + .012 * (i % 2)), .046), (c, c2)[i % 2], "m16_cabelo", T)
        if q == "arrepiado":
            for i in range(16): w = i * 2.4; r = .3 + .6 * ((i * .37) % 1); x, y = HX * .75 * r * np.cos(w), HY * .75 * r * np.sin(w); por(mecha((x * .8, y * .8, Z0 + .50), (x, y, Z0 + .59), (x * 1.35, y * 1.35, Z0 + .63 + .02 * (i % 3)), .052), (c, c2)[i % 2], "m16_cabelo", T)
    elif q == "topete":
        calota(c, por, .40, .10); [por(mecha((-.12 + .05 * i, -.12, Z0 + .50), (-.10 + .055 * i, -.30, Z0 + .60 + .02 * i), (-.02 + .06 * i, -.235, Z0 + .50 + .035 * i), .062), (c, c2)[i % 2], "m16_cabelo", T) for i in range(6)]
    elif q == "calvo":
        L = []
        for i in range(46):
            w = -.32 + (np.pi + .64) * i / 45
            for h in (.40, .50, .60): x, y, z = noz(w, h, 1.0); L.append(((x, y, z), .040 + .006 * ((i + int(h * 10)) % 3)))
        bolas(por, L, [c, c2], "m16_cabelo", 9)
def rosto(f, por, L):
    pele = hx(f["pele"]); por(cab(), f["pele"], "rosto5", TB); nz = np.clip(pele * np.array([1.02, .86, .82]), 0, 1); ng = f.get("nariz", 1.0)
    por(bola((0, pele_cab(0, Z0 + .175) - .010, Z0 + .172), .040 * ng, .040 * ng, .034 * ng), nz, "pele15", TB)
    for s in (1, -1):
        por(bola((s * HX * .985, .015, Z0 + .235), .030, .046, .062), pele, "pele15", TB); por(bola((s * (HX * .985 + .014), .000, Z0 + .235), .020, .028, .040), nz, "pele15", TB)
    c = f["cabc"]
    for q in L:
        n, *a = q.split(":")
        if n == "bigode":
            for s in (1, -1): por(mecha((s * .002, pele_cab(0, Z0 + .135) - .016, Z0 + .140), (s * .085, pele_cab(.08, Z0 + .13) - .034, Z0 + .150), (s * .150, pele_cab(.15, Z0 + .11) - .012, Z0 + .088 + float(a[0] if a else 0)), .036), c, "m16_cabelo", TB)
        elif n == "oculos":
            for s in (1, -1): por(tubo([(s * (.095 + .074 * np.cos(u)), pele_cab(.095 + .074 * np.cos(u), Z0 + .225 + .076 * np.sin(u)) - .016, Z0 + .226 + .078 * np.sin(u)) for u in np.linspace(0, 6.284, 33)], .0085, 8)[:2], a[0], "m16_metal", TB); por(tubo([(s * .168, pele_cab(.168, Z0 + .235) - .012, Z0 + .235), (s * .255, -.09, Z0 + .245), (s * .272, .0, Z0 + .25)], .008, 6)[:2], a[0], "m16_metal", TB)
        elif n == "faixa": por(tubo([(HX * raio(.80) * 1.03 * np.cos(u), HY * raio(.80) * 1.03 * np.sin(u), Z0 + .425) for u in np.linspace(0, 2 * np.pi, 49)], .026, 10)[:2], a[0], "pano17", TB)
        elif n == "costura":
            P = [(.232, Z0 + .13 + .055 * i) for i in range(4)]; y = lambda x, z: pele_cab(x, z) - .004; por(tubo([(.232, y(.232, z), z) for z in np.linspace(Z0 + .10, Z0 + .33, 9)], .005, 6)[:2], "5A3A2A", "pano17", TB); [por(tubo([(x - .022, y(x - .022, z), z), (x + .012, y(x + .012, z), z + .008)], .0065, 6)[:2], "5A3A2A", "pano17", TB) for x, z in P]
        else: penteado(n, c, por)
def gigante(f, por, num, digito):
    BAR[0] = f.get("barriga", 0.0); L = f["red"]; cor_ = f["casaco"]; op = dict(q.split("=") for q in L if "=" in q); terno = "terno" in L; short = op.get("calcao", f["calca"]); meia = op.get("meia", "FFFFFF"); gola = op.get("gola", "FFFFFF"); mg = op.get("manga", cor_)
    v, F = tronco(); z = v[:, 2]; c = np.where((z < .655)[:, None], hx(f["calca"] if terno else short), hx(cor_)); por((v[:], F), c, "pano17", barra); v, F = tronco(.004, 1.235, 1.31, m=10); por((v, F), f["pele"], "pele15", lambda p: K.rigido(p, "torso"))
    por(tubo([(.150 * np.cos(u), .128 * np.sin(u) - .008, 1.228 + .018 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 41)], .024, 10)[:2], "FFFFFF" if terno else gola, "pano17", barra)
    a = np.linspace(0, 2 * np.pi, 57); rx, ry = suave(.655, 1) + .006, suave(.655, 2) + .006; e = 2.3; q = (abs(np.cos(a)) ** e + abs(np.sin(a)) ** e) ** (-1 / e); por(tubo([(rx * k * np.cos(u), ry * k * np.sin(u), .655) for u, k in zip(a, q)], .017, 8)[:2], "1C1A24" if terno else gola, "pano17", barra)
    for l, s in (("E", 1), ("D", -1)):
        ox = J["uarm" + l][0]; zu = J["uarm" + l][2]; zm = J["mao" + l][2]; W = dobra(l, False); x = ox - s * .045
        bra = membro(x, [(zm - .010, .050), (zm + .03, .056), (zu - .30, .078), (zu - .20, .074), (zu - .08, .090), (zu + .0, .085), (zu + .040, .050), (zu + .055, .01)]); por((K.abre(bra[0], l), bra[1]), cor_ if terno else f["pele"], "pano17" if terno else "pele15", W)
        if not terno:
            mn = membro(x - s * .004, [(zu - .175, .116), (zu - .15, .122), (zu - .05, .126), (zu + .01, .112), (zu + .050, .074), (zu + .068, .01)], 28, 22); por((K.abre(mn[0], l), mn[1]), mg, "pano17", W); an = tubo([(x - s * .004 + .119 * np.cos(u), .119 * np.sin(u), zu - .165) for u in np.linspace(0, 2 * np.pi, 33)], .012, 8)[:2]; por((K.abre(an[0], l), an[1]), gola, "pano17", W)
        else:
            mn = membro(x, [(zm + .012, .066), (zu - .28, .092), (zu - .08, .114), (zu + .01, .106), (zu + .055, .070), (zu + .072, .01)], 28, 26); por((K.abre(mn[0], l), mn[1]), cor_, "pano17", W); an = tubo([(x + .062 * np.cos(u), .062 * np.sin(u), zm + .012) for u in np.linspace(0, 2 * np.pi, 25)], .013, 8)[:2]; por((K.abre(an[0], l), an[1]), "FFFFFF", "pano17", W)
        px = s * PX; WL = dobra(l, True); per = membro(px, [(.075, .058), (.12, .062), (.24, .088), (.33, .080), (.42, .094), (.60, .118), (.66, .06), (.67, .01)]); por((K.abre(per[0], l, True), per[1]), f["calca"] if terno else f["pele"], "pano17" if terno else "pele15", WL)
        if terno: ca = membro(px, [(.055, .092), (.30, .104), (.55, .136), (.655, .11), (.67, .01)], 28, 26); por((K.abre(ca[0], l, True), ca[1]), f["calca"], "pano17", WL)
        else:
            sh = membro(px, [(.375, .148), (.39, .152), (.52, .146), (.62, .132), (.67, .08), (.68, .01)], 28, 24); por((K.abre(sh[0], l, True), sh[1]), short, "pano17", WL); an = tubo([(px + .150 * np.cos(u), .150 * np.sin(u), .383) for u in np.linspace(0, 2 * np.pi, 37)], .010, 8)[:2]; por((K.abre(an[0], l, True), an[1]), gola, "pano17", WL)
            me = membro(px, [(.07, .066), (.12, .069), (.22, .095), (.29, .092), (.305, .094), (.31, .07)], 26, 20); por((K.abre(me[0], l, True), me[1]), meia, "pano17", WL); an = tubo([(px + .093 * np.cos(u), .093 * np.sin(u), .300) for u in np.linspace(0, 2 * np.pi, 29)], .013, 8)[:2]; por((K.abre(an[0], l, True), an[1]), short if meia != short else "FFFFFF", "pano17", WL)
        P_ = lambda vf, cc, mt="m16_plastico", l=l: por((K.abre(vf[0], l, True), vf[1]), cc, mt, lambda p, l=l: K.rigido(p, "pe" + l))
        n = 30; aa = np.arange(n) * 2 * np.pi / n; Q = []; H_ = [(.0, .90), (.012, 1.0), (.04, 1.0), (.072, .93), (.10, .78), (.128, .62), (.145, .55)]
        for z, k in H_:
            fr = np.clip((z - .04) / .10, 0, 1)
            for w in aa: y = np.sin(w); Q.append((px + .098 * k * np.cos(w) * (1.0 - .12 * (y > .3)), (.205 * (1 - .52 * fr) if y < 0 else .105) * k * y - .02 + .02 * fr, z))
        P_((np.array(Q), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(H_) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((len(H_) - 1) * n + j for j in range(n))]), f["sapato"]); P_(tubo([(px + .100 * np.cos(w), (.207 if np.sin(w) < 0 else .107) * np.sin(w) - .02, .014) for w in np.linspace(0, 2 * np.pi, 41)], .013, 8)[:2], "FFFFFF")
        for i in range(3): P_(tubo([(px - .045, -.075 - .032 * i, .122 - .014 * i), (px, -.080 - .034 * i, .134 - .016 * i), (px + .045, -.075 - .032 * i, .122 - .014 * i)], .0075, 6)[:2], "FFFFFF", "pano17")
    if num:
        for s, z0, z1, w in ((1, .80, 1.08, .165), (-1, .90, 1.055, .095)):
            pr = lambda vf, cc, mt, W, s=s: por(cola((vf[0] * [1, 0, 1] + np.c_[0 * vf[0][:, 0], vf[0][:, 1] - vf[0][:, 1].mean(), 0 * vf[0][:, 0]], vf[1]), s), cc, mt, W); xs = [0] if len(num) == 1 else [-s_ * w * .68 for s_ in ((-1 if s > 0 else 1), (1 if s > 0 else -1))]
            for d, x0 in zip(num, xs): digito(d, x0, 0, z0, z1, w, pr, op.get("num", "FFFFFF"), barra, -s)
    for q in L:
        chapa = lambda w, za, zb, x=0, e=.012: cola(G15.bloco(w, e, za, zb, .004, 6, (x, 0)))
        if q == "terno":
            v, F = chapa(.17, .82, 1.215, 0, .010); v[:, 0] *= np.clip((v[:, 2] - .80) / .40, .05, 1); por((v, F), "FFF8EA", "pano17", barra); v, F = chapa(.055, .84, 1.19, 0, .030); por((v, F), "FFC61A", "pano17", barra)
            for s in (1, -1): por(tubo([(s * (.012 + .10 * t), float(cola((np.array([[s * (.012 + .10 * t), .012, .82 + .40 * t]]), 0))[0][0, 1]), .82 + .40 * t) for t in np.linspace(0, 1, 9)], [.012, .030, .040, .044, .044, .042, .038, .034, .028], 8)[:2], np.clip(hx(cor_) * .75, 0, 1), "pano17", barra)
            bolas(por, [((0, float(cola((np.array([[0, .012, z]]), 0))[0][0, 1]), z), .016) for z in (.72, .78)], ["FFC61A"], "m16_metal", 10)
        elif q == "remendo": por(chapa(.10, .73, .82, -.13), "FFE27A", "pano17", barra); [por(chapa(.006, .72 + .03 * i, .735 + .03 * i, -.13 + s * .05, .02), "1F9A50", "pano17", barra) for i in range(4) for s in (1, -1)]
        elif q == "apito":
            y = lambda x, z: float(cola((np.array([[x, .010, z]]), 0))[0][0, 1]); por(tubo([(-.13, -.10, 1.235), (-.10, y(-.10, 1.15), 1.15), (0, y(0, 1.05) - .01, 1.05), (.10, y(.10, 1.15), 1.15), (.13, -.10, 1.235)], .0085, 6)[:2], "FFFFFF", "pano17", barra); por(bola((0, y(0, 1.03) - .02, 1.03), .034, .024, .026), "FFC61A", "m16_plastico", barra); por(chapa(.10, .93, 1.03, .16), "14D0C0", "pano17", barra)
    rosto(f, por, [q for q in L if "=" not in q and q not in ("terno", "remendo", "apito")])

def maos(f, por, luva=None):
    """Mao de quatro dedos macia, meio fechada; a luva e a mesma mao inchada."""
    g = 1.32 if luva else 1.0; c = luva or f["pele"]; mt = "m16_borracha" if luva else "pele15"
    for l, s in (("E", 1), ("D", -1)):
        x = J["uarm" + l][0] - s * .045; zm = J["mao" + l][2]; W = lambda p, l=l: K.rigido(p, "mao" + l)
        def so(vf, cc=c, m=mt, l=l, W=W): por((K.abre(vf[0], l), vf[1]), cc, m, W)
        so(bola((x, -.004, zm - .052), .046 * g, .064 * g, .070 * g))
        for i, (y, h) in enumerate(((-.046, .070), (-.016, .082), (.016, .078), (.044, .062))): so(tubo([(x, y * g, zm - .075), (x - s * .004, y * 1.12 * g, zm - .115), (x - s * .018, y * 1.12 * g, zm - .115 - h * .55), (x - s * .036, y * 1.08 * g, zm - .115 - h)], [.018 * g, .0185 * g, .017 * g, .011 * g], 12)[:2])
        so(tubo([(x - s * .010, -.040 * g, zm - .020), (x - s * .026, -.076 * g, zm - .050), (x - s * .034, -.088 * g, zm - .092)], [.021 * g, .020 * g, .013 * g], 12)[:2])
        if luva: so(tubo([(x + .066 * np.cos(u), .066 * np.sin(u), zm + .010) for u in np.linspace(0, 2 * np.pi, 25)], .020, 10)[:2], "2A2440", "pano17")
