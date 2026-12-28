"""Numeros que caem do ceu e pesam (V3.2). FONTE24=letra.ttf blender -b --factory-startup --python-exit-code 1 -P kit32.py -- PASTA numeros
zero32 = zero de 2,3 m com buraco para olhar atraves (base em y 0); mil32 = 1.043 de 3,3 m de largura; nota32 = vinte reais de brinquedo."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../v30")
import kit30 as K30
from kit30 import *
def numeros():
    n, m = 84, 24; a, u = np.meshgrid(np.arange(n) * 2 * pi / n, np.arange(m) * 2 * pi / m, indexing="ij"); r = .235 * np.cos(u)      # anel oval fechado, sem emenda
    P = np.c_[((.60 + r) * np.cos(a)).ravel(), (1.18 + (.945 + r) * np.sin(a)).ravel(), (.235 * np.sin(u)).ravel()]; i = lambda x, y: (x % n) * m + y % m
    poe("zero32", "m16_plastico", P, [(i(x, y), i(x + 1, y), i(x + 1, y + 1), i(x, y + 1)) for x in range(n) for y in range(m)], hexa("E9A93A"), True)
    L = Lug("mil32", (0, 0, 0)); L.escreve("1.043", (0, .80, 0), 1.72, "E9A93A", None, .24)
    L = Lug("nota32", (0, 0, 0)); L.caixa((0, 0, 0), (.46, .22, .012), "E8C25A", "m18_papel", .004); [(L.caixa((0, 0, s * .008), (.41, .17, .004), "F6E3A6", "m18_papel", .002), L.escreve("R$20", (0, 0, .013 * s), .13, "A8641E", giro(0 if s > 0 else pi, "y"), .002)) for s in (1, -1)]
if __name__ == "__main__":
    numeros(); exporta("numeros32"); json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + "/numeros32_mapa.json", "w"))
