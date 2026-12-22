"""Monta o episodio: quadros dos grupos na ordem do roteiro + narracao, efeitos, musica e legendas -> MP4.

Todos os sons sao sintetizados aqui (numpy): sem amostras de terceiros, sem direitos a pagar.
python montar.py roteiro.json pasta saida.mp4"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
RND = np.random.default_rng(7)
FONTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fontes")


def filtro(x, tipo, f, o=2):
    return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x)


def T(d):
    return np.arange(int(d * SR)) / SR


def queda(t, k):
    return np.exp(-t * k)


def sala(x, tam=.9, mix=.25):
    """Reverberacao simples: ruido que morre, em estereo."""
    t = T(tam)
    r = [filtro(RND.standard_normal(len(t)) * queda(t, 6 / tam), "lowpass", 4200) for _ in "LR"]
    n = len(x) + len(t)
    X = np.fft.rfft(x, n)
    y = np.stack([np.fft.irfft(X * np.fft.rfft(q / np.sqrt((q ** 2).sum()), n), n) for q in r], 1)
    y *= mix
    y[:len(x)] += x[:, None]
    return y


def batida(n=3):
    x = np.zeros(int(1.2 * SR))
    for i in range(n):
        t = T(.22)
        g = (np.sin(2 * np.pi * (96 + 70 * queda(t, 60)) * t) * queda(t, 26) + .5 * filtro(RND.standard_normal(len(t)), "bandpass", (260, 1500)) * queda(t, 70)) * (1 - .12 * i)
        a = int((i * .235 + .01) * SR)
        x[a:a + len(t)] += g
    return sala(x, .7, .3)


def faisca():
    t = T(.24)
    x = np.sign(np.sin(2 * np.pi * 118 * t)) * .25 * queda(t, 14) + filtro(RND.standard_normal(len(t)), "highpass", 2600) * (RND.random(len(t)) > .7) * queda(t, 24) * .8
    x[:200] += np.sin(np.arange(200) * .22) * .9
    return sala(x, .4, .15)


def grave(d=2.6):
    t = T(d)
    e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .7).clip(0)
    x = sum(np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * .7 * t)) * a for f, a in ((41, 1), (55, .7), (82.4, .5), (123.5, .22)))
    return sala((x + .6 * filtro(RND.standard_normal(len(t)), "lowpass", 130, 3) * 3) * e * .5, 1.2, .2)


def passo_gigante():
    t = T(.9)
    x = np.sin(2 * np.pi * (34 * t + 3.4 * (1 - queda(t, 14)))) * queda(t, 5.5) + filtro(RND.standard_normal(len(t)), "lowpass", 240, 3) * queda(t, 9) * 1.6
    return sala(x, 1.1, .3)


def passo(forte=.6):
    t = T(.12)
    x = (np.sin(2 * np.pi * 88 * t) * queda(t, 42) + filtro(RND.standard_normal(len(t)), "bandpass", (500, 3200)) * queda(t, 60) * .7) * forte
    return sala(x, .6, .3)


def susto():
    t = T(1.5)
    x = sum(np.sin(2 * np.pi * f * (1 + .004 * np.sin(2 * np.pi * 9 * t)) * t) for f in (233, 247, 349, 370, 523, 554, 784)) / 7
    x = x * queda(t, 3.2) + np.sin(2 * np.pi * (46 * t + 2.2 * (1 - queda(t, 18)))) * queda(t, 4) * 1.1 + filtro(RND.standard_normal(len(t)), "highpass", 1800) * queda(t, 22) * .35
    return sala(x, 1.3, .35)


def rosnado(d=1.5):
    t = T(d)
    f = 58 + 14 * np.sin(2 * np.pi * .8 * t)
    v = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 23 * t))
    x = filtro(v + .8 * RND.standard_normal(len(t)), "bandpass", (70, 520)) * np.sin(np.pi * t / d) ** .7
    return sala(x * .9, 1.2, .35)


def coracao(d=2.0):
    x = np.zeros(int(d * SR))
    for k in np.arange(0, d - .4, .52):
        for a, g in ((0, 1), (.17, .7)):
            t = T(.2)
            i = int((k + a) * SR)
            x[i:i + len(t)] += (np.sin(2 * np.pi * (48 + 26 * queda(t, 40)) * t) * queda(t, 19) * g)[:len(x) - i]
    return sala(x * 1.2, .3, .1)


def vento(d=.42):
    t = T(d)
    r = RND.standard_normal(len(t))
    m = t / d
    x = filtro(r, "bandpass", (300, 1100)) * (1 - m) + filtro(r, "bandpass", (1100, 4200)) * m
    return sala(x * np.sin(np.pi * m) ** 2 * .7, .4, .15)


def grilos(d):
    t = T(d)
    x = sum(np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * r * t) > .1) * (np.sin(2 * np.pi * p * t + q) > .2) * .16 for f, r, p, q in ((4300, 31, 1.3, 0), (4720, 27, .9, 2)))
    x = filtro(x, "bandpass", (3500, 5500)) + .5 * filtro(RND.standard_normal(len(t)), "lowpass", 420) * .25
    return np.stack([x, np.roll(x, 900)], 1)


def passaros(d):
    x = np.zeros((int(d * SR), 2))
    k = .1
    while k < d - .3:
        for j in range(RND.integers(2, 5)):
            t = T(.075)
            f = RND.uniform(2700, 4200)
            i = int((k + j * .1) * SR)
            s = np.sin(2 * np.pi * (f * t + RND.uniform(-5000, 7000) * t * t)) * np.sin(np.pi * t / .075) * .3
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s[:, None] * np.array([RND.uniform(.3, 1), RND.uniform(.3, 1)])
        k += RND.uniform(.45, .9)
    return x + filtro(RND.standard_normal(len(x)), "bandpass", (200, 900))[:, None] * .05


def toque(d):
    """Celular chamando: dois toques e pausa, com a vibracao."""
    x = np.zeros(int((d + .3) * SR))
    t = T(.42)
    for i in np.arange(0, d, 1.5):
        for j, a in enumerate((0, .5)):
            s = sum(np.sin(2 * np.pi * f * t) * (.6 if f > 1500 else 1) for f in (880, 1108.7, 1760)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.minimum(1, (.42 - t) / .08)
            s = s + .8 * np.sin(2 * np.pi * 95 * t)
            k = int((i + a) * SR)
            s = s[:max(0, len(x) - k)]
            x[k:k + len(s)] += s * .16
    return sala(filtro(x, "lowpass", 5200), .6, .18)


def tv(d):
    """Televisao ao longe."""
    x = filtro(filtro(RND.normal(0, 1, int(d * SR)), "bandpass", (300, 1900)), "lowpass", 1500)
    t = T(d)[:len(x)]
    return x * (.35 + .65 * np.abs(np.sin(t * 7.3) * np.sin(t * 2.1 + 1))) * .5


def telefone(x):
    x = filtro(filtro(x, "highpass", 420, 4), "lowpass", 3000, 4)
    return np.tanh(x * 2.6) * .55


def coro(x):
    """Muitas vozes ao mesmo tempo."""
    n = int(1.2 * SR)
    r = np.zeros((len(x) + n, 2))
    for i, k in enumerate((1, .84, 1.12, .92, 1.22, .76, 1.05, .88)):
        y = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
        a, p = int(RND.uniform(0, .10) * SR), .5 + .4 * (-1) ** i * (i / 8)
        m = min(len(y), len(r) - a)
        r[a:a + m] += y[:m, None] * np.array([1 - p, p]) * .55
    return r + sala(r.mean(1), 2.2, .5)[:len(r)] * .4


def nota(f, d, tipo="piano"):
    t = T(d)
    if tipo == "piano":
        x = sum(np.sin(2 * np.pi * f * h * t * (1 + .0003 * h * h)) * a * queda(t, 2.2 + 1.3 * h) for h, a in ((1, 1), (2, .45), (3, .22), (4, .1)))
        return x * np.minimum(1, t / .004)
    x = sum(np.sin(2 * np.pi * f * h * t + 2.2 * np.sin(2 * np.pi * (4.6 + q) * t) * .12 + q) / h ** 1.5 for h in (1, 2, 3) for q in (0, 1.7))
    return x * .4 * np.minimum(1, t / (d * .3)) * np.minimum(1, (d - t) / (d * .3)).clip(0)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


CLIMAS = {                                              # acordes, tempo da nota, melodia (graus do acorde)
    "misterio": ([(50, 57, 62, 65), (46, 53, 58, 62), (48, 55, 60, 63), (45, 52, 57, 61)], .30, (0, 2, 3, 2, 1, 2, 3, 1), 2),
    "alegre": ([(53, 60, 65, 69), (48, 55, 64, 67), (50, 57, 62, 65), (46, 58, 62, 65)], .19, (0, 2, 3, 1, 2, 3, 2, 1), 1),
    "tensao": ([(38, 45, 50, 51), (39, 46, 51, 52)], .15, (0, 0, 1, 0, 0, 1, 0, 3), 0),
    "ternura": ([(53, 60, 69, 72), (52, 60, 67, 72), (50, 57, 65, 69), (46, 58, 65, 70)], .30, (0, 1, 2, 3, 2, 1, 2, 3), 1),
}


def musica(clima, d):
    ac, passo_, mel, oit = CLIMAS[clima]
    x = np.zeros(int((d + 3) * SR))
    comp = passo_ * 8
    for c in range(int(np.ceil(d / comp))):
        a = ac[c % len(ac)]
        for f in a:
            s = nota(hz(f), comp * 1.35, "cordas") * .10
            i = int(max(0, c * comp - comp * .15) * SR)
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s
        for k, g in enumerate(mel):
            s = nota(hz(a[g] + 12 * oit), 1.4) * (.16 if k % 4 == 0 else .10)
            if clima == "tensao":
                s = filtro(s, "lowpass", 900) * 2.6
            i = int((c * comp + k * passo_ + RND.uniform(0, .008)) * SR)
            s = s[:max(0, len(x) - i)]
            x[i:i + len(s)] += s
    e = np.ones(len(x))
    n, z = int(d * SR), int(.5 * SR)
    e[n:] = 0
    e[max(0, n - z):n] = np.linspace(1, 0, min(z, n))
    e[:z // 2] *= np.linspace(0, 1, z // 2)
    return sala(filtro(x, "highpass", 45) * e, 1.8, .30)


def trilha(rot, tempo, eventos):
    dur = tempo["total"] / tempo["fps"] + rot.get("fim_preto", 0)
    N = int(dur * SR) + SR
    voz, efe, mus = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))

    def por(b, x, t, g=1.0):
        i = int(t * SR)
        x = x if x.ndim == 2 else np.stack([x, x], 1)
        x = x[:max(0, N - i)]
        b[i:i + len(x)] += x * g
    P = {p["id"]: p for p in rot["planos"]}
    ant = None
    for q in tempo["planos"]:
        p, t0, d = P[q["id"]], q["inicio"], q["quadros"] / tempo["fps"]
        for f in q["falas"]:
            x, ef = sf.read(f"{sys.argv[2]}/falas/{f['arquivo']}")[0], rot["vozes"][f["quem"]].get("efeito")
            por(voz, {None: lambda y: y, "telefone": telefone, "coro": coro}[ef](x), t0 + f["t"], 1.0)
        for s in p.get("pisca", []):
            por(efe, faisca(), t0 + s, .34)
        for n, s in p.get("sons", []):
            fx, g = {"batida": (batida, .95), "grave": (lambda: grave(d + .5), .30), "susto": (susto, .42), "rosnado": (rosnado, .42), "coracao": (lambda: coracao(d), .75),
                     "grilos": (lambda: grilos(d), .16), "passaros": (lambda: passaros(d), .22), "passos_rapidos": (None, 0),
                     "toque": (lambda: toque(d - s), .55), "tv": (lambda: tv(d), .10)}[n]
            if fx:
                por(efe, fx(), t0 + s, g)
        for fr, tipo in eventos.get(q["id"], []):
            por(efe, passo_gigante() if tipo == "monstro" else passo(), t0 + fr / tempo["fps"], .55 if tipo == "monstro" else .34)
        if ant and ant != p["cena"] or p.get("zoom"):
            por(efe, vento(), max(0, t0 - .2), .20)
        ant = p["cena"]
    m = rot["musica"]
    ini = {q["id"]: q["inicio"] for q in tempo["planos"]}
    for k, (pid, clima, g) in enumerate(m):
        a = ini[pid]
        b = ini[m[k + 1][0]] if k + 1 < len(m) else tempo["total"] / tempo["fps"]
        if clima:
            por(mus, musica(clima, b - a), a, g)
    e = np.sqrt(filtro((voz ** 2).mean(1), "lowpass", 5, 1).clip(0))
    duck = 1 / (1 + 5.0 * np.minimum(.25, e))
    x = voz * .92 + efe * (.55 + .45 * duck)[:, None] + mus * duck[:, None]
    return np.tanh(x * 1.05)[:int(dur * SR)]


def ass(tempo, arq, tam):
    """Ate 3 palavras por vez, a palavra falada em destaque e com um pequeno salto."""
    W, H = tam
    est = f"Style: L,Lilita One,{round(W * .128)},&H00FFFFFF,&H00FFFFFF,&H00140A06,&H78000000,0,0,0,0,100,100,1,0,1,{W * .0125:.1f},{W * .005:.1f},2,{round(W * .055)},{round(W * .055)},{round(H * .215)},1"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         est, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    def h(t):
        c = round(t * 100)
        return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"
    for q in tempo["planos"]:
        for f in q["falas"]:
            t0, blocos = q["inicio"] + f["t"], [[]]
            for w in f["palavras"]:
                b = blocos[-1]
                if b and (len(b) == 3 or sum(len(x[0]) + 1 for x in b) + len(w[0]) > 14 or b[-1][0][-1] in ".,!?"):
                    blocos.append([])
                blocos[-1].append(w)
            cor = "&H4FC3FF&" if f["quem"] == "narrador" else "&HC9A6FF&"
            for b in blocos:
                k = min(1, 12.8 / max(len(x[0]) for x in b))              # palavra comprida encolhe para caber na tela
                g, m = round(112 * k), round(104 * k)
                for i, w in enumerate(b):
                    fim = b[i + 1][1] if i + 1 < len(b) else w[2]
                    tx = " ".join((f"{{\\c{cor}\\fscx{g}\\fscy{g}\\t(0,90,\\fscx{m}\\fscy{m})}}{x[0].upper()}{{\\r}}" if j == i else x[0].upper()) for j, x in enumerate(b))
                    L.append(f"Dialogue: 0,{h(t0 + w[1])},{h(t0 + fim)},L,,0,0,0,,{tx}")
    open(arq, "w").write("\n".join(L) + "\n")


def main():
    rot, pasta, saida = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
    tempo = json.load(open(pasta + "/tempo.json"))
    lista, eventos = [], {}
    onde = json.load(open(pasta + "/quadros.json"))                      # {plano: pasta dos quadros}
    for q in tempo["planos"]:                                            # confere todos os quadros antes de exportar
        fs = [f"{onde[q['id']]}/{f:05d}.jpg" for f in range(1, q["quadros"] + 1)]
        falta = [f for f in fs if not os.path.isfile(f)]
        if falta:
            raise SystemExit(f"plano {q['id']}: faltam {len(falta)} de {q['quadros']} quadros")
        lista += fs
        eventos[q["id"]] = json.load(open(onde[q["id"]] + "/passos.json"))
    x = trilha(rot, tempo, eventos)
    sf.write(pasta + "/trilha.wav", x, SR)
    from struct import unpack
    d = open(lista[0], "rb").read()
    i = 2
    while d[i + 1] not in (0xC0, 0xC1, 0xC2):
        i += 2 + unpack(">H", d[i + 2:i + 4])[0]
    H, W = unpack(">HH", d[i + 5:i + 9])
    ass(tempo, pasta + "/legendas.ass", (W, H))
    fps, preto = tempo["fps"], rot.get("fim_preto", 0)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", "-i", pasta + "/trilha.wav", "-vf",
                          f"scale=in_range=full:out_range=tv,ass={pasta}/legendas.ass:fontsdir={FONTES},tpad=stop_duration={preto}:color=black,format=yuv420p", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                          "-t", str(tempo["total"] / fps + preto), saida], stdin=subprocess.PIPE)
    for f in lista:
        p.stdin.write(open(f, "rb").read())
    p.stdin.close()
    if p.wait():
        raise SystemExit("falha no FFmpeg")
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_name,width,height,nb_read_frames", "-of", "json", saida], capture_output=True, text=True, check=True)
    v, a = json.loads(r.stdout)["streams"][:2]
    if (v["codec_name"], v["width"], v["height"], int(v["nb_read_frames"]), a["codec_name"]) != ("h264", W, H, len(lista) + round(preto * fps), "aac"):
        raise SystemExit(f"video final fora do padrao: {v} {a}")
    print(f"[ARKIDIA] {saida}: {len(lista)} quadros + {preto} s de fecho, {os.path.getsize(saida) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
