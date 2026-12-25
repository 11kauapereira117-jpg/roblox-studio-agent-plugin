"""Teste integrado de 32 s: o trecho 1:37.6 a 2:09.5 do EP01 refeito no motor longo V2, com a mesma narracao aprovada. python3 teste30.py saida.json"""
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from atuacao import *
from camera import Camera
FPS, DUR = 24, 32.6; Id = np.eye(3)
h = Ator("heroi", "heroi"); m = Ator("mae", "mae"); cam = Camera(); Trilha.corte = [1.25, 2.15, 3.35, 4.94, 6.65, 9.15, 10.75, 11.65, 12.55, 15.10, 17.10, 18.60, 19.42, 22.95, 25.35, 28.55, 29.95, 31.55]
def raiz(at, t, d): return (rot(yaw=float(at.val("ang", t))) if at.grupo is None else rot(yaw=float(at.val("ang", t)))).T @ un(V(*d))   # direcao do mundo -> direcao do personagem
def toca(at, t, l, alvo, normal, dedos, dur=.3, forma="aberta", est="macio", cot=None):                # palma encostada numa superficie
    t, dur = at.no_corte(t, dur); n, d = un(V(*normal)), un(V(*dedos)); at.mao(t, l, V(*alvo) + n * .034 - d * .05, dur, forma, raiz(at, t + dur, d), raiz(at, t + dur, n), True, cot, est)
def cabeca(at, t, p): j = at.junta(t); return j["cab"][0] + j["cab"][1] @ (V(*p) * at.c["cab"])
LIVRO = (V(-1.28, .777, -1.74), rot(yaw=6)); RISCOS = [[.32, .84, .32, .44], [.32, .84, .60, .88], [.60, .88, .60, .50], [.32, .68, .60, .72], [.32, .44, .60, .50], [.60, .50, .78, .40], [.78, .40, .49, .33], [.49, .33, .32, .44], [.32, .44, .32, .14], [.49, .33, .49, .06], [.78, .40, .78, .12]]
def ponta(f):                                                 # onde o lapis encosta na pagina para cada fracao do desenho
    k = min(len(RISCOS) - 1e-6, max(0, f) * len(RISCOS)); a = RISCOS[int(k)]; u = k % 1; x, y = a[0] + (a[2] - a[0]) * u, a[1] + (a[3] - a[1]) * u; return LIVRO[0] + LIVRO[1] @ V((x - .5) * .24 + .004, .011, (.5 - y) * .32)
EIXO = un(V(.30, .80, .42)); DEDO = un(V(-.42, -.62, -.66)); feito = lambda t: min(1, max(0, .28 + .72 * (t - 0) / 1.9)) if t < 5 else 1.0
pulso = lambda f: ponta(f) + EIXO * .062 - DEDO * .125 + V(.012, .0, .01)

# ---------- 1. desenha a cadeira na escrivaninha (fim de tarde)
MESA = dict(pos=[-1.35, 0, -1.20], ang=180, hip=[0, -.03, -.10], pel=[14, 0, 0], esp=[22, 0, 0], pd=[-.13, 0, -.04], pe=[.13, 0, .06], cab=[6, 0, 0])
h.poe(-1, **MESA); h.rosto(-.5, "concentrado", olhar=[-.1, -.55]); toca(h, -1, "e", (-1.60, .762, -1.70), (0, 1, 0), (.35, 0, -1), .01)
for i in range(0, 52): h.mao(-.04 + i / 24, "d", pulso(feito(i / 24)), 1 / 24, "pinca", raiz(h, 0, DEDO), raiz(h, 0, (.55, .55, .3)), True, est="reto")
h.faz(1.25, .25, dict(cab=[2, 0, -7])); h.rosto(1.7, "confiante", .2, olhar=[-.1, -.4])
cam.plano(0, 1.25, (-1.84, 1.10, -1.60), (-1.24, .80, -1.74), 40, para=((-1.78, 1.07, -1.62), (-1.25, .80, -1.74), 37), foco=""); cam.plano(1.25, 2.15, (-1.60, 1.02, -2.13), (-1.33, 1.27, -1.2), 72, para=((-1.58, 1.04, -2.12), (-1.33, 1.29, -1.2), 68), foco="h")

# ---------- 2. a cadeira nasce no tapete
C = V(.10, 0, .15); GC = -18; HC = math.radians(GC)
h.poe(2.15, pos=[-.72, 0, -.42], ang=38, hip=[.02, 0, 0], pel=[0, 0, -3], esp=[-5, 0, 3], cab=[8, 14, 4], pd=[-.13, 0, .02], pe=[.12, 0, -.03], pdr=[0, -14], per=[0, 14])
h.mao(2.10, "e", [.165, .655, .03], .04, "punho", raiz(h, 2.2, (0, 0, 0.0001)), None, cot=[1, -.1, -.55]); h.mao(2.10, "d", [-.20, .95, .30], .04, "aberta", [.2, .75, .6], [-.4, .3, -.8]); h.rosto(2.15, "surpresa", .05, olhar=[.2, -.3])
h.faz(2.28, .16, dict(esp=[-12, 0, 2], esq=1.05)); h.faz(2.44, .3, dict(esp=[-6, 0, 4], esq=1.0), "mola"); h.rosto(2.62, "confiante", .2, olhar=[.3, -.2]); h.mao(2.62, "d", [-.165, .655, .03], .34, "punho", None, None, cot=[-1, -.1, -.55]); h.faz(2.8, .3, dict(cab=[4, 8, -8], hip=[-.025, -.01, 0], pel=[0, 0, 4]))
cam.plano(2.15, 3.35, (-.80, .32, 1.86), (-.20, .88, .0), 56, para=((-.42, .36, 1.88), (-.20, .90, .0), 52), foco="h")

