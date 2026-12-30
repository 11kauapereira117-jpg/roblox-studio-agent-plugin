"""LUGARES 6: cenarios montados por receita, um por bloco de 8 s, cada um com sua paleta. sala6(paleta, moveis) = lugar fechado; quintal6() = frente de casa; rua = cidade4.cidade(TEMA). Acao em x -1.3..1.3, y -1..1; fundo em +y."""
from direcao6 import *
def mundo6(cor, f): ceu(cor, f); bpy.context.scene.view_settings.exposure = 0.
def quadrinho(x, z, l, h, y, cor, fundo, t=None, tam=.09, ct="33303C"):
    caixa("qm6", (x, y - .02, z), (l + .07, .05, h + .07), cor, "m_brilho", .02); caixa("qm6", (x, y - .045, z), (l, .02, h), fundo, "m_fosco", .004)
    if t: letra(t, (x, y - .062, z), tam, ct, l * .9)
def prateleira(x, y, z, l, cores, sem=1):
    r = np.random.default_rng(sem); caixa("pr6", (x, y - .11, z), (l, .24, .04), "C98B55", "m_fosco", .012); a = x - l / 2 + .08
    while a < x + l / 2 - .06:
        c = cores[r.integers(len(cores))]; q = r.integers(4); h = r.uniform(.12, .24)
        if q == 0: caixa("pr6", (a, y - .11, z + .02 + h / 2), (.045, .16, h), c, "m_fosco", .008); a += .055
        elif q == 1: bola("pr6", (a + .03, y - .11, z + .08), .06, c, "m_brilho", 16); a += .15
        elif q == 2: girado("pr6", [(.01, 0), (.045, 0), (.06, .10), (.04, .17), (.01, .17)], (a + .03, y - .11, z + .02), c, "m_brilho", 18); a += .14
        else: bola("pr6", (a + .04, y - .11, z + .08), (.055, .05, .06), c, "m_fosco", 16); bola("pr6", (a + .04, y - .11, z + .165), .042, c, "m_fosco", 14); [bola("pr6", (a + .04 + s * .034, y - .11, z + .20), .017, c, "m_fosco", 10) for s in (-1, 1)]; a += .15
def janela6(x, z, l, h, y, vidro="9FD8F2", forca=1.2, cort="F2669F", lua=False):
    emite("jv6", vidro, forca); caixa("jn6", (x, y - .01, z), (l, .02, h), vidro, "jv6", .002); [caixa("jn6", (x + a, y - .04, z + b), (c, .06, d), "FFF6E6", "m_fosco", .012) for a, b, c, d in ((0, h / 2, l + .1, .06), (0, -h / 2, l + .1, .06), (-l / 2, 0, .06, h), (l / 2, 0, .06, h), (0, 0, .03, h), (0, 0, l, .03))]
    if lua: emite("lu6", "FFF3C4", 1.8); bola("jn6", (x + l * .22, y - .03, z + h * .2), (.09, .01, .09), "FFF3C4", "lu6", 20)
    for s in (-1, 1): [bola("jc6", (x + s * (l / 2 - .02 + .045 * i), y - .09, z), (.032, .035, h * .60), cort, "m_fosco", 12) for i in range(4)]
    tubo("jc6", [(x - l / 2 - .22, y - .09, z + h * .62), (x + l / 2 + .22, y - .09, z + h * .62)], .018, "E3A93A", "m_brilho", 10)
def planta6(x, y, h=.7, cor="E5533D", folha_=("4FA05A", "77BE5C")): girado("pl6", [(.01, 0), (.11, 0), (.15, .24), (.16, .26), (.13, .26), (.01, .22)], (x, y, 0), cor, "m_brilho", 24); folhas("pl6", (x, y, h * .75), h * .36, 130, .17, list(folha_), .9, int(x * 9) % 7 + 1)
def tapete6(x, y, r, cores): [girado("tp6", [(.001, .012 + .004 * i), (r * k, .012 + .004 * i), (r * k + .01, .004 * i)], (x, y, 0), c, "m_fosco", 48) for i, (k, c) in enumerate(zip((1, .8, .58, .34), cores))]
def lustre6(x, y, z, cor): tubo("ls6", [(x, y, 3.2), (x, y, z)], .008, "33303C", "m_fosco"); girado("ls6", [(.03, z), (.08, z - .02), (.22, z - .18), (.20, z - .18), (.03, z - .06)], (x, y, 0), cor, "m_brilho", 28); bola("ls6", (x, y, z - .15), .06, "FFE9B8", "c_luz", 14)
def teto6(W, y, L, H, cor):                                                  # teto com vigas: aparece na camera, mas nao segura a luz
    for o in [caixa("tt6", (0, y, H + .05), (2 * W + .2, L, .08), cor, "m_fosco", .01)] + [caixa("tt6", (0, y + d, H - .02), (2 * W, .12, .10), "FFF1DC", "m_fosco", .02) for d in np.arange(-L / 2 + .3, L / 2, .9)]: o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
