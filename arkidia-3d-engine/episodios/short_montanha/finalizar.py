"""Som, legendas dinamicas e MP4 da abertura. Reaproveita os efeitos de producao/montar.py e som_jovem.py.
python finalizar.py VIDEO_SEM_SOM narracao1.wav narracao2.wav PASTA_DO_OUVIDO saida.mp4"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

A = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [A, A + "/../../producao"]
import montar as M  # noqa: E402
import gerar as G  # noqa: E402
from alinhar import Ouvido  # noqa: E402
from ritmo import encurtar  # noqa: E402

video, n1, n2, ouvido, saida = sys.argv[1:]
SR, D = 48000, G.CORTES[-1]
N = int(D * SR)
F = {k: np.zeros((N + 4 * SR, 2)) for k in ("narracao", "musica", "efeitos")}
OLHOS = 6.02                                                              # a palavra "olhos" cai quando a palpebra termina de subir


def por(f, x, t, g=1.0, pan=0.0):
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    i = int(t * SR)
    x = x[:len(F[f]) - i]
    F[f][i:i + len(x)] += x * g * np.array([1 - max(0, pan), 1 + min(0, pan)])


def ler(a):
    x, sr = sf.read(a)
    if sr != SR:
        x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    x = encurtar(x.copy(), SR, .17, [])
    return np.tanh(x * (.17 / np.sqrt((x[np.abs(x) > .02] ** 2).mean())))


ouve = Ouvido(ouvido)
v1, v2 = ler(n1), ler(n2)
p1, c1 = ouve.alinhar(G.N1, v1, SR)
p2, c2 = ouve.alinhar(G.N2, v2, SR)
t1 = .10
t2 = max(t1 + len(v1) / SR + .10, OLHOS - p2[-1][1])                     # suspense antes de "abriu os olhos"
por("narracao", v1, t1), por("narracao", v2, t2)
W = [[w, a + t1, b + t1] for w, a, b in p1] + [[w, a + t2, b + t2] for w, a, b in p2]
print(f"voz: {t1:.2f}-{t1 + len(v1) / SR:.2f} e {t2:.2f}-{t2 + len(v2) / SR:.2f} s; reconhecido {c1:.0%} e {c2:.0%}")

# ---- efeitos, cada um no instante da imagem
S = M.som_jovem
R = np.random.default_rng(5)


def ruge(d, f0, f1, corpo=1.0):
    """Tremor de terra: ruido grave que cresce e some."""
    t = M.T(d)
    x = M.filtro(R.standard_normal(len(t)), "lowpass", 95, 3) * 3.2 + np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / d) / SR) * .5 * corpo
    return M.sala(x * np.sin(np.pi * np.minimum(1, t / d)) ** .8, 1.2, .25)


def folhas(d):
    t = M.T(d)
    return M.filtro(R.standard_normal(len(t)), "bandpass", (1800, 6500)) * np.sin(np.pi * t / d) ** 1.5 * (.7 + .3 * np.sin(2 * np.pi * 11 * t))


def geme(d):
    """Voz da criatura: grave, curiosa, sobe no fim. Sem rugido de terror."""
    t = M.T(d)
    f = 62 + 10 * np.sin(np.pi * t / d) + 26 * np.maximum(0, t / d - .55) ** 1.2
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * fase) / k ** .9 for k in range(1, 11)) * (.75 + .25 * np.sin(2 * np.pi * 14 * t))
    x = M.filtro(x, "bandpass", (55, 620)) + .25 * M.filtro(R.standard_normal(len(t)), "bandpass", (200, 700))
    return M.sala(x * np.minimum(1, t / .18) * np.minimum(1, (d - t) / .35).clip(0) * .6, 2.0, .45)


def cascalho(d, n):
    x = np.zeros(int((d + .4) * SR))
    for a in np.sort(R.uniform(0, d, n)):
        t = M.T(.12)
        q = (M.filtro(R.standard_normal(len(t)), "bandpass", (240, 1900)) + np.sin(2 * np.pi * R.uniform(120, 300) * t)) * M.queda(t, 45) * R.uniform(.3, 1)
        i = int(a * SR)
        x[i:i + len(q)] += q
    return M.sala(x, .8, .3)


def asas(d):
    x = np.zeros(int((d + .3) * SR))
    for a in np.sort(R.uniform(0, d, 46)):
        t = M.T(.055)
        i = int(a * SR)
        x[i:i + len(t)] += M.filtro(R.standard_normal(len(t)), "bandpass", (700, 3200)) * np.sin(np.pi * t / .055) ** 2 * R.uniform(.3, 1) * (1 - .6 * a / d)
    return x


por("efeitos", M.passaros(3.1), 0, .16), por("efeitos", S.SONS["cidade"][0](3.1), 0, .10)
P = json.load(open(A + "/tempo.json"))["planos"]
passos = os.path.join(os.path.dirname(video), "passos.json")
for f, _ in (json.load(open(passos)).get("m1", []) if os.path.isfile(passos) else []):
    por("efeitos", M.passo(), f / 30, .10)
por("efeitos", ruge(1.7, 30, 38), 3.0, .50), por("efeitos", M.passo_gigante(), 3.05, .40), por("efeitos", asas(1.1), 3.2, .30), por("efeitos", folhas(1.2), 3.05, .10)
por("efeitos", cascalho(1.6, 26), 3.35, .28), por("efeitos", S.SONS["buzina"][0](.3), 3.62, .07, .5)
por("efeitos", ruge(2.2, 34, 44), 4.45, .55), por("efeitos", M.pedra(), 4.55, .40), por("efeitos", M.pedra(), 5.15, .34), por("efeitos", cascalho(1.9, 40), 4.6, .34)
por("efeitos", geme(1.0), 5.45, .20)
por("efeitos", M.pedra()[:int(.5 * SR)], 5.70, .16), por("efeitos", S.impacto_leve(0), OLHOS, .34)
por("efeitos", ruge(1.0, 36, 60), 6.6, .50), por("efeitos", folhas(.9), 6.7, .13), por("efeitos", cascalho(.8, 14), 6.9, .22)
por("efeitos", M.passo_gigante(), G.MAO, 1.0), por("efeitos", cascalho(1.0, 30), G.MAO + .05, .38), por("efeitos", folhas(.8), G.MAO + .1, .12)
por("efeitos", geme(1.25), 8.72, .42)
por("efeitos", S.varre(), 6.46, .10), por("efeitos", S.varre(), 8.36, .09)

# ---- musica: leve e curiosa; para quando o chao treme; volta grande na revelacao
por("musica", S.musica("malandro", 3.02), 0, .34)
por("musica", M.musica("misterio", 3.3), 3.3, .30)
m = np.zeros((int(3.6 * SR), 2))
for g, n in enumerate((38, 45, 50, 57, 62, 66)):                         # acorde maior aberto: espanto, nao terror
    x = M.nota(M.hz(n), 3.4, "cordas") * (.30 if g < 2 else .17)
    m[:len(x)] += x[:, None] * np.array([1 - .1 * g, .5 + .1 * g])
por("musica", M.sala(m.mean(1), 1.8, .4), 6.62, .50)
for i, t in enumerate((6.62, 7.12, 7.6, 8.1, 8.6)):
    por("musica", S.bumbo(.5, 40), t, .42 if i != 2 else .2)
fala = np.sqrt(M.filtro((F["narracao"] ** 2).mean(1), "lowpass", 4, 1).clip(0))
fala = np.minimum(1, fala / .07)[:, None]
F["musica"] *= 1 - .54 * fala
F["efeitos"] *= 1 - .45 * fala
x = np.tanh(sum(F.values())[:N] * 1.15)
x[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
tmp = saida[:-4] + "_trilha.wav"
sf.write(tmp, x, SR)

# ---- legendas: 1 a 3 palavras, brancas com contorno, entram com um salto curto; so a palavra-chave ganha a cor do olho
B = []
for w in W:
    b = B[-1] if B else None
    if b and len(b) < 3 and sum(len(q[0]) + 1 for q in b) + len(w[0]) <= 14 and b[-1][0][-1] not in ".,!?" and w[1] - b[-1][2] < .25:
        b.append(w)
    else:
        B.append([w])
h = lambda t: f"0:00:{int(t):02d}.{int(round(t * 100)) % 100:02d}"
L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: L,Poppins SemiBold,82,&H00FFFFFF,&H00FFFFFF,&H00141210,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,90,90,500,1", "", "[Events]",
     "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i, b in enumerate(B):
    fim = B[i + 1][0][1] if i + 1 < len(B) and B[i + 1][0][1] - b[-1][2] < .4 else b[-1][2] + .25
    tx = " ".join(q[0] for q in b).rstrip(".,")
    if "olhos" in tx:
        tx = tx.replace("olhos", "{\\c&H2FB4FF&}olhos{\\r}")
    L.append(f"Dialogue: 0,{h(b[0][1])},{h(fim)},L,,0,0,0,,{{\\fscx84\\fscy84\\t(0,80,\\fscx104\\fscy104)\\t(80,140,\\fscx100\\fscy100)}}{tx}")
leg = saida[:-4] + ".ass"
open(leg, "w").write("\n".join(L) + "\n")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-i", tmp, "-vf", f"ass={leg}:fontsdir={A}/../../fontes,format=yuv420p", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", "30", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "aac", "-b:a", "192k", "-t", str(D), "-movflags", "+faststart", saida], check=True)
print("pronto", saida, os.path.getsize(saida) // 1000, "KB")
