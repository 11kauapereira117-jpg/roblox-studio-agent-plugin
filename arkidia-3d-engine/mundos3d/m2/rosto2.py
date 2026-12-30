"""Rosto do motor 2, refeito a cada quadro: bochecha, queixo, palpebras, sobrancelhas e boca sao malha que muda de forma (nada de figurinha trocada)."""
import numpy as np
from gente2 import loft, fio, hx, sm, curva
NEUTRO = dict(olhox=0, olhoz=0, palpE=.10, palpD=.10, baixoE=.02, baixoD=.02, tiltE=0, tiltD=0, sobE=0, sobD=0, angE=0, angD=0, arco=.5, abre=0, larg=1, sorri=.15, bico=0, torto=0, dentes=.5, lingua=.3, boca_y=0, pupila=1, incha=0, lagrima=0, corado=.35, treme=0)
RX = {   # so diferencas do neutro. sob = altura, ang>0 = triste/preocupada (ponta de dentro sobe), ang<0 = brava
 "neutro": {}, "leve": dict(sorri=.5, larg=1.05), "malandro": dict(sorri=.55, torto=.6, palpE=.28, palpD=.18, sobE=-.15, sobD=.45, angD=.1, baixoE=.14, baixoD=.1),
 "riso": dict(abre=.75, sorri=.85, larg=1.35, palpE=.30, palpD=.30, baixoE=.34, baixoD=.34, sobE=.45, sobD=.45, dentes=1, lingua=.6), "gargalha": dict(abre=1, sorri=1, larg=1.5, palpE=.93, palpD=.93, baixoE=.30, baixoD=.30, sobE=.55, sobD=.55, dentes=1, lingua=.8, corado=.8),
 "surpresa": dict(abre=.62, larg=.62, bico=.5, sorri=-.1, palpE=-.06, palpD=-.06, sobE=1, sobD=1, arco=1, pupila=.82, dentes=.2), "susto": dict(abre=1, larg=1.0, sorri=-.35, palpE=-.10, palpD=-.10, baixoE=-.05, baixoD=-.05, sobE=1.15, sobD=1.15, angE=.4, angD=.4, arco=.7, pupila=.62, dentes=.7, lingua=.5),
 "medo": dict(abre=.28, larg=1.25, sorri=-.65, palpE=-.02, palpD=-.02, sobE=.7, sobD=.7, angE=1, angD=1, arco=.1, pupila=.7, dentes=1.0, treme=1), "triste": dict(sorri=-.75, larg=.85, palpE=.36, palpD=.36, tiltE=.35, tiltD=.35, sobE=.15, sobD=.15, angE=1, angD=1, arco=.15, corado=.5),
 "choro": dict(abre=.36, sorri=-1, larg=1.05, palpE=.55, palpD=.55, baixoE=.22, baixoD=.22, tiltE=.4, tiltD=.4, sobE=.25, sobD=.25, angE=1.25, angD=1.25, arco=0, dentes=.5, lagrima=1, corado=.9, treme=.8), "forca_riso": dict(sorri=.35, larg=1.0, torto=.2, palpE=.28, palpD=.28, tiltE=.3, tiltD=.3, baixoE=.18, baixoD=.18, sobE=.35, sobD=.35, angE=1.05, angD=1.05, arco=.1, lagrima=.7, corado=.6),
 "desconfia": dict(sorri=-.2, torto=-.7, larg=.8, palpE=.46, palpD=.34, baixoE=.26, baixoD=.18, sobE=-.45, sobD=.75, angE=-.5, angD=0, arco=.4), "bravo": dict(abre=.12, sorri=-.6, larg=1.0, palpE=.30, palpD=.30, tiltE=-.35, tiltD=-.35, baixoE=.15, baixoD=.15, sobE=-.65, sobD=-.65, angE=-1.1, angD=-1.1, arco=.2, dentes=1),
 "nojo": dict(abre=.10, sorri=-.7, torto=.6, larg=.9, palpE=.40, palpD=.28, baixoE=.3, baixoD=.2, sobE=-.4, sobD=.1, angE=-.7, angD=-.2), "boca_cheia": dict(incha=1, sorri=.15, larg=.55, palpE=-.02, palpD=-.02, sobE=.7, sobD=.7, angE=.3, angD=.3, pupila=.85), "alivio": dict(abre=.18, sorri=.3, larg=.75, palpE=.86, palpD=.86, sobE=.4, sobD=.4, angE=.5, angD=.5), "forca": dict(abre=.20, larg=1.3, sorri=-.35, palpE=.52, palpD=.52, baixoE=.40, baixoD=.40, sobE=-.5, sobD=-.5, angE=-.8, angD=-.8, dentes=1.2, corado=1, treme=.6), "pidao": dict(sorri=-.15, larg=.6, bico=.3, palpE=-.02, palpD=-.02, sobE=.75, sobD=.75, angE=1.1, angD=1.1, arco=.2, pupila=1.3)}
