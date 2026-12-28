"""Presets aprovados em previa: cameras, luzes, portal e interacoes prontas. Tudo devolve pedacos do ep.json; tempos em segundos. Uso no ep.py: from presets35 import *"""
import math
from acoes35 import *
from acoes35 import k
from direcao35 import *
def cam(nome, alvo, vista, lente, az, el, **q): return dict(nome=nome, alvo=alvo, vista=vista, lente=lente, az=az, el=el, **q)
def g(q, em, giro=0, **x): return {**dict(q=q, em=em, giro=giro, foco=True, ouve=True), **x}
# ---------- cameras com motivo (alvo = ponto que importa; pode ser caminho [[t,x,y,z],...])
def cam_puxado(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=3.15, lente=24, az=-66, el=8, ate=2.8, az2=-26), **q})          # 3/4 baixa e larga, gira enquanto o caos cresce: abertura com fato impossivel
def cam_de_cima(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=3.1, lente=24, az=14, el=60, ate=2.8, az2=4), **q})           # aerea: algo sobe ate a lente e cai em alguem
def cam_close(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=1.12, lente=50, az=-6, el=1, ate=1.85, az2=0), **q})            # close que abre e acha a segunda pessoa
def cam_gigante(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=2.95, lente=24, az=-18, el=-15, ate=2.6, az2=-12), **q})      # rente ao chao: quem importa fica enorme
def cam_dupla(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=1.95, lente=50, az=-20, el=-3, ate=1.5, az2=8), **q})           # dois rostos, contato fisico
def cam_mundo(alvo, alvo2, **q): return cam(**{**dict(nome="REVELA", alvo=alvo, vista=1.95, lente=35, az=-3, el=3, ate=9.0, az2=6, el2=25, alvo2=alvo2), **q})     # grua: do rosto ao mundo inteiro
def cam_par(alvo, **q): return cam(**{**dict(nome="PUXA", alvo=alvo, vista=2.35, lente=35, az=-12, el=-6, ate=2.6, az2=-8), **q})               # os dois de pe, piada e reacao
# ---------- luzes
def luz_quente(forca=1.0, em=(-1.5, 1.9, .9)): return dict(em=list(em), cor="FFC98A", forca=forca, alcance=4.4)     # abajur de casa
def luz_rosto(x, y, z, forca=.8, alcance=2.4): return dict(em=[x, y, z], cor="FFE0BC", forca=forca, alcance=alcance)   # so para o olho brilhar
# ---------- pecas
def peca(nome, K, sombra=False): return dict(peca=nome, sombra=sombra, chaves=K)
def fixo(nome, p, gi=0, e=1): return peca(nome, [[-9, *p, gi, 0, 0, e], [99, *p, gi, 0, 0, e]])
def portal(em, esc, n="P"):                                                  # esc = [[t, tamanho],...]; .001 = fechado. Boca = em, raio perto de 1
    f = lambda d, z, vel: peca(d, [[t, em[0], em[1], em[2] + z, 0, 0, round(vel * max(-1, min(t, 9)), 1), max(.001, s)] for t, s in esc]); return {n + "A": f("portal35", 0, -170), n + "B": f("espiral35", .02, -260)}
def engolido_cuspido(nome, p, boca, ts, dur, v=None, cosp=None, alto=.03, deita=None, raio=.35, e=1, sombra=False):   # objeto parado -> engolido -> cuspido com velocidade v no instante cosp
    K = suga(p, boca, ts, dur, raio=raio, ini=-.5, e=e)
    if v: K = junta(K, solta([boca[0] + .3 * v[0] / 5, boca[1] + .1, boca[2] + .2], v, cosp, alto=alto, deita=deita, e=e))
    return peca(nome, K, sombra)
