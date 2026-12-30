"""VOZ 4: narracao crua -> pronta. python voz4.py ENTRADA.(ogg|wav|flac) TEXTO.txt SAIDA.wav [ritmo 1.06] [pausa .14]
Tira respiro e silencio (nenhuma pausa maior que "pausa"), acelera um pouco sem mudar o tom, e grava SAIDA.json = [[palavra, ini, fim]] e SAIDA.leg = LEG pronta (ate 3 palavras, uma colorida) para colar na cena."""
import sys, os, json, re, subprocess, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../../producao"); A, TX, S = sys.argv[1:4]; ri = float((sys.argv[4:] or [1.06])[0]); pa = float((sys.argv[5:] or [.14])[0]); t1, t2 = S + ".a.wav", S + ".b.wav"
ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
ff("-i", A, "-ac", "1", "-ar", "44100", t1); y, sr = sf.read(t1, dtype="float32"); d0 = len(y) / sr; y = y / (np.percentile(np.abs(y), 99.8) + 1e-6) * .7; h = int(.03 * sr); env = np.sqrt(np.convolve(y ** 2, np.ones(h) / h, "same")); on = np.convolve(env > .020, np.ones(int(.09 * sr)), "same") > .5; g = int(.012 * sr); m = np.convolve(on.astype(np.float32), np.ones(g) / g, "same"); y = y * m
b = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); P = []; ult = None
for a, z in zip(b[::2], b[1::2]):
    if ult is not None: P.append(np.zeros(min(a - ult, int(pa * sr)), np.float32))
    P.append(y[max(0, a - g // 2):z + g // 2]); ult = z
sf.write(t2, np.concatenate(P), sr); ff("-i", t2, "-af", f"atempo={ri}", "-ar", "44100", "-c:a", "pcm_s16le", S); os.remove(t1); os.remove(t2); y, sr = sf.read(S, dtype="float32"); x = " ".join(open(TX).read().split())
from alinhar import Ouvido
w, c = Ouvido("/opt/arkidia/ouvido").alinhar(x, y, sr); W = [[k, *(round(float(v), 3) for v in ((q[1], q[2]) if isinstance(q, (list, tuple)) else (q["ini"], q["fim"])))] for k, q in zip(x.split(), w)]; json.dump(W, open(S + ".json", "w"), ensure_ascii=False)
G, q = [], []
for i, p in enumerate(W):
    q.append(p); n = len(" ".join(z[0] for z in q)); curta = p[0].lower().strip(".,!?") in "o a os as um uma e de da do no na que seu sua pra num em".split()
    if re.search(r"[.!?:,]$", p[0]) or i + 1 == len(W) or (len(q) >= 3 or n >= 13) and not curta: G.append(q); q = []
L = []
for i, q in enumerate(G): f = G[i + 1][0][1] if i + 1 < len(G) and G[i + 1][0][1] - q[-1][2] < .4 else q[-1][2] + .15; t = re.sub(r"[.,:]+", "", " ".join(z[0] for z in q)).upper(); k = t.split(); L.append((q[0][1], round(f, 3), t, max(range(len(k)), key=lambda j: len(k[j]))))
open(S + ".leg", "w").write("LEG = " + repr(L) + "\n"); print(f"VOZ {d0:.1f} s -> {len(y) / sr:.1f} s, {len(W)} palavras, certeza {float(c):.2f}, {len(L)} legendas")
