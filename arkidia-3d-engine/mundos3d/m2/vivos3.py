"""VIVOS 3: objetos com rosto que atua (cofre, galinha, travesseiro, chinelo), cachorro, mesa e comidas. Origem no chao, frente para -y. Uso: v.poe(o, R, escala, sq, abre=, pisca=, olhar=, arreg=, pup=, sobe=, cenho=)."""
from festa3 import *
def superf(n, fn, nu, nv, cor, mat, fecha=False):                            # malha de fn(u, v) com u, v em 0..1
    U = np.linspace(0, 1, nu, endpoint=not fecha); V = np.array([fn(u, v) for v in np.linspace(0, 1, nv) for u in U]); m = nu if fecha else nu - 1
    return objeto(n, V, [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(m)], MAT[mat], hx(cor) if isinstance(cor, str) else np.array([hx(cor(i / (nu - 1), j / (nv - 1))) for j in range(nv) for i in range(nu)]))
class Cara:                                                                  # rosto de desenho: olho, palpebra, sobrancelha, boca; largura 1, escala no poe
    def __init__(s, sobr="3A2016", oculos=None, cor="F7F6F0", boca=True, iris="4A2A14", bigode=None):
        s.X = {1: np.array([.20, 0, .13]), -1: np.array([-.20, 0, .13])}; Z = np.zeros(3)
        s.b = {k: Move(lambda: bola("co", Z, (.165, .085, .20), "FFFFFF", "plastico", 26)) for k in (1, -1)}
        def pu(): bola("cp", (0, -.070, 0), (.088, .032, .108), iris, "plastico", 20); bola("cp2", (0, -.088, 0), (.056, .022, .070), "0E0A0A", "plastico", 16); bola("cp3", (.030, -.106, .042), (.024, .010, .028), "FFFFFF", "plastico", 10)
        s.p = {k: Move(pu) for k in (1, -1)}; s.f = {k: Move(lambda: tubo("cf", [(.14 * a, -.06, -.05 * (1 - a * a)) for a in np.linspace(-1, 1, 9)], .020, "2A1614", "plastico", 8, 20)) for k in (1, -1)}
        s.s = {k: Move(lambda: tubo("cs", [(-.15, -.05, -.012), (0, -.07, .022), (.15, -.05, -.012)], [.030, .036, .030], sobr, "cabelo", 10, 18)) for k in (1, -1)}
        def ab(): bola("cb", Z, (.17, .045, .17), "3A0D12", "plastico", 26); bola("cbl", (0, -.030, -.085), (.105, .030, .062), "E8606E", "plastico", 16); caixa("cbd", (0, -.030, .105), (.20, .034, .055), "FFFBEF", "plastico", .012)
        s.a = Move(ab) if boca else None; s.r = Move(lambda: tubo("cr", [(.14 * a, -.02, .055 * a * a) for a in np.linspace(-1, 1, 11)], .017, "3A0D12", "plastico", 8, 22)) if boca else None
        def oc():
            for k in (1, -1):
                P_ = [(k * .20 + .195 * np.sign(np.cos(a)) * abs(np.cos(a)) ** (.45 if oculos == "quad" else 1), -.115, .13 + .225 * np.sign(np.sin(a)) * abs(np.sin(a)) ** (.45 if oculos == "quad" else 1)) for a in np.linspace(0, 2 * np.pi, 41)]; tubo("cg", P_, .021, cor, "plast2", 8, 80)
            tubo("cg", [(-.03, -.115, .17), (.03, -.115, .17)], .018, cor, "plast2")
        s.g = Move(oc) if oculos else None; s.bi = Move(lambda: [tubo("cbi", [(0, -.05, 0), (k * .12, -.06, .012), (k * .24, -.02, -.055)], [.045, .050, .012], bigode, "cabelo", 10, 18) for k in (1, -1)]) if bigode else None
    def tudo(s): return [*s.b.values(), *s.p.values(), *s.f.values(), *s.s.values(), *[x for x in (s.a, s.r, s.g, s.bi) if x]]
    def poe(s, o, R, e=1., pisca=0., olhar=(0, 0), sobe=0., cenho=0., abre=0., larg=1., feliz=1., pup=1., bz=-.17, arreg=0., ver=True):
        W = lambda p: np.asarray(o, float) + R @ (np.asarray(p, float) * e)
        for k in (1, -1):
            pk = pisca[0 if k == 1 else 1] if np.ndim(pisca) else pisca; z = max(.05, 1 - pk) * (1 + .22 * arreg); c = s.X[k]; fe = pk > .85
            s.b[k].poe(W(c), R @ np.diag([1 + .10 * arreg, 1, z]) * e, ver and not fe); s.p[k].poe(W(c + [olhar[0] * .062, 0, olhar[1] * .075 * z]), R @ np.diag([pup, 1, pup * min(1, z)]) * e, ver and not fe); s.f[k].poe(W(c), R * e, ver and fe)
            s.s[k].poe(W(c + [0, 0, .235 + .10 * sobe + .05 * arreg]), R @ RY_(k * cenho) * e, ver)
        b = np.array([0, 0, bz])
        if s.a: s.a.poe(W(b), R @ np.diag([larg * (.7 + .3 * min(1, abre)), 1, max(.05, abre)]) * e, ver and abre > .06); s.r.poe(W(b), R @ np.diag([larg, 1, feliz]) * e, ver and abre <= .06)
        if s.g: s.g.poe(W((0, 0, 0)), R * e, ver)
        if s.bi: s.bi.poe(W((0, -.03, bz + .11)), R * e, ver)
