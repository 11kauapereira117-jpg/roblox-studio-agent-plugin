"""Os tres quadros de conceito (A, B, C): o mesmo instante do ataque em tres estilos. python3 conceitos.py a|b|c PASTA"""
import json
import os
import sys


def plano(v):
    V, s = v.upper(), "_C" if v == "c" else ""
    LU, PA, SO = f"LUCAS_{V}", f"PAI_C{V}", f"SOMBRA_{V}"
    z = {"a": 0, "b": .10, "c": .06}[v]
    return dict(id="q" + v, cena="festa_" + v, atores={
        SO: dict(em=[.42, .52], giro=-34, acao="cena", humor="feroz", vidrado=1, boca=.95, quadril=[0, .30, -.12], tronco=[40, -4, -8], cabeca=[-30, 8, -2], garra=.10, pes={"L": [.26, -.40, 0, -26], "R": [-.24, .46, 0, 0]},
                 mao={"R": dict(em=[-.92, -.42, 1.98 + z], gira=80, dobra=-20, polo=[-.6, .5, .9]), "L": dict(em=[.98, -.42, 1.42], gira=60, dobra=10, polo=[1, .4, .6])}),
        PA: dict(em=[-.52, -.78], giro=52, acao="cena", rosto="chocado", quadril=[0, -.20, -.16], tronco=[-24, 4, -14], cabeca=[-4, -8, -8], pes={"L": [.18, .34, .16, 24], "R": [-.16, -.34, 0, -14]},
                 mao={"L": dict(em=[-.14, -.98, 1.42], gira=80, dobra=60, polo=[.5, .3, -1]), "R": dict(em=[-.86, -1.12, 1.30], gira=80, dobra=50, polo=[-.8, .3, -.8])}),
        LU: dict(em=[.86, -.52], giro=-8, acao="cena", rosto="grito", quadril=[0, -.04, -.14], bacia=[0, 0, 10], tronco=[-10, 12, 16], cabeca=[2, 10, -34], pes={"L": [.30, .26, 0, 10], "R": [-.14, -.14, 0, -10]},
                 mao={"R": dict(em=[.74, -.46, 1.52], gira=20, dobra=10, polo=[-.6, -.2, -.8]), "L": dict(em=[1.0, -.40, 1.40], gira=20, dobra=10, polo=[.8, -.3, -.6])}),
    }, cam=dict(de=[-.10, -3.05, .84], ate=[-.10, -3.05, .84], alvo=[.02, 0, 1.26], lente=23, abertura=4, foco=[0, -.5, 1.5], ilumina=[0, -.3, 1.5]), objetos={
        "BOLO" + s: dict(em=[-.40, -1.30, .62], rot=[48, -30, 20]), "PRATO" + s: dict(em=[-.72, -1.42, .40], rot=[70, 20, 0]), "FATIA" + s: dict(em=[-.10, -1.42, .86], rot=[-40, 60, 20]),
        "CADEIRA18" + s: dict(em=[-1.42, -.10, .12], rot=[-34, 26, 30]), "PRESENTE" + s: dict(em=[1.10, -1.22, .02], rot=[0, 0, 24]), "TAMPA" + s: dict(em=[.52, -1.10, .36], rot=[34, 24, 10]), "COPO" + s: dict(em=[.16, -1.30, .52], rot=[80, 30, 0])})


if __name__ == "__main__":
    v, pasta = sys.argv[1:3]
    os.makedirs(pasta, exist_ok=True)
    p = plano(v)
    json.dump(dict(titulo="Conceito " + v.upper(), fps=30, musica=[], personagens={}, planos=[p]), open(pasta + "/roteiro.json", "w"), ensure_ascii=False)
    json.dump(dict(fps=30, total=6, planos=[dict(id=p["id"], cena=p["cena"], inicio=0, quadros=6)]), open(pasta + "/tempo.json", "w"))
