"""Atuacao do motor longo V2. Resolve o corpo inteiro ANTES de desenhar: coluna, bracos e pernas com alcance real, maos presas ao alvo, pes plantados,
peso, respiracao, piscar e balanco. Como tudo e numero, da para reprovar um defeito em segundos, sem renderizar (conferir)."""
import math, random
import numpy as np
V = lambda *a: np.array(a, float)
un = lambda v: v / max(1e-9, np.linalg.norm(v))
CORPO = {"heroi": dict(quadril=.66, coxa=.285, canela=.285, tronco=.48, omb=.150, sup=.27, ante=.255, cab=.285, larg=1.0), "mae": dict(quadril=.80, coxa=.355, canela=.350, tronco=.53, omb=.142, sup=.30, ante=.285, cab=.262, larg=.92)}
ESTILO = {"macio": lambda u: u * u * (3 - 2 * u), "reto": lambda u: u, "queda": lambda u: u * u, "chega": lambda u: 1 - (1 - u) ** 3, "mola": lambda u: 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2, "antes": lambda u: u * u * (2.6 * u - 1.6), "seco": lambda u: 1.0}


def rot(pitch=0, yaw=0, roll=0):                             # graus; pitch > 0 inclina para a frente, yaw > 0 vira para a esquerda do personagem, roll > 0 tomba para a direita dele
    a, b, c = map(math.radians, (yaw, pitch, roll)); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z


BASE = dict(pos=[0, 0, 0], ang=0, tomba=[0, 0], hip=[0, 0, 0], pel=[0, 0, 0], esp=[0, 0, 0], cab=[0, 0, 0], esq=1.0, omb=0,
            md=[-.235, .60, .03], me=[.235, .60, .03], mdW=[0, 0, 0], meW=[0, 0, 0], mdw=0, mew=0, dd=[0, 0, 0], de=[0, 0, 0], nd=[0, 0, 0], ne=[0, 0, 0], cd=[-.6, -.6, -.6], ce=[.6, -.6, -.6], fd=[.35, .30, .34, .40, .2], fe=[.35, .30, .34, .40, .2],
            pd=[-.105, 0, 0], pe=[.105, 0, 0], pdr=[0, -9], per=[0, 9], pdW=[0, 0, 0], peW=[0, 0, 0], pdw=0, pew=0, jd=[-.18, 0, 1], je=[.18, 0, 1],
            od=.66, oe=.66, feliz=0, olhar=[0, 0], branco=0, sd=[0, 0], se=[0, 0], sc=[1, 1], boca=[.5, .05, 0, 0], corado=0, bocax=0, oculos=0, vida=1, pisca=1)
