import json
w=json.load(open('palavras.json')); FIM=104.1
sub={'corria':'corri'}; T=[]
for i,(a,b) in enumerate(w):
    a=sub.get(a,a)
    if a=='geral' : a='Geraldo'
    T.append((a,b))
forte=set('gigante torneira aberta buraco prefeito ideia shopping investimento cinco metade água ricos prédios tampinhas barcos controle carro boiando descobrimos tampa borracha arrancar moradores corda puxar dois três nada forte desistiu nadando geraldo encanador 20 burros curso apontou saída emergência entupida cabelo acima ideia escova gigante ponte atravessar correnteza escorregar mão segundo pendurados alicate tudo desaparecer pressão abrir ralo salva virou demolir loja rico um,'.split())
L=[];c=[]
MIUDA=set('a o os as e de do da em um uma no na nos que por ou pra até sob é se como mas dele aquele aquela essa atrás cima nós'.split())
def fecha():
    global c
    if c: L.append(c); c=[]
for i,(a,b) in enumerate(T):
    n=sum(len(x[0]) for x in c)+len(c)+len(a)
    if c and (n>21 or len(c)>=4):
        r=[]
        while len(c)>1 and c[-1][0].lower() in MIUDA: r.insert(0,c.pop())
        fecha(); c=r
    c.append((a,b))
    if a[-1] in '.,?:!': fecha()
fecha()
# junta sobras de uma palavra curta com a vizinha
M=[]
for g in L:
    if M and len(g)==1 and len(g[0][0])<=4 and M[-1][-1][0][-1] not in '.?:,' : M[-1]+=g
    else: M.append(g)
j_=lambda g,x: [q[0].strip('.,:!?').upper() for q in g].index(x.strip('?'))
N=[]
for g in M:                                                     # um 'e' sozinho gruda na proxima
    if N and len(N[-1])==1 and len(N[-1][0][0])<=2: N[-1]=N[-1]+g
    else: N.append(g)
M=N
S_=[]
for i,g in enumerate(M):
    a=g[0][1]; b=min(M[i+1][0][1] if i+1<len(M) else FIM, g[-1][1]+1.1)
    W=[x[0].strip('.,:!').upper()+('' ) for x in g]
    if g[-1][0][-1]=='?': W[-1]=W[-1].strip('?')+'?'
    cand=[k for k,x in enumerate(W) if x.strip('?').lower() in forte or g[j_(g,x)][0].lower() in forte]; k=max(cand,key=lambda k:len(W[k])) if cand else None
    tot=len(' '.join(W)); X=[('*'+x+'*' if j==k else x) for j,x in enumerate(W)]
    if tot>14 and len(W)>1:
        q=min(range(1,len(W)),key=lambda q:abs(len(' '.join(W[:q]))-len(' '.join(W[q:])))); t=' '.join(X[:q])+'|'+' '.join(X[q:])
    else: t=' '.join(X)
    S_.append([round(max(0,a-.03),2),round(b-.03,2),t])
for x in S_:                                                      # altura propria onde o rosto ou a acao mora embaixo
    for a,b,y in ((48.7,50.2,.50),(70.2,71.4,.80),(76.2,77.3,.62)):
        if a<=x[0]<b: x.append(y)
