"""voz6.py: encaixa a narracao num video JA desenhado. python voz6.py VOZ.mp3 FALAS.json SAIDA.wav [ritmo maximo 1.3]
FALAS = [[ini, fim, "Frase."]] nos tempos da IMAGEM. Corta a voz por frase, poe cada uma no seu tempo (acelera so a que nao cabe) e grava SAIDA.json = LEG com o tempo real das palavras."""
import sys, os, json, subprocess, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/../../producao"]
from alinhar import Ouvido
from legenda6 import gera
A, FJ, S = sys.argv[1:4]; MX = float((sys.argv[4:] or [1.3])[0]); F = json.load(open(FJ)); t1, t2 = S + ".a.wav", S + ".b.wav"
ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
ff("-i", A, "-ac", "1", "-ar", "44100", t1); y, sr = sf.read(t1, dtype="float32"); y *= .7 / (np.percentile(np.abs(y), 99.8) + 1e-6)
W, c = Ouvido("/opt/arkidia/ouvido").alinhar(" ".join(f[2] for f in F), y, sr); h = int(.03 * sr); env = np.sqrt(np.convolve(y ** 2, np.ones(h) / h, "same"))
n = [len(f[2].split()) for f in F]; k = np.cumsum([0] + n); C = [0]
for a in k[1:-1]: t = W[a][1]; i, j = int(max(0, t - .4) * sr), int((t + .12) * sr); C.append(i + int(np.argmin(env[i:j])))
C.append(len(y)); fim = F[-1][1]; R = np.zeros(int((fim + 3) * sr), np.float32); L = []; p = 0; pior = []
for i, f in enumerate(F):
    z = y[C[i]:C[i + 1]]; on = np.flatnonzero(env[C[i]:C[i + 1]] > .018); a, b = max(0, on[0] - int(.03 * sr)), min(len(z), on[-1] + int(.06 * sr)); z = z[a:b].copy(); g = int(.008 * sr); z[:g] *= np.linspace(0, 1, g); z[-g:] *= np.linspace(1, 0, g)
    ini = max(f[0], p + .04); lim = (F[i + 1][0] if i + 1 < len(F) else fim + .6) - ini - .04; r = float(np.clip(len(z) / sr / max(.2, lim), 1.04, MX))
    sf.write(t2, z, sr); ff("-i", t2, "-af", f"atempo={r}", "-ar", str(sr), t1); z = sf.read(t1, dtype="float32")[0]; q = int(ini * sr); z = z[:len(R) - q]; R[q:q + len(z)] += z; p = ini + len(z) / sr; T = [min(p, max(ini, ini + (w[1] - (C[i] + a) / sr) / r)) for w in W[k[i]:k[i + 1]]] + [p]; m = 0
    if ini - f[0] > .15 or r > 1.2: pior.append((f[2][:22], round(ini - f[0], 2), round(r, 2)))
    for l in gera([f]): d = len(l[2].split()); L.append((round(T[m], 2), round(max(T[m] + .12, T[m + d]), 2), *l[2:])); m += d
sf.write(S, R, sr, subtype="PCM_16"); os.remove(t1); os.remove(t2); json.dump(L, open(S + ".json", "w"), ensure_ascii=False); print(f"certeza {c:.2f}, fim da fala {p:.2f}, {len(L)} legendas; atraso/ritmo altos: {pior}")