R0 = {"heroi": .54, "mae": .59}
MAO = dict(solta=[.35, .30, .34, .40, .2], aberta=[.0, .04, .02, .05, .9], punho=[.95, 1, 1, 1, 0], aponta=[.9, .0, 1, 1, 0], segura=[.85, .72, .74, .78, 0], pinca=[.62, .62, .66, .86, 0], reta=[.15, .05, .05, .08, 0], pega=[.55, .48, .5, .55, .3])
FACE = dict(
    neutro=dict(od=.66, oe=.66, feliz=0, branco=0, sd=[0, 0], se=[0, 0], sc=[1, 1], boca=[.42, .05, 0, 0], corado=0), confiante=dict(od=.60, oe=.60, feliz=0, branco=0, sd=[.02, .05], se=[.07, -.05], sc=[1, 1.2], boca=[.50, .75, 0, .16], corado=0),
    deboche=dict(od=.45, oe=.55, feliz=0, branco=0, sd=[-.02, .14], se=[.09, -.05], sc=[.8, 1.3], boca=[.46, .7, 0, .28], corado=0), concentrado=dict(od=.62, oe=.62, feliz=0, branco=0, sd=[-.03, .16], se=[-.03, .16], sc=[.7, .7], boca=[.26, -.2, 0, .1], corado=0),
    alegre=dict(od=.95, oe=.95, feliz=0, branco=0, sd=[.05, -.05], se=[.05, -.05], sc=[1.3, 1.3], boca=[.62, .9, .62, 0], corado=.6), radiante=dict(od=1, oe=1, feliz=1, branco=0, sd=[.08, -.08], se=[.08, -.08], sc=[1.5, 1.5], boca=[.78, 1, .85, 0], corado=1),
    susto=dict(od=1, oe=1, feliz=0, branco=1, sd=[.12, -.15], se=[.12, -.15], sc=[1.4, 1.4], boca=[.26, -.5, .55, 0], corado=0), dor=dict(od=.0, oe=.0, feliz=0, branco=0, sd=[-.03, .30], se=[-.03, .30], sc=[.4, .4], boca=[.60, -.8, .34, 0], corado=0),
    tedio=dict(od=.42, oe=.42, feliz=0, branco=0, sd=[-.02, -.06], se=[-.02, -.06], sc=[.5, .5], boca=[.36, -.10, 0, 0], corado=0), surpresa=dict(od=1.08, oe=1.08, feliz=0, branco=0, sd=[.12, -.08], se=[.12, -.08], sc=[1.5, 1.5], boca=[.22, -.5, .42, 0], corado=0),
    preocupada=dict(od=.98, oe=.98, feliz=0, branco=0, sd=[.05, -.34], se=[.05, -.34], sc=[.7, .7], boca=[.52, -.75, 0, 0], corado=0), dividida=dict(od=1, oe=.92, feliz=0, branco=0, sd=[.10, -.12], se=[-.02, .22], sc=[1.4, .7], boca=[.66, .55, .42, .10], corado=.6),
    desconfiada=dict(od=.44, oe=.58, feliz=0, branco=0, sd=[-.04, .20], se=[.10, -.02], sc=[.7, 1.4], boca=[.40, -.35, 0, -.12], corado=0), culpa=dict(od=.80, oe=.80, feliz=0, branco=0, sd=[.05, -.24], se=[.05, -.24], sc=[.8, .8], boca=[.56, .45, 0, .05], corado=.25),
    fala=dict(od=.8, oe=.8, feliz=0, branco=0, sd=[.05, -.03], se=[.05, -.03], sc=[1.1, 1.1], boca=[.40, .3, .40, 0], corado=0))


class Trilha:
    def __init__(s, base): s.k = {c: [(-1e3, np.array(v, float), "macio")] for c, v in base.items()}

    def val(s, c, t):
        k = s.k[c]
        if t >= k[-1][0]: return k[-1][1]
        lo, hi = 0, len(k) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2; lo, hi = (m, hi) if k[m][0] <= t else (lo, m)
        a, b = k[lo], k[hi]; return a[1] + (b[1] - a[1]) * ESTILO[b[2]]((t - a[0]) / max(1e-6, b[0] - a[0]))

    corte = []                                               # cortes de camera: preparo curto feito em cima de um corte acontece inteiro escondido nele

    def no_corte(s, t, dur):
        k = next((k for k in s.corte if t < k + 1e-9 and t + dur > k - .09 and dur <= .06 and k - t < .1 and k - t > 6e-4), None); return (k - 5e-4, 1e-4) if k is not None else (t, dur)

    def faz(s, t, dur, alvo, est="macio"):                   # parte do estado atual e chega ao alvo; so mexe nos canais citados
        t, dur = s.no_corte(t, dur)
        for c, v in alvo.items():
            agora = s.val(c, t); s.k[c] = [q for q in s.k[c] if q[0] < t - 1e-6] + [(t, np.array(agora, float), "macio"), (t + max(dur, 1e-3), np.array(v, float), est)]
        return s


    def crua(s, t, alvo):
        for c, v in alvo.items(): a = s.val(c, t); s.k[c] = [q for q in s.k[c] if q[0] < t - 1e-9] + [(t, np.array(a, float), "macio"), (t + 1e-5, np.array(v, float), "seco")]
        return s


