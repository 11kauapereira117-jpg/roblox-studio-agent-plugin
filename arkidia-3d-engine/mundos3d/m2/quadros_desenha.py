"""Desenha os 6 quadros engracados (versoes proprias, sem foto) em base/quadros: /opt/arkidia/py/bin/python quadros_desenha.py"""
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); S = 2; W, H = 600, 760; FT = AQ + "/../../fontes/"
def folha(w=W, h=H, cor="#fff"): I = Image.new("RGB", (w * S, h * S), cor); return I
class P:
    def __init__(s, w=W, h=H, cor="#ffffff"): s.w, s.h = w, h; s.I = folha(w, h, cor); s.d = ImageDraw.Draw(s.I)
    def e(s, x, y, a, b, c, g=0):
        if not g: s.d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=c)
        else: t = np.linspace(0, 2 * np.pi, 60); r = np.radians(g); s.p([(x + a * np.cos(q) * np.cos(r) - b * np.sin(q) * np.sin(r), y + a * np.cos(q) * np.sin(r) + b * np.sin(q) * np.cos(r)) for q in t], c)
    def p(s, L, c): s.d.polygon([(x * S, y * S) for x, y in L], fill=c)
    def l(s, L, c, w): s.d.line([(x * S, y * S) for x, y in L], fill=c, width=int(w * S), joint="curve"); [s.e(x, y, w / 2, w / 2, c) for x, y in (L[0], L[-1])]
    def r(s, x0, y0, x1, y1, c, q=0): s.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], q * S, fill=c)
    def t(s, x, y, tx, tam, c, f="LilitaOne.ttf", ct=None, w=0, g=0):
        F = ImageFont.truetype(FT + f, tam * S)
        if not g: s.d.text((x * S, y * S), tx, font=F, fill=c, anchor="mm", stroke_width=w * S, stroke_fill=ct); return
        q = Image.new("RGBA", s.I.size, (0, 0, 0, 0)); ImageDraw.Draw(q).text((x * S, y * S), tx, font=F, fill=c, anchor="mm", stroke_width=w * S, stroke_fill=ct); q = q.rotate(g, center=(x * S, y * S), resample=3); s.I.paste(q, (0, 0), q); s.d = ImageDraw.Draw(s.I)
    def suave(s, fn, raio):                                                  # mancha macia (sombra, luz)
        a = s.I.copy(); d = s.d; s.d = ImageDraw.Draw(s.I); fn(); b = s.I; m = Image.fromarray((np.abs(np.asarray(a).astype(int) - np.asarray(b)).max(2) > 0).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(raio * S)); a.paste(b, (0, 0), m); s.I = a; s.d = ImageDraw.Draw(a)
    def fim(s, n, tinta=1.):
        a = np.asarray(s.I.resize((s.w, s.h), 1)).astype(np.float32); r = np.random.default_rng(3)
        if tinta:
            h, w = a.shape[:2]; n1 = cv2.GaussianBlur(r.normal(size=(h, w)).astype(np.float32), (0, 0), 5) * 14; n2 = cv2.GaussianBlur(r.normal(size=(h, w)).astype(np.float32), (0, 0), 5) * 14; Y, X = np.mgrid[:h, :w].astype(np.float32); a = cv2.remap(a, X + n1 * .9 * tinta, Y + n2 * .9 * tinta, 1, borderMode=2)
            k = cv2.GaussianBlur(r.normal(size=(h, w)).astype(np.float32), (0, 0), sigmaX=7, sigmaY=1.1); a = a * (1 + .035 * tinta * (k / k.std()))[..., None]
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{AQ}/base/quadros/{n}.png", optimize=True)
def degrade(p, y0, y1, a, b):
    from PIL import ImageColor as C; a, b = np.array(C.getrgb(a)), np.array(C.getrgb(b))
    for y in range(int(y0), int(y1)): k = (y - y0) / (y1 - y0); p.r(0, y, p.w, y + 1, tuple((a + (b - a) * k).astype(int)))
