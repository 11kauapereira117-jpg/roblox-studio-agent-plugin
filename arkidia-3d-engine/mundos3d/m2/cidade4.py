"""CIDADE 4: rua inteira de dia, montada por receita, para cada episodio ter um mundo novo. Avenida no eixo y (fundo em +y), calcadas em x = +-(3.0 a 4.9), predios de frente para a rua.
cidade(tema="dia", sem=1, lojas=[...], monumento=fn) -> objeto com vive(t). Trocar SEMPRE tema, sem, lojas e monumento de um episodio para o outro. Tudo o que e parado vira poucas malhas grandes (rapido)."""
from vivos3 import *; from arraial2 import cordao
TEMAS = {   # parede, detalhe, toldo, copa, asfalto, calcada, ceu (baixo, alto), sol (cor, forca, direcao), luz do ceu
 "dia": dict(par=["F6C9B8", "BFE3D6", "FFE3A8", "C9D6F2", "F4B9A7", "E9E2F5", "FFF1DC"], det="FFFFFF", tol=["E4483E", "18A999", "3D6FD6", "FF8A1F", "8E5BD0"], copa=["5FB548", "7CC957", "4A9E45"], asf="8E94A3", cal=["E4E0D8", "D8D4CC", "EDE9E1"], ceu=("E6F4FB", "6DBBF3"), sol=("FFF0D6", 3.5, (-3.4, -4.2, 5.6)), amb=1.25),
 "tarde": dict(par=["F2A65A", "E8735C", "FFD58A", "C98BB9", "F7C59F", "8FB8C9"], det="FFF4E0", tol=["7A2E5D", "E4483E", "2E9E8F", "FFC928"], copa=["A9A63C", "D98A2C", "7F9E3C"], asf="8A7F92", cal=["E8CFB8", "DCC1AA", "F0DAC4"], ceu=("FFD9A0", "7A8FD8"), sol=("FFC489", 3.9, (-5.2, -3.4, 2.9)), amb=.85),
 "praia": dict(par=["FFFFFF", "9FE3E0", "FFE9B0", "FFB7A8", "B8E0FF"], det="2F8FC4", tol=["FF6F59", "18A999", "FFC928"], copa=["3FA65A", "68C06A"], asf="C9B08A", cal=["F3E3BF", "EAD7AE", "F9ECD0"], ceu=("CFF3F5", "2D9BE0"), sol=("FFF4DC", 3.7, (3.6, -4.0, 6.0)), amb=1.05),
 "noite": dict(par=["5B5FA8", "8A5BA6", "3E6E9E", "B0608A", "4F7F8F"], det="E9DDF8", tol=["FF5C8A", "FFC928", "3FD0C0"], copa=["2F7A6B", "3F8F6A"], asf="3A3F58", cal=["7C7FA6", "7175A0", "888BB2"], ceu=("7A5BB8", "1B2A6B"), sol=("9FB8FF", 1.7, (3.0, -3.5, 5.0)), amb=.75)}
LOJAS = dict(padaria="PÃO QUENTINHO", sorvete="GELADIN", barbeiro="CORTA MAL", mercado="MERCADIM", flores="FLOR DO DIA", pet="PATINHAS", livros="LÊ PRA MIM", conserto="ARRUMA TUDO", suco="SUCO DO ZÉ", brinquedo="BRINCADEIRA")
def liso(n, r=.62, esp=.35, emi=0.):                                         # material barato (sem sombra de canto calculada): a cor vem da malha
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; a = no_(t, "ShaderNodeAttribute", attribute_name="cor"); t.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = r; b.inputs["Specular IOR Level"].default_value = esp
    if emi: t.links.new(a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emi
    MAT[n] = m; return m
def clone(obs, onde, giro=0, esc=1.):                                        # repete um objeto sem gastar memoria
    for o in obs: c = bpy.data.objects.new(o.name, o.data); bpy.context.collection.objects.link(c); c.location = onde; c.rotation_euler = (0, 0, np.radians(giro)); c.scale = (esc,) * 3 if np.isscalar(esc) else esc
def feito(fn): a = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in a]
class Balde:                                                                 # junta caixas por material e solta numa malha so
    def __init__(s): s.L = {}
    def c(s, mat, c, t, cor, g=0): s.L.setdefault(mat, []).append((np.asarray(c, float), np.asarray(t, float), cor if not isinstance(cor, str) else hx(cor), g))
    def solta(s, n): [caixas(f"{n}_{m}", L, m, b) for m, L in s.L.items() for b in [.07]]
