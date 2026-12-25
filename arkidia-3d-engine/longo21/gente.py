"""Gente do motor longo V2.1: ombro que avanca para a mao chegar ao ponto de contato (IK), corrida, montaria e elenco de rua. Nao altera ../longo2."""
from contato import *
import contato as _c
CORPO.update(homem=dict(quadril=.84, coxa=.375, canela=.365, tronco=.55, omb=.165, sup=.31, ante=.295, cab=.245, larg=1.10), moca=dict(quadril=.80, coxa=.355, canela=.350, tronco=.52, omb=.140, sup=.30, ante=.285, cab=.250, larg=.90), crianca=dict(quadril=.52, coxa=.220, canela=.215, tronco=.38, omb=.120, sup=.21, ante=.20, cab=.240, larg=.80), forte=dict(quadril=.82, coxa=.365, canela=.355, tronco=.58, omb=.190, sup=.32, ante=.30, cab=.250, larg=1.30))
R0.update(homem=.62, moca=.58, crianca=.42, forte=.62)
# fichas de desenho (boneco.gd): cada tipo usa as medidas de CORPO acima
FICHA = {"heroi": "heroi", "mae": "mae",
         "entregador": dict(base="heroi", r=.245, larg=1.10, cab="gorro", cap=False, roupa="listra", blusa="f2b93b", punho="d99a24", calca="3d4a78", cabelo="c8483c", luz="e07a5c", cordao="f6efe0", pele="c98b62", tenis="3a2a34", sola="f6efe0"),
         "executivo": dict(base="heroi", r=.250, larg=1.30, cab="careca", cap=False, roupa="terno", blusa="4b5a86", punho="3a4668", calca="3a4668", cabelo="8a8494", luz="b0aac0", cordao="fbf6ea", gravata="d8433b", pele="f0c39c", tenis="2b2440", sola="4a4060", ac=["bigode"], barriga=[1.1, 1.22, 1.28, 1.22, 1.1, 1.0, 1.0, 1.0]),
         "ruiva": dict(base="mae", r=.250, larg=.90, cab="rabo", cap=False, roupa="vestido", blusa="7a5bb0", punho="63479a", calca="f0c39c", cabelo="d8693a", luz="f0a070", cordao="f6efe0", pele="f7dcc0", tenis="f6efe0", sola="d8693a"),
         "vovo": dict(base="mae", r=.250, larg=.95, cab="coque", cap=False, roupa="blusa", blusa="5f9f8f", punho="4a8476", calca="6b5a7a", cabelo="d9d6e2", luz="ffffff", cordao="fbf3df", pele="e9b48c", tenis="6b4a5a", sola="e9ddcc", ac=["grau"]),
         "menino": dict(base="heroi", r=.240, larg=.80, g=.84, cab="cachos", cap=False, roupa="listra", blusa="e8694a", punho="c44f36", calca="3f6470", cabelo="3a2430", luz="6a4a5a", cordao="fbf3df", pele="a86a48", tenis="f6efe0", sola="e8694a"),
         "estudante": dict(base="mae", r=.250, larg=.90, cab="longo", cap=False, roupa="camisa", blusa="f0b93a", punho="d89a24", calca="4c5a94", cabelo="2b2440", luz="5a5088", cordao="fff6e2", pele="d9a074", tenis="d8433b", sola="f6efe0")}
TIPO = dict(heroi="heroi", mae="mae", entregador="homem", executivo="forte", ruiva="moca", vovo="moca", menino="crianca", estudante="moca")


