"""Todo mundo tem um monstro de estimacao: episodio completo, hibrido (humanos 2D originais, criaturas e cenarios 3D), nos tempos da narracao."""
TITULO, FPS = "Todo mundo tem um monstro de estimação", 30
DIA, NOITE, RUA, PRACA = "quarto18_atual", "quarto18_noite", "avenida_dia", "praca_noite"
TOM = {DIA: [1, .97, .92], NOITE: [.50, .56, .80], RUA: [1, .98, .93], PRACA: [.46, .54, .82]}      # a cor da luz de cada cenario tambem banha o desenho
LUZ2D = {DIA: .16, NOITE: .30, RUA: .12, PRACA: .30}
PLANOS = []


def C(x, y, z, alt, lente=26, lado=0, sobe=0, zoom=1.0, mov=(0, 0), **k):
    """Camera de frente para (x, y, z) mostrando `alt` metros de altura; zoom < 1 aproxima ate o fim; mov = quanto o alvo anda."""
    d = alt * lente / 24
    return dict(dict(de=[x + lado, y - d, z + sobe], ate=[x + lado + mov[0], y - d * zoom, z + sobe * zoom + mov[1]], alvo=[x, y, z], alvo2=[x + mov[0], y, z + mov[1]], lente=lente, abertura=3.2, foco=[x, y, z], ilumina=[x, y, min(z, 1.6)], tremor=.004, curva="reto"), **k)


def p(i, ini, fim, cena, cam, gente=(), monstros=None, base=(0, 0, 0), **k):
    if cena == NOITE:
        k["luz"] = dict(dict(chave=2.2, contra=4.0), **k.get("luz", {}))
    PLANOS.append(dict(id=i, ini=ini, fim=fim, cena=cena, cam=cam, gente=list(gente), monstros=monstros or {}, base=base, **k))


def H(ficha, x, y, *acoes, id=None, esq=False, humor="neutral", vista="q50", **k):
    """Humano 2D: x, profundidade e acoes. esq = olhando para a esquerda."""
    a = [dict(at=0, action="pose", control="view", value=vista, duration=0), dict(at=0, action="pose", control="emotion", value=humor, duration=0)]
    return dict(id=id or ficha.split("_")[0].upper(), ficha=ficha, x=x, prof=y, flip=esq, acoes=a + [dict(at=t, **q) for t, q in acoes], **k)


humor = lambda t, v, d=.12: (t, dict(action="pose", control="emotion", value=v, duration=d))
faz = lambda t, c, **k: (t, dict(action="play", clip=c, **k))
anda = lambda t, x, v, clip="walk": (t, dict(action="walkTo", x=x, speed=v, clip=clip))
mao = lambda t, x, z, lado="F", d=.2: (t, dict(action="reach", chain="hand" + lado, metros=[x, z], duration=d))
solta = lambda t, lado="F", d=.25: (t, dict(action="reach", chain="hand" + lado, target=None, duration=d))
estica = lambda t, q, d=.35: (t, dict(action="stretch", amount=q, duration=d))
fala = lambda t, texto, d: (t, dict(action="say", text=texto, duration=d))
cai = lambda t, **k: (t, dict(action="fall", **k))


def SO(x, y, giro, hum="feroz", **k):
    return {"SOMBRA": dict(dict(em=[x, y], giro=giro, acao="cena", humor=hum, ritmo=6, tique=.3, garra=.2), **k)}


PASSADA = {"L": [[0, [.24, .62, 0, 0]]], "R": [[0, [-.20, -.42, 0, -24]]]}
CURVA = dict(quadril=[0, .10, -.62], tronco=[34, 0, 0], cabeca=[-26, 0, 0])          # abaixado, do tamanho de uma crianca