def ceu_dia(baixo, alto, forca, nuvens=16, sem=1, cor="FFFFFF"):
    ceu_g((.0, baixo), (.50, baixo), (.60, alto), (1., alto)); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = forca
    r = np.random.default_rng(sem); liso("nuv", 1., 0, .55)
    for k in range(nuvens):
        x, y, z = (k * 7 % nuvens - nuvens / 2 + r.uniform(-.3, .3)) * 7, r.uniform(62, 80), r.uniform(14, 66); [bola("nuv", (x + r.normal() * 4.2, y + r.normal(), z + abs(r.normal()) * 1.3), (r.uniform(2.2, 4.2), 1.6, r.uniform(1.2, 2.3)), cor, "nuv", 18) for _ in range(7)]
def arvore(cores, sem=1, h=2.3):                                             # copa em tufos cheios de folha
    r = np.random.default_rng(sem); tubo("arv", [(0, 0, 0), (.03, .02, h * .35), (-.02, 0, h * .62)], [.10, .065], "8A5B3C", "c_fosco", 10, 12); [tubo("arv", [(0, 0, h * .45), (.32 * np.cos(a), .32 * np.sin(a), h * .68)], [.05, .025], "8A5B3C", "c_fosco", 8, 6) for a in (.4, 2.6, 4.6)]
    P = [(0, 0, h * .92, .50)] + [(.40 * np.cos(a), .40 * np.sin(a), h * (.74 + .07 * (i % 2)), .36) for i, a in enumerate(np.arange(0, 6.2, 1.05))] + [(.1, -.05, h * 1.10, .34)]
    for i, (x, y, z, q) in enumerate(P):
        v, f = loft(np.c_[np.zeros(11), np.zeros(11), -q * .85 * np.cos(np.linspace(.05, 3.09, 11))], q * np.sin(np.linspace(.05, 3.09, 11)), q * np.sin(np.linspace(.05, 3.09, 11)), (np.array([1., 0, 0]), np.array([0, 1., 0])), 18, 2); objeto("arvc", v * (1 + .05 * np.sin(v[:, :1] * 21 + i) * np.cos(v[:, 2:] * 17)) + [x, y, z], f, MAT["c_fosco"], np.asarray(hx(cores[i % len(cores)])) * .8)
    folhas("arvf", (0, 0, h * .90), .74, 620, .15, cores, .72, sem)
def carro(cor="E4483E", olho=False):                                         # carrinho redondo, frente para -y, 1,9 m
    caixa("car", (0, 0, .30), (.86, 1.86, .30), cor, "c_brilho", .12, 0, 5); caixa("car", (0, .10, .60), (.74, 1.02, .40), cor, "c_brilho", .16, 0, 6); caixa("carv", (0, -.40, .62), (.60, .06, .25), "2A3A4E", "c_brilho", .03); [caixa("carv", (s * .365, .12, .63), (.03, .74, .22), "2A3A4E", "c_brilho", .02) for s in (-1, 1)]; caixa("carp", (0, -.94, .22), (.88, .08, .09), "E9EDF2", "c_brilho", .03); caixa("carp", (0, .94, .22), (.88, .08, .09), "E9EDF2", "c_brilho", .03)
    for s in (-1, 1):
        bola("carf", (s * .30, -.93, .37), (.085, .05, .085), "FFF7D6", "c_brilho", 18); bola("carl", (s * .32, .93, .36), (.06, .03, .06), "D8322C", "c_brilho", 14)
        for y in (-.56, .58): v, f = loft(np.array([[s * .33, y, .19], [s * .35, y, .19], [s * .45, y, .19], [s * .47, y, .19]]), np.array([.15, .19, .19, .16]), np.array([.15, .19, .19, .16]), (np.array([0, 1., 0]), np.array([0, 0, 1.])), 26, 2); objeto("carr", v, f, MAT["c_fosco"], hx("23252B")); bola("carc", (s * .465, y, .19), (.02, .09, .09), "E9EDF2", "c_brilho", 14)
