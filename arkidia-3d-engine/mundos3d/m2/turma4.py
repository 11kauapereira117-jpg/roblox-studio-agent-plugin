"""TURMA 4: figurantes leves e reutilizaveis. O mesmo esqueleto dos atores, malha 5x menor, um corpo por pessoa, tres rostos prontos (normal, fala, susto).
T = Turma(n, sem=EPISODIO, evita=[...]) sorteia gente sem repetir par parecido; T.g[i].ato(t0).anda/para/conversa/celular/acena/aponta/foge (um ato por plano; sem ato = some); T.vive(t). Vale so para figurante: personagem da historia usa Ator."""
from cidade4 import *
import bloco2 as B2, gente2 as G2
from rosto2 import Rosto, vetor
PELE = ["F6D3B8", "EBBE9A", "D9A27C", "B97B50", "8E5A3A", "6A402A", "4E2E20"]; CAB = ["1B1210", "3A2016", "6E3A1C", "B5481E", "D9A034", "C9C6BF", "2A1A3A", "E06A9A"]
ROUPA = ["E4483E", "18A999", "3D6FD6", "FFC928", "FF8A1F", "8E5BD0", "F06A98", "5FB548", "F4EFE4", "2B3F78", "59B5AE", "B4572E"]; BAIXO = ["33456B", "4A4038", "7A5A3C", "F2EDE0", "2E6E68", "5B4A8A", "8A3F3A", "4F7FB8"]
PENTE = ("curto", "careca", "power", "longo", "coque", "chanel", "rabo", "moicano"); CHAPEU = (None, None, None, "gorro", "palha", "bone_", "laco", "fone", "chef", "flor")
def corpo_leve(base, cor):
    vf, cf, ff = B2.FICHA[base], B2.caixa, B2.fio; B2.FICHA[base] = {**vf, **cor}
    def cx(a, b, z0, z1, x, y, r=.012, n=64, m=14, e=14, incl=None): return cf(a, b, z0, z1, x, y, r, max(20, int(n * .42) // 4 * 4), max(4, int(m * .42)), e)
    B2.caixa = cx
    try: return B2.constroi(base)
    finally: B2.FICHA[base] = vf; B2.caixa = cf
def esf(c, r, k=14): a = np.linspace(.05, np.pi - .05, k // 2 + 2); r = np.ones(3) * r; return loft(np.c_[a * 0, a * 0, -r[2] * np.cos(a)] + np.asarray(c, float), r[0] * np.sin(a), r[1] * np.sin(a), (np.array([1., 0, 0]), np.array([0, 1., 0])), k, 2)
def cabelo(R, tipo, chap, cor, c2):                                          # pecas (v, f, material, cor) em volta da cabeca
    O = []; add = lambda vf, m, c: O.append((vf[0], vf[1], m, hx(c))); H = "cabelo"
    def touca(fr, la, tr, e=.014, alto=1.24): bd = lambda a: fr * np.clip(np.cos(a), 0, 1) ** .7 + la * (1 - np.abs(np.cos(a))) + tr * np.clip(-np.cos(a), 0, 1); v, F, _ = R.casca(e, bd, 40, 14, alto=alto); add((v, F), H, cor)
    if tipo == "careca": bd = lambda a: .052 - .10 * np.clip(-np.cos(a), 0, 1); [add(esf((g * R.A * .99, .045, -.005), (.020, .080, .055)), H, cor) for g in (-1, 1)]; add(esf((0, R.B * .98, -.01), (.105, .020, .055)), H, cor)
    elif tipo == "power": touca(.080, .0, -.09, .02); add(esf((0, .030, .075), (.205, .175, .150), 26), H, cor); [add(esf((g * .150, .035, .0), (.060, .11, .10)), H, cor) for g in (-1, 1)]
    elif tipo == "longo": touca(.085, -.02, -.12, .018); add(esf((0, .115, -.06), (.135, .045, .165), 20), H, cor); [add(esf((g * .125, .035, -.07), (.030, .075, .135)), H, cor) for g in (-1, 1)]
    elif tipo == "coque": touca(.088, .01, -.08, .013); add(esf((0, .05, .20), (.070, .070, .062), 18), H, cor); add(esf((0, .045, .155), (.045, .045, .02)), "malha", c2)
    elif tipo == "chanel": touca(.060, -.075, -.10, .022); [add(esf((g * .118, -.02, -.055), (.032, .085, .075)), H, cor) for g in (-1, 1)]
    elif tipo == "rabo": touca(.090, .02, -.07, .012); add(esf((0, .165, .05), (.045, .055, .050)), H, cor); add(esf((0, .195, -.03), (.040, .040, .100)), H, cor); add(esf((0, .140, .062), (.030, .025, .030)), "malha", c2)
    elif tipo == "moicano": touca(.10, .055, -.05, .006, 1.12); [add(esf((0, y, z), (.030, .045, .055)), H, cor) for y, z in ((-.08, .155), (-.02, .180), (.05, .175), (.10, .135))]
    else: touca(.082, .012, -.075, .016)
    if chap == "gorro": bd = lambda a: .070 + 0 * a; v, F, _ = R.casca(.024, bd, 40, 12, alto=1.42); add((v, F), "malha", c2); a = np.linspace(0, 6.283, 30); add(esf((0, 0, .205), .036), "malha", "F6F4EC")
    if chap in ("bone_", "chef"): bd = lambda a: .078 + 0 * a; v, F, _ = R.casca(.022, bd, 40, 12, alto=1.34 if chap == "bone_" else 1.1); add((v, F), "malha", c2 if chap == "bone_" else "FFFFFF")
    if chap == "bone_": add(B2.caixa(.19, .13, .070, .084, 0, -.165, .006, 28, 4), "malha", c2)
    if chap == "chef": [add(esf((.085 * np.cos(a), .085 * np.sin(a), .20), .075), "malha", "FFFFFF") for a in np.arange(0, 6.2, 1.05)]; add(esf((0, 0, .235), .085), "malha", "FFFFFF")
    if chap == "palha": add(loft(np.array([[0, 0, z] for z in (.085, .092, .100, .150, .195, .205)]), np.array([.235, .245, .150, .142, .125, .06]), np.array([.225, .235, .145, .138, .120, .055]), (np.array([1., 0, 0]), np.array([0, 1., 0])), 34, 2.2), "malha", "E9C77B"); add(loft(np.array([[0, 0, z] for z in (.100, .128)]), np.array([.153, .150]), np.array([.148, .145]), (np.array([1., 0, 0]), np.array([0, 1., 0])), 34, 2.2), "malha", c2)
    if chap == "laco": [add(esf((.07 + g * .045, -.02, .165), (.045, .022, .034)), "malha", c2) for g in (-1, 1)]; add(esf((.07, -.025, .165), .018), "malha", "FFFFFF")
    if chap == "flor": [add(esf((.105 + .024 * np.cos(a), -.06, .10 + .024 * np.sin(a)), .017), "malha", c2) for a in np.arange(0, 6.2, 1.25)]; add(esf((.105, -.072, .10), .013), "malha", "FFC928")
    if chap == "fone": a = np.linspace(0, np.pi, 18); add(G2.fio(np.c_[.150 * np.cos(a), a * 0 + .01, .02 + .150 * np.sin(a)], [.010, .010], 18, 8, 1), "malha", c2); [add(esf((g * .150, .01, .0), (.022, .042, .046)), "malha", c2) for g in (-1, 1)]
    return O
class Malha:                                                                 # uma malha so, varias cores e materiais, pontos trocados por quadro
    def __init__(s, n, P):                                                   # P = [(v, f, material, cor)]
        V = np.concatenate([p[0] for p in P]); k = 0; F, M, C, ms = [], [], [], list(dict.fromkeys(p[2] for p in P))
        for v, f, m, c in P: F += [tuple(dict.fromkeys(int(i) + k for i in q)) for q in np.asarray(f)]; M += [ms.index(m)] * len(f); C.append(np.broadcast_to(np.asarray(c, float), (len(v), 3))); k += len(v)
        me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], F); s.o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(s.o); [me.materials.append(MAT[m] if m in MAT else olho_mat(m[5:])) for m in ms]; me.polygons.foreach_set("material_index", np.array(M, np.int32)[:len(me.polygons)]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); pinta(s.o, V, np.concatenate(C)); s.v = V
        try: me.set_sharp_from_angle(angle=.9)
        except Exception: pass
        me.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
    def poe(s, z, ver=True):
        if E2.ADIANTE[0]: E2.FUTURO[s.o.name] = z if ver else None; return
        s.o.hide_render = not ver
        if not ver: return
        me = s.o.data; me.vertices.foreach_set("co", z.astype(np.float32).ravel()); f = E2.FUTURO.get(s.o.name); me.attributes["velocity"].data.foreach_set("vector", (((f - z) * 48) if f is not None else z * 0).astype(np.float32).ravel()); me.update()
CARAS = dict(normal="leve", fala=("riso", dict(abre=.45)), susto="susto")
class Figurante:
    def __init__(s, i, d):
        s.d = d; b = d["base"]; cor = dict(pele=d["pele"], cabelo=d["cab"], blusa=d["blusa"], calca=d["calca"], tenis=d["tenis"]); f, J, P = corpo_leve(b, cor); f["bone"] = 0; P = [p for p in P if p["nome"][:3] not in ("cad", "bic")]; s.c = __import__("corpo2").Corpo(f, J, P); s.k = d["alt"]; s.J = J["cabeca"]
        s.corpo = Malha(f"fg{i}", [(p["v"], p["f"], p["mat"], p["cor"]) for p in P]); R = Rosto(dict(f, oculos=d["oculos"])); s.cx = R.cx; s.rosto = {}
        fx = cabelo(R, d["pente"], d["chapeu"], d["cab"], d["cor2"]); R._fx = []; oc = []
        if d["oculos"]: R2_ = Rosto(dict(f, oculos=d["oculos"], cab_tipo="careca")); oc = [(v, F, "plastico", c) for n, v, F, m, c, k in R2_.fixas() if n in ("aro", "haste", "ponte")]
        nt = 150; col = np.arange(0, nt, 3); lin = np.r_[np.arange(0, 109, 3), 109]; ix = (lin[:, None] * nt + col).ravel(); a_, b_ = len(col), len(lin); fc = [(p * a_ + q, p * a_ + (q + 1) % a_, (p + 1) * a_ + (q + 1) % a_, (p + 1) * a_ + q) for p in range(b_ - 1) for q in range(a_)]
        for n, e in CARAS.items():
            L = []
            for p in R.pecas(vetor(e)):
                v, F, m, c = p["v"] - s.cx, p["f"], p["mat"], p["cor"]
                if p["nome"] == "cabeca": v, F, c = v[ix], fc, np.asarray(c)[ix]
                L.append((v, F, "olho_" + f["iris"] if m == "olho" else m, c))
            s.rosto[n] = Malha(f"fg{i}{n}", L + [(v, F, m, c) for v, F, m, c in fx + oc])
        s.atos = []; s.i = i
    def ato(s, t0=-9): a = Ato(s, t0); s.atos.append(a); s.atos.sort(key=lambda z: z.t0); return a      # novo papel a partir de t0 (um por plano)
class Ato:
    def __init__(s, g, t0): s.t0, s.k, s.p = t0, g.k, Papel(g.d["base"], g.i * 1.7 + max(t0, 0), 1.2); s.exp = [(-9, "normal")]; s.extra = None; s.na_mao = []; s.fala_ = False; s.p.fica(0, 0); s.desl = None
    # ---- o que cada um esta fazendo (x, y em metros do mundo; g = 0 olha para a camera)
    def para(s, x, y, g=0, **a): s.p.fica(x / s.k, y / s.k, g, .11); a and s.p.em(0, **a); a_ = np.radians(g); s.p.k["olhar"] = [(0, (x / s.k + 3 * np.sin(a_), y / s.k - 3 * np.cos(a_), .95))]; return s
    def anda(s, a, b, vel=.75, t0=0., passada=.33):                          # vai de a ate b em linha, pe plantado, e recomeca de a
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); g = np.degrees(np.arctan2(d[0], -d[1])); s.para(*a, g); k = s.k; f = lambda t: (a + d / L * vel * (t + t0)) / k; s.p.corre(-9, 1e3, f, passada, "anda"); s.p.k["olhar"] = [(0, lambda t: np.r_[f(t) + d / L * 3 / k, .95])]; return s
    def foge(s, t0, a, b, vel=2.3): s.p.corre(t0, 1e3, lambda t, a=np.asarray(a, float), d=un(np.asarray(b, float) - a): (a + d * vel * max(0, t - t0)) / s.k, .46, "corre"); s.exp.append((t0, "susto")); s.p.em(t0 - .1, olhar=tuple(np.r_[np.asarray(b, float) / s.k, .9])); return s
    def conversa(s, x, y, g, sem=0.):                                         # maos que explicam, boca que abre e fecha
        s.para(x, y, g); s.fala_ = True
        for i in range(24): t = i * .7 + sem; l, m = ("E", "D") if i % 2 else ("D", "E"); s.p.em(t, dur=.28, **{"mao" + l: ("p", (.05, -.24, -.04 + .10 * np.sin(i * 2.1)), ((0, -1, .3), (0, 0, 1))), "mao" + m: ("p", (.05, -.06, -.29), None), "inclina": (3 * np.sin(i * 1.7), 0, 5 * np.sin(i * 2.3))})
        return s
    def celular(s, x, y, g): s.para(x, y, g, maoD=("p", (-.09, -.23, -.10), ((-.2, -1, .4), (-.6, 0, .8))), dedosD=(.6, .6, .6, .4), inclina=(20, 0, 0)); s.segura(lambda: caixa("cel", (0, 0, 0), (.055, .014, .105), "23252B", "c_brilho", .008), "D", (0, -.02, .03)); return s
    def acena(s, x, y, g, sem=0.):
        s.para(x, y, g, maoE=("p", (.12, -.06, .23), None), dedosE=(0, 0, 0, 0), abreE=1); s.extra = lambda q, t: q["maoE"][1].append((1., "p", (.09 * np.sin(t * 8 + sem), 0, 0))) ; return s
    def aponta(s, t0, alvo, l="D"): s.exp.append((t0, "susto")); s.p.em(t0, dur=.16, **{"mao" + l: ("p", (.05, -.24, .16), None), "dedos" + l: (0, 1, 1, .8), "olhar": tuple(np.asarray(alvo, float) / s.k), "bacia": (-6, 0, 0)}); return s
    def segura(s, fn, l="D", d=(0, 0, 0)): s.na_mao.append((Move(fn), l, np.asarray(d, float))); return s
    def cara(s, *K): s.exp += list(K); return s                                # (t, "normal" | "fala" | "susto")
