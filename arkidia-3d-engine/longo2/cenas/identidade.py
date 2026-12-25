"""Folha de identidade: vistas, expressoes e maos do elenco, cada fileira num quadro. python3 identidade.py saida.json"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from atuacao import *
Z = 100.0; quadros_, elenco = [], {}                       # longe do cenario: fundo liso


def fileira(itens, camera, passo=.9):                       # itens: (tipo, giro, rosto, funcao de pose)
    g = {}
    for i, (tipo, ang, face, pose) in enumerate(itens):
        a = Ator(tipo, tipo); a.poe(-2, pos=[(i - (len(itens) - 1) / 2) * passo, 0, Z], ang=ang, vida=0, pisca=0); a.rosto(-1, face)
        if pose: pose(a)
        n = f"{tipo}{i}"; elenco[n] = tipo; g[n] = {k: v for k, v in quadros(a, 3, 1)[0].items() if k[0] != "_"}
    quadros_.append(dict(cam=camera, hora="dia", gente=g, obj=[], porta=0.0, claro=0.0))


corpo = [0, .80, Z + 7.6, 0, .74, Z, 13.5, 0]; busto = lambda y: [0, y, Z + 6.4, 0, y, Z, 23, 0]
def aponta(a): a.mao(-1, "d", [-.34, 1.02, .30], .1, "aponta", [-.3, .8, .4], [-.2, .2, 1]); a.mao(-1, "e", [.165, .655, .03], .1, "punho", cot=[1, -.1, -.55]); a.faz(-1, .1, dict(esp=[-4, 0, 4], cab=[0, 6, 6], hip=[.02, 0, 0]))
def joga(a): a.mao(-1, "d", [-.42, 1.16, .14], .1, "aberta", [-.3, .95, 0], [0, 0, -1]); a.mao(-1, "e", [.42, 1.16, .14], .1, "aberta", [.3, .95, 0], [0, 0, -1]); a.faz(-1, .1, dict(esp=[-10, 0, 0], cab=[-8, 0, 0], omb=.02))
def ombros(a): a.mao(-1, "d", [-.40, .86, .20], .1, "reta", [-.8, .1, .5], [0, -1, 0]); a.mao(-1, "e", [.40, .86, .20], .1, "reta", [.8, .1, .5], [0, -1, 0]); a.faz(-1, .1, dict(omb=.035, cab=[0, 0, 11]))
def cintura(a): y = .655 if a.tipo == "heroi" else .80; a.mao(-1, "d", [-.17, y, .03], .1, "punho", cot=[-1, -.1, -.55]); a.mao(-1, "e", [.17, y, .03], .1, "punho", cot=[1, -.1, -.55]); a.faz(-1, .1, dict(cab=[4, 0, -7], hip=[-.025, 0, 0]))
def passo(a): a.faz(-1, .1, dict(pd=[-.09, .03, -.20], pe=[.09, 0, .20], pdr=[24, 0], per=[-10, 0], md=[-.24, .62, .20], me=[.24, .62, -.14], hip=[0, -.02, 0], esp=[6, 0, 0]))
fileira([("heroi", a, "confiante", None) for a in (0, 38, 90, 180)] + [("mae", a, "alegre", None) for a in (0, 38, 90, 180)], [0, .80, Z + 14, 0, .76, Z, 14.4, 0], .78)
fileira([("heroi", 0, f, None) for f in ("neutro", "confiante", "deboche", "concentrado", "alegre", "radiante")], busto(1.32), .72)
fileira([("heroi", 0, f, None) for f in ("susto", "dor", "tedio", "surpresa", "desconfiada", "culpa")], busto(1.32), .72)
fileira([("mae", 0, f, None) for f in ("neutro", "radiante", "preocupada", "dividida", "desconfiada", "susto")], busto(1.52), .72)
fileira([("heroi", 10, "confiante", aponta), ("heroi", -8, "radiante", joga), ("heroi", 0, "culpa", ombros), ("heroi", 8, "deboche", cintura), ("heroi", 78, "neutro", passo), ("mae", 6, "desconfiada", cintura)], [0, .84, Z + 14, 0, .80, Z, 15.4, 0], 1.02)
json.dump(dict(ambiente="quarto", elenco=elenco, quadros=quadros_), open(sys.argv[1], "w"), separators=(",", ":"), default=float); print(len(quadros_), "fileiras")
