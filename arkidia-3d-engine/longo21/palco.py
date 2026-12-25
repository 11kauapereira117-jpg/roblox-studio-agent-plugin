"""Palco: escreve uma cena do motor longo V2.1 plano a plano, com pouco texto. Um arquivo por bloco da narracao; o tempo e o do bloco (0 = voz entra).

  P = Palco("02", 35.0, [(0, "cozinha"), (2.75, "cozinha"), (8.4, "quintal", "dia")])     cortes: segundo e lugar de cada plano
  h = P.g("h", "heroi"); P.em(h, 0, (x, y, z), angulo, "alegre")                          pose no comeco do plano (so aparece nos planos em que foi posto)
  pao = P.o("pao", [1, 2], pos=(0, .78, .2), k=.12); P.cresce(pao, 3.0, 1.2, .8)         objeto; cresce/encolhe com peso, mira do poder e som
  P.cam(0, de, para_onde, lente, para=(de2, para_onde2, lente2), foco="h")
  P.grava(PASTA)                                                                         confere em numeros e grava um .json por lugar seguido

Cada plano tem a propria semente (poeira, plateia), entao um plano pode ser refeito sozinho sem mudar os vizinhos."""
import json, random
from gestos import *
from elenco import *
from camera import Camera
F = 24; Id = np.eye(3)
Qt = lambda x: round(x * F) / F
ease = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1.0, max(0.0, u)))


def M4(o, R=Id, k=1.0): k = (k, k, k) if np.isscalar(k) else k; return [round(float(x), 4) for x in (*o, *(R[:, 0] * k[0]), *(R[:, 1] * k[1]), *(R[:, 2] * k[2]))]

def senta(tipo, assento=.42, frente=.26): q = CORPO[tipo]["quadril"]; return dict(hip=[0, assento + .075 - q, 0], pd=[-.10, 0, frente], pe=[.10, 0, frente + .03], jd=[-.12, .5, 1], je=[.12, .5, 1], pdr=[0, -5], per=[0, 5], esp=[4, 0, 0])


class Peca(Trilha):
    """objeto animavel: pos, rot (graus: tomba, vira, rola), k (escala), w (amassa: + achata), v (variante do desenho). seg(t) -> (ponto, giro) prende o objeto em alguem"""
    def __init__(s, nome, v=0, pos=(0, 0, 0), rot=(0, 0, 0), k=1.0, ks=(1, 1, 1), seg=None, oc=None, x=None): super().__init__(dict(pos=pos, rot=rot, k=k, w=0, some=0)); s.nome, s.v, s.ks, s.seg, s.oc, s.x = nome, v, V(*ks), seg, oc, x or {}; s.vo = None
    def lugar(s, t):
        o, R = s.val("pos", t), rot(*s.val("rot", t))
        if s.vo and t > s.vo[0]:                              # solto no ar: sobe, gira, cai, quica uma vez e fica
            t0, v, w, ch, T1 = s.vo; x = min(t - t0, T1); o = o + v * x + V(0, -4.9 * x * x, 0); R = rot(*(w * x)) @ R; y = t - t0 - T1
            if 0 < y < .30: o = o + V(v[0] * .25 * y, .5 * y * (.30 - y) * 9, v[2] * .25 * y)
            elif y >= .30: o = o + V(v[0], 0, v[2]) * .075
        if s.seg: a, B = s.seg(t); o, R = a + B @ o, B @ R
        return o, R
    def voa(s, t, v, w=(0, 0, 0), chao=.02): h = float(s.val("pos", t)[1]) - chao; v = V(*v); s.vo = (t, v, V(*w), chao, (v[1] + math.sqrt(max(0, v[1] ** 2 + 19.6 * h))) / 9.8); return s
    def desenho(s, t):
        o, R = s.lugar(t); k = float(s.val("k", t)); w = float(s.val("w", t)); x = {"v": s.v(t) if callable(s.v) else s.v, **s.x}
        if s.oc: x["oc"] = [float(o[0]), float(o[1]) + .3 * s.oc * k, float(o[2]), s.oc * k]
        if k > 3 and s.nome != "povo": x["grosso"] = True
        return [s.nome, M4(o, R, s.ks * k * V(1 + w * .5, 1 - w, 1 + w * .5)), x]


