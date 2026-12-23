"""Direcao de "O problema dos clones". python escrever.py  ->  roteiro.json"""
import json
import math
import os

P = []
CX = 1.72                                                             # altura dos olhos


def olha(em, giro=0, ang=20, d=1.2, h=1.70, al=1.66, lente=50, z=0, chega=.92, foco=None, sobe=0, passa=0, **k):
    """Camera em volta de alguem: ang = quanto sai da frente do rosto. chega < 1 aproxima; passa = desliza de lado."""
    def onde(a, q):
        r = math.radians(giro + a)
        return [round(em[0] + math.sin(r) * q, 3), round(em[1] - math.cos(r) * q, 3)]
    alvo = [em[0], em[1], round(z + al, 3)]
    return dict(de=[*onde(ang, d), z + h], ate=[*onde(ang + passa, d * chega), z + h + sobe], alvo=alvo, lente=lente, abertura=k.pop("abertura", 3.2), giro=k.pop("rola", 0), **({"foco": foco} if foco else {}), **k)


def enquadra(cam, larg):
    """Garante pelo menos larg metros de largura no quadro em pe: abre a lente e, se for preciso, recua a camera."""
    ls = cam["lente"] if isinstance(cam["lente"], list) else [cam["lente"]] * 2
    alvos = cam["alvo"], cam.get("alvo2", cam["alvo"])
    for k, (c, a) in enumerate(zip(("de", "ate"), alvos)):
        d = math.dist(cam[c], a)
        w = larg * (1.12 if k == 0 and ls[1] > ls[0] else 1)
        if d * 20.25 / ls[k] < w:
            ls = list(ls)
            ls[k] = max(24, d * 20.25 / w)
            if d * 20.25 / ls[k] < w - .001:
                r = w * ls[k] / 20.25 / d
                cam[c] = [a[j] + (cam[c][j] - a[j]) * r for j in range(3)]
    cam["lente"] = ls


def pl(i, cena, cam, at=None, ob=None, junto=None, falas=(), **k):
    if not k.pop("solta", 0):
        enquadra(cam, k.pop("larg", .86))
    p = dict(id=i, cena=cena, falas=[dict(quem=q, texto=t) for q, t in falas], atores=at or {}, cam=cam, **k)
    if ob:
        p["objetos"] = ob
    if junto:
        p["junto"] = junto
    P.append(p)


def A(x, y, giro=0, acao="parado", **k):
    return dict(em=[x, y], giro=giro, acao=acao, **k)


def senta(x, y, giro=0, modo="mesa", **k):
    return A(x, y, giro, "sentar", modo=modo, **k)


def divide(at, nome, x, y, giro, lado, u0=.18, u1=.34, novo=None, **k):
    """Duplicacao: a copia nasce dentro do original, escorrega para o lado e a luz abre em volta."""
    c, s = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    f = 1 if lado > 0 else -1
    novo = novo or nome + "#D"
    at[novo] = A(x, y, giro, salto=[[0, [0, 0, -120]], [u0 - .001, [0, 0, -120]], [u0, [0, 0, 0]], [u1, [lado * c, lado * s, 0]], [1, [(lado + .02 * f) * c, (lado + .02 * f) * s, 0]]], **k)
    return dict(em=[x + lado * .5 * c, y + lado * .5 * s, k.get("z", 0)], esc=[[0, .001], [u0 - .02, .001], [u0, .30], [u1 + .10, 1.25]], some=u1 + .12)


N, L, C = "narrador", "lucas", "chefe"
AP, AV, LJ, RE, QD, ES, EN, CO, MA, APN = "ap_dia", "avenida_dia", "loja_dia", "restaurante_dia", "quadra_dia", "escritorio_dia", "escritorio_noite", "concessionaria_dia", "mansao_dia", "ap_noite"

# ---- 1. gancho: a copia nasce no primeiro segundo -------------------------------------------------------------
at = {"LUCAS": A(-.42, -.7, 6, gesto="tocar", rosto=[[0, "neutro"], [.42, "surpreso"]], cabeca=[[0, 14], [.35, 12], [.5, 0]], vira=[[0, 0], [.42, 0], [.62, 34]])}
o = divide(at, "LUCAS", -.42, -.7, 6, .86, .20, .36, rosto=[[0, "neutro"], [.6, "sarcasmo"]], vira=[[0, 0], [.55, 0], [.75, -34]], gesto="bolso")
pl("a01", AP, dict(de=[.02, -3.02, 1.42], ate=[.02, -2.80, 1.45], alvo=[0, -.7, 1.18], lente=[17, 18.5], foco="LUCAS", abertura=6, giro=-2), at, {"CEL": {"mao": ["LUCAS", "R"]}, "ONDA": o},
   falas=[(N, "Nessa cidade, todo mundo podia criar um clone de si mesmo por dia. E o Lucas, que não aguentava mais trabalhar, teve uma ideia que considerava genial. Criou um clone, entregou o uniforme para ele e falou:")],
   sons=[["tecla", .12], ["clonar", .30]], funde=[["LUCAS", "LUCAS#D"]])
at = {"LUCAS": A(-.42, -.7, 62, rosto=[[0, "surpreso"], [.6, "sorriso"]], gesto="celular", cabeca=[[0, 0], [.5, 5], [.8, 0]]), "LUCAS#D": A(.42, -.7, -62, rosto=[[0, "surpreso"], [.6, "sorriso"]], gesto="celular", cabeca=[[0, 0], [.5, 5], [.8, 0]])}
pl("a02", AP, dict(de=[0, -2.35, 1.72], ate=[0, -2.1, 1.72], alvo=[0, -.7, 1.60], lente=21, foco="LUCAS", abertura=5), at, {"CEL": {"mao": ["LUCAS", "R"]}, "CEL.2": {"mao": ["LUCAS#D", "R"]}}, "um", sons=[["plim", .9]])
pl("a03", AP, dict(de=[-1.35, -1.55, 1.05], ate=[-1.05, -1.25, 1.10], alvo=[0, .62, .98], lente=[28, 30], foco="LUCAS", abertura=4, giro=3), {"LUCAS": senta(0, .68, 0, "largado", rosto="cansado", cabeca=[[0, 10], [.45, 6], [.85, 2]], vira=[[0, -18], [.7, -10], [1, 4]])}, None, "E")
pl("a04", AP, dict(de=[.42, -.95, 1.22], ate=[.26, -.42, 1.24], alvo=[0, .60, 1.27], lente=[42, 54], foco="LUCAS", abertura=3, ate_u=.45), {"LUCAS": senta(0, .61, 0, "mesa", rosto=[[0, "tedio"], [.28, "genial"]], gesto="pensar", cabeca=[[0, 8], [.3, -3]])}, None, "teve", sons=[["plim", .55]])
at = {"LUCAS": A(-.9, -1.1, 70, gesto="tocar", rosto="sarcasmo")}
o = divide(at, "LUCAS", -.9, -1.1, 70, .92, .16, .40, rosto="neutro")
pl("a05", AP, dict(de=[1.7, -2.35, .55], ate=[1.5, -2.15, .62], alvo=[-.55, -.75, 1.12], lente=24, foco="LUCAS", abertura=6, giro=-6), at, {"CEL": {"mao": ["LUCAS", "R"]}, "ONDA": o}, "Criou", sons=[["clonar", .1]], funde=[["LUCAS", "LUCAS#D"]])
par = lambda a, b, **k: {"LUCAS": A(-.52, -.8, 90, **a), "LUCAS#D": A(.52, -.8, -90, **b)}
pl("a06", AP, dict(de=[.55, -2.75, 1.50], ate=[.25, -2.6, 1.45], alvo=[0, -.8, 1.30], lente=22, foco="LUCAS", abertura=5), par(dict(gesto="caixa", rosto="sorriso"), dict(gesto="caixa", g0=.25, rosto=[[0, "neutro"], [.6, "desconfiado"]], cabeca=[[0, 0], [.5, 16], [1, 12]])),
   {"UNIFORME": {"mao": ["LUCAS", "RL"], "gira": 0, "desvio": [.10, 0, .02]}}, "entregou", sons=[["pano", .15]], funde=[["LUCAS", "LUCAS#D"]])

