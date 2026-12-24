"""LINGUAGEM DE DIRECAO do perfil YouTube Long. Os tempos sao os segundos do audio do episodio; cada plano converte para o tempo dele.

    from direcao_longa import *
    P(28.9, "aula", G, A("ele", (0, 0, .5), [("bravo", 29.4)]), O("coxinha", (0, .7, 1), esc=K((29, 0), (29.3, 1, "mola"))), sons=[("plop", 29)])
    salvar("episodios/NOME", titulo=..., musica=[(0, "aventura", .8), ...])

papel(): folha do caderno com a mao desenhando (ou apagando) e o desenho virando objeto. nasce(): objeto surge com fumaca e brilho. desenhando(): ator com caderno e lapis."""
import json
import math

UN = .0049
PLANOS, SONS_MUDOS = [], []


class K(list):
    """Chaves (tempo do audio, valor[, curva])."""
    def __init__(self, *k):
        super().__init__(k)


def _k(v, T):
    if isinstance(v, K):
        return [[round(q[0] - T, 3), list(q[1]) if isinstance(q[1], tuple) else q[1], *q[2:]] for q in v]
    return [[-99, list(v) if isinstance(v, tuple) else v]]


ALTURA = {"ele": 1.80, "mae": 1.93, "prof": 1.93, "viz": 2.05, "rab": 1.36, "aj1": 1.2, "aj2": 1.2, "aj3": 1.2, "cr1": 1.45, "colega": 1.75, "colega2": 1.75}


def _cabecas(cam, atores, zoom=1.0):
    """Sobe a camera quando o enquadramento corta a cabeca de alguem do primeiro plano."""
    (cx, cy, cz), (ax, ay, az), fov = cam
    sobe = 0.0
    for a in atores:
        q = a.get("q")
        if q not in ALTURA or a.get("fundo") or a.get("gira"):
            continue
        ps = [k[1] for k in a["pos"]]
        for x, y, z in ps[:1] + ps[-1:]:
            d = cz - z
            if y > .3 or y < -.5 or d < .8:
                continue
            h = d * math.tan(math.radians(fov / 2)) / zoom
            m = cx + (ax - cx) * d / max(.1, cz - az)
            if abs(x - m) < h * 1.6:
                sobe = max(sobe, ALTURA[q] - (.13 if a.get("atras") else 0) + y + .03 - (cy + (ay - cy) * d / max(.1, cz - az) + h))
    sobe = min(sobe, .45)
    return cam if sobe <= 0 else [[cx, round(cy + sobe * .6, 3), cz], [ax, round(ay + sobe, 3), az], fov]


def A(q, pos, acoes=(), **c):
    for x in acoes:                                                 # quem comemora sorri
        if x[0] == "comemorar" and len(x) > 1 and "boca" not in c and q not in ("rab", "aj1", "aj2", "aj3"):
            c.update(boca=K((x[1], "sorriso"), (x[1] + .15, "feliz"), (x[1] + 1.7, "feliz"), (x[1] + 1.8, "sorriso")), olhos=K((x[1], "normal"), (x[1] + .15, "feliz"), (x[1] + 1.7, "feliz"), (x[1] + 1.8, "normal")))
            break
    return dict(q=q, pos=pos, acoes=acoes, **c)


def O(o, pos, **c):
    return dict(q="obj", o=o, pos=pos, **c)


FIXOS = {"q", "o", "n", "par", "larg", "alto", "sombra", "passada", "sem_passo", "chao", "fundo", "vida", "fase", "porta_mao"}


