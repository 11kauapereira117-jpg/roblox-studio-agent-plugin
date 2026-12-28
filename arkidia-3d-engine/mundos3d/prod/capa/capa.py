"""Capa do Mundo do Teo (padrao aprovado em 28/12/2026): Teo no meio com contorno branco, dois dos lados sofrendo a regra, tempestade com rosto atras, texto grosso em cima.
/opt/arkidia/py/bin/python capa.py PASTA   (le PASTA/capa.json; como preencher: LEIA.md)"""
import json, os, random, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONTE = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + "/../../../fontes/FredokaForte.ttf"); PRONTA = os.path.dirname(os.path.abspath(__file__)) + "/tempestade_rosto.jpg"; P = sys.argv[1]; J = json.load(open(P + "/capa.json")); os.chdir(P); I = cv2.imread(J["bonecos"]); H, W = I.shape[:2]; X0, Y0, X1, Y1 = J["corte"]; S = 3
def recorte(caixa, certo, fora=None, verde=False):                            # separa um boneco do fundo; "certo" = retangulos que com certeza sao dele
    g = np.full((H, W), cv2.GC_BGD, np.uint8); a, b, c, e = caixa; g[b:e, a:c] = cv2.GC_PR_BGD
    if verde: t = cv2.inRange(cv2.cvtColor(I, cv2.COLOR_BGR2HSV), (76, 90, 60), (94, 255, 230)); l = np.zeros_like(t); l[b + 255:e, a:c] = 255; g[(t > 0) & (l > 0)] = cv2.GC_PR_FGD
    for q in certo:                                                          # 4 numeros = retangulo; 5 = elipse (x, y, meia largura, meia altura, giro)
        if len(q) == 5: cv2.ellipse(g, tuple(q[:2]), tuple(q[2:4]), q[4], 0, 360, cv2.GC_FGD, -1)
        else: a, b, c, e = q; g[b:e, a:c] = cv2.GC_FGD
    if fora is not None: g[fora > 0] = cv2.GC_BGD
    cv2.grabCut(I, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); m = np.where((g == 1) | (g == 3), 255, 0).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(m); m = np.where(lb == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
    return cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15))), cv2.MORPH_OPEN, np.ones((7, 7)))
T = recorte(J["teo"]["caixa"], J["teo"]["certo"], verde=True); LD = np.zeros_like(T)
for l in J["lados"]: LD = cv2.bitwise_or(LD, recorte(l["caixa"], l["certo"], T))
m = np.zeros((H, W), np.uint8)
for x, y, a, b, g in J["apaga"]: cv2.ellipse(m, (x, y), (a, b), g, 0, 360, 255, -1)      # tira olhos e boca do desenho para por os da capa
I = cv2.inpaint(I, m, 7, cv2.INPAINT_TELEA); bl = cv2.GaussianBlur(I, (0, 0), 7); mm = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255; I = (I * (1 - mm) + bl * mm).astype(np.uint8)
def rosto(tipo, c, ang):                                                      # desenha em pe e gira junto com a cabeca
    q = Image.new("RGBA", (420 * S, 420 * S)); d = ImageDraw.Draw(q); o = 210 * S; E = lambda x, y, a, b, **k: d.ellipse([o + (x - a) * S, o + (y - b) * S, o + (x + a) * S, o + (y + b) * S], **k); PR = (24, 18, 22, 255)
    arma = (250, 250, 250, 255) if tipo == "T" else PR
    if tipo == "T":                                                           # oculos brancos do Teo: aro grosso com risco escuro por fora e por dentro
        d.line([(o - 101 * S, o - 26 * S), (o + 101 * S, o - 26 * S)], fill=PR, width=15 * S); d.line([(o - 101 * S, o - 26 * S), (o + 101 * S, o - 26 * S)], fill=arma, width=9 * S)
        Q = lambda s, e, r, cor: d.rounded_rectangle([o + (43 * s - 35 - e) * S, o + (-14 - 32 - e) * S, o + (43 * s + 35 + e) * S, o + (-14 + 32 + e) * S], r * S, fill=cor)
        for e, r, cor in ((13, 24, PR), (10.5, 22, arma), (1, 16, (214, 160, 122, 255)), (0, 15, (246, 196, 158, 255))): [Q(s, e, r, cor) for s in (-1, 1)]
    for s in (-1, 1):
        x = (43 if tipo == "T" else 41) * s; R = dict(D=(37, 37), T=(34, 31), P=(38, 40))[tipo]
        E(x, -14, R[0] + (2.5 if tipo == "T" else 5), R[1] + (2.5 if tipo == "T" else 5), fill=PR); E(x, -14, *R, fill=(255, 255, 255, 255))
        px, py, pr = dict(D=(x - 4 * s, -20, 9), T=(x + 11, -13, 14), P=(x - 6 * s, -12, 7.5))[tipo]; E(px, py, pr, pr * 1.1, fill=PR); E(px - pr * .35, py - pr * .4, pr * .32, pr * .32, fill=(255, 255, 255, 255))
        yb = dict(D=(-72, -58), T=(-66, -70), P=(-76, -62))[tipo]; a, b = (yb if tipo != "T" else ((yb[0] - 6, yb[1] - 6) if s < 0 else (yb[0], yb[1]))); d.line([(o + (x - s * 24) * S, o + a * S), (o + (x + s * 24) * S, o + b * S)], fill=(70, 38, 24, 255) if tipo != "P" else (225, 225, 230, 255), width=9 * S)
    if tipo != "T": d.line([(o - 6 * S, o - 16 * S), (o + 6 * S, o - 16 * S)], fill=arma, width=6 * S)
    if tipo == "D":                                                           # choro: boca torta aberta e lagrimas em cachoeira
        d.pieslice([o - 34 * S, o + 24 * S, o + 34 * S, o + 98 * S], 180, 360, fill=PR); d.pieslice([o - 22 * S, o + 44 * S, o + 22 * S, o + 80 * S], 180, 360, fill=(226, 84, 92, 255)); d.rounded_rectangle([o - 22 * S, o + 29 * S, o + 22 * S, o + 37 * S], 4 * S, fill="white")
        for s in (-1, 1): d.rounded_rectangle([o + (44 * s - 13) * S, o + 14 * S, o + (44 * s + 13) * S, o + 92 * S], 12 * S, fill=(92, 200, 255, 245), outline=(24, 110, 190, 255), width=3 * S); d.rounded_rectangle([o + (44 * s - 6) * S, o + 22 * S, o + (44 * s - 1) * S, o + 76 * S], 3 * S, fill=(225, 246, 255, 255))
    if tipo == "P": d.ellipse([o - 28 * S, o + 28 * S, o + 28 * S, o + 92 * S], fill=PR); d.chord([o - 19 * S, o + 58 * S, o + 19 * S, o + 90 * S], 0, 360, fill=(226, 84, 92, 255)); d.rounded_rectangle([o - 17 * S, o + 34 * S, o + 17 * S, o + 43 * S], 4 * S, fill="white")
    if tipo == "T":                                                           # sorriso amarelo de quem foi pego
        d.rounded_rectangle([o - 40 * S, o + 32 * S, o + 40 * S, o + 62 * S], 14 * S, fill="white", outline=PR, width=5 * S); d.line([(o - 38 * S, o + 47 * S), (o + 38 * S, o + 47 * S)], fill=PR, width=3 * S); [d.line([(o + k * S, o + 34 * S), (o + k * S, o + 60 * S)], fill=PR, width=3 * S) for k in (-24, -8, 8, 24)]
    return q.rotate(-ang, resample=Image.BICUBIC).resize((420, 420), Image.LANCZOS), (int(c[0] - 210), int(c[1] - 210))
