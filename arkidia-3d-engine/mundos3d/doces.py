"""Biblioteca WORLDS 3D: mundo dentro do panetone. Casas de doce, casca do panetone, mercado, cozinha, caixa e festa.
Cidade em metros da cidade (porta para -Y, base z=0). Cenarios dos gigantes em metros de verdade (o Godot aumenta 320x)."""
import math
import random

import numpy as np

import cidade as K
from forma import Malha, V, girar

MASSA = "D2A866"; CHOC = "4A2A1C"; RP = 46.0; r_ = random.Random(21)


def trocar(m, de, para):
    m.m = [para if x == de else x for x in m.m]; return m


def casa(sem=0, n=3, par="C89A5A", **k):
    """Predio modular com parede de miolo de panetone e telhado de casquinha."""
    return trocar(K.predio(6.2 + .5 * (sem % 3), 5.6, n, par, tel="6E4226", sem=sem, **k), "parede", "massa")


def gota(h=10.0, r=5.0, rica=True):
    """Gota de chocolate gigante; rica: vira mansao com colunas, varanda e detalhes dourados."""
    pf = [(0, .90), (.05, 1.0), (.18, 1.0), (.36, .86), (.54, .62), (.70, .38), (.84, .18), (.94, .07), (1, .015)]
    m = Malha(); m.torno([(z * h, q * r) for z, q in pf], CHOC, "liso", seg=44)
    if not rica: return m
    y = lambda z: -r * float(np.interp(z / h, [a for a, _ in pf], [b for _, b in pf])); OU = "B8923E"
    m.torno([(.0, r * 1.12), (.25, r * 1.12), (.3, r * 1.05)], "CFC4AC", "pedra", seg=40); K.porta(m, y(1) - .1, "6E1E1A", e=1.35)
    for x in (-1.5, 1.5): m.torno([(.2, .3), (.4, .22), (3.0, .2), (3.2, .32)], "E0D6C0", "pedra", em=(x, y(1) - 1.1, 0), seg=12)
    m.caixa((4.2, 1.9, .35), "E0D6C0", "pedra", .05, em=(0, y(1) - .7, 3.2)); [m.torno([(3.55, .06), (4.2, .06)], OU, "metal", em=(-1.9 + .38 * i, y(1) - 1.5, 0), seg=6) for i in range(11)]; m.caixa((4.1, .1, .1), OU, "metal", .03, em=(0, y(1) - 1.5, 4.2))
    for z, gs in ((1.3, (-48, 48, -85, 85)), (4.2, (-34, 0, 34, 70, -70))):
        for g in gs: K.janela(m, y(z + .6) + .05, z, giro=g, c=OU, l=1.1, h=1.5)
    for z in (.38, .60): m.torno([(z * h, -y(z * h) + .02), (z * h + .1, -y(z * h) + .1), (z * h + .25, -y(z * h + .25) + .08)], OU, "metal", seg=44, tampa=False)
    m.bola((.35, .35, .5), OU, "metal", em=(0, 0, h + .2))
    return m


def fruta(c="A83A2E", l=3.6, sem=0, casa_=True):
    """Fruta cristalizada em cubo com acucar; vira barraco remendado."""
    r = random.Random(sem); m = Malha(); R = girar("Z", r.uniform(-7, 7)) @ girar("Y", r.uniform(-4, 4)); m.caixa((l, l, l * .92), c, "gelatina", l * .16, R=R)
    for i in range(46):
        f = r.choice((0, 1, 2)); s = r.choice((-1, 1)); p = V(*[r.uniform(-.42, .42) * l for _ in range(3)]); p[f] = s * l * (.5 if f < 2 else .46); p = p if f < 2 or s > 0 else -p; m.bola(r.uniform(.06, .13), "E8E0D0", "fosco", em=R @ (p + V(0, 0, 0)) + V(0, 0, l * .46), seg=5, an=4)
    if casa_:
        K.porta(m, -l / 2 - .02, "5A4634", -l * .18, e=.82); K.janela(m, -l / 2, l * .42, l * .24, c="7A6A54", l=.7, h=.7); K.janela(m, -l / 2, l * .35, 0, c="7A6A54", l=.7, h=.7, giro=90)
        m.caixa((l * 1.08, l * .8, .09), "7E7A72", "metal", .03, R=girar("Y", r.uniform(-7, 7)), em=(0, -.3, l * .97)); m.caixa((1.1, .06, .8), "8A6A44", b=.02, R=girar("Y", 9), em=(l * .2, -l / 2 - .06, l * .72))
        m.tubo([(l * .3, .5, l * .9), (l * .3, .5, l * 1.35), (l * .42, .5, l * 1.5)], .12, "3A3632", "metal", 8)
    return m


