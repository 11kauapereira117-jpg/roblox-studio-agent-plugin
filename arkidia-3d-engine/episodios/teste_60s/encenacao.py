import json,os
import os.path as _p; S=_p.dirname(_p.abspath(__file__))
F=dict(json.load(open(S+'/falas.json')));F['o']="Mas ele estica o braço... e devolve o cachorro!";F['p']="Você fica tão feliz que abraça o homem."
P=[]
def c(v):return [[0,v]]
def pl(id,cena,cam,atores,sobra=.15,sons=(),**k):
    P.append(dict(id=id,cena=cena,falas=[dict(quem="narrador",texto=F[id])],sobra=sobra,dir=dict(cena=cena,camera=cam,atores=atores,**k),sons=[list(s)+[None]*(4-len(s)) for s in sons]))
def z(a,b,t,x=.5,y=.5):return [[0,[a,x,y]],[t,[b,x,y],"reto"]]
sof=[.2,0,.5];dsof=[-.42,.45,.5]
cao0=dict(q="cao",pos=c(dsof),pos_=0)
def cao(pos,**k):
    k.setdefault('vira',c(.3));return dict(q="cao",pos=pos,**k)
MAO=[46,16,44]
pl("a","sala",[[.1,1.06,3.1],[-.1,.90,0],38.5],[cao(c(dsof),palp=c(.35),lingua=c(0),cab=[[0,[0,0,.05]],[1.5,[0,3,.12]],[3.2,[0,0,.05]]],chao=.434),
  dict(q="ele",pos=c(sof),acoes=[["sentado",-1],["relaxado",-1]],cab=[[0,[0,0,-.04]],[1.6,[-2,4,-.10]],[3.2,[0,0,-.03]]],ang=c(-12))],sobra=.25,zoom=z(1,1.06,4),sons=[["passaros",0,.5]])
pl("b","sala",[[-.55,1.05,2.3],[-.12,1.02,.5],36],[cao(c(dsof),palp=[[0,.35],[.45,.35],[.55,1]],orelha=[[0,0],[.45,0],[.6,-.35],[.9,-.2]],vira=[[0,.3],[.5,.3],[.7,-.9]],olhar=[[0,[0,0]],[.5,[0,0]],[.7,[-1,-.2]]],cab=[[0,[0,3,.06]],[.45,[0,3,.06]],[.62,[-3,-8,-.10]]],chao=.434),
  dict(q="ele",pos=c(sof),acoes=[["sentado",-1],["relaxado",-1],["surpresa",.45],["irritado",1.25]],hip=c(102),ang=[[0,-12],[.5,-12],[.75,-42]])],sobra=.3,sons=[["campainha",.12,1.0],["rosnadinho",1.1,.5]],zoom=z(1,1.05,2))
pl("c","sala",[[.35,1.02,4.1],[.05,.92,0],35],[cao(c(dsof),vira=[[0,-.6],[.4,.8]],olhar=[[0,[0,0]],[.4,[.9,-.5]]],chao=.434),
  dict(q="ele",pos=[[0,sof],[.35,sof],[1.05,[.2,0,.78]]],acoes=[["sentado",-1],["irritado",-1],["levantar_do_sofa",.05,1.15]],passo=c("nao"),ang=[[0,-10],[.9,-10],[1.3,-50]])],sobra=.42,sons=[["pano",.15,.8],["mola",.5,.0]])
pl("d","sala",[[-1.0,1.15,4.7],[-1.0,.98,0],31,1.5],[cao(c(dsof),vira=[[0,.8],[1.6,-1]],olhar=[[0,[.8,-.4]],[1.6,[-1,-.3]]],chao=.434),
  dict(q="ele",pos=[[0,[.25,0,.85]],[3.4,[-2.30,0,.30],"reto"]],acoes=[["irritado",-1]],ang=c(-78),incl=c(.10),cab=c([0,4,.06]))],pan=[[0,.55],[3.3,-1.05]],sobra=.1)