CH = list(NEUTRO)
def vetor(n):
    d = dict(NEUTRO)
    for q in (n if isinstance(n, (list, tuple)) else [n]): d.update(RX[q] if isinstance(q, str) else q)
    return [d[k] for k in CH]
A0, B0, C0 = .130, .125, .135
E1, E2 = 2.5, 5.0                                                          # contorno visto de cima (2 = cilindro) e de lado (alto = bloco)
def norma(D): D = np.abs(D); return ((D[..., 0] ** E1 + D[..., 1] ** E1) ** (E2 / E1) + D[..., 2] ** E2) ** (-1 / E2)
class Rosto:
    bocao, fina, treme_ = 1., 1., 1.                                         # tamanho da boca, espessura da sobrancelha (brinca6 muda; episodios antigos ficam iguais)
    def __init__(s, f):
        s.f = f; s.nome = "TEO" if f["bone"] else "DUDU"; s.cx = np.array([0, 0, .136]); s.la, s.al = f["larg"], f["alto"]; s.A, s.B, s.C = A0 * s.la, B0, C0 * s.al; nt, nf = 150, 110
        # malha mais fina na frente
        a = np.linspace(-np.pi, np.pi, nt, endpoint=False); a = a - .45 * np.sin(a); z = np.linspace(-1, 1, nf); ph = z * np.pi / 2; T, Ph = np.meshgrid(a, ph); D = np.stack([np.sin(T) * np.cos(Ph), -np.cos(T) * np.cos(Ph), np.sin(Ph)], -1).reshape(-1, 3); k = norma(D); s.q = D * k[:, None]; s.fc = np.array([(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(nf - 1) for j in range(nt)]); s.pele = hx(f["pele"])
        s.ez = .004 * s.al; s.ex = .050 * s.la; s.ew, s.eh = .0265, .0350; s.mz = -.070 * s.al
    def forma(s, z): u = z / s.C; return 1 + .012 * np.exp(-((u + .45) / .35) ** 2)          # queixo mais fino, bochecha cheia
    def frente(s, x, z, q=None, nariz=True):                                 # y da pele em (x, z)
        if q is not None: z = z - s.queixo(z, q); z = z - s.queixo(z, q) + s.queixo(z, q)
        k = s.forma(z); r = np.clip(np.clip(1 - np.abs(z / s.C) ** E2, 0, 1) ** (E1 / E2) - np.abs(x / (s.A * k)) ** E1, 0, 1); y = -s.B * r ** (1 / E1) * (1 - .05 * sm(-.3, -1, z / s.C))
        if nariz: y = y - .0 * np.exp(-(x / .0135) ** 2 - ((z + .036) / .0125) ** 2)
        if q is not None: y = y - s.mexe(x, z, q)
        return y
    def mexe(s, x, z, q):                                                    # carne: bochecha sobe no sorriso, enche com ar, testa franze
        so = max(q["sorri"], 0) * (.6 + .5 * q["abre"]); r = 0
        for l, g in (("E", 1), ("D", -1)): b = q["torto"] * g; r = r + (.0085 * so * (1 + .5 * b)) * np.exp(-((x * g - .088) / .026) ** 2 - ((z + .056 - .010 * so) / .022) ** 2) + .034 * q["incha"] * np.exp(-((x * g - .078) / .040) ** 2 - ((z + .088) / .040) ** 2) + .004 * max(-q["ang" + l], 0) * np.exp(-((x * g - .02) / .014) ** 2 - ((z - .062) / .016) ** 2)
        return r
    def cabeca(s, q):
        v = s.q * [s.A, s.B, s.C]; k = s.forma(v[:, 2]); v[:, 0] *= k; fr = sm(.2, -.35, v[:, 1] / s.B) if False else sm(-.15, .45, -v[:, 1] / s.B); v[:, 1] *= 1 - .05 * sm(-.3, -1, v[:, 2] / s.C)
        x, z = v[:, 0].copy(), v[:, 2].copy(); v[:, 1] -= fr * (s.mexe(x, z, q) + .0 * np.exp(-(x / .0135) ** 2 - ((z + .036) / .0125) ** 2)); inc = q["incha"]; v[:, 0] += np.sign(x) * .030 * inc * np.exp(-((z + .088) / .05) ** 2) * sm(-.6, .3, -v[:, 1] / s.B) * np.abs(x) / s.A
        des = s.queixo(z, q) * fr; v[:, 2] += des
        cor = np.repeat(s.pele[None], len(v), 0); ro = (np.exp(-((np.abs(x) - .090 * s.la) / .026) ** 2 - ((z + .046) / .020) ** 2)) * fr * q["corado"] * .45; cor = cor * (1 - np.outer(ro, [.02, .42, .40])); return v, s.fc, cor
    def queixo(s, z, q): return -.022 * q["abre"] * sm(s.mz + .012, s.mz - .055, z)
    def disco(s, l, q, n=44, m=20):                                          # globo do olho: oval que salta um pouco da pele
        g = 1 if l == "E" else -1; r = np.sin(np.linspace(0, 1, m) * np.pi / 2); t = np.linspace(0, 2 * np.pi, n, endpoint=False); U = np.outer(r, np.cos(t)).ravel(); W = np.outer(r, np.sin(t)).ravel(); return s.noolho(U, W, g, 0), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], np.c_[U * g, W, U * 0]
    def noolho(s, U, W, g, sobe):
        x = g * s.ex + U * s.ew; z = s.ez + W * s.eh; r = np.clip(1 - U * U - W * W, 0, 1); return np.c_[x, s.frente(x, z, nariz=False) + .0015 - .0045 * np.sqrt(r) - sobe, z]
    def palpebra(s, l, q, cima=True):
        g = 1 if l == "E" else -1; n = 36; u = np.sin(np.linspace(-1, 1, n) * np.pi / 2) * .999; bo = np.sqrt(1 - u * u); fe = q[("palp" if cima else "baixo") + l]; dentro = -u * g                      # +1 = canto de dentro
        if cima: k = np.clip(fe - q["tilt" + l] * .22 * dentro * (1 if fe < .9 else 0), -.12, 1); lin = bo * (1 - 2 * k) + (.10 * k * (1 - u * u)); lin = np.minimum(lin, bo * 1.02)
        else: k = np.clip(fe, -.08, 1); lin = -bo * (1 - 2 * k) + .10 * k * (1 - u * u); lin = np.maximum(lin, -bo * 1.02)
        m = 9; ex = 1.12; V = []; top = bo * ex * (1 if cima else -1)
        for i, a in enumerate(np.linspace(0, 1, m)): V.append(s.noolho(u * (ex - (ex - 1) * a), top * (1 - a) + lin * a, g, .0020 * sm(0, .35, a) + .0013))
        V.append(s.noolho(u, lin + (.012 if cima else -.012), g, .0002)); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m) for j in range(n - 1)]; return np.concatenate(V), F, s.noolho(u, lin, g, .0036)
    def sobr(s, l, q):
        g = 1 if l == "E" else -1; t = np.linspace(-1, 1, 14); x = g * (s.ex + .002) + t * .027 * g; dentro = -t; z = s.ez + s.eh + .013 + .018 * q["sob" + l] + .0135 * q["ang" + l] * dentro + .011 * q["arco"] * (1 - t * t) - .003; C = np.c_[x, s.frente(x, z, q, False) - .0035, z]; R = .0062 * s.fina * (1 - .45 * sm(.1, 1, t)) * np.sqrt(np.clip(1.06 - np.abs(t) ** 6, .02, 1)); E = [(np.array([0, 0, 1.]), np.array([0, -1., 0]))] * 14; return loft(C, R, R * .62, E, 12, 2.3)
    def boca(s, q):                                                          # devolve pecas: fundo, dentes, lingua, contorno
        n = 40; t = np.sin(np.linspace(-1, 1, n) * np.pi / 2); ab = max(q["abre"], 0) * (1 + (s.bocao - 1) * .8); bi = q["bico"]; w = .031 * s.bocao * q["larg"] * (1 - .42 * bi) * (1 + .10 * max(q["sorri"], 0)); x0 = .006 * q["torto"]; x = x0 + w * t; so = q["sorri"] + q["torto"] * .55 * t; ca = .017 * s.bocao * so * (np.abs(t) ** 1.8 - .35); a = np.clip(1 - t * t, 0, 1); z0 = s.mz + .010 * q["boca_y"] + .004 * max(q["sorri"], 0)
        zu = z0 + ca + ab * (.010 + .014 * bi) * a ** .6; zl = z0 + ca - ab * (.040 - .008 * bi) * a ** (.52 if q["sorri"] > -.2 else .75); P = []; Y_ = lambda x, z, e: s.frente(x, z, q) - e
        if ab > .02:
            def faixa(a_, b_, e, m=10): V = np.concatenate([np.c_[x, Y_(x, a_ + (b_ - a_) * k, e), a_ + (b_ - a_) * k] for k in np.linspace(0, 1, m)]); return V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]
            P.append(("fundo", *faixa(zl, zu, .0008), "3A0D12")); h = np.minimum((zu - zl) * .62, .0135 * q["dentes"] * (1 - .35 * t * t)); P.append(("dentes", *faixa(zu - h, zu, .0016, 4), "FBF7EC"))
            if q["dentes"] > .9 and q["sorri"] < 0: h2 = np.minimum((zu - zl) * .36, .0105); P.append(("dentes2", *faixa(zl, zl + h2, .0016, 4), "FBF7EC"))
            li = q["lingua"] * ab; zz = zl + (zu - zl) * np.clip(.50 * li * np.clip(1 - (t / .72) ** 2, 0, 1) ** .5, 0, .55); P.append(("lingua", *faixa(zl, zz, .0013, 5), "D9606A"))
        L = np.r_[np.c_[x, zu], np.c_[x, zl][::-1][1:-1]] if ab > .02 else np.c_[x, zu]; C = np.c_[L[:, 0], Y_(L[:, 0], L[:, 1], .0008), L[:, 1]]
        if ab > .02: C = np.r_[C, C[:2]]
        T = np.gradient(C, axis=0); E = []
        for k in T: k = k / (np.linalg.norm(k) + 1e-9); b = np.cross(k, [0, -1., 0]); b /= np.linalg.norm(b) + 1e-9; E.append((b, np.array([0, -1., 0])))
        R = np.full(len(C), .0024 if ab > .02 else .0032)
        if ab <= .02: R = R * (.45 + .55 * np.sqrt(a))
        P.append(("labio", *loft(C, R, R * .8, E, 8, 2), None)); return P
    def pecas(s, q0):
        q = dict(zip(CH, q0)); O = []; p = s.pele; add = lambda n, v, F, mat, cor, **k: O.append(dict(nome=n, v=np.asarray(v) + s.cx, f=np.array(F), mat=mat, cor=cor, **k)); v, F, c = s.cabeca(q); add("cabeca", v, F, "pele", c); inc = hx("8E4A3C") if s.nome == "TEO" else hx(s.f["pele"]) * .32
        for l in "ED":
            g = 1 if l == "E" else -1; fe = min(1, max(q["palp" + l], 0) + max(q["baixo" + l], 0) * .5); ox, oz = s.ex * g + .013 * q["olhox"], s.ez + .013 * q["olhoz"]; w_, h_ = .0150 * (1 + .10 * (1 - q["pupila"])), .0245 * (1 - .55 * fe) * (1 + .5 * max(0, -q["palp" + l])) * (1 + .45 * (1 - q["pupila"])); tl = g * (q["tilt" + l] * .5)
            if fe < .80:
                r = np.sin(np.linspace(0, 1, 9) * np.pi / 2); t = np.linspace(0, 2 * np.pi, 30, endpoint=False); U = np.outer(r, np.cos(t)).ravel() * w_; W = np.outer(r, np.sin(t)).ravel() * h_; x = ox + U + tl * W; z = oz + W - tl * U; k = np.clip(1 - (U / w_) ** 2 - (W / h_) ** 2, 0, 1); add("olho" + l, np.c_[x, s.frente(x, z, q, False) - .0012 - .0040 * np.sqrt(k), z], [(i * 30 + j, i * 30 + (j + 1) % 30, (i + 1) * 30 + (j + 1) % 30, (i + 1) * 30 + j) for i in range(8) for j in range(30)], "olho", hx("0B0909")); x = ox - .0038 + U * .30; z = oz + h_ * .42 + W * .24; add("brilho" + l, np.c_[x, s.frente(x, z, q, False) - .0058, z], O[-1]["f"], "dente", hx("FFFFFF"))
            else: t = np.linspace(-1, 1, 14); ar = .012 * (1 if q["sorri"] > .2 else -.55); x = ox + t * .0165; z = oz - .004 + ar * (1 - t * t); R = .0034 * np.sqrt(np.clip(1.05 - t ** 6, .02, 1)); add("fecho" + l, *loft(np.c_[x, s.frente(x, z, q, False) - .001, z], R, R * .8, [(np.array([0, 0, 1.]), np.array([0, -1., 0]))] * 14, 8, 2), "fosco", hx("0B0909"))
            add("sobr" + l, *s.sobr(l, q), "cabelo", hx(s.f["cabelo"]) * .8)
            if q["lagrima"] > .05:
                g = 1 if l == "E" else -1; k = q["lagrima"]; m = 14; zz = np.linspace(s.ez - s.eh * .86, s.ez - s.eh * .86 - .058 * k, m); xx = g * s.ex + g * .010 * np.linspace(0, 1, m) ** 2; R = np.linspace(.0035, .0075, m) * np.sqrt(np.clip(1 - np.linspace(-.6, .97, m) ** 6, .02, 1)); add("lagrima" + l, *loft(np.c_[xx, s.frente(xx, zz, q, False) - .001, zz], R, R * .7, [(np.array([1., 0, 0]), np.array([0, -1., 0]))] * m, 10, 2), "dente", hx("9FD8F5"))
        for n, v, F, c in s.boca(q): add(n, v, F, "fosco" if n != "dentes" else "dente", hx(c) if c else inc)
        for n, v, F, mat, c, k in s.fixas(): O.append(dict(nome=n, v=v + s.cx, f=F, mat=mat, cor=c, **k))
        return O
    def casca(s, e, borda, n=96, m=40, e2=2.8, alto=1.30):                                      # touca/bone: pele da cabeca afastada, ate a borda pedida por direcao
        a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []
        for i in range(m):
            u = i / (m - 1); zb = borda(a); top = s.C * alto; zz = zb + (top - zb) * np.cos(np.pi / 2 * u) ** .75; rr = np.clip(1 - np.clip(zz / top, 0, 1) ** e2, 0, 1) ** (1 / 3.2); rr = np.where(zz < 0, 1, rr); d = (np.abs(np.sin(a)) ** E1 + np.abs(np.cos(a)) ** E1) ** (-1 / E1); V.append(np.c_[np.sin(a) * d * rr * (s.A + e), -np.cos(a) * d * rr * (s.B + e), zz])
        V.append(V[-1] * [1 - (e - .001) / s.A, 1 - (e - .001) / s.B, 1]); m += 1; return np.concatenate(V), np.array([(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)]), V[-2]
    def fixas(s):
        if hasattr(s, "_fx"): return s._fx
        O = []; X, Y, Z = np.eye(3); f = s.f; cab = hx(f["cabelo"]); rng = np.random.default_rng(4)
        for g in ():
            q = np.linspace(.0, np.pi, 14); C = np.c_[g * (s.A * 1.01 + .004 - .020 * np.cos(q)), np.full(14, .004), np.full(14, -.026)]; v, F = loft(C, .026 * np.sin(q) + .001, .036 * np.sin(q) + .001, (Y, Z), 24, 2.1); O.append(("orelha", v, F, "pele", s.pele * [.98, .90, .88], {}))
        def sup(a, z, e): k = max(0, 1 - abs(z / s.C) ** E2) ** (1 / E2); d = np.array([np.sin(a), -np.cos(a)]); r = (np.abs(d) ** E1).sum() ** (-1 / E1); return np.array([d[0] * r * (s.A + e) * k, d[1] * r * (s.B + e) * k, z])
        if f["bone"]:
            cor = hx("0FA590"); bd = lambda a: .070 * np.clip(np.cos(a), 0, 1) ** 1.0 + .040 * (1 - np.abs(np.cos(a))) + .012 * np.clip(-np.cos(a), 0, 1); v, F, b = s.casca(.0135, bd); O.append(("bone", v, F, "bone", cor, dict(listra=1)))
            C = np.r_[b, b[:1]]; T = np.gradient(C, axis=0); E = [(Z, un_(c * [1, 1, 0])) for c in C]; O.append(("debrum", *loft(C, np.full(97, .0085), np.full(97, .0040), E, 10, 2.4), "malha", hx("F4F2EA"), {}))
            u, w = np.meshgrid(np.linspace(-1, 1, 30), np.linspace(0, 1, 12)); x = u * .100; y = s.B * .90 * np.sqrt(np.clip(1 - (u * .62) ** 2, 0, 1)) + .118 * w * np.clip(1 - u ** 4, .0, 1) ** .5; z = .022 - .030 * w - .030 * u * u; g_ = np.stack([x, y, z], -1).reshape(-1, 3); a = [(i * 30 + j, i * 30 + j + 1, (i + 1) * 30 + j + 1, (i + 1) * 30 + j) for i in range(11) for j in range(29)]; m = len(g_); V = np.r_[g_, g_ - [0, 0, .008]]; bo = [i for i in range(30)] + [i * 30 + 29 for i in range(1, 12)] + [11 * 30 + j for j in range(28, -1, -1)] + [i * 30 for i in range(10, 0, -1)]; F = a + [(q[3] + m, q[2] + m, q[1] + m, q[0] + m) for q in a] + [(bo[i], bo[(i + 1) % len(bo)] , bo[(i + 1) % len(bo)] + m, bo[i] + m) for i in range(len(bo))]; O.append(("aba", V, np.array(F), "bone", cor, {}))
            t = np.linspace(0, np.pi, 26); hx_, hz_ = .042, .036; mm = 8; V = []                       # abertura do ajuste, de onde sai a mecha
            for r in np.linspace(0, 1, mm): x = hx_ * r * np.cos(t); z = .078 + hz_ * r * np.sin(t); V.append(np.c_[x, [sup(np.arctan2(xx, s.B), zz, .0148)[1] for xx, zz in zip(x, z)], z])
            O.append(("abertura", np.concatenate(V), np.array([(i * 26 + j, i * 26 + j + 1, (i + 1) * 26 + j + 1, (i + 1) * 26 + j) for i in range(mm - 1) for j in range(25)]), "cabelo", cab * .55, {}))
            C = V[-1] - [0, .002, 0]; E = [(un_(np.array([c[0], 0, c[2] - .10]) + 1e-6), Y) for c in C]; O.append(("arco", *loft(C, np.full(26, .0055), np.full(26, .0045), E, 10, 2.4), "malha", hx("F4F2EA"), {}))
            for k, (x0, x1, zt, zf, r) in enumerate(((.026, .040, .108, .070, .012), (.016, .004, .120, .058, .014), (-.022, -.066, .108, .076, .013), (.006, -.028, .126, .048, .017), (-.010, -.054, .121, .060, .016))):
                P = [(x0 * .7, -.095, .092), (x0, -.128, zt - .004), ((x0 * .45 + x1 * .55), -.152 - .004 * k, zt - .012), (x1, -.148 - .003 * k, (zt + zf) / 2 - .006), (x1 * 1.12 - .004, -.136 - .002 * k, zf)]; O.append(("mecha%d" % k, *fio(P, [r * .8, r, r * 1.1, r * .72, .0015], 34, 16, .70), "cabelo", cab * (1 + .14 * (k % 3)), {}))
            bl = lambda a: .110 * sm(.35, .62, np.cos(a)) - .052 * sm(.45, .05, np.cos(a)) - .034 * np.clip(-np.cos(a), 0, 1); V, F, b = s.casca(.0085, bl, 180, 44); an = np.arctan2(V[:, 0], -V[:, 1]); d = V * [1, 1, 0]; d = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9); fx = np.abs(np.sin(an * 9 + V[:, 2] * 22)); V = V + d * ((.0065 * fx - .001) * sm(.60, .95, np.abs(an)) * sm(.022, -.012, V[:, 2]) - .006 * sm(.0, .03, V[:, 2]))[:, None]; V[:180, 2] -= .010 * fx[:180] * sm(.95, 1.3, np.abs(an[:180])); O.append(("lado", V, F, "cabelo", cab, {}))
        elif f.get("cab_tipo") == "careca":                                  # cabelo so dos lados e bigode cheio
            for a in np.r_[np.linspace(1.25, np.pi, 16), -np.linspace(1.25, np.pi - .1, 16)]:
                for zt, c in ((.045, .050), (.005, .055), (-.035, .050)): q = .04 * np.sign(a); O.append(("lado", *fio([sup(a, zt, .001), sup(a + q, zt - c * .5, .011), sup(a + q * 2, zt - c, .001)], [.016, .018, .006], 12, 10, .5), "cabelo", cab * (.8 + .3 * rng.random()), {}))
            for g in (1, -1):
                for k in range(4): x0 = g * (.004 + .013 * k); O.append(("bigode", *fio([(x0, s.frente(x0, -.052) - .003, -.050), (x0 + g * .014, s.frente(x0 + g * .014, -.060) - .010, -.060 - .002 * k), (x0 + g * .026, s.frente(x0 + g * .026, -.072) - .003, -.074 - .002 * k)], [.007, .0105, .003], 14, 10, .7), "cabelo", cab * (.85 + .1 * k), {}))
        elif f.get("cab_tipo") == "coques":                                  # risca no meio, cabelo puxado e dois coques altos
            bd = lambda a: .090 * np.clip(np.cos(a), 0, 1) ** .7 + .030 * (1 - np.abs(np.cos(a))) - .060 * np.clip(-np.cos(a), 0, 1); v, F, b = s.casca(.010, bd, alto=1.22); O.append(("touca", v, F, "cabelo", cab, {}))
            for g in (1, -1):
                c = np.array([g * .086, .010, .135])
                for a in np.linspace(-2.6, 1.5, 13): p0 = sup(g * (1.57 + a * .56), float(bd(1.57 + a * .56)) + .006, .004); m_ = (p0 + c) / 2; m_ = m_ / np.linalg.norm(m_) * (np.linalg.norm(m_) + .036); O.append(("puxa", *fio([p0, m_, c * .96], [.010, .0125, .009], 16, 10, .55), "cabelo", cab * (.9 + .5 * rng.random()), {}))
                q = np.linspace(.02, np.pi - .02, 22); V, F = loft(np.c_[np.full(22, c[0] + g * .022), np.full(22, c[1]), c[2] + .034 - .056 * np.cos(q)], .058 * np.sin(q), .058 * np.sin(q), (X, Y), 40, 2); an = np.arctan2(V[:, 0] - c[0], V[:, 1]); V[:, :2] += (V[:, :2] - [c[0] + g * .022, c[1]]) * (.05 * np.sin(an * 5 + V[:, 2] * 70))[:, None]; O.append(("coque", V, F, "cabelo", cab, {})); O.append(("elast", *loft(np.c_[np.full(4, c[0] + g * .010), np.full(4, c[1]), c[2] + np.linspace(-.022, -.008, 4)], [.030, .036, .036, .030], [.030, .036, .036, .030], (X, Y), 24, 2), "malha", hx("F2C230"), {}))
        else:
            bd = lambda a: .090 * np.clip(np.cos(a), 0, 1) ** .7 + .020 * (1 - np.abs(np.cos(a))) - .075 * np.clip(-np.cos(a), 0, 1); v, F, b = s.casca(.012, bd); O.append(("touca", v, F, "cabelo", cab * .8, {}))
            V, F, b = s.casca(.020, bd, 128, 60, alto=1.34); d = V - [0, 0, .02]; r = np.linalg.norm(d, axis=1); an = np.arctan2(d[:, 0], -d[:, 1]); el = d[:, 2] / r; o = .0065 * np.sin(an * 11 + 2.2 * np.sin(el * 9)) * np.sin(el * 15 + 1.5 * np.sin(an * 3)); V = V + d / r[:, None] * o[:, None]; O[-1] = ("touca", V, F, "cabelo", cab, {})
        if f["oculos"]:
            for g in (1, -1):
                t = np.linspace(0, 2 * np.pi, 49); k = (np.abs(np.cos(t)) ** 3 + np.abs(np.sin(t)) ** 3) ** (-1 / 3); x = g * s.ex + .0440 * k * np.cos(t); z = s.ez - .001 + .0450 * k * np.sin(t); y = np.full(49, -s.B - .020) + .30 * np.clip(np.abs(x) - .05, 0, 1) ** 2 / .1 + .05 * np.clip(np.abs(x) - .06, 0, 1); C = np.c_[x, y, z]; E = [(un_(np.array([np.cos(q), 0, np.sin(q)])), Y) for q in t]; O.append(("aro", *loft(C, np.full(49, .0030), np.full(49, .0036), E, 10, 2.4), "plastico", hx(f["oculos"]), {}))
                xa = g * (s.ex + .042); C = np.array([[xa, float(y[0]) if g > 0 else float(y[24]), .010], [g * (s.A + .010), -.080, .010], [g * (s.A + .010), .010, .004]]); O.append(("haste", *fio(C, [.0036, .0036], 20, 10, 1.4), "plastico", hx(f["oculos"]), {}))
            O.append(("ponte", *fio([(-.014, -s.B - .021, .012), (0, -s.B - .025, .017), (.014, -s.B - .021, .012)], [.0036, .0036], 12, 10, 1), "plastico", hx(f["oculos"]), {}))
        s._fx = O; return O
def un_(v): return v / (np.linalg.norm(v) + 1e-9)
