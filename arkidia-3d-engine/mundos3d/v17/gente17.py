"""WORLDS 3D V1.7 (experimental): elenco novo sobre o corpo de blocos aprovado (mesmas medidas e juntas da V1.5).
blender -b -P gente17.py -- SAIDA NOME     nomes: ver ELENCO
Peca nova de qualquer personagem: funcao em VESTE, citada na lista "x" dele."""
import os, sys, json
A17 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A17 + "/../v15", A17 + "/../v13"]
import numpy as np
import gente15 as G5
from gente15 import K, V, J, M, cor, bloco, cranio, dobra, barra
hx = lambda c: np.array(cor(c))
# BETO e o unico com cor forte. Os outros: tons apagados (regra do canal)
ELENCO = {
    "BETO": dict(pele="F0BE93", casaco="FFC20A", calca="3C4664", sapato="F1EBDD", x=["fofa", "capuz", "cachecol", "topete", "mao"], cabc="5A3527", olho=1.0, curativo=1),
    "BEBE": dict(pele="EDD3B4", casaco="A9C8DA", calca="A9C8DA", sapato="E7EEF2", x=["ovo", "babador"], cabc="7A5A44", olho=1.0),
    "PIPO": dict(pele="E6CBA6", casaco="93A7A0", calca="66727A", sapato="4B4E55", x=["ovo", "suspensorio", "mao"], cabc="8A6A4E", olho=1.0),
    "CIDA": dict(pele="C99A78", casaco="93809C", calca="5E5868", sapato="4A4148", x=["coque17", "fundo_de_garrafa", "gola17", "mao"], cabc="C6C3C8", olho=0),
    "PADEIRO": dict(pele="DDAF8E", casaco="C9C4B8", calca="66625C", sapato="3E3A3A", x=["touca", "avental", "bigode17", "mao"], cabc="6B4F3C", olho=0),
    "CARTEIRO": dict(pele="7E5640", casaco="7389A0", calca="46505E", sapato="2E3036", x=["curto", "bolsa", "mao"], cabc="3E302C", olho=0),
    "MOCA": dict(pele="A97452", casaco="A88790", calca="5A6072", sapato="C9C4BC", x=["longo17", "mao"], cabc="4A3430", olho=0),
    "MOCO": dict(pele="E3BB9A", casaco="8C9A86", calca="555B63", sapato="3A3C42", x=["curto", "listra", "mao"], cabc="8B6B4A", olho=0),
}
(tw, td), zt = M["tronco"], M["topo"]; (cw, cd_, ch) = M["cabeca"]; Z0 = zt - .004; FR = -td / 2; FC = -cd_ / 2


def tubo(P, r, n=12, chato=1.0, cima=(0, 0, 1)):
    """Tubo por pontos; r por ponto; chato < 1 achata na direcao 'cima'. Volta (vertices, faces, quanto ao longo 0..1, angulo)."""
    P = np.array(P, float); k = len(P); r = np.broadcast_to(r, k); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; X = []; U = []; W = []; u = np.cross(T[0], cima); u = u if np.linalg.norm(u) > .05 else np.cross(T[0], (1, 0, 0)); an = np.arange(n) * 2 * np.pi / n
    for i in range(k):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(T[i], u); X.append(P[i] + r[i] * (np.cos(an)[:, None] * u + chato * np.sin(an)[:, None] * w)); U.append(np.full(n, i / (k - 1))); W.append(an)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    return np.concatenate(X), F, np.concatenate(U), np.concatenate(W)


