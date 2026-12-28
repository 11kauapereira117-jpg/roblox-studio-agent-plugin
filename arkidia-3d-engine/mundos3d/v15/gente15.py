"""WORLDS 3D V1.5 (experimental): habitante de blocos com as proporcoes MEDIDAS na referencia (memoria: auditoria de 24/12/2026).
Mesmo esqueleto: perna .275 + .255, braco .23 + .215; so mudam as juntas de ombro, quadril e pescoco.
blender -b -P gente15.py -- SAIDA NOME...    nomes: ver GENTE, e FUNDO (estudio neutro)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "../v13"))
import numpy as np
import corpo13
K = corpo13.K; V, Malha, J, cor = K.V, K.Malha, K.J, K.cor
# medidas em metros do boneco. Alvo: cabeca .61 da largura do tronco; tronco tao alto quanto largo; perna igual ao tronco; braco .48 do tronco
M = dict(tronco=(.620, .292), topo=1.235, braco=(.300, .280), perna=(.292, .262), cabeca=(.374, .358, .362))
ESC = M["cabeca"][2] / .54                                                 # unidade do rosto pintado
# BASE = protagonista aprovado em 24/12/2026: nao mudar. Os outros usam a MESMA geometria; so muda a cor (vizinhos apagados, para o protagonista saltar).
GENTE = {"BASE": dict(pele="F8EEE1", casaco="D9730C", calca="46516A", sapato="332A28", bone="2F3A52"),
         "AMIGO": dict(pele="A9714B", casaco="2E7F78", calca="3A3F4C", sapato="D9D2C2"),
         "VIZ1": dict(pele="EBD9C4", casaco="98A4B2", calca="545E6C", sapato="38383E"),
         "VIZ2": dict(pele="CF9C74", casaco="C4BBA8", calca="6A655C", sapato="463B34", bone="87909C"),
         "VIZ3": dict(pele="7E5238", casaco="A3B09E", calca="4B535E", sapato="2C2A2A"),
         "VIZ4": dict(pele="F0D7BE", casaco="B9A2A2", calca="575154", sapato="4A4444", bone="A99A86"),
         "VIZ5": dict(pele="BC8760", casaco="8799AE", calca="3E4652", sapato="6A625A"),
         # episodio da pia: mesma linguagem de blocos; identidade por silhueta e acessorio
         "PREFEITO": dict(pele="E9BFA0", casaco="3A2F4E", calca="2E2A3A", sapato="1E1C22", x=["gola", "gravata", "faixa", "bigode", "cartola"]),
         "GERALDO": dict(pele="C99570", casaco="8C98A6", calca="3F5F4E", sapato="4A3A2C", x=["jardineira", "cinto", "bigodao", "boina", "sobrancelha"]),
         "GERALDO2": dict(pele="C99570", casaco="8C98A6", calca="3F5F4E", sapato="4A3A2C", x=["jardineira", "cinto", "bigodao", "boina", "sobrancelha", "faixa"]),
         "FORTE": dict(pele="A8714E", casaco="C6CBD0", calca="4A4238", sapato="2C2A2A", manga="A8714E", largo=1.30, x=["testeira"]),
         "RICO": dict(pele="F0D2B8", casaco="22252C", calca="22252C", sapato="121316", x=["gola", "gravatinha", "cartola"]),
         "RICA": dict(pele="8A5A3E", casaco="7A3F6E", calca="7A3F6E", sapato="D9B25E", x=["coque", "colar"]),
         "MOR1": dict(pele="E8C3A0", casaco="D8B24A", calca="5A6E8A", sapato="8A4A3A", x=["cabelo:5A3A28", "avental"]),
         "MOR2": dict(pele="7E5238", casaco="5F8F5A", calca="6A5A48", sapato="38383E", x=["palha"]),
         "MOR3": dict(pele="F0D7BE", casaco="C4524A", calca="3E4652", sapato="E8E2D4", bone="3F7C94"),
         "MOR4": dict(pele="D9A98A", casaco="9A8AB8", calca="5E5A66", sapato="4A4444", x=["cabelo:C9C9C9", "oculos"]),
         "MOR5": dict(pele="B97F58", casaco="4F86A8", calca="38404C", sapato="D9D2C2", x=["cabelo:241C1A", "mochila"])}


def anel(hx, hy, r, z, seg=6, apoio=.012):
    r = max(r, .0015); p = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        q = [(cx * (hx - r) + r * np.cos(np.radians(a0 + 90 * i / seg)), cy * (hy - r) + r * np.sin(np.radians(a0 + 90 * i / seg))) for i in range(seg + 1)]
        t = lambda a: (-np.sin(np.radians(a)), np.cos(np.radians(a)))       # ponto de apoio na face plana: a luz nao "estufa" o bloco
        p += [(q[0][0] - t(a0)[0] * apoio, q[0][1] - t(a0)[1] * apoio)] + q + [(q[-1][0] + t(a0 + 90)[0] * apoio, q[-1][1] + t(a0 + 90)[1] * apoio)]
    return [(x, y, z) for x, y in p]


def bloco(w, d, z0, z1, r, n=8, em=(0, 0), topo=True, base=True, cil=False, forma=lambda t: (1, 1)):
    """Bloco de quina arredondada com aneis para dobrar. cil = topo em meio cilindro (quadril gira por dentro do tronco)."""
    hx, hy = w / 2, d / 2; L = []; g = np.radians(np.linspace(0, 90, 5))
    if base: L += [anel(hx - r - .014, hy - r - .014, .002, z0)] + [anel(hx - r * (1 - np.sin(a)), hy - r * (1 - np.sin(a)), r * max(np.sin(a), .15), z0 + r * (1 - np.cos(a))) for a in g]
    a0, a1 = z0 + (r if base else 0), z1 - (r if topo and not cil else 0)
    for z in np.r_[a0 + .010, np.linspace(a0, a1, n + 2)[1:-1], a1 - .010] if base or topo else np.linspace(a0, a1, n + 2): sx, sy = forma((z - z0) / (z1 - z0)); L.append(anel(hx * sx, hy * sy, r, z))
    if cil: L += [anel(hx * .975, max(hy * .92 * np.cos(a), .004), r * max(np.cos(a), .1), z1 + hy * .92 * np.sin(a)) for a in np.radians(np.linspace(0, 88, 8))]
    elif topo: L += [anel(hx - r * (1 - np.sin(a)), hy - r * (1 - np.sin(a)), r * max(np.sin(a), .15), z1 - r * (1 - np.cos(a))) for a in g[::-1]] + [anel(hx - r - .014, hy - r - .014, .002, z1)]
    k = len(L[0]); v = np.array([p for q in L for p in q]) + V(em[0], em[1], 0)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(L) - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((len(L) - 1) * k + j for j in range(k))]
    return v, f


def dobra(l, perna):
    def w(p):
        W = np.zeros((len(p), len(K.OSSOS))); t, _ = K.eixo(p, l, perna); d = .275 if perna else .23
        K.tenda(W, K.sm(d - .060, d + .060, t), *[q + l for q in (("coxa", "joelho", "canela") if perna else ("uarm", "cotov", "farm"))]); return W
    return w


def cranio(C, w, d, h):
    """Barril: lado reto, tampa e queixo bem arredondados, secao quase redonda."""
    m = Malha(); r = .088
    rx, ry = w / 2, d / 2; an = []; rz = .078
    for a in np.linspace(0, np.pi / 2, 10): k = r * (1 - np.sin(a)); an.append((-h / 2 + rz * (1 - np.cos(a)), max(rx - k, .004) * .985, max(ry - k, .004) * .985))
    an = [(-h / 2, .010, .010), (-h / 2, rx - r - .02, ry - r - .02)] + an
    for t in np.linspace(.12, .88, 7): z = -h / 2 + rz + (h - 2 * rz) * t; an.append((z, rx * (.985 + .015 * t), ry * (.985 + .015 * t)))
    for a in np.linspace(np.pi / 2, 0, 10): k = r * (1 - np.sin(a)); an.append((h / 2 - rz * (1 - np.cos(a)), max(rx - k, .004), max(ry - k, .004)))
    an += [(h / 2, rx - r - .02, ry - r - .02), (h / 2, .010, .010)]
    m.aneis(an, "FFFFFF", "x", 2.35, 72, em=C); p = K.pecas(m)[0]; return p[0], p[1]


def bone(C, w, d, h):
    """Bone liso: copa baixa encostada na cabeca, faixa, aba curta curvada. Nada de marca nem de fio."""
    m = Malha(); rx, ry = w / 2 + .010, d / 2 + .010; z0, z1, zt = .100, .124, h / 2 + .088
    an = [(z0 + .004, rx - .014, ry - .014), (z0, rx - .009, ry - .009), (z0, rx - .003, ry - .003), (z0 + .005, rx, ry), (z1, rx, ry)]
    for a in np.radians(np.linspace(6, 88, 15)): k = np.cos(a) ** .74; an.append((z1 + (zt - z1) * np.sin(a), rx * k, ry * k))
    an += [(zt, .016, .016), (zt + .007, .015, .015), (zt + .009, .010, .010), (zt + .009, .002, .002)]                        # botao do topo
    m.aneis(an, "FFFFFF", "x", 2.35, 72, em=C); p = K.pecas(m)[0]; L = [(p[0], p[1])]
    n, q, av = 40, 9, .150; g = np.linspace(-1, 1, n); V_ = []; F = []; e = .0075                      # aba: meia-lua curvada para baixo nas pontas
    def pt(u, t, lado):
        x = u * (rx * .80); base = -ry * max(1 - abs(u * .80) ** 2.35, 0) ** (1 / 2.35) + .014; f = av * max(1 - abs(u) ** 2.3, 0) ** .60; y = base - f * t
        return C + V(x, y, z0 + .010 - .038 * u * u * t * (1 - abs(u) ** 7) - .05 * f * t + lado * e * (1 - max(t - .82, 0) / .18 * .75))
    for lado in (1, -1):
        for i in range(n):
            for k in range(q): V_.append(pt(g[i], [0, .2, .4, .6, .75, .86, .93, .98, 1][k], lado))
    ix = lambda l, i, k: l * n * q + i * q + k
    for i in range(n - 1):
        for k in range(q - 1): F += [(ix(0, i, k), ix(0, i, k + 1), ix(0, i + 1, k + 1), ix(0, i + 1, k)), (ix(1, i, k), ix(1, i + 1, k), ix(1, i + 1, k + 1), ix(1, i, k + 1))]
        F.append((ix(0, i, q - 1), ix(1, i, q - 1), ix(1, i + 1, q - 1), ix(0, i + 1, q - 1)))
    L.append((np.array(V_), F)); return L


def medidas():
    """Juntas deste corpo; tem de rodar ANTES de exportar, que grava as juntas logo no comeco."""
    zt = M["topo"]; ox = M["tronco"][0] / 2 + M["braco"][0] / 2 + .003; px = M["perna"][0] / 2 + .0025
    J["cabeca"] = V(0, 0, zt - .004)
    for l, s in (("E", 1), ("D", -1)):
        J["uarm" + l] = V(s * ox, 0, zt - .105); J["farm" + l] = J["uarm" + l] - V(0, 0, .23); J["mao" + l] = J["uarm" + l] - V(0, 0, .445)
        for q, z in (("coxa", .62), ("canela", .345), ("pe", .09)): J[q + l] = V(s * px, 0, z)
    K.G.J.update(J)


def barra(p):
    """Tronco com a barra do casaco levada pela coxa: em pe nada muda, com o joelho alto a calca nao fura o pano."""
    W = K.peso_torso(p); q = np.clip(1 - (p[:, 2] - .612) / .13, 0, 1) ** 1.2 * .52; e = np.clip(.5 + p[:, 0] / .10, 0, 1); W *= (1 - q)[:, None]
    W[:, K.OSSOS.index("coxaE")] += q * e; W[:, K.OSSOS.index("coxaD")] += q * (1 - e); return W


def extras(f, por):
    """Acessorios em blocos presos ao tronco ou a cabeca. Frente do boneco = -y."""
    (tw, td), zt = M["tronco"], M["topo"]; w, d, h = M["cabeca"]; z0 = J["cabeca"][2]; fr = -td / 2; fc = -d / 2; T = lambda p: K.rigido(p, "cabeca"); fo = "fosco_liso"
    def cx(cw, cd, a, b, x, y, cor_, onde=None, r=.012, mat=fo): por(bloco(cw, cd, a, b, r, 2, (x, y)), cor_, mat, onde or barra)
    def inclina(cw, cd, a, b, x, y, cor_, g, onde=None):
        v, q = bloco(cw, cd, a, b, .008, 6); c = (a + b) / 2; v = v.copy(); X = v[:, 0].copy(); Z = v[:, 2] - c; v[:, 0] = X * np.cos(g) - Z * np.sin(g) + x; v[:, 2] = X * np.sin(g) + Z * np.cos(g) + c; v[:, 1] += y; por((v, q), cor_, fo, onde or barra)
    for e in f.get("x", []):
        e, _, c = e.partition(":")
        if e == "gola": [inclina(.085, .02, zt - .30, zt - .005, s * .085, fr - .006, "F2EEE6", -s * .30) for s in (1, -1)]
        if e == "gravata": cx(.062, .022, zt - .42, zt - .06, 0, fr - .014, "B23A34"); cx(.075, .03, zt - .075, zt - .02, 0, fr - .014, "8F2C28")
        if e == "gravatinha": [cx(.075, .03, zt - .085, zt - .025, s * .045, fr - .012, "B23A34") for s in (1, -1)]
        if e == "faixa": inclina(.105, .016, zt - .66, zt + .02, .0, fr - .016, "2F8F5B", .62); inclina(.040, .020, zt - .66, zt + .02, .0, fr - .018, "E2BC4A", .62); inclina(.105, .016, zt - .66, zt + .02, .0, -fr + .010, "2F8F5B", -.62)
        if e in ("bigode", "bigodao"): k = 1.0 if e == "bigode" else 1.45; q = "3A2A24" if e == "bigode" else "B9B6B0"; [inclina(.090 * k, .035, z0 + .108 - .016 * k, z0 + .108 + .016 * k, s * .044 * k, fc - .010, q, -s * .30, T) for s in (1, -1)]
        if e == "sobrancelha": [cx(.085, .03, z0 + .262, z0 + .286, s * .078, fc - .008, "B9B6B0", T) for s in (1, -1)]
        if e == "cartola": cx(.50, .48, z0 + h - .035, z0 + h - .005, 0, 0, "1E1C22", T); cx(.345, .335, z0 + h - .02, z0 + h + .27, 0, 0, "1E1C22", T, .03); cx(.355, .345, z0 + h, z0 + h + .055, 0, 0, "B23A34", T)
        if e == "boina": cx(w + .035, d + .035, z0 + h - .115, z0 + h + .045, 0, .012, "6B4F3A", T, .045); cx(w * .80, .16, z0 + h - .105, z0 + h - .075, 0, fc - .055, "543D2C", T)
        if e == "testeira": cx(w + .022, d + .022, z0 + h - .125, z0 + h - .065, 0, 0, "C9473C", T)
        if e == "cabelo": cx(w + .030, d + .030, z0 + h - .085, z0 + h + .030, 0, .010, c, T, .05); cx(w + .030, d * .55, z0 + .12, z0 + h - .02, 0, d * .245, c, T, .04)
        if e == "coque": cx(w + .030, d + .030, z0 + h - .085, z0 + h + .030, 0, .010, "2A201E", T, .05); cx(w + .030, d * .5, z0 + .14, z0 + h - .02, 0, d * .27, "2A201E", T, .04); cx(.17, .17, z0 + h + .01, z0 + h + .16, 0, .05, "2A201E", T, .06)
        if e == "colar": [cx(.045, .035, zt - .10 - .030 * (3 - abs(i)), zt - .055 - .030 * (3 - abs(i)), i * .052, fr - .012, "F4EFE4", None, .016) for i in range(-3, 4)]
        if e == "avental": cx(tw * .74, .018, .60, zt - .20, 0, fr - .012, "EFE7DA"); cx(.22, .024, .70, .84, 0, fr - .020, "D8C9B2")
        if e == "palha": cx(.60, .58, z0 + h - .055, z0 + h - .025, 0, 0, "D8B873", T, .015); cx(.33, .32, z0 + h - .04, z0 + h + .12, 0, 0, "D8B873", T, .05); cx(.34, .33, z0 + h - .02, z0 + h + .02, 0, 0, "8A4A3A", T)
        if e == "oculos": [cx(.115, .016, z0 + .16, z0 + .255, s * .078, fc - .012, "3A3A40", T, .02) for s in (1, -1)]; [cx(.09, .018, z0 + .172, z0 + .243, s * .078, fc - .014, "E8F0F2", T, .015) for s in (1, -1)]
        if e == "mochila": cx(.42, .20, .72, zt - .06, 0, td / 2 + .10, "2E7F78", None, .05); cx(.30, .07, .76, .98, 0, td / 2 + .22, "256A64", None, .03)
        if e == "jardineira": cx(tw + .016, td + .016, .606, .80, 0, 0, f["calca"], None, .02); cx(tw * .62, .022, .78, zt - .17, 0, fr - .008, f["calca"]); [cx(.060, .022, zt - .20, zt + .004, s * .165, fr - .008, f["calca"]) for s in (1, -1)]; [cx(.030, .012, zt - .205, zt - .175, s * .165, fr - .022, "D9B25E") for s in (1, -1)]
        if e == "cinto": cx(tw + .05, td + .05, .625, .70, 0, 0, "7A4E2E", None, .02); cx(.10, .02, .628, .697, 0, fr - .030, "D9B25E"); [cx(.13, .075, .53, .68, s * .225, fr - .045, "8E5E38", None, .02) for s in (1, -1)]; cx(.030, .03, .66, .82, .20, fr - .050, "C9473C"); cx(.030, .03, .66, .80, .25, fr - .050, "AEB6BE"); cx(.035, .03, .66, .83, -.22, fr - .050, "D9B25E")


def gente(nome):
    f = GENTE[nome]; S = []; (tw, td), zt = M["tronco"], M["topo"]; bw, bd = M["braco"]; pw, pd = M["perna"]; ox = J["uarmE"][0]; px = J["coxaE"][0]
    def por(vf, c, mat, W, uv=None): S.append([vf[0], vf[1], np.broadcast_to(cor(c), (len(vf[0]), 3)).copy(), mat, W(vf[0]) if callable(W) else W] + ([uv] if uv is not None else []))
    por(bloco(tw, td, .612, zt, .030, 12, forma=lambda t: (.985 + .015 * min(1, t * 1.5), 1)), f["casaco"], "casaco_t", barra)
    for l, s in (("E", 1), ("D", -1)):
        def solto(vf, c, mat, W, perna=False):                               # impressao em coordenada propria da peca: nao sofre com a pose
            uv = np.c_[(vf[0][:, 0] - J[("coxa" if perna else "uarm") + l][0]) * s, vf[0][:, 2]]; p = K.abre(vf[0], l, perna); por((p, vf[1]), c, mat, W, uv)
        zb = zt - .008; solto(bloco(bw, bd, zb - .515, zb, .030, 14, (s * ox, 0)), f.get("manga", f["casaco"]), "casaco_b", dobra(l, False))
        solto(bloco(bw - .026, bd - .026, zb - .606, zb - .500, .030, 3, (s * ox, 0), topo=False), f["pele"], "pele15", lambda p, l=l: K.rigido(p, "farm" + l))
        solto(bloco(pw, pd, .105, .622, .022, 14, (s * px, 0), cil=True), f["calca"], "calca15", dobra(l, True), True)
        solto(bloco(pw + .010, pd + .040, 0, .122, .024, 4, (s * px, -.013)), f["sapato"], "sapato15", lambda p, l=l: K.rigido(p, "pe" + l), True)
    w, d, h = M["cabeca"]; por(cranio(V(0, 0, J["cabeca"][2] + h / 2), w, d, h), f["pele"], "rosto5", lambda p: K.rigido(p, "cabeca"))
    if f.get("bone"):
        for q, mt in zip(bone(V(0, 0, J["cabeca"][2] + h / 2), w, d, h), ("bone15", "aba15")): por(q, f["bone"], mt, lambda p: K.rigido(p, "cabeca"))
    extras(f, por); return S


def fundo(_):
    pr = [(-9, 0)] + [(5 + 4 * np.sin(a), 4 - 4 * np.cos(a)) for a in np.linspace(0, np.pi / 2, 14)] + [(9, 14)]; v = [(x, y, z) for y, z in pr for x in (-16, 16)]
    v = np.array(v, float); f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]
    return [[v, f, np.broadcast_to(cor("A9ACB0"), (len(v), 3)).copy(), "fundo15", K.rigido(v, "bacia")]]


K.ator = lambda n, f, d=1.0: fundo(n) if n == "FUNDO" else gente(n)
K.escurece = lambda S, r, *a: None if len(S) == 1 else corpo13.escurece0(S, 32, .12, .50)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); g_ = GENTE.get(a[1], {}).get("largo", 1.0); M.update(tronco=(M["tronco"][0] * g_, M["tronco"][1] * (1 + (g_ - 1) * .7)), braco=(M["braco"][0] * (1 + (g_ - 1) * .8), M["braco"][1] * (1 + (g_ - 1) * .6)), perna=(M["perna"][0] * (1 + (g_ - 1) * .7), M["perna"][1])); medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=GENTE.get(n, {}).get("pele", "FFFFFF"), cabc="33231C", tcab=ESC, iris="2A1C16") for n in a[1:]}, lambda n: 1.0)
    j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]
    json.dump(j, open(a[0] + "/atores.json", "w"))
