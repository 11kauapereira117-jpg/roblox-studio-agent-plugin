"""FESTA 3: virada do ano na praca, boca gigante de beijo, quadros engracados na parede, relogio da torre, fogos, calendario que vira."""
from cenarios3 import *; import arraial2, lugar2
GENTE.update(JULIAC=("JANA", dict(pele="F2C7A6", cabelo="6E3A1C", blusa="E0559A", calca="FFF1E0", tenis="FFD23F")), GULA=("DUDU", dict(pele="E9B58F", cabelo="3A2016", blusa="F2B632", calca="33456B", tenis="E4483E")), DONA=("JANA", dict(pele="E8B894", cabelo="B9B2C6", blusa="F08A2C", calca="3F78C9", tenis="FFFFFF")))
BICO = dict(abre=0, sorri=.1, larg=.35, bico=1, palpE=1, palpD=1, baixoE=.1, baixoD=.1, sobE=.75, sobD=.75, angE=.5, angD=.5, corado=1.)
def foto_mat(n):
    k = "ft_" + n
    if k not in MAT:
        m = bpy.data.materials.new(k); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = no_(t, "ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{os.path.dirname(os.path.abspath(__file__))}/base/quadros/{n}.png"); t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22; b.inputs["Roughness"].default_value = .6; MAT[k] = m
    return MAT[k]