def P(em, cena, cam, *atores, sons=(), hora=None, cams=None, ritmo=None, cob=True, zoom=None, treme=(), tipos=None, porta=None, pan=None, foca=False, livre=False):
    lista = []
    for a in atores:
        for a in (a if isinstance(a, list) else [a]):
            d = {}
            for c, v in a.items():
                if c in FIXOS:
                    d[c] = v
                elif c == "acoes":
                    if v:
                        d[c] = [[x[0], -1 if len(x) < 2 or x[1] is None else round(x[1] - em, 3), *x[2:]] for x in ((y,) if isinstance(y, str) else y for y in v)]
                else:
                    d[c] = _k(v, em)
            lista.append(d)
    if cena != "papel":                                             # quem esta mais longe e desenhado antes
        lista.sort(key=lambda a: a["pos"][0][1][2])
    zz = max([v[1][0] for v in zoom], default=1) if isinstance(zoom, K) else 1.0
    if not livre and cena != "papel" and not cob:
        cam = _cabecas(cam, lista, zz)
        cams = cams and [(c[0], _cabecas(c[1], lista, max([v[1][0] for v in c[2]]) if len(c) > 2 else 1.0), *c[2:]) for c in cams]
    if tipos is None and cob and cena in ("mansao", "quarto", "sala", "aula"):
        tipos = ["medio", "close", "plano"] if cena in ("quarto", "mansao") else ["medio", "close", "baixo"]
    d = dict(cena=cena, camera=cam, atores=lista)
    if hora:
        d["hora"] = hora
    if zoom:
        d["zoom"] = _k(zoom, em)
    if pan:
        d["pan"] = _k(pan, em)
    if porta:
        d["porta"] = _k(porta, em)
    if treme:
        d["treme"] = [[round(t - em, 3), n, f] for t, n, f in treme]
    if cams:
        d["cams"] = [dict(t=0 if i == 0 else round(c[0] - em, 3), camera=c[1], **({"zoom": _k(c[2], em)} if len(c) > 2 else {})) for i, c in enumerate(cams)]
    p = dict(id="", cena=cena, em=em, dir=d, sons=[[s[0], round(s[1] - em, 3), s[2] if len(s) > 2 else .8, s[3] if len(s) > 3 else None] for s in sons])
    if cams or not cob:
        p["cobertura"] = False
    if ritmo:
        p["ritmo"] = ritmo
    if tipos:
        p["tipos"] = tipos
    if foca:
        p["foca_atras"] = True
    PLANOS.append(p)
    return p


def Z(t0, t1, a=1.0, b=1.07, x=.5, y=.45):
    return K((t0, (a, x, y)), (t1, (b, x, y), "reto"))


def nasce(o, t, pos, esc=1.0, larg=200, fumo=1.0, **c):
    """Desenho vira realidade: surge com mola, fumaca e brilho."""
    x, y, z = pos
    return [O("aura", (x, y, z - .05), n=f"a{t}", esc=K((t - .05, 0), (t + .2, fumo * esc, "mola"), (t + .9, fumo * esc)), alfa=K((t, .9), (t + 1.0, 0))),
            O(o, pos, n=c.pop("n", f"n{t}"), esc=K((t, .001), (t + .28, esc, "mola")), larg=larg, **c),
            O("fumaca", (x, y, z + .05), n=f"f{t}", esc=fumo * esc, v=K((t - .05, 0), (t + .75, 1, "reto"))),
            O("brilho", (x, y, z + .06), n=f"b{t}", esc=esc, v=fumo * .5, alfa=K((t - .05, 0), (t, 1), (t + .8, 1), (t + 1.3, 0)))]


def some(o, t, pos, esc=1.0, n="", **c):
    x, y, z = pos if len(pos) == 3 and not isinstance(pos[0], (tuple, list)) else pos[-1][1]      # quem some andando some onde parou
    return [O(o, pos, n=n, esc=K((t, esc), (t + .10, esc * 1.12), (t + .30, .001)), **c), O("fumaca", (x, y, z + .05), n=f"s{t}{n}", esc=esc, v=K((t + .05, 0), (t + .8, 1, "reto"))), O("farelo", (x, y, z + .06), n=f"r{t}{n}", esc=esc, v=K((t + .05, 0), (t + .9, 1)), alfa=K((t, 0), (t + .1, 1), (t + .9, 0)))]


def desenhando(t0, t1, seg="caderno", lapis="lapis"):
    """Canais do ator em pe com o caderno numa mao e o lapis riscando com a outra."""
    k, t, i = [(t0 - .3, (50, 34, 8))], t0, 0
    while t < t1:
        k.append((round(t, 2), (50 + 4 * math.sin(i * 2.1), 32 + 9 * math.sin(i * 1.7), 4 + 9 * math.cos(i * 2.6)), "reto"))
        t, i = t + .11, i + 1
    k.append((t1, (50, 36, 10)))
    return dict(segura_e=seg, segura=lapis, mao_e=(42, 24, 26), mao_d=K(*k), am=0.0)


