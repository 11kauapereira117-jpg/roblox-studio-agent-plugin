"""Som de um mundo 3D: pistas.json -> trilha.wav (48 kHz, -14 LUFS, sem chiado: nenhum ruido acima de 200 Hz e sem compressor dinamico).
python som.py pistas.json saida.wav [narracao.wav]
{"dura": s, "musica": [arquivo, comeco, volume], "rolar": [ini, fim, volume], "sons": [[t, nome, volume, pan -1..1, tom]]}"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample
B = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "som"); SR = 48000


def abrir(p):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).reshape(-1, 2).astype(float)


def main(pistas, saida, narra=None):
    c = json.load(open(pistas)); n = int(c["dura"] * SR); efe = np.zeros((n, 2)); r = np.random.default_rng(4)
    a, b, v = c["rolar"]; i, j = int(a * SR), int(b * SR); t = np.arange(j - i) / SR
    g = sosfilt(butter(4, (38, 170), "bandpass", fs=SR, output="sos"), r.standard_normal(j - i)); g *= v / np.abs(g).max() * (.6 + .4 * np.abs(np.sin(t * 3.95))) * np.clip((t[-1] - t) / .3, 0, 1) * np.clip(t / .05, 0, 1)
    efe[i:j] += g[:, None]
    for t0, nome, vol, pan, tom in c["sons"]:
        x = abrir(f"{B}/efeitos/{nome}.ogg"); x = resample(x, int(len(x) / tom)); x *= vol / max(1e-6, np.abs(x).max()); k = int(t0 * SR); m = min(len(x), n - k)
        efe[k:k + m] += x[:m] * [min(1, 1 - pan), min(1, 1 + pan)]
    m = abrir(f"{B}/musica/{c['musica'][0]}.ogg")[int(c["musica"][1] * SR):][:n]; m = np.pad(m, ((0, n - len(m)), (0, 0))) * c["musica"][2]
    if narra:
        f = abrir(narra)[:n]; f = np.pad(f, ((0, n - len(f)), (0, 0))); e = sosfilt(butter(1, 4, fs=SR, output="sos"), np.abs(f).mean(1)); m *= (1 - .55 * np.clip(e / .05, 0, 1))[:, None]; m += f
    x = m + efe; q = int(.35 * SR); x[-q:] *= np.linspace(1, 0, q)[:, None]; sf.write(saida + ".cru.wav", x * .5, SR, subtype="PCM_24")
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", saida + ".cru.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    ganho = -14 - float(o.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", saida + ".cru.wav", "-af", f"volume={ganho}dB,alimiter=limit=0.84:level=false", saida], check=True); os.remove(saida + ".cru.wav")


main(*sys.argv[1:])
