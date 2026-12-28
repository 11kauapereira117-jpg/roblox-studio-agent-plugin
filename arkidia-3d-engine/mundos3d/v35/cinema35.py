"""LUZ, LENTE E CORPO do proximo episodio. from cinema35 import *
Contas conferidas por `python3 cinema35.py`; a APARENCIA ainda nao foi vista: acertar na abertura do proximo episodio e so entao marcar como aprovada."""
import math
# ---------- profundidade de campo: o rosto inteiro fica nitido (a cabeca quadrada tem uns .4 m), o resto derrete conforme o plano fecha
FUNDO = dict(mundo=(.25, 1.6), aberto=(.45, .80), medio=(.85, .42), close=(1.20, .28), detalhe=(1.35, .18))       # (forca do desfoque, metade da faixa nitida em metros)
def lente(plano, extra=1.0):
    """plano = dict do plano ja com `camera`; ajusta desfoque e faixa pelo tamanho com que o plano TERMINA. Faixa escrita a mao na camera continua valendo."""
    from camera35 import tamanho; c = plano["camera"]; f, x = FUNDO[tamanho(min(c["vista"], c.get("ate") or c["vista"]))]; plano["desfoque"] = round(f * extra, 2)
    if c.get("foco35"): c.setdefault("faixa35", x)
    return plano
# ---------- luz: principal de lado (volume), recorte atras (separa do fundo), ambiente baixo (contraste). A preencher so impede rosto preto
#            principal       forca  recorte      forca  preenche  geral
CLIMA = {"casa":     ("FFD2A0", 1.15, "BFD4F0", .70, .22, .84), "alegre": ("FFDDB0", 1.25, "FFE9C8", .60, .30, .95), "tenso": ("FFE2C4", 1.20, "7FA8D8", .95, .12, .62), "triste": ("E8D8CC", .95, "86A6CC", .75, .16, .60),
         "noite":    ("A8C0EC", .95, "6E94D8", 1.0, .16, .46), "por_do_sol": ("FFB070", 1.35, "FF8A5C", .95, .20, .80), "magico": ("CFE6FF", 1.10, "4FB2FF", 1.35, .16, .52)}
def luz35(clima, rosto, az=0, lado=1, reage=None, alcance=2.8):
    """**luz35("tenso", (x, y, z), az=az da camera): devolve luzes35, escurece35 e calma35 para o plano. lado = de que lado da tela vem a principal. reage=[[t, forca]...] multiplica o recorte (portal, transformacao, tela)."""
    cp, fp, cr, fr, en, ge = CLIMA[clima]; a = math.radians(az); F = (math.sin(a), math.cos(a)); D = (F[1], -F[0])
    P = lambda d, y, f: [round(rosto[0] + D[0] * d + F[0] * f, 3), round(rosto[1] + y, 3), round(rosto[2] + D[1] * d + F[1] * f, 3)]
    return dict(luzes35=[dict(em=P(.95 * lado, .55, .75), cor=cp, forca=fp, alcance=alcance, sombra=True), dict(em=P(-.70 * lado, .65, -.75), cor=cr, forca=[[t, round(fr * k, 3)] for t, k in reage] if reage else fr, alcance=alcance), dict(em=P(-.80 * lado, .10, .95), cor=cp, forca=en, alcance=2.2)], escurece35=[[0, ge], [99, ge]], calma35=1.0)
# ---------- corpo: peso, preparo e assentar em cima das poses escritas com `ps`
SOLTAS = ("torso", "cabeca", "uarmE", "uarmD", "farmE", "farmD")
def natural(poses, preparo=.13, passa=.07, minimo=12):
    """Recebe as poses-chave e devolve as mesmas, nos mesmos tempos, com preparo contrario antes de cada mudanca grande e um passar-do-ponto que assenta depois. Pe e giro nao mudam; tempo de contato nao muda."""
    P = sorted(poses, key=lambda q: q[0]); R = [P[0]]; assert all(b[0] - a[0] > .02 for a, b in zip(P, P[1:])), "duas poses no mesmo instante: o personagem some"
    mist = lambda a, b, u: {n: ([round(x + (y - x) * u, 4) for x, y in zip(a[n], b[n])] if n in SOLTAS and n in b else list(a[n])) for n in a}
    for i in range(1, len(P)):
        (ta, a), (tb, b) = P[i - 1], P[i]; d = tb - ta; g = max([abs(y - x) for n in SOLTAS if n in a and n in b for x, y in zip(a[n], b[n])] or [0])
        if g >= minimo and d >= .34:                                        # carrega: vai um pouco para o lado contrario e abaixa o quadril
            q = mist(a, b, -preparo)
            if "quadril" in q: q["quadril"][1] = round(q["quadril"][1] - min(.022, g * .0005), 4)
            R.append([round(ta + d * .34, 3), q])
        R.append(P[i]); prox = P[i + 1][0] - tb if i + 1 < len(P) else 9
        if g >= minimo and prox >= .55: q = mist(b, a, -passa); R += [[round(tb + .12, 3), q], [round(tb + .34, 3), {n: list(v) for n, v in b.items()}]]
    return R