# ---------------------------------------------------------------- 1. o ataque
p("a1", 0, 1.62, DIA, C(-.27, -.7, 1.28, 3.6, 20, lado=-.1, sobe=-.45, zoom=.90, tremor=.006),
  [H("pai", -.72, -.80, faz(0, "carry", loop=True, layer=8, fadeIn=0, duration=.3), humor(.24, "gape", .05), estica(.24, .16, .25), faz(.26, "jump"), anda(.30, -.94, 1.3, "run"), faz(.72, "teeter", loop=True), humor="happy"),
   H("lucas18", .48, -1.10, humor(.12, "gape", .06), anda(0, .36, .8, "run"), mao(.26, -.04, 1.02, "F", .1), mao(.28, .0, .86, "B", .1), estica(.62, -.12, .3), estica(1.05, .12, .3), esq=True, humor="surprised")],
  SO(.62, -.45, -82, ritmo=9, vidrado=1, pes=PASSADA,
     quadril=[[0, [0, -.45, -.50]], [.34, [0, .62, .02], "seco"], [.80, [0, .34, -.24]], [1.12, [0, .66, -.16], "seco"], [1.7, [0, .62, -.18]]],
     tronco=[[0, [44, 0, 0]], [.34, [22, -4, -6], "seco"], [.80, [16, 4, 4]], [1.12, [38, -4, -4], "seco"], [1.7, [36, 0, 0]]],
     cabeca=[[0, [-34, 0, 10]], [.34, [-14, 0, 22], "seco"], [.80, [-10, 10, 26]], [1.12, [-26, -6, 22], "seco"]],
     mao={"L": dict(em=[[0, [.75, -.85, 1.0]], [.34, [-.52, -.66, 2.05], "seco"], [.80, [-.10, -.70, 2.35]], [1.12, [-.74, -.66, 1.50], "seco"], [1.62, [-.70, -.66, 1.42]]], gira=70, dobra=24, polo=[.5, .2, 1]),
          "R": dict(em=[[0, [.55, .15, 1.0]], [.40, [-.50, -.10, 2.25], "seco"], [1.12, [-.62, -.12, 1.95]], [1.62, [-.58, -.12, 1.9]]], gira=70, dobra=28, polo=[-.8, .1, .3])}),
  objetos={"BOLO": dict(em=[[[0, -.46], [.18, -.46], [.42, -.95], [1, -1.0]], [[0, -.98], [1, -1.35]], [[0, .98], [.18, .98], [.27, 1.55], [.52, .10], [1, .10]]], rot=[[[0, 0], [.18, 0], [.52, 172], [1, 178]], [[0, 0], [.52, 24], [1, 20]], 0])}, baques=[[.34, 2.8], [.84, .8]], reage=[[.34, .8, 9]])
p("a2", 1.62, 2.76, DIA, C(-.10, -.62, 1.72, 1.6, 30, lado=-.12, zoom=.86, tremor=.008), [],
  SO(.10, -.40, -22, [[0, "atento"], [.25, "feroz"]], ritmo=7, tique=1, vidrado=1, quadril=[[0, [0, .10, -.30]], [.5, [0, .34, -.30], "seco"]], tronco=[[0, [18, 0, 0]], [.5, [36, 0, 3], "seco"]], cabeca=[[0, [-12, 12, -8]], [.35, [-32, -7, 4], "seco"], [.9, [-30, 8, -4]]],
     mao={"R": dict(em=[[0, [-.42, -.7, 1.0]], [.5, [-.46, -1.05, 1.62], "seco"]], gira=60, dobra=30, polo=[-.6, .5, .5])}), baques=[[.42, 1.2]])
p("a3", 2.76, 3.72, DIA, C(-.62, -.8, 1.42, 1.55, 28, zoom=.84, tremor=.012),
  [H("pai", -.72, -.8, faz(0, "scared"), humor(.12, "gape", .08), estica(.14, .14, .3), humor="scared")],
  SO(.55, -.15, -80, vidrado=1, quadril=[0, .3, -.2], tronco=[30, 0, 0], pes=PASSADA, mao={"L": dict(em=[[0, [.35, -.55, 2.0]], [.16, [-.22, -.60, 1.52], "seco"], [1, [-.24, -.60, 1.46]]], gira=70, dobra=50, polo=[.3, .3, 1])}), baques=[[.16, 2.4]])
p("a4", 3.72, 4.62, DIA, C(.1, -.9, 1.40, 1.35, 30, lado=.2, zoom=.86, tremor=.008),
  [H("lucas18", .08, -.9, humor(.1, "gape", .08), estica(.12, .12, .3), faz(0, "scared"), esq=True, humor="scared")], SO(-.95, .45, 60, vidrado=1, tronco=[20, 0, 0], quadril=[0, 0, -.1]), baques=[[.12, .8]])

# ---------------------------------------------------------------- 2. o mundo
p("b1", 4.62, 6.34, RUA, C(.12, .7, 1.18, 3.5, 28, lado=-.2, sobe=-.25, zoom=.95),
  [H("liaKid", -.42, [[0, 1.2], [1.72, -.10]], faz(0, "walk", loop=True, fadeIn=0), vista="front", humor="happy")],
  {"MUSGO": dict(em=[.50, 1.75], giro=0, acao="andar", vel=.028, humor="sereno", garra=.3, cabeca=8, vira=-14)})
p("b2", 6.34, 8.22, RUA, C(.03, 0, .98, 2.45, 30, zoom=.88),
  [H("menino", -.36, 0, humor(.1, "excited"), mao(.42, -.30, .45, "F", .2), mao(.72, .06, .98, "F", .12), estica(.40, -.14, .3), estica(.80, .16, .35), faz(1.05, "jump"), solta(1.15), humor(1.0, "happy"), humor="happy")],
  {"BRUMA": dict(em=[.46, .05], giro=-62, acao="cena", humor=[[0, "atento"], [.8, "terno"]], quadril=[[0, [0, -.1, 0]], [.42, [0, -.05, -.26], "seco"], [.80, [0, .06, .14], "seco"], [1.1, [0, 0, -.12]], [1.4, [0, 0, .10], "seco"], [1.7, [0, 0, -.05]]], tronco=[[0, [6, 0, 0]], [.42, [26, 0, 0]], [.80, [-4, 0, 0], "seco"]], cabeca=[[0, [-10, 0, 0]], [.8, [-16, 12, 0]], [1.4, [-12, -12, 0]]],
                 mao={"L": dict(em=[[0, [.30, -.10, .45]], [.42, [.34, -.10, .40]], [.82, [.10, -.06, 1.0], "seco"], [1.05, [.12, -.06, 1.0]], [1.3, [.30, -.10, .6]]], gira=60, dobra=-30)})})