H=[-3.24,1.0,-1.44]
import math
def ma(t):return [H[0]+.81*math.cos(t),1.0,H[2]+.81*math.sin(t)+.06]
AB="@abre"
porta=[[0,0],["@porta-0.1",0],["@porta+0.45",1.32]]
mk=[[0,ma(0)],["@porta-0.1",ma(0)]]+[[f"@porta+{-.1+.55*i/5:.2f}",ma(1.32*(lambda u:u*u*(3-2*u))(i/5))] for i in range(1,6)]
pl("e","sala",[[-.95,1.30,2.5],[-2.35,1.02,-.95],41],[dict(q="ele",pos=[[0,[-1.85,0,-.85]],["@porta",[-1.85,0,-.85]],["@porta+0.45",[-1.72,0,-.80]]],passo=c("nao"),acoes=[["irritado",-1],["surpresa","@porta+0.5"],["dar_de_ombros","@ninguem+0.05"]],
  ang=[[0,-80],["@porta+0.5",-80],["@ninguem-0.3",-88],["@ninguem",-88],["@ninguem+0.3",-30]],alvo_e=mk,pega=[[0,.0],[.3,1],["@porta+0.5",1],["@porta+0.8",0]],am=c(0),td=c("solta"),te=[[0,"punho"],["@porta+0.55","solta"],["@ninguem","aberta"]])],porta=porta,zoom=z(1,1.07,3.2,.4,.5),sobra=.45,sons=[["porta",.3,.5],["porta_abre","@porta-0.1",.9],["suspiro","@ninguem-0.2",.5]])
RUN=c("corre")
pl("f","sala",[[-.75,.78,1.75],[-2.35,.72,-1.2],45],[dict(q="ele",pos=c([-1.72,0,-.95]),passo=c("nao"),acoes=[["susto","@coisa"]],ang=[[0,-35],["@liberdade",-35],["@liberdade+0.4",-85]],am=c(0),palp=c(1)),
  dict(q="cao",modo=c("corre"),esp=c(-1),chinelo=c("boca"),pos=[[0,[.6,0,.35]],["@coisa-0.15",[-1.55,0,.10],"reto"],["@coisa+0.35",[-2.3,0,-.35]],["@liberdade-0.25",[-2.3,0,-.35]],["@liberdade+0.02",[-2.45,0,-.45]],["@liberdade+0.55",[-2.85,0,-2.0],"reto"],["@liberdade+0.95",[-3.6,0,-3.6],"reto"]],
  vira=[[0,0],["@coisa",0],["@coisa+0.35",1.2],["@liberdade-0.2",1.2],["@liberdade",0]],abana=c(1),sob=c(.6),alto=[[0,0],["@liberdade",0],["@liberdade+0.18",26],["@liberdade+0.4",0]],atras=[[0,0],["@liberdade+0.38",1,"seco"]])],porta=c(1.32),sobra=.3,sons=[["passos_piso",.05,.8],["latido","@coisa+0.4",.9],["vento_curto","@liberdade",.9]],treme=[["@liberdade",.3,.5]])
