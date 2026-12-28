"""Sala de aula com janelao aberto e objetos gigantes que caem do ceu (feito por programa).
Mesmo ambiente do kit_ceu40.py:  blender ... -P kit_gigantes41.py -- PASTA aula|pecas
aula  -> aula20.glb e aula20_mapa.json: troca a sala do mundo "aula39" no episodio que tiver o arquivo em EP/lib. x +-4.6, fundo z -3.5 (lousa), janelao aberto na parede x -4.6 (z -1.9 a 1.5, y .95 a 3.35), carteiras em x -2.2/0/2.2, z .2 e 2.1
         (aluno sentado .55 atras, olhando para -z). Lugar da mesa do professor: (1.7, .06, -1.9). Parede da frente (z +) e a do kit cidade39.
pecas -> gigantes41.glb: ketchup41 pizza41 (na cabeca) molho41 mancha41 mesa41 mesavelha41 tabua41_0..3 folha41 pastelcart41 esponja41_0..5 (0 = inteira 10x4x3.6; 5 = espremida) prensa41 prato41 copo41 agua41 redemoinho41 jato41
         chuvisco41 para41_0..2 relogio41 lampada41 cel{ket,esp,pre,bal,mes}41 vassoura41 balde41_0..1 estrela41 poca41."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from kit_ceu40 import *
from kit_ceu40 import O
VD, LZ, CM = "m16_vidrop", "m16_luz", "m16_comida"
def aula():
    MAPA["lampadas"].clear(); O.clear(); S = "S_20_aula"; L = Lug(S, (0, 0, 0)); W, D, H = 4.6, 3.5, 4.6; am, az, ma = "F7D27A", "4F7FC0", "B9783F"
    for i in range(12):
        for j in range(12): L.caixa((-W + .38 + i * .767, .02, -D + .38 + j * .767), (.76, .08, .76), ("E9D8B8", "D98A5A")[(i + j) % 2], "m22_piso", .006)
    wall = lambda f, c: grade(S, f, 1, 1, c, RB, False)
    wall(lambda u, v: (-W + 2 * W * u, H * v, -D), am); L.caixa((0, .55, -D + .05), (2 * W, 1.1, .10), az, MD, .02); L.caixa((0, 1.12, -D + .07), (2 * W, .09, .16), "FFF6E4", MD, .02)
    wall(lambda u, v: (W, H * v, -D + 9 * u), "F4C766") if 0 else wall(lambda u, v: (W, H * v, -D + 9 * u), "F4C766"); L.caixa((W - .05, .55, 1), (.10, 1.1, 9), az, MD, .02)
    for z0, z1, y0, y1 in ((-D, -1.9, 0, H), (1.5, 5.5, 0, H), (-1.9, 1.5, 0, .95), (-1.9, 1.5, 3.35, H)): wall(lambda u, v, z0=z0, z1=z1, y0=y0, y1=y1: (-W, y0 + (y1 - y0) * (1 - v), z0 + (z1 - z0) * u), "F4C766")
    for z0, z1 in ((-D, 5.5),): L.caixa((-W + .05, .48, (z0 + z1) / 2), (.10, .94, z1 - z0), az, MD, .02)
    # janelao: moldura, folhas escancaradas, cortina ao vento, vaso
    for y in (.95, 3.35): L.caixa((-W, y, -.2), (.34, .12, 3.6), "FFF6E4", MD, .02)
    for z in (-1.95, 1.55): L.caixa((-W, 2.15, z), (.34, 2.5, .12), "FFF6E4", MD, .02)
    for s, z in ((-1, -1.92), (1, 1.52)): J = Lug(S, (-W + .08, 2.15, z), s * .25 + pi / 2 * 0); J.caixa((.62, 0, 0), (1.24, 2.26, .06), "FFF6E4", MD, .02); J.caixa((.62, 0, 0), (1.04, 2.04, .075), "BFE4F6", VD, .005); J.caixa((.62, 0, 0), (.06, 2.1, .09), "FFF6E4", MD, .01)
    L.tubo([(-W + .16, 3.62, -2.7), (-W + .16, 3.62, 2.3)], .035, "8A5A34", MD, 10)
    for z0, s in ((-2.62, 1), (2.22, -1)):
        for q in (1, -1): grade(S, (lambda u, v, z0=z0, s=s, q=q: (-W + .18 + q * .004 + (.62 * v ** 1.6) * (.7 + .3 * math.sin(u * 5)) + .06 * math.sin(u * 22), 3.60 - 2.5 * v + .35 * v * v, z0 + s * (.85 * (u if s * q > 0 else 1 - u)) * (1 - .25 * v))), 22, 16, "E8574A", PN)
    for i, k in enumerate(("F2C230", "E88AB0", "F6F1E6")): L.torno([(.09, 0), (.13, .20), (.11, .20), (.01, .18)], (-W + .10, 1.01, 1.0 - .34 * i), "B5532F", "m16_ceramica", 14); L.bola((-W + .10, 1.30, 1.0 - .34 * i), .14, k, "m22_folhas", 10)
    # la fora: patio, arvore, morro, ceu
    L.caixa((-14, -.25, 0), (18.6, .5, 26), "8FBF5E", "m22_grama", .1); L.caixa((-8.5, .02, 0), (4, .06, 26), "D9B98A", "m24_terra", .02); arvore(L, -9.5, -3.4, 1.15, sem=5); arvore(L, -13, 3.2, 1.35, sem=9)
    grade(S, lambda u, v: (-23, -1 + 17 * (1 - v), -20 + 40 * u), 1, 8, lambda u, v: mix_("5FAEEA", "D9F0FA", v), "m16_janela", False); [L.bola((-21.5, y, z), 1.0, "FFFFFF", PP, 14, (.5, .6, e)) for y, z, e in ((7.6, -4, 1.9), (8.2, -2.8, 1.3), (6.4, 4.5, 2.2), (9.4, 7, 1.7))]
    r = np.random.default_rng(3)
    for i in range(34): z = -12 + 24 * r.random(); y = 1.0 + 3.4 * r.random() * (1 - abs(z) / 14); L.caixa((-20 + 1.5 * r.random(), y - .8, z), (1.8, 2.6 + y * .3, 1.9), ("F6C65A", "F08A6A", "F2A0B4", "A8D48A", "C8A8E0", "FFF1DC")[i % 6], RB, .02); L.caixa((-18.6, y + .1, z), (.05, .5, .5), "3A4A5A", PL, .01)
    # lousa: a aula e justamente essa
    L.caixa((-.75, 2.62, -D + .08), (4.9, 2.3, .12), "8D5B34", MD, .05); L.caixa((-.75, 2.62, -D + .13), (4.6, 2.04, .06), "2A5B48", "m20_quadro", .01); L.caixa((-.75, 1.52, -D + .26), (4.5, .07, .24), "A9723F", MD, .02); [L.caixa((-2.4 + .5 * i, 1.58, -D + .28), (.16, .035, .035), c, PP, .01) for i, c in enumerate(("FFFFFF", "F2C230", "F08AA0"))]
    L.escreve("GRAVIDADE", (-.75, 3.28, -D + .17), .40, "FFF6E4"); L.escreve("TUDO QUE SOBE...", (-1.05, 2.76, -D + .17), .23, "FFE08A"); L.escreve("PROVA HOJE!", (-1.35, 2.10, -D + .17), .23, "F2A6B4")
    L.bola((1.15, 2.72, -D + .17), .15, "E8574A", PP, 16, (1, 1, .08)); L.caixa((1.15, 2.42, -D + .17), (.035, .26, .01), "FFF6E4", PP, .002); [L.caixa((1.15 + s * .055, 2.32, -D + .17), (.035, .15, .01), "FFF6E4", PP, .002, G(s * -.75, "z")) for s in (-1, 1)]; L.tubo([(.85 + .055 * k, 1.98 + .03 * math.sin(k * 1.9), -D + .17) for k in range(12)], .012, "FFF6E4", PP, 5)
    for i, (t, c) in enumerate(zip("ABCDEFGH", ("E2574C", "3E7FC1", "F2A02E", "5FA84A", "9B6AD8", "E2574C", "3E7FC1", "F2A02E"))): L.caixa((-3.4 + i * .76, 4.10, -D + .10), (.54, .54, .16), c, PL, .08, G(.08 * (-1) ** i, "z")); L.escreve(t, (-3.4 + i * .76, 4.10, -D + .20), .34, "FFFFFF")
    # mapa, relogio torto, desenhos, estante, globo, ventilador, porta
    L.caixa((3.15, 2.75, -D + .06), (1.7, 1.5, .05), "BFE0F2", PP, .01); L.caixa((3.15, 3.52, -D + .08), (1.8, .07, .07), "8A5A34", MD, .02); L.escreve("BRASIL", (3.15, 2.16, -D + .10), .19, "2A4A7A")
    BR = [(-.55, .22), (-.30, .52), (-.02, .50), (.18, .42), (.55, .18), (.42, -.10), (.28, -.30), (.02, -.52), (-.08, -.40), (-.18, -.12), (-.48, .02)]; poe(S, PP, [(3.15 + a * 1.0, 2.86 + b * .95, -D + .095) for a, b in BR], [tuple(range(len(BR)))[::-1]], hexa("5FB85A"))
    for i in range(7): c = ("F2904A", "86B654", "E2574C", "4F86D8")[i % 4]; z = -2.6 + .95 * i; L.caixa((W - .03, 2.5 + .25 * (i % 2), z), (.03, .74, .60), "FBF8EE", PP, .005, G(.07 * (-1) ** i, "x")); L.bola((W - .06, 2.55 + .25 * (i % 2), z), .16, c, PP, 12, (.1, 1, 1)); L.caixa((W - .05, 2.28 + .25 * (i % 2), z), (.02, .05, .42), "5FA84A", PP, .004)
    for y in (.5, 1.25, 1.9):
        L.caixa((4.28, y, -2.6), (.55, .06, 1.6), ma, "m22_madeira38", .01)
        for k in range(9): h = .36 + .13 * ((k * 7) % 4) / 3; L.caixa((4.24, y + .03 + h / 2, -3.28 + .16 * k), (.36, h, .12), ("3E7FC1", "E2574C", "FFC64F", "5FA84A", "9B6AD8")[(k + int(y * 3)) % 5], PP, .012)
    L.bola((4.22, 2.36, -2.1), .26, "3E8FD8", PL, 22); [L.bola((4.22 + a, 2.36 + b, -2.1 + c), .15, "6FB85A", PL, 12, (1, .8, 1)) for a, b, c in ((-.12, .08, .08), (-.08, -.1, .1), (-.14, .02, -.12))]; L.torno([(.18, 0), (.05, .05), (.03, .14)], (4.22, 1.94, -2.1), "8A5A34", MD, 16)
    # carteiras com banquinho
    for i, (x, z) in enumerate((x, z) for z in (.2, 2.1) for x in (-2.2, 0, 2.2)):
        c = ("4F86D8", "E8574A", "5FA84A", "F2A02E", "9B6AD8", "4F86D8")[i]; q = Lug(S, (x, .06, z)); q.caixa((0, .70, 0), (1.15, .07, .62), "EBC07A", "m22_madeira38", .03); q.caixa((0, .60, .02), (1.0, .12, .50), c, PL, .03); [q.tubo([(s * .48, 0, k * .24), (s * .44, .62, k * .20)], .03, "5A626C", MT, 8) for s in (1, -1) for k in (1, -1)]
        q.caixa((-.18, .745, .02), (.36, .012, .44), "FBF8EE", PP, .003, G(.12)); q.caixa((.30, .755, 0), (.03, .03, .26), ("F2C230", "E8574A")[i % 2], PL, .008, G(.5)); q.torno([(.001, .43), (.20, .43), (.21, .47), (.001, .49)], (0, 0, .66), c, PL, 20); [q.tubo([(.13 * a, .43, .66 + .13 * b), (.18 * a, 0, .66 + .18 * b)], .02, "5A626C", MT, 6) for a in (-1, 1) for b in (-1, 1)]
        q.caixa((.50, .30, .50), (.30, .40, .20), ("F2C230", "4F86D8", "E88AB0")[i % 3], PN, .07)
    # bandeirinhas cruzadas e avioezinhos presos
    for k, (za, zb) in enumerate(((-2.6, 3.4), (3.4, -2.6))):
        for i in range(20): u = (i + .5) / 20; x = -W + 2 * W * u; y = 4.45 - 1.0 * math.sin(pi * u) * .75; z = za + (zb - za) * u; V = [(x - .15, y, z), (x + .15, y, z), (x + .15, y - .34, z), (x, y - .24, z), (x - .15, y - .34, z)]; c = hexa(CORES[(i + k) % 5]); poe(S, PP, V, BAND, c); poe(S, PP, [(a, b, d - .004) for a, b, d in V], [f[::-1] for f in BAND], c)
        L.tubo([(-W + 2 * W * u, 4.46 - .75 * math.sin(pi * u), za + (zb - za) * u) for u in np.linspace(0, 1, 17)], .01, "FFF6E4", PN, 5)
    T = "S_20_tetoaula"; t = Lug(T, (0, 0, 0)); grade(T, lambda u, v: (-W + 2 * W * u, H, -D + 9 * v), 1, 1, "FFF1DC", RB, False); [t.caixa((0, H - .09, -D + .7 + 1.5 * i), (2 * W, .18, .16), ma, "m22_madeira38", .02) for i in range(6)]
    t.tubo([(0, H, .9), (0, H - .55, .9)], .03, "5A626C", MT, 8); t.torno([(.001, -.09), (.15, -.07), (.17, .02), (.05, .08)], (0, H - .55, .9), "F2F2EE", PL, 18); [t.caixa((.62 * math.cos(a), H - .56, .9 + .62 * math.sin(a)), (.95, .025, .20), "C89058", "m22_madeira38", .01, G(-a)) for a in (0, 2.094, 4.189)]
    lamp(0, 3.6, -1.6, "FFE2A8", 6.5, 1.3); lamp(-3.6, 2.6, -.2, "CDE8FF", 6, 1.5); lamp(2.8, 3.2, 1.6, "FFC88A", 5, .9); exporta("aula20"); MAPA["letreiros"].clear(); import json; json.dump(MAPA, open(sys.argv[sys.argv.index("--") + 1] + "/aula20_mapa.json", "w"))
def lamp(x, y, z, c, al, f): MAPA["lampadas"].append([x, y, z, c, al, f])
def mix_(a, b, u): p, q = [[int(k[i:i + 2], 16) for i in (0, 2, 4)] for k in (a, b)]; return "%02X%02X%02X" % tuple(int(x + (y - x) * u) for x, y in zip(p, q))
def esponja(n, k, sem=5):                                                   # k = altura que sobrou (1 inteira). Poros de verdade: a superficie afunda
    r = np.random.default_rng(sem); X, Y, Z = 5.0 * (1 + .16 * (1 - k)), 2.75 * k, 1.8 * (1 + .55 * (1 - k)); BJ = .55 * (1 - k)
    def face(P, U, V_, nu, nv, w, h, vira, q):
        cs = np.c_[r.uniform(0, w, q), r.uniform(0, h, q)]; rr = np.where(r.random(q) < .22, r.uniform(.24, .42, q), r.uniform(.07, .20, q)); a = np.linspace(0, w, nu + 1); b = np.linspace(0, h, nv + 1); G_ = np.stack(np.meshgrid(a, b, indexing="ij"), -1).reshape(-1, 2)
        d = np.linalg.norm(G_[:, None] - cs[None], axis=2) / rr; j = d.argmin(1); m = d.min(1); fu = np.where(m < 1, np.sqrt(np.clip(1 - m * m, 0, 1)) * rr[j] * .95, 0); e = np.minimum.reduce([G_[:, 0], w - G_[:, 0], G_[:, 1] * 1.0, h - G_[:, 1]]); fu *= np.clip(e / .12, 0, 1); ar = .16 * (1 - np.clip(e / .28, 0, 1)) ** 2
        N = np.cross(U, V_) * (1 if vira else -1); v = np.array(P) + G_[:, :1] * U + G_[:, 1:] * V_ - N * (fu + ar)[:, None]; v = v + N * (BJ * np.sin(np.clip((v[:, 1:2]) / (Y + .01), 0, 1) * pi) if abs(N[1]) < .5 else 0)
        c = np.array(hexa("F8CC3A"))[None] * (1 - .55 * np.clip(fu / .22, 0, 1))[:, None]; f = [(i * (nv + 1) + t, i * (nv + 1) + t + 1, (i + 1) * (nv + 1) + t + 1, (i + 1) * (nv + 1) + t) for i in range(nu) for t in range(nv)]; poe(n, RB, [tuple(x) for x in v], [g[::-1] for g in f] if vira else f, c, True)
    ex, ey, ez = np.eye(3)
    dy = max(12, int(46 * k)); face((-X, 0, Z), ex, ey, 150, dy, 2 * X, Y, True, 150); face((-X, 0, -Z), ex, ey, 60, max(8, dy // 2), 2 * X, Y, False, 60); face((X, 0, -Z), ey, ez, dy, 50, Y, 2 * Z, True, 60); face((-X, 0, -Z), ey, ez, dy, 50, Y, 2 * Z, False, 60)
    ab = 1.05 * k ** .5; L = Lug(n, (0, 0, 0)); L.caixa((0, Y + ab / 2 - .04, 0), (2 * X + .06, ab, 2 * Z + .06), "2F8A4A", "m22_grama", .16)
    for i in range(520): a = r.uniform(0, 2 * pi); s = r.uniform(.25, .7); x, z = r.uniform(-X + .3, X - .3), r.uniform(-Z + .2, Z - .2); L.tubo([(x, Y + ab - .06, z), (x + s * .5 * math.cos(a), Y + ab + .05, z + s * .5 * math.sin(a)), (x + s * math.cos(a), Y + ab - .06, z + s * math.sin(a))], .035, ("3FA85A", "267A40", "58BE6E")[i % 3], "m16_borracha", 4)
def tela(n, nome, preco, cor, des):
    L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (.24, .42, .024), "23262C", PL, .014); L.caixa((0, 0, .013), (.22, .39, .004), "FBFBFD", PP, .003); L.caixa((0, .165, .016), (.22, .055, .004), "F2A81E", PP, .001); L.caixa((0, -.155, .016), (.195, .060, .004), "2E9A4E", PP, .003); des(L)
    for t, y, e, c in ((nome[0], .100, .036, "2A2430"), (nome[1], .062, .036, "2A2430"), (preco, -.088, .046, cor), ("COMPRAR", -.155, .034, "FFFFFF")): escreve(n, t, (0, y, .020), e, c, None, .001, PP)
def irreg(n, mat, R, cor, y, sem, m=30, am=.28):
    k = [R * (1 + am * noise.noise((math.cos(a) * 1.6 + sem, math.sin(a) * 1.6, sem))) for a in np.linspace(0, 2 * pi, m + 1)[:-1]]; V = [(0, y, 0)] + [(q * .82 * math.cos(2 * pi * i / m), y, q * .82 * math.sin(2 * pi * i / m)) for i, q in enumerate(k)] + [(q * math.cos(2 * pi * i / m), .002, q * math.sin(2 * pi * i / m)) for i, q in enumerate(k)]
    poe(n, mat, V, [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)] + [(1 + i, 1 + (i + 1) % m, 1 + m + (i + 1) % m, 1 + m + i) for i in range(m)], hexa(cor), True)
def pecas():
    MAPA["lampadas"].clear(); O.clear(); r = np.random.default_rng(8); VM = "D92A1E"
    # ketchup de 5 quilos
    n = "ketchup41"; L = Lug(n, (0, 0, 0)); L.torno([(.001, 0), (.36, 0), (.42, .06), (.42, .72), (.36, .84), (.30, .88), (.30, .92), (.001, .92)], (0, 0, 0), VM, PL, 40); L.torno([(.35, .90), (.37, .93), (.37, 1.06), (.33, 1.10), (.001, 1.11)], (0, 0, 0), "F6F1E6", PL, 40); [L.caixa((.372 * math.cos(a), 1.0, .372 * math.sin(a)), (.02, .13, .03), "DDD6C6", PL, .004, G(-a)) for a in np.linspace(0, 2 * pi, 29)[:-1]]
    L.torno([(.426, .16), (.430, .18), (.430, .60), (.426, .62)], (0, 0, 0), "FFF6E4", PP, 40, tampa=False)
    for s in (1, -1): q = Lug(n, (0, 0, 0), 0 if s > 0 else pi); q.escreve("KETCHUP", (0, .46, .436), .155, VM); q.bola((0, .29, .40), .10, "E8432E", PP, 16, (1, .9, .5)); q.escreve("5 KG", (.24, .28, .40), .09, "2E7A4E"); [q.caixa((.03 * math.cos(a), .385, .44), (.07, .02, .01), "3E9A4A", PP, .003, G(a, "z")) for a in (.4, 2.7, 1.57)]
    # cabelo de pizza: borda = cabelo
    n = "pizza41"; L = Lug(n, (0, 0, 0)); R = .285; V = [(math.cos(a) * R, .0 + .012 * math.sin(a * 5), math.sin(a) * R) for a in np.linspace(0, 2 * pi, 33)]; L.tubo(V, .046, "6A3F24", RB, 12); [L.bola((math.cos(a) * R, .02, math.sin(a) * R), .052, ("7A4A2A", "5E3820")[i % 2], RB, 10, (1, .8, 1)) for i, a in enumerate(np.linspace(0, 2 * pi, 19)[:-1])]
    grade(n, lambda u, v: (R * u * math.cos(-2 * pi * v), .055 * (1 - u * u) + .012 * math.sin(u * 9 + v * 31), R * u * math.sin(-2 * pi * v)), 12, 48, VM, CM); L.caixa((0, -.03, 0), (.36, .10, .36), "5A3420", RB, .04)
    for i, a in enumerate((1.57, 1.05, 2.1, .35, 2.8, 3.7, 4.6, 5.5)): h = (.03, .07, .08, .24, .17, .22, .26, .20)[i]; x, z = math.cos(a), math.sin(a); L.tubo([(x * (R - .02), .045, z * (R - .02)), (x * (R + .045), .02, z * (R + .045)), (x * (R + .045), -h, z * (R + .045))], .028, VM, CM, 10); L.bola((x * (R + .045), -h, z * (R + .045)), .040, VM, CM, 12, (1, 1.25, 1))
    for i in range(9): a = i * 2.4; q = .055 + .072 * (i % 3); L.torno([(.018, .0), (.034, .0), (.034, .016), (.018, .016)], (math.cos(a) * q, .062 * (1 - (q / R) ** 2) + .002, math.sin(a) * q), "2A2430", "m16_borracha", 14)
    for i in range(12): a = i * 2.4 + 1.1; q = .04 + .075 * (i % 3); L.bola((math.cos(a) * q, .058 * (1 - (q / R) ** 2), math.sin(a) * q), .034, "F8D25A", CM, 10, (1.3, .35, .9))
    for i in range(5): a = i * 1.3 + .4; L.bola((math.cos(a) * .15, .068, math.sin(a) * .15), .032, "4FA04A", "m22_folhas", 8, (1.4, .25, .7))
    n = "molho41"; L = Lug(n, (0, 0, 0))
    for i in range(120): a = r.uniform(0, 2 * pi); el = r.uniform(-.1, 1.3); q = .35 + .95 * r.random(); e = .025 + .06 * r.random() ** 2; L.bola((math.cos(a) * math.cos(el) * q, math.sin(el) * q * .9, math.sin(a) * math.cos(el) * q), e, VM, CM, 8, (1, 1.2, 1))
    for i in range(13): a = 2 * pi * i / 13; q = .55 + .4 * (i % 3) / 2; el = .25 + .35 * (i % 2); L.tubo([(math.cos(a) * .12, .02, math.sin(a) * .12), (math.cos(a) * q * .6, q * .6 * math.tan(el) + .05, math.sin(a) * q * .6), (math.cos(a) * q, q * math.tan(el) - .02, math.sin(a) * q)], .045, VM, CM, 8); L.bola((math.cos(a) * q, q * math.tan(el) - .02, math.sin(a) * q), .085, VM, CM, 10)
    irreg("mancha41", CM, 1.15, VM, .014, 2, 44, .75); L = Lug("mancha41", (0, 0, 0)); [L.bola((math.cos(a) * q, .006, math.sin(a) * q), e, VM, CM, 10, (1, .12, 1)) for a, q, e in ((.3, 1.35, .11), (1.4, 1.5, .08), (2.6, 1.3, .13), (3.9, 1.45, .09), (5.1, 1.4, .12))]
    # mesa de rei do diretor, mesa velha, tabuas
    n = "mesa41"; L = Lug(n, (0, 0, 0)); vi, ou = "7A2436", "F2C24A"; L.caixa((0, .88, 0), (2.10, .11, 1.0), "8A4A2A", "m22_madeira38", .04); L.caixa((0, .945, 0), (1.90, .02, .82), vi, "m22_couro", .008); L.caixa((0, .80, 0), (2.0, .05, .92), ou, MT, .02)
    for s in (-1, 1): L.caixa((s * .68, .42, 0), (.56, .72, .84), "9A5630", "m22_madeira38", .03); [L.caixa((s * .68, .22 + .21 * i, .43), (.46, .17, .03), "B56A3C", "m22_madeira38", .02) for i in range(3)]; [L.bola((s * .68, .22 + .21 * i, .46), .03, ou, MT, 12) for i in range(3)]; [L.bola((s * .92, .06, k * .38), .07, ou, MT, 14) for k in (-1, 1)]; [L.bola((s * 1.03, .92, k * .48), .06, ou, MT, 14) for k in (-1, 1)]
    L.caixa((0, .52, .40), (.80, .48, .03), "9A5630", "m22_madeira38", .02); L.bola((0, .54, .43), .15, ou, MT, 20, (1, 1, .25)); L.escreve("NOVA", (0, .54, .475), .115, vi); L.torno([(.12, 0), (.13, .02), (.03, .04), (.025, .34)], (-.72, .95, -.1), ou, MT, 18); L.torno([(.06, .52), (.20, .32), (.19, .31)], (-.72, .95, -.1), "2F7A4E", PL, 22); L.bola((-.72, 1.28, -.1), .06, "FFF0B8", LZ, 12)
    L.caixa((.62, 1.02, .30), (.46, .13, .08), ou, MT, .015); L.escreve("DIRETOR", (.62, 1.02, .345), .085, "2A2430"); [L.caixa((.60 + .02 * i, .97 + .05 * i, -.22), (.42, .045, .30), c, PP, .01, G(.1 * i)) for i, c in enumerate(("3E7FC1", "E2574C", "F6F1E6"))]
    n = "mesavelha41"; L = Lug(n, (0, 0, 0)); L.caixa((0, .74, 0), (1.5, .07, .78), "9A8468", "m22_madeira38", .02, G(.045, "z")); [L.caixa((s * .64, .35, k * .30), (.08, .72 - (.10 if s < 0 and k > 0 else 0), .08), "7E6A52", "m22_madeira38", .01, G(.05 * s, "z")) for s in (-1, 1) for k in (-1, 1)]; L.caixa((-.64, .04, .30), (.24, .09, .18), "E2574C", PP, .01); L.caixa((.35, .785, .1), (.60, .012, .10), "C9C2B4", PL, .003, G(.5)); L.caixa((0, .55, .33), (1.25, .30, .03), "8A7658", "m22_madeira38", .01, G(-.06, "z")); [L.caixa((-.3, .83 + .05 * i, -.1), (.34, .045, .26), c, PP, .01, G(.2 * i)) for i, c in enumerate(("3E7FC1", "F2C230"))]
    for i in range(4): L = Lug("tabua41_%d" % i, (0, 0, 0)); L.caixa((0, 0, 0), ((.9, .16, .6, .7)[i], .06, (.18, .75, .30, .10)[i]), ("9A8468", "7E6A52", "8A7658", "A08A6C")[i], "m22_madeira38", .01); L.caixa(((.9, .16, .6, .7)[i] / 2, 0, .02), (.16, .05, .05), "C8AE88", "m22_madeira38", .004, G(.4))
    L = Lug("folha41", (0, 0, 0)); [grade("folha41", (lambda u, v, s=s: (.24 * ((u if s > 0 else 1 - u) - .5), .03 * math.sin((u if s > 0 else 1 - u) * 5) + s * .001, .32 * (.5 - v))), 6, 2, "FBF8EE", PP) for s in (1, -1)]; [L.caixa((0, .032, -.10 + .05 * k), (.17, .002, .010), "8FA4C8", PP, .0005) for k in range(5)]
    # carrinho de pastel
    n = "pastelcart41"; L = Lug(n, (0, 0, 0)); vm, am = "E23E2E", "F8C934"; L.caixa((0, .34, 0), (2.2, .10, 1.3), "8A5A34", "m22_madeira38", .02); L.caixa((0, .72, .46), (2.2, .72, .34), vm, PL, .04); L.caixa((0, 1.10, .46), (2.3, .06, .46), "F6F1E6", PL, .02); L.escreve("PASTEL DO", (0, .87, .64), .21, "FFF6E4"); L.escreve("SEU ZÉ", (0, .60, .64), .28, am); [L.caixa((s * 1.08, .72, -.05), (.05, .72, 1.1), am, PL, .02) for s in (-1, 1)]
    for s in (-1, 1): L.torno([(.001, -.05), (.30, -.05), (.33, -.03), (.33, .03), (.30, .05), (.001, .05)], (s * 1.16, .33, .0), "23262C", "m16_borracha", 28, G(pi / 2, "z")); L.torno([(.001, -.06), (.20, -.06), (.20, .06), (.001, .06)], (s * 1.16, .33, .0), am, PL, 20, G(pi / 2, "z")); [L.tubo([(s * 1.0, .38, z), (s * 1.0, 2.35, z)], .03, "F6F1E6", MT, 8) for z in (-.55, .58)]
    for i in range(11): x = -1.25 + .25 * i; [grade(n, (lambda u, v, x=x, s=s: (x - .125 + .25 * (u if s > 0 else 1 - u), 2.62 - .42 * abs(2 * v - 1) - (0 if s > 0 else .008), 1.0 - 2.0 * v)), 1, 8, (vm, "FFF6E4")[i % 2], PN) for s in (1, -1)]; L.bola((x, 2.19, 1.0), .10, (vm, "FFF6E4")[i % 2], PN, 10, (1.2, 1, .3))
    f = lambda u, v, s: ((u - .5) * 1.9, (v - .5) * 1.05, s * .24 * (max(0, 1 - (2 * u - 1) ** 6) * max(0, 1 - (2 * v - 1) ** 6)) ** .7 + .02 * math.sin(u * 25) * math.cos(v * 17))
    for s in (1, -1): grade(n, (lambda u, v, s=s: (lambda p: (p[0], 3.12 + p[1], p[2]))(f(u if s > 0 else 1 - u, v, s))), 30, 20, lambda u, v: "E8AE58" if noise.noise((u * 9, v * 6, 2)) > -.05 else "CC8638", RB)
    [L.caixa((-.93 + .062 * i, 3.12 + y, 0), (.03, .10, .06), "B8782E", RB, .008) for i in range(31) for y in (-.50, .50)]; [L.bola((x, 3.25, .22), .07, "2A2430", PL, 12, (1, 1.3, .4)) for x in (-.24, .24)]; L.tubo([(-.20 + .04 * k, 3.02 - .10 * math.sin(pi * k / 10), .245) for k in range(11)], .018, "2A2430", PL, 6); [L.tubo([(s * .5, 2.5, 0), (s * .5, 2.75, 0)], .03, "F6F1E6", MT, 8) for s in (-1, 1)]
    L.torno([(.001, 0), (.26, 0), (.33, .14), (.34, .14), (.30, -.01)], (.42, 1.13, .42), "3A3E46", MT, 28); L.torno([(.001, .10), (.30, .11)], (.42, 1.13, .42), "E8A82E", CM, 24); [L.bola((.42 + .14 * math.cos(a), 1.26, .42 + .14 * math.sin(a)), .10, "E3A652", RB, 10, (1.3, .4, .8)) for a in (0, 2.1, 4.2)]; [L.caixa((-.75 + .16 * i, 1.24, .42), (.13, .22, .06), "E3A652", RB, .03, G(.12 * (-1) ** i, "z")) for i in range(5)]; [L.torno([(.05, 0), (.05, .18), (.02, .24), (.001, .25)], (-1.0 + .13 * i, 1.13, .56), c, PL, 12) for i, c in enumerate((vm, am))]
    # esponja: 6 formas do inteiro ao espremido
    for i, k in enumerate((1, .84, .66, .50, .36, .26)): esponja("esponja41_%d" % i, k)
    # prensa enorme, abracada na esponja
    n = "prensa41"; L = Lug(n, (0, 0, 0)); ve, ve2, la = "3F9A54", "2C7440", "F58A1F"
    for s in (-1, 1): L.torno([(1.25, 0), (1.25, .35), (.62, .7), (.52, 1.0), (.50, 9.4), (.75, 9.8)], (s * 6.9, 0, 0), ve, MT, 26); [L.torno([(.60, 0), (.66, .1), (.60, .2)], (s * 6.9, y, 0), "F2C24A", MT, 26) for y in (1.4, 5.0, 8.6)]; L.bola((s * 6.9, 11.2, 0), .55, la, "m22_casca38", 20)
    L.caixa((0, 10.1, 0), (15.6, 1.25, 1.7), ve, MT, .25); L.caixa((0, 10.1, .87), (9.8, 1.0, .06), "FFF6E4", PL, .03); L.escreve("PRENSA DE SUCO", (0, 10.1, .92), .95, "E2571E"); L.torno([(1.0, 0), (1.0, .5), (.7, .7)], (0, 10.7, 0), "F2C24A", MT, 26); L.torno([(1.0, -.5), (1.0, 0)], (0, 9.5, 0), "F2C24A", MT, 26, tampa=False)
    L.bola((0, 12.9, 0), 1.75, la, "m22_casca38", 30, (1, .98, .72)); L.torno([(.001, .0), (1.5, .0), (1.55, .05), (.001, .06)], (0, 12.9, 1.02), "FFE9B8", CM, 36, G(pi / 2, "x")); [poe(n, CM, [(.12 * math.cos(a + .32), 12.9 + .12 * math.sin(a + .32), 1.13), (1.30 * math.cos(a + .06), 12.9 + 1.30 * math.sin(a + .06), 1.13), (1.38 * math.cos(a + .35), 12.9 + 1.38 * math.sin(a + .35), 1.13), (1.30 * math.cos(a + .64), 12.9 + 1.30 * math.sin(a + .64), 1.13)], [(0, 1, 2, 3)], hexa(la)) for a in np.linspace(0, 2 * pi, 10)[:-1]]; L.bola((.5, 14.7, 0), .8, "5FB85A", "m22_folhas", 12, (1.3, .22, .6))
    n = "prato41"; L = Lug(n, (0, 0, 0)); L.caixa((0, .30, 0), (12.0, .60, 4.9), ve2, MT, .20); L.caixa((0, .68, 0), (11.0, .20, 3.9), "F2C24A", MT, .08); L.torno([(1.9, .7), (1.7, 1.2), (.7, 1.9), (.60, 2.0), (.60, 10.0)], (0, 0, 0), "C8CDD4", MT, 28); [L.torno([(.60, 0), (.72, .10), (.60, .20)], (0, 2.2 + .42 * i, 0), "A8AEB8", MT, 24, tampa=False) for i in range(18)]; L.tubo([(-3.6, 10.0, 0), (3.6, 10.0, 0)], .24, "C8CDD4", MT, 14); [L.bola((s * 3.7, 10.0, 0), .55, "E23E2E", PL, 20) for s in (-1, 1)]
    n = "copo41"; L = Lug(n, (0, 0, 0)); L.torno([(.001, 0), (.80, 0), (1.10, 2.6), (1.04, 2.6), (.76, .10), (.001, .08)], (0, 0, 0), "E8F6FC", VD, 36); L.tubo([(-.3, .3, 0), (.5, 3.4, 0), (1.0, 3.7, 0)], .09, "E23E2E", PL, 12); L.torno([(.001, -.04), (.55, -.04), (.55, .04), (.001, .04)], (-1.0, 2.6, .1), la, "m22_casca38", 28, G(pi / 2, "x"))
    # agua da praca
    grade("agua41", lambda u, v: (-16 + 32 * u, .05 * math.sin(u * 31 + v * 9) + .04 * math.sin(v * 41 - u * 13), 16 - 26 * v), 90, 74, "3FA0E0", "m22_agua38")
    n = "redemoinho41"
    for k in range(7):
        a0 = 2 * pi * k / 7; V, F, C = [], [], []
        for i in range(41): u = i / 40; q = 1.8 + 5.4 * u; a = a0 + 2.6 * (1 - u) ** 1.4; w = .30 * math.sin(pi * min(1, u * 1.05)) + .04; V += [(math.cos(a) * (q - w), .02, math.sin(a) * (q - w) * .8), (math.cos(a) * (q + w), .02, math.sin(a) * (q + w) * .8)]; C += [(.4, u, 0), (.6, u, 0)]
        F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)]; poe(n, "m22_queda39", V, F + [f[::-1] for f in F], A(C, float), True)
    lencol("jato41", 0, 2 * pi, 1.0, 1.75, .0, 1.0, 200, 24, 1, .30, 3); lencol("jato41", 0, 2 * pi, .92, 1.35, .0, 1.35, 160, 24, 1, .36, 6); pingos("jato41", 700, .9, 2.3, .2, 1.9, .010, .035, 6)
    L = Lug("chuvisco41", (0, 0, 0)); [L.bola((r.uniform(-7, 7), r.uniform(0, 9), r.uniform(-7, 7)), .03 + .05 * r.random() ** 2, "DDF0FA", "m22_gota38", 7, (1, r.uniform(1.6, 3.0), 1)) for i in range(900)]
    # encomendas de paraquedas
    for i, (c, d, e) in enumerate((("E8574A", "FFF6E4", "4F6FB0"), ("F2B93B", "4F6FB0", "E8574A"), ("9B6BB0", "F2C230", "7CB85A"))):
        n = "para41_%d" % i; L = Lug(n, (0, 0, 0)); L.caixa((0, 0, 0), (.62, .52, .52), "C89A62", PP, .03); L.caixa((0, 0, 0), (.64, .54, .10), e, PP, .01); L.caixa((0, 0, 0), (.10, .54, .54), e, PP, .01); [L.bola((s * .10, .31, 0), .09, e, PN, 10, (1.3, .7, .6)) for s in (-1, 1)]; N = 14
        for s in (1, -1): grade(n, (lambda u, v, s=s: (lambda a: (1.05 * math.sin(v * 1.45) * math.cos(a), 1.65 + .85 * math.cos(v * 1.45) - s * -.004 + .05 * abs(math.sin(a * N / 2)) * v, 1.05 * math.sin(v * 1.45) * math.sin(a)))(-s * 2 * pi * u)), N * 4, 8, lambda u, v: (c, d)[int(u * N) % 2], PN)
        [L.tubo([(1.04 * math.cos(a), 1.76, 1.04 * math.sin(a)), (.28 * math.cos(a), .26, .24 * math.sin(a))], .010, "F6F1E6", PN, 4) for a in np.linspace(0, 2 * pi, 9)[:-1]]
    # despertador, lampada da ideia
    n = "relogio41"; L = Lug(n, (0, 0, 0)); L.torno([(.001, -.24), (.62, -.24), (.72, -.14), (.72, .14), (.66, .24), (.60, .20), (.001, .20)], (0, .92, 0), "E23E2E", PL, 44, G(pi / 2, "x")); L.torno([(.001, .205), (.58, .205), (.001, .21)], (0, .92, 0), "FFF9EC", PP, 40, G(pi / 2, "x")); L.escreve("05:00", (0, .90, .225), .40, "D8322F"); L.escreve("MINUTOS", (0, .60, .225), .13, "2A2430"); [L.caixa((.50 * math.cos(a), .92 + .50 * math.sin(a), .22), (.09, .025, .01), "2A2430", PP, .002, G(a, "z")) for a in np.linspace(0, 2 * pi, 13)[:-1]]
    for s in (-1, 1): L.bola((s * .46, 1.62, 0), .28, "F2C24A", MT, 22, (1, .75, 1)); L.tubo([(s * .40, 1.35, 0), (s * .46, 1.60, 0)], .04, "C8CDD4", MT, 8); L.tubo([(s * .35, .35, 0), (s * .55, .02, .08)], .07, "C8CDD4", MT, 10)
    L.tubo([(-.16, 1.62, 0), (-.16, 1.86, 0), (.16, 1.86, 0), (.16, 1.62, 0)], .035, "C8CDD4", MT, 8)
    n = "lampada41"; L = Lug(n, (0, 0, 0)); L.torno([(.09, .0), (.10, .10), (.20, .26), (.25, .42), (.22, .58), (.12, .67), (.001, .69)], (0, 0, 0), "FFE27A", LZ, 28); L.torno([(.001, -.16), (.06, -.15), (.10, -.10), (.10, .02)], (0, 0, 0), "A8AEB8", MT, 20); [L.torno([(.10, 0), (.115, .015), (.10, .03)], (0, -.10 + .035 * i, 0), "C8CDD4", MT, 20, tampa=False) for i in range(3)]; [L.caixa((.46 * math.sin(a), .40 + .46 * math.cos(a), 0), (.04, .17, .03), "FFE27A", LZ, .01, G(-a, "z")) for a in np.linspace(-2.0, 2.0, 7)]
    # telas de compra
    tela("celket41", ("KETCHUP", "GIGANTE"), "R$ 3,00", VM, lambda L: (L.caixa((0, -.01, .02), (.07, .085, .012), VM, PP, .010), L.caixa((0, .038, .02), (.055, .02, .014), "F6F1E6", PP, .004)))
    tela("celesp41", ("A MAIOR", "ESPONJA"), "R$ 29", "2E7A4E", lambda L: (L.caixa((0, -.015, .02), (.13, .05, .012), "F8CC3A", PP, .008), L.caixa((0, .018, .02), (.13, .02, .013), "2F8A4A", PP, .004)))
    tela("celpre41", ("PRENSA", "DE SUCO"), "R$ 53", "E2571E", lambda L: (L.bola((0, -.01, .018), .045, "F58A1F", PP, 16, (1, 1, .2)), L.caixa((0, .038, .02), (.12, .014, .012), "3F9A54", PP, .003), [L.caixa((s * .055, -.01, .02), (.012, .10, .012), "3F9A54", PP, .003) for s in (-1, 1)]))
    tela("celbal41", ("2 BALDES", "2 VASSOURAS"), "R$ 25", "4F6FB0", lambda L: ([L.caixa((s * .05, -.02, .02), (.045, .055, .012), c, PP, .006) for s, c in ((-1, "E23E2E"), (1, "4F86D8"))], [L.caixa((s * .016, .0, .02), (.008, .10, .010), "C89058", PP, .001) for s in (-1, 1)]))
    tela("celmes41", ("MESA", "DE REI"), "R$ 35", "7A2436", lambda L: (L.caixa((0, .015, .02), (.14, .022, .012), "9A5630", PP, .004), [L.caixa((s * .05, -.022, .02), (.035, .055, .012), "B56A3C", PP, .003) for s in (-1, 1)]))
    # vassoura (origem embaixo das cerdas) e baldes
    n = "vassoura41"; L = Lug(n, (0, 0, 0)); L.tubo([(0, .40, 0), (0, 2.15, 0)], .038, "D89A5A", "m22_madeira38", 12); L.bola((0, 2.17, 0), .055, "E23E2E", PL, 12); L.caixa((0, .40, 0), (.56, .13, .24), "E23E2E", PL, .04); L.torno([(.10, 0), (.06, .16)], (0, .46, 0), "E23E2E", PL, 16)
    for i in range(11):
        for j in range(5): x, z = -.24 + .048 * i, -.09 + .045 * j; L.tubo([(x, .36, z), (x * 1.12, .18, z * 1.25), (x * 1.30 + .012 * (-1) ** (i + j), .02 * ((i * 3 + j) % 3), z * 1.6)], .021, ("F8CC3A", "EDB92A", "FFD95E")[(i + j) % 3], "m22_corda38", 6)
    for i, c in enumerate(("E23E2E", "4F6FD8")): n = "balde41_%d" % i; L = Lug(n, (0, 0, 0)); L.torno([(.001, 0), (.24, 0), (.33, .48), (.36, .48), (.36, .52), (.31, .52), (.22, .04), (.001, .04)], (0, 0, 0), c, PL, 36); L.tubo([(.35 * math.cos(a), .50 + .30 * math.sin(a), 0) for a in np.linspace(0, pi, 15)], .016, "C8CDD4", MT, 8); L.tubo([(-.09, .80, 0), (.09, .80, 0)], .03, "F6F1E6", PL, 10)
    P = [(math.cos(pi / 2 + i * pi / 5) * (.10 if i % 2 == 0 else .045), math.sin(pi / 2 + i * pi / 5) * (.10 if i % 2 == 0 else .045)) for i in range(10)]; poe("estrela41", LZ, [(a, b, .015) for a, b in P] + [(0, 0, .035), (0, 0, -.035)], [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], hexa("FFD84A"))
    irreg("poca41", VD, 1.0, "9CCBE6", .010, 6, 30, .55); exporta("gigantes41")
if __name__ == "__main__": globals()[sys.argv[sys.argv.index("--") + 2]]()