p("b3", 8.22, 10.02, RUA, C(-.38, .2, 1.30, 4.3, 24, sobe=-.6, zoom=.88, tremor=.004),
  [H("liaKid", .42, -.05, faz(.18, "scared", duration=.7), humor(1.15, "happy"), esq=True, humor="scared")],
  {"MUSGO": dict(em=[-.30, .05], giro=-84, acao="cena", humor="feroz", ritmo=8, vidrado=1, pes=PASSADA, quadril=[[0, [0, -.75, .30]], [.34, [0, .10, -.30], "seco"], [.52, [0, -.12, -.26], "seco"], [1.0, [0, -.02, -.24]]], tronco=[[0, [6, 0, 0]], [.34, [34, 0, 0], "seco"], [.52, [22, 0, 0]], [1.0, [30, 0, 0]]], cabeca=[[0, [0, 0, 0]], [.4, [-28, 0, 20], "seco"]],
                 mao={"L": dict(em=[[0, [.0, -.6, 1.6]], [.34, [-1.02, -.35, .92], "seco"], [.52, [-.92, -.35, .92], "seco"], [1.8, [-.94, -.35, .92]]], gira=80, dobra=-60), "R": dict(em=[[0, [-.1, .5, 1.6]], [.34, [-1.02, .45, .95], "seco"], [.52, [-.92, .45, .95], "seco"], [1.8, [-.94, .45, .95]]], gira=80, dobra=-60)})},
  objetos={"CARRO.2": dict(em=[[[0, -7.4], [.21, -3.12], [.29, -3.02], [1, -3.04]], .05, 0], rot=[0, 0, 90])}, baques=[[.40, 2.2]])
p("b4", 10.02, 11.18, RUA, C(.05, .3, 1.25, 3.0, 26, zoom=.92), [H("lucasKid", -.36, 0, faz(.1, "cheer", loop=True), humor="happy")],
  SO(.42, .35, -14, [[0, "sereno"], [.4, "atento"]], quadril=[0, 0, -.06], tronco=[8, 0, 0], cabeca=[[0, [-4, 0, -20]], [.34, [-8, 8, 16], "seco"]], tique=0))
p("b5", 11.18, 12.42, RUA, C(.42, .3, 2.00, 1.75, 30, lado=-.3, sobe=-.4, zoom=.74), [], SO(.42, .35, -8, [[0, "atento"], [.5, "feroz"]], quadril=[0, 0, -.02], tronco=[[0, [4, 0, 0]], [.55, [20, 0, 0], "seco"]], cabeca=[[0, [6, 0, 0]], [.55, [-18, 6, 0], "seco"]]), baques=[[.5, 1.4]])

# ---------------------------------------------------------------- 3. o sinal
p("c1", 12.42, 13.92, NOITE, C(.04, -.6, 1.05, 2.5, 28, zoom=.88), [H("lucasKid", -.40, -.65, mao(.2, .02, 1.02, "F", .3), humor(.7, "happy"), humor="happy")],
  SO(.52, -.35, -58, [[0, "atento"], [.6, "terno"]], **CURVA, tique=0, mao={"R": dict(em=[[0, [.25, -.75, .5]], [.4, [.12, -.75, .98], "seco"], [1.4, [.10, -.75, 1.0]]], gira=60, dobra=40)}), luz=dict(base=1.3))
p("c2", 13.92, 15.22, NOITE, C(-.36, -.65, 1.02, 1.0, 32, zoom=.88), [H("lucasKid", -.38, -.65, humor(.5, "happy"), mao(.05, -.12, .70, "F", .2), estica(.5, .08, .3), humor="surprised")], SO(.62, -.2, -58, "terno", **CURVA))
_T = [q for i in range(3) for q in ([.10 + .36 * i, [-.02, 1.45, 1.28]], [.18 + .36 * i, [-.02, 1.80, 1.28], "seco"])]
p("c3", 15.22, 16.74, NOITE, C(.0, 1.5, 1.30, 1.45, 28, zoom=.74, tremor=.001), [], SO(.52, 1.02, -150, "atento", quadril=[0, 0, -.30], tronco=[16, 0, 0], tique=0, mao={"L": dict(em=[[0, [-.02, 1.30, 1.28]], *[q for i in range(3) for q in ([.10 + .36 * i, [-.02, 1.28, 1.30]], [.18 + .36 * i, [-.02, 1.80, 1.28], "seco"])], [1.3, [-.02, 1.66, 1.26]]], gira=40, dobra=-10, polo=[-.5, -.4, .4])}),
  luz=dict(base=1.8), baques=[[.18, 1.0], [.54, 1.0], [.90, 1.2]], reage=[[.18, .7, 9], [.54, .7, 9], [.90, .9, 7]])
