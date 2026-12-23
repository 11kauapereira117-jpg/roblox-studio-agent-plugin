"""Cuts the official mascot's head out of mascot-original.png (transparent PNG for the puppet)."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
im=Image.open('public/brand/mascot-original.png').convert('RGB').crop((200,100,1060,860))
W,H=im.size
# chin curve (bottom of the head); everything below belongs to the body/bandana
chin=[(100,612),(180,642),(250,668),(330,688),(420,699),(505,693),(580,674),(650,645),(700,622),(735,606)]
# repaint the bit of bandana that overlaps the chin with fur
a=np.array(im).astype(int)
yy,xx=np.mgrid[0:H,0:W]
cy=np.interp(xx[0],[p[0] for p in chin],[p[1] for p in chin])
r,g,b=a[...,0],a[...,1],a[...,2]
zone=(xx>495)&(xx<722)&(yy>610)&(yy<cy[None,:])
bad=zone&((r<225))
bad=np.array(Image.fromarray((bad*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)))>0
bad&=zone
src=np.roll(np.roll(a,60,axis=0),180,axis=1)
fur=a[600:640,250:330].reshape(-1,3).mean(0)
a[bad]=fur+np.random.default_rng(1).normal(0,2,(bad.sum(),1))
im=Image.fromarray(a.clip(0,255).astype('uint8'))
d=ImageDraw.Draw(im); 
big=im.resize((W*3,H*3),3); d=ImageDraw.Draw(big)
c=[p for p in chin if p[0]>=490]
xs=np.linspace(490,735,120); ys=np.interp(xs,[p[0] for p in chin],[p[1] for p in chin])
ys=np.convolve(np.pad(ys,15,'edge'),np.ones(31)/31,'valid')
for x,y in zip(xs,ys): d.ellipse([x*3-15,y*3-30,x*3+15,y*3+9],fill=(10,27,54))
im=big.resize((W,H),1)
a=np.array(im).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
# outside = mint reachable from the border
bg=(abs(r-135)<45)&(g>205)&(b>190)
m=Image.fromarray((bg*255).astype('uint8')).convert('L')
p=Image.new('L',(W+2,H+2),255); p.paste(m,(1,1)); ImageDraw.floodfill(p,(0,0),128)
out=np.array(p)[1:-1,1:-1]==128
keep=~out&(yy<cy[None,:]+4)
keep&=~(((yy>597)&(xx<82))|((yy>585)&(xx>768)))

al=Image.fromarray((keep*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
im=im.convert('RGBA'); im.putalpha(al); im.crop((0,0,860,720)).save('public/brand/fox-head.png')
