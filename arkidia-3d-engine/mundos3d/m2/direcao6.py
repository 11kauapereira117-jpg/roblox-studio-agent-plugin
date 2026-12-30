"""DIRECAO 6: planos escritos como lista, reutilizavel em qualquer episodio. Cada bloco = um lugar (8 s) desenhado sozinho.
PLANO = dict(a=segundo em que comeca, cam=(az, el, dist, mm, alvo[, dz]), quem={"T": A(x, y, g, ...)}, cola=(...), frente=(obj, lado, alto, dist), faz=fn(S, u, w))
A(...): mov = movimento pronto (ual4) ou None (Papel, pe plantado); cara = [(s, rosto)]; gesto = [(s, "E"|"D"|"ED", nome de GESTO)]; pulso = [s] corpo antecipa, amassa, estica e assenta; olha = "cam", nome de outro ou ponto; pose = fn(q, u, S) por cima de tudo."""
from macio6 import *
GESTO = dict(baixo=(.05, -.03, -.27), cabeca=(-.07, -.12, .24), abre=(.21, -.10, .10), alto=(.07, -.06, .27), peito=(-.11, -.21, -.06), rosto=(-.10, -.22, .10), frente=(.0, -.27, .02), quadril=(.09, -.05, -.17), aponta=(.02, -.26, .08), tchau=(.14, -.10, .22), forca=(.04, -.20, -.12), tras=(.08, .16, -.18))
ROSTO6 = dict(grude=dict(abre=.30, sorri=1.15, larg=1.75, dentes=2.2, lingua=0, palpE=-.10, palpD=-.10, sobE=.75, sobD=.75, arco=1, pupila=.72), grudefecha=dict(sorri=1.1, larg=1.7, palpE=.05, palpD=.05, sobE=.6, sobD=.6, arco=1), grita=dict(abre=1.25, larg=1.7, sorri=-.1, bico=.1, palpE=.35, palpD=.35, sobE=.2, sobD=.2, angE=-.5, angD=-.5, dentes=1.2, lingua=1), berra=dict(abre=1.7, larg=1.45, sorri=-.75, palpE=.30, palpD=.30, tiltE=-.3, tiltD=-.3, baixoE=.3, baixoD=.3, sobE=-.5, sobD=-.5, angE=-1.1, angD=-1.1, arco=.2, dentes=1.2, lingua=1), aperta=dict(abre=.22, larg=1.5, sorri=-.5, dentes=2.2, palpE=.45, palpD=.45, baixoE=.3, baixoD=.3, sobE=.1, sobD=.1, angE=.9, angD=.9), beijo=dict(abre=0, sorri=.1, larg=.35, bico=1, palpE=1, palpD=1, sobE=.75, sobD=.75, angE=.4, angD=.4), terno=dict(sorri=.7, larg=1.05, palpE=.22, palpD=.22, sobE=.35, sobD=.35, angE=.8, angD=.8, arco=.4, pupila=1.15), oco=dict(sorri=.9, larg=1.5, palpE=-.1, palpD=-.1, pupila=.5, sobE=.6, sobD=.6))
rosto2.RX.update(ROSTO6)
def A(x, y, g=0., mov=None, ritmo=1., fase=0., cara=(), gesto=(), pulso=(), olha="cam", pose=None, z=None, fala=0, vive=1.): return dict(locals())
def mola6(u, L):                                                             # -1 encolhe antes, + estica, passa do ponto e volta
    v = 0.
    for t0 in L:
        d = u - t0
        if -.17 < d <= 0: v -= np.sin(np.pi * (d + .17) / .34) ** 2 * 1.
        elif 0 < d < 1.1: v += np.exp(-d * 5.2) * (-np.cos(d * 19) if d < .083 else np.sin((d - .083) * 19 + .0) * 1. if d < .25 else np.sin((d - .083) * 19))
    return v
