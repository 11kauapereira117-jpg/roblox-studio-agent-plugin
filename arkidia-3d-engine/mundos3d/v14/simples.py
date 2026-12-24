"""WORLDS 3D V1.4 (experimental): personagens simples de brinquedo. Mesmo esqueleto e mesmas medidas de perna e braco da V1.2: todo movimento, contato e rosto continuam valendo.
blender -b -P simples.py -- SAIDA NOME...    nomes: MODELO_A MODELO_B MODELO_C ESTUDIO"""
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "../v13"))
import numpy as np
import corpo13
K = corpo13.K; G, V, Malha, J, cor, I = K.G, K.V, K.Malha, K.J, K.cor, K.I
# k = tamanho da cabeca; R = meia largura, meia fundura, meia altura (vezes k); E = quadradice (2 redondo, 5 bloco)
MOD = {
    "MODELO_A": dict(k=.90, R=(.250, .238, .262), E=2.75, cab_z=1.135, ombro=.236, br=(.074, .066), ebr=2.3, perna=(.092, .086), epe=2.6, mat="acetinado", torso="estampaA", manga="1F55C8", perna_c="2A3350", pe_c="F2EEE6", sola="C8322E", pele="DE9468", cabelo="6A3C28", mecha="2E8BFF", tronco="1F55C8"),
    "MODELO_B": dict(k=.88, R=(.262, .240, .262), E=4.6, cab_z=1.125, ombro=.300, br=(.088, .084), ebr=5.0, perna=(.098, .096), epe=5.5, mat="fosco_liso", torso="estampaB", manga="C01A20", perna_c="34405E", pe_c="2E8BFF", sola="F2EEE6", pele="C97F54", cabelo="55301F", mecha="2E8BFF", tronco="C01A20"),
    "MODELO_C": dict(k=1.20, R=(.262, .246, .262), E=2.35, cab_z=1.00, ombro=.205, br=(.060, .058), ebr=2.0, perna=(.088, .092), epe=2.0, mat="verniz", torso="estampaC", manga="C01A20", perna_c="39435F", pe_c="F2A21E", sola="F2EEE6", pele="E8A070", cabelo="2E8BFF", mecha="2E8BFF", tronco="2460D0")}


def haste(z0, z1, r0, r1, c, e, em, topo=.9, base=.5, n=12):
    """Cilindro ou bloco de pontas arredondadas, com aneis para dobrar macio."""
    m = Malha(); an = []; s = 5
    for i in range(s): a = np.pi / 2 * i / s; an.append((z0 + topo * r0 * (np.cos(a)), r0 * max(np.sin(a), .02), r0 * max(np.sin(a), .02)))
    for t in np.linspace(0, 1, n): r = r0 + (r1 - r0) * t; an.append((z0 + (z1 - z0) * t, r, r))
    for i in range(1, s + 1): a = np.pi / 2 * i / s; an.append((z1 - base * r1 * np.sin(a), r1 * max(np.cos(a), .02), r1 * max(np.cos(a), .02)))
    m.aneis(an[::-1], c, "x", e, 36, em=em); return K.pecas(m)[0]


def peso_haste(l, perna):
    def w(p):
        W = np.zeros((len(p), len(K.OSSOS))); t, _ = K.eixo(p, l, perna); d = .275 if perna else .23; n = ("coxa", "joelho", "canela") if perna else ("uarm", "cotov", "farm")
        K.tenda(W, K.sm(d - .085, d + .085, t), *[q + l for q in n]); return W
    return w


