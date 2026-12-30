"""BRINCA 6: padrao do PADRAO.md (30/12/2026): boneco de plastico macio, mao de bloco com polegar fixo, planos em lista, fundo desfocado, objetos com rosto, caramelo que corre, barraca, chuva.
Cena: P6 = Palco(D); P6.lugar(nome, origem, fn); planos = [(inicio_s, fn(t, u, i))]; tudo que nao for posto no quadro some sozinho. Coordenadas de cada plano sao locais ao lugar."""
import gc
from simples4 import *; import turma4 as T4
import simples4 as S4
HEAD = np.array([0, 0, .136])
rosto2.Rosto.bocao, rosto2.Rosto.fina = 1.30, .62                              # boca grande, sobrancelha fina (ordem do dono, 30/12/2026)
for _r in rosto2.RX.values(): _r.pop("treme", None)                            # pose segura, sem tremer
import atua2 as A2
if not hasattr(A2, "_d5"):                                                     # gesto rapido no comeco e suave no fim, sem mola nem vaivem
    A2._d5 = A2.d_; A2.d_ = lambda m, dur, t: 0. if t <= 0 else 1 - (1 - min(1., t / (1.9 * dur))) ** 3
def toy(n, r=.30, coat=.16, emi=0.):                                          # plastico brilhante de brinquedo
    m = liso(n, r, .5, emi); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .22; return m
def brilha(): [toy(n, r) for n, r in (("pele", .52), ("blusa", .46), ("calca", .48), ("malha", .48), ("tenis", .40), ("borracha", .42), ("cabelo", .42), ("bone", .46), ("plast2", .36), ("plastico", .36), ("metal6", .26))]; [liso(n, .75, .2) for n in ("reboco", "concreto", "pano")]; toy("madeira", .45, .15); toy("po6", .8, 0, .35); toy("luz6", .5, 0, 2.2); toy("agua6", .08, .8, .25)
FORA6 = ("dedo", "cad", "cord", "puxador", "num", "bolso")
def mao6(J, l):                                                                # mao de bloco arredondado, uma peca so, com polegar fixo; a mesma em todos os bonecos (ordem do dono, 30/12/2026)
    c = np.array([J["mao" + l][0], 0., J["mao" + l][2] - .056]); p0 = np.asarray(J["pola" + l], float); d = np.asarray(J["polb" + l], float) - p0; d = d / np.linalg.norm(d); p0 = p0 - d * .012; p1 = p0 + d * .078; n, m = 34, 26
    a, b = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(.02, np.pi - .02, m); D = np.array([(np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)) for v in b for u in a]); meia = np.array([.044, .064, .078])
    def dist(P):
        q = np.abs(P - c) - (meia - .034); cx = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - .034; t = np.clip((P - p0) @ d / .078, 0, 1); po = np.linalg.norm(P - p0 - t[..., None] * d, axis=-1) - .0265; k = .020; h = np.clip(.5 + .5 * (po - cx) / k, 0, 1); return po * (1 - h) + cx * h - k * h * (1 - h)
    R = np.linspace(.0, .20, 401); I_ = dist(c + D[:, None] * R[None, :, None]) < 0; r = R[400 - I_[:, ::-1].argmax(1)]; g = r.reshape(m, n)
    for _ in range(2): g = g * .5 + (np.roll(g, 1, 1) + np.roll(g, -1, 1) + np.r_[g[:1], g[:-1]] + np.r_[g[1:], g[-1:]]) * .125
    V = c + D * g.reshape(-1)[:, None]; F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)] + [(m * n, j, (j + 1) % n, (j + 1) % n) for j in range(n)] + [(m * n + 1, (m - 1) * n + (j + 1) % n, (m - 1) * n + j, (m - 1) * n + j) for j in range(n)]; return np.r_[V, [V[:n].mean(0), V[-n:].mean(0)]], F
def maos6(P, J):
    for p in P:
        if p["nome"][:4] == "maob": l = p["nome"][-1]; v, f = mao6(J, l); w = np.zeros((len(v), np.shape(p["w"])[1])); w[:, OI["mao" + l]] = 1; p.pop("tubo", None); p.update(v=v, f=f, w=w)
    return P