def sala6(P, W=2.3, Y=2.3, H=2.9):                                          # P = dict(par, par2, piso=[2], det, cores)
    B = Balde(); c = P["cores"]
    for i, x in enumerate(np.arange(-W, W, .30)): B.c("m_brilho", (x + .15, (Y - 3.2) / 2, -.03), (.294, Y + 3.2, .06), P["piso"][i % 2])
    B.c("m_fosco", (0, Y + .06, H / 2), (2 * W + .2, .12, H), P["par"]); [B.c("m_fosco", (s * (W + .06), (Y - 1.6) / 2, H / 2), (.12, Y + 1.6, H), P["par"]) for s in (-1, 1)]
    for x in np.arange(-W + .14, W, .28): B.c("m_fosco", (x, Y - .003, 1.85), (.12, .012, H - .9), np.asarray(hx(P["par"])) * 1.14)
    B.c("m_fosco", (0, Y - .02, .40), (2 * W, .05, .80), P["par2"]); B.c("m_brilho", (0, Y - .04, .82), (2 * W, .08, .06), P["det"]); B.c("m_brilho", (0, Y - .04, .07), (2 * W, .06, .14), P["det"])
    for x in np.arange(-W + .25, W, .5): B.c("m_fosco", (x, Y - .05, .44), (.36, .02, .50), np.asarray(hx(P["par2"])) * 1.12)
    for s in (-1, 1): B.c("m_fosco", (s * (W - .02), (Y - 1.6) / 2, .40), (.05, Y + 1.6, .80), P["par2"]); B.c("m_brilho", (s * (W - .04), (Y - 1.6) / 2, .82), (.08, Y + 1.6, .06), P["det"])
    B.solta("sl6"); teto6(W, (Y - 1.6) / 2, Y + 1.6 + .1, H, np.minimum(1, np.asarray(hx(P["par"])) * .55 + .45)); cordao((-W, Y - .12, H - .25), (W, Y - .12, H - .25), .22, 20, .16, c)
def beliche(x, y, cor, col, n=None):
    [caixa("be6", (x + a, y + b, .75), (.07, .07, 1.5), cor, "m_brilho", .025) for a in (-.42, .42) for b in (-.55, .55)]
    for z, k in ((.32, 0), (1.08, 1)): caixa("be6", (x, y, z - .06), (.86, 1.12, .07), cor, "m_brilho", .02); caixa("be6", (x, y, z + .04), (.80, 1.06, .13), "FFF6E6", "m_fosco", .05); caixa("be6", (x, y - .18, z + .09), (.83, .72, .10), col[k], "m_fosco", .045); caixa("be6", (x, y + .40, z + .14), (.52, .22, .11), "FFF6E6", "m_fosco", .05)
    if n: [caixa("be6", (x, y - .60, z), (.24, .03, .17), "FFF6E6", "m_brilho", .03) and letra(str(q), (x, y - .625, z), .15, "E5533D") for z, q in zip((.24, 1.0), n)]
def cozinha6(y=2.2):
    caixa("cz6", (-1.55, y - .33, .85), (.66, .62, 1.70), "FFF1DC", "m_brilho", .08); caixa("cz6", (-1.55, y - .65, 1.18), (.60, .03, .94), "FFFFFF", "m_brilho", .04); caixa("cz6", (-1.55, y - .65, .42), (.60, .03, .52), "FFFFFF", "m_brilho", .04); [caixa("cz6", (-1.32, y - .69, z), (.04, .05, h), "9AA4AE", "m_brilho", .015) for z, h in ((1.1, .4), (.52, .22))]; [caixa("cz6", (-1.68 + .10 * i, y - .67, 1.42 - .13 * (i % 2)), (.07, .012, .06), c, "m_brilho", .01) for i, c in enumerate(("E5533D", "FFC23F", "2F9E8F", "3D6FD6"))]; letra("FIADO SÓ\nAMANHÃ", (-1.60, y - .68, 1.17), .085, "E5533D")
    caixa("cz6", (.35, y - .32, .38), (2.5, .60, .76), "F5A524", "m_brilho", .03); caixa("cz6", (.35, y - .33, .79), (2.56, .66, .06), "FFF6E6", "m_brilho", .02); [caixa("cz6", (-.62 + .5 * i, y - .635, .40), (.44, .03, .58), "FFBE55", "m_brilho", .03) for i in range(5)]; [bola("cz6", (-.46 + .5 * i, y - .67, .58), .025, "FFF6E6", "m_brilho", 12) for i in range(5)]
    caixa("cz6", (1.2, y - .33, .83), (.60, .56, .04), "33303C", "m_brilho", .01); girado("cz6", [(.01, .86), (.15, .86), (.16, 1.05), (.14, 1.05), (.01, 1.02)], (1.12, y - .33, 0), "E5533D", "m_brilho", 26); girado("cz6", [(.01, 1.05), (.16, 1.05), (.10, 1.10), (.02, 1.12), (.02, 1.15), (.01, 1.15)], (1.12, y - .33, 0), "C93F2C", "m_brilho", 26)
    [girado("cz6", [(.01, .82), (.05, .82), (.05, .98), (.02, 1.04), (.02, 1.09), (.01, 1.09)], (-.75 + .13 * i, y - .35, 0), c, "m_brilho", 18) for i, c in enumerate(("2F9E8F", "FFC23F", "F2669F", "3D6FD6", "8E5BD0"))]; [caixa("cz6", (.30 + .62 * i, y - .16, 1.85), (.58, .32, .56), "FFBE55", "m_brilho", .03) for i in range(3)]; [caixa("cz6", (.30 + .62 * i, y - .335, 1.85), (.50, .02, .48), "FFD389", "m_brilho", .03) for i in range(3)]