class Palco:
    def __init__(s, PL, fim, elenco, U, D, chao=CHAO):
        s.PL = sorted(PL, key=lambda p: p["a"]); s.fim = fim; s.el = elenco; s.U = U; s.chao = chao; s.goma = Goma(); s.t = 0.; s.F = {}
        for i, p in enumerate(s.PL):
            for n, a in p["quem"].items():
                b = elenco[n]; k = b.k; P = Papel("SEUPAULO" if k > 1 else "TEO", 1.3 * i + len(n) + ord(n[0]), 1.3 * a["vive"]).fica(a["x"] / k, a["y"] / k, a["g"], .10); P.alt = .93 if b.c.J["cabeca"][2] < .87 else 1.0; ca = list(a["cara"]) or [(0, "leve")]; P.k["cara"] = [(-3, ca[0][1])] + ca[1:]; P.k["olhar"] = [(-3, s.olho(p, a, k))]
                for t0, l, g in a["gesto"]:
                    for m in l:
                        if t0 <= 0: P.k["mao" + m] = [(0, ("p", GESTO[g], None))]
                        else: P.k["mao" + m].append((t0, ("p", GESTO[g], None)))
                        P.k["dedos" + m] = [(0, dict(aponta=(0, 1, 1, .9), forca=(.9,) * 4, abre=(0, 0, 0, 0), cabeca=(.1, .1, .1, .1), alto=(0, 0, 0, 0), tchau=(0, 0, 0, 0)).get(g, (.3, .35, .4, .3)))]
                a["P"] = P; a["tr"] = Trilha(s.U, b.c, a["x"], a["y"], [(0, a["mov"], a["g"], a["ritmo"], a["fase"])], k) if a["mov"] else None
    def olho(s, p, a, k):
        o = a["olha"]
        if o == "cam": return lambda t: np.array(CAMP[0]) / k
        if isinstance(o, str): return lambda t: (lambda q, b: np.array([*(q["tr"].onde(max(t, 0)) if q["tr"] else (q["x"], q["y"])), 1.02 * b.k]) / k)(p["quem"][o], s.el[o])
        return (lambda t: np.asarray(o(t), float) / k) if callable(o) else tuple(np.asarray(o, float) / k)
    def lugar(s, n): a = s.p["quem"][n]; q = a["tr"].onde(s.u) if a["tr"] else (a["x"], a["y"]); return np.array([*q, s.chao(q[0])])
    def quadro(s, t):
        i = max([j for j, p in enumerate(s.PL) if t >= p["a"] - 1e-4] or [0]); p = s.p = s.PL[i]; u = s.u = max(0., t - p["a"]); d = s.d = (s.PL[i + 1]["a"] if i + 1 < len(s.PL) else s.fim) - p["a"]; w = u / d; s.t = t; s.i = i; s.q = {}; s.cam(p, u, w); ca = {}
        for n, b in s.el.items():
            if n not in p["quem"]: b.some(); continue
            a = p["quem"][n]; k = b.k; q, c = a["P"].pose(u)
            if a["tr"]:
                br = {x + l: q[x + l] for x in ("mao", "dirmix", "dedos", "cotov") for l in "ED"}; ol = np.array(q["cabeca"]); q = a["tr"].poe(q, u); q["cabeca"] = q["cabeca"] * .4 + ol * .8
                for t0, l, g in a["gesto"]:
                    if u >= t0 - .05: [(q.update({x + m: br[x + m] for x in ("mao", "dirmix", "dedos", "cotov")}), q.pop("dir" + m, None)) for m in l]
            else: desce(q, s.chao(a["x"]) / k)
            if a["z"] is not None: desce(q, a["z"] / k)
            e = mola6(u, a["pulso"]); q["esc"] = (1 - .10 * e, 1 - .10 * e, 1 + .17 * e); q["raiz"] = np.asarray(q["raiz"], float) + [0, 0, min(.0, .075 * e) + max(0, e) * .012]; q["peito"] = np.asarray(q["peito"], float) + [-9 * e, 0, 0]; q["cabeca"] = np.asarray(q["cabeca"], float) + [7 * mola6(u - .05, a["pulso"]), 0, 0]
            if a["fala"]: j = CH.index("abre"); c[j] = max(c[j], a["fala"] * max(0, np.sin(u * 17) + .5 * np.sin(u * 29 + 1)) * .5); c[CH.index("larg")] *= 1 - .12 * np.sin(u * 21)
            s.q[n] = q; ca[n] = c
        if p.get("cola"): s.gruda(p["cola"])
        for n in p["quem"]:                                                  # na ordem do plano: quem puxa vem antes de quem e puxado
            if p["quem"][n]["pose"]: r = p["quem"][n]["pose"](s.q[n], u, s); ca[n] = r if isinstance(r, list) else ca[n]
        for n in s.q: s.el[n].poe(s.q[n], ca[n])
        c = p.get("cola")
        if c: s.goma.poe(mao_de(s.el[c[0]], c[1]), mao_de(s.el[c[2]], c[3]), t, .062)
        else: s.goma.poe(0, 0, ver=False)
        p.get("faz") and p["faz"](s, u, w)
    def gruda(s, c):                                                         # (quem, mao, outro, mao, ponto ou fn(u), afasta ou fn(u))
        o = c[4](s.u) if callable(c[4]) else c[4]; f = c[5](s.u) if callable(c[5]) else c[5]; A_, B_ = s.lugar(c[0]), s.lugar(c[2]); e = B_ - A_; e[2] = 0; e = un(e); o = np.asarray(o, float); s.H = o
        pega(s.q[c[0]], c[1], o - e * (f / 2 + .075), s.el[c[0]].k); pega(s.q[c[2]], c[3], o + e * (f / 2 + .085), s.el[c[2]].k); s.q[c[0]]["dedos" + c[1]] = s.q[c[2]]["dedos" + c[3]] = (.75, .8, .85, .5)
    def cam(s, p, u, w):
        az, el, dist, mm, al, *dz = p["cam"]; zo, gi = (dz + [-.14, 5.])[:2] if dz else (-.14, 5.)
        if isinstance(al, str): n = al.rstrip("+-"); al = s.lugar(n) + [0, 0, 1.0 * s.el[n].k - (.30 * s.el[n].k if al[-1] == "-" else 0)]
        elif callable(al): al = al(u)
        al = np.asarray(al, float); z = 1 - (1 - w) ** 2; di = dist * (1 + zo * z); a, e = np.radians(az + gi * z), np.radians(el); o = al + di * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); o[2] = max(o[2], .05); CAMP[0] = tuple(o); [setattr(b, 'hide_render', o[2] > b.location[2] - .35 if b.location[2] > 1 else o[2] > 2.6) for b in bpy.data.objects if b.name.startswith('tt6')]; foca(o, al, mm, None, p.get("f", .9), p.get("tomba", 0)); f = p.get("frente"); s.luz_(o, al)
        for n, m in FRENTE.items(): m.poe(*f[1:], ver=True) if f and f[0] == n else m.poe(ver=False)
    def luz_(s, o, al):
        if not s.F: s.F = dict(k=luz("AREA", (0, 0, 3), (0, 0, 0), 60, "FFE3BE", 1.3), r=luz("AREA", (0, 0, 3), (0, 0, 0), 60, "FFB36B", .8)); [setattr(l, "visible_camera", False) for l in s.F.values()]
        from mathutils import Vector
        v = un((o - al) * [1, 1, 0] + [0, 1e-4, 0]); l = np.array([-v[1], v[0], 0]); F0 = FORCA6[0]
        for l_, p, f in ((s.F["k"], al + v * 1.7 - l * 1.3 + [0, 0, 1.7], F0), (s.F["r"], al - v * 1.6 + l * 1.5 + [0, 0, 1.5], F0 * FORCA6[1])): l_.location = p; l_.rotation_euler = (Vector(al) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); l_.data.energy = f