def poste(cor="2F4A46"):
    tubo("pos", [(0, 0, 0), (0, 0, .25), (0, 0, 2.5)], [.075, .035], cor, "c_brilho", 12, 14); tubo("pos", [(-.42, 0, 2.38), (-.2, 0, 2.60), (0, 0, 2.5), (.2, 0, 2.60), (.42, 0, 2.38)], .022, cor, "c_brilho", 8, 24)
    for s in (-1, 1): bola("posl", (s * .42, 0, 2.28), .11, "FFF3CF", "c_luz", 16); caixa("pos", (s * .42, 0, 2.40), (.16, .16, .04), cor, "c_brilho", .015)
def orelhao():
    tubo("ore", [(0, 0, 0), (0, 0, 1.3)], .04, "4A5568", "c_brilho", 10, 6); a = np.linspace(.25, np.pi - .02, 12); v, f = loft(np.c_[a * 0, a * 0, 1.02 - .42 * np.cos(a)], .33 * np.sin(a), .30 * np.sin(a), (np.array([1., 0, 0]), np.array([0, 1., 0])), 26, 2, False); v[:, 1] = np.where(v[:, 1] < -.12, -.12 - (v[:, 1] + .12) * .15, v[:, 1]); objeto("ore", v, f, MAT["c_brilho"], hx("1F7FD0")); caixa("ore", (0, -.10, 1.0), (.17, .10, .26), "2B2F3A", "c_brilho", .02); [caixa("ore", (-.04 + .04 * i, -.155, .95 + .05 * j), (.025, .01, .03), "DDE3EA", "c_brilho", .004) for i in range(3) for j in range(3)]