class Ator(Trilha):
    def __init__(s, nome, tipo, **ini): super().__init__(BASE); s.nome, s.tipo, s.c = nome, tipo, CORPO[tipo]; s.grupo = None; s.cortes = []; s.livre = []; y = R0[tipo]; s.poe(-999, md=[-.225, y, .035], me=[.225, y, .035], **ini)

    def poe(s, t, **a): s.cortes.append(t); return Trilha.crua(s, t - 1e-3, a)          # salto escondido por corte de camera

    def rosto(s, t, nome, dur=.16, **mais): return s.faz(t, dur, {**FACE[nome], **mais}, "chega")

    def mao(s, t, lado, onde=None, dur=.35, dedos=None, dir=None, costas=None, mundo=False, cot=None, est="macio"):
        a = {}
        if onde is not None: a = {"m" + lado + "W": onde, "m" + lado + "w": 1} if mundo else {"m" + lado: onde, "m" + lado + "w": 0}
        t, dur = s.no_corte(t, dur)
        if mundo and s.val("m" + lado + "w", t) < .01: s.crua(t, {"m" + lado + "W": s.junta(t)["pul"][0 if lado == "d" else 1]})
        if dedos: a["f" + lado] = MAO[dedos] if isinstance(dedos, str) else dedos
        a["d" + lado] = dir if dir is not None else [0, 0, 0]; a["n" + lado] = costas if costas is not None else [0, 0, 0]
        if cot is not None: a["c" + lado] = cot
        return s.faz(t, dur, a, est)

    def anda(s, t0, t1, p1, passo=.40, comeca=0):              # pes presos ao chao no mundo; o corpo vai atras deles
        p0 = s.val("pos", t0).copy(); p1 = V(*p1); d = p1 - p0; n = max(2, round(np.linalg.norm(d) / passo)); T = (t1 - t0) / n; R = rot(yaw=float(s.val("ang", t1))); lado = [R @ V(-.09, 0, 0), R @ V(.09, 0, 0)]
        for i, l in enumerate("de"): j = s.junta(t0)["pes"][i][0]; s.crua(t0, {f"p{l}W": j, f"p{l}w": 1})
        for k in range(n):
            i = (k + comeca) % 2; l = "de"[i]; u = min(1.0, (k + 1.5) / n) if k < n - 1 else 1.0; alvo = p0 + d * u + lado[i]; a = t0 + k * T; m = (s.val(f"p{l}W", a) + alvo) / 2 + V(0, .075, 0)
            s.faz(a, T * .5, {f"p{l}W": m, f"p{l}r": [22, 0]}, "macio"); s.faz(a + T * .5, T * .46, {f"p{l}W": alvo, f"p{l}r": [-6, 0]}, "macio"); s.faz(a + T * .96, .06, {f"p{l}r": [0, 0]})
            s.faz(a, T * .5, {"hip": [(.02 if i else -.02), .012, .02]}); s.faz(a + T * .5, T * .5, {"hip": [0, -.022, .02]})
            y = R0[s.tipo]; f = .13 * (1 if i else -1)
            if s.val("mdw", a) < .5: s.faz(a, T, {"md": [-.225, y + .02, .03 + f]})
            if s.val("mew", a) < .5: s.faz(a, T, {"me": [.225, y + .02, .03 - f]})
        s.faz(t0, t1 - t0, {"pos": p1}, "reto"); s.faz(t1, .2, {"hip": [0, 0, 0]}); return s

    def junta(s, t, ex=(0, 0)):
        g = lambda c: s.val(c, t); C = s.c; W = np.eye(3); o = g("pos").copy(); tb = g("tomba"); Rr = rot(yaw=float(g("ang"))) @ rot(tb[0], 0, tb[1]); vd = float(g("vida")); f = t + (1.7 if s.tipo == "mae" else 0)
        G = s.grupo(t) if s.grupo else None
        if G is not None: Rr = G[:3, :3] @ Rr; o = G[:3, :3] @ o + G[:3, 3]
        w = lambda p: o + Rr @ p; h = g("hip"); resp = math.sin(f * 2.3) * vd
        pel = w(V(h[0] + .006 * math.sin(f * .9) * vd, C["quadril"] + h[1] - .004 * (1 + resp), h[2])); P = Rr @ rot(*g("pel")); es = g("esp"); esq = float(g("esq")); N = 8; pts = []; p = pel.copy(); L = C["tronco"] * esq
        for i in range(N):
            u = i / (N - 1); q = P @ rot(*((es + V(ex[0], ex[1], 0)) * u * u * (3 - 2 * u) + V(.8 * resp * u, 0, 0))); pts.append((p.copy(), q)); p = p + q[:, 1] * L / (N - 1)
        c, Q = pts[-1]; cb = s.val("cab", t - .045); H = Q @ rot(cb[0] + .9 * math.sin(f * 2.3 - .8) * vd, cb[1] + .8 * math.sin(f * .7) * vd, cb[2] + .7 * math.sin(f * 1.1) * vd); pe = c + Q[:, 1] * .035; cab = pe + H[:, 1] * C["cab"] * .93 + H[:, 2] * .012
        r = dict(esp=pts, cab=(cab, H), qua=[], joe=[], tor=[], pes=[], omb=[], cot=[], pul=[], mao=[], ded=[], falta=[0, 0], palma=[])
        for i, l in enumerate("de"):
            sg = -1 if i == 0 else 1; q = pel + P @ V(sg * .078 * C["larg"], -.035, 0); fr = g(f"p{l}r"); fw = float(g(f"p{l}w")); a = w(g(f"p{l}")); F = Rr @ rot(yaw=fr[1]) @ rot(fr[0])
            if fw > 0: a = a * (1 - fw) + g(f"p{l}W") * fw
            tz = a + F[:, 1] * .088; j, tz2 = dois(q, tz, C["coxa"], C["canela"], Rr @ g(f"j{l}")); r["qua"].append(q); r["joe"].append(j); r["tor"].append(tz2); r["pes"].append((a + tz2 - tz, F))
            O = c + Q @ V(sg * C["omb"], -.075 + float(g("omb")) + .004 * resp, 0); al = w(g(f"m{l}") + V(0, .003 * resp, 0)); mw = float(g(f"m{l}w"))
            if mw > 0: al = al * (1 - mw) + g(f"m{l}W") * mw
            k, pu = dois(O, al, C["sup"], C["ante"], Q @ g(f"c{l}")); r["falta"][i] = float(np.linalg.norm(al - pu)); ax = un(pu - k); dx = g(f"d{l}"); pz = min(1, np.linalg.norm(dx)); dr = un(ax * (1 - pz) + Rr @ dx) if pz > 0 else ax
            nx = g(f"n{l}"); pn = min(1, np.linalg.norm(nx)); no = Q @ V(sg, .45, .1) * (1 - pn) + Rr @ nx; no = un(no - dr * no.dot(dr)); M = np.stack([np.cross(dr, no), dr, no], 1)
            r["omb"].append(O); r["cot"].append(k); r["pul"].append(pu); r["mao"].append((pu, M)); r["ded"].append(g(f"f{l}")); r["palma"].append(pu + M[:, 1] * .05 - M[:, 2] * .03)
        return r

    def resolve(s, t):                                        # corpo ajuda a mao a chegar: inclina e gira o tronco em vez de esticar o braco
        j = s.junta(t); ex = [0.0, 0.0]; A = s.val("ang", t)
        for _ in range(5):
            k = int(np.argmax(j["falta"]))
            if j["falta"][k] < .004 or s.val("m" + "de"[k] + "w", t) < .5: break
            ex[0] = min(13, ex[0] + 70 * j["falta"][k]); ex[1] = max(-26, min(26, ex[1] + (60 if k == 0 else -60) * j["falta"][k])); j = s.junta(t, ex)
        return j


