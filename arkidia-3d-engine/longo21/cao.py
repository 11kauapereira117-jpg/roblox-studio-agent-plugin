"""Cachorro do motor longo V2.1. Mesmo principio da gente (atuacao.py): tudo resolvido em numeros antes de desenhar. Medidas em metros na escala 1 (ombro a 0,50 m);
o canal `esc` muda o tamanho do bicho inteiro sem mudar as proporcoes. A passada nasce da distancia andada: pata no chao nunca escorrega."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../longo2"))
from atuacao import *
BC = dict(pos=[0, 0, 0], ang=0, esc=1, tomba=[0, 0], alt=0, senta=0, frente=0, esp=[0, 0, 0], pesc=[0, 0], cab=[0, 0, 0], cauda=[55, 26, 2.6], orelha=0, boca=0, ofega=0, lingua=0, sorri=.5, od=1, oe=1, feliz=0, olhar=[0, 0], sob=[0, 0], vida=1,
          p0=[-.085, 0, .20], p1=[.085, 0, .20], p2=[-.095, 0, -.27], p3=[.095, 0, -.27], p0w=0, p1w=0, p2w=0, p3w=0, p0W=[0, 0, 0], p1W=[0, 0, 0], p2W=[0, 0, 0], p3W=[0, 0, 0])
FC = dict(normal=dict(od=1, oe=1, feliz=0, sob=[0, 0], boca=0, ofega=0, lingua=0, sorri=.5, orelha=0), alegre=dict(od=1.05, oe=1.05, feliz=0, sob=[.4, -.2], boca=.45, ofega=.25, lingua=1, sorri=1, orelha=.25), carinho=dict(od=0, oe=0, feliz=1, sob=[.3, -.3], boca=.25, ofega=.1, lingua=.6, sorri=1, orelha=-.4),
          curioso=dict(od=1.15, oe=1.15, feliz=0, sob=[.8, -.2], boca=0, ofega=0, lingua=0, sorri=.2, orelha=.9), susto=dict(od=1.3, oe=1.3, feliz=0, sob=[1.1, -.6], boca=.2, ofega=0, lingua=0, sorri=-.6, orelha=1.0), culpa=dict(od=.85, oe=.85, feliz=0, sob=[.3, -1.0], boca=0, ofega=0, lingua=0, sorri=-.5, orelha=-.7), bravo=dict(od=.8, oe=.8, feliz=0, sob=[-.4, 1.0], boca=.1, ofega=0, lingua=0, sorri=-.3, orelha=.6))
# defasagem de cada pata (de, dd, te, td), fracao no chao, comprimento da passada
MODO = {"anda": ((.0, .5, .75, .25), .64, .52), "trote": ((.0, .5, .5, .0), .48, .85), "galope": ((.50, .60, .0, .10), .34, 1.75)}


class Cao(Trilha):
    def __init__(s, nome="cao", **ini): Trilha.__init__(s, BC); s.nome = nome; s.tipo = "cao"; s.vai_ = []; s.cortes = []; s.livre = []; s.grupo = None; s.poe(-999, **ini)
    def poe(s, t, **a): s.cortes.append(t); return Trilha.crua(s, t - 1e-3, a)
    def rosto(s, t, nome, dur=.18, **m): return s.faz(t, dur, {**FC[nome], **m}, "chega")

    def vai(s, t0, t1, p1, modo="trote", est="reto", ang=None):
        """anda, trota ou galopa em linha reta ate p1; as patas saem da distancia percorrida"""
        p0 = s.val("pos", t0).copy(); p1 = V(*p1); d = p1 - p0
        if ang is None: ang = math.degrees(math.atan2(d[0], d[2]))
        a0 = float(s.val("ang", t0)); ang = a0 + (ang - a0 + 180) % 360 - 180; s.faz(t0, min(.25, t1 - t0), {"ang": ang}); s.faz(t0, t1 - t0, {"pos": p1}, est); s.vai_.append((t0, t1, p0, p1, ang, modo)); return s

    def passada(s, t):                                        # (pata -> (ponto no mundo, inclinacao)), fase, modo
        for t0, t1, p0, p1, ang, modo in s.vai_:
            if t0 <= t <= t1 + 1e-6:
                e = float(s.val("esc", t)); off, du, S = MODO[modo]; S = S * e; L = np.linalg.norm(p1 - p0); x = np.linalg.norm(s.val("pos", t) - p0); dr = un(p1 - p0); R = rot(yaw=ang); r = {}
                for i in range(4):
                    h = R @ (V(*BC[f"p{i}"]) * e); c = x / S - off[i] + 1; k = math.floor(c); u = c - k; onde = lambda n: p0 + h + dr * min(L, max(0, (n - 1 + off[i] + du / 2) * S))
                    if u < du: r[i] = (onde(k), 0)
                    else: w = (u - du) / (1 - du); q = onde(k) + (onde(k + 1) - onde(k)) * (w * w * (3 - 2 * w)); m = min(1, np.linalg.norm(onde(k + 1) - onde(k)) / (.3 * S)); r[i] = (q + V(0, (.10 if modo == "anda" else .15 if modo == "trote" else .22) * e * math.sin(math.pi * w) * m, 0), 45 * math.sin(math.pi * w) * m)
                b = min(1, (t - t0) / .12, max(0, (t1 - t) / .12)); return r, x / S, modo, b
        return None

    def junta(s, t):
        g = lambda c: s.val(c, t); E = float(g("esc")); vd = float(g("vida")); tb = g("tomba"); R = rot(yaw=float(g("ang"))) @ rot(tb[0], 0, tb[1]); o = g("pos"); G = s.grupo(t) if s.grupo else None
        if G is not None: R = G[:3, :3] @ R; o = G[:3, :3] @ o + G[:3, 3]
        ps = s.passada(t); dy = pit = 0.0; flex = 0.0
        if ps:
            f, md, b = ps[1] * math.tau, ps[2], ps[3]
            if md == "galope": dy = .055 * math.sin(f + 2.2) * b; pit = -7 * math.sin(f + .6) * b; flex = 13 * math.sin(f + 1.9) * b
            elif md == "trote": dy = .018 * math.cos(f * 2) * b
            else: dy = .008 * math.cos(f * 2) * b
        se = float(g("senta")); fr = float(g("frente")); al = float(g("alt")) + dy; resp = math.sin(t * (3 if not g("ofega") else 9)) * vd; w = lambda p: o + R @ (V(*p) * E)
        qd = V(0, .455 + al - .235 * se + .0 * fr, -.235 + .06 * se); pt = V(0, .490 + al + .03 * se - .22 * fr, .195 - .075 * se + .02 * fr); q = rot(pit); mei = (qd + pt) / 2; qd = mei + q @ (qd - mei); pt = mei + q @ (pt - mei); es = g("esp"); B = []; n = 5; ei = un(pt - qd)
        for i in range(n):
            u = i / (n - 1); p = qd + (pt - qd) * u; k = math.sin(math.pi * u); p = p + V(-es[1] * .0016 * k, (es[0] + flex) * .0022 * k + .002 * resp * k, 0); ta = un(ei + V(0, (es[0] + flex) * .0085 * (.5 - u) * 2, 0)); X = un(np.cross([0, 1, 0], ta)); X = rot(roll=es[2] * u) @ X; Y = np.cross(ta, X); B.append((w(p), R @ np.stack([X, Y, ta], 1) * E))
        c, Q = B[-1]; Q0 = Q / E; pc = g("pesc"); nk = Q0 @ rot(float(pc[0]), float(pc[1])) @ un(V(0, .82, .62)); cc = c + Q0[:, 1] * .02 * E + nk * .275 * E; cb = s.val("cab", t - .03); yaw = float(g("ang")); H = (G[:3, :3] if G is not None else np.eye(3)) @ rot(yaw=yaw + pc[1] * .5) @ rot(tb[0] * .3, 0, tb[1] * .5) @ rot(cb[0] + 1.2 * math.sin(t * 2.3) * vd + (pit * -.4), cb[1], cb[2])
        hb = (cc + V(0, .004 * resp * E, 0), H * E); P = []; F2 = []
        for i in range(4):
            sg = -1 if i % 2 == 0 else 1; fw = float(g(f"p{i}w")); a = V(*g(f"p{i}")); ti = 0
            if i >= 2: a = a + V(sg * .035 * se, 0, .20 * se)
            else: a = a + V(0, 0, -.045 * se + .10 * fr)
            a = w(a)
            if ps: a, ti = ps[0][i]; 
            if fw > 0: a = a * (1 - fw) + g(f"p{i}W") * fw
            FR = rot(yaw=yaw) @ rot(ti) if G is None else R @ rot(ti)
            if i < 2:
                sh = c + Q0 @ (V(sg * .088, -.045, -.015) * E); wr = a + FR @ (V(0, .075, 0) * E); j, wr2 = dois(sh, wr, .205 * E, .205 * E, R @ V(sg * .15, 0, -1)); P.append([sh, j, wr2, wr2 - FR @ (V(0, .045, 0) * E), (wr2 - FR @ (V(0, .075, 0) * E), FR * E)]); F2.append(np.linalg.norm(wr - wr2))
            else:
                h, Qh = B[0]; hi = h + (Qh / E) @ (V(sg * .082, -.015, .035) * E); hk = a + FR @ (V(0, .145, -.055) * E); j, hk2 = dois(hi, hk, .19 * E, .19 * E, R @ V(sg * .25 * (1 + se), 0, 1)); P.append([hi, j, hk2, hk2 + FR @ (V(0, -.100, .050) * E), (hk2 - FR @ (V(0, .145, -.055) * E), FR * E)]); F2.append(np.linalg.norm(hk - hk2))
        ca = g("cauda"); an = float(ca[0]) + (-18 if ps and ps[2] == "galope" else 0); T = [B[0][0] + (B[0][1] / E) @ (V(0, .055, -.075) * E)]; el = math.radians(an); wa = math.radians(float(ca[1]))
        for i in range(3):
            y = wa * math.sin(t * float(ca[2]) * math.tau - i * .75) * (.6 + .4 * i); e2 = el + i * math.radians(17); T.append(T[-1] + R @ V(math.sin(y) * math.cos(e2), math.sin(e2), -math.cos(y) * math.cos(e2)) * .125 * E)
        return dict(esp=B, cab=hb, patas=P, rabo=T, falta=F2, esc=E, R=R)

    resolve = junta


def quadros_cao(c, t0, n, fps=24):
    R = random.Random(5); S = []; prox = t0 + 1.3; mola = None; vel = None
    for i in range(n):
        t = t0 + i / fps; j = c.junta(t); g = lambda k: c.val(k, t); E = j["esc"]; H = j["cab"][1] / E; o = j["cab"][0]; ab = float(g("orelha")); corte = any(t - 1 / fps < k <= t + 1e-6 for k in c.cortes); alvo = []
        for s in (-1, 1): alvo.append(o + H @ (V(s * (.215 + .02 * ab), .045 + .16 * max(-.6, ab), -.005 - .05 * max(0, -ab)) * E))
        if mola is None or corte: mola = [a.copy() for a in alvo]; vel = [V(0, 0, 0), V(0, 0, 0)]
        OR = []
        for k, s in enumerate((-1, 1)):
            for _ in range(4): vel[k] += ((alvo[k] - mola[k]) * 230 - vel[k] * 13) / fps / 4; mola[k] = mola[k] + vel[k] / fps / 4
            d = mola[k] - alvo[k]; m = np.linalg.norm(d); d = d * min(1, .085 * E / max(1e-6, m)); ra = o + H @ (V(s * .098, .098, -.012) * E); po = alvo[k] + d; do = ra + H @ (V(s * .062, .030 + .03 * max(0, ab), 0) * E); me = (do + po) / 2 + H @ (V(s * .022, .012, .006) * E); pp = po + un(po - me) * .012 * E - V(0, .048 * E * (1 - max(0, ab)), 0)
            for q in (me, pp):                                 # orelha encosta na bochecha em vez de entrar nela
                l = H.T @ (q - o) / E; m2 = math.sqrt((l[0] / .185) ** 2 + (l[1] / .165) ** 2 + (l[2] / .165) ** 2)
                if m2 < 1: q += H @ (l / max(m2, 1e-3) - l) * E
            OR.append([ra, do, me, pp])
        od, oe = float(g("od")), float(g("oe"))
        if t > prox + .13: prox = t + R.uniform(1.5, 3.2)
        if t > prox and od > .2: k = 1 - math.sin(math.pi * (t - prox) / .13); od *= k; oe *= k
        bo = float(g("boca")) + float(g("ofega")) * .5 * (1 + math.sin(t * 26)) ; q3 = lambda v: [round(float(x), 4) for x in v]; m4 = lambda a, M: q3(a) + q3(M[:, 0]) + q3(M[:, 1]) + q3(M[:, 2]); ol = g("olhar")
        S.append(dict(bicho=1, esc=round(E, 4), esp=[m4(*x) for x in j["esp"]], cab=m4(*j["cab"]), patas=[[*[q3(x) for x in p[:-1]], m4(*p[-1])] for p in j["patas"]], rabo=[q3(x) for x in j["rabo"]], orelhas=[[q3(x) for x in l] for l in OR], boca=bo, lingua=float(g("lingua")), sorri=float(g("sorri")), olhos=[od, oe, float(ol[0]), float(ol[1])], feliz=float(g("feliz")), sob=q3(g("sob")), _j=j, _t=t))
    return S
