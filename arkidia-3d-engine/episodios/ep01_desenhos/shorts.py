"""Tres Shorts 1080x1920 a 30 quadros recortados do episodio pronto (nada e redesenhado).

python shorts.py OBRA SAIDA NUMERO [--folha]     OBRA = pasta da montagem (planos/ sem legenda e *_faixa_*.flac)
Cada corte: (plano, segundo do episodio, camera no inicio, camera no fim). Camera = (centro x, centro y, largura) em fracao do quadro;
largura .316 enche a tela; acima disso o quadro fica inteiro sobre o proprio fundo desfocado. Lista de duas cameras = tela dividida."""
import json, os, subprocess, sys
import cv2
import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(os.path.dirname(AQUI)); sys.path.insert(0, M + "/producao")
OBRA, SAI, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); L, A, FPS, SR, CHAMADA = 1080, 1920, 30, 48000, 3.6
W = json.load(open(AQUI + "/palavras.json")); INI = {p["id"]: p["inicio"] for p in json.load(open(AQUI + "/pronto/tempo.json"))["planos"]}
F = .3164
def c(x, w=F, y=.5): return (x, y, w)
SH = {
 1: dict(musica="comico", trechos=[(0, 2.95), (22.72, 26.02), (29.0, 46.5), (50.02, 62.4), (9.62, 13.36)], cortes=[
  ("aaa", .3, c(.36, .55), c(.44, .66), 0), ("aaa", 1.5, c(.5, .92), c(.5, .98)),
  ("aal", 23.2, c(.72, .46), c(.74, .40), 22.72),
  ("aan", 29.0, c(.36, .42), c(.36, .38)), ("aan", 30.7, c(.68, .46), c(.67, .40)),
  ("aao", 32.58, c(.42), c(.44)), ("aao", 35.0, c(.54, .46), c(.54, .40)),
  ("aap", 37.04, c(.52, .5), c(.50, .44)), ("aap", 38.86, c(.60, .26, .66), c(.60, .20, .66)),
  ("aaq", 40.17, c(.50, .46), c(.52, .46)), ("aaq", 43.0, c(.66, .5), c(.64, .5)), ("aar", 43.67, c(.48, .46), c(.48, .40)),
  ("aat", 50.02, c(.4, .5), c(.42, .55)), ("aat", 51.5, c(.5, .8), c(.5, .85)), ("aau", 52.83, c(.6, .7), c(.6, .8)),
  ("aav", 55.71, c(.47, .46), c(.44, .46)), ("aav", 58.2, c(.5, .7), c(.5, .7)), ("aaw", 60.58, c(.49, .36), c(.47, F)),
  ("aaf", 9.62, c(.36), c(.40, .36)), ("aag", 11.46, c(.40, .5), c(.5, .72))]),
 2: dict(musica="acao", titulo=(1.68, 960, "Seus desenhos\\Nganharam um {}lápis"), trechos=[(238.83, 242.7), (263.56, 265.5), (280.42, 315.9)], cortes=[
  ("adu", 295.6, [c(.38, .36, .34), c(.68, .56, .5)], [c(.38, .36, .34), c(.68, .56, .5)], 238.83),
  ("adb", 240.53, c(.33), c(.35, .36)), ("adb", 241.6, c(.55, .7), c(.55, .75)),
  ("adi", 263.56, c(.52, .55), c(.54, .46)),
  ("adp", 280.42, c(.6, .75), c(.7, .5)), ("adq", 282.75, c(.22), c(.25)), ("adq", 283.7, c(.5), c(.5)), ("adq", 284.6, c(.52, .9), c(.52, .98)),
  ("adr", 286.25, c(.74, .46), c(.6, .75)),
  ("ads", 288.54, c(.24), c(.52, .5)),
  ("adt", 291.25, c(.4, .55), c(.5, .75)),
  ("adu", 293.75, [c(.2, .34, .42), c(.58, .56, .5)], [c(.45, .34, .42), c(.68, .56, .5)]), ("adu", 295.75, c(.5, .74), c(.5, .78)),
  ("adv", 297.67, c(.33), c(.40)), ("adv", 300.05, c(.74, .44), c(.75, .42)),
  ("adw", 302.17, c(.40), c(.40)), ("adw", 303.45, c(.72, .46), c(.72, .42)), ("adx", 305.21, c(.36), c(.36)),
  ("ady", 306.46, c(.48, .72), c(.48, .72)), ("adz", 309.17, c(.46), c(.46)), ("aea", 312.33, c(.36, .5), c(.62, .5)), ("aea", 314.1, c(.5, .8), c(.5, .84))]),
 3: dict(musica="misterio", titulo=(3.0, 300, "Seu desenho está\\Ndesenhando {}VOCÊ"), trechos=[(414.0, 419.5), (424.0, 439.2), (442.83, 462.55)], cortes=[
  ("afh", 414.5, c(.48, .42), c(.5, .40), 414.0), ("afi", 417.58, c(.5, .42), c(.5, .36), 417.08), ("afk", 424.0, c(.53, .44), c(.51, .40)),
  ("afl", 427.96, c(.74, .36), c(.74, F)), ("afl", 429.6, c(.5, .74), c(.5, .7)), ("afl", 430.45, c(.42, .5), c(.42, .5)),
  ("afm", 431.83, c(.5, .56), c(.5, .62)), ("afm", 432.84, [c(.29, .46, .64), c(.71, .46, .64)], [c(.29, .46, .64), c(.71, .46, .64)]), ("afm", 433.83, [c(.30, .46), c(.70, .46)], [c(.27, .46), c(.74, .46)]),
  ("afn", 435.83, c(.5, .8), c(.48, .74)), ("afp", 442.83, c(.52, .56), c(.52, .5)), ("afp", 445.75, c(.45, .5), c(.46, .42, .7)),
  ("afq", 447.46, c(.48, .5), c(.48, .46)), ("afr", 448.46, c(.38, .5), c(.5, .7)), ("afs", 453.08, c(.45, .5), c(.45, .5)), ("afs", 454.55, c(.48, .62), c(.48, .62)), ("afs", 455.6, c(.66, .68), c(.68, .72)),
  ("aft", 456.83, c(.48, .46), c(.45, .44)), ("afu", 460.54, c(.5, .56), c(.5, .5))]),
}[N]