p("c4", 16.74, 18.26, NOITE, C(.05, -.6, 1.05, 2.45, 28, zoom=.90), [H("lucasKid", -.36, -.65, faz(.1, "clap", loop=True), humor(0, "happy"), humor="happy")], SO(.50, -.35, -50, "terno", **CURVA, tique=0), luz=dict(base=1.3))

# ---------------------------------------------------------------- 4. o aniversario
p("d1", 18.26, 20.0, DIA, C(.06, -.6, 1.25, 3.2, 24, zoom=.86), [H("lucas18", -.42, -.75, faz(.15, "cheer", loop=True), humor="happy")], SO(.58, -.2, -30, [[0, "sereno"], [.6, "atento"]], quadril=[0, 0, -.05], tronco=[8, 0, 0], cabeca=[[0, [-4, 0, -14]], [.9, [-4, 14, 10], "seco"]], tique=0),
  objetos={"BOLO": dict(em=[-.05, -1.45, .55], rot=[0, 0, 0])})
p("d2", 20.0, 21.38, DIA, C(.40, -.4, 1.98, 1.5, 30, lado=-.2, zoom=.70, tremor=.006), [], SO(.42, -.4, -24, [[0, "atento"], [.42, "feroz"]], ritmo=8, vidrado=1, tique=1, cabeca=[[0, [0, 0, 26]], [.36, [-10, 12, -10], "seco"], [1.3, [-14, 14, -10]]], tronco=[[0, [0, 0, 0]], [.36, [16, 0, 0], "seco"]]), baques=[[.38, 1.6]], reage=[[.38, 1.2, 7]])
p("d3", 21.38, 22.62, DIA, C(-1.05, -.6, 1.15, 2.5, 26, zoom=.90), [H("pai", -2.0, -.6, anda(0, -1.0, 1.25), faz(0, "carry", loop=True, layer=8, fadeIn=0), humor(.85, "surprised"), humor="happy")], SO(1.2, .3, -80))
p("d4", 22.62, 23.62, DIA, C(-.52, -.6, 1.20, 3.5, 22, zoom=.84, tremor=.012), [H("pai", -1.05, -.75, humor(.1, "gape", .08), faz(.1, "scared"), cai(.42, side="back", distance=60), humor="surprised")],
  SO(1.05, -.45, -90, vidrado=1, ritmo=9, pes=PASSADA, quadril=[[0, [0, -.6, -.45]], [.36, [0, .75, .0], "seco"], [1.0, [0, .85, -.25]]], tronco=[[0, [40, 0, 0]], [.36, [30, 0, 0], "seco"], [1, [40, 0, 0]]], cabeca=[-24, 0, 0],
     mao={"L": dict(em=[[0, [1.0, -.9, 1.9]], [.38, [-.75, -.70, 1.55], "seco"], [1, [-.85, -.70, 1.1]]], gira=70, dobra=30, polo=[.4, .3, 1]), "R": dict(em=[[0, [.6, -.1, 2.2]], [.40, [-.65, -.25, 1.85], "seco"], [1, [-.70, -.25, 1.4]]], gira=70, dobra=30, polo=[-.6, .3, .8])}), baques=[[.40, 2.6], [.85, 1.8]])
p("d5", 23.62, 24.9, DIA, C(.06, -.8, 1.28, 2.75, 26, zoom=.88, tremor=.008), [H("lucas18", -.35, -.95, humor(0, "gape"), mao(.0, .28, 1.05, "F", .15), mao(0, .22, .92, "B", .15), estica(.3, -.08), humor="gape")],
  SO(.72, -.45, -84, vidrado=1, ritmo=9, pes=PASSADA, quadril=[[0, [0, .34, -.1]], [.35, [0, .05, -.1], "seco"], [.8, [0, .2, -.1]], [1.1, [0, .0, -.1], "seco"]], tronco=[[0, [30, 0, 0]], [.35, [10, 6, 0], "seco"], [.8, [22, 0, 0]], [1.1, [8, -6, 0], "seco"]], cabeca=[[0, [-20, 0, 0]], [.4, [-20, 14, 0], "seco"], [1.1, [-10, -12, 10], "seco"]]), baques=[[.35, .9], [1.1, .8]])
