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
         "VIZ5": dict(pele="BC8760", casaco="8799AE", calca="3E4652", sapato="6A625A")}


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


def gente(nome):
    f = GENTE[nome]; S = []; (tw, td), zt = M["tronco"], M["topo"]; bw, bd = M["braco"]; pw, pd = M["perna"]; ox = J["uarmE"][0]; px = J["coxaE"][0]
    def por(vf, c, mat, W, uv=None): S.append([vf[0], vf[1], np.broadcast_to(cor(c), (len(vf[0]), 3)).copy(), mat, W(vf[0]) if callable(W) else W] + ([uv] if uv is not None else []))
    por(bloco(tw, td, .612, zt, .030, 12, forma=lambda t: (.985 + .015 * min(1, t * 1.5), 1)), f["casaco"], "casaco_t", barra)
    for l, s in (("E", 1), ("D", -1)):
        def solto(vf, c, mat, W, perna=False):                               # impressao em coordenada propria da peca: nao sofre com a pose
            uv = np.c_[(vf[0][:, 0] - J[("coxa" if perna else "uarm") + l][0]) * s, vf[0][:, 2]]; p = K.abre(vf[0], l, perna); por((p, vf[1]), c, mat, W, uv)
        zb = zt - .008; solto(bloco(bw, bd, zb - .515, zb, .030, 14, (s * ox, 0)), f["casaco"], "casaco_b", dobra(l, False))
        solto(bloco(bw - .026, bd - .026, zb - .606, zb - .500, .030, 3, (s * ox, 0), topo=False), f["pele"], "pele15", lambda p, l=l: K.rigido(p, "farm" + l))
        solto(bloco(pw, pd, .105, .622, .022, 14, (s * px, 0), cil=True), f["calca"], "calca15", dobra(l, True), True)
        solto(bloco(pw + .010, pd + .040, 0, .122, .024, 4, (s * px, -.013)), f["sapato"], "sapato15", lambda p, l=l: K.rigido(p, "pe" + l), True)
    w, d, h = M["cabeca"]; por(cranio(V(0, 0, J["cabeca"][2] + h / 2), w, d, h), f["pele"], "rosto5", lambda p: K.rigido(p, "cabeca"))
    if f.get("bone"):
        for q, mt in zip(bone(V(0, 0, J["cabeca"][2] + h / 2), w, d, h), ("bone15", "aba15")): por(q, f["bone"], mt, lambda p: K.rigido(p, "cabeca"))
    return S


def fundo(_):
    pr = [(-9, 0)] + [(5 + 4 * np.sin(a), 4 - 4 * np.cos(a)) for a in np.linspace(0, np.pi / 2, 14)] + [(9, 14)]; v = [(x, y, z) for y, z in pr for x in (-16, 16)]
    v = np.array(v, float); f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]
    return [[v, f, np.broadcast_to(cor("A9ACB0"), (len(v), 3)).copy(), "fundo15", K.rigido(v, "bacia")]]


K.ator = lambda n, f, d=1.0: fundo(n) if n == "FUNDO" else gente(n)
K.escurece = lambda S, r, *a: None if len(S) == 1 else corpo13.escurece0(S, 32, .12, .50)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=GENTE.get(n, {}).get("pele", "FFFFFF"), cabc="33231C", tcab=ESC, iris="2A1C16") for n in a[1:]}, lambda n: 1.0)
    j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]
    json.dump(j, open(a[0] + "/atores.json", "w"))