# tempo do episodio -> tempo do short
base, mapa = 0., []
for a, b in SH["trechos"]: mapa.append((a, b, base)); base += b - a
CORPO = base; DUR = CORPO + CHAMADA
def novo(t): return next((o + t - a for a, b, o in mapa if a - .011 <= t < b), None)
CO = []
for x in SH["cortes"]: CO.append(dict(id=x[0], de=x[1], a=x[2], b=x[3], t=novo(x[4] if len(x) > 4 else x[1])))
for i, k in enumerate(CO): k["f"] = CO[i + 1]["t"] if i + 1 < len(CO) else CORPO
assert all(k["t"] is not None and k["f"] > k["t"] + .5 for k in CO), [(k["id"], k["t"], k["f"]) for k in CO]

def legenda():
    st = "Style: L,Poppins SemiBold,{},&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,{},3,5,60,60,60,1"
    s = f"[Script Info]\nScriptType: v4.00+\nPlayResX: {L}\nPlayResY: {A}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n" + st.format(150, 12) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    h = lambda t: f"{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}"
    gr, g = [], []
    for a, b, o in mapa:                                                    # blocos de ate 3 palavras ou 17 letras, sem atravessar pausa nem trecho
        for w in [w for w in W if a - .05 <= w[1] < b]:
            if g and (len(g) == 3 or len(" ".join(x[0] for x in g)) + len(w[0]) > 16 or g[-1][0][-1] in ".,?!:" or w[1] + o - a - g[-1][2] > .3): gr.append(g); g = []
            g.append([w[0], w[1] + o - a, w[2] + o - a])
        if g: gr.append(g); g = []
    for i, g in enumerate(gr):
        fim = min(g[-1][2] + .25, gr[i + 1][0][1] if i + 1 < len(gr) else CORPO)
        for k, w in enumerate(g):
            a, b = w[1], g[k + 1][1] if k + 1 < len(g) else fim
            t = " ".join(("{\\c&H00E1FF&}" + x[0] + "{\\c&HFFFFFF&}") if j == k else x[0] for j, x in enumerate(g)).rstrip(",.:")
            div = any(isinstance(q["a"], list) and q["t"] - .05 <= g[0][1] < q["f"] - .05 for q in CO) and g[0][1] > 2       # tela dividida: legenda na emenda, longe dos rostos
            s += f"Dialogue: 0,{h(max(a, 0))},{h(b)},L,,0,0,0,,{{\\pos({L // 2},{960 if div else 1440})" + ("\\fscx88\\fscy88\\t(0,80,\\fscx100\\fscy100)" if k == 0 else "") + f"}}{t}\n"
    for t0, t1, y, tam, tx in ((.1, CHAMADA, 470, 138, "Quer saber o que\\N{\\c&H00E1FF&}aconteceu depois?"), (.75, CHAMADA, 1440, 122, "Assista ao\\N{\\c&H00E1FF&}vídeo completo{\\c&HFFFFFF&}\\Naqui no canal")):
        s += f"Dialogue: 1,{h(CORPO + t0)},{h(CORPO + t1)},L,,0,0,0,,{{\\pos({L // 2},{y})\\fs{tam}\\fscx70\\fscy70\\t(0,130,\\fscx100\\fscy100)}}{tx}\n"
    if "titulo" in SH:
        f, y, tx = SH["titulo"]; s += f"Dialogue: 2,{h(0)},{h(f)},L,,0,0,0,,{{\\pos({L // 2},{y})\\fs122}}{tx.format('{\\c&H00E1FF&}')}\n"
    open(f"{SAI}/s{N}.ass", "w").write(s)