p("d6", 24.9, 26.7, DIA, C(-.22, -.8, 1.38, 1.6, 28, zoom=.84), [H("pai", -.30, -.8, fala(.0, "monstros ficam perigosos", 1.7), faz(.1, "point", loop=True), estica(.5, .07), humor="angry")], SO(1.3, .4, -60))
p("d7", 26.7, 29.3, DIA, C(.06, -.6, 1.20, 3.0, 24, zoom=.84), [H("lucas18", -.38, -.8, humor(1.2, "sad"), humor="nervous", esq=True)],
  SO(.50, -.3, -34, [[0, "medo"], [1.0, "triste"]], quadril=[[0, [0, 0, -.05]], [.8, [0, -.06, -.50]]], tronco=[[0, [6, 0, 0]], [.8, [32, 0, 0]]], cabeca=[[0, [-8, 0, 0]], [.8, [8, 10, 0]], [2.4, [12, 14, 0]]], tique=0))
p("d8", 29.3, 30.9, DIA, C(-.25, -.8, 1.42, 1.3, 30, zoom=.80), [H("pai", -.30, -.8, fala(0, "precisamos nos livrar dele", 1.5), faz(.05, "point", loop=True, speed=1.2), humor(.6, "fuming"), humor="angry")], SO(1.3, .4, -60, "triste"))
p("d9", 30.9, 32.18, DIA, C(.10, -.6, 1.08, 2.2, 26, zoom=.86), [H("lucas18", -.22, -.85, humor(.3, "nervous"), mao(.05, .34, 1.10, "F", .2), estica(.1, .07), humor="teary")],
  SO(.48, -.4, -64, "triste", quadril=[0, 0, -.42], tronco=[26, 0, 0], cabeca=[[0, [6, 0, 0]], [.6, [-8, -10, 0]]], tique=0))

# ---------------------------------------------------------------- 5. a noite
p("e1", 32.18, 33.8, NOITE, C(-.40, -.6, 1.22, 3.3, 24, zoom=.88), [H("lucas18", .55, -.85, anda(.0, .02, 1.3), humor(.45, "surprised"), estica(.55, -.10), esq=True, humor="nervous")],
  SO(-1.15, -.45, 78, "atento", vidrado=1, pes=PASSADA, quadril=[[0, [0, -.2, 0]], [.35, [0, .05, -.18], "seco"]], tronco=[[0, [0, 0, 0]], [.35, [18, 0, 0], "seco"]], cabeca=[-16, 0, 0], mao={"L": dict(em=[[0, [-.9, -.2, 1.0]], [.35, [-.55, .35, 1.75], "seco"]], gira=40, dobra=-40, polo=[.6, .5, .4]), "R": dict(em=[[0, [-.9, -.8, 1.0]], [.35, [-.62, -1.0, 1.65], "seco"]], gira=40, dobra=-40, polo=[-.6, .5, .4])}), luz=dict(base=1.5), baques=[[.35, 1.4]])