def relogio6(x, y, z, r=.55, cor="E3A93A"):                                 # relogio gigante; devolve ponteiros
    girado("rl6", [(.01, -.08), (r * 1.14, -.08), (r * 1.18, 0), (r * 1.08, .06), (.01, .06)], (0, 0, 0), cor, "m_brilho", 48); o = bpy.context.collection.objects[-1]; o.rotation_euler = (np.pi / 2, 0, 0); o.location = (x, y, z); bola("rl6", (x, y - .05, z), (r, .03, r), "FFF8E4", "m_brilho", 44)
    [letra(str(i or 12), (x + r * .80 * np.sin(i * np.pi / 6), y - .095, z + r * .80 * np.cos(i * np.pi / 6)), r * .24, "E5533D" if i == 8 else "33303C") for i in range(12)]
    return Move(lambda: caixa("rp6", (0, 0, r * .22), (.055, .02, r * .52), "33303C", "m_brilho", .01)), Move(lambda: caixa("rp6", (0, -.02, r * .33), (.035, .02, r * .76), "E5533D", "m_brilho", .01)), np.array([x, y - .11, z])
def mesa6(x, y, l=1.9, p=.8, h=.55, pano="E5533D"):
    caixa("ms6", (x, y, h), (l, p, .06), "C98B55", "m_brilho", .02); caixa("ms6", (x, y, h + .035), (l * .96, p * .94, .02), "FFF6E6", "m_fosco", .008); [caixa("ms6", (x - l / 2 + .16 + .22 * i, y, h + .047), (.10, p * .94, .006), pano, "m_fosco", .002) for i in range(int(l / .22) - 1)]; [tubo("ms6", [(x + a * (l / 2 - .1), y + b * (p / 2 - .1), 0), (x + a * (l / 2 - .1), y + b * (p / 2 - .1), h)], .035, "8A5B3C", "m_brilho") for a in (-1, 1) for b in (-1, 1)]
