"""Ritmo da narracao gravada: acelera sem mudar o tom e encurta as pausas, conforme perfis/narracao.json. Nao gasta creditos.

python ritmo.py episodios/clones [perfil]      le narracao/ritmo.json e narracao/originais/*.flac, escreve narracao/{plano}_0.flac
ritmo.json: [{"arquivo": "01", "plano": "a01", "quem": "narrador", "guardar": [[1.0, 0.6]]}]   guardar = pausa (segundo no original, duracao final)"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf


def encurtar(a, sr, teto, guardar):
    e = np.convolve(np.abs(a), np.ones(int(.02 * sr)) / int(.02 * sr), "same") > .010
    i = np.flatnonzero(e)
    a0, i = max(0, i[0] - int(.03 * sr)), i
    partes, ini = [], a0
    for k in np.flatnonzero(np.diff(i) > teto * sr):
        x, y = i[k], i[k + 1]
        alvo = next((d for t, d in guardar if x / sr - .15 <= t <= y / sr + .15), teto)
        tira = int((y - x) - alvo * sr)
        if tira <= 0:
            continue
        m = x + int(alvo * sr / 2)
        n = int(.006 * sr)
        p = a[ini:m].copy()
        p[-n:] *= np.linspace(1, 0, n)
        partes.append(p)
        ini = m + tira
        a[ini:ini + n] *= np.linspace(0, 1, n)
    partes.append(a[ini:min(len(a), i[-1] + int(.06 * sr))])
    return np.concatenate(partes)


def main():
    d, perfil = sys.argv[1] + "/narracao", sys.argv[2] if len(sys.argv) > 2 else "tiktok_facebook"
    p = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../perfis/narracao.json")))["perfis"][perfil]
    total = 0
    for q in json.load(open(d + "/ritmo.json")):
        v = q.get("velocidade", p["velocidade"][q["quem"]])
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{d}/originais/{q['arquivo']}.flac", "-af", f"rubberband=tempo={v}:pitchq=quality:formant=preserved:transients=smooth", "-ar", "48000", t + "/a.wav"], check=True)
            a, sr = sf.read(t + "/a.wav")
        a = encurtar(a, sr, p["pausa_maxima"], [(x / v, y) for x, y in q.get("guardar", [])])
        sf.write(f"{d}/{q['plano']}_0.flac", a, sr, subtype="PCM_16")
        total += len(a) / sr
        print(q["arquivo"], q["plano"], f"{len(a) / sr:.2f} s")
    print(f"total {total:.1f} s")


if __name__ == "__main__":
    main()