# ---------- 3 e 4. senta, a cadeira cede para o lado sem perna e ele cai
S0 = dict(pos=C, ang=GC, tomba=[0, 0], hip=[0, .0, .26], pel=[18, 0, 0], esp=[20, 0, 0], esq=1, cab=[-14, 0, 0], pd=[-.12, 0, .30], pe=[.12, 0, .30], pdr=[0, -10], per=[0, 10])
h.poe(3.35, **S0); h.mao(3.31, "d", [-.24, .60, .42], .03, "aberta"); h.mao(3.31, "e", [.24, .60, .42], .03, "aberta"); h.rosto(3.30, "deboche", .05, olhar=[.2, 0])
h.faz(3.35, .30, dict(hip=[0, -.105, .0], pel=[6, 0, 0], esp=[10, 0, 0], esq=.93), "queda"); h.faz(3.65, .28, dict(pel=[-4, 0, 0], esp=[-4, 0, 0], esq=1, cab=[2, -10, 4]), "mola"); h.mao(3.55, "d", [-.13, .60, .20], .25, "aberta", [0, -.1, 1], [0, 1, 0]); h.mao(3.55, "e", [.13, .60, .20], .25, "aberta", [0, -.1, 1], [0, 1, 0]); h.rosto(3.62, "confiante", .15, olhar=[.3, .1])
def tomba(t):                                                 # grupo cadeira + heroi roda sobre a linha das duas pernas que sobraram na diagonal
    if t < 4.12 or t >= 4.94: return 0.0
    u = (t - 4.12) / .80; return 5 * math.sin(min(1, u / .25) * math.pi) * (u < .25) + 56 * max(0, u - .18) ** 1.9 / .82 ** 1.9
def giro(p0, eixo, graus):
    k = un(eixo); a = math.radians(graus); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); M = np.eye(4); M[:3, :3] = Id + math.sin(a) * K + (1 - math.cos(a)) * K @ K; M[:3, 3] = p0 - M[:3, :3] @ p0; return M
RC = rot(yaw=GC); PA, PB = C + RC @ V(.19, 0, -.18), C + RC @ V(-.19, 0, .18)
GRUPO = lambda t: giro(PA, PB - PA, -tomba(t)) if tomba(t) else None
h.grupo = GRUPO; h.livre.append((4.1, 4.95))
h.rosto(4.18, "susto", .08, olhar=[-.5, -.3]); h.faz(4.20, .22, dict(cab=[-10, 38, -4])); h.mao(4.26, "d", [-.52, 1.02, .22], .24, "aberta", [-.6, .8, .2], [0, -.2, -1], cot=[-.4, -1, -.2]); h.mao(4.26, "e", [.46, 1.20, .30], .24, "aberta", [.3, .9, .2], [0, -.2, -1], cot=[.5, -1, -.2]); h.faz(4.36, .45, dict(pd=[-.16, .42, .46], pe=[.18, .64, .42], pdr=[-35, -14], per=[-30, 14], esp=[14, 0, 0]), "chega"); h.rosto(4.5, "susto", .1, boca=[.36, -.4, .9, 0], olhar=[0, .3])
cam.plano(3.35, 4.94, (1.05, 1.02, 2.25), (.04, .93, .18), 50, para=((1.0, .92, 2.10), (.0, .80, .15), 50), foco="h")

# ---------- 5. de costas no tapete, visto de cima
h.poe(4.94, pos=[.12, .150, .72], ang=6, tomba=[-90, 0], hip=[0, 0, 0], pel=[0, 0, 0], esp=[4, 0, 3], cab=[-3, 0, 0], esq=.95, pd=[-.21, .03, -.05], pe=[.19, .06, -.05], pdr=[-8, -30], per=[-12, 34], jd=[-.6, 0, 1], je=[.6, 0, 1])
h.mao(4.90, "d", [-.50, .98, -.095], .03, "aberta", [-.6, .8, 0], [0, 0, -1], cot=[-1, -.8, -.1]); h.mao(4.90, "e", [.52, 1.22, -.095], .03, "aberta", [.45, .9, 0], [0, 0, -1], cot=[1, -.6, -.1]); h.rosto(4.92, "dor", .02)
h.faz(4.96, .09, dict(pos=[.12, .195, .72], esq=1.0), "chega"); h.faz(5.05, .10, dict(pos=[.12, .150, .72]), "queda"); h.faz(5.15, .25, dict(cab=[-2, 9, 5])); h.rosto(5.50, "tedio", .22, olhar=[0, .10]); h.faz(5.62, .35, dict(cab=[2, -3, -2])); h.rosto(6.15, "tedio", .2, olhar=[-.75, .15], boca=[.36, -.35, 0, .12])
cam.plano(4.94, 6.65, (.30, 2.20, .10), (.26, .1, -.17), 58, giro=-9, para=((.28, 2.02, .04), (.24, .1, -.22), 55, 1), treme=(4.94, .3, .05), foco="h")

# ---------- 6. dia seguinte: a ideia
h.grupo = lambda t: GRUPO(t) if t < 5 else None
h.poe(6.65, **{**MESA, "tomba": [0, 0], "esq": 1, "esp": [16, 0, 4], "cab": [8, 8, 8], "pdr": [0, -9], "per": [0, 9], "jd": [-.18, 0, 1], "je": [.18, 0, 1]}); toca(h, 6.60, "e", (-1.58, .762, -1.60), (0, 1, 0), (.45, 0, -1), .02); q = cabeca(h, 6.8, (-.36, -.93, .52)); h.mao(6.6, "d", q + V(.03, -.095, .02), .03, "pega", raiz(h, 7, (-.1, 1, -.1)), raiz(h, 7, (.3, .1, -1)), True, cot=[-.6, -1, .3]); h.rosto(6.6, "tedio", .02, olhar=[.6, .5], sd=[.04, .02], se=[.09, -.05])
h.rosto(7.55, "surpresa", .10, olhar=[.1, .2]); h.faz(7.52, .14, dict(esp=[12, 0, 0], cab=[-6, 0, 0], esq=1.04), "chega"); h.faz(7.68, .35, dict(esq=1.0)); h.rosto(8.10, "deboche", .30, olhar=[.25, -.05]); h.faz(8.10, .5, dict(cab=[-12, -10, -8], esp=[8, 0, -3]))
h.mao(7.50, "d", [-.20, .98, .36], .2, "aponta", [.1, 1, .1], [-.3, .2, -.9]); h.mao(8.35, "d", pulso(.0), .45, "pinca", raiz(h, 0, DEDO), raiz(h, 0, (.55, .55, .3)), True)
cam.plano(6.65, 9.15, (-1.62, 1.10, -2.13), (-1.36, 1.22, -1.2), 72, para=((-1.56, 1.14, -2.12), (-1.34, 1.26, -1.2), 64), foco="h")