# ---- 2. o plano ------------------------------------------------------------------------------------------------
pl("b01", AP, dict(de=[1.12, -1.42, 1.72], ate=[1.05, -1.36, 1.72], alvo=[-.42, -.74, 1.60], lente=[40, 43], foco="LUCAS", abertura=3), par(dict(gesto="explicar", rosto="falando", vira=-6), dict(gesto="caixa", rosto="desconfiado")),
   {"UNIFORME": {"mao": ["LUCAS#D", "RL"], "gira": 0}}, falas=[(L, "Hoje tu trabalha, amanhã a gente troca.")], fala="LUCAS", sobra=.55)
pl("b02", AP, olha((.52, -.8), -90, 26, 1.05, foco="LUCAS#D", chega=.9), par(dict(gesto="bolso", rosto="sarcasmo"), dict(gesto="caixa", rosto=[[0, "desconfiado"], [.62, "tedio"]], cabeca=[[0, 0], [.55, 0], [.68, 16], [.85, 3]])),
   {"UNIFORME": {"mao": ["LUCAS#D", "RL"], "gira": 0}}, "amanhã")

# ---- 3. preguica em cadeia ----------------------------------------------------------------------------------------
Z = dict(z=.15)
transito = lambda: {"CARRO.1": dict(em=[-1.6, 40, 0], rumo=[0, -9, 0]), "CARRO.9": dict(em=[1.6, -20, 0], rot=[0, 0, 180], rumo=[0, 8, 0])}
pl("c01", AV, dict(de=[6.6, -3.6, .62], ate=[6.6, -3.6, .85], alvo=[7.3, .4, 1.25], lente=26, foco="LOJA", abertura=5, segue="LOJA", giro=4), {"LOJA": A(7.3, 1.2, 0, "andar", vel=.040, rosto="tedio", **Z), "SOCIAL": A(8.3, -6.5, 180, "andar", vel=.05, **Z)}, transito(),
   falas=[(N, "Só que o clone tinha exatamente a mesma personalidade do Lucas, ou seja, também era preguiçoso. Então, antes de chegar ao trabalho, ele criou outro clone. E esse outro criou mais um. Enquanto isso, o Lucas original estava em casa jogando videogame, achando que tinha descoberto o segredo da vida, até que recebeu uma ligação do chefe.")], sons=[["cidade", 0]])
pl("c02", AV, dict(de=[6.72, -1.5, 1.80], ate=[6.80, -1.35, 1.82], alvo=[7.3, 0, 1.78], lente=46, foco="LOJA", segue="LOJA"), {"LOJA": A(7.3, 0, 0, "andar", vel=.030, rosto=[[0, "tedio"], [.6, "cansado"]], cabeca=[[0, 0], [.5, 10], [1, 4]], **Z)}, None, "mesma", sons=[["cidade", 0]])
pl("c03", AV, dict(de=[4.7, 1.5, 1.05], ate=[5.05, 1.8, 1.10], alvo=[7.6, 3, 1.05], lente=28, foco="LOJA", abertura=5, giro=-3), {"LOJA": senta(7.63, 3.0, -90, "largado", rosto=[[0, "cansado"], [.55, "dormindo"]], cabeca=[[0, 0], [.6, 0], [.8, 18]], **Z)}, None, "ou", sons=[["cidade", 0], ["suspiro", .35]])
pl("c04", AV, dict(de=[5.6, .4, 1.8], ate=[5.8, .8, 1.75], alvo=[7.1, 2.4, 1.72], lente=36, foco="LOJA"), {"LOJA": A(6.9, 2.4, -30, gesto="tocar", rosto=[[0, "tedio"], [.5, "sarcasmo"]], cabeca=[[0, 14], [.55, 12], [.7, 0]], **Z)}, {"CEL": {"mao": ["LOJA", "R"]}, "CARRO.2": dict(em=[1.6, -4, 0], rot=[0, 0, 180], rumo=[0, 7, 0])}, "Então", sons=[["cidade", 0], ["tecla", .7]])
at = {"LOJA": A(7.1, -1.2, -20, gesto="tocar", rosto="sarcasmo", **Z)}
o = divide(at, "LOJA", 7.1, -1.2, -20, .9, .14, .34, rosto=[[0, "neutro"], [.6, "tedio"]], **Z)
pl("c05", AV, dict(de=[6.75, -4.7, .75], ate=[6.85, -4.4, .8], alvo=[7.5, -1.35, 1.22], lente=23, foco="LOJA", abertura=6, giro=5), at, {"CEL": {"mao": ["LOJA", "R"]}, "ONDA": o}, "ele", sons=[["clonar", .1]], funde=[["LOJA", "LOJA#D"]])
at = {"LOJA#D": A(-.5, 5.2, 0, gesto="tocar", rosto="sarcasmo")}
o = divide(at, "LOJA", -.5, 5.2, 0, .88, .10, .5, "LOJA#E", rosto="tedio")
pl("c06", LJ, dict(de=[.6, 2.7, 1.0], ate=[.3, 2.8, 1.05], alvo=[-.07, 5.2, 1.25], lente=21, foco="LOJA#D", abertura=6), at, {"CEL": {"mao": ["LOJA#D", "R"]}, "ONDA": o}, "E", sons=[["clonar", .02]], funde=[["LOJA#D", "LOJA#E"]])
at = {"LOJA#E": A(-3.0, -1.7, 20, gesto="tocar", rosto="sarcasmo"), "LOJA#D": A(-4.2, -1.9, 20, rosto="tedio", gesto="bolso")}
o = divide(at, "LOJA", -3.0, -1.7, 20, .88, .08, .4, "LOJA#F", rosto="neutro")
pl("c07", LJ, dict(de=[-1.7, -4.9, 2.3], ate=[-1.9, -4.6, 2.2], alvo=[-3.1, -1.8, 1.25], lente=26, foco="LOJA#E", abertura=6, giro=-5), at, {"CEL": {"mao": ["LOJA#E", "R"]}, "ONDA": o}, "criou", sons=[["clonar", .02]], funde=[["LOJA#E", "LOJA#F"]])
fila = {f"LOJA#{i}": A(-4.2 + .14 * (i % 2), 14.0 - 1.15 * i, 0, "andar", vel=.045, rosto=("tedio", "cansado", "neutro", "sarcasmo")[i % 4]) for i in range(8)}
for i, e in enumerate(fila.values()):                                    # atravessam na faixa, um atras do outro
    e.update(em=[-3.6 + .95 * i, 13.6 + .12 * (i % 2)], giro=90)
