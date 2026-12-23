"""Troca a voz de um episodio ja renderizado sem mexer na imagem: encaixa uma gravacao unica no tempo dos planos prontos.

python encaixar.py gravacao.wav roteiro.json OBRA PASTA_OUVIDO     le OBRA/tempo.json, grava OBRA/falas/*.wav e o tempo.json novo (mesmos quadros)
Cada fala e cortada nas pausas naturais; cada pedaco e posto onde a palavra do corte ("junto") coincide com o corte. A fala so acelera
quando nao cabe no plano, no maximo MAX, e nunca e esticada. No fim mostra o desvio de cada corte."""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from alinhar import Ouvido, limpa
from voz import SR, gravada

MAX, RESPIRO, FIM = 1.12, .07, .06


def ritmo(x, r):
    if abs(r - 1) < .004:
        return x
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + "/a.wav", x, SR)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", d + "/a.wav", "-af", f"rubberband=tempo={r}:formant=preserved:pitchq=quality", d + "/b.wav"], check=True)
        return sf.read(d + "/b.wav")[0]


def trechos(a, minimo=.10):
    """Trechos com voz (inicio, fim) em segundos."""
    e = np.sqrt(np.convolve(a * a, np.ones(960) / 960, "same"))[::480] > .014
    r, ini = [], None
    for i, v in enumerate([*e, False]):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            if r and (ini - r[-1][1]) / 100 < minimo:
                r[-1][1] = i
            else:
                r.append([ini, i])
            ini = None
    return [(max(0, x / 100 - .03), y / 100 + .05) for x, y in r if y - x > 5]


def main():
    arq, rr, obra, po = sys.argv[1:5]
    rot, tempo, a = json.load(open(rr)), json.load(open(obra + "/tempo.json")), gravada(arq)
    P, T, fps = {p["id"]: p for p in rot["planos"]}, tempo["planos"], tempo["fps"]
    ws, certo = Ouvido(po).alinhar(" ".join(f["texto"] for p in rot["planos"] for f in p["falas"]), a, SR)
    print(f"palavras reconhecidas: {certo:.0%}")
    tr, k, os_ = trechos(a), 0, os.makedirs(obra + "/falas", exist_ok=True)
    donos = [[] for _ in tr]                                           # palavra -> trecho de voz em que ela comeca
    for i, w in enumerate(ws):
        m = w[1] + min(.12, (w[2] - w[1]) / 2)
        donos[min(range(len(tr)), key=lambda j: 0 if tr[j][0] <= m <= tr[j][1] else min(abs(tr[j][0] - m), abs(tr[j][1] - m)))].append(i)
    acabou = 0
    for n, q in enumerate(T):
        if not P[q["id"]]["falas"]:
            continue
        f = P[q["id"]]["falas"][0]
        fim = next((x["inicio"] for x in T[n + 1:] if P[x["id"]]["falas"]), tempo["total"] / fps)
        nw = len(f["texto"].split())
        idx = range(k, k + nw)
        k += nw
        ped = [(tr[j], [i for i in d if i in idx]) for j, d in enumerate(donos) if any(i in idx for i in d)]
        for j, (_, d) in enumerate(ped):                                # um trecho nunca pertence a duas falas
            assert d == donos[tr.index(ped[j][0])], (q["id"], [ws[i][0] for i in donos[tr.index(ped[j][0])]])
        alvo, c = {}, idx[0]                                           # indice da palavra -> instante do corte
        for x in T[n + 1:]:
            if P[x["id"]]["falas"]:
                break
            c = next(i for i in range(c, idx[-1] + 1) if limpa(ws[i][0]) == limpa(P[x["id"]]["junto"])) if P[x["id"]].get("junto") else c
            alvo[c] = x["inicio"] + .04
            c += 1
        for cedo in (0, min(.38, max(0, q["inicio"] - acabou - .15))):    # palavra atrasada para o corte: a voz entra antes da imagem, no silencio anterior
            L, base = [y - x for (x, y), _ in ped], q["inicio"] - cedo
            ini = base + .04
            cabe = fim - FIM - ini - RESPIRO * (len(ped) - 1)
            r = min(MAX, max(1, sum(L) / cabe))
            L = [v / r for v in L]
            quer = []
            for ((x, _), d), v in zip(ped, L):
                z = [t - (ws[i][1] - x) / r for i, t in alvo.items() if i in d]
                quer.append(sum(z) / len(z) if z else None)
            pos, t = [], ini                                                # em ordem, respeitando o espaco dos que vem depois
            for j, v in enumerate(L):
                resto = sum(L[j:]) + RESPIRO * (len(L) - 1 - j)
                natural = t if j == 0 else pos[-1] + L[j - 1] + min(.30, ped[j][0][0] - ped[j - 1][0][1])
                pos.append(min(max(quer[j] if quer[j] is not None else natural, t), max(t, fim - FIM - resto)))
                t = pos[-1] + v + RESPIRO
            atraso = max([0, *[p0 + (ws[i][1] - x) / r - t for ((x, _), d), p0 in zip(ped, pos) for i, t in alvo.items() if i in d]])
            if atraso < .3:
                break
        acabou = pos[-1] + L[-1]
        som, pal = np.zeros(int((pos[-1] + L[-1] - base + .1) * SR)), []
        for ((x, y), d), p0 in zip(ped, pos):
            s = ritmo(a[int(x * SR):int(y * SR)].copy(), r)
            g = 480
            s[:g] *= np.linspace(0, 1, g)
            s[-g:] *= np.linspace(1, 0, g)
            i0 = int((p0 - base) * SR)
            s = s[:len(som) - i0]
            som[i0:i0 + len(s)] += s
            pal += [[ws[i][0], round(p0 - base + max(0, ws[i][1] - x) / r, 3), round(p0 - base + (min(ws[i][2], y) - x) / r, 3)] for i in d]
        nome = f"{q['id']}_encaixada.wav"
        sf.write(f"{obra}/falas/{nome}", som.astype(np.float32), SR)
        q["falas"] = [dict(arquivo=nome, quem=f["quem"], t=round(-cedo, 3), palavras=pal)]
        dv = [round(base + pal[i - idx[0]][1] - t, 2) for i, t in alvo.items()]
        print(q["id"], f"ritmo {r:.2f} sobra {fim - pos[-1] - L[-1]:+.2f} pedacos {len(ped)} desvio dos cortes", dv)
    json.dump(tempo, open(obra + "/tempo.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