CAM_PAPEL = [[[0, .02, 2.75], [0, 0, 0], 30], [[-.42, -.30, 2.0], [-.06, .02, 0], 31], [[.40, .26, 2.1], [.08, .0, 0], 31]]


def papel(em, *itens, vida=(), com="lapis", de="ele", cam=0, sons=(), apaga=False, cams=None, extra=(), zoom=None, treme=()):
    """itens: (objeto, escala, x, y da base, largura, altura, inicio, fim[, par]). vida: (indice, instante, escala) = o desenho salta da folha."""
    at, mao, s, sv = [], [], list(sons), {v[0]: v for v in vida}
    for i, q in enumerate(itens):
        o, e, x, y, w, h, a, b = q[:8]
        par = q[8] if len(q) > 8 else {}
        at.append(O(o, (x, y, .01), n=f"d{i}", esc=e, larg=w, par=par, des=1.0, rev=K((a, 1.0 if apaga else 0.0), (b, 0.0 if apaga else 1.0, "reto")), alfa=K((sv[i][1], 1), (sv[i][1] + .15, .25)) if i in sv else 1.0))
        n = max(2, int((b - a) / .10))
        for j in range(n + 1):
            u = j / n
            v = 1 - u if apaga else u
            mao.append((round(a + (b - a) * u, 3), (x + (v * 1.12 - .55) * w * e * UN, y + h * e * UN * (.5 + .40 * math.sin(j * 2.3)), .06), "reto"))
        s += [("borracha" if apaga else "lapis", a, .9, b - a)]
    if mao:
        a, b = mao[0][0], mao[-1][0]
        p0, p1 = mao[0][1], mao[-1][1]
        mao = [(a - .30, (p0[0] + .5, p0[1] - .9, .06)), *mao, (b + .30, (min(p1[0] + .55, .9), p1[1] - .95, .06))]
        at.append(O("mao_lapis", K(*mao), esc=.72, par=dict(com=com, de=de), larg=600))
    for i, t, e in vida:
        o, _, x, y, w = itens[i][:5]
        at += nasce(o, t, (x, y - .03, .22), e, larg=w, fumo=.8, par=itens[i][8] if len(itens[i]) > 8 else {})
        s += [("magico", t - .05, .55), ("plop", t, .9)]
    return P(em, "papel", CAM_PAPEL[cam], *at, *extra, sons=s, cob=False, cams=cams, zoom=zoom or Z(em, em + 4, 1.0, 1.08), treme=treme)


def salvar(ep, musica, fim, silencios=(), crescendos=(), cortes=(), **dados):
    abc = "abcdefghijklmnopqrstuvwxyz"
    PLANOS.sort(key=lambda p: p["em"])
    for i, p in enumerate(PLANOS):
        p["id"] = abc[i // 676] + abc[i // 26 % 26] + abc[i % 26]
        p["falas"] = []
    def dono(t):
        return max((p for p in PLANOS if p["em"] <= t + .02), key=lambda p: p["em"])["id"]
    rot = dict(perfil="ARKIDIA_YOUTUBE_LONG", idioma="pt", fps=24, fim_preto=0, legenda="adulto", variacao=0, visual="2d", palco="historia", vozes={"narrador": {"mistura": {"pm_alex": 1}, "tom": 0}},
               narracao_inteira=dict(audio="narracao.flac", palavras="palavras.json", sobra=fim), silencios=[list(x) for x in silencios], crescendos=[list(x) for x in crescendos], cortes_musica=[list(x) for x in cortes],
               musica=[[dono(t), c, g] for t, c, g in musica], **dados, planos=PLANOS)
    json.dump(rot, open(ep + "/roteiro.json", "w"), ensure_ascii=False, indent=1)
    T = [p["em"] for p in PLANOS]
    longos = [(a, round(b - a, 1)) for a, b in zip(T, T[1:]) if b - a > 5]
    print(len(PLANOS), "planos; longos demais:", longos)