p("e2", 33.8, 35.14, NOITE, C(-.1, -.5, 1.92, 1.5, 30, zoom=.82), [], SO(-.1, -.4, 14, "atento", vidrado=1, tronco=[14, 0, 0], cabeca=[[0, [-10, 0, 0]], [.5, [-12, 0, -52], "seco"], [1.0, [-12, 0, -52]], [1.2, [-10, 0, 0], "seco"]]), luz=dict(base=1.4))
COR = (-2.95, -.30, 90)
p("f1", 35.14, 37.7, NOITE, C(0, 0, 1.15, 2.9, 26, zoom=.72, tremor=.002), [H("pai", 0, 0, humor="neutral", vista="front", estatua=True)], SO(9, 9, 0), base=COR, luz=dict(base=.8), tom=[.30, .35, .55])
p("f2", 37.7, 40.34, NOITE, C(-.05, -.6, 1.42, 1.35, 30, zoom=.80), [H("lucas18", -.05, -.7, humor(.8, "scared"), mao(1.1, .20, .80, "F", .4), esq=True, humor="nervous")], SO(.80, .3, -20, "medo", quadril=[0, 0, -.15], tronco=[14, 0, 0]), luz=dict(base=1.3))
p("f3", 40.34, 43.3, NOITE, C(0, 0, 1.46, .85, 34, zoom=.48, tremor=.0015), [H("pai", 0, 0, humor="neutral", vista="front", estatua=True, holds=0)], SO(9, 9, 0), base=COR, luz=dict(base=.7), tom=[.40, .45, .66], pixels=3.4)
p("g1", 43.3, 44.9, NOITE, C(-.02, -.7, 1.40, 1.4, 30, zoom=.86), [H("lucas18", 0, -.7, fala(0, "pai ta tudo bem", 1.2), mao(.2, -.30, .90, "F", .3), esq=True, humor="nervous")], SO(.9, .3, -30, "medo"), luz=dict(base=1.3))
p("g2", 44.9, 47.94, NOITE, C(0, 0, 1.40, 1.05, 32, zoom=.62, tremor=.002), [H("pai", 0, 0, humor(.35, "happy", .5), fala(.5, "esta tudo bem meu filho vem aqui", 2.3), humor="neutral", vista="front", estatua=True)], SO(9, 9, 0), base=COR, luz=dict(base=.7), tom=[.42, .46, .66], pixels=3.0)
p("g3", 47.94, 50.0, NOITE, C(0, 0, .27, .74, 34, sobe=.04, zoom=.70), [H("mae", 0, -.07, humor="happy", vista="front", estatua=True, esc=.215, sobe=.075, sem_chao=True)], SO(9, 9, 0), base=(-.2, -1.35, 0), objetos={"MOLDURA": dict(em=[-.2, -1.35, 0])}, tom=[.72, .72, .86], luz=dict(base=1.6), pixels=3.4)
p("g4", 50.0, 52.34, NOITE, C(0, -.7, 1.44, 1.25, 30, zoom=.60), [H("lucas18", 0, -.7, humor(.9, "gape", .1), estica(.92, .10), faz(.95, "scared"), esq=True, humor="scared")], SO(1.2, .4, -30, "medo"), luz=dict(base=1.3), baques=[[.9, 1.0]])
_B = lambda n, a, b, *q, **k: H("pai" if not n else f"pai_braco{n}", -.42, -.75, faz(0, "flap" if n else "scared", fadeIn=0, loop=bool(n), speed=.6), *q, id=f"PAI{n}", humor="surprised" if not n else "gape", vista="q24", de=a, ate=b, **k)
p("h1", 52.34, 54.7, NOITE, C(-.12, -.7, 1.10, 2.75, 24, zoom=.84, tremor=.010), [_B(0, -1, .5), _B(1, .5, 1.0), _B(2, 1.0, 1.5), _B(3, 1.5, 9, estica(1.52, .08))], SO(1.35, .3, -80, "medo"), luz=dict(base=1.2), baques=[[1.5, 1.0]])
p("h2", 54.7, 56.74, NOITE, C(-.02, -.7, 1.44, 1.05, 30, zoom=.60, tremor=.008), [H("pai_braco3", 0, -.7, humor(.5, "gape", .1), faz(0, "scared"), id="COISA", semRosto=1.05, humor="scared", vista="front")], SO(2, .8, -80, "medo"), luz=dict(base=1.2), baques=[[1.05, 2.4]], reage=[[1.05, 1.6, 9]], pixels=3.0)
p("i1", 56.74, 58.74, NOITE, C(-.10, -.6, 1.25, 3.7, 19, zoom=.95, tremor=.010), [H("pai_braco3", -.84, -.95, faz(0, "tired", loop=True), id="COISA", semRosto=0, humor="blank", vista="q24"), H("lucas18", .64, -.45, faz(0, "scared"), humor(.5, "surprised"), esq=True, humor="gape")],
  SO(.12, -.65, -86, vidrado=1, ritmo=9, pes=PASSADA, quadril=[[0, [0, -.4, .55]], [.30, [0, .02, -.34], "seco"], [.8, [0, .10, -.18]]], tronco=[[0, [10, 0, 0]], [.30, [40, 0, 0], "seco"], [.8, [26, 0, 0]], [1.3, [34, 0, 0], "seco"]], cabeca=[[0, [-10, 0, 0]], [.8, [-22, 0, 0]], [1.3, [-34, 8, 0], "seco"]],
     mao={"L": dict(em=[[0, [.4, -1.0, 2.3]], [.32, [-.42, -1.05, 1.0], "seco"], [1.3, [-.55, -1.0, 1.5], "seco"]], gira=60, dobra=20, polo=[.4, .4, 1]), "R": dict(em=[[0, [.2, .0, 2.4]], [.32, [-.40, -.05, 1.3], "seco"], [1.3, [-.50, -.05, 1.8], "seco"]], gira=60, dobra=20, polo=[-.6, .4, .6])}), luz=dict(base=1.4), baques=[[.30, 2.6], [1.3, 1.0]])
p("i2", 58.74, 60.0, NOITE, C(0, -.7, 1.44, 1.05, 32, zoom=.66), [H("lucas18", 0, -.7, humor(.45, "gape", .1), estica(.45, .08), esq=True, humor="nervous")], SO(-.95, .4, 60), luz=dict(base=1.3))
p("i3", 60.0, 62.82, NOITE, C(.0, -.7, 1.20, 2.5, 24, sobe=-.5, zoom=.62, tremor=.008), [H("pai_braco3", 0, [[0, .5], [2.8, -.9]], faz(0, "tired", loop=True), id="COISA", semRosto=0, humor="blank", vista="front")], SO(5, 5, 0), luz=dict(base=1.0), tom=[.44, .46, .70])
p("i4", 62.82, 65.06, NOITE, C(.0, -.6, 1.30, 2.4, 26, zoom=.80), [H("lucas18", .42, -.8, humor(.8, "teary"), mao(.9, .12, 1.05, "F", .4), esq=True, humor="surprised")],
  SO(-.42, -.4, 40, [[0, "feroz"], [.7, "terno"]], quadril=[[0, [0, 0, -.1]], [.8, [0, 0, -.42]]], tronco=[[0, [14, 0, 0]], [.8, [26, 0, 0]]], cabeca=[[0, [-10, 0, -40]], [.6, [-10, 0, 14]], [1.6, [-4, 14, 14]]], tique=0), luz=dict(base=1.5))