# ---------- 7. a primeira pilha aparece na mesa
h.poe(9.15, **{**MESA, "esp": [14, 0, 0], "cab": [-6, 0, 0]}); h.rosto(9.12, "concentrado", .02, olhar=[-.1, -.5])
for i in range(0, 17): h.mao(9.13 + i / 24, "d", pulso((i / 16) * .96), 1 / 24, "pinca", raiz(h, 0, DEDO), raiz(h, 0, (.55, .55, .3)), True, est="reto")
h.rosto(9.98, "surpresa", .08, olhar=[-.75, -.35]); h.faz(9.96, .16, dict(esp=[2, -14, 0], cab=[0, -34, 0], pel=[2, 0, 0], esq=1.04), "chega"); h.mao(9.96, "d", [-.40, 1.10, .20], .2, "aberta", [-.3, .9, .2], [0, 0, -1], est="chega"); h.mao(9.96, "e", [.36, 1.08, .24], .28, "aberta", [.3, .9, .2], [0, 0, -1], est="chega"); h.rosto(10.26, "radiante", .14); h.faz(10.24, .3, dict(esq=1.0, esp=[6, -10, -4]), "mola")
P1 = V(-.86, .762, -1.72); cam.plano(9.15, 10.75, (-.70, 1.30, -2.12), (-1.24, 1.06, -1.40), 70, para=((-.74, 1.30, -2.11), (-1.20, 1.15, -1.40), 69), foco="h")

# ---------- 8. depois outra (cama) e outra (chao)
h.poe(10.75, pos=[.62, 0, -.98], ang=84, hip=[0, 0, 0], pel=[0, 0, 0], esp=[4, 0, 0], cab=[8, 0, 0], esq=1, pd=[-.13, 0, .02], pe=[.13, 0, -.02]); h.mao(10.70, "d", [-.24, .78, .34], .04, "aberta", [0, .2, 1], [0, 1, .1]); h.mao(10.70, "e", [.24, .78, .34], .04, "aberta", [0, .2, 1], [0, 1, .1]); h.rosto(10.72, "alegre", .02, olhar=[.2, -.3])
h.faz(10.92, .12, dict(esp=[14, 0, 0], esq=.94, hip=[0, -.05, 0])); h.faz(11.04, .20, dict(esp=[-10, 0, 0], esq=1.06, hip=[0, .01, 0], cab=[-6, 0, 0]), "chega"); h.mao(11.02, "d", [-.34, 1.42, .16], .22, "aberta", [-.2, 1, 0], [0, .1, -1], est="chega"); h.mao(11.02, "e", [.34, 1.42, .16], .22, "aberta", [.2, 1, 0], [0, .1, -1], est="chega"); h.rosto(11.05, "radiante", .1)
P2 = V(1.72, .565, -1.12); cam.plano(10.75, 11.65, (2.10, 1.28, .70), (1.12, .92, -1.08), 51, para=((2.02, 1.24, .60), (1.14, .96, -1.08), 50), foco="h")
h.poe(11.65, pos=[-.25, 0, -.55], ang=8, esp=[6, 0, 0], esq=1, hip=[0, 0, 0], cab=[14, 0, 0]); h.mao(11.6, "d", [-.22, .84, .36], .04, "aberta", [0, .2, 1], [0, 1, .1]); h.mao(11.6, "e", [.22, .84, .36], .04, "aberta", [0, .2, 1], [0, 1, .1])
for k, x in ((11.84, 1), (12.08, -1), (12.30, 1)): h.faz(k - .05, .08, dict(esq=.94, hip=[0, -.03, 0])); h.faz(k + .03, .16, dict(esq=1.04, hip=[0, .01, 0], cab=[4, -14 * x, 5 * x], esp=[-4, -10 * x, 3 * x]), "chega")
h.mao(11.84, "d", [-.42, 1.22, .26], .2, "aberta", [-.5, .8, .2], [0, .1, -1], est="chega"); h.mao(12.08, "e", [.42, 1.22, .26], .2, "aberta", [.5, .8, .2], [0, .1, -1], est="chega")
P3 = [(V(.52, 0, .62), 11.84), (V(-.62, 0, .72), 12.08), (V(.02, 0, 1.12), 12.30)]; cam.plano(11.65, 12.55, (-.02, .46, 2.32), (-.04, .72, .0), 52, para=((-.02, .50, 2.36), (-.04, .74, .0), 52), treme=(11.86, .6, .03), foco="h")