FORCA6 = [42, 1.5]; CAMP = [(0, -3, 1)]; FRENTE = {}
def frentes():                                                               # objetos borrados perto da lente
    FRENTE["folha"] = Frente(lambda: folhas("ff", (0, 0, 0), .12, 60, .10, ["6FAE45", "8CC64F", "5A9440"], .9, 3)); FRENTE["balao"] = Frente(lambda: (bola("fb", (0, 0, 0), (.09, .09, .11), "E5533D", "m_brilho", 24), tubo("fb", [(0, 0, -.11), (.01, 0, -.3)], .003, "FFF6E6", "m_fosco"))); FRENTE["flor"] = Frente(lambda: ([bola("fl", (.05 * np.cos(a), 0, .05 * np.sin(a)), .035, "FFC23F", "m_fosco", 14) for a in np.arange(0, 6.2, 1.05)], bola("fl", (0, -.02, 0), .03, "F2669F", "m_fosco", 14), tubo("fl", [(0, 0, 0), (0, 0, -.3)], .008, "5A9440", "m_fosco")))
    FRENTE["urso"] = Frente(lambda: (bola("fu", (0, 0, 0), .10, "C98B55", "m_fosco", 20), [bola("fu", (s * .075, 0, .08), .04, "C98B55", "m_fosco", 14) for s in (-1, 1)])); FRENTE["copo"] = Frente(lambda: girado("fc", [(.01, -.08), (.05, -.08), (.065, .08), (.055, .08), (.01, -.05)], (0, 0, 0), "5CC3D6", "m_brilho", 24)); FRENTE["bobe"] = Frente(lambda: bobe((0, 0, 0), .05, .16, "5CC3D6"))
def bobe(c, r, l, cor): return caixa("bb", c, (l, r * 2, r * 2), cor, "m_brilho", r * .8)
def fig6(T, U, k, t0, x, y, g, clip="Idle_Loop", ritmo=1., fase=0., susto=(), z=0.):       # figurante com movimento pronto que reage em cada instante de susto
    a = T.g[k].ato(t0).para(x, y); a.tr = Trilha(U, T.g[k].c, x, y, [(t0, clip, g, ritmo, fase)], T.g[k].k); a.fala_ = "Talking" in clip
    for q in susto: a.exp += [(q, "susto"), (q + .9, "fala")]
    a.exp.sort(key=lambda e: e[0]); z and setattr(a, "desl", lambda t: (0, 0, z)); return a
