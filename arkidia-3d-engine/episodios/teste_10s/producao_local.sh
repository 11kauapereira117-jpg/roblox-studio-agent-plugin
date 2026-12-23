S=/tmp/claude-0/s/796749073103/scratchpad; N=$1; G=$2; R=$3; d=$S/rot/$N; M=/home/user/roblox-studio-agent-plugin/arkidia-3d-engine; cd $S; export S N G R d
T0=$(date +%s); python3 $d/faz.py
(cd $M; voz/x 2>/dev/null; $S/voz/venv/bin/python producao/voz.py $d/roteiro.json $d/obra $S/voz/kokoro-v1.0.onnx $S/voz/voices-v1.0.bin 2>&1 | tail -1)
cp $d/roteiro.json gd/bl/$N.json; cp $d/obra/tempo.json gd/bl/${N}t.json; T1=$(date +%s)
bash exp.sh $N $G ${N}_c; T2=$(date +%s)
rm -rf $d/planos; mkdir -p $d/planos
python3 - <<'P' > $d/lotes
import json,os
pl=json.load(open(os.environ['S']+f"/gd/sh/{os.environ['N']}_c/planos.json"));t=pl[-1][2]
q=[[],[]];c=0
for i,a,z in pl: q[c*2>=t].append((a,z)); c+=z-a+1
for k,l in enumerate(q): print(k,','.join(str(x) for a,z in l for x in range(a,z+1)))
P
xargs -P2 -L1 bash -c 'bash med.sh d_$0 sh/${N}_c $1 $R' < $d/lotes; T3=$(date +%s)
python3 - <<'P'
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S,N,d=(os.environ[k] for k in ('S','N','d')); on={}
for l in open(d+'/lotes'):
    k,L=l.split(); v=json.load(open(f"{S}/gd/out/an_d_{k}.json"))['valido']; val=[i for i,x in enumerate(v) if x]; L=[int(x) for x in L.split(',')]
    assert len(val)==len(L); on.update({f:(k,i) for f,i in zip(L,val)})
ps=json.load(open(f"{S}/gd/sh/{N}_c/passos.json")); fila=[]; Q={}
for i,a,z in json.load(open(f"{S}/gd/sh/{N}_c/planos.json")):
    q=f"{d}/planos/{i}"; os.makedirs(q); json.dump(ps.get(i,[]),open(q+'/passos.json','w')); Q[i]=q
    k,x=on[a]; assert on[z]==(k,x+z-a)
    fila.append(['ffmpeg','-loglevel','error','-y','-i',f"{S}/gd/out/an_d_{k}.avi",'-vf',f'trim=start_frame={x}:end_frame={x+z-a+1},setpts=N/24/TB,scale=in_range=full:out_range=tv,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','11','-r','24',q+'/plano.mkv'])
list(ThreadPoolExecutor(4).map(lambda c:subprocess.run(c,check=True),fila))
json.dump(Q,open(d+'/obra/quadros.json','w'))
P
ref5/p3/bin/python $M/producao/montar.py $d/roteiro.json $d/obra $d/final.mp4 2>&1 | tail -15; T4=$(date +%s)
echo "voz $((T1-T0)) exportacao $((T2-T1)) render $((T3-T2)) montagem $((T4-T3)) total $((T4-T0)) s" | tee $d/tempos.txt