# ---------- 9. o esconderijo: trono de dinheiro
T = V(-.05, 0, -.42); TR = dict(pos=T, ang=0, tomba=[0, 0], hip=[0, -.13, -.02], pel=[-12, 0, 0], esp=[-4, 0, 0], esq=1, cab=[4, 0, 0], pd=[-.13, 0, .36], pe=[.02, .40, .46], pdr=[0, -12], per=[-30, 30], je=[.75, .5, .5], omb=0)
h.poe(12.55, **TR); toca(h, 12.5, "e", T + V(.35, .56, .08), (0, 1, 0), (.35, 0, 1), .03, cot=[1, -.2, -.5]); h.mao(12.5, "d", [-.40, 1.02, .24], .03, "segura", [-.2, 1, .2], [-.7, .1, .6]); h.rosto(12.5, "deboche", .02)
for k in range(5): a = 12.75 + k * .47; h.faz(a, .22, dict(md=[-.34, 1.16, .30], cab=[0, 6, -4]), "chega"); h.faz(a + .22, .25, dict(md=[-.42, 1.00, .22], cab=[4, 2, -2]))
h.faz(13.0, 1.0, dict(per=[-14, 30])); h.faz(14.0, .8, dict(per=[-32, 30])); h.faz(15.0, .7, dict(per=[-16, 30])); h.faz(15.7, .7, dict(per=[-30, 30]))
h.faz(15.36, .16, dict(oculos=1), "queda"); h.faz(15.50, .12, dict(cab=[8, 0, 0])); h.faz(15.62, .35, dict(cab=[-6, 12, -9])); h.rosto(15.5, "deboche", .12, boca=[.55, .9, 0, .3], sd=[.0, .05], se=[.12, -.05]); h.faz(16.3, .4, dict(cab=[-2, -6, 4]))
MONTES = [((-1.55, 0, .45), 60, 4, 3, 5), ((.95, 0, -.35), 84, 4, 3, 7), ((1.35, 0, 1.05), 45, 3, 3, 9), ((-1.95, 0, 1.45), 36, 3, 2, 11), ((-1.9, 0, -.75), 30, 3, 2, 13), ((2.15, .565, -.95), 40, 3, 2, 15), ((1.55, .565, -1.25), 24, 2, 2, 16), ((-.86, .762, -1.76), 20, 2, 2, 17), ((.35, 0, 1.75), 12, 2, 2, 19), ((-.75, 0, -1.05), 40, 3, 3, 21), ((.62, 0, -1.45), 50, 3, 3, 23)]
cam.plano(12.55, 15.10, (-2.45, .50, 1.55), (-.2, .74, -.35), 52, para=((-.70, 1.10, 1.86), (.02, .84, -.35), 50), curva="macio", foco="h"); cam.plano(15.10, 17.10, (-.78, .50, 1.05), (-.03, .88, -.38), 46, para=((-.62, .56, .92), (-.03, .96, -.38), 40), giro=-3, foco="h")

