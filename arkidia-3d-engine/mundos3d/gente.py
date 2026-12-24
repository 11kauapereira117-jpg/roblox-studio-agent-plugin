"""Elenco WORLDS 3D: cabeca redonda, corpo macio, cotovelo e joelho, rosto trocavel. ficha() -> pecas NOME__parte com a origem na junta."""
import random

import numpy as np

from forma import Malha, V, contato, girar, objeto

E = 2.35                                                                # cabeca: quase bola, de leve almofadada
C = V(0, 0, 1.40); R = V(.262, .245, .27)
J = dict(torso=(0, 0, .62), cabeca=(0, .01, 1.13), uarmE=(.205, 0, 1.055), uarmD=(-.205, 0, 1.055), farmE=(.205, 0, .815), farmD=(-.205, 0, .815), maoE=(.205, 0, .60), maoD=(-.205, 0, .60),
         coxaE=(.095, 0, .62), coxaD=(-.095, 0, .62), canelaE=(.095, 0, .345), canelaD=(-.095, 0, .345), peE=(.095, 0, .09), peD=(-.095, 0, .09))


def rosto_y(x, z, f=1.0):
    return -R[1] * f * max(0, 1 - abs(x / R[0]) ** E - abs(z / R[2]) ** E) ** (1 / E)


def capsula(m, a, b, r0, r1, c, mat="fosco", e=2.2, seg=14):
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
        casca(lambda p: p[2] < (.42 if p[1] < -.15 else .02 if p[1] < .2 else -.55))
        for i in range(30):
            mecha(180 + (i * 47) % 300 - 150, 30 + (i * 23) % 52, .15 + .05 * r.random(), .066, c, .55)
        for az, el, L in ((-52, 36, .15), (-34, 42, .18), (-15, 44, .19), (28, 42, .18), (48, 36, .15)):
            mecha(az, el, L, .068, c, .75)
        mecha(6, 45, .27, .078, c2, .9); mecha(14, 58, .24, .06, c2, .7)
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
    elif tipo == "bone":
        m.bola((.285, .275, .21), c, em=T + V(0, .01, -.02), tirar=lambda p: p[2] < 0); m.bola((.17, .17, .022), c2, em=T + V(0, -.31, .0)); m.bola(.028, c2, em=T + V(0, .01, .19))
    elif tipo == "palha":
        m.torno([(-.01, .43), (.0, .44), (.02, .42), (.03, .26), (.15, .235), (.19, .19), (.2, .02)], c, em=T, seg=24); m.torno([(.03, .268), (.05, .272), (.085, .262), (.09, .24)], c2, em=T, seg=24)
    elif tipo == "lenco":
        m.bola(R * 1.10, c, e=E, em=C + V(0, .01, .01), tirar=lambda p: p[2] < (.35 if p[1] < 0 else -.4)); m.bola((.06, .04, .05), c, em=C + V(.05, .27, -.05)); m.bola((.06, .04, .05), c, em=C + V(-.05, .27, -.05))


