"""Vigia da V1.2: le o relatorio do palco (--vigia ARQ) e, se houver, o video; aponta os defeitos que ja aconteceram antes, com o segundo exato.
python3 confere.py VIGIA.json [VIDEO.mp4] [--legenda .62-.74]     sai com codigo 1 se houver defeito grave"""
import json, subprocess, sys


def trechos(L, passo=1 / 30, folga=.12):
    o = []
    for t in L:
        if o and t - o[-1][1] <= passo + folga: o[-1][1] = t
        else: o.append([t, t])
    return [f"{a:.2f}-{b:.2f}s" for a, b in o if b - a >= .06]


def gente(R, faixa=(.60, .74)):
    D = {k: {} for k in ("cabeca cortada", "pequeno demais na tela", "rosto tapado", "pe dentro do chao", "congelado", "legenda sobre o rosto", "mao nao encostou")}
    for q in R:
        for g in q["gente"]:
            put = lambda k: D[k].setdefault(g["quem"], []).append(q["t"])
            if g["pe"] < .062 - .035: put("pe dentro do chao")
            if g.get("falta", 0) > .10: put("mao nao encostou")
            if not g["foco"]: continue
            r = g["tam"] / 2
            if g["y"] - r < -.01 or g["y"] + r > 1.02 or g["x"] < .06 or g["x"] > .94: put("cabeca cortada")
            if g["tam"] < .055: put("pequeno demais na tela")
            if g["tapa"]: put("rosto tapado")
            if 0 <= g["mexe"] < .012: put("congelado")
            if g["tam"] < .40 and g["y"] - r * .5 < faixa[1] and g["y"] + r * .5 > faixa[0]: put("legenda sobre o rosto")
    return {k: {p: x for p, L in v.items() if (x := trechos(L))} for k, v in D.items()}


def imagem(mp4):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-vf", "blackdetect=d=.08:pix_th=.06,freezedetect=n=-62dB:d=.25", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    y = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=54:96", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout; n = len(y) // 5184; med = sorted(y[:n * 5184:7])
    return {"tela preta": r.count("black_start"), "imagem parada": r.count("freeze_start"), "quadros": n, "luz p5/p50/p95": [round(med[int(len(med) * p)] / 255, 2) for p in (.05, .5, .95)]}


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; fx = tuple(map(float, sys.argv[sys.argv.index("--legenda") + 1].split("-"))) if "--legenda" in sys.argv else (.60, .74)
    r = gente(json.load(open(a[0])), fx); ruim = 0
    for k, v in r.items(): print(f"{'ok  ' if not v else 'VER ' } {k:26s}", v or ""); ruim += bool(v) and k != "legenda sobre o rosto"
    if len(a) > 1 and a[1].endswith(".mp4"): m = imagem(a[1]); print("     ", m); ruim += m["tela preta"] + m["imagem parada"]
    sys.exit(ruim > 0)