class Vivo:                                                                  # corpo + rosto; poe(o, R, esc, **rosto)
    corpo = (); rosto = (0, -.1, .2); er = .3; bz = -.17; ang = 0
    def tudo(s): return [*s.c, *s.k.tudo()]
    def some(s): [m.poe((0, 0, -90), None, False) for m in s.tudo()]
    def poe(s, o, R=None, e=1., sq=(1, 1, 1), extra=None, **r):
        R = np.eye(3) if R is None else np.asarray(R, float); Q = R @ np.diag(np.asarray(sq, float)) * e; o = np.asarray(o, float)
        for i, m in enumerate(s.c): X = extra[i] if extra and i in extra else np.eye(3); m.poe(o + Q @ m.p - m.p, Q @ X)
        s.k.poe(o + Q @ np.asarray(s.rosto), Q @ RX_(s.ang), s.er, bz=s.bz, **r); s.o, s.Q = o, Q
class Cofre(Vivo):                                                           # altura .46
    rosto = (0, -.232, .275); er = .34; bz = -.36
    def __init__(s):
        P, P2 = "FF8FB4", "F26A98"
        def corpo():
            bola("pg", (0, .02, .25), (.225, .255, .200), P, "plast2", 40); [girado("pgp", [(.01, 0), (.055, 0), (.060, .03), (.052, .12), (.01, .13)], (a, b, 0), P2, "plast2", 20) for a in (-.12, .12) for b in (-.11, .15)]
            girado("pgf", [(.01, -.035), (.085, -.035), (.092, .0), (.085, .035), (.01, .04)], (0, 0, 0), P2, "plast2", 28); f = bpy.data.objects[-1] if False else None
            caixa("pgr", (0, .03, .452), (.15, .035, .012), "5A1A38", "plastico", .004); tubo("pgt", [(.03 * np.cos(a), .27 + .012 * a, .27 + .03 * np.sin(a)) for a in np.linspace(0, 9, 22)], .012, P2, "plast2", 8, 50); [tubo("pgo", [(k * .115, -.06, .40), (k * .150, -.085, .475), (k * .165, -.115, .505)], [.055, .045, .008], P2, "plast2", 14, 14) for k in (1, -1)]
            [bola("pgc", (x, -.045 + .02 * abs(x) * 10, .447 + .012 * (i % 2)), (.026, .030, .024), "15100E", "cabelo", 10) for i, x in enumerate(np.linspace(-.075, .075, 6))]; [tubo("pgl", [(0, -.215, .098), (k * .055, -.222, .125), (k * .060, -.222, .070), (0, -.215, .098)], .017, "6D4FC2", "plast2", 10, 24) for k in (1, -1)]; bola("pgn", (0, -.228, .098), (.022, .018, .022), "FFD23F", "plast2", 12)
        tb = globals()["girado"]; antes = set(bpy.data.objects); m = Move(corpo)
        for ob, v in m.L:
            if ob.name.startswith("pgf"): w = v.copy(); v[:, 1] = -.262 + w[:, 2]; v[:, 2] = .235 + w[:, 1] * .82; v[:, 0] = w[:, 0]
        nar = Move(lambda: [bola("pgq", (k * .032, -.302, .238), (.014, .008, .022), "8A2A50", "plastico", 12) for k in (1, -1)]); s.c = [m, nar]; s.k = Cara("15100E")
