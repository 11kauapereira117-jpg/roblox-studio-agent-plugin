"""Mixagem cinematografica do motor longo V2.1 (estereo). O roteiro de som e um .py com:
DUR, VOZ (segundo em que a narracao entra), MUSICA [(ini, fim, arquivo, ponto da musica, volume[, entrada, saida em s])], AMB [(ini, fim, efeito, volume)],
SONS [(t, efeito, volume, tom, lado -1..1)]; efeitos sinteticos: @grave (queda de subgrave), @ronco (terremoto, tom = duracao), @sobe (tensao que cresce ate t, tom = duracao), @incha (coisa crescendo, tom = duracao), @encolhe.
python3 som.py ROTEIRO.py NARRACAO.flac PASTA_BIB SAIDA.wav -> a voz nao e cortada nem acelerada; musica e ambiente abaixam embaixo dela."""
import sys, os, runpy, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
FS = 48000


def le(f, tom=1.0, ini=0.0, dur=None):
    fs = sf.info(f).samplerate; x, _ = sf.read(f, dtype="float32", always_2d=True, start=int(ini * fs), frames=-1 if dur is None else int((dur * tom + .1) * fs)); p = np.arange(0, len(x) - 1, tom * fs / FS)
    return np.stack([np.interp(p, np.arange(len(x)), x[:, k % x.shape[1]]) for k in (0, 1)], 1).astype(np.float32)


def filtro(x, tipo, hz): return sosfilt(butter(2, hz, tipo, fs=FS, output="sos"), x, axis=0).astype(np.float32)


def borda(x, a, b): a, b = max(1, int(a * FS)), max(1, int(b * FS)); x[:a] *= np.linspace(0, 1, min(a, len(x)))[:, None] if x.ndim > 1 else np.linspace(0, 1, min(a, len(x))); x[-b:] *= np.linspace(1, 0, min(b, len(x)))[:, None] if x.ndim > 1 else np.linspace(1, 0, min(b, len(x))); return x


def feito(q, d, R):
    if q == "@grave": u = np.arange(int(.9 * FS)) / FS; return np.tanh(1.8 * np.sin(2 * np.pi * (34 * u + 62 * (1 - np.exp(-u * 9)) / 9)) * np.exp(-u * 4.2)) * .8
    L = int(d * FS); u = np.arange(L) / L; r = R.standard_normal(L).astype(np.float32)
    if q == "@ronco": x = filtro(r, "low", 110); x /= abs(x).max(); y = filtro(R.standard_normal(L), "band", [180, 900]); y /= abs(y).max(); return borda((x + .35 * y * (.5 + .5 * np.sin(u * d * 23) ** 2)) * .8, .15, .25)
    if q == "@sobe": y = sum(np.sin(2 * np.pi * np.cumsum((110 * k) * 2 ** (u * 1.5)) / FS) / k for k in (1, 1.5, 2, 3)) * .2 + filtro(r, "band", [600, 4000]) * .25; return borda(y * u ** 2.2, .01, .02)
    if q == "@incha": f = 70 + 170 * u ** 1.6; y = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(u * d * 60))) / FS)); return borda(filtro(y.astype(np.float32), "low", 900) * .5 * np.sin(np.pi * u ** .8), .02, .04)
    if q == "@encolhe": f = 900 * 2 ** (-2.4 * u); return borda(np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(u * d * 90))) / FS) * .45 * (1 - u * .5), .01, .05)
    raise KeyError(q)


def mistura(c, voz, bib):
    n = int(c["DUR"] * FS); R = np.random.default_rng(3); v = np.zeros((n, 2), np.float32); a = le(voz); i = int(c["VOZ"] * FS); a = a[:n - i]; v[i:i + len(a)] = a; v *= .125 / np.sqrt((a[np.abs(a).max(1) > .02] ** 2).mean())
    e = np.convolve(np.abs(v).max(1), np.ones(9600) / 9600, "same"); fala = np.clip(e / .035, 0, 1)[:, None]; m = np.zeros((n, 2), np.float32); s = np.zeros((n, 2), np.float32)
    for x, y, f, p, k, *bo in c["MUSICA"]: b = le(f, 1.0, p, y - x)[:int((y - x) * FS)]; b *= .125 / np.sqrt((b ** 2).mean()) * k; j = int(x * FS); b = borda(b, *(bo or (.04, .12)))[:n - j]; m[j:j + len(b)] += b
    for x, y, q, k in c.get("AMB", []): b = le(f"{bib}/efeitos/{q}.ogg"); L = int((y - x) * FS); b = np.tile(b, (L // len(b) + 1, 1))[:L]; b *= .03 * k / np.sqrt((b ** 2).mean()); j = int(x * FS); b = borda(b, .05, .08)[:n - j]; s[j:j + len(b)] += b
    fx = np.zeros((n, 2), np.float32)
    for x, q, k, tom, lado in c["SONS"]:
        if q[0] == "@": b = feito(q, tom, R)[:, None].repeat(2, 1).astype(np.float32)
        else: b = le(f"{bib}/efeitos/{q}.ogg", tom); b = b / max(.05, np.abs(b).max()) * .6; b = borda(b, .001, min(.08, len(b) / FS / 4))
        b = b * k * np.array([min(1, 1 - lado), min(1, 1 + lado)], np.float32); j = int(x * FS)
        if j < 0: b = b[-j:]; j = 0
        b = b[:n - j]; fx[j:j + len(b)] += b
    eco = np.zeros_like(fx)                                    # um pouco de rua em volta dos efeitos
    for at, g in ((.031, .22), (.053, .17), (.089, .13), (.137, .09), (.211, .06)): d = int(at * FS); eco[d:] += fx[:-d, ::-1] * g
    meio = filtro(m, "band", [400, 3200]); m = m - meio * .45 * fala; w = v + m * (1 - .58 * fala) + s * (1 - .3 * fala) + (fx + filtro(eco, "low", 3500)) * (1 - .30 * fala)
    print("voz sobre musica %.1f dB" % (20 * np.log10(np.sqrt((v[fala[:, 0] > .9] ** 2).mean() / max(1e-9, ((m * (1 - .58 * fala))[fala[:, 0] > .9] ** 2).mean()))))); return borda(w, .002, .06)


if __name__ == "__main__":
    c = runpy.run_path(sys.argv[1]); w = mistura(c, sys.argv[2], sys.argv[3]); t = sys.argv[4] + ".tmp.wav"; sf.write(t, w * .5, FS, subtype="FLOAT")
    f = lambda x: subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", t, "-af", x, "-ar", "48000", "-c:a", "pcm_s24le", sys.argv[4]], capture_output=True, text=True, check=True).stderr
    f("volume=6dB,alimiter=limit=0.8:level=false:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=13"); os.remove(t); print("som pronto", sys.argv[4])