def passa(r=2.6, casa_=False, sem=1):
    """Uva-passa enrugada; casa_: a casa do Tel."""
    g = Malha(); g.bola(1, "3E2430", "passa", 2.1, 56, 36); p = np.vstack(g.v); n = p / np.linalg.norm(p, axis=1)[:, None]; a = np.arctan2(n[:, 1], n[:, 0])
    w = np.sin(9 * a + 2.4 * np.sin(4 * n[:, 2] + sem)) * (1 - n[:, 2] ** 4) + .6 * np.sin(17 * a + 5 * n[:, 2] + sem); g.v = [p * (1 + .055 * w)[:, None] * V(1, .92, .84) * r + V(0, 0, r * .74)]; g.c = [np.clip(g.c[0] * (1 + .45 * w)[:, None], .002, 1)]
    if casa_:
        K.porta(g, -r * .92, "7A5A3A", -.35, e=.95); K.janela(g, -r * .84, r * .62, r * .5, c="8A7A60", l=.75, h=.75); g.tubo([(r * .4, .3, r * 1.4), (r * .4, .3, r * 1.95)], .2, "5A4A42", "metal", 10, suave=1); g.torno([(r * 1.95, .3), (r * 2.02, .32), (r * 2.12, .05)], "3A322E", "metal", em=(r * .4, .3, 0), seg=12)
        g.tubo([(-r * .5, .4, r * 1.4), (-r * .5, .4, r * 2.2)], .035, "2A2A2C", "metal", 5); g.tubo([(-r * .5 - .5, .4, r * 2.1), (-r * .5 + .5, .4, r * 2.16)], .025, "2A2A2C", "metal", 5)
        g.caixa((.5, .3, .35), "8E3A30", b=.05, em=(-2.2, -r - .4, 1.0)); g.tubo([(-2.2, -r - .4, 0), (-2.2, -r - .4, 1.0)], .05, "4A3A2E", seg=6)
    return g


def escola():
    m = trocar(K.predio(11, 6.5, 2, "B8623E", sem=5, loja="38485A", plano=True), "parede", "massa"); m.caixa((3.4, .5, 2.6), "B8623E", "massa", .05, em=(0, -3.3, 5.6)); m.torno([(0, .8), (.12, .8)], "E8DCC0", "luz", R=girar("X", 90), em=(0, -3.56, 7.2), seg=20); m.tubo([(0, -3.72, 7.2), (0, -3.72, 7.75)], .05, "1A1A1C", seg=5, suave=1); m.tubo([(0, -3.72, 7.2), (.4, -3.72, 7.0)], .05, "1A1A1C", seg=5, suave=1)
    m.tubo([(4.4, -2, 5.8), (4.4, -2, 10)], .06, "8A8A8C", "metal", 6); m.caixa((1.9, .04, 1.1), "3E6A8A", b=.01, em=(5.4, -2, 8.7)); return m


def hospital():
    m = trocar(K.predio(9, 6, 3, "D0C8B8", sem=9, loja="3A6A5E", plano=True), "parede", "massa"); m.caixa((2.6, .3, 2.6), "E8E4DA", b=.08, em=(2.6, -3.15, 6.2)); m.caixa((.6, .34, 2.0), "3A7A5E", b=.03, em=(2.6, -3.22, 6.5)); m.caixa((2.0, .34, .6), "3A7A5E", b=.03, em=(2.6, -3.22, 7.2)); return m


def garagem():
    m = Malha(); m.caixa((7, .4, 4.2), "B8925A", "massa", .05, em=(0, 3.2, 0)); [m.caixa((.4, 6.6, 4.2), "B8925A", "massa", .05, em=(s * 3.4, 0, 0)) for s in (-1, 1)]; m.caixa((7.6, 7.2, .4), "6E4226", "telha", .05, em=(0, 0, 4.2)); m.caixa((6.6, 6.4, .1), "8A8274", "pedra", .02)
    m.caixa((6.2, .3, .9), "6E7A84", "metal", .05, em=(0, -3.2, 3.3)); m.caixa((1.6, .8, 2.6), "7A5A3A", b=.05, em=(-2.3, 2.7, 0)); return m


