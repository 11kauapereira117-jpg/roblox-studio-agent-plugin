"""Elenco WORLDS 3D: cabeca redonda, corpo macio, cotovelo e joelho, rosto trocavel. ficha() -> pecas NOME__parte com a origem na junta."""
import random

import numpy as np

from forma import Malha, V, contato, cor, girar, objeto

CAB = .80                                                               # tamanho da cabeca sobre o corpo (avatar de jogo, nao boneco)
E = 2.55                                                                # cabeca: quase bola, de leve almofadada
C = V(0, 0, 1.40); R = V(.262, .245, .27)
J = dict(torso=(0, 0, .62), cabeca=(0, .01, 1.13), uarmE=(.268, 0, 1.045), uarmD=(-.268, 0, 1.045), farmE=(.268, 0, .815), farmD=(-.268, 0, .815), maoE=(.268, 0, .60), maoD=(-.268, 0, .60),
         coxaE=(.102, 0, .62), coxaD=(-.102, 0, .62), canelaE=(.102, 0, .345), canelaD=(-.102, 0, .345), peE=(.102, 0, .09), peD=(-.102, 0, .09))


def rosto_y(x, z, f=1.0):
    return -R[1] * f * max(0, 1 - abs(x / R[0]) ** E - abs(z / R[2]) ** E) ** (1 / E)


def capsula(m, a, b, r0, r1, c, mat="fosco", e=2.9, seg=14):
    z0, z1 = a[2], b[2]; h = z0 - z1
    an = [(z0 + r0 * .85 * k, r0 * w, r0 * w) for k, w in ((1, .02), (.92, .40), (.7, .72), (.35, .94))] + [(z0 - h * t, r0 + (r1 - r0) * t, r0 + (r1 - r0) * t) for t in (0, .33, .66, 1)]
    an += [(z1 - r1 * .85 * k, r1 * w, r1 * w) for k, w in ((.35, .94), (.7, .72), (.92, .40), (1, .02))]
    return m.aneis(an[::-1], c, mat, e, seg, em=(a[0], a[1], 0))


