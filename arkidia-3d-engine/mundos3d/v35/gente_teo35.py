"""Teo oficial (identidade visual V2 do dono) no mesmo esqueleto, maos e rosto pintado do padrao 3.5. Lido por gente35.py. Nao usar sozinho."""
TURQ, BRANCO, ESC = "00918A", "FBFAF5", "00695E"; HM = "heroi35"
_corpo, _cab = corpo35, cabeloQ
T35.update({
    "TEOH35": P35("DDA27A", ("teoh35", "6E4329"), "blusa", TURQ, TURQ, "FBFAF5", camisa=TURQ, friso=TURQ, tecido=HM, baixo="social", perna=1.12, braco=1.02, largo=.94, grosso=.90, queixo=.90, pe=1.24, olho=1.0, iris="4A2E1A", meia="FBFAF5", afina=.84, heroi=1)})
T35["TEOH35"]["mecha"] = .70                                                 # oficial: mecha 30% menor, assentada na abertura do bone
T35["TEOG35"] = dict(T35["TEOH35"], cabelo=("teog35", "6E4329"), mecha=1.0)      # restauracao: a V2 com a mecha grande, igual a que o dono viu
T35["TEOHR35"] = dict(T35["TEOH35"], rompe=1)                                # tenis que se abre: so para transformacao
T35["TEOHS35"] = dict(T35["TEOH35"])                                         # sem oculos (restauracao)
T35["TEOHE35"] = dict(T35["TEOH35"], oc="B")                                 # oculos escuros: ostentacao, humor, "se achando"
for n_ in ("TEOH35", "TEOHR35"): T35[n_]["oc"] = "A"                         # oficial: armacao branca fina, haste turquesa
# turquesa vivo e so do Teo. O episodio ja finalizado e a foto de teste usam PEDRO35, MAEM35, CAMILA35 e RAFA35: ficam como estao; nos novos, a versao V
T35["PEDROV35"] = dict(T35["PEDRO35"], cor="C24A42", camisa="C24A42"); T35["MAEMV35"] = dict(T35["MAEM35"], avental="7C3A48"); T35["CAMILAV35"] = dict(T35["CAMILA35"], cor="CF6F86", camisa="CF6F86"); T35["RAFAV35"] = dict(T35["RAFA35"], cor="3F62B5", camisa="3F62B5", friso="3F62B5")
def bezier(P, n):
    P = np.array(P, float); u = np.linspace(0, 1, n)[:, None]; g = len(P) - 1; from math import comb; return sum(comb(g, i) * u ** i * (1 - u) ** (g - i) * P[i] for i in range(g + 1))