def gota(d, x, y, r): d.polygon([(x, y - 2.1 * r), (x - r * .86, y - r * .4), (x + r * .86, y - r * .4)], fill=(92, 200, 255, 255)); d.ellipse([x - r, y - r, x + r, y + r], fill=(92, 200, 255, 255)); d.ellipse([x - r * .55, y - r * .3, x - r * .1, y + r * .5], fill="white")
def viva(im, s, v): h = np.asarray(im.convert("HSV")).astype(float).copy(); h[..., 1] = np.clip(h[..., 1] * s, 0, 255); h[..., 2] = np.clip(h[..., 2] * v, 0, 255); return Image.fromarray(h.astype(np.uint8), "HSV").convert("RGBA")
def corta(im): return im.crop((X0, Y0, X1, Y1)).resize((1920, 1080), Image.LANCZOS)
def sobe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
cor = viva(Image.fromarray(cv2.cvtColor(I, cv2.COLOR_BGR2RGB)), 1.18, 1.07); random.seed(4)
# fundo: tempestade em 3D, com a cidade do episodio dos dois lados, azulada e sumindo na nevoa em direcao ao rosto
f = np.asarray(Image.open(J.get("tempestade") or PRONTA).convert("RGB").resize((1920, 1080), Image.LANCZOS)).astype(float); yy, xx = np.mgrid[0:1080, 0:1920]
if J.get("cidade"):
    c = np.asarray(corta(Image.open(J["cidade"]).convert("RGB")).filter(ImageFilter.GaussianBlur(1.6))).astype(float); g = c.mean(2, keepdims=True); c = (g + (c - g) * 1.05) * np.array(J.get("tom", [.66, .78, 1.10])); K = J["nevoa"]
    al = np.maximum(1 - sobe(*K["esq"], xx), sobe(*K["dir"], xx)) * sobe(*K["alto"], yy) * (1 - sobe(*K["agua"], yy)); f = f * (1 - al[..., None]) + c * al[..., None]