def cabelo(m, tipo, c, c2, sem=1):
    r = random.Random(sem)
    casca = lambda corte, f=1.07: m.bola(R * f, c, "cabelo", E, 24, 16, em=C + V(0, .006, .008), tirar=lambda p: corte(p))
    def mecha(az, el, comp, gr, cc=c, cur=.5, cai=0):
        a, b = np.radians(az), np.radians(el); d = V(np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)); p = C + d * R * .93
        s = V(0, 0, 1) if cai <= 0 else V(0, 0, -1); q = d + s * cur
        m.tubo([p, p + d * comp * .45 + s * comp * .12, p + q / np.linalg.norm(q) * comp], [gr, gr * .86, gr * .08], cc, "cabelo", 9, .75, 4)
    if tipo == "tel":
        casca(lambda p: p[2] < (.50 if p[1] < -.15 else -.05 if p[1] < .2 else -.62))
        for i in range(26):                                              # mechas deitadas, bagunca de quem acabou de acordar
            mecha(180 + (i * 47) % 260 - 130, 24 + (i * 29) % 56, .15 + .05 * r.random(), .070, c, 1.6 + .5 * r.random(), 1 if i % 4 else 0)
        for az, el, L in ((-72, 44, .18), (-54, 50, .19), (-37, 54, .19), (-20, 58, .18), (44, 54, .19), (60, 48, .19), (76, 42, .18)):
            mecha(az, el, L, .062, c, 1.5, 1)
        for az, el, L in ((4, 60, .20), (14, 60, .24), (25, 58, .21)): mecha(az, el, L, .070, c2, 1.45, 1)
        for az in (-60, -15, 30, 80, 140, 200): mecha(az, 74, .17, .06, c, .25, 0)
    elif tipo == "cachos":
        for i in range(70):
            z = 1 - i / 70 * 1.35; a = i * 2.4; q = np.sqrt(max(0, 1 - z * z)); d = V(q * np.cos(a), q * np.sin(a), z)
            if not (d[1] < -.3 and z < .5):
                m.bola(.066 + .012 * r.random(), c, "cabelo", 2, 8, 6, em=C + d * R * 1.04)
    elif tipo == "coque":
        casca(lambda p: p[2] < (.48 - abs(p[0]) * .3 if p[1] < -.1 else -.45)); m.bola((.12, .12, .11), c, "cabelo", em=C + V(0, .07, .35)); m.torno([(-.02, .07), (0, .085), (.02, .07)], c2, em=C + V(0, .07, .265))
        for x in (-1, 1): m.tubo([C + V(x * .2, -.16, .14), C + V(x * .262, -.12, .02), C + V(x * .255, -.09, -.12)], [.03, .034, .006], c, "cabelo", 8, .7)
    elif tipo == "longo":
        casca(lambda p: p[2] < (.46 if p[1] < -.12 else -.3))
        for i in range(13):
            a = np.radians(-112 + i * 224 / 12); d = V(np.sin(a), np.cos(a), 0); m.tubo([C + d * R * .98 + V(0, 0, .06), C + d * R * 1.10 + V(0, .01, -.13), C + d * R * 1.02 + V(0, .02, -.34 - .03 * r.random())], [.07, .078, .012], c, "cabelo", 9, .7)
        for az in (-50, -25, 12, 40): mecha(az, 46, .2, .062, c2 if az == 12 else c, .3, 1)
    elif tipo == "careca":
        for x in (-1, 1): m.bola((.07, .13, .09), c, "cabelo", em=C + V(x * .215, .08, -.02))
    elif tipo == "liso":
        casca(lambda p: p[2] < (.52 if p[1] < -.12 else .05 if p[1] < .15 else -.45), 1.03)
    elif tipo == "curto":
        casca(lambda p: p[2] < (.45 if p[1] < -.12 else .05 if p[1] < .15 else -.45))
        for az in (-50, -30, -10, 10, 30, 50): mecha(az, 46, .13, .062, c, .8)


def chapeu(m, tipo, c, c2):
    T = C + V(0, .01, .15)
    if tipo == "chef":
        m.torno([(-.02, .262), (0, .278), (.13, .27), (.14, .25)], c, em=T + V(0, 0, -.03), seg=26); m.bola((.30, .29, .15), c, e=2.2, em=T + V(0, 0, .22))
        for i in range(8):
            a = i * .785; m.bola((.13, .13, .12), c, em=T + V(.2 * np.cos(a), .2 * np.sin(a), .24))
    elif tipo == "gorro":
        m.torno([(-.03, .268), (0, .283), (.075, .282), (.085, .262)], c2, em=T + V(0, 0, .0), seg=30); m.aneis([(.07, .262, .255), (.095, .282, .272, .0, .005), (.125, .292, .282, .0, .01), (.155, .287, .277, .01, .02), (.18, .262, .252, .02, .025), (.198, .215, .205, .025, .03), (.21, .14, .13, .03, .035), (.215, .03, .03, .03, .04)], c, seg=44, em=T, onda=(.012, 9))
    elif tipo == "bone":
        m.bola((.285, .275, .21), c, em=T + V(0, .01, -.02), tirar=lambda p: p[2] < 0); m.bola((.17, .17, .022), c2, em=T + V(0, -.31, .0)); m.bola(.028, c2, em=T + V(0, .01, .19))
    elif tipo == "palha":
        m.torno([(-.01, .43), (.0, .44), (.02, .42), (.03, .26), (.15, .235), (.19, .19), (.2, .02)], c, em=T, seg=24); m.torno([(.03, .268), (.05, .272), (.085, .262), (.09, .24)], c2, em=T, seg=24)
    elif tipo == "lenco":
        m.bola(R * 1.10, c, e=E, em=C + V(0, .01, .01), tirar=lambda p: p[2] < (.35 if p[1] < 0 else -.4)); m.bola((.06, .04, .05), c, em=C + V(.05, .27, -.05)); m.bola((.06, .04, .05), c, em=C + V(-.05, .27, -.05))


