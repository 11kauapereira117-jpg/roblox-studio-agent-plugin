"""Narracao pronta num arquivo so: corta nos inicios dos planos, sem mexer em ritmo, pausa ou timbre. Quem usa: roteiro com "narracao_inteira".

O roteiro traz "narracao_inteira": {"audio": arquivo, "palavras": arquivo [[palavra, inicio, fim], ...]} e cada plano traz "em": segundo do audio em que comeca."""
import json
import os

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 48000


def preparar(rot, ep, pasta):
    n, fps = rot["narracao_inteira"], rot["fps"]
    a, sr = sf.read(os.path.join(ep, n["audio"]))
    a = resample_poly(a, SR // 1000, sr // 1000) if sr != SR else a
    a = np.tanh(a * (.17 / np.sqrt((a[np.abs(a) > .02] ** 2).mean())))          # um ganho so para o episodio inteiro
    W = json.load(open(os.path.join(ep, n["palavras"])))
    os.makedirs(pasta + "/falas", exist_ok=True)
    P = rot["planos"]
    q = [round(p["em"] * fps) for p in P] + [round((len(a) / SR + n.get("sobra", 0)) * fps)]
    q[0], r = 0, []
    for p, i, f in zip(P, q, q[1:]):
        if f - i < 8:
            raise SystemExit(f"plano {p['id']}: curto demais ({f - i} quadros)")
        t0, t1 = i / fps, f / fps
        ws = [[w, round(x - t0, 3), round(min(y, t1) - t0, 3)] for w, x, y in W if t0 - .02 <= x < t1 - .02]
        x = a[round(t0 * SR):round(t1 * SR)]
        arq = f"{p['id']}_inteira.wav"
        sf.write(f"{pasta}/falas/{arq}", x.astype(np.float32), SR, subtype="FLOAT")
        r.append(dict(id=p["id"], cena=p["cena"], quadros=f - i, inicio=t0, falas=[dict(arquivo=arq, quem="narrador", t=0, pronta=True, palavras=ws)] if ws else []))
    json.dump(dict(fps=fps, total=q[-1], planos=r), open(pasta + "/tempo.json", "w"), ensure_ascii=False, indent=1)
    print(f"[ARKIDIA] narracao inteira: {len(P)} planos, {q[-1] / fps:.1f} s, {sum(len(x['falas'][0]['palavras']) for x in r if x['falas'])} de {len(W)} palavras")
