"""Narracao: gera uma fala por vez com a Kokoro (Apache 2.0), da calor a voz e calcula o tempo de cada plano e de cada palavra.

python voz.py roteiro.json pasta modelo.onnx vozes.bin   ->  pasta/falas/*.wav, pasta/tempo.json"""
import hashlib
import json
import os
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter, resample_poly, sosfilt

SR = 48000
ANTES, ENTRE, DEPOIS = .10, .13, .20           # respiros curtos: sem enrolar


def filtro(x, tipo, f, ordem=2):
    return sosfilt(butter(ordem, f, tipo, fs=SR, output="sos"), x)


def tratar(a, sr, semitons):
    """Deixa a voz proxima e quente: um pouco mais aguda, graves limpos, presenca, compressao e um toque de sala."""
    k = 2 ** (semitons / 12)
    a = resample_poly(a, int(SR / 100), int(round(sr * k / 100)))
    a = filtro(a, "highpass", 75)
    a = a + .22 * filtro(a, "bandpass", (140, 320)) + .20 * filtro(a, "bandpass", (2600, 5200)) + .10 * filtro(a, "highpass", 8000)
    e = np.sqrt(filtro(a * a, "lowpass", 14, 1).clip(1e-9))
    a = a * (np.maximum(e, .012) / .10) ** -.38
    sala = np.zeros_like(a)
    for t, g in ((.011, .07), (.019, .05), (.031, .035), (.047, .02)):
        n = int(t * SR)
        sala[n:] += g * a[:-n]
    a = a + filtro(sala, "lowpass", 4500)
    return a / max(1e-6, np.abs(a).max()) * .80


def gravada(arq):
    """Voz gravada: so limpa o grave e iguala o volume. O timbre fica como veio."""
    a, sr = sf.read(arq)
    a = filtro(resample_poly(a.mean(1) if a.ndim > 1 else a, SR, sr) if sr != SR or a.ndim > 1 else a, "highpass", 70)
    e = np.sqrt(filtro(a * a, "lowpass", 14, 1).clip(1e-9))
    a = a * (np.maximum(e, .012) / .10) ** -.2
    return a / max(1e-6, np.abs(a).max()) * .80


def aparar(a, lim=.012):
    e = np.convolve(np.abs(a), np.ones(480) / 480, "same")
    i = np.flatnonzero(e > lim)
    return a[max(0, i[0] - 700):i[-1] + 2200] if len(i) else a


def palavras(k, texto, a):
    """Tempo de cada palavra: proporcional aos fonemas, encaixado nos trechos com som (as pausas ficam de fora)."""
    W = texto.split()
    peso = np.array([len(k.tokenizer.phonemize(w.strip(".,!?"), "pt-br").replace("ˈ", "").replace("ˌ", "")) + .6 for w in W], float)
    e = np.convolve(np.abs(a), np.ones(1200) / 1200, "same") > .02
    fala = np.cumsum(e) / max(1, e.sum())
    c = np.concatenate([[0], np.cumsum(peso) / peso.sum()])
    t = [float(np.searchsorted(fala, x)) / SR for x in c[:-1]] + [len(a) / SR]
    return [[w, round(t[i], 3), round(t[i + 1], 3)] for i, w in enumerate(W)]


def main():
    rot, pasta, modelo, vozes = json.load(open(sys.argv[1])), *sys.argv[2:5]
    os.makedirs(pasta + "/falas", exist_ok=True)
    k = None
    planos, total = [], 0
    for p in rot["planos"]:
        t, falas = ANTES, []
        for n, f in enumerate(p["falas"]):
            v = rot["vozes"][f["quem"]]
            gr = f"{os.path.dirname(os.path.abspath(sys.argv[1]))}/narracao/{p['id']}_{n}.flac"
            arq = f"{pasta}/falas/{p['id']}_{n}_{hashlib.sha1((open(gr, 'rb').read() if os.path.isfile(gr) else b'') + json.dumps([f, v, 4], sort_keys=True).encode()).hexdigest()[:8]}.wav"
            if not os.path.isfile(arq[:-4] + ".json"):
                k = k or Kokoro(modelo, vozes)
                if os.path.isfile(gr):
                    a = aparar(gravada(gr))
                else:
                    est = sum(np.float32(w) * k.get_voice_style(q) for q, w in v["mistura"].items())
                    a, sr = k.create(f["texto"], voice=est.astype(np.float32), speed=f.get("vel", 1.1) / 2 ** (v.get("tom", 0) / 12), lang="pt-br")
                    a = aparar(tratar(a, sr, v.get("tom", 0)))
                sf.write(arq, a.astype(np.float32), SR)
                json.dump(palavras(k, f["texto"], a), open(arq[:-4] + ".json", "w"), ensure_ascii=False)
            d = sf.info(arq).duration
            t += f.get("antes", 0 if n == 0 else ENTRE)
            falas.append(dict(arquivo=os.path.basename(arq), quem=f["quem"], t=round(t, 3), palavras=json.load(open(arq[:-4] + ".json"))))
            t += d
        q = round(max(t + DEPOIS + p.get("sobra", 0), p.get("minimo", 1.2)) * rot["fps"])
        planos.append(dict(id=p["id"], cena=p["cena"], quadros=q, inicio=total / rot["fps"], falas=falas))
        total += q
    json.dump(dict(fps=rot["fps"], total=total, planos=planos), open(pasta + "/tempo.json", "w"), ensure_ascii=False, indent=1)
    print(f"[ARKIDIA] {len(planos)} planos, {total / rot['fps']:.1f} s")


if __name__ == "__main__":
    main()