def metade(m, s, x0=0):
    v = np.vstack(m.v); o = Malha(); f = [q for q in range(len(m.f)) if s * (v[list(m.f[q])].mean(0)[0] - x0) > 0]; o.v = [v]; o.c = [np.vstack(m.c)]; o.f = [m.f[q] for q in f]; o.m = [m.m[q] for q in f]; o.n = m.n; return o


def casca(s=0, choc=False, na=60, nz=30):
    """Panetone com janela em arco na frente (-Y). s = -1 ou 1: so aquela metade."""
    H, D = 40.0, 28.0; cr, pa = ("5A3420", "3E2A22") if choc else ("8E5A2C", "6A2E26"); mi = "6A4428" if choc else MASSA; m = Malha()
    aj = lambda z: math.radians(64) * max(0, 1 - (max(z, 0) / 39.0) ** 2.6) ** .5
    lados = (-1, 1) if s == 0 else (s,)
    Z = np.r_[np.linspace(0, H, nz), H + D * np.sin(np.linspace(0, math.pi / 2, nz // 2))[1:]]
    ri = lambda z: RP if z <= H else RP * math.sqrt(max(0, 1 - ((z - H) / D) ** 2))
    def ro(z):
        if z <= 33: return RP + 2.4
        q = min(1, (z - 33) / 7); b = RP + 2.4 + 3.6 * math.sin(q * math.pi / 2); return b if z <= H else b * math.sqrt(max(0, 1 - ((z - H) / D) ** 2))
    for l in lados:
        G = lambda z, u: aj(z) + (math.pi - aj(z)) * u
        for dentro in (1, 0):
            v = []; U = np.linspace(0, 1, na + 1)
            for z in Z:
                for i, u in enumerate(U):
                    g = G(z, u); q = ri(z) if dentro else ro(z); zz = z if dentro else z + 5 * max(0, (z - H) / D) ** 1
                    if not dentro and z <= 33: q += .55 * math.cos(g * 74)
                    if not dentro and z > 33: q *= 1 + .012 * math.sin(7 * g) * math.sin(z * .3)
                    v.append((l * q * math.sin(g), -q * math.cos(g), zz))
            v = np.array(v); n = na + 1; fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(na)]
            if (l > 0) == bool(dentro): fs = [f[::-1] for f in fs]
            if dentro: m.por(v, fs, mi, "miolo")
            else:
                k = sum(1 for z in Z if z <= 33); m.por(v, fs[:(k - 1) * na], pa, "papel"); m.por(v, fs[(k - 1) * na:], cr, "casca")
        b = []; 
        for z in Z:
            g = G(z, 0)
            if g > .001: b += [(l * ri(z) * math.sin(g), -ri(z) * math.cos(g), z), (l * ro(z) * math.sin(g), -ro(z) * math.cos(g), z)]
        m.por(b, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(b) // 2 - 1)], "E0BC80" if not choc else "7A5234", "miolo")
        for z0, h in ((3, 1.4), (30, 1.4)):                                 # cintas douradas do papel
            v = []; 
            for u in np.linspace(0, 1, 91):
                g = aj(z0) + (math.pi - aj(z0)) * u; v += [(l * (RP + 3.05) * math.sin(g), -(RP + 3.05) * math.cos(g), z) for z in (z0, z0 + h)]
            m.por(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(90)], "A8843A", "dupla")
    r = random.Random(4)
    for i in range(110):                                                    # frutas presas no miolo e na casca
        l = lados[i % len(lados)]; z = r.uniform(4, 62); g = r.uniform(aj(z) + .10, math.pi - .06); fora = z > 42 and i % 3 == 0; q = (ro(z) if fora else ri(z)) * (.995 if fora else .985); p = V(l * q * math.sin(g), -q * math.cos(g), z + (4 * max(0, (z - H) / D) if fora else 0)); e = r.uniform(1.2, 2.8)
        t = 1 if choc else i % 4
        if t == 1: m.bola((e, e, e * 1.1), CHOC, "liso", em=p, seg=12, an=8)
        elif t == 0: m.junta(passa(e, sem=i) if e > 2.4 else Malha().bola((e, e * .9, e * .8), "3E2430", "passa", em=(0, 0, 0), seg=12, an=8, ruido=.05), None, p)
        else: m.caixa((e * 1.5,) * 3, ("A83A2E", "5E7A34", "C07A2A")[i % 3], "gelatina", e * .3, R=girar("X", r.uniform(0, 90)) @ girar("Z", r.uniform(0, 90)), em=p)
    return m


def laco():
    m = Malha()
    for s in (-1, 1): m.tubo([(0, 0, 0), (s * 7, 0, 5), (s * 12, 0, 3), (s * 8, 0, -1), (0, 0, 0)], [.8, 2.2, 2.4, 2.0, .8], "A8843A", "metal", 10, .35)
    m.tubo([(-3, 0, 0), (-4.5, 0, 9), (0, 0, 15), (4.5, 0, 9), (3, 0, 0)], .8, "8E3A30", "liso", 10); m.bola(2.2, "A8843A", "metal"); return m


# ---------- mundo dos gigantes, em metros
def caixinha(c="6A2E26", c2="A8843A", h=.24):
    m = Malha(); v = [(-.095, -.095, 0), (.095, -.095, 0), (.095, .095, 0), (-.095, .095, 0), (-.115, -.115, h), (.115, -.115, h), (.115, .115, h), (-.115, .115, h)]
    m.por(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], c); m.por([(-.108, -.108, h * .42), (.108, -.108, h * .42), (.113, -.113, h * .72), (-.113, -.113, h * .72)], [(0, 1, 2, 3)], "D8CFB8", em=(0, -.003, 0)); m.bola((.045, .012, .035), "B8823E", em=(0, -.115, h * .57), seg=10, an=6)
    m.tubo([(-.05, 0, h), (-.04, 0, h + .07), (.04, 0, h + .07), (.05, 0, h)], .006, c2, seg=5); return m


def mercado():
    m = Malha(); 
    for i in range(12):
        for j in range(26): m.caixa((.595, .595, .02), "B4AEA2" if (i + j) % 2 else "A09A90", "liso", .004, em=(-3.3 + i * .6, -7.5 + j * .6, -.02))
    r = random.Random(3); P = [("6A2E26", "A8843A"), ("2E4A5A", "C8B890"), ("3E5A3A", "A8843A"), ("8A6A2E", "5A2A22")]
    for s in (-1, 1):
        m.caixa((.06, 15, 2.2), "5E626A", b=.01, em=(s * 2.12, 0, 0))
        for z in (.18, .72, 1.26, 1.80):
            m.caixa((.62, 15, .04), "7E828A", "metal", .01, em=(s * 1.82, 0, z)); m.caixa((.02, 15, .07), "8E8A80", b=.004, em=(s * 1.5, 0, z - .02))
            for i in range(46):
                y = -7.3 + i * .32
                if s > 0 and abs(y + .02) < .30 and z == .72: continue        # vaga da nossa cidade
                if r.random() < .06: continue
                c, c2 = P[(int(i / 6) + int(z * 4)) % 4]
                if s > 0 or z > 1: m.junta(caixinha(c, c2), girar("Z", (-90 if s > 0 else 90) + r.uniform(-7, 7)), (s * (1.70 + r.uniform(-.02, .02)), y, z + .04))
                else: [m.torno([(0, .05), (.01, .055), (.2, .055), (.22, .03), (.25, .03), (.26, .034)], ("7A3A30", "4A6A5A", "B8943E", "6A5A7A")[(i // 4) % 4], "liso", em=(s * (1.62 + q * .16), y, z + .04), seg=10) for q in range(2)]
    m.caixa((8, .1, 4), "7A8088", b=.01, em=(0, 7.8, 0)); m.caixa((8, .1, 4), "7A8088", b=.01, em=(0, -7.8, 0)); [m.caixa((.1, 16, 4), "6A7078", b=.01, em=(s * 3.6, 0, 0)) for s in (-1, 1)]; m.caixa((7.2, 16, .1), "4A4E56", b=.01, em=(0, 0, 3.6))
    for i in range(6): m.caixa((1.6, .22, .05), "F4F0E0", "luz", .01, em=(0, -6.5 + i * 2.6, 3.4))
    m.caixa((2.4, .05, .62), "7A2E28", b=.02, em=(0, 2.0, 2.55)); [m.tubo([(x, 2.0, 3.15), (x, 2.0, 3.6)], .01, "2A2A2C", seg=5) for x in (-1, 1)]
    return m


def carrinho():
    m = Malha(); c = "9AA0A6"; A = [(-.27, -.46, .92), (.27, -.46, .92), (.29, .42, .98), (-.29, .42, .98)]; B = [(-.20, -.38, .52), (.20, -.38, .52), (.23, .36, .55), (-.23, .36, .55)]
    for Q, r in ((A, .012), (B, .009)): [m.tubo([Q[i], Q[(i + 1) % 4]], r, c, "metal", 6, suave=1) for i in range(4)]
    for i in range(4):
        a, b, d, e = (V(*x) for x in (A[i], A[(i + 1) % 4], B[i], B[(i + 1) % 4])); n = 9 if i % 2 else 6
        for t in np.linspace(0, 1, n): m.tubo([a + (b - a) * t, d + (e - d) * t], .0035, c, "metal", 5, suave=1)
        for t in (.33, .66): m.tubo([a + (d - a) * t, b + (e - b) * t], .0035, c, "metal", 5, suave=1)
    for t in np.linspace(0, 1, 9): m.tubo([V(*B[0]) + (V(*B[3]) - V(*B[0])) * t, V(*B[1]) + (V(*B[2]) - V(*B[1])) * t], .0035, c, "metal", 5, suave=1)
    for s in (-1, 1):
        m.tubo([(s * .26, .40, .95), (s * .24, .40, .55), (s * .24, .36, .14), (s * .20, -.40, .14)], .014, c, "metal", 7); m.tubo([(s * .29, .42, .98), (s * .28, .56, 1.03)], .012, c, "metal", 6)
        for y in (-.38, .36): m.torno([(-.02, .045), (-.015, .055), (.015, .055), (.02, .045)], "1E1E20", R=girar("Y", 90), em=(s * .21, y, .055), seg=16); m.tubo([(s * .21, y, .055), (s * .21, y, .14)], .012, "5A5E64", "metal", 6)
    m.tubo([(-.28, .56, 1.03), (.28, .56, 1.03)], .02, "8E3A30", "liso", 8, suave=1); return m


def cozinha():
    """Mesa em (0,0), tampo a .78; parede do fundo em y=+2.2 com janela aberta em x=1.0."""
    m = Malha(); r = random.Random(5)
    for i in range(14): m.caixa((.34, 6.2, .02), ("7A5638", "6E4C32", "82603E")[i % 3], "liso", .004, em=(-2.4 + i * .36, 0, -.02))
    w = "7E8A84"; m.caixa((3.0, .1, 3), w, b=.01, em=(-1.1, 2.25, 0)); m.caixa((1.0, .1, 3), w, b=.01, em=(2.1, 2.25, 0)); m.caixa((1.2, .1, 1.0), w, b=.01, em=(1.0, 2.25, 0)); m.caixa((1.2, .1, .7), w, b=.01, em=(1.0, 2.25, 2.3)); m.caixa((.1, 6, 3), "76827C", b=.01, em=(-2.6, 0, 0)); m.caixa((.1, 6, 3), "76827C", b=.01, em=(2.6, 0, 0))
    m.caixa((5.2, .14, .12), "D0C8B8", b=.02, em=(0, 2.18, 0)); m.caixa((2.4, .13, 1.0), "58665E", b=.01, em=(-1.2, 2.2, 0))
    for x, z, a, b in ((1.0, .96, 1.36, .08), (1.0, 2.28, 1.36, .08), (.36, .96, .08, 1.38), (1.64, .96, .08, 1.38)): m.caixa((a, .18, b), "CFC6B4", b=.015, em=(x, 2.2, z))
    for x in (.18, 1.82): m.aneis([(1.0, .13, .05), (1.6, .15, .06), (2.45, .19, .07)], "7A3A34", "fosco", em=(x, 2.12, 0), seg=30, onda=(.16, 6))
    m.tubo([(-.05, 2.1, 2.47), (2.05, 2.1, 2.47)], .018, "8A6A3A", "metal", 6)
    m.caixa((2.1, 1.15, .05), "6A302C", b=.02, em=(0, 0, .735)); m.caixa((2.2, .55, .012), "D8D0BE", b=.005, em=(0, 0, .785)); m.caixa((2.08, 1.13, .22), "5E2A28", b=.02, em=(0, 0, .53))
    for x in (-.9, .9): [m.caixa((.08, .08, .74), "5A3E2A", b=.01, em=(x, y, 0)) for y in (-.45, .45)]
    pr = lambda x, y: (m.torno([(0, .07), (.006, .085), (.018, .125), (.022, .13), (.012, .09), (.010, .02)], "E0DCD0", "liso", em=(x, y, .797), seg=30), m.caixa((.012, .16, .006), "B8BCC0", "metal", .003, em=(x + .17, y, .797)), m.caixa((.012, .16, .006), "B8BCC0", "metal", .003, em=(x - .17, y, .797)))
    for x in (-.72, .62): pr(x, -.36); pr(x, .38)
    for x, y in ((-.45, -.38), (.36, -.42), (-.42, .36), (.9, .2)): m.torno([(0, .032), (.004, .034), (.008, .006), (.07, .006), (.08, .025), (.12, .036), (.17, .032)], "B8C8CC", "liso", em=(x, y, .797), seg=16)
    m.torno([(0, .15), (.01, .19), (.02, .2), (.018, .17)], "C8C4B8", "liso", em=(-.80, .02, .797), seg=26); m.bola((.15, .11, .09), "8A4A22", "liso", em=(-.8, .02, .88), ruido=.02); [m.tubo([(-.8 + s * .09, -.05, .87), (-.8 + s * .13, -.13, .93)], [.04, .018], "8A4A22", "liso", 8) for s in (-1, 1)]
    for x in (.44, .52): m.torno([(0, .02), (.16, .02), (.162, .002)], "D8C8A0", em=(x, .14, .797), seg=10); m.bola((.008, .008, .018), "FFD890", "luz", em=(x, .14, .985), seg=8, an=6)
    for i in range(5):                                                      # arvore de Natal
        m.aneis([(.35 + i * .33, .62 - .11 * i, .62 - .11 * i), (.70 + i * .33, .30 - .055 * i, .30 - .055 * i), (.95 + i * .33, .02, .02)], "2E4A34", "folha", em=(-1.95, 1.5, 0), seg=40, onda=(.10, 11))
        for q in range(9): a = q * .698 + i; m.bola(.035, ("A83A2E", "B8923E", "8A9AA6")[q % 3], "liso", em=(-1.95 + (.60 - .11 * i) * math.cos(a), 1.5 + (.60 - .11 * i) * math.sin(a), .36 + i * .33), seg=10, an=8); m.bola(.012, "FFE0A0", "luz", em=(-1.95 + (.46 - .085 * i) * math.cos(a + .3), 1.5 + (.46 - .085 * i) * math.sin(a + .3), .56 + i * .33), seg=6, an=4)
    m.tubo([(-1.95, 1.5, 0), (-1.95, 1.5, .5)], .06, "4A3424", seg=8); m.bola((.07, .03, .07), "E8C870", "luz", em=(-1.95, 1.5, 2.32), seg=10, an=6)
    for i in range(3): m.caixa((.3, .3, .2 + .05 * i), ("7A3A34", "3E5A4A", "8A7A4A")[i], b=.02, em=(-1.5 + .36 * (i % 2), .9 + .3 * i, 0))
    for i in range(9): x = -2.4 + i * .26; m.bola((.16, .05, .06), "2E4A34", "folha", em=(x, 2.15, 2.45 - .10 * math.sin(i * math.pi / 8)), seg=10, an=6, ruido=.08); m.bola(.02, "FFE0A0" if i % 2 else "C85A40", "luz", em=(x, 2.09, 2.43 - .10 * math.sin(i * math.pi / 8)), seg=6, an=4)
    m.caixa((1.5, .5, .9), "6E5A48", b=.02, em=(-.6, 1.95, 0)); m.caixa((1.56, .56, .04), "B8B0A2", "liso", .01, em=(-.6, 1.95, .9))
    return m


def quintal():
    """Lado de fora: fachada com a janela; calcada; origem no pe da parede, rua para -Y."""
    m = Malha(); w = "8E6A56"; m.caixa((3, .2, 5), w, "tijolo", .01, em=(-2.1, .1, 0)); m.caixa((3, .2, 5), w, "tijolo", .01, em=(2.1, .1, 0)); m.caixa((1.2, .2, 2.0), w, "tijolo", .01, em=(0, .1, 0)); m.caixa((1.2, .2, 1.7), w, "tijolo", .01, em=(0, .1, 3.3)); m.caixa((1.2, .02, 1.3), "FFD9A0", "luz", .005, em=(0, .35, 2.0))
    for x, z, a, b in ((0, 1.92, 1.4, .09), (0, 3.28, 1.4, .09), (-.62, 1.95, .09, 1.4), (.62, 1.95, .09, 1.4)): m.caixa((a, .3, b), "D0C8B8", b=.015, em=(x, .05, z))
    for i in range(12): [m.caixa((.58, .58, .04), ("8E887C", "969084", "868074")[(i + j) % 3], "liso", .01, em=(-3.3 + i * .6, -.4 - j * .6, -.04)) for j in range(5)]
    m.caixa((9, 4, .02), "4A4A4E", b=.005, em=(0, -5.2, -.05)); m.torno([(0, .22), (.02, .24), (.7, .27), (.74, .28), (.76, .2)], "4A5A52", "metal", em=(-1.5, -.5, 0), seg=20)
    for s in (-1, 1): m.torno([(0, .2), (.3, .26), (.32, .22)], "7A4A34", em=(s * 1.9, -.45, 0), seg=16); m.bola((.38, .38, .42), "2E4A34", "folha", em=(s * 1.9, -.45, .66), seg=16, an=10, ruido=.09)
    return m


def caixa_papelao(a=2.05, b=1.72, h=.34):
    m = Malha(); c = "A07C50"; m.caixa((a, b, .02), c, b=.005, em=(0, 0, -.02))
    for s in (-1, 1):
        m.caixa((a, .02, h), c, b=.005, em=(0, s * b / 2, -.02)); m.caixa((.02, b, h), c, b=.005, em=(s * a / 2, 0, -.02))
        m.caixa((a, .02, .14), "B08A5C", b=.005, R=girar("X", -s * 168), em=(0, s * b / 2, h - .02)); m.caixa((.02, b, .14), "B08A5C", b=.005, R=girar("Y", s * 168), em=(s * a / 2, 0, h - .02))
    return m


def salao():
    """Festa: mesas compridas, faixa, luzes. Origem no centro."""
    m = Malha()
    for i in range(18): m.caixa((.98, 20, .02), "7A5E44" if i % 2 else "70553E", "liso", .005, em=(-8.5 + i, 0, -.02))
    m.caixa((18, .2, 6), "6A5A54", b=.02, em=(0, 10, 0)); [m.caixa((.2, 20, 6), "62544E", b=.02, em=(s * 9, 0, 0)) for s in (-1, 1)]
    for x in (-4.5, -1.5, 1.5, 4.5):
        m.caixa((1.0, 13, .06), "CFC8B8", b=.02, em=(x, 1, .74)); m.caixa((.98, 12.9, .3), "BEB6A6", b=.02, em=(x, 1, .46))
        for i in range(20): y = -5 + i * .64; [m.torno([(0, .07), (.02, .13), (.015, .02)], "E8E4DA", "liso", em=(x + s * .32, y, .8), seg=14) for s in (-1, 1)]; m.caixa((.1, .1, .16), ("7A2E28", "3E5A3A")[i % 2], b=.02, em=(x, y, .8))
    m.caixa((9, .06, 1.5), "7A2A26", b=.02, em=(0, 9.8, 3.6)); 
    for j in range(5):
        for i in range(22): x = -8.6 + i * .82; y = -6 + j * 3.6; m.bola(.05, "FFE0A0", "luz", em=(x, y, 4.6 - .5 * math.sin((i % 6) / 5 * math.pi)), seg=6, an=4)
    for s in (-1, 1): [m.aneis([(.4 + i * .5, 1.0 - .18 * i, 1.0 - .18 * i), (1.3 + i * .5, .05, .05)], "2E4A34", "folha", em=(s * 7.6, 8.4, 0), seg=30, onda=(.10, 11)) for i in range(5)]
    return m