pl("c08", AV, dict(de=[.5, 5.2, 5.2], ate=[1.3, 6.0, 4.4], alvo=[.4, 13.6, .7], alvo2=[1.2, 13.6, .8], lente=21, foco="LOJA#4", abertura=9, giro=-3), fila, {"CARRO.9": dict(em=[1.6, 9.4, 0], rot=[0, 0, 180]), "CARRO.3": dict(em=[-1.6, 18.2, 0])}, "Enquanto", sons=[["cidade", 0], ["buzina", .5]])
pl("c09", AP, dict(de=[1.5, -1.9, .95], ate=[1.0, -1.75, 1.0], alvo=[0, .6, .95], lente=27, foco="LUCAS", abertura=5, giro=2), {"LUCAS": senta(0, .61, 0, "jogar", rosto=[[0, "genial"], [.6, "risada"]], vira=[[0, -4], [.5, 5], [1, -3]])}, {"CONTROLE": {"mao": ["LUCAS", "RL"], "gira": 0}}, "estava", sons=[["game", 0]])
pl("c10", AP, dict(de=[-.62, -.55, 1.18], ate=[-.42, -.35, 1.22], alvo=[0, .62, 1.26], lente=[44, 50], foco="LUCAS"), {"LUCAS": senta(0, .68, 0, "largado", rosto=[[0, "sarcasmo"], [.5, "sorriso"]], cabeca=[[0, 0], [.5, -8], [1, -5]], vira=[[0, 10], [.6, -8]])}, None, "achando", sons=[["game", 0]])
pl("c11", AP, dict(de=[-.95, -.75, 1.45], ate=[-.55, -.30, 1.38], alvo=[-.12, .55, 1.12], lente=[34, 44], foco="LUCAS"), {"LUCAS": senta(0, .61, 0, "mesa", gesto="celular", rosto=[[0, "neutro"], [.35, "desconfiado"], [.7, "surpreso"]], cabeca=[[0, -4], [.25, -10], [1, -14]])}, {"CEL": {"mao": ["LUCAS", "R"]}}, "até", sons=[["celular", 0]])
pl("c12", AP, olha((0, .68), 0, 8, 1.35, 1.30, 1.24, 46, chega=.8, foco="LUCAS"), {"LUCAS": senta(0, .61, 0, "mesa", gesto="telefone", rosto="vergonha", vira=6)}, {"CEL": {"mao": ["LUCAS", "R"]}}, "ligação")

# ---- 4. o chefe ----------------------------------------------------------------------------------------------------
povo = [(-1.0, 1.0, 20), (1.0, .4, -30), (-.3, 2.4, 0), (1.05, 3.0, 40), (-1.1, 3.6, -20), (.3, 4.4, 10), (-.6, 5.6, 0), (.9, 5.9, -30), (-4.2, -2.65, 0), (4.2, -2.65, 0), (-2.6, -1.8, 60), (2.7, -1.7, -50), (-.2, 7.2, 0), (1.0, 7.4, 20), (-1.2, 6.9, 30)]
gs = ("bolso", "cruzar", None, "celular", "bolso", "cintura", None, "cruzar", "explicar", None, "celular", "bolso", None, "cruzar", "cintura")
loja = lambda **k: {f"LOJA#{i}": A(x, y, g, rosto=("tedio", "neutro", "sarcasmo", "cansado", "desconfiado")[i % 5], **({"gesto": gs[i]} if gs[i] else {}), vira=[[0, 12 * (-1) ** i], [.5, 0], [1, -14 * (-1) ** i]], **k) for i, (x, y, g) in enumerate(povo)}
q = loja()
pl("d01", LJ, olha((0, -2.6), 0, 14, 1.35, 1.72, 1.66, 46, chega=.86, foco="CHEFE", rola=-3), {"CHEFE": A(0, -2.6, 0, gesto="telefone", rosto="indignado", vira=[[0, 0], [1, 8]], treme=1), "LOJA#0": q["LOJA#0"], "LOJA#2": q["LOJA#2"]}, {"CEL": {"mao": ["CHEFE", "R"]}},
   falas=[(C, "Lucas, por que tem dezessete funcionários iguais a você na minha loja?")], fala="CHEFE", sobra=.10)
pl("d02", LJ, dict(de=[.15, -4.2, 1.9], ate=[.25, -5.75, 2.75], alvo=[0, -1.5, 1.45], alvo2=[0, 1.6, 1.0], lente=[30, 24], foco="CHEFE", abertura=9, ate_u=.75), {"CHEFE": A(0, -2.6, 0, gesto="telefone", rosto="bravo", vira=[[0, 0], [.4, 40], [.8, -40]]), **loja()}, {"CEL": {"mao": ["CHEFE", "R"]}}, "dezessete", fala="CHEFE", sons=[["impacto_leve", .1]])
pl("d03", LJ, dict(de=[-1.5, -4.1, 1.75], ate=[-1.2, -3.95, 1.75], alvo=[.15, -2.3, 1.60], lente=34, foco="CHEFE", abertura=4, giro=3), {"CHEFE": A(0, -2.6, -20, gesto="telefone", rosto="indignado", vira=[[0, -10], [.5, 25], [1, 0]], treme=1.5), "LOJA#1": A(.95, -1.9, -25, gesto="mao", g0=.35, rosto="sorriso"), "LOJA#0": A(-.75, -1.3, 0, gesto="cruzar", rosto="tedio"), "LOJA#2": q["LOJA#2"], "LOJA#5": q["LOJA#5"], "LOJA#3": q["LOJA#3"]},
   {"CEL": {"mao": ["CHEFE", "R"]}}, "iguais", fala="CHEFE")
pl("d04", AP, olha((0, .68), 0, 6, 1.25, 1.28, 1.25, [44, 62], chega=.86, foco="LUCAS", ate_u=.3), {"LUCAS": senta(0, .61, 0, "mesa", gesto="telefone", rosto=[[0, "surpreso"], [.2, "chocado"]], boca=.3, vidrado=1)}, {"CEL": {"mao": ["LUCAS", "R"]}}, minimo=1.2, sons=[["risca", 0]])

# ---- 5. a cidade tomada ---------------------------------------------------------------------------------------------
pl("e01", AP, dict(de=[.2, -.1, 1.6], ate=[.35, .2, 1.6], alvo=[2.25, 3.2, 1.6], lente=26, foco="LUCAS", abertura=6), {"LUCAS": A(1.35, 1.35, 192, "andar", vel=.040, rosto="surpreso")}, None,
   falas=[(N, "Ele abriu a janela e percebeu que a situação era muito pior. Tinha um Lucas entregando pizza, outro andando de moto, três jogando futebol e dois discutindo sobre quem tinha que pagar a conta do restaurante. Um deles tinha até aberto uma empresa e, aparentemente, já estava ganhando mais dinheiro que o original. Lucas tentou reunir todos os clones numa quadra.")], sons=[["janela", .25]])
F = ["LOJA", "MOLETOM", "SOCIAL", "PIZZA", "SOCIAL2", "MOLETOM2", "OBRA", "EMPRESA", "DJ", "CHEF"]
rua = {}
for i in range(36):
    lin, col = divmod(i, 5)
    n = F[(i * 3) % 10] + f"#{i}"
    vai = (i * 7) % 3
    rua[n] = A(round(-4.1 + 2.05 * col + .5 * math.sin(i * 2.1), 2), round(-13 + 3.0 * lin + .7 * math.cos(i * 1.7), 2), (0, 180, 90 * (-1) ** i)[vai], "andar", vel=.032 + .004 * (i % 3), rosto=("neutro", "tedio", "sorriso", "sarcasmo")[i % 4])