def reage(t, tipo, base=None, lado=1):
    """Reacao de corpo inteiro a partir de `base` (ps): susto, noticia (o peso cai), alivio, orgulho. O olho muda primeiro (`olha`/`sente` em t), o corpo .08 s depois."""
    from presets35 import ps; b = base or ps(0)[1]; soma = lambda **m: {n: [round(x + y, 4) for x, y in zip(v, m.get(n, [0] * len(v)))] for n, v in b.items()}; t = t + .08
    E, D = 1, -1; T = dict(
        susto=[(.0, {}), (.13, dict(torso=[-13, 6 * lado, 0], cabeca=[-9, 0, 4 * lado], quadril=[0, .010, -.05], uarmE=[-34, 0, 20], uarmD=[-34, 0, -20], farmE=[-46, 0, 0], farmD=[-46, 0, 0])), (.46, dict(torso=[-6, 3 * lado, 0], cabeca=[4, 0, 2 * lado], quadril=[0, -.022, -.035], uarmE=[-16, 0, 8], uarmD=[-16, 0, -8], farmE=[-30, 0, 0], farmD=[-30, 0, 0]))],
        noticia=[(.0, {}), (.30, dict(torso=[-3, 0, 0], cabeca=[-4, 0, 0], quadril=[0, .006, 0])), (1.05, dict(torso=[9, 0, 2 * lado], cabeca=[14, 0, 5 * lado], quadril=[0, -.026, 0], uarmE=[6, 0, -4], uarmD=[6, 0, 4])), (1.6, dict(torso=[8, 0, 2 * lado], cabeca=[12, 0, 4 * lado], quadril=[0, -.022, 0], uarmE=[5, 0, -4], uarmD=[5, 0, 4]))],
        alivio=[(.0, {}), (.35, dict(torso=[-6, 0, 0], cabeca=[-8, 0, 0], quadril=[0, .010, 0])), (.95, dict(torso=[5, 0, 2 * lado], cabeca=[5, 0, 5 * lado], quadril=[0, -.018, 0]))],
        orgulho=[(.0, {}), (.18, dict(torso=[4, 0, 0], cabeca=[5, 0, 0], quadril=[0, -.014, 0])), (.55, dict(torso=[-8, 0, 0], cabeca=[-6, 0, 0], quadril=[0, .010, 0], uarmE=[4, 0, 10], uarmD=[4, 0, -10]))])[tipo]
    return [[round(t + d, 3), soma(**m)] for d, m in T]
def _prova():
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from presets35 import ps; from camera35 import respiro
    p = [ps(0), ps(.8, torso=(20, 0, 0)), ps(2.4, torso=(18, 0, 0), cab=(3, 0, 0))]; r = natural(p); T = [q[0] for q in r]
    assert T == sorted(set(T)) and all(any(q[0] == o[0] and q[1] == o[1] for q in r) for o in p) and len(r) == 6 and r[1][1]["torso"][0] < 0 and r[3][1]["torso"][0] > 20 and all(q[1]["peE"] == p[0][1]["peE"] for q in r)
    for n in ("susto", "noticia", "alivio", "orgulho"): R = reage(1.0, n); assert all(b[0] - a[0] > .1 for a, b in zip(R, R[1:])) and all({"quadril", "gira"} <= set(q[1]) for q in R)
    for c in CLIMA: L = luz35(c, (1, 1.5, 0), az=30); k, r_, e = [l["em"] for l in L["luzes35"]]; f = lambda q: (q[0] - 1) * .5 + q[2] * .866; assert f(k) > 0 > f(r_) and f(e) > 0 and k[1] > 1.5
    P = lente(dict(camera=respiro((0, 1.5, 0), "A"))); assert P["desfoque"] == 1.2 and P["camera"]["faixa35"] == .28
if __name__ == "__main__": _prova(); print("CINEMA 3.5 OK")
