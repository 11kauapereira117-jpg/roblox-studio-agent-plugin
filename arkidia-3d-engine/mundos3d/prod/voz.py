"""voz.py EP OUVIDO MOTOR : narracao do usuario -> narracao.flac + tempos.json + falas_tempo.txt. EP/voz/falas.txt: uma linha "arquivo|texto exato" por audio.
Um audio: som intacto. Varios: corta a sobra das pontas, iguala o volume e junta com .16 s."""
import json, os, sys
import numpy as np, soundfile as sf
P, OUV, R = sys.argv[1:4]; sys.path.insert(0, R + "/producao")
F = [l.strip().split("|", 1) for l in open(P + "/voz/falas.txt") if l.strip()]; so = len(F) == 1
def um(a):
    from alinhar import Ouvido
    import subprocess; f, x = a; w = f"{P}/voz/_{os.path.basename(f)}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f if os.path.isabs(f) else P + "/voz/" + f, "-ac", "1", "-ar", "44100", w], check=True); y, sr = sf.read(w, dtype="float32"); os.remove(w)
    if not so: i = np.flatnonzero(np.abs(y) > .012); y = y[max(0, i[0] - int(.02 * sr)):i[-1] + int(.05 * sr)]; y = y * (.115 / np.sqrt(np.mean(y[np.abs(y) > .03] ** 2)))
    w, c = Ouvido(OUV).alinhar(x, y, sr); return y, w, float(c), sr
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(3, len(F))) as e: L = list(e.map(um, F))
    t = 0; out = []; W = []; ruim = []
    for (n, x), (y, w, c, sr) in zip(F, L):
        T = x.split(); assert len(T) == len(w), f"{n}: {len(T)} palavras no texto, {len(w)} achadas"
        for k, q in zip(T, w): a, b = (q[1], q[2]) if isinstance(q, (list, tuple)) else (q["ini"], q["fim"]); W.append([k, round(t + a, 3), round(t + b, 3)])
        if c < .6: ruim.append(f"{n} ({c:.2f})")
        g = 0 if so else int(.16 * sr); out += [y, np.zeros(g, np.float32)]; t += (len(y) + g) / sr
    sf.write(P + "/narracao.flac", np.clip(np.concatenate(out), -1, 1), sr); json.dump({"palavras": W}, open(P + "/tempos.json", "w"), ensure_ascii=False); s = f"{t:.2f} s, {len(W)} palavras" + (", CONFERIR alinhamento: " + ", ".join(ruim) if ruim else "") + "\n"; l = ""
    for k, a, b in W:
        l += (f"{a:.2f} " if not l else "") + k + " "
        if k[-1] in ".!?:": s += l.strip() + f" {b:.2f}\n"; l = ""
    open(P + "/falas_tempo.txt", "w").write(s + l)