pl("e02", AV, dict(de=[1.8, -21, 7.6], ate=[-.6, -19.5, 10.8], alvo=[.2, -9, .6], alvo2=[.2, -3, .4], lente=[20, 17], foco=[0, -8, 1], abertura=11, giro=-4), rua, None, "percebeu", sons=[["cidade", 0], ["buzina", .7], ["susto_leve", .1]])
pl("e03", AV, dict(de=[7.2, -6.6, 1.5], ate=[7.4, -6.3, 1.5], alvo=[7.57, -3.6, 1.38], lente=20, foco="PIZZA", abertura=5), {"PIZZA": A(7.05, -3.6, 90, gesto="caixa", rosto="sorriso", **Z), "MOLETOM": A(8.1, -3.6, -90, gesto="explicar", rosto=[[0, "neutro"], [.45, "desconfiado"]], cabeca=[[0, 0], [.4, 14], [.7, 0]], **Z)}, {"PIZZA": {"mao": ["PIZZA", "RL"], "gira": 0}, "MOTO.1": dict(em=[6.1, -1.2, .15], rot=[0, 0, 12])}, "Tinha", sons=[["cidade", 0], ["campainha", .1]])
pl("e04", AV, dict(de=[.55, -3.9, .55], ate=[.75, -3.6, .75], alvo=[1.6, 0, 1.1], lente=24, foco="MOTO", abertura=5, segue="MOTO", giro=-7), {"MOTO": senta(1.6, -11.78, 0, "moto", rumo=[0, 11, 0], **{"z": .33})}, {"MOTO.0": dict(em=[1.6, -12, 0], rumo=[0, 11, 0]), "CARRO.6": dict(em=[-1.6, 20, 0], rumo=[0, -7, 0])}, "outro", sons=[["moto", 0]])
P[-1]["atores"]["MOTO"].update(giro=180, em=[1.6, -12.22])
P[-1]["objetos"]["MOTO.0"]["rot"] = [0, 0, 180]
P[-1]["cam"].update(de=[2.75, -8.0, .75], ate=[2.55, -8.4, .95], alvo=[1.6, -12.0, 1.05])
pl("e05", QD, dict(de=[2.3, 1.2, .38], ate=[1.6, 1.8, .5], alvo=[-.3, 6, 1.1], lente=24, foco="FUT", abertura=6, giro=-5), {"FUT": A(.9, 6.4, 0, "correr", rosto="bravo"), "FUT2": A(-1.1, 7.2, 10, "correr", rosto="genial"), "FUT2#2": A(-2.6, 3.2, 110, gesto="abertos", rosto="indignado", boca=.6)}, {"BOLA": dict(em=[[[0, .8], [1, .55]], [[0, 5.3], [1, 2.2]], [[0, .13], [.25, .42], [.5, .13], [.75, .34], [1, .13]]], rot=[[[0, 0], [1, 900]], 0, 0])}, "três", sons=[["chute", .12], ["apito", .5]])
briga = lambda a, b: {"SOCIAL": senta(-.95, 0, 90, **a), "SOCIAL2": senta(.95, 0, -90, **b)}
pl("e06", RE, dict(de=[.35, -2.75, 1.75], ate=[.05, -2.25, 1.6], alvo=[0, 0, 1.2], lente=[18, 18.5], foco="SOCIAL", abertura=6), briga(dict(gesto="apontar", rosto="indignado", boca=[[0, .2], [.2, .9], [.4, .2], [.6, 1], [.8, .3]], inclina=6), dict(gesto="ombros", rosto="vergonha")), {"CONTA": dict(em=[0, -.05, 1.03])}, "e", sons=[["murmurio", 0], ["talher", .2]])
pl("e07", RE, dict(de=[-1.15, -.95, 1.45], ate=[-1.0, -.8, 1.42], alvo=[.8, .05, 1.22], lente=40, foco="SOCIAL2"), briga(dict(gesto="segurar", rosto="bravo"), dict(gesto="empurrar", rosto=[[0, "desconfiado"], [.5, "indignado"]], boca=[[0, 0], [.5, .1], [.6, .9], [.8, .3], [1, .9]], inclina=[[0, 0], [1, -6]])), {"CONTA": dict(em=[[[0, 0], [.35, .28], [.6, -.05], [1, .25]], 0, 1.05])}, "que", sons=[["murmurio", 0]])
pl("e08", ES, dict(de=[-2.0, -1.9, 1.15], ate=[-2.55, -.8, 1.2], alvo=[-3.2, 2.6, 1.35], lente=26, foco="EMPRESA", abertura=6, giro=2), {"EMPRESA": senta(-3.2, 2.98, 0, "largado", gesto="telefone", rosto="falando", boca=[[0, .1], [.2, .8], [.4, .2], [.6, .7], [.8, .1]]), "SOCIAL#2": A(-4.75, 1.5, 60, gesto="celular", rosto="neutro")}, {"CEL": {"mao": ["EMPRESA", "R"]}, "CEL.2": {"mao": ["SOCIAL#2", "R"]}, "DINHEIRO": dict(em=[-3.75, 2.2, .76]), "DINHEIRO.2": dict(em=[-3.5, 2.25, .76], rot=[0, 0, 20])}, "Um", sons=[["escritorio", 0]])
pl("e09", ES, dict(de=[-2.55, 1.15, 1.30], ate=[-2.75, 1.45, 1.25], alvo=[-3.25, 2.9, 1.18], lente=[36, 42], foco="EMPRESA"), {"EMPRESA": senta(-3.2, 2.98, 0, "mesa", gesto="segurar", rosto=[[0, "sarcasmo"], [.5, "sorriso"]], cabeca=[[0, 14], [.5, 8], [.8, 0]])}, {"DINHEIRO": {"mao": ["EMPRESA", "RL"], "gira": 0}, "DINHEIRO.2": dict(em=[-3.55, 2.15, .76], rot=[0, 0, 20]), "DINHEIRO.3": dict(em=[-2.95, 2.1, .76], rot=[0, 0, -12]), "DINHEIRO.4": dict(em=[-3.55, 2.15, .89], rot=[0, 0, 5])}, "aparentemente", sons=[["caixa_reg", .2]])
pl("e10", AV, dict(de=[6.7, -4.2, 1.5], ate=[6.9, -3.9, 1.6], alvo=[7.3, -1.0, 1.35], lente=22, foco="LUCAS", abertura=5, segue="LUCAS", giro=4), {"LUCAS": A(7.3, -1.0, 0, "correr", rosto="chocado", boca=.5, **Z), "MOLETOM": A(8.45, .8, 0, "andar", vel=.045, rosto="neutro", **Z), "SOCIAL2": A(6.0, .6, 0, "andar", vel=.045, rosto="tedio", **Z)}, transito(), "Lucas", sons=[["cidade", 0]])
CL = ["MOLETOM", "PIZZA", "SOCIAL2", "LOJA", "OBRA", "FUT", "DJ", "SOCIAL", "CHEF", "EMPRESA", "MOLETOM2", "FUT2", "MEDICO", "MOTO"]


def turma(n=34, **k):
    """Clones reunidos na quadra, de frente para os caixotes em y = 10.2."""
    r, i = {}, 0
    for lin, y in enumerate((7.6, 6.5, 5.4, 4.3, 3.2)):
        m = (6, 7, 7, 7, 7)[lin]
        for c in range(m):
            if i >= n:
                break
            x = (c - (m - 1) / 2) * 1.02 + .18 * math.sin(i * 2.7)
            nm = CL[(i * 5 + lin) % len(CL)]
            e = A(round(x, 2), round(y + .16 * math.sin(i * 1.9), 2), round(180 + math.degrees(math.atan2(x, 10.2 - y)) * .8), rosto=("desconfiado", "tedio", "neutro", "sarcasmo")[i % 4], vira=8 * math.sin(i))
            g = ("cruzar", "bolso", None, "cintura", "cruzar", None)[i % 6]
            if g:
                e["gesto"] = g
            e.update(k)
            r[f"{nm}#{i}"] = e
            i += 1
    return r


