"""Cena da thumbnail vertical: python capa.py saida/  (roteiro.json e tempo.json de um plano so)"""
import json
import math
import sys

F = ["LOJA", "PIZZA", "FUT", "EMPRESA", "OBRA", "CHEF", "SOCIAL2", "DJ", "MOLETOM", "MEDICO", "MOLETOM2", "FUT2", "SOCIAL"]
at = {"LUCAS": dict(em=[0, -10.2], giro=0, acao="parado", gesto="cabeca", rosto="chocado", boca=.55, vidrado=1)}
i = 0
for y, n in ((-8.7, 4), (-7.5, 5), (-6.3, 6), (-5.0, 7), (-3.6, 8)):
    for k in range(n):
        x = (k - (n - 1) / 2) * (1.05 if y > -8 else .98)
        at[F[(i * 5 + 1) % 13] + f"#{i}"] = dict(em=[round(x, 2), round(y + .15 * math.sin(i * 2), 2)], giro=round(-14 * x), acao="parado", rosto=("sarcasmo", "genial", "sorriso", "tedio")[i % 4], vidrado=1, **({"gesto": ("cruzar", "bolso", "cintura")[i % 3]} if i % 2 else {}))
        i += 1
p = dict(id="capa", cena="avenida_dia", falas=[], atores=at, cam=dict(de=[.12, -12.75, 2.75], ate=[.12, -12.75, 2.75], alvo=[0, -9.6, 1.88], lente=22, foco="LUCAS", abertura=9, giro=-3))
json.dump(dict(titulo="capa", fps=30, vozes={}, musica=[], planos=[p]), open(sys.argv[1] + "/roteiro.json", "w"))
json.dump(dict(fps=30, total=12, planos=[dict(id="capa", cena="avenida_dia", quadros=12, inicio=0, falas=[])]), open(sys.argv[1] + "/tempo.json", "w"))