def modelo(nome):
    f = MOD[nome]; k = f["k"]; S = []; J["cabeca"] = V(0, .01, f["cab_z"]); mt = f["mat"]
    for l, s in (("E", 1), ("D", -1)):
        for q, z in (("uarm", 1.030 if nome != "MODELO_C" else .955), ("farm", 0), ("mao", 0)): J[q + l] = V(s * f["ombro"], 0, z)
        J["farm" + l][2] = J["uarm" + l][2] - .23; J["mao" + l][2] = J["uarm" + l][2] - .445
    def por(p, c, mat, W): S.append([np.asarray(p[0]), p[1], np.broadcast_to(cor(c), (len(p[0]), 3)).copy(), mat, W(np.asarray(p[0])) if callable(W) else W])
    def malha(m, W, osso_l=None, perna=False):
        for p in K.pecas(m):
            w = W(p[0]) if callable(W) else K.rigido(p[0], W)
            if osso_l: p[0] = K.abre(p[0], osso_l, perna)
            S.append([p[0], p[1], p[2], p[3][0], w])
    # tronco: uma peca so; a roupa e IMPRESSA pelo material (nitida em qualquer distancia)
    if nome == "MODELO_A": pr, e = [(.585, .02, .02), (.587, .120, .080), (.600, .152, .108), (.625, .166, .120), (.74, .170, .124), (.90, .176, .126), (1.00, .180, .124), (1.055, .172, .116), (1.090, .146, .098), (1.108, .105, .074), (1.114, .02, .02)], 3.0
    elif nome == "MODELO_B": pr, e = [(.582, .02, .02), (.584, .165, .090), (.592, .192, .116), (.612, .204, .128), (.74, .208, .130), (.90, .210, .131), (1.05, .210, .130), (1.088, .204, .124), (1.108, .188, .108), (1.116, .150, .08), (1.118, .02, .02)], 6.0
    else: pr, e = [(.440, .02, .02), (.442, .110, .090), (.455, .165, .135), (.485, .198, .160), (.55, .216, .172), (.64, .218, .172), (.75, .204, .160), (.86, .180, .140), (.95, .152, .118), (1.01, .118, .092), (1.03, .02, .02)], 2.15
    zs = np.unique(np.r_[[p[0] for p in pr], np.linspace(pr[2][0], pr[-3][0], 14)]); C = Malha(); C.aneis([(z, np.interp(z, [p[0] for p in pr], [p[1] for p in pr]), np.interp(z, [p[0] for p in pr], [p[2] for p in pr])) for z in zs], f["tronco"], "x", e, 56)
    p = K.pecas(C)[0]; por(p, f["tronco"], f["torso"], K.saia_peso if nome == "MODELO_C" else K.peso_torso)
    if nome == "MODELO_A":                                                   # gola levantada, fecho de metal e cinto
        m = Malha(); m.tubo([V(np.sin(a) * .098, -np.cos(a) * .080 + .004, 1.098 + .016 * np.cos(a / 2) ** 2 * -1) for a in np.radians(np.linspace(34, 326, 15))], .027, "2C66DC", mt, 12, 1.25, 2); malha(m, "torso")
        m = Malha(); m.bola((.013, .009, .017), "D8DCE4", "metal", 3, 14, 8, em=(.050, -.126, .70)); malha(m, K.peso_torso)
    if nome == "MODELO_B":                                                   # capuz caido atras, cordoes com ponta de metal
        m = Malha(); m.tubo([V(np.sin(a) * .135, -np.cos(a) * .104 + .012, 1.108 - .010 * np.cos(a)) for a in np.radians(np.linspace(0, 360, 21))], [.030 + .030 * (1 - np.cos(a)) / 2 for a in np.radians(np.linspace(0, 360, 21))], "9C1218", mt, 12, 1.0, 1); malha(m, "torso")
        for s in (-1, 1):
            m = Malha(); m.tubo([V(s * .045, -.128, 1.085), V(s * .050, -.141, 1.04), V(s * .050, -.139, .985)], .0075, "F2EEE6", mt, 8, 1, 3); m.tubo([V(s * .050, -.139, .988), V(s * .050, -.139, .955)], .0095, "D8DCE4", "metal", 10, 1, 1); malha(m, "torso")
    if nome == "MODELO_C":                                                   # colete: gola fofa e puxador de metal
        m = Malha(); m.tubo([V(np.sin(a) * .118, -np.cos(a) * .096, .985) for a in np.radians(np.linspace(20, 340, 19))], .030, f["tronco"], mt, 14, 1, 2); m.tubo([V(.004, -.128, .955), V(.004, -.146, .915)], .010, "E8ECF2", "metal", 10, .6, 1); malha(m, "torso")
    # bracos, punhos, maos
    for l, s in (("E", 1), ("D", -1)):
        u = J["uarm" + l]; r0, r1 = f["br"]; z1 = u[2] - (.375 if nome != "MODELO_C" else .37)
        p = haste(u[2] - .010, z1, r0, r1, f["manga"], f["ebr"], (u[0], 0, 0), 1.0 if f["ebr"] < 4 else .55, .15); p[0] = K.abre(p[0], l); por(p, f["manga"], mt, peso_haste(l, False))
        m = Malha(); m.tubo([V(u[0] + np.cos(a) * r1 * .84, np.sin(a) * r1 * .84, z1 - .006) for a in np.linspace(0, 2 * np.pi, 21)], .021, {"MODELO_A": "2C66DC", "MODELO_B": "9C1218", "MODELO_C": "F2EEE6"}[nome], mt, 10, 1.0, 1)
        if f["ebr"] < 4: malha(m, "farm" + l, l)
        h = J["mao" + l]; q = 1.18 if nome == "MODELO_C" else 1.0; m = Malha()     # luva simples: palma e polegar numa peca so
        wr = .049 if nome == "MODELO_C" else .034; m.aneis([(h[2] + .085, wr, wr), (h[2] + .02, wr, wr)], f["pele"], em=(h[0], 0, 0), seg=20)
        m.bola(V(.046, .056, .062) * q, f["pele"], "x", 2.4 if nome != "MODELO_B" else 4.0, 22, 14, em=h + V(0, 0, -.022)); m.tubo([h + V(-s * .012, -.034, -.005) * q, h + V(-s * .020, -.064, -.020) * q, h + V(-s * .022, -.076, -.046) * q], [.023 * q, .022 * q, .018 * q], f["pele"], "x", 12)
        vf = corpo13.fundir0([[K.abre(p[0], l), *p[1:]] for p in K.pecas(m)], .0075, 6); por(vf, f["pele"], mt, lambda p, l=l: K.rigido(p, "mao" + l))
        # pernas e tenis
        c = J["coxa" + l]; r0, r1 = f["perna"]; x = c[0] + (s * -.004 if nome == "MODELO_B" else 0)
        p = haste(c[2] - .02, .135, r0, r1, f["perna_c"], f["epe"], (x, 0, 0), .4, .12, 14); p[0] = K.abre(p[0], l, True); por(p, f["perna_c"], mt, peso_haste(l, True))
        m = Malha(); w = {"MODELO_A": 1.0, "MODELO_B": 1.02, "MODELO_C": 1.16}[nome]; ee = {"MODELO_A": 2.6, "MODELO_B": 4.6, "MODELO_C": 2.2}[nome]
        m.aneis([(z, a * w, b * w, x, -.034 * w + d) for z, a, b, d in ((.0, .072, .122, 0), (.004, .084, .134, 0), (.030, .087, .137, 0), (.034, .083, .133, 0))], f["sola"], mt, ee, 40)
        m.aneis([(z, a * w, b * w, x, -.034 * w + d) for z, a, b, d in ((.030, .080, .130, 0), (.060, .083, .131, 0), (.090, .080, .118, .010), (.115, .076, .098, .026), (.140, .072, .080, .038), (.150, .062, .066, .040), (.153, .02, .02, .04))], f["pe_c"], mt, ee, 40)
        malha(m, "pe" + l, l, True)
    # cabeca
    R = V(*f["R"]) * k; C = J["cabeca"] + V(0, 0, .27 * k); m = Malha(); m.bola(R, f["pele"], "rosto4", f["E"], 72, 48, em=C); p = K.pecas(m)[0]
    if nome == "MODELO_C": q = (p[0][:, 2] - C[2]) / R[2]; p[0][:, :2] *= (1 + .05 * np.clip(-q, -1, 1))[:, None]
    por(p, f["pele"], "rosto4", lambda p: K.rigido(p, "cabeca")); cb = lambda m: malha(m, "cabeca")
    m = Malha(); m.aneis([(J["cabeca"][2] - .055, .078, .074), (J["cabeca"][2] + .05, .078, .074)], f["pele"], mt, 2, 28); cb(m)
    if nome != "MODELO_B":
        for s in (-1, 1): m = Malha(); m.bola(V(.026, .038, .050) * k, f["pele"], mt, 2.2, 18, 12, em=C + V(s * R[0] * .985, .012, -.012)); cb(m)
    if nome == "MODELO_A":                                                   # cabelo de encaixe: casca lisa e gomos largos para a frente; um deles e a mecha azul
        m = Malha(); m.bola(R * 1.085, f["cabelo"], "x", f["E"], 60, 40, em=C + V(0, .012, .010), tirar=lambda p: p[2] < (.56 if p[1] < -.30 else .02 if p[1] < .10 else -.50))
        gomo = lambda a, r: m.tubo([C + V(*q) * k for q in a], [x * k for x in r], f["cabelo"], "x", 20, .85, 8)
        for a in ([(.215, .06, .200), (.200, -.10, .262), (.150, -.225, .245), (.085, -.285, .165)], [(-.10, .08, .265), (-.125, -.08, .310), (-.175, -.205, .255), (-.245, -.255, .150)]): gomo(a, [.050, .078, .070, .012])
        for a in ([(.10, .20, .205), (.10, .06, .290), (.07, -.06, .305)], [(-.06, .22, .200), (-.07, .10, .295), (-.10, -.02, .310)]): gomo(a, [.055, .090, .050])
        por(corpo13.fundir0(K.pecas(m), .0105, 10, .03), f["cabelo"], mt, lambda p: K.rigido(p, "cabeca"))
        m = Malha(); m.tubo([C + V(*q) * k for q in ((.050, .060, .285), (.050, -.090, .345), (.005, -.225, .325), (-.075, -.300, .235), (-.150, -.300, .160))], [.034 * k, .078 * k, .082 * k, .056 * k, .010 * k], f["mecha"], mt, 26, .85, 10); cb(m)
    if nome == "MODELO_B":                                                   # cabelo em blocos macios: tampa, nuca, costeletas; mecha azul no canto da franja
        B = lambda x, y, z, a, b, c, cor_=None, e=5.0: m.bola(V(a, b, c) * k, cor_ or f["cabelo"], mt, e, 48, 32, em=C + V(x, y, z) * k)
        m = Malha(); B(0, .012, .225, .285, .270, .088); B(0, .165, .02, .283, .118, .250); B(.245, .03, .09, .040, .110, .150); B(-.245, .03, .09, .040, .110, .150); B(-.045, .03, .300, .205, .200, .055); B(.150, -.145, .262, .118, .150, .098, f["mecha"]); cb(m)
    if nome == "MODELO_C":                                                   # sem cabelo: so um topete azul em onda
        m = Malha()
        for a, r in [([(.0, .05, .225), (.005, .02, .315), (.045, -.05, .385), (.115, -.115, .395), (.165, -.135, .350)], [.062, .080, .078, .050, .010])]: m.tubo([C + V(*q) * k for q in a], [x * k for x in r], f["mecha"], "x", 24, 1, 10)
        por(corpo13.fundir0(K.pecas(m), .0090, 6), f["mecha"], mt, lambda p: K.rigido(p, "cabeca"))
    return S


