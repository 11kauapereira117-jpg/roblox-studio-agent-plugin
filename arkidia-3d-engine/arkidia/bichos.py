"""Criaturas leves do visual em blocos: poucas pecas simples repetidas, olhos que brilham e movimento proprio.

Criatura nova = uma receita em biblioteca/criaturas.json: forma (espinho, vulto, olhudo, gosma, blocao), altura em metros, cores e voz.
No roteiro compilado: atores[NOME] = {"em": [x, y], "z": 0, "giro": 0, "escala": 1, "acao": "parado", "bicho": surge | respira | encara | ronda | ataca | ruge | danca | foge}."""
import json
import math
import os
import random

from mathutils import Matrix

from . import malha, tinta
from .criaturas import Criatura
from .pecas import mat

RECEITAS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "criaturas.json")))
sen, cos = math.sin, math.cos


def suave(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


class Bicho(Criatura):
    def __init__(self, nome):
        self.r = RECEITAS[nome.split("#")[0]]
        self.altura = self.r["altura"]
        super().__init__(nome)
        for o in [o for o in self.k.col.objects if o.type == 'MESH'] if malha.LEVE else []:
            if malha.LEVE == "rico":
                from . import kits
                ms = kits.preparar(o.data, o, list(o.data.materials), Matrix())
                for i, m in enumerate(ms):
                    o.data.materials[i] = m
            else:
                tinta.unificar(o)

    def montar(self):
        r = self.r
        self.a, self.b, self.luz = mat("liso", r["corpo"], .8), mat("liso", r["ponta"], .7), mat("luz", r["olho"], forca=2.6)
        self.preto, self.branco = mat("liso", "0B0B10", .5), mat("liso", "F4F4F0", .5)
        getattr(self, "f_" + r["forma"])(self.altura)

    # ---- formas ----
    def espeto(self, k, c, r, h, m, rot=(0, 0, 0)):
        k.cilindro(c, r, h, m, 0.001, 0, rot, lados=6)

    def f_espinho(self, H):
        c, rnd = self.junta("corpo"), random.Random(4)
        self.espeto(c, (0, 0, H * .5), H * .24, H, self.a)
        for i in range(26):                                              # a mesma ponta, repetida em volta
            a, q = i * 2.4, i / 26
            R = H * (.30 - .16 * q)
            h = H * (.62 - .30 * q) * rnd.uniform(.8, 1.15)
            inc = 30 + 22 * rnd.random() - 12 * q
            z = H * (.10 + .52 * q)
            self.espeto(c, (R * cos(a) + sen(math.radians(inc)) * h * .3 * cos(a), R * sen(a) + sen(math.radians(inc)) * h * .3 * sen(a), z + h * .3), H * .075, h, self.b if i % 3 == 0 else self.a, (0, inc, math.degrees(a)))
        o = self.junta("olhos", (0, -H * .235, H * .56), "corpo")
        for s in (-1, 1):
            o.caixa((s * H * .078, -.02 * H, 0), (H * .085, H * .03, H * .042), self.luz, 0, (0, s * 20, 0))
        b = self.junta("boca", (0, -H * .27, H * .36), "corpo")
        for i in range(7):
            x = (i - 3) * H * .040
            self.espeto(b, (x, 0, H * .02 * (1 if i % 2 else -1)), H * .018, H * .075, self.branco, (0 if i % 2 else 180, 0, 0))
        for s, n in ((-1, "E"), (1, "D")):
            g = self.junta("braco" + n, (s * H * .24, -H * .06, H * .48), "corpo")
            for j in range(3):
                self.espeto(g, (s * H * (.10 + .04 * j), -H * .02 * j, -H * (.05 + .11 * j)), H * .05, H * .34, self.a if j else self.b, (0, 180 - s * 30, 0))

    def f_vulto(self, H):
        c = self.junta("corpo")
        c.cilindro((0, 0, H * .36), H * .17, H * .72, self.a, H * .055, 0, lados=9)
        for i in range(9):
            a = i * 2 * math.pi / 9
            self.espeto(c, (H * .15 * cos(a), H * .15 * sen(a), -H * .02), H * .045, H * .16, self.a, (180, 0, 0))
        k = self.junta("cabeca", (0, 0, H * .76), "corpo")
        k.bola((0, 0, H * .10), (H * .085, H * .085, H * .125), self.b, 0, 0, 2)
        o = self.junta("olhos", (0, -H * .082, H * .115), "cabeca")
        for s in (-1, 1):
            o.bola((s * H * .032, 0, 0), (H * .014, H * .008, H * .020), self.luz, 0, 0, 1)
        b = self.junta("boca", (0, -H * .080, H * .055), "cabeca")
        for i in range(5):
            b.caixa(((i - 2) * H * .017, .002 * abs(i - 2), H * .006 * abs(i - 2)), (H * .012, H * .008, H * .014), self.luz, 0)
        for s, n in ((-1, "E"), (1, "D")):
            g = self.junta("braco" + n, (s * H * .075, 0, H * .66), "corpo")
            g.cilindro((0, 0, -H * .20), H * .020, H * .42, self.a, H * .014, 0, lados=6)
            for j in range(3):
                self.espeto(g, ((j - 1) * H * .018, 0, -H * .46), H * .009, H * .12, self.b, (180, 0, 0))

    def f_olhudo(self, H):
        c = self.junta("corpo", (0, 0, H * .62))
        c.bola((0, 0, 0), H * .30, self.a, 0, 0, 2)
        c.bola((0, -H * .10, 0), H * .235, self.branco, 0, 0, 2)
        o = self.junta("olhos", (0, -H * .10, 0), "corpo")
        o.bola((0, -H * .175, 0), (H * .115, H * .07, H * .115), self.luz, 0, 0, 2)
        o.bola((0, -H * .235, 0), (H * .045, H * .02, H * .085), self.preto, 0, 0, 1)
        p = self.junta("palpebra", (0, 0, 0), "corpo")
        p.bola((0, -H * .02, H * .11), (H * .31, H * .31, H * .215), self.a, 0, 0, 2)
        for i in range(8):
            a = i * math.pi / 4
            g = self.junta(f"t{i}", (H * .18 * cos(a), H * .18 * sen(a), -H * .20), "corpo")
            self.espeto(g, (0, 0, -H * .17), H * .045, H * .38, self.b if i % 2 else self.a, (180, 0, 0))
        for i in range(5):
            a = math.radians(30 + 30 * i)
            self.espeto(c, (H * .34 * cos(a), H * .05, H * .34 * sen(a)), H * .04, H * .14, self.b, (0, 90 - math.degrees(a), 0))

    def f_gosma(self, H):
        c = self.junta("corpo")
        c.bola((0, 0, H * .36), (H * .52, H * .46, H * .50), self.a, .05, 1, 2)
        for i in range(8):
            a = i * math.pi / 4 + .3
            c.bola((H * .42 * cos(a), H * .38 * sen(a), H * .08), (H * .20, H * .18, H * .12), self.a if i % 2 else self.b, 0, 0, 1)
        c.bola((-H * .18, -H * .20, H * .72), (H * .10, H * .06, H * .06), self.b, 0, 0, 1)
        o = self.junta("olhos", (0, -H * .40, H * .50), "corpo")
        for s in (-1, 1):
            o.bola((s * H * .15, 0, 0), (H * .10, H * .06, H * .12), self.branco, 0, 0, 2)
            o.bola((s * H * .14, -H * .055, 0), (H * .04, H * .02, H * .055), self.preto, 0, 0, 1)
        b = self.junta("boca", (0, -H * .44, H * .30), "corpo")
        b.bola((0, 0, 0), (H * .10, H * .03, H * .05), self.preto, 0, 0, 1)

    def f_blocao(self, H):
        if malha.LEVE == "rico" and not self.r.get("antena"):
            return self.f_golem(H)
        c = self.junta("corpo", (0, 0, H * .30))
        c.caixa((0, 0, H * .22), (H * .46, H * .28, H * .40), self.a, .02 * H, seg=1)
        c.caixa((0, -H * .145, H * .24), (H * .20, H * .02, H * .14), self.luz if "antena" in self.r else self.b, 0)
        k = self.junta("cabeca", (0, 0, H * .44), "corpo")
        k.caixa((0, 0, H * .12), (H * .28, H * .24, H * .22), self.b, .02 * H, seg=1)
        if self.r.get("antena"):
            k.cilindro((0, 0, H * .28), H * .008, H * .10, self.a, lados=5), k.bola((0, 0, H * .34), H * .022, self.luz, 0, 0, 1)
        o = self.junta("olhos", (0, -H * .122, H * .14), "cabeca")
        for s in (-1, 1):
            o.caixa((s * H * .065, 0, 0), (H * .06, H * .015, H * .045), self.luz, 0)
        b = self.junta("boca", (0, -H * .122, H * .055), "cabeca")
        b.caixa((0, 0, 0), (H * .15, H * .012, H * .025), self.preto, 0)
        for s, n in ((-1, "E"), (1, "D")):
            g = self.junta("braco" + n, (s * H * .30, 0, H * .38), "corpo")
            g.caixa((0, 0, -H * .13), (H * .13, H * .15, H * .28), self.b, .015 * H, seg=1), g.caixa((0, -H * .02, -H * .34), (H * .19, H * .20, H * .19), self.a, .02 * H, seg=1)
            p = self.junta("perna" + n, (s * H * .13, 0, H * .30))
            p.caixa((0, 0, -H * .14), (H * .17, H * .20, H * .28), self.b, .015 * H, seg=1)

    def f_golem(self, H):
        """Gigante de blocos de pedra encaixados, com runas acesas e cristais nas costas."""
        from .kits import arte
        r, rnd = self.r, random.Random(9)
        A, B, C = (arte("pedra", t, H * .30, q) for t, q in ((r["corpo"], 1.7), (r["ponta"], 1.6), ("4A4A5A", 1.4)))
        luz, cris = self.luz, mat("luz", r.get("cristal", "5AF0FF"), forca=1.7)

        def bloco(k, c, d, m, rot=(0, 0, 0), topo=1):
            k.caixa([v * H for v in c], [v * H for v in d], m, .022 * H, rot, topo=topo, seg=1)
        c = self.junta("corpo", (0, 0, H * .30))
        bloco(c, (0, 0, .05), (.34, .24, .16), C), bloco(c, (0, 0, .25), (.52, .32, .30), A, topo=1.08), bloco(c, (0, .02, .40), (.44, .28, .10), B)
        for s in (-1, 1):
            bloco(c, (s * .13, -.155, .31), (.23, .06, .16), B, (0, s * 4, 0)), bloco(c, (s * .30, .0, .42), (.21, .27, .15), B, (0, s * 14, s * 6)), bloco(c, (s * .33, .02, .52), (.10, .12, .10), A, (20, s * 28, 12))
            bloco(c, (s * .10, -.13, .10), (.13, .05, .11), A, (0, -s * 6, 0))
        c.cilindro((0, -H * .19, H * .24), H * .060, H * .03, luz, None, 0, (90, 0, 0), lados=6)
        for a in range(3):                                               # runa: raios em volta do nucleo
            g = math.radians(90 + 120 * a)
            c.caixa((H * .105 * cos(g), -H * .188, H * (.24 + .105 * sen(g))), (H * .075, H * .02, H * .018), luz, 0, (0, -math.degrees(g), 0))
        for x, y, z, h, i, j in ((-.16, .17, .42, .26, -24, -18), (.05, .19, .46, .34, -20, 6), (.20, .16, .40, .22, -26, 24), (-.04, .20, .30, .20, -48, -6)):
            c.cilindro((x * H, y * H, z * H), H * .040, H * h, cris, H * .004, 0, (i, j, 0), lados=6)
        k = self.junta("cabeca", (0, -H * .03, H * .45), "corpo")
        bloco(k, (0, 0, .10), (.26, .23, .19), B, topo=.92), bloco(k, (0, -.105, .150), (.29, .07, .055), A, (8, 0, 0)), bloco(k, (0, -.02, .215), (.17, .17, .06), A, (0, 5, 0), .8)
        bloco(k, (0, -.045, .005), (.24, .20, .07), C)
        for s in (-1, 1):
            bloco(k, (s * .145, 0, .10), (.05, .11, .12), A, (0, s * 8, 0))
        o = self.junta("olhos", (0, -H * .118, H * .100), "cabeca")
        for s in (-1, 1):
            o.caixa((s * H * .060, 0, 0), (H * .065, H * .02, H * .036), luz, 0, (0, s * 14, 0))
        b = self.junta("boca", (0, -H * .128, H * .030), "cabeca")
        b.caixa((0, 0, 0), (H * .15, H * .02, H * .030), luz, 0)
        for i in range(5):
            b.caixa(((i - 2) * H * .032, -H * .008, H * .012 * (1 if i % 2 else -1)), (H * .020, H * .02, H * .022), B, 0)
        for s, n in ((-1, "E"), (1, "D")):
            g = self.junta("braco" + n, (s * H * .34, 0, H * .38), "corpo")
            bloco(g, (s * .01, 0, -.08), (.13, .15, .17), C, (0, -s * 4, 0)), bloco(g, (s * .03, -.01, -.23), (.19, .20, .20), A, (0, s * 5, rnd.uniform(-5, 5)), 1.12), bloco(g, (s * .055, -.02, -.23), (.12, .22, .12), B)
            g.caixa((s * H * .03, -H * .118, -H * .23), (H * .03, H * .02, H * .11), luz, 0)
            bloco(g, (s * .03, -.03, -.40), (.21, .22, .15), B)
            for i in range(3):
                bloco(g, (s * .03 + (i - 1) * .068, -.10, -.485), (.058, .10, .085), A, (12, 0, 0))
            p = self.junta("perna" + n, (s * H * .14, 0, H * .30))
            bloco(p, (0, 0, -.07), (.17, .19, .16), C), bloco(p, (0, -.01, -.19), (.21, .23, .15), A, (0, 0, s * 5)), bloco(p, (0, -.03, -.275), (.24, .29, .06), B)

    # ---- coisas que aparecem como personagem: porta, portal, bau, orbe ----
    def f_porta(self, H):
        c, L = self.junta("corpo"), H * .46
        for s in (-1, 1):
            c.caixa((s * L * .56, 0, H * .5), (H * .065, H * .10, H), self.b, .01)
        c.caixa((0, 0, H * .985), (L * 1.24, H * .10, H * .07), self.b, .01), c.caixa((0, 0, .02), (L * 1.24, H * .14, .04), self.b, 0)
        c.caixa((0, H * .02, H * .48), (L * 1.02, .02, H * .94), self.luz, 0)
        g = self.junta("folha", (-L * .5, -H * .02, 0), "corpo")
        g.caixa((L * .5, 0, H * .48), (L * .98, H * .035, H * .93), self.a, .01)
        for z in (.27, .70):
            g.caixa((L * .5, -H * .022, H * z), (L * .62, H * .012, H * .30), self.b, 0)
        g.bola((L * .88, -H * .035, H * .46), H * .022, self.luz, 0, 0, 1)

    def f_portal(self, H):
        c = self.junta("corpo", (0, 0, H * .52))
        for i in range(12):
            a = i * math.pi / 6
            c.caixa((H * .44 * cos(a), 0, H * .44 * sen(a)), (H * .13, H * .13, H * .19), self.a if i % 2 else self.b, .02, (0, -math.degrees(a), 0), seg=1)
        o = self.junta("gira", (0, 0, 0), "corpo")
        o.cilindro((0, 0, 0), H * .40, .03, self.luz, None, 0, (90, 0, 0), lados=16)
        for i in range(3):
            for j in range(5):
                a, q = i * 2.094 + j * .42, H * (.10 + .062 * j)
                o.caixa((q * cos(a), -.03, q * sen(a)), (H * .085, .02, H * .035), self.b, 0, (0, -math.degrees(a) - 60, 0))

    def f_bau(self, H):
        c = self.junta("corpo")
        c.caixa((0, 0, H * .28), (H * 1.15, H * .75, H * .55), self.a, .02)
        for x in (-.42, .42):
            c.caixa((x * H, 0, H * .28), (H * .10, H * .79, H * .58), self.b, .01)
        c.caixa((0, 0, H * .52), (H * 1.0, H * .62, H * .06), self.luz, 0)
        g = self.junta("folha", (0, H * .37, H * .56), "corpo")
        g.caixa((0, -H * .37, H * .13), (H * 1.17, H * .77, H * .26), self.a, .05, topo=.8), g.caixa((0, -H * .77, H * .02), (H * .16, H * .05, H * .20), self.b, .01)

    def f_orbe(self, H):
        c = self.junta("corpo")
        c.cilindro((0, 0, H * .22), H * .16, H * .44, self.a, H * .10, 0, lados=8), c.cilindro((0, 0, H * .46), H * .20, H * .06, self.b, None, 0, lados=8)
        o = self.junta("gira", (0, 0, H * .76), "corpo")
        o.bola((0, 0, 0), H * .20, self.luz, 0, 0, 1)
        for i in range(6):
            a = i * math.pi / 3
            o.caixa((H * .32 * cos(a), H * .32 * sen(a), 0), (H * .05,) * 3, self.b, 0, (45, 45, 0))

    # ---- movimento ----
    def pose(self, f, u, t, e):
        a, H, F, J = e.get("bicho", "respira"), self.altura, self.r["forma"], self.j
        if self.r.get("coisa"):                                          # surge: cresce com um pulo; encara: fica aberta; ataca e ruge: brilha e treme
            v, forte = (t / .45 if a == "surge" else 1), a in ("ataca", "ruge")
            k = (1 + .35 * sen(min(1, v) * math.pi)) * suave(v) if v < 1 else 1
            k = max(.001, k * (1 - suave(t / .5) if a == "foge" else 1))
            self.por(f, "corpo", (0, 0, .05 * H * sen(t * 2) if F == "portal" else 0), (0, 0, 2.5 * sen(t * 31) if forte else 0), k)
            if "folha" in J:
                abre = suave((t - .5) / .8) if a == "surge" else 1 + .04 * sen(t * 2)
                self.por(f, "folha", (0, 0, 0), (-62 * abre, 0, 0) if F == "bau" else (0, 0, -68 * abre))
            if "gira" in J:
                self.por(f, "gira", (0, 0, .04 * H * sen(t * 2.4) if F == "orbe" else 0), (0, 0, t * 70) if F == "orbe" else (0, t * 110, 0), 1.12 if forte else 1)
            return
        resp, s2 = sen(t * 2.4), sen(t * 5)
        z, y, rx, ry, sz, br, brilho, boca = 0, 0, 0, 1.6 * sen(t * 1.1), 1 + .018 * resp, 6 * resp, 1, 1
        if a == "surge":                                                 # sobe do chao e assenta com um tranco
            v = suave(t / .75)
            z, sz, br = -H * 1.05 * (1 - v), (1 + .10 * sen(min(1, max(0, (t - .55) / .5)) * math.pi)) * sz, 55 * suave((t - .35) / .4) * (1 - .6 * suave((t - 1.1) / .6))
            brilho = 1 + .5 * suave((t - .7) / .2) * (1 - suave((t - 1.2) / .4))
            boca = 1 + 1.6 * suave((t - .6) / .2) * (1 - suave((t - 1.5) / .4))
        elif a == "encara":
            rx, brilho, br = 9 + 2 * resp, 1.15, 14
        elif a == "ronda":
            ry, y = 6 * sen(t * 2.6), 0
            z = abs(sen(t * 2.6)) * H * .02
        elif a in ("ataca", "ruge"):
            v = suave(t / .22) * (1 - .35 * suave((t - .5) / .6))
            rx, y, br, boca, sz = 20 * v, -H * (.16 if a == "ataca" else 0) * v, 78 * v + 6 * s2, 1 + 2.2 * v + .2 * s2, sz * (1 + .08 * v)
            brilho = 1 + .4 * v
        elif a == "danca":
            ry, z, br = 13 * sen(t * 6.3), abs(sen(t * 6.3)) * H * .06, 40 + 34 * sen(t * 6.3)
        elif a == "foge":
            z, sz = -H * 1.05 * suave(t / e.get("some_em", .9)), sz * (1 - .15 * suave(t / .5))
        base = {"espinho": 0, "vulto": .04 * H * (1 + sen(t * 1.7)), "olhudo": H * .06 * sen(t * 2), "gosma": 0, "blocao": 0}[F]
        q = 1 / math.sqrt(max(.2, sz))
        if F == "gosma":
            sz *= 1 + .07 * sen(t * 6)
            q = 1 / math.sqrt(max(.2, sz))
        self.por(f, "corpo", (0, y, z + base), (rx, ry, 0), (q, q, sz))
        pisca = .12 if (t + len(self.nome) * .37) % 2.9 < .10 and a not in ("surge", "ataca") else 1
        self.por(f, "olhos", (sen(t * .9) * H * .008, 0, 0), (0, 0, 9 * sen(t * .8) if F == "olhudo" else 0), (brilho, 1, brilho * pisca))
        if "boca" in J:
            self.por(f, "boca", (0, 0, 0), (0, 0, 0), (1, 1, boca))
        if "cabeca" in J:
            self.por(f, "cabeca", (0, 0, 0), (rx * .4, 2 * s2 if a == "ruge" else 0, 10 * sen(t * .7) if a in ("respira", "ronda") else 0))
        if "palpebra" in J:
            self.por(f, "palpebra", (0, 0, 0), (-26 * (brilho - 1) * 2 + (34 if pisca < 1 else 0), 0, 0))
        for s, n in ((-1, "E"), (1, "D")):
            if "braco" + n in J:
                self.por(f, "braco" + n, (0, 0, 0), (-br * .7, -s * br * (.8 if F != "blocao" else .45), 0))
            if "perna" + n in J:
                self.por(f, "perna" + n, (0, y, min(0, z)), ((24 * sen(t * 5 + (0 if s > 0 else math.pi))) if a == "ronda" else 0, 0, 0))
        for i in range(8 if "t0" in J else 0):
            w = i * math.pi / 4
            self.por(f, f"t{i}", (0, 0, 0), (18 * sen(t * 2.2 + i), 18 * cos(t * 1.9 + i) + br * .3 * cos(w), 0))

    def baques(self, e, n):
        a, g = e.get("bicho"), self.altura >= 4
        if self.r.get("coisa"):
            return []
        if a == "surge":
            return [(18, 3.2 if g else 1.2)]
        if a == "ataca":
            return [(6, 2.4 if g else 1.0)]
        return [(q, 1.4) for q in range(8, n, 18)] if a == "ronda" and g else []
