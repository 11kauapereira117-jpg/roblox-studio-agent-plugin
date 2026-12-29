import sys,glob,os; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from PIL import Image,ImageDraw; import numpy as np, cor2
P,S,c=sys.argv[1],sys.argv[2],int(sys.argv[3]); F=[f"{P}/{int(x):05d}.png" for x in sys.argv[4:]] or sorted(glob.glob(P+'/*.png')); w,h=172,306
I=Image.new('RGB',(w*c,h*(-(-len(F)//c))))
for i,f in enumerate(F):
    a=np.asarray(Image.open(f).convert('RGB').resize((w,h),1)).astype(np.float32)/255; j=Image.fromarray((np.clip(cor2.fecha(a),0,1)*255).astype('uint8')); ImageDraw.Draw(j).text((3,2),os.path.basename(f)[1:5],fill='red'); I.paste(j,(w*(i%c),h*(i//c)))
I.save(S,quality=88)