palco = lambda **k: {"LUCAS": A(.3, 10.2, 0, z=.5, **k)}
pl("e11", QD, dict(de=[7.5, -4.5, 7.5], ate=[3.8, -2.2, 4.2], alvo=[0, 6.5, .8], alvo2=[0, 8.0, 1.2], lente=25, foco="LUCAS", abertura=11, giro=3), {**turma(), **palco(gesto="fuga", rosto="falando", boca=.5)}, None, "reunir", sons=[["multidao", 0]])

# ---- 6. a reuniao ------------------------------------------------------------------------------------------------------
frente = lambda **k: {n: dict(e, **k) for n, e in turma(13).items()}
pl("f01", QD, dict(de=[-.75, 8.35, 1.35], ate=[-.45, 8.6, 1.45], alvo=[.3, 10.2, 1.98], lente=[30, 34], foco="LUCAS", abertura=4, giro=-4), palco(gesto="explicar", rosto="falando"), None, falas=[(L, "Seguinte, rapaziada, eu sou o original, então vocês precisam me obedecer.")], fala="LUCAS", sobra=.25, sons=[["multidao", 0]])
pl("f02", QD, dict(de=[1.35, 11.75, 2.75], ate=[1.05, 11.5, 2.65], alvo=[-.3, 6.4, 1.0], lente=27, foco=[0, 6.5, 1.4], abertura=9, giro=2), {**turma(), **palco(gesto="abertos", rosto="falando", vira=6)}, None, "então", fala="LUCAS")
q = turma(20)
alvo = next(n for n in q if n.startswith("SOCIAL2"))
ax, ay = q[alvo]["em"]
for n, e in q.items():
    if n != alvo:
        dx, dy = ax - e["em"][0], ay - e["em"][1]
        e["vira"] = [[0, 0], [.35, 0], [.7, max(-65, min(65, ((math.degrees(math.atan2(dx, -dy)) - e["giro"] + 180) % 360) - 180))]]
q[alvo].update(gesto="mao", g0=.12, rosto="desconfiado")
q = {n: e for n, e in q.items() if n == alvo or not (e["em"][1] > ay + .3 and abs(e["em"][0] - ax) < 1.0)}
pl("g01", QD, dict(de=[ax + .35, ay + 3.5, 2.25], ate=[ax + .2, ay + 3.0, 2.1], alvo=[ax, ay, 1.60], lente=[25, 27], foco=alvo, abertura=7), q, falas=[(N, "Um deles levantou a mão.")])
q = json.loads(json.dumps(q))
for e in q.values():
    e.pop("g0", None)
    e["vira"] = 0
q[alvo].update(gesto="ombros", rosto="falando", giro=180)
pl("h01", QD, olha((ax, ay), 180, 16, 1.20, 1.74, 1.70, 48, chega=.90, foco=alvo), q, None, falas=[(L, "Tá, mas como tu prova que é o original?")], fala=alvo, sobra=.10)
pl("i01", QD, olha((.3, 10.2), 0, -5, 1.15, 1.72, 1.71, [48, 60], z=.5, chega=.92, foco="LUCAS"), palco(rosto=[[0, "chocado"], [.12, "vergonha"]], olhar=[[0, 0], [.45, 0], [.5, .06], [.75, .06], [.8, -.06]], vidrado=1), None, sons=[["grilos", 0], ["risca", 0]],
   falas=[(N, "Silêncio. Todos tinham as mesmas memórias, a mesma aparência e até a mesma senha do celular. Foi quando Lucas teve uma ideia. Se todos trabalhassem e dividissem o dinheiro, poderiam ficar ricos. Durante uma semana, os clones trabalharam em praticamente todos os empregos da cidade. Lucas finalmente comprou o carro dos sonhos, mas, quando foi buscar o carro, encontrou outro Lucas dirigindo.")])
linha = lambda **k: {n + "#L": A(-2.1 + 1.05 * i, 5.0, 180, **{**dict(rosto="desconfiado"), **k}) for i, n in enumerate(("PIZZA", "MOLETOM", "OBRA", "EMPRESA", "FUT"))}
q = linha()
for i, e in enumerate(q.values()):
    e["olhar"] = [[0, .05 * (-1) ** i], [.5, .05 * (-1) ** i], [.6, -.05 * (-1) ** i]]
pl("i02", QD, dict(de=[-2.1, 6.35, 1.76], ate=[2.1, 6.35, 1.76], alvo=[-2.1, 5, 1.70], alvo2=[2.1, 5, 1.70], lente=40, foco="OBRA#L", abertura=5, curva="reta"), q, None, "Todos", sons=[["vento_curto", .1]])
q = linha(rosto="neutro", vira=[[0, -50], [.25, -50], [.45, 25]])
pl("i03", QD, dict(de=[-4.2, 7.3, 1.75], ate=[-4.0, 7.1, 1.7], alvo=[-1.0, 5, 1.3], lente=19, foco="OBRA#L", abertura=8), q, None, "aparência")
q = linha(gesto="celular", rosto="surpreso", cabeca=[[0, 16], [.55, 16], [.7, 0]], vira=[[0, 0], [.6, 0], [.75, 30]])
pl("i04", QD, dict(de=[-2.7, 6.3, 2.05], ate=[-2.4, 6.4, 1.95], alvo=[-.3, 5, 1.42], lente=24, foco="MOLETOM#L", abertura=6, giro=4), q, {f"CEL.{i}": {"mao": [n, "R"]} for i, n in enumerate(q)}, "até", sons=[["desbloqueio", .15], ["desbloqueio", .32]])
pl("i05", QD, olha((.3, 10.2), 0, 28, 1.5, 1.66, 1.68, [38, 48], z=.5, chega=.8, foco="LUCAS", ate_u=.6), palco(gesto="pensar", rosto=[[0, "desconfiado"], [.5, "genial"]], cabeca=[[0, 8], [.5, -4]]), None, "Foi", sons=[["plim", .75]])
q = {"LUCAS": A(0, 6.2, 0, gesto="explicar", rosto="falando", boca=[[0, .1], [.1, .8], [.2, .2], [.3, .9], [.45, .2], [.6, .8], [.75, .3], [.9, .8]], cabeca=8)}
for i, n in enumerate(("PIZZA", "SOCIAL2", "OBRA", "DJ", "MEDICO", "FUT2", "MOLETOM2")):
    a = math.radians(-120 + 40 * i)
    x, y = 1.25 * math.sin(a), 6.2 - 1.25 * math.cos(a)
    q[n + "#R"] = A(round(x, 2), round(y, 2), round(math.degrees(math.atan2(-x, y - 6.2))), rosto=("neutro", "genial")[i % 2], cabeca=[[0, 0], [.3 + .05 * i, 12], [.5 + .05 * i, 0], [.8, 12], [1, 2]], **({"gesto": "pensar"} if i % 3 == 0 else {}))
