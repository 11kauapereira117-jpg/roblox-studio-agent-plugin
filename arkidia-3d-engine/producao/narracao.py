"""Corta uma narracao gravada (um audio so, na ordem do roteiro) numa fala por arquivo, para a voz.py usar no lugar da sintetica.

python narracao.py audio roteiro.json [so_quem,...]   ->  <pasta do roteiro>/narracao/<plano>_<n>.flac

Escolhe os cortes nas pausas: cada fala deve durar o que o tamanho do texto pede, e pausas longas valem mais. Confira o resultado ouvindo
(ou com reconhecimento de voz): se a gravacao pulou ou repetiu frases, limpe o audio antes."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

SR, P = 48000, 480                             # passos de 10 ms


def ler(arq):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(b, np.float32)


def pausas(a):
    """(inicio, fim) em passos de cada trecho sem voz, com o limiar tirado da propria gravacao."""
    n = len(a) // P
    e = np.sqrt((a[:n * P].reshape(n, P) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(np.convolve(e, np.ones(3) / 3, "same"))
    piso, voz = np.percentile(db, 5), np.percentile(db, 90)
    calmo = db < max(voz - 32, min(piso + 8, voz - 18))
    b = np.flatnonzero(np.diff(np.concatenate([[0], calmo.astype(int), [0]])))
    return [(i, f) for i, f in zip(b[::2], b[1::2]) if f - i >= 4], n


def alinhar(pesos, fim_frase, sil, n):
    ini = sil[0][1] if sil and sil[0][0] == 0 else 0
    fim = sil[-1][0] if sil and sil[-1][1] >= n else n
    C = [(ini, ini)] + [s for s in sil if s[0] > ini and s[1] < fim] + [(fim, fim)]
    mudo = np.concatenate([[0], np.cumsum([f - i for i, f in C])])
    ritmo = (fim - ini - mudo[-1]) / sum(pesos)                   # passos de voz por unidade de texto
    K, M = len(pesos), len(C)
    if M - 1 < K:
        raise SystemExit(f"So achei {M - 2} pausas para {K} falas: a gravacao precisa de pausas entre as frases.")
    custo, de = np.full((K + 1, M), np.inf), np.zeros((K + 1, M), int)
    custo[0, 0] = 0
    for k in range(1, K + 1):
        quer = pesos[k - 1] * ritmo
        for j in range(k, M):
            pausa = (C[j][1] - C[j][0]) / 100
            premio = min(pausa, .6) * (3. if fim_frase[k - 1] else 1.)
            for i in range(k - 1, j):
                if custo[k - 1, i] == np.inf:
                    continue
                fala = C[j][0] - C[i][1] - (mudo[j] - mudo[i + 1])
                if fala <= 0:
                    continue
                c = custo[k - 1, i] + 4 * np.log(fala / quer) ** 2 - premio
                if c < custo[k, j]:
                    custo[k, j], de[k, j] = c, i
    j, r = M - 1, []
    for k in range(K, 0, -1):
        i = de[k, j]
        r.append((C[i][1], C[j][0]))
        j = i
    return r[::-1]


def main():
    arq, roteiro = sys.argv[1:3]
    rot = json.load(open(roteiro))
    quem = sys.argv[3].split(",") if len(sys.argv) > 3 else [v for v in rot["vozes"] if rot["vozes"][v].get("efeito") != "coro"]
    falas = [(f"{p['id']}_{n}", f["texto"]) for p in rot["planos"] for n, f in enumerate(p["falas"]) if f["quem"] in quem]
    a = ler(arq)
    sil, n = pausas(a)
    cortes = alinhar([len(t.replace(" ", "")) + 1.5 for _, t in falas], [t[-1] in ".?!:" for _, t in falas], sil, n)
    destino = os.path.join(os.path.dirname(os.path.abspath(roteiro)), "narracao")
    os.makedirs(destino, exist_ok=True)
    for (nome, texto), (i, f) in zip(falas, cortes):
        x = a[max(0, i * P - 1400):f * P + 2400].copy()
        g = min(480, len(x) // 4)
        x[:g] *= np.linspace(0, 1, g)
        x[-g:] *= np.linspace(1, 0, g)
        sf.write(f"{destino}/{nome}.flac", x, SR)
        print(f"{nome}\t{i / 100:.2f}\t{f / 100:.2f}\t{texto}")


if __name__ == "__main__":
    main()