p("i5", 65.06, 66.9, NOITE, C(.05, -.6, 1.45, 2.5, 24, sobe=-.6, zoom=.82), [H("lucas18", .46, .05, humor(.6, "angry"), humor="scared", esq=True)],
  SO(-.05, -.75, -20, [[0, "terno"], [.4, "feroz"]], vidrado=1, pes=PASSADA, tronco=[[0, [10, 0, 0]], [.45, [22, 0, 0], "seco"]], cabeca=[[0, [0, 0, 30]], [.42, [-22, 0, 0], "seco"]], quadril=[0, 0, -.14],
     mao={"L": dict(em=[[0, [.4, -.8, 1.0]], [.45, [.72, -1.05, 1.55], "seco"]], gira=60, dobra=10, polo=[1, .4, .2]), "R": dict(em=[[0, [-.5, -.9, 1.0]], [.45, [-.72, -1.1, 1.60], "seco"]], gira=60, dobra=10, polo=[-1, .4, .2])}), luz=dict(base=1.4))
p("j1", 66.9, 68.2, NOITE, C(-.22, -.7, 1.25, 3.5, 20, zoom=.80, tremor=.016), [H("pai_braco3", -1.30, -.95, anda(0, -.60, 3.0, "walk"), faz(.18, "flap", loop=True, layer=8, speed=.7), estica(.34, .12), id="COISA", semRosto=0, humor="blank", vista="q24")],
  SO(.45, -.5, -86, vidrado=1, ritmo=10, pes=PASSADA, quadril=[[0, [0, -.1, -.2]], [.34, [0, .42, -.2], "seco"], [.7, [0, .2, -.2]], [.95, [0, .5, -.2], "seco"]], tronco=[[0, [20, 0, 0]], [.34, [36, 0, 0], "seco"], [.7, [22, 6, 0]], [.95, [40, -6, 0], "seco"]], cabeca=[[0, [-20, 0, 0]], [.34, [-34, 0, 0], "seco"]],
     mao={"L": dict(em=[[0, [.4, -1.0, 2.3]], [.34, [-.42, -.98, 1.5], "seco"], [.7, [.0, -1.0, 2.2]], [.95, [-.55, -.98, 1.2], "seco"]], gira=70, dobra=24, polo=[.4, .3, 1]), "R": dict(em=[[0, [.2, .0, 2.3]], [.5, [-.45, -.2, 1.9], "seco"]], gira=70, dobra=24, polo=[-.6, .3, .7])}), luz=dict(base=1.4), baques=[[.34, 2.4]])
JAN = (1.0, -.10, -90)
p("j2", 68.2, 69.16, NOITE, C(.05, .4, 1.30, 2.5, 22, zoom=.78, tremor=.012), [H("lucas18", .20, [[0, .1], [.30, .1], [.80, 1.45, "seco"]], humor(.25, "gape", .06), faz(.28, "knocked"), estica(.28, -.18), vista="front", humor="surprised", sobe=[[0, 0], [.30, 0], [.80, .75, "seco"]], gira=[[0, 0], [.30, 0], [.9, -38]])],
  SO(-.74, -.25, 150, "medo", quadril=[[0, [0, -.1, -.1]], [.28, [0, .35, -.1], "seco"]], tronco=[[0, [4, 0, 0]], [.28, [26, 0, 0], "seco"]], mao={"R": dict(em=[[0, [-.2, -.2, 1.3]], [.28, [.06, .35, 1.06], "seco"], [.9, [.06, .8, 1.10]]], gira=40, dobra=-40), "L": dict(em=[[0, [-.6, -.2, 1.3]], [.28, [-.08, .40, .95], "seco"], [.9, [-.06, .85, 1.0]]], gira=40, dobra=-40)}), base=JAN, luz=dict(base=1.6), baques=[[.28, 2.4], [.78, 3.0]], reage=[[.78, 2.5, 8]])
p("j3", 69.16, 70.26, PRACA, C(0, 0, 7.6, 2.6, 24, lado=.2, mov=(0, -4.4), tremor=.012, curva="reto"), [H("lucas18", 0, 0, faz(0, "flap", loop=True, fadeIn=0), humor="gape", vista="front", sobe=[[0, 6.9], [1.12, 2.2]], gira=[[0, -30], [1.12, 48]], sem_chao=True)], SO(0, 40, 0))

