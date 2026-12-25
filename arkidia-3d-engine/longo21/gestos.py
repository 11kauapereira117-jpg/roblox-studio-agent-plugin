"""Interacoes fisicas prontas do motor longo V2.1, tiradas do teste de contato aprovado. Cada uma ja traz antecipacao, apoio, reacao do outro e expressao.
Pontos de contato usam gruda/encosta: a mao segue a superficie, a pele cede (marca) e a distancia e medida em conferir."""
from gente import *
DEPE = dict(hip=[0, 0, 0], pel=[0, 0, 0], tomba=[0, 0], pd=[-.12, 0, 0], pe=[.12, 0, .03], pdr=[0, -9], per=[0, 9], jd=[-.18, 0, 1], je=[.18, 0, 1], mdw=0, mew=0, pdw=0, pew=0, dd=[0, 0, 0], de=[0, 0, 0], nd=[0, 0, 0], ne=[0, 0, 0], cd=[-.6, -.6, -.6], ce=[.6, -.6, -.6], esp=[0, 0, 0], cab=[0, 0, 0], md=[-.225, .54, .035], me=[.225, .54, .035])
JOELHO = dict(hip=[0, -.315, 0], pd=[-.12, .05, -.30], pdr=[58, -6], pe=[.13, 0, .20], per=[0, 12], jd=[-.25, -.6, 1], je=[.35, .4, 1])


def parte(at, nome, d): return lambda t: na_bola(bolas(at, at.junta(t))[nome], d)       # ponto da superficie de uma parte do corpo


def costas(at, lado, alt, fundo, dedos): return lambda t: (lambda k: (k[0] + k[1] @ V(lado * .055, 0, fundo), -k[1][:, 2], k[1] @ V(*dedos)))(at.junta(t)["esp"][alt])


def carinho(a, cao, t0, t1, l="e", ritmo=9.0, dur=.05):
    """afago na cabeca do bicho: a mao vai e vem no pelo; ele empina a cabeca contra a mao, fecha os olhos e abana o rabo"""
    def afago(t): j = cao.junta(t); E = j["esc"]; o, H = j["cab"]; H = H / E; x = .05 * math.sin((t - t0) * ritmo); return o + H @ V(-.03 + x * .8, .137 - abs(x) * .25, -.02 + x) * E, H @ V(x, 1, -.05), H @ V(.35, 0, -1)
    c0 = cao.val("cab", t0); cao.faz(t0 + .35, .3, dict(cab=c0 + V(-6, -6, -10), cauda=[62, 40, 4.0])); cao.rosto(t0 + .55, "carinho", .2); gruda(a, t0, t1, l, afago, dur); return a


def abraco(a, b, t0, t1, eixo, fundo=.05, aperta=.45):
    """abraco de pe entre duas pessoas: bracos nas costas, bochecha com bochecha (amassa), balanco e sorriso. eixo = direcao de a para b. Devolve a posicao final de a"""
    p = [(-1.0, -.3, .1), (1.0, -.3, .1)]
    gruda(a, t0 + .60, t1, "d", costas(b, 1.6, 3, -.135, (-.85, .35, 0)), aperta, cot=p[0]); gruda(a, t0 + .66, t1, "e", costas(b, -1.6, 2, -.125, (.85, .35, 0)), aperta, cot=p[1])
    gruda(b, t0 + .66, t1, "d", costas(a, 1.9, 4, -.115, (-.6, .75, 0)), aperta, cot=p[0]); gruda(b, t0 + .60, t1, "e", costas(a, -1.9, 2, -.115, (.85, .4, 0)), aperta, cot=p[1]); A = a.val("pos", t0)
    for _ in range(3): A = encosta(a, "cab", b, "cab", min(t1 - .05, t0 + 1.0), fundo, eixo); a.crua(t0 - 9e-4, dict(pos=A))
    for k in range(int(max(0, t1 - t0 - .75) / .3)): s = .010 if k % 2 == 0 else -.008; [q.faz(t0 + .75 + k * .3, .3, dict(hip=q.val("hip", t0 + .74) * V(0, 1, 1) + V(z * s, 0, 0))) for q, z in ((a, 1), (b, -1))]
    a.rosto(t0 + .5, "radiante", .15); b.rosto(t0 + .55, "radiante", .15); return A


def tamanho(at, t, de, para, dur=.7, canal="esc"):
    """crescer ou encolher com peso: encolhe um pouco antes de crescer, passa do ponto, volta e assenta"""
    s = 1 if para > de else -1; d = para - de; at.faz(t - .12, .12, {canal: de - s * .05 * de}); at.faz(t, dur * .72, {canal: para + d * .08}); at.faz(t + dur * .72, dur * .14, {canal: para - d * .03}); at.faz(t + dur * .86, dur * .14, {canal: para}); return at
