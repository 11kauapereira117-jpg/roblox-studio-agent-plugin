"""Som, legenda e fechamento da prova: python som2.py CENA PASTA_QUADROS SAIDA.mp4 . A cena declara LEG (legenda), SOM (t, som, volume, lado, parametro) e CALA (trechos sem musica). Sons sintetizados aqui (nada de terceiros)."""
import sys, os, re, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cor2
from scipy.signal import butter, sosfilt
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); CE, Q, SAI = sys.argv[1:4]; s = open(next(q for q in (AQ + f"/cenas2/{CE}.py", AQ + f"/{CE}.py") if os.path.exists(q))).read(); acha = lambda n: eval(re.search(rf"^{n} = (.+)$", s, re.M).group(1)); LEG, SOM, CALA = acha("LEG"), acha("SOM"), acha("CALA"); SR = 48000; DUR = float(LEG[-1][1]); r = np.random.default_rng(3); X = np.zeros((int(SR * DUR) + SR, 2)); M = X.copy(); T = lambda d: np.arange(int(SR * d)) / SR
def fb(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def poe(t, y, g=1., pan=0., B=X): i = int(t * SR); y = y[:len(B) - i]; B[i:i + len(y), 0] += y * g * (1 - max(0, pan)); B[i:i + len(y), 1] += y * g * (1 + min(0, pan))
def sopro(d, a, b): t = T(d); return fb(r.normal(size=len(t)), a, b) * np.sin(np.pi * t / d) ** 2
def baque(f=70, d=.35): t = T(d); return np.sin(2 * np.pi * (f * t + 60 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 13) + .4 * fb(r.normal(size=len(t)), 200, 2500) * np.exp(-t * 45)
def pop(f=420): t = T(.12); return np.sin(2 * np.pi * (f * t + 2200 * t * t)) * np.exp(-t * 34)
def asa(): t = T(.09); return fb(r.normal(size=len(t)), 250, 2200) * np.sin(np.pi * t / .09) ** 1.5
def passo(): t = T(.12); return fb(r.normal(size=len(t)), 120, 1700) * np.exp(-t * 50) + .5 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 40)
def rangido(d): t = T(d); f = 260 + 90 * np.sin(t * 15) + 120 * t; return fb(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2600) * (.5 + .5 * np.sin(t * 46)) * np.sin(np.pi * t / d)
def pru(): t = T(.55); f = 330 + 40 * np.sin(2 * np.pi * 24 * t) - 60 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (.6 + .4 * np.sin(2 * np.pi * 24 * t)) * np.sin(np.pi * t / .55) ** .7
def desliza(f0, f1, d, h=3): t = T(d); f = f0 * (f1 / f0) ** (t / d); p = 2 * np.pi * np.cumsum(f) / SR; return sum(np.sin(p * k) / k ** 1.6 for k in range(1, h + 1)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .4
def pum_(d): t = T(d); f = 190 - 95 * t / d + 26 * np.sin(2 * np.pi * 9 * t); p = np.cumsum(f) / SR; return (fb(np.sign(np.sin(2 * np.pi * p)), 150, 1900) * .6 + sopro(d, 700, 6000)[:len(t)]) * np.minimum(1, (d - t) / .2)
SONS = dict(estica=lambda d=1: desliza(180, 420, d, 2) * (.7 + .3 * np.sin(T(d) * 60)), passo=lambda *_: passo(), nota=lambda m=60: corda(m, .5), suga=lambda d=.4: sopro(d, 500, 5000) + .5 * desliza(300, 1400, d), pop=lambda f=420: pop(f), gole=lambda *_: desliza(420, 130, .16), enche=lambda d=.3: .6 * rangido(d) + desliza(140, 320, d), sobe=lambda d=1: desliza(400, 900, d, 1) * (.8 + .2 * np.sin(T(d) * 38)), vento=lambda d=.3: sopro(d, 300, 4000), soluco=lambda *_: np.r_[desliza(260, 620, .09), desliza(620, 420, .06)], pum=pum_, baque=lambda *_: baque(), asa=lambda *_: asa(), pru=lambda *_: pru())
def nariz(): t = T(.34); return fb(r.normal(size=len(t)), 900, 4200) * np.sin(np.pi * t / .34) ** 1.5 * (.6 + .4 * np.sin(t * 95))
def assobio(d=.22): t = T(d); f = 1500 + 420 * np.sin(np.pi * t / d) + 18 * np.sin(t * 40); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** .5
SONS.setdefault("sopro_nariz", lambda *_: nariz()); SONS.setdefault("assobio", lambda d=.22: assobio(d)); SONS.setdefault("gota", lambda *_: pop(700) * .8); SONS.setdefault("pano", lambda *_: sopro(.3, 250, 1800)); SONS.setdefault("soluco", lambda *_: desliza(300, 760, .09))
CINE = 'VISUAL_ANTIGO' not in s; VOZ = acha('VOZ') if re.search(r'^VOZ = ', s, re.M) else []; PIANO = 'MUSICA = "piano"' in s
def tecla(m, d=3.2): t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.0 + .75 * k)) / k ** 1.7 for k in range(1, 8)) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .3)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); bt = 60 / 132
def corda(m, d=.5): t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (5 + 3 * k)) / k ** 1.3 for k in range(1, 7))
PIANO or [poe(a_, sopro(.22, 500, 6000), .10) for a_, *_ in LEG[1:]]
for t_, n_, g_, *r_ in SOM: poe(t_, SONS[n_](*r_[1:]), g_, r_[0] if r_ else 0)
AC = [(48, 64, 67, 72), (45, 64, 69, 72), (50, 65, 69, 74), (43, 62, 67, 71)]; n = 0
if PIANO:                                                                  # piano lento e espacado, melodia propria; cala quando o rosto desmonta e volta no abraco
    B_ = [(48, 55, 64), (45, 52, 60), (41, 48, 57), (43, 50, 59)]; ME = [(0, 0, 76), (0, 1.3, 74), (1, 0, 72), (1, 1.3, 69), (2, 0, 69), (2, 1.3, 72), (3, 0, 71), (6, .35, 76), (6, 1.4, 79), (7, 0, 77), (7, 1.2, 76)]
    for c_ in range(8):
        if c_ in (4, 5): poe(c_ * 2.45 + .4, tecla(B_[c_ % 4][1] + 12), .10, 0, M); continue
        [poe(.4 + c_ * 2.45 + k * .42, tecla(q), .20 if c_ < 6 else .26, -.15, M) for k, q in enumerate(B_[c_ % 4]) if .4 + c_ * 2.45 + k * .42 < DUR - .2]
    [poe(.4 + c_ * 2.45 + d_, tecla(m_), .22, .15, M) for c_, d_, m_ in ME if .4 + c_ * 2.45 + d_ < DUR - .2]; e_ = sum(np.pad(M, ((k_, 0), (0, 0)))[:len(M)] * g_ for k_, g_ in ((2500, .22), (5300, .16), (9100, .10))); M += e_
