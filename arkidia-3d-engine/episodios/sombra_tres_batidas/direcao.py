"""Todo mundo tem um monstro de estimacao: planos, corte por corte, nos tempos da narracao (segundos).

python3 direcao.py A|B PASTA [--so a1,a2]   -> PASTA/roteiro.json e tempo.json (A: elenco em blocos; B: pessoas de proporcao real)"""
import json
import os
import sys

FPS = 30


def planos(v):
    B = v == "B"
    LUCAS, PAI, MENINA, MENINO = ("LUCAS_R", "PAI_R", "MENINA_R", "MENINO_R") if B else ("LUCAS", "PAI_A", "BIA", "LEO")
    q, r = "quarto18_" + ("manha" if B else "atual"), "avenida_dia"
    crianca = {} if B else {"escala": .64}
    P = []

    def p(i, a, b, cena, atores, cam, objetos=None, **k):
        P.append(dict(id=i, ini=a, fim=b, cena=cena, atores=atores, cam=cam, objetos=objetos or {}, **k))
    # --- 1. ataque: comeca no meio do bote
    pes = {"L": [[0, [.24, .62, 0, 0]]], "R": [[0, [-.20, -.42, 0, -24]]]}
    p("a1", 0, 1.62, q, {
        "SOMBRA": dict(em=[.58, -.50], giro=-80, acao="cena", humor="feroz", ritmo=9, tique=.4, vidrado=1, pes=pes, garra=[[0, .02], [.5, .40, "seco"], [1.0, .12], [1.7, .5]],
                       quadril=[[0, [0, .20, -.20]], [.40, [0, .42, -.20], "seco"], [.95, [0, .30, -.22]], [1.3, [0, .46, -.18], "seco"], [1.7, [0, .44, -.18]]], tronco=[[0, [22, 4, 8]], [.40, [29, -4, -6], "seco"], [.95, [24, 2, 2]], [1.3, [30, -2, -4], "seco"], [1.7, [29, 3, 0]]],
                       cabeca=[[0, [-12, 8, 26]], [.4, [-14, -8, 32], "seco"], [1.7, [-12, 8, 26]]],
                       mao={"L": dict(em=[[0, [.02, -1.12, 2.46]], [.40, [-1.10, -.92, 1.96], "seco"], [.95, [-.98, -.96, 1.98]], [1.3, [-1.18, -.88, 1.86], "seco"], [1.62, [-1.16, -.88, 1.84]]], gira=70, dobra=24, polo=[.5, .2, 1]),
                            "R": dict(em=[[0, [-.42, -.22, 2.12]], [.45, [-.96, -.30, 1.92], "seco"], [1.62, [-1.08, -.30, 1.84]]], gira=70, dobra=28, polo=[-.8, .1, .3])}),
        PAI: dict(em=[-1.50, -.55], giro=64, acao="cena", rosto="chocado", treme=1.0, ritmo=8, quadril=[[0, [0, -.02, -.04]], [.40, [0, -.17, -.12], "seco"], [1.62, [0, -.20, -.13]]],
                  tronco=[[0, [-6, 0, 0]], [.4, [-17, 5, 0], "seco"], [1.62, [-15, 3, 0]]], cabeca=[[0, [2, 0, 0]], [.4, [-2, -6, 0], "seco"], [1.62, [0, -4, 0]]],
                  pes={"L": [[0, [.14, .14, 0, 0]]], "R": [[0, [-.14, -.06, 0, 0]], [.12, [-.14, -.12, .08, -10]], [.3, [-.14, -.34, 0, -16]]]},
                  mao={"L": dict(em=[[0, [-1.30, -.44, 1.36]], [.35, [-1.36, -.44, 1.58], "seco"], [1.62, [-1.35, -.44, 1.55]]], gira=80, dobra=62),
                       "R": dict(em=[[0, [-1.28, -.86, 1.24]], [.35, [-1.36, -.92, 1.40], "seco"], [1.62, [-1.35, -.90, 1.36]]], gira=80, dobra=62)}),
        LUCAS: dict(em=[-.80, -.66], giro=76, acao="cena", rosto=[[0, "grito"], [.5, "esforco"], [.72, "grito"]], ritmo=9, treme=.8, quadril=[[0, [0, .10, -.10]], [.4, [0, -.03, -.13], "seco"], [.95, [0, .10, -.14]], [1.3, [0, -.02, -.15], "seco"], [1.62, [0, .02, -.15]]],
                    tronco=[[0, [16, 0, 0]], [.4, [4, 0, 4], "seco"], [.95, [18, 0, 0]], [1.3, [6, 0, 4], "seco"]], cabeca=[[0, [-16, 0, -44]], [.4, [-14, -6, -52], "seco"], [1.62, [-18, 4, -48]]],
                    pes={"L": [[0, [.14, .20, 0, 0]]], "R": [[0, [-.15, -.42, 0, -26]]]},
                    mao={"L": dict(em="SOMBRA:UpperTorso:2.6", desvio=[-.17, .11, .0], gira=80, dobra=64), "R": dict(em="SOMBRA:UpperTorso:2.2", desvio=[-.18, -.11, -.02], gira=80, dobra=64)}),
    }, dict(de=[-1.34, -3.42, .96], ate=[-1.46, -3.08, 1.02], alvo=[-.66, -.60, 1.44], alvo2=[-.78, -.60, 1.46], lente=20, abertura=5, foco=[-.8, -.65, 1.5], ilumina=[-.8, -.6, 1.5], curva="reto", tremor=.010),
        {"BOLO": dict(em=[[[0, -1.12], [.25, -1.16], [1, -1.30]], [[0, -1.05], [1, -1.35]], [[0, 1.02], [.10, 1.10], [.40, .10], [1, .10]]], rot=[[[0, 24], [.40, 172], [1, 178]], [[0, 14], [.40, 24], [1, 20]], 0])},
        baques=[[.02, 1.6], [.40, 1.4], [1.3, 1.2]])
    # --- 2. o rosto da criatura
    p("a2", 1.62, 3.12, q, {
        "SOMBRA": dict(em=[.12, -.62], giro=-90, acao="cena", humor=[[0, "atento"], [.35, "feroz"]], ritmo=7, tique=1, vidrado=1, quadril=[[0, [0, .44, -.34]], [.9, [0, .56, -.36]]],
                       tronco=[[0, [34, 0, 0]], [.9, [44, 0, 3]]], cabeca=[[0, [-26, 12, -8]], [.45, [-38, -7, 4], "seco"], [1.0, [-36, -9, 6]], [1.18, [-42, 7, -4], "seco"], [1.5, [-44, 5, -2]]], pes=pes, garra=[[0, .1], [.6, .55, "seco"], [1.5, .2]],
                       mao={"L": dict(em=[[0, [-1.00, -1.02, 1.12]], [.5, [-1.22, -.98, 1.30], "seco"], [1.5, [-1.26, -.98, 1.28]]], gira=60, dobra=30, polo=[.6, .5, .5]), "R": dict(em=[[0, [-.80, -.16, 1.78]], [1.5, [-1.0, -.16, 1.72]]], gira=60, dobra=30, polo=[-.6, .5, .6])}),
        **({} if not B else {PAI: dict(em=[-1.75, -.66], giro=90, acao="cena", rosto="chocado", treme=1.5, tronco=[-14, 0, 0], mao={"R": dict(em=[[0, [-1.45, -.98, 1.20]]], gira=70, dobra=60), "L": dict(em=[[0, [-1.45, -.38, 1.24]]], gira=70, dobra=60)})}),
    }, dict(de=[-2.02, -1.10, 1.56], ate=[-1.86, -1.06, 1.56], alvo=[-.60, -.54, 1.72], alvo2=[-.70, -.44, 1.70], lente=30, abertura=2.4, foco=[-.78, -.62, 1.74], ilumina=[-.7, -.6, 1.7], tremor=.006))
    # --- 3. garra na parede, ao lado do rosto do pai
    p("a3", 3.12, 3.88, q, {
        "SOMBRA": dict(em=[-.40, -1.12], giro=-90, acao="cena", humor="feroz", ritmo=9, vidrado=1, quadril=[0, .50, -.30], tronco=[34, 0, 0], cabeca=[-32, 0, 0], pes=pes, garraR=[[0, .0], [.2, .30, "seco"]], garraL=.3,
                       mao={"R": dict(em=[[0, [-1.45, -.96, 2.05]], [.17, [-2.20, -1.02, 1.78], "seco"], [.8, [-2.20, -1.02, 1.74]]], gira=[[0, 40], [.17, 88, "seco"]], dobra=74, polo=[-.2, .3, 1]),
                            "L": dict(em=[[0, [-1.1, -1.5, .9]], [.8, [-1.2, -1.5, .95]]], gira=60, dobra=30, polo=[.6, .5, .2])}),
        PAI: dict(em=[-2.04, -1.46], giro=78, acao="cena", rosto="chocado", treme=1.6, ritmo=10, tronco=[[0, [-2, 0, 0]], [.17, [-6, 6, 0], "seco"]], cabeca=[[0, [0, 0, 0]], [.17, [-6, 10, -14], "seco"], [.8, [-6, 8, -10]]],
                  mao={"R": dict(em=[[0, [-1.70, -1.72, 1.22]]], gira=70, dobra=62), "L": dict(em=[[0, [-1.70, -1.22, 1.26]]], gira=70, dobra=62)}),
    }, dict(de=[-.98, -2.62, 1.60], ate=[-1.08, -2.50, 1.60], alvo=[-2.02, -1.30, 1.62], lente=31, abertura=3, foco=[-2.0, -1.42, 1.66], ilumina=[-1.95, -1.35, 1.6], tremor=.006), baques=[[.17, 3.0]])
    # --- 4. Lucas puxa o braco dele
    p("a4", 3.88, 4.62, q, {
        "SOMBRA": dict(em=[.34, -.72], giro=-90, acao="cena", humor="feroz", vidrado=1, quadril=[0, .30, -.36], tronco=[30, 0, 0], cabeca=[-24, 0, 0], pes=pes,
                       mao={"L": dict(em=[-1.6, -1.3, 1.6], gira=60, dobra=40), "R": dict(em=[[0, [-1.18, -.46, 1.16]], [.3, [-1.04, -.40, 1.24], "seco"], [.8, [-1.16, -.44, 1.16]]], gira=60, dobra=30, polo=[-.3, .6, .5])}),
        LUCAS: dict(em=[-.62, .16], giro=-14, acao="cena", rosto=[[0, "esforco"], [.42, "grito"]], treme=1.0, ritmo=9, quadril=[[0, [0, 0, -.06]], [.3, [0, -.14, -.10], "seco"], [.8, [0, -.08, -.08]]], tronco=[[0, [10, 0, 0]], [.3, [-6, 4, 0], "seco"], [.8, [-2, 0, 0]]],
                    cabeca=[[0, [0, 0, -12]], [.4, [-6, -8, -18], "seco"]],
                    mao={"L": dict(em="SOMBRA:RightLowerArm:.55", desvio=[.11, .07, .05], gira=50, dobra=-20), "R": dict(em="SOMBRA:RightLowerArm:.92", desvio=[.07, .07, .05], gira=50, dobra=-20)}),
    }, dict(de=[-1.86, -1.12, 1.50], ate=[-1.74, -1.00, 1.52], alvo=[-.62, .02, 1.46], lente=31, abertura=2.6, foco=[-.62, .05, 1.6], ilumina=[-.62, .0, 1.6], tremor=.006))
    # --- 5. a regra do mundo
    p("b1", 4.62, 6.10, r, {
        "MUSGO": dict(em=[.62, 1.6], giro=0, acao="andar", vel=.030, humor="sereno", garra=.3, cabeca=8, vira=-14),
        MENINA: dict(**crianca, em=[-.18, 1.45], giro=0, acao="andar", vel=.030, rosto="sorriso", vira=20, cabeca=-12),
        "BRUMA": dict(em=[-1.25, 3.6], giro=0, acao="andar", vel=.026, humor="terno"),
        MENINO: dict(**crianca, em=[-1.75, 3.4], giro=0, acao="andar", vel=.026, rosto="sorriso", vira=-16),
    }, dict(de=[-.30, -2.55, .82], ate=[-.10, -2.75, .82], alvo=[.12, 1.2, 1.12], lente=32, abertura=3, foco=[.1, 1.0, 1.2], ilumina=[.1, 1.0, 1.2]))
    p("b2", 6.10, 7.30, r, {
        "BRUMA": dict(em=[.12, .02], giro=-52, acao="cena", humor=[[0, "atento"], [.5, "terno"]], quadril=[[0, [0, 0, -.01]], [.5, [0, 0, .03]], [1.2, [0, 0, -.01]]], cabeca=[[0, [-6, 10, 0]], [.5, [-14, -12, 0]], [1.2, [-10, -4, 0]]], tronco=[[0, [2, 0, 0]], [.5, [10, 0, 0]]],
                      mao={"R": dict(em=[[0, [-.02, .0, .56]], [.4, [-.06, .02, .58]]], gira=60, dobra=60)}),
        MENINO: dict(**crianca, em=[-.42, .10] if B else [-.50, .26], giro=70 if B else 58, acao="cena", rosto="sorriso", quadril=[0, .02, -.34], tronco=[[0, [12, 0, 0]], [1.2, [16, 3, 0]]], cabeca=[[0, [-12, 0, -16]], [.6, [-14, 8, -22]]], pes={"L": [[0, [.12, .22, 0, 0]]], "R": [[0, [-.12, -.26, 0, -34]]]},
                     mao={"R": dict(em=[-.20, -.06, .56] if B else [-.42, -.16, .30], gira=60, dobra=60), "L": dict(em="BRUMA:Head:1", desvio=[[0, [.02, .02, .10]], [.4, [-.01, .05, .11]], [.8, [.03, .0, .10]], [1.2, [.0, .04, .11]]], gira=30, dobra=70)}),
    }, dict(de=[.02, -1.60, 1.0], ate=[.0, -1.44, 1.0], alvo=[-.12, .06, .98], lente=38, abertura=2.6, foco=[0, 0, .9], ilumina=[0, 0, .95]))
    p("b3", 7.30, 8.0, r, {
        LUCAS: dict(em=[-.26, .42], giro=10, acao="cena", rosto="sorriso", cabeca=[[0, [-4, 0, 22]], [.4, [0, 0, 6]]], tronco=[2, 0, 0]),
        "SOMBRA": dict(em=[.40, .55], giro=-8, acao="cena", humor=[[0, "sereno"], [.3, "atento"]], quadril=[0, 0, -.10], tronco=[10, 0, 0], cabeca=[[0, [-4, 0, -24]], [.34, [-8, 6, 26], "seco"]], garra=.35,
                       mao={"R": dict(em=[-.03, .42, 1.55], gira=80, dobra=40, polo=[-.2, 1, .4])}),
    }, dict(de=[-.25, -2.05, 1.30], ate=[-.14, -1.88, 1.32], alvo=[.06, .5, 1.58], lente=29, abertura=3, foco=[0, .4, 1.6], ilumina=[0, .4, 1.6]))
    return P


def escrever(v, pasta, so=None):
    P = [p for p in planos(v) if not so or p["id"] in so]
    os.makedirs(pasta, exist_ok=True)
    json.dump(dict(titulo="Todo mundo tem um monstro de estimação", fps=FPS, musica=[], personagens={}, planos=P), open(pasta + "/roteiro.json", "w"), ensure_ascii=False)
    t = [dict(id=p["id"], cena=p["cena"], inicio=p["ini"], quadros=round(p["fim"] * FPS) - round(p["ini"] * FPS)) for p in P]
    json.dump(dict(fps=FPS, total=sum(x["quadros"] for x in t), planos=t), open(pasta + "/tempo.json", "w"))


if __name__ == "__main__":
    so = sys.argv[sys.argv.index("--so") + 1].split(",") if "--so" in sys.argv else None
    escrever(sys.argv[1], sys.argv[2], so)