if not hasattr(T4, "_leve5"): T4._leve5 = T4.corpo_leve; T4.corpo_leve = lambda b, c: (lambda f, J, P: (f, J, maos6([dict(p) for p in P if not p["nome"].startswith("dedo")], J)))(*T4._leve5(b, c))
def bloco6(P):
    O = []
    for p in P:
        n = p["nome"]
        if n.startswith(FORA6): continue
        p = dict(p); p.pop("tubo", None); w = np.array(p["w"], float); l = n.rstrip("0123456789_")[-1:]
        for k, b in ((("manga", "anteb", "lista"), ("ante", "braco", "clav")), (("calca", "perna"), ("canela", "coxa", "bacia"))):
            if n[:-1] in k: i, *r = [OI[x + l] if x != "bacia" else OI[x] for x in b]; s_ = w[:, [i, *r]].sum(1) + 1e-9; e = w[:, i] / s_; e2 = np.clip((e - .5) * 1.5 + .5, 0, 1); q = w[:, r].sum(1) + 1e-9; w[:, r] *= ((1 - e2) * s_ / q)[:, None]; w[:, i] = e2 * s_
        p["w"] = w; O.append(p)
    return O
def boneco(D, nome, base, cores, pente=None, chapeu=None, cor2="E4483E", extra=None, oculos=None, sem_=(), avental=None, saia=None):
    """personagem principal: base do motor + cores + cabelo de turma4 (pente) ; extra(rosto) -> [(nome, v, f, material, cor)] ; avental = cor"""
    a = Ator(base, D); a.nome = nome; v0 = dict(a.f); a.f.update(cores)
    if oculos: a.f["oculos"] = oculos
    for p in a.c.P:
        for k in cores:
            if isinstance(v0.get(k), str) and np.ndim(p["cor"]) == 1 and np.allclose(p["cor"], hx(v0[k]), atol=.004): p["cor"] = hx(cores[k]); break
    P = bloco6([p for p in a.c.P if not p["nome"].startswith(sem_)] if sem_ else a.c.P); maos6(P, a.c.J)
    if saia:
        h = a.c.J["bacia"][2]; v, F = B2.caixa(2 * a.c.J["coxaE"][0] * 2 + .034, .250, h - .15, h + .045, 0, 0, .022, 72, 10, 8); w = np.zeros((len(v), P[0]["w"].shape[1])); w[:, OI["bacia"]] = 1; P.append(dict(nome="saia", v=v * [1, 1, 1], f=F, w=w, mat="blusa", cor=hx(saia)))
    if avental:
        h = a.c.J["bacia"][2]
        for n, l, z0, z1, c, y in (("avent", .24, h - .16, h + .27, avental, -.034), ("avenb", .13, h - .06, h + .035, cor2, -.040)):
            v, F = B2.caixa(l, .205, z0, z1, 0, y, .012, 60, 16, 8); w = np.zeros((len(v), P[0]["w"].shape[1])); z = v[:, 2] - h; s = lambda a_, b_: (lambda u: u * u * (3 - 2 * u))(np.clip((z - a_) / (b_ - a_), 0, 1)); A, B = s(.03, .13), s(.15, .26); w[:, OI["bacia"]] = 1 - A; w[:, OI["cintura"]] = A * (1 - B); w[:, OI["peito"]] = A * B; P.append(dict(nome=n, v=v, f=F, w=w, mat="malha", cor=hx(c)))
    a.c = Corpo(a.f, a.c.J, P); a.r = rosto2.Rosto(a.f)
    if pente: O = [("cabelo_", v, F, m, c, {}) for v, F, m, c in T4.cabelo(a.r, pente, chapeu, cores["cabelo"], cor2)]; f2 = dict(a.f, cab_tipo="careca"); O += [q for q in rosto2.Rosto(f2).fixas() if q[0] in ("aro", "haste", "ponte")] if a.f.get("oculos") else []; a.r._fx = O
    else: a.r.fixas()
    if extra: a.r._fx = extra(a.r, list(a.r._fx))
    return a
def balde(cor="0FA590", faixa="FFD23F"):                                      # chapeu de aba em volta (bucket), no lugar do bone
    def f(R, O):
        O = [q for q in O if q[0] not in ("aba", "abertura", "arco", "debrum") and not q[0].startswith("mecha")]; bd = lambda a: .078 * np.clip(np.cos(a), 0, 1) + .052 * (1 - np.abs(np.cos(a))) + .030 * np.clip(-np.cos(a), 0, 1); O = [q for q in O if q[0] != "bone"]; v, F, b = R.casca(.020, bd, alto=1.36); O.append(("bone", v, F, "bone", hx(cor), {}))
        n = len(b); d = b * [1, 1, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; fr = np.clip(-d[:, 1], 0, 1); V = []
        for k, (r, z) in enumerate(((-.004, .022), (.004, .010), (.030, -.004), (.062, -.020), (.066, -.027), (.058, -.029), (.028, -.014), (-.004, -.002))): V.append(b + d * r + np.c_[d[:, :2] * 0, z * (1 - .75 * fr) + .004 * fr])
        O.append(("aba", np.concatenate(V), np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(7) for j in range(n)]), "bone", hx(cor), {}))
        O.append(("debrum", np.concatenate([b + d * r + [0, 0, z] for r, z in ((.001, .018), (.007, .020), (.007, .044), (.0, .046))]), np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)]), "malha", hx(faixa), {}))
        for x, r in ((-.055, .020), (-.018, .024), (.022, .022), (.058, .018)): O.append(("mecha", *T4.esf((x, -.128, .070), (r, .012, .020)), "cabelo", hx(R.f["cabelo"]), {}))
        return O
    return f
