"""O monstro dancarino: planos do episodio -> roteiro.json.  python3 episodios/monstro_dancarino/escrever.py"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = []
G = [0, 8]                                                            # onde o gigante danca
E = 12                                                                # 1,7 m x 12: vinte metros, mais alto que as casas

ELENCO = {
    "LUCAS": {"idade": "adolescente", "pele": "media", "cabelo": "espetado", "cor_cabelo": "3A2114", "cor_fio": "C8743A", "iris": "6A3E1E", "roupa": "moletom",
              "estilo": {"tipo": "moletom", "a": "E8443A", "b": "FFF1D8", "calca": "33507E", "bota": "F4F0E4", "sola": "E8443A", "emblema": "raio", "desenho": "zigue"}},
    "PREFEITO": {"pele": "clara", "cabelo": "curto", "cor_cabelo": "grisalho", "roupa": "terno", "cores": ["2E3F78", "E8B838"], "acessorios": ["bigode"], "largura": 1.12,
                 "estilo": {"tipo": "terno", "a": "2E3F78", "b": "E8B838", "c": "F5F3EE", "calca": "2E3F78", "gravata": "D2352E", "bota": "2A1E1A", "emblema": "estrela"}},
    "PROFA": {"pele": "escura", "cabelo": "coque", "cor_cabelo": "2A1C16", "iris": "5A3418", "roupa": "social", "acessorios": ["oculos"], "estilo": {"tipo": "camisa", "a": "F0B02E", "b": "7A3E8C", "calca": "4C3470", "bota": "3A2430", "emblema": ""}},
    "TREINADORA": {"pele": "morena", "cabelo": "marias", "cor_cabelo": "5A2A6A", "cor_fio": "F08AC0", "iris": "2F8A7A", "roupa": "camiseta", "estilo": {"tipo": "camiseta", "a": "26A69A", "b": "FFD23F", "calca": "E85A8A", "bota": "FFFFFF", "sola": "FFD23F", "emblema": "estrela", "curta": 1}},
    "BANHISTA": {"pele": "clara", "cabelo": "curto", "cor_cabelo": "C87A3A", "iris": "3F7FA0", "roupa": "camiseta", "acessorios": ["bigode"], "estilo": {"tipo": "camiseta", "a": "4FA8E0", "b": "FFFFFF", "calca": "4FA8E0", "bota": "F0C8A8", "desenho": "onda", "emblema": "", "curta": 1}},
    "ALUNO": {"idade": "adolescente", "pele": "clara", "cabelo": "curto", "cor_cabelo": "D8A24A", "roupa": "escolar", "cores": ["2E5FC2", "2B3550"]},
    "ALUNA": {"idade": "adolescente", "pele": "retinta", "cabelo": "marias", "cor_cabelo": "1A1311", "roupa": "escolar", "cores": ["2E5FC2", "2B3550"]},
}
GENTE = ["NINA", "CAIO", "CONFEITEIRA", "GUARDA", "PROFA", "TREINADORA", "ALUNO", "ALUNA", "PREFEITO", "BANHISTA"]


def acertar():
    """A sobra de um corte pertence a fala inteira: a voz mede tudo no plano que tem o texto."""
    pai = None
    for p in P:
        if "junto" not in p:
            pai = p
        elif "sobra" in p:
            pai["sobra"] = round(pai.get("sobra", 0) + p.pop("sobra"), 3)


def dan(x, y, giro=0, rosto="alegre", ac="coreo", **k):
    return dict(em=[x, y], giro=giro, acao=ac, rosto={"alegre": "risada"}.get(rosto, rosto), **k)


def par(x, y, giro=0, rosto="neutro", **k):
    return dict(em=[x, y], giro=giro, acao="parado", rosto=rosto, peso=1, **k)


def gig(ac="coreo", em=G, giro=0, **k):
    return dict(em=em, giro=giro, acao=ac, escala=E, **k)


def cam(de, ate, alvo, lente=26, foco=None, alvo2=None, abertura=9, **k):
    c = dict(de=de, ate=ate, alvo=alvo, lente=lente, foco=foco or alvo, abertura=abertura, **k)
    if alvo2:
        c["alvo2"] = alvo2
    return c


def pl(i, cena, atores, camera, texto=None, junto=None, **k):
    P.append(dict(id=i, cena=cena, falas=[dict(quem="narrador", texto=texto)] if texto else [], atores=atores, cam=camera, **({"junto": junto} if junto else {}), **k))


def turma(n, y0=-9, dx=2.5, ac="coreo", rosto="alegre", quem=GENTE, giro=0, meio=True, **k):
    """n pessoas em fileiras alternadas."""
    r, por = {}, 4
    for j in range(n):
        l, c = divmod(j, por)
        x = (c - (por - 1) / 2) * dx + (.6 if l % 2 else -.6)
        if not meio and abs(x) < 1.4:
            x += 2.6 if x > 0 else -2.6
        r[quem[j]] = dan(x, y0 + 2.1 * l, giro, rosto, ac, **k)
    return r


V = "vila_dia"
# ---- abertura
pl("a1", V, {"GIGA": gig(fase=8), **turma(4)}, cam([-20, -84, 44], [-9, -54, 27], [0, 8, 9], 25, alvo2=[0, 8, 10.5], curva="linear"), "Nesse mundo...", minimo=1.5)
pl("a2", V, {"GIGA": gig(passo="aponta"), **turma(4)}, cam([-8, -16.5, 7], [-1.5, -17, 4.5], [0, 8, 9.6], 19, alvo2=[0, 8, 10.2], curva="linear"), "sempre que o monstro começa a dançar,", minimo=2.5)
pl("a3", V, {"GIGA": gig(passo="joelho"), "NINA": dan(-1.5, -9.4, 0, passo="joelho"), "CAIO": dan(1.35, -9.0, 0, passo="joelho"), "CONFEITEIRA": dan(.1, -7.4, 0, passo="joelho")}, cam([-.9, -14.2, .55], [.6, -13.7, .6], [0, -6, 4.6], 17, alvo2=[0, -6, 4.9]), "todo mundo precisa dançar junto.", minimo=3.0)
pl("a4", "escola_dia", {"PROFA": dan(0, 3.0, 0, passo="lado"), "ALUNO": dan(-1.05, 2.3, 10, passo="lado"), "ALUNA": dan(1.05, 2.2, -10, passo="lado")}, cam([.9, -3.6, 1.9], [-.3, -3.0, 1.7], [0, 2.5, 1.2], 20), junto="precisa")
pl("a5", V, {"GUARDA": dan(-.7, -29.5, 12, passo="aponta"), "BANHISTA": dan(1.2, -28.4, -8, passo="aponta"), "GIGA": gig(passo="aponta")}, cam([.3, -34.4, .8], [-.2, -33.4, .9], [.1, -28, 2.3], 19), junto="junto")
# ---- cotidiano
pl("b1", "escritorio_dia", {"CAIO": dan(-1.3, -1.3, 10, "chocado", passo="joelho"), "NINA": dan(.15, -.9, -8, "surpreso", passo="joelho", fase=1), "PREFEITO": dan(-.6, .7, 0, "chocado", passo="joelho")}, cam([-1.2, -4.9, 1.0], [-.5, -4.7, 1.2], [-.6, -.6, 1.25], 18), "Não importava se você estava trabalhando, tomando banho ou até fazendo uma cirurgia.")
pl("b2", "banheiro_dia", {"BANHISTA": dan(0, .62, 0, "risada", "rebolar", z=.12)}, cam([.55, -1.95, 1.35], [.05, -1.45, 1.38], [0, .6, 1.2], 21), junto="tomando")
pl("b3", "hospital_dia", {"MEDICA": dan(-2.65, .75, 14, "chocado", passo="aponta"), "ENFERMEIRO": dan(-4.6, .9, -14, "risada", passo="aponta", fase=4), "ALUNO": dict(em=[-3.6, 1.95], giro=0, z=.24, acao="sentar", modo="sol", rosto="chocado", gesto="comemorar")}, cam([-2.8, -4.0, 2.3], [-3.7, -3.6, 2.1], [-3.6, 1.4, 1.15], 18), junto="até")
# ---- regra dos tres segundos
pl("c1", V, {"NINA": dict(em=[-1.1, -8.6], giro=-60, acao="parado", rosto="chocado", susto=.15), "GUARDA": dict(em=[1.2, -8.2], giro=40, acao="parado", rosto="chocado", susto=.3), "CONFEITEIRA": dict(em=[.1, -6.6], giro=10, acao="parado", rosto="chocado", susto=.22, gesto="cabeca")}, cam([1.6, -13.4, 1.9], [.5, -12.2, 1.6], [0, -8, 1.1], 24), "Quando a música começava, você tinha três segundos para começar a dançar.")
pl("c2", V, {"GUARDA": dict(em=[0, -9], giro=8, acao="parado", rosto="chocado", olhar=[[0, 0], [.4, .07], [.7, -.07]], treme=1.2)}, cam([.35, -11.1, 1.55], [.15, -10.35, 1.5], [0, -9, 1.42], 30, abertura=4), junto="três")
pl("c3", V, {"GIGA": gig(passo="lado"), **turma(7, y0=-9.6, passo="lado")}, cam([-5.6, -15.6, 3.2], [-3.2, -15.8, 2.3], [0, -4, 3.4], 20), junto="começar", sobra=1.9)
# ---- Lucas
pl("d1", V, {"LUCAS": dan(0, -10, 0, "genial", "dancar", estilo="mola"), "NINA": dan(-2.1, -8.8, 14, "desconfiado", passo="aponta"), "CAIO": dan(2.1, -8.8, -14, "desconfiado", passo="aponta")}, cam([2.3, -14.3, 1.0], [1.0, -13.7, 1.2], [0, -9.6, 1.0], 25), "E Lucas era simplesmente o pior dançarino da cidade.")
pl("d2", V, {"LUCAS": dan(0, -10, 0, "vergonha", "dancar", estilo="duro"), "ALUNO": par(-1.35, -9.0, 62, "risada"), "ALUNA": par(1.35, -9.1, -62, "risada", gesto="boca")}, cam([-1.0, -12.6, 1.65], [-.35, -11.9, 1.55], [0, -9.9, 1.25], 26, abertura=5), junto="pior", sobra=.35)
# ---- escola
pl("e1", "escola_dia", {"PROFA": dict(em=[1.35, 4.1], giro=-32, acao="parado", rosto="falando", gesto="explicar"), "ALUNO": dict(em=[-.9, .35], giro=180, acao="sentar", modo="mesa", rosto="tedio"), "ALUNA": dict(em=[.9, .35], giro=180, acao="sentar", modo="mesa", rosto="tedio")}, cam([-2.9, -1.2, 2.2], [-2.3, -.9, 2.0], [.5, 3.4, 1.2], 21), "Na escola, enquanto todos estudavam matemática, Lucas tinha aulas particulares de dança.")
pl("e2", "escola_dia", {"TREINADORA": dan(-.75, 3.0, 12, "risada", passo="groove"), "LUCAS": dan(.75, 2.7, -10, "cansado", "dancar", estilo="mola")}, cam([.4, -1.7, .85], [-.1, -1.5, 1.0], [0, 2.9, 1.1], 20), junto="Lucas")
pl("e3", "escola_dia", {"LUCAS": dan(.55, 2.7, -6, "chocado", "inventa", de=2.02, ate=2.42, vel=.6), "TREINADORA": par(-.75, 3.2, 30, "desconfiado", gesto="testa")}, cam([.7, -.9, 1.6], [.5, -.4, 1.5], [0, 2.8, 1.05], 21, abertura=5), junto="particulares", sobra=.2)
# ---- o monstro chega
pl("f1", V, {"GUARDA": dict(em=[-2.0, -6], giro=70, acao="andar", rosto="neutro"), "CONFEITEIRA": dict(em=[2.4, -8.6], giro=-80, acao="andar", rosto="sorriso"), "NINA": par(.2, -3.6, -20, "sorriso"), "CAIO": par(1.0, -3.7, 60, "falando", gesto="explicar")}, cam([-7.5, -15.5, 5.6], [-4.4, -14.6, 3.6], [0, -4, 1.4], 22), "Até que, numa segunda-feira, o monstro apareceu no meio da praça.")
pl("f2", V, {"GIGA": gig("andar", [0, 17], vel=.017), "NINA": dict(em=[-1.5, -3.6], giro=10, acao="correr", rosto="chocado"), "CAIO": dict(em=[1.6, -3.0], giro=-8, acao="correr", rosto="chocado", gesto="fuga")}, cam([-3.0, -9.8, .35], [-3.4, -10.2, .4], [0, 8, 4.4], 18, alvo2=[0, 8, 7.2]), junto="monstro")
pl("f3", V, {"GIGA": gig("parado", cabeca=[[0, -4], [.7, 20]], gesto="cintura", humor="feliz"), "LUCAS": par(1.0, -9.6, 168, "chocado")}, cam([2.0, -13.6, 1.9], [1.6, -13.0, 1.5], [.4, 2, 8.4], 18, alvo2=[.4, 2, 9.4]), junto="meio", sobra=.25)
# ---- todo mundo danca
pl("g1", V, {"GIGA": gig(passo="aponta", humor="feliz")}, cam([-12, -15, 10], [-5, -18, 12], [0, 8, 11.6], 23, curva="linear"), "A música começou e todo mundo saiu dançando.")
pl("g2", V, {"GIGA": gig(passo="joelho"), **turma(8, y0=-10.4, passo="joelho")}, cam([4.6, -17.2, 1.2], [1.2, -17.6, 1.6], [0, -2, 4.6], 18, curva="linear"), junto="e")
pl("g3", V, {"GIGA": gig(passo="lado"), "CONFEITEIRA": dan(-1.2, -8.8, 10, passo="lado"), "GUARDA": dan(1.2, -8.8, -10, passo="lado"), "BANHISTA": dan(0, -7, 0, passo="lado")}, cam([0, -12.8, .5], [-1.4, -12.3, .8], [0, -8, 1.6], 19), junto="dançando", sobra=2.3)
pl("h1", V, {"PREFEITO": dict(em=[-9, 5.6], giro=6, z=.9, acao="parado", rosto="falando", gesto="explicar", susto=.75)}, cam([-6.9, 1.6, 2.4], [-7.6, 2.1, 2.35], [-9, 5.6, 2.2], 26), "Até o prefeito largou o microfone e começou a rebolar.", objetos={"MIC": {"em": [-8.62, 5.0, .9]}})
pl("h2", V, {"PREFEITO": dan(-9, 5.6, 0, "risada", "rebolar", z=.9), "GIGA": gig("rebolar", [4.2, 8.5])}, cam([-11.0, 1.2, 2.0], [-11.4, .6, 1.8], [-6.6, 6, 3.9], 17, alvo2=[-6.4, 6, 4.5]), junto="começou", sobra=1.2, objetos={"MIC": {"em": [-8.1, 4.75, .93], "rot": [90, 0, 40]}})
# ---- a danca estranha
pl("i1", V, {"LUCAS": dan(0, -9.6, 0, "desconfiado", passo="groove", cabeca=-6), "NINA": dan(-2.3, -7.6, 8, passo="groove"), "GUARDA": dan(2.2, -7.4, -8, passo="groove")}, cam([1.4, -12.7, 1.5], [.55, -11.55, 1.45], [0, -9.6, 1.28], 27, abertura=4), "Mas Lucas percebeu uma coisa estranha.", sobra=.1)
pl("j1", V, {"GIGA": gig("estranha", humor="serio"), "LUCAS": par(-1.35, -11.6, 172, "desconfiado")}, cam([-2.7, -15.4, 1.5], [-2.2, -14.9, 1.4], [.3, 4, 8.8], 20), "O monstro estava fazendo uma dança que ninguém conhecia.")
pl("j2", V, {"GIGA": gig("estranha", humor="serio"), "CAIO": par(-7.0, -7.4, 200, "chocado"), "ALUNA": par(-5.6, -8.0, 190, "chocado")}, cam([-13, -15.8, 8.4], [-8.5, -17.5, 7], [0, 7, 9.8], 21, curva="linear"), junto="dança", sobra=1.0)
pl("k1", V, {**turma(7, y0=-9.8, ac="errar", rosto="chocado")}, cam([-3.4, -14.8, 2.6], [-1.4, -14.6, 1.9], [0, -8, 1.0], 21), "As pessoas começaram a errar os passos, e o monstro ficou cada vez mais irritado.")
pl("k2", V, {"PREFEITO": dan(-.5, -8.8, 40, "chocado", "errar"), "CONFEITEIRA": dan(.55, -8.6, -50, "vergonha", "errar")}, cam([.9, -12.2, .7], [.5, -11.7, .9], [0, -8.7, 1.1], 23), junto="passos")
pl("k3", V, {"GIGA": gig("parado", gesto="cintura", humor=[[0, "serio"], [.35, "bravo"]], cabeca=[[0, 0], [.6, 16]], bate_pe=1)}, cam([6.4, -13.6, 12.0], [3.6, -10.6, 13.4], [0, 8, 15.6], 25, alvo2=[0, 7.6, 16.4]), junto="monstro")
pl("k4", V, {"GIGA": gig("parado", gesto="fuga", humor="bravo", olha_z=-18, boca=1, cabeca=14, treme=1.2), "NINA": dict(em=[-1.3, -9.4], giro=180, acao="parado", rosto="chocado", gesto="cobrir"), "GUARDA": dict(em=[1.3, -9.8], giro=176, acao="parado", rosto="chocado", gesto="cobrir")}, cam([.5, -14.0, .8], [.2, -13.2, .9], [0, 3, 8.8], 18, tremor=.02), junto="mais", sobra=.55)
# ---- a danca do Lucas
pl("l1", V, {"LUCAS": dict(em=[0, -8.6], giro=4, acao="parado", rosto="chocado", gesto="cabeca", treme=1.5)}, cam([-.7, -10.6, 1.6], [-.25, -10.1, 1.5], [0, -8.6, 1.35], 28, abertura=4), "Desesperado, Lucas decidiu inventar sua própria dança.")
pl("l2", V, {"GIGA": gig("parado", humor="bravo", cabeca=22, olha_z=-20), "LUCAS": dict(em=[0, -9.6], giro=0, acao="andar", rosto=[[0, "chocado"], [.5, "genial"]])}, cam([1.9, -15.2, .5], [1.2, -14.8, .7], [0, -2, 6.0], 18), junto="decidiu")
pl("m1", V, {"LUCAS": dan(0, -10.6, 0, "genial", "inventa", de=0, vel=.9), "NINA": par(-2.8, -7.8, 20, "surpreso"), "CAIO": par(2.8, -7.6, -20, "surpreso")}, cam([-1.7, -14.6, .75], [-.6, -14.4, .95], [0, -10.4, 1.15], 24), "Ele mexeu os braços, girou, tropeçou e caiu de bunda no chão.")
pl("m2", V, {"LUCAS": dan(0, -10.6, 0, "risada", "inventa", de=1.12, ate=2.05, vel=1.25)}, cam([2.9, -13.0, 2.6], [1.4, -13.9, 2.1], [0, -10.6, 1.0], 25), junto="girou")
pl("m3", V, {"LUCAS": dan(0, -10.6, 0, "chocado", "inventa", de=2.05, ate=2.44, vel=.62), "GIGA": gig("parado", humor="serio", cabeca=24, olha_z=-22)}, cam([-3.4, -12.8, .4], [-3.2, -12.6, .5], [0, -10.2, 1.5], 20), junto="tropeçou")
pl("m4", V, {"LUCAS": dan(0, -10.6, 0, "chocado", "inventa", de=2.44, vel=1.0)}, cam([.9, -13.9, .45], [.75, -13.4, .5], [0, -10.2, .72], 25), junto="caiu", sobra=.45, baques=[[.27, 1.1]], poeira=[dict(t=.27, em=[0, -10.25, .05], esc=1.1)])
pl("n1", V, {"LUCAS": dan(0, -10.6, 0, "vergonha", "inventa", de=9), "GIGA": gig("parado", humor="serio", cabeca=24, olha_z=-22), **{q: par(x, y, g, "chocado") for q, x, y, g in (("NINA", -3.0, -8.4, 50), ("CAIO", 3.0, -8.4, -50), ("GUARDA", -3.6, -11.2, 95), ("CONFEITEIRA", 3.6, -11.2, -95), ("ALUNO", -1.5, -6.6, 15), ("ALUNA", 1.5, -6.6, -15), ("PREFEITO", 0, -5.6, 0))}}, cam([-2.5, -27, 19], [-1.6, -24.5, 16], [0, -2, 6.4], 21), "A cidade inteira ficou em silêncio.", sobra=.75)
pl("o1", V, {"GIGA": gig("parado", humor=[[0, "serio"], [.6, "curioso"]], cabeca=[[0, 6], [.45, 30]], inclina=[[0, 0], [.6, 14]], olha_z=[[0, 0], [.4, -24]]), "LUCAS": dan(0, -10.6, 0, "chocado", "inventa", de=9)}, cam([.9, -14.0, .5], [.7, -13.6, .55], [0, 0, 7.2], 17), "O monstro olhou diretamente para Lucas.")
pl("o2", V, {"LUCAS": dan(0, -10.6, 0, "vergonha", "inventa", de=9, cabeca=-14)}, cam([.4, -13.2, 1.5], [.15, -12.5, 1.25], [0, -10.4, .82], 29, abertura=4), junto="para", sobra=.45)
# ---- a imitacao
pl("p1", V, {"GIGA": gig("inventa", de=0, vel=.95, humor="feliz"), "LUCAS": par(-1.2, -11.4, 170, "surpreso")}, cam([-3.6, -17.2, 1.4], [-2.4, -17.6, 1.6], [0, 4, 8.2], 20, alvo2=[0, 4, 8.6]), "Então começou a imitar todos os seus movimentos.", sobra=.1)
pl("p2", V, {"GIGA": gig("inventa", de=.95, ate=2.1, vel=.85, humor="feliz"), "PREFEITO": par(-7.4, -6.4, 210, "surpreso"), "ALUNA": par(-6.2, -7.0, 200, "surpreso")}, cam([-13.6, -18.4, 11], [-9.5, -21, 9.6], [0, 8, 9.6], 23, curva="linear"), junto="todos", sobra=.35)
pl("q1", V, {"GIGA": gig("inventa", de=2.02, vel=.62, humor="feliz", queda=1), **{q: dict(em=[x, y], giro=180, acao="parado", rosto="chocado", susto=1.05, gesto="fuga", g0=.55) for q, x, y in (("NINA", -4.4, -10.4), ("CAIO", 4.6, -10.0), ("GUARDA", 6.2, -8.6))}}, cam([3.6, -20.4, 2.2], [3.0, -21.4, 2.6], [0, 4, 6.6], 21, alvo2=[0, 4, 4.6]), "Inclusive a queda.", minimo=2.5, baques=[[1.13, 7], [1.4, 2.4]], poeira=[dict(t=1.13, em=[x, y, .1], esc=9) for x, y in ((0, 11), (-4.5, 8), (4.5, 8))])
pl("r1", V, {"GIGA": gig("inventa", de=9, humor="feliz"), **{q: dict(em=v["em"], giro=0, acao="parado", rosto="risada", gesto="comemorar") for q, v in turma(7, y0=-10.2, meio=False).items()}, "LUCAS": dict(em=[0, -10.4], giro=0, acao="parado", rosto="surpreso")}, cam([-5.2, -16.2, 3.6], [-2.6, -16.6, 2.4], [0, -4, 3.0], 20), "Pela primeira vez em cem anos, alguém tinha conseguido ensinar uma dança ao monstro.")
pl("r2", V, {"LUCAS": dict(em=[0, -10.4], giro=0, acao="parado", rosto=[[0, "surpreso"], [.4, "risada"]], gesto="comemorar", g0=.4), "TREINADORA": dict(em=[-1.5, -9.6], giro=40, acao="parado", rosto="chocado", gesto="cabeca")}, cam([.9, -13.4, 1.3], [.4, -12.7, 1.4], [-.2, -10.3, 1.25], 27, abertura=5), junto="alguém")
pl("r3", V, {"GIGA": gig(passo="aponta", humor="feliz"), "LUCAS": dan(0, -9.0, 0, "risada", passo="aponta"), **{q: dan(x, y, 0, passo="aponta") for q, x, y in (("NINA", -2.6, -7.4), ("CAIO", 2.6, -7.4), ("PREFEITO", -4.8, -8.8), ("TREINADORA", 4.8, -8.8))}}, cam([5.6, -16.2, .8], [2.2, -17.0, 1.2], [0, -2, 5.2], 18, curva="linear"), junto="ensinar", sobra=2.6)
# ---- no dia seguinte
QX, QY, QZ = 11.0, -23.0, 6.0
pl("s1", V, {"LUCAS": dict(em=[QX - 1.0, QY - .45], giro=90, z=QZ + .1, acao="sentar", modo="mesa", rosto=[[0, "dormindo"], [.42, "surpreso"], [.7, "risada"]], gesto="abertos", g0=.45)}, cam([QX + 1.9, QY - 1.9, QZ + 1.9], [QX + 1.4, QY - 1.6, QZ + 1.7], [QX - 1.1, QY - .2, QZ + .95], 20), "No dia seguinte, Lucas acordou famoso.")
pl("s2", V, {"LUCAS": dict(em=[QX + 1.3, QY - .3], giro=-48, z=QZ, acao="parado", rosto="genial", gesto="cintura")}, cam([QX - 1.0, QY - 1.7, QZ + 1.35], [QX - .7, QY - 1.3, QZ + 1.45], [QX + 1.75, QY - .2, QZ + 1.45], 24), junto="famoso", sobra=.35)
pl("t1", V, {"LUCAS": dict(em=[QX, QY + 1.75], giro=180, z=QZ, acao="parado", rosto=[[0, "risada"], [.62, "chocado"]], gesto="abertos", g0=.12)}, cam([QX + 1.0, QY + 6.2, QZ + 2.1], [QX + .3, QY + 5.0, QZ + 1.75], [QX, QY + 1.9, QZ + 1.45], 25), "Mas quando abriu a janela, viu centenas de monstros esperando na praça.")
GS = {f"GIGA#{j + 2}": dict(em=[x, y], giro=g, acao="coreo", escala=s, passo="groove", humor="feliz", leve=1) for j, (x, y, s, g) in enumerate(((-9.5, 1, 6.2, 0), (9.8, 2, 6.8, 0), (-4.6, -5.5, 5.2, 8), (4.8, -5, 5.6, -8), (0, -11.5, 4.6, 0)))}
BA = {f"BANDO.{j}": dict(em=[0, 0, 0], danca=j) for j in range(4)}
AU = {k: v for k, v in GS.items() if k != "GIGA#6"}                     # na aula, ninguem na frente do professor
OL = {k: dict(v, acao="parado", gesto="acenar") for k, v in GS.items()}
pl("t2", V, {"GIGA": gig("parado", gesto="acenar", humor="feliz", cabeca=16), **{k: dict(v, giro=(22 if v["em"][0] < 0 else 6)) for k, v in OL.items()}, "LUCAS": dict(em=[QX, QY + 1.35], giro=180, z=QZ, acao="parado", rosto="chocado", susto=.1)}, cam([QX + .75, QY - 1.5, QZ + 1.95], [QX + .55, QY - .4, QZ + 1.9], [QX - 6, QY + 24, QZ + 2.6], 18), junto="viu", objetos=BA)
pl("t3", V, {"GIGA": gig("parado", gesto="acenar", humor="feliz"), **OL}, cam([-16, -58, 26], [-9, -72, 40], [0, 12, 6], 23, curva="linear"), junto="esperando", sobra=.5, objetos=BA)
pl("u1", V, {"GIGA": gig("inventa", de=0, volta=2.0, humor="feliz"), **GS}, cam([-1.6, -21.0, 2.4], [.9, -24.0, 4.0], [0, 2, 8.4], 20, curva="linear"), "Aparentemente, o monstro tinha compartilhado a dança com todos os seus amigos.", objetos=BA)
pl("u2", V, {"GIGA": gig("parado", humor="feliz", gesto="explicar"), **{k: dict(v, acao="inventa", de=0, volta=2.0) for k, v in AU.items()}}, cam([5.5, -20, 11], [3.0, -23.5, 9], [.5, 0, 6.6], 20), junto="compartilhado", objetos=BA)
pl("v1", V, {"LUCAS": dict(em=[0, -17.8], giro=8, acao="parado", rosto=[[0, "chocado"], [.55, "cansado"]], gesto="testa", g0=.5), "GIGA": gig(passo="lado", humor="feliz"), **AU}, cam([1.3, -21.4, 1.0], [.8, -20.9, 1.15], [0, -14, 2.9], 18), "E agora Lucas teria que dar aulas de dança para todos eles.", objetos=BA)
pl("v2", V, {"LUCAS": dan(0, -17.8, 0, "risada", passo="lado"), "GIGA": gig(passo="lado", humor="feliz"), **{k: dict(v, passo="lado") for k, v in AU.items()}}, cam([-2.6, -22.4, .8], [1.8, -25.0, 2.2], [0, -8, 4.6], 18, curva="linear"), junto="aulas", objetos=BA)
pl("v3", V, {"LUCAS": dan(0, -17.8, 0, "chocado", "inventa", de=2.3), "GIGA": gig("inventa", de=2.02, vel=1.0, humor="feliz"), **{k: dict(v, acao="inventa", de=2.02 + .03 * j, vel=1.0) for j, (k, v) in enumerate(AU.items())}}, cam([.6, -24.6, 1.5], [.4, -25.4, 1.8], [0, -8, 4.0], 18), junto="todos", sobra=2.2, baques=[[.70, 7], [.95, 3]], poeira=[dict(t=.7, em=[x, y, .1], esc=7) for x, y in ((0, 10), (-8, 2), (8, 2), (0, -9))], objetos=BA)

SONS = {"a1": [["cidade", 0], ["estrondo", .97]], "a2": [["rugido", .1]], "b2": [["amb_agua", 0], ["boing", .15]], "b3": [["monitor", 0]], "c1": [["cidade", 0], ["susto", .1]], "c2": [["sino", .05]], "c3": [["palmas", 1.6]],
        "d1": [["boing", .3], ["plop", 1.1]], "d2": [["trombone", 1.2]], "e1": [["escritorio", 0]], "e3": [["queda_apito", .1]], "f1": [["cidade", 0], ["passaros", 0], ["estrondo", 1.25]], "f2": [["multidao", .05]], "f3": [["rugido", .1]],
        "g1": [["multidao", .5]], "h1": [["murmurio", 0], ["metal", 1.95]], "h2": [["boing", .35], ["palmas", 1.4]], "i1": [["scratch", .02]], "k1": [["plop", .5]], "k2": [["boing", .3]], "k3": [["estrondo", .7]], "k4": [["rugido", .05], ["multidao", .5]],
        "l1": [["coracao", .1]], "m1": [["ar_rapido", .1]], "m2": [["ar_longo", 0]], "m3": [["queda_apito", 0]], "m4": [["scratch", .20], ["impacto_leve", .27]], "n1": [["vento_longo", 0]], "o1": [["metal", .9]], "o2": [["plop", .45]],
        "p2": [["ar_longo", .2]], "q1": [["queda_apito", .15], ["explosao", 1.13], ["estrondo", 1.4], ["vidro", 1.75]], "r1": [["palmas", .1], ["multidao", .1]], "r3": [["multidao", 1.6]], "s1": [["passaros", 0], ["sininho", .9]], "t1": [["passaros", 0]],
        "t2": [["susto", .1]], "t3": [["rugido", .1], ["multidao", .5]], "u1": [["ar_longo", .3]], "v1": [["trombone", .9]], "v3": [["explosao", .70], ["estrondo", .95], ["ba_dum_tss", 1.7]]}
for p in P:
    if p["id"] in SONS:
        p["sons"] = SONS[p["id"]]

R = dict(titulo="O monstro dançarino", perfil="curto", visual="rico", fps=24, legenda="cinema", fim_preto=0, vozes={"narrador": {"mistura": {"pm_alex": 1.0}, "tom": 0}}, personagens=ELENCO,
         musica=[["a1", "danca", .60], ["c1", None, 0], ["c3", "danca", .62], ["d1", "circo", .42], ["f1", "tensao", .42], ["g1", "danca", .62], ["i1", "investiga", .42], ["j1", "danca_torta", .46], ["k3", "medo", .42], ["l1", "tensao", .40], ["m1", "danca", .52],
                 ["m4", None, 0], ["p1", "danca", .60], ["s1", "fofo", .42], ["t2", "epico", .40], ["u1", "danca", .60]], planos=P)

if __name__ == "__main__":
    acertar()
    assert len({p["id"] for p in P}) == len(P)
    json.dump(R, open(AQUI + "/roteiro.json", "w"), ensure_ascii=False, indent=1)
    print(len(P), "planos")
