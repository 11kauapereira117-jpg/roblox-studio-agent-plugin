"""Kit GELADEIRA (V1.7). blender -b --factory-startup --python-exit-code 1 -P kit_geladeira.py -- PASTA  -> PASTA/geladeira.glb + geladeira_mapa.json
4 casas (caixa de leite, ovo, pote, copinho), objetos de rua, gigantes do tema. "S_gel_*" = parte fixa do cenario; os outros nomes sao pecas soltas."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forma17 import *
MAPA = {"placas": [], "letreiros": [], "luzes": []}; C0 = "S_gel_cidade"; F0 = "S_gel_casco"
mistura = lambda a, b, u: tuple(np.array(hexa(a)) * (1 - u) + np.array(hexa(b)) * u)


def roda(p, em, ang): c, s = math.cos(ang), math.sin(ang); return (em[0] + p[0] * c + p[2] * s, em[1] + p[1], em[2] - p[0] * s + p[2] * c)


class Lugar:
    """Desenha em coordenada local (frente = +z) e coloca girado no mundo."""
    def __init__(s, ob, em, ang=0): s.ob, s.em, s.ang, s.g = ob, em, ang, giro(ang)
    def caixa(s, c, t, cor, mat="m16_plastico", b=.05, g=None): caixa(s.ob, roda(c, s.em, s.ang), t, cor, mat, b, s.g if g is None else s.g @ g)
    def torno(s, perfil, c, cor, mat="m16_plastico", n=32, g=None, **k): torno(s.ob, perfil, roda(c, s.em, s.ang), cor, mat, n, s.g if g is None else s.g @ g, **k)
    def tubo(s, P, r, cor, mat="m16_plastico", n=10): tubo(s.ob, [roda(p, s.em, s.ang) for p in P], r, cor, mat, n)
    def bola(s, c, r, cor, mat="m16_plastico", n=16, oval=(1, 1, 1)): bola(s.ob, roda(c, s.em, s.ang), r, cor, mat, n, oval, s.g)
    def placa(s, c, larg, sem=0): MAPA["placas"].append([*roda(c, s.em, s.ang), s.ang, larg])
    def letreiro(s, tx, c, px, cor): MAPA["letreiros"].append([tx, *roda(c, s.em, s.ang), s.ang, px, cor])


def janela(L, x, y, z, w=.72, h=.95, lado=0, acesa=True, moldura="F2F6F8"):
    g = giro(lado) if lado else None; d = .10; q = lambda a, b, e: roda((a, b, e), (x, y, z), lado)
    L.caixa(q(0, 0, 0), (w + .22, h + .22, d), moldura, "m16_plastico", .045, g); L.caixa(q(0, 0, .035), (w, h, d), "FFD98A" if acesa else "4A6A86", "m16_janela" if acesa else "m16_vidrop", .02, g)
    L.caixa(q(0, 0, .075), (.055, h, .05), moldura, "m16_plastico", .015, g); L.caixa(q(0, .05, .075), (w, .055, .05), moldura, "m16_plastico", .015, g); L.caixa(q(0, -h / 2 - .14, .10), (w + .34, .10, .22), moldura, "m16_plastico", .035, g)


def porta(L, x, z, cor, w=1.05, h=1.95):
    L.caixa((x, h / 2 + .06, z), (w + .26, h + .20, .14), "F2F6F8", "m16_plastico", .06); L.caixa((x, h / 2, z + .06), (w, h, .12), cor, "m16_madeira", .05); L.caixa((x, h * .70, z + .13), (w * .56, h * .28, .04), "FFD98A", "m16_janela", .02); L.bola((x + w * .34, h * .45, z + .16), .055, "E8C25A", "m16_metal", 10); L.caixa((x, .05, z + .38), (w + .5, .12, .70), "D9C08A", "m16_comida", .05)


def leite(em, ang, w, d, h, cor, nome, alto2="E1E8EB", ob=C0, vivo=True):
    """Predio de caixa de leite: corpo branco, faixa de cor com onda, telhado dobrado e aba colada."""
    L = Lugar(ob, em, ang); L.caixa((0, h / 2, 0), (w, h, d), alto2, "m16_papel", .10); L.caixa((0, h * .17, 0), (w + .03, h * .34, d + .03), cor, "m16_papel", .10)
    n = 26                                                                  # onda da faixa, nas 4 faces
    for (lx, lz, a_, c_) in ((0, d / 2 + .017, 0, w), (0, -d / 2 - .017, math.pi, w), (w / 2 + .017, 0, math.pi / 2, d), (-w / 2 - .017, 0, -math.pi / 2, d)):
        x = np.linspace(-c_ / 2 + .06, c_ / 2 - .06, n); V = [roda((q, y, 0), (lx, 0, lz), a_) for q in x for y in (h * .32, h * .355 + h * .022 * math.sin(q * 2.6))]; poe(ob, "m16_papel", [roda(v, em, ang) for v in V], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], hexa(cor), False)
    t = d * .42; hw, hd = w / 2, d / 2; V = [(-hw, h, hd), (hw, h, hd), (hw, h, -hd), (-hw, h, -hd), (-hw, h + t, 0), (hw, h + t, 0), (-hw + d * .30, h + t * .55, 0), (hw - d * .30, h + t * .55, 0)]
    poe(ob, "m16_papel", [roda(v, em, ang) for v in V], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 7), (2, 5, 7), (5, 1, 7), (3, 0, 6), (0, 4, 6), (4, 3, 6)], hexa(cor), False)
    L.caixa((0, h + t + .30, 0), (w, .72, .14), alto2, "m16_papel", .05); L.caixa((0, h + t + .30, 0), (w - .1, .10, .17), "D5DFE4", "m16_papel", .02); L.torno([(.42, 0), (.46, .05), (.46, .26), (.40, .32), (.02, .33)], (w * .16, h + t * .42, d * .27), "E9EEF0", "m16_plastico", 20, giro(math.atan2(t, hd), "x"), onda=(.03, 18, lambda y: 1.0))
    if vivo:
        porta(L, -w * .20, d / 2, "6E8C9C"); colunas = max(2, int(w / 1.55))
        for i in range(colunas):
            for y in np.arange(h * .50, h - .9, 1.75):
                if y > h * .60 or i > 0: janela(L, (i - (colunas - 1) / 2) * (w / colunas), y + .45, d / 2 + .03, acesa=(i * 7 + int(y * 3)) % 4 != 0)
        for y in np.arange(h * .45, h - .8, 1.9):
            for z in ((-d * .22, d * .22) if d > 3 else (0,)): janela(L, w / 2 + .03, y + .3, z, lado=math.pi / 2, acesa=int(y * 5 + z) % 3 != 0); janela(L, -w / 2 - .03, y + .3, z, lado=-math.pi / 2, acesa=int(y * 5 - z) % 3 != 1)
        janela(L, w * .27, h * .17, d / 2 + .05, .9, .95)
    L.placa((0, h + t * .30, hd + .08), w * .80); L.letreiro(nome, (0, h * .40, d / 2 + .06), .0105 * min(1.2, w / 3.6), "FFFFFF" if False else cor)


def ovo(em, ang, r, cor="EFE3CF", chapeu="D9C6A6", ob=C0):
    """Casa de ovo: casca com topo quebrado virado telhado, dentro de uma forminha de papelao."""
    L = Lugar(ob, em, ang); q = np.linspace(-1.15, .62, 18); f = lambda a: r * math.cos(a) * (1 - .10 * math.sin(a)); y0 = r * 1.22
    L.torno([(f(a), y0 + r * 1.28 * math.sin(a)) for a in q] + [(f(.62) * .93, y0 + r * 1.28 * math.sin(.62)), (f(.62) * .90, y0 + r * .4)], (0, 0, 0), cor, "m16_casca", 40)
    a = np.linspace(.60, 1.57, 12); L.torno([(f(.60) * 1.13, y0 + r * .78)] + [(max(.004, f(b) * 1.10), y0 + r * .10 + r * 1.28 * math.sin(b)) for b in a], (0, r * .02, 0), chapeu, "m16_casca", 40, onda=(.06, 9, lambda y: max(0, 1 - (y - y0 - r * .78) / (r * .25))))
    L.torno([(r * .80, 0), (r * 1.02, .06), (r * 1.20, r * .52), (r * 1.13, r * .55), (r * .95, r * .16), (.02, r * .14)], (0, 0, 0), "A79C8C", "m16_papelao", 36, onda=(.045, 8, lambda y: min(1, y * 2)))
    porta(L, 0, r * 1.12, "8E6B52", .95, 1.75); [janela(L, s * r * .62, y0 + .15, r * .80, .62, .70, s * .62) for s in (1, -1)]; L.tubo([(r * .35, y0 + r * 1.0, 0), (r * .35, y0 + r * 1.62, 0)], .17, "B98F76", "m16_plastico", 12); L.placa((0, y0 + r * .74, r * .92), r * 1.0)


def pote(em, ang, r, h, geleia, tampa, nome, ob=C0):
    """Casa de pote de vidro: conteudo colorido, rotulo de papel, tampa de rosca."""
    L = Lugar(ob, em, ang); L.torno([(r * .90, 0), (r, .12), (r, h * .78), (r * .80, h * .90), (r * .80, h * .95)], (0, 0, 0), geleia, "m16_geleia", 40); L.torno([(r * .90, h * .92), (r * .92, h * .94), (r * .92, h * 1.10), (r * .86, h * 1.13), (.02, h * 1.13)], (0, 0, 0), tampa, "m16_metal", 48, onda=(.018, 30, lambda y: 1.0 if y < h * 1.09 else 0))
    a = np.linspace(-.95, .95, 22); V = [(math.sin(b) * (r + .03), y, math.cos(b) * (r + .03)) for b in a for y in (h * .40, h * .72)]; poe(ob, "m16_papel", [roda(v, em, ang) for v in V], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(21)], hexa("F3EBD6"), True)
    porta(L, 0, r * .98, "9A5F50"); [janela(L, s * r * .70, h * .20, r * .74, .60, .70, s * .75) for s in (1, -1)]; L.letreiro(nome, (0, h * .60, r + .06), .0085, "8A3C32"); L.placa((0, h * .47, r + .05), r * 1.05)


def copo(em, ang, r, h, cor, nome, ob=C0):
    """Casa de copinho de iogurte com a tampa de aluminio dobrada."""
    L = Lugar(ob, em, ang); L.torno([(r * .74, 0), (r * .78, .06), (r * .98, h), (r * 1.10, h + .02), (r * 1.10, h + .12), (r * .94, h + .12), (r * .90, h - .25), (.02, h - .22)], (0, 0, 0), cor, "m16_plastico", 40); L.torno([(r * .80, h * .36), (r * .89, h * .70)], (0, 0, 0), "F6F2EA", "m16_papel", 40, tampa=False)
    G = giro(-.55, "x"); L.torno([(r * 1.12, 0), (r * 1.14, .05), (.02, .07)], (0, h + .82, -r * .42), "D5DCE2", "m16_metal", 40, G, onda=(.03, 24, lambda y: 1.0)); porta(L, 0, r * .80, "7A8FA0"); [janela(L, s * r * .62, h * .55, r * .68, .55, .62, s * .75) for s in (1, -1)]; L.placa((0, h * .60, r * .90), r * .95); L.letreiro(nome, (0, h * .86, r * .98), .0085, "55707F")


def poste(em, ang=0):
    """Poste de cenoura: fincada de ponta-cabeca, rama em cima, lampada pendurada."""
    L = Lugar(C0, em, ang); p = [(.06, 0), (.12, .25), (.17, 1.0), (.22, 2.0), (.27, 2.9), (.25, 3.12), (.12, 3.20), (.02, 3.20)]; L.torno(p, (0, 0, 0), "D9843C", "m16_casca", 20, onda=(.05, 5, lambda y: abs(math.sin(y * 6)))); [L.tubo([(0, 3.1, 0), (.18 * math.cos(q), 3.55, .18 * math.sin(q)), (.42 * math.cos(q), 3.85 + .1 * (i % 2), .42 * math.sin(q))], [.05, .045, .015], "6E9A58", "m16_comida", 7) for i, q in enumerate(np.arange(7) * .9)]
    L.tubo([(0, 2.75, .12), (0, 3.0, .55), (0, 2.85, .85)], .035, "7E8B94", "m16_metal", 8); L.torno([(.04, .34), (.10, .30), (.24, .05), (.26, 0)], (0, 2.50, .85), "7E8B94", "m16_metal", 18); L.bola((0, 2.50, .85), .15, "FFE7A8", "m16_luz", 14); MAPA["luzes"].append(list(roda((0, 2.45, .85), em, ang)))


def queijo(L, c, t, cor="E9BE58", semente=0):
    r = np.random.default_rng(semente); L.caixa(c, t, cor, "m16_queijo", .07)


def moveis():
    r = np.random.default_rng(11)
    for x, z, a in ((-4.6, 2.6, 1.2), (4.7, 1.6, -1.25), (-4.4, -4.8, 1.4)):                                   # bancos de queijo
        L = Lugar(C0, (x, .06, z), a); L.caixa((0, .44, 0), (1.9, .20, .62), "E8BC55", "m16_queijo", .07); L.caixa((0, .85, -.27), (1.9, .62, .15), "E8BC55", "m16_queijo", .06); [L.caixa((s * .70, .18, 0), (.22, .36, .52), "D2A244", "m16_queijo", .05) for s in (1, -1)]
    for x, z in ((-5.3, 6.4), (5.4, 5.2), (-5.5, -1.4), (5.5, -3.2), (-3.6, -9.6), (3.9, -10.4)): poste((x, .06, z), 1.57 if x < 0 else -1.57)
    for i in range(120):                                                     # migalhas, ervilhas, granulado: chao nunca liso
        x, z = r.uniform(-11, 11), r.uniform(-14, 9.5); q = i % 5; e = .06 + .07 * r.random()
        if math.hypot(x, z + .5) < 3.0 and q != 1: continue
        if q == 0: bola(C0, (x, .06 + e * .9, z), e * 1.15, "7E9E50", "m16_comida", 10)
        elif q == 1: caixa(C0, (x, .06 + .02, z), (e * 1.5, .05, e * 1.1), "C79A62", "m16_comida", .02, giro(r.random() * 3))
        elif q == 2: tubo(C0, [(x, .09, z), (x + e * 2, .09, z + e)], .028, ("C46A6A", "6E9FC0", "E3C46A", "E8E2D8")[i % 4], "m16_plastico", 6)
        elif q == 3: torno(C0, [(e * 2.2, 0), (e * 2.0, .025), (e * 1.2, .05), (.01, .055)], (x, .062, z), "BFE0EE", "m16_vidrop", 14, None, (1, .8))
        else: caixa(C0, (x, .06 + e * .5, z), (e * 1.4, e * 1.1, e * 1.2), "CFE8F4", "m16_gelo", .03, giro(r.random() * 3))
    for x, z, e in ((-9.4, 7.4, 1.5), (-8.3, 8.6, .9), (10.4, 7.2, 1.2), (-12.6, 1.5, 1.6), (12.4, -1.6, 1.3), (-2.8, -15.5, 1.8), (9.2, 8.8, .7)): caixa(C0, (x, .06 + e * .47, z), (e, e * .95, e * .9), "CBE6F4", "m16_gelo", .16, giro(e * 5))
    L = Lugar(C0, (3.6, .06, -5.6), -.5); L.caixa((0, .55, 0), (1.9, 1.10, .85), "B98F62", "m16_madeira", .05); L.caixa((0, 1.14, 0), (2.1, .10, 1.0), "EDE3CE", "m16_plastico", .04); [L.tubo([(s * .95, .3, .42), (s * .95, 2.45, .42)], .04, "8D6B4A", "m16_madeira", 8) for s in (1, -1)]        # barraca de biscoito
    for i in range(6): L.caixa((-.88 + i * .35, 2.45 + .02, .30), (.35, .06, 1.25), "C98B7C" if i % 2 else "EFE7D8", "m16_pano", .02, giro(.32, "x"))
    for i in range(9): L.torno([(.15, 0), (.17, .03), (.15, .07), (.02, .09)], (-.7 + (i % 5) * .34, 1.19, -.15 + .30 * (i // 5)), "B98048", "m16_comida", 14)
    L.letreiro("BISCOITO", (0, 2.02, .60), .0062, "FFF3DC")


def gigantes():
    r = np.random.default_rng(5); P = Lugar(C0, (0, .06, 0))
    # molho (garrafa), lata, melancia, limao, uva, alface, morango
    P.torno([(1.70, 0), (1.85, .2), (1.85, 7.2), (1.70, 8.2), (.85, 10.0), (.80, 10.6), (.95, 10.62), (.95, 11.6), (.55, 11.8), (.34, 13.4), (.02, 13.5)], (-11.3, 0, -15.5), "B8463C", "m16_plastico", 40); P.torno([(1.88, 2.0), (1.88, 6.0)], (-11.3, 0, -15.5), "EFE3CB", "m16_papel", 40, tampa=False); MAPA["letreiros"].append(["MOLHO", -11.3, 4.2, -13.55, 0, .013, "A8382E"])
    P.torno([(1.35, 0), (1.62, .25), (1.62, 5.6), (1.35, 6.1), (1.38, 6.2), (1.25, 6.1), (.02, 6.05)], (11.6, 0, -13.8), "7FA0B4", "m16_metal", 48); P.torno([(1.635, 1.0), (1.635, 4.8)], (11.6, 0, -13.8), "6C93AE", "m16_plastico", 48, tampa=False)
    def fatia(em, R, esp, ang, casca, branco, polpa, sem=None, abre=math.pi):    # fatia em pe: meia-lua
        L = Lugar(C0, em, ang); n = 30; a = np.linspace((math.pi - abre) / 2, (math.pi + abre) / 2, n)
        for r0, r1, c, m in ((0, R * .86, polpa, "m16_polpa"), (R * .86, R * .92, branco, "m16_comida"), (R * .92, R, casca, "m16_casca")):
            for s in (1, -1): V = [(q * math.cos(b), q * math.sin(b), s * esp / 2) for b in a for q in (r0, r1)]; F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]; poe(C0, m, [roda(v, em, ang) for v in V], [f if s > 0 else f[::-1] for f in F], hexa(c), False)
        V = [(R * math.cos(b), R * math.sin(b), s * esp / 2) for b in a for s in (1, -1)]; poe(C0, "m16_casca", [roda(v, em, ang) for v in V], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], hexa(casca), True)
        if sem:
            for i in range(26): b = r.uniform(.25, 2.9); q = R * r.uniform(.25, .76); L.bola((q * math.cos(b), q * math.sin(b), esp / 2 + .01), .13, sem, "m16_plastico", 8, (.6, 1, .4))
    fatia((-8.8, .06, 5.0), 3.3, 1.1, .95, "5E8A52", "DDE8C6", "D0605A", "3A2C28"); fatia((9.0, .06, 3.2), 2.3, .7, -1.0, "E0C04A", "F6F0D8", "EBD56A")
    for i in range(34):                                                      # cacho de uva
        a, y = r.random() * 6.28, r.random(); q = 1.75 * math.sqrt(1 - .75 * y) * math.sqrt(r.random()); bola(C0, (12.6 + q * math.cos(a), .55 + 2.9 * y, 2.6 + q * math.sin(a) - 6), .58, ("7A6494", "8B73A4", "6A5684")[i % 3], "m16_casca", 14)
    for i in range(9):                                                       # pe de alface no fundo
        a = i * .72 + .3; em = (6.6, .06, -18.2)
        def folha(u, v, a=a): w = (v - .5) * 2; al = u * 4.3; ab = 1.0 + 1.3 * u - .5 * u * u; x = w * (1.0 + 1.0 * u) * .95; z = ab + .22 * w * w + .16 * math.sin(w * 9 + a) * u; return roda((x, al + .25 * math.sin(w * 12) * u, z), em, a)
        grade(C0, folha, 9, 16, lambda u, v: "%02x%02x%02x" % tuple(int(k * 255) for k in mistura("D8E2B8", "7FA35C", min(1, u * .9 + abs(v - .5) * .5))), "m16_folha")
    for x, z, e in ((-13.2, -6.0, 1.25), (-12.0, -8.2, 1.0)): torno(C0, [(.02, 0), (.55 * e, .35 * e), (1.0 * e, 1.5 * e), (.92 * e, 2.1 * e), (.35 * e, 2.4 * e), (.02, 2.42 * e)], (x, .06, z), "C0504E", "m16_morango", 24); [tubo(C0, [(x, .06 + 2.4 * e, z), (x + .7 * e * math.cos(a), .06 + 2.5 * e, z + .7 * e * math.sin(a)), (x + 1.0 * e * math.cos(a), .06 + 2.25 * e, z + 1.0 * e * math.sin(a))], [.16, .13, .02], "7C9E5E", "m16_comida", 6) for a in np.arange(6) * 1.05]
    # fundo: marmita, torre de potes, garrafa d'agua
    P.caixa((1.2, 1.5, -21.5), (7.5, 3.0, 4.5), "A9C6D6", "m16_vidrop", .5); P.caixa((1.2, 3.2, -21.5), (7.9, .5, 4.9), "5F88A8", "m16_plastico", .2); P.torno([(1.7, 0), (1.9, .2), (1.9, 7.5), (1.1, 9.6), (.75, 10.2), (.75, 11.2), (.9, 11.2), (.9, 12.2), (.02, 12.3)], (-4.4, 0, -21.0), "9FCBE0", "m16_vidrop", 36)


def rua():
    """Prateleira de vidro + praca de rodela de laranja + rua de glace pontilhada."""
    n = 1; grade(F0, lambda u, v: (17 - 34 * u, .06, -25 + 38 * v), 34, 38, "A9CFE0", "m16_chaogelo", False); caixa(F0, (0, -.30, 13.1), (34, .75, .35), "DDE8EE", "m16_metal", .10); caixa(F0, (0, -.45, -6), (34, .7, 37.6), "8FB9CC", "m16_vidrop", .05)
    em = (0, .066, -.4); R = 4.2; a = np.linspace(0, 2 * np.pi, 73)
    for r0, r1, c, m, y in ((0, R * .87, "E8973E", "m16_polpa", 0), (R * .87, R * .94, "F6E9CC", "m16_comida", .004), (R * .94, R, "DD8330", "m16_casca", .008)): poe(F0, m, [(q * math.cos(b), em[1] + y, em[2] + q * math.sin(b)) for b in a for q in (max(r0, .001), r1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(72)], hexa(c), False)
    for z in np.arange(-15, 12, 1.55):
        if abs(z + .4) > R + .4: caixa(F0, (0, .075, z), (.24, .035, .85), "F4EFE2", "m16_plastico", .015)
    for s in (1, -1):                                                        # calcada de biscoito
        for i, z in enumerate(np.arange(-15.5, 11, 1.02)): caixa(F0, (s * 4.95, .10, z), (.95, .09, .94), ("CFA872", "C69C66", "D7B380")[i % 3], "m16_biscoito", .06)


def casco():
    """Parede do fundo com nervuras, laterais, grade de ar, luz, prateleira de cima, borracha da porta."""
    grade(F0, lambda u, v: (-17 + 34 * u, -1 + 25 * v, -25), 34, 25, "DCE9F0", "m16_parede", False)
    for x in np.arange(-15, 16, 2.5): caixa(F0, (x, 11.5, -24.8), (.55, 25, .5), "D3E3EC", "m16_parede", .2)
    for s in (1, -1): grade(F0, lambda u, v: (s * 17, -1 + 25 * (v if s > 0 else 1 - v), -25 + 38 * u), 38, 25, "D6E5ED", "m16_parede", False); [caixa(F0, (s * 16.8, y, -6), (.45, .5, 37), "C8DAE4", "m16_plastico", .15) for y in (6.5, 14.5)]
    for i in range(7): caixa(F0, (-3.6 + i * 1.2, 17.5, -24.6), (.75, 3.0, .4), "7C97A8", "m16_plastico", .12)
    caixa(F0, (0, 17.5, -24.9), (10, 4.2, .5), "E8F0F4", "m16_plastico", .3)
    T = "S_gel_teto"; caixa(T, (0, 23.2, -6), (34, .5, 38), "9CC4D6", "m16_vidrop", .1); caixa(T, (0, 23.2, 13.1), (34, .9, .4), "DDE8EE", "m16_metal", .1); caixa(T, (0, 21.9, -14), (9, .7, 3), "EAF2F6", "m16_plastico", .25); caixa(T, (0, 21.5, -14), (8.2, .35, 2.4), "FFF6DC", "m16_luz", .15)
    for i in range(26): r = np.random.default_rng(i); x, z, h = r.uniform(-15, 15), r.uniform(-20, 11), r.uniform(.6, 2.2); torno(T, [(.30, 0), (.20, -h * .4), (.02, -h)][::-1], (x, 22.95, z), "CFEAF6", "m16_gelo", 8)


def fora():
    """A geladeira inteira vista de fora: 3 andares, porta aberta com garrafas, borracha, cozinha escura."""
    G = "S_gel_fora"; W = 17.9
    for s in (1, -1): caixa(G, (s * W, 12, -6), (1.4, 92, 40), "E7EEF1", "m16_plastico", .5)
    caixa(G, (0, 58.5, -6), (37.2, 2.4, 40), "E7EEF1", "m16_plastico", .8); caixa(G, (0, -34.5, -6), (37.2, 3, 40), "E7EEF1", "m16_plastico", .8); caixa(G, (0, 12, -26), (37, 92, 1.2), "CFE0E9", "m16_parede", .3)
    for s in (1, -1): caixa(G, (s * 17.6, 12, 14.4), (1.1, 90, .9), "8FA3B0", "m16_borracha", .3)
    caixa(G, (0, 57.4, 14.4), (36, 1.1, .9), "8FA3B0", "m16_borracha", .3); caixa(G, (0, 56.2, 0), (12, 1.2, 4), "FFF6DC", "m16_luz", .3)
    for y in (46, 23.2, -23): caixa(G, (0, y, -6), (34, .6, 38), "9CC4D6", "m16_vidrop", .1); caixa(G, (0, y, 13.1), (34, 1.0, .5), "DDE8EE", "m16_metal", .1)
    q = Lugar(G, (0, 0, 0)); r = np.random.default_rng(2)
    for y0 in (23.6, -22.6):                                                 # comida gigante nos outros andares
        for i, x in enumerate(np.arange(-13.5, 14, 4.5)):
            k = (i + int(y0)) % 5; z = 4 - 3 * (i % 2); c = ("C9836E", "8DA878", "D9B25E", "8FA9BE", "B88AA0")[(i * 2 + int(abs(y0))) % 5]
            if k == 0: q.torno([(1.9, 0), (2.0, .3), (2.0, 10), (1.0, 13), (.9, 16), (1.1, 16), (1.1, 17.4), (.02, 17.5)], (x, y0, z), c, "m16_plastico", 28)
            elif k == 1: q.caixa((x, y0 + 3.2, z), (4.2, 6.4, 5), c, "m16_vidrop", .5); q.caixa((x, y0 + 6.7, z), (4.5, .8, 5.3), "EDF2F4", "m16_plastico", .2)
            elif k == 2: q.torno([(2.0, 0), (2.1, .3), (2.1, 7.5), (1.7, 8.6), (1.8, 8.7), (1.8, 10), (.02, 10.1)], (x, y0, z), c, "m16_geleia", 28)
            elif k == 3: q.bola((x, y0 + 2.3, z), 2.3, c, "m16_casca", 22); q.bola((x + 2.2, y0 + 1.8, z + 3), 1.8, "D9A04E", "m16_casca", 20)
            else: q.caixa((x, y0 + 5.5, z), (4.0, 11, 4.0), "F1F4F4", "m16_papel", .15); q.caixa((x, y0 + 2.4, z), (4.05, 4.8, 4.05), c, "m16_papel", .15)
    caixa(G, (-8.6, -30, -4), (16.2, 7.6, 34), "BBD6E2", "m16_vidrop", .6); caixa(G, (8.6, -30, -4), (16.2, 7.6, 34), "BBD6E2", "m16_vidrop", .6); [bola(G, (-14 + i * 2.8, -29.5 + (i % 3), 9), 2.1, ("7C9E5E", "C0504E", "D9843C")[i % 3], "m16_casca", 18) for i in range(11)]
    # porta aberta para a direita, com prateleiras e garrafas
    D = Lugar(G, (18.8, 0, 15), 2.50); lp = 34
    D.caixa((-lp / 2 - .3, 12, 0), (lp, 92, 2.6), "E7EEF1", "m16_plastico", .9); D.caixa((-lp / 2 - .3, 12, -1.6), (lp - 3, 88, .8), "D6E4EC", "m16_plastico", .5)
    for y in (-26, -6, 16, 36):
        D.caixa((-lp / 2 - .3, y, -3.6), (lp - 5, 1.0, 4.4), "C6DBE6", "m16_vidrop", .3); D.caixa((-lp / 2 - .3, y + 3.0, -5.8), (lp - 5, 3.4, .45), "B4D0DE", "m16_vidrop", .2)
        for i in range(6): c = ("B8463C", "D9B25E", "7C9E5E", "8FA9BE", "F1F4F4", "B88AA0")[(i + int(y)) % 6]; hh = 9 + 5 * ((i * 7 + int(y)) % 3) / 2; D.torno([(1.7, 0), (1.8, .2), (1.8, hh * .62), (.8, hh * .82), (.8, hh), (.02, hh + .05)], (-5.5 - i * 4.7, y + .5, -3.6), c, "m16_plastico", 20)
    grade(G, lambda u, v: (150 - 300 * u, -37, -40 + 190 * v), 30, 20, "5A4E48", "m16_ladrilho", False); grade(G, lambda u, v: (-170 + 340 * u, -38 + 190 * v, -29), 20, 12, "4E5F78", "m16_plastico", False); caixa(G, (-46, -12, -10), (52, 50, 36), "6B5648", "m16_madeira", .6); caixa(G, (-46, 14, -8), (54, 3, 40), "C9C4BA", "m16_pedra", .5)


def soltas():
    """Pecas que a cena coloca onde quiser (origem no chao, frente = +z)."""
    z = "carimbao"; torno(z, [(.02, .30), (.10, .30), (.13, .34), (.15, .60), (.11, .72), (.17, .86), (.19, 1.0), (.13, 1.12), (.02, 1.14)], (0, 0, 0), "B07A4C", "m16_madeira", 28); caixa(z, (0, .22, 0), (.50, .16, .28), "96613C", "m16_madeira", .035); caixa(z, (0, .10, 0), (.46, .10, .25), "4A4650", "m16_borracha", .02); caixa(z, (0, .035, 0), (.44, .06, .23), "B3201C", "m16_plastico", .02); torno(z, [(.145, .325), (.150, .35), (.145, .375)], (0, 0, 0), "D9B25E", "m16_metal", 28, tampa=False)
    n = "cartela"                                                            # caixa de ovo = maternidade: 2 x 5 bercos
    for i in range(5):
        for j in range(2): torno(n, [(.36, 0), (.42, .04), (.52, .42), (.60, .50), (.60, .54), (.52, .54), (.46, .46), (.36, .16), (.02, .14)], (-2.4 + 1.2 * i, 0, -.6 + 1.2 * j), "A79C8C", "m16_papelao", 24, onda=(.03, 6, lambda y: min(1, y * 3)))
    for i in range(6):
        for j in range(3): torno(n, [(.24, 0), (.22, .30), (.10, .62), (.02, .66)], (-3.0 + 1.2 * i, 0, -1.2 + 1.2 * j), "B3A898", "m16_papelao", 14)
    caixa(n, (0, .03, 0), (6.6, .10, 3.0), "998E7F", "m16_papelao", .04)
    # azeitona de um olho so, com palito
    bola("azeitona", (0, .62, 0), .50, "8C9A4C", "m16_casca", 22, (1, 1.15, 1)); bola("azeitona", (0, .70, .42), .22, "F6F4EC", "m16_plastico", 16, (1, 1, .55)); bola("azeitona", (0, .70, .525), .115, "2A2420", "m16_plastico", 14, (1, 1, .4)); bola("azeitona", (.035, .745, .565), .032, "FFFFFF", "m16_luz", 8); tubo("azeitona", [(0, 1.0, 0), (.05, 1.75, 0)], [.03, .02], "D9B98A", "m16_madeira", 8); torno("azeitona", [(.13, 0), (.10, .05), (.02, .06)], (.012, 1.12, 0), "C0504E", "m16_comida", 12)
    [tubo("azeitona", [(s * .18, .14, .02), (s * .20, 0, .05)], .055, "6E7A3C", "m16_casca", 8) for s in (1, -1)]
    # frente de camera: objetos grandes para a borda do quadro
    for i in range(3): bola("ervilhas", ((0, .55, .95)[i], (.40, .36, .33)[i], (0, .35, -.25)[i]), (.42, .36, .33)[i], ("86A654", "7A9A4A", "90B05E")[i], "m16_casca", 20)
    caixa("gelao", (0, .5, 0), (1.05, 1.0, .95), "CBE6F4", "m16_gelo", .18); caixa("gelao", (.75, .30, .25), (.62, .60, .58), "CBE6F4", "m16_gelo", .12, giro(.6))
    torno("vidro_frente", [(.62, 0), (.70, .08), (.70, 2.0), (.56, 2.3), (.56, 2.45)], (0, 0, 0), "B9704C", "m16_geleia", 32); torno("vidro_frente", [(.63, 2.40), (.64, 2.44), (.64, 2.80), (.02, 2.84)], (0, 0, 0), "C9A24A", "m16_metal", 40, onda=(.02, 28, lambda y: 1.0))
    for k in range(7): grade("folha_frente", lambda u, v, k=k: ((v - .5) * .34 * math.sin(math.pi * min(1, u * .92 + .06)) + math.sin(k * 1.3) * (.2 + u), 1.7 * u - .35 * u * u * (k % 3), .25 * math.cos(k * 2.1) * u + .05 * math.sin(v * 9)), 8, 6, ("7C9E5E", "8DAE6A", "6E8F52")[k % 3], "m16_folha")
    caixa("queijo_frente", (0, .55, 0), (1.5, 1.1, 1.1), "E9BE58", "m16_queijo", .09)
    r = np.linspace(-np.pi / 2, np.pi / 2, 13); torno("pingo", [(max(.003, math.cos(q)), math.sin(q)) for q in r[:7]] + [(1.0 * (1 - u) ** .9 + .001, u * 2.1) for u in np.linspace(.08, 1, 9)], (0, 0, 0), "BFE6F4", "m16_gota", 16)
    bola("tinta", (0, 0, 0), 1.0, "2B2440", "m16_plastico", 10)
    caixa("ervilha_moeda", (0, 0, 0), (.1, .1, .1), "86A654", "m16_casca", .04)


if __name__ == "__main__":
    rua(); casco(); gigantes(); moveis(); fora(); soltas()
    # ruas: x = +-7.6 (frente voltada para o meio), torres ao fundo
    leite((-8.2, .06, -.6), 1.32, 3.6, 3.4, 7.4, "5F86A6", "LEITE"); ovo((-7.4, .06, -5.4), 1.05, 1.65); pote((-7.9, .06, -10.0), .75, 1.75, 5.0, "A85A60", "B99A5C", "GELEIA"); copo((-5.4, .06, -14.6), .40, 1.75, 4.2, "D9C4CC", "IOGURTE")
    leite((8.3, .06, -2.2), -1.25, 3.8, 3.4, 8.6, "8A9E78", "INTEGRAL"); copo((7.3, .06, -6.9), -1.0, 1.6, 3.9, "C4D3DA", "NATURAL"); ovo((7.6, .06, -11.0), -.8, 1.5, "E2C4A4", "B98F6C"); leite((3.1, .06, -16.2), -.14, 3.6, 3.4, 11.5, "A87470", "DESNATADO"); leite((-1.6, .06, -17.4), .08, 4.0, 3.6, 14.0, "6E7FA4", "LEITE"); leite((-8.8, .06, -19.2), .3, 3.4, 3.2, 10.0, "8C80A0", "FRESCO"); leite((10.6, .06, -18.8), -.35, 3.6, 3.2, 12.2, "7C9AA0", "LEITE")
    exporta("geladeira"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + "/geladeira_mapa.json", "w"))
