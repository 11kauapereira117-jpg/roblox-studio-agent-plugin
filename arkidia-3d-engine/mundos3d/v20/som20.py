"""som20.py : DIRECAO SONORA V2.0. O som nasce em duas camadas:
1) automatica(C): le o MESMO arquivo de cenas e poe ambiente de cada mundo, passos de quem anda, carimbo, pedacos caindo, mao que agarra, pulos e pousos.
2) C["som"]: o que o diretor escreve: "musica" [[ini, fim, faixa, vol, entrada?]], "nivel" [[s, k]], "sons" [[s, nome, vol, lado, tom]], "ambiente" [[nome, vol, ini, fim]], "sem" [[ini, fim]] (trecho sem camada automatica), "silencio" [[ini, fim, k]] (musica e ambiente descem a k).
Voz sempre na frente: musica cede 55%, efeito cede 45% e o grave da musica sai do caminho. Nada aqui muda a narracao."""
import json, math, os, subprocess, sys
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v12"]
import som12 as S
from som12 import H, SR, butter, filtro, poe, sosfilt, tom, trilha
from scipy.signal import sosfiltfilt
AMB = {"geladeira": [("amb_maquina", .016), ("murmurio", .009)], "casa": [("amb_maquina", .006), ("relogio", .012)], "aula": [("murmurio", .014), ("passaros", .006)], "mercado": [("murmurio", .030), ("multidao", .014), ("neon", .008)], "lixo": [("amb_sombrio", .020), ("mosca", .012)],
       "gelo": [("vento_frio", .024), ("murmurio", .008)], "mesa": [("passaros", .012), ("amb_fundo", .010)]}
R_ = lambda s: np.random.default_rng(s); T_ = lambda d: np.arange(int(d * SR)) / SR


def gelo_trinca():
    t = T_(.9); r = R_(3); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0, t - a) * k) * (t > a) * g for f, a, k, g in [(r.uniform(1900, 6400), r.uniform(0, .22) ** 1.0, r.uniform(18, 46), r.uniform(.2, .7)) for _ in range(26)]); return H.est(x + filtro(r.normal(0, 1, len(t)), "highpass", 3000) * np.exp(-t * 22) * .9)


def congela():
    t = T_(1.0); r = R_(6); return H.est(filtro(r.normal(0, 1, len(t)), "bandpass", (2400, 8000)) * (t / 1.0) ** 1.8 * (r.random(len(t)) > .25) * .7 + np.sin(2 * np.pi * np.cumsum(900 + 2600 * t ** 2) / SR) * t ** 3 * .35)


def plastico(d=.7):
    t = T_(d); r = R_(9); e = np.zeros(len(t))
    for _ in range(34): a = r.uniform(0, d * .85); e += np.exp(-np.maximum(0, t - a) * r.uniform(90, 260)) * (t > a) * r.uniform(.2, 1)
    return H.est(filtro(r.normal(0, 1, len(t)), "bandpass", (1700, 7600)) * e)


def passo_neve():
    t = T_(.20); r = R_(12); return H.est(filtro(r.normal(0, 1, len(t)), "bandpass", (500, 3400)) * (np.exp(-t * 26) + .7 * np.exp(-np.maximum(0, t - .06) * 40) * (t > .06)))


def fita():
    t = T_(.34); r = R_(15); return H.est(filtro(r.normal(0, 1, len(t)), "bandpass", (900, 6200)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (70 + 160 * t) * t))) * np.minimum(1, t * 40) * np.minimum(1, (.34 - t) * 22))


def esfrega():
    t = T_(.30); r = R_(18); return H.est((filtro(r.normal(0, 1, len(t)), "bandpass", (600, 2600)) + .5 * np.sin(2 * np.pi * np.cumsum(620 + 260 * np.sin(np.pi * t / .3)) / SR)) * np.sin(np.pi * t / .3) ** 1.4)


def sussurro_medo():
    t = T_(.5); return H.est(sum(np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 9 * t)) * (1 + .25 * t)) / SR) for f in (560, 705, 910)) * np.sin(np.pi * t / .5) ** .7)


def relogio():
    t = T_(2.0); r = R_(21); return H.est(sum(filtro(r.normal(0, 1, len(t)), "bandpass", (1800, 5200)) * np.exp(-np.maximum(0, t - a) * 190) * (t > a) * g for a, g in ((.02, 1), (1.02, .7))))


