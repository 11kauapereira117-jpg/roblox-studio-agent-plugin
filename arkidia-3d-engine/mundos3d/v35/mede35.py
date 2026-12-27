"""mede35.py PASTA_MED CENAS.json -> escorregao do pe apoiado e trancos (aceleracao) de quadril, cabeca e maos, quadro a quadro, por plano. Usa os arquivos de ARK_MEDE."""
import glob, json, sys, numpy as np
D = {}
for f in glob.glob(sys.argv[1] + "_*"): D[int(f.rsplit("_", 1)[1])] = json.loads(open(f).read().split(" ", 1)[1])
P = [round(p["t"] * 30) for p in json.load(open(sys.argv[2]))["planos"]] + [10 ** 6]
for i in range(len(P) - 1):
    Q = [q for q in sorted(D) if P[i] <= q < P[i + 1] and D[q]]
    if len(Q) < 5: continue
    X = {n: np.array([[v for v in D[q] if v[1] == n][0][2:] for q in Q]) for n in {v[1] for v in D[Q[0]]}}
    s = []; Q_ = np.array(Q); seg1 = np.diff(Q_) == 1; seg2 = seg1[1:] & seg1[:-1]                     # so compara quadros vizinhos de verdade
    for n in ("peE", "peD"):
        x = X[n]; b = x[:, 1] < np.percentile(x[:, 1], 5) + .004; m = b[1:] & b[:-1] & seg1; d = np.linalg.norm(np.diff(x[:, [0, 2]], axis=0), axis=1)[m]; s += list(d)
    s = np.array(s) * 100
    print("plano", i, "| pe apoiado: %d quadros, escorrega em media %.2f cm, pior %.2f cm" % (len(s), s.mean() if len(s) else 0, s.max() if len(s) else 0), "|", ", ".join("%s salto max %.1f cm/q (q%d)" % (n, 100 * (a := np.linalg.norm(np.diff(X[n], 2, axis=0), axis=1) * seg2).max(), Q[a.argmax() + 1]) for n in ("torso", "cabeca", "maoE", "maoD") if n in X))