# ---------- 10. a mae abre a porta (visto do corredor)
def porta(t): return 0.0 if t < 17.62 else 1.62 * ESTILO["macio"](min(1, (t - 17.62) / .80))
def macaneta(t): a = porta(t); return V(-3.10, 0, -.34) + V(math.cos(a) * -.065 + math.sin(a) * .85, 1.0, math.sin(a) * .065 + math.cos(a) * .85)
m.poe(10, pos=[-3.56, 0, .02], ang=90, pd=[-.10, 0, -.06], pe=[.10, 0, .10]); m.rosto(16, "neutro", olhar=[0, 0]); toca(m, 17.0, "d", macaneta(17), (-1, .25, 0), (.25, .45, .3), .05, "pega")
for i in range(0, 8): k = 17.60 + i / 24; toca(m, k, "d", macaneta(k + 1 / 24), (-1, .25, 0), (.25, .45, .3), 1 / 24, "pega", "reto")
m.livre.append((17.5, 18.6)); m.faz(17.56, .55, dict(esp=[10, 10, 0], pos=[-3.34, 0, -.02])); m.mao(17.95, "d", [-.24, .78, .10], .3, "aberta"); m.faz(18.12, .25, dict(esp=[-6, 0, 0], hip=[0, 0, 0], esq=1.03), "chega"); m.mao(18.10, "e", [.22, 1.18, .24], .3, "aberta", [-.2, 1, .1], [.3, 0, .9])
cam.plano(17.10, 18.60, (-4.62, 1.70, .80), (-2.9, 1.20, .10), 62, para=((-4.50, 1.62, .78), (-2.6, 1.16, .06), 52), foco="h")
h.faz(17.95, .2, dict(cab=[2, -52, 0])); h.mao(18.0, "d", [-.46, .74, .20], .3, "segura", [-.2, .2, 1], [-.7, .5, .2]); h.faz(17.98, .05, dict(vida=0)); h.rosto(18.0, "susto", .1, olhar=[-.3, 0])
# 11. ele congela; os oculos escorregam
h.faz(18.70, .14, dict(oculos=.22), "chega"); h.rosto(18.62, "susto", .02, olhar=[-.2, .0], boca=[.30, -.9, 0, 0]); h.faz(18.8, .3, dict(omb=.035)); cam.plano(18.60, 19.42, (-1.32, 1.06, .42), (-.05, 1.10, -.40), 46, para=((-1.18, 1.06, .34), (-.05, 1.12, -.40), 45), foco="h")
# 12. tao feliz e tao preocupada
m.poe(19.42, pos=[-2.62, 0, .13], ang=90, esp=[2, 0, 0], esq=1, hip=[0, 0, 0], cab=[4, 0, 0], pd=[-.10, 0, 0], pe=[.10, 0, .04]); m.mao(19.38, "d", [-.24, .80, .06], .03, "solta"); m.mao(19.38, "e", [.24, .80, .06], .03, "solta"); m.rosto(19.36, "surpresa", .03, olhar=[-.2, -.1]); m.faz(19.5, .6, dict(cab=[2, 14, 0])); m.faz(19.5, .3, dict(olhar=[-.4, -.15])); m.faz(19.95, .25, dict(olhar=[.4, -.15]))
m.faz(20.22, .10, dict(esq=.96, esp=[8, 0, 0])); m.rosto(20.30, "radiante", .10); m.faz(20.32, .2, dict(esq=1.04, esp=[-5, 0, 0], cab=[-4, 0, 9]), "mola"); m.mao(20.26, "d", [-.050, 1.17, .20], .24, "reta", [.42, .9, .1], [-.75, .2, .3], cot=[-1, -.6, -.1]); m.mao(20.26, "e", [.050, 1.17, .20], .24, "reta", [-.42, .9, .1], [.75, .2, .3], cot=[1, -.6, -.1])
for k in range(3): m.faz(20.55 + k * .20, .10, dict(esq=1.0)); m.faz(20.65 + k * .20, .10, dict(esq=1.03))
m.rosto(21.22, "preocupada", .14, olhar=[-.3, -.2], corado=.2); m.faz(21.20, .3, dict(esq=.97, esp=[7, 0, 3], cab=[8, 0, -7]))
def face(t, l): j = m.junta(t); s = -1 if l == "d" else 1; return j["cab"][0] + j["cab"][1] @ (un(V(s * .80, -.42, .60)) * (m.c["cab"] + .034)), j["cab"][1]
for l, s in (("d", -1), ("e", 1)): p, HM = face(21.6, l); dd = HM @ un(V(-s * .05, .98, .1)); m.mao(21.24, l, p - dd * .055, .28, "aberta", raiz(m, 21.6, dd), raiz(m, 21.6, HM @ V(s * .8, -.2, .6)), True, cot=[s * .9, -1, .2])
m.rosto(22.05, "dividida", .16, olhar=[0, 0]); m.faz(22.05, .3, dict(cab=[2, 0, 6])); m.rosto(22.45, "preocupada", .12, olhar=[.4, -.1]); m.rosto(22.72, "radiante", .10)
cam.plano(19.42, 22.95, (-1.42, 1.44, .34), (-2.62, 1.50, .13), 47, para=((-1.56, 1.48, .30), (-2.62, 1.55, .13), 43), foco="m")
# ---------- 13. de onde veio isso?
h.poe(22.95, cab=[4, -62, 0], oculos=.22, vida=1); h.rosto(22.9, "culpa", .02, olhar=[-.2, 0]); h.faz(22.95, .1, dict(omb=.03))
m.poe(22.95, pos=[-2.45, 0, .10], ang=96, esp=[4, 0, 0], esq=1, cab=[6, 0, 0], hip=[0, 0, 0]); m.mao(22.90, "d", [-.24, .80, .06], .03, "solta"); m.mao(22.90, "e", [.24, .80, .06], .03, "solta"); m.rosto(22.9, "desconfiada", .02, olhar=[0, -.05]); m.anda(22.96, 23.92, [-1.36, 0, .02]); m.mao(23.80, "e", [.150, .80, .04], .3, "punho", cot=[1, -.1, -.5]); m.faz(23.92, .3, dict(hip=[.03, -.01, 0], pel=[0, 0, -4], esp=[8, 0, 5]))
m.mao(24.25, "d", [-.30, 1.10, .30], .22, "aponta", [-.2, .8, .3]); m.mao(24.62, "d", [-.40, .98, .42], .16, "aponta", [-.45, -.45, .8], [-.3, .9, .3], est="chega"); m.faz(24.60, .16, dict(esp=[14, -8, 3], cab=[8, 6, -4]), "chega"); m.faz(24.80, .14, dict(md=[-.38, 1.04, .38])); m.faz(24.94, .14, dict(md=[-.40, .96, .43]))
cam.plano(22.95, 25.35, (1.05, 1.52, .30), (-1.10, 1.22, -.05), 46, para=((.98, 1.50, .28), (-1.10, 1.26, -.05), 43), foco="m")
# ---------- 14. a resposta
h.poe(25.35, cab=[2, -46, 0], pd=[-.13, 0, .36], pe=[.13, 0, .34], per=[0, 12], je=[.18, 0, 1], pel=[-4, 0, 0], esp=[4, -16, 0], oculos=.22, omb=.0); h.rosto(25.3, "fala", .03, olhar=[-.1, .15]); h.mao(25.3, "d", [-.20, .74, .24], .03, "solta"); h.mao(25.3, "e", [.20, .74, .24], .03, "solta")
h.faz(25.55, .2, dict(omb=.055, cab=[0, -44, 12]), "chega"); h.mao(25.52, "d", [-.40, .90, .26], .24, "aberta", [-.6, .1, .7], [0, -1, 0], est="chega"); h.mao(25.52, "e", [.40, .90, .26], .24, "aberta", [.6, .1, .7], [0, -1, 0], est="chega"); h.faz(26.15, .3, dict(omb=0, cab=[3, -44, 0]))
m.mao(25.3, "d", [-.150, .80, .04], .03, "punho", cot=[-1, -.1, -.5]); m.faz(25.32, .03, dict(cab=[8, 0, 6], esp=[6, 0, 0]))
LV = lambda t: (h.junta(t)["pul"][0] + h.junta(t)["pul"][1]) / 2
for l, s in (("d", -1), ("e", 1)): h.mao(26.40, l, [s * .135, .86, .22], .16, "pega", [0, .5, .8], [s, -.2, .1]); h.mao(26.60, l, [s * .135 - .07, 1.00, .40], .24, "pega", [-s * .1, .75, .6], [s * .95, 0, -.2], est="chega")
h.faz(26.62, .2, dict(cab=[-4, -42, -8], esp=[-2, -18, 0]), "chega"); h.rosto(27.0, "culpa", .2, boca=[.70, .8, .22, 0], olhar=[-.1, .2], sd=[.10, -.12], se=[.10, -.12]); h.rosto(27.9, "culpa", .15, olhar=[.8, .1], boca=[.62, .45, 0, 0])
cam.plano(25.35, 28.55, (-2.02, 1.52, 1.10), (-.52, 1.16, -.20), 44, para=((-1.92, 1.50, 1.10), (-.45, 1.14, -.24), 40), foco="h")
# ---------- 15. o abraco
AH, AM = V(-.10, 0, .66), V(-.50, 0, .50)
h.poe(28.55, pos=AH, ang=-90, hip=[0, 0, 0], pel=[2, 0, 0], esp=[7, 0, -5], cab=[-4, 0, -7], omb=.03, pd=[-.12, 0, 0], pe=[.12, 0, .03], oculos=0, esq=1); m.poe(28.55, pos=AM, ang=90, hip=[0, -.05, 0], pel=[6, 0, 0], esp=[12, 0, -6], cab=[2, 0, -10], esq=1, pdw=0, pew=0, pd=[-.12, 0, -.05], pe=[.12, 0, .06], pdr=[0, -9], per=[0, 9])
m.rosto(28.5, "radiante", .02); h.rosto(28.5, "susto", .02, olhar=[0, .1]); h.mao(28.5, "d", [-.30, .66, .06], .03, "aberta"); h.mao(28.5, "e", [.30, .66, .06], .03, "aberta")
def costas(at, t, lado, alt, fundo=-.140): j = at.junta(t); k = j["esp"][alt]; return k[0] + k[1] @ V(lado * .055, 0, fundo), k[1]
for l, s, a in (("d", -1, 5), ("e", 1, 3)): p, Q = costas(h, 28.9, -s, a); toca(m, 28.53, l, p, -Q[:, 2], Q @ V(s * .85, .35, 0), .02, "aberta", cot=[s, -.3, .1])
for k in range(4): b = .010 if k % 2 == 0 else -.008; m.faz(28.62 + k * .28, .28, dict(hip=[b, -.05, 0])); h.faz(28.62 + k * .28, .28, dict(hip=[-b, 0, 0]))
h.rosto(29.35, "culpa", .2, olhar=[.3, .1]); h.faz(29.4, .4, dict(omb=.0, cab=[-20, 8, -8], esp=[4, 0, -5], olhar=[0, 0])); p, Q = costas(m, 30.4, 1.9, 4, -.115); toca(h, 29.55, "d", p, -Q[:, 2], Q @ V(.6, .75, 0), .5, "aberta", cot=[-1, -.3, .1]); p2, Q = costas(m, 30.4, -1.9, 2, -.115); toca(h, 29.75, "e", p2, -Q[:, 2], Q @ V(-.85, .4, 0), .5, "aberta", cot=[1, -.3, .1])
for k in range(3): n = V(-1, 0, 0) * .05; a = 30.3 + k * .30; w = h.val("mdW", 30.2); h.faz(a, .13, dict(mdW=w + n)); h.faz(a + .13, .12, dict(mdW=w), "queda")
h.rosto(30.35, "culpa", .15, olhar=[-.75, .05]); h.rosto(31.0, "deboche", .25, olhar=[-.8, .0])
cam.plano(28.55, 29.95, (-1.48, 1.40, 1.84), (-.26, 1.24, .58), 53, para=((-1.40, 1.40, 1.80), (-.26, 1.27, .58), 49), foco="h"); cam.plano(29.95, 31.55, (-1.36, 1.52, 1.36), (-.24, 1.42, .62), 40, para=((-1.24, 1.50, 1.30), (-.22, 1.42, .62), 35), foco="h")
# 16. a cadeira de tres pernas entrega o segredo
CF = V(.50, 0, 1.22); GF = 115; RF = rot(yaw=GF); FA, FB = CF + RF @ V(.19, 0, -.18), CF + RF @ V(-.19, 0, .18)
def caiu(t): u = (t - 31.72) / .55; return 0 if u <= 0 else (76 * u ** 2 if u < 1 else 76 - 5 * abs(math.sin((u - 1) * 7)) * math.exp(-(u - 1) * 3))
h.rosto(32.22, "susto", .08, olhar=[.3, -.2]); h.faz(31.50, .05, dict(cab=[-16, 26, -6])); h.faz(32.20, .14, dict(cab=[-12, 46, 0]), "chega"); m.rosto(32.26, "surpresa", .1); m.faz(32.26, .16, dict(cab=[2, -38, -4]), "chega")
cam.plano(31.55, DUR, (-.86, .52, 1.86), (.16, 1.02, .92), 62, para=((-.82, .52, 1.84), (.16, 1.0, .92), 60), treme=(32.27, .3, .05), foco="h")

