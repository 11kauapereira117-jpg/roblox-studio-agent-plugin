"""Os quatro testes da V3.5 e os mesmos quatro com o que a V3.4 tem. python3 testes35.py LIB35 SAIDA -> A35.json A34.json ... D34.json"""
import json, os, sys, copy
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from acoes35 import *
from acoes35 import _q, _m
LIB, SAI = (sys.argv + [".", "."])[1:3]
K0 = json.load(open(AQ + "/../v34/modelo34.json"))["kits"]; KITS = K0 + ["sala35", "soltas35"]
def cam(nome, alvo, vista, lente, az, el, **k): return dict(nome=nome, alvo=alvo, vista=vista, lente=lente, az=az, el=el, **k)
def p(t, mundo, c, gente, **k): return dict(t=t, mundo=mundo, camera=c, gente=gente, calma35=1.0, **k)
def g(q, em, giro=0, **k): return dict(q=q, em=em, giro=giro, foco=True, ouve=True, **k)
def grava(n, dur, planos, kits=KITS): json.dump(dict(dur=dur, kits=kits, porta=[[0, 0]], planos=planos), open(f"{SAI}/{n}.json", "w"), ensure_ascii=False)
CORR = dict(em=[1.77, 2.35, -4.6], cor="FFC98A", forca=2.6, alcance=4.2)
# ================= D: bola, tropeco, vaso, mae
V0 = [1.36, .728, .30]; TB = 1.30
def cena_d():
    mesa = lambda t: dict(peca="mesinha35", sombra=False, chaves=[[0, 1.36, .062, .30, 0, 0, 0], [t, 1.36, .062, .30, 0, 0, 0], [t + .07, 1.40, .062, .30, 0, 0, -9], [t + .20, 1.43, .062, .30, 1, 0, 4], [t + .32, 1.435, .062, .30, 1, 0, -2], [t + .42, 1.435, .062, .30, 1, 0, 0], [9, 1.435, .062, .30, 1, 0, 0]])
    du = lambda **k: g("DUDU35", [-1.95, .42], 92, **k); te = lambda **k: g("TEO35", [.38, .34], -92, **k)
    bo = lambda K: dict(peca="bola35", chaves=K, chao=.062, sombra=True); vaso = dict(peca="vaso35", chaves=[[0, *V0, 20, 0, 0], [9, *V0, 20, 0, 0]], sombra=False)
    P = []
    # 1: por tras do Dudu, a bola sai da mao e atravessa a sala
    P.append(p(0, "sala35", cam("EMPURRA", [-.55, 1.08, .36], 3.6, 24, -66, 6, ate=3.2, az2=-60), dict(D=du(corpo=arremessa(.78), sente=[[0, "riso"], [.95, "orgulho", .2]], olha=[[0, "T.cabeca"]], segura=[["bola35", "maoD", [0, -.17, .02], [0, 0, 0], 1.0, -1, .775]], faz="solto"), T=te(sente=[[0, "feliz"], [.55, "desconfia", .15], [.86, "surpreso", .1]], olha=[[0, "D.cabeca"]], corpo=recebe_tropeca(TB), faz="solto")),
        move=dict(B=bo([[0, 0, -5, 0, 0, 0, 0, .001], [.7749, 0, -5, 0, 0, 0, 0, .001]] + voo([-1.02, 1.36, .41], [.08, 1.02, .335], .775, TB)), M=mesa(9), V=vaso), mede=[["D", "maoD", [0, -.17, .02]], ["T", "torso", [0, .2, .2]], ["T", "maoD", [0, -.1, 0]]]))
    # 2: de lado, o golpe e os passos para tras ate a mesa
    a = 1.14; z = TB - a; bate = z + .54; at = [["bola35", "torso", [-.03, .36, .27], [0, 0, 0], 1.0, z - .001, 99]]; mao = [["bola35", "maoD", [.05, -.14, .06], [0, 0, 0], 1.0, -1, 99]]
    P.append(p(a, "sala35", cam("EMPURRA", [.45, .98, .34], 2.7, 35, 4, 3, ate=2.35, az2=14, alvo2=[1.02, .92, .30], rapido=1.0, em_t=.05, impacto=[[z, .5, .97], [bate, .8, .96]]), dict(T=te(corpo=recebe_tropeca(z), sente=[[0, "surpreso"], [z, "susto", .05], [bate, "medo", .12]], olha=[[0, [-1.9, 1.3, .4]], [bate + .1, [1.45, .8, .3], .1]], segura=at, faz="solto")),
        move=dict(B=bo(voo([-1.02, 1.36, .41], [.08, 1.02, .335], .775 - a, z) + [[z + .001, .08, 1.02, .335, 500, 200, 0, .001]]), M=mesa(bate), V=dict(peca="vaso35", sombra=False, chaves=[[0, *V0, 20, 0, 0], [bate, *V0, 20, 0, 0], [bate + .08, 1.40, .735, .30, 20, 0, -14], [bate + .24, 1.45, .735, .30, 20, 0, 16], [bate + .40, 1.47, .735, .30, 22, 0, -20], [bate + .62, 1.52, .735, .30, 24, 0, -34]]))))
    # 3: rente ao chao, o vaso escapa, cai e quebra
    b = a + bate + .50; q = .62; chao = .066
    ant = [[0, 1.52, .735, .30, 24, 0, -34, 1], [.10, 1.57, .74, .305, 24, 4, -50, 1], [.22, 1.66, .725, .315, 24, 8, -74, 1]]; v0 = [.55, -.35, .06]; n = int((q - .22) * 30)
    ant += [[round(.22 + i / 30, 4), 1.66 + v0[0] * i / 30, max(.13, .725 + v0[1] * i / 30 - 4.9 * (i / 30) ** 2), .315 + v0[2] * i / 30, 24, 8, -74 - 190 * i / 30, 1] for i in range(1, n + 1)]; u = ant[-1]; q = u[0]
    # quaternio do vaso no instante da batida
    gy, gx, gz = [math.radians(v) for v in u[4:7]]; Q = _q([0, 1, 0], gy); Q = _m(Q, _q([1, 0, 0], gx)); Q = _m(Q, _q([0, 0, 1], gz))
    M = quebra(LIB, u[1:4], Q, [.55, -3.4, .10], q, 9, antes=ant)
    P.append(p(b, "sala35", cam("RASTEIRA", [1.86, .44, .36], 1.55, 35, 22, 6, anda=.25, impacto=[[q, .9, .97]]), dict(T=dict(te(corpo=[[s[0] - b + a, s[1]] for s in recebe_tropeca(z)], sente="medo", olha=[[0, [1.6, .5, .3]]], segura=at, faz="solto"))),
        move=dict(M, M=mesa(-1)), fx=[dict(nome="poeirao", em=[u[1], .10, u[3]], t=q, n=5, r=.35, e=.12, cor="D8C8B0", vida=.7)]))
    fim_cacos = {k: dict(peca=v["peca"], sombra=False, chaves=[[0, *v["chaves"][-1][1:]], [9, *v["chaves"][-1][1:]]]) for k, v in M.items() if k != "vaso"}
    # 4: silencio. os dois olham o chao, um para o outro, e a porta
    c = b + 1.45; T2 = [1.0, .36]
    P.append(p(c, "sala35", cam("FIXA_VIVA", [.62, 1.12, .4], 2.75, 35, -4, 5), dict(D=g("DUDU35", [.10, .62], 48, faz=[[0, "gelou35"], [.95, "disfarca35", .3]], sente=[[0, "susto"], [.9, "amarelo", .25]], olha=[[0, [1.8, .1, .4]], [.55, "T.cabeca", .14], [1.05, [1.75, 1.5, -3], .16]]), T=g("TEO35", T2, -28, faz=[[0, "gelou35"], [.75, "encolhe35", .3]], sente=[[0, "medo"], [.55, "indignado", .15], [1.05, "medo28", .12]], olha=[[0, [1.8, .1, .4]], [.42, "D.cabeca", .14], [1.0, [1.75, 1.5, -3], .14]], segura=mao)), move=dict(fim_cacos, M=mesa(-1)), luzes35=[dict(CORR, forca=[[0, .6], [.9, .6], [1.05, 3.2]])]))
    # 5: a mae aparece no corredor, vista por cima do ombro deles
    d = c + 1.6
    P.append(p(d, "sala35", cam("PUXA", [1.62, 1.22, -1.9], 2.5, 50, 16, 3, ate=2.75, az2=12), dict(D=g("DUDU35", [.12, .72], 150, faz="disfarca35", sente="amarelo", olha=[[0, "M.cabeca"]]), M=g("MAE35", [[0, 1.76, -4.4], [1.15, 1.72, -2.55, "chega"]], 0, faz=[[0, "solto"], [1.25, "cintura35", .32], [2.25, "cobra35", .24]], sente=[[0, "calmo"], [.85, "surpreso", .14], [1.35, "bravo", .25]], olha=[[0, "T.cabeca"], [.8, [1.8, .1, .4], .15], [1.5, "T.cabeca", .2]]), T=g("TEO35", T2, 172, faz=[[0, "encolhe35"]], sente="medo", olha=[[0, "M.cabeca"]], segura=mao)), move=dict(fim_cacos, M=mesa(-1)), luzes35=[CORR, dict(em=[1.2, 1.9, -.9], cor="FFE0BC", forca=1.1, alcance=3.2)]))
    # 6: rosto do Teo; ao fundo o Dudu entrega
    e = d + 2.9
    P.append(p(e, "sala35", cam("EMPURRA", [.95, 1.33, .5], 1.55, 70, 6, 1, ate=1.3, az2=2), dict(T=g("TEO35", T2, 20, faz=[[0, "encolhe35"]], sente=[[0, "medo"], [.35, "amarelo", .25], [1.35, "indignado", .15]], olha=[[0, [2.1, 1.7, 3]], [1.25, "D.cabeca", .14]], segura=mao), D=g("DUDU35", [.05, -.55], 40, faz=[[0, "disfarca35"], [.95, "aponta", .22]], sente=[[0, "amarelo"], [.9, "sarcasmo", .2]], olha=[[0, [2.1, 1.7, 3]], [1.0, "T.cabeca", .15]])), move=dict(M=mesa(-1)), luzes35=[dict(em=[2.2, 1.9, 2.2], cor="FFD8A8", forca=1.0, alcance=3.5)]))
    grava("D35", e + 2.2, P)
