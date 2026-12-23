import json
S='/tmp/claude-0/s/796749073103/scratchpad/rot/dez/'
def A(x,y,g=0,rosto="sorriso",acao="parado",**k): return dict(em=[x,y],giro=g,rosto=rosto,acao=acao,**k)
def cam(de,ate,alvo,lente,**k): return dict(de=de,ate=ate,alvo=alvo,lente=lente,abertura=8,**k)
F="magia_noite"
fa=lambda *a:[dict(tipo="faiscas",em=[0,0,.2],area=[4,5,4.6],cores=["7AF0FF","FFC86A","C8A0FF"],n=90)]+list(a)
por=lambda **k: dict(tipo="portal",em=[.2,2.6,2.1],raio=1.7,cor="FF9A3C",**k)
pap=lambda i: dict(tipo="papeis",em=[0,1,1.0],raio=2.8,altura=4,n=44,idade=i)
N=lambda t:[dict(quem="narrador",texto=t,vel=1.12)]
P=[
 dict(id="d1",cena=F,falas=N("O mestre abriu um portal proibido dentro do castelo."),sons=[["feitico",.35],["impacto_leve",.7]],
  atores={"MESTRE":A(-.95,1.2,60,"genial",gesto="apontar",g0=.08),"LEO":A(1.1,-1.6,195,"surpreso",cabeca=-6),"NINA":A(-1.2,-1.5,165,"surpreso",cabeca=-6)},
  cam=cam([.1,-7.2,1.4],[.1,-6.4,1.4],[.1,3,2.5],[19,20]),magia=fa(por(t=.4),dict(pap(0),t=.5))),
 dict(id="d2",cena=F,falas=N("Só que alguém bem grande lá dentro acordou com muita fome!"),sons=[["impacto_leve",.2],["gemido",.6]],
  atores={"GOSMA":A(.2,1.3,-4,bicho="surge",escala=1.75),"MESTRE":A(-2.1,3.0,70,"chocado",gesto="freio")},
  cam=cam([1.1,-4.9,1.0],[.8,-4.4,1.0],[.1,1.6,1.75],21),magia=fa(por(idade=2),pap(1.5))),
 dict(id="d3",cena=F,junto="#7",falas=[],sons=[["susto_leve",0]],
  atores={"LEO":A(-.72,-1.2,42,"chocado",gesto="cabeca",treme=1),"NINA":A(.72,-1.2,-42,"chocado",gesto="medo",treme=1),"GOSMA":A(.1,2.0,0,bicho="encara",escala=1.75)},
  cam=cam([.35,-6.7,1.2],[.2,-6.2,1.25],[.0,-1.2,1.35],22),magia=fa(por(idade=3),pap(2))),
 dict(id="d4",cena=F,sobra=.21,falas=N("O Leo e a Nina correram tanto que esqueceram até o mestre!"),sons=[["vento_curto",.1],["gemido",.5]],
  atores={"LEO":A(-.65,.7,3,"chocado","correr"),"NINA":A(.6,.2,-3,"surpreso","correr"),"GOSMA":A(.1,[[0,3.0],[1,2.0]],0,bicho="ronda",escala=1.75)},
  cam=cam([-.5,-6.9,.95],[-.4,-7.1,1.1],[.05,.4,1.6],20,tremor=.006),magia=fa(por(idade=4),pap(2.5))),
 dict(id="d5",cena=F,junto="#6",falas=[],sons=[["vento_curto",0]],
  atores={"LEO":A(-.72,1.0,4,"chocado","correr",gesto="fuga"),"NINA":A(.78,.8,-4,"chocado","correr"),"GOSMA":A(.1,[[0,3.0],[1,0.2]],0,bicho="ronda",escala=1.75)},
  cam=cam([.5,-3.4,1.05],[.2,-3.2,1.15],[.0,1.0,1.35],21,segue="LEO",tremor=.008),magia=fa(por(idade=5),pap(3)))]

json.dump(dict(titulo="O portal proibido",perfil="curto",fps=24,fim_preto=0,legenda="adulto",variacao=0,visual="rico",personagens={},
 vozes={"narrador":{"mistura":{"pm_alex":1.0},"tom":0}},musica=[["d1","aventura",.5]],planos=P),open(S+'roteiro.json','w'))
