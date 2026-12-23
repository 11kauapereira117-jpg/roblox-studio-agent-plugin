"""Narration (Kokoro, local & free) + synthesized music + synthesized SFX -> one mixed WAV per video.
usage: python scripts/audio.py content/<id>.json   (KOKORO_DIR = folder with the model files)"""
import json,sys,os,re
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000; rng=np.random.default_rng(7)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def env(t,a,k): return np.minimum(t/a,1)*np.exp(-t*k)
def pluck(f,d=1.2,bright=.5):
    t=T(d); return sum(np.sin(2*np.pi*f*n*t)*np.exp(-t*(3+2.2*n))*bright**(n-1) for n in range(1,7))*np.minimum(t/.003,1)
def bell(f,d=1.2): 
    t=T(d); return (np.sin(2*np.pi*f*t)*np.exp(-4*t)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-13*t))*np.minimum(t/.002,1)
def sweep(f0,f1,d): 
    t=T(d); return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))
def sfx(name,d=None):
    if name=='pencil':
        t=T(d); n=bp(rng.normal(size=len(t)),1800,6500); s=.35+.65*np.abs(np.sin(2*np.pi*3.4*t+1.3*np.sin(2*np.pi*.9*t)))**.7
        return .13*n*s*np.minimum(1,np.minimum(t/.04,(d-t)/.06))
    if name=='paper':
        t=T(.5); n=bp(rng.normal(size=len(t)),900,7500); return .24*n*np.sin(np.pi*t/.5)**2*(1+.5*np.sin(2*np.pi*23*t))
    if name=='whoosh':
        t=T(.5); return .22*bp(rng.normal(size=len(t)),300,1800)*np.sin(np.pi*t/.5)**2
    if name=='step': t=T(.12); return .3*np.sin(2*np.pi*150*t)*np.exp(-45*t)+.05*bp(rng.normal(size=len(t)),500,2500)*np.exp(-40*t)
    if name=='pop': t=T(.14); return .28*sweep(420,980,.14)*np.exp(-22*t)
    if name=='tick': t=T(.12); return .22*np.sin(2*np.pi*1050*t)*np.exp(-38*t)
    if name=='boing': t=T(.5); return .2*np.sin(2*np.pi*(260*t-120*t*t)+3*np.sin(2*np.pi*11*t))*np.exp(-6*t)
    if name=='ding': return .2*bell(1046.5)
    if name=='sparkle':
        o=np.zeros(SR*2)
        for i,f in enumerate([1046.5,1318.5,1568,2093,2637]): b=bell(f,.9)*.1; k=int(i*.07*SR); o[k:k+len(b)]+=b
        return o
    if name=='printer':
        t=T(d); h=np.sin(2*np.pi*95*t)*.05+.09*bp(rng.normal(size=len(t)),400,2200)*(.4+.6*(np.sin(2*np.pi*4.5*t)>0)); 
        return h*np.minimum(1,np.minimum(t/.08,(d-t)/.12))
    raise KeyError(name)
def add(b,x,at,g=1):
    i=int(at*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*g
def music(D):
    o=np.zeros(int(D*SR)); beat=60/112; m=lambda n:440*2**((n-69)/12)
    chords=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)]           # C Am F G
    tune=[[76,None,79,None,84,79,76,None],[72,None,76,None,81,76,72,None],[77,None,81,79,77,None,72,None],[74,None,79,77,74,None,71,None],
          [76,79,84,None,79,None,76,79],[81,None,79,76,72,None,76,None],[77,81,84,None,81,None,77,None],[79,None,83,None,86,None,79,None]]
    bar=0; t0=0
    while t0<D:
        c=chords[bar%4]
        add(o,pluck(m(c[0]-24),1.4,.35),t0,.34); add(o,pluck(m(c[2]-24),1.0,.35),t0+2*beat,.24)
        for e in range(8):                                        # ukulele-style strum
            if e in(0,3,4,6):
                for j,n in enumerate(c): add(o,pluck(m(n),.7,.55),t0+e*beat/2+j*.012,.085 if e in(0,4) else .06)
            n=tune[bar%8][e]
            if n and bar>0: add(o,bell(m(n),.8),t0+e*beat/2,.075)
            s=T(.05); add(o,rng.normal(size=len(s))*np.exp(-90*s),t0+e*beat/2,.022 if e%2 else .012)
        bar+=1; t0+=4*beat
    f=np.ones(len(o)); k=int(1.2*SR); f[-k:]=np.linspace(1,0,k); return o*f
def main(p):
    from kokoro_onnx import Kokoro
    c=json.load(open(p)); d=os.environ['KOKORO_DIR']; k=Kokoro(f'{d}/kokoro-v1.0.onnx',f'{d}/voices-v1.0.bin')
    N=int(c['duration']*SR); voice=np.zeros(N); fx=np.zeros(N); tim=[]
    for i,l in enumerate(c['lines']):
        a,sr=k.create(l['text'],voice=c['voice'],speed=l.get('speed',1.0),lang='en-us')
        a=resample_poly(a,SR,sr); nz=np.where(abs(a)>.01)[0]; a=a[max(0,nz[0]-500):nz[-1]+2500]; L=len(a)/SR
        nxt=c['lines'][i+1]['at'] if i+1<len(c['lines']) else c['duration']
        assert l['at']+L<nxt, f"line '{l['id']}' ends {l['at']+L:.2f}s, overlaps next at {nxt}"
        add(voice,a,l['at']); ws=l['text'].split(); w=np.array([len(re.sub(r'\W','',x))+2+(3 if re.search(r'[,.!?]$',x) else 0) for x in ws],float)
        e=np.concatenate([[0],np.cumsum(w)/w.sum()])*L+l['at']
        tim.append(dict(id=l['id'],start=l['at'],end=round(l['at']+L,3),words=[dict(t=x,s=round(float(e[j]),3)) for j,x in enumerate(ws)]))
        print(f"{l['id']:7} {l['at']:.2f} -> {l['at']+L:.2f}")
    for s in c['sfx']: add(fx,sfx(s[0],s[2] if len(s)>2 else None),s[1],.8)
    mu=music(c['duration'])
    lvl=np.convolve(np.abs(voice)[::100],np.ones(120)/120,'same'); duck=1-.55*np.clip(np.interp(np.arange(N),np.arange(len(lvl))*100,lvl)/.05,0,1)
    mix=voice*1.15+fx+mu*.75*duck
    os.makedirs('out',exist_ok=True); sf.write(f"out/{c['id']}-raw.wav",mix/max(1,abs(mix).max()/.95),SR)
    os.system(f"ffmpeg -v error -y -i out/{c['id']}-raw.wav -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 -b:a 192k public/audio/{c['id']}.mp3")
    json.dump(dict(duration=c['duration'],lines=tim),open(f"src/timing-{c['id']}.json",'w'),indent=1)
main(sys.argv[1])