def banco(): [caixa("ban", (0, y, .30), (.95, .07, .035), "B9713F", "c_fosco", .01) for y in (-.10, 0, .10)]; [caixa("ban", (0, .17, z), (.95, .03, .07), "B9713F", "c_fosco", .01) for z in (.44, .55)]; [caixa("ban", (s * .38, .03, .15), (.05, .30, .30), "39424E", "c_brilho", .015) for s in (-1, 1)]
def lixeira(cor="18A999"): girado("lix", [(.01, 0), (.13, 0), (.15, .42), (.165, .44), (.15, .50), (.01, .54)], (0, 0, 0), cor, "c_brilho", 22); caixa("lixb", (0, -.145, .43), (.16, .03, .06), "20262E", "c_fosco", .01)
def prefeitura(y=30., cor="F7F2E8", det="E3A93A", telha="C9563C"):           # monumento padrao: predio com colunas e torre de relogio
    caixa("pf", (0, y + 1.6, 1.7), (8.6, 3.0, 3.4), cor, "c_fosco", .05); [caixa("pf", (0, y - .3 - .22 * i, .30 - .10 * i), (5.2 + .5 * i, .5, .12), "E6E0D4", "c_fosco", .02) for i in range(3)]; caixa("pf", (0, y - .1, 3.32), (5.0, .8, .28), det, "c_fosco", .04)
    objeto("pft", np.array([(-2.7, y - .5, 3.46), (2.7, y - .5, 3.46), (0, y - .5, 4.6), (-2.7, y + .4, 3.46), (2.7, y + .4, 3.46), (0, y + .4, 4.6)]), [(0, 1, 2, 2), (3, 5, 4, 4), (0, 2, 5, 3), (1, 4, 5, 2)], MAT["c_fosco"], hx(telha), liso=False)
    for x in (-2.1, -1.2, 1.2, 2.1): girado("pfc", [(.01, .36), (.24, .36), (.24, .46), (.17, .52), (.15, 2.98), (.22, 3.06), (.24, 3.18), (.01, 3.18)], (x, y - .2, 0), "FFFFFF", "c_fosco", 24)
    caixa("pfp", (0, y + .06, 1.4), (1.3, .1, 2.1), "8A4B2C", "c_fosco", .03); [caixa("pfj", (s * (3.0 + .95 * k), y + .06, z), (.55, .08, .85), "6FA8C9", "c_brilho", .02) for s in (-1, 1) for k in range(2) for z in (1.1, 2.5)]
    caixa("pft", (0, y + 1.4, 5.5), (2.0, 1.8, 4.6), cor, "c_fosco", .05); [caixa("pft", (0, y + 1.4, z), (2.25, 2.05, .20), det, "c_fosco", .04) for z in (4.2, 7.0)]; girado("pfg", [(.01, 9.1), (.06, 8.9), (1.35, 7.1), (1.42, 7.0), (.01, 7.0)], (0, y + 1.4, 0), telha, "c_fosco", 4)
    girado("pfr", [(.01, -.06), (.72, -.06), (.80, 0), (.72, .05), (.01, .05)], (0, 0, 0), det, "c_brilho", 40); o = bpy.context.collection.objects[-1]; o.rotation_euler = (np.pi / 2, 0, 0); o.location = (0, y + .46, 5.75); bola("pfm", (0, y + .43, 5.75), (.68, .06, .68), "FFFDF4", "c_luz2", 40)
    [caixa("pfn", (.55 * np.sin(a), y + .35, 5.75 + .55 * np.cos(a)), (.05, .03, .10), "2B2F3A", "c_fosco", .005) for a in np.arange(0, 6.2, np.pi / 6)]; tubo("pfn", [(0, y + .34, 5.75), (.22, y + .34, 6.02)], .035, "2B2F3A", "c_fosco", 8, 4); tubo("pfn", [(0, y + .33, 5.75), (-.10, y + .33, 6.24)], .025, "2B2F3A", "c_fosco", 8, 4)
