"""Estilo QUADRADO do elenco 3.5: mesmo esqueleto, mesmos ossos e mesmas animacoes; so a forma muda. Entra em gente35.py por exec (usa os nomes de la). REAL35=1 no ambiente devolve o estilo anterior."""
EQ = 5.0                                                                    # quina da cabeca: 2 = redonda, 5 = bloco de canto macio
def quadro_(x, y, e=EQ): return (abs(x) ** e + abs(y) ** e) ** (-1 / e)
def cranioQ(C, w, d, h, r=.070, rz=.058):                                   # cabeca retangular de cantos suaves; a frente e plana, para o rosto pintado
    L = []; a = np.linspace(0, np.pi / 2, 8)
    for q in a: k = rz * (1 - np.sin(q)); L.append((C[2] - h / 2 + rz * (1 - np.cos(q)), w / 2 - k, d / 2 - k, max(.012, r - k * .5)))
    for t in np.linspace(.1, .9, 7): L.append((C[2] - h / 2 + rz + (h - 2 * rz) * t, w / 2, d / 2, r))
    for q in a[::-1]: k = rz * (1 - np.sin(q)); L.append((C[2] + h / 2 - rz * (1 - np.cos(q)), w / 2 - k, d / 2 - k, max(.012, r - k * .5)))
    v, F = loft0([(z, x, y, q, C[0], C[1]) for z, x, y, q in L], seg=8); return v, F
def cascaQ(w, b, t):                                                        # casca do cabelo acompanha a cabeca quadrada
    x, y = np.cos(w), np.sin(w); f = quadro_(x, y); k = np.cos(t * np.pi / 2) ** .34 if t < 1 else .02; return x * f * (cw / 2 + .004) * k, y * f * (cd_ / 2 + .004) * k + .002, Z0 + b + (ch + .010 - b) * np.sin(t * np.pi / 2) ** .8
def ptQ(x, y, sobe=0.0): m = max(abs(x), abs(y)); return np.array([x * (cw / 2 + .004) * .95, y * (cd_ / 2 + .004) * .95, Z0 + ch + .010 - .060 * max(0, m - .70) ** 1.6 * 3 + sobe])
def blocoQ(P, larg, esp, c, tom=1.0, n=10, ponta=.42, centro=None, cheio=.0, lado=0.0, abre=0.0, comp=1.0):   # tufo de cabelo em bloco: largura quase constante, ponta cortada, quina macia
    P = np.array(P, float); u = np.linspace(0, comp, n); g = len(P) - 1; from_ = [1, 3, 3, 1] if g == 3 else [1, 2, 1]; X = sum((from_[i] * (u ** i) * (1 - u) ** (g - i))[:, None] * P[i] for i in range(g + 1))
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; ce = np.array(centro if centro is not None else (0, .01, Z0 + ch * .45)); L = []
    k = np.interp(u, [0, .12, .62, .90, 1], [.80, .96, 1, .5 + ponta * .5, ponta]); S = np.array([(-1, -.55), (-1, .55), (-.72, 1), (.72, 1), (1, .55), (1, -.55), (.72, -1), (-.72, -1)])
    for i in range(n): N = X[i] - ce; N -= T[i] * (N @ T[i]); N /= np.linalg.norm(N) + 1e-9; B = np.cross(T[i], N); L.append(X[i] + B * lado * (1 + abre * u[i]) + S[:, :1] * B * larg * k[i] + S[:, 1:] * N * esp * k[i])
    m = len(S); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]
    co = np.repeat(np.clip(hx(c)[None] * ((.90 + .20 * u) * tom)[:, None], 0, 1), m, 0); return np.concatenate(L), F, co, np.c_[np.tile(np.linspace(0, 1, m), n), np.repeat(u, m)], np.repeat(u, m)