def cabeloQ(q, c, por):
    if q not in ("teoh35", "teog35"): return _cab(q, c, por)
    hw, hd = cw / 2, cd_ / 2; yf = -hd
    li = lambda w: (.170 + (.312 - .170) * R29.sv(R29.frente(w)) if np.sin(w) < .10 else .170 + (.075 - .170) * R29.sv(min(1, (np.sin(w) - .10) / .55)))
    R29.volume(por, np.clip(hx(c) * .92, 0, 1), cascaQ, li, lambda w, t: .018 + .004 * t, TB, mat="cabelo35")      # base lisa e curta
    # A MECHA: uma so, grande; sai pela abertura do bone, sobe em onda e varre a testa ate cair sobre a sobrancelha, com a ponta virada para fora
    if q == "teog35": X = bezier([V(.030, yf + .050, Z0 + .345), V(.060, yf - .060, Z0 + .500), V(-.030, yf - .150, Z0 + .470), V(-.110, yf - .100, Z0 + .318), V(-.160, yf - .060, Z0 + .235), V(-.250, yf - .070, Z0 + .300)], 34); mk = 1.0
    else: X = bezier([V(.020, yf + .060, Z0 + .335), V(.050, yf - .045, Z0 + .425), V(-.012, yf - .105, Z0 + .420), V(-.070, yf - .072, Z0 + .300), V(-.100, yf - .038, Z0 + .235), V(-.158, yf - .042, Z0 + .268)], 34); mk = .72      # nasce dentro da abertura e deita na testa
    for off, lar, esp, tom in ((0, 1.0, 1.0, 1.45), (.55, .40, 1.22, 1.75), (-.50, .34, 1.16, 1.25)):      # corpo da mecha + duas nervuras que acompanham a curva
        T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.linspace(0, 1, len(X)); L = []; w = .052 * mk * np.interp(u, [0, .18, .55, .85, 1], [.70, .95, 1.0, .55, .04]); e = .024 * mk * np.interp(u, [0, .2, .6, .9, 1], [1, 1.1, 1, .6, .08]); an = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        for i in range(len(X)): N = V(0, -1, .25); N = N - T[i] * (N @ T[i]); N /= np.linalg.norm(N); B = np.cross(T[i], N); L.append(X[i] + B * off * w[i] * .9 + np.array([np.sign(np.cos(a)) * abs(np.cos(a)) ** .7 * B * w[i] * lar + np.sign(np.sin(a)) * abs(np.sin(a)) ** .8 * N * e[i] * esp for a in an]))
        k = 14; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(X) - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((len(X) - 1) * k + j for j in range(k))]
        uu = np.repeat(u, k); por((np.concatenate(L), F), hx(c)[None] * ((.88 + .30 * uu) * tom)[:, None], "cabelo35", pesa_cab(uu, .55))
    for s in (1, -1):                                                       # costeleta em bloco, uma por lado
        v, F, cc, uv, u = blocoQ([V(s * (hw + .006), -.090, Z0 + .270), V(s * (hw + .020), -.088, Z0 + .22), V(s * (hw + .008), -.082, Z0 + .150)], .040, .012, c, .98, ponta=.25); por((v, F), cc, "cabelo35", TB)
    bone(por)