# ================= A: personagem remodelado, familia e expressoes
SOL = dict(em=[-1.6, 1.9, 1.6], cor="FFD9A8", forca=.9, alcance=4.0)
def cena_a():
    P = [p(0, "sala35", cam("ORBITA", [.0, 1.18, .5], 2.15, 50, -16, 3, volta=26), dict(T=g("TEO35", [0, .5], -30, faz=[[0, "solto"], [1.25, "mostra_mao35", .3]], sente=[[0, "calmo"], [.7, "feliz", .3], [1.7, "desconfia", .25]], olha=[[0, [-3, 1.5, 1]], [.55, "lente", .18], [1.4, {"quem": "T", "osso": "maoE"}, .16]])), luzes35=[SOL]),
         p(2.4, "sala35", cam("EMPURRA", [.02, 1.45, .5], .92, 70, 6, 0, ate=.78, az2=-2), dict(T=g("TEO35", [0, .5], 4, sente=[[0, "calmo"], [.45, "desconfia", .22], [1.15, "surpreso", .10], [1.75, "medo28", .20], [2.45, "amarelo", .30], [3.1, "riso", .30]], olha=[[0, "lente"], [.40, [-1.4, 1.5, 3], .14], [1.1, [.3, 1.5, 4], .10], [1.8, [1.6, .8, 3], .16], [2.5, "lente", .16]], faz=[[0, "solto"], [1.12, "recuo35", .12], [2.4, "disfarca35", .3]])), luzes35=[SOL]),
         p(6.1, "sala35", cam("EMPURRA", [-.50, 1.10, -.6], 3.75, 35, 5, 4, ate=3.35, az2=4), dict(
             M=g("MAE35", [-1.12, -.62], 26, faz=[[0, "cintura35"], [1.6, "cobra35", .24]], sente=[[0, "desconfia"], [1.5, "bravo", .2]], olha=[[0, "F.cabeca"], [1.45, "T.cabeca", .2]]),
             F=g("FILHO35", [-.52, -.78], 6, faz="conversa35", sente=[[0, "riso"], [1.8, "amarelo", .2]], olha=[[0, "T.cabeca"], [1.7, "M.cabeca", .16]]),
             T=g("TEO35", [.06, -.50], -14, faz=[[0, "solto"], [1.75, "disfarca35", .28]], sente=[[0, "desconfia"], [1.7, "medo28", .18]], olha=[[0, "F.cabeca"], [1.65, "M.cabeca", .14]])), luzes35=[CORR, SOL]),
         p(9.1, "sala35", cam("FIXA_VIVA", [.42, 1.34, -1.1], 1.75, 50, 2, 1), dict(C=g("CAMILA35", [.10, -1.05], 14, sente=[[0, "feliz"], [1.0, "surpreso", .15]], olha=[[0, "lente"], [.95, "Z.cabeca", .18]], faz="conversa35"), Z=g("SEUZE35", [.70, -1.1], -30, sente=[[0, "desconfia"], [.7, "riso", .2]], olha=[[0, "C.cabeca"], [1.0, "lente", .2]], faz="cansado35")), luzes35=[CORR, SOL])]
    grava("A35", 10.9, P)