def olho(p, x, y, a, b, iris="#4a2a12", ox=0, oy=0, pu=.55): p.e(x, y, a, b, "#fffaf0"); p.e(x + ox * a, y + oy * b, a * pu, a * pu, iris); p.e(x + ox * a, y + oy * b, a * pu * .6, a * pu * .6, "#120a08"); p.e(x + ox * a - a * .2, y + oy * b - a * .22, a * .15, a * .15, "#ffffff")
# 1 ---- a pose famosa, com cara de cachorro caramelo
p = P(); degrade(p, 0, 330, "#8fa58a", "#c9b878"); degrade(p, 330, 760, "#8a7a44", "#3a2f1e")
p.p([(0, 300), (90, 190), (150, 260), (210, 210), (260, 330), (0, 400)], "#6f8a80"); p.p([(600, 280), (520, 170), (450, 250), (400, 330), (600, 400)], "#64807a"); p.l([(0, 420), (70, 390), (40, 340), (110, 320)], "#c7a45e", 16); p.l([(600, 430), (540, 390), (575, 350), (500, 330)], "#8fb0a6", 18)
p.r(0, 440, 600, 470, "#6b4a2a"); p.e(300, 760, 260, 330, "#2b2118"); p.e(300, 330, 175, 215, "#24170f"); p.p([(130, 330), (120, 560), (200, 620), (400, 620), (480, 560), (470, 330)], "#24170f")
p.p([(215, 480), (385, 480), (430, 570), (300, 620), (170, 570)], "#d79a4e"); [p.l([(170 + i * 8, 572 + i * 10), (300, 622 + i * 12), (430 - i * 8, 572 + i * 10)], c, 5) for i, c in enumerate(("#8a6a34", "#5d4722", "#8a6a34"))]
p.p([(170, 180), (120, 350), (165, 400), (215, 300)], "#a8642a"); p.p([(430, 180), (480, 350), (435, 400), (385, 300)], "#a8642a")
p.e(300, 290, 128, 158, "#dd9d4c"); p.suave(lambda: p.e(300, 200, 90, 60, "#efbd72"), 22); p.e(300, 385, 82, 72, "#f4dcb0"); p.p([(280, 150), (320, 150), (330, 330), (270, 330)], "#f0c888")
[p.e(x, 268, 34, 13, "#c5853a") for x in (242, 358)]; [olho(p, x, 278, 27, 22, ox=.28, oy=-.02) for x in (242, 358)]; [p.p([(x - 32, 270), (x, 250), (x + 32, 270), (x + 30, 262), (x, 240), (x - 30, 262)], "#a8642a") for x in (242, 358)]
p.e(300, 350, 34, 25, "#1c1210"); p.e(290, 342, 9, 6, "#7c6a66"); p.l([(300, 374), (300, 402)], "#3a221a", 5); p.l([(240, 402), (262, 418), (300, 404), (338, 418), (362, 396)], "#3a221a", 6); [p.e(x, y, 3, 3, "#9a6a3a") for x, y in ((250, 380), (262, 392), (350, 380), (338, 392))]
p.e(240, 690, 105, 38, "#dd9d4c", -8); p.e(350, 700, 105, 34, "#d08f40", 10); [p.l([(160 + i * 16, 700 - i * 3), (150 + i * 16, 716 - i * 3)], "#8a5420", 5) for i in range(3)]; p.fim("caramelo", 1.2)
# 2 ---- o susto do Teo com o boleto
p = P(cor="#e8762c"); r = np.random.default_rng(1); X = np.linspace(-20, 620, 80)
for i in range(26): y = -20 + i * 13; c = ["#e4572e", "#f3a02f", "#f8c94a", "#d63f2c", "#f08a2a", "#6f9ab8"][i % 6]; p.l([(x, y + 22 * np.sin(x * .010 + i * .33) + 10 * np.sin(x * .021 + i)) for x in X], c, 14)
for i in range(24): c = ["#1f3f66", "#2f6a8a", "#16304f", "#4a8a90", "#28507a"][i % 5]; p.l([(x, 330 + i * 16 + 34 * np.sin(x * .011 + i * .24) - max(0, x - 330) * .30) for x in X], c, 17)
p.p([(-10, 470), (610, 800), (-10, 800)], "#8a5230"); [p.l([(-10, 500 + i * 46), (420 - i * 60, 760)], ["#6f3f26", "#a5683c"][i % 2], 7) for i in range(6)]; p.l([(-10, 440), (560, 770)], "#5a301c", 20); p.l([(-10, 380), (610, 720)], "#74432a", 14)
[(p.r(x, y, x + 12, y + 46, "#1a1a26", 6), p.e(x + 6, y - 5, 8, 9, "#1a1a26")) for x, y in ((62, 372), (92, 384))]
p.p([(215, 790), (225, 560), (270, 510), (390, 510), (430, 565), (440, 790)], "#06a59b"); p.l([(328, 520), (328, 780)], "#f4f2ea", 9); p.p([(268, 512), (328, 560), (390, 512), (328, 535)], "#f4f2ea")
p.r(212, 265, 448, 520, "#e9b58f", 62); p.r(204, 225, 456, 305, "#06a59b", 36); p.r(190, 292, 440, 318, "#058a82", 12); p.r(290, 222, 352, 296, "#f4f2ea", 8); p.p([(214, 316), (446, 316), (440, 338), (400, 326), (360, 342), (320, 326), (270, 342), (220, 328)], "#5a3420")
[olho(p, x, 375, 34, 42, "#6b3f1d", 0, .05, .36) for x in (278, 382)]; [p.l([(x - 30, 330 - s * 3), (x + 30, 330 + s * 3)], "#3a2014", 8) for x, s in ((278, -4), (382, 4))]; p.e(330, 468, 34, 47, "#2a0c10"); p.e(330, 496, 21, 15, "#c9505a")
p.r(172, 370, 222, 470, "#e0a77f", 24); p.l([(196, 460), (190, 560), (240, 640)], "#06a59b", 46); p.l([(440, 640), (470, 600), (468, 560)], "#06a59b", 46)
p.p([(392, 470), (560, 440), (590, 640), (424, 672)], "#fffdf2"); p.p([(396, 474), (558, 444), (564, 484), (402, 514)], "#e4483e"); p.t(481, 480, "BOLETO", 34, "#fff", g=10); [p.l([(414 + i, 540 + i * 24 - i * 0), (556, 516 + i * 24)], "#9aa3b5", 6) for i in range(2)]; [p.l([(428 + i * 12, 600 - i * 2.1), (434 + i * 12, 640 - i * 2.1)], "#15151c", [3, 6, 4][i % 3]) for i in range(12)]; p.e(446, 560, 26, 22, "#e0a77f"); p.fim("susto", 1.1)
# 3 ---- capivara de oculos: SEXTOU
p = P(); degrade(p, 0, 430, "#ff5f7e", "#ffc65a"); p.e(300, 330, 190, 190, "#ffe58a"); [p.r(100, y, 500, y + 7 + i * 2, "#ff9f6a") for i, y in enumerate((360, 386, 412))]; degrade(p, 430, 760, "#18a9a0", "#0d6b7a"); [p.l([(x, y), (x + w, y)], "#7ce0d2", 5) for x, y, w in ((30, 470, 90), (470, 490, 100), (60, 560, 60), (500, 600, 70), (20, 660, 80))]
for s, x in ((1, 40), (-1, 560)):
    p.l([(x, 760), (x + s * 22, 500), (x + s * 14, 200)], "#6b3f2a", 20); [p.p([(x + s * 14, 200), (x + 14 * s + 130 * np.cos(a), 190 + 90 * np.sin(a) - 20), (x + 14 * s + 118 * np.cos(a + .28), 215 + 90 * np.sin(a + .28))], "#1f7a4a") for a in np.arange(-3.4, .6, .55)]
