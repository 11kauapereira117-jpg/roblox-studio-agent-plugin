import re,sys
s=open('/home/user/roblox-studio-agent-plugin/arkidia-3d-engine/episodios/pia/projeto/cena.gd').read()
PL=[(float(a),b) for a,b in re.findall(r'\[(\d+\.\d+), "(\w+)"\]', s.split('const PL := ')[1].split('\n')[0])]
fr=[float(x) for x in sys.argv[1].split(',')]; so=sys.argv[2].split(',') if len(sys.argv)>2 else None
L=[(round((a+(PL[i+1][0]-a)*f)*30)) for i,(a,b) in enumerate(PL[:-1]) for f in fr if not so or b in so]
n=-(-len(L)//4); print(' '.join(','.join(map(str,[g[0],g[0]]+g)) for g in (L[i:i+n] for i in range(0,len(L),n)) if g))