class Frango(Vivo):                                                          # galinha de coque e oculos, altura .56
    rosto = (0, -.150, .425); er = .27; bz = -.17
    def __init__(s):
        W, C = "FFF7EA", "B9B2C6"
        def corpo():
            bola("fg_", (0, .05, .215), (.175, .215, .150), W, "plast2", 36); bola("fg_", (0, -.045, .36), (.125, .115, .165), W, "plast2", 32); [tubo("fgr", [(x, .22, .26), (x * 1.6, .32, .40), (x * 2.0, .30, .50)], [.055, .050, .012], ["F08A2C", W, "E4483E"][i], "plast2", 12, 16) for i, x in enumerate((-.05, 0, .05))]
            bola("fgk", (0, .0, .555), (.070, .066, .058), C, "cabelo", 20); bola("fgk", (0, -.02, .500), (.118, .112, .060), C, "cabelo", 24); bola("fgx", (.045, -.062, .562), (.026, .018, .020), "F0507A", "plast2", 12)
            tubo("fgl", [(.125 * np.cos(a), -.035 + .120 * np.sin(a), .262 - .015 * np.sin(-a)) for a in np.linspace(0, 6.29, 30)], .026, "F08A2C", "blusa", 10, 60); [caixa("fgl", (.045, -.165, .205), (.05, .03, .11), "F08A2C", "blusa", .012)]
            for k in (1, -1): tubo("fgp", [(k * .07, .03, .10), (k * .07, .02, .015)], .014, "F2A02C", "plast2"); [tubo("fgp", [(k * .07, .02, .016), (k * .07 + d, -.055, .012)], [.013, .008], "F2A02C", "plast2") for d in (-.035, 0, .035)]
        def asa(k): bola("fga", (k * .180, .06, .235), (.034, .125, .085), "F3E6D2", "plast2", 22); [bola("fga", (k * .185, .15, .20 + .03 * i), (.024, .06, .026), "E9D8C0", "plast2", 12) for i in range(3)]
        cima = lambda: tubo("fgb", [(0, -.150, .378), (0, -.240, .362)], [.036, .004], "F2A02C", "plast2", 14, 12); baixo = lambda: tubo("fgb", [(0, -.150, .358), (0, -.215, .346)], [.026, .004], "D9821E", "plast2", 14, 12); pap = lambda: bola("fgv", (0, -.162, .315), (.020, .014, .034), "E4483E", "plast2", 12)
        s.c = [Move(corpo), Move(lambda: asa(1), (.165, .0, .28)), Move(lambda: asa(-1), (-.165, .0, .28)), Move(cima, (0, -.15, .37)), Move(baixo, (0, -.15, .36)), Move(pap)]; s.k = Cara("8F88A0", "red", "E4483E", boca=False)
    def poe(s, o, R=None, e=1., sq=(1, 1, 1), asa=0., bico=0., **k): super().poe(o, R, e, sq, extra={1: RY_(-asa), 2: RY_(asa), 3: RX_(-12 * bico), 4: RX_(34 * bico)}, **k)
class Travesseiro(Vivo):                                                     # em pe: .62 x .44; faixa de prefeito e touca
    rosto = (0, -.118, .265); er = .33; bz = -.24
    def __init__(s):
        def sup(sg):
            def f(u, v):
                a, b = 2 * u - 1, 2 * v - 1; q = max(0, (1 - a ** 4) * (1 - b ** 4)) ** .55; return (.31 * a * (1 - .10 * (1 - b * b)), sg * (.115 * q + .006 * q * np.sin(a * 9 + b * 5)), .23 + .22 * b * (1 - .12 * (1 - a * a)))
            return f
        def corpo():
            superf("tv", sup(-1), 40, 30, lambda u, v: "FFFFFF" if int(u * 13) % 2 else "BFE0F5", "blusa"); superf("tv", lambda u, v: sup(1)(1 - u, v), 40, 30, "EAF3FA", "blusa"); B = [(a, -1) for a in np.linspace(-1, 1, 20)] + [(1, b) for b in np.linspace(-1, 1, 14)] + [(a, 1) for a in np.linspace(1, -1, 20)] + [(-1, b) for b in np.linspace(1, -1, 14)]; tubo("tvb", [(.31 * a * (1 - .10 * (1 - b * b)), 0, .23 + .22 * b * (1 - .12 * (1 - a * a))) for a, b in B], .013, "3F78C9", "blusa", 8, 200)
            y = lambda x, z: sup(-1)((x / .29 + 1) / 2, np.clip(((z - .23) / .205 + 1) / 2, 0, 1))[1]
            def fx(w0, w1, e):
                def f(u, v): x = -.265 + .53 * u; z = .150 - .135 * u + w0 + (w1 - w0) * v + .02; return (x, y(x, z) - e, z)
                return f
            superf("tvf", fx(-.045, .045, .006), 40, 6, "2F9E4F", "blusa"); superf("tvf", fx(-.016, .016, .010), 40, 4, "FFD23F", "blusa"); bola("tvm", (.215, -.105, .062), (.038, .016, .038), "FFC928", "plast2", 18); [bola("tvh", (k * .285, -.02, .36), (.030, .045, .055), "C9C6BF", "cabelo", 12) for k in (1, -1)]
        def touca(): tubo("tct", [(.0, 0, .425), (.02, 0, .50), (.10, -.01, .565), (.20, -.02, .54), (.25, -.03, .47)], [.125, .105, .070, .040, .014], "3F78C9", "blusa", 20, 30); tubo("tcb", [(.125 * np.cos(a), .085 * np.sin(a), .430) for a in np.linspace(0, 6.29, 30)], .028, "FFFFFF", "blusa", 10, 60); bola("tcp", (.262, -.03, .445), .036, "FFFFFF", "blusa", 14)
        s.c = [Move(corpo), Move(touca, (0, 0, .43))]; s.k = Cara("8F8B84", bigode="A9A59C")
