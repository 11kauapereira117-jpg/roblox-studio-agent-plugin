"""Perfil ARKIDIA HORROR (curtos 3D): narracao pronta + quadros -> MP4 1080x1920 com legenda amarela, efeitos e trilha CC0.

python horror.py PASTA_DOS_QUADROS(%05d.jpg) narracao.wav pistas.json saida.mp4 [--ate segundos] [--tela 1080x1920]
pistas.json: {"legendas": [[inicio, fim, "TEXTO com *destaque*"]], "sons": [[segundo, nome, volume, pan]], "musica": [[inicio, fim, clima, volume]], "fala_ate": segundo}"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acervo  # noqa: E402
import montar  # noqa: E402

SR = 48000
RND = np.random.default_rng(11)
FONTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fontes")


def fil(x, tipo, f, o=2):
    return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x)


def T(d):
    return np.arange(int(d * SR)) / SR


def tres_batidas():
    """O sinal secreto. Sempre este som, em qualquer cena: e a assinatura do episodio."""
    r = np.random.default_rng(3)
    x = np.zeros(int(1.5 * SR))
    for i in range(3):
        t = T(.25)
        g = np.sin(2 * np.pi * (92 + 60 * np.exp(-t * 55)) * t) * np.exp(-t * 24) + .5 * sosfilt(butter(2, (300, 1600), "bandpass", fs=SR, output="sos"), r.standard_normal(len(t))) * np.exp(-t * 65)
        a = int(.36 * i * SR)
        x[a:a + len(t)] += g
    return montar.sala(x, .8, .28)


def rugido(d=1.3, tom=62):
    """Bicho grande: garganta grave que treme, com sopro."""
    t = T(d)
    f = tom * (1 + .5 * np.exp(-t * 5)) * (1 + .06 * np.sin(2 * np.pi * 23 * t))
    s = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(3 * (np.sin(s) + .6 * np.sin(2.02 * s) + .45 * np.sin(3.1 * s))) * (.65 + .35 * np.sin(2 * np.pi * 27 * t))
    x = fil(x, "bandpass", (70, 1400)) + .5 * fil(RND.standard_normal(len(t)), "bandpass", (300, 2200)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t))
    return montar.sala(x * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .5) ** 1.5, .7, .2)


def impacto(d=1.6):
    t = T(d)
    x = np.tanh(2.6 * np.sin(2 * np.pi * np.cumsum(36 + 90 * np.exp(-t * 16)) / SR) * np.exp(-t * 3.2)) + .7 * fil(RND.standard_normal(len(t)), "lowpass", 1800) * np.exp(-t * 16)
    return montar.sala(x, .9, .2)


def coracao(d=2):
    x = np.zeros(int(d * SR))
    for b in np.arange(0, d - .5, .72):
        for a, g in ((0, 1), (.2, .7)):
            t = T(.2)
            i = int((b + a) * SR)
            x[i:i + len(t)] += g * np.sin(2 * np.pi * 52 * t) * np.exp(-t * 20)
    return x


def toc():
    """As tres batidas em destaque: madeira oca, corpo grave e estalo seco, com a sala respondendo."""
    x = np.zeros(int(2.4 * SR))
    for i in range(3):
        t = T(.45)
        g = np.sin(2 * np.pi * (88 + 70 * np.exp(-t * 60)) * t) * np.exp(-t * 15) + .55 * np.sin(2 * np.pi * 246 * t) * np.exp(-t * 30) + .30 * np.sin(2 * np.pi * 610 * t) * np.exp(-t * 60)
        a = int(.36 * i * SR)
        x[a:a + len(t)] += g * (1.15 if i == 2 else 1)
    return montar.sala(x, .9, .22)


def bicho(d=1.2, tom=58):
    """Rugido so com garganta, sem o sopro que soava como chiado."""
    t = T(d)
    s = 2 * np.pi * np.cumsum(tom * (1 + .5 * np.exp(-t * 5)) * (1 + .05 * np.sin(2 * np.pi * 19 * t))) / SR
    x = np.tanh(2.4 * (np.sin(s) + .6 * np.sin(2.02 * s) + .45 * np.sin(3.1 * s))) * (.72 + .28 * np.sin(2 * np.pi * 23 * t))
    return fil(x, "bandpass", (60, 900)) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .5) ** 1.5


def range_porta(d=2.0):
    """Dobradica velha: trancos graves cada vez mais espacados."""
    t = T(d)
    f = 150 + 60 * np.sin(2 * np.pi * .4 * t)
    x = np.tanh(3 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(16 - 5 * t / d) / SR)) ** 9) * np.sin(2 * np.pi * np.cumsum(f * 2.6) / SR)
    return fil(x, "bandpass", (180, 1800)) * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .4)


def grave(d=3.2):
    t = T(d)
    return (np.sin(2 * np.pi * 41 * t) + .6 * np.sin(2 * np.pi * 43.5 * t) + .3 * np.sin(2 * np.pi * 82 * t)) * np.sin(np.pi * t / d) ** 2


PROPRIOS = {"toc": toc, "bicho": bicho, "bicho_baixo": lambda: bicho(1.0, 46), "range_porta": range_porta, "grave": grave, "tres_batidas": tres_batidas, "rugido": rugido, "rosnado": lambda: rugido(.9, 48), "impacto": impacto, "coracao": coracao}


def est(x):
    return np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x


def som(nome):
    if nome in PROPRIOS:
        return est(PROPRIOS[nome]())
    return est(acervo.gravado(nome)(4))


def mixar(narr, P, d):
    n = int(d * SR)
    x, sr = sf.read(narr)
    x = x if x.ndim == 1 else x.mean(1)
    v = resample_poly(x, SR // 300, sr // 300)[:n]                      # so muda a amostragem: mesma voz, mesmo ritmo, mesmas pausas
    v = np.pad(v, (0, n - len(v)))
    v /= np.abs(v).max() / .80
    if "fala_ate" in P:
        a, k = int(P["fala_ate"] * SR), int(.05 * SR)
        v[a:a + k] *= np.linspace(1, 0, len(v[a:a + k]))
        v[a + k:] = 0
    env = sosfilt(butter(1, 5, "lowpass", fs=SR, output="sos"), np.abs(v))
    abaixa = 1 - .55 * np.clip(env / .10, 0, 1)                         # musica e efeitos cedem a voz
    m, e = np.zeros((n, 2)), np.zeros((n, 2))
    for a, b, clima, g in P.get("musica", []):
        i, q = int(a * SR), int((min(b, d) - a) * SR)
        y = est(acervo.musica(clima, b - a + 1))[:q]
        k = min(len(y) // 2, int(.5 * SR))
        y = y / max(1e-6, np.abs(y).max())
        y[:k] *= np.linspace(0, 1, k)[:, None]
        y[-k:] *= np.linspace(1, 0, k)[:, None]
        if "nivel" in P:                                                # curva de intensidade da trilha: [[segundo, multiplicador], ...]
            y = y * np.interp(a + np.arange(len(y)) / SR, *zip(*P["nivel"]))[:, None]
        m[i:i + len(y)] += y * g
    for a, nome, g, pan in P.get("sons", []):
        i, y = int(a * SR), som(nome)
        y = (y / max(1e-6, np.abs(y).max()) * g * np.array([min(1, 2 - 2 * pan), min(1, 2 * pan)]))[:max(0, n - i)]
        e[i:i + len(y)] += y
    if P.get("limpo"):                                                  # nada de sopro agudo atras da voz: trilha e efeitos sem o topo
        m, e = (sosfilt(butter(4, q, "lowpass", fs=SR, output="sos"), x, axis=0) for x, q in ((m, 3500), (e, 5500)))
    t = est(v) + m * abaixa[:, None] + e * (1 - .4 * (1 - abaixa[:, None]) / .55)
    t = np.tanh(t * 1.05) / np.tanh(1.05)
    return t, v, m * abaixa[:, None] + e


def volume_final(wav, P):
    """limpo: ganho fixo no video inteiro (o volume automatico levantava o fundo nas pausas) e um teto para os picos."""
    if not P.get("limpo"):
        return "loudnorm=I=-14:TP=-1.2:LRA=9"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return f"volume={-14.0 - float(json.loads(r[r.rindex('{'):])['input_i']):.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=disabled"


def ass(P, w, h, arq):
    """Amarela, grossa, contorno preto; a palavra em *asteriscos* sai branca e maior. Centro em 66% da altura: livre dos botoes e da descricao."""
    k = h / 1920
    s = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
    o = [f"[Script Info]\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment\n"
         f"Style: L,{P.get('fonte', 'Anton')},{150 * k:.0f},&H0000E1FF,&H00000000,&H90000000,0,1,{11 * k:.1f},{4 * k:.1f},5\n\n[Events]\nFormat: Layer, Start, End, Style, Text"]
    for a, b, t, *y in P["legendas"]:                                 # 4o item: altura propria, para nao cobrir um rosto
        p = t.split("*")
        t = "".join(q if i % 2 == 0 else "{\\c&HFFFFFF&\\fscx118\\fscy118}" + q + "{\\c&H00E1FF&\\fscx100\\fscy100}" for i, q in enumerate(p))
        o.append(f"Dialogue: 0,{s(a)},{s(b)},L,{{\\pos({w / 2:.0f},{(y[0] if y else P.get('altura', .66)) * h:.0f})\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}}" + t.replace("|", "\\N"))
    open(arq, "w").write("\n".join(o) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for x in ("quadros", "narracao", "pistas", "saida"):
        ap.add_argument(x)
    ap.add_argument("--ate", type=float)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--tela", default="1080x1920")
    a = ap.parse_args()
    P, n = json.load(open(a.pistas)), len([x for x in os.listdir(a.quadros) if x.endswith(".jpg")])
    d = n / a.fps
    if a.ate and abs(d - a.ate) > .02:
        raise SystemExit(f"faltam quadros: {n} para {a.ate} s")
    t, voz, resto = mixar(a.narracao, P, d)
    sf.write(a.saida + ".wav", t, SR)
    w, h = map(int, a.tela.split("x"))
    ass(P, w, h, a.saida + ".ass")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(a.fps), "-i", a.quadros + "/%05d.jpg", "-i", a.saida + ".wav",
                    "-vf", f"scale={w}:{h}:flags=lanczos,unsharp=5:5:0.45,ass={a.saida}.ass:fontsdir={FONTES},format=yuv420p", "-af", volume_final(a.saida + ".wav", P), "-ar", "48000",
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(P.get("crf", 18)), "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-metadata:s:a:0", "language=por", "-movflags", "+faststart", "-t", f"{d:.3f}", a.saida], check=True)
    fala = np.abs(voz) > .05
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    print(f"{n} quadros, {d:.2f} s; durante a fala a voz esta {db(voz[fala]) - db(resto.mean(1)[fala]):.1f} dB acima do resto")
    os.remove(a.saida + ".wav"), os.remove(a.saida + ".ass")