def vive_fig(s, t):                                                          # quem nao tem papel neste instante some
    L = [a for a in s.atos if t >= a.t0 - 1e-6]; A = L[-1] if L else None; ver = A is not None and A.p is not None; k = s.k
    for a in s.atos:
        if a is not A or not ver: [m.poe((0, 0, 0), None, False) for m, *_ in a.na_mao]
    if not ver: s.corpo.poe(s.corpo.v, False); [m.poe(m.v, False) for m in s.rosto.values()]; return
    q, _ = A.p.pose(t); A.extra and A.extra(q, t); s.c.pose(q); o = np.zeros(3) if A.desl is None else np.asarray(A.desl(t), float); s.corpo.poe(np.concatenate([s.c.pele(p) for p in s.c.P]) * k + o); H = s.c.G[__import__("gente2").I["cabeca"]]; e = max((z for z in A.exp if t >= z[0]), key=lambda z: z[0])[1]
    if e == "normal" and A.fala_ and np.sin(t * 13 + A.p.sem) + .6 * np.sin(t * 7.3 + A.p.sem) > .1: e = "fala"
    for n, m in s.rosto.items(): m.poe(((m.v + s.cx + s.J) @ H[:, :3].T + H[:, 3]) * k + o if n == e else m.v, n == e)
    for m, l, d in A.na_mao: m.poe((s.c.T["mao" + l] + s.c.M["mao" + l] @ np.array([0, 0, -.06])) * k + d + o, k * np.eye(3))