def dois(a, c, l1, l2, polo):                                 # joelho e cotovelo: nunca estica alem do osso
    d = c - a; n = np.linalg.norm(d); m = min(max(n, abs(l1 - l2) + .03), (l1 + l2) * .995); u = d / max(n, 1e-9); c = a + u * m; x = (l1 * l1 - l2 * l2 + m * m) / (2 * m); h = math.sqrt(max(0, l1 * l1 - x * x)); q = polo - u * polo.dot(u); return a + u * x + un(q) * h, c


def quadros(at, t0, n, fps=24, falas=()):
    """estado pronto para o desenho, um por quadro, ja com mola do cabelo, piscar e olhar vivo"""
    R = random.Random(hash(at.tipo) % 97 if False else len(at.tipo)); saida = []; pos = vel = None; prox = t0 + 1.1
    for i in range(n):
        t = t0 + i / fps; j = at.resolve(t); g = lambda c: at.val(c, t); topo = j["cab"][0] + j["cab"][1][:, 1] * .3
        corte = any(t - 1 / fps < c <= t + 1e-6 for c in at.cortes)
        if pos is None or corte: pos = topo.copy(); vel = V(0, 0, 0)
        for _ in range(4): vel += ((topo - pos) * 260 - vel * 15) / fps / 4; pos = pos + vel / fps / 4
        bal = j["cab"][1].T @ (pos - topo); bal = bal * min(1, .10 / max(1e-6, np.linalg.norm(bal))); od, oe = float(g("od")), float(g("oe"))
        if t > prox + .13: prox = t + R.uniform(1.6, 3.4)
        if t > prox and g("pisca") > .5 and g("branco") < .5 and g("feliz") < .5 and od > .2: k = 1 - math.sin(math.pi * (t - prox) / .13); od *= k; oe *= k
        ol = g("olhar"); vv = float(g("vida")); ol = ol + V(.05 * math.sin(int(t * 1.4) * 2.7), .04 * math.sin(int(t * 1.4) * 4.1)) * vv; b = g("boca").copy()
        for a, z, forca in falas:
            if a <= t < z: b[2] = max(.0, forca * abs(math.sin(t * 17) * math.sin(t * 6.1 + 1)))
        q3 = lambda v: [round(float(x), 4) for x in v]; m4 = lambda o, M: q3(o) + q3(M[:, 0]) + q3(M[:, 1]) + q3(M[:, 2])
        saida.append(dict(esp=[m4(*e) for e in j["esp"]], cab=m4(*j["cab"]), **{k: [q3(x) for x in j[k]] for k in ("qua", "joe", "tor", "omb", "cot", "pul")}, pes=[m4(*x) for x in j["pes"]], mao=[m4(*x) for x in j["mao"]], ded=[q3(x) for x in j["ded"]], bal=q3(bal), oculos=float(g("oculos")),
                          rosto=dict(olho=[od, oe, *q3(ol)], sob=[*q3(g("sd")), *q3(g("se"))], sob2=[*q3(g("sc")), 0, 0], boca=q3(b), ext=[float(g("corado")), round(float(g("feliz"))), round(float(g("branco"))), float(g("bocax"))]), _j=j, _t=t))
    return saida


