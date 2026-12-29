"""EXEMPLO de cena no visual oficial (2 s, sem historia): copiar para cenas2/ e trocar tudo. Dois planos, dois bonecos, arraial vivo."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "cenas2"))
from base_ import *; from arraial2 import arraial
LEG = [(0, 2, "Exemplo", 0)]; SOM = [(.5, "pop", .3, 0, 420)]; CALA = []
def monta(D):
    v = arraial(); T, U = Ator("TEO", D), Ator("DUDU", D); a = Papel("TEO").fica(.22, 0, -14); b = Papel("DUDU").fica(-.32, .18, 18); a.k["olhar"] = [(0, (-.1, -2, 1.1))]; a.em(0, cara="gargalha", maoE=("p", (.16, -.06, .22), None)); b.em(0, cara="surpresa", maoD=("p", (.04, -.2, .04), None)); b.k["olhar"] = [(0, (.2, -1, .95))]
    def quadro(t):
        v(t); T.poe(*a.pose(t)); U.poe(*b.pose(t))
        if t < 1: camera((.10, -1.75, .62), (0, .3, .98), 24, (0, 0, .9), 4)
        else: camera((-.2, -3.6, .55), (0, .5, 1.62), 24, (0, 0, .9), 6)
    return dict(dur=2, quadro=quadro, vivo=1)