def bone(por0):
    hw, hd = cw / 2, cd_ / 2; piv = V(0, 0, Z0 + .30); R_ = lambda v: giro(giro(np.asarray(v, float), "Z", .20, piv), "Y", -.135, piv) + V(-.012, .006, .010)      # inclinado e um pouco girado
    por = lambda vf, c, mat, W=TB: por0((R_(vf[0]), vf[1]), np.clip(hx(c) if isinstance(c, str) else c, 0, 1), mat, TB)
    n, k = 96, 34; B = lambda w: .296 + .012 * max(0, -np.sin(w)) - .078 * R29.sv(np.clip((np.sin(w) + .35) / 1.2, 0, 1)); OF = .040
    def pt(w, t, o=OF): x, y, z = cascaQ(w, B(w), t); e = o * np.sqrt(max(0, 1 - t ** 3)); return x + np.cos(w) * e, y + np.sin(w) * e, z + .075 * np.sin(t * np.pi / 2) ** 1.6
    A = np.arange(n) * 2 * np.pi / n; T_ = np.linspace(0, 1, k) ** 1.0; P = np.array([pt(w, t) for t in T_ for w in A]); F, FB = [], []
    for i in range(k - 1):
        for j in range(n):
            q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); c = P[list(q)].mean(0)
            if c[1] < 0 and (c[0] / .082) ** 2 + ((c[2] - (Z0 + .318)) / .078) ** 2 < 1: continue
            (FB if 1 <= i < 7 else F).append(q)
    F.append(tuple((k - 1) * n + j for j in range(n))); por((P, F), TURQ, HM); por((P, FB), BRANCO, "pano35"); por((P * [.98, .98, 1] + [0, 0, -.005], [q[::-1] for q in F + FB]), ESC, HM)
    por(tubo([pt(w, .0, OF + .001) for w in np.linspace(0, 2 * np.pi, 97)], .011, 8)[:2], TURQ, HM); zt_ = T_[7]
    por(tubo([pt(w, zt_, OF + .002) for w in np.linspace(-np.pi / 2 + .42, 1.5 * np.pi - .42, 90)], .0050, 6)[:2], ESC, "pano35")
    for a in np.arange(6) * np.pi / 3 + np.pi / 6: por(tubo([pt(a, t, OF + .001) for t in np.linspace(.46 if np.sin(a) < -.8 else .24, .97, 22)], .0040, 6)[:2], hx(TURQ) * .72, "pano35")
    E = []
    for a in np.linspace(-.10, np.pi + .10, 25): x, z = .082 * np.cos(a), Z0 + .318 + .078 * np.sin(a); y = P[np.argmin((P[:, 0] - x) ** 2 + (P[:, 2] - z) ** 2 + 9 * (P[:, 1] > 0)), 1]; E.append((x, y - .002, z))
    por(tubo(E, .0085, 8)[:2], ESC, "pano35"); por(tubo([(x, -(hd + OF + .004), Z0 + .314) for x in np.linspace(-.088, .088, 9)], .014, 8, .45, (0, -1, 0))[:2], TURQ, HM)
    por(bola_((0, .002, pt(0, 1)[2] + .004), .021, 14, 9, (1, 1, .6)), BRANCO, "pano35")
    m_ = 29; nv = 12; U = np.linspace(-1, 1, m_); G = []; zb = Z0 + B(np.pi / 2)      # aba longa, curva e erguida na ponta
    for up in (1, 0):
        for v_ in np.linspace(0, 1, nv):
            for u in U: a = np.pi / 2 - u * .80; r0 = np.array(pt(a, 0, OF - .006)); L_ = .205 * (1 - .34 * abs(u) ** 2.8); G.append((r0[0] * (1 - .04 * v_), r0[1] + L_ * v_, zb + .012 - .030 * v_ + .050 * v_ ** 2.4 - .052 * u * u * (.4 + .6 * v_) + .009 * (up * 2 - 1)))
    N = nv * m_; f = [(i * m_ + j, i * m_ + j + 1, (i + 1) * m_ + j + 1, (i + 1) * m_ + j) for i in range(nv - 1) for j in range(m_ - 1)]; bo = list(range(m_)) + [i * m_ + m_ - 1 for i in range(1, nv)] + [(nv - 1) * m_ + j for j in range(m_ - 2, -1, -1)] + [i * m_ for i in range(nv - 2, 0, -1)]
    Q = [q[::-1] for q in f] + [tuple(N + x for x in q) for q in f] + [(bo[i], bo[(i + 1) % len(bo)], N + bo[(i + 1) % len(bo)], N + bo[i]) for i in range(len(bo))]; G = np.array(G); por((G, Q), TURQ, HM)
    por(tubo([tuple(G[b] - [0, 0, .009]) for b in [i * m_ + m_ - 1 for i in range(nv)] + [(nv - 1) * m_ + j for j in range(m_ - 2, -1, -1)] + [i * m_ for i in range(nv - 2, -1, -1)]], .0125, 8)[:2], BRANCO, "pano35")