def conferir(at, qs, cortes=(), vistos=None, fps=24):
    """Reprova sem renderizar: mao longe do alvo, pe patinando, pe ou mao debaixo do chao, mao dentro da cabeca, tranco entre quadros."""
    erro = []; ant = None; desl = [0, 0]
    for i, q in enumerate(qs):
        j, t = q["_j"], q["_t"]; ve = vistos is None or vistos(t); corte = any(t - 1 / fps < c <= t + 1e-6 for c in [*cortes, *at.cortes])
        for k in (0, 1):
            nome = "direita" if k == 0 else "esquerda"
            if ve and at.val("m" + "de"[k] + "w", t) > .97 and j["falta"][k] > .025: erro.append((t, f"MAO {nome} longe do alvo: {j['falta'][k] * 100:.0f} cm"))
            pu = j["palma"][k]; d = np.linalg.norm(pu - j["cab"][0]) - at.c["cab"]
            if ve and d < -.012: erro.append((t, f"MAO {nome} dentro da cabeca: {-d * 100:.0f} cm"))
            if ve and pu[1] < .0: erro.append((t, f"MAO {nome} abaixo do chao: {-pu[1] * 100:.0f} cm"))
            pe = j["pes"][k][0]
            if ve and pe[1] < -.03: erro.append((t, f"PE {nome} abaixo do chao: {-pe[1] * 100:.0f} cm"))
            if ant and not corte:
                a = ant["_j"]["pes"][k][0]
                if pe[1] < .012 and a[1] < .012 and not any(x <= t <= y for x, y in at.livre): desl[k] += np.linalg.norm((pe - a)[[0, 2]])
                else: desl[k] = 0
                if desl[k] > .05 and ve: erro.append((t, f"PE {nome} patinando")); desl[k] = 0
                v = np.linalg.norm(j["pul"][k] - ant["_j"]["pul"][k])
                if ve and v > .42: erro.append((t, f"TRANCO na mao {nome}: {v * 100:.0f} cm num quadro"))
            else: desl[k] = 0
        ant = q
    r = []
    for t, m in erro:                                          # junta avisos seguidos
        c = m.split(":")[0]; u = next((x for x in reversed(r) if x[2] == c), None)
        if u and t - u[1] < .2: u[1] = t
        else: r.append([t, t, c, m])
    return r