def recorte(im, cam, w, h):
    H, B = im.shape[:2]; x, y, f = cam; lw = f * B; lh = lw * h / w
    if lh > H: lh = H                                                       # so acontece quando a area pede mais alto que o quadro
    lw2 = lh * w / h; x0 = min(max(x * B - lw2 / 2, 0), B - lw2); y0 = min(max(y * H - lh / 2, 0), H - lh); e = w / lw2
    return cv2.warpAffine(im, np.float32([[e, 0, -x0 * e], [0, e, -y0 * e]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def quadro(im, cam):
    if isinstance(cam, list):
        o = np.empty((A, L, 3), np.uint8); o[:956] = recorte(im, cam[0], L, 956); o[964:] = recorte(im, cam[1], L, 956); o[956:964] = 255; return o
    if cam[2] <= F + .002: return recorte(im, cam, L, A)
    h = int(L / cam[2] * im.shape[0] / im.shape[1]) // 2 * 2; peq = cv2.resize(recorte(im, (cam[0], .5, F), 270, 480), (54, 96), interpolation=cv2.INTER_AREA)
    fundo = cv2.resize(cv2.GaussianBlur(peq, (0, 0), 5), (L, A), interpolation=cv2.INTER_CUBIC); fundo = (fundo * .8).astype(np.uint8)
    y = min(max(830 - h // 2, 0), A - h); fundo[y:y + h] = recorte(im, (cam[0], .5, cam[2]), L, h); return fundo

def som():
    fx = lambda n: next(f for f in os.listdir(OBRA) if f.endswith(f"_faixa_{n}.flac"))
    tot = int(DUR * SR); mix = {}
    for n, ent in (("narracao", .012), ("efeitos", .05)):
        o = np.zeros((tot, 2))
        for a, b, t in mapa:
            x, _ = sf.read(f"{OBRA}/{fx(n)}", start=int(a * SR), stop=int((b + ent) * SR)); k = int(ent * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
            i = int(t * SR); x = x[:tot - i]; o[i:i + len(x)] += x
        mix[n] = o
    import acervo
    m = np.asarray(acervo.musica(SH["musica"], DUR)); m = m if m.ndim == 2 else np.stack([m, m], 1); m = np.pad(m, ((0, max(0, tot - len(m))), (0, 0)))[:tot]
    rms = lambda x: np.sqrt((x ** 2).mean()); env = np.interp(np.arange(tot) / SR, [CORPO - .15, CORPO + .2], [1., 1.9])
    m = m / rms(m) * rms(mix["narracao"][:int(CORPO * SR)]) * 10 ** (-19 / 20) * env[:, None]; m[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]; m[:SR // 20] *= np.linspace(0, 1, SR // 20)[:, None]
    sf.write(f"{SAI}/s{N}.wav", mix["narracao"] + mix["efeitos"] + m, SR, subtype="FLOAT")

if __name__ == "__main__":
    legenda(); folha = "--folha" in sys.argv; T = int(round(DUR * FPS)); suave = lambda u: u * u * (3 - 2 * u); cap = {}; at = (None, None); ant = None; saida = []
    capa = cv2.imread(M + "/canal/thumbnail_ep01.jpg"); cf = cv2.GaussianBlur(cv2.resize(recorte(capa, c(.5), 270, 480), (54, 96)), (0, 0), 4); cf = (cv2.resize(cf, (L, A), interpolation=cv2.INTER_CUBIC) * .45).astype(np.uint8)
    if not folha:
        som(); v = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{SAI}/s{N}.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; g = -14.0 - float(v.rsplit("I:", 1)[1].split()[0])
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-", "-i", f"{SAI}/s{N}.wav", "-vf", f"ass={SAI}/s{N}.ass:fontsdir={M}/fontes", "-af", f"volume={g:.2f}dB,alimiter=limit=0.74:attack=3:release=60:level=disabled", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", "-t", f"{T / FPS:.4f}", "-threads", "2", "-movflags", "+faststart", f"{SAI}/short{N}.mp4"], stdin=subprocess.PIPE)
    for n in range(T):
        t = n / FPS
        if folha and n % 15 != 5: continue
        if t < CORPO:
            k = next((k for k in reversed(CO) if t >= k["t"] - 1e-6)); u = suave(min(1, (t - k["t"]) / (k["f"] - k["t"]))); q = int((k["de"] - INI[k["id"]] + t - k["t"]) * 24 + .01)
            if at[0] != k["id"] or at[1] > q: cap = cv2.VideoCapture(f"{OBRA}/planos/{k['id']}/plano.mkv"); at = (k["id"], -1)
            while at[1] < q:
                ok, im = cap.read()
                if not ok: break
                ant = im; at = (at[0], at[1] + 1)
            at = (at[0], q); mist = lambda a, b: tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
            o = quadro(ant, [mist(a, b) for a, b in zip(k["a"], k["b"])] if isinstance(k["a"], list) else mist(k["a"], k["b"]))
        else:
            s = t - CORPO; w = int((940 + 40 * s / CHAMADA) * (.6 + .4 * min(1, s / .2))) // 2 * 2; h = w * capa.shape[0] // capa.shape[1] // 2 * 2; o = cf.copy(); y, x = 930 - h // 2, (L - w) // 2
            o[y - 8:y + h + 8, x - 8:x + w + 8] = 255; o[y:y + h, x:x + w] = cv2.resize(capa, (w, h), interpolation=cv2.INTER_AREA)
        if folha:
            p = cv2.resize(o, (180, 320), interpolation=cv2.INTER_AREA); cv2.putText(p, f"{k['id']} {t:.1f}", (3, 16), 0, .5, (0, 0, 255), 2); saida.append(p)
        else: ff.stdin.write(o.tobytes())
    if folha:
        while len(saida) % 16: saida.append(np.zeros((320, 180, 3), np.uint8))
        cv2.imwrite(f"{SAI}/f{N}.jpg", np.vstack([np.hstack(saida[i:i + 16]) for i in range(0, len(saida), 16)]))
    else: ff.stdin.close(); assert ff.wait() == 0
    print(N, f"corpo {CORPO:.2f} total {DUR:.2f} quadros {T} cortes {len(CO)}")