p.e(300, 700, 235, 230, "#8a5a34"); p.suave(lambda: p.e(300, 640, 140, 120, "#a87442"), 30); [p.e(x, 262, 34, 32, "#6b4226") for x in (208, 392)]; [p.e(x, 266, 18, 17, "#4a2a18") for x in (208, 392)]
p.r(180, 255, 420, 545, "#9a683c", 100); p.r(188, 385, 412, 552, "#ad7a4a", 74); p.suave(lambda: p.e(300, 300, 74, 40, "#bb8a56"), 18)
p.r(172, 322, 290, 398, "#14141c", 24); p.r(310, 322, 428, 398, "#14141c", 24); p.r(280, 334, 320, 350, "#14141c"); [p.p([(x, 332), (x + 34, 332), (x + 8, 390), (x - 14, 390)], "#4a6aa0") for x in (200, 338)]
[p.e(x, 452, 13, 17, "#3a2114") for x in (268, 332)]; p.l([(300, 480), (300, 506)], "#4a2a18", 6); p.l([(240, 500), (270, 520), (300, 508), (330, 520), (368, 490)], "#4a2a18", 7)
p.e(300, 598, 30, 24, "#ffcf3a"); p.l([(190, 560), (240, 592), (300, 604), (360, 592), (410, 560)], "#ffcf3a", 9)
p.l([(478, 560), (478, 640)], "#ffe9b0", 6); p.p([(438, 560), (520, 560), (508, 650), (450, 650)], "#ffb02a"); p.e(479, 560, 41, 11, "#ffd96a"); p.l([(490, 555), (520, 490)], "#e4483e", 7); p.e(444, 554, 19, 19, "#8ed14a")
p.t(300, 128, "SEXTOU", 142, "#ffffff", ct="#7a1f5c", w=11, g=4); p.fim("sextou", .5)
# 4 ---- chinelo voador de mae
p = P(cor="#3a1420"); [p.p([(300, 380), (300 + 900 * np.cos(a), 380 + 900 * np.sin(a)), (300 + 900 * np.cos(a + .13), 380 + 900 * np.sin(a + .13))], "#7a2434") for a in np.arange(0, 6.28, .262)]; p.suave(lambda: p.e(300, 380, 170, 170, "#e8a13a"), 60)
[p.l([(20 + i * 14, 690 - i * 62), (210 + i * 10, 560 - i * 50)], ["#fff1c8", "#f6c65a"][i % 2], 9 - i) for i in range(6)]
def gir(L, a=-38, c=(330, 350)): a = np.radians(a); return [(c[0] + x * np.cos(a) - y * np.sin(a), c[1] + x * np.sin(a) + y * np.cos(a)) for x, y in L]
t = np.linspace(0, 2 * np.pi, 90); so = lambda k, dx=0, dy=0: gir([((92 - 20 * np.exp(-((np.sin(q) - .15) / .35) ** 2)) * np.cos(q) * k + dx, 225 * np.sin(q) * k + dy) for q in t])
p.p(so(1.0, 16, 16), "#1f1a3a"); p.p(so(1.0, 8, 8), "#f4f2ea"); p.p(so(1), "#2f6fd0"); p.p(so(.86), "#4f92ee"); [p.l(gir([(-56, y), (56, y)]), "#3a7ad8", 5) for y in range(-10, 170, 26)]
p.l(gir([(0, -128), (-30, -80), (-76, 6)]), "#ffcf3a", 27); p.l(gir([(0, -128), (30, -80), (76, 6)]), "#ffcf3a", 27); p.l(gir([(0, -140), (0, -118)]), "#e8a820", 30)
[p.p([(x + (26 if i % 2 else 10) * np.cos(i * np.pi / 4), y + (26 if i % 2 else 10) * np.sin(i * np.pi / 4)) for i in range(8)], "#fff6d8") for x, y in ((110, 180), (500, 610), (90, 420))]; p.r(150, 676, 450, 732, "#e8b84a", 6); p.t(300, 704, "MAMÃE, 1998", 38, "#3a1420"); p.fim("chinelo", 1.)
# 5 ---- bilhete de crianca
p = P(760, 600, "#fdfbf0"); [p.l([(0, y), (760, y)], "#a9c8e8", 3) for y in range(90, 600, 62)]; p.l([(92, 0), (92, 600)], "#f09a9a", 4); r = np.random.default_rng(6)
def mao(tx, x, y, tam, c="#2b3f9a"):
    for ch in tx:
        F = ImageFont.truetype(FT + "FredokaForte.ttf", tam * S); w = F.getlength(ch) / S; ch != " " and p.t(x + w / 2, y + r.uniform(-7, 7), ch, tam + int(r.integers(-6, 7)), c, "FredokaForte.ttf", g=float(r.uniform(-11, 11)) or 1); x += w + 5