def curva(a, b, c, n=9): a, b, c = map(np.array, (a, b, c)); return [(1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * c for u in np.linspace(0, 1, n)]


def mecha(a, b, c, r, n=10):
    """Mecha gorda que afina na ponta."""
    u = np.linspace(0, 1, n); return tubo(curva(a, b, c, n), r * np.clip((1 - u) ** .72 * (.80 + .55 * np.sin(np.pi * np.clip(u * 1.25, 0, 1))), .03, 2), 12, .62)[:2]


def gomo(z, a, b, n): return np.abs(np.sin(np.pi * n * np.clip((z - a) / (b - a), 0, 1))) ** .55


def rebate(v, w, d, a, b, n, quanto):
    """Estofa o bloco em gomos: empurra para fora entre as costuras; devolve tambem o tom (costura escura)."""
    g = gomo(v[:, 2], a, b, n); v = v.copy(); q = np.array([1.0, 1.0]); c = v[:, :2].mean(0); d_ = v[:, :2] - c; L = np.linalg.norm(d_, axis=1)[:, None] + 1e-9; v[:, :2] += d_ / L * (g * quanto)[:, None]; return v, .50 + .50 * g


def cabelo_base(por, c, T, alto=.262, atras=.10):
    """Calota lisa que NAO cobre a testa: comeca acima da linha da frente e desce atras e dos lados."""
    n = 40; an = np.arange(n) * 2 * np.pi / n; L = []; e = 2.35
    for t in np.linspace(0, 1, 12):
        a = t * np.pi / 2; k = np.cos(a) ** .62; P = []
        for q in an:
            x, y = np.cos(q), np.sin(q); f = (abs(x) ** e + abs(y) ** e) ** (-1 / e); u_ = np.clip((-y * f + .10) / .55, 0, 1); base = Z0 + atras + (alto - atras) * u_ * u_ * (3 - 2 * u_)
            P.append((x * f * (cw / 2 + .016) * k, y * f * (cd_ / 2 + .016) * k + .004, base + (Z0 + ch + .034 - base) * np.sin(a)))
        L += P
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(11) for j in range(n)] + [tuple(11 * n + j for j in range(n))]; por((np.array(L), F), c, "m16_cabelo", T)
    por(bloco(cw + .030, cd_ * .56, Z0 + atras, Z0 + ch + .018, .075, 6, (0, cd_ * .22 + .012)), c, "m16_cabelo", T)       # fecha a nuca e as quinas de tras