def corpo35(nome):
    S = _corpo(nome); f = T35[nome]
    if not f.get("heroi"): return S
    zt = M["topo"]; lg = f["largo"]; tw, td = .262 * lg, .136 * (1 + (lg - 1) * .6); kp, kb = f["perna"], f["braco"]; bw = .092 * f["grosso"] * 1.10
    def por(vf, c, mat, W): v = np.asarray(vf[0], float); S.append([v, vf[1], np.broadcast_to(np.clip(hx(c) if isinstance(c, str) else c, 0, 1), (len(v), 3)).copy(), mat, W(v) if callable(W) else W])
    def pt_(p): w = barra(p); return w if w.shape[1] == len(K.OSSOS) else np.pad(w, ((0, 0), (0, len(K.OSSOS) - w.shape[1])))
    # contorno do tronco em altura livre: serve para a faixa diagonal que da a volta no corpo
    PF = [(.560, tw * .98, td * 1.10 + .012), (.600, tw * .98, td * 1.10 + .012), (.680, tw * .97, td * 1.05 + .030), (.840, tw * .97, td * 1.05), (1.020, tw * 1.0, td * 1.05), (1.110, tw * 1.0, td * 1.02), (1.165, tw * .97, td * .98), (1.200, tw * .90, td * .92)]
    def an(z, o): a, b = (np.interp(z, [q[0] for q in PF], [q[i] for q in PF]) + o for i in (1, 2)); return np.array(anel(a, b, .042, z, 8))
    def faixa(z0, inc, meia, o, c, mat="pano35", nz=9):
        J_ = len(an(1, o)); G = []
        for d in np.linspace(-meia, meia, nz):
            for j in range(J_):
                z = z0 + d
                for _ in range(7): z = np.clip(z0 + d + inc * an(z, o)[j][0], .585, 1.192)
                G.append(an(z, o)[j])
        por((np.array(G), [(i * J_ + j, i * J_ + (j + 1) % J_, (i + 1) * J_ + (j + 1) % J_, (i + 1) * J_ + j) for i in range(nz - 1) for j in range(J_)]), c, mat, pt_)
    faixa(.905, .86, .066, .0125, BRANCO); faixa(.798, .86, .014, .0125, ESC)      # faixa branca diagonal + filete: desce do ombro direito dele ao quadril esquerdo
    v, F = loft([(.548, tw * .985, td * 1.05 + .046, .05), (.552, tw * 1.02, td * 1.05 + .052, .05), (.592, tw * 1.02, td * 1.05 + .052, .05), (.598, tw * .985, td * 1.05 + .046, .05)], (False, False)); por((v, F), TURQ, HM, pt_)
    a = np.linspace(-np.pi / 2 + .30, 1.5 * np.pi - .30, 45); L = []                # gola esportiva alta, aberta na frente
    for o, z in ((.000, -.060), (.012, -.030), (.020, .006), (.012, .012), (.004, .006), (-.004, -.030), (-.012, -.060)): L += [((.118 + o) * np.sign(np.cos(q)) * abs(np.cos(q)) ** .8, .012 + (.112 + o) * np.sign(np.sin(q)) * abs(np.sin(q)) ** .8, zt + z + .012 * np.sin(q)) for q in a]
    por((np.array(L), [(i * 45 + j, i * 45 + j + 1, (i + 1) * 45 + j + 1, (i + 1) * 45 + j) for i in range(6) for j in range(44)]), TURQ, HM, pt_); por(tubo([L[2 * 45 + j] for j in range(45)], .0085, 7)[:2], BRANCO, "pano35", pt_)
    # tenis: plataforma turquesa, lingua alta e faixa diagonal; listra lateral da calca; punhos brancos
    C_, D_ = .275 * kp, .255 * kp; zp = .62 - C_ - D_; zs = zp - .09; zm = zt - .122 - .23 * kb - .215 * kb
    for l, s in (("E", 1), ("D", -1)):
        x = s * J["coxa" + l][0] * s; ox = J["uarm" + l][0]; por2 = lambda vf, c, mat, W, perna=True: por((K.abre(np.asarray(vf[0], float), l, perna), vf[1]), c, mat, W)
        Wt = mix("pe" + l, "topo" + l, lambda p: sm(-.068, -.082, p[:, 1])) if f.get("rompe") else rig("pe" + l)
        cb, eb = .292 * f["pe"], .060 * f["pe"]; t = np.linspace(0, 2 * np.pi, 44, endpoint=False)
        def sola(z0, z1, e, k): return [np.c_[x + np.sign(np.sin(t)) * abs(np.sin(t)) ** .42 * eb * e * np.interp((-np.cos(t) * .5 - .145), [-.645, -.45, -.15, .10, .355], [.98, 1.10, .97, .95, .98]), (-np.cos(t) * .5 - .145) * cb * k, np.full(44, z)] for z in (z0, z1)]
        for z0, z1, e, k, c in ((.000, .014, 1.13, 1.055, "FBFAF5"), (.014, .040, 1.16, 1.075, TURQ), (.040, .050, 1.12, 1.05, "FBFAF5")): v = np.concatenate(sola(zs + z0, zs + z1, e, k)); por2((v, [(j, (j + 1) % 44, 44 + (j + 1) % 44, 44 + j) for j in range(44)] + [tuple(range(44))[::-1], tuple(44 + j for j in range(44))]), c, "borracha35", mix("pe" + l, "sola" + l, lambda p: sm(-.045, -.060, p[:, 1])) if f.get("rompe") else mix("pe" + l, "bico" + l, lambda p: sm(-.075, -.125, p[:, 1])))
        v, F = caixa(.082, .024, zs + .085, zs + .215, .011, 0, 0, 4); v = giro(v, "X", .30, (0, 0, zs + .10)) + V(x, -.062, 0); por2((v, F), TURQ, "couro35", Wt); v, F = caixa(.056, .034, zs + .070, zs + .185, .011, x, .098, 4); por2((v, F), TURQ, "couro35", Wt)
        for k in (1, -1): por2(tubo([(x + k * eb * 1.08, -.125, zs + .052), (x + k * eb * 1.02, -.035, zs + .100), (x + k * eb * .80, .050, zs + .150)], .017, 6, .35, (k, 0, 0))[:2], TURQ, "couro35", Wt)
        v, F = loft([(zp + .008, .058, .064, .03, x, 0), (zp + .012, .076, .084, .04, x, 0), (zp + .046, .076, .084, .04, x, 0), (zp + .050, .060, .066, .03, x, 0)]); por2((v, F), BRANCO, "canelado35", rig("barra" + l))
        v, F = loft([(zm + .010, bw * .60, bw * .64, .02, ox, 0), (zm + .014, bw * .76, bw * .80, .03, ox, 0), (zm + .050, bw * .76, bw * .80, .03, ox, 0), (zm + .054, bw * .62, bw * .66, .02, ox, 0)]); por2((v, F), BRANCO, "canelado35", rig("manga" + l), False)
    return S