def ficha(nome, pele, camisa, calca, tenis, cab="curto", cabc="3A2418", cab2="3A2418", chap=None, chapc=("FFFFFF", "D8402F"), jaqueta=None, detalhe="FFFFFF", avental=None, bigode=None, saia=None, manga=1, gordo=1.0, oculos=None, sola="FFFFFF", iris="5A3420", listra=None, det=1):
    P = {k: Malha() for k in J}; g = gordo; corp = P["torso"]
    pr = [(.60, .125, .10), (.62, .155, .118), (.70, .172, .128), (.82, .176, .128), (.94, .182, .126), (1.03, .178, .118), (1.09, .135, .10), (1.125, .075, .075), (1.13, .02, .02)]
    pr = [(z, a * (1 + (g - 1) * (1 if z < .95 else .4)), b * (1 + (g - 1) * (1.5 if z < .95 else .5))) for z, a, b in pr]
    corp.aneis(pr, camisa, e=2.5, seg=24)
    if listra:
        for z in (.74, .84, .94): corp.aneis([(z - .024, *(np.interp(z, [q[0] for q in pr], [q[i] for q in pr]) + .001 for i in (1, 2))), (z, *(np.interp(z, [q[0] for q in pr], [q[i] for q in pr]) + .005 for i in (1, 2))), (z + .024, *(np.interp(z, [q[0] for q in pr], [q[i] for q in pr]) + .001 for i in (1, 2)))], listra, e=2.5, seg=24)
    corp.aneis([(.555, .10, .09), (.58, .15 * g, .115 * g), (.63, .166 * g, .125 * g), (.66, .160 * g, .12 * g)], calca, e=2.5, seg=20)
    corp.aneis([(1.09, .072, .072), (1.17, .066, .066)], pele, seg=12)
    if jaqueta:
        an = [(z, a + .022, b + .022) for z, a, b in pr[1:7]]; an[0] = (.645, an[0][1] + .01, an[0][2] + .01)
        corp.aneis(an, jaqueta, e=2.5, seg=26, vao=62); corp.aneis([(.635, .172, .137), (.65, .19, .152), (.69, .19, .152), (.70, .176, .14)], detalhe if detalhe != "FFFFFF" else jaqueta, e=2.5, seg=26, vao=66)
        for x in (-1, 1):
            corp.tubo([(x * .098, -.135, .66), (x * .100, -.146, .80), (x * .100, -.143, .95), (x * .078, -.118, 1.06)], .013, detalhe, seg=8)       # borda do ziper
            corp.tubo([(x * .06, -.115, 1.05), (x * .115, -.085, 1.11), (x * .10, .04, 1.145), (0, .115, 1.15)], [.022, .036, .042, .042], jaqueta, seg=10)  # gola
            corp.bola((.04, .012, .035), detalhe, e=3, em=(x * .148, -.118, .75))
        corp.bola((.13, .055, .075), jaqueta, em=(0, .135, 1.07))                                                                                # capuz
    else:
        corp.tubo([(.075 * np.cos(a), .075 * np.sin(a) - .004, 1.115 - .012 * np.sin(-a)) for a in np.linspace(0, 6.283, 13)], .014, detalhe, seg=6, suave=1)
    if avental:
        corp.aneis([(.50, .196 * g, .15 * (1 + (g - 1) * 1.5)), (.62, .192 * g, .152 * (1 + (g - 1) * 1.5)), (.72, .196 * g, .152 * (1 + (g - 1) * 1.5)), (.82, .194 * g, .150 * (1 + (g - 1) * 1.5)), (.92, .188 * (1 + (g - 1) * .7), .146 * (1 + (g - 1) * 1.1)), (1.0, .168, .138)], avental, e=2.5, seg=26, vao=0, tampa=False)
        corp.bola((.075, .014, .055), detalhe, e=3.2, em=(0, -.148 * g, .73))
        for x in (-1, 1): corp.tubo([(x * .11, -.115, .98), (x * .125, -.06, 1.09), (x * .09, .06, 1.12)], .014, avental, seg=6)
    if saia:
        corp.aneis([(.36, .255, .235), (.375, .262, .242), (.45, .235, .205), (.56, .188, .15), (.66, .165, .125)], saia, e=2.1, seg=28, tampa=False, onda=(.045, 9))
    for l, s in (("E", 1), ("D", -1)):
        u, f, h = (J[k + l] for k in ("uarm", "farm", "mao")); cm = jaqueta or camisa
        capsula(P["uarm" + l], u, f, .074 + .01 * (g - 1), .062, cm if manga else pele)
        if not manga: P["uarm" + l].aneis([(.93, .078, .078), (.945, .084, .084), (1.05, .082, .082), (1.12, .05, .05)], cm, em=(u[0], 0, 0), seg=14)
        capsula(P["farm" + l], f, h, .061, .052, cm if manga else pele)
        if manga: P["farm" + l].torno([(.618, .05), (.622, .064), (.655, .066), (.662, .052)], detalhe, em=(f[0], 0, 0), seg=14)
        m = P["mao" + l]; m.bola((.047, .056, .062), pele, e=2.3, em=(h[0], 0, .555), seg=12, an=8)
        for i in range(4): capsula(m, (h[0] - s * .004, -.036 + .024 * i, .515 + .006 * (1.5 - abs(i - 1.5))), (0, 0, .475), .0155, .013, pele, seg=7)
        m.tubo([(h[0] - s * .01, -.045, .565), (h[0] - s * .022, -.074, .535), (h[0] - s * .026, -.080, .505)], [.02, .018, .012], pele, seg=7)
        q, k, p = (J[x + l] for x in ("coxa", "canela", "pe"))
        capsula(P["coxa" + l], q, k, .088 * (1 + (g - 1) * .5), .072, pele if saia else calca); capsula(P["canela" + l], k, (0, 0, .12), .070, .060, pele if saia else calca)
        if not saia: P["canela" + l].torno([(.105, .058), (.108, .072), (.14, .073), (.146, .062)], calca, em=(k[0], 0, 0), seg=14)
        t = P["pe" + l]; x = p[0]
        t.aneis([(.0, .060, .115, 0, -.045), (.006, .070, .128, 0, -.045), (.03, .071, .130, 0, -.045), (.036, .060, .118, 0, -.045)], sola, e=2.6, seg=18, em=(x, 0, 0))
        t.aneis([(.03, .064, .122, 0, -.045), (.055, .066, .122, 0, -.043), (.08, .061, .098, 0, -.025), (.11, .056, .066, 0, .0), (.135, .054, .058, 0, .004), (.14, .03, .03, 0, .004)], tenis, e=2.4, seg=18, em=(x, 0, 0))
        for i in range(3): t.tubo([(x - .03, -.075 - .028 * i, .088 - .008 * i), (x, -.078 - .028 * i, .10 - .010 * i), (x + .03, -.075 - .028 * i, .088 - .008 * i)], .0065, sola, seg=5, suave=2)
    h = P["cabeca"]
    h.bola(R, pele, "pele", E, 28, 18, em=C)
    for s in (-1, 1): h.bola((.034, .05, .062), pele, "pele", em=C + V(s * .262, .02, -.035)); h.bola((.02, .028, .036), np.array([.55, .22, .16]), "pele", em=C + V(s * .281, .008, -.035))
    h.bola((.036, .036, .031), pele, "pele", em=C + V(0, rosto_y(0, -.055) - .014, -.055))
    for s in (-1, 1): h.bola((.045, .012, .028), (np.array([.85, .28, .2]) * .5 + .5 * V(.8, .45, .33)) if len(pele) and int(pele[:2], 16) > 200 else "A85A3A", "pele", em=C + V(s * .155, rosto_y(.155, -.085) - .001, -.085))
    cabelo(h, cab, cabc, cab2); 
    if chap: chapeu(h, chap, *chapc)
    if bigode:
        for s in (-1, 1): h.tubo([C + V(0, -.262, -.088), C + V(s * .06, -.268, -.098), C + V(s * .125, -.235, -.088), C + V(s * .165, -.20, -.045)], [.03, .04, .028, .006], bigode, "cabelo", 9, .8)
    if oculos:
        for s in (-1, 1): h.tubo([C + V(s * .098 + .082 * np.cos(a), -.272 + .02 * abs(np.cos(a)), .012 + .088 * np.sin(a)) for a in np.linspace(0, 6.283, 17)], .011, oculos, "liso", 6, 1, 1)
        h.tubo([C + V(-.02, -.275, .015), C + V(.02, -.275, .015)], .01, oculos, "liso", 6)
    # rosto movel: olhos (piscam e arregalam), iris (olha), sobrancelhas, bocas
    F = {}; oy = rosto_y(.098, .01)
    F["olhos"] = (Malha(), C + V(0, oy, .01)); F["iris"] = (Malha(), C + V(0, oy - .02, .01))
    for s in (-1, 1):
        F["olhos"][0].bola((.066, .030, .080), "FFFFFF", "olho", 2.1, 18, 12, em=C + V(s * .098, oy + .006, .01), R=girar("Z", s * 20))
        i = F["iris"][0]; Q = C + V(s * .092, oy - .0185, .006); i.bola((.040, .010, .048), iris, "olho", em=Q); i.bola((.026, .008, .032), "14100E", "olho", em=Q + V(0, -.0055, 0)); i.bola((.012, .005, .014), "FFFFFF", "luz", em=Q + V(.014, -.0125, .018), an=6, seg=8); i.bola((.006, .004, .007), "FFFFFF", "luz", em=Q + V(-.013, -.0125, -.016), an=6, seg=8)
        b = Malha(); y = rosto_y(.10, .125) - .008; b.tubo([C + V(s * .045, y - .006, .118), C + V(s * .10, y - .003, .138), C + V(s * .158, y + .03, .120)], [.013, .018, .007], cabc if cab != "careca" else "8A8178", "cabelo", 8, .8); F["sobr" + ("E" if s > 0 else "D")] = (b, C + V(s * .10, y, .13))
    by = rosto_y(0, -.13); O = C + V(0, by, -.135)
    a = Malha(); a.bola((.070, .020, .052), "5A1218", "liso", 2.3, 18, 10, em=O + V(0, .004, 0)); a.bola((.046, .012, .024), "E0606A", "liso", em=O + V(0, -.010, -.024)); a.caixa((.082, .012, .018), "FFFFFF", "olho", .006, em=O + V(0, -.012, .020)); F["bocaA"] = (a, O)
    f_ = Malha(); f_.tubo([C + V(x, rosto_y(x, -.12) - .004, -.128 + 9 * x * x) for x in (-.062, -.035, 0, .035, .062)], [.004, .0095, .011, .0095, .004], "6A1E1E", "liso", 7); F["bocaS"] = (f_, O)
    if bigode: F["bocaS"][1][2] += 0
    objs = [objeto(f"{nome}__{k}", P[k], J[k]) for k in J] + [objeto(f"{nome}__{k}", m, tuple(p)) for k, (m, p) in F.items()]
    contato(objs[:14], .16, 12, .4 if nome == "GIGANTE" else .7)
    return objs


