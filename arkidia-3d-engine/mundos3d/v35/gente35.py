"""V3.5 (candidata): elenco remodelado sobre o MESMO esqueleto. blender -b -P gente35.py -- SAIDA NOME...
Quem nao esta em T35 sai exatamente como na V3.4. Pessoa nova = uma linha em T35 (cabelo, roupa, rosto e proporcao se combinam).
Ossos a mais (depois dos 25 de sempre): dedos, polegar, barra da calca, manga, bico e sola do tenis, pe por dentro, topete e abas da jaqueta."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base35 import *
OS0 = len(K.OSSOS); EXTRA = [o + l for l in "ED" for o in ("indic", "dedos", "ponta", "pole", "manga", "barra", "bico", "topo", "sola", "nu")] + ["tufo", "tufo2", "abaE", "abaD"]
K.OSSOS += [o for o in EXTRA if o not in K.OSSOS]; I = K.I; I.update({k: i for i, k in enumerate(K.OSSOS)}); anel = G5.anel; sm = K.sm
QUAD = not os.environ.get("REAL35")                                         # estilo quadrado (padrao); REAL35=1 volta ao estilo de fios e dobras
JX = {}                                                                     # junta de cada osso a mais, no espaco do osso pai: nome -> [pai, x, y, z] ja no eixo do Godot


def W0(n): return np.zeros((n, len(K.OSSOS)))
def rig(o): return lambda p: K.rigido(p, o)
def mix(a, b, f):                                                           # f(p) 0 -> osso a, 1 -> osso b
    def w(p): W = W0(len(p)); k = np.clip(f(np.asarray(p)), 0, 1); W[:, I[a]] = 1 - k; W[:, I[b]] = k; return W
    return w
def loft(L, fecha=(True, True), seg=6):
    """L = [(z, meia largura, meio fundo, raio da quina, cx, cy)] de baixo para cima."""
    A_ = [np.array(anel(q[1], q[2], min(q[3], q[1] - .001, q[2] - .001), q[0], seg)) + V(q[4] if len(q) > 4 else 0, q[5] if len(q) > 5 else 0, 0) for q in L]; k = len(A_[0])
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(A_) - 1) for j in range(k)]
    if fecha[0]: F.append(tuple(range(k))[::-1])
    if fecha[1]: F.append(tuple((len(A_) - 1) * k + j for j in range(k)))
    return np.concatenate(A_), F
loft0 = loft
def loft(L, fecha=(True, True), seg=6): return loft0([(q[0], q[1], q[2], q[3] * .60, *q[4:]) for q in L] if QUAD else L, fecha, seg)
def folha_aberta(L, abre, n=54, vira=False):
    """casco aberto na frente: cada altura vai da borda esquerda a direita pelas costas; borda limpa."""
    R_ = []
    for q in L:
        a = np.array(anel(q[1], q[2], min(q[3], q[1] - .001, q[2] - .001), q[0], 6)) + V(q[4], q[5], 0); a = np.vstack([a, a[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; t = np.linspace(0, d[-1], 1441)[:-1]; P = np.c_[np.interp(t, d, a[:, 0]), np.interp(t, d, a[:, 1])]
        fr = P[:, 1] < q[5]; g = abre(q[0]); e = np.where(fr & (P[:, 0] > 0))[0]; i0 = e[np.argmin(abs(P[e, 0] - g))]; e = np.where(fr & (P[:, 0] < 0))[0]; i1 = e[np.argmin(abs(P[e, 0] + g))]
        c = np.arange(i0, i0 + ((i1 - i0) % 1440) + 1) % 1440
        if P[c, 1].max() < q[5]: c = np.arange(i0, i0 - ((i0 - i1) % 1440) - 1, -1) % 1440
        Q = P[c]; Q[0, 0], Q[-1, 0] = g, -g; k = np.linspace(0, len(Q) - 1, n); R_.append(np.c_[np.interp(k, np.arange(len(Q)), Q[:, 0]), np.interp(k, np.arange(len(Q)), Q[:, 1]), np.full(n, q[0])])
    m = len(R_); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]; v = np.concatenate(R_); a, b, c = v[F[0][0]], v[F[0][1]], v[F[0][3]]
    if (np.cross(b - a, c - a)[0] < 0) != vira: F = [f[::-1] for f in F]
    return v, F
def suave(L, n):                                                            # passa curva macia pelas secoes
    L = np.array([list(q) + [0] * (6 - len(q)) for q in L], float); t = np.linspace(0, 1, n); z = np.interp(t, np.linspace(0, 1, len(L)), L[:, 0]); r = [z]
    for c in range(1, 6): r.append(np.interp(z, L[:, 0], L[:, c]))
    R = np.array(r).T; S = R.copy(); S[1:-1, 1:] = .25 * R[:-2, 1:] + .5 * R[1:-1, 1:] + .25 * R[2:, 1:]; return [tuple(q) for q in S]
def caixaQ(a, b, z0, z1, r, x=0, y=0, n=4):                                # bloco pequeno de quina macia, sem anel de apoio (que se dobrava em peca fina)
    r = min(r, a / 2 - .001, b / 2 - .001, (z1 - z0) / 2 - .001); g = np.linspace(0, np.pi / 2, n)
    def an(z, k): return [V(x + sx * (a / 2 - r) + (r - k) * np.cos(t0 + q), y + sy * (b / 2 - r) + (r - k) * np.sin(t0 + q), z) for sx, sy, t0 in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi)) for q in g]
    L = [an(z0 + r * (1 - np.cos(q)), r * (1 - np.sin(q)) * .999) for q in g] + [an(z1 - r * (1 - np.cos(q)), r * (1 - np.sin(q)) * .999) for q in g[::-1]]; m = 4 * n
    return np.concatenate([np.array(q) for q in L]), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(2 * n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple((2 * n - 1) * m + j for j in range(m))]
def caixa(cw_, cd, z0, z1, r, x=0, y=0, n=3): return caixaQ(cw_, cd, z0, z1, r, x, y) if QUAD else bloco(cw_, cd, z0, z1, r, n, (x, y))
def giro(v, eixo, ang, c): return (np.asarray(v) - np.array(c)) @ K.girar(eixo, ang).T + np.array(c)


# ---------- cabelo: calota curta + mechas de verdade, cada uma com volume, quina viva, raiz escura e ponta clara
def mecha35(P, larg, esp, c, tom=1.0, n=13, abre=.55, centro=None, ponta=.04, raiz=.86, claro=1.38, torce=0.0):
    P = np.array(P, float); u = np.linspace(0, 1, n)
    if len(P) == 3: X = ((1 - u) ** 2)[:, None] * P[0] + (2 * u * (1 - u))[:, None] * P[1] + (u * u)[:, None] * P[2]
    else: X = ((1 - u) ** 3)[:, None] * P[0] + (3 * u * (1 - u) ** 2)[:, None] * P[1] + (3 * u * u * (1 - u))[:, None] * P[2] + (u ** 3)[:, None] * P[3]
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; ce = np.array(centro if centro is not None else (0, .01, Z0 + ch * .45)); L = []
    k = np.clip(np.sin(np.pi * np.clip(abre * .30 + u * (1 - abre * .30), 0, 1)) ** .55 * (1 - u ** 5) + (1 - u) * .15, ponta, 2)
    S = np.array([(-1, -.10), (-.62, .55), (-.10, .92), (.10, .92), (.62, .55), (1, -.10), (.45, -.55), (-.45, -.55)])     # secao com crista no alto: a luz desenha a mecha
    for i in range(n):
        N = X[i] - ce; N -= T[i] * (N @ T[i]); N /= np.linalg.norm(N) + 1e-9; B = np.cross(T[i], N); a = torce * u[i]; N, B = N * np.cos(a) + B * np.sin(a), B * np.cos(a) - N * np.sin(a)
        L.append(X[i] + S[:, :1] * B * larg * k[i] + S[:, 1:] * N * esp * k[i])
    m = len(S); F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)] + [tuple(range(m)), tuple((n - 1) * m + j for j in range(m))[::-1]]; F = [f[::-1] for f in F]
    g = (raiz + (claro - raiz) * u ** .8) * tom; cor_ = np.repeat(np.clip(hx(c)[None] * g[:, None], 0, 1), m, 0) * np.tile(np.array([.80, .95, 1.10, 1.10, .95, .80, .62, .62]), n)[:, None]
    uv = np.c_[np.tile(np.linspace(0, 1, m), n) * larg * 9, np.repeat(u, m)]; return np.concatenate(L), F, np.clip(cor_, 0, 1), uv, np.repeat(u, m)
def pesa_cab(u, solto=1.0):                                                 # ponta da mecha segue os ossos do topete: atrasa quando a cabeca vira
    def w(p): W = W0(len(p)); a = sm(.25, .75, u) * solto; b = sm(.62, 1.0, u) * solto; W[:, I["cabeca"]] = 1 - a; W[:, I["tufo"]] = a * (1 - b); W[:, I["tufo2"]] = a * b; return W
    return w
def calota(por, c, frente_, lado, nuca, esp=.010, tom=.62, onda=0.0):
    f = R29.frente; sv = R29.sv
    def li(w): b = lado + (frente_ - lado) * sv(f(w)) if np.sin(w) < .10 else lado + (nuca - lado) * sv(min(1, (np.sin(w) - .10) / .55)); return b + onda * np.cos(9 * w)
    R29.volume(por, np.clip(hx(c) * tom, 0, 1), casca_bloco, li, lambda w, t: esp + .010 * t, TB, mat="cabelo35")
def pt(x, y, sobe=0.0):                                                     # ponto do couro cabeludo: x e y de -1 a 1, vistos de cima
    hx_, hy_ = cw / 2 + .006, cd_ / 2 + .006; q = max(abs(x), abs(y)); r = (abs(x) ** 2.6 + abs(y) ** 2.6) ** (1 / 2.6); z = Z0 + ch + .012 - .075 * max(0, r - .52) ** 1.7 * 2.2; return np.array([x * hx_ * .93, y * hy_ * .93, z + sobe])


def cabelo35(q, c, por):
    if QUAD: return cabeloQ(q, c, por)
    r = np.random.default_rng(11); topo = Z0 + ch
    def m(P, l, e, tom=1.0, solto=1.0, cor_=None, **k):
        v, F, cc, uv, u = mecha35(P, l, e, cor_ or c, tom * (1 + r.uniform(-.09, .09)), **k); por((v, F), cc, "cabelo35", pesa_cab(u, solto), uv)
    def nuca(n=9, comp=.13, z=.20, l=.040, solto=.0, abre_=0.0, niveis=2):             # mechas curtas coladas de orelha a orelha, por tras
        for j in range(niveis)[::-1]:
            for i in range(n):
                a = np.pi * (.03 + .94 * (i + .5 * j) / (n - 1 + .5)); x, y = np.cos(a), np.sin(a); f = (abs(x) ** 2.6 + abs(y) ** 2.6) ** (-1 / 2.6); X = lambda o, z_: (x * f * (cw / 2 + o), y * f * (cd_ / 2 + o) + .004, Z0 + z_)
                m([X(.006, z + .11 - .07 * j), X(.026, z + .03 - .07 * j), X(.010 + abre_, z - comp - .05 * j + r.uniform(-.015, .015))], l, .017, .92, solto, raiz=.8, claro=1.05)
    if q == "teo35":                                                        # penteado para o lado: mechas largas e paralelas, em camadas, franja inteira caindo na mesma direcao
        calota(por, c, .325, .150, .085, .030, .84); nuca(13, .085, .262, .028, niveis=2)
        for k, y0 in enumerate(np.linspace(1.00, -.42, 6)):                  # camadas de tras para a frente
            for i, x0 in enumerate(np.linspace(-.92, .70, 6)):
                a = pt(x0 + r.uniform(-.015, .015), y0 + .05 * (i % 2), -.010); tr_ = .07 * (y0 > .4); h = (.074 + .040 * (1 - abs(x0 + .1)) + .012 * (k > 2)); b = a + V(.165, -.035 + tr_, 0); b[2] = min(b[2], a[2]) + (.052 if x0 < .45 else .012)
                m([a, a + V(.035, -.018 + tr_ * .5, h), a + V(.110, -.030 + tr_, h * .98), b], .046, .024, 1.0, .55, n=14, abre=.9, torce=.10, claro=1.24)
        for i, x0 in enumerate((-.80, -.52, -.24, .04, .32, .60)):           # franja: nasce na esquerda, sobe um pouco e cai para a direita, cada mecha encostada na outra
            a = pt(x0, -.82, -.026); q_ = i / 5; m([a, a + V(.022, -.048, .082 - .018 * q_), a + V(.098, -.080, .070 - .030 * q_), a + V(.150 - .035 * q_, -.066 + .012 * q_, -.030 - .030 * np.sin(np.pi * q_))], .047, .024, 1.04, .8, n=18, claro=1.26, abre=.95)
        for s in (1, -1):                                                   # lateral curta, penteada para tras
            for y, z_, cp in ((-.128, .285, .075), (-.095, .275, .095), (-.060, .268, .115), (-.028, .285, .070), (.006, .290, .060), (.040, .290, .065)): m([(s * (cw / 2 + .002), y, Z0 + z_ + .04), (s * (cw / 2 + .016), y + .012, Z0 + z_ - .01), (s * (cw / 2 + .006), y + .034, Z0 + z_ - cp)], .027, .012, .95, 0, raiz=.8, claro=1.05)
    elif q == "pai35":                                                      # o mesmo cabelo dezoito anos depois: entradas fundas, penteado para tras, grisalho na lateral
        calota(por, c, .358, .150, .085, .012, .92); nuca(13, .085, .262, .027)
        for y0 in np.linspace(1.0, -.30, 6):
            for x0 in np.linspace(-.84, .66, 6): a = pt(x0 + r.uniform(-.015, .015), y0, -.012); h = .055 + .030 * (1 - abs(x0)); m([a, a + V(.02, -.008 + .05 * (y0 > .5), h + .012), a + V(.115, .040 + .05 * (y0 > .5), min(.030, h * .4) - .035 * max(0, x0 - .35))], .044, .022, 1.0, .35)
        for x0, y0 in ((-.52, -.62), (-.34, -.84), (-.12, -.92), (.10, -.92), (.30, -.84), (.50, -.64)): a = pt(x0, y0, -.034); m([a, a + V(.006, -.045, .070), a + V(.045, -.005, .100), a + V(.105, .085, .050)], .040, .022, 1.05, .6)
        for s in (1, -1):
            for y, z_ in ((-.055, .24), (-.015, .25), (.03, .25)): m([(s * (cw / 2 + .004), y, Z0 + z_), (s * (cw / 2 + .016), y + .015, Z0 + z_ - .05), (s * (cw / 2 + .008), y + .02, Z0 + z_ - .11)], .024, .011, 1.0, 0, "A39A94", raiz=.95, claro=1.15)
    elif q == "curto35":                                                    # degrade com o topo texturizado
        calota(por, c, .262, .125, .04, .034, .70)
        for y0 in np.linspace(.85, -.85, 7):
            for x0 in np.linspace(-.80, .80, 6): a = pt(x0 + r.uniform(-.08, .08), y0, -.012); d = r.uniform(-.045, .045); m([a, a + V(d * .4, -.012, .045), a + V(d, -.040, .055 + r.uniform(0, .02))], .032, .020, 1.0, .25)
    elif q == "careca35":                                                   # sobrou so a lateral, e quatro fios fazendo o que podem
        nuca(15, .10, .20, .032)
        for s in (1, -1):
            for y in (-.085, -.05, -.015, .02, .05): m([(s * (cw / 2 + .002), y, Z0 + .27), (s * (cw / 2 + .018), y + .012, Z0 + .21), (s * (cw / 2 + .006), y + .03, Z0 + .13)], .026, .012, .95, 0, raiz=.85, claro=1.05)
        for i, y0 in enumerate((-.50, -.28, -.05, .18)): a = pt(-.86, y0, -.02); b = pt(.62, y0 + .1, .004); m([a, a + V(.06, 0, .085), b + V(-.12, 0, .045), b], .013, .006, 1.0, .4, n=18, abre=.9)
    elif q == "black35":                                                    # crespo cheio em cachinhos, com faixa opcional
        calota(por, c, .30, .13, .02, .030, .55); B = []
        for i in range(190):
            a = i * 2.39996; z = (i + .5) / 190; R_ = np.sqrt(max(0, 1 - (z * .97) ** 2)); d = V(np.cos(a) * R_, np.sin(a) * R_, z)
            if d[1] < -.62 and z < .52: continue
            p = V(d[0] * (cw / 2 + .072), d[1] * (cd_ / 2 + .072) + .018, Z0 + .13 + d[2] * (ch - .13 + .115)); B.append((p, .034 + .008 * r.random()))
        for p, R_ in B:                                                     # cada cacho e uma mola curta
            g = r.uniform(0, 6.28); d = p - V(0, .018, Z0 + .22); d /= np.linalg.norm(d); e1 = np.cross(d, (0, 0, 1.0)) if abs(d[2]) < .9 else np.cross(d, (1.0, 0, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); t = np.linspace(0, 1, 15)
            X = [p + d * (.030 * q_ - .012) + (e1 * np.cos(g + 9 * q_) + e2 * np.sin(g + 9 * q_)) * R_ * .56 for q_ in t]; v, F, u, w = tubo(X, R_ * .46 * np.clip(np.sin(np.pi * np.clip(t * .86 + .10, 0, 1)) ** .5, .15, 1), 7); por((v, F), hx(c)[None] * (.72 + .55 * u)[:, None] * r.uniform(.88, 1.12), "cabelo35", TB)
    elif q == "coque35":                                                    # puxado para tras com risco e coque de mechas enroladas, dois fios soltos na frente
        calota(por, c, .312, .13, .05, .012, .74)
        for x0 in np.linspace(-.92, .92, 13): a = pt(x0, -.88 + .25 * abs(x0), -.024); m([a, pt(x0 * .95, -.2, .045), pt(x0 * .75, .5, .050), pt(x0 * .22, .92, .012)], .032, .014, 1.0, 0, n=15, ponta=.4)
        for s in (1, -1):
            for z_ in (.28, .22, .165): m([(s * (cw / 2 + .002), -.115, Z0 + z_), (s * (cw / 2 + .020), .0, Z0 + z_ + .01), (s * (cw / 2 - .02), .15, Z0 + z_ + .07), (s * .05, cd_ / 2 + .02, topo - .03)], .030, .012, .95, 0, n=15, ponta=.4)
            m([(s * .160, FC + .030, Z0 + .315), (s * .200, FC + .018, Z0 + .22), (s * .192, FC + .040, Z0 + .075)], .013, .009, 1.05, .9)
        ce = V(0, .145, topo + .055)
        for k in range(9): g = k * .7; X = [ce + V(np.cos(g + q_ * 4.2) * .068 * np.cos((k - 4) * .30), np.sin(g + q_ * 4.2) * .068 * np.cos((k - 4) * .30), (k - 4) * .019 + .014 * np.sin(q_ * 4)) for q_ in np.linspace(0, 1, 4)]; m(X, .026, .026, 1.0, .3, centro=ce, ponta=.35, n=12)
        por(bola_(ce, .066), np.clip(hx(c) * .7, 0, 1), "cabelo35", TB); por(tubo([(ce[0] + .066 * np.cos(t), ce[1] + .066 * np.sin(t) - .012, ce[2] - .062) for t in np.linspace(0, 6.284, 25)], .014, 8)[:2], "C8443A", "pano35", TB)
    elif q in ("longo35", "mae35"):                                         # liso ate o ombro / ondulado preso de um lado com fios brancos
        mae = q == "mae35"; calota(por, c, .312, .10, -.02, .014, .72); comp = -.05 if mae else -.13; on = .022 if mae else .006
        for x0 in np.linspace(-.90, .90, 12):
            s = -1 if x0 < .22 else 1; a = pt(.22 + (x0 - .22) * .62, -.90 + .30 * abs(x0 - .22), -.030); m([a, a + V(s * .06, -.030, .055), a + V(s * .15, .0, -.005), V(s * (cw / 2 + .030), -.095 + .05 * abs(x0), Z0 + .20)], .034, .016, 1.0, .1, n=15)
        for y0 in np.linspace(-.35, .9, 5):
            for x0 in np.linspace(-.85, .85, 7): a = pt(x0, y0, -.014); m([a, a + V(x0 * .02, .04, .038), a + V(x0 * .055, .11, .0)], .040, .016, 1.0, .1)
        for j in range(2):
            for i in range(17):
                g = -.30 + (np.pi + .60) * (i + .5 * j) / 16.5; x, y = np.cos(g), np.sin(g); f = (abs(x) ** 2.6 + abs(y) ** 2.6) ** (-1 / 2.6); X = lambda o, z_: V(x * f * (cw / 2 + o), y * f * (cd_ / 2 + o) + .004, Z0 + z_)
                z1 = comp + r.uniform(-.02, .03) - .02 * (1 - j); m([X(.006, .30 - .05 * j), X(.040 + on, .19 - .05 * j), X(.020 - on * .5, .06), X(.034 + on * (1 if i % 2 else -.3), z1)], .036, .020, 1.0, .35, "8C8078" if mae and i in (2, 13) and j else None, n=17, claro=1.15, abre=.9)
    elif q == "rabo35":
        cabelo35("coque35", c, lambda *a, **k: None); calota(por, c, .312, .13, .05, .012, .74)
        for x0 in np.linspace(-.92, .92, 13): a = pt(x0, -.88 + .25 * abs(x0), -.024); m([a, pt(x0 * .95, -.2, .045), pt(x0 * .75, .5, .050), pt(x0 * .22, .92, .012)], .032, .014, 1.0, 0, n=15, ponta=.4)
        for i in range(9): g = i * .7; o = V(np.cos(g) * .03, np.sin(g) * .02, 0); a = V(0, cd_ / 2 - .01, topo - .02) + o * .5; m([a, a + V(0, .11, .06) + o, a + V(0, .15, -.10) + o * 1.8, a + V(o[0] * .8, .10, -.30 + r.uniform(-.02, .03))], .034, .024, 1.0, 1.0, n=17, centro=V(0, .10, topo - .15))
    elif q == "raspado35": calota(por, c, .322, .20, .05, .006, .80)
    elif q == "grisalho35":                                                 # senhor: coroa e lateral, topo ralo
        calota(por, c, .345, .15, .02, .008, .95); nuca(10, .11, .20, .038)
        for x0 in np.linspace(-.7, .7, 7): a = pt(x0, .1 + .3 * r.random(), -.010); m([a, a + V(.05, .0, .035), a + V(.12, .02, .012)], .026, .010, 1.0, .1)
def bola_(c, R_, n=16, m=11, e=(1, 1, 1)):
    v = np.array([V(*c) + V(R_ * e[0] * np.cos(b) * np.cos(a), R_ * e[1] * np.cos(b) * np.sin(a), R_ * e[2] * np.sin(b)) for b in np.linspace(-1.5, 1.5, m) for a in np.arange(n) * 2 * np.pi / n]); return v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]


# ---------- corpo
def corpo35(nome):
    f = T35[nome]; S = []; JX.clear(); zt = M["topo"]; kp, kb = f.get("perna", 1.15), f.get("braco", 1.04); lg = f.get("largo", 1.0); ba = f.get("barriga", 0.0); tw, td = .262 * lg, .136 * (1 + (lg - 1) * .6); bw = .092 * f.get("grosso", 1.0) * (1.10 if QUAD else 1); pw = .112 * (1.03 if QUAD else 1) * (1 + (lg - 1) * .5)
    ox = tw + bw - .064; zo = zt - .122; px = .118 * (1 + (lg - 1) * .5); A_, B_ = .23 * kb, .215 * kb; C_, D_ = .275 * kp, .255 * kp; pele = f["pele"]; SKIN = "pele35"
    def por(vf, c, mat, W, uv=None): v = np.asarray(vf[0], float); q = np.broadcast_to(cor(c) if isinstance(c, str) else c, (len(v), 3)).copy(); S.append([v, vf[1], q, mat, W(v) if callable(W) else W] + ([uv] if uv is not None else []))
    J.update({"cabeca": V(0, 0, zt - .004), "torso": V(0, 0, .62)})
    for l, s in (("E", 1), ("D", -1)): J["uarm" + l] = V(s * ox, 0, zo); J["farm" + l] = V(s * ox, 0, zo - A_); J["mao" + l] = V(s * ox, 0, zo - A_ - B_); J["coxa" + l] = V(s * px, 0, .62); J["canela" + l] = V(s * px, 0, .62 - C_); J["pe" + l] = V(s * px, 0, .62 - C_ - D_)
    roupa = f["roupa"]; r = np.random.default_rng(sum(map(ord, nome))); T = TB
    def tronco(z): return z
    # tronco: camisa por baixo, sempre inteira (e o que aparece quando a jaqueta rasga)
    PERFIL = [(.560, tw * (.86 if roupa == "jaqueta" else .98), td * (.94 if roupa == "jaqueta" else 1.10), .055), (.600, tw * (.93 if roupa == "jaqueta" else .975), td * (.99 if roupa == "jaqueta" else 1.06) + ba * .3, .060), (.680, tw * .92, td * .99 + ba * .8, .062), (.780, tw * .93, td * 1.0 + ba, .066), (.900, tw * .97, td * 1.03 + ba * .7, .070), (1.020, tw * 1.0, td * 1.05 + ba * .2, .072), (1.110, tw * 1.0, td * 1.0, .076), (1.165, tw * .965, td * .90, .074), (1.200, tw * .74, td * .78, .062), (1.222, .110, .092, .050), (1.232, .088, .080, .045)]
    if QUAD: PERFIL = [(z, max(a, tw * .97) if z < 1.17 else (tw * .97 if z < 1.21 else a), (b if roupa == "jaqueta" else max(b, td * 1.05 + .030 * np.clip((.84 - z) / .16, 0, 1))) if z < 1.10 else (max(b, td * .98) if z < 1.21 else b), c) for z, a, b, c, *_ in PERFIL]     # ombro reto, tronco em bloco
    def peso_t(p): W = barra(p)[:, :] if barra(p).shape[1] == len(K.OSSOS) else np.pad(barra(p), ((0, 0), (0, len(K.OSSOS) - barra(p).shape[1]))); return W
    casca_t = lambda o, z0=.560, z1=1.233, n=26: suave([(z, a + o, b + o, c + o * .5, 0, -ba * .45 * np.sin(np.pi * np.clip((z - .60) / .5, 0, 1))) for z, a, b, c in PERFIL if z0 <= z <= z1], n)
    camisa = f.get("camisa", f["cor"]); mt = f.get("tecido", "pano35")
    def ruga(v, forca=.006, k=1.0):                                          # dobra larga de pano, maior perto da cintura e da axila
        if QUAD: return np.array(v)
        v = np.array(v); z = v[:, 2]; a = np.arctan2(v[:, 1], v[:, 0]); g = np.sin(z * 34 * k + 2.2 * np.sin(a * 2 + z * 9) + r.uniform(0, 6)) * (.35 + .65 * np.clip(1 - np.abs(z - .70) / .16, 0, 1)); d = v[:, :2] / (np.linalg.norm(v[:, :2], axis=1)[:, None] + 1e-6); v[:, :2] += d * (g * forca)[:, None]; return v
    v, F = loft(casca_t(-.004 if roupa in ("jaqueta", "social_terno") else 0)); por((ruga(v, .004), F), camisa, mt, peso_t)
    por(loft([(zt - .055, .078, .074, .045, 0, .004), (zt - .02, .072, .070, .045), (zt + .05, .070, .068, .045)]), np.clip(hx(pele) * .92, 0, 1), SKIN, mix("torso", "cabeca", lambda p: sm(zt - .035, zt + .02, p[:, 2])))
    por(tubo([(.088 * np.cos(t), -.004 + .082 * np.sin(t), zt - .020 + .014 * np.sin(t)) for t in np.linspace(0, 6.2832, 41)], .013, 8)[:2], np.clip(hx(camisa) * .82, 0, 1), mt, peso_t)       # gola redonda
    if f.get("estampa"):                                                    # faixa no peito
        for z0, z1, c in f["estampa"]: v, F = loft(casca_t(.0035, .600, 1.20, 40), (False, False)); k = [i for i, q in enumerate(F) if z0 <= np.mean(v[list(q), 2]) <= z1]; por((ruga(v, .0), [F[i] for i in k]), c, mt, peso_t)
    FRZ = lambda z, o=0.0: -(np.interp(z, [q[0] for q in PERFIL], [q[2] for q in PERFIL]) + o)
    if roupa == "jaqueta":                                                  # aberta na frente, com espessura, ziper, bolsos, barra canelada e capuz: a camisa mora por baixo
        cj = f["cor"]; abre = lambda z: .052 + .060 * np.clip((z - .72) / .46, 0, 1) ** 1.6 + .018 * np.clip((.72 - z) / .14, 0, 1)
        W_ = lambda p: aba(p)
        def aba(p): W = peso_t(p); s_ = p[:, 0] > 0; q = np.clip(1 - (np.abs(p[:, 0]) - .05) / .13, 0, 1) * (p[:, 1] < -.02) * np.clip(1 - (p[:, 2] - .60) / .38, 0, 1); W *= (1 - q)[:, None]; W[:, I["abaE"]] += q * s_; W[:, I["abaD"]] += q * ~s_; return W
        fv = lambda o: folha_aberta(casca_t(o, .600, 1.20, 30), abre)
        def aberta(v, o): v = ruga(v, o); n = 54; m = len(v) // n; g = np.array([abre(z) for z in v[::n, 2]]); v[::n, 0] = g; v[n - 1::n, 0] = -g; return v
        va, Fa = fv(.020); va = aberta(va, .0085); vb, Fb = fv(.007); por((va, Fa), cj, "jaqueta35", W_); por((vb, [q[::-1] for q in Fb]), np.clip(hx(cj) * .50, 0, 1), "jaqueta35", W_)
        BE, BD = va[::54], va[53::54]
        for s in (1, -1):
            B0 = BE if s > 0 else BD; X = [tuple(q + V(s * .004, .004, 0)) for q in B0]; por(tubo(X, .0125, 8)[:2], np.clip(hx(cj) * .80, 0, 1), "jaqueta35", W_); por(tubo([(x - s * .008, y - .008, z) for x, y, z in X], .0036, 6)[:2], "B9B4AA", "m16_metal", W_)
            v, F = caixa(.105, .012, .655, .765, .008, 0, 0, 4); v = giro(v, "Y", s * (.06 if QUAD else .20), (0, 0, .71)); v = v + V(s * .172, FRZ(.71, .030 if QUAD else .026), 0); por((v, F), np.clip(hx(cj) * .88, 0, 1), "jaqueta35", W_); por(tubo([(s * (.122 + .0), FRZ(.76, .036), .758), (s * .226, FRZ(.76, .024), .742)], .0045, 6)[:2], np.clip(hx(cj) * .58, 0, 1), "pano35", W_)       # bolso com vivo
        v, F = folha_aberta([(z, a + o, b + o, c + .01, 0, 0) for z, a, b, c, o in [(.588, tw * .90, td * .97, .060, .012), (.590, tw * .905, td * .975, .060, .023), (.600, tw * .93, td, .062, .026), (.640, tw * .935, td, .062, .026), (.652, tw * .92, td * .99, .060, .023), (.654, tw * .90, td * .97, .060, .012)]], abre); por((v, F), np.clip(hx(cj) * .70, 0, 1), "canelado35", W_)
        a = np.linspace(-.55, np.pi + .55, 27); P = [(.140 * np.cos(q), .028 + .120 * np.sin(q), zt - .030 + .040 * np.sin(np.clip(q, 0, np.pi))) for q in a]; v, F, u, w = tubo(P, .040 * np.clip(np.sin(np.linspace(.25, np.pi - .25, 27)) ** .5, .3, 1), 12, 1.15); por((v, F), hx(cj)[None] * (.72 + .28 * np.sin(w + 1.1) ** 2)[:, None], "jaqueta35", peso_t)            # capuz caido
        v, F = loft([(zt - .235, .060, .030, .028, 0, td + .035), (zt - .17, .110, .052, .045, 0, td + .040), (zt - .07, .130, .066, .055, 0, td + .034), (zt - .005, .110, .050, .045, 0, td + .010)]); por((v, F), np.clip(hx(cj) * .92, 0, 1), "jaqueta35", peso_t)
        for s in () if QUAD else (1, -1): por(tubo(curva((s * .082, FRZ(1.17, .030), 1.178), (s * .092, FRZ(1.10, .055), 1.10), (s * .078, FRZ(1.02, .032), 1.025)), .0058, 6)[:2], "F1E8D6", "pano35", W_); por(tubo([(s * .078, FRZ(1.02, .032), 1.030), (s * .077, FRZ(1.0, .032), .995)], .009, 7)[:2], "D9D4C8", "m16_metal", W_)
    if roupa in ("camiseta", "polo", "social", "blusa"):
        v, F = loft([(z, a + .008, b + .008, c, 0, -ba * .25) for z, a, b, c in ([(.545, tw * .98, td * 1.05 + .036, .05), (.550, tw * 1.01, td * 1.05 + .044 + ba * .5, .05), (.590, tw * 1.01, td * 1.05 + .044 + ba * .5, .05)] if QUAD else [(.556, tw * .89, td * .97 + ba * .3, .06), (.565, tw * .92, td + ba * .3, .06), (.600, tw * .94, td + ba * .35, .06)])], (False, False)); por((v, F), np.clip(hx(f["cor"]) * .86, 0, 1), mt, peso_t)      # bainha
        if roupa in ("polo", "social"):
            cg = f.get("gola", f["cor"])
            if QUAD:
                for s in (1, -1): v, F = caixa(.098, .030, -.030, .030, .010, 0, 0, 4); v = giro(v, "Y", -s * .32, (0, 0, 0)) + V(s * .060, FRZ(1.165, .012), 1.172); por((v, F), np.clip(hx(cg) * 1.05, 0, 1), mt, peso_t)
            for s in () if QUAD else (1, -1):
                Y = lambda z, o: FRZ(z, o); Q = np.array([(s * .006, -.112, zt - .026), (s * .100, -.088, zt - .018), (s * .112, Y(1.150, .026), zt - .085), (s * .066, Y(1.11, .030), zt - .122), (s * .012, Y(1.15, .034), zt - .066)]); n_ = V(0, -.012, .004); v = np.concatenate([Q + n_, Q]); F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5) for k in range(5)]; F = F if s < 0 else [f[::-1] for f in F]
                por((v, F), np.clip(hx(cg) * 1.06, 0, 1), mt, peso_t)
            por(tubo([(.098 * np.cos(t), -.002 + .092 * np.sin(t), zt - .020 + .016 * np.sin(t)) for t in np.linspace(-1.2, np.pi + 1.2, 33)], .017, 8, 1.3)[:2], np.clip(hx(cg) * .98, 0, 1), mt, peso_t)
            z0 = .60 if roupa == "social" else .98; por(tubo([(0, FRZ(z, .012 if QUAD else .004), z) for z in np.linspace(z0, 1.150 if QUAD else 1.175, 14)], .016, 6, .25, (0, -1, 0))[:2], np.clip(hx(f["cor"]) * .90, 0, 1), mt, peso_t)
            for z in np.arange(1.13, z0, -.085): por(bola_((0, FRZ(z, .020 if QUAD else .016), z), .0085, 10, 7, (1, .5, 1)), "EFE8DA", "m16_plastico", peso_t)
        if f.get("bolso"): v, F = caixa(.095, .012, .985, 1.085, .008, .115, FRZ(1.03, .014 if QUAD else .006), 3); por((v, F), np.clip(hx(f["cor"]) * .92, 0, 1), mt, peso_t)
    if f.get("avental"):                                                    # avental de supermercado ou cozinha, com bolso, alca e laco
        ca = f["avental"]; v, F = loft(casca_t(.016, .560, 1.02, 26), (False, False)); por((ruga(v, .005), [q for q in F if v[list(q)].mean(0)[1] < -.02 and (v[list(q)].mean(0)[2] < .80 or abs(v[list(q)].mean(0)[0]) < .165)]), ca, "pano35", peso_t)
        v, F = caixa(.23, .014, .660, .775, .010, 0, (FRZ(.72, .022) - .010) if QUAD else FRZ(.72, .030) - ba, 4); por((v, F), np.clip(hx(ca) * .84, 0, 1), "pano35", peso_t); por(tubo([(s_ * tw * .9 * abs(np.cos(t)) ** .8, td * .95 * np.sin(t) + .0, .800) for t in np.linspace(0, np.pi, 21) for s_ in [np.sign(np.cos(t)) or 1]], .012, 6)[:2], np.clip(hx(ca) * .84, 0, 1), "pano35", peso_t)
        for s in (1, -1): por(tubo([(s * .130, FRZ(1.0, .018), 1.0), (s * .118, FRZ(1.10, .020), 1.10), (s * .095, -.075, 1.205), (s * .06, .07, 1.225)], .013, 7, .5)[:2], np.clip(hx(ca) * .84, 0, 1), "pano35", peso_t)
        if f.get("cracha"): v, F = caixa(.085, .008, .905, .950, .005, .085, FRZ(.93, .026), 2); por((v, F), "F4EFE4", "m16_plastico", peso_t); v, F = caixa(.060, .009, .922, .934, .002, .085, FRZ(.93, .027), 1); por((v, F), "3A4766", "m16_plastico", peso_t)
    # braco
    longa = roupa in ("jaqueta", "social", "blusa") and not f.get("manga_curta"); cm = f["cor"]; mm = "jaqueta35" if roupa == "jaqueta" else mt
    for l, s in (("E", 1), ("D", -1)):
        def dob(o1, om, o2, d, larg=.062, perna=False):
            def w(p): W = W0(len(p)); t = K.eixo(p, l, perna)[0]; K.tenda(W, sm(d - larg, d + larg, t), o1 + l, om + l, o2 + l); return W
            return w
        def ombro(W):                                                       # alto da manga cede ao tronco: ombro sem fresta
            def w(p): X = W(p); t = K.eixo(p, l, False)[0]; q = .55 * (1 - sm(-.055, .060, t)); X *= (1 - q)[:, None]; X[:, I["torso"]] += q; return X
            return w
        def solto(vf, c, mat, W, perna=False): v0 = np.asarray(vf[0], float); por((K.abre(v0, l, perna), vf[1]), c, mat, W, np.c_[(v0[:, 0] - (px if perna else ox) * s) * s, v0[:, 2]])
        def tuboz(L, seg=5, rug=0.0, freq=60, cn=None):                     # secoes (altura ao longo do osso, meia largura, meio fundo)
            if QUAD and f.get("heroi") and cn: rug = 0
            elif QUAD: mx, my = max(q[1] for q in L), max(q[2] for q in L); L = [(z, a if a < .72 * mx else mx * (.95 + .05 * a / mx), b if b < .72 * my else my * (.95 + .05 * b / my)) for z, a, b in L]; rug = 0
            q = suave([(z, a, b, min(a, b) * .52, (cn or s * ox), 0) for z, a, b in L], max(14, len(L) * 4)); v, F = loft(q, seg=seg)
            if rug: c0 = cn or s * ox; d = v[:, :2] - [c0, 0]; n_ = np.linalg.norm(d, axis=1)[:, None] + 1e-6; g = np.sin(v[:, 2] * freq + 1.8 * np.sin(np.arctan2(d[:, 1], d[:, 0]) + r.uniform(0, 6))) * np.clip(1 - np.abs(v[:, 2] - rug[1]) / rug[2], 0, 1); v[:, :2] += d / n_ * (g * rug[0])[:, None]
            return v, F
        zc = zo - A_; zm = zc - B_
        solto(tuboz([(zm - .020, .030, .036), (zm + .02, .033, .040), (zm + .08, .044, .050), (zc - .02, .052, .056), (zc + .04, .052, .056), (zo - .06, .058, .062)]), pele, SKIN, dob("uarm", "cotov", "farm", A_))
        if longa:
            solto(tuboz([(zm + .030, bw * .62, bw * .66), (zm + .045, bw * .78, bw * .82), (zm + .11, bw * .84, bw * .88), (zc - .01, bw * .86, bw * .92), (zc + .06, bw * .90, bw * .96), (zo - .05, bw * .98, bw * 1.10), (zo + .010, bw * .95, bw * 1.08), (zo + .044, bw * .76, bw * .90), (zo + .062, bw * .34, bw * .40)], rug=(.0075, zc, .13)), cm, mm, ombro(dob("uarm", "cotov", "manga", A_)))
            solto(tuboz([(zm + .012, bw * .56, bw * .60), (zm + .016, bw * .64, bw * .68), (zm + .055, bw * .66, bw * .70), (zm + .060, bw * .60, bw * .64)]), np.clip(hx(cm) * .70, 0, 1), "canelado35" if roupa == "jaqueta" else mm, rig("manga" + l))
        else:
            solto(tuboz([(zc + .055, bw * .74, bw * .78), (zc + .058, bw * .94, bw * 1.0), (zc + .075, bw * .95, bw * 1.02), (zo - .05, bw * .98, bw * 1.08), (zo + .010, bw * .94, bw * 1.06), (zo + .044, bw * .75, bw * .88), (zo + .062, bw * .34, bw * .40)], rug=(.004, zc + .10, .09)), f.get("manga", cm), mm, ombro(rig("uarm" + l)))
        # mao: palma, quatro dedos em duas partes, polegar. Palma olha para a coxa; dedos dobram para dentro
        cx_ = s * ox; hg = f.get("mao", 1.0); H_ = lambda v: (np.asarray(v) - V(cx_, 0, zm)) * hg + V(cx_, 0, zm); y0 = -.049
        def dedo(P, R_, o): v, F, u, w = tubo([tuple(q) for q in P], R_, 8, .92); solto((H_(v), F), hx(pele)[None] * (1.0 - .10 * (np.cos(u * 6.28 * 2) > .93))[:, None], SKIN, rig(o + l))
        v, F = loft(suave([(zm - .096, .023, .047, .018, cx_, 0), (zm - .070, .028, .052, .022, cx_, 0), (zm - .030, .029, .050, .022, cx_, 0), (zm + .004, .026, .037, .020, cx_, 0), (zm + .026, .025, .031, .018, cx_, 0)], 12)); QUAD or solto((H_(v), F), pele, SKIN, rig("mao" + l))
        if f.get("rompe"): v, F = loft([(zm + .010, .025, .031, .018, cx_, 0), (zm + .06, .029, .033, .022, cx_, 0), (zm + .12, .032, .035, .024, cx_, 0)]); solto((v, F), pele, SKIN, rig("mao" + l), False)      # pulso que aparece quando a manga fica curta
        zk = zm - .092
        if QUAD: maoQ(s, l, cx_, zm, hg, pele, solto, SKIN)
        for i, (y, c1, c2, g) in enumerate(() if QUAD else ((-.036, .040, .036, .0145), (-.012, .044, .040, .0150), (.012, .041, .037, .0145), (.034, .033, .030, .0128))):
            o1, o2 = ("indic", "indic") if i == 0 else ("dedos", "ponta"); a = (cx_, y, zk + .012); b = (cx_, y * 1.04, zk - c1); c_ = (cx_ - s * (.010 if i else .004), y * 1.05, zk - c1 - c2)
            dedo([a, tuple(np.mean([a, b], 0)), b], [g, g * 1.02, g * .98], o1); dedo([(b[0], b[1], b[2] + .006), tuple(np.mean([b, c_], 0)), c_, (c_[0] - s * .002, c_[1], c_[2] - .006)], [g * .97, g * .95, g * .80, g * .42], o2)
        if not QUAD: dedo([(cx_ - s * .012, -.036, zm - .022), (cx_ - s * .020, -.064, zm - .048), (cx_ - s * .024, -.074, zm - .080), (cx_ - s * .024, -.075, zm - .098), (cx_ - s * .024, -.075, zm - .104)], [.018, .0185, .0170, .013, .006], "pole")
        gz = lambda x, y, z: [float(x), float(z), float(-y)]
        JX.update({"indic" + l: ["mao" + l] + gz(0, -.036 * hg, -.088 * hg), "dedos" + l: ["mao" + l] + gz(0, 0, -.088 * hg), "ponta" + l: ["dedos" + l] + gz(0, 0, -.042 * hg), "pole" + l: ["mao" + l] + gz(-s * .012, -.036 * hg, -.024 * hg), "manga" + l: ["farm" + l, 0, 0, 0], "barra" + l: ["canela" + l, 0, 0, 0]})
        # perna
        zq, zj, zp = .62, .62 - C_, .62 - C_ - D_; cp = f["calca"]; baixo = f.get("baixo", "jeans"); mc = "jeans35" if baixo == "jeans" else "pano35"; tb = lambda L, **k: tuboz(L, cn=s * px, **k)
        solto(tb([(zp - .01, .040, .046), (zp + .05, .042, .048), (zj - .06, .058, .066), (zj + .02, .058, .064), (zj + .10, .070, .076)]), pele, SKIN, dob("coxa", "joelho", "canela", C_, perna=True), True)
        if baixo in ("jeans", "social"):
            j_ = 1.0 if baixo == "jeans" else f.get("afina", .90)
            solto(tb([(zp + .012, pw * .74 * j_, pw * .82 * j_), (zp + .016, pw * .84 * j_, pw * .92 * j_), (zp + .055, pw * .85 * j_, pw * .93 * j_), (zp + .12, pw * .84 * j_, pw * .94 * j_), (zj - .02, pw * .88 * j_, pw * .98 * j_), (zj + .08, pw * .93, pw * 1.04), (zq - .07, pw * 1.0, pw * 1.14), (zq - .005, pw * .99, pw * (1.04 if QUAD else 1.13)), (zq + (.005 if QUAD else .035), pw * .92, pw * (.98 if QUAD else 1.05))], rug=(.0070, zp + .075, .10), freq=95), cp, mc, dob("coxa", "joelho", "barra", C_, .070, True), True)
            if baixo == "jeans": solto(tb([(zp + .004, pw * .76, pw * .84), (zp + .008, pw * .885, pw * .965), (zp + .038, pw * .895, pw * .975), (zp + .044, pw * .84, pw * .92)]), np.clip(hx(cp) * 1.55 + .03, 0, 1), mc, rig("barra" + l), True)      # barra dobrada
        elif baixo == "bermuda": solto(tb([(zj + .022, pw * .86, pw * .94), (zj + .026, pw * 1.02, pw * 1.12), (zj + .06, pw * 1.02, pw * 1.13), (zq - .07, pw * 1.02, pw * 1.15), (zq - .005, pw * .99, pw * (1.04 if QUAD else 1.13)), (zq + (.005 if QUAD else .035), pw * .92, pw * (.98 if QUAD else 1.05))], rug=(.004, zj + .08, .08)), cp, mc, rig("coxa" + l), True)
        # pe por dentro: descalco, com dedos. Fica escondido no tenis ate o dia em que nao cabe mais
        zs = zp - .09; x = s * px; N = f.get("sapato", "tenis"); ct = f["cs"]
        def solta(vf, c, mat, o): solto(vf, c, mat, o if callable(o) else rig(o + l), True)
        def planta(z, y0_, y1_, w0, w1, r_=.03): return (z, 0, 0, 0)
        def forma_pe(z0, z1, esp, comp, nz=5, topo_=None):                  # contorno de sapato: bico largo e redondo, cintura fina, salto
            t = np.linspace(0, 2 * np.pi, 40, endpoint=False); L_ = []; zz = np.linspace(z0, z1, nz)
            for i, z in enumerate(zz):
                e = min(1, .80 + .20 * np.sqrt(np.clip((z - z0) / .012, 0, 1))) * min(1, .86 + .14 * np.sqrt(np.clip((z1 - z) / .014, 0, 1))); yy = -np.cos(t); xx = np.sin(t); y = (yy * .5 - .5 + .355) * comp * 1.0; k_ = np.interp(y / comp, [-.645, -.45, -.15, .10, .355], [.94, 1.08, .93, .90, .92]); L_.append(np.c_[x + np.sign(xx) * np.abs(xx) ** (.42 if QUAD else .62) * esp * k_ * e, np.where(yy < 0, y * e + (1 - e) * -.1 * comp, y * e), np.full(40, z)])
            F = [(i * 40 + j, (i + 1) * 40 + j, (i + 1) * 40 + (j + 1) % 40, i * 40 + (j + 1) % 40) for i in range(nz - 1) for j in range(40)] + [tuple(range(40)), tuple((nz - 1) * 40 + j for j in range(40))[::-1]]; return np.concatenate(L_), [q[::-1] for q in F]
        cb = .292 * f.get("pe", 1.0); eb = .060 * f.get("pe", 1.0); PEB = mix("pe" + l, "bico" + l, lambda p: sm(-.075, -.125, p[:, 1]))
        def peb(vf, c, mat, W=PEB): solto(vf, c, mat, W, True)
        # pe nu
        nu = N in ("chinelo", "descalco") or f.get("rompe"); e_ = 1.0 if N in ("chinelo", "descalco") else .84
        if nu:
            Wn = rig("nu" + l) if f.get("rompe") else rig("pe" + l); zz0 = zs + (.024 if N != "descalco" else 0)
            def corpo_pe(z): return z
            v, F = loft(suave([(zz0, .040 * e_, .092 * e_, .036, x, -.030), (zz0 + .012, .047 * e_, .100 * e_, .042, x, -.032), (zz0 + .035, .044 * e_, .092 * e_, .040, x, -.026), (zz0 + .062, .038 * e_, .064 * e_, .034, x, -.004), (zz0 + .10, .036 * e_, .046 * e_, .032, x, .010), (zz0 + .14, .038 * e_, .044 * e_, .034, x, .006)], 16)); peb((v, F), pele, SKIN, Wn)
            for i, (dx, g, cc) in enumerate(((-.030, .0185, .050), (-.006, .0130, .046), (.013, .0125, .040), (.029, .0118, .033), (.043, .0112, .025))):
                xx = x + s * dx * e_; yb = -.118 * e_; v, F, u, w = tubo([(xx, yb + .012, zz0 + .016), (xx, yb - cc * .5 * e_, zz0 + .020), (xx, yb - cc * e_, zz0 + .014), (xx, yb - cc * e_ - .005, zz0 + .013)], [g * .95, g * 1.05, g * .92, g * .5], 10); peb((v, F), hx(pele)[None] * (1.02 - .12 * (u < .30))[:, None], SKIN, Wn)
        if N == "tenis":
            Wt = mix("pe" + l, "topo" + l, lambda p: sm(-.068, -.082, p[:, 1])) if f.get("rompe") else PEB; Ws = mix("pe" + l, "sola" + l, lambda p: sm(-.045, -.060, p[:, 1])) if f.get("rompe") else PEB; Wl = rig("pe" + l)
            peb(forma_pe(zs, zs + .034, eb * 1.06, cb * 1.02, 6), "F1ECE0", "borracha35", Ws); peb(forma_pe(zs + .012, zs + .019, eb * 1.075, cb * 1.030, 3), f.get("friso", "C8443A"), "borracha35", Ws)      # sola com friso
            t = np.linspace(0, 2 * np.pi, 40, endpoint=False); L_ = []                                                                  # cabedal: nasce no contorno da sola e fecha no tornozelo
            for u, (hz, af, dy) in zip(np.linspace(0, 1, 9), ((.030, 1.0, 0), (.044, 1.01, 0), (.058, .965, .006), (.072, .88, .020), (.086, .77, .038), (.100, .67, .053), (.114, .61, .062), (.128, .585, .066), (.138, .56, .066))):
                yy = -np.cos(t); xx = np.sin(t); y = (yy * .5 - .5 + .355) * cb; k_ = np.interp(y / cb, [-.645, -.45, -.15, .10, .355], [.94, 1.08, .95, .92, .92]); fr = np.clip(-y / (.645 * cb), 0, 1); y2 = np.where(y < 0, y * (1 - (1 - af) * 1.45 * fr ** .5), y); L_.append(np.c_[x + np.sign(xx) * np.abs(xx) ** (.42 if QUAD else .62) * eb * k_ * (1 - (1 - af) * .48), y2 + dy * .25, np.full(40, zs + hz)])
            F = [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(8) for j in range(40)] + [tuple(8 * 40 + j for j in range(40))]; v = np.concatenate(L_); cc = np.where((v[:, 1] < -.128)[:, None], hx("F1ECE0"), hx(ct)); cc = np.where((v[:, 1] > .058)[:, None], hx(f.get("friso", "C8443A")), cc); peb((v, F), cc, "couro35", Wt)
            por_l = lambda y, z: (y, z)
            for i in range(4): y, z = -.108 + .024 * i, .062 + .0155 * i; peb(tubo([(x - s * .034, y, zs + z - .002), (x, y - .006, zs + z + .013), (x + s * .034, y + .004, zs + z - .002)], .0060, 6)[:2], "FFFFFF", "pano35", Wt if i < 1 else Wl)
            for k in (1, -1): peb(tubo([(x, -.030, zs + .118), (x + k * .026, -.052, zs + .128), (x + k * .034, -.056, zs + .108), (x + k * .010, -.040, zs + .114)], .0050, 6)[:2], "FFFFFF", "pano35", Wl)
            v, F = caixa(.046, .014, zs + .078, zs + .152, .006, 0, 0, 3); v = giro(v, "X", .30, (0, 0, zs + .10)) + V(x, -.040, 0); peb((v, F), np.clip(hx(ct) * .86, 0, 1), "couro35", Wl)
            for k in (1, -1): peb(tubo([(x + k * eb * 1.02, -.060, zs + .044), (x + k * eb * .97, -.018, zs + .074), (x + k * eb * .96, .030, zs + .050)], .0085, 6, .35, (k, 0, 0))[:2], f.get("friso", "C8443A"), "couro35", Wl)
            solto(tb([(zs + .120, .044, .050), (zs + .125, .049, .056), (zp + .085, .049, .056), (zp + .092, .044, .050)]), f.get("meia", "F4F1EA"), "canelado35", rig("pe" + l), True)
        elif N == "chinelo":
            peb(forma_pe(zs, zs + .024, eb * 1.02, cb * .98, 5), ct, "borracha35")
            for k in (1, -1): peb(tubo(curva((x + k * .050, -.005, zs + .026), (x + k * .044, -.070, zs + .085), (x - s * .017, -.122, zs + .034)), .0085, 7, .6)[:2], f.get("friso", "2F6FA8"), "borracha35")
        elif N == "social":
            peb(forma_pe(zs, zs + .020, eb * .98, cb * 1.04, 4), "2A2220", "borracha35"); L_ = []; v, F = loft(suave([(zs + .018, .056, .128, .050, x, -.052), (zs + .045, .054, .122, .050, x, -.048), (zs + .070, .048, .086, .044, x, -.016), (zs + .10, .044, .058, .040, x, .008), (zs + .115, .042, .054, .038, x, .008)], 16)); peb((v, F), ct, "couro35"); solto(tb([(zs + .10, .043, .049), (zp + .08, .045, .051)]), "2E2A34", "pano35", rig("pe" + l), True)
        JX.update({"bico" + l: ["pe" + l] + gz(0, -.095, -.082), "topo" + l: ["pe" + l] + gz(0, -.055, -.020), "sola" + l: ["pe" + l] + gz(0, -.045, -.082), "nu" + l: ["pe" + l, 0, 0, 0]})
    v, F = loft(suave([(.545, px + .035, pw * .92, .07), (.575, px + .078, pw * 1.05, .075), (.62, tw * .915, max(pw * 1.05, td * .95), .068), (.665, tw * .87, td * .94, .062)], 10)); por((v, F), f["calca"], "jeans35" if f.get("baixo", "jeans") == "jeans" else "pano35", rig("bacia"))
    if f.get("saia"): pass
    # cabeca: queixo definido, orelhas, nariz; a cara e pintada pelo rosto
    w, d, h = cw * f.get("cab", (1, 1))[0], cd_, ch * f.get("cab", (1, 1))[1]; v, F = (cranioQ if QUAD else cranio)(V(0, 0, Z0 + ch / 2), cw, cd_, ch); v = np.array(v); t = np.clip((v[:, 2] - Z0) / ch, 0, 1); q = f.get("queixo", .90); q = .5 + .5 * q if QUAD else q; v[:, 0] *= q + (1 - q) * sm(0, .42, t); cc = np.broadcast_to(hx(pele), (len(v), 3)).copy()
    if f.get("barba"):                                                      # barba por fazer: sombra no maxilar, com a boca livre
        costela = (np.abs(v[:, 0]) > cw * .40) * (v[:, 1] < .03) * sm(.66, .50, t) * .9; k = np.maximum(sm(.36, .20, t), costela) * np.clip(1 - np.exp(-((v[:, 0] / .062) ** 2 + ((t - .235) / .055) ** 2)) * (v[:, 1] < 0), 0, 1); k = np.maximum(k, .8 * np.exp(-((t - .315) / .020) ** 2) * (np.abs(v[:, 0]) < .07) * (v[:, 1] < -.1)); cc = cc * (1 - k * f["barba"])[:, None] + hx(f["cabelo"][1])[None] * (k * f["barba"])[:, None]
    por((v, F), cc, "rosto35", T); ng = f.get("nariz", 1.0) * (.86 if QUAD else 1); zn = Z0 + .168
    if QUAD: v, F = caixa(.040 * ng, .030, zn - .056, zn - .026, .009, 0, FC - .002, 4); por((v, F), np.clip(hx(pele) * 1.02, 0, 1), "nariz35", T)
    else: v, F = loft(suave([(zn - .026, .010 * ng, .006, .005, 0, FC - .002), (zn - .020, .0205 * ng, .014 * ng, .012, 0, FC - .003), (zn - .008, .0215 * ng, .0165 * ng, .013, 0, FC - .003), (zn + .006, .0165 * ng, .0110 * ng, .010, 0, FC - .001), (zn + .020, .0135, .0065, .006, 0, FC + .001), (zn + .032, .0115, .0022, .002, 0, FC + .004)], 14), seg=6); por((v, F), np.clip(hx(pele) * 1.02, 0, 1), "nariz35", T)
    for s in (1, -1):
        v, F = loft([(Z0 + .125, .012, .022, .010, s * (cw / 2 + .004), .002), (Z0 + .150, .017, .034, .014, s * (cw / 2 + .008), .0), (Z0 + .195, .018, .038, .015, s * (cw / 2 + .012), .002), (Z0 + .212, .012, .026, .010, s * (cw / 2 + .010), .004)]); por((v, F), pele, SKIN, T)
        v, F = loft([(Z0 + .150, .004, .016, .003, s * (cw / 2 + .024), -.002), (Z0 + .190, .004, .020, .003, s * (cw / 2 + .029), .0)]); por((v, F), np.clip(hx(pele) * .70, 0, 1), SKIN, T)
    if f.get("brinco"): [por(tubo([(s * (cw / 2 + .016), -.004 + .024 * np.cos(u), Z0 + .102 + .024 * np.sin(u)) for u in np.linspace(0, 6.284, 21)], .0055, 6)[:2], "F2C84A", "m16_metal", T) for s in (1, -1)]
    if f.get("oculos"):
        for s in (1, -1): por(tubo([(s * .074 + .054 * np.sign(np.cos(u)) * abs(np.cos(u)) ** .6, FC - .022, Z0 + .176 + .044 * np.sign(np.sin(u)) * abs(np.sin(u)) ** .6) for u in np.linspace(0, 6.284, 33)], .0062, 7)[:2], f["oculos"], "m16_plastico", T); por(tubo([(s * .128, FC - .018, Z0 + .186), (s * (cw / 2 + .010), .0, Z0 + .190)], .0055, 6)[:2], f["oculos"], "m16_plastico", T)
        por(tubo([(-.020, FC - .026, Z0 + .188), (.020, FC - .026, Z0 + .188)], .0058, 6)[:2], f["oculos"], "m16_plastico", T)
    globals()["MECHA"] = bool(f.get("mechas")); cabelo35(*f["cabelo"], por)
    JX.update({"tufo": ["cabeca", 0, float(ch + .02), 0.0], "tufo2": ["tufo", 0, .075, 0.0], "abaE": ["torso", .06, float(1.0 - .62), .12], "abaD": ["torso", -.06, float(1.0 - .62), .12]}); return S


P35 = lambda pele, cab, roupa, cor_, calca, cs, **k: dict(pele=pele, cabelo=cab, roupa=roupa, cor=cor_, calca=calca, cs=cs, **k)
T35 = {
    "TEO35": P35("DDA27A", ("teo35", "5A3828"), "jaqueta", "BC4E30", "323E55", "E9E2D2", camisa="EDE6D8", friso="C4502F", perna=1.14, queixo=.90, olho=1.0, iris="4A2E1A"),
    "FILHO35": P35("DDA27A", ("pai35", "553628"), "social", "4E6A72", "3A3B44", "3A2C24", camisa="4E6A72", bolso=1, gola="5B7982", baixo="social", sapato="social", barba=.74, perna=1.37, braco=1.18, largo=1.20, grosso=1.16, barriga=.050, queixo=1.03, nariz=1.22, idade=1.0, olho=1.0, iris="4A2E1A"),
    "MAE35": P35("D79C78", ("mae35", "4A2A1E"), "camiseta", "B5574E", "3E4C68", "EDE6D8", camisa="B5574E", avental="E8DFCB", friso="7A8FA8", perna=1.06, largo=1.03, barriga=.018, queixo=.93, idade=.85, brinco=1, nariz=.95, iris="4A2E1A", mulher=1),
    "MAEM35": None,
    "CAMILA35": P35("94603F", ("coque35", "452C22"), "camiseta", "2F6F78", "7A3B4C", "F1E8D6", camisa="2F6F78", estampa=[(.93, 1.00, "E9B44C")], friso="E9B44C", perna=1.18, largo=.92, grosso=.86, queixo=.86, brinco=1, nariz=.90, iris="3A2414", mulher=1),
    "DUDU35": P35("C78C60", ("curto35", "7A4A28"), "polo", "5F8450", "A08A62", "3C3440", camisa="5F8450", gola="EFE6D2", friso="E9E2D2", baixo="bermuda", largo=1.20, grosso=1.16, barriga=.050, perna=1.04, queixo=1.0, nariz=1.15, oculos="2E2A30", iris="3E4E2A"),
    "DUDUF35": P35("C78C60", ("careca35", "6A4630"), "polo", "5F8450", "A08A62", "3C3440", camisa="5F8450", gola="EFE6D2", friso="E9E2D2", baixo="bermuda", largo=1.32, grosso=1.40, barriga=.105, perna=1.16, braco=1.08, queixo=1.04, nariz=1.30, oculos="2E2A30", iris="3E4E2A", idade=.95, barba=.35),      # o filho do Dudu
    "BRUNA35": P35("E2B08C", ("longo35", "9A6430"), "camiseta", "8E5A86", "3E5476", "EDE6D8", camisa="8E5A86", friso="E9B44C", perna=1.16, largo=.92, grosso=.86, queixo=.87, nariz=.88, iris="4E6A4A", mulher=1),
    "NEGO35": P35("6E4630", ("black35", "1E1614"), "camiseta", "D8A23C", "3A3F52", "C8443A", camisa="D8A23C", friso="EFE9DC", estampa=[(.86, .90, "EDE6D8"), (.94, .98, "EDE6D8")], perna=1.20, queixo=.92, nariz=1.15, iris="2A1C14"),
    "SEUZE35": P35("C08A66", ("grisalho35", "BDB6AC"), "social", "C9B78E", "5A4E44", "4A3426", camisa="C9B78E", baixo="social", sapato="social", manga_curta=1, barriga=.055, largo=1.08, perna=1.06, idade=1.0, nariz=1.25, oculos="6A5A44", iris="3A2A1E")}
if QUAD: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quadrado35.py")).read(), "quadrado35.py", "exec")); T35.update(ELENCO_Q)
T35["MAEM35"] = dict(T35["MAE35"], cor="F0ECE2", camisa="F0ECE2", avental="2F6E57", cracha=1, calca="2E3444")                                   # a mesma mae, uniforme do mercado
T35["TEOR35"] = dict(T35["TEO35"], rompe=1)                                                                                                 # tenis que se abre: so para transformacao
_a35 = K.ator; J0 = {k: np.array(v) for k, v in J.items()}
if QUAD: T35.update({n[:-2] + "X35": dict(f, mechas=1) for n, f in list(T35.items()) if n.endswith("35")})      # TEO35 -> TEOX35: a mesma pessoa com o cabelo em mechas
def ator35(n, f, d=1.0): return corpo35(n) if n in T35 else _a35(n, f, d)
K.ator = ator35; _e35 = K.escurece; 
def limpa35(S):                                                             # sombra de contato suave: no estilo quadrado nenhuma quina fica encardida
    A = [np.array(p[2], float) for p in S]; R_ = G5.corpo13.escurece0(S, 26, .10, .42); T_ = R_ if isinstance(R_, list) else S
    if QUAD:
        for p, a_ in zip(T_, A): p[2] = np.maximum(np.asarray(p[2], float), a_ * .82)
    return R_
K.escurece = lambda S, r, *a: limpa35(S) if JX else _e35(S, r, *a)
if QUAD: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gente_teo35.py")).read(), "gente_teo35.py", "exec"))      # Teo oficial e cores reservadas
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(a[0], exist_ok=True); assert len(a) == 2, "um por vez: as juntas mudam por pessoa"; n = a[1]; K.limpar(); G5.medidas(); K.G.CAB = 1.0; f = T35.get(n) or E[n]
    K.exportar(a[0], {n: dict(pele=f["pele"], cabc=f["cabelo"][1] if n in T35 else f["cabc"], tcab=G5.ESC, iris=f.get("iris", "4A2E1A"))}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json")); g = j["gente"][n]
    if n in T35:
        g["junta"] = {k: [float(v[0]), float(v[2]), float(-v[1])] for k, v in J.items()}; g["junta"].update({"_" + k: v for k, v in JX.items()}); g["junta"]["_forma"] = [f.get("perna", 1.15), f.get("braco", 1.04), 0]; g.update(rosto=[3.0, 0.0, .2, .82, M["topo"] - .004], olho=1.0, curativo=0, idade=f.get("idade", 0), barba=f.get("barba", 0.0), mulher=f.get("mulher", 0), forma=dict(perna=f.get("perna", 1.15), braco=f.get("braco", 1.04)))
    else:
        kk = E[n].get("perna", 1.0); g["junta"] = {k: [v[0] * KX, *v[1:]] for k, v in j["junta"].items()}; g.update(rosto=[3.0, 0.0, .2, .82, M["topo"] - .004], olho=E[n]["olho"], curativo=0)
        if kk != 1:
            for l in "ED": g["junta"]["canela" + l][1] = .62 - .275 * kk; g["junta"]["pe" + l][1] = .62 - .53 * kk
    json.dump(j, open(a[0] + "/atores.json", "w"))
