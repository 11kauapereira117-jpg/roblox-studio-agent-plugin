"""ATUACAO HIBRIDA. Camadas por instante: 1 movimento gravado de gente (mocap2, com emenda e tempo remapeado, como as faixas do NLA) + 2 chaves a mao somadas no tronco + 3 maos e pes a mao quando pedido + 4 olhar + 5 rosto.
Papel3(nome).clipe(t0, t1, "22_03", mapa=[(t, tempo_do_clipe)...], em=(x, y, giro), fade=.35, partes="tcbp")  t tronco c cabeca b bracos p pernas/lugar.
Canais novos: soltaE/soltaD 0 = mao do ator gravado, 1 = mao por chave ; mira 0..1 quanto a cabeca obedece ao olhar ; ganho = tamanho do gesto do tronco."""
import os, numpy as np
from atua2 import Papel, sua, eu, un
from corpo2 import rot
MOV = os.environ.get("MOV") or os.environ.get("M2", ".") + "/mov"; _K = {}; H, OMB, BR, ALT = .41, .247, .268, .93; E_ = H / ALT
def PchipInterpolator(x, y):                                                  # curva que nunca volta atras (tempo remapeado)
    h = np.diff(x); d = np.diff(y) / h; m = np.r_[d[0], [0. if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])], d[-1]]
    def f(t): i = int(np.clip(np.searchsorted(x, t) - 1, 0, len(h) - 1)); u = (t - x[i]) / h[i]; return y[i] * (1 + 2 * u) * (1 - u) ** 2 + h[i] * m[i] * u * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + h[i] * m[i + 1] * u * u * (u - 1)
    return f