# ================= B: andar, correr, frear, voltar, agachar, tropecar
def cena_b():
    RUA = "tardinha"; L0 = 1.5; at = [["bola35", "maoD", [.05, -.14, .06], [0, 0, 0], 1.0, 0, 99]]
    e1 = [[0, -3.6, L0], [.45, -3.6, L0], [2.0, -1.75, L0, "sai"], [3.7, 2.9, L0, "reto"], [4.2, 3.35, L0, "chega"]]
    P = [p(0, RUA, cam("SEGUE", "T.corpo", 2.35, 50, 14, 3, az2=-8), dict(T=g("TEO35", e1, 90, sente=[[0, "calmo"], [1.3, "surpreso", .15], [1.7, "forca", .2], [3.75, "medo", .1]], olha=[[0, [2, 1.4, 1.6]], [1.2, [6, 1.2, 1.5], .12]]))),
         p(4.4, RUA, cam("SEGUE", [[0, 3.25, .98, 1.4], [.5, 3.2, .98, 1.4], [1.35, 2.3, .95, 1.35], [2.1, 2.15, .72, 1.3], [3.0, 2.2, .98, 1.35], [9, 2.2, 1.0, 1.35]], 2.35, 35, -28, 4, az2=-18), dict(T=g("TEO35", [[0, 3.35, L0], [.45, 3.35, L0], [1.25, 2.35, L0, "chega"], [2.0, 2.35, L0], [4.9, 2.35, L0]], [[0, 90], [.6, -90]], sente=[[0, "desconfia"], [1.0, "feliz", .2]], olha=[[0, [6, 1.3, 1.5]], [.28, [1.9, .15, 1.6], .14], [2.6, [-3, 1.4, 2], .2]], corpo=agacha_pega(2.15), segura=[["bola35", "maoD", [.03, -.15, .05], [0, 0, 0], 1.0, 2.2, 99]])),
            move=dict(B=dict(peca="bola35", sombra=False, chaves=[[0, 1.96, .167, 1.10, 0, 0, 0, 1], [2.199, 1.96, .167, 1.10, 0, 0, 0, 1], [2.2, 1.96, .167, 1.10, 0, 0, 0, .001]])), mede=[["T", "maoD", [.03, -.15, .05]]]),
         p(8.0, RUA, cam("SEGUE", [[0, -1.5, .88, 1.5], [.9, .55, .84, 1.5], [1.5, 1.95, .62, 1.5], [2.3, 1.95, .62, 1.5], [3.2, 1.65, .88, 1.5], [9, 1.55, .9, 1.5]], 2.6, 35, 12, 3, az2=-12), dict(T=g("TEO35", [[0, -2.4, L0], [1.0, .30, L0, "reto"], [1.05, .42, L0, "reto"], [4.5, .42, L0]], 90, sente=[[0, "feliz"], [1.0, "susto", .06], [1.75, "medo", .15], [2.3, "vergonha", .25], [3.1, "amarelo", .2]], olha=[[0, [4, 1.3, 1.5]], [2.2, [2, .1, 1.6], .2], [3.1, "lente", .2]], corpo=tropeca_cai_levanta(1.0))), fx=[dict(nome="poeirao", em=[1.9, .08, 1.5], t=1.62, n=6, r=.5, e=.14, cor="CFC4B4", vida=.8)], move=dict(C=dict(peca="caixa", esc=.32, sombra=False, chaves=[[0, .98, .0, 1.5, 12, 0, 0], [1.0, .98, .0, 1.5, 12, 0, 0], [1.12, 1.35, .10, 1.25, 40, 10, -20], [1.28, 1.9, .02, .85, 80, 0, 6], [1.55, 2.3, .0, .55, 104, 0, 0], [9, 2.3, .0, .55, 104, 0, 0]])))]
    grava("B35", 11.9, P)