def ficha(nome, pele, camisa, calca, tenis, cab="curto", cabc="3A2418", cab2="3A2418", chap=None, chapc=("FFFFFF", "D8402F"), jaqueta=None, detalhe="FFFFFF", avental=None, bigode=None, saia=None, manga=1, gordo=1.0, oculos=None, sola="FFFFFF", iris="5A3420", listra=None, nariz=1.0, sobr=1.0, palp=.42, barba=None, tcab=1.0):
    P = {k: Malha() for k in J}; g = gordo; corp = P["torso"]
    pr = [(.60, .15, .10), (.62, .178, .118), (.70, .186, .126), (.82, .196, .132), (.94, .210, .134), (1.04, .212, .124), (1.095, .170, .10), (1.125, .085, .075), (1.13, .02, .02)]
    pr = [(z, a * (1 + (g - 1) * (1 if z < .95 else .4)), b * (1 + (g - 1) * (1.5 if z < .95 else .5))) for z, a, b in pr]
    corp.aneis(pr, camisa, e=3.2, seg=24)
    if listra:
        for z in (.74, .84, .94): corp.aneis([(z - .024, *(np.interp(z, [q[0] for q in pr], [q[i] for q in pr]) + .001 for i in (1, 2))), (z, *(np.interp(z, [q[0] for q in pr], [q[i] for q in pr]) + .005 for i in (1, 2))), (z + .024, *(np.interp(z, [q[0] for q in pr], [q[i] for q in pr]) + .001 for i in (1, 2)))], listra, e=3.2, seg=24)
    corp.aneis([(.555, .13, .09), (.58, .175 * g, .115 * g), (.63, .188 * g, .127 * g), (.66, .184 * g, .124 * g)], calca, e=3.2, seg=20)
    corp.aneis([(1.09, .072, .072), (1.17, .066, .066)], pele, seg=12)
    if jaqueta:
        an = [(z, a + .022, b + .022) for z, a, b in pr[1:7]]; an[0] = (.645, an[0][1] + .01, an[0][2] + .01)
        corp.aneis(an, jaqueta, e=3.2, seg=26, vao=52); corp.aneis([(.635, .194, .135), (.65, .214, .153), (.69, .214, .153), (.70, .20, .14)], jaqueta, e=3.2, seg=26, vao=54)
        for x in (-1, 1):
            corp.tubo([(x * .084, -.148, .66), (x * .086, -.156, .80), (x * .086, -.156, .95), (x * .078, -.135, 1.06)], .008, "9A9A98", seg=8)       # borda do ziper
            corp.tubo([(x * .06, -.115, 1.05), (x * .115, -.085, 1.11), (x * .10, .04, 1.145), (0, .115, 1.15)], [.022, .036, .042, .042], jaqueta, seg=10)  # gola
            corp.caixa((.075, .012, .012), "14182A", b=.004, em=(x * .145, -.150, .76))
        corp.bola((.13, .055, .075), jaqueta, em=(0, .135, 1.07))                                                                                # capuz
    else:
        corp.tubo([(.075 * np.cos(a), .075 * np.sin(a) - .004, 1.115 - .012 * np.sin(-a)) for a in np.linspace(0, 6.283, 13)], .014, detalhe, seg=6, suave=1)
    if avental:
        corp.aneis([(.44, .200 * g, .15 * (1 + (g - 1) * 1.5)), (.62, .200 * g, .152 * (1 + (g - 1) * 1.5)), (.72, .206 * g, .154 * (1 + (g - 1) * 1.5)), (.82, .212 * g, .156 * (1 + (g - 1) * 1.5)), (.92, .218 * (1 + (g - 1) * .7), .154 * (1 + (g - 1) * 1.1))], avental, e=3.2, seg=26, vao=0, tampa=False)
        corp.bola((.075, .014, .055), detalhe, e=3.2, em=(0, -.148 * g, .73))
        yb = .160 * (1 + (g - 1) * 1.45); corp.caixa((.25 * g, .02, .15), avental, b=.008, em=(0, -yb + .004, .88))
        for x in (-1, 1): corp.tubo([(x * .11 * g, -yb, 1.02), (x * .115 * g, -yb * .84, 1.075), (x * .11 * g, 0, 1.115), (x * .09 * g, .08, 1.09)], .013, avental, seg=6)
    if saia:
        corp.aneis([(.36, .255, .235), (.375, .262, .242), (.45, .235, .205), (.56, .188, .15), (.66, .165, .125)], saia, e=2.1, seg=28, tampa=False, onda=(.045, 9))
    for l, s in (("E", 1), ("D", -1)):
        u, f, h = (J[k + l] for k in ("uarm", "farm", "mao")); cm = jaqueta or camisa
        capsula(P["uarm" + l], u, f, .080 + .012 * (g - 1), .070, cm if manga else pele)
        if not manga: P["uarm" + l].aneis([(.90, .084, .084), (.915, .092, .092), (1.05, .090, .090), (1.12, .05, .05)], cm, em=(u[0], 0, 0), seg=14)
        capsula(P["farm" + l], f, h, .070, .060, cm if manga else pele)
        if manga: P["farm" + l].torno([(.614, .055), (.618, .069), (.640, .070), (.646, .058)], cm, em=(f[0], 0, 0), seg=14)
        m = P["mao" + l]; m.bola((.047, .056, .062), pele, e=2.3, em=(h[0], 0, .555), seg=12, an=8)
        for i in range(4): capsula(m, (h[0] - s * .004, -.036 + .024 * i, .515 + .006 * (1.5 - abs(i - 1.5))), (0, 0, .475), .0155, .013, pele, seg=7)
        m.tubo([(h[0] - s * .01, -.045, .565), (h[0] - s * .022, -.074, .535), (h[0] - s * .026, -.080, .505)], [.02, .018, .012], pele, seg=7)
        q, k, p = (J[x + l] for x in ("coxa", "canela", "pe"))
        capsula(P["coxa" + l], q, k, .096 * (1 + (g - 1) * .3), .082, pele if saia else calca); capsula(P["canela" + l], k, (0, 0, .12), .080, .070, pele if saia else calca)
        if not saia: P["canela" + l].torno([(.10, .066), (.103, .083), (.135, .083), (.141, .072)], calca, em=(k[0], 0, 0), seg=14)
        t = P["pe" + l]; x = p[0]
        t.aneis([(.0, .060, .115, 0, -.045), (.006, .070, .128, 0, -.045), (.03, .071, .130, 0, -.045), (.036, .060, .118, 0, -.045)], sola, e=2.6, seg=18, em=(x, 0, 0))
        t.aneis([(.03, .064, .122, 0, -.045), (.055, .066, .122, 0, -.043), (.08, .061, .098, 0, -.025), (.11, .056, .066, 0, .0), (.135, .054, .058, 0, .004), (.14, .03, .03, 0, .004)], tenis, e=2.4, seg=18, em=(x, 0, 0))
        for i in range(3): t.tubo([(x - .03, -.075 - .028 * i, .088 - .008 * i), (x, -.078 - .028 * i, .10 - .010 * i), (x + .03, -.075 - .028 * i, .088 - .008 * i)], .0065, sola, seg=5, suave=2)
    h = P["cabeca"]
    h.bola(R, pele, "pele", E, 28, 18, em=C)
    for s in (-1, 1): h.bola((.026, .044, .056), pele, "pele", em=C + V(s * .262, .02, -.035)); h.bola((.02, .028, .036), np.array([.55, .22, .16]), "pele", em=C + V(s * .281, .008, -.035))
    n_ = nariz; h.bola((.026 * n_, .030 * n_, .024 * n_), pele, "pele", em=C + V(0, rosto_y(0, -.055) - .006 * n_, -.05))
    cabelo(h, cab, cabc, cab2); 
    if chap: chapeu(h, chap, *chapc)
    if barba:
        h.bola(R * V(1.05, 1.06, 1.05), barba, "cabelo", E, 60, 40, em=C + V(0, -.002, -.012), tirar=lambda p: p[2] > (-.30 if abs(p[0]) < .46 and p[1] < 0 else -.08) or p[1] > .45)
    if bigode:
        for s in (-1, 1): h.tubo([C + V(0, -.262, -.088), C + V(s * .06, -.268, -.098), C + V(s * .125, -.235, -.088), C + V(s * .165, -.20, -.045)], [.03, .04, .028, .006], bigode, "cabelo", 9, .8)
    if oculos:
        for s in (-1, 1): h.tubo([C + V(s * .098 + .082 * np.cos(a), -.272 + .02 * abs(np.cos(a)), .012 + .088 * np.sin(a)) for a in np.linspace(0, 6.283, 17)], .011, oculos, "liso", 6, 1, 1)
        h.tubo([C + V(-.02, -.275, .015), C + V(.02, -.275, .015)], .01, oculos, "liso", 6)
    # rosto movel: olhos (piscam e arregalam), iris (olha), sobrancelhas, bocas
    F = {}; oy = rosto_y(.098, .01)
    F["olhos"] = (Malha(), C + V(0, oy, .01)); F["iris"] = (Malha(), C + V(0, oy - .02, .01))
    for s in (-1, 1):
        F["olhos"][0].bola((.046, .020, .052), "DDD8D0", "olho", 2.3, 18, 12, em=C + V(s * .098, oy + .008, .01), R=girar("Z", s * 20))
        F["olhos"][0].bola((.054, .027, .060), cor(pele) * .80, "pele", 2.3, 18, 12, em=C + V(s * .098, oy + .008, .013), R=girar("Z", s * 20), tirar=lambda p: p[2] < palp)   # palpebra: olhar de gente grande
        i = F["iris"][0]; Q = C + V(s * .092, oy - .0185, .006); i.bola((.033, .009, .040), iris, "olho", em=Q + V(0, .007, -.002)); i.bola((.024, .007, .030), "0C0A0A", "olho", em=Q + V(0, .0025, -.002)); i.bola((.0075, .004, .0085), "FFFFFF", "luz", em=Q + V(.010, -.004, .008), an=6, seg=8)
        b = Malha(); y = rosto_y(.10, .125) - .008; b.tubo([C + V(s * .048, y - .004, .096), C + V(s * .10, y - .001, .106), C + V(s * .155, y + .032, .094)], [.013 * sobr, .015 * sobr, .006 * sobr], cabc if cab != "careca" else "8A8178", "cabelo", 8, .8); F["sobr" + ("E" if s > 0 else "D")] = (b, C + V(s * .10, y, .13))
    by = rosto_y(0, -.13); O = C + V(0, by, -.135)
    a = Malha(); a.bola((.050, .014, .034), "2A0E10", "liso", 2.5, 18, 10, em=O + V(0, .004, 0)); a.bola((.030, .009, .012), "8E4A4A", "liso", em=O + V(0, -.004, -.019)); a.caixa((.066, .010, .012), "DDD8D0", "olho", .004, em=O + V(0, -.006, .015)); F["bocaA"] = (a, O)
    f_ = Malha(); f_.tubo([C + V(x, rosto_y(x, -.12) - .004, -.130 + .10 * x + 2.0 * x * x) for x in (-.050, -.026, 0, .028, .054)], [.003, .006, .007, .006, .003], "3A1A18", "liso", 7); F["bocaS"] = (f_, O)
    if bigode: F["bocaS"][1][2] += 0
    ce = V(*J["cabeca"])                                                    # cabeca e rosto menores que o corpo
    for q in (P["cabeca"], *(m for m, _ in F.values())): q.v = [ce + (v - ce) * CAB * tcab for v in q.v]
    F = {k: (m, ce + (np.array(p) - ce) * CAB * tcab) for k, (m, p) in F.items()}
    for l in ("E", "D"): q = V(*J["mao" + l]); P["mao" + l].v = [q + (v - q) * 1.22 for v in P["mao" + l].v]
    objs = [objeto(f"{nome}__{k}", P[k], J[k]) for k in J] + [objeto(f"{nome}__{k}", m, tuple(p)) for k, (m, p) in F.items()]
    contato(objs[:14], .16, 12, .4 if nome == "GIGANTE" else .7)
    return objs