def ang(M): return np.degrees(np.stack([np.arctan2(M[..., 2, 1], M[..., 2, 2]), np.arctan2(M[..., 1, 0], M[..., 0, 0]), -np.arcsin(np.clip(M[..., 2, 0], -1, 1))], -1))     # inverso de eu(): (abaixa, vira, tomba)
def rz(a): c, s = np.cos(a), np.sin(a); M = np.zeros(a.shape + (3, 3)); M[..., 0, 0] = M[..., 1, 1] = c; M[..., 0, 1] = -s; M[..., 1, 0] = s; M[..., 2, 2] = 1; return M
def suave(a, n): k = np.hanning(n + 2)[1:-1]; k /= k.sum(); s = a.reshape(len(a), -1); q = np.pad(s, ((n // 2, n - 1 - n // 2), (0, 0)), "edge"); return np.stack([np.convolve(q[:, c], k, "valid") for c in range(s.shape[1])], 1).reshape(a.shape)
def carrega(nome, espelho=False):
    if (nome, espelho) in _K: return _K[nome, espelho]
    z = np.load(f"{MOV}/{nome}.npz"); n = [str(a) for a in z["nomes"]]; X, R = z["X"].astype(float), z["R"].astype(float)
    if espelho: S = np.diag([-1., 1, 1]); X = X @ S; R = S @ R @ S; n = [a.replace("Left", "@").replace("Right", "Left").replace("@", "Right") if a[0] in "LR" else a for a in n]
    I = {a: i for i, a in enumerate(n)}; T = len(X); C = {}; f = -R[:, I["Hips"], :, 1]; g = np.unwrap(np.arctan2(f[:, 0], -f[:, 1])); g = suave(g, 9); G = rz(g); Gi = G.transpose(0, 2, 1); Rh = R[:, I["Hips"]]; Rp = R[:, I["Spine1"]]; Rc = R[:, I["Head"]]
    C["gira"] = np.degrees(g); C["bacia"] = ang(Gi @ Rh); C["tronco"] = ang(Rh.transpose(0, 2, 1) @ Rp); C["cabeca"] = ang(Rp.transpose(0, 2, 1) @ Rc); q = X[:, I["Hips"]]; C["raiz"] = np.c_[q[:, :2] * E_, (q[:, 2] / ALT - 1) * H]
    ce = (X[:, I["LeftArm"]] + X[:, I["RightArm"]]) / 2; ml = np.linalg.norm(X[:, I["LeftArm"]] - X[:, I["RightArm"]], axis=1).mean() / 2; Rpi = Rp.transpose(0, 2, 1)
    for l, L, sg in (("E", "Left", 1.), ("D", "Right", -1.)):
        om, co, pu = X[:, I[L + "Arm"]], X[:, I[L + "ForeArm"]], X[:, I[L + "Hand"]]; la = np.linalg.norm(om - co, axis=1).mean() + np.linalg.norm(co - pu, axis=1).mean(); lo = lambda v: np.einsum("tij,tj->ti", Rpi, v) * [sg, 1, 1]
        v = lo(pu - om); c = lo(pu - ce); fora = np.clip(v[:, 0] / la, 0, 1); x = np.where(v[:, 0] < 0, c[:, 0] / ml * OMB - OMB, fora * BR); m = np.c_[x, v[:, 1] / la * BR - .045 * np.clip(-v[:, 0] / la * 4, 0, 1), v[:, 2] / la * BR]
        dentro = np.clip((-.04 - m[:, 0]) / .05, 0, 1) * np.clip((.03 - m[:, 2]) / .05, 0, 1); al = np.where(m[:, 1] < .02, np.minimum(m[:, 1], -.165), np.maximum(m[:, 1], .165)); m[:, 1] += (al - m[:, 1]) * dentro; C["mao" + l] = suave(m, 5)          # nunca dentro da barriga
        C["cotov" + l] = suave(lo(co - (om + pu) / 2) / la + [.10, .03, -.05], 5); Rm = np.einsum("tij,tjk->tik", Rpi, R[:, I[L + "Hand"]]); C["dedo" + l] = Rm[:, :, 0] * sg * [sg, 1, 1]; C["palma" + l] = -Rm[:, :, 2] * [sg, 1, 1]; d = lo(om - X[:, I["Neck"]]); C["ombro" + l] = np.c_[np.clip(np.degrees(np.arctan2(d[:, 2] - np.median(d[:, 2]), ml)) * 1.3, -10, 22), np.zeros(T)]
        pe, bi = X[:, I[L + "Foot"]], X[:, I[L + "ToeBase"]]; d = bi - pe; yw = np.unwrap(np.arctan2(d[:, 0], -d[:, 1])); repouso = np.degrees(np.arctan2(-d[:, 2], np.linalg.norm(d[:, :2], axis=1))); pit = repouso - np.median(np.sort(repouso)[:max(3, T // 3)]); rel = np.einsum("tij,tj->ti", Gi, pe - q) * E_; rel[:, 0] += sg * .055; p = np.einsum("tij,tj->ti", G, rel) + q * E_
        z_ = np.minimum(pe[:, 2] - .075, bi[:, 2] - .02); z_ = np.clip(z_ - np.percentile(z_, 5), 0, None) * E_; vel = np.r_[0, np.linalg.norm(np.diff(suave(pe, 7), axis=0)[:, :2], axis=1)] * 30; pre = (vel < .22) & (z_ < .035); p = p[:, :2].copy(); i = 0                                                               # pe plantado fica plantado
        fix = p.copy(); W = np.zeros(T)
        while i < T:
            if pre[i]:
                j = i
                while j < T and pre[j]: j += 1
                if j - i > 4: fix[i:j] = np.median(p[i:j], 0); W[i:j] = 1
                i = j
            else: i += 1
        a = np.where(W > 0)[0]
        if len(a):
            de = np.zeros_like(p); 
            for c in (0, 1): de[:, c] = np.interp(np.arange(T), a, (fix - p)[a, c])
            p = p + de
        C["pe" + l] = np.c_[p, np.where(W > 0, 0, z_)]; C["pyaw" + l] = np.degrees(suave(yw, 9)); C["pit" + l] = np.where(np.abs(pit) < 7, 0, np.clip(pit, -25, 85)) * 1.; C["pit" + l] = suave(C["pit" + l], 5); C["pe" + l][:, 2] = suave(C["pe" + l][:, 2], 3)
    _K[nome, espelho] = C; return C
class Papel3(Papel):
    def __init__(s, nome, sem=0, energia=.35): super().__init__(nome, sem, energia); s.cl = []; s.extra.append(s.grava); s.fica(0, 0)
    def em(s, t, **q):
        if t <= 0: [s.k.pop(c, 0) for c in q if c != "dur"]                  # chave no zero substitui o padrao, sem transicao fantasma
        return super().em(t, **q)
    def clipe(s, t0, t1, nome, mapa=None, vel=1., ini=0., em=None, fade=.35, partes="tcbp", espelho=False, peso=1., giro=1.):
        C = carrega(nome, espelho); N = len(C["gira"]); mapa = mapa or [(t0, ini), (t1, ini + (t1 - t0) * vel)]; f = PchipInterpolator(*map(np.array, zip(*mapa))) if len(mapa) > 2 else (lambda t, m=mapa: np.interp(t, [m[0][0], m[1][0]], [m[0][1], m[1][1]])); lim = lambda t: float(np.clip(f(np.clip(t, mapa[0][0], mapa[-1][0])), 0, (N - 1.01) / 30))
        i0 = int(lim(t0) * 30); x, y, g = em if em else (None,) * 3; A = np.eye(3); b = np.zeros(3); dg = 0.
        if em: dg = g - C["gira"][i0]; A = eu([0, dg, 0]); b = np.array([x, y, 0]) - A @ (C["raiz"][i0] * [1, 1, 0])
        s.cl.append(dict(a=t0, b=t1, C=C, f=lim, A=A, o=b, g=dg, fd=fade, p=partes, w=peso, tr=giro, g0=float(C["gira"][i0]))); return s
    def grava(s, q, t):
        s.cab = np.zeros(3); s.wc = 0.
        for k, c in enumerate(s.cl):
            w = c["w"] * (sua(c["a"], c["a"] + c["fd"], t) if k or c["a"] > .2 else 1.); 
            if w <= 0: continue
            u = c["f"](t) * 30; i = int(u); r = u - i; C = c["C"]; v = lambda n: C[n][i] * (1 - r) + C[n][i + 1] * r; mix = lambda a, b: np.asarray(a, float) * (1 - w) + np.asarray(b, float) * w; ga = s.v("ganho", t, (1,), "cotov")[0] if "ganho" in s.k else 1.
            if "p" in c["p"]:
                g = v("gira") + c["g"]; g0 = q["gira"]; g = g0 + (g - g0 + 180) % 360 - 180; dv = (c["tr"] - 1) * (v("gira") - c["g0"]); g += dv; q["gira"] = float(mix(g0, g)); ra = c["A"] @ v("raiz") + c["o"]; q["raiz"] = mix(q["raiz"], ra); Rv = eu([0, dv, 0]); ce = ra * [1, 1, 0]      # giro < 1 : o ator fica mais de frente para a camera do que a pessoa gravada
                for l in "ED": p = q["pe" + l]; y = v("pyaw" + l) + c["g"] + dv; y = p[1] + (y - p[1] + 180) % 360 - 180; q["pe" + l] = [mix(p[0], Rv @ (c["A"] @ v("pe" + l) + c["o"] - ce) + ce), float(mix(p[1], y)), float(mix(p[2], v("pit" + l))), 0]
            if "t" in c["p"]:
                base = s.base_ = getattr(s, "base_", {}); tr = v("tronco")
                for n, x in (("bacia", v("bacia")), ("cintura", tr * .45), ("peito", tr * .55)): q["_" + n] = mix(q.get("_" + n, np.zeros(3)), x * ga)
            if "c" in c["p"]: s.cab = mix(s.cab, v("cabeca")); s.wc = float(mix(s.wc, 1))
            if "b" in c["p"]:
                for l in "ED":
                    q["elastico"] = max(q["elastico"], .55); q["_m" + l] = mix(q.get("_m" + l, v("mao" + l)), v("mao" + l)); q["_c" + l] = mix(q.get("_c" + l, v("cotov" + l)), v("cotov" + l)); q["_d" + l] = mix(q.get("_d" + l, v("dedo" + l)), v("dedo" + l)); q["_p" + l] = mix(q.get("_p" + l, v("palma" + l)), v("palma" + l)); q["_wb" + l] = float(mix(q.get("_wb" + l, 0.), 1)); q["ombro" + l] = q["ombro" + l] + v("ombro" + l) * w
        if "leva" in s.k: q["raiz"] = np.asarray(q["raiz"], float) + s.v("leva", t, (0, 0, 0), "raiz")       # desloca o quadril sem tirar os pes do lugar
        for n in ("bacia", "cintura", "peito"): q[n] = q[n] + q.pop("_" + n, np.zeros(3))
        for l in "ED":
            if "_m" + l not in q: continue
            w = q.pop("_wb" + l) * (1 - np.clip(s.v("solta" + l, t, (0,), "mao")[0] if "solta" + l in s.k else 0., 0, 1)); m, co, d, p = (q.pop(a + l) for a in ("_m", "_c", "_d", "_p")); q["mao" + l] = ("mix", [(a * (1 - w), e, x) for a, e, x in q["mao" + l][1]] + [(w, "p", m)]); q["dirmix" + l] = [(a * (1 - w), e, x) for a, e, x in q["dirmix" + l]] + [(w, "p", (d, p))]; q["cotov" + l] = np.asarray(q["cotov" + l]) * (1 - w) + co * 3 * w
    def pose(s, t, _a=0):                                                    # movimento secundario: cabelo e pano atrasam contra o giro da cabeca e o tranco do corpo
        q, c = s.pose_(t)
        if not _a: o, _ = s.pose_(t - .05); d = (q["cabeca"] - o["cabeca"] + q["peito"] - o["peito"]) ; dz = q["raiz"][2] - o["raiz"][2]; q["mole"] = np.asarray(q["mole"], float) + np.clip([-d[1] * .0011 - d[2] * .0008, d[0] * .0010, -dz * .5], -.018, .018)
        return q, c
    def pose_(s, t):
        q, c = super().pose(t)
        if s.wc > 0:
            m = s.v("mira", t, (.7,), "cotov")[0] if "mira" in s.k else .7; a = q["cabeca"].copy(); q["cabeca"] = a * [1 - s.wc * (1 - m), 1 - s.wc * (1 - m), 1] + s.cab * s.wc * np.array([1 - m * .75, 1 - m * .75, .8]); q["cabeca"][:2] = np.clip(q["cabeca"][:2], [-36, -72], [46, 72]); d = q["cabeca"] - a; from rosto2 import CH; i, j = CH.index("olhox"), CH.index("olhoz"); c[i] = float(np.clip(c[i] - d[1] / 30, -1, 1)); c[j] = float(np.clip(c[j] + d[0] / 24, -1, 1))
        return q, c