# ================= C: cresce sem parar, a barra sobe, o tenis incha e abre
def cena_c():
    G = 7.6; cr = dict(perna=[[.4, 1], [1.4, 1.05], [3.6, 1.24], [5.6, 1.46], [6.6, 1.56], [7.2, 1.54]], braco=[[.7, 1], [2.0, 1.05], [4.2, 1.22], [6.6, 1.42], [7.2, 1.40]], pe=[[.4, 1], [1.5, 1.09], [2.3, 1.20], [3.4, 1.34], [6.6, 1.60], [7.2, 1.58]], mao=[[.9, 1], [3.0, 1.12], [6.6, 1.34]], tronco=[[1.2, 1], [4.0, 1.07], [6.6, 1.15]], largura=[[1.2, 1], [6.6, 1.09]], cabeca=[[2, 1], [6.6, 1.05]])
    des = lambda t0: dict(cresce={k_: [[a - t0, b] for a, b in v] for k_, v in cr.items()}, rasga=dict(E=2.35 - t0, D=2.95 - t0)); em = [.55, .3]
    solta = lambda t0, l, x: dict(nome="estouro", peca="tira35_0", em=[x, .16, .52], t=(2.35 if l == "E" else 2.95) - t0, n=9, forca=1.5, e=.55, vida=1.4, chao=.07, para=[0, .3, .5])
    P = [p(0, "sala35", cam("EMPURRA", [.55, .24, .42], .95, 50, 20, 9, ate=.82, az2=8), dict(T=g("TEOR35", em, 0, **des(0), faz=[[0, "solto"]], sente="desconfia", olha=[[0, [.55, .1, 1.2]]])), fx=[solta(0, "E", .69), solta(0, "D", .41)]),
         p(3.5, "sala35", cam("EMPURRA", [.22, 1.22, .2], 3.0, 35, -8, -2, ate=3.05, az2=-5, alvo2=[.22, 1.24, .2]), dict(T=g("TEOR35", em, 0, **des(3.5), faz=[[0, "olha_pe35"], [1.15, "mostra_mao35", .3], [2.4, "recuo35", .2]], sente=[[0, "surpreso"], [1.2, "medo28", .2], [2.4, "susto", .15]], olha=[[0, [.55, .1, .9]], [1.1, {"quem": "T", "osso": "maoE"}, .2], [2.3, [.55, 3.4, .6], .2]]), D=g("DUDU35", [-.32, .1], 42, faz=[[0, "recuo35"], [1.8, "cansado35", .4]], sente=[[0, "surpreso"], [2.0, "susto", .2]], olha=[[0, "T.cabeca"]]))),
         p(6.8, "sala35", cam("EMPURRA", [.55, 1.95, .35], 1.25, 50, 10, -5, ate=1.1, az2=4), dict(T=g("TEOR35", em, 4, **des(6.8), faz=[[0, "encolhe35"]], sente=[[0, "medo"], [.8, "amarelo", .3]], olha=[[0, [.55, 3.4, .8]], [.7, "lente", .2]])))]
    grava("C35", 8.6, [dict(q, luzes35=[SOL, CORR]) for q in P])