class Cidade: pass
def cidade(tema="dia", sem=1, lojas=("padaria", "sorvete", "barbeiro", "mercado", "flores", "pet", "conserto", "suco"), monumento=prefeitura, fim=30., carros=True, quadros=(("caramelo", -1, 5.2), ("sextou", 1, 9.4))):
    T = TEMAS[tema] if isinstance(tema, str) else tema; r = np.random.default_rng(sem); mats(); C = Cidade(); C.tema = T
    for n, a, b, e in (("c_fosco", .78, .25, 0), ("c_brilho", .28, .5, 0), ("c_luz", .6, .2, 1.6), ("c_luz2", .6, .2, .5), ("c_vidro", .12, .8, .18)): liso(n, a, b, e)
    bpy.context.scene.view_settings.exposure = T.get("expo", -.06)
    ceu_dia(*T["ceu"], T["amb"], 16, sem); C.sol = luz("SUN", T["sol"][2], (0, 0, 0), T["sol"][1], T["sol"][0], .035); B = Balde()
    # chao: asfalto com faixas, guias, calcada em placas, canteiro
    caixa("asf", (0, fim / 2 - 3, -.10), (6.0, fim + 14, .06), T["asf"], "c_fosco", .001); caixa("gra", (0, fim / 2 + 12, -.16), (90, fim + 70, .06), T["copa"][1], "c_fosco", .001); [B.c("c_fosco", (0, y, -.068), (.12, .95, .012), "F4D35E") for y in np.arange(-7, fim - 2, 1.9) if not 2.0 < y < 3.9]
    for i in range(9): B.c("c_fosco", (-2.6 + .65 * i, 3.0, -.067), (.38, 1.25, .012), "F2F0EA")
    for s in (-1, 1):
        for y in np.arange(-8, fim, .62):
            for j in range(3): B.c("c_fosco", (s * (3.38 + .60 * j), y, -.02), (.585, .605, .08), np.asarray(hx(T["cal"][r.integers(3)])) * r.uniform(.95, 1.04))
            B.c("c_fosco", (s * 3.04, y, -.02), (.10, .60, .11), "C4C0B8")
        for y in np.arange(-6.5, fim - 1, 3.1): B.c("c_fosco", (s * 4.62, y + .6, .06), (.42, 1.1, .16), "A9704A"); folhas("flo", (s * 4.62, y + .6, .20), .30, 150, .11, [T["copa"][0], T["copa"][1], ["FF6FA8", "FFD23F", "FF7A59"][int(r.integers(3))]], .55, int(r.integers(99)))
    # predios
    def frente(s, y0, L, h, cor, loja, sem_):
        q = np.random.default_rng(sem_); X_ = s * 4.95; det = T["det"]; W = lambda u, d, z: (X_ - s * d, y0 + u, z); b = lambda m, u, d, z, a, e, k, c: B.c(m, W(u, d, z), (e, a, k), c)      # u ao longo da rua, d para fora da parede
        c0 = np.asarray(hx(cor)); B.c("c_fosco", (X_ + s * 1.6, y0 + L / 2, h / 2), (3.2, L - .04, h), c0); b("c_fosco", L / 2, .06, .14, L - .02, .14, .30, c0 * .62); b("c_fosco", L / 2, .05, 2.02, L, .16, .12, det); b("c_fosco", L / 2, .10, h - .06, L + .06, .28, .20, det); b("c_fosco", L / 2, .05, h - .30, L, .12, .06, c0 * .8); [b("c_fosco", u, .03, h / 2, .16, .10, h, det) for u in (.09, L - .09)]
        for k in np.arange(.55, h - .4, .24 if sem_ % 3 else .9): b("c_fosco", L / 2, .008, k, L - .3, .02, .018, c0 * .88)       # frisos da parede
        for z in np.arange(2.75, h - .5, 1.25):                                # janelas de cima com vidro, veneziana e flor
            for u in np.linspace(.62, L - .62, max(1, int(L / 1.15))):
                ab = q.uniform() < .55; f = hx(T["tol"][q.integers(len(T["tol"]))]) if sem_ % 2 else np.asarray(hx("4E7F86")); b("c_vidro", u, .015, z, .50, .04, .74, ["9CC9E0", "FFE2A0", "86B9D8"][q.integers(3)]); [b("c_fosco", u + a, .05, z + c, w, .07, k, det) for a, c, w, k in ((-.27, 0, .05, .82), (.27, 0, .05, .82), (0, .40, .62, .06), (0, 0, .035, .74), (0, .06, .5, .03))]; b("c_fosco", u, .10, z - .42, .72, .20, .06, det)
                [b("c_fosco", u + a * .41, .04, z, .20, .05, .76, f) for a in (-1, 1)]; [b("c_fosco", u + a * .41, .07, z - .32 + .08 * k, .17, .02, .035, np.asarray(f) * 1.12) for a in (-1, 1) for k in range(9)]
                if ab: b("c_fosco", u, .20, z - .34, .56, .16, .12, "B4653C"); [b("c_fosco", u + a, .20, z - .24 + .03 * (i % 2), .10, .13, .11, ["FF6FA8", "FFD23F", "5FB548", "E4483E", "5FB548"][(i + sem_) % 5]) for i, a in enumerate((-.22, -.11, 0, .11, .22))]
        if q.uniform() < .8: u = q.uniform(.6, L - .6); b("c_fosco", u, .16, 2.28, .46, .28, .26, "E9EDF0"); [b("c_fosco", u - .16 + .05 * k, .31, 2.28, .02, .02, .19, "9AA4AE") for k in range(7)]        # ar condicionado
        if loja:                                                              # vitrine cheia, toldo listrado, letreiro
            pv = L * .60; b("c_fosco", .30 + pv / 2, .02, 1.02, pv + .10, .10, 1.34, det); b("c_luz2", .30 + pv / 2, .045, 1.02, pv, .08, 1.22, "FFEFCB")
            for j, z in enumerate((.52, .86, 1.20)):
                b("c_fosco", .30 + pv / 2, .10, z - .08, pv - .04, .09, .03, "B9713F")
                for u in np.arange(.40, .22 + pv, .115): k = q.uniform(.09, .19); b("c_brilho", u, .11, z - .06 + k / 2, .085, .07, k, ["E4483E", "FFC928", "18A999", "FF8A1F", "8E5BD0", "FFFFFF", "F06A98", "3D6FD6"][q.integers(8)])
            pu = .30 + pv + (L - .30 - pv) / 2; b("c_fosco", pu, .03, .92, .74, .08, 1.70, det); b("c_fosco", pu, .06, .90, .60, .08, 1.62, T["tol"][sem_ % len(T["tol"])]); b("c_vidro", pu, .09, 1.18, .42, .06, .72, "9CC9E0"); b("c_brilho", pu - .22, .13, .84, .04, .06, .16, "E3A93A"); b("c_fosco", pu, .20, .03, .70, .30, .05, "8A5B3C")
            ct = T["tol"][(sem_ + 1) % len(T["tol"])]; n = int(L / .22); [B.c("c_fosco", W(.05 + (L - .1) * (k + .5) / n, .08 + .13 * j + .06, 1.93 - .07 * j), ((.15), (L - .1) / n * .99, .05), ct if k % 2 else "FFFFFF") for k in range(n) for j in range(5)]; [B.c("c_fosco", W(.05 + (L - .1) * (k + .5) / n, .76, 1.56), (.03, (L - .1) / n * .96, .13), ct if k % 2 else "FFFFFF") for k in range(n)]
            b("c_brilho", L / 2, .12, 2.30, L * .78, .10, .38, T["tol"][(sem_ + 2) % len(T["tol"])]); b("c_brilho", L / 2, .15, 2.30, L * .74, .08, .32, "FFF8E8"); texto("let", LOJAS.get(loja, loja), W(L / 2, .20, 2.30), .235, "33303C"); o = bpy.context.collection.objects[-1]; o.rotation_euler = (np.pi / 2, 0, -s * np.pi / 2); w = max(.01, o.dimensions.x); bpy.context.view_layer.update(); w = o.dimensions.x; k = min(1, L * .68 / max(w, .01)); o.scale = (k, k, 1)
        else: b("c_fosco", L * .3, .05, .95, .80, .08, 1.75, det); b("c_fosco", L * .3, .08, .92, .64, .08, 1.65, T["tol"][sem_ % len(T["tol"])]); b("c_vidro", L * .72, .03, 1.15, .80, .05, .85, "9CC9E0"); [b("c_fosco", L * .72 + a, .06, 1.15 + c, w, .06, k, det) for a, c, w, k in ((-.42, 0, .06, .95), (.42, 0, .06, .95), (0, .45, .9, .06), (0, -.45, 1.0, .06), (0, 0, .04, .85))]
        if q.uniform() < .6:                                                  # telhado de telha ou caixa d'agua azul
            [B.c("c_fosco", (X_ + s * (.2 + .30 * j), y0 + L / 2, h + .06 + .11 * j), (.34, L + .10, .13), np.asarray(hx("C9563C")) * (.9 + .12 * (j % 2))) for j in range(6)]
        else: girado("cxd", [(.01, 0), (.42, 0), (.50, .60), (.53, .62), (.46, .74), (.01, .80)], (X_ + s * 1.3, y0 + L * .5, h + .1), "2F7FD0", "c_brilho", 24); tubo("ant", [(X_ + s * .5, y0 + L * .2, h), (X_ + s * .5, y0 + L * .2, h + 1.0)], .02, "8A929C", "c_brilho", 6, 4); [tubo("ant", [(X_ + s * .5, y0 + L * .2 - .3, h + z), (X_ + s * .5, y0 + L * .2 + .3, h + z)], .012, "8A929C", "c_brilho", 6, 4) for z in (.7, .85, .98)]
    i = 0
    for s in (-1, 1):
        y = -7.0; n = 0
        while y < fim - 2.5: L = float(r.uniform(2.9, 4.0)); h = float(r.choice([3.4, 4.6, 5.8])); frente(s, y, L, h, T["par"][(n * 2 + (s > 0) * 3 + sem) % len(T["par"])], lojas[i % len(lojas)] if n % 3 != 2 else None, sem * 31 + i); y += L; n += 1; i += n % 3 != 0
    B.solta("cid")
    # fundo: segunda fileira, morro e arvores
    F = Balde(); [F.c("c_fosco", (x, y, z / 2), (w, 2.4, z), np.asarray(hx(T["par"][int(r.integers(len(T["par"])))])) * .92) for x, y, w, z in [(r.uniform(5.5, 34) * k, fim + r.uniform(3, 16), r.uniform(2, 4), r.uniform(4, 10)) for k in (-1, 1) for _ in range(16)]]
    [F.c("c_vidro", (c[0] + a, c[1] - 1.22, q), (.42, .04, .55), "9CC9E0") for c, t_, *_ in list(F.L["c_fosco"]) for a in np.arange(-t_[0] / 2 + .5, t_[0] / 2 - .3, .8) for q in np.arange(1, t_[2] - .5, 1.1)]; F.solta("fun"); monte("mor", -20, fim + 38, -2, 34, 13, T["copa"][2], T["copa"][1], sem); monte("mor", 24, fim + 42, -2, 36, 16, T["copa"][2], T["copa"][1], sem + 1)
    M = [feito(lambda k=k: arvore(T["copa"], sem + k, 2.2 + .3 * k)) for k in range(2)]; [setattr(o, "hide_render", True) for L in M for o in L]; C.modelo = M
    for k, (s, y) in enumerate([(s, y) for s in (-1, 1) for y in np.arange(-5.2, fim - 1, 4.4)]): clone(M[k % 2], (s * 3.42, y + (s > 0) * 1.4, 0), r.uniform(0, 360), r.uniform(.85, 1.12))
    for k in range(14): clone(M[k % 2], (r.uniform(6, 30) * (1 if k % 2 else -1), fim + r.uniform(-1, 3), 0), 40 * k, r.uniform(1.3, 1.9))
    for fn, L in ((poste, [(s * 3.30, y, 0, 90) for s in (-1, 1) for y in np.arange(-3.0, fim - 2, 6.2)]), (banco, [(-4.30, 1.7, 0, 90), (4.30, 6.4, 0, -90), (-4.30, 11.5, 0, 90)]), (lixeira, [(-3.45, .6, 0, 90), (3.45, 8.2, 0, -90), (3.45, -1.4, 0, -90)]), (orelhao, [(3.5, 3.9, 0, -90)])):
        O = feito(fn); [clone(O, p[:3], p[3]) for p in L]; [setattr(o, "hide_render", True) for o in O]
    if carros: [clone(CR, (x, y, -.07), g) for c, P in (("F2B632", [(-2.45, 7.4, 0), (2.45, 14.5, 180)]), ("3D9BD6", [(2.45, 10.6, 180), (-2.45, 17, 0)])) for CR in [feito(lambda: carro(c))] for x, y, g in P + [] if not [setattr(o, "hide_render", True) for o in CR]]
    for n, s, y in quadros: quadro_(n, s * 4.86, y, 1.30, .74, giro=-s * 90)
    monumento(fim); cs = [cordao((-4.8, y, z), (4.8, y, z), .55, 18, .20, T["tol"] + ["FFFFFF"]) for y, z in ((4.6, 4.1), (10.2, 4.4), (16.5, 4.6), (23, 4.8))]
    def vive(t):
        for k, (ob, V, F_, C_, tam) in enumerate(cs): W = V.copy(); W[:, 1] += tam * .55 * np.sin(t * 4.2 + V[:, 0] * 1.9 + k) * np.tile([0, 0, 1., .8, 1.], len(V) // 5); encha(ob, W, F_, C_)
    C.vive = vive; return C