br = np.clip(f.max(2) - 205, 0, 50) / 50 * (yy < 660); gl = cv2.GaussianBlur((f * br[..., None]).astype(np.float32), (0, 0), 34) * 1.5 + cv2.GaussianBlur((f * br[..., None]).astype(np.float32), (0, 0), 9) * .5; f = 255 - (255 - np.clip(f, 0, 255)) * (255 - np.clip(gl, 0, 255)) / 255      # brilho dos olhos e raios
f = np.clip(f, 0, 255) / 255; f = 255 * (f * .45 + .55 * f * f * (3 - 2 * f)) * 1.06      # contraste
f *= (1 - .22 * sobe(.70, 1.2, np.hypot((xx - 960) / 960, (yy - 560) / 640)))[..., None]
base = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA")
def chuva(n, l0, l1, larg, alfa):
    q = Image.new("RGBA", base.size); d = ImageDraw.Draw(q)
    for _ in range(n): x, y, l = random.randrange(-40, 2000), random.randrange(-60, 1080), random.randrange(l0, l1); d.line([(x, y), (x - l * .24, y + l)], fill=(205, 230, 255, alfa), width=larg)
    base.alpha_composite(q)
chuva(420, 24, 60, 2, 95)
def camada(im, mk, borda=0, cor_=None):
    k = Image.fromarray(cv2.dilate(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (borda, borda))) if borda else mk).filter(ImageFilter.GaussianBlur(1.5)); q = Image.new("RGBA", im.size, cor_) if cor_ else im.copy(); q.putalpha(k); return q
def luz(mk, cor_, r, f_): k = Image.fromarray(cv2.dilate(mk, np.ones((21, 21)))).filter(ImageFilter.GaussianBlur(r)); q = Image.new("RGBA", (W, H), cor_); q.putalpha(k.point(lambda v: int(v * f_))); base.alpha_composite(corta(q))
def cola(im): base.alpha_composite(corta(im))
luz(LD, (6, 12, 34, 255), 16, .6); cola(camada(cor, LD)); q = Image.new("RGBA", (W, H))
for l in J["lados"]: z, p = rosto(l["cara"], *l["rosto"]); q.alpha_composite(z, p)
cola(q); luz(T, (150, 240, 215, 255), 20, .6); cola(camada(cor, T, 17, (255, 255, 255, 255))); cola(camada(cor, T)); q = Image.new("RGBA", (W, H)); z, p = rosto("T", *J["teo"]["rosto"]); q.alpha_composite(z, p); d = ImageDraw.Draw(q); [gota(d, *g) for g in J.get("suor", [])]; cola(q); chuva(46, 40, 90, 3, 120)
# onda com espuma passando na frente deles, no rodape
x_ = np.arange(1920); cr = 1036 + 9 * np.sin(x_ / 71) + 6 * np.sin(x_ / 29 + 1) + 14 * np.sin(x_ / 233 + 2) + J.get("onda", 0); ag = np.clip(f, 0, 255)[800:960][::-1]; o_ = np.zeros((1080, 1920, 4), np.uint8); o_[920:1080, :, :3] = np.clip(ag * 1.15 + 12, 0, 255); o_[..., 3] = np.clip((yy - cr[None]) * 90, 0, 255); base.alpha_composite(Image.fromarray(o_, "RGBA"))
q = Image.new("RGBA", (3840, 2160)); d = ImageDraw.Draw(q)
for k in range(2600):
    x = random.randrange(1920); y = cr[x] + abs(random.gauss(0, 9)) - 2; r = random.uniform(1, 5.5) * (1 if y < cr[x] + 12 else .6); d.ellipse([2 * (x - r * 1.5), 2 * (y - r), 2 * (x + r * 1.5), 2 * (y + r)], fill=(232, 248, 255, random.randrange(110, 245)))
for k in range(150):                                                          # respingos em volta de cada um
    x = int(random.choice(J.get("respingo", [230, 520, 1390, 1670])) + random.gauss(0, 46)) % 1920; y = cr[x] - abs(random.gauss(0, 34)); r = random.choice((1, 1.4, 1.8, 2.4, 3.6)); d.ellipse([2 * (x - r), 2 * (y - r * 1.2), 2 * (x + r), 2 * (y + r * 1.2)], fill=(226, 246, 255, 225))
base.alpha_composite(q.resize((1920, 1080), Image.LANCZOS))
# texto grosso: branco + verde do Teo, borda preta
out = base.filter(ImageFilter.UnsharpMask(2, 60, 2)); d = ImageDraw.Draw(out); a, b = J["texto"]; tam = 236; F = FONTE
while True:
    ft = ImageFont.truetype(F, tam); w = d.textlength(a + b, ft)
    if w < 1500: break
    tam -= 6
x = (1920 - w) / 2; L = ((a, x, "white"), (b, x + d.textlength(a, ft), (40, 232, 170)))
for t, X, c in L: d.text((X + 5, -2), t, font=ft, fill="black", stroke_width=22, stroke_fill="black")
for t, X, c in L: d.text((X, -12), t, font=ft, fill=c)
o_ = out.convert("RGB"); o_.save("capa.png"); o_.resize((1280, 720), Image.LANCZOS).save("capa.jpg", quality=93); print("capa pronta")
