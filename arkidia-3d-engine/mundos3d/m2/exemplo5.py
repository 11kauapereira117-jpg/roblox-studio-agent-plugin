"""MODELO do padrao aprovado em 30/12/2026: 7 planos em 10 s, cada um com camera diferente. Copiar para cenas2/EPISODIO.py e trocar cidade, elenco, objetos, historia, LEG e SOM. Nao tem roteiro."""
from simples4 import *; from papel5 import folha
F_ = [0, 36, 70, 104, 132, 165, 200, 240]
CARA_ = ("cabeca", "olho", "brilho", "sobr", "fundo", "dentes", "lingua", "labio", "bone", "debrum", "aba", "abertura", "arco", "mecha", "lado", "aro", "haste", "ponte", "fecho", "golab", "gola", "pescoco", "cabelo", "nuca")
def monta(D):
    limpa(); BI = folha(D + "/folha_ex.png", ("OI, MUNDO", "2B3F78"), ("DO", "2B3F78"), ("TÉO", "D8322C")); C = cidade("dia", 3); T = Turma(14, 8, evita=("18A999", "2B3F78")); U = Ual(D + "/ual.npz"); TE = troca(Ator("TEO", D)); P = Papel4(BI, .40, .30); PQ = Papel4(BI, .27, .20, 5); g = T.g; t_ = [f / 24 for f in F_]
    CX = Move(lambda: (caixa("cx", (0, 0, .012), (.42, .32, .024), "C98F55", "blusa", .004), [caixa("cx", (s * .20, 0, .13), (.02, .32, .24), "D9A066", "blusa", .004) for s in (-1, 1)], [caixa("cx", (0, s * .15, .13), (.40, .02, .24), "CF965B", "blusa", .004) for s in (-1, 1)])); AB = [Move(lambda s=s: caixa("ab", (s * .10, 0, 0), (.20, .32, .014), "E0AB72", "blusa", .003)) for s in (-1, 1)]
    Lk = luz("AREA", (-1.8, -3, 2.4), (0, 0, .8), 30, "FFF0DC", 1.8); Lk.visible_camera = False; BX = np.array([1.2, 4.9, -.07])
    def fz(k, i, x, y, *L, cara=None): a = g[k].ato(t_[i]).para(x, y); a.tr = Trilha(U, g[k].c, x, y, [(t_[i] + d if d else t_[i] - 1e-3, *r) for d, *r in L], g[k].k); cara and a.cara(*cara); a.fala_ = L[0][1] == "Idle_Talking_Loop"; return a
    def some_(i, *K): [setattr(g[k].ato(t_[i]), "p", None) for k in K]
    W, WF, J_, ID, TK, SI = "Walk_Loop", "Walk_Formal_Loop", "Jog_Fwd_Loop", "Idle_Loop", "Idle_Talking_Loop", "Sitting_Idle_Loop"
    # 1 costas / 2 lado
    fz(0, 0, -.75, 3.2, (0, W, 0, 1.2, .2)); fz(1, 0, 1.75, 2.6, (0, TK, -75, 1, .4)); fz(2, 0, 2.4, 2.75, (0, TK, 95, 1, 1.6)); fz(3, 0, -1.6, 4.4, (0, WF, 180, 1.2, .5)); fz(4, 0, 1.0, 5.2, (0, W, 0, 1.25, .8)); fz(5, 0, -2.2, 2.2, (0, TK, 60, 1, 2.)); fz(6, 0, -1.6, 2.0, (0, ID, -110, 1)); fz(7, 0, 3.6, 3.4, (0, W, 180, 1.2, .1)); fz(8, 0, -.3, 6.4, (0, WF, 180, 1.1, .9)); fz(9, 0, -3.7, 4.6, (0, W, 0, 1.2)); fz(10, 0, 2.2, 6.2, (0, J_, 0, .5, .2)); some_(0, 11, 12, 13)
    fz(0, 1, 3.7, 2.75, (0, TK, 0, 1)); fz(1, 1, 3.75, 2.2, (0, TK, 180, 1, 1.4)); fz(2, 1, 3.6, .6, (0, WF, 0, 1.2, .4)); fz(3, 1, 4.0, 1.55, (0, ID, 90, 1)); fz(4, 1, 3.6, 4.4, (0, W, 0, 1.2)); some_(1, 5, 6, 7, 8, 9, 10)
    # 3 e 4: rente ao chao, close / 5: olhos do Teo
    for i in (2, 3): fz(0, i, -.6, 7.3, (0, W, 0, 1.2, i * .4)); fz(1, i, 2.5, 7.0, (0, TK, -60, 1, i)); fz(2, i, 1.9, 6.8, (0, TK, 110, 1, i + 1)); fz(3, i, .4, 8.4, (0, WF, 180, 1.2)); fz(4, i, -1.5, 6.6, (0, ID, 30, 1)); fz(5, i, 3.5, 6., (0, W, 0, 1.2))
    fz(0, 4, .2, 7.2, (0, W, 0, 1.2)); fz(1, 4, 2.2, 6.4, (0, TK, -60, 1)); fz(2, 4, 1.6, 6.6, (0, TK, 110, 1, 1)); fz(3, 4, -.6, 7, (0, WF, 180, 1.2)); some_(4, 4, 5)
    # 6 de cima / 7 fuga
    for k, (x, y, a) in enumerate(((-.9, 3.6, -40), (.35, 4.4, -35), (-1.8, 2.6, -20), (2.4, 3.9, 6), (2.5, 2.2, 0), (-.5, 1.7, -30), (-2.3, 4.6, 172), (2.1, 5.5, 178))): fz(k, 5, x, y, (0, ID, 180, 1, k * .3), (.35 + .05 * k, J_, a, .85, k * .1), cara=((t_[5] + .3, "susto"),))
    for k, (x, y) in enumerate(((-1.3, 2.6), (1.3, 2.3), (-1.8, 4.0), (1.85, 3.9), (-.6, 4.6), (.75, 5.0), (2.4, 5.8), (-2.4, 6.0))): fz(k, 6, x, y, (0, J_, -5 * np.sign(x), .8, k * .13), cara=((t_[6], "susto"),))
    TR = [Trilha(U, TE.c, 0, -.6, [(0, W, 180, 1.35, .1)]), Trilha(U, TE.c, 2.1, 1.35, [(t_[1], W, 180, 1.35, .5), (t_[1] + .95, ID, 120, 1)]), Trilha(U, TE.c, .66, 4.9, [(t_[2] - .5, ID, 90, 1), (t_[2] + .25, "Crouch_Idle_Loop", 90, 1)], em=.45), Trilha(U, TE.c, .74, 4.9, [(t_[3], "Crouch_Idle_Loop", 90, 1, 1.)]), Trilha(U, TE.c, .9, 4.2, [(t_[4], ID, 180, 1)]), Trilha(U, TE.c, 1.0, 2.8, [(t_[5], ID, 180, 1), (t_[5] + .75, ID, 20, 1, .5), (t_[5] + 1.15, J_, 10, .8)]), Trilha(U, TE.c, .05, 1.4, [(t_[6], J_, 0, .62, .1)])]
    PA = Papel("TEO", 1, .5).fica(0, 0, 0); PA.k["cara"] = [(-3, "leve"), (t_[2], "neutro"), (t_[3], "malandro"), (t_[5] + .2, "surpresa"), (t_[5] + .6, "susto")]; PA.k["olhar"] = [(-3, (0, -4, .95))]; PA.pisca_ = []
    def quadro(t):
        i, u = plano(F_, t); k = F_.index(i); C.vive(t); vive_pac(T, t); q, c = PA.pose(t); q = TR[k].poe(q, t); x, y = TR[k].onde(t); q["cabeca"] = q["cabeca"] + {1: np.array([14, 0, 0.]), 2: np.array([-10, 0, 0.]), 3: np.array([-6, 0, 0.])}.get(k, np.zeros(3)); pux = float(ease(t_[3] + .45, t_[3] + 1.05, t)); s2 = float(ease(t_[2] + .75, t_[2] + 1.2, t)) if k == 2 else 1.
        CX.poe(BX, RZ_(8), k in (2, 3)); ab = float(ease(t_[2] + .6, t_[2] + 1.1, t)) if k == 2 else 1.
        for s_, m in zip((-1, 1), AB): m.poe(BX + RZ_(8) @ np.array([s_ * -.20 * -1, 0, .255]), RZ_(8) @ RY_(s_ * -1 * (180 - (180 - 0) * (1 - ab) - 55 * ab) if False else s_ * (180 - (180 + 40) * ab + 0) * 1.), k in (2, 3) and s_ > 0)
        if k == 2:                                                            # mao abre a aba da caixa
            for l, sg in (("E", .09), ("D", -.09)): agarra(q, l, BX + [-.16 - .02 * s2, sg * 1.0, .33 + .06 * np.sin(np.pi * s2)] if s2 < 1 else BX + [-.185, sg, .285], (0, 0, 0), .5); q["mao" + l] = ("mix", [(1 - s2, "p", (.05, -.10, -.25)), (s2, *q["mao" + l])])
        if k == 2: q["cotovD"] = np.array([.5, 1., -.5]); q["cotovE"] = np.array([.6, .6, .2])
        if k == 3: agarra(q, "D", BX + [-.135, -.06, .22 + .17 * pux], (0, 0, 0), .5); q["dirD"] = ((1, .1, -.25), (0, .3, 1)); agarra(q, "E", BX + [-.20, .15, .30], (0, 0, 0), .5)
        PQ.poe(0, BX + [.05, -.0, .15 + .17 * pux], RZ_(14) @ RX_(-10), k == 3)
        if k == 4:
            o = np.array([x, y + .29, .67 + .012 * np.sin(t * 5)]); A = RX_(-30); H = P.poe(0, o, A, True, t)
            for l, sg in (("E", -1), ("D", 1)): agarra(q, l, o + A @ np.array([sg * .185, -.060, -.04]), (0, 0, 0), .5)
        if k != 4: P.poe(0, (0, 0, -9), None, False)
        TE.poe(q, c); Lk.data.energy = 0 if k in (4, 5) else 30; Lk.location = (x - 2, y - 2.6, 2.4) if k != 1 else (x - 2.6, y - 1, 2.4)
        if k == 4 and not E2.ADIANTE[0]: [setattr(ob, "hide_render", True) for n, ob in TE.o.items() if n.startswith(CARA_ + ("tronco", "ziper", "barra", "quadril"))]
        if k == 0: camera((x - .42 + .12 * u, y - 1.55 + .15 * u, .98 - .10 * u), (x + .06, y + 1.2, .62), 25)
        if k == 1: camera((x - 1.75, y + .02 + .14 * u, .40), (x + .4, y + .08, .60), 27)
        if k == 2: camera((BX[0] - .02 - .10 * u, BX[1] - 1.26 + .06 * u, .03), (BX[0] - .30, BX[1] + .05, .36), 25)
        if k == 3: camera((BX[0] + .34 - .06 * u, BX[1] - .52, .50 + .06 * u), (BX[0] + .02, BX[1] - .01, .26 + .10 * u), 40)
        if k == 4: camera((x + .02 - .03 * u, y - .03, 1.05), (x, y + .34, .62 + .02 * u), 22)
        if k == 5: camera((x - .5 + .3 * u, y - 1.2 + .2 * u, 5.0 - .5 * u), (x, y + .35, 0), 30, tomba=-10 + 8 * u)
        if k == 6: camera((x - .30, y - 1.75, .22), (x + .10, y, .78), 23, tomba=-3)
    return dict(dur=10., vivo=True, quadro=quadro, corpos=lambda t: {f"fig{z.i}": [z.corpo.o] for z in g if not z.corpo.o.hide_render} | {"teo": [TE]})
