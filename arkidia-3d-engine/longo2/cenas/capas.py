"""Tres conceitos de capa para "E se toda mentira virasse verdade?", planejados antes da animacao. python3 capas.py saida.json"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from atuacao import *
Q = []; elenco = {"h": "heroi", "g": "heroi", "m0": "mae", "m1": "mae", "m2": "mae", "m3": "mae", "m4": "mae"}
def M4(o, R=np.eye(3), k=1.0): return [round(float(x), 4) for x in (*o, *(R[:, 0] * k), *(R[:, 1] * k), *(R[:, 2] * k))]
def quadro(cam, obj=(), porta=0.0, **g): Q.append(dict(cam=cam, hora="dia", gente={k: {a: b for a, b in quadros(v, 3, 1)[0].items() if a[0] != "_"} for k, v in g.items()}, obj=list(obj), porta=porta, claro=0.0))
def gente(tipo, pos, ang, face, **x): a = Ator(tipo, tipo); a.poe(-2, pos=pos, ang=ang, vida=0, pisca=0, **{k: v for k, v in x.items() if k in BASE}); a.rosto(-1, face, **{k: v for k, v in x.items() if k in ("olhar", "boca", "corado")}); return a

# A: o gemeo inventado senta do lado dele e nao para de sorrir
h = gente("heroi", [-.42, 0, .55], 14, "susto", cab=[0, 6, -4], olhar=[.75, 0]); h.mao(-1, "d", [-.33, .98, .24], .1, "aberta", [-.3, .9, .2], [0, 0, -1]); h.mao(-1, "e", [.10, .98, .27], .1, "aponta", [1, .15, .1], [0, .3, 1])
g = gente("heroi", [.36, 0, .42], -10, "radiante", cab=[0, -8, 8]); g.mao(-1, "e", [.44, 1.12, .16], .1, "aberta", [.3, .95, 0], [0, 0, -1])
quadro([.0, 1.10, 2.52, .02, 1.19, .3, 40, -3], h=h, g=g)
# B: "minha mae deixou": uma mae para cada vez que ele disse
h = gente("heroi", [-.02, 0, 1.12], 4, "culpa", cab=[6, 0, 5], omb=.03, olhar=[-.5, .1], boca=[.66, .55, .30, 0]); h.mao(-1, "d", [-.27, .93, .26], .1, "reta", [-.8, .2, .5], [0, -1, 0]); h.mao(-1, "e", [.27, .93, .26], .1, "reta", [.8, .2, .5], [0, -1, 0])
ms = {}
for i, (x, z, a) in enumerate(((-1.18, .30, 30), (-.60, -.16, 12), (.0, -.42, 0), (.62, -.16, -12), (1.20, .30, -30))): m = gente("mae", [x, 0, z], a, "desconfiada", cab=[8, 0, 0], olhar=[0, -.1]); m.mao(-1, "d", [-.17, .80, .03], .1, "punho", cot=[-1, -.1, -.55]); m.mao(-1, "e", [.17, .80, .03], .1, "punho", cot=[1, -.1, -.55]); ms[f"m{i}"] = m
quadro([0, 1.06, 2.40, 0, 1.22, .2, 55, 0], h=h, **ms)
# C: "eu sou rico": o quarto lotado e a mae na porta
h = gente("heroi", [.30, 0, 1.02], -6, "deboche", cab=[0, -4, 6], oculos=1.0, boca=[.66, 1, .35, .1]); h.mao(-1, "d", [-.36, 1.04, .26], .1, "segura", [-.25, .9, .3], [0, .1, 1]); h.mao(-1, "e", [.165, .655, .03], .1, "punho", cot=[1, -.1, -.55])
m = gente("mae", [-.98, 0, .12], 26, "susto", cab=[0, 6, 0]); m.mao(-1, "d", [-.20, 1.42, .23], .1, "aberta", [.05, 1, 0], [0, .1, 1]); m.mao(-1, "e", [.20, 1.42, .23], .1, "aberta", [-.05, 1, 0], [0, .1, 1])
R_ = random.Random(3); O = [["pilha", M4((x, 0, z), rot(yaw=y)), {"n": n, "c": 3, "l": 3, "s": s}] for s, (x, z, n, y) in enumerate(((-.25, -.75, 170, 8), (.55, -.95, 260, -12), (1.35, -.35, 210, 14), (1.45, .55, 120, -8), (-1.75, -.55, 150, 20), (-.30, .30, 60, 30)))]
j = h.junta(3); p, Mm = j["mao"][0]; O += [["nota", M4(p + Mm @ V((i - 1) * .02, .15, -.035), Mm @ rot(90, 0, 0) @ rot(0, (i - 1) * 24, 0) @ rot(0, 90, 0)), {"d": .4}] for i in range(3)]
O += [["nota", M4((R_.uniform(-1.4, 1.6), R_.uniform(1.5, 2.1), R_.uniform(-.3, 1.0)), rot(R_.uniform(-50, 50), R_.uniform(0, 360), R_.uniform(-50, 50)), 1.4), {"d": R_.uniform(-1, 1)}] for i in range(16)]
quadro([.12, 1.02, 2.62, -.10, 1.16, .3, 44, 3], O, 1.3, h=h, m0=m)
json.dump(dict(ambiente="quarto", elenco=elenco, quadros=Q), open(sys.argv[1], "w"), separators=(",", ":"), default=float); print(len(Q), "capas")