class Palco:
    def __init__(s, bloco, dur, planos):
        s.b, s.dur = bloco, Qt(dur); s.pl = [(Qt(p[0]), p[1], p[2] if len(p) > 2 else "dia") for p in planos]; s.T = [p[0] for p in s.pl] + [s.dur]; s.at, s.fi, s.vis = {}, {}, {}; s.ps, s.mira, s.po_, s.fig, s.extra = [], [], [], [], []; s.sons, s.fal, s.capas = [], {}, {}; s.n = len(s.pl)
        Trilha.corte = s.T[1:-1]; s.c = Camera(); s.opc = [dict() for _ in s.pl]; s.R = [random.Random(int(bloco) * 100 + i) for i in range(s.n)]; s.lim = {}; s.vol = {}

    def i(s, t): return max(k for k in range(s.n) if s.T[k] <= t + 1e-6)
    # ---- gente e bicho
    def g(s, nome, tipo): a = Gente(nome, TIPO[tipo]); s.at[nome] = a; s.fi[nome] = FICHA[tipo]; s.vis[nome] = set(); return a
    def cao(s, nome="c", **cores): a = Cao(nome); s.at[nome] = a; s.fi[nome] = {"bicho": 1, **cores}; s.vis[nome] = set(); return a

    def em(s, a, i, pos, ang=0, rosto=None, olhar=None, ate=None, **m):
        t = s.T[i]; [s.vis[a.nome].add(k) for k in range(i, (ate if ate is not None else i) + 1)]
        if a.tipo == "cao": a.poe(t, pos=V(*pos), ang=ang, **{**{k: v for k, v in BC.items() if k not in ("pos", "ang", "esc", "vida")}, **m}); a.rosto(t, rosto or "alegre", .01); return a
        y = R0[a.tipo]; a.poe(t, **{**DEPE, "md": [-.225, y, .035], "me": [.225, y, .035], "fd": MAO["solta"], "fe": MAO["solta"], "omb": 0, "oculos": 0, "pisca": 1, "pos": V(*pos), "ang": ang, **m})
        a.rosto(t, rosto or "neutro", .01, **(dict(olhar=olhar) if olhar else {})); return a

    def fala(s, a, t0, t1, forca=.55): s.fal.setdefault(a.nome, []).append((t0, t1, forca))
    def maos(s, a, t, d=None, e=None, dur=.25, forma="aberta", **k):
        if d is not None: a.mao(t, "d", list(d), dur, forma, **k)
        if e is not None: a.mao(t, "e", list(e), dur, forma, **{**k})
    def anda(s, a, t0, t1, p, passo=.40, som=True):              # vira para onde vai, anda e para de pe
        d = V(*p) - a.val("pos", t0); g = math.degrees(math.atan2(d[0], d[2])); g0 = float(a.val("ang", t0)); a.faz(t0, .18, dict(ang=g0 + (g - g0 + 180) % 360 - 180)); a.anda(t0, t1, p, passo); s.para(a, t1); som and s.passos(t0, t1, .36, vol=.22); return a
    def corre(s, a, t0, t1, p, som=True, para=True, **k):
        a.corre(t0, t1, p, **k); para and s.para(a, t1); som and s.passos(t0, t1, .24, vol=.28); return a
    def para(s, a, t, dur=.22):
        y = R0[a.tipo]; f = min(dur, .22); a.faz(t, f, {k: DEPE[k] for k in ("hip", "tomba", "esp", "pdr", "per", "pd", "pe", "jd", "je")} | dict(pdw=0, pew=0)); a.livre.append((t - .05, t + f + .05))
        for l, x in (("d", -.225), ("e", .225)):
            if a.val(f"m{l}w", t) < .5: a.faz(t, f, {f"m{l}": [x, y, .035], f"f{l}": MAO["solta"]})
        return a
    def pula(s, a, t, n=2, alto=.14, dur=.34, cada=.42):          # comemora: agacha, sobe, assenta
        p = a.val("pos", t).copy(); a.livre.append((t - .1, t + n * cada + .2))
        for k in range(n): q = t + k * cada; a.faz(q, dur * .5, dict(pos=p + V(0, alto, 0)), "chega"); a.faz(q + dur * .5, dur * .5, dict(pos=p), "queda"); a.faz(q + dur, .06, dict(hip=[0, -.05, 0])); a.faz(q + dur + .06, .08, dict(hip=[0, 0, 0]))
        return a
    def tremor(s, a, t0, t1, canal="cab", k=(0, 6, 0), cada=.12):   # balanca um canal de um lado para o outro (nao com a cabeca, tremer, rir)
        b = a.val(canal, t0).copy(); i = 0
        while t0 + i * cada < t1 - cada: a.faz(t0 + i * cada, cada, {canal: b + V(*k) * (1 if i % 2 == 0 else -1)}); i += 1
        a.faz(t0 + i * cada, cada, {canal: b}); return a
    def capa(s, a): s.capas[a.nome] = a
    # ---- objetos
    def o(s, nome, planos, **k): p = Peca(nome, **k); p.pl = {planos} if isinstance(planos, int) else set(planos); s.ps.append(p); return p
    def carro(s, planos, x, z, ang=0, cor="e4573d", li=0, k=1.0, y=0): return s.o("carro", planos, v=[cor, li], pos=(x, y, z), rot=(0, ang, 0), k=k, oc=.9)
    def palma(s, a, l="d", alto=.0, frente=.075):               # objeto pousado na palma aberta para cima
        i = "de".index(l)
        def f(t): pu, M = a.resolve(t)["mao"][i]; up = -M[:, 2]; fr = M[:, 1]; return pu + fr * frente + up * (.030 + alto), np.stack([np.cross(up, fr), up, fr], 1)
        return f
    def punho(s, a, l="d", d=(0, .07, -.035)):                  # objeto preso na mao fechada: eixos do mundo do corpo
        i = "de".index(l)
        def f(t): pu, M = a.resolve(t)["mao"][i]; return pu + M @ V(*d), rot(yaw=float(a.val("ang", t)))
        return f
    def duas(s, a, d=(0, 0, .05)):                              # objeto entre as duas maos
        def f(t): j = a.resolve(t); R = rot(yaw=float(a.val("ang", t))); return (j["palma"][0] + j["palma"][1]) / 2 + R @ V(*d), R
        return f

    def poder(s, alvo, t0, t1, r, g=1.0): s.mira.append((alvo, t0, t1, r, g))
    def cresce(s, p, t, para, dur=.8, r=None, som=1.0, g=1.0, mira=True, pan=0, sobe=None):
        """muda o tamanho com preparo, passada do ponto e acomodacao; mira do poder em volta e som proprio de crescer ou encolher. Vale para objeto (k) e cachorro (esc)"""
        c = "esc" if getattr(p, "tipo", "") == "cao" else "k"; de = float(p.val(c, t)); tamanho(p, t, de, para, dur, c); cr = para > de
        if mira:
            fo = (lambda q: p.junta(q)["esp"][2][0]) if c == "esc" else (lambda q: p.lugar(q)[0] + V(0, (sobe if sobe is not None else .3) * float(p.val("k", q)), 0)); rr = r or .7; s.poder(fo, t - .14, t + dur + .05, lambda q: rr * float(p.val(c, q)) + .04, g)
        if som: s.som(t, "@incha" if cr else "@encolhe", .75 * som, max(.25, dur), pan); s.som(t + dur * .72, "plop_grave" if cr else "plop", .8 * som, .7 if cr else 1.4, pan)
        return p
    def zoom(s, a, t, dur=.7, l="d", p=None, abre=True, antes=.3): k = a.c["quadril"] / .66; zoom(a, t, t + dur, l, p or (-.14 * (1 if l == "d" else -1), 1.02 * (.5 + .5 * k), .36), abre, antes); return a
    def som(s, t, q, vol=.6, tom=1.0, pan=0): s.sons.append((round(t, 3), q, vol, tom, pan))
    def passos(s, t0, t1, cada=.33, q="passo_chao", vol=.3, tom=1.0):
        t = t0 + .1
        while t < t1: s.som(t, q, vol, tom * s.R[s.i(t)].uniform(.92, 1.08)); t += cada
    # ---- poeira: nasce num instante, freia e cresce
    def po(s, t0, p, v, r0, r1, vida=.8, al=.9, freio=1.6, sobe=.4): i = s.i(t0 + 1e-3); s.po_.append((i, t0, V(*p), V(*v), r0, r1, vida, al, freio, sobe, s.R[i].random()))
    def baque(s, t, p, n=12, r=.4, raio=1.0, vel=2.5, vida=.8, al=.85):
        R = s.R[s.i(t)]
        for _ in range(n): a = R.uniform(0, math.tau); u = V(math.cos(a), 0, math.sin(a)); s.po(t + R.uniform(0, .05), V(*p) + u * raio * R.uniform(.4, 1), u * vel * R.uniform(.5, 1) + V(0, .5, 0), r * .3, r * R.uniform(.7, 1.2), vida * R.uniform(.8, 1.1), al)
    # ---- plateia barata: lista de (x, z, ang, semente); modo festa, parada, corre
    def povo(s, i, gente, modo="festa", vel=(0, 0, 3.2), desde=None): s.fig.append((i, gente, modo, V(*vel), s.T[i] if desde is None else desde))

    def cam(s, i, de, alvo, fov, para=None, foco="", treme=None, curva="macio", segue=None, tom=None, borra=0, claro=None, giro=0, porta=0): s.c.plano(s.T[i], s.T[i + 1], de, alvo, fov, para=para, foco=foco, treme=treme, curva=curva, giro=giro); s.opc[i] = dict(segue=segue, tom=tom, borra=borra, claro=claro, porta=porta)
    def ombro(s, a, t, alvo, l="d", dist=.60, fora=.20, alto=.07):   # camera atras da mao do gesto, ao lado da cabeca (nunca dentro dela), olhando o alvo
        j = a.junta(t)["mao"]["de".index(l)]; m = j[0] + j[1] @ V(0, .11, 0); lado = rot(yaw=float(a.val("ang", t))) @ V(-1 if l == "d" else 1, 0, 0); return m - un(V(*alvo) - m) * dist + lado * fora + V(0, alto, 0)

    def _foco(s, fim):                                        # P.lim: {lugar: [moveis]}; confere cada lugar com os moveis dele
        d = {k: [x if x else {"_vis": False} for x in v] for k, v in fim.items() if s.at[k].tipo != "cao"}; p, fo = s.c.p, s.c.foco
        for lu in sorted({q[1] for q in s.pl}): e = [i for i in range(len(p)) if s.pl[i][1] == lu]; s.c.p, s.c.foco = [p[i] for i in e], [fo[i] for i in e]; s.c.conferir_foco(d, (s.lim or {}).get(lu, []))
        s.c.p, s.c.foco = p, fo

    def _capa(s, a, t0, n):
        r = []; ang = 12.0; ant = None; x = 0.0
        for i in range(n):
            t = t0 + i / F; j = a.junta(t); c, Q = j["esp"][-1]; H = c.copy(); v = 0 if ant is None else np.linalg.norm((H - ant)[[0, 2]]) * F; ant = H; x += (min(68, v * 17) - x) * .16; L = []; tras = -Q[:, 2]; bai = V(0, -1, 0)
            for k in range(8):
                u = k / 7; an = math.radians(9 + x * (.55 + .45 * u) + (3 + x * .13) * math.sin(t * (5 + x * .06) - u * 3.2) * u); d = bai * math.cos(an) + un(tras * V(1, 0, 1)) * math.sin(an); la = .115 + .13 * u ** .8; ce = c + Q @ V(0, .012, -.085) + d * .66 * u + tras * .055 * math.sin(math.pi * min(1, u * 1.6)); L.append([[round(float(z), 4) for z in ce + Q[:, 0] * la * w + tras * (.018 * math.cos(w * 3.14 * 1.5 + t * 2) * u - .045 * abs(w) * (1 - u))] for w in (-1, -.5, 0, .5, 1)])
            r.append(L)
        return r

    def grava(s, pasta, so=None):
        N = round(s.dur * F); fim = {k: [None] * N for k in s.at}; ruim = []; toca = []
        for i in range(s.n):
            a, b = round(s.T[i] * F), round(s.T[i + 1] * F); tudo = {}
            for k, at in s.at.items():
                if i not in s.vis[k]: continue
                q = quadros_cao(at, s.T[i], b - a, F) if at.tipo == "cao" else quadros(at, s.T[i], b - a, F, s.fal.get(k, ()))
                if k in s.capas: [x.__setitem__("capa", c) for x, c in zip(q, s._capa(at, s.T[i], b - a))]
                if at.tipo != "cao": ruim += [(k, *e) for e in conferir(at, q, [s.T[i]])]
                tudo[k] = (at, q)
            for nm, (pl, f) in s.vol.items():                    # objeto grande que tambem encosta e amassa
                if i in pl: ob = Coisa(nm, lambda _, t, f=f: f(t)); tudo[nm] = (ob, ob.quadros(s.T[i], b - a, F))
            if len(tudo) > 1: toca += [f"plano {i}: {x}" for x in marca(tudo)]
            for k, (_, q) in tudo.items():
                if k in fim: fim[k][a:b] = q
        for e in ruim: print(f"  {e[0]} {e[1]:6.2f}-{e[2]:5.2f}  {e[4]}")
        print(f"bloco {s.b}: defeitos de atuacao {len(ruim)}"); [print("  contato", x) for x in toca]; s.c.conferir(s.dur); any(a.tipo != "cao" for a in s.at.values()) and s._foco(fim)
        partes = []; i0 = 0
        for i in range(1, s.n + 1):
            if i == s.n or s.pl[i][1] != s.pl[i0][1]: partes.append((i0, i)); i0 = i
        for np_, (x, y) in enumerate(partes):
            q = []
            for n in range(round(s.T[x] * F), round(s.T[y] * F)): q.append(s.quadro(n, fim))
            el = {k: s.fi[k] for k in s.at if any(j in s.vis[k] for j in range(x, y))}; nome = f"{s.b}{chr(97 + np_)}"; json.dump(dict(ambiente=s.pl[x][1], elenco=el, quadros=q), open(f"{pasta}/{nome}.json", "w"), separators=(",", ":"), default=float); print("  parte", nome, s.pl[x][1], len(q), "quadros; planos comecam em", [round((s.T[j] - s.T[x]) * F) for j in range(x, y)])
        json.dump(dict(dur=s.dur, cortes=s.T[:-1], sons=sorted(s.sons)), open(f"{pasta}/{s.b}_som.json", "w"))

    def quadro(s, n, fim):
        t = n / F; i = s.i(t); op = s.opc[i]; c = s.c.em(t)
        if op.get("segue"): d = op["segue"](t); c = [c[0] + d[0], c[1] + d[1], c[2] + d[2], c[3] + d[0], c[4] + d[1], c[5] + d[2], *c[6:]]; c = [round(float(z), 4) for z in c]
        k = V(*c[:3]); co = [p.desenho(t) for p in s.ps if i in p.pl and float(p.val("k", t)) > .002 and float(p.val("some", t)) < .5]; ob = []
        for f in s.extra: co += f(t, i) or []
        for i2, gente, modo, vel, t0 in s.fig:
            if i2 != i: continue
            for x, z, ang, se in gente:
                f = (se * .37) % 1; u = t - t0; y = 0; p = V(x, 0, z); po = 0
                if modo == "festa" and u > f * .5: w = math.sin((u + f) * 9.5); po = 1 if w > 0 else 2; y = .07 * max(0, w)
                elif modo == "corre" and u > f * .35: g = (u - f * .35) * (3.1 + f); po = 3 if int(g * 1.7) % 2 else 4; y = .07 * abs(math.sin(g * 1.7 * math.pi)); p = p + vel * (u - f * .35) * (.85 + .3 * f); ang = math.degrees(math.atan2(vel[0], vel[2])) + 8 * math.sin(g)
                else: ang = ang + 3 * math.sin(t * 1.3 + se)
                co.append(["povo", M4((p[0], y, p[2]), rot(yaw=ang)), {"v": [se, po]}])
        for alvo, a, b, r, g in s.mira:
            if a <= t < b and s.i((a + b) / 2) == i:
                p = alvo(t) if callable(alvo) else V(*alvo); rr = r(t) if callable(r) else r; z = un(k - p); x = un(np.cross([0, 1, 0], z)); fo = min(1, (t - a) / .12, (b - t) / .12); ob.append(["poder", M4(p + z * rr * .7, np.stack([x, np.cross(z, x), z], 1)), {"r": rr, "a": max(0, fo), "g": g * max(1, np.linalg.norm(k - p) / 2.6)}])
        L = []
        for i2, t0, p, v, r0, r1, vi, al, fr, so, sm in s.po_:
            x = t - t0
            if i2 != i or not 0 <= x < vi: continue
            u = x / vi; q = p + v * (1 - math.exp(-fr * x)) / fr + V(0, so * x, 0); r = r0 + (r1 - r0) * (1 - (1 - min(1, u * 1.6)) ** 2); al = al * min(1, max(0, (np.linalg.norm(q - k) - r * 1.05) / 1.6 if r > .5 else 1)); L.append([*q, r, al * min(1, x / .07) * min(1, (1 - u) / .35), sm])
        if L: L.sort(key=lambda z: -np.linalg.norm(V(*z[:3]) - k)); co.append(["poeira", M4((0, 0, 0)), {"l": [[round(float(y), 3) for y in z] for z in L[-420:]]}])
        for f in getattr(s, "extrao", []): ob += f(t, i) or []
        gt = {k2: {x: y for x, y in v[n].items() if x[0] != "_"} for k2, v in fim.items() if v[n]}; tm = op.get("tom"); tm = tm(t) if callable(tm) else tm or [1, 1, 1]; cl = op.get("claro"); po = op.get("porta", 0)
        return dict(cam=c, hora=s.pl[i][2], gente=gt, obj=ob, coisas=co, porta=po(t) if callable(po) else po, claro=cl(t) if callable(cl) else cl or 0.0, borra=op.get("borra", 0), tom=[round(float(z), 3) for z in tm])