CENARIO = [("planta da comoda", (-2.0, .82, 1.92), (-1.24, 1.42, 2.5)), ("guarda-roupa", (1.12, 0, 1.88), (2.68, 2.02, 2.5)), ("comoda", (-1.87, 0, 1.97), (-.53, .84, 2.5)), ("cama", (1.07, 0, -1.85), (3.1, .56, -.47)), ("escrivaninha", (-2.13, .70, -2.15), (-.57, .77, -1.49)), ("abajur", (-2.06, .77, -2.1), (-1.78, 1.18, -1.83)), ("parede do fundo", (-3.3, 0, -2.4), (3.3, 2.75, -2.2)), ("parede da camera", (-3.3, 0, 2.5), (3.3, 2.75, 2.7)), ("parede direita", (3.1, 0, -2.4), (3.3, 2.75, 2.7)), ("parede da porta", (-3.22, 0, .60), (-3.1, 2.75, 2.7)), ("parede da porta", (-3.22, 0, -2.4), (-3.1, 2.75, -.35)), ("lustre", (-.24, 2.32, -.04), (.24, 2.52, .44))]
# ---------- objetos
def M4(o, R=Id, k=1.0): return [round(float(x), 4) for x in (*o, *(R[:, 0] * k), *(R[:, 1] * k), *(R[:, 2] * k))]
def nasce(t, a, d=.26): u = (t - a) / d; return 0 if u <= 0 else (float(ESTILO["mola"](u)) if u < 1 else 1.0)
def pop(o, t, a, q, p, R=Id, x=None, po=1.0):
    k = nasce(t, a)
    if k > 0:
        S = R @ np.diag([1 + .25 * (1 - min(k, 1)), k, 1 + .25 * (1 - min(k, 1))]); o.append([q, M4(p, S), x or {}])
        if t < a + .5 and po: o.append(["po", M4(p + V(0, .02, 0)), {"u": (t - a) / .5, "r": po}])