P = dict
ELENCO = {
    "TEL": P(pele="F2B88C", camisa="D8322C", calca="2F5FA0", tenis="E8502A", cab="tel", cabc="2E1B12", cab2="1E8CF0", jaqueta="1F2A5C", detalhe="F2F0EA", iris="4A2A18"),
    "DONA": P(pele="C98A5E", camisa="F2A03C", calca="7A4A8C", tenis="8A3A5C", cab="coque", cabc="8C8A90", cab2="E84A6A", saia="8E4FA8", avental="FFF4E0", detalhe="E84A6A", oculos="C8862A", gordo=1.18, manga=0),
    "CHEF": P(pele="8A5232", camisa="FAF6EE", calca="3A4658", tenis="23262E", cab="liso", cabc="1C1412", chap="chef", chapc=("FFFFFF", "E0E0E0"), avental="F6C23A", detalhe="D8402F", gordo=1.15),
    "MENINA": P(pele="F6C8A2", camisa="38B8A8", calca="F0E6D8", tenis="F25A8A", cab="longo", cabc="C8582A", cab2="E8843A", saia="F25A8A", detalhe="FFFFFF", iris="2E7A4A", manga=0),
    "CACHOS": P(pele="7A4A2E", camisa="F6D03A", calca="2E8C6A", tenis="FFFFFF", cab="cachos", cabc="20140F", listra="2E8C6A", detalhe="2E8C6A", sola="F25A3A", manga=0),
    "FEIRA": P(pele="E0A070", camisa="4AA8E0", calca="8A6A48", tenis="6A4428", cab="liso", cabc="4A2E1A", chap="palha", chapc=("F2D088", "D8402F"), avental="3E9A5A", detalhe="FFFFFF", bigode="4A2E1A", gordo=1.1),
    "ENTREGA": P(pele="B87848", camisa="F0EEE8", calca="2A2E3A", tenis="F2C22E", cab="liso", cabc="17120F", chap="bone", chapc=("E8402F", "B82A20"), jaqueta="E8402F", detalhe="F2C22E"),
    "AVO": P(pele="F2C4A0", camisa="6A86C8", calca="6A5A4C", tenis="4A3428", cab="careca", cabc="F2F0EC", bigode="F2F0EC", oculos="4A4038", detalhe="E8D8B8", gordo=1.12),
    "GIGANTE": P(pele="E8AC80", camisa="FBF8F2", calca="4A5A78", tenis="3A2A20", cab="liso", cabc="5A3420", chap="chef", chapc=("FFFFFF", "E8E8E8"), bigode="5A3420", avental="C8382E", detalhe="FFFFFF", gordo=1.25),
}