def bolo_na_cabeca(t0=-1): return [["massa35", "cabeca", [0, .432, -.01], [20, 0, 0], .74, t0, 99], ["vela35", "cabeca", [0, .492, -.01], [0, 0, 6], .95, t0, 99], ["creme35", "cabeca", [.078, .258, .200], [4, 0, 8], .85, t0, 99], ["creme35", "cabeca", [-.122, .085, .182], [4, 0, 120], .75, t0, 99]]      # vai em segura
def agarrado_na_mesa(ate, k=k):                                              # corpo na horizontal, sendo puxado para tras; solta em "ate" e cai em pe. As maos vao por "toca" na beira da mesa ate o mesmo instante
    ar = lambda j: dict(uarmE=[-150, 0, 6], farmE=[-10, 0, 0], uarmD=[-150, 0, -6], farmD=[-10, 0, 0], peE=[.12, .95 + .10 * j, -1.02, 70, 6], peD=[-.10, .98 - .10 * j, -.98, 74, -6]); n = max(2, int(ate / .10 + .001))
    return [k(.10 * i, quadril=[.02 * (-1) ** i, .98 + .015 * (-1) ** i, -.38], gira=[70, 0, 5 * (-1) ** i], torso=[4, 0, 5 * (-1) ** i], cabeca=[-48, 0, -4 * (-1) ** i], **ar((-1) ** i)) for i in range(n)] + [
        k(ate + .02, quadril=[0, .92, -.30], gira=[52, 0, 0], torso=[4, 0, 0], cabeca=[-36, 0, 0], uarmE=[-120, 0, 20], farmE=[-30, 0, 0], uarmD=[-120, 0, -20], farmD=[-30, 0, 0], peE=[.13, .55, -.75, 50, 6], peD=[-.13, .45, -.70, 50, -6]),
        k(ate + .22, quadril=[0, .47, -.02], gira=[14, 0, 0], torso=[20, 0, 0], cabeca=[-16, 0, 0], uarmE=[-40, 0, 40], farmE=[-40, 0, 0], uarmD=[-40, 0, -40], farmD=[-40, 0, 0], peE=[.16, 0, .06, 0, 12], peD=[-.17, 0, -.10, 0, -14])]
# ---------- poses curtas: corpo=[ps(0, ...), ps(.5, ...)]. Braco = (ombro, cotovelo, mao), ombro x negativo = para a frente, z + abre o E e - abre o D
def ps(t, torso=(0, 0, 0), cab=(0, 0, 0), E=((-8, 0, 12), (-26, 0, 0), (0, 0, 0)), D=((-8, 0, -12), (-26, 0, 0), (0, 0, 0)), q=(0, .615, 0), gira=(0, 0, 0), pE=(.15, 0, .04, 0, 10), pD=(-.15, 0, -.06, 0, -12)):
    return k(t, quadril=list(q), gira=list(gira), torso=list(torso), cabeca=list(cab), uarmE=list(E[0]), farmE=list(E[1]), maoE=list(E[2]), uarmD=list(D[0]), farmD=list(D[1]), maoD=list(D[2]), peE=list(pE), peD=list(pD))
FRENTE = lambda s, a=-48, c=-62, m=0: ((a, 0, 14 * s), (c, 0, 0), (m, 0, 0))   # mao a frente da barriga; s=1 E, -1 D
SENTADO = dict(q=(0, .56, -.02), pE=(.14, .14, .40, 0, 6), pD=(-.14, .14, .38, 0, -6))
def balanca(poses, amp=2.0, vel=1.7, ate=6):                                  # onibus: o corpo inteiro acompanha a curva e o buraco
    b = poses[1] if isinstance(poses[1], dict) else poses[-1][1]; return [k(.25 * i, **{**b, "gira": [amp * .4 * math.sin(i * 1.3), 0, amp * math.sin(i * .25 * vel * 2)], "torso": [b["torso"][0] + amp * .5 * math.sin(i * 1.1), b["torso"][1], b["torso"][2] - amp * .8 * math.sin(i * .25 * vel * 2 - .5)]}) for i in range(int(ate * 4))]
def lagrima(t0, lado=1, dur=1.1, em=(.085, .235, .205), e=.9, desce=.15):      # vai em segura: uma gota que nasce no olho e escorre pelo rosto, quadro a quadro
    n = max(2, round(dur * 30)); a = round(t0 * 30); return [["lagrima35", "cabeca", [round(lado * (em[0] + .010 * (i / n)), 4), round(em[1] - desce * (i / n) ** 1.6, 4), round(em[2] + .004 * math.sin(3 * i / n), 4)], [0, 0, 0], round(e * min(1, .4 + 3 * i / n), 3), round((a + i) / 30 - .002, 4), round((a + i + 1) / 30 - .0021, 4)] for i in range(n)]
