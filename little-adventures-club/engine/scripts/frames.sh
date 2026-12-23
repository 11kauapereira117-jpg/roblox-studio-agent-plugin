#!/bin/bash
# quick contact sheet: scripts/frames.sh <composition> <seconds...>
id=$1; shift; mkdir -p out/f; rm -f out/f/$id-*; [ -d out/bundle ] && [ -z "$REBUNDLE" ] || npx remotion bundle --out-dir out/bundle >/dev/null
max=$(for s in "$@"; do python3 -c "print(round($s*30))"; done | paste -sd,)
python3 - "$id" "$max" <<'P'
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
i,fr=sys.argv[1],sys.argv[2].split(',')
def r(f):
    p=subprocess.run(['npx','remotion','still','out/bundle',i,f'out/f/{i}-{int(f):04d}.png',f'--frame={f}','--scale=0.4','--log=error'],capture_output=True,text=True)
    if p.returncode: print(f,p.stdout[-800:],p.stderr[-800:])
list(ThreadPoolExecutor(3).map(r,fr))
P
montage out/f/$id-*.png -tile 6x -geometry +6+6 out/sheet-$id.png 2>/dev/null || python3 -c "
import glob
from PIL import Image
f=[Image.open(x) for x in sorted(glob.glob('out/f/$id-*.png'))];w,h=f[0].size
s=Image.new('RGB',(6*(w+6),-(-len(f)//6)*(h+6)))
[s.paste(im,(i%6*(w+6),i//6*(h+6))) for i,im in enumerate(f)];s.save('out/sheet-$id.png')"