def neon(): t = T_(2.0); return H.est(np.tanh(3 * np.sin(2 * np.pi * 120 * t)) * .4 + np.sin(2 * np.pi * 240 * t) * .3)
def mosca(): t = T_(3.0); return H.est(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(210 + 26 * np.sin(2 * np.pi * .8 * t) + 14 * np.sin(2 * np.pi * 2.3 * t)) / SR)) * (.25 + .75 * np.sin(np.pi * t / 1.5) ** 2))


def vento_frio():
    t = T_(8.0); r = R_(24); x = r.normal(0, 1, len(t)); return H.est(sum(filtro(x, "bandpass", (f * .82, f * 1.2)) * (.5 + .5 * np.sin(2 * np.pi * k * t / 8 + q)) for f, k, q in ((420, 1, 0), (760, 2, 1.3), (1250, 1, 2.6))))


NOVOS = {f.__name__: f for f in (gelo_trinca, congela, plastico, passo_neve, fita, esfrega, sussurro_medo, relogio, neon, mosca, vento_frio)}
S.PROPRIOS.update(NOVOS); _c = {}


def som(n):
    if n not in _c:
        L = H.acervo.SONS; k = "latido" if n == "latido_fino" else n           # sintetizados do acervo, depois gravados, depois os da V2.0
        _c[n] = H.est(np.asarray(L[k][0](4))) if k in L and k not in S.PROPRIOS else S.som(n)
        if n == "latido_fino": _c[n] = tom(_c[n], 1.35)
    return _c[n]


def automatica(C):
    """Le os planos e devolve [[s, nome, vol, lado, tom]] e os ambientes."""
    P, F, A = C["planos"], [], []; fim = [p["t"] for p in P[1:]] + [C["dur"]]; r = R_(1)
    for p, z in zip(P, fim):
        t0, W = p["t"], p.get("mundo", "geladeira")
        for n, g in AMB[W]:
            if A and any(a[0] == n and abs(a[3] - t0) < .01 for a in A): next(a for a in A if a[0] == n and abs(a[3] - t0) < .01)[3] = z
            else: A.append([n, g, t0, z])
        quem = [g for g in p["gente"].values() if isinstance(g["em"][0], list)]; quem = [g for g in quem if g.get("foco")] or quem[:1]
        for g in quem[:1]:                                                    # passos do heroi do plano, no ritmo da corrida
            for a, b in zip(g["em"], g["em"][1:]):
                d = math.dist(a[1:3], b[1:3]); T = b[0] - a[0]
                if d < .3 or T <= 0: continue
                v = d / T; k = .19 if v > 2.2 else .30; s = max(0, a[0])
                while s < min(b[0], z - t0): F.append([t0 + s, "passo_neve" if W == "gelo" else "passo_madeira" if W in ("casa", "mesa") else "passo_chao", .13 if v > 2.2 else .09, .5, .9 + .2 * r.random()]); s += k
        for g in p["gente"].values():
            for q in g.get("pula", []): F += [[t0 + q[0], "sobe", .05, .5, 1.1], [t0 + q[0] + q[1], "passo_chao", .14]]
        for f in p.get("fx", []):
            q = f.get("t", 0)
            if f["nome"] == "carimba": F += [y for s in q for y in ([t0 + s, "madeira", .40, .5, .9], [t0 + s, "pesado", .15, .5, 1.9])]
            if f["nome"] == "estouro": n = f.get("peca", "caco"); F.append([t0 + q, {"caco": "gelo_trinca", "papelzinho": "papel", "floco": "passo_neve", "farelo": "pedras"}.get(n, "pedras"), {"caco": .20, "farelo": .03}.get(n, .12), .5, 1.0 if n != "farelo" else 1.6])
        L = p.get("mao", {}).get("leva"); L = [L] if isinstance(L, dict) else L or []
        for l in L:
            if l["t"] > 0: F += [[t0 + l["t"], "plop_grave", .30], [t0 + l["t"], "couro" if False else "pano", .22, .5, .8], [t0 + l["t"] + .05, "mola", .10, .5, .8]]
        K = p.get("mao", {}).get("chaves", [])                                 # a mao gigante desloca ar quando acelera
        v = [(math.dist(a[1:4], b[1:4]) / max(.05, b[0] - a[0]), a[0]) for a, b in zip(K, K[1:])]
        if v and max(v)[0] > 4: F.append([t0 + max(0, max(v)[1]), "ar_longo", .20, .5, .72])
        if "gigante" in p and p["camera"]["vista"] > 5: F.append([t0, "grave", .10])
    return F, A