def nota(o, t, a, p, v, chao=.01, s=0):                       # nota de papel: sobe, plana de um lado para o outro e pousa
    u = t - a
    if u < 0: return
    y = p[1] + v[1] * u - 1.9 * u * u if u < .35 else p[1] + v[1] * .35 - 1.9 * .1225 - .62 * (u - .35); ch = y <= chao; uu = min(u, 9); 
    if ch: y = chao; uu = .35 + (p[1] + v[1] * .35 - .2328 - chao) / .62
    x = V(p[0] + v[0] * min(uu, .6) + .12 * math.sin(uu * 4 + s), y, p[2] + v[2] * min(uu, .6) + .08 * math.cos(uu * 3.1 + s)); o.append(["nota", M4(x, rot(0 if ch else 28 * math.sin(uu * 4 + s + 1), s * 57 + uu * 60, 0 if ch else 34 * math.cos(uu * 4 + s))), {"d": 0 if ch else math.sin(uu * 6 + s)}])
def monte(o, p, n, c, l, s, R=Id): o.append(["pilha", M4(V(*p), R @ rot(yaw=s * 37 % 40 - 20)), {"n": n, "c": c, "l": l, "s": s}])
NR = random.Random(4); CHUVA = [(12.62 + i * .16, V(NR.uniform(-1.2, 1.2), NR.uniform(1.7, 2.3), NR.uniform(-.9, 1.0)), V(NR.uniform(-.4, .4), .2, NR.uniform(-.2, .2)), i * 1.7) for i in range(26)]
def objetos(t):
    o = []; dia2 = t >= 6.65
    if t < 2.15 or 6.65 <= t < 10.75: o.append(["caderno", M4(*LIVRO), {"feito": feito(t) if not dia2 else (0 if t < 9.15 else min(1, (t - 9.15) / .75) * .0 + 1)}])
    if t < 2.15 or 8.72 < t < 9.97: f = feito(t) if t < 5 else (0 if t < 9.15 else min(.96, (t - 9.15) / .70)); o.append(["lapis", M4(ponta(f), np.stack([un(np.cross(EIXO, V(0, 0, 1))), EIXO, np.cross(un(np.cross(EIXO, V(0, 0, 1))), EIXO)], 1)), {}])
    if 2.15 <= t < 4.94:
        G = GRUPO(t); k = nasce(t, 2.22)
        if k > 0: R, p = (RC, C) if G is None else (G[:3, :3] @ RC, G[:3, :3] @ C + G[:3, 3]); o.append(["cadeira", M4(p, R @ np.diag([1, k, 1])), {}])
        if 2.22 <= t < 2.75: o.append(["po", M4(C), {"u": (t - 2.22) / .53, "r": 1.0}]); o.append(["raio", M4(C + V(0, .45, 0), rot(yaw=-15)), {"u": min(1, (t - 2.22) / .4), "r": .5}])
    if 4.94 <= t < 6.65: b = 8 * math.exp(-(t - 4.94) * 6) * abs(math.sin((t - 4.94) * 16)); o.append(["cadeira", M4(V(.98, .20, .12), rot(yaw=60) @ rot(pitch=-93 + b)), {"pe": False}]); o.append(["po", M4(V(.12, .02, -.2)), {"u": min(1, (t - 4.94) / .6), "r": 1.9}])
    if 9.15 <= t < 10.75: pop(o, t, 9.97, "pilha", P1, rot(yaw=8), {"n": 20, "c": 2, "l": 2, "s": 3}, .5); [nota(o, t, 10.02, P1 + V(0, .2, 0), V(x, 1.5, z), .77, s) for x, z, s in ((.8, .5, 1), (-1.1, .1, 2.4), (.9, -.1, 4))] if t > 10 else None
    if 10.75 <= t < 11.65: pop(o, t, 11.02, "pilha", P2, rot(yaw=-14), {"n": 44, "c": 3, "l": 3, "s": 8}, 1.0); [nota(o, t, 11.06, P2 + V(0, .3, 0), V(x, 1.7, z), .57, s) for x, z, s in ((-.6, .5, 1), (.5, .4, 2.4), (.0, .7, 4), (-.3, -.3, 5))] if t > 11 else None
    if 11.65 <= t < 12.55: [pop(o, t, a, "pilha", p, rot(yaw=20 * i - 15), {"n": 40 + 14 * i, "c": 3, "l": 3, "s": 30 + i}, 1.2) for i, (p, a) in enumerate(P3)]
    if t >= 12.55:
        o.append(["pilha", M4(T + V(0, 0, -.02), rot(yaw=0)), {"n": 108, "c": 4, "l": 3, "s": 41}]); o.append(["pilha", M4(T + V(.42, 0, .0), rot(yaw=90)), {"n": 44, "c": 2, "l": 2, "s": 42}]); o.append(["pilha", M4(T + V(0, 0, -.36), rot(yaw=0)), {"n": 72, "c": 4, "l": 1, "s": 43}])
        for q in MONTES: monte(o, *q) if not (t >= 28.55 and q[0][2] > .9 and q[0][0] > -1) else None
        [nota(o, t, a, p, v, .012, s) for a, p, v, s in CHUVA if t < 25.35]
        if t < 18.6: j = h.resolve(t); p, Mm = j["mao"][0]; [o.append(["nota", M4(p + Mm @ V((i - 1) * .02, .15, -.035), Mm @ rot(90, 0, 0) @ rot(0, (i - 1) * 24, 0) @ rot(0, 90, 0)), {"d": .4}]) for i in range(3)]
        for i in range(4): nota(o, t, 18.02 + i * .07, V(-.40, 1.0, -.15), V((i - 1.5) * .3, .8, .25), .012, i * 2.0) if t < 22 else None
    if 26.36 <= t < 28.55: j = h.resolve(t); a, b = j["palma"]; x = un(b - a); y = un(V(0, 1, 0) * .9 + V(-.25, 0, .10)); z = un(np.cross(x, y)); y = np.cross(z, x); cc = (a + b) / 2 + y * .06 + z * .01; o.append(["caderno", M4(cc, np.stack([x, z, -y], 1)), {"feito": 1}])
    if t >= 28.55:
        a = caiu(t); G = giro(FA, FB - FA, -a); R = G[:3, :3] @ RF; p = G[:3, :3] @ CF + G[:3, 3]; o.append(["cadeira", M4(p, R), {}])
        if t < 31.98: G2 = R @ rot(yaw=12); o.append(["pilha", M4(p + R @ V(0, .464, .02), G2), {"n": 24, "c": 2, "l": 2, "s": 55}])
        else:
            for i in range(9): u = t - 31.98; e = i * 2.4; d = V(math.cos(e) * .5 - .7, 0, math.sin(e) * .45 - .5); q = CF + V(0, .62, 0) + d * min(u, .42) * 1.5; q[1] = max(.0, .60 + (.5 + .1 * (i % 4)) * u - 5.2 * u * u); o.append(["pilha", M4(q, rot(200 * u * (q[1] > 0), e * 57, 160 * u * (q[1] > 0))), {"n": 2, "c": 1, "l": 1, "s": 60 + i}])
            [nota(o, t, 32.0, CF + V(0, .6, 0), V(x, 1.4, z), .012, s) for x, z, s in ((-.8, -.5, 1), (.4, -.6, 2), (-.3, .3, 3), (.7, .3, 4))]
        if t > 32.25: o.append(["po", M4(CF + V(-.15, .02, -.2)), {"u": min(1, (t - 32.25) / .4), "r": 1.3}])
    return o