MECHA = False                                                               # ligado por pessoa: "mechas" na ficha (nomes terminados em X35)
MECHAS = [[(-.58, .47, .94, .93, .95, 1.1), (.02, .50, 1.10, 1.0, 1.05, 1.0), (.58, .45, .90, .88, .98, 1.25)], [(-.56, .50, 1.06, 1.0, 1.04, 1.0), (.05, .46, .92, .90, .95, 1.2), (.60, .44, .98, .96, 1.0, 1.1)], [(-.60, .43, .92, .87, .97, 1.25), (-.04, .50, 1.08, .97, 1.03, 1.0), (.56, .48, .96, 1.0, .96, 1.1)]]      # lado, largura, espessura, comprimento, tom, balanco
def cabeloQ(q, c, por):
    topo = Z0 + ch; hw, hd = cw / 2, cd_ / 2
    conta = [0]
    def m(P, l, e, tom=1.0, solto=.5, cor_=None, **k):
        conta[0] += 1
        for lado, larg, esp, comp, claro, sol in MECHAS[conta[0] % 3] if MECHA else ((0, 1, 1, 1, 1, 1),):      # MECHA: o mesmo tufo vira 3 mechas que nascem juntas e se separam na ponta; silhueta, corte e cor iguais
            kk = dict(k, lado=l * lado, abre=.22, comp=comp, ponta=.16, n=14) if MECHA else k
            v, F, cc, uv, u = blocoQ(P, l * larg, e * esp, cor_ or c, tom * claro, **kk); por((v, F), cc, "cabelo35", pesa_cab(u, min(1, solto * sol)), uv)
    def capa(frente_, lado, nuca, esp=.022, tom=.92, cor_=None):
        li = lambda w: (lado + (frente_ - lado) * R29.sv(R29.frente(w)) if np.sin(w) < .10 else lado + (nuca - lado) * R29.sv(min(1, (np.sin(w) - .10) / .55))); R29.volume(por, np.clip(hx(cor_ or c) * tom, 0, 1), cascaQ, li, lambda w, t: esp + .010 * t, TB, mat="cabelo35")
    def topo_(xs, ys, d, alt, l, e, solto=.4):                              # fileiras de blocos no alto da cabeca, todas penteadas para d
        for j, y in enumerate(ys):
            for i, x in enumerate(xs): a = ptQ(x, y, -.006); t = 1.0 + .07 * ((i + j) % 2) - .03; m([a, a + V(d[0] * .3, d[1] * .3, alt), a + V(d[0], d[1], alt * .62)], l, e, t, solto)
    if q in ("teo35", "pai35", "topete35"):
        jovem = q != "pai35"; capa(.292 if jovem else .318, .165, .070, .024)
        topo_((-.74, -.22, .30), (.62, .10), (.100, -.030), .085 if jovem else .060, .064, .036)                                            # topo: seis blocos grandes para o lado
        if jovem:
            for i, x0 in enumerate((-.78, -.36, .06, .48)):                 # franja: quatro blocos, todos caindo para a direita
                a = ptQ(x0, -.52, .004); z = i / 3; m([a, a + V(.030, -.085, .100 - .018 * z), a + V(.090, -.122, .040 - .026 * z), a + V(.104 - .040 * z, -.112, -.088 - .014 * z)], .057, .032, 1.07 if i % 2 else .99, .7)
        else:
            for i, x0 in enumerate((-.70, -.02, .66)): a = ptQ(x0, -.74, -.010); m([a, a + V(.004, -.040, .062), a + V(.016, .050, .078), a + V(.026, .150, .040)], .068, .030, 1.06 if i % 2 else .98, .5)         # adulto: penteado para tras, testa maior
            for s in (1, -1): v, F = caixa(.020, .120, Z0 + .165, Z0 + .262, .008, s * (hw + .026), -.010, 3); por((v, F), "8F8780", "cabelo35", TB)                                     # lateral grisalha num bloco so
    elif q == "curto35":
        capa(.296, .170, .085, .022); topo_((-.66, 0, .66), (.62, .0, -.62), (0, -.040), .058, .062, .030, .25)
    elif q == "careca35":
        for s in (1, -1): v, F = caixa(.034, .250, Z0 + .120, Z0 + .262, .014, s * (hw + .010), .045, 4); por((v, F), c, "cabelo35", TB)
        v, F = caixa(cw * .96, .040, Z0 + .095, Z0 + .262, .016, 0, hd + .010, 4); por((v, F), np.clip(hx(c) * .92, 0, 1), "cabelo35", TB)
        for y0 in (-.42, -.06, .30): a = ptQ(-.90, y0, -.01); b = ptQ(.62, y0 + .08, .006); m([a, a + V(.05, 0, .062), b + V(-.12, 0, .040), b], .022, .010, 1.0, .3, n=14)
    elif q == "black35":                                                    # crespo cheio: blocos arredondados formando um capacete
        capa(.300, .120, .040, .060)
        for i in range(64):
            a = i * 2.39996; z = (i + .5) / 64; R_ = np.sqrt(max(0, 1 - z * z)); x, y = np.cos(a) * R_, np.sin(a) * R_
            if y < -.45 and z < .55: continue
            f = quadro_(x, y, 3.2) * R_ ** .5 if R_ > .05 else 0; p = V(x * f * (hw + .050), y * f * (hd + .050) + .014, Z0 + .13 + z ** .8 * (ch - .13 + .075)); v, F = caixa(.092, .092, -.046, .046, .026, 0, 0, 3); v = giro(giro(v, "Z", a, (0, 0, 0)), "X", .3 * np.sin(i * 1.7), (0, 0, 0)) + p; por((v, F), np.clip(hx(c) * (1.0 + .16 * (i % 3)), 0, 1), "cabelo35", TB)
    elif q in ("coque35", "rabo35"):
        capa(.306, .150, .070, .018); [m([ptQ(x0, -.80, .0), ptQ(x0 * .95, -.2, .040), ptQ(x0 * .7, .5, .042), ptQ(x0 * .3, .90, .010)], .070, .020, 1.05 if i % 2 else .97, 0, n=12, ponta=.7) for i, x0 in enumerate((-.70, -.24, .24, .70))]
        if q == "coque35": v, F = caixa(.150, .150, topo + .010, topo + .140, .046, 0, .110, 5); por((v, F), np.clip(hx(c) * 1.06, 0, 1), "cabelo35", TB); v, F = caixa(.120, .120, topo - .012, topo + .022, .030, 0, .110, 4); por((v, F), "C8443A", "pano35", TB)
        else: m([V(0, hd - .01, topo - .05), V(0, hd + .15, topo + .02), V(0, hd + .17, topo - .16), V(0, hd + .10, topo - .34)], .066, .050, 1.05, 1.0, n=14, centro=V(0, .1, topo - .2)); v, F = caixa(.100, .050, topo - .085, topo - .015, .018, 0, hd + .020, 4); por((v, F), "C8443A", "pano35", TB)
        for s in (1, -1): v, F = caixa(.020, .040, Z0 + .110, Z0 + .270, .008, s * (hw + .020), -.120, 3); por((v, F), c, "cabelo35", TB)
    elif q in ("longo35", "mae35"):
        mae = q == "mae35"; z1 = Z0 - (.035 if mae else .130); capa(.300, .200, .10, .024)
        for i, x0 in enumerate((-.62, -.20, .30, .72)): s = -1 if x0 < .1 else 1; a = ptQ(.10 + (x0 - .10) * .55, -.62, .002); m([a, a + V(s * .03, -.080, .060), a + V(s * .10, -.085, .010), V(s * (hw - .010 - .03 * (abs(x0) < .5)), -hd - .016, Z0 + .235)], .058, .026, 1.05 if i % 2 else .98, .2)     # franja repartida
        for s in (1, -1): v, F = caixa(.050, .235, z1, Z0 + .290, .020, s * (hw + .020), .045, 5); por((v, F), np.clip(hx(c) * 1.03, 0, 1), "cabelo35", TB)
        v, F = caixa(cw + .070, .060, z1 - .015, Z0 + .300, .024, 0, hd + .012, 5); por((v, F), c, "cabelo35", TB)
        if mae: v, F = caixa(.052, .050, z1 + .02, Z0 + .270, .016, hw + .024, -.045, 4); por((v, F), "8C8078", "cabelo35", TB)
    elif q == "raspado35": capa(.312, .200, .060, .008, .90)
    elif q == "grisalho35":
        capa(.322, .160, .050, .016); topo_((-.6, .0, .6), (.45, -.35), (.060, .0), .034, .066, .020, .1)
    elif q == "tigela35":                                                   # crianca: franja reta
        capa(.255, .175, .080, .034); [m([ptQ(x0, -.35, .010), ptQ(x0, -.85, .050), V(x0 * hw * .96, -hd - .030, Z0 + .315), V(x0 * hw * .96, -hd - .022, Z0 + .248)], .050, .020, 1.05 if i % 2 else .98, .3) for i, x0 in enumerate((-.76, -.26, .26, .76))]
    elif q == "maria35":                                                    # menina: duas marias-chiquinhas
        cabeloQ("tigela35", c, por)
        for s in (1, -1): v, F = caixa(.110, .110, Z0 + .110, Z0 + .270, .040, s * (hw + .085), .030, 5); por((v, F), np.clip(hx(c) * 1.05, 0, 1), "cabelo35", TB); v, F = caixa(.040, .060, Z0 + .235, Z0 + .285, .014, s * (hw + .034), .030, 4); por((v, F), "E9B44C", "pano35", TB)