def veste(nome, f, por):
    T = lambda p: K.rigido(p, "cabeca"); c = f["cabc"]; topo = Z0 + ch; tr = barra
    def cx(cw_, cd, a, b, x, y, cor_, onde=None, r=.012, mat="pano17"): por(bloco(cw_, cd, a, b, r, 2, (x, y)), cor_, mat, onde or tr)
    if nome == "capuz":                                                     # capuz caido: rolo grosso atras do pescoco e bojo nas costas
        a = np.linspace(-.12, np.pi + .12, 22); P = [(.262 * np.cos(q), .045 + .205 * np.sin(q), zt + .020 + .055 * np.sin(np.clip(q, 0, np.pi))) for q in a]; v, F, u, w = tubo(P, .078 * np.clip(np.sin(np.clip(a, .12, np.pi - .12)) ** .45, .35, 1), 14); por((v, F), hx(f["casaco"]) * (.80 + .20 * np.sin(w * 1 + 1.2)[:, None] ** 2), "fofa17", tr)
        v, F = bloco(.40, .15, zt - .23, zt + .05, .055, 6, (0, td / 2 + .055)); por((v, F), hx(f["casaco"]) * .90, "fofa17", tr)
        for s in (1, -1): v, F, u, w = tubo(curva((s * .085, FR - .045, zt - .035), (s * .10, FR - .078, zt - .14), (s * .088, FR - .060, zt - .235)), .0095, 8); por((v, F), "FFF3D0", "pano17", tr); por(tubo([(s * .088, FR - .060, zt - .228), (s * .088, FR - .058, zt - .275)], .015, 8)[:2], "E8E2D6", "m16_plastico", tr)
    if nome == "cachecol":                                                  # volta no pescoco + ponta solta; listra pelo comprimento
        n = 72; a = np.linspace(0, 2 * np.pi, n + 1); P = [(.222 * np.cos(q), -.012 + .205 * np.sin(q), zt - .030 + .010 * np.sin(2 * q)) for q in a]; v, F, u, w = tubo(P, .050 + .005 * np.sin(a * 5), 14, .92)
        li = (np.floor(u * 22) % 2)[:, None]; por((v, F), np.where(li > 0, hx("FBE9D6"), hx("D8262B")), "pano17", tr)
        for x0, x1, y0, comp, n_ in ((-.125, -.150, .078, .34, 7), (-.050, -.035, .070, .24, 5)):
            v, F = bloco(.108, .034, zt - .02 - comp, zt - .01, .014, 26); t = (zt - .01 - v[:, 2]) / comp; v = v.copy(); v[:, 0] += x0 + (x1 - x0) * t + .010 * np.sin(t * 5); v[:, 1] += FR - y0 + .012 * np.sin(t * 4); li = (np.floor(t * n_) % 2)[:, None]; por((v, F), np.where(li > 0, hx("FBE9D6"), hx("D8262B")), "pano17", tr)
            for i in range(5): por(tubo([(x1 - .042 + i * .021, FR - y0 - .008, zt - .012 - comp), (x1 - .044 + i * .022, FR - y0 - .010, zt - .055 - comp)], [.0085, .005], 6)[:2], "D8262B", "pano17", tr)
        por(bloco(.130, .075, zt - .085, zt + .020, .030, 4, (-.092, FR - .072)), "C21F25", "pano17", tr)                                                    # no
    if nome == "topete":                                                    # cabelo baguncado: topete alto jogado para o lado, uma mecha branca, testa livre
        cabelo_base(por, c, T, .338, .085); y = FC
        for a, b, d, r, cc in (((-.10, y + .055, topo - .020), (-.17, y - .075, topo + .110), (-.045, y - .105, topo + .185), .074, c), ((-.03, y + .040, topo - .005), (-.10, y - .085, topo + .165), (.065, y - .095, topo + .250), .082, c), ((.045, y + .045, topo - .010), (.00, y - .090, topo + .150), (.170, y - .075, topo + .215), .078, c), ((.115, y + .060, topo - .025), (.10, y - .070, topo + .095), (.235, y - .040, topo + .130), .062, c),
                              ((.012, y + .012, topo + .000), (-.045, y - .125, topo + .150), (.120, y - .128, topo + .236), .040, "F6F1E8"),                                # mecha branca, por cima de todas
                              ((-.13, y + .13, topo - .02), (-.20, y + .09, topo + .10), (-.12, y + .10, topo + .165), .060, c), ((.02, y + .15, topo), (-.02, y + .11, topo + .14), (.09, y + .15, topo + .195), .070, c), ((.13, y + .16, topo - .02), (.18, y + .14, topo + .08), (.235, y + .19, topo + .115), .058, c),
                              ((-.08, y + .27, topo - .03), (-.13, y + .32, topo + .07), (-.10, y + .40, topo + .075), .062, c), ((.08, y + .28, topo - .03), (.11, y + .34, topo + .07), (.13, y + .42, topo + .045), .062, c),
                              ((-.186, y + .22, Z0 + .33), (-.222, y + .16, Z0 + .26), (-.196, y + .10, Z0 + .165), .052, c), ((.186, y + .22, Z0 + .33), (.222, y + .16, Z0 + .26), (.196, y + .10, Z0 + .165), .052, c), ((-.188, y + .30, Z0 + .30), (-.225, y + .28, Z0 + .20), (-.200, y + .22, Z0 + .105), .050, c), ((.188, y + .30, Z0 + .30), (.225, y + .28, Z0 + .20), (.200, y + .22, Z0 + .105), .050, c),
                              ((-.10, y + .36, Z0 + .20), (-.13, y + .42, Z0 + .13), (-.115, y + .43, Z0 + .045), .052, c), ((.02, y + .37, Z0 + .20), (.02, y + .43, Z0 + .12), (.03, y + .44, Z0 + .03), .056, c), ((.12, y + .36, Z0 + .20), (.15, y + .41, Z0 + .13), (.15, y + .42, Z0 + .05), .050, c)): por(mecha(a, b, d, r), cc, "m16_cabelo", T)
    if nome == "mao":                                                       # mitene com polegar e indicador: aponta e segura
        for l, s in (("E", 1), ("D", -1)):
            ox = J["uarm" + l][0]; zm = J["mao" + l][2]; Wm = lambda p, l=l: K.rigido(p, "mao" + l)
            def solta(vf, cc=f["pele"], m="pele15", l=l): por((K.abre(vf[0], l, False), vf[1]), cc, m, Wm)
            solta(bloco(.158, .150, zm - .135, zm + .020, .050, 4, (ox, -.005))); solta(tubo([(ox - s * .020, -.050, zm - .015), (ox - s * .040, -.100, zm - .050), (ox - s * .038, -.112, zm - .092)], [.034, .033, .026], 10)[:2]); solta(tubo([(ox - s * .036, -.030, zm - .100), (ox - s * .036, -.034, zm - .150), (ox - s * .034, -.034, zm - .196)], [.032, .031, .024], 10)[:2])
    if nome == "cueiro":                                                    # touquinha e babador
        por(bloco(cw + .040, cd_ * .60, Z0 + .05, topo + .030, .060, 6, (0, cd_ * .22)), "DCE8EE", "pano17", T); pass
    if nome == "babador": por(bloco(.24, .03, zt - .20, zt - .02, .014, 3, (0, FR - .014)), "E9E2D2", "pano17", tr)
    if nome == "tufo": cabelo_base(por, c, T, .340, .22); por(mecha((0, FC + .10, topo), (-.05, FC + .03, topo + .11), (.055, FC + .02, topo + .10), .034), c, "m16_cabelo", T)
    if nome == "curto":
        cabelo_base(por, c, T, .338, .11)
        for i in range(5): por(mecha((-.12 + i * .06, FC + .06, topo - .01), (-.13 + i * .06, FC + .01, topo + .05), (-.09 + i * .06, FC + .02, topo + .075), .044), c, "m16_cabelo", T)
    if nome == "longo17": cabelo_base(por, c, T, .338, -.05); por(bloco(cw + .05, .11, Z0 - .16, Z0 + .22, .05, 6, (0, cd_ / 2 - .01)), c, "m16_cabelo", T); por(mecha((-.12, FC + .05, topo), (.0, FC - .03, topo + .06), (.15, FC + .02, topo - .01), .055), c, "m16_cabelo", T)
    if nome == "coque17":
        cabelo_base(por, c, T, .338, .06); v = np.array([(.095 * np.cos(b) * np.cos(a), .02 + .095 * np.cos(b) * np.sin(a), topo + .085 + .085 * np.sin(b)) for b in np.linspace(-1.5, 1.5, 9) for a in np.arange(16) * np.pi / 8]); por((v, [(i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j) for i in range(8) for j in range(16)]), c, "m16_cabelo", T)
    if nome == "fundo_de_garrafa":                                          # oculos de quem nao enxerga nada
        for s in (1, -1):
            a = np.linspace(0, 2 * np.pi, 25); por(tubo([(s * .064 + .054 * np.cos(q), FC - .020, Z0 + .152 + .050 * np.sin(q)) for q in a], .0095, 8)[:2], "4C4350", "m16_plastico", T)
            por(tubo([(s * .118, FC - .014, Z0 + .156), (s * (cw / 2 + .004), FC + .05, Z0 + .165)], .008, 6)[:2], "4C4350", "m16_plastico", T)
        por(tubo([(-.012, FC - .020, Z0 + .158), (.012, FC - .020, Z0 + .158)], .008, 6)[:2], "4C4350", "m16_plastico", T)
    if nome == "gola17": a = np.linspace(0, 2 * np.pi, 40); por(tubo([(.215 * np.cos(q), -.01 + .185 * np.sin(q), zt - .010) for q in a], .034, 10)[:2], "B9ABBE", "pano17", tr)
    if nome == "suspensorio": [cx(.055, .020, .62, zt + .004, s * .165, FR - .008, "5B6368") for s in (1, -1)]
    if nome == "touca": cabelo_base(por, c, T, .338, .09); por(bloco(cw + .02, cd_ + .02, topo - .012, topo + .050, .025, 3), "E4E0D6", "pano17", T); por(bloco(cw + .10, cd_ + .06, topo + .035, topo + .19, .072, 5, (.02, .03)), "EDE9DF", "pano17", T)
    if nome == "avental": cx(tw * .72, .018, .56, zt - .19, 0, FR - .012, "E6E0D2"); cx(.22, .024, .70, .84, 0, FR - .020, "D2C8B6")
    if nome == "bigode17": [por(mecha((s * .008, FC - .008, Z0 + .105), (s * .055, FC - .030, Z0 + .110), (s * .105, FC - .004, Z0 + .120), .024), c, "m16_cabelo", T) for s in (1, -1)]
    if nome == "bolsa": cx(.24, .10, .60, .82, .30, FR + .03, "7A6248", None, .03); [por(tubo([(.30, FR - .01, .80), (.02, FR - .018, 1.02), (-.20, FR - .010, zt - .02)], .016, 8, .6)[:2], "6A543E", "pano17", tr)]
    if nome == "listra": [cx(tw + .012, td + .012, z, z + .050, 0, 0, "C2C6B4", None, .02) for z in (.78, .92, 1.06)]