class Chinelo(Vivo):                                                         # sola em pe, calcanhar no chao, altura .62 + bone
    rosto = (0, -.040, .455); er = .285; bz = -.20
    def __init__(s):
        t = np.linspace(0, 2 * np.pi, 72, endpoint=False); X = lambda q, k: ((.128 - .036 * np.exp(-((np.sin(q) + .12) / .32) ** 2) + .012 * np.sin(q)) * np.cos(q) * k, .31 + .30 * np.sin(q) * (1 - (1 - k) * .43))
        def placa(n, y0, y1, k, cor, mat):
            P_ = np.array([X(q, k) for q in t]); m = len(t); b = .010; an = [(y0, .93), (y0 + (b if y1 > y0 else -b), 1), (y1 - (b if y1 > y0 else -b), 1), (y1, .93)]; c0 = P_.mean(0); V = []
            for y, e in an: Q = c0 + (P_ - c0) * [1 - (1 - e) * 1.0, 1 - (1 - e) * .45]; V += [(a, y, z) for a, z in Q]
            V += [(c0[0], y0, c0[1]), (c0[0], y1, c0[1])]; F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [(4 * m, (i + 1) % m, i, i) for i in range(m)] + [(4 * m + 1, 3 * m + i, 3 * m + (i + 1) % m, 3 * m + (i + 1) % m) for i in range(m)]; objeto(n, np.array(V), F, MAT[mat], hx(cor))
        def corpo():
            placa("ch_", -.002, .026, 1.0, "FFFFFF", "plast2"); placa("ch_", .022, .052, 1.0, "12A894", "borracha"); placa("chp", -.012, .002, .90, "06A59B", "plast2"); [tubo("chr", [(-.07, -.013, z), (.07, -.013, z)], .005, "058A82", "plast2", 6, 6) for z in (.05, .085, .12)]
            [tubo("cht", [(0, -.010, .335), (k * .045, -.060, .30), (k * .100, -.055, .225), (k * .118, -.004, .165)], [.020, .024, .024, .020], "F4F2EA", "plast2", 12, 30) for k in (1, -1)]; bola("chb", (0, -.020, .335), (.026, .020, .026), "F4F2EA", "plast2", 14)
            [tubo("chc", [(x, .0, .585), (x * 1.1 + .01, -.045, .575 + .008 * i % 2), (x * 1.2 + .02, -.058, .548)], [.026, .022, .006], "5A3420", "cabelo", 10, 12) for i, x in enumerate((-.055, -.02, .02, .055))]
        def bone(): 
            superf("bn_", lambda u, v: ((.128 * np.cos(np.pi * u) * np.cos(v * np.pi / 2 * .98)), .020 + .085 * (np.cos(v * np.pi / 2 * .98)) * 0 + .0 - .0, 0), 3, 3, "06A59B", "bone") if False else None
            def cup(u, v): a, b = 2 * np.pi * u, np.pi / 2 * v; return (.122 * np.cos(a) * np.cos(b), .022 + .085 * np.sin(a) * np.cos(b), .578 + .085 * np.sin(b))
            superf("bnc", cup, 40, 12, lambda u, v: "F4F2EA" if abs(u - .75) < .05 else "06A59B", "bone", True); superf("bna", lambda u, v: (.115 * np.cos(np.pi * (1 + u)) * (1 - .10 * v), .022 - .080 * abs(np.sin(np.pi * (1 + u))) * (1 + .0 * v) - .075 * v * np.sin(np.pi * u) ** .6, .582 + .006 * np.sin(np.pi * v)), 30, 8, "058A82", "bone"); bola("bnb", (0, .022, .664), (.016, .016, .009), "F4F2EA", "plast2", 10)
        s.c = [Move(corpo), Move(bone, (0, .02, .57))]; s.k = Cara("5A3420", "quad", "F7F6F0", iris="6B3F1D")