def maoQ(s, l, cx_, zm, hg, pele, solto, SKIN):                             # mao de bloco: palma, indicador, os outros tres num bloco, polegar. Continua apontando, fechando e pegando
    H_ = lambda v: (np.asarray(v) - V(cx_, 0, zm)) * hg + V(cx_, 0, zm); cx = lambda a, b, z0, z1, x, y, o, r=.012, t=1.0: solto((H_(caixa(a, b, z0, z1, r, cx_ + x, y, 4)[0]), caixa(a, b, z0, z1, r, 0, 0, 4)[1]), np.clip(hx(pele) * t, 0, 1), SKIN, rig(o + l))
    cx(.066, .112, zm - .098, zm + .018, 0, 0, "mao", .018); cx(.050, .036, zm - .158, zm - .086, 0, -.036, "indic", .014, 1.02); cx(.054, .068, zm - .132, zm - .086, 0, .019, "dedos", .014); cx(.050, .066, zm - .166, zm - .122, 0, .019, "ponta", .014); cx(.040, .038, zm - .094, zm - .020, -s * .014, -.068, "pole", .013, 1.02)
ELENCO_Q = {   # idade, altura e jeito bem diferentes. Pessoa nova = uma linha aqui
    "LIA35": P35("B97A52", ("maria35", "4A2E22"), "camiseta", "E8B23A", "7A4E9A", "E96A6A", camisa="E8B23A", friso="FFFFFF", baixo="bermuda", perna=.80, braco=.88, largo=.90, grosso=.90, queixo=.98, nariz=.7, iris="3A2414", mulher=1, estampa=[(.90, .97, "E96A6A")]),
    "PEDRO35": P35("8A5638", ("tigela35", "34231C"), "camiseta", "3FA7C9", "2F4668", "F2F0E8", camisa="3FA7C9", friso="F2C230", baixo="bermuda", perna=.90, braco=.92, largo=.94, grosso=.94, queixo=.98, nariz=.8, iris="2A1C14"),
    "RAFA35": P35("F0C39C", ("topete35", "C98A3A"), "camiseta", "3E9C74", "3A3F52", "F1ECE0", camisa="3E9C74", friso="3E9C74", perna=1.24, braco=1.08, largo=.94, grosso=.92, queixo=.94, iris="4E6A4A", estampa=[(.86, .92, "EDE6D8")]),
    "TONHO35": P35("A8714A", ("raspado35", "2A1E1A"), "camiseta", "E2E0D8", "46525E", "2E2A28", camisa="E2E0D8", friso="8A5A34", perna=1.22, braco=1.12, largo=1.34, grosso=1.42, barriga=.030, queixo=1.03, nariz=1.3, idade=.5, barba=.95, iris="3A2A1E"),
    "SEUPAULO35": P35("E3B48E", ("careca35", "9A9088"), "social", "A7C0D4", "4A4A54", "3A2C24", camisa="A7C0D4", bolso=1, baixo="social", sapato="social", perna=1.18, largo=1.22, grosso=1.10, barriga=.090, queixo=1.02, nariz=1.3, idade=.9, oculos="3A3438", iris="4A5A6A"),
    "NILDA35": P35("9C6644", ("coque35", "C9C4BC"), "camiseta", "7E5AA0", "55607A", "C46A5A", camisa="7E5AA0", avental="F0D9A8", friso="F0D9A8", sapato="chinelo", perna=.92, braco=.96, largo=1.14, grosso=1.10, barriga=.060, queixo=.98, nariz=1.0, idade=1.0, oculos="8A5A34", brinco=1, iris="3A2414", mulher=1),
    "JANA35": P35("5E3A28", ("rabo35", "1C1412"), "camiseta", "E0603C", "2B3A5A", "F1ECE0", camisa="E0603C", friso="F2C230", perna=1.26, braco=1.08, largo=.94, grosso=.92, queixo=.95, iris="2A1C14", brinco=1, mulher=1)}
