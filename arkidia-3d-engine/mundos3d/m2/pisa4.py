"""CONFERE o pe contra o chao de verdade: QS="0 2 4" blender -b -P pisa4.py -- CENA . corpos(t) -> {nome: [Ator ou malha]}. Diz a menor distancia sola-piso por quadro (positivo = flutua, negativo = afunda) e quanto o ponto de apoio escorrega."""
import sys, os, importlib; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]
from estudio2 import *; import estudio2, corpo2; estudio2.CINE[0] = True; corpo2.PREGA[0] = 0; comeca(90, 160, 1); M_ = importlib.import_module(sys.argv[sys.argv.index("--") + 1]); m = M_.monta(os.environ["M2"]); from simples4 import CHAO; R = {}; A = {}
for f in map(int, os.environ["QS"].split()):
    pl = max([i for i in M_.F_ if i <= f])
    for a in (0, 1):
        m["quadro"]((f + a) / 24)
        for n, L in m["corpos"]((f + a) / 24).items():
            V = np.concatenate([np.array([q.co[:] for q in o.data.vertices]) for x in L for o in ([v for k, v in x.o.items() if k[:4] == "sola" and not v.hide_render] if hasattr(x, "nome") else [x])]) if L else np.zeros((0, 3))
            if not len(V): continue
            i = V[:, 2].argmin(); z = V[i, 2] - CHAO(V[i, 0]); 
            if a == 0: R.setdefault(n, []).append((round(float(z) * 100, 1), f)); A[n] = (V, z)
            elif n in A and len(A[n][0]) == len(V) and f + 1 not in M_.F_:
                V0 = A[n][0]; b = V0[:, 2] < V0[:, 2].min() + .006; c = b & (V[:, 2] < V[:, 2].min() + .006)
                if c.sum() > 3 and z < .006 and A[n][1] < .006: R.setdefault("desliza " + n, []).append((round(float(np.linalg.norm((V - V0)[c][:, :2], axis=1).min()) * 100, 2), f))
for n in sorted(R): v = np.array(R[n]); print("PISO", n, "cm: menor", v[:, 0].min(), "maior", v[:, 0].max(), "no quadro", int(v[v[:, 0].argmax(), 1]))