def quadro_(n, x, y, z, h=.6, giro=0, tomba=0, moldura=True):                # n: caramelo susto sextou chinelo bilete pave ; frente para -y
    l = h * (760 / 600 if n == "bilete" else 600 / 760); A = RZ_(giro) @ RY_(tomba); o = np.array([x, y, z], float); a0 = set(bpy.data.objects)
    me = bpy.data.meshes.new("qd"); me.from_pydata([(-l / 2, -.03, -h / 2), (l / 2, -.03, -h / 2), (l / 2, -.03, h / 2), (-l / 2, -.03, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="u"); [setattr(u.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(foto_mat(n)); ob = bpy.data.objects.new("qd", me); bpy.context.collection.objects.link(ob)
    if moldura:
        b = h * .075; c, c2 = "E3A93A", "F6CF6A"
        for s in (-1, 1): caixa("qm", (s * (l / 2 + b / 2), -.03, 0), (b, .07, h + 2 * b), c, "plast2", b * .3); caixa("qm", (0, -.03, s * (h / 2 + b / 2)), (l + 2 * b, .07, b), c, "plast2", b * .3); caixa("qm", (s * (l / 2 + b * .12), -.055, 0), (b * .25, .05, h + b * .3), c2, "plast2", b * .08); caixa("qm", (0, -.055, s * (h / 2 + b * .12)), (l + b * .3, .05, b * .25), c2, "plast2", b * .08); [bola("qc", (s * (l / 2 + b / 2), -.05, k * (h / 2 + b / 2)), (b * .75, .05, b * .75), c2, "plast2", 14) for k in (-1, 1)]
    else: [bola("qf", (s * l * .44, -.045, h * .42), (h * .035, .015, h * .035), "E4483E", "plast2", 10) for s in (-1, 1)]
    for q in [q for q in bpy.data.objects if q not in a0]:
        v = np.array([(q.matrix_world @ w.co)[:] for w in q.data.vertices]) @ A.T + o; q.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); q.data.update()
def cavalete(n, x, y, h=.8, giro=0, z=.55):
    quadro_(n, x, y, z + h / 2, h, giro); A = RZ_(giro); W = lambda a, b, c: tuple(A @ np.array([a, b, c]) + [x, y, 0]); [tubo("cv", [W(s * .28, -.02, 0), W(s * .06, .06, z + h * 1.25)], .022, "8A5230", "madeira") for s in (-1, 1)]; tubo("cv", [W(0, .45, 0), W(0, .08, z + h * 1.2)], .02, "8A5230", "madeira"); tubo("cv", [W(-.30, -.05, z - .06), W(.30, -.05, z - .06)], .024, "A4653A", "madeira")
class Beico:                                                                 # boca gigante de beijo do Cobrador; origem no centro da boca, frente para -y
    def __init__(s, cor="E8386F"):
        def fn():
            n, k = 72, 20; a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []
            for q in a:
                cima = np.sin(q) > 0; cup = .035 * np.exp(-((q - np.pi / 2) / .28) ** 2); R = np.array([.33 * np.cos(q), .235 * np.sin(q) - cup]); gr = (.155 if cima else .185) * (.62 + .38 * abs(np.sin(q)) ** .7) * (1 + .045 * np.cos(q * 16)); d = np.array([np.cos(q) * .8, np.sin(q)]); d /= np.linalg.norm(d)
                for p in np.linspace(0, 2 * np.pi, k, endpoint=False): c = gr * np.cos(p); V.append((R[0] + d[0] * c, -.10 - gr * 1.15 * np.sin(p) if np.sin(p) > 0 else -.10 - gr * .6 * np.sin(p), R[1] + d[1] * c))
            objeto("lb", np.array(V), [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)], MAT["plastico"], hx(cor)); bola("lbf", (0, .02, 0), (.32, .07, .23), "2A0716", "plastico", 26); caixa("lbd", (0, -.06, .13), (.30, .05, .10), "FFF6E0", "plastico", .02); bola("lbl", (0, -.03, -.13), (.17, .07, .08), "F2657F", "plastico", 18)
        s.m = Move(fn)
    def some(s): s.m.poe((0, 0, -90), None, False)
def beija(C, B, alvo, g, incl=25., dist=0., sq=(1, 1, 1), lado=(0, 0), esc=None, **k):   # Cobrador com os pes no chao e o bico a "dist" do alvo
    y0 = -.78; i = np.radians(incl); esc = esc or alvo[2] / (1.86 * np.cos(i) + y0 * np.sin(i)); A = RZ_(g) @ RX_(incl) * esc; fr = RZ_(g) @ np.array([0, -1., 0]); lt = RZ_(g) @ np.array([1., 0, 0]); ponta = np.asarray(alvo, float) - fr * dist + lt * lado[0] + [0, 0, lado[1]]; o = ponta - A @ np.array([0, y0, 1.86]); R = C.poe(o, g, esc, incl, boca="none", **k); B.m.poe(R["W"]((0, -.50, 1.86)), R["A"] @ np.diag(np.asarray(sq, float) * 1.12)); return R
class Bico_:                                                                 # biquinho do Teo
    def __init__(s): s.m = Move(lambda: [bola("bk", (0, -.012, z), (.030, .030, r), "D9566A", "plastico", 18) for z, r in ((.012, .015), (-.013, .017))])
    def poe(s, at, k=1., ver=True): s.m.poe(at.c.T["cabeca"] + at.c.R["cabeca"] @ np.array([0, -.128, .066]), at.c.R["cabeca"] * k, ver)
def boca_de(at): return at.c.T["cabeca"] + at.c.R["cabeca"] @ np.array([0, -.150, .066])
def torre(x, y, r=1.0, z=4.3):                                               # torre com relogio gigante; devolve ponteiros
    emite("mostr", "FFF3CC", .85); caixa("to", (x, y, z / 2 - .5), (r * 2.0, r * 1.5, z + .6), "E9785F", "reboco", .03); [caixa("tof", (x, y, q), (r * 2.18, r * 1.66, .16), "FFF1D6", "reboco", .03) for q in (1.2, z - r * 1.18)]; caixa("toc", (x, y, z), (r * 2.45, r * 1.7, r * 2.45), "D4503F", "reboco", .06); [caixa("tof", (x, y, z + s * r * 1.25), (r * 2.7, r * 1.95, .16), "FFD23F", "plast2", .03) for s in (-1, 1)]
    girado("tel", [(r * 1.65, z + r * 1.32), (r * 1.1, z + r * 1.8), (r * .35, z + r * 2.5), (.02, z + r * 2.9)], (x, y, 0), "2F8F9A", "plast2", 4); f = y - r * .87; bola("aro", (x, f, z), (r * 1.10, .10, r * 1.10), "FFC928", "plast2", 48); bola("most", (x, f - .06, z), (r * .97, .08, r * .97), "FFF6DC", "mostr", 48)
    for i in range(12):
        a = i * np.pi / 6; k = i % 3 == 0
        if k: texto("nm", str(i or 12), (x + np.sin(a) * r * .72, f - .16, z + np.cos(a) * r * .72), r * .34, "2B1B3A")
        else: caixa("tk", (x + np.sin(a) * r * .80, f - .15, z + np.cos(a) * r * .80), (r * .07, .03, r * .07), "2B1B3A", "plastico", .01)
    ph = Move(lambda: caixa("ph", (x, f - .19, z + r * .22), (r * .10, .03, r * .50), "2B1B3A", "plastico", .01), (x, f, z)); pm = Move(lambda: caixa("pm", (x, f - .23, z + r * .36), (r * .07, .03, r * .80), "E4483E", "plastico", .01), (x, f, z)); bola("pn", (x, f - .22, z), (r * .09, .05, r * .09), "FFC928", "plast2", 16)
    return lambda m: (ph.poe((0, 0, 0), RY_(m * .5)), pm.poe((0, 0, 0), RY_(m * 6)))         # m = minutos passados da meia-noite
class Fogos:
    def __init__(s, L):                                                      # L = [(x, y, z, raio, cor, nascimento)]
        s.L = L; s.M = []; r = np.random.default_rng(12)
        [emite("fg%d" % j, q[4], 7) for j, q in enumerate(L)]
        for j, (x, y, z, R, c, t0) in enumerate(L):
            d = r.normal(size=(34, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
            s.M.append((Move(lambda: [(tubo("fg", [q * .45, q * 1.0], [.006, .020], c, "fg%d" % j, 5, 5), bola("fgb", q * 1.02, .038, "FFFFFF", "fg%d" % j, 8)) for q in d]), Move(lambda: [bola("fgc", q * .62, .026, "FFFFFF", "fg%d" % ((j + 1) % len(L)), 6) for q in d[::-1]])))
    def vive(s, t, ver=True):
        for (x, y, z, R, c, t0), (a, b) in zip(s.L, s.M): u = ((t - t0) % 1.5) / 1.1; k = R * (1 - (1 - min(1, u)) ** 3); ok = ver and 0 < u < 1; f = 1 - max(0, (u - .7) / .3); a.poe((x, y, z - .3 * R * u * u), np.eye(3) * max(.001, k), ok and f > .35); b.poe((x, y, z - .4 * R * u * u), np.eye(3) * max(.001, k * 1.1), ok)
def praca():                                                                 # o mesmo arraial da serie, agora na virada do ano
    tx = arraial2.texto; arraial2.texto = lambda n, t, *a, **k: tx(n, "ANO NOVO" if "ARRAI" in t else t, *a[:1], a[1] * .82, *a[2:], **k); vive = arraial2.arraial(); arraial2.texto = tx; return vive, torre(.55, 4.7, 1.0, 4.4)
MES = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()
class Calend:                                                                # calendario gigante: folhas voam para a camera
    def __init__(s, x, y, z, e=1.):
        s.o = np.array([x, y, z], float); s.e = e; caixa("cb", (x, y + .03, z), (.80 * e, .04, .92 * e), "7A4A2E", "madeira", .02); [tubo("ce", [(x + k * .2 * e, y - .03, z + .42 * e), (x + k * .2 * e, y + .01, z + .50 * e)], .014, "C9CDD2") for k in (-1, 0, 1)]
        def fl(m): caixa("cf", (0, 0, 0), (.72 * e, .010, .82 * e), "FFFDF2", "papel", .003); caixa("cr", (0, -.008, .28 * e), (.72 * e, .008, .26 * e), "E4483E", "papel", .002); texto("cm", m, (0, -.014, .28 * e), .23 * e, "FFFFFF"); [caixa("cd", ((c - 3) * .092 * e, -.008, (.06 - l * .10) * e), (.055 * e, .005, .055 * e), "E4483E" if c == 0 else "8C95A8", "papel", .001) for c in range(7) for l in range(4)]
        s.F = [Move(lambda m=m: fl(m)) for m in MES]
    def poe(s, t, t0, d):                                                    # vira os 12 meses entre t0 e t0+d
        for i, m in enumerate(s.F):
            u = (t - t0) / d * 11.2 - i; o = s.o + [0, -.012 - .001 * (11 - i), 0]
            if i == 11 or u < 1: v = 0 if i == 11 else max(0, u); m.poe(o + np.array([0, -.25, .10]) * v, RX_(-42 * v), i < 11 and u > -1.5 or i == 11)
            else: w = (u - 1) / 3.6; m.poe(o + np.array([(-1) ** i * 1.15 * w, -.25 - .95 * w, .1 + .55 * w - 1.9 * w * w]), RZ_(50 * w * (-1) ** i) @ RX_(-42 - 170 * w) @ RY_(60 * w) * (1 - .45 * w), w < 1)

GENTE.update(PREF=("SEUPAULO", dict(pele="E8AC84", cabelo="C9C6BF", blusa="2B3F78", calca="26304F", tenis="1D1A22")))                # o prefeito, personagem fixo da serie