pl("i06", QD, dict(de=[1.9, 9.3, 3.5], ate=[-.9, 9.4, 3.1], alvo=[0, 6.1, 1.15], lente=28, foco="LUCAS", abertura=8), q, None, "Se")
pl("i07", ES, dict(de=[-.05, -1.1, 1.75], ate=[.15, -.95, 1.65], alvo=[2.45, .3, 1.0], lente=20, foco=[2, .4, .9], abertura=6), {"LUCAS": A(3.35, -1.3, -120, gesto="comemorar", rosto="risada", boca=.7), "EMPRESA": senta(3.0, .4, -90, "mesa", rosto="sorriso", gesto="explicar"), "SOCIAL2": senta(3.0, 1.4, -90, "mesa", rosto="genial"), "CHEF": senta(2.0, 2.70, 0, "mesa", rosto="sorriso"), "OBRA": senta(1.0, 1.4, 90, "mesa", rosto="sorriso")},
   {f"DINHEIRO.{i}": dict(em=[1.85 + .26 * (i % 2), -.15 + .16 * (i // 2 % 5), [[0, 2.6], [min(.95, .05 + .06 * i), 2.6], [min(1, .12 + .06 * i), .76 + .13 * (i // 10)]]], rot=[0, 0, 25 * math.sin(i)]) for i in range(16)}, "poderiam", sons=[["caixa_reg", .1], ["moedas", .3]])
P[-1]["objetos"] = {f"DINHEIRO.{i}": dict(em=[1.72 + .28 * (i % 3), -.05 + .15 * (i // 3 % 5), [[0, 2.5], [.02 + .038 * i, 2.5], [min(1, .10 + .038 * i), .76 + .13 * (i // 15)]]], rot=[0, 0, round(25 * math.sin(i))]) for i in range(22)}
pl("i08", AV, dict(de=[5.0, -3.9, 2.0], ate=[5.2, -3.6, 1.95], alvo=[7.0, -1.75, 1.35], lente=21, foco="OBRA", abertura=5, giro=6), {"OBRA": A(7.0, -1.8, -50, gesto="caixa", rosto="bravo", inclina=-4, treme=1, **Z)}, {"CAIXA": {"mao": ["OBRA", "RL"], "gira": 0}, "CARRO.7": dict(em=[1.6, -8, 0], rot=[0, 0, 180], rumo=[0, 8, 0])}, "Durante", sons=[["martelo", .1], ["cidade", 0]])
pl("i09", RE, dict(de=[-.5, 1.15, 1.45], ate=[-.3, 1.4, 1.45], alvo=[-.12, 3.6, 1.5], lente=27, foco="CHEF", abertura=5, giro=-5), {"CHEF": A(.1, 4.2, 0, gesto="bandeja", rosto="genial")}, {"BANDEJA": {"mao": ["CHEF", "R"], "gira": 0, "desvio": [0, 0, .06]}}, "os", sons=[["talher", .1]])
pl("i10", ES, dict(de=[4.1, -3.6, 1.6], ate=[3.9, -3.3, 1.6], alvo=[2.6, -1.7 - 1.2, 1.5], lente=34, foco="MEDICO", abertura=4, giro=5), {"MEDICO": A(2.6, -2.95, 45, gesto="testa", rosto="chocado", boca=.2), "FUT": A(1.75, -3.1, 70, rosto="vergonha", gesto="ombros")}, None, "trabalharam", sons=[["coracao_bip", .05]])
pl("i11", MA, dict(de=[-1.1, 6.6, 1.0], ate=[-.7, 6.8, 1.1], alvo=[0, 9.0, 1.5], lente=27, foco="DJ", abertura=6, giro=-8), {"DJ": A(0, 9.0, 0, "dancar", estilo="animado", bpm=120, rosto="sorriso"), "PRAIA": A(-1.3, 9.9, 0, "dancar", estilo="animado", bpm=120, rosto="sorriso"), "PRAIA2": A(1.4, 9.8, 0, "dancar", estilo="animado", bpm=120, rosto="sorriso")}, None, "praticamente", sons=[["scratch", .05]])
pl("i13", LJ, dict(de=[-3.35, -5.2, 1.5], ate=[-3.5, -5.0, 1.5], alvo=[-4.3, -2.6, 1.35], lente=30, foco="LOJA", abertura=5, giro=-5), {"LOJA": A(-4.3, -2.65, 0, gesto="explicar", rosto="sorriso")}, None, "todos", sons=[["caixa_reg", .05]])
CARRO = dict(em=[0, 2.2, .10], rot=[0, 0, -32])
pl("i14", CO, dict(de=[-.5, -5.2, 1.4], ate=[.1, -4.8, 1.4], alvo=[.1, -1.0, 1.12], lente=25, foco="LUCAS", abertura=7), {"LUCAS": A(-.55, -1.5, 60, gesto="dar", g0=.2, rosto=[[0, "surpreso"], [.4, "risada"]], boca=.4), "VENDEDORA": A(.75, -1.35, -70, gesto="dar", rosto="sorriso")}, {"CARRAO": CARRO, "CHAVE": {"mao": ["VENDEDORA", "R"], "desvio": [0, 0, .02]}}, "Lucas", sons=[["plim", .7]])
pl("i15", CO, dict(de=[-2.9, -.9, .50], ate=[-.2, -1.5, .60], alvo=[-.6, 1.3, .60], alvo2=[.3, 1.4, .62], lente=26, foco=[0, 1.2, .7], abertura=7, giro=-3), {}, {"CARRAO": CARRO}, "carro", sons=[["brilho", .15]])
pl("i16", CO, dict(de=[-.75, -5.7, 1.45], ate=[-.75, -5.7, 1.45], alvo=[0, -3.1, 1.40], lente=32, foco="LUCAS", segue="LUCAS", abertura=4), {"LUCAS": A(0, -1.15, 0, "andar", vel=.036, rosto=[[0, "genial"], [.72, "sorriso"], [.8, "desconfiado"]], vira=[[0, 0], [.72, 0], [.9, 45]])}, {"CHAVE": {"mao": ["LUCAS", "R"]}}, "mas", sons=[["passos_piso", 0]])
volante = lambda x, y, **k: senta(x + .40, y + .32, 0, "dirigir", z=.05, **k)
pl("i17", CO, dict(de=[-1.5, -6.6, 1.4], ate=[-1.2, -6.4, 1.45], alvo=[1.35, -2.2, .85], alvo2=[1.2, -3.4, .95], lente=25, foco="MOLETOM", abertura=7), {"MOLETOM": volante(1.9, -1.65, rumo=[0, -.75, 0], rosto="sarcasmo", vira=[[0, 0], [.5, -30]]), "LUCAS": A(-.2, -3.6, 105, gesto="ombros", g0=.35, rosto=[[0, "surpreso"], [.4, "chocado"]], boca=.4)}, {"CARRAO": dict(em=[1.9, -1.65, 0], rumo=[0, -.75, 0])}, "encontrou", sons=[["motor", 0]], sobra=0)
for q in P:
    if q["id"] == "i01":
        q["sobra"] = .35

# ---- 7. traicao ---------------------------------------------------------------------------------------------------------
car = {"CARRAO": dict(em=[.6, -2.6, 0])}
disc = lambda a, b: {"MOLETOM": volante(.6, -2.6, **b), "LUCAS": A(-.95, -2.55, 90, **a)}
pl("j01", CO, dict(de=[.35, -3.45, 1.72], ate=[.12, -3.25, 1.70], alvo=[-.95, -2.55, 1.62], lente=[40, 46], foco="LUCAS"), disc(dict(gesto="apontar", rosto="indignado", inclina=6), dict(rosto="tedio", vira=-60)), car, falas=[(L, "Sai daí, mano! Esse carro é meu!")], fala="LUCAS", sobra=.12)
pl("j02", CO, dict(de=[-1.5, -5.6, 1.6], ate=[-1.2, -5.2, 1.55], alvo=[-.15, -2.5, 1.05], lente=20, foco="LUCAS", abertura=6), disc(dict(gesto="abertos", rosto="indignado", inclina=8), dict(rosto=[[0, "tedio"], [.6, "sarcasmo"]], vira=[[0, 0], [.4, -62]])), car, "Esse", fala="LUCAS")
pl("k01", CO, dict(de=[-.25, -3.35, 1.42], ate=[-.10, -3.2, 1.40], alvo=[1.0, -2.36, 1.26], lente=[42, 50], foco="MOLETOM"), disc(dict(rosto="bravo"), dict(rosto="sarcasmo", vira=-55, cabeca=[[0, 0], [.5, 0], [.7, -5]])), car, falas=[(L, "Nosso, né?")], fala="MOLETOM", sobra=.50, sons=[["risca", 0]])
pl("k02", CO, olha((-.95, -2.55), 90, -18, 1.15, foco="LUCAS", chega=.86, lente=50), disc(dict(rosto=[[0, "chocado"], [.45, "tedio"]], boca=0, olhar=[[0, 0], [.6, 0], [.7, .05]]), dict(rosto="sarcasmo")), car, minimo=1.2)

# ---- 8. reuniao secreta ----------------------------------------------------------------------------------------------------
mesa = [("EMPRESA", 2.0, 2.70, 0), ("SOCIAL2", 1.0, 1.4, 90), ("OBRA", 1.0, .4, 90), ("PIZZA", 1.0, -.6, 90), ("CHEF", 3.0, 1.4, -90), ("MEDICO", 3.0, .4, -90), ("MOLETOM", 3.0, -.6, -90)]
reu = lambda f: {n: senta(x, y, g, "mesa", **f(i, n)) for i, (n, x, y, g) in enumerate(mesa)}
pl("l01", EN, dict(de=[.3, -4.2, 2.55], ate=[1.2, -3.4, 2.1], alvo=[2.0, .8, .95], lente=26, foco="EMPRESA", abertura=9, giro=-3), reu(lambda i, n: dict(rosto=("falando", "desconfiado", "neutro")[min(i, 1 + i % 2)], vira=[0, 40, 40, 40, -40, -40, -40][i], **({"gesto": "explicar", "boca": [[0, .1], [.2, .8], [.4, .2], [.6, .9], [.8, .2]]} if i == 0 else {}))), None,
   falas=[(N, "Naquela noite, os clones fizeram uma reunião sem convidá-lo. Decidiram que não precisavam mais sustentar alguém que passava o dia inteiro jogando videogame e colocaram o Lucas original para trabalhar. Agora, enquanto todos os clones descansavam na piscina da mansão, Lucas trabalhava doze horas por dia. Até que teve outra ideia genial, criar um clone escondido.")])
pl("l02", EN, dict(de=[1.35, 1.25, 1.18], ate=[1.5, 1.45, 1.20], alvo=[2.0, 2.65, 1.20], lente=[36, 42], foco="EMPRESA", giro=-4), reu(lambda i, n: dict(rosto="sarcasmo" if i == 0 else "neutro", **({"gesto": "pensar", "vira": [[0, -25], [.6, 20]]} if i == 0 else {}))), None, "reunião")
pl("l03", APN, dict(de=[1.75, -1.9, 1.0], ate=[1.45, -1.7, 1.0], alvo=[.1, .6, .92], lente=27, foco="LUCAS", abertura=5), {"LUCAS": senta(0, .61, 0, "jogar", rosto="risada", boca=[[0, .2], [.4, .8], [.7, .3]])}, {"CONTROLE": {"mao": ["LUCAS", "RL"], "gira": 0}}, "sem", sons=[["game", 0]])
pl("l04", EN, dict(de=[2.78, 2.35, 1.75], ate=[2.66, 2.15, 1.72], alvo=[1.0, .3, 1.24], lente=14, foco="OBRA", abertura=7, giro=4), reu(lambda i, n: dict(rosto=("bravo", "desconfiado", "tedio")[i % 3], gesto="cruzar" if n in ("OBRA", "MEDICO") else "mao", g0=.10 + .07 * i)), None, "Decidiram", sons=[["martelo", .85]])
pl("l05", EN, dict(de=[1.9, -.05, 1.35], ate=[2.05, .05, 1.33], alvo=[3.0, .4, 1.24], lente=36, foco="MEDICO"), reu(lambda i, n: dict(rosto="indignado" if n == "MEDICO" else "tedio", gesto="testa" if n == "MEDICO" else "cruzar", vira=[0, 0, 0, 0, 0, [[0, 0], [.5, -14], [.7, 12], [.9, -10]], 0][i])), None, "alguém")
pl("l06", APN, dict(de=[-.5, -.62, 1.12], ate=[-.38, -.40, 1.16], alvo=[0, .62, 1.24], lente=[42, 48], foco="LUCAS"), {"LUCAS": senta(0, .61, 0, "jogar", rosto=[[0, "genial"], [.45, "neutro"], [.55, "desconfiado"]], vira=[[0, 0], [.45, 0], [.65, 13]])}, {"CONTROLE": {"mao": ["LUCAS", "RL"], "gira": 0}}, "jogando", sons=[["game", 0], ["porta", .35]])
pl("l07", LJ, dict(de=[-.7, -5.2, 1.6], ate=[-.45, -4.7, 1.55], alvo=[0, -2.6, 1.30], lente=20, foco="LOJA", abertura=6), {"LOJA": A(0, -2.7, 0, rosto=[[0, "chocado"], [.45, "cansado"]], gesto="caixa", g0=.35, vira=[[0, -30], [.4, 25], [.7, 0]]), "EMPRESA": A(-.95, -2.35, 25, gesto="apontar", rosto="sarcasmo"), "MOLETOM": A(.95, -2.3, -25, gesto="cruzar", rosto="sorriso"), "OBRA": A(.15, -1.55, 0, gesto="cintura", rosto="tedio")}, {"CAIXA": dict(em=[0, -3.05, [[0, 3.6], [.38, 3.6], [.5, 1.02]]], some=.52), "CAIXA.2": {"mao": ["LOJA", "RL"], "gira": 0}}, "colocaram", sons=[["impacto_leve", .9]])
P[-1]["objetos"] = {"CAIXA": {"mao": ["LOJA", "RL"], "gira": 0}}
P[-1]["atores"]["LOJA"].pop("g0")
sol = [("PRAIA", -4.2), ("PRAIA2", -2.0), ("PRAIA#3", 0), ("PRAIA2#4", 2.2), ("PRAIA#5", 4.2)]
deck = lambda: {n: senta(x, -.98, 0, "sol", rosto="sorriso") for n, x in sol}
pl("l08", MA, dict(de=[-9.5, -9.5, 7.5], ate=[-6.8, -7.8, 5.4], alvo=[.5, 3, .4], alvo2=[0, 2, .6], lente=25, foco=[0, 0, 1], abertura=11, giro=-3), {**deck(), "PRAIA2#6": A(-7.6, 3, 80, gesto="cintura", rosto="sorriso"), "DJ": A(0, 8.6, 0, "dancar", estilo="animado", bpm=120, rosto="sorriso"), "PRAIA#7": A(3.4, 8.4, 0, gesto="comemorar", rosto="risada", boca=.5)}, None, "Agora", sons=[["piscina", 0]])
pl("l09", MA, dict(de=[-3.4, -3.75, 1.35], ate=[2.0, -3.75, 1.35], alvo=[-2.6, -.9, .78], alvo2=[2.4, -.9, .78], lente=28, foco="PRAIA2", abertura=9, curva="reta"), deck(), None, "descansavam", sons=[["piscina", 0]])
pl("l10", LJ, dict(de=[-1.05, -1.9, 1.35], ate=[-1.05, -1.9, 1.35], alvo=[0, .9, 1.30], lente=28, foco="LOJA", segue="LOJA", abertura=5, giro=3), {"LOJA": A(0, 2.4, 0, "andar", vel=.026, gesto="caixa", rosto="cansado", cabeca=10, inclina=10)}, {"CAIXA": {"mao": ["LOJA", "RL"], "gira": 0}, "CAIXA.2": {"mao": ["LOJA", "RL"], "gira": 0, "desvio": [.03, 0, .345]}}, "Lucas", sons=[["suspiro", .5]])
P[-1]["objetos"].pop("CAIXA.2")
pl("l11", MA, dict(de=[1.55, -3.6, 1.55], ate=[1.35, -3.3, 1.5], alvo=[-1.15, -1.6, 1.15], lente=21, foco="LOJA", abertura=6, giro=-3), {**{k: v for k, v in deck().items()}, "LOJA": A(-1.0, -2.05, 70, gesto="bandeja", rosto=[[0, "cansado"], [.6, "bravo"]], cabeca=[[0, 8], [.6, 4]])}, {"BANDEJA": {"mao": ["LOJA", "R"], "gira": 0, "desvio": [0, 0, .06]}}, "doze", sons=[["piscina", 0]])
pl("l12", LJ, olha((-.5, 5.2), 0, 22, 1.7, 1.62, 1.62, [36, 46], chega=.74, foco="LOJA", ate_u=.7), {"LOJA": A(-.5, 5.2, 0, gesto="pensar", rosto=[[0, "cansado"], [.45, "desconfiado"], [.62, "genial"]], cabeca=[[0, 14], [.45, 8], [.62, -4]], vira=[[0, 0], [.75, 0], [.85, 30], [1, -30]])}, None, "Até", sons=[["plim", 1.35]])
at = {"LOJA": A(-.45, 7.3, 0, gesto="tocar", rosto=[[0, "genial"], [.7, "sarcasmo"]], vira=[[0, 40], [.12, -30], [.25, 0]])}
o = divide(at, "LOJA", -.45, 7.3, 0, .92, .32, .48, rosto=[[0, "neutro"], [.75, "sarcasmo"]], vira=[[0, 0], [.6, 0], [.8, -30]])
pl("l13", LJ, dict(de=[.55, 4.7, .95], ate=[.35, 5.0, 1.05], alvo=[0, 7.3, 1.25], lente=[20, 22], foco="LOJA", abertura=6, giro=3), at, {"CEL": {"mao": ["LOJA", "R"]}, "ONDA": o}, "criar", sons=[["clonar", .55]], funde=[["LOJA", "LOJA#D"]])

# ---- 9. virada -----------------------------------------------------------------------------------------------------------
pl("m01", LJ, dict(de=[.05, 5.75, 1.72], ate=[.05, 5.30, 1.74], alvo=[.02, 7.3, 1.52], lente=[21, 21.5], foco="LOJA", abertura=5), {"LOJA": A(-.45, 7.3, 25, gesto="psiu", rosto=[[0, "sarcasmo"], [.7, "desconfiado"]], vira=[[0, 20], [.6, 10], [.8, -30]]), "LOJA#D": A(.47, 7.3, -25, gesto="psiu", rosto=[[0, "sarcasmo"], [.7, "desconfiado"]], vira=[[0, -20], [.6, -10], [.8, 30]])}, None,
   falas=[(N, "O problema é que, dessa vez, todos os outros tiveram exatamente a mesma ideia.")], sobra=.05)


def multiplica(lista, lado=.62, u0=.12, u1=.35, passo=.045, **k):
    at, ob, fu = {}, {}, []
    for i, (n, x, y, g) in enumerate(lista):
        at[n] = A(x, y, g, gesto="tocar" if i % 2 else "celular", rosto=("genial", "sarcasmo")[i % 2], **k)
        d = n + ("D" if "#" in n else "#D")
        s = lado if i % 2 else -lado
        ob[f"ONDA.{i}"] = divide(at, n, x, y, g, s, u0 + passo * i, u1 + passo * i, d, rosto=("neutro", "surpreso", "sorriso")[i % 3], **k)
        fu.append([n, d])
    return at, ob, fu


at, ob, fu = multiplica([("PRAIA", -1.6, -3.3, 10), ("PRAIA2", .3, -3.9, -5), ("DJ", 3.5, -3.4, -15), ("PRAIA#5", -.9, -2.7, 0), ("PRAIA2#6", 2.1, -2.7, 0)], .72)
pl("m02", MA, dict(de=[-.6, -7.6, 1.7], ate=[-.2, -7.0, 1.7], alvo=[.35, -2.7, 1.1], lente=18, foco="PRAIA2", abertura=8, giro=-2), at, ob, "todos", sons=[["clonar", .1], ["clonar", .3], ["clonar", .5], ["piscina", 0]], funde=fu)
at, ob, fu = multiplica([("EMPRESA", 1.0, -2.7, -80), ("OBRA", 2.1, -3.7, -95), ("CHEF", 3.4, -2.9, -90)], .66, .10, .32, .08)
pl("m03", ES, dict(de=[-2.6, -3.7, 1.8], ate=[-2.1, -3.65, 1.75], alvo=[2, -3.4, 1.12], lente=[20, 21], foco="OBRA", abertura=8, giro=4), at, ob, "exatamente", sons=[["clonar", .1], ["clonar", .3]], funde=fu)
lst, i = [], 0
for y in range(7):
    for x in range(4):
        lst.append((CL[(i * 5) % 14] + f"#{i}", -4.2 + 2.75 * x + .5 * math.sin(i * 2.3), -7.0 + 2.5 * y + .5 * math.cos(i * 1.7), round(25 * math.sin(i * 1.3))))
        i += 1
at, ob, fu = multiplica(lst, .85, .06, .16, .020)
ob = {k: v for i, (k, v) in enumerate(ob.items()) if i % 2 == 0}
at["LUCAS"] = A(0, -10.2, 0, gesto="cabeca", rosto=[[0, "surpreso"], [.25, "chocado"]], boca=.6)
pl("m04", AV, dict(de=[.2, -13.2, 1.55], ate=[-1.2, -21, 9.5], alvo=[0, -10, 1.5], alvo2=[0, 2, .5], lente=[27, 24], foco="LUCAS", abertura=11, giro=-2, de_u=.12, ate_u=1), at, ob, minimo=3.4, sons=[["clonar", .3], ["clonar", .6], ["clonar", .9], ["clonar", 1.2], ["clonar", 1.6], ["multidao", 0]], funde=fu)

rot = dict(titulo="O problema dos clones", perfil="tiktok_facebook", fps=30, fim_preto=0, legenda="adulto",
           vozes={"narrador": {"mistura": {"pm_alex": 1.0}, "tom": 0}, "lucas": {"mistura": {"pm_alex": 1.0}, "tom": 0}, "chefe": {"mistura": {"pm_alex": 1.0}, "tom": 0, "efeito": "ligacao"}},
           musica=[["a01", "malandro", .50], ["d01", "tensao_comica", .46], ["d04", None, 0], ["e01", "corre", .50], ["g01", None, 0], ["i02", "tensao_comica", .42], ["i05", "corre", .46], ["i08", "festa", .54], ["i17", None, 0], ["l01", "tensao_comica", .48], ["l08", "malandro", .50], ["l12", None, 0], ["l13", "tensao_comica", .46], ["m02", "festa", .58]], planos=P)


def limpo(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {k: limpo(v) for k, v in x.items()}
    return [limpo(v) for v in x] if isinstance(x, (list, tuple)) else x


json.dump(limpo(rot), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "roteiro.json"), "w"), ensure_ascii=False, indent=None, separators=(",", ":"))
print(len(P), "planos")