def junta(L):                                                                 # muitas pecas paradas viram uma malha por material
    G = {}; L = [o for o in L if o.type == "MESH" and not o.hide_render]
    for o in L: G.setdefault(o.data.materials[0].name if o.data.materials else "", []).append(o)
    for q in G.values():
        if len(q) > 1 and all(len(o.data.materials) == 1 for o in q):
            with bpy.context.temp_override(active_object=q[0], object=q[0], selected_objects=q, selected_editable_objects=q): bpy.ops.object.join()
def mole(t, t0, k=.20, f=20., am=6.5): return k * float(np.exp(-(t - t0) * am) * np.cos((t - t0) * f)) if t >= t0 else 0.
def salto(t, t0, d=.30): u = np.clip((t - t0) / d, 0, 1); return float(1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2) if t >= t0 else 0.      # cresce do nada, passa do ponto e volta
class Palco:
    def __init__(s, D): s.U = Ual(D + "/ual.npz"); s.L = {}; s.at = []; s.org = np.zeros(3); s.lu = None; s.dyn = None; s.pp = {}; s.vis = {}
    def lugar(s, n, org, fn, funde=True):
        a = set(bpy.data.objects); m = set(id(x) for x in gc.get_objects() if isinstance(x, Move)); r = fn(); novo = [o for o in bpy.data.objects if o not in a]
        if funde: junta(novo); novo = [o for o in bpy.data.objects if o not in a]
        for o in novo: o.location = np.asarray(o.location) + org
        s.L[n] = (np.asarray(org, float), [(o, o.hide_render) for o in novo], r); return r
    def pronto(s): s.dyn = [x for x in gc.get_objects() if isinstance(x, Move)]; s.mal = [x for x in gc.get_objects() if isinstance(x, T4.Malha)]
    def limpa(s):
        for m in s.dyn:
            for o, _ in m.L: o.hide_render = True
        for m in s.mal: m.o.hide_render = True
        for a in s.at:
            for o in a.o.values(): o.hide_render = True
    expo = {}                                                                  # clareza por lugar; a cor "Neutral" segura o claro sem estourar
    def vai(s, n):
        v = bpy.context.scene.view_settings; v.view_transform = "Khronos PBR Neutral"; v.exposure = s.expo.get(n, -.55)
        s.org = s.L[n][0]
        if s.lu != n:
            for k, (_, L, _) in s.L.items(): [setattr(o, "hide_render", h or k != n) for o, h in L]
            s.lu = n
    def papel(s, ch, base, sem=0., en=1.2, **k):                              # um papel por personagem e plano, criado uma vez
        if ch not in s.pp: s.pp[ch] = Papel(base, sem, en); return s.pp[ch], True
        return s.pp[ch], False
    def ator(s, a, p, t, anda=None, manda=(), esc=0., cab=0., alto=0., voz=None, tg=None, sem_=(), muda=None, forca=.62, fala=None):
        """a = boneco, p = Papel local; anda = (movimento, x, y, giro, tempo) do pacote; manda = canais do Papel que valem sobre o pacote; esc = amassa/estica; tg = tempo global para a boca"""
        if a not in s.at: s.at.append(a)
        q, c = p.pose(t); q0 = dict(q); c = list(c)
        K = getattr(a, "k", 1.); O_ = s.org + [0, 0, alto]
        if anda:
            if isinstance(anda, Trilha): q = anda.poe(q, t)
            else: s.U.poe(q, a.c, anda[0], anda[4], (anda[1] / K, anda[2] / K), anda[3])
            [q.__setitem__(k, q0[k]) for k in manda if k in q0]
        q["esc"] = (1 - .55 * esc, 1 - .55 * esc, 1 + esc); q["esc_cab"] = (1 - .5 * cab, 1 - .5 * cab, 1 + cab); q["elastico"] = 1.; q["elastico_perna"] = 1.; muda and muda(q)
        d = s.org + [0, 0, alto]; q["raiz"] = np.asarray(q["raiz"], float) + d
        for l in "ED":
            q["pe" + l] = [np.asarray(q["pe" + l][0], float) + d, *q["pe" + l][1:]]; h = q["mao" + l]; w = lambda e, v: (np.asarray(v() if callable(v) else v, float) + s.org) if e == "m" else v
            q["mao" + l] = ("mix", [(a_, e, w(e, v)) for a_, e, v in h[1]]) if h[0] == "mix" else (h[0], w(h[0], h[1]))
        if voz is not None and (fala is None or fala[0] <= tg <= fala[1]): c = voz.boca(c, tg, forca)
        a.corta = (lambda v: O_ + (v - O_) * K) if K != 1 else None; a.poe(q, c); a.W = lambda v: O_ + (np.asarray(v, float) - O_) * K
        if "cabeca" in sem_: [setattr(a.o[n], "hide_render", True) for n in a.pc if n in a.o]
        for n, o in a.o.items():
            if n in a.pc: continue
            r = n.split("_")[0]
            if "corpo" in sem_ or any(r.startswith(z[:-1]) and r.endswith(z[-1]) for z in sem_ if z[-1] in "ED"): o.hide_render = True
        return q
    def bota(s, m, d=(0, 0, 0), M=None, ver=True): ver and m.poe(np.asarray(d, float) + s.org - m.p, np.eye(3) if M is None else M)
    def cam(s, o, p, mm=30, foco=None, f=1.0, tomba=0.): o, p = np.asarray(o, float) + s.org, np.asarray(p, float) + s.org; camera(tuple(o), tuple(p), mm, tuple(p if foco is None else np.asarray(foco, float) + s.org), f, tomba)
    def fig(s, g, t, x, y, giro=0., nome="Idle_Loop", tt=None, cara="normal", desl=(0, 0, 0), muda=None, z=0., fala=False, esc=0.):      # figurante direto, sem ato
        if not hasattr(g, "_p"): g._p = Papel(g.d["base"], g.i * 1.7, 1.2).fica(0, 0)
        q, _ = g._p.pose(t); k = g.k; s.U.poe(q, g.c, nome, t + g.i * .37 if tt is None else tt, (x / k, y / k), giro); q["esc"] = (1 - .5 * esc, 1 - .5 * esc, 1 + esc); muda and muda(q); g.c.pose(q); o = s.org + np.asarray(desl, float) + [0, 0, z]
        g.corpo.poe(np.concatenate([g.c.pele(p) for p in g.c.P]) * k + o); H = g.c.G[OI["cabeca"]]
        if fala and np.sin(t * 13 + g.i) + .6 * np.sin(t * 7.3 + g.i) > .1: cara = "fala"
        m = g.rosto[cara]; m.poe(((m.v + g.cx + g.J) @ H[:, :3].T + H[:, 3]) * k + o); g.o_ = o; return g
