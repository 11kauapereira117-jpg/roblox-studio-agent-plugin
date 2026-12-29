"""Exemplo dos cenarios e pecas 3: LUGAR=beco|telhados|nuvens|ceu_escola|casamento_no_ar"""
import os; from cenarios3 import *; import cenarios3
LEG = [(0, 1, "exemplo", 0)]; SOM = []; CALA = []
def monta(D):
    getattr(cenarios3, os.environ.get("LUGAR", "beco"))(); T = Ator("TEO", D); G = grava(); C = Cob(); P = Papel("TEO", .3).fica(-.4, -.3, 0, .11); P.em(0, **SUSTO)
    def quadro(t): poe(T, P, t); poe_g(G, T); C.poe((.7, 1.1, 0), -10, cenho=20, olhar=(-.4, -.7)); camera((0, -4.6, 1.0), (.1, .3, 1.3), 23, (0, 0, 1), 7)
    return dict(dur=1, vivo=1, quadro=quadro)
