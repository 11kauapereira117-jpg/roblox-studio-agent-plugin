"""Fichas do elenco do motor longo V2.1 (somam com gente.FICHA). Silhueta, altura, cabelo e roupa diferentes para cada um; o heroi segue com a cor mais forte."""
from gente import *
CORPO.update(jovem=dict(quadril=.70, coxa=.305, canela=.300, tronco=.48, omb=.145, sup=.27, ante=.26, cab=.248, larg=.95)); R0.update(jovem=.55)
E = dict(tenis="3a2a34", sola="f6efe0")
FICHA.update(
    heroi=dict(base="heroi"), uniforme=dict(base="heroi", cap=False, roupa="heroi", blusa="d8433b", punho="ffd84e", calca="3a4fa8", capa="3a4fa8", cordao="ffd84e", tenis="ffd84e", sola="f6efe0"),
    professora=dict(base="mae", r=.250, larg=.88, cab="coque", cap=False, roupa="vestido", blusa="4f8a8b", punho="3d6d70", calca="d9a074", cabelo="5a3040", luz="8a5060", cordao="f6e3b8", pele="e9b48c", tenis="5a3040", sola="f6efe0", ac=["grau"], saia=.42),
    vizinho=dict(base="heroi", r=.250, larg=1.18, cab="careca", cap=False, roupa="listra", blusa="d8cbb8", punho="b8a890", calca="6b7a5a", cabelo="c9803f", luz="e0a060", cordao="7a9a8a", pele="f0b890", ac=["bigode"], barriga=[1.1, 1.24, 1.30, 1.22, 1.08, 1.0, 1.0, 1.0], **E),
    comprador=dict(base="heroi", r=.240, larg=.92, cab="lado", cap=False, roupa="camisa", blusa="8fa9c8", punho="708ab0", calca="6b5a4a", cabelo="3a2a34", luz="6a5a6a", cordao="fbf6ea", pele="d9a074", ac=["grau"], **E),
    ladrao=dict(base="heroi", r=.245, larg=1.02, cab="gorro", cap=False, roupa="listra", blusa="e6e0d2", punho="4a4660", calca="4a4660", cabelo="3a3850", luz="5a5870", cordao="4a4660", pele="e9c4a0", ac=["mascara"], tenis="c8604c", sola="f6efe0"),
    policial=dict(base="heroi", r=.245, larg=1.12, cab="quepe", cap=False, roupa="farda", blusa="4a68a8", punho="3a5590", calca="2f3f6a", cabelo="2f3f6a", luz="5a78b8", cordao="f2b93b", pele="a86a48", ac=["distintivo", "bigode"], **E),
    policial2=dict(base="mae", r=.245, larg=.95, cab="quepe", cap=False, roupa="farda", blusa="4a68a8", punho="3a5590", calca="2f3f6a", cabelo="2f3f6a", luz="5a78b8", cordao="f2b93b", pele="f0c39c", ac=["distintivo"], **E),
    engenheiro=dict(base="heroi", r=.245, larg=1.06, cab="capacete", cap=False, roupa="colete", blusa="e88a3a", punho="d8cbb8", calca="4c5a84", cabelo="f2c14e", luz="ffe08a", cordao="fbf6ea", pele="e9b48c", ac=["barba"], **E),
    engenheira=dict(base="mae", r=.250, larg=.90, cab="capacete", cap=False, roupa="colete", blusa="e88a3a", punho="d8cbb8", calca="4c5a84", cabelo="fbf6e6", luz="ffffff", cordao="fbf6ea", pele="8a5a42", ac=["grau"], **E),
    empresaria=dict(base="mae", r=.250, larg=.95, cab="coque", cap=False, roupa="terno", blusa="7a4a68", punho="63395a", calca="4a3048", cabelo="2b2440", luz="5a5088", cordao="fbf6ea", gravata="f2c14e", pele="d9a074", tenis="2b2440", sola="4a4060"),
    governo=dict(base="heroi", r=.240, larg=1.0, cab="lado", cap=False, roupa="terno", blusa="5a5a68", punho="48485a", calca="48485a", cabelo="b8b4c0", luz="e0dce8", cordao="fbf6ea", gravata="3d8fc4", pele="f7dcc0", tenis="2b2440", sola="4a4060", ac=["grau"]),
    crianca=dict(base="mae", r=.235, larg=.78, g=.84, cab="marias", cap=False, roupa="vestido", blusa="f2a0b0", punho="d8808f", calca="f7dcc0", cabelo="a8503a", luz="d07a5a", cordao="ffd84e", pele="f7dcc0", tenis="d8433b", sola="f6efe0", saia=.20, cilio=False),
    pai=dict(base="heroi", r=.248, larg=1.14, cab="curto", cap=False, roupa="camisa", blusa="7a9a6a", punho="64825a", calca="5a4a5a", cabelo="a8503a", luz="d07a5a", cordao="fbf6ea", pele="f0c39c", ac=["barba"], **E),
    maezinha=dict(base="mae", r=.250, larg=.90, cab="longo", cap=False, roupa="vestido", blusa="c8a04a", punho="a8843a", calca="f7dcc0", cabelo="c88a4a", luz="e8b070", cordao="f6efe0", pele="f7dcc0", tenis="8a5a42", sola="f6efe0"),
    fortao=dict(base="heroi", r=.250, larg=1.08, cab="espeta", cap=False, roupa="moletom2", blusa="8a6fc0", punho="7058a8", calca="3f6470", cabelo="d89a3a", luz="f2c870", cordao="f6efe0", pele="f7dcc0", barriga=[1.05, 1.16, 1.2, 1.14, 1.05, 1.0, 1.0, 1.0], **E),
    amiga=dict(base="mae", r=.245, larg=.84, cab="cachos", cap=False, roupa="blusa", blusa="3d8fc4", punho="2f74a4", calca="6b5a7a", cabelo="4a2a24", luz="7a4a3a", cordao="ffd84e", pele="8a5a42", tenis="f2c14e", sola="f6efe0"))
TIPO.update(uniforme="heroi", professora="moca", vizinho="forte", comprador="homem", ladrao="homem", policial="homem", policial2="moca", engenheiro="homem", engenheira="moca", empresaria="moca", governo="homem", crianca="crianca", pai="homem", maezinha="moca", fortao="jovem", amiga="jovem")
FICHA["fortao"]["roupa"] = "listra"