# ---------- som: (tempo, efeito da biblioteca, volume, tom) e uma musica por momento da historia
SONS = [(0, "@lapis", .5, 2.0), (2.20, "plop", .8, 1), (2.26, "ar_rapido", .25, 1.2), (3.60, "madeira", .35, .8), (4.13, "madeira", .7, 1.25), (4.40, "ar_rapido", .5, .9), (4.94, "pancada", .9, .9), (4.96, "madeira", .7, .7), (5.18, "madeira", .4, .9), (7.54, "sininho", .30, 1.2), (9.15, "@lapis", .5, .72), (9.97, "plop", .8, 1), (10.05, "papel", .5, 1), (11.02, "plop", .8, .9), (11.08, "papel", .5, .9), (11.84, "plop", .7, 1), (12.08, "plop", .7, 1.12), (12.30, "plop", .8, 1.25), (12.6, "papel", .3, .8), (13.6, "papel", .25, 1), (15.50, "plop_grave", .6, 1.3), (17.35, "chave_gira", .5, 1), (17.62, "porta_abre", .6, 1), (18.72, "mola_torta", .28, 1.3), (20.30, "sininho", .35, 1), (21.22, "plop_grave", .5, .8),
        (23.16, "passo_madeira", .55, 1), (23.48, "passo_madeira", .55, 1.05), (23.92, "passo_madeira", .6, .95), (24.62, "ar_rapido", .4, 1.3), (26.60, "papel", .6, 1.1), (28.55, "ar_rapido", .35, .8), (28.60, "soco", .22, .8), (30.43, "soco", .16, 1.2), (30.73, "soco", .16, 1.25), (31.03, "soco", .16, 1.2), (31.74, "madeira", .6, 1.2), (32.27, "pancada", .8, 1), (32.29, "madeira", .7, .8), (32.31, "papel", .8, .9)]
MUSICA = [(0, 4.90, "comico", 1.0), (6.65, 17.55, "investiga", 1.0), (18.60, 25.3, "comico", .8), (28.55, 31.70, "fofo", 1.0)]
VOZ = 97.6; FIM_VOZ = 31.62

if __name__ == "__main__":
    N = round(DUR * FPS); falas_m = [(23.05, 25.1, .5)]; falas_h = [(25.7, 27.0, .5)]; C0 = [c[0] for c in cam.p]
    vis = {"h": lambda t: True, "m": lambda t: 17.1 <= t < 18.6 or t >= 19.42 and not 0}; tudo = {}; ruim = []
    for k, at, fl in (("h", h, falas_h), ("m", m, falas_m)): tudo[k] = quadros(at, 0, N, FPS, fl); ruim += [(k, *e) for e in conferir(at, tudo[k], C0, vis[k])]
    for e in ruim: print(f"  {e[0]} {e[1]:6.2f}-{e[2]:5.2f}  {e[4]}")
    print("defeitos de atuacao:", len(ruim)); cam.conferir(DUR); [x.update(_vis=vis[k](x["_t"])) for k in tudo for x in tudo[k]]; cam.conferir_foco(tudo, CENARIO); q = []
    for i in range(N):
        t = i / FPS; q.append(dict(cam=cam.em(t), hora="tarde" if t < 6.65 else "dia", gente={k: {a: b for a, b in tudo[k][i].items() if a[0] != "_"} for k in tudo if vis[k](t)}, obj=objetos(t), porta=porta(t) if t < 28.5 else 0.0, claro=0.0))
    json.dump(dict(ambiente="quarto", elenco={"h": "heroi", "m": "mae"}, quadros=q), open(sys.argv[1], "w"), separators=(",", ":"), default=float)