def cachorro(): return Move(lambda: (bicho("D9963F", "cao"), tubo("cr_", [(0, .30, .20), (.04, .38, .30), (.02, .40, .38)], [.024, .014], "D9963F", "blusa"), tubo("cl_", [(.085 * np.cos(a), -.02 + .06 * np.sin(a), .205) for a in np.linspace(0, 6.29, 20)], .016, "E4483E", "blusa", 8, 40)))
def ceia(l=1.5, p=.72, h=.60):                                               # mesa da virada (origem no centro, no chao)
    def f():
        caixa("ce", (0, 0, h - .02), (l, p, .05), "FFFFFF", "blusa", .015); caixa("ce", (0, -p / 2 - .006, h - .13), (l, .02, .22), "FFFFFF", "blusa", .008); caixa("ce", (0, p / 2 + .006, h - .13), (l, .02, .22), "FFFFFF", "blusa", .008); [caixa("cel", (0, s * (p / 2 + .012), h - .22), (l, .02, .03), "FFC928", "blusa", .006) for s in (-1, 1)]; [caixa("cep", (a * (l / 2 - .08), b * (p / 2 - .08), h / 2 - .02), (.07, .07, h - .05), "8A5230", "madeira", .012) for a in (-1, 1) for b in (-1, 1)]
    return Move(f)
def comidas():                                                               # [Move] com origem na base
    pr = lambda r=.13: girado("pt", [(.01, 0), (r * .8, .004), (r, .025), (r * .97, .03), (.01, .014)], (0, 0, 0), "FFFFFF", "plast2", 32)
    def peru(): pr(.18); bola("pe_", (0, 0, .10), (.12, .15, .09), "B8692F", "plast2", 28); [(tubo("pe_", [(k * .09, -.08, .09), (k * .13, -.17, .13)], [.045, .022], "B8692F", "plast2", 12, 10), bola("pe_", (k * .137, -.185, .137), .020, "FFF6E6", "plast2", 10)) for k in (1, -1)]
    def pan(): girado("pn", [(.01, 0), (.10, 0), (.105, .13), (.13, .18), (.11, .24), (.06, .28), (.01, .29)], (0, 0, 0), "B8692F", "plast2", 28); [bola("pf", (.10 * np.cos(a), .10 * np.sin(a), .215), .016, c, "plast2", 8) for a, c in zip(np.arange(0, 6.2, .9), ["E4483E", "3FA65A"] * 4)]
    def far(): pr(.15); bola("fa_", (0, 0, .03), (.12, .12, .07), "F2C75A", "concreto", 24)
    def ref(): girado("rf", [(.01, 0), (.05, 0), (.055, .15), (.022, .22), (.022, .26), (.01, .262)], (0, 0, 0), "2F9E4F", "plast2", 22); girado("rf", [(.056, .05), (.057, .13), (.05, .131)], (0, 0, 0), "FFD23F", "plast2", 22)
    def pud(): pr(.13); girado("pu_", [(.01, .015), (.095, .015), (.075, .10), (.045, .10), (.035, .03), (.01, .03)], (0, 0, 0), "D98A2C", "plast2", 30)
    def uva(): [bola("uv", (.035 * (i % 3 - 1), .03 * (i // 3 % 3 - 1), .03 + .035 * (i // 9)), .024, "7A3FA0", "plast2", 12) for i in range(18)]
    return [Move(q) for q in (peru, pan, far, ref, pud, uva)]
def moeda(): return Move(lambda: (bola("mo", (0, 0, 0), (.040, .008, .040), "FFC928", "plast2", 22), bola("mo", (0, 0, 0), (.028, .011, .028), "F2A92E", "plast2", 18)))