class Gente(Ator):
    """Ator com ombro vivo: quando a mao presa nao chega, o ombro avanca ate 7 cm antes de o tronco inclinar. Assim a palma encosta sem esticar o braco."""
    OMBRO = .07

    def __init__(s, nome, tipo, **ini): super().__init__(nome, tipo, **ini); s.presa = []

    def junta(s, t, ex=(0, 0)):
        j = super().junta(t, ex); G = s.grupo(t) if s.grupo else None; Rr = rot(yaw=float(s.val("ang", t))) @ rot(s.val("tomba", t)[0], 0, s.val("tomba", t)[1])
        if G is not None: Rr = G[:3, :3] @ Rr
        for i, l in enumerate("de"):
            mw = float(s.val(f"m{l}w", t))
            if mw < .3 or j["falta"][i] < .002: continue
            al = s.val(f"m{l}W", t); O = j["omb"][i]; d = al - O; n = np.linalg.norm(d); alcance = (s.c["sup"] + s.c["ante"]) * .995; k = min(s.OMBRO, max(0, n - alcance + .001)) * mw
            if k <= 0: continue
            O = O + d / n * k; Q = j["esp"][-1][1]; co, pu = dois(O, al, s.c["sup"], s.c["ante"], Q @ s.val(f"c{l}", t)); M = j["mao"][i][1]; j["omb"][i] = O; j["cot"][i] = co; j["pul"][i] = pu; j["mao"][i] = (pu, M); j["falta"][i] = float(np.linalg.norm(al - pu)); j["palma"][i] = pu + M[:, 1] * .05 - M[:, 2] * .03
        return j

    def resolve(s, t):
        j = s.junta(t); ex = [0.0, 0.0]
        for _ in range(9):                                     # o que faltar depois do ombro, o tronco resolve
            k = int(np.argmax(j["falta"]))
            if j["falta"][k] < .004 or s.val("m" + "de"[k] + "w", t) < .5: break
            ex[0] = min(18, ex[0] + 70 * j["falta"][k]); ex[1] = max(-30, min(30, ex[1] + (60 if k == 0 else -60) * j["falta"][k])); j = s.junta(t, ex)
        return j

    def corre(s, t0, t1, p1, passo=1.15, fps=24, susto=False, fase=0.0):
        """corrida pela distancia andada: pe no chao nao escorrega, voo entre passos, bracos opostos (ou maos na cabeca, com susto)"""
        p0 = s.val("pos", t0).copy(); p1 = V(*p1); d = p1 - p0; L = np.linalg.norm(d); u = un(d); ang = math.degrees(math.atan2(d[0], d[2])); R = rot(yaw=ang); y = R0[s.tipo]; H = s.c["quadril"]; passo = passo * H / .72; n = max(2, round((t1 - t0) * fps)); s.livre.append((t0, t1)); s.crua(t0, {"ang": ang, "pdw": 1, "pew": 1, "jd": [-.12, 0, 1], "je": [.12, 0, 1]})
        for c in ("pos", "hip", "pdW", "peW", "pdr", "per", "md", "me", "tomba", "esp"): s.k[c] = [q for q in s.k[c] if q[0] < t0]
        S = passo * 2; k = lambda c, t, v, e="reto": s.k[c].append((t, np.array(v, float), e))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n; x = L * i / n; k("pos", t, p0 + u * x)
            for l, of, lado in (("d", 0.0, -.085), ("e", .5, .085)):
                c = x / S + of + fase; m = math.floor(c); f = c - m; du = .36; base = p0 + R @ V(lado, 0, 0); onde = lambda q: base + u * ((q - of - fase) * S + du * S * .5)
                if f < du: k(f"p{l}W", t, onde(m)); k(f"p{l}r", t, [18 * max(0, f / du - .55) / .45, 0])
                else: w = (f - du) / (1 - du); e = w * w * (3 - 2 * w); q = onde(m) + (onde(m + 1) - onde(m)) * e; q[1] = .30 * H / .72 * math.sin(math.pi * min(1, w * 1.05)) ** .8 * (1 - .35 * w); k(f"p{l}W", t, q); k(f"p{l}r", t, [62 * math.sin(math.pi * w) * (1 - w) + 18 * (1 - w) - 14 * w * (1 - w), 0])
            g = (x / S + fase) * math.tau; k("hip", t, [0, -.05 + .035 * math.cos(2 * g + 2.4), .02]); k("tomba", t, [12, 0]); k("esp", t, [6, 9 * math.sin(g), 0])
            if susto: a = .02 * math.sin(g * 2); k("md", t, [-.35, H + s.c["tronco"] + .34 + a, .06]); k("me", t, [.35, H + s.c["tronco"] + .34 - a, .06])
            else: b = math.sin(g + .5); k("md", t, [-.24, y + .24 + .10 * max(0, b), .10 + .24 * b]); k("me", t, [.24, y + .24 + .10 * max(0, -b), .10 - .24 * b])
        for c in ("fd", "fe"): s.crua(t0, {c: MAO["aberta" if susto else "punho"]})
        return s


class Coisa(Trilha):
    """objeto que participa do contato (comida gigante, geladeira): bolas(t) -> {nome: (centro, raio, moleza)}; moleza 0 = duro, so o outro amassa"""
    def __init__(s, nome, bolas_, **canais): super().__init__(canais); s.nome = nome; s.tipo = "coisa"; s.f = bolas_; s.cortes = []; s.livre = []; s.grupo = None
    def poe(s, t, **a): s.cortes.append(t); return Trilha.crua(s, t - 1e-3, a)
    def junta(s, t): return dict(bolas=s.f(s, t))
    resolve = junta
    def quadros(s, t0, n, fps=24): return [dict(_j=s.junta(t0 + i / fps), _t=t0 + i / fps) for i in range(n)]


def montado(cao, alto=.86, tras=.0):
    """grupo para Gente.grupo: assento no dorso do cachorro (atras da coleira); acompanha galope, salto e inclinacao"""
    def G(t):
        j = cao.resolve(t); E = j["esc"]; c, Q = j["esp"][4]; Q = Q / E; M = np.eye(4); M[:3, :3] = Q; M[:3, 3] = c + Q @ V(0, .150 * E * alto, (-.055 - tras) * E); return M
    return G


def redea(cao, lado, onde=.52):
    """ponto da coleira na nuca, para a mao de quem monta"""
    def f(t):
        j = cao.resolve(t); E = j["esc"]; c, Q = j["esp"][4]; Q = Q / E; o, H = j["cab"]; H = H / E; a0 = c + Q @ V(0, .02, .02) * E; a1 = o + H @ V(0, -.02, -.05) * E; ax = un(a1 - a0); ce = a0 + (a1 - a0) * onde; sx = Q[:, 0]; sz = np.cross(sx, ax); sz = un(sz) * (1 if sz @ (Q[:, 1] - Q[:, 2]) > 0 else -1); a = lado * .42; n = un(sx * math.sin(a) + sz * math.cos(a)); return ce + n * .124 * E, n, ax * .9 + sx * -lado * .2
    return f


def raiz21(at, t, d):                                            # direcao do mundo -> corpo, tambem para quem esta montado
    R = rot(yaw=float(at.val("ang", t)))
    G = at.grupo(t) if at.grupo else None
    if G is not None: R = G[:3, :3] @ R
    return R.T @ un(V(*d))


_c.raiz = raiz21
