"""Som, legenda e fechamento da prova: python som2.py PASTA_QUADROS SAIDA.mp4 . Sons sintetizados aqui (nada de terceiros)."""
import sys, os, re, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); Q, SAI = sys.argv[1:3]; SR = 48000; DUR = 12.0; r = np.random.default_rng(3); X = np.zeros((int(SR * DUR) + SR, 2)); M = X.copy(); T = lambda d: np.arange(int(SR * d)) / SR
def fb(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def poe(t, y, g=1., pan=0., B=X): i = int(t * SR); y = y[:len(B) - i]; B[i:i + len(y), 0] += y * g * (1 - max(0, pan)); B[i:i + len(y), 1] += y * g * (1 + min(0, pan))
def sopro(d, a, b): t = T(d); return fb(r.normal(size=len(t)), a, b) * np.sin(np.pi * t / d) ** 2
def baque(f=70, d=.35): t = T(d); return np.sin(2 * np.pi * (f * t + 60 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 13) + .4 * fb(r.normal(size=len(t)), 200, 2500) * np.exp(-t * 45)
def pop(f=420): t = T(.12); return np.sin(2 * np.pi * (f * t + 2200 * t * t)) * np.exp(-t * 34)
def asa(): t = T(.09); return fb(r.normal(size=len(t)), 250, 2200) * np.sin(np.pi * t / .09) ** 1.5
def passo(): t = T(.12); return fb(r.normal(size=len(t)), 120, 1700) * np.exp(-t * 50) + .5 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 40)
def rangido(d): t = T(d); f = 260 + 90 * np.sin(t * 15) + 120 * t; return fb(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2600) * (.5 + .5 * np.sin(t * 46)) * np.sin(np.pi * t / d)
def pru(): t = T(.55); f = 330 + 40 * np.sin(2 * np.pi * 24 * t) - 60 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (.6 + .4 * np.sin(2 * np.pi * 24 * t)) * np.sin(np.pi * t / .55) ** .7
for t in (1.15, 2.2, 3.1, 4.15, 5.3, 7.0, 8.1, 9.2, 10.5): poe(t - .10, sopro(.24, 500, 6000), .16)
poe(.12, pop(), .35); poe(.95, rangido(1.0), .10); poe(1.9, rangido(1.15), .11); [poe(3.05 + i / 14, asa(), .7) for i in range(9)]; poe(3.40, pop(700), .45); poe(3.62, baque(), .75); poe(3.68, baque(85), .6, .3); [poe(5.3 + i / 14, asa(), .38, .3) for i in range(48)]; [poe(5.32 + i * .216, passo(), .55 if i % 2 else .45, -.2 if i % 2 else .2) for i in range(13)]; poe(8.05, sopro(1.1, 200, 3500), .45); poe(9.50, baque(55, .5), 1.); [poe(9.55, sopro(.5, 900, 7000), .16)]; [poe(9.7 + i / 14, asa(), .4) for i in range(4)]; poe(9.98, pop(900), .22); poe(10.75, pru(), .22); poe(11.35, pru(), .2)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); bt = 60 / 132
def corda(m, d=.5): t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (5 + 3 * k)) / k ** 1.3 for k in range(1, 7))
AC = [(48, 64, 67, 72), (45, 64, 69, 72), (50, 65, 69, 74), (43, 62, 67, 71)]; n = 0
for i in range(int(DUR / bt * 2)):                                          # marchinha leve de cavaquinho, baixo e chocalho; para no baque
    t = i * bt / 2; a = AC[(i // 4) % 4]
    if 3.38 < t < 5.25 or 9.4 < t < 10.45: continue
    if i % 4 == 0: poe(t, corda(a[0], .5), .30, 0, M)
    if i % 4 == 2: poe(t, corda(a[0] + 7 - 12 * (a[0] > 46), .4), .20, 0, M)
    if i % 2 or i % 8 == 6: [poe(t + .008 * k, corda(q + 12, .22), .075, .25, M) for k, q in enumerate(a[1:])]
    poe(t, fb(r.normal(size=int(.05 * SR)), 5000, 12000) * np.exp(-T(.05) * 70), .10 if i % 2 else .05, -.3, M)
Y = (X + .55 * M)[:int(SR * DUR)]; Y = np.tanh(Y / np.abs(Y).max() * 1.5) * .8; Y[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None]
w = wave.open(SAI + ".wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype("<i2").tobytes()); w.close()
s = open(AQ + "/cenas2/corre_pombo.py").read(); LEG = eval(re.search(r"^LEG = (.+)$", s, re.M).group(1)); W, H = 1080, 1920
F = next((q for q in (AQ + "/../fontes/Montserrat-Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(q))); import glob
F = next(q for q in ("/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", F) if os.path.exists(q)); fo = ImageFont.truetype(F, 78); COR = ["#FFD23F", "#5AD1FF", "#FF6FA8", "#7DE36B"]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-i", SAI + ".wav", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", SAI], stdin=subprocess.PIPE)
for f in range(int(DUR * 24)):
    I = np.asarray(Image.open(f"{Q}/{f:05d}.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; I = np.clip((I - .5) * 1.16 + .5, 0, 1); g = I.mean(2, keepdims=True); I = np.clip(g + (I - g) * 1.16, 0, 1); yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; I *= (1 - .16 * np.clip(xx ** 2 + yy ** 2 - .7, 0, 1.3))[..., None]; I = Image.fromarray((I * 255).astype(np.uint8)); t = f / 24
    for a, b, tx, k in LEG:
        if a <= t < b:
            pal = tx.split(); esp = fo.getlength(" "); L = sum(fo.getlength(q) for q in pal) + esp * (len(pal) - 1); e = min(1, .82 + (t - a) * 2.6); fz = ImageFont.truetype(F, int(78 * min(1, 960 / L) * e)); esp = fz.getlength(" "); L = sum(fz.getlength(q) for q in pal) + esp * (len(pal) - 1); x = (W - L) / 2; d = ImageDraw.Draw(I)
            for i, q in enumerate(pal): d.text((x, 1400), q, font=fz, fill=COR[LEG.index((a, b, tx, k)) % 4] if i == min(k, len(pal) - 1) else "white", stroke_width=9, stroke_fill="#101014", anchor="ls"); x += fz.getlength(q) + esp
    p.stdin.write(np.asarray(I).tobytes())
p.stdin.close(); print("FIM", p.wait(), os.path.basename(F))