_semoc = corpo35
def corpo35(nome):
    S = _semoc(nome); oc = T35[nome].get("oc")
    if not oc: return S
    def por(vf, c, mat): v = np.asarray(vf[0], float); S.append([v, vf[1], np.broadcast_to(np.clip(hx(c), 0, 1), (len(v), 3)).copy(), mat, TB(v)])
    gr = .0066 if oc == "A" else .0095; hw = cw / 2; ya = FC - .030; zc = Z0 + (.163 if oc == "A" else .166); kk = 1.10 if oc == "A" else 1.04; MT = "pano35" if oc == "A" else "m16_plastico"
    def aro(s, k=1.0):                                                      # reto em cima, canto de fora erguido, base mais estreita
        P = [(-.050, .036), (.000, .042), (.062, .052), (.068, .030), (.056, -.030), (.036, -.044), (-.024, -.044), (-.044, -.030)]; Q = []
        for i in range(8):
            a, b, c = (np.array(P[(i + d) % 8]) for d in (-1, 0, 1)); p0, p1 = b + (a - b) * .32, b + (c - b) * .32
            Q += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1 for t in np.linspace(0, 1, 6)]
        return [V(s * (.078 + q[0] * k), ya + .010 * max(0, q[0] / .06) ** 2, zc + q[1] * k) for q in Q]
    COR = "F7F5EE" if oc == "A" else "15181C"
    for s in (1, -1):
        L = aro(s, kk); por(tubo(L + L[:1], gr, 8)[:2], COR, MT)
        if oc == "B":
            G = aro(s, kk * .97); n = len(G); c0 = np.mean(G, 0) + V(0, -.004, 0); por((np.array(G + [c0, c0 + V(0, .006, 0)]), [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]), "10312F", "m16_plastico")
            for dx, w in ((-.012, .010), (.012, .004)): x = s * .078 + dx; q = [(x - w - .012, -.026), (x + w - .012, -.026), (x + w + .012, .028), (x - w + .012, .028)]; por((np.array([(a, ya - .0065, zc + b) for a, b in q]), [(0, 1, 2, 3), (3, 2, 1, 0)]), "5FD6C4", "pano35")
        por(tubo([(s * .146, ya + .012, zc + .042), (s * (hw - .012), ya + .010, zc + .040), (s * (hw + .016), ya + .050, zc + .036), (s * (hw + .020), -.060, zc + .030), (s * (hw + .018), -.005, zc + .022)], gr * .9, 7)[:2], "00918A", "pano35")
    por(tubo([(x, ya - .002, zc + .022 + .006 * (1 - (x / .03) ** 2)) for x in np.linspace(-.030, .030, 7)], gr * .9, 7)[:2], COR, MT)
    return S
