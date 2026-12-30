"""FECHA 4: som + legenda + video final, em 4 partes ao mesmo tempo. python fecha4.py CENA PASTA_QUADROS SAIDA.mp4 [VOZ.wav]
A cena declara LEG = [(ini, fim, "TEXTO", palavra colorida[, altura em pontos, 1405 se faltar])], SOM, CALA, CORTES (segundos), PASSOS = [(ini, fim, passos/s, volume, lado)], TRILHA e, se quiser, GRANDE = {"PARTE 2?"} (letra maior no meio). Sai em -14 LUFS e mais uma copia _leve."""
import sys, os, re, subprocess, multiprocessing as mp, numpy as np
RAP = os.environ.get('MODO') == 'rapido'                                       # cor antes de ampliar e gravacao mais leve
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
EXTRA = '''
def _env(t, a, b): return np.minimum(1, t / a) * np.exp(-t * b)
def chuva_(d=1.5): t = T(d); x = fb(r.normal(size=len(t)), 1400, 9000) * .5 + fb(r.normal(size=len(t)), 300, 1200) * .25; return x * np.minimum(1, np.minimum(t / .08, (d - t) / .12))
def rasgo_(d=.55): t = T(d); g = np.repeat(r.uniform(.2, 1, int(d * 170) + 2), int(SR / 170) + 1)[:len(t)]; return fb(r.normal(size=len(t)), 1800, 11000) * g * (.4 + .9 * t / d) * np.minimum(1, (d - t) / .03)
def motor_(d=1.5): t = T(d); f = 78 + 34 * t / d + 6 * np.sin(2 * np.pi * 5 * t); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sign(np.sin(p)) * .35 + np.sin(p * 2) * .3 + fb(r.normal(size=len(t)), 90, 700) * .5) * np.sin(np.pi * t / d) ** .7
def latido_(f=150): t = T(.42); q = f * (1 + .9 * np.exp(-t * 16)) * (1 - .35 * t); p = 2 * np.pi * np.cumsum(q) / SR; return (sum(np.sin(p * k) / k ** .8 for k in range(1, 9)) * .5 + fb(r.normal(size=len(t)), 300, 2400) * .7) * _env(t, .012, 9)
def pisada_(g=1.): t = T(.8); return (np.sin(2 * np.pi * (34 * t + 50 * (1 - np.exp(-t * 26)) / 26)) * np.exp(-t * 6) + .35 * fb(r.normal(size=len(t)), 60, 900) * np.exp(-t * 9)) * g
def porta_(): t = T(.5); return rangido(.5) * .25 * np.exp(-t * 3) + np.roll(baque(95, .5)[:len(t)] * .8, int(.28 * SR)) * (t > .28)
def papel_(d=.25): t = T(d); return fb(r.normal(size=len(t)), 2500, 9000) * np.abs(np.sin(2 * np.pi * 9 * t)) ** 3 * np.sin(np.pi * t / d)
def grito_(d=.7): t = T(d); f = 520 + 260 * np.sin(np.pi * t / d) + 22 * np.sin(2 * np.pi * 7 * t); p = 2 * np.pi * np.cumsum(f) / SR; return fb(sum(np.sin(p * k) / k for k in range(1, 8)), 500, 3200) * np.sin(np.pi * t / d) ** .5
def corte_(d=.24): t = T(d); x = r.normal(size=len(t)); k = (t / d)[:]; return (fb(x, 500, 2200) * (1 - k) + fb(x, 1800, 7000) * k) * np.sin(np.pi * k ** 1.6) ** 1.5
def vozes_(d=2.): t = T(d); return sum(fb(r.normal(size=len(t)), a, a * 1.5) * (.5 + .5 * np.sin(2 * np.pi * v * t + a)) ** 2 for a, v in ((260, 3.1), (420, 4.3), (640, 5.2), (900, 3.7))) * np.minimum(1, np.minimum(t / .2, (d - t) / .2)) * .5
SONS.update(chuva_=chuva_, rasgo=rasgo_, motor=motor_, latido=latido_, pisada=pisada_, porta=porta_, papel=papel_, grito=grito_, corte=corte_, vozes=vozes_)
_a = lambda n, v: acha(n) if re.search(rf"^{n} = ", s, re.M) else v
import glob as gl_
def real_(q): x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", q, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float); return x / max(1e-6, np.abs(x).max())
SONS.update({"real_" + os.path.basename(q)[:-4]: (lambda q=q: real_(q)) for q in gl_.glob(AQ + "/sons/*.ogg")}); REAL = any(z[1][:5] == "real_" for z in SOM)   # regra do dono (30/12/2026): so gravacao real CC0, no maximo uma a cada 3 s
if REAL: Z_ = sorted(z[0] for z in SOM); assert all(z[1][:5] == "real_" for z in SOM) and all(b - a >= 3 for a, b in zip(Z_, Z_[1:])), "SOM: so real_, com 3 s ou mais entre um e outro"
else: SOM = list(SOM) + [(max(0, c - .10), "corte", .55, (-.35, .35)[i % 2]) for i, c in enumerate(_a("CORTES", [])) if c > 0] + [(t_, "passo", v_, l_) for a_, b_, n_, v_, l_ in _a("PASSOS", []) for t_ in np.arange(a_, b_, 1 / n_)]
'''
def pega(cena): return open(next(q for q in (f"{AQ}/cenas2/{cena}.py", f"{AQ}/{cena}.py") if os.path.exists(q))).read()
def acha(s, n, p=None): m = re.search(rf"^{n} = (.+)$", s, re.M); return eval(m.group(1)) if m else p
def parte(a):
    import cor2; from PIL import Image, ImageDraw, ImageFont
    Q, LEG, GR, f0, f1, sai, FT = a; W, H = 1080, 1920; COR = ["#FFD23F", "#5AD1FF", "#FF7AB0", "#7DE36B", "#FF9A3D", "#B98CFF"]; fo = ImageFont.truetype(FT, 86)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-threads", "1", "-crf", "16" if RAP else "17", "-preset", "veryfast" if RAP else "medium", "-pix_fmt", "yuv420p", "-video_track_timescale", "24000", sai], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        I = np.asarray(Image.open(f"{Q}/{f:05d}.png").convert("RGB") if RAP else Image.open(f"{Q}/{f:05d}.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; I = Image.fromarray(((cor2.fecha if os.environ.get("COR") == "antiga" else cor2.suave)(I) * 255).astype(np.uint8)); I = I.resize((W, H), Image.LANCZOS) if RAP else I; t = f / 24; d = ImageDraw.Draw(I)
        for n, (i, b, tx, k, *yy) in enumerate(LEG):
            if not tx or not i <= t < b: continue
            g = tx in GR; e = min(1, .86 + (t - i) * 2.4); base = 190 if g else 86; fz = ImageFont.truetype(FT, base); pal = tx.split(); L = fz.getlength(tx); fz = ImageFont.truetype(FT, max(8, int(base * min(1, 960 / L) * e))); L = fz.getlength(tx); x = (W - L) / 2; y = yy[0] if yy else 1010 if g else 1405
            for j, q in enumerate(pal): d.text((x, y), q, font=fz, fill=COR[n % 6] if j == min(k, len(pal) - 1) else "white", stroke_width=14 if g else 9, stroke_fill="#14141A", anchor="ls"); x += fz.getlength(q + " ")
        p.stdin.write(np.asarray(I).tobytes())
    p.stdin.close(); return p.wait()
