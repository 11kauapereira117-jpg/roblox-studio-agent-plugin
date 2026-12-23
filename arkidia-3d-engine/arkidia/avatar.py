"""Elenco do visual rico (roteiro com "visual": "rico"): corpo em blocos com cabeca menor, roupa pintada em textura, cabelo em mechas e olho com iris.

Mesmo esqueleto, gestos, expressoes e exportacao de blocos.py, que continua disponivel. A riqueza vem da pintura (pintura.py), nao de geometria:
cada pessoa tem uma textura de roupa e uma de cabelo, desenhadas pela receita (biblioteca/personagens.json) ou pelo campo "estilo" da ficha.
Cabelos: biblioteca/kits/cabelos.npz (VRoid Project, CC0)."""
import math
import os
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from . import blocos, figurino, tinta
from . import personalizar as P0
from .adulto import CARAS, fosco
from .blocos import H, Q, U, Bloco, RostoBloco, _cubo
from .figurino import BRA, CAB, PER, TOR, _bvh, _peso_braco, _peso_perna, bloco
from .malha import Malha, smooth
from .pecas import mat
from .pintura import Tela, cor, mechas, mistura

ARQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "kits", "cabelos.npz")
_CAB = {}
KX, KY, KZ = .86, .90, .93


def mapa(osso, v, gordo=1.0):
    if osso == "Head":
        return Vector((v[0] * KX, v[1] * KY - .004, 1.432 + (v[2] - 1.205) * KZ))
    return blocos.mapa(osso, v, gordo)


# ---- estilo: o que sera pintado ----------------------------------------------------------------
# tipo: casaco (aberto, com aba), jaqueta (aberta, curta), moletom, camiseta, camisa, terno, tunica (longa, painel central), uniforme (botoes duplos), avental
def _hex(c):
    return "".join(f"{int(v * 255 + .5):02X}" for v in np.clip(c, 0, 1))


def _claro(h):
    return float(cor(h) @ np.array([.3, .59, .11]))