P = dict
AZUL = V(.008, .135, .56)                                                 # a mecha do Tel nao passa pela paleta do mundo
ELENCO = {
    "TEL": P(pele="D9A07A", camisa="A8322E", calca="33425C", tenis="B8B2A6", cab="tel", cabc="1E1512", cab2=AZUL, jaqueta="1C2544", detalhe="D8D4CC", iris="3A2418", sola="E6E2D8", sobr=1.15),
    "DONA": P(pele="A87452", camisa="8E8272", calca="4A3E48", tenis="3A2E30", cab="coque", cabc="7C7A7E", cab2="6A3A44", saia="54485E", avental="C8BEA8", detalhe="8A5A5E", oculos="5A4630", gordo=1.12, manga=0),
    "CHEF": P(pele="6E422A", camisa="CFC8BA", calca="2E3440", tenis="1E2026", cab="liso", cabc="14100E", chap="gorro", chapc=("D8D2C6", "B8B0A2"), avental="5E6A58", detalhe="7A3A30", gordo=1.08, barba="14100E"),
    "MENINA": P(pele="DDAE8C", camisa="4E7A74", calca="2E3646", tenis="B8B0A8", cab="longo", cabc="7E3E22", cab2="8E4A28", detalhe="C8C0B0", iris="2E5A3E", jaqueta="6E6048"),
    "CACHOS": P(pele="5E3A26", camisa="C09A44", calca="3A4A44", tenis="C8C2B6", cab="cachos", cabc="16100C", listra="4A4038", detalhe="4A4038", sola="8E4A34", manga=0),
    "FEIRA": P(pele="BE8660", camisa="5E7480", calca="5A4A38", tenis="3E2E22", cab="liso", cabc="2E1E14", chap="palha", chapc=("B89C68", "5A3A2E"), avental="4A5E48", detalhe="A8A090", bigode="2E1E14", gordo=1.08),
    "ENTREGA": P(pele="94623E", camisa="C8C4BA", calca="26282E", tenis="8E8478", cab="liso", cabc="100E0C", chap="bone", chapc=("7E3A30", "5A2822"), jaqueta="8A4034", detalhe="C0A060"),
    "AVO": P(pele="D2A484", camisa="5C6680", calca="4E463E", tenis="2E2420", cab="careca", cabc="C8C4BC", bigode="C8C4BC", oculos="2A2622", detalhe="9A9080", gordo=1.08, nariz=1.4),
    "GIGANTE": P(pele="B07C58", camisa="A9A294", calca="33363E", tenis="2A2420", cab="liso", cabc="2A1C16", chap="gorro", chapc=("CFC8BA", "A89E8E"), bigode="33221A", barba="2C1E18", avental="4A3A30", detalhe="8A6A48", gordo=1.22, nariz=2.1, sobr=1.9, palp=.12, iris="3E4A3A", tcab=.94),
}