def na_mao(a, l, m, e=1., R=None, d=(0, 0, 0), osso="mao"): M = base_o(a.c.M[osso + l]); m.poe(a.W(a.c.T[osso + l] + M @ np.asarray(d, float)) - m.p, M @ (np.eye(3) if R is None else R) * e * getattr(a, "k", 1.))
def base_o(M): U, _, V = np.linalg.svd(M); return U @ V
def cab_de(a, d=(0, 0, .136)): return a.W(a.c.T["cabeca"] + a.c.R["cabeca"] @ np.asarray(d, float))
def na_cabeca(a, m, e=(1, 1, 1), d=(0, 0, 0)): m.poe(cab_de(a, d) - m.p, a.c.R["cabeca"] @ np.diag(np.ones(3) * e) * getattr(a, "k", 1.))
class Coisa(Vivo):                                                            # objeto com rosto de mae: coque, lenco e brincos em cima
    def __init__(s, fn, rosto, er, topo, r=.09, cab="3A2016", lenco="E4483E", boca=True, bz=-.20, brinco=None, partes=()):
        s.rosto, s.er, s.bz = rosto, er, bz; x, y, z = topo
        def penteado():
            bola("coq", (x, y + .01, z + r * .10), (r * 1.25, r * 1.15, r * .55), cab, "cabelo", 28); bola("coq", (x, y + .02, z + r * 1.05), (r * .72, r * .72, r * .66), cab, "cabelo", 24); tubo("len", [(x + r * 1.22 * np.cos(a), y + .01 + r * 1.12 * np.sin(a), z + r * .10) for a in np.linspace(0, 6.29, 36)], r * .20, lenco, "malha", 10, 60)
            [bola("lac", (x + k * r * .42, y - r * 1.12, z + r * .42), (r * .40, r * .16, r * .28), lenco, "malha", 16) for k in (1, -1)]; bola("lac", (x, y - r * 1.16, z + r * .36), r * .17, lenco, "malha", 12)
            if brinco: [bola("bri", (x + k * brinco[0], y + brinco[1], z - brinco[2]), .026, "FFD23F", "plast2", 14) for k in (1, -1)]
        s.c = [Move(fn), Move(penteado)] + [Move(f, p) for f, p in partes]; s.k = Cara(cab, boca=boca, iris="5A3420")