def gente(nome):
    f = ELENCO[nome]; S = []; bw, bd = M["braco"]; pw, pd = M["perna"]; ox = J["uarmE"][0]; px = J["coxaE"][0]; fofa = "fofa" in f["x"]
    def por(vf, c, mat, W, uv=None): v = np.asarray(vf[0]); q = np.broadcast_to(cor(c) if isinstance(c, str) else c, (len(v), 3)).copy(); S.append([v, vf[1], q, mat, W(v) if callable(W) else W] + ([uv] if uv is not None else []))
    base = hx(f["casaco"])
    if fofa: v, F = bloco(tw, td, .600, zt, .060, 46); v, g = rebate(v, tw, td, .640, zt + .01, 5, .040); por((v, F), base * g[:, None], "fofa17", barra); por(bloco(tw + .030, td + .040, .590, .652, .026, 4), base * .62, "pano17", barra); por(bloco(.030, .020, .64, zt - .05, .008, 3, (0, FR - .040)), "E9E4DA", "m16_plastico", barra)
    else: por(bloco(tw, td, .612, zt, .030, 12, forma=lambda t: (.985 + .015 * min(1, t * 1.5), 1)), f["casaco"], "pano17", barra)
    for l, s in (("E", 1), ("D", -1)):
        def solto(vf, c, mat, W, perna=False): por((K.abre(vf[0], l, perna), vf[1]), c, mat, W, np.c_[(vf[0][:, 0] - J[("coxa" if perna else "uarm") + l][0]) * s, vf[0][:, 2]])
        zb = zt - .008
        if fofa: v, F = bloco(bw - .010, bd, zb - .505, zb, .060, 40, (s * ox, 0)); v, g = rebate(v, bw, bd, zb - .49, zb + .02, 5, .026); solto((v, F), base * g[:, None], "fofa17", dobra(l, False)); solto(bloco(bw - .040, bd - .040, zb - .530, zb - .468, .026, 3, (s * ox, 0)), base * .62, "pano17", dobra(l, False))
        else: solto(bloco(bw, bd, zb - .515, zb, .030, 14, (s * ox, 0)), f["casaco"], "pano17", dobra(l, False))
        if "mao" not in f["x"]: solto(bloco(bw - .026, bd - .026, zb - .606, zb - .500, .030, 3, (s * ox, 0), topo=False), f["pele"], "pele15", lambda p, l=l: K.rigido(p, "farm" + l))
        solto(bloco(pw, pd, .105, .622, .022, 14, (s * px, 0), cil=True), f["calca"], "calca15", dobra(l, True), True); solto(bloco(pw + .010, pd + .040, 0, .122, .024, 4, (s * px, -.013)), f["sapato"], "sapato15", lambda p, l=l: K.rigido(p, "pe" + l), True)
    C = V(0, 0, Z0 + ch / 2); T = lambda p: K.rigido(p, "cabeca")
    if "ovo" in f["x"]:                                                     # menino-ovo: a cabeca e um ovo
        n = 48; an = np.arange(n) * 2 * np.pi / n; H = .50; q = np.linspace(0, np.pi, 26); L = np.array([(.214 * np.sin(a) * (1 + .10 * np.cos(a)) * np.cos(b) + 0, .205 * np.sin(a) * (1 + .10 * np.cos(a)) * np.sin(b), Z0 + H * (1 - np.cos(a)) / 2) for a in q for b in an]); por((L, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(25) for j in range(n)]), f["pele"], "rosto5", T)
        zz = [.355 + (.030 if i % 2 else -.004) + .012 * np.sin(i * 2.3) for i in range(19)]                                                                            # trinca em ziguezague
        def pele_ovo(b, z): a = np.arccos(np.clip(1 - 2 * z / H, -1, 1)); r = np.sin(a) * (1 + .10 * np.cos(a)); return (.216 * r * np.cos(b), .207 * r * np.sin(b), Z0 + z)
        if "trinca" in f["x"]: por(tubo([p for i in range(18) for p in [pele_ovo(-np.pi / 2 - .1 + (i + k) * .13 + .35, zz[i] * (1 - k) + zz[i + 1] * k) for k in (0, .5)]], .0050, 6)[:2], "7D6A58", "m16_borracha", T)
        for i, b in enumerate((-2.2, -1.9, -1.2)): por(mecha(pele_ovo(0, .497), (.03 * (i - 1), -.02, Z0 + H + .06), (.07 * (i - 1), -.03, Z0 + H + .10), .016), "8A6A4E", "m16_cabelo", T)
    else: por(cranio(C, cw, cd_, ch), f["pele"], "rosto5", T)
    for q in f["x"]: veste(q, f, por)
    return S


K.ator = lambda n, f, d=1.0: gente(n)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=ELENCO[n]["pele"], cabc=ELENCO[n]["cabc"], tcab=G5.ESC, iris="5A3218") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = ELENCO[n]["olho"]; j["gente"][n]["curativo"] = ELENCO[n].get("curativo", 0)
    json.dump(j, open(a[0] + "/atores.json", "w"))
