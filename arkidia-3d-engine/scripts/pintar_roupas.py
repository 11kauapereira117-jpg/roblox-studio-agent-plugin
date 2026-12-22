"""Pinta as roupas dos avatares (Pillow). Cada parte usa um mapa: frente, esquerda, costas, direita, topo.

python3 pintar_roupas.py /abs/assets/texturas     (os PNG gerados ficam versionados)
"""
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

PX = 512                       # pixels por unidade ao pintar; salva na metade
DIM = {"torso": (2.0, 1.95, 1.0), "braco": (.95, 2.0, .95), "perna": (.97, 2.0, .95)}
F, E, C, D, T = range(5)       # frente, esquerda, costas, direita, topo


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Mapa:
    def __init__(self, parte, base):
        self.w, self.h, self.d = DIM[parte]
        self.larg = [self.w, self.d, self.w, self.d, self.w]
        self.x0 = [sum(self.larg[:i]) for i in range(5)]
        self.im = Image.new("RGB", (round(sum(self.larg) * PX), round(self.h * PX)), rgb(base))
        self.sombra = Image.new("L", self.im.size, 128)
        self.rnd = random.Random(parte + base)

    def _p(self, c, pts):
        return [((self.x0[c] + x) * PX, y * PX) for x, y in pts]

    def poli(self, c, pts, cor):
        ImageDraw.Draw(self.im).polygon(self._p(c, pts), fill=rgb(cor))

    def ret(self, c, x0, y0, x1, y1, cor):
        self.poli(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], cor)

    def volta(self, y0, y1, cor):
        for c in range(4):
            self.ret(c, 0, y0, self.larg[c], y1, cor)

    def linha(self, c, pts, cor, esp=.02):
        p = self._p(c, pts)
        ImageDraw.Draw(self.im).line(p, fill=rgb(cor), width=max(1, round(esp * PX)), joint="curve")

    def costura(self, c, pts, cor, esp=.012, traco=.035):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            comp = ((xb - xa) ** 2 + (yb - ya) ** 2) ** .5
            n = max(1, int(comp / (traco * 1.7)))
            for i in range(n):
                a, b = i / n, (i + .6) / n
                self.linha(c, [(xa + (xb - xa) * a, ya + (yb - ya) * a),
                               (xa + (xb - xa) * b, ya + (yb - ya) * b)], cor, esp)

    def elipse(self, c, x, y, rx, ry, cor):
        (a, b), (e, f) = self._p(c, [(x - rx, y - ry), (x + rx, y + ry)])
        ImageDraw.Draw(self.im).ellipse((a, b, e, f), fill=rgb(cor))

    def canelado(self, y0, y1, cor, escuro, passo=.06):
        self.volta(y0, y1, cor)
        for c in range(4):
            x = passo / 2
            while x < self.larg[c]:
                self.linha(c, [(x, y0), (x, y1)], escuro, .016)
                x += passo

    def vinco(self, c, pts, forca, esp=.09, desfoque=.035):
        """Sombra (forca<0) ou luz (forca>0) esfumada, como nas roupas classicas de avatar."""
        lay = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(lay).line(self._p(c, pts), fill=255, width=round(esp * PX), joint="curve")
        lay = lay.filter(ImageFilter.GaussianBlur(desfoque * PX))
        alvo = Image.new("L", self.im.size, 128 + forca)
        self.sombra = Image.composite(alvo, self.sombra, lay)

    def dobras(self, faixas, n=4, forca=26):
        for c in range(4):
            L = self.larg[c]
            for y0, y1 in faixas:
                for _ in range(n):
                    y = self.rnd.uniform(y0, y1)
                    x, comp = self.rnd.uniform(0, L * .6), self.rnd.uniform(.25, .55) * L
                    q = self.rnd.uniform(-.12, .12)
                    pts = [(x, y), (x + comp * .5, y + q * .3 + .03), (x + comp, y + q)]
                    self.vinco(c, pts, -forca, .045, .022)
                    self.vinco(c, [(a, b + .05) for a, b in pts], forca * 2 // 3, .035, .022)

    def salvar(self, caminho):
        # 128 = neutro; abaixo escurece, acima clareia.
        s = self.sombra
        esc = Image.merge("RGB", [s.point(lambda v: min(255, v * 2))] * 3)
        clr = Image.merge("RGB", [s.point(lambda v: max(0, v - 128))] * 3)
        im = ImageChops.add(ImageChops.multiply(self.im, esc), clr)
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(caminho, optimize=True)


def tenis(m, cor, sola, det, y=1.60):
    m.volta(y, 2.0, cor)
    m.volta(1.88, 2.0, sola)
    for c in range(4):
        m.linha(c, [(0, 1.88), (m.larg[c], 1.88)], det, .014)
    m.poli(F, [(.24, y), (.73, y), (.66, 1.76), (.31, 1.76)], sola)
    for i in range(3):
        m.linha(F, [(.27 + i * .015, y + .04 + i * .05), (.70 - i * .015, y + .04 + i * .05)], det, .02)
    m.linha(F, [(.12, 1.88), (.14, 1.80), (.30, 1.765), (.67, 1.765), (.83, 1.80), (.85, 1.88)], det, .014)
    for c in (E, D):
        m.poli(c, [(.30, 1.84), (.40, 1.66), (.50, 1.66), (.40, 1.84)], det)
        m.poli(c, [(.50, 1.84), (.60, 1.66), (.70, 1.66), (.60, 1.84)], det)
    m.ret(C, .38, y, .59, 1.80, det)


def jeans(m, base, claro, escuro, linha, barra=1.60):
    for c in range(4):
        L = m.larg[c]
        m.vinco(c, [(L / 2, .15), (L / 2, 1.45)], 16, L * .42, .12)
        m.vinco(c, [(0, 0), (0, 1.6)], -20, .10, .05)
        m.vinco(c, [(L, 0), (L, 1.6)], -20, .10, .05)
    for c in (E, D):
        m.costura(c, [(.46, 0), (.46, barra - .08)], linha)
        m.costura(c, [(.50, 0), (.50, barra - .08)], linha)
    m.dobras([(.85, 1.15), (1.30, 1.52)], 3, 24)
    m.volta(barra - .10, barra, claro)
    for c in range(4):
        m.linha(c, [(0, barra - .10), (m.larg[c], barra - .10)], escuro, .016)
        m.linha(c, [(0, barra), (m.larg[c], barra)], escuro, .022)


def cintura(m, y, base, escuro, linha, cinto=None, fivela=None):
    m.volta(y, 1.95, base)
    m.volta(y, y + .13, cinto or escuro)
    if fivela:
        m.ret(F, .89, y - .005, 1.11, y + .135, fivela)
        m.ret(F, .94, y + .035, 1.06, y + .095, cinto)
    m.linha(F, [(1.0, y + .13), (1.0, 1.95)], escuro, .018)
    for a, b in ((.12, .42), (1.88, 1.58)):
        m.linha(F, [(a, y + .30), (b, y + .13)], escuro, .018)
        m.costura(F, [(a, y + .335), (b + (.035 if b < 1 else -.035), y + .13)], linha)


# ---- 1. LEO: jaqueta aberta, camiseta e jeans --------------------------------------

def leo(out):
    J, J2, JL = "23262E", "15171C", "3A3F4B"
    t = Mapa("torso", J)
    t.poli(F, [(.70, 0), (1.30, 0), (1.42, 1.55), (.58, 1.55)], "E9E7E1")     # camiseta
    t.poli(F, [(.74, 0), (1.26, 0), (1.17, .13), (1.0, .18), (.83, .13)], "E2AE86")
    t.linha(F, [(.72, 0), (.82, .14), (1.0, .195), (1.18, .14), (1.28, 0)], "C9C6BD", .035)
    t.vinco(F, [(.72, .1), (.62, 1.5)], -46, .10, .04)
    t.vinco(F, [(1.28, .1), (1.38, 1.5)], -46, .10, .04)
    cintura(t, 1.55, "3E5878", "263850", "C79A55", "3B2618", "B9B4A6")
    for c, x in ((F, 0), (F, 1.44), (E, 0), (C, 0), (D, 0)):                   # barra da jaqueta
        x1 = .565 if (c == F and x == 0) else t.larg[c]
        t.ret(c, x, 1.42, x1, 1.60, "B3262E")
        k = x + .03
        while k < x1:
            t.linha(c, [(k, 1.42), (k, 1.60)], "8C1B22", .014)
            k += .055
        t.linha(c, [(x, 1.42), (x1, 1.42)], J2, .016)
    for a, b in ((.70, .575), (1.30, 1.425)):
        t.linha(F, [(a, 0), (b, 1.60)], "B9BCC4", .030)
        t.linha(F, [(a, 0), (b, 1.60)], "6D7079", .010)
    t.poli(F, [(.46, 0), (.70, 0), (.655, .50), (.52, .22)], JL)               # lapelas
    t.poli(F, [(1.54, 0), (1.30, 0), (1.345, .50), (1.48, .22)], JL)
    t.linha(F, [(.46, 0), (.52, .22), (.655, .50)], J2, .018)
    t.linha(F, [(1.54, 0), (1.48, .22), (1.345, .50)], J2, .018)
    for x0, x1 in ((.14, .42), (1.58, 1.86)):
        t.linha(F, [(x0, 1.18), (x1, 1.02)] if x0 < 1 else [(x0, 1.02), (x1, 1.18)], J2, .035)
    t.linha(C, [(0, .34), (1.0, .42), (2.0, .34)], J2, .018)
    t.ret(C, .62, .62, 1.38, .72, "B3262E")
    t.ret(C, .62, .76, 1.38, .80, "E9E7E1")
    t.dobras([(.55, 1.35)], 4, 22)
    t.ret(T, 0, 0, 2, 1.95, J)
    t.salvar(out + "/leo_torso.png")
    b = Mapa("braco", J)
    b.volta(.42, .52, "B3262E")
    b.volta(.555, .585, "E9E7E1")
    b.dobras([(.72, 1.30)], 5, 30)
    b.canelado(1.44, 1.60, "B3262E", "8C1B22", .055)
    b.volta(1.60, 2.0, "E2AE86")
    b.vinco(F, [(0, 1.63), (4, 1.63)], -40, .05, .02)
    b.salvar(out + "/leo_braco.png")
    p = Mapa("perna", "4A678C")
    jeans(p, "4A678C", "6B87A8", "2C4058", "C79A55")
    tenis(p, "E8E6E0", "F7F6F2", "B3262E")
    p.salvar(out + "/leo_perna.png")


# ---- 2. NINA: moletom curto, calca clara -------------------------------------------

def nina(out):
    M, M2 = "D9839A", "B9647C"
    t = Mapa("torso", M)
    cintura(t, 1.42, "D8D3C8", "A8A296", "8F897C")
    t.volta(.52, .74, "F2ECE4")
    t.volta(.76, .80, "7B4B6B")
    t.poli(F, [(.70, 0), (1.30, 0), (1.18, .13), (1.0, .18), (.82, .13)], "F0C6A4")
    t.linha(F, [(.67, 0), (.80, .15), (1.0, .215), (1.20, .15), (1.33, 0)], M2, .055)
    # Emblema proprio: sol nascente
    t.elipse(F, 1.0, .64, .115, .115, "7B4B6B")
    t.elipse(F, 1.0, .64, .085, .085, "F1B24A")
    t.ret(F, .87, .66, 1.13, .758, "F2ECE4")
    t.ret(F, .86, .665, 1.14, .69, "7B4B6B")
    t.dobras([(.90, 1.22)], 4, 24)
    t.canelado(1.28, 1.42, M2, "9E5069", .055)
    for c in range(4):
        t.vinco(c, [(0, 1.47), (t.larg[c], 1.47)], -46, .06, .025)
    for x in (.28, 1.72):
        t.ret(C, x - .2, 1.60, x + .2, 1.90, "CBC5B8")
    t.salvar(out + "/nina_torso.png")
    b = Mapa("braco", M)
    b.volta(.52, .74, "F2ECE4")
    b.volta(.76, .80, "7B4B6B")
    b.dobras([(.90, 1.38)], 5, 28)
    b.canelado(1.46, 1.60, M2, "9E5069", .055)
    b.volta(1.60, 2.0, "F0C6A4")
    b.vinco(F, [(0, 1.63), (4, 1.63)], -36, .05, .02)
    b.salvar(out + "/nina_braco.png")
    p = Mapa("perna", "D8D3C8")
    jeans(p, "D8D3C8", "E6E2D9", "A8A296", "8F897C")
    p.poli(F, [(.22, .84), (.74, .80), (.70, .98), (.26, 1.00)], "F0C6A4")    # rasgo no joelho
    for y in (.85, .89, .93, .97):
        p.linha(F, [(.24, y), (.72, y - .015)], "F4F1EA", .013)
    tenis(p, "7B4B6B", "F4F1EA", "F1B24A")
    p.salvar(out + "/nina_perna.png")


# ---- 3. DANTE: moletom com capuz, cargo e coturno ----------------------------------

def dante(out):
    M, M2 = "3F5E4B", "2B4234"
    t = Mapa("torso", M)
    cintura(t, 1.62, "2A2C30", "17181B", "55585F")
    t.poli(F, [(.62, 0), (1.38, 0), (1.10, .40), (1.0, .46), (.90, .40)], M2)  # abertura do capuz
    t.poli(F, [(.76, 0), (1.24, 0), (1.08, .22), (1.0, .26), (.92, .22)], "1B1C1F")
    t.poli(F, [(.86, 0), (1.14, 0), (1.05, .09), (.95, .09)], "7A4A30")
    t.linha(F, [(.62, 0), (.90, .40), (1.0, .46), (1.10, .40), (1.38, 0)], "223529", .02)
    for x in (.88, 1.12):
        t.linha(F, [(x, .36), (x - .01, .80)], "E4DFD2", .028)
        t.ret(F, x - .03, .78, x + .01, .87, "9A9C9F")
    t.poli(F, [(.52, 1.46), (.42, 1.30), (.60, 1.02), (1.40, 1.02), (1.58, 1.30), (1.48, 1.46)], "4A6C57")
    t.linha(F, [(.52, 1.46), (.42, 1.30), (.60, 1.02), (1.40, 1.02), (1.58, 1.30), (1.48, 1.46)], "223529", .02)
    t.vinco(F, [(.43, 1.28), (.60, 1.03)], -50, .06, .02)
    t.vinco(F, [(1.57, 1.28), (1.40, 1.03)], -50, .06, .02)
    t.poli(C, [(.45, 0), (1.55, 0), (1.42, .50), (1.0, .66), (.58, .50)], "36523F")
    t.linha(C, [(.45, 0), (.58, .50), (1.0, .66), (1.42, .50), (1.55, 0)], "223529", .022)
    t.vinco(C, [(.58, .56), (1.0, .72), (1.42, .56)], -44, .08, .03)
    t.dobras([(.55, .95), (1.15, 1.42)], 3, 24)
    t.canelado(1.48, 1.62, M2, "1F3126", .055)
    t.ret(T, 0, 0, 2, 1.95, M)
    t.salvar(out + "/dante_torso.png")
    b = Mapa("braco", M)
    b.dobras([(.30, .60), (.75, 1.36)], 4, 28)
    b.canelado(1.44, 1.60, M2, "1F3126", .055)
    b.volta(1.60, 2.0, "7A4A30")
    b.vinco(F, [(0, 1.63), (4, 1.63)], -40, .05, .02)
    b.salvar(out + "/dante_braco.png")
    p = Mapa("perna", "2F3237")
    p.dobras([(.15, .5), (1.05, 1.40)], 3, 30)
    for c in (E, D):
        p.ret(c, .14, .52, .81, 1.02, "383B41")
        p.linha(c, [(.14, .52), (.81, .52), (.81, 1.02), (.14, 1.02), (.14, .52)], "191B1E", .018)
        p.ret(c, .11, .48, .84, .64, "3F434A")
        p.linha(c, [(.11, .48), (.84, .48), (.84, .64), (.11, .64), (.11, .48)], "191B1E", .018)
        p.elipse(c, .475, .58, .028, .028, "8D9096")
    for c in range(4):
        p.vinco(c, [(0, 1.40), (p.larg[c], 1.40)], -46, .06, .03)
    p.volta(1.44, 2.0, "8A5A36")                                               # coturno
    p.volta(1.44, 1.52, "6A4327")
    p.volta(1.88, 2.0, "2A2420")
    p.poli(F, [(.28, 1.44), (.69, 1.44), (.66, 1.76), (.31, 1.76)], "5A3820")
    for i in range(4):
        y = 1.49 + i * .07
        p.linha(F, [(.27, y), (.70, y + .03)], "E0C79A", .018)
        p.linha(F, [(.70, y), (.27, y + .03)], "E0C79A", .018)
    p.linha(F, [(.08, 1.88), (.12, 1.79), (.85, 1.79), (.89, 1.88)], "5A3820", .018)
    p.salvar(out + "/dante_perna.png")


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for f in (leo, nina, dante):
        f(sys.argv[1])