class Caramelo:                                                               # vira-lata de brinquedo, frente para -y, altura .52; anda com 4 patas, orelha, rabo e lingua
    C, C2 = "E09A45", "F6E2BE"
    def __init__(s, juliet=True):
        c, c2 = s.C, s.C2
        def corpo(): caixa("dgc", (0, .10, .27), (.20, .42, .19), c, "plast2", .07, 0, 6); caixa("dgc", (0, -.02, .235), (.165, .16, .13), c2, "plast2", .055, 0, 5); tubo("dgl", [(.098 * np.cos(a), -.085 + .035 * np.sin(a), .335 + .075 * np.sin(a)) for a in np.linspace(0, 6.29, 30)], .015, "E4483E", "plast2", 10, 50); bola("dgm", (0, -.135, .265), .022, "FFD23F", "plast2", 14)
        def cab():
            caixa("dgh", (0, -.03, .05), (.235, .20, .20), c, "plast2", .07, 0, 6); caixa("dgf", (0, -.155, -.005), (.135, .13, .095), c2, "plast2", .042, 0, 5); bola("dgn", (0, -.225, .028), (.032, .022, .024), "2A1A16", "plast2", 16)
            for k in (1, -1): bola("dge", (k * .056, -.128, .080), (.034, .014, .040), "FFFFFF", "plastico", 20); bola("dgp", (k * .052, -.140, .078), (.019, .009, .024), "241410", "plastico", 16); bola("dgb", (k * .046, -.147, .088), (.007, .004, .008), "FFFFFF", "plastico", 8)
        def ore(k): return lambda: bola("dgo", (k * .010, 0, -.055), (.028, .050, .080), "A9652A", "plast2", 20)
        def pata(): caixa("dgq", (0, 0, -.075), (.062, .066, .17), c, "plast2", .024, 0, 4); caixa("dgq", (0, -.014, -.160), (.072, .092, .046), c2, "plast2", .018, 0, 4)
        def jul():
            for k in (1, -1): P = [(k * (.062 + .054 * np.cos(a)) , -.150, .088 + .034 * np.sin(a) + .010 * np.cos(a)) for a in np.linspace(0, 6.29, 26)]; tubo("jul", P, .008, "3A3F4A", "metal6", 8, 40); bola("jlt", (k * .062, -.150, .088), (.050, .010, .031), "F0483E" if k > 0 else "FF7A2A", "metal6", 22)
            tubo("jul", [(-.012, -.155, .098), (.012, -.155, .098)], .007, "3A3F4A", "metal6"); [tubo("jul", [(k * .114, -.146, .098), (k * .125, -.02, .085)], .007, "3A3F4A", "metal6") for k in (1, -1)]
        s.c = Move(corpo, (0, .1, .27)); s.h = Move(cab); s.o = {k: Move(ore(k)) for k in (1, -1)}; s.p = [Move(pata) for _ in range(4)]; s.r = Move(lambda: tubo("dgr", [(0, 0, 0), (0, .07, .05), (0, .10, .14), (0, .06, .20)], [.030, .026, .014], c, "plast2", 12, 24)); s.l = Move(lambda: bola("dgg", (0, -.035, -.012), (.026, .055, .010), "F2657F", "plast2", 16)); s.j = Move(jul) if juliet else None
    def poe(s, o, g=0., t=0., modo="para", cab=(0, 0), lingua=True, e=1.25, amassa=0., vel=2.6):
        G = RZ_(g); o = np.asarray(o, float); c = 2 * np.pi * vel * t; co = modo == "corre"; pul = (.055 * max(0, np.sin(c)) if co else .004 * np.sin(t * 9)) * e; inc = 9 * np.cos(c) if co else 0.; S = np.diag([1 - .5 * amassa, 1 + (.10 * np.sin(c) if co else 0), 1 + amassa - (.06 * np.sin(c) if co else 0)]); A = G @ RX_(inc); W = lambda p: o + [0, 0, pul] + A @ (np.asarray(p, float) * e); s.c.poe(W(s.c.p) - s.c.p, A @ S * e)
        H = A @ RX_(cab[0] - inc * .6 + (6 * np.sin(c - .6) if co else 0)) @ RZ_(cab[1]); hp = W((0, -.13, .42)); s.hp, s.H, s.e = hp, H, e; s.h.poe(hp, H * e); [s.o[k].poe(hp + H @ (np.array([k * .118, .0, .115]) * e), H @ RY_(-k * (18 + (38 * np.sin(c - 1.2) + 30 if co else 4 * np.sin(t * 6)))) * e) for k in (1, -1)]
        for i, (x, y) in enumerate(((.062, -.055), (-.062, -.055), (.062, .255), (-.062, .255))): a = (46 * np.sin(c + (0 if i < 2 else 2.4) + (.5 if i % 2 else 0)) if co else 0); s.p[i].poe(W((x, y, .185)), A @ RX_(a) * e)
        s.r.poe(W((0, .30, .33)), A @ RZ_((24 if co else 34) * np.sin(t * (17 if co else 21))) * e)
        if lingua: s.l.poe(hp + H @ (np.array([.03, -.185, -.05]) * e), H @ RX_(20 + 14 * np.sin(t * 16)) * e)
        if s.j: s.j.poe(hp, H * e)
        s.boca = hp + H @ (np.array([0, -.20, -.045]) * e)