LEG = [(0, 1.5, "PALAVRA COLORIDA", 1, 1560), (1.5, 2.9, "DE LADO", 1, 1560), (2.95, 4.3, "RENTE AO CHÃO", 2, 1560), (4.4, 5.5, "A MÃO", 1, 1700), (5.6, 6.8, "OLHOS DELE", 0, 1700), (6.95, 8.3, "DE CIMA", 1, 1560), (8.35, 9.2, "DE FRENTE", 1, 1560), (9.2, 10.0, "PARTE 2?", 1, 480)]
GRANDE = {"PARTE 2?"}
CORTES = [1.5, 2.917, 4.333, 5.5, 6.875, 8.333]
PASSOS = [(.1, 1.5, 2.0, .55, 0), (1.55, 2.45, 2.0, .55, 0), (7.3, 8.3, 7, .3, -.3), (8.0, 10, 4, .5, 0), (8.35, 10, 8, .3, .4)]
SOM = [(0, "vozes", .30, .2, 2.9), (1.6, "vento", .3, 0, .8), (3.2, "pano", .5), (3.85, "papel", .5, 0, .3), (4.05, "porta", .35, .1), (4.75, "papel", .7, 0, .5), (5.3, "pop", .4, 0, 520), (5.6, "papel", .45, 0, .3), (6.3, "pop", .35, 0, 430), (6.9, "pisada", 1.1), (7.0, "latido", .7, 0, 110), (7.25, "grito", .25, -.4, .8), (7.5, "grito", .2, .4, .7), (7.3, "vozes", .45, 0, 1.2), (7.7, "pisada", 1.1), (8.35, "pisada", 1.2), (8.6, "latido", 1.0, .1, 120), (9.0, "pisada", 1.1), (9.25, "latido", 1.0, .1, 105), (9.6, "pisada", 1.1)]
CALA = []