json.dump({"legendas":S_,"altura":.735},open('leg.json','w'),ensure_ascii=False)
for x in S_: print(x[0],x[2],end=' / ')
mus=[[0,5.38,"run_amok",.17],[5.38,16.26,"scheming_weasel",.13],[16.26,24.91,"run_amok",.16,14.0],[24.91,32.03,"sneaky_snitch",.13],[32.03,39.81,"investigacao",.13],[39.81,48.8,"rei_da_montanha",.17],[48.8,59.3,"comic_plodding",.13],[59.3,70.29,"marty_tem_um_plano",.12],[70.29,75.3,"chamado_aventura",.17],[75.3,87.75,"tensao_ponta_de_pe",.17],[88.3,95.87,"vencedor",.18],[95.87,102.62,"life_of_riley",.14],[102.62,104.1,"fluffing_a_duck",.15]]
niv=[[0,1],[45.75,1],[45.9,.10],[46.7,.10],[46.9,.9],[58.75,1],[58.9,.15],[59.3,1],[82,.9],[86.6,1.25],[87.6,.5],[87.75,0],[88.28,0],[88.35,1.2],[104.1,1]]
s=[]
def p(t,n,v,l=.5,tom=None): s.append([t,n,v,l]+([tom] if tom else []))
p(0,'assobio_queda',.10);p(.30,'pesado',.42);p(.30,'plop_grave',.40);p(.36,'agua_cai',.20);p(.42,'metal',.22,.6);p(.95,'pancada',.18,.65,.8);p(1.95,'ar_medio',.14);p(2.72,'agua_cai',.26);p(3.05,'estrondo',.24);p(4.0,'ar_longo',.10)
p(5.5,'agua_cai',.10);p(7.5,'plop',.12);p(8.2,'plop_grave',.12);p(10.3,'sininho',.14);p(11.6,'assobio_queda',.12);p(12.17,'pesado',.30);p(12.2,'trombone',.10);p(13.8,'papel',.14);p(15.1,'sininho',.16)
for i in range(8): p(16.4+i*.17,'passo_molhado',.18,.3+.4*(i%2))
p(16.3,'agua_cai',.24);p(17.8,'grito' if False else 'agua_cai',.12);p(18.8,'boing',.16);p(19.3,'mola',.10);p(20.2,'metal',.08,.6,1.4);p(21.8,'plop_grave',.18)
for t in (22.1,22.9,23.7,24.4): p(t,'plop',.16,.4)
for i in range(6): p(24.95+i*.2,'passo_madeira',.20)
p(26.1,'pancada',.08);p(28.9,'plop_grave',.18,.7);p(30.4,'metal_grave',.12,.7);p(30.5,'boing',.08);p(31.55,'mola_torta',.12);p(32.05,'plop_grave',.34);p(32.1,'zumbido',.05,.5,.6);p(34.4,'estranho_grave',.12);p(35.5,'gongo',.14)
p(37.9,'plop',.18);p(38.75,'pancada',.12)
for i in range(6): p(39.95+i*.2,'passo_chao',.18,.35+.05*i)
p(41.4,'tranca',.16);p(42.0,'madeira',.16);p(42.9,'mola',.14,.5,.6)
for t in (43.5,44.1,44.95): p(t,'pancada',.22);p(t+.05,'madeira',.18,.5,.6);p(t+.1,'esforco' if False else 'metal_grave',.08)
p(45.4,'porta_abre',.14,.5,.6);p(46.2,'grilo',.10);p(47.2,'trombone',.13);p(48.9,'plop_grave',.32);p(49.0,'agua_cai',.12)
for t in (49.4,49.9): p(t,'plop',.12,.6)
p(50.4,'sininho',.16);p(51.2,'plop',.10);p(52.6,'metal',.12);p(53.9,'metal',.10,.5,1.2);p(58.95,'grilo',.16);p(59.32,'ar_rapido',.12);p(60.6,'ar_longo',.18);p(62.1,'metal_grave',.14);p(63.9,'estranho',.10);p(65.0,'mastiga',.10);p(66.4,'ar_medio',.10);p(69.15,'sininho',.22);p(69.6,'sobe',.12)
p(70.5,'madeira',.18,.5,.6);p(71.1,'porta_abre',.18,.5,.5);p(71.5,'assobio_queda',.12);p(72.17,'pesado',.34);p(72.2,'madeira',.24,.6,.6);p(72.3,'agua_cai',.20)
for i in range(5): p(73.9+i*.3,'passo_madeira',.18)
p(75.35,'agua_cai',.26);p(75.6,'estrondo',.14);p(76.3,'madeira',.24,.5,.5);p(76.6,'porta_abre',.20,.5,.4);p(77.0,'assobio_queda',.14);p(77.62,'palma',.34);p(77.64,'pancada',.26);p(79.7,'vento_longo',.08);p(80.4,'agua_cai',.12);p(82.6,'metal',.20);p(83.9,'metal',.24,.5,1.2);p(83.95,'tranca',.16)
for t in (85.1,85.9,86.7,87.2): p(t,'mola_torta',.10,.5,.7);p(t+.05,'porta_abre',.08,.5,.7)
p(88.30,'plop',.45,.5,.8);p(88.32,'estouro' if False else 'pancada',.34);p(88.36,'descarga',.30);p(88.5,'agua_cai',.28);p(90.6,'agua_cai',.12);p(91.8,'madeira',.18,.5,.6);p(92.98,'plop_grave',.45);p(92.98,'pesado',.36);p(93.1,'descarga',.32);p(94.3,'agua_cai',.20)
p(95.1,'palma',.20,.4);p(95.3,'palma',.20,.6);p(95.5,'palma',.16)
for i in range(6): p(96.2+i*.22,'palma',.12,.3+.08*i)
p(98.4,'ar_rapido',.16);p(98.78,'pesado',.36);p(98.82,'vidro_quebra',.18);p(99.4,'pedras_rolam',.14);p(100.3,'sininho',.18);p(101.6,'papel',.12)
for i in range(4): p(102.75+i*.3,'papel',.14)
p(103.4,'moeda' if False else 'sininho',.16);p(103.75,'ba_dum_tss' if False else 'plop',.10)
json.dump({"musica":mus,"nivel":niv,"ambiente":[["amb_agua",.012]],"sons":s,"passos":.12,"ritmo":1.0},open('pistas.json','w'),ensure_ascii=False); json.dump([],open('passos.json','w'))