LAT=[[6,.95,7.4],[6,.72,0],17.5,3.4]
pl("g","rua",LAT,[dict(q="cao",modo=c("corre"),esp=c(1),chinelo=c("boca"),pos=[[0,[.6,0,.1]],[2.9,[11.3,0,.1],"reto"]],orelha=c(.5),olhar=c([.4,-.2]))],pan=[[0,-4.75],[2.9,4.6,"reto"]],sobra=.05,sons=[["vento_curto",.0,.6],["latido","@chinelo",.7]])
pl("h","rua",[[5.6,1.2,6.2],[5.6,1.05,0],27,2.8],[dict(q="ele",passo=RUN,ang=c(80),pos=[[0,[1.2,0,.1]],[2.6,[10.6,0,.1],"reto"]],boca=c("grito"),abre=c(.5),palp=c(1),sob=c([-26,.3,-26,.3]),suor=c(.8),poeira=c(.0),incl=c(.2))],pan=[[0,-3.6],[2.5,4.6,"reto"]],sobra=.12)
pl("i","rua",[[14.6,.85,.55],[6,1.18,-.10],30],[dict(q="ele",passo=RUN,ang=[[0,8],[3,-6]],pos=[[0,[5.6,0,-.05]],[3.1,[11.9,0,.15],"reto"]],boca=c("grito"),abre=[[0,.4],["@gritando",1],["@nome",.5],["@dele",1],["@pra",.4],["@vizinhanca",1],["@inteira",.6]],palp=c(1),sob=c([-28,.1,-28,.1]),suor=c(1),incl=c(.25))],sobra=0,sons=[["latido","@inteira",.5]],treme=[])
J=[[12.4,1.0,5.6],[12.4,.86,0],29,1.7]
T0="@caminho-0.02"
pl("j","rua",J,[dict(q="ele",passo=None,ang=c(82),pos=[[0,[4.6,0,.12]],[T0,[11.72,0,.12],"reto"],["@caminho+0.45",[13.0,0,.12],"reto"],["@caminho+0.9",[13.45,0,.12]]],acoes=[["corre_",-1],["tropecar",T0]],chao=0)],pan=[[0,-.7],["@caminho+0.1",-.3],["@caminho+0.7",.75]],sobra=.75,sons=[["chute",T0,.8],["queda_apito",T0,.5],["pancada","@caminho+0.45",1.0],["pedras_rolam","@caminho+0.5",.5]],treme=[["@caminho+0.45",.45,1.6]])
pl("k","rua",[[14.7,1.22,4.0],[13.35,.80,0],33],[dict(q="ele",pos=[[0,[13.45,0,.12]],["@nada+0.3",[13.45,0,.12]]],acoes=[["tropecar",-3],["levantar_do_chao",.05,1.15],["bater_poeira",1.05,1.15],["disfarcar","@nada-0.15"]],passo=c("nao"),ang=[[0,82],[.6,75],[1.1,20],["@nada",0],["@aconteceu+0.3",0],["@aconteceu+0.55",-28],["@aconteceu+0.95",-28],["@aconteceu+1.2",24]])],sobra=.55,sons=[["pano",.2,.7],["pano",1.15,.8],["pano",1.4,.7],["assobio","@nada",.8]])
VX=.95
PC=dict(chinelo=c("boca"))
viz=dict(q="viz")
pl("l","praca",[[.35,1.32,5.7],[.35,1.16,-.1],33,2.0],[cao(c([2.0,.044,.05]),vira=c(-.7),abana=c(1),**PC),dict(viz,pos=c([VX,0,0]),ang=c(-38),cab=[[0,[0,0,0]],["@trezentos",[0,0,0]],["@trezentos+0.5",[-6,8,.10]]],acoes=[["mao_na_cintura",-1],["bravo",-1]]),
  dict(q="ele",passo=RUN,ang=c(82),pos=[[0,[-4.4,0,.1]],["@cara-0.1",[-.55,0,.1],"reto"],["@trezentos",[-.55,0,.1]],["@trezentos+0.4",[-.82,0,.1]]],acoes=[["surpresa","@cara"],["medo","@trezentos+0.1"]],boca=[[0,"grito"],["@cara","o"],["@trezentos+0.1","dentes"]],palp=c(1),abre=c(.5),suor=c(.6),cab=[[0,[0,0,0]],["@cara",[0,0,0]],["@cara+0.5",[0,0,-.22]]])],pan=[[0,-2.2],["@cara-0.1",-.5],["@cara+0.5",.1]],zoom=[[0,[1,.5,.5]],["@cara",[1,.5,.5]],["@dois+0.6",[1.1,.5,.45]]],sobra=.3,sons=[["risca","@cara-0.15",.6],["impacto_leve","@cara+0.1",.8]],treme=[["@cara+0.1",.35,.8]])