mao("é verdade", 130, 150, 106); mao("esse bilete", 118, 300, 100); mao("ass: a diretora", 250, 440, 54, "#d8443c"); [(p.e(150 + i * 0, 470, 38, 38, "#ffcf3a"), [p.l([(150 + 48 * np.cos(a), 470 + 48 * np.sin(a)), (150 + 66 * np.cos(a), 470 + 66 * np.sin(a))], "#ffb02a", 8) for a in np.arange(0, 6.2, .7)]) for i in range(1)]; [p.e(x, 462, 5, 7, "#3a2a10") for x in (138, 162)]; p.l([(134, 482), (150, 492), (166, 482)], "#3a2a10", 5); p.p([(690, 560), (650, 520), (662, 498), (690, 512), (718, 498), (730, 520)], "#f0507a"); p.fim("bilete", 0)
# 6 ---- tio do pave
p = P(); degrade(p, 0, 760, "#2f7f7a", "#174a50"); [p.r(x, 0, x + 26, 560, "#38908a") for x in range(10, 600, 75)]
p.p([(95, 790), (120, 560), (230, 490), (370, 490), (480, 560), (505, 790)], "#e8573f"); [[p.e(x, y, 13, 13, "#ffcf3a") for x in range(130 + (y // 40 % 2) * 26, 490, 52)] for y in range(560, 760, 40)]; p.p([(230, 492), (300, 560), (370, 492), (300, 520)], "#fff4dc")
p.r(255, 430, 345, 520, "#d99a72", 20); p.r(185, 170, 415, 470, "#e8ac84", 80); [p.e(x, 330, 22, 34, "#dd9d76") for x in (182, 418)]; p.e(300, 176, 96, 34, "#f0bd98"); [p.e(x, 262, 26, 52, "#6a625c") for x in (188, 412)]
[(p.e(x, 300, 44, 42, "#2a2320"), p.e(x, 300, 36, 34, "#fdf6e4")) for x in (246, 354)]; p.l([(288, 298), (312, 298)], "#2a2320", 8); [(p.e(x + 8, 302, 15, 16, "#3a2114"), p.e(x + 3, 296, 5, 5, "#fff")) for x in (246, 354)]; p.l([(205, 246), (246, 232), (286, 250)], "#4a403a", 13); p.l([(314, 238), (354, 214), (396, 234)], "#4a403a", 13)
p.e(300, 352, 25, 29, "#d98f68"); p.p([(214, 396), (246, 366), (300, 376), (354, 366), (386, 396), (340, 404), (300, 392), (260, 404)], "#4a403a"); p.p([(236, 402), (364, 402), (342, 446), (300, 458), (258, 446)], "#5a1a1a"); p.r(248, 402, 352, 418, "#fff8ea")
p.r(130, 610, 470, 725, "#d8f0f4", 14); [p.r(138, 618 + i * 25, 462, 643 + i * 25, c) for i, c in enumerate(("#fff3d2", "#8a4a26", "#ffe6a0", "#6b3218"))]; p.e(300, 612, 166, 25, "#fffaf0"); [p.e(x, 600 - abs(x - 300) * -.02, 13, 12, "#d8283c") for x in (190, 245, 300, 355, 410)]; [p.r(x, 640, x + 54, 700, "#e8ac84", 24) for x in (104, 442)]
p.r(24, 22, 576, 142, "#fffdf2", 40); p.p([(330, 138), (390, 138), (322, 200)], "#fffdf2"); p.t(300, 60, "É PRA VER", 50, "#23232b"); p.t(300, 108, "OU PRA COMER?", 50, "#e4483e"); p.fim("pave", .7)
