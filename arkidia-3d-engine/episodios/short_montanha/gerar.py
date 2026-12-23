"""Roteiro da abertura "a montanha abriu os olhos" (10 s). Escreve roteiro.json e tempo.json. Tempos em segundos do filme."""
import json
import os

A = os.path.dirname(os.path.abspath(__file__))
FPS = 30
CORTES = (0, 3.0, 4.3, 6.6, 8.5, 10.0)
TREM = [[3.05, .55, .5], [3.7, .8, .6], [4.5, .5, .6], [6.7, .9, .5], [7.55, 1.6, .7]]     # instante, forca, duracao
TREM[4][0] = MAO = 7.6
N1 = "Nessa cidade, todo mundo achava que aquela montanha era apenas uma montanha."
N2 = "Até que, numa segunda-feira, ela abriu os olhos."

# a criatura e uma so do comeco ao fim: cada parametro tem uma curva no tempo do filme, e cada plano recebe a sua fatia
CURVAS = {
    "sobe": [(0, -8), (3.0, -8), (3.8, -7.6), (4.4, -7.8), (5.5, -5.6), (6.6, -5.2), (7.3, 2.0), (7.6, 1.2), (8.5, 1.2), (9.4, 0), (10, 0)],
    "curva": [(0, 6), (3.0, 6), (3.8, 4), (4.4, 6), (5.5, 3), (6.6, 3), (7.3, -5), (7.75, 6), (8.4, 3), (9.4, 9), (10, 9)],
    "rola": [(0, 0), (3.4, 0), (3.9, 2), (4.4, -1), (5.2, 0), (6.6, 0), (7.2, 4), (7.7, -4), (8.5, -1), (10, 0)],
    "cabeca": [(0, 26), (3.0, 26), (3.8, 23), (4.4, 25), (5.5, 9), (6.6, 6), (7.3, -6), (7.75, 14), (8.4, 9), (9.3, 16), (10, 16)],
    "frente": [(0, 7), (4.6, 7), (5.8, 3), (6.6, 3), (7.4, 0), (10, 0)],
    "vira": [(0, 0), (4.4, 0), (5.3, -6), (6.0, -6), (6.6, -4), (7.4, 8), (8.0, -4), (8.6, -8), (10, -8)],
    "tomba": [(0, 0), (4.4, 0), (5.3, -5), (6.6, -4), (7.4, 3), (8.0, 0), (8.7, 0), (9.4, -15), (10, -15)],
    "palpE": [(0, 86), (4.9, 86), (5.15, 74), (5.4, 82), (6.05, 14), (6.6, 20), (8.6, 14), (9.3, 6), (10, 6)],
    "palpD": [(0, 86), (5.1, 86), (5.45, 70), (5.65, 78), (6.2, 16), (6.6, 22), (8.6, 18), (9.3, 26), (10, 26)],
    "sobrE": [(0, 6), (5.4, 6), (6.1, -10), (6.6, -4), (8.6, -4), (9.3, -14), (10, -14)],
    "sobrD": [(0, 6), (5.6, 6), (6.2, -8), (6.6, -4), (8.6, 0), (9.3, 8), (10, 8)],
    "boca": [(0, 0), (4.4, 0), (5.4, 3), (6.6, 4), (7.3, 20), (7.9, 16), (8.5, 6), (9.4, 5), (10, 7)],
    "treme": [(0, 0), (3.0, 0), (3.1, 1), (3.9, 1.4), (4.6, .7), (5.4, .2), (6.6, 0), (10, 0)],
    "punhoE": [(0, 0), (6.7, 0), (7.1, -40), (7.6, 0), (10, 0)],
    "olhar": [(0, [0, 0]), (5.4, [0, 0]), (6.1, [0, 4]), (6.3, [-14, 4]), (6.6, [-14, -4]), (8.6, [-6, -8]), (10, [-6, -10])],
    "maoE": [(0, [-10.5, -5, 7.6]), (6.65, [-10.5, -5, 7.6]), (7.15, [-11.5, -9, 17]), (7.6, [-9.4, -13.2, 9.2]), (10, [-9.4, -13.2, 9.2])],
    "maoD": [(0, [10.5, -4, 7.6]), (10, [10.5, -4, 7.6])],
}


def fatia(P, a, b):
    """Curva do filme -> chaves do plano. Uma chave por quadro, para a suavizacao entre chaves nao mudar no corte."""
    def em(t):
        for (x, p), (y, q) in zip(P, P[1:]):
            if t <= y:
                k = max(0, min(1, (t - x) / (y - x)))
                k = k * k * (3 - 2 * k)
                return [i + (j - i) * k for i, j in zip(p, q)] if isinstance(p, list) else p + (q - p) * k
        return P[-1][1]
    n = round((b - a) * FPS) - 1
    return [[i / n, em(a + i / FPS)] for i in range(0, n + 1)]


def bicho(i, **k):
    a, b = CORTES[i], CORTES[i + 1]
    return dict(em=[5.5, 78], escala=1.8, acao="olhar", t0=a, pisca=[8.15, 9.62], **{n: fatia(P, a, b) for n, P in CURVAS.items()}, **k)


def comuns(i, **k):
    return {"MACHADO": bicho(i, **k), "GAIVOTAS": dict(em=[0, 0], acao="voar", t0=CORTES[i], medo=3.15), "RUA": dict(em=[0, 0], acao="viva", t0=CORTES[i], tremores=TREM)}