class Gotas:                                                                  # pingos em arco: lagrima de desenho, respingo
    def __init__(s, n=16, cor="6FC8FF", r=.022, sem=4): s.b = [Move(lambda: bola("gt6", (0, 0, 0), (r, r, r * 1.25), cor, "agua6", 12)) for _ in range(n)]; s.r = np.random.default_rng(sem).uniform(-1, 1, (n, 4))
    def poe(s, t, o, d, vel=1.3, ab=.5, g=4., vida=.55, ini=-9):
        for i, b in enumerate(s.b):
            u = ((t + i / len(s.b) * vida) % vida); 
            if t - u < ini: continue
            v = (np.asarray(d, float) + s.r[i, :3] * ab) * vel * (1 + .3 * s.r[i, 3]); b.poe(np.asarray(o, float) + v * u + [0, 0, -g * u * u], np.eye(3) * (1 - .5 * u / vida))
class Chuva6:                                                                 # chuva na cena toda, riscos inclinados
    def __init__(s, n=420, cx=(0, 0), l=(4., 5.), h=3.6, vento=.35):
        r = np.random.default_rng(7); s.p = np.c_[r.uniform(-1, 1, n) * l[0], r.uniform(-1, 1, n) * l[1], r.uniform(0, 1, n)]; s.h, s.v = h, vento; s.q = np.array([(-1, 0, 0), (1, 0, 0), (1, 0, 1), (-1, 0, 1)], float) * [.0035, 1, .16]; s.q[2:, 0] += .16 * vento; s.F = [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(n)]; s.m = Move(lambda: objeto("chv", (s.p[:, None] + s.q).reshape(-1, 3), s.F, MAT["agua6"], hx("C9E8FF"), liso=False))
    def poe(s, t, c): z = (s.p[:, 2] - t * 1.9) % 1 * s.h; P = np.c_[s.p[:, 0] + z * s.v, s.p[:, 1], z]; o, _ = s.m.L[0]; o.hide_render = False; o.data.vertices.foreach_set("co", ((P[:, None] + s.q).reshape(-1, 3) + np.asarray(c, float)).astype(np.float32).ravel()); o.data.update()
def barraca(cores=("E4483E", "FFF6E6"), placa="FEIRA", sem=1):                # 1,9 m de frente para -y, origem no chao
    r = np.random.default_rng(sem); [tubo("brp", [(a, b, 0), (a, b, 1.75 + (.22 if b > 0 else 0))], .028, "B9713F", "c_fosco") for a in (-.92, .92) for b in (-.42, .42)]; caixa("brm", (0, 0, .34), (1.86, .80, .06), "B9713F", "c_fosco", .015); caixa("brs", (0, -.41, .20), (1.84, .02, .30), cores[0], "c_fosco", .006)
    for i in range(10): caixa("brt", (-.92 + .204 * i, -.02, 1.86), (.200, 1.10, .035), cores[i % 2], "c_brilho", .010).rotation_euler = (0, 0, 0)
    for i in range(10): bola("brf", (-.92 + .204 * i, -.57, 1.80), (.100, .018, .085), cores[i % 2], "c_brilho", 14)
    for j, (c, q) in enumerate(zip(["FF8A1F", "E4483E", "5FB548", "FFD23F", "8E5BD0", "F06A98"], range(6))):
        x = -.76 + .305 * j; caixa("brc", (x, -.12, .43), (.28, .56, .12), "D9A066", "c_fosco", .010)
        for a in range(3):
            for b in range(5): bola("bru", (x - .085 + .085 * a, -.33 + .105 * b, .52 + .022 * ((a + b) % 2) + r.uniform(0, .015)), .050 if j != 3 else (.03, .055, .03), c, "c_brilho", 12)
    caixa("brl", (0, -.60, 1.56), (.92, .03, .22), "FFF8E8", "c_brilho", .02); texto("brx", placa, (0, -.625, 1.56), .15, "33303C")
