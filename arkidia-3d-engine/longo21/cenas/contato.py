"""Teste tecnico de contato (12 s, sem narracao): carinho, zoom no cachorro, abraco com bochecha amassada, abraco em grupo com o cachorro gigante. python3 contato.py saida.json"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from contato import *
from camera import Camera
FPS, DUR = 24, 13.2; Id = np.eye(3); T2, T3, T4, T5, T6 = 1.6, 3.7, 6.9, 9.2, 10.4
Trilha.corte = [T2, T3, T4, T5, T6]; h = Ator("heroi", "heroi"); m = Ator("mae", "mae"); c = Cao(); cam = Camera()
JOELHO = dict(hip=[0, -.315, 0], pd=[-.12, .05, -.30], pdr=[58, -6], pe=[.13, 0, .20], per=[0, 12], jd=[-.25, -.6, 1], je=[.35, .4, 1])

sup = lambda at, nm, d: (lambda t: na_bola(bolas(at, at.junta(t))[nm], d))        # ponto da superficie de uma parte do corpo
pele = lambda f, dedos: (lambda t: (*f(t), dedos))

# ---------- 1. carinho na cabeca
c.poe(0, pos=[.34, 0, .30], ang=-12, senta=1, cab=[-4, -14, 0]); c.rosto(-.3, "alegre", .01); c.faz(.35, .3, dict(cab=[-10, -20, -10])); c.rosto(.55, "carinho", .2)
h.poe(0, pos=[-.24, 0, .16], ang=34, **JOELHO, esp=[12, 4, 4], cab=[10, 14, 6]); h.rosto(-.3, "alegre", .01, olhar=[.5, -.35]); h.mao(-.1, "d", [-.20, .30, .26], .02, "solta")
def afago(t): j = c.junta(t); o, H = j["cab"]; x = .05 * math.sin(t * 9); return o + H @ V(-.03 + x * .8, .137 - abs(x) * .25, -.02 + x), H @ V(x, 1, -.05), H @ V(.35, 0, -1)
gruda(h, 0, T2, "e", afago, .05)
cam.plano(0, T2, (.16, .92, 2.15), (.06, .82, .2), 46, para=((.14, .90, 2.05), (.06, .84, .2), 43), foco="h")

# ---------- 2. dois dedos: o cachorro cresce
h.poe(T2, pos=[-.95, 0, .30], ang=66, hip=[0, 0, 0], pd=[-.13, 0, -.08], pe=[.12, 0, .10], pdr=[0, -9], per=[0, 9], jd=[-.18, 0, 1], je=[.18, 0, 1], esp=[-4, 0, 0], cab=[8, -14, 0], mdw=0, mew=0, me=[.225, .54, .035], de=[0, 0, 0], ne=[0, 0, 0]); h.rosto(T2, "concentrado", .02, olhar=[.2, -.2])
c.poe(T2, pos=[.62, 0, .20], ang=-38, senta=0, cab=[-6, 0, 0]); c.rosto(T2, "curioso", .02)
zoom(h, 2.25, 2.90, antes=.6); h.faz(2.25, .7, dict(esp=[-10, 0, 0], cab=[0, -14, 0])); h.rosto(2.85, "radiante", .15)
c.faz(2.28, .60, dict(esc=1.62)); c.faz(2.88, .10, dict(esc=1.52)); c.faz(2.98, .12, dict(esc=1.56)); c.rosto(2.35, "susto", .1); c.faz(2.30, .5, dict(esp=[8, 0, 0], cab=[-16, 0, 0])); c.rosto(3.0, "alegre", .15); c.faz(3.0, .3, dict(cauda=[62, 40, 4.0], cab=[-4, 0, 8], esp=[0, 0, 0]))
MAO_ = (h.junta(2.6)["mao"][0][0] + h.junta(2.6)["mao"][0][1] @ V(0, .11, 0)); ALVO = V(.62, .50, .20); OLHO = MAO_ - un(ALVO - MAO_) * .56 + V(.02, .07, .20)
cam.plano(T2, 2.2, (-.42, .92, 2.16), (-.15, .92, .2), 56, para=((-.42, .90, 2.10), (-.15, .92, .2), 54), foco="h"); cam.plano(2.2, 3.02, OLHO, ALVO + V(-.10, .14, .02), 58, para=(OLHO + V(-.05, .0, .06), ALVO + V(-.10, .20, .02), 66), foco=""); cam.plano(3.02, T3, (-.30, .62, 1.84), (-.10, .90, .2), 66, para=((-.30, .60, 1.88), (-.10, .90, .2), 67), foco="h")

# ---------- 3. abraco de joelhos: bracos em volta do pescoco, bochecha com bochecha
c.poe(T3, pos=[.36, 0, .22], ang=-14, senta=1, esc=1.5, cab=[-6, -2, 6], cauda=[40, 30, 3.0]); c.rosto(T3, "alegre", .02); c.rosto(4.35, "carinho", .15); c.faz(4.2, .35, dict(cab=[-8, 8, 13]))
h.poe(T3, ang=24, pos=[-.50, 0, .30], **JOELHO, esp=[2, 0, 0], cab=[0, 8, 0], mdw=0, mew=0, md=[-.22, .45, .24], me=[.26, .62, .30], dd=[0, 0, 0], nd=[0, 0, 0], fd=MAO["aberta"], fe=MAO["aberta"]); h.rosto(T3, "alegre", .02, olhar=[.7, .1])
h.faz(3.75, .5, dict(esp=[5, 0, -12], cab=[0, -26, -12])); h.livre.append((T3, T4)); X = h.val("pos", 3.8) + V(.24, 0, 0); h.faz(3.75, .48, dict(pos=X))
gruda(h, 4.25, T4, "d", pele(sup(c, "peito", (-.7, .15, 1)), (1, .35, 0)), .4, cot=[-.8, -1, .3]); gruda(h, 4.32, T4, "e", pele(sup(c, "pesc", (-.35, .3, -1)), (1, -.2, 0)), .4, cot=[1, -.4, -.8])
for _ in range(3): X = encosta(h, "cab", c, "cab", 4.6, .045, (1, 0, 0)); h.faz(3.75, .48, dict(pos=X))
for a_, b_, k_ in ((4.45, .28, .025), (5.2, .4, 0), (5.7, .35, .025)): h.faz(a_, b_, dict(pos=X + V(k_, 0, 0)))
h.rosto(4.2, "radiante", .15)
cam.plano(T3, 5.1, (.10, 1.10, 2.20), (.0, .86, .2), 48, para=((.10, 1.08, 2.02), (.0, .92, .2), 46), foco="h"); cam.plano(5.1, T4, (-.62, 1.18, 1.62), (.0, 1.08, .3), 40, para=((-.54, 1.17, 1.56), (.02, 1.08, .3), 38), foco="h")

# ---------- 4. mae e filho: bracos nas costas, bochecha amassada
AH, AM = V(.34, 0, .40), V(-.01, 0, .28)
DEPE = dict(hip=[0, 0, 0], pd=[-.12, 0, 0], pe=[.12, 0, .03], pdr=[0, -9], per=[0, 9], jd=[-.18, 0, 1], je=[.18, 0, 1], mdw=0, mew=0, pdw=0, pew=0)
h.poe(T4, **{**DEPE, "pos": AH + V(.30, 0, .10), "ang": -90, "esp": [5, 0, -12], "cab": [-8, 24, -14], "md": [-.40, .90, .22], "me": [.40, .94, .22]}); h.rosto(T4, "alegre", .02, pisca=0); h.anda(T4 + .02, T4 + .50, AH, .20); h.faz(T4 + .02, .05, dict(md=[-.46, .96, .20], me=[.46, 1.00, .20]))
m.poe(T4, pos=AM, ang=90, hip=[0, -.03, 0], pel=[4, 0, 0], esp=[8, 0, -12], cab=[-8, 14, -14], pd=[-.12, 0, -.05], pe=[.12, 0, .06], md=[-.47, 1.00, .20], me=[.47, 1.04, .20]); m.rosto(T4, "alegre", .02)
h.faz(T4 + .2, .4, dict(esp=[7, 0, -11], cab=[-6, 14, -13])); m.faz(T4 + .2, .4, dict(esp=[12, 0, -11], pel=[6, 0, 0], cab=[-10, 16, -14])); h.rosto(T4 + .5, "radiante", .15); m.rosto(T4 + .55, "radiante", .15)
def costas(at, lado, alt, fundo, dedos): return lambda t: (lambda k: (k[0] + k[1] @ V(lado * .055, 0, fundo), -k[1][:, 2], k[1] @ V(*dedos)))(at.junta(t)["esp"][alt])
gruda(m, T4 + .60, T5, "d", costas(h, 1.6, 3, -.135, (-.85, .35, 0)), .4, cot=[-1, -.3, .1]); gruda(m, T4 + .66, T5, "e", costas(h, -1.6, 2, -.125, (.85, .35, 0)), .4, cot=[1, -.3, .1])
gruda(h, T4 + .66, T5, "d", costas(m, 1.9, 4, -.115, (-.6, .75, 0)), .4, cot=[-1, -.3, .1]); gruda(h, T4 + .60, T5, "e", costas(m, -1.9, 2, -.115, (.85, .4, 0)), .4, cot=[1, -.3, .1])
for _ in range(3): AM = encosta(m, "cab", h, "cab", 7.8, .05, (0, 0, 1)); m.crua(T4 - 9e-4, dict(pos=AM))
for k in range(4): b = .010 if k % 2 == 0 else -.008; m.faz(T4 + .75 + k * .3, .3, dict(hip=[b, -.03, 0])); h.faz(T4 + .75 + k * .3, .3, dict(hip=[-b, 0, 0]))
cam.plano(T4, 7.8, (-1.42, 1.30, 1.86), (.24, 1.02, .36), 50, para=((-1.30, 1.32, 1.74), (.20, 1.08, .36), 48), foco="h"); cam.plano(7.8, 8.5, (1.62, 1.62, -.40), (.05, 1.42, .30), 38, para=((1.52, 1.60, -.34), (.05, 1.42, .30), 37), foco="m"); cam.plano(8.5, T5, (-1.36, 1.38, 1.24), (.16, 1.30, .40), 38, para=((-1.26, 1.38, 1.18), (.16, 1.30, .40), 37), foco="h")

# ---------- 5. o cachorro grande chega trotando e vira abraco dos tres
c.poe(T5, pos=[-1.75, 0, .35], ang=90, senta=0, esc=1.0, cab=[-6, 0, 0], esp=[0, 0, 0], cauda=[60, 30, 4.0]); c.rosto(T5, "alegre", .02); c.vai(T5, T6, [1.35, 0, .35], "galope"); c.faz(T5 + .35, .7, dict(esc=1.4))
cam.plano(T5, T6, (-1.00, .42, 1.88), (-1.05, .42, .35), 58, para=((.55, .46, 1.88), (.75, .56, .35), 64), curva="macio", foco="")
c.poe(T6, pos=[.40, 0, -1.55], ang=0, cab=[-6, 0, 0]); c.vai(T6, 11.15, [.40, 0, .20], "trote"); c.livre.append((11.1, 11.6)); c.faz(11.2, .3, dict(senta=1)); c.rosto(11.9, "carinho", .15)
h.rosto(T5, "alegre", .02, pisca=1); h.poe(T6, **{**DEPE, **JOELHO, "pos": [-.42, 0, .30], "ang": 40, "esp": [2, 0, 0], "cab": [0, 10, 0], "md": [-.22, .45, .24], "me": [.30, .60, .26], "fd": MAO["aberta"], "fe": MAO["aberta"]}); h.rosto(T6, "alegre", .02, olhar=[.6, 0])
JM = dict(hip=[0, -.40, 0], pel=[0, 0, 0], pd=[-.13, 0, .24], pdr=[0, -12], pe=[.13, .05, -.36], per=[58, 6], jd=[-.35, .4, 1], je=[.25, -.6, 1])
m.poe(T6, **{**DEPE, **JM, "pos": [1.20, 0, .30], "ang": -40, "esp": [2, 0, 0], "cab": [0, -10, 0], "md": [-.30, .72, .28], "me": [.24, .55, .26], "fd": MAO["aberta"], "fe": MAO["aberta"]}); m.rosto(T6, "alegre", .02, olhar=[.4, 0])
h.livre.append((T6, 14)); m.livre.append((T6, 14)); h.faz(11.2, .5, dict(esp=[4, 0, -12], cab=[0, -34, -12])); m.faz(11.25, .5, dict(esp=[4, 0, 13], cab=[0, 44, 11]))
h.faz(11.2, .55, dict(pos=[-.12, 0, .28])); m.faz(11.25, .55, dict(pos=[.92, 0, .30])); h.rosto(11.7, "radiante", .15); m.rosto(11.75, "radiante", .15)
gruda(h, 11.80, DUR, "d", pele(sup(c, "peito", (-.7, .15, 1)), (1, .3, 0)), .45, cot=[-.8, -1, .3]); gruda(h, 11.82, DUR, "e", pele(sup(c, "pesc", (-.2, .3, -1)), (1, -.2, 0)), .45, cot=[1, -.4, -.8])
gruda(m, 11.86, DUR, "e", pele(sup(c, "peito", (.7, -.35, 1)), (-1, .2, 0)), .45, cot=[.8, -1, .3]); gruda(m, 11.88, DUR, "d", pele(sup(c, "cor3", (.5, .5, -1)), (-1, -.2, 0)), .45, cot=[-1, -.4, -.8])
for _ in range(3): h.faz(11.2, .55, dict(pos=encosta(h, "cab", c, "cab", 12.4, .045, (1, 0, 0)))); m.faz(11.25, .55, dict(pos=encosta(m, "cab", c, "cab", 12.4, .045, (-1, 0, 0))))
cam.plano(T6, DUR, (.42, 1.02, 2.25), (.44, .80, .1), 60, para=((.40, 1.05, 2.05), (.40, .90, .1), 52), foco="")

CENARIO = [("planta da comoda", (-2.0, .82, 1.92), (-1.24, 1.42, 2.5)), ("guarda-roupa", (1.12, 0, 1.88), (2.68, 2.02, 2.5)), ("comoda", (-1.87, 0, 1.97), (-.53, .84, 2.5)), ("cama", (1.07, 0, -1.85), (3.1, .56, -.47)), ("escrivaninha", (-2.13, .70, -2.15), (-.57, .77, -1.49)), ("abajur", (-2.06, .77, -2.1), (-1.78, 1.18, -1.83)), ("parede do fundo", (-3.3, 0, -2.4), (3.3, 2.75, -2.2)), ("parede da camera", (-3.3, 0, 2.5), (3.3, 2.75, 2.7)), ("parede direita", (3.1, 0, -2.4), (3.3, 2.75, 2.7)), ("parede da porta", (-3.22, 0, .60), (-3.1, 2.75, 2.7)), ("parede da porta", (-3.22, 0, -2.4), (-3.1, 2.75, -.35)), ("lustre", (-.24, 2.32, -.04), (.24, 2.52, .44))]
def M4(o, R=Id, k=1.0): return [round(float(x), 4) for x in (*o, *(R[:, 0] * k), *(R[:, 1] * k), *(R[:, 2] * k))]
def objetos(t):
    o = []
    if 2.2 <= t < 3.02:
        j = c.junta(t); p = (j["esp"][2][0] + j["cab"][0]) / 2; k = V(*cam.em(t)[:3]); z = un(k - p); x = un(np.cross([0, 1, 0], z)); y = np.cross(z, x); u = min(1, max(0, (t - 2.25) / .65)); fo = min(1, (t - 2.15) / .12) * min(1, (3.02 - t) / .12)
        o.append(["poder", M4(p + z * .9 * float(c.val("esc", t)) * .4, np.stack([x, y, z], 1)), {"r": .36 * float(c.val("esc", t)), "a": fo}])
    return o
# som: efeitos no quadro exato e uma musica baixinha (sem narracao neste teste)
SONS = [(2.27, "ar_rapido", .5, .8), (2.90, "plop_grave", .8, .9), (3.0, "sininho", .3, 1.1), (4.28, "papel", .3, .7), (4.6, "plop", .25, .7), (7.45, "papel", .3, .7), (9.3, "passo_madeira", .5, 1.2), (9.5, "passo_madeira", .55, 1.1), (9.75, "passo_madeira", .6, .95), (10.0, "passo_madeira", .65, .85), (10.2, "passo_madeira", .7, .75), (10.6, "passo_madeira", .6, .8), (10.85, "passo_madeira", .6, .8), (11.1, "passo_madeira", .6, .8), (11.82, "plop", .3, .7)]
MUSICA = [(0, DUR, "fofo", 1.6)]; VOZ = 0

if __name__ == "__main__":
    N = round(DUR * FPS); vis = {"h": lambda t: not T5 <= t < T6, "m": lambda t: T4 <= t < T5 or t >= T6, "c": lambda t: not T4 <= t < T5}; at = {"h": h, "m": m, "c": c}; tudo = {k: quadros(at[k], 0, N, FPS) for k in "hm"}; tudo["c"] = quadros_cao(c, 0, N, FPS); C0 = [p[0] for p in cam.p]; ruim = []
    for k in "hm": ruim += [(k, *e) for e in conferir(at[k], tudo[k], C0, vis[k])]
    for e in ruim: print(f"  {e[0]} {e[1]:6.2f}-{e[2]:5.2f}  {e[4]}")
    print("defeitos de atuacao:", len(ruim)); [print("  contato", x) for x in marca({k: (at[k], tudo[k]) for k in at}, vistos=vis)]; cam.conferir(DUR); [x.update(_vis=vis[k](x["_t"])) for k in tudo for x in tudo[k]]; cam.conferir_foco({k: tudo[k] for k in "hm"}, CENARIO); q = []
    for i in range(N): t = i / FPS; q.append(dict(cam=cam.em(t), hora="dia", gente={k: {a: b for a, b in tudo[k][i].items() if a[0] != "_"} for k in tudo if vis[k](t)}, obj=objetos(t), porta=0.0, claro=0.0))
    json.dump(dict(ambiente="quarto", elenco={"h": "heroi", "m": "mae", "c": {"bicho": 1}}, quadros=q), open(sys.argv[1], "w"), separators=(",", ":"), default=float)