for i in range(0 if PIANO else int(DUR / bt * 2)):                                          # marchinha leve de cavaquinho, baixo e chocalho; para no baque
    t = i * bt / 2; a = AC[(i // 4) % 4]
    if any(a_ < t < b_ for a_, b_ in CALA): continue
    if i % 4 == 0: poe(t, corda(a[0], .5), .30, 0, M)
    if i % 4 == 2: poe(t, corda(a[0] + 7 - 12 * (a[0] > 46), .4), .20, 0, M)
    if i % 2 or i % 8 == 6: [poe(t + .008 * k, corda(q + 12, .22), .075, .25, M) for k, q in enumerate(a[1:])]
    poe(t, fb(r.normal(size=int(.05 * SR)), 5000, 12000) * np.exp(-T(.05) * 70), .10 if i % 2 else .05, -.3, M)
if VOZ:                                                                    # narracao pronta: VOZ = [(inicio, "/caminho/absoluto.wav", ganho)]; musica e efeitos abaixam sozinhos enquanto alguem fala
    N_ = np.zeros(len(X))
    for t_, arq, g_ in VOZ:
        q = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); i0 = int(t_ * SR); q = q[:len(N_) - i0]; N_[i0:i0 + len(q)] += q / max(1e-6, np.abs(q).max()) * g_
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    fala = np.clip(uniform_filter1d(maximum_filter1d(np.abs(N_)[::100], 150), 80) * 6, 0, 1); fala = np.repeat(fala, 100)[:len(N_)]; fala = np.pad(fala, (0, len(N_) - len(fala))); X = X * (1 - .55 * fala)[:, None] + N_[:, None]; M = M * (1 - .72 * fala)[:, None]
Y = (X + .55 * M)[:int(SR * DUR)]; Y = np.tanh(Y / np.abs(Y).max() * (.7 if PIANO else 1.5)) * .8; Y[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None]
w = wave.open(SAI + ".wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype("<i2").tobytes()); w.close()
W, H = 1080, 1920
F = next((q for q in (AQ + "/../fontes/Montserrat-Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(q))); import glob
F = next(q for q in ("/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", F) if os.path.exists(q)); fo = ImageFont.truetype(F, 78); COR = ["#FFD23F", "#5AD1FF", "#FF6FA8", "#7DE36B"]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-i", SAI + ".wav", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", SAI], stdin=subprocess.PIPE)
for f in range(int(DUR * 24)):
    I = np.asarray(Image.open(f"{Q}/{f:05d}.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; I = cor2.fecha(I) if CINE else cor2.antigo(I); I = Image.fromarray((I * 255).astype(np.uint8)); t = f / 24
    for a, b, tx, k in LEG:
        if tx and a <= t < b:
            pal = tx.split(); esp = fo.getlength(" "); L = sum(fo.getlength(q) for q in pal) + esp * (len(pal) - 1); e = min(1, .82 + (t - a) * 2.6); fz = ImageFont.truetype(F, int(78 * min(1, 960 / L) * e)); esp = fz.getlength(" "); L = sum(fz.getlength(q) for q in pal) + esp * (len(pal) - 1); x = (W - L) / 2; d = ImageDraw.Draw(I)
            for i, q in enumerate(pal): d.text((x, 1400), q, font=fz, fill=COR[LEG.index((a, b, tx, k)) % 4] if i == min(k, len(pal) - 1) else "white", stroke_width=9, stroke_fill="#101014", anchor="ls"); x += fz.getlength(q) + esp
    p.stdin.write(np.asarray(I).tobytes())
p.stdin.close(); print("FIM", p.wait(), os.path.basename(F))