class Povo:                                                                    # figurantes vivos (PADRAO.md): cada um com a sua tarefa, virado para um lado; no susto reagem um apos o outro, olhando a acao
    """criar antes de Palco.pronto(); poe(w, turma, t, l, L, alvo, ev, z): L = [(indice, x, y, _, _, cara)], alvo = (x, y) da acao, ev = segundo do plano em que o absurdo acontece (None = ja aconteceu); cara "normal" = segue na tarefa"""
    LADO = [55, -70, 135, -125, 95, -40, -90, 160]
    def __init__(s):
        s.tr = {}; s.vas = Move(lambda: [tubo("pvv", [(0, 0, .62), (0, 0, -.30)], .016, "C98A4B", "plast2", 10, 8), caixa("pvv", (0, 0, -.33), (.20, .07, .07), "E4483E", "plast2", .02), [tubo("pvv", [(x, 0, -.35), (x * 1.25, 0, -.50)], [.016, .012], "FFD23F", "plast2", 7, 5) for x in np.linspace(-.08, .08, 6)]])
        cel = lambda c: Move(lambda: [caixa("pvc", (0, 0, 0), (.085, .016, .15), c, "plast2", .008), caixa("pvc", (0, .010, .0), (.070, .004, .128), "BFE9FF", "plast2", .002), bola("pvc", (.022, -.010, .050), .010, "23252B", "plast2", 10)]); s.cel, s.fone = cel("23252B"), cel("E4483E")
        s.pas = Move(lambda: [bola("pvp", (0, 0, .03), (.062, .024, .046), "F2B14A", "plast2", 18), caixa("pvp", (0, 0, -.012), (.10, .046, .05), "FFF6E6", "malha", .012)])
    @staticmethod
    def tarefa(a, t, i):
        n = np.sin(t * 5 + i)
        return {1: dict(maoD=("p", (-.04 + .05 * n, -.23, .02)), maoE=("p", (-.06 - .05 * n, -.22, -.14)), bacia=(10, 0, 0), peito=(4, 13 * n, 0)), 2: dict(maoD=("p", (-.08, -.19, .04 + .13 * max(0, np.sin(t * 3 + i)))), cabeca=(4, 0, 0)), 3: dict(maoD=("p", (-.05, -.24, .19)), maoE=("p", (-.05, -.24, .19)), bacia=(-5, 0, 0), peito=(0, 5 * np.sin(t * 1.7), 0)),
                4: dict(maoD=("p", (.03, -.33, .13 + .03 * n)), maoE=("p", (.09, -.02, -.16)), cabeca=(-6, 0, 0)), 7: dict(maoD=("p", (.0, -.06, .25)), maoE=("p", (.10, -.15, .02 + .05 * n)), cabeca=(0, 0, 9))}.get(a, {})
    @staticmethod
    def reacao(a, t, i, c):
        n = np.sin(t * (9 + i % 3) + i * 2)
        if c == "riso": return {0: dict(maoD=("p", (-.09 - .05 * n, -.20, .10)), maoE=("p", (-.09 - .05 * n, -.20, .10))), 4: dict(maoD=("p", (.08, -.05, .27 + .03 * n)), maoE=("p", (.06, -.04, -.15))), 5: dict(maoD=("p", (.10, -.05, .25)), maoE=("p", (.10, -.05, .25)), peito=(0, 0, 7 * n)), 6: dict(maoD=("p", (.10, -.12, .20 + .06 * n)), maoE=("p", (.10, -.12, .20 - .06 * n))), 7: dict(maoD=("p", (-.08, -.17, -.05)), maoE=("p", (-.08, -.17, -.05)), bacia=(12 + 5 * n, 0, 0))}.get(a) or Povo.tarefa(a, 0, i)
        if c == "choro" and a in (0, 5, 6, 7): return dict(maoD=("p", (-.06, -.14, .19 + .015 * n)), maoE=("p", (.02, -.09, -.12)), bacia=(5, 0, 0), cabeca=(12, 0, 6 * n))
        return {0: dict(maoE=("p", (-.09, -.16, .18)), maoD=("p", (.05, -.10, -.14)), bacia=(-8, 0, 0)), 1: dict(maoD=("p", (-.04, -.22, .02)), maoE=("p", (-.06, -.21, -.14)), bacia=(14, 0, 0), cabeca=(-12, 0, 5)), 2: dict(maoD=("p", (-.08, -.19, .15)), maoE=("p", (.12, -.10, .02)), bacia=(-5, 0, 0)), 3: Povo.tarefa(3, t * 3, i), 4: dict(maoD=("p", (.03, -.33, .10 + .02 * n)), maoE=("p", (.02, -.12, .19)), bacia=(-6, 0, 0)),
                5: dict(maoE=("p", (.02, -.10, .24)), maoD=("p", (.02, -.10, .24)), bacia=(-6, 0, 0), peito=(0, 0, 4 * n)), 6: dict(maoE=("p", (.10, -.14, .12)), maoD=("p", (.10, -.14, .12)), bacia=(-11, 0, 0)), 7: dict(maoE=("p", (.16, -.13, .02)), maoD=("p", (.16, -.13, .02 + .02 * n)), cabeca=(0, 0, -10))}[a]
    def poe(s, w, g, t, l, L, alvo, ev=None, z=0.):
        us = set(); ang = lambda x, y, p: float(np.degrees(np.arctan2(p[0] - x, -(p[1] - y))))
        for o_, (i, x, y, _, _, c) in enumerate(L):
            f, a = g[i], i % 8; a = 5 if a in us else a; us.add(a); y = y + ((i * .377) % 1 - .5) * .5; ca = c == "normal"; tr = -9 if ev is None else ev + .08 + .17 * ((o_ * 3) % len(L) if len(L) % 3 else o_); r = 0. if ca else ease(tr, tr + .24, l); ga = s.LADO[a]
            if a in (0, 5) and len(L) > 1: j = min((q for q in L if q[0] != i), key=lambda q: (q[1] - x) ** 2 + (q[2] - y) ** 2); ga = ang(x, y, (j[1], j[2]))
            d = (ang(x, y, alvo) - ga + 180) % 360 - 180; gi = ga + d * r; corre = a == 6 and r < .5 and (ca or ev is not None); nome = "Jog_Fwd_Loop" if corre else "Idle_Talking_Loop" if a in (0, 5) and r < .5 else "Idle_Loop"; vel = w.U.vel("Jog_Fwd_Loop", f.c.J) * f.k * .9
            if a == 6 and (ca or ev is not None): u = min(l, tr + .12) if not ca else l; ga = -90; x = x + .5; d = (ang(x - vel * u, y, alvo) - ga + 180) % 360 - 180; gi = ga + d * r
            vivo = not ca and ev is not None; ini = "Jog_Fwd_Loop" if a == 6 and (ca or vivo) else "Idle_Talking_Loop" if a in (0, 5) and (ca or vivo) else "Idle_Loop"; ch_ = (i, x, y, tr, ca); T_ = s.tr.get(ch_)
            if T_ is None: T_ = s.tr[ch_] = Trilha(w.U, f.c, x, y, [(0, ini, ga if ca or vivo else ga + d, .9 if a == 6 else 1., i * .37)] + ([(tr, "Idle_Loop", ga + d, 1.)] if vivo else []), f.k, .30); T_.z = 0.
            A, B = s.tarefa(a, t, i), s.reacao(a, t, i, c)
            def muda(q, A=A, B=B, r=r, T_=T_):
                q.update(T_.poe(q, l))
                for k in set(A) | set(B):
                    v0, v1 = A.get(k), B.get(k)
                    if k[:3] == "mao":
                        if v0 is None or v1 is None: (r > .5) == (v1 is not None) and q.__setitem__(k, v1 if v1 is not None else v0)
                        else: q[k] = ("p", np.asarray(v0[1], float) * (1 - r) + np.asarray(v1[1], float) * r)
                    else: q[k] = np.asarray(q.get(k, (0, 0, 0)), float) * .4 + np.asarray(v0 or (0, 0, 0), float) * (1 - r) + np.asarray(v1 or (0, 0, 0), float) * r
            e = .16 * mole(l, tr + .10, 1., 18, 6) + (.035 * abs(np.sin(t * (6 + i % 3) + i)) if c == "riso" else 0); ch = "normal" if r < .5 else c
            w.fig(f, t, x, y, gi, nome, t * .9 + i * .37 if corre else None, cara="riso" if a == 0 and r < .5 else ch, z=z, muda=muda, fala=r < .5 and a in (0, 2, 5, 7), esc=e)
            h = lambda m: f.c.T["mao" + m] * f.k + f.o_; R = RZ_(gi); D, E = h("D"), h("E"); m = (D + E) / 2
            if a == 1: v = D - E; v = v / max(np.linalg.norm(v), 1e-6); X = np.cross([0, 1., 0] if abs(v[1]) < .9 else [1., 0, 0], v); X /= np.linalg.norm(X); s.vas.poe(m, np.c_[X, np.cross(v, X), v])
            elif a == 2: s.pas.poe(D + R @ np.array([.02, -.05, .03]), R @ RX_(-20))
            elif a == 3: s.cel.poe(m + R @ np.array([0, -.03, .05]), R)
            elif a == 7: s.fone.poe(D + R @ np.array([.02, -.02, .05]), R @ RZ_(70))