def poeira(i, L):
    return [dict(t=t - CORTES[i], em=e, esc=s) for t, e, s in L]


GENTE = dict(rosto="alegre", acao="andar")
MEDO = dict(rosto=[[0, "atento"], [.5, "pavor"]], acao="parado", cabeca=[[0, 0], [.5, -14]], gesto="freio", g0=.1)
PLANOS = [
    dict(id="m1", falas=[dict(quem="narrador", texto=N1)], atores=dict(comuns(0), KAU=dict(em=[-.32, -2.1], giro=180, acao="andar", rosto="alegre", vira=[[0, 0], [.5, 16], [1, 4]]),
                                                 CHICO=dict(GENTE, em=[-.6, 10.3], giro=90), IARA=dict(GENTE, em=[.2, 8.1], giro=-90)),
         cam=dict(de=[-2.4, -10.5, 9.4], ate=[.75, -6.0, 2.0], alvo=[1.6, 20, 9.6], alvo2=[.9, 20, 7.4], lente=23, foco=[0, 14, 4], abertura=16, curva="linear")),
    dict(id="m2", falas=[dict(quem="narrador", texto=N2)], atores=dict(comuns(1, solta=.25), KAU=dict(em=[-.32, 0], giro=214, acao="parado", rosto=[[0, "duvida"], [.45, "pavor"]], boca=[[0, .1], [.5, .2], [1, .6]], cabeca=[[0, 0], [.4, -14], [1, -20]],
                                                 inclina=[[0, 0], [.12, 12], [.35, -7], [.7, 5], [1, -3]], gesto="freio", g0=.06),
                                                 CHICO=dict(MEDO, em=[1.4, 10.3], giro=165), IARA=dict(MEDO, em=[-1.8, 8.1], giro=200)),
         cam=dict(de=[.45, -4.8, .75], ate=[.40, -4.3, .75], alvo=[.55, 20, 8.6], lente=22, foco=[-.3, 0, 1.4], abertura=14, tremor=.012),
         poeira=poeira(1, [(3.3, [-7, 14, 13.5], 3), (3.5, [7, 20, 13], 3), (3.8, [3, 60, 20], 9), (3.7, [-1, 60, 18], 8)])),
    dict(id="m3", falas=[], atores=comuns(2, solta=-1.05), cam=dict(de=[2.6, 14, 24], ate=[3.2, 20, 24.5], alvo=[5.3, 62, 25], alvo2=[5.0, 62, 30], lente=27, foco=[5, 58, 30], abertura=16, tremor=.006),
         poeira=poeira(2, [(4.6, [4, 60, 24], 10), (4.75, [9, 60, 18], 10), (5.0, [-6, 60, 20], 10), (5.2, [16, 60, 20], 10), (5.7, [-14, 60, 15], 9), (5.35, [4, 59, 17], 11)])),
    dict(id="m4", falas=[], atores=dict(comuns(3, solta=.3, baque=[[1.0, 2.0]]), KAU=dict(em=[-.32, 0], giro=186, acao="parado", rosto="pavor", cabeca=[[0, -16], [.5, -30], [1, -26]], inclina=[[0, -3], [.5, -10], [.6, 10], [.8, -4], [1, -6]], gesto="freio", g0=.5),
                                        CHICO=dict(acao="correr", rosto="pavor", em=[1.5, 7.5], giro=0, gesto="fuga")),
         cam=dict(de=[.9, -10.8, .8], ate=[.8, -10.0, .8], alvo=[.9, 20, 9.0], alvo2=[.9, 20, 11.6], lente=27, foco=[-.3, 0, 1.4], abertura=16),
         poeira=poeira(3, [(MAO, [-11, 54, 16], 9), (MAO + .03, [-14, 52, 16], 8), (MAO + .05, [-8, 54, 14], 7), (MAO + .1, [-7, 30, 11], 4), (MAO + .1, [7, 26, 11], 4)])),
    dict(id="m5", falas=[], atores=dict(comuns(4), KAU=dict(em=[-.32, 0], giro=50, acao="parado", rosto="pavor", cabeca=[[0, -8], [.4, -18], [1, -15]], vira=[[0, 34], [.35, 12], [1, 14]], boca=[[0, .8], [.4, .5], [.6, .1], [.75, .6], [1, .5]], gesto="medo", g0=.30)),
         cam=dict(de=[.42, -3.9, 1.12], ate=[.32, -3.4, 1.12], alvo=[.3, 20, 7.8], lente=21, foco=[-.32, 0, 1.4], abertura=14)),
]
if __name__ == "__main__":
    for p in PLANOS:
        p["cena"] = "shortrua_dia"
    q = [round(c * FPS) for c in CORTES]
    json.dump(dict(fps=FPS, perfil="tiktok_facebook", vozes=dict(narrador={}), planos=PLANOS), open(A + "/roteiro.json", "w"), ensure_ascii=False)
    json.dump(dict(fps=FPS, total=q[-1], planos=[dict(id=p["id"], cena=p["cena"], inicio=a / FPS, quadros=b - a) for p, a, b in zip(PLANOS, q, q[1:])]), open(A + "/tempo.json", "w"))