pl("m","praca",[[.75,.42,2.75],[VX,1.36,0],46],[dict(viz,pos=c([VX,0,0]),ang=c(0),acoes=[["mao_na_cintura",-1],["bravo",-1]],cab=[[0,[0,0,0]],["@altura",[0,0,0]],["@zero",[0,8,.0]],["@paciencia+0.2",[0,10,.09]]])],zoom=z(1,1.1,3.4,.5,.35),sobra=.3,sons=[["impacto_leve",.1,.6],["impacto_leve","@zero",.8]])
pl("n","praca",[[-.85,1.28,2.5],[-.55,1.12,0],33],[dict(q="ele",pos=c([-.55,0,.1]),ang=c(18),acoes=[["medo",-1]],cab=c([0,3,-.08]))],zoom=z(1,1.1,2.4),sobra=.3,sons=[["coracao_bip",0,.9]])
DE=[.38,.80,.18];DA=[-.22,.82,.18]
dk=[[0,DE],["@braco",DE],["@devolve+0.35",DA]]
def off(k,dx,dy,dz=0):return [[t,[v[0]+dx,v[1]+dy,v[2]+dz]] for t,v in k]
pl("o","praca",[[.15,1.24,4.9],[.18,1.10,0],33],[dict(viz,pos=c([1.05,0,0]),ang=c(-84),passo=c("nao"),acoes=[["bravo",-1]],sob=[[0,[-14,-.42,-14,-.42]],["@devolve",[-14,-.42,-14,-.42]],["@devolve+0.3",[-22,.1,-22,.1]]],boca=[[0,"brava"],["@devolve+0.1","sorriso"]],alvo_e=off(dk,.16,.36),alvo_d=off(dk,.17,.30),te=c("punho"),td=c("punho"),am=c(0)),
  cao(off(dk,0,0),abana=c(1),vira=[[0,0],["@devolve",-.8]],sob=c(.6),sem_passo=True,chao=0,patas=c([-8,-8]),chinelo=c("boca")),
  dict(q="ele",pos=c([-.85,0,.1]),ang=c(82),passo=c("nao"),acoes=[["medo",-1],["surpresa","@devolve"],["feliz","@cachorro"]],treme=[[0,1],["@devolve",0]],suor=[[0,1],["@devolve",.3]],olhos=[[0,"medo"],["@devolve","normal"],["@cachorro","feliz"]],mao_e=[[0,[36,72,15]],["@devolve",[36,72,15]],["@cachorro",[92,60,10]]],mao_d=[[0,[36,66,13]],["@devolve",[36,66,13]],["@cachorro",[92,66,10]]],te=[[0,"punho"],["@devolve","aberta"]],td=[[0,"punho"],["@devolve","aberta"]],am=c(0))],sobra=.35,sons=[["ar_medio","@braco",.6],["latido","@cachorro+0.2",.8],["plim","@cachorro",.8]])
pl("p","praca",[[.1,1.22,4.2],[.22,1.10,0],34],[cao(c([-1.15,.044,.25]),vira=c(.8),abana=c(1),olhar=c([.9,-.5]),sob=c(.6),**PC),dict(viz,pos=c([.92,0,0]),ang=c(-80),passo=c("nao"),acoes=[["surpresa","@abraca+0.1"]],mao_d=c([8,-32,45]),alvo_d=c([.27,.98,.1]),pega=[[0,0],["@homem",0],["@homem+0.35",1]],cab=[[0,[0,0,0]],["@abraca",[0,0,0]],["@abraca+0.2",[8,-6,-.10]]],por_cima=c(1),td=c("aberta"),am=c(0),palp=[[0,.6],["@abraca",1]],boca=[[0,"reta"],["@abraca","o"],["@homem","sorriso"]]),
  dict(q="ele",pos=[[0,[-.65,0,.1]],["@tao",[-.65,0,.1]],["@abraca+0.1",[.20,0,.1]]],ang=c(82),acoes=[["feliz",-1],["comemorar",.15,1.1],["abracar","@abraca-0.25"]])],sobra=.4,sons=[["mola",.35,.7],["pano","@abraca",.9],["passaros",0,.6]])
