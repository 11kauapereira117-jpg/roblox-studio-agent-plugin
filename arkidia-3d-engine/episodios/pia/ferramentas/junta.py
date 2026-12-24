import cv2,glob,sys,re,numpy as np
O=sys.argv[1]; G=sys.argv[3:]; C=int(sys.argv[2]); I=[]
for i,g in enumerate(G):
    for k,q in enumerate(g.split(',')):
        if k<2: continue
        m=cv2.imread(f'{O}/w{i+1}/f{k+2:08d}.png')
        if m is None: m=np.zeros_like(I[-1]) if I else np.zeros((480,270,3),np.uint8)
        m=m.copy(); cv2.putText(m,f'{int(q)/30:.1f}',(4,20),0,.6,(0,0,0),4); cv2.putText(m,f'{int(q)/30:.1f}',(4,20),0,.6,(255,255,255),1); I.append(m)
while len(I)%C: I.append(np.zeros_like(I[0]))
L=[np.hstack(I[i:i+C]) for i in range(0,len(I),C)]; P=int(np.ceil(len(L)/2))
for j in range(P): cv2.imwrite(f'{O}/folha{j}.jpg',np.vstack(L[j*2:j*2+2]))
print(P,len(I))