# ---------------------------------------------------------------- 6. a coleira
p("k1", 70.26, 72.2, DIA, C(-.05, -.8, 1.10, 2.6, 24, zoom=.84), [H("lucas18", -1.05, -.75, anda(0, -.12, .95, "tired"), humor(1.15, "teary"), humor="sad")], SO(9, 9, 0), objetos={"COLEIRA": dict(em=[.32, -1.05, .0], rot=[0, 0, 20])})
p("k2", 72.2, 73.78, DIA, C(.0, 0, .10, .62, 32, sobe=.32, lado=.12, zoom=.66), [H("lucas18", -.42, .42, humor="sad")], SO(9, 9, 0), base=(-.3, -1.3, 0), objetos={"COLEIRA": dict(em=[-.3, -1.3, .0], rot=[0, 0, 20])})
p("l1", 73.78, 76.3, NOITE, C(.12, .2, 1.15, 2.4, 24, zoom=.80), [H("lucas18", .0, .25, humor(1.5, "surprised"), estica(1.5, .06), humor="sad", vista="half")], SO(9, 9, 0), base=JAN, luz=dict(base=1.6))
p("l2", 76.3, 78.18, NOITE, C(.0, 1.2, 1.58, 1.9, 28, zoom=.62, tremor=.002), [], SO(.92, 1.95, 0, "atento", vidrado=1, tique=0, quadril=[0, 0, -.2], mao={"R": dict(em=[[0, [.10, 1.50, 1.52]], *[q for i in range(3) for q in ([.22 + .36 * i, [.10, 1.50, 1.52]], [.30 + .36 * i, [.10, 1.38, 1.50], "seco"])], [1.5, [.10, 1.50, 1.52]]], gira=40, dobra=-10, polo=[.6, .4, .3])}), base=JAN, luz=dict(base=2.0), baques=[[.30, .8], [.66, .8], [1.02, 1.0]], reage=[[.30, .5, 9], [.66, .5, 9], [1.02, .7, 7]])
p("l3", 78.18, 80.1, NOITE, C(.02, -.7, 1.42, 1.3, 30, zoom=.80), [H("lucas18", 0, -.7, humor(.4, "teary"), humor(1.2, "happy", .3), mao(.4, .20, .85, "F", .4), humor="sad")], SO(9, 9, 0), luz=dict(base=1.5))

# ---------------------------------------------------------------- 7. o armario
ARM = (.2, -3.95, 180)
_P = lambda a: {"ARMARIO": dict(em=[.2, -4.22, 0], rot=[0, 0, 180]), "PORTA_ARM_E": dict(em=[.2 + .575, -3.89, 0], rot=[0, 0, a[0]]), "PORTA_ARM_D": dict(em=[.2 - .575, -3.89, 0], rot=[0, 0, a[1]])}
p("m1", 80.1, 81.82, NOITE, C(0, -.7, 1.42, 1.25, 30, zoom=.72), [H("lucas18", 0, -.7, (.62, dict(action="face", direction="left")), humor(.72, "scared", .1), estica(.72, .08), humor="happy")], SO(9, 9, 0), luz=dict(base=1.4))
_S = [[0, 180]] + [q for k in (.12, .30, .48) for q in ([k, 180], [k + .02, 183], [k + .05, 180])] + [[1, 180]]
p("m2", 81.82, 83.8, NOITE, C(0, 0, 1.15, 3.1, 24, zoom=.80, tremor=.001), [], SO(9, 9, 0), base=ARM, objetos=_P([180, 180]), luz=dict(base=2.0))
p("m3", 83.8, 85.1, NOITE, C(.55, -1.7, 1.40, 1.15, 30, zoom=.72), [H("lucas18", .55, -1.7, faz(0, "scared"), humor(.1, "gape", .1), esq=True, humor="scared")], SO(9, 9, 0), luz=dict(base=1.2))
_R = [[0, 180]] + [q for k in (.35, .71, 1.07) for q in ([(k - .02) / 2.1, 180], [k / 2.1, 184], [(k + .10) / 2.1, 180])] + [[1, 180]]
p("m4", 85.1, 87.2, NOITE, C(0, 0, 1.18, 1.75, 28, zoom=.86, tremor=0), [], SO(9, 9, 0), base=ARM, objetos=_P([_R, [[a, 360 - b] for a, b in _R]]), luz=dict(base=1.7), baques=[[.35, .9], [.71, .9], [1.07, 1.2]])
p("m5", 87.2, 89.8, NOITE, C(.02, 0, 1.55, 1.75, 28, zoom=.66, tremor=.001), [], SO(.0, .66, 0, "atento", vidrado=1, quadril=[0, 0, -.42], tronco=[18, 0, 0], cabeca=[[0, [-14, 0, 0]], [1.75, [-14, 0, 0]], [2.0, [-14, 22, 0], "seco"]], tique=0, soltoL=[10, -2, 10], soltoR=[10, -2, 10]), base=ARM,
  objetos=_P([[[0, 180], [.10, 180], [.55, 128], [1, 88]], [[0, 180], [.10, 180], [.55, 232], [1, 272]]]), luz=dict(base=1.3))