pl("q","praca",[[1.25,.40,2.1],[1.05,.17,0],27],[dict(viz,acoes=[["mao_na_cintura",-1]],pos=c([1.05,0,0]),ang=c(0),passo=c("nao"),pe_d=[[0,[0,0,24,0]],[1.0,[0,0,24,0]],[1.15,[0,9,24,-.2]],[1.3,[0,0,24,0]],[1.45,[0,9,24,-.2]],[1.6,[0,0,24,0]]],pe_e=c([0,0,24,0]))],zoom=[[0,[1,.6,.6]],["@chao",[1.06,.6,.6],"reto"],["@chao+0.25",[1.24,.62,.62],"mola"],["@chao+1.6",[1.34,.63,.62],"reto"]],sobra=.45,sons=[["susto_leve",.1,.7],["plop","@chao+0.05",.7]])
pl("r","praca",[[-.7,1.12,3.1],[-.62,.98,0],33],[dict(viz,pos=c([.05,0,-.75]),ang=c(-20),passo=c("nao"),acoes=[["mao_na_cintura",-1],["bravo",-1]]),cao(c([-1.32,.044,.2]),vira=c(0),abana=c(1),lingua=c(0),sob=c(.5),**PC),
  dict(q="ele",pos=c([-.62,0,.2]),passo=c("nao"),ang=[[0,-50],["@era",-50],["@dele",0]],acoes=[["surpresa",-1],["medo","@dele+0.1"]],treme=[[0,0],["@dele+0.3",.6]],cab=[[0,[0,7,.10]],["@era",[0,7,.10]],["@dele",[0,0,0]]])],zoom=z(1,1.08,2),sobra=.55,sons=[["trombone","@dele+0.1",.7]])
pl("s","praca",[[-2.2,1.30,6.6],[-2.2,1.05,0],33,1.8],[dict(viz,pos=[[0,[1.6,0,-.25]],[3.4,[-9.6,0,-.25],"reto"]],passo=RUN,ang=c(-82),acoes=[["bravo",-1]],boca=c("grito"),abre=c(.9),te=c("punho"),td=c("punho")),
  dict(q="ele",pos=[[0,[-.2,0,.1]],[3.4,[-13.8,0,.1],"reto"]],passo=RUN,ang=c(-82),acoes=[["susto",-2]],am=c(1),pe_e=c([0,0,21,0]),pe_d=c([0,0,21,0]),incl=c(.2),suor=c(1)),
  dict(q="cao",modo=c("corre"),esp=c(-1),chinelo=c("boca"),pos=[[0,[-1.5,0,.3]],[3.4,[-15.6,0,.3],"reto"]],orelha=c(.5))],pan=[[0,.9],[2.9,-2.4,"reto"]],sobra=1.25,sons=[["corre_desenho",0,.8],["latido",.5,.8],["rugido",.35,.5]])
EX=dict(b=.4,c=.5,d=.8,f=.4,h=.9,i=.3,j=.5,k=.45,l=.4,n=.5,o=.7,p=.9,q=.4,r=.4,s=.35)
for p in P:
    p['sobra']=round(p['sobra']+EX.get(p['id'],0),2)
    for a in p['dir']['atores']:
        a.pop('pos_',0)
        if a.get('passo',1) is None:a.pop('passo')
        if 'acoes' in a and any(x[0]=='corre_' for x in a['acoes']):
            a['acoes']=[x for x in a['acoes'] if x[0]!='corre_'];a['passo']=[[0,"corre"],[T0,"nao"]]
            a['palp']=[[0,1]];a['sob']=[[0,[-28,.2,-28,.2]]];a['abre']=[[0,.6],[T0,1]];a['suor']=[[0,.8]];a['boca']=[[0,"grito"],["@caminho+0.5","tensa"]]
MUS=[["a","calmo",.7],["c","comico",.8],["g","aventura",.9],["k","comico",.7],["l","tensao",.9],["o","fofo",.9],["q","misterio",.8],["s","circo",1.0]]
json.dump(dict(titulo="E se a campainha tocasse no seu domingo? (teste)",perfil="ARKIDIA_YOUTUBE_LONG",idioma="pt",fps=24,fim_preto=0,legenda="adulto",variacao=0,visual="2d",palco="historia",teste=True,vozes=dict(narrador=dict(mistura=dict(pm_alex=1),tom=0)),
 musica=MUS if 'MUS' in globals() else [["a","comico",.8]],planos=P),open(S+'/roteiro.json','w'),ensure_ascii=False,separators=(',',':'))