def quintal6(P, varal=True):
    B = Balde(); r = np.random.default_rng(4); ceu_g((.0, P["ceu"][0]), (.50, P["ceu"][0]), (.66, P["ceu"][1]), (1., P["ceu"][1])); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = P.get("amb", 1.); bpy.context.scene.view_settings.exposure = 0.
    caixa("qt6", (0, 2, -.06), (14, 14, .10), P["grama"][0], "m_fosco", .001); folhas("qg6", (0, .6, -.02), 3.2, 1500, .10, P["grama"], .015, 2); [B.c("m_fosco", (.02 * (-1) ** i, -2.4 + .52 * i, 0), (.74, .44, .05), "F0D9BC") for i in range(9)]
    X, Y, L, H = 0, 2.6, 4.2, 2.5; B.c("m_fosco", (X, Y + .8, H / 2), (L, 1.6, H), P["casa"]); [B.c("m_fosco", (X, Y - .01, z), (L, .03, .03), np.asarray(hx(P["casa"])) * .86) for z in np.arange(.3, H, .24)]; [B.c("m_brilho", (X, Y - .25 + .24 * j, H + .52 - .0 - .11 * (4 - j)), (L + .5, .32, .13), np.asarray(hx(P["telha"])) * (.92 + .12 * (j % 2))) for j in range(5)]
    B.c("m_brilho", (0, Y - .04, .86), (.86, .10, 1.72), P["det"]); B.c("m_brilho", (0, Y - .08, .82), (.70, .08, 1.60), P["porta"]); B.c("m_brilho", (.24, Y - .14, .82), (.06, .06, .06), "E3A93A"); [B.c("m_fosco", (0, Y - .35 - .22 * i, .09 - .05 * i), (1.3 + .2 * i, .28, .12), "E8CDAE") for i in range(2)]
    for s in (-1, 1): B.c("m_brilho", (s * 1.35, Y - .04, 1.25), (.92, .08, .86), P["det"]); B.c("c_luz2", (s * 1.35, Y - .07, 1.25), (.78, .06, .72), "FFE2A0"); B.c("m_brilho", (s * 1.35, Y - .11, 1.25), (.04, .04, .74), P["det"]); B.c("m_brilho", (s * 1.35, Y - .11, 1.25), (.80, .04, .04), P["det"]); B.c("m_fosco", (s * 1.35, Y - .16, .74), (.95, .24, .18), "B4653C")
    for s in (-1, 1): folhas("qf6", (s * 1.35, Y - .18, .90), .40, 110, .13, ["FF6FA8", "FFD23F", "5FB548", "E5533D"], .35, 3 + s)
    for x in np.arange(-5, 5.1, .26):
        if abs(x) > 2.2: B.c("m_brilho", (x, Y - .3, .36), (.17, .05, .72), "FFF6E6")
    for s in (-1, 1): [B.c("m_brilho", (s * 2.7, y, .36), (.05, .17, .72), "FFF6E6") for y in np.arange(-1.5, 2.3, .26)]; [B.c("m_brilho", (s * 2.7, .4, z), (.04, 3.9, .07), "FFF6E6") for z in (.2, .55)]
    B.solta("qt6"); [(tubo("qa6", [(x, y, 0), (x, y, 1.2)], .10, "8A5B3C", "m_fosco"), folhas("qa6", (x, y, 1.75), .75, 380, .19, P["copa"], .9, i + 1), bola("qa6", (x, y, 1.75), .55, P["copa"][0], "m_fosco", 20)) for i, (x, y) in enumerate(((-3.4, 1.4), (3.5, 1.0), (-3.6, 4.5), (3.4, 4.6)))]
    [planta6(x, y, .55, c) for x, y, c in ((-.75, 2.05, "3D6FD6"), (.75, 2.05, "E5533D"), (-2.2, .6, "FFC23F"), (2.25, -.1, "F2669F"))]; cs = cordao((-2.8, 1.9, 2.3), (2.8, 1.9, 2.3), .25, 16, .12, P["luz"], lamp=False)
    if varal:
        tubo("va6", [(-2.6, 1.55, 1.62), (0, 1.55, 1.50), (2.6, 1.55, 1.62)], .010, "FFF6E6", "m_fosco")
        for i, x in enumerate((-2.2, -1.7, -1.2, 1.2, 1.7, 2.2)): o = [caixa("vp6", (x, 1.55, 1.36), (.24, .05, .27), "FFFFFF", "blusa", .02), caixa("vp6", (x - .16, 1.55, 1.41), (.10, .05, .12), "FFFFFF", "blusa", .02), caixa("vp6", (x + .16, 1.55, 1.41), (.10, .05, .12), "FFFFFF", "blusa", .02)]; [alfa0(q) for q in o]
def alfa0(o): me = o.data; c = np.empty(len(me.vertices) * 4, np.float32); me.attributes["cor"].data.foreach_get("color", c); c[3::4] = 0; me.attributes["cor"].data.foreach_set("color", c)
def barraca6(x, y, cor, frutas, placa, giro=0):
    a0 = set(bpy.data.objects); caixa("bq6", (0, 0, .36), (1.2, .55, .66), cor, "m_fosco", .03); [caixa("bq6", (-.4 + .4 * i, -.14, .73), (.37, .40, .12), "C98B55", "m_fosco", .02) for i in range(3)]; [bola("bq6", (-.4 + .4 * i + .10 * (j % 3 - 1), -.24 + .10 * (j // 3), .82), .058, frutas[i % len(frutas)], "m_brilho", 14) for i in range(3) for j in range(9)]
    [tubo("bq6", [(s * .56, .20, 0), (s * .56, .20, 1.75)], .025, "FFF6E6", "m_brilho") for s in (-1, 1)]; [caixa("bq6", (-.6 + .15 * i + .075, -.10, 1.70), (.148, .80, .05), cor if i % 2 else "FFF6E6", "m_fosco", .02) for i in range(8)]; caixa("bq6", (0, -.30, .40), (.90, .02, .26), "FFF6E6", "m_brilho", .02); letra(placa, (0, -.32, .40), .15, "33303C", .82)
    bpy.context.view_layer.update(); g = np.radians(giro)
    for o in set(bpy.data.objects) - a0: v = np.array(o.location); o.location = (v[0] * np.cos(g) - v[1] * np.sin(g) + x, v[0] * np.sin(g) + v[1] * np.cos(g) + y, v[2] - .0); o.rotation_euler[2] += g
