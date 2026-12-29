"""MOVIMENTO GRAVADO de gente real (CMU, uso livre) para o motor 2.  python mocap2.py PASTA_BVH SAIDA NOME... -> clipes.npz por nome, 30 q/s, metros, chao z=0, frente -y.
Guarda o que importa para o boneco: giro do quadril, tronco em 3 partes, cabeca, ombros, bracos e pernas em proporcao do comprimento."""
import sys, os, numpy as np
FPS = 30
def le(arq):
    L = open(arq).read().split("\n"); nomes, pai, off, can, pil = [], [], [], [], []; i = 0
    while "MOTION" not in L[i]:
        w = L[i].split()
        if w and w[0] in ("ROOT", "JOINT"): nomes.append(w[1]); pai.append(pil[-1] if pil else -1); off.append(None); can.append([]); pend = len(nomes) - 1
        elif w and w[0] == "End": nomes.append(nomes[pil[-1]] + "_fim"); pai.append(pil[-1]); off.append(None); can.append([]); pend = len(nomes) - 1
        elif w and w[0] == "{": pil.append(pend)
        elif w and w[0] == "}": pil.pop()
        elif w and w[0] == "OFFSET": off[pil[-1]] = [float(x) for x in w[1:4]]
        elif w and w[0] == "CHANNELS": can[pil[-1]] = w[2:]
        i += 1
    n = int(L[i + 1].split()[1]); dt = float(L[i + 2].split()[2]); D = np.array([[float(x) for x in l.split()] for l in L[i + 3:i + 3 + n] if l.strip()]); off = np.array(off); T = len(D); R = np.zeros((T, len(nomes), 3, 3)); X = np.zeros((T, len(nomes), 3)); k = 0
    def ro(e, a): a = np.radians(a); c, s = np.cos(a), np.sin(a); M = np.zeros((T, 3, 3)); o, z = np.ones(T), np.zeros(T); M[:] = np.eye(3); u, v = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[e]; M[:, u, u] = c; M[:, v, v] = c; M[:, u, v] = -s; M[:, v, u] = s; return M
    for j, p in enumerate(pai):
        r = np.tile(np.eye(3), (T, 1, 1)); t = np.tile(off[j], (T, 1))
        for q in can[j]:
            if q.endswith("position"): t[:, "XYZ".index(q[0])] = D[:, k]
            else: r = r @ ro(q[0], D[:, k])
            k += 1
        if p < 0: R[:, j], X[:, j] = r, t
        else: R[:, j] = R[:, p] @ r; X[:, j] = X[:, p] + np.einsum("tij,tj->ti", R[:, p], t)
    A = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])                          # y para cima, frente +z  ->  z para cima, frente -y
    return nomes, pai, X @ A.T, A @ R @ A.T, dt
def clipe(arq):
    n, pai, X, R, dt = le(arq); I = {a: i for i, a in enumerate(n)}; T0 = np.arange(1, len(X)) ; tq = np.arange(0, (len(X) - 2) * dt, 1 / FPS); i = np.clip(np.round(tq / dt).astype(int) + 1, 1, len(X) - 1); w = max(1, int(.05 / dt)); ker = np.hanning(w + 2)[1:-1]; ker /= ker.sum()
    def sv(a): s = a.reshape(len(a), -1); pad = w // 2; q = np.pad(s, ((pad, w - 1 - pad), (0, 0)), "edge"); return np.stack([np.convolve(q[:, c], ker, "valid") for c in range(s.shape[1])], 1).reshape(a.shape)
    X = sv(X)[i]; R = sv(R)[i]; U, _, V = np.linalg.svd(R); R = U @ V
    perna = np.linalg.norm(X[0, I["LeftUpLeg"]] - X[0, I["LeftLeg"]]) + np.linalg.norm(X[0, I["LeftLeg"]] - X[0, I["LeftFoot"]]); chao = np.percentile(np.minimum(X[:, I["LeftToeBase"], 2], X[:, I["RightToeBase"], 2]), 3); X = X - [0, 0, chao]; e = .84 / perna; X = X * e
    return dict(nomes=np.array(n), X=X.astype(np.float32), R=R.astype(np.float32), pai=np.array(pai))
if __name__ == "__main__":
    P, S = sys.argv[1:3]; os.makedirs(S, exist_ok=True)
    for a in sys.argv[3:]: c = clipe(f"{P}/{a}.bvh"); np.savez_compressed(f"{S}/{a}.npz", **c); print(a, len(c["X"]) / FPS, "s")