if __name__ == "__main__":
    import time; T0 = time.time(); CE, Q, SAI = sys.argv[1:4]; s = pega(CE); LEG, GR = acha(s, "LEG"), acha(s, "GRANDE", set()); DUR = float(LEG[-1][1]); N = int(round(DUR * 24)); falta = [f for f in range(N) if not os.path.exists(f"{Q}/{f:05d}.png")]
    if falta: sys.exit(f"FALTAM {len(falta)} quadros, o primeiro e {falta[0]}")
    A = open(AQ + "/som3.py").read(); A = A[:A.index("\nW, H = ")]; m = "\nfor t_, n_, g_, *r_ in SOM:"; assert A.count(m) == 1; A = A.replace(m, "\n" + EXTRA + m)
    if len(sys.argv) > 4: v = f'[(0.0, "{sys.argv[4]}", .9)]'; A = A.replace(m, f"\nVOZ = {v}" + m)
    tmp = SAI + ".p"; os.makedirs(tmp, exist_ok=True); sys.argv = ["som3.py", CE, Q, tmp + "/som"]; exec(compile(A, AQ + "/som3.py", "exec"), {"__file__": AQ + "/som3.py", "__name__": "som"})
    from glob import glob; FT = next(q for q in glob(AQ + "/../../fontes/Inter-Black.otf") + ["/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(q))
    z = [round(N * i / 4) for i in range(5)]; J = [(Q, LEG, GR, z[i], z[i + 1], f"{tmp}/{i}.mp4", FT) for i in range(4) if z[i] < z[i + 1]]
    with mp.get_context("spawn").Pool(4) as P: R = P.map(parte, J)
    assert not any(R), "um pedaco do video falhou"; open(tmp + "/l.txt", "w").write("".join(f"file '{os.path.abspath(j[5])}'\n" for j in J)); ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
    o = subprocess.run(["ffmpeg", "-i", tmp + "/som.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; l = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
    ff("-f", "concat", "-safe", "0", "-i", tmp + "/l.txt", "-i", tmp + "/som.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={-14 - l:.1f}dB,alimiter=limit=.89:level=0", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.3f}", "-movflags", "+faststart", SAI); ff("-i", SAI, "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-c:a", "copy", "-movflags", "+faststart", SAI.replace(".mp4", "_leve.mp4"))
    print("FECHOU", N, "quadros em", round(time.time() - T0), "s; volume antes", l)