def estilo(f):
    """Ficha -> estilo pintado. Receitas antigas ganham barra, estampa e emblema a partir das proprias cores."""
    if "estilo" in f:
        return dict(BASE, **f["estilo"])
    n, cs = f.get("traje", "camiseta"), f.get("cores_traje") or (f.get("manga", "3A6FC0"), f.get("calca", "2F3A4A"))
    a, b = cs[0], cs[1]
    z = zlib.crc32(f["nome"].encode())
    viva = ("F2B632", "3FC1B0", "F0703A", "E8E2D0", "5AA9F0", "E85A7A")[z % 6]
    e = dict(BASE, a=a, b=viva, calca=b, emblema=("estrela", "raio", "losango", "circulo")[z // 7 % 4], desenho=("zigue", "losango", "ponto", "onda")[z // 31 % 4])
    m = dict(camiseta=dict(tipo="camiseta"), moletom=dict(tipo="moletom"), jaqueta=dict(tipo="jaqueta", c="F1E9D8"), polo=dict(tipo="camisa", curta=1), social=dict(tipo="camisa", suspensorio=1),
             terno=dict(tipo="terno", b=b, calca=a, c="F5F3EE"), jaleco=dict(tipo="casaco", a="EEF1F2", b="3D8FB5", c=a, saia=.62), enfermagem=dict(tipo="camisa", curta=1, b=b, calca=a),
             escolar=dict(tipo="uniforme", c="F4F3EE", b="F2C23A"), magia=dict(tipo="tunica", b=b, c=_hex(cor(a, .7)), calca=_hex(cor(a, .6))), atendente=dict(tipo="avental", b=b), cozinha=dict(tipo="avental", a="F4F1E8", b=a),
             obra=dict(tipo="jaqueta", c="8C98A4", b="E8EDF0"), esporte=dict(tipo="camiseta", emblema="numero"), seguranca=dict(tipo="uniforme", b=b, calca=a)).get(n, {})
    e.update(m)
    if _claro(e["a"]) > .75 and _claro(e["b"]) > .75:
        e["b"] = "2F6FB0"
    return e


BASE = dict(tipo="camiseta", a="3A6FC0", b="F2B632", c="F1E9D8", forro=None, calca="2F3A4A", bota="5A3A26", sola="E9DDC4", cinto="4A2E1E", desenho="zigue", emblema="estrela", saia=0, remendos=0, curta=0, gravata=None, cachecol=None, capuz=0, capa=None)

# paineis da textura 1024 x 1024: (x, y, largura, altura)
FR, CO, LA, EX, MA, PE, AB = (0, 0, 352, 384), (352, 0, 352, 384), (704, 0, 200, 384), (904, 0, 120, 384), (0, 384, 512, 310), (512, 384, 512, 310), (0, 694, 1024, 330)


def _emblema(t, k, x, y, r, c, fundo):
    if k == "numero":
        t.linha([(x - r * .1, y - r * .7), (x + r * .15, y - r * .9), (x + r * .15, y + r * .9)], r * .32, c)
        return
    t.disco(x, y, r * 1.12, cor(fundo, .55))
    t.disco(x, y, r, fundo)
    if k == "raio":
        t.raio(x, y, r * .78, c)
    elif k == "losango":
        t.poli([(x, y - r * .7), (x + r * .55, y), (x, y + r * .7), (x - r * .55, y)], c)
    elif k == "lua":
        t.disco(x, y, r * .66, c), t.disco(x + r * .28, y - r * .1, r * .55, fundo)
    elif k == "circulo":
        t.disco(x, y, r * .62, c), t.disco(x, y, r * .34, fundo)
    else:
        t.estrela(x, y, r * .82, c)


def abre(e, v):
    """Meia abertura da frente (em fracao da meia largura do tronco) na altura v (0 = ombro, 1 = cintura)."""
    return {"casaco": .34 - .10 * v, "jaqueta": .30 - .06 * v, "terno": max(.03, .34 * (1 - v / .72))}.get(e["tipo"], 0)


def textura(e, semente):
    t = Tela(1024, 1024, e["a"], semente)
    a, b, c, cal, bota = e["a"], e["b"], e["c"], e["calca"], e["bota"]
    tipo, esc, luz = e["tipo"], cor(a, .52), mistura(a, "FFFFFF", .30)
    sobre = b if abs(_claro(b) - _claro(a)) > .12 else ("FFF3D6" if _claro(a) < .5 else "2A2A34")
    # --- fundo e dobras de cada painel
    for x, y, w, h in (FR, CO, LA, MA, AB):
        t.dobras(x, y, w, h, 6 if w > 300 else 3, .13)
    for x, y, w, h in (FR, CO):
        t.dobras(x, y + h * .55, w, h * .4, 3, .10, False)
    t.ret(PE[0], PE[1], PE[0] + PE[2], PE[1] + PE[3], cal)
    t.dobras(*PE, 9, .15), t.dobras(PE[0], PE[1] + 90, PE[2], 130, 5, .12, False)
    X, Y, W, HH = FR
    cx, m = X + W / 2, W / 2
    # --- frente
    aberto = tipo in ("casaco", "jaqueta", "terno")
    if aberto:                                                          # camisa por baixo, forro virado na lapela
        borda = [(abre(e, i / 12), Y + HH * i / 12) for i in range(13)]
        t.poli([(cx - m * p, y) for p, y in borda] + [(cx + m * p, y) for p, y in reversed(borda)], c)
        for i in range(5):
            t.linha([(cx - m * .22, Y + 60 + 62 * i), (cx + m * .20, Y + 72 + 62 * i)], 5, (0, 0, 0), .10)
        t.poli([(cx - 26, Y), (cx, Y + 34), (cx + 26, Y)], cor(c, .62))
        if tipo != "jaqueta" or e["gravata"]:
            g = e["gravata"] or b
            t.poli([(cx - 15, Y + 26), (cx + 15, Y + 26), (cx + 10, Y + 52), (cx - 10, Y + 52)], cor(g, .85))
            t.poli([(cx - 10, Y + 52), (cx + 10, Y + 52), (cx + 20, Y + 250), (cx, Y + 280), (cx - 20, Y + 250)], g)
            for i in range(5):
                t.linha([(cx - 14, Y + 92 + 36 * i), (cx + 14, Y + 74 + 36 * i)], 6, cor(g, .68))
        else:
            for i in range(5):
                t.botao(cx, Y + 74 + 62 * i, 6, "D8CDB4")
        forro = e["forro"] or b
        for s in (-1, 1):
            if tipo == "terno":
                t.poli([(cx + s * m * .30, Y), (cx + s * m * .66, Y + 60), (cx + s * m * .50, Y + 92), (cx + s * m * .56, Y + 106), (cx + s * m * .05, Y + 280)], luz), t.linha([(cx + s * m * .66, Y + 60), (cx + s * m * .50, Y + 92), (cx + s * m * .56, Y + 106), (cx + s * m * .05, Y + 280)], 3, esc)
            else:
                t.poli([(cx + s * m * .34, Y), (cx + s * m * .74, Y + 40), (cx + s * m * .56, Y + 120), (cx + s * m * .30, Y + 160)], forro), t.linha([(cx + s * m * .74, Y + 40), (cx + s * m * .56, Y + 120), (cx + s * m * .30, Y + 160)], 3, cor(forro, .55))
                pts = [(cx + s * m * (abre(e, i / 12) + .045), Y + HH * i / 12) for i in range(13)]
                t.linha(pts, 13, b), t.linha([(x + s * 11, y) for x, y in pts], 2.6, cor(b, .5)), t.linha([(x + s * 18, y) for x, y in pts], 2.4, luz, traco=(9, 7))
            t.ret(cx + s * m * .60 - 34, Y + 232, cx + s * m * .60 + 34, Y + 296, cor(a, .86), 5), t.ret(cx + s * m * .60 - 37, Y + 224, cx + s * m * .60 + 37, Y + 246, b if tipo != "terno" else esc, 5)
            if tipo != "terno":
                t.linha([(cx + s * m * .60 - 32, Y + 290), (cx + s * m * .60 + 32, Y + 290)], 2.2, luz, traco=(7, 5))
        if e["emblema"]:
            _emblema(t, e["emblema"], cx + m * .62, Y + 176, 21, "FFF3D6", sobre if sobre != "FFF3D6" else "D8602C")
    elif tipo == "moletom":
        t.linha([(cx, Y + 34), (cx, Y + 384)], 3, esc, .5)
        t.poli([(cx - 64, Y), (cx, Y + 70), (cx + 64, Y)], cor(a, .55)), t.linha([(cx - 66, Y), (cx, Y + 72), (cx + 66, Y)], 8, luz)
        t.ret(X, Y + 128, X + W, Y + 186, b), t.linha([(X, Y + 122), (X + W, Y + 122)], 5, "FFF6E4"), t.linha([(X, Y + 192), (X + W, Y + 192)], 5, "FFF6E4")
        _emblema(t, e["emblema"], cx, Y + 157, 34, "FFF6E4", cor(a, .8))
        t.poli([(cx - 88, Y + 330), (cx - 66, Y + 252), (cx + 66, Y + 252), (cx + 88, Y + 330)], cor(a, .84)), t.linha([(cx - 88, Y + 328), (cx - 66, Y + 254), (cx + 66, Y + 254), (cx + 88, Y + 328)], 3, luz, traco=(9, 6))
        for s in (-1, 1):
            t.linha([(cx + s * 26, Y + 44), (cx + s * 30, Y + 118)], 6, "FFF6E4"), t.disco(cx + s * 30, Y + 122, 6, b)
    elif tipo == "tunica":
        t.poli([(cx - 48, Y), (cx + 48, Y), (cx + 40, Y + HH), (cx - 40, Y + HH)], c)
        for s in (-1, 1):
            t.linha([(cx + s * 48, Y), (cx + s * 40, Y + HH)], 13, b), t.linha([(cx + s * 48, Y), (cx + s * 40, Y + HH)], 3, cor(b, .5), traco=(6, 8))
            t.linha([(cx + s * m, Y + 66), (cx + s * m * .30, Y + 128)], 18, b), t.linha([(cx + s * m, Y + 66), (cx + s * m * .30, Y + 128)], 4, "FFF3D6", traco=(4, 10))
        for i in range(5):
            y = Y + 44 + 74 * i
            (t.estrela if i % 2 else lambda *k: _emblema(t, "lua", k[0], k[1], k[2], k[3], c))(cx, y, 16, b)
    elif tipo == "uniforme":
        t.poli([(cx - 40, Y), (cx, Y + 62), (cx + 40, Y)], c)
        for s in (-1, 1):
            t.poli([(cx + s * 40, Y), (cx + s * 88, Y + 34), (cx + s * 44, Y + 88), (cx, Y + 62)], b), t.linha([(cx + s * 88, Y + 34), (cx + s * 44, Y + 88), (cx, Y + 62)], 3, cor(b, .5))
            for i in range(4):
                t.botao(cx + s * 38, Y + 124 + 62 * i, 10, "F6D36A")
                t.linha([(cx, Y + 124 + 62 * i), (cx + s * 30, Y + 124 + 62 * i)], 4, b)
        t.linha([(cx, Y + 62), (cx, Y + HH)], 3, esc)
        _emblema(t, e["emblema"], cx + m * .66, Y + 118, 22, "FFF3D6", "C8402C")
    elif tipo == "avental":
        t.poli([(cx - 40, Y), (cx, Y + 40), (cx + 40, Y)], cor(a, .6))
        t.ret(cx - 104, Y + 92, cx + 104, Y + HH + 20, b, 12), t.linha([(cx - 96, Y + HH), (cx - 96, Y + 102), (cx + 96, Y + 102), (cx + 96, Y + HH)], 2.6, "FFF6E4", traco=(9, 6))
        for s in (-1, 1):
            t.linha([(cx + s * 92, Y + 98), (cx + s * 70, Y)], 16, b)
        t.ret(cx - 58, Y + 236, cx + 58, Y + 330, cor(b, .82), 8), t.linha([(cx, Y + 240), (cx, Y + 326)], 3, cor(b, .5))
        _emblema(t, e["emblema"], cx, Y + 162, 30, "FFF6E4", a)
    elif tipo == "camisa":
        t.linha([(cx, Y + 30), (cx, Y + HH)], 22, luz, .55), t.linha([(cx - 12, Y + 30), (cx - 12, Y + HH)], 2.4, esc)
        for i in range(5):
            t.botao(cx, Y + 64 + 66 * i, 7, "FFF3D6")
        for s in (-1, 1):
            t.poli([(cx, Y + 22), (cx + s * 66, Y - 4), (cx + s * 74, Y + 44), (cx + s * 40, Y + 64)], b if e.get("suspensorio") is None and not e.get("curta") else luz), t.linha([(cx, Y + 22), (cx + s * 40, Y + 64), (cx + s * 74, Y + 44)], 3, esc)
            if e.get("suspensorio"):
                t.linha([(cx + s * 100, Y), (cx + s * 78, Y + HH)], 22, "6A4128"), t.linha([(cx + s * 100, Y), (cx + s * 78, Y + HH)], 2.4, "E8C98A", traco=(8, 7)), t.ret(cx + s * 88 - 15, Y + 176, cx + s * 88 + 15, Y + 204, "E8BE4A", 4)
        if e.get("curta"):
            t.ret(X, Y + 150, X + W, Y + 178, b), t.ret(X, Y + 188, X + W, Y + 196, b)
    else:                                                               # camiseta estampada
        t.poli([(cx - 56, Y), (cx, Y + 34), (cx + 56, Y)], cor(a, .5)), t.linha([(cx - 58, Y), (cx - 30, Y + 26), (cx, Y + 36), (cx + 30, Y + 26), (cx + 58, Y)], 10, b)
        _emblema(t, e["emblema"], cx, Y + 170, 66, b, luz if e["emblema"] != "numero" else a)
        t.barra(X, X + W, Y + 268, 30, b, a, e["desenho"])
    # --- costas e lados
    X, Y, W, HH = CO
    cx = X + W / 2
    if tipo in ("casaco", "jaqueta", "uniforme"):
        t.linha([(X, Y + 86), (cx, Y + 104), (X + W, Y + 86)], 9, b), t.linha([(X, Y + 98), (cx, Y + 116), (X + W, Y + 98)], 2.4, luz, traco=(9, 6))
        _emblema(t, e["emblema"], cx, Y + 204, 52, "FFF3D6" if _claro(b) < .7 else a, b)
    elif tipo == "tunica":
        t.linha([(X, Y + 66), (cx, Y + 128), (X + W, Y + 66)], 18, b), _emblema(t, "lua", cx, Y + 230, 54, b, c)
    elif tipo == "moletom":
        t.ret(X, Y + 128, X + W, Y + 186, b), t.linha([(X, Y + 122), (X + W, Y + 122)], 5, "FFF6E4"), t.linha([(X, Y + 192), (X + W, Y + 192)], 5, "FFF6E4")
    elif tipo == "avental":
        t.linha([(X + 30, Y), (X + W - 60, Y + HH)], 18, b), t.linha([(X + W - 30, Y), (X + 60, Y + HH)], 18, b)
    elif tipo == "camiseta":
        t.barra(X, X + W, Y + 268, 30, b, a, e["desenho"])
    if e.get("suspensorio"):
        t.linha([(cx - 90, Y), (cx, Y + 190), (cx, Y + HH)], 22, "6A4128"), t.linha([(cx + 90, Y), (cx, Y + 190)], 22, "6A4128")
    x, y, w, h = LA
    if tipo == "moletom":
        t.ret(x, y + 128, x + w, y + 186, b), t.linha([(x, y + 122), (x + w, y + 122)], 5, "FFF6E4"), t.linha([(x, y + 192), (x + w, y + 192)], 5, "FFF6E4")
    elif tipo == "camiseta":
        t.barra(x, x + w, y + 268, 30, b, a, e["desenho"])
    t.linha([(x + w / 2, y), (x + w / 2, y + h)], 2.6, luz, .7, traco=(9, 7))
    if e["remendos"]:
        t.remendo(CO[0] + 86, 316, 50, b), t.remendo(LA[0] + 60, 250, 46, mistura(b, "8A3A2A", .5), giro=10), t.remendo(MA[0] + 60, MA[1] + 178, 46, b, giro=-12), t.remendo(PE[0] + 384, PE[1] + 150, 56, b, giro=9)
    if tipo in ("moletom", "jaqueta"):                                  # punho canelado na barra
        for x, y, w, h in (FR, CO, LA):
            t.ret(x, y + h - 34, x + w, y + h, cor(b, .8))
            for i in range(int(w / 9)):
                t.linha([(x + 4.5 + 9 * i, y + h - 32), (x + 4.5 + 9 * i, y + h)], 3, (0, 0, 0), .22)
    # --- manga
    x, y, w, h = MA
    if tipo in ("casaco", "tunica"):
        t.barra(x, x + w, y + h - 66, 40, b, mistura(a, "000000", .15), e["desenho"]), t.linha([(x, y + h - 74), (x + w, y + h - 74)], 2.6, luz, traco=(9, 7)), t.ret(x, y + h - 26, x + w, y + h, e["forro"] or cor(b, .85))
    elif tipo in ("moletom", "jaqueta"):
        t.ret(x + 40, y, x + 60, y + h, b), t.ret(x + 70, y, x + 78, y + h, "FFF6E4")
        t.ret(x, y + h - 44, x + w, y + h, cor(b, .8))
        for i in range(56):
            t.linha([(x + 4.5 + 9 * i, y + h - 42), (x + 4.5 + 9 * i, y + h)], 3, (0, 0, 0), .22)
    elif tipo in ("terno", "uniforme"):
        t.ret(x, y + h - 30, x + w, y + h, c), t.linha([(x, y + h - 40), (x + w, y + h - 40)], 9, b if tipo == "uniforme" else esc)
        for i in range(3):
            t.botao(x + 118, y + h - 64 - 20 * i, 6, "F6D36A")
        if tipo == "uniforme":
            t.ret(x, y + 8, x + w, y + 34, b), t.linha([(x, y + 21), (x + w, y + 21)], 3, "FFF3D6", traco=(10, 6))
    else:
        t.barra(x, x + w, y + h - 40, 34, b, a, e["desenho"])
    if e["curta"] or tipo == "camiseta":
        t.barra(x, x + w, y + 136, 26, b, a, e["desenho"])
    # --- perna
    x, y, w, h = PE
    lc, ec = mistura(cal, "FFFFFF", .25), cor(cal, .55)
    for i in range(4):
        t.linha([(x + 128 * i + 2, y), (x + 128 * i + 2, y + h)], 2.4, lc, .8, traco=(9, 7)), t.linha([(x + 128 * i + 7, y), (x + 128 * i + 7, y + h)], 3, ec, .5)
    t.linha([(x + 128 + 20, y + 20), (x + 128 + 86, y + 66)], 3, lc, traco=(8, 6)), t.ret(x + 26, y + 96, x + 102, y + 172, cor(cal, .86), 6), t.ret(x + 22, y + 88, x + 106, y + 110, cor(cal, .72), 5), t.botao(x + 64, y + 101, 5, b)
    t.ret(x + 128 + 34, y + 176, x + 128 + 98, y + 238, mistura(cal, "FFFFFF", .10), 10, .8), t.ret(x, y + h - 30, x + w, y + h, cor(cal, .74)), t.linha([(x, y + h - 34), (x + w, y + h - 34)], 2.6, lc, traco=(9, 6))
    # --- aba do casaco ou da tunica
    x, y, w, h = AB
    if e["saia"]:
        t.barra(x, x + w, y + h - 92, 44, b, mistura(a, "000000", .15), e["desenho"]), t.linha([(x, y + h - 104), (x + w, y + h - 104)], 3, luz, traco=(11, 8)), t.linha([(x, y + h - 36), (x + w, y + h - 36)], 3, luz, traco=(11, 8)), t.ret(x, y + h - 22, x + w, y + h, cor(b, .85))
        for s in (0, 1):
            t.ret(x + s * (w - 16), y, x + s * (w - 16) + 16, y + h, b)
        if tipo == "tunica":
            for i in range(9):
                t.estrela(x + 70 + 110 * i, y + 80 + 60 * (i % 2), 13, b)
        if e["remendos"]:
            t.remendo(x + 300, y + 120, 70, b, giro=-7), t.remendo(x + 760, y + 90, 60, mistura(b, "8A3A2A", .5), giro=11)
    for p in (FR, CO, LA):
        t.tecido(*p), t.sombra(*p, .16, .30, .22)
    t.tecido(*MA), t.sombra(*MA, .10, .22), t.tecido(*PE), t.sombra(*PE, .28, .26), t.tecido(*AB), t.sombra(*AB, .34, .10)
    # --- bota e cinto
    x, y, w, h = EX
    t.ret(x, y, x + w, y + h, bota)
    t.ret(x, y + 150, x + w, y + 384, e["cinto"])
    t.linha([(x, y + 14), (x + w, y + 14)], 3, mistura(bota, "FFFFFF", .4), traco=(8, 6)), t.linha([(x, y + 116), (x + w, y + 116)], 14, cor(bota, .6))
    for i in range(4):
        t.linha([(x + 34, y + 30 + 20 * i), (x + 86, y + 42 + 20 * i)], 5, "FFF3D6"), t.linha([(x + 86, y + 30 + 20 * i), (x + 34, y + 42 + 20 * i)], 5, "EADFC4")
    t.linha([(x, y + 166), (x + w, y + 166)], 2.6, "E8C98A", .8, traco=(8, 6)), t.linha([(x, y + 214), (x + w, y + 214)], 2.6, "E8C98A", .8, traco=(8, 6))
    t.tecido(x, y, w, h, .12)
    return t


def imagem(nome, t, repetir=False):
    im = bpy.data.images.new(nome, t.w, t.h)
    px = np.ones((t.h, t.w, 4), np.float32)
    px[..., :3] = np.clip(t.p[::-1], 0, 1)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    n = m.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = im
    p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = .82, .25
    m.node_tree.links.new(n.outputs[0], p.inputs["Base Color"])
    return m


def _uv(o, fn):
    """fn(centro, normal) -> funcao(co) -> (px, py) na textura 1024."""
    me = o.data
    uv = (me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")).data
    for p in me.polygons:
        g = fn(p.center, p.normal)
        for li, vi in zip(p.loop_indices, p.vertices):
            x, y = g(me.vertices[vi].co)
            uv[li].uv = (min(1023, max(1, x)) / 1024, 1 - min(1023, max(1, y)) / 1024)


def _tronco(c, n):
    z = lambda v: (TOR[3] + .02 - v.z) / (TOR[3] + .02 - TOR[2]) * (FR[3] - 4) + 2
    if abs(n.y) * 1.2 > abs(n.x) or abs(n.z) > .8:
        X = FR if c.y < 0 else CO
        s = 1 if c.y < 0 else -1
        return lambda v: (min(X[0] + X[2] - 1, max(X[0] + 1, X[0] + X[2] / 2 + s * v.x / (TOR[0] * 1.03) * X[2] / 2)), z(v))
    return lambda v: (min(LA[0] + LA[2] - 1, max(LA[0] + 1, LA[0] + LA[2] / 2 + v.y / (TOR[1] * 1.05) * LA[2] / 2)), z(v))


def _anel4(P, xs, w, d, z0, z1):
    """Braco ou perna: quatro faces lado a lado (fora, frente, dentro, costas). Esquerda e direita espelham."""
    def fn(c, n):
        s = 1 if c.x > 0 else -1
        k = (0 if n.x * s > 0 else 2) if abs(n.x) * d > abs(n.y) * w * .9 else (1 if n.y < 0 else 3)
        q = P[2] / 4
        lado = (lambda v: v.y / d) if k in (0, 2) else (lambda v: (v.x - s * xs) * s / w)
        return lambda v: (P[0] + k * q + min(q - 1.5, max(1.5, (lado(v) * .48 + .5) * q)), P[1] + min(1, max(0, (z1 - v.z) / (z1 - z0))) * (P[3] - 4) + 2)
    return fn


def _extra(y0, y1, w, z0, z1):
    return lambda c, n: (lambda v: (EX[0] + 60 + max(-56, min(56, (v.x if abs(n.y) > abs(n.x) else v.y) % .28 / .28 * 112 - 56)), y0 + (z1 - v.z) / (z1 - z0) * (y1 - y0)))


# ---- cabelo -------------------------------------------------------------------------------------
# corte -> (modelo, levanta as pontas, joga para fora, limite da franja sobre o rosto)
CORTES = dict(espetado=("repicado", .62, .34, .62), franja=("repicado", .20, .14, .46), curto=("repicado", .10, .02, .66), longo=("solto", .06, .10, .52), marias=("marias", .10, .10, .56), rabo=("lateral", .08, .06, .52), solto=("solto", .16, .16, .50), coque=("solto", .05, .02, .60))


def cabelo(corte, semente=0):
    """Vertices (medidas da cabeca), faces e uv do cabelo em mechas."""
    if not _CAB:
        with np.load(ARQ) as d:
            _CAB.update({k: d[k] for k in d.files})
    nome, sobe, fora, lim = CORTES[corte]
    v, f, u, ilha = (_CAB[nome + s].copy() for s in ("_v", "_f", "_u", "_i"))
    if nome == "marias":                                                # fora as orelhas de gato do modelo
        topo, meio, qt = np.full(ilha.max() + 1, -9, np.float32), np.zeros(ilha.max() + 1), np.bincount(ilha)
        np.maximum.at(topo, ilha, v[:, 2])
        np.add.at(meio, ilha, np.abs(v[:, 0]))
        f = f[~((topo > 1.13) & (meio / qt > .45))[ilha[f[:, 0]]]]
    r = np.random.default_rng(semente)
    n = ilha.max() + 1
    t = np.clip(1 - u[:, 1], 0, 1)
    if t[v[:, 2] > .9].mean() > t[v[:, 2] < 0].mean():
        t = 1 - t
    alto = np.zeros(n, np.float32)
    np.maximum.at(alto, ilha, v[:, 2])
    ponta = np.zeros((n, 3), np.float32)
    np.add.at(ponta, ilha, v * (t[:, None] ** 2))
    d = ponta / (np.linalg.norm(ponta, axis=1, keepdims=True) + 1e-6)
    ganho = r.uniform(.35, 1.0, n) * (alto > .55)                       # so as mechas de cima levantam
    k = (t ** 1.4) * ganho[ilha]
    v += d[ilha] * (k * fora)[:, None]
    v[:, 2] += k * sobe * np.clip(.5 + v[:, 2], 0, 1)
    if corte in ("curto", "coque"):                                     # apara o que desce do pescoco e das orelhas
        b = v[:, 2] < -.35
        v[b, 2] = -.35 + (v[b, 2] + .35) * .25
    v[:, 2] = np.where(v[:, 2] > .3, .3 + (v[:, 2] - .3) * 1.10, v[:, 2])
    fino = 1.10 + r.uniform(0, .11, n)[ilha]                            # cabeca em bloco: o cabelo acompanha o canto, cada mecha numa altura
    s = (np.abs(v) ** 5.5).sum(1) ** (1 / 5.5)
    g = (s < fino) & (v[:, 2] > -.75)
    v[g] *= (fino[g] / np.maximum(s[g], .3))[:, None]
    q = lim + r.uniform(-.10, .10, n)[ilha]                             # franja nao cobre olho nem sobrancelha
    b = (v[:, 1] < -.62) & (np.abs(v[:, 0]) < .80) & (v[:, 2] < q)
    v[b, 2] = q[b] + (v[b, 2] - q[b]) * .16
    v[b, 1] = np.minimum(v[b, 1], -1.10)
    return v, f, u


class Avatar(Bloco):
    _mapa = staticmethod(mapa)

    def __init__(self, cfg):
        self.est = estilo(cfg)
        self.sem = zlib.crc32(cfg["nome"].encode())
        self.mr = imagem("roupa_" + cfg["nome"], textura(self.est, self.sem))
        base = cfg["cor_cabelo"]
        fio = cfg.get("cor_fio") or _hex(mistura(base, "FFFFFF", .42 if _claro(base) < .6 else .75))
        self.mc = imagem("cabelo_" + cfg["nome"], mechas(512, 512, _hex(cor(base, .55)), base, cfg.get("cor_ponta") or _hex(mistura(base, fio, .35)), fio, self.sem))
        super().__init__(cfg)

    def _pano(self, m, nome, fn, ang=42):
        o = self._ob(m, nome, [self.mr], ang)
        _uv(o, fn)
        return o

    def _cabeca(self):
        a, b, z0, z1 = CAB
        m = Malha()
        bloco(m, 0, 0, a, b, z0, z1, H, r=.135, q=.080, passo=.10)
        P0._cab.update(c=Vector((0, 0, (z0 + z1) / 2)), r=Vector((a, b, (z1 - z0) / 2)), bvh=_bvh(m))
        bloco(m, 0, 0, .11, .10, z0 - .05, z0 + .04, {"UpperTorso": .5, "Head": .5}, r=.05, q=.01, passo=1)
        self._ob(m, "Cabeca", [self.pele], 60)

    def _roupa_adulta(self):
        for r in self.cfg.get("pecas", ()):                             # so acessorios: a roupa em si ja esta pintada
            n, *k = r if isinstance(r, (list, tuple)) else (r,)
            if n in ("oculos", "bone", "touca", "capacete_obra", "chapeu_mago", "fone", "bigode", "barba"):
                getattr(self, "_p_" + n)(*k)

    def _corpo(self):
        e = self.est
        tipo, curta = e["tipo"], e["curta"] or e["tipo"] == "camiseta"

        def pt(z):
            u = smooth(.70, .78, z)
            return {"UpperTorso": u, "LowerTorso": 1 - u}
        m = Malha()
        bloco(m, 0, 0, TOR[0], TOR[1], TOR[2] + .02, TOR[3], pt, r=.045, q=.030, passo=.11)
        if self.cfg.get("barriga"):
            bloco(m, 0, -TOR[1] - .015, .235, .070, .72, 1.03, {"UpperTorso": .6, "LowerTorso": .4}, r=.06, q=.07, passo=1)
        self._pano(m, "Tronco", _tronco)
        if tipo in ("casaco", "jaqueta", "terno"):                      # frente do casaco com espessura de verdade
            m = Malha()
            for s in (-1, 1):
                for i in range(6):
                    v0, v1 = i / 6, (i + 1) / 6
                    zs = [TOR[3] + .004 - (TOR[3] - .64) * v for v in (v0, v1)]
                    xs = [TOR[0] * abre(e, v) for v in (v0, v1)]
                    fr = [[m.add((s * x, y, z), pt(z)) for x, y in ((X, -TOR[1] + .004), (X, -TOR[1] - .026), (TOR[0] * .80, -TOR[1] - .026), (TOR[0] + .012, -TOR[1] + .030), (TOR[0] + .012, .02))] for z, X in zip(zs, xs)]
                    for j in range(4):
                        m.face((fr[0][j], fr[0][j + 1], fr[1][j + 1], fr[1][j]))
                    if i == 0:
                        t0 = [m.add((s * x, y, zs[0]), pt(1.2)) for x, y in ((xs[0], -.05), (TOR[0], -.05))]
                        m.face((fr[0][0], fr[0][1], fr[0][2], fr[0][3], t0[1], t0[0]))
            self._pano(m, "Frente", _tronco)
        gola = self.est["cachecol"] or (e["b"] if tipo in ("casaco", "jaqueta", "tunica") else None)
        if gola:
            m = Malha()
            fofo = bool(e["cachecol"])
            bloco(m, 0, .012, .175 + .035 * fofo, .150 + .035 * fofo, 1.185, 1.255 + .035 * fofo, U, r=.09, q=.022 + .012 * fofo, passo=1)
            if fofo:
                bloco(m, .11, -TOR[1] - .040, .052, .020, .90, 1.20, U, r=.02, q=.014, idx=1, passo=1), bloco(m, 0, .012, .216, .190, 1.215, 1.245, U, r=.09, q=.010, idx=1, passo=1)
            self._ob(m, "Gola", [mat("liso", gola, .9), mat("liso", _hex(cor(gola, .76)), .9)])
        if e["capuz"] or tipo == "moletom":
            m = Malha()
            m.caminho([(-.12, -TOR[1] - .015, 1.185), (-.29, .02, 1.245), (-.20, .27, 1.235), (0, .30, 1.150), (.20, .27, 1.235), (.29, .02, 1.245), (.12, -TOR[1] - .015, 1.185)], [(0, .030), (.3, .052), (.5, .085), (.7, .052), (1, .030)], U, 0, 14, 36, up=(0, 0, 1))
            self._ob(m, "Capuz", [mat("liso", _hex(cor(e["a"], .92)), .9)])
        m = Malha()
        for l, s in P0.LADOS:
            x, z0, W = s * BRA["x"], BRA["z0"], {l + "Hand": 1.0}
            bloco(m, x, 0, BRA["w"] - .014, BRA["d"] - .016, z0 - .010, z0 + .16, lambda z, l=l: {l + "Hand": 1 - smooth(.70, .75, z), l + "LowerArm": smooth(.70, .75, z)}, r=.035, q=.026, passo=.06)
            bloco(m, x - s * .035, -BRA["d"] - .002, .036, .022, z0 + .030, z0 + .115, W, r=.016, q=.014, passo=1)
        self._ob(m, "Maos", [self.pele])
        m = Malha()
        larga = .030 if tipo in ("casaco", "tunica") else .006
        fa = lambda t: (1 + larga / BRA["w"] * 1.6 * (1 - smooth(0, .34, t)) + .03 * smooth(.75, 1, t),) * 2
        for l, s in P0.LADOS:
            if curta:
                bloco(m, s * BRA["x"], 0, BRA["w"], BRA["d"], BRA["z0"] + .11, 1.06, _peso_braco(l), r=.035, q=.02, idx=1, passo=.05)
                bloco(m, s * BRA["x"], 0, BRA["w"] + .013, BRA["d"] + .013, .945, BRA["z1"] + .010, _peso_braco(l), r=.035, q=.022, passo=.09)
            else:
                bloco(m, s * BRA["x"], 0, BRA["w"], BRA["d"], BRA["z0"] + .10, BRA["z1"], _peso_braco(l), r=.035, q=.024, passo=.05, forma=fa)
        o = self._ob(m, "Mangas", [self.mr, self.pele])
        _uv(o, _anel4(MA, BRA["x"], BRA["w"] + larga, BRA["d"] + larga, BRA["z0"] + .10, BRA["z1"] + .01))
        if tipo in ("uniforme", "tunica") or e.get("ombreira"):
            m = Malha()
            for l, s in P0.LADOS:
                bloco(m, s * (BRA["x"] - .005), 0, BRA["w"] + .030, BRA["d"] + .026, 1.150, 1.235, {l + "UpperArm": 1.0}, r=.05, q=.030, passo=1), bloco(m, s * (BRA["x"] - .005), 0, BRA["w"] + .036, BRA["d"] + .032, 1.150, 1.172, {l + "UpperArm": 1.0}, r=.05, q=.008, idx=1, passo=1)
            self._ob(m, "Ombreira", [mat("liso", _hex(cor(e["a"], .80)), .6), mat("liso", e["b"], .5)])
        m = Malha()
        for l, s in P0.LADOS:
            x, w, d = s * PER["x"], PER["w"], PER["d"]
            bloco(m, x, 0, w, d, .085, PER["z1"] + .03, _peso_perna(l), r=.035, q=.02, passo=.05)
        self._pano(m, "Calca", _anel4(PE, PER["x"], PER["w"], PER["d"], .085, PER["z1"] + .03))
        m = Malha()
        bloco(m, 0, 0, TOR[0] + .014, TOR[1] + .014, .665, .725, Q, r=.04, q=.006, passo=1)
        self._pano(m, "Cinto", _extra(160, 220, 1, .665, .725))
        m = Malha()
        bloco(m, 0, -TOR[1] - .020, .040, .010, .655, .735, Q, r=.008, q=.004, passo=1), bloco(m, .20, -TOR[1] - .030, .050, .028, .590, .700, Q, r=.015, q=.012, idx=1, passo=1)
        self._ob(m, "Fivela", [mat("liso", "F0C04A", .35), mat("liso", _hex(cor(e["cinto"], 1.25)), .7)])
        m, k = Malha(), Malha()
        for l, s in P0.LADOS:
            x, w, F = s * PER["x"], PER["w"], {l + "Foot": 1.0}
            bloco(k, x, -.030, w + .012, .204, 0, .045, F, r=.05, q=.012, passo=1)
            bloco(m, x, -.026, w + .002, .190, .040, .140, F, r=.05, q=.035, passo=1)
            bloco(m, x, 0, w + .010, d + .010, .120, .215, {l + "Foot": .25, l + "LowerLeg": .75}, r=.04, q=.014, passo=1)
        self._pano(m, "Bota", lambda c, n: (lambda v: (EX[0] + 60 + max(-56, min(56, ((abs(v.x) - PER["x"]) if abs(n.y) >= abs(n.x) or n.z > .6 else v.y * .8) / PER["w"] * 56)), 2 + (.215 - v.z) / .175 * 138)))
        self._ob(k, "Sola", [mat("liso", e["sola"], .7)])
        if e["saia"]:
            self._saia(e["saia"])
        if e["capa"]:
            self._capa(e["capa"])

    def _saia(self, compr):
        """Aba aberta na frente: acompanha as pernas embaixo e o quadril em cima."""
        z0, z1, N = .70 - .56 * compr, .725, 26
        a0, b0, a1, b1 = TOR[0] + .020, TOR[1] + .022, TOR[0] + .105, TOR[1] + .125
        vao = .20 if self.est["tipo"] != "tunica" else .055
        m, linhas = Malha(), []
        for k in range(6):
            v = k / 5
            z, lin = z1 + (z0 - z1) * v, []
            for i in range(N + 1):
                g = -math.pi / 2 + vao + (2 * math.pi - 2 * vao) * i / N
                a, b = a0 + (a1 - a0) * v, b0 + (b1 - b0) * v
                cs, sn = math.cos(g), math.sin(g)
                p = lambda q, e: math.copysign(abs(q) ** e, q)
                onda = 1 + .035 * v * math.sin(i * 2 * math.pi / 5.2)
                x, y = a * p(cs, .55) * onda, b * p(sn, .55) * onda
                d = smooth(-.16, .16, x)
                w = .72 * smooth(0, .8, v)
                lin.append(m.add((x, y, z), {"LowerTorso": 1 - w, "RightUpperLeg": w * (d if P0.LADOS[0][0] == "Right" and P0.LADOS[0][1] > 0 or P0.LADOS[1][0] == "Right" and P0.LADOS[1][1] > 0 else 1 - d), "LeftUpperLeg": w * (1 - d if P0.LADOS[0][0] == "Right" and P0.LADOS[0][1] > 0 or P0.LADOS[1][0] == "Right" and P0.LADOS[1][1] > 0 else d)}))
            linhas.append(lin)
        for A, B in zip(linhas, linhas[1:]):
            for i in range(N):
                m.face((A[i], A[i + 1], B[i + 1], B[i]))
        o = self._ob(m, "Aba", [self.mr], 180)
        me = o.data
        uv = me.uv_layers.new(name="UVMap").data
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices):
                k, i = divmod(vi, N + 1)
                uv[li].uv = ((AB[0] + 2 + (AB[2] - 4) * i / N) / 1024, 1 - (AB[1] + 2 + (AB[3] - 4) * k / 5) / 1024)
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness, s.offset = .014, 0
        while o.modifiers[0].name != "Espessura":
            with bpy.context.temp_override(object=o):
                bpy.ops.object.modifier_move_up(modifier="Espessura")

    def _capa(self, c):
        m, N, linhas = Malha(), 10, []
        for k in range(7):
            v = k / 6
            z, L = 1.215 - 1.0 * v, .25 + .16 * v
            w = {"UpperTorso": 1 - .75 * smooth(.2, .9, v), "LowerTorso": .75 * smooth(.2, .9, v)}
            linhas.append([m.add((L * (2 * i / N - 1), TOR[1] + .035 + .15 * v + .022 * v * math.sin(i * 2.2) - .05 * abs(2 * i / N - 1) ** 3, z), w) for i in range(N + 1)])
        for k, (A, B) in enumerate(zip(linhas, linhas[1:])):
            for i in range(N):
                m.face((A[i], A[i + 1], B[i + 1], B[i]), 1 if k == 5 else 0)
        o = self._ob(m, "Capa", [mat("liso", c, .85), mat("liso", self.est["b"], .7)], 180)
        s = o.modifiers.new("Espessura", 'SOLIDIFY')
        s.thickness = .014

    def _cabelo(self):
        c = self.cfg
        corte = c.get("corte") or "franja"
        base = c["cor_cabelo"]
        if corte not in CORTES:
            if corte == "nenhum":
                return
            m = Malha()
            blocos.CORTES[corte](m)
            o = self._ob(m, "Cabelo", [mat("liso", base, .8), mat("liso", _hex(mistura(base, "FFFFFF", .10)), .8)], 30)
            return
        v, f, u = cabelo(corte, self.sem)
        me = bpy.data.meshes.new(self.nome + "_Cabelo")
        me.from_pydata([P0.mundo(p) for p in v.tolist()], [], f.tolist())
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", (u[f.ravel()] * (.55, 1)).astype(np.float32).ravel())
        me.materials.append(self.mc)
        me.shade_smooth()
        o = bpy.data.objects.new(self.nome + "_Cabelo", me)
        self.col.objects.link(o)
        P0.prender(o, self.rig, H)
        m = Malha()                                                     # couro cabeludo: nada de pele entre as mechas
        _cubo(m, (-1.01, 1.01), (-.97, 1.03), (.74, 1.02), q=.085, r=.135), _cubo(m, (-1.02, 1.02), (.20, 1.04), (-.35, .72), r=.11)
        if corte == "coque":
            m.superelipsoide(P0.mundo((0, .55, 1.42)), .115, .105, .095, 2.2, H, 0, 24, 14)
        self._ob(m, "Couro", [mat("liso", _hex(cor(base, .62)), .9)], 60)


    def _fios(self, nome, lista):
        """Mechas soltas: [(pontos nas medidas da cabeca, largura)], com a mesma textura do cabelo."""
        vs, fs, us, r = [], [], [], np.random.default_rng(self.sem + 5)
        for pts, larg in lista:
            n, a, u0 = len(pts) - 1, len(vs), r.uniform(0, .8)
            for i, p in enumerate(pts):
                v = i / n
                L = larg * (1 - v ** 2.2) ** .7 * (.75 + .5 * min(1, v * 3)) + .004
                for s, f in ((-1, 0), (0, -.45 * larg), (1, 0)):
                    vs.append(P0.mundo((p[0] + s * L, p[1] + f, p[2])))
                    us.append((u0 + .09 * (s + 1), 1 - v))
                if i:
                    b = a + 3 * i
                    fs += [(b - 3, b - 2, b + 1, b), (b - 2, b - 1, b + 2, b + 1)]
        me = bpy.data.meshes.new(self.nome + nome)
        me.from_pydata(vs, [], fs)
        uv = me.uv_layers.new(name="UVMap").data
        for q in me.loops:
            uv[q.index].uv = us[q.vertex_index]
        me.materials.append(self.mc)
        me.shade_smooth()
        o = bpy.data.objects.new(self.nome + nome, me)
        self.col.objects.link(o)
        P0.prender(o, self.rig, H)

    def _p_barba(self, cor_b):
        """Barba comprida em mechas, da orelha ao peito, com bigode."""
        L, r = [], np.random.default_rng(self.sem)
        for c, (z0, comp, y0) in enumerate(((-.50, 1.0, -1.08), (-.62, 1.0, -1.12), (-.70, .82, -1.17))):
            for i in range(9):
                u = (i + .5 * (c % 2)) / 8 * 2 - 1
                if abs(u) > 1:
                    continue
                x, k = .92 * u, comp * (2.25 - 1.45 * abs(u) ** 1.4) * r.uniform(.88, 1.08)
                z = z0 + .55 * abs(u) ** 2.2
                L.append(([(x, y0 + .06 * abs(u), z), (x * .94, y0 - .14, z - .30 * k), (x * .68, y0 - .17, z - .68 * k), (x * .34 + r.uniform(-.06, .06), y0 - .06, z - k)], .17))
        for s in (-1, 1):
            for j in range(3):
                L.append(([(s * .02, -1.16, -.30 - .03 * j), (s * .24, -1.22, -.29 - .05 * j), (s * .50, -1.20, -.38 - .08 * j), (s * (.70 - .06 * j), -1.10, -.62 - .10 * j)], .075))
        self._fios("_Barba", L)


class RostoAvatar(RostoBloco):
    """Olho grande com iris da cor da pessoa, cilio grosso, brilho e bochecha corada. Le no celular e muda de verdade a cada emocao."""

    def desenhar(self, nome, piscar=0, boca=0, olhar=0):
        k, c = CARAS[nome], self.p.cfg
        iris, claro = c.get("iris", "4A2C18"), None
        iris = _hex(mistura(iris, "FFFFFF", .12))
        claro, fundo = fosco(_hex(mistura(iris, "FFFFFF", .45))), fosco(iris)
        x0, cz = .39, .02
        susto, riso = k["abre"] > 1.1, nome in ("risada", "dormindo")
        rx, rz = .185 * min(1.12, k["abre"]), .215 * min(1.20, k["abre"])
        rub = fosco(_hex(mistura(c["pele"], "E8503C", .34)))
        for s in (-1, 1):
            if nome in ("sorriso", "risada", "vergonha", "genial", "surpreso"):
                self.elipse(s * .66, cz - .30, .115, .055, rub, 0)
            alt = max(-1, k["palp"] * (1 - piscar) - piscar)
            cx = s * x0
            if riso or alt < -.8:
                h = .10 if nome == "risada" else -.06
                self.traco([(cx - rx, cz - h * .5), (cx, cz + h), (cx + rx, cz - h * .5)], .075, self.preto, 3, .6)
            else:
                lim = min(1, alt + .42)
                corte = (lim, k["incl"] * -s) if lim < 1 or k["incl"] else None
                self.elipse(cx, cz, rx + .022, rz + .020, self.preto, 1, corte)
                self.elipse(cx, cz, rx, rz, self.branco, 2, corte)
                ri = (.128 if not susto else .072 if nome == "chocado" else .092)
                ix, iz = cx + k["px"] * 1.3 + olhar * 1.3, cz + k["pz"] - .008
                teto = (cz + rz * lim - iz) if corte else 9
                cz_ = lambda r, zc=iz: ((cz + rz * lim - zc) / r, k["incl"] * -s * rz / rx * .9) if corte and (cz + rz * lim - zc) / r < 1.2 else None
                self.elipse(ix, iz, ri + .014, (ri + .014) * 1.14, self.preto, 3, cz_((ri + .014) * 1.14))
                self.elipse(ix, iz, ri, ri * 1.14, fundo, 4, cz_(ri * 1.14))
                self.elipse(ix, iz - ri * .42, ri * .74, ri * .56, claro, 5, cz_(ri * .56, iz - ri * .42))
                self.elipse(ix, iz, ri * .50, ri * .58, self.preto, 6, cz_(ri * .58))
                if teto > ri * .5:
                    self.elipse(ix + ri * .36, iz + ri * .40, ri * .30, ri * .32, self.branco, 7)
                    self.elipse(ix - ri * .40, iz - ri * .45, ri * .15, ri * .15, self.branco, 7)
                zt, i = cz + rz * lim, k["incl"] * rz * -1
                w = rx * math.sqrt(max(.30, 1 - min(.94, max(-.6, lim)) ** 2)) if lim < 1 else rx * .62
                self.traco([(s * (x0 - w - .015), zt - (.035 if lim >= 1 else .006) - i * .9), (cx, zt + .016), (s * (x0 + w + .070), zt - (.045 if lim >= 1 else .012) + i * .9)], .066, self.preto, 8, .6)
            a, b, c3 = k["sobr"] if s < 0 else k["sobr2"]
            e = -.03 if not susto else .0
            self.traco([(s * .17, a + e), (s * .36, b + e + .015), (s * .60, c3 + e)], .092, self.sobr, 3, .55)
        self._boca(k["tipo"], boca)
