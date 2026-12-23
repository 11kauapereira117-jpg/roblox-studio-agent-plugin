"""Narracao: gera uma fala por vez com a Kokoro (Apache 2.0), da calor a voz e calcula o tempo de cada plano e de cada palavra.

python voz.py roteiro.json pasta modelo.onnx vozes.bin   ->  pasta/falas/*.wav, pasta/tempo.json

O tempo de cada palavra e ouvido no proprio audio (alinhar.py) quando a pasta "ouvido" existe ao lado do modelo; sem ela, e estimado.
Plano com "junto": "palavra" nao tem fala propria: comeca no instante em que essa palavra e dita na fala do plano anterior."""
import hashlib
import json
import os
import sys

import numpy as np
import soundfile as sf
from alinhar import Ouvido, limpa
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


LINGUAS = {"pt": "pt-br", "en": "en-us"}


def palavras(k, texto, a, lingua="pt-br"):
    """Tempo de cada palavra: proporcional aos fonemas, encaixado nos trechos com som (as pausas ficam de fora)."""
    W = texto.split()
    peso = np.array([len(k.tokenizer.phonemize(w.strip(".,!?"), lingua).replace("ˈ", "").replace("ˌ", "")) + .6 for w in W], float)
    e = np.convolve(np.abs(a), np.ones(1200) / 1200, "same") > .02
    fala = np.cumsum(e) / max(1, e.sum())
    c = np.concatenate([[0], np.cumsum(peso) / peso.sum()])
    t = [float(np.searchsorted(fala, x)) / SR for x in c[:-1]] + [len(a) / SR]
    return [[w, round(t[i], 3), round(t[i + 1], 3)] for i, w in enumerate(W)]


def repartir(p, partes, falas, q, fps):
    """Divide os q quadros da fala entre o plano p e os planos "junto", cortando no comeco de cada palavra pedida."""
    ditas = [(limpa(w[0]), f["t"] + w[1]) for f in falas for w in f["palavras"]]
    cortes, i = [0], 0
    for x in partes:
        if x["junto"][0] == "#":                                                            # corte da direcao automatica: pelo numero da palavra
            j = int(x["junto"][1:])
            cortes.append(max(cortes[-1] + 11, round((ditas[j][1] - .04) * fps)))
            i = j + 1
            continue
        j = next((j for j in range(i, len(ditas)) if ditas[j][0] == limpa(x["junto"])), None)
        if j is None:
            raise SystemExit(f"plano {x['id']}: a palavra {x['junto']!r} nao esta na fala")
        cortes.append(round((ditas[j][1] - .04 + x.get("atraso", 0)) * fps))                # o corte chega um quadro antes do som
        i = j + 1
    cortes.append(q)
    for n in range(len(cortes) - 2, 0, -1):
        if partes[n - 1]["junto"][0] == "#":
            cortes[n] = min(cortes[n], cortes[n + 1] - 11)
    r = [b - a for a, b in zip(cortes, cortes[1:])]
    if min(r) < 8:
        raise SystemExit(f"plano {p['id']}: corte curto demais {r}")
    return r


def labios(rot, planos, pasta):
    """Plano com "fala": NOME ganha a abertura da boca medida no audio, 15 vezes por segundo."""
    quem, trilho = {p["id"]: p["fala"] for p in rot["planos"] if "fala" in p}, []
    for q in planos:
        trilho += [(q["inicio"] + f["t"], pasta + "/falas/" + f["arquivo"]) for f in q["falas"]]
        if q["id"] not in quem:
            continue
        ini, arq = trilho[-1]                                       # a fala em curso comecou neste plano ou num anterior
        a = sf.read(arq)[0]
        e = np.sqrt(np.convolve(a * a, np.ones(2400) / 2400, "same"))
        n, v = int(q["quadros"] / rot["fps"] * 15) + 2, []
        for i in range(n):
            j = int((q["inicio"] + i / 15 - ini) * SR)
            v.append(float(e[j]) if 0 <= j < len(e) else 0)
        q["labios"] = {quem[q["id"]]: [round(min(1, max(0, (x - .02) / .19)) ** .75, 2) for x in v]}


def main():
    rot, pasta, modelo, vozes = json.load(open(sys.argv[1])), *sys.argv[2:5]
    os.makedirs(pasta + "/falas", exist_ok=True)
    k = None
    planos, total, ouvido, certas = [], 0, None, []
    lingua = LINGUAS[rot.get("idioma", "pt")]
    pa = os.path.join(os.path.dirname(os.path.abspath(modelo)), "ouvido")
    pa = pa if os.path.isfile(pa + "/tokens.txt") else None
    for i, p in enumerate(rot["planos"]):
        if "junto" in p:
            continue
        t, falas = ANTES, []
        for n, f in enumerate(p["falas"]):
            v = rot["vozes"][f["quem"]]
            gr = f"{os.path.dirname(os.path.abspath(sys.argv[1]))}/narracao/{p['id']}_{n}.flac"
            arq = f"{pasta}/falas/{p['id']}_{n}_{hashlib.sha1((open(gr, 'rb').read() if os.path.isfile(gr) else b'') + json.dumps([f, v, 5 if pa else 4, *([lingua] if lingua != "pt-br" else [])], sort_keys=True).encode()).hexdigest()[:8]}.wav"
            if not os.path.isfile(arq[:-4] + ".json"):
                k = k or Kokoro(modelo, vozes)
                if os.path.isfile(gr):
                    a = aparar(gravada(gr))
                else:
                    est = sum(np.float32(w) * k.get_voice_style(q) for q, w in v["mistura"].items())
                    a, sr = k.create(f["texto"], voice=est.astype(np.float32), speed=f.get("vel", 1.1) / 2 ** (v.get("tom", 0) / 12), lang=lingua)
                    a = aparar(tratar(a, sr, v.get("tom", 0)))
                sf.write(arq, a.astype(np.float32), SR)
                if pa:
                    ouvido = ouvido or Ouvido(pa)
                    ws, c = ouvido.alinhar(f["texto"], a, SR)
                    certas.append(c)
                    if c < .6:
                        print(f"[ARKIDIA] aviso: plano {p['id']}, so {c:.0%} da fala reconhecida; tempo das palavras estimado")
                if not pa or c < .6:
                    k = k or Kokoro(modelo, vozes)
                    ws = palavras(k, f["texto"], a, lingua)
                json.dump(ws, open(arq[:-4] + ".json", "w"), ensure_ascii=False)
            d = sf.info(arq).duration
            t += f.get("antes", 0 if n == 0 else ENTRE)
            falas.append(dict(arquivo=os.path.basename(arq), quem=f["quem"], t=round(t, 3), palavras=json.load(open(arq[:-4] + ".json"))))
            t += d
        q = round(max(t + DEPOIS + p.get("sobra", 0), p.get("minimo", 1.2)) * rot["fps"])
        partes = []
        for x in rot["planos"][i + 1:]:
            if "junto" not in x:
                break
            partes.append(x)
        for x, n in zip([p, *partes], repartir(p, partes, falas, q, rot["fps"])):
            planos.append(dict(id=x["id"], cena=x["cena"], quadros=n, inicio=total / rot["fps"], falas=falas if x is p else []))
            total += n
    labios(rot, planos, pasta)
    json.dump(dict(fps=rot["fps"], total=total, planos=planos), open(pasta + "/tempo.json", "w"), ensure_ascii=False, indent=1)
    print(f"[ARKIDIA] {len(planos)} planos, {total / rot['fps']:.1f} s" + (f", palavras confirmadas no audio: {np.mean(certas):.0%}" if certas else ""))


if __name__ == "__main__":
    main()