# ================= as mesmas cenas com o que a V3.4 oferece: personagens, gestos, salas e pedacos dela
QUEM = {"TEO35": "TEO", "TEOR35": "TEO", "DUDU35": "DUDU", "MAE35": "MAE", "FILHO35": "ALTO", "CAMILA35": "CAMILA", "SEUZE35": "CARTEIRO"}
GESTO = {"conversa35": "que_isso", "cobra35": "aponta", "cintura35": "indignado", "cruzados35": "cruza", "recuo35": "surpresa28", "gelou35": "surpresa28", "olha_pe35": "espanto", "encolhe35": "medo28", "mostra_mao35": "espanto", "cansado35": "solto", "disfarca35": "vergonha28"}
def traduz34(n):
    j = json.load(open(f"{SAI}/{n}35.json")); j["kits"] = K0 + ["lar22"]
    for i, P in enumerate(j["planos"]):
        P.pop("luzes35", 0); P.pop("calma35", 0); P.pop("mede", 0)
        if P["mundo"] == "sala35": P["mundo"] = "lar"
        if isinstance(P["camera"]["alvo"], list) and isinstance(P["camera"]["alvo"][0], list): P["camera"]["alvo"] = [1.0, .75, 1.5]
        for k_, x in P["gente"].items():
            x["q"] = QUEM[x["q"]]; ac = x.pop("corpo", None)
            for c in ("cresce", "rasga"): x.pop(c, 0)
            if isinstance(x.get("faz"), str): x["faz"] = [[0, x["faz"]]]
            x["faz"] = [[q[0], GESTO.get(q[1], q[1]), *q[2:]] for q in x.get("faz", [[0, "solto"]])]
            x["segura"] = [q for q in x.get("segura", []) if q[1] != "torso"]
            for q in x["segura"]: q[0] = "bola"; q[4] = .55
            if n == "D" and i < 3 and k_ == "T": z = [TB, TB - 1.14, -1][i]; x["reage"] = [[z, 1, 0, 1.2]]; x["faz"] = [[0, "solto"], [max(0, z), "susto", .1]]; x["em"] = [[0, .38, .34], [max(.01, z), .38, .34], [max(.02, z) + .5, 1.0, .34, "chega"]] if i < 2 else [1.0, .34]
            if n == "D" and i == 0 and k_ == "D": x["faz"] = [[0, "solto"], [.55, "empurra", .12], [1.0, "solto", .2]]
            if n == "B" and i == 1: x["agacha"] = [1.75, 2.45, .34, .55]; x["faz"] = [[0, "solto"], [1.6, "segura_frente", .2]]
            if n == "B" and i == 2: x["em"] = [[0, -2.4, 1.5], [1.0, .3, 1.5, "reto"], [1.5, 1.2, 1.5, "chega"], [4.5, 1.2, 1.5]]; x["reage"] = [[1.0, 1, 0, 1.3]]; x["agacha"] = [1.15, 2.4, .34, .55]; x["faz"] = [[0, "solto"], [1.0, "susto", .1], [2.4, "vergonha28", .2]]
            if n == "C":                                                    # a V3.4 so sabe aumentar o boneco inteiro
                x["esc"] = [1.0, 1.2, 1.42][i] if k_ == "T" else 1.0
        M = P.get("move", {})
        for m in list(M):
            if m.startswith("caco"): del M[m]
            elif M[m]["peca"] == "vaso35": M[m]["peca"] = "vaso"; M[m]["esc"] = .32
            elif M[m]["peca"] == "mesinha35": M[m]["peca"] = "banco"; M[m]["esc"] = .8
            elif M[m]["peca"] == "bola35": M[m]["peca"] = "bola"; M[m]["esc"] = .55
        P["fx"] = [dict(q, peca="caco", e=.05) if q["nome"] == "estouro" else q for q in P.get("fx", [])]
        if n == "D" and i == 2: P["fx"].append(dict(nome="estouro", peca="caco", em=[2.0, .15, .34], t=P["fx"][0]["t"], n=20, forca=1.8, e=.08, vida=1.2, chao=.07))
    grava(n + "34", j["dur"], j["planos"], j["kits"])
if __name__ == "__main__":
    cena_a(); cena_b(); cena_c(); cena_d(); [traduz34(n) for n in "ABCD"]