def montar(C, narr=None):
    P = C["som"]; d = C["dur"]; n = int(d * SR); m, e, a = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2)); cat = json.load(open(AQUI + "/../trilha/catalogo.json")); v = np.zeros(n); x_ = np.arange(n) / SR
    if narr:
        w = "/tmp/narr20_%d.wav" % os.getpid(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", narr, "-ac", "1", "-ar", str(SR), w], check=True); x = sf.read(w)[0][:n]; os.remove(w); v[:len(x)] = x / np.abs(x).max() * .80
    for q in P.get("musica", []):
        y = trilha.tocar(cat[q[2]], q[2], q[1] - q[0], q[4] if len(q) > 4 else None); y = np.tanh(y / np.percentile(np.abs(y), 99.8)); k = int(.08 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]; k = int((q[5] if len(q) > 5 else .25) * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(q[0] * SR); y = y[:n - i]; m[i:i + len(y)] += y * q[3]
    F, A = automatica(C) if P.get("auto", True) else ([], []); fora = lambda s: any(i <= s < f for i, f in P.get("sem", []))
    for nome, g, i, f in A + [[*q, 0, d][:4] if len(q) == 2 else q for q in P.get("ambiente", [])]:
        i, f = int(i * SR), min(n, int(f * SR)); y = som(nome); y = np.tile(y, (f // len(y) + 1, 1))[i:f]; k = min(int(.10 * SR), len(y) // 3); y = filtro(y / np.percentile(np.abs(som(nome)), 99.5), "lowpass", 4600) * g * 1.6; y[:k] *= np.linspace(0, 1, k)[:, None]; y[-k:] *= np.linspace(1, 0, k)[:, None]; a[i:f] += y
    for s, nome, g, *z in [q for q in F if not fora(q[0])] + P.get("sons", []): poe(e, s, tom(som(nome), z[1] if len(z) > 1 else 1.0), g, z[0] if z else .5)
    if "nivel" in P: m *= np.interp(x_, *zip(*P["nivel"]))[:, None]
    for i, f, k in P.get("silencio", []): q = np.interp(x_, [i - .12, i, f, f + .10], [1, k, k, 1])[:, None]; m *= q; a *= np.maximum(q, .25)
    env = sosfilt(butter(1, 4, "lowpass", fs=SR, output="sos"), np.abs(v)); cede = np.clip(env / .07, 0, 1); b = int(.05 * SR); q = np.maximum.reduceat(cede, np.arange(0, n, b)); q = np.max([np.pad(q, 4)[4 + j:4 + j + len(q)] for j in (-1, 0, 1, 2, 3)], 0); cede = np.interp(np.arange(n) / b, np.arange(len(q)), q)[:, None]   # abre espaco ANTES da palavra
    fala = lambda y: sosfiltfilt(butter(2, (350, 3800), "bandpass", fs=SR, output="sos"), y, axis=0)      # so a faixa da fala recua; o peso grave e o brilho ficam
    pico = np.abs(e).max(1); k = int(.02 * SR); pico = np.maximum.reduceat(pico, np.arange(0, n, k)); g = np.ones(len(pico)); at = 0.0
    for i, x in enumerate(pico): at = max(x, at * .90); g[i] = 1 - .6 * min(1, max(0, at - .30) / .4)
    m *= np.repeat(g, k)[:n, None]; e = np.tanh(e * 1.15) / 1.15
    nv = np.sqrt(np.maximum.reduceat((e ** 2).mean(1), np.arange(0, n, k))); nv = np.convolve(nv, np.ones(9) / 9, "same"); sobe = np.clip((.16 / np.maximum(nv, .004)) ** .5, 1, 2.4) * (nv > .004) + (nv <= .004); e *= np.interp(np.arange(n) / k, np.arange(len(sobe)), sobe)[:, None]   # efeito miudo (passo, papel, borracha) fica audivel; o forte nao muda
    m = (m - .45 * cede * fala(m)) * (1 - .50 * cede); a = (a - .4 * cede * fala(a)) * (1 - .4 * cede); e = (e - .62 * cede * fala(e)) * (1 - .32 * cede)
    t = np.repeat(v[:, None], 2, 1) + m + a + e; t = np.tanh(t * 1.05) / np.tanh(1.05); t[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
    pistas = {"voz": v, "musica": m, "ambiente": a, "efeitos": e}
    return t, cat, pistas, len(F) + len(P.get("sons", []))
