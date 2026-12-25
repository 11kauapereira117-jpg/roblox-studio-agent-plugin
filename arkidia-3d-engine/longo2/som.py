"""Mixagem do motor longo V2: narracao intacta na frente, uma musica por momento (some no susto e volta), efeitos no quadro exato. python3 som.py cena.py narracao.flac biblioteca/som saida.wav"""
import sys, os, runpy, subprocess
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
FS = 48000


def le(f, tom=1.0):
    x, fs = sf.read(f, dtype="float32", always_2d=True); x = x.mean(1); y = np.interp(np.arange(0, len(x), tom * fs / FS), np.arange(len(x)), x).astype(np.float32); return y


def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-9)


def main():
    c = runpy.run_path(sys.argv[1], run_name="cena"); bib = sys.argv[3]; n = int(c["DUR"] * FS); t = np.arange(n) / FS; a = le(sys.argv[2]); i = int(c["VOZ"] * FS); v = a[i:i + n].copy(); fim = c.get("FIM_VOZ", c["DUR"]); v[t > fim] = 0; f = int(.03 * FS); v[:f] *= np.linspace(0, 1, f); v *= .115 / rms(v[np.abs(v) > .01])
    e = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(e / .05, 0, 1); m = np.zeros(n, np.float32)
    for x, y, q, k in c["MUSICA"]:
        b = le(f"{bib}/musica/{q}.ogg"); L = int((y - x) * FS); b = np.resize(b, L); b *= .030 * k / rms(b); r = int(.35 * FS); b[:r] *= np.linspace(0, 1, r); z = int(.10 * FS); b[-z:] *= np.linspace(1, 0, z); j = int(x * FS); m[j:j + L] += b[:n - j]
    s = np.zeros(n, np.float32); R = np.random.default_rng(3)
    for x, q, k, tom in c["SONS"]:
        if q == "@lapis":                                      # lapis no papel: chiado curto que vai e volta com o traco
            L = int(tom * FS); u = np.arange(L) / FS; b = sosfilt(butter(2, [1800, 6500], "band", fs=FS, output="sos"), R.standard_normal(L)).astype(np.float32); b *= (np.abs(np.sin(u * 17)) ** 1.5 * (.6 + .4 * np.sin(u * 5)) * np.clip((tom - u) / .05, 0, 1)).astype(np.float32); b *= .06 / max(1e-6, np.abs(b).max())
            b *= 2.2
        else: b = le(f"{bib}/efeitos/{q}.ogg", tom); b = b[:int(2.2 * FS)]; b = b * (.42 / max(.05, np.abs(b).max())); z = min(len(b), int(.08 * FS)); b[-z:] *= np.linspace(1, 0, z)
        j = int(x * FS); b = b[:n - j]; s[j:j + len(b)] += b * k
    w = v + m * duck + s * .75; w[-int(.05 * FS):] *= np.linspace(1, 0, int(.05 * FS)); sf.write(sys.argv[4] + ".tmp.wav", np.stack([w, w], 1), FS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[4] + ".tmp.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", sys.argv[4]], check=True); os.remove(sys.argv[4] + ".tmp.wav"); print("som pronto; voz/musica %.1f dB" % (20 * np.log10(rms(v[np.abs(v) > .01]) / rms((m * duck)[np.abs(m) > 1e-4]))))


main()