class Turma:
    def __init__(s, n, sem=1, evita=()):                                     # evita = cores de blusa dos personagens principais
        r = np.random.default_rng(sem); D = []
        while len(D) < n:
            d = dict(base=("JANA", "DUDU", "SEUPAULO", "JANA")[r.integers(4)], pele=PELE[r.integers(7)], cab=CAB[r.integers(8)], blusa=ROUPA[r.integers(12)], calca=BAIXO[r.integers(8)], tenis=["F4F2EA", "33303C", "E4483E", "FFC928"][r.integers(4)], pente=PENTE[r.integers(8)], chapeu=CHAPEU[r.integers(10)], cor2=ROUPA[r.integers(12)], oculos=[None, None, None, "2B2F3A", "E4483E"][r.integers(5)], alt=float(r.uniform(.90, 1.13)))
            if d["blusa"] in evita or d["cab"] == "E06A9A" and r.uniform() < .6: continue
            if any(sum(d[k] == e[k] for k in ("blusa", "cab", "pele", "pente", "base", "chapeu")) >= 3 or d["chapeu"] and d["chapeu"] == e["chapeu"] and (d["chapeu"] in ("chef", "palha", "fone") or n < 12) or d["blusa"] == e["blusa"] and (d["pente"] == e["pente"] or d["pele"] == e["pele"]) for e in D): continue      # sem gemeos
            D.append(d)
        s.g = [Figurante(i, d) for i, d in enumerate(D)]
    def vive(s, t): [vive_fig(g, t) for g in s.g]