def vapor(em, n=7, alto=.75, dur=1.8, ate=6, nome="V", e=1.0):                # vapor da panela em move
    M = {}
    for i in range(n):
        K = []; f0 = i / n * dur; t = 0
        while t <= ate: u = ((t + f0) % dur) / dur; K.append([round(t, 3), em[0] + .05 * math.sin(i * 2 + u * 4), em[1] + alto * u, em[2] + .05 * math.cos(i * 3 + u * 3), 60 * u, 0, 0, max(.001, e * (.35 + 1.0 * u) * min(1, u * 6) * min(1, (1 - u) * 3.0))]); t += 1 / 15
        M[nome + str(i)] = peca("vapor35_%d" % (i % 3), K)
    return M
def mexe(em, r=.07, vel=1.5, ate=6, nome="concha35", tomba=-14):               # concha girando na panela; a mao segue com toca {move:CO, de:[0,.05,0]}
    return peca(nome, [[round(i / 15, 3), em[0] + r * math.cos(vel * 2 * math.pi * i / 15), em[1], em[2] + r * math.sin(vel * 2 * math.pi * i / 15), 0, tomba + 5 * math.sin(vel * 2 * math.pi * i / 15), 6 * math.cos(vel * 2 * math.pi * i / 15), 1] for i in range(int(ate * 15))])
MAO_CONCHA = {"move": "CO", "de": [0, .05, -.01]}
def abraco_neto(t=.0, forca=1.0, livre=False):                                             # (mais alto, mais baixa), um de frente para o outro a uns .30: quem e alto se curva, quem e baixa sobe na ponta do pe. Maos por toca nas costas
    alto = [ps(t - .5, q=(0, .62, -.03), torso=(2, 0, 0)), ps(t + .25, q=(0, .575, .02), gira=(6, 0, 0), torso=(16 * forca, 0, 0), cab=(18, 14, 8), E=((-62, 0, 26), (-60, 0, -20), (0, 0, 0)), D=((-62, 0, -26), (-60, 0, 20), (0, 0, 0))), ps(t + 1.2, q=(.01, .57, .03), gira=(6, 0, 2), torso=(18 * forca, 0, 0), cab=(22, 16, 10), E=((-62, 0, 26), (-60, 0, -20), (0, 0, 0)), D=((-62, 0, -26), (-60, 0, 20), (0, 0, 0))), ps(t + 2.6, q=(-.01, .57, .03), gira=(6, 0, -2), torso=(18 * forca, 0, 0), cab=(24, 16, 12), E=((-62, 0, 26), (-60, 0, -20), (0, 0, 0)), D=((-62, 0, -26), (-60, 0, 20), (0, 0, 0)))]
    if livre:                                                                # rosto livre para a camera atras do mais baixo: o alto quase de pe e a cabeca ao lado. Afastar os dois uns .26 de lado (alto +x, baixo -x)
        B2 = dict(E=((-62, 0, 26), (-60, 0, -20), (0, 0, 0)), D=((-62, 0, -26), (-60, 0, 20), (0, 0, 0))); alto = [ps(t - .5, q=(0, .62, -.03)), ps(t + .25, q=(0, .60, .0), torso=(5 * forca, 0, 2), cab=(6, -4, 6), **B2), ps(t + 1.2, q=(.01, .595, .01), torso=(6 * forca, 0, 4), cab=(8, -4, 11), **B2), ps(t + 2.6, q=(-.01, .595, .01), torso=(6 * forca, 0, 3), cab=(9, -4, 13), **B2)]
    pe = dict(pE=(.14, .03, .05, 18, 8), pD=(-.14, .03, .02, 18, -8)); B = dict(E=((-96, 0, 24), (-44, 0, -20), (0, 0, 0)), D=((-86, 0, -24), (-50, 0, 20), (0, 0, 0)))
    return alto, [ps(t - .5, torso=(-2, 0, 0)), ps(t + .25, q=(0, .65, .03), torso=(4, 0, 0), cab=(-6, -14, -6), **B, **pe), ps(t + 1.2, q=(-.01, .65, .03), torso=(4, 0, 2), cab=(-8, -16, -8), **B, **pe), ps(t + 2.6, q=(.01, .65, .03), torso=(4, 0, -2), cab=(-6, -18, -9), **B, **pe)]
def fecha_plano(planos):                                                     # ordena e completa as chaves de move com 8 numeros: chamar antes de gravar
    planos.sort(key=lambda p: p["t"])
    for p in planos:
        for m in p.get("move", {}).values(): m["chaves"] = [q + [1] * (8 - len(q)) for q in map(list, m["chaves"])]
    return planos
KITS35 = ["sala35", "soltas35", "festa35", "lugares35", "coisas35"]