def estudio(_):
    """Bancada de gente grande: tudo gigante perto dos bonecos. z para cima, fundo em +y."""
    S = []; R = np.random.default_rng(4)
    def fim(m):
        for p in K.pecas(m): S.append([p[0], p[1], p[2], p[3][0], K.rigido(p[0], "bacia")])
    m = Malha(); m.caixa((26, 15, .5), "B9764A", "mesa", .12, em=(0, 3, -.5)); fim(m)
    m = Malha(); m.caixa((40, .4, 24), "3E4C78", "parede4", .1, em=(0, 13, -4)); fim(m)
    def livro(x, y, z, d, c, g, lombo="F4E7C8"):
        a, b, h = d; Rz = K.girar("Z", g); m = Malha(); m.caixa((a, b, h * .16), c, "acetinado", .05, Rz, (x, y, z)); m.caixa((a, b, h * .16), c, "acetinado", .05, Rz, (x, y, z + h * .84)); m.caixa((a * .95, b * .93, h * .70), "F1E6CF", "papel", .03, Rz, V(x, y, z + h * .15) + Rz @ V(0, .06, 0)); m.caixa((a, .10, h), c, "acetinado", .045, Rz, V(x, y, z) + Rz @ V(0, -b / 2 + .04, 0)); m.caixa((a * .5, .03, h * .34), lombo, "fosco_liso", .014, Rz, V(x, y, z + h * .33) + Rz @ V(0, -b / 2 - .012, 0)); fim(m)
    livro(-3.5, 4.4, 0, (4.4, 3.2, .85), "C8402E", 7); livro(-3.3, 4.5, .85, (4.0, 3.0, .70), "2F9A86", -5); livro(-3.6, 4.4, 1.55, (3.6, 2.7, .80), "E8A22E", 3)
    m = Malha(); m.bola((.62, .62, .62), "7FBF4A", "verniz", 2, 32, 20, em=(-3.6, 4.2, 2.93)); m.tubo([V(-3.6, 4.2, 3.45), V(-3.55, 4.2, 3.75)], .045, "6A4428", "fosco_liso", 8); fim(m)
    # caneca com lapis
    x, y = 3.3, 5.2; m = Malha(); m.aneis([(0, 1.10, 1.10), (.06, 1.22, 1.22), (.5, 1.28, 1.28), (2.4, 1.28, 1.28), (2.5, 1.24, 1.24), (2.44, 1.14, 1.14), (.4, 1.10, 1.10)], "2F7FE0", "verniz", 2, 48, em=(x, y, 0)); m.aneis([(1.0, 1.292, 1.292), (1.45, 1.292, 1.292)], "F4EFE4", "verniz", 2, 48, em=(x, y, 0), tampa=False); m.tubo([V(x + 1.2, y - .2, 2.0), V(x + 1.95, y - .3, 1.9), V(x + 2.05, y - .3, 1.1), V(x + 1.2, y - .2, .65)], .17, "2F7FE0", "verniz", 14, 1, 6); fim(m)
    for i, c in enumerate(("F2B62C", "E2483A", "49B36A", "F2B62C", "8A5AD0")):
        a = i * 1.26 + .5; d = V(np.cos(a) * .55, np.sin(a) * .5, 0); b = V(x, y, .3) + d * .6; t = V(x, y, 4.0 + .5 * (i % 3)) + d * 2.0; u = (t - b) / np.linalg.norm(t - b); m = Malha(); m.tubo([b, t], .17, c, "acetinado", 6, 1, 1); m.tubo([t, t + u * .42], [.17, .055], "E9C391", "papel", 12, 1, 1); m.tubo([t + u * .40, t + u * .56], [.058, .012], c, "acetinado", 10, 1, 1); fim(m)
    # moedas, dado, borracha, clipe, lapis deitado, blocos
    for i in range(6): m = Malha(); m.aneis([(0, .50, .50), (.02, .56, .56), (.10, .56, .56), (.12, .50, .50)], "E8B23C", "metal", 2, 40, em=(-2.15 + .04 * np.sin(i * 2.1), 1.75 + .04 * np.cos(i * 1.7), i * .122)); fim(m)
    m = Malha(); m.caixa((.85, .85, .85), "F4F0E6", "verniz", .14, K.girar("Z", 24), (2.35, 1.65, 0)); fim(m)
    Rz = K.girar("Z", 24); c0 = V(2.35, 1.65, .425); m = Malha()
    for u, v in ((-.2, .2), (.2, -.2), (0, 0), (.2, .2), (-.2, -.2)): m.bola((.075, .02, .075), "D8322C", "acetinado", 2, 14, 8, Rz, c0 + Rz @ V(u, -.425, v))
    for u, v in ((-.2, .2), (.2, -.2)): m.bola((.02, .075, .075), "26304E", "acetinado", 2, 14, 8, Rz, c0 + Rz @ V(-.425, u, v))
    fim(m)
    m = Malha(); m.tubo([V(-4.6, .9, .17), V(-2.9, -.6, .17)], .17, "49B36A", "acetinado", 6, 1, 1); m.tubo([V(-2.9, -.6, .17), V(-2.6, -.865, .17)], [.17, .05], "E9C391", "papel", 12, 1, 1); fim(m)
    m = Malha(); m.caixa((1.3, .75, .42), "F08CA0", "fosco_liso", .10, K.girar("Z", -18), (4.2, .8, 0)); m.caixa((.62, .78, .44), "3C6CD8", "papel", .04, K.girar("Z", -18), (4.53, .69, -.004)); fim(m)
    m = Malha(); q = [(0, 0), (.9, 0), (1.05, .16), (.9, .32), (-.1, .32), (-.28, .13), (-.1, -.08), (1.1, -.08)]; m.tubo([V(.9 + a * .75, .9 + b * .9, .035) for a, b in q], .034, "C8D0DC", "metal", 10, 1, 6); fim(m)
    # prateleira do fundo, com caixas coloridas, e lampadas
    m = Malha(); m.caixa((24, 2.0, .35), "8A5636", "acetinado", .08, em=(0, 11.6, 5.2)); fim(m)
    for i in range(13): m = Malha(); h = 1.2 + 2.2 * R.random(); m.caixa((1.05 + .5 * R.random(), 1.2, h), ("E2483A", "F2B62C", "49B36A", "3C8CE8", "F4EFE4", "8A5AD0")[i % 6], "acetinado", .08, em=(-9.6 + i * 1.62, 11.4, 5.55)); fim(m)
    for i in range(9): m = Malha(); m.bola(.26, "FFD79A", "lampada", 2, 14, 10, em=(-9 + i * 2.25, 10.2, 4.35 - .35 * np.sin(i * 1.3) ** 2)); fim(m)
    return S


K.ator = lambda n, f, d=1.0: estudio(n) if n == "ESTUDIO" else modelo(n)
esc0 = K.escurece
K.escurece = lambda S, r, *a: None if len(S) > 70 else corpo13.escurece0(S, 40, .16, .62)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=MOD.get(n, {}).get("pele", "FFFFFF"), cabc=MOD.get(n, {}).get("cabelo", "3A221A") if n != "MODELO_C" else "2A3350", tcab=MOD.get(n, {}).get("k", 1), iris="2E6FD8" if n == "MODELO_C" else "3A2418") for n in a[1:]}, lambda n: 1.0)
    import json; j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]
    json.dump(j, open(a[0] + "/atores.json", "w"))
