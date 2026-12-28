"""Movimento com peso: o tronco puxa, cabeca, braco, antebraco e mao chegam depois e passam um pouco do ponto antes de assentar (mola).
vida(corpo, ate) recebe as poses de sempre ([[t, {parte: [..]}], ...]) e devolve uma por quadro. Quadril e pes NAO mudam (contato e peso ficam exatos)."""
import math
MOLA = dict(torso=(27, .78), cabeca=(22, .66), uarm=(21, .68), farm=(18, .62), mao=(15, .60))      # (rapidez, amortecimento)
def aval(K, n, t):                                                          # mesma curva do motor: cubica que nunca passa da chave
    L = [(q[0], q[1][n]) for q in K if n in q[1]]
    if t <= L[0][0]: return list(L[0][1])
    if t >= L[-1][0]: return list(L[-1][1])
    a = max(i for i, q in enumerate(L) if q[0] <= t); b = a + 1; d = L[b][0] - L[a][0]; u = (t - L[a][0]) / d; r = []
    for j in range(len(L[a][1])):
        A, B_ = L[a][1][j], L[b][1][j]; m = (B_ - A) / d; an = (A - L[a - 1][1][j]) / (L[a][0] - L[a - 1][0]) if a else 0; po = (L[b + 1][1][j] - B_) / (L[b + 1][0] - L[b][0]) if b + 1 < len(L) else 0
        v0 = 0 if an * m <= 0 else 2 * an * m / (an + m); v1 = 0 if po * m <= 0 else 2 * po * m / (po + m); r.append(A * (2 * u**3 - 3 * u * u + 1) + v0 * d * (u**3 - 2 * u * u + u) + B_ * (3 * u * u - 2 * u**3) + v1 * d * (u**3 - u * u))
    return r
def vida(K, ate, passo=30):
    N = set(K[0][1])
    if len(K) < 2 or any(set(q[1]) != N for q in K): return K
    a = min(K[0][0], -.1); n = int((ate + .15 - a) * passo) + 1; T = [a + i / passo for i in range(n)]; S = [{} for _ in T]; sub = 4; h = 1 / passo / sub
    for p in N:
        m = next((v for k, v in MOLA.items() if p.startswith(k)), None)
        if not m:
            for s, t in zip(S, T): s[p] = [round(v, 4) for v in aval(K, p, t)]
            continue
        w, z = m; x = aval(K, p, a); v = [0] * len(x)
        for s, t in zip(S, T):
            s[p] = [round(q, 2) for q in x]
            for i in range(sub):
                f = aval(K, p, t + i * h + .8 * z / w)                      # adianta o alvo para o gesto continuar na hora certa
                for j in range(len(x)): v[j] += (w * w * (f[j] - x[j]) - 2 * z * w * v[j]) * h; x[j] += v[j] * h
    return [[round(t, 4), s] for t, s in zip(T, S)]
def sobe_com(K, fy, t0, ate, passo=30):                                     # pessoa em cima de algo que sobe/balanca: fy(tempo do filme) = altura somada
    a = min(K[0][0], -.1); R = []
    for i in range(int((ate + .15 - a) * passo) + 1):
        t = a + i / passo; d = {p: aval(K, p, t) for p in K[0][1]}; y = fy(t + t0)
        for p in ("quadril", "peE", "peD"): d[p][1] += y
        R.append([round(t, 4), d])
    return R
if __name__ == "__main__":
    P = [[-.2, dict(torso=[0, 0, 0], quadril=[0, .6, 0], uarmE=[0, 0, 0])], [.3, dict(torso=[20, 0, 0], quadril=[0, .5, 0], uarmE=[-120, 0, 0])], [.45, dict(torso=[0, 0, 0], quadril=[0, .6, 0], uarmE=[-20, 0, 0])]]
    R = vida(P, 1.5); V = [abs(b[1]["uarmE"][0] - a[1]["uarmE"][0]) for a, b in zip(R, R[1:])]; assert abs(R[-1][1]["uarmE"][0] + 20) < 1 and max(V) < 34; assert min(q[1]["quadril"][1] for q in R) >= .4999; print("VIDA OK", round(max(V), 1))
