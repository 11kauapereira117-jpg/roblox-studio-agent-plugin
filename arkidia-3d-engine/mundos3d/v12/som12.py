"""Som da V1.2: passos nascem do proprio movimento, golpes tem peso, a musica abaixa antes do acontecimento e volta depois.
python3 som12.py PISTAS.json PASSOS.json VIDEO.mp4 SAIDA.mp4 [NARRACAO.mp3]
PISTAS: {"musica": [[ini, fim, faixa, volume, entrada?]], "nivel": [[s, k]], "ambiente": [[nome, volume]], "sons": [[s, nome, volume, lado 0..1, tom?]], "passos": volume, "ritmo": 1.0}
"ritmo" acelera a narracao (1.15 a 1.20) sem mudar o timbre; com ela, musica e efeitos cedem. Tempos das pistas = tempo do video pronto."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../../producao", AQUI + "/.."]
import horror as H
import trilha
SR = H.SR


def filtro(x, tipo, f, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x, axis=0)


def tom(x, k):                                                             # k < 1: mais grave e pesado
    if abs(k - 1) < .01: return x
    return resample_poly(x, 100, max(1, int(round(100 * k))), axis=0)


def pesado(forca=1.0):
    """Impacto de coisa gigante: estalo, corpo grave que o celular consegue tocar e entulho rolando."""
    n = int(2.4 * SR); t = np.arange(n) / SR; r = np.random.default_rng(5)
    f = 38 + 95 * np.exp(-t * 9); corpo = np.tanh(3.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.0)); estalo = filtro(r.normal(0, 1, n), "lowpass", 1800) * np.exp(-t * 26) * 1.6
    entulho = filtro(r.normal(0, 1, n), "bandpass", (250, 1500)) * np.exp(-t * 2.6) * (r.random(n) > .0) * .28
    return H.est((corpo * .9 + estalo + entulho) * forca)


def assobio_queda(d=1.1):
    t = np.arange(int(d * SR)) / SR; f = 1500 * (380 / 1500) ** (t / d); return H.est(np.sin(2 * np.pi * np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 6 * t))) / SR) * np.minimum(1, t * 8) * (.35 + .65 * t / d) * np.minimum(1, (d - t) * 60))


def palma():
    n = int(.35 * SR); t = np.arange(n) / SR; r = np.random.default_rng(8); return H.est(filtro(r.normal(0, 1, n), "bandpass", (700, 4200)) * (np.exp(-t * 70) + .35 * np.exp(-np.maximum(0, t - .012) * 55) * (t > .012)))


def grilo():
    t = np.arange(int(1.1 * SR)) / SR; g = (np.sin(2 * np.pi * 17 * t) > .1) * ((t % .55) < .26); return H.est(np.sin(2 * np.pi * 4300 * t) * filtro(g.astype(float), "lowpass", 90))


def mastiga():
    n = int(.5 * SR); t = np.arange(n) / SR; r = np.random.default_rng(4); e = sum(np.exp(-np.maximum(0, t - a) * 60) * (t > a) * k for a, k in ((.0, 1), (.09, .6), (.19, .8), (.31, .5))); return H.est(filtro(r.normal(0, 1, n), "bandpass", (900, 5000)) * e)


def sobe():
    t = np.arange(int(.28 * SR)) / SR; return H.est(np.sin(2 * np.pi * np.cumsum(320 + 900 * (t / .28) ** 1.6) / SR) * np.minimum(1, t * 60) * np.minimum(1, (.28 - t) * 30))


PROPRIOS = {"pesado": pesado, "assobio_queda": assobio_queda, "palma": palma, "grilo": grilo, "mastiga": mastiga, "sobe": sobe}
som = lambda n: PROPRIOS[n]() if n in PROPRIOS else H.est(H.acervo.SONS[n][0](4)) if n in H.acervo.NOVOS else H.som(n)


def poe(b, s, y, g, lado=.5):
    i = int(s * SR); y = y / max(1e-6, np.abs(y).max()) * g * np.array([min(1, 2 - 2 * lado), min(1, 2 * lado)])
    if i < 0: y, i = y[-i:], 0
    y = y[:max(0, len(b) - i)]; b[i:i + len(y)] += y


def montar(P, passos, d, narr=None):
    n = int(d * SR); m, e, a = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2)); cat = json.load(open(AQUI + "/../trilha/catalogo.json")); v = np.zeros(n)
    if narr:
        w = "/tmp/narr12_%d.wav" % os.getpid(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", narr, "-af", f"atempo={P['ritmo']}" if abs(P.get("ritmo", 1.0) - 1) > .001 else "anull", "-ac", "1", "-ar", str(SR), w], check=True); x = sf.read(w)[0][:n]; os.remove(w); v[:len(x)] = x / np.abs(x).max() * .80
    for q in P.get("musica", []):
        y = trilha.tocar(cat[q[2]], q[2], q[1] - q[0], q[4] if len(q) > 4 else None); y = y / np.percentile(np.abs(y), 99.8); k = int(.06 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.12 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; i = int(q[0] * SR); y = np.tanh(y[:n - i]); m[i:i + len(y)] += y * q[3]
    if "nivel" in P: m *= np.interp(np.arange(n) / SR, *zip(*P["nivel"]))[:, None]
    for nome, g in P.get("ambiente", []):
        y = som(nome); y = np.tile(y, (int(n / len(y)) + 1, 1))[:n]; a += filtro(y / np.percentile(np.abs(y), 99.5), "lowpass", 4200) * g
    r = np.random.default_rng(2); base = H.som("passo_chao"); base = base / np.abs(base).max()
    for s, f, *_ in passos: poe(e, s, tom(base, .92 + .16 * r.random()), P.get("passos", .14) * (.55 + .75 * f), .5)
    for s, nome, g, *z in P.get("sons", []): poe(e, s, tom(som(nome), z[1] if len(z) > 1 else 1.0), g, z[0] if z else .5)
    env = sosfilt(butter(1, 4, "lowpass", fs=SR, output="sos"), np.abs(v)); cede = np.clip(env / .08, 0, 1)[:, None]
    pico = np.abs(e).max(1); k = int(.02 * SR); pico = np.maximum.reduceat(pico, np.arange(0, n, k)); g = np.ones(len(pico)); at = 0.0
    for i, x in enumerate(pico): at = max(x, at * .90); g[i] = 1 - .65 * min(1, max(0, at - .30) / .4)              # golpe forte abre espaco na musica
    m *= np.repeat(g, k)[:n, None]
    t = np.repeat(v[:, None], 2, 1) + (m * (1 - .50 * cede) + a) + e * (1 - .45 * cede); t = np.tanh(t * 1.05) / np.tanh(1.05); t[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
    return t, cat


if __name__ == "__main__":
    pi, pa, vid, sai = sys.argv[1:5]; P = json.load(open(pi)); d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid], capture_output=True, text=True).stdout)
    if "teste" in P: P = P["teste"][os.environ.get("TESTE", "1")]
    t, cat = montar(P, json.load(open(pa)), d, sys.argv[5] if len(sys.argv) > 5 else None); w = sai[:-4] + "_som.wav"; sf.write(w, t, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", H.volume_final(w, {"limpo": True}).replace("limit=0.80", "limit=0.72"), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{d:.3f}", sai], check=True); os.remove(w)
    cr = sorted({f"\"{cat[q[2]]['titulo']}\" por {cat[q[2]]['autor']}, licenca {cat[q[2]]['licenca']}: {cat[q[2]]['origem']}" for q in P.get("musica", []) if cat[q[2]]["licenca"] != "CC0"}); open(sai[:-4] + "_creditos.txt", "w").write("\n".join(cr) + "\n")
