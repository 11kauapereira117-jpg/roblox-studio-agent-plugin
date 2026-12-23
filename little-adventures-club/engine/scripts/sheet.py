"""python3 scripts/sheet.py out.png height img1 img2 ... -> side-by-side review sheet"""
import sys
from PIL import Image
H=int(sys.argv[2]); f=[Image.open(p).convert('RGB') for p in sys.argv[3:]]
f=[i.resize((int(i.width*H/i.height),H)) for i in f]; s=Image.new('RGB',(sum(i.width+10 for i in f),H)); x=0
for i in f: s.paste(i,(x,0)); x+=i.width+10
s.save(sys.argv[1])
