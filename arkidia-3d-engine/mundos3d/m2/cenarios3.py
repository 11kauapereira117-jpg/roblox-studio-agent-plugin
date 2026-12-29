"""CENARIOS 3 (prontos, sem historia): cada funcao monta o lugar; bonecos e cameras ficam na cena. Coordenadas: Teo em (0,0), camera em y negativo."""
from pecas3 import *
def esconde(ms=(), ats=()):
    if E2.ADIANTE[0]: return
    for m in ms:
        for o, _ in m.L: o.hide_render = True
    for a in ats: some(a)
def plano(F, t):                                                             # indice do plano e andamento 0..1
    f = t * 24 + 1e-4; i = max(k for k, x in enumerate(F[:-1]) if f >= x or k == 0); return F[i], min(1, max(0, (f - F[i]) / (F[i + 1] - F[i])))
def poe(at, p, t, d=(0, 0, 0), fn=None):
    q, c = p.pose(t); ar(q, d); fn and fn(q); at.corta = None; at.poe(q, c)
def pernas(q, t, o, v=26, a=.16, h=.10):                                     # pernas correndo no ar, sem sair do lugar
    for l, s in (("E", 0), ("D", np.pi)): z = np.asarray(q["pe" + l][0], float); q["pe" + l][0] = z + [0, a * sn(v * t + s), h * max(0, np.cos(v * t + s))]; q["pe" + l][2] = 30 * sn(v * t + s)
def corpo_(q, b=0, p=0): q["bacia"] = np.asarray(q["bacia"], float) + [b, 0, 0]; q["peito"] = np.asarray(q["peito"], float) + [p, 0, 0]
def cr(at, d): return at.c.T["cabeca"] + at.c.R["cabeca"] @ np.asarray(d, float)
def chuva(n=34, sem=1, X=(-2.4, 2.4), Y=(-2.4, 1.6), topo=4.6, vel=1.5):
    r = np.random.default_rng(sem); M = [Move(boletinho) for _ in range(n)]; P = np.c_[r.uniform(*X, n), r.uniform(*Y, n), r.uniform(0, topo, n)]; F = r.uniform(0, 6, (n, 3))
    def vive(t, ch=0.):
        for m, p, f in zip(M, P, F): z = (p[2] - vel * t) % topo; m.poe((p[0] + .22 * sn(t * 2.6 + f[0]), p[1] + .15 * sn(t * 2.1 + f[1]), ch + z), RZ_(60 * f[2] + 40 * sn(t * 2 + f[1])) @ RX_(55 * sn(t * 3.1 + f[0])) @ RY_(30 * sn(t * 2.3 + f[2])))
    return M, vive
def ventos(n=12, sem=3, cor="FFFFFF"): r = np.random.default_rng(sem); emite("vto", cor, 1.2); return [Move(lambda: tubo("vt", [(-.5, 0, 0), (.5, 0, 0)], [.002, .010], cor, "vto", 6, 8)) for _ in range(n)], r.uniform(-1, 1, (n, 4))
def sopra(V, t, o, L=(4, 2.4, 2.2), vel=9):                                 # riscos de vento passando para -x em volta de o
    for m, r in zip(*V): x = ((r[0] * 4 - vel * t) % (2 * L[0])) - L[0]; m.poe(np.asarray(o) + [x, abs(r[1]) * L[1] + .5, r[2] * L[2]], np.diag([.8 + .5 * r[3], 1, 1]))
def suor(n=5): return [Move(lambda: bola("su", (0, 0, 0), (.016, .016, .026), "9FE3FF", "plastico", 12)) for _ in range(n)]
def sua_(S, t, at, e=1.):
    for i, m in enumerate(S): k = (t * 1.6 + i / len(S)) % 1; s = 1 if i % 2 else -1; m.poe(cr(at, (s * (.15 + .16 * k), -.10, .24 + .16 * k - .30 * k * k)), np.eye(3) * e * (1.3 - .6 * k))
def beco(furo=True):
    mats(); ceu_g(*AZUL); emite("lampq", "FFD9A0", 5); luz("SUN", (-2.2, -3.2, 5.2), (0, 0, 0), 4.0, "FFE2B4", .03); luz("AREA", (.6, -2.6, 2.6), (0, 1.6, .9), 85, "FFEBD6", 1.8); luz("AREA", (0, 1.4, 3.0), (0, -1.5, .9), 60, "FFD9B0", 1.6)
    r = np.random.default_rng(7); TJ = ["C2603F", "B45436", "CE6E4A", "A94C31"]; YW, H = 2.4, 4.4; AR = [(-1.0, 0), (-1.0, 1.45)] + [(-np.cos(a), 1.45 + sn(a)) for a in np.linspace(.12, np.pi - .12, 15)] + [(1.0, 1.45), (1.0, 0)]
    objeto("ch", [(-1.8, -9, 0), (1.8, -9, 0), (1.8, 2.5, 0), (-1.8, 2.5, 0)], [(0, 1, 2, 3)], MAT["pedra"], hx("E9DCC8"))
    dentro = lambda x, z: furo and abs(x) < 1.12 and (z < 1.5 or np.hypot(x, z - 1.45) < 1.12); L = []
    for j, z in enumerate(np.arange(.07, H, .145)):
        for x in np.arange(-1.9 + .16 * (j % 2), 1.95, .32):
            if not dentro(x - .13, z) and not dentro(x + .13, z): L.append(((x, YW - .02, z), (.30, .07, .125), TJ[r.integers(4)], 0))
    caixas("tj", L, "reboco", .02); cu = bpy.data.curves.new("pf", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .03
    for p in [[(-2, -.01), (2, -.01), (2, H), (-2, H)]] + ([[(x, z - .02) for x, z in AR]] if furo else []):
        s = cu.splines.new("POLY"); s.points.add(len(p) - 1); s.use_cyclic_u = True; [setattr(q, "co", (a, b, 0, 1)) for q, (a, b) in zip(s.points, p)]
    ob = bpy.data.objects.new("pf", cu); bpy.context.collection.objects.link(ob); ob.rotation_euler = (np.pi / 2, 0, 0); ob.location = (0, YW + .03, 0); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(ob.matrix_world.copy()); bpy.data.objects.remove(ob); o = bpy.data.objects.new("pf", me); bpy.context.collection.objects.link(o); pinta(o, np.array([q.co[:] for q in me.vertices]), "8E5138"); me.materials.clear(); me.materials.append(MAT["reboco"])
    if furo:
        for i in range(17): a = np.pi * i / 16; caixa("ped", (-1.08 * np.cos(a), YW - .055, 1.45 + 1.08 * sn(a)), (.20, .03, .20), ["C9CED8", "AEB5C4", "DDE1E8"][i % 3], "plast2", .015, 0)
        [caixa("ped", (k * 1.08, YW - .055, z), (.20, .03, .20), ["C9CED8", "AEB5C4"][i % 2], "plast2", .015) for k in (-1, 1) for i, z in enumerate(np.arange(.11, 1.4, .215))]; [tubo("esc", [(x, YW - .075, z), (x, YW - .075, z - l)], [.030, .036], "C9CED8", "plast2") for x, z, l in ((-1.1, .5, .3), (.9, 2.1, .35), (1.12, 1.0, .4), (-.6, 2.35, .28), (.3, 2.5, .22))]
        caixa("tc", (0, 8.5, -.03), (2.0, 12, .06), "3A3D4C", "asfalto", .002); [caixa("tl", (k * 1.03, 8.5, 1.3), (.06, 12, 2.8), "30334A", "reboco", .002) for k in (-1, 1)]; caixa("tt", (0, 8.5, 2.55), (2.2, 12, .06), "262940", "reboco", .002); [caixa("tf", (0, y, .004), (.12, .8, .01), "FFD23F", "plast2", .002) for y in np.arange(3.2, 14, 1.5)]; caixa("fim", (0, 14.4, 1.2), (2.2, .1, 2.8), "FFE9B0", "lampq", .002); luz("AREA", (.7, 5.6, 2.3), (0, 3.0, .8), 60, "FFD9A0", .8)
    for k in (-1, 1):
        caixa("pl", (k * 1.95, -3.2, 2.0), (.3, 11.4, 4.0), ["E0B25A", "", "5BA8A0"][k + 1], "reboco", .01); caixa("rd", (k * 1.79, -3.2, .22), (.04, 11.4, .44), ["8A4B36", "", "2F6F70"][k + 1], "reboco", .005)
        for y in (-.2, -2.6, -5.): caixa("jl", (k * 1.78, y, 2.15), (.06, .72, .82), "FFF4DC", "madeira", .01); caixa("jv", (k * 1.75, y, 2.15), (.04, .58, .68), "35505C", "vidro", .004); caixa("jp", (k * 1.72, y, 1.68), (.18, .80, .12), "9A5A30", "madeira", .01); folhas("jf", (k * 1.68, y, 1.82), .24, 90, .07, ["3F8E46", "63B056", "FF5C8A"], .8, int(y * 10 + 80 + k))
    for y, z in ((.6, 3.1), (-1.8, 3.35)): tubo("vr", [(-1.8, y, z), (0, y, z - .22), (1.8, y, z)], .008, "FFFFFF", "pano"); [caixa("rp", (x, y, z - .42 + .08 * abs(x)), (.34, .02, .40), c, "pano", .01) for x, c in ((-1.1, "E4483E"), (-.55, "FFFFFF"), (.05, "FFC928"), (.62, "E0559A"), (1.15, "3F78C9"))]
    girado("lx", [(.01, 0), (.20, 0), (.24, .58), (.25, .60), (.01, .60)], (-1.45, 1.75, 0), "6C7480", "ferro"); girado("lxt", [(.26, .61), (.26, .65), (.05, .72), (.01, .72)], (-1.45, 1.75, 0), "828B98", "ferro"); caixa("cx", (1.45, 1.95, .17), (.40, .36, .34), "B9763F", "madeira", .02); caixa("cx", (1.42, 1.95, .48), (.30, .30, .26), "C48147", "madeira", .02)
    caixa("fd", (0, -9.6, 1.9), (3.2, 1, 3.8), "F2A48A", "reboco"); [caixa("fj", (x, -9.05, z), (.6, .1, .7), "FFF1CF", "lampq", .02) for x in (-.8, .8) for z in (1.2, 2.6)]; Move(lambda: bicho("F08A2C", "gato"), (0, 0, .2)).poe((-1.42, 1.75, .72) if not furo else (1.42, 1.95, .60))
def telhados():
    mats(); ceu_g((.0, "3F9BC4"), (.40, "9AD4EA"), (.50, "E2F3F4"), (.58, "93D3F0"), (.72, "62B4EC"), (.88, "2F86D8")); luz("SUN", (-3.0, -3.4, 4.6), (0, 0, 0), 4.3, "FFE2B4", .03); emite("nuv", "FFF6EC", .5); r = np.random.default_rng(8)
    CO = ["F2A48A", "9AD0CC", "F6E3B4", "E8C15A", "C9DDA8", "E9785F", "B9A3E3"]; TE = ["C2603C", "D9774E", "B4583A"]
    def quad(x, y, z0, i):
        l = 2.25; caixa("pr", (x, y, z0 - 2.5), (l, l, 5), CO[r.integers(7)], "reboco", .02); caixa("lj", (x, y, z0 - .02), (l + .10, l + .10, .06), ["E9DFCB", "D8CDB8", "F3E4C8"][i % 3], "concreto", .01); [caixa("mu", (x + a * l / 2, y + b * l / 2, z0 + .07), (.10 if a else l, .10 if b else l, .16), TE[i % 3], "telha", .02) for a, b in ((0, 1), (0, -1))]; [caixa("pj", (x + s * .5, y - l / 2 - .01, z0 - 1.1), (.5, .05, .6), "35505C", "vidro", .01) for s in (-1, 1)]
    i = 0
    for x in np.arange(-13.4, -.9, 2.42):
        for y in (-4.84, -2.42, 0, 2.42, 4.84):
            quad(x, y, 0 if y == 0 else r.uniform(-1.4, .1) - (.6 if y < 0 else 0), i); i += 1
            if y > 0 or (y < 0 and i % 2): girado("cx", [(.01, 0), (.34, 0), (.40, .5), (.42, .52), (.12, .62), (.01, .62)], (x - .5, y + .2 * np.sign(y), .10), "3F9BD9", "plast2", 24)
    caixa("sta", (-.45, 1.0, .75), (.05, .05, 1.5), "8A5230", "madeira", .01); caixa("stb", (-.45, .96, 1.35), (.95, .05, .46), "FFD23F", "madeira", .02); texto("st1", "CUIDADO:", (-.45, .92, 1.44), .13, "23232B"); texto("st2", "ABISMO", (-.45, .92, 1.25), .20, "E4483E")
    L = []
    for sx, x0 in ((-1, -.5), (1, 27)):
        for z in np.arange(-3.5, -36, -1.6):
            for y in np.arange(-15, 22, 2.3): L.append(((x0 + sx * r.uniform(.2, 1.2), y + r.uniform(-.3, .3), z), (3.2, 2.5, 1.8), ["A8653F", "C27A4C", "8E5236", "B86E45"][r.integers(4)], float(r.uniform(-12, 12))))
    caixas("roc", L, "reboco", .10); objeto("rio", [(-60, -60, -34), (90, -60, -34), (90, 120, -34), (-60, 120, -34)], [(0, 1, 2, 3)], MAT["plast2"], hx("2FA6C4")); L = [((27 + r.uniform(0, 14), y, r.uniform(-1, 1.5)), (2.2, 2.2, 5), CO[r.integers(7)], 0) for y in np.arange(-15, 22, 2.5) for _ in range(2)]; caixas("cid", L, "reboco", .02); [caixa("ctp", (c[0], c[1], c[2] + 2.55), (2.4, 2.4, .2), TE[k % 3], "telha", .02) for k, (c, _, _, _) in enumerate(L)]; caixa("ter", (45, 4, -4), (32, 50, 4), "7DBE6A", "pano", .1)
    [monte("mt", x, 75, -20, 20, h, c, d, k) for k, (x, h, c, d) in enumerate(((-20, 30, "9CC6C9", "5E9C86"), (12, 36, "A9D0DA", "78AEB4"), (40, 28, "8FBFB4", "4E8C6C")))]; [nuvem(x, y, z, s, k) for k, (x, y, z, s) in enumerate(((6, 26, 5, 1.6), (17, 30, 9, 2.0), (-6, 30, 12, 2.0), (11, 14, -7, 1.3), (20, 18, -9, 1.6), (2, 34, 17, 2.2), (14, 22, 14, 1.5)))]
def nuvens():
    mats(); ceu_g((.0, "BFE6F2"), (.48, "F6E9DC"), (.55, "A9DDF2"), (.70, "62B4EC"), (.88, "2F7FD6")); luz("SUN", (-3.0, -3.4, 4.6), (0, 0, 0), 4.0, "FFE2B4", .03); luz("AREA", (2.2, -3.6, 2.4), (0, 0, 1.2), 80, "FFEBD6", 2.4); emite("nuv", "E6EEF8", .10); r = np.random.default_rng(6)
    for y in np.arange(-3.2, 9, .85):
        for x in np.arange(-5 - y * .3, 5.1 + y * .3, .95): bola("nu", (x + r.uniform(-.3, .3), y + r.uniform(-.3, .3), -.62 + r.uniform(-.05, .10)), np.array([.95, .85, .62]) * r.uniform(.85, 1.1), "D9E4F2", "nuv", 16)
    [nuvem(x, y, z, s, k + 3, 16) for k, (x, y, z, s) in enumerate(((-4.5, 8, .6, 1.3), (4.8, 7.5, .8, 1.4), (-2.5, 16, 4.5, 1.5), (4.5, 18, 7, 1.8), (0, 13, 1.0, 1.7), (-6, 18, 9, 1.6)))]; Move(lambda: bicho("F08A2C", "gato"), (0, 0, .2)).poe((-1.75, 1.9, 1.35), RZ_(20))
def cidade_baixo(z, sem=4, esc=1., livre=lambda x, y: False):
    r = np.random.default_rng(sem); CO = ["F2A48A", "9AD0CC", "F6E3B4", "E8C15A", "C9DDA8", "E9785F", "B9A3E3"]; TE = ["C2603C", "D9774E", "B4583A"]; objeto("gr", [(-90, -60, z), (90, -60, z), (90, 130, z), (-90, 130, z)], [(0, 1, 2, 3)], MAT["pano"], hx("7DBE6A")); A, B = [], []
    for x in np.arange(-45, 46, 9.):
        for y in np.arange(-16, 90, 9.):
            if livre(x, y): continue
            for a, b in ((-2.4, -2.2), (2.3, -1.8), (-.2, 2.2)): h = r.uniform(1.0, 2.0) * esc; A.append(((x + a, y + b, z + h / 2), (2.0, 1.8, h), CO[r.integers(7)], 0)); B.append(((x + a, y + b, z + h + .10), (2.3, 2.1, .30), TE[r.integers(3)], 0))
    caixas("cs", A, "reboco", .02); caixas("ct", B, "telha", .05); [caixa("rr", (x + 4.5, 35, z + .01), (1.2, 130, .02), "6E6D76", "asfalto", .002) for x in np.arange(-45, 46, 9.) if not livre(x + 4.5, 0)]; [folhas("av", (r.uniform(-20, 20), r.uniform(6, 40), z + 1.2), .9, 160, .28, ["3F8E46", "63B056", "2F7A3E"], .9, 40 + i) for i in range(26)]
def ceu_escola():
    Z = -13.; mats(); ceu_g((.0, "BFE6F2"), (.46, "D8EEF2"), (.56, "93D3F0"), (.70, "62B4EC"), (.86, "2F86D8")); luz("SUN", (-3.0, -3.4, 4.6), (0, 0, 0), 4.2, "FFE2B4", .03); luz("AREA", (2.2, -3.6, 2.4), (0, 0, 1.0), 80, "FFEBD6", 2.4); cidade_baixo(Z, 4, 1., lambda x, y: abs(x) < 9 and -14 < y < 12)
    caixa("pt", (0, -1, Z + .02), (15, 17, .05), "E9C78E", "concreto", .01); caixa("esc", (0, 8.4, Z + 1.7), (11, 3, 3.4), "FFC94A", "reboco"); caixa("est", (0, 8.4, Z + 3.5), (11.4, 3.4, .3), "C2483E", "telha", .05); caixa("esp", (0, 6.7, Z + 2.2), (3, .6, 4.4), "FFF4DC", "reboco"); caixa("epl", (0, 6.35, Z + 3.7), (2.8, .1, .9), "2F7FA8", "madeira", .03); texto("ept", "ESCOLA", (0, 6.28, Z + 3.7), .58, "FFFFFF"); caixa("epo", (0, 6.38, Z + .8), (1.2, .1, 1.6), "E4483E", "madeira"); [caixa("ej", (x, 6.85, Z + 1.8), (1.1, .1, 1.2), "35505C", "vidro", .02) for x in (-4.4, -2.7, 2.7, 4.4)]; caixa("ete", (0, 6.7, Z + 4.5), (3.2, .9, .2), "C2483E", "telha", .04)
    A_ = np.linspace(0, 6.283, 40, endpoint=False); Move(lambda: tubo("qd", [(4.6 * np.cos(a), -1.5 + 4.2 * sn(a), Z + .06) for a in np.linspace(0, 6.29, 60)], .06, "FFFFFF", "concreto", 6, 90)); [nuvem(x, y, z, s, k + 9, 12) for k, (x, y, z, s) in enumerate(((-6, 9, -4.5, 1.1), (6.5, 7, -5.5, 1.1), (-9, 26, 5, 2.2), (9, 30, 9, 2.4), (0, 38, 14, 2.6), (3.5, 22, 1, 1.4)))]
def casamento_no_ar():
    Z = -17.; mats(); ceu_g((.0, "BFE6F2"), (.46, "F3EBDC"), (.55, "A9DDF2"), (.70, "62B4EC"), (.88, "2F7FD6")); luz("SUN", (-3.0, -3.4, 4.6), (0, 0, 0), 4.2, "FFE2B4", .03); luz("AREA", (2.0, -3.4, 2.2), (0, 0, .9), 65, "FFEBD6", 2.2); cidade_baixo(Z, 9)
    arco = lambda r, a: (r * np.cos(a), 1.0, 1.05 + r * sn(a)); P_ = [(-1.05, 1.0, .0), (-1.05, 1.0, .5)] + [arco(1.05, a) for a in np.linspace(np.pi, 0, 14)] + [(1.05, 1.0, .5), (1.05, 1.0, .0)]; tubo("ar", P_, .06, "FFFFFF", "plast2", 14, 90); r = np.random.default_rng(5)
    from gente2 import curva; Q_l = np.array(P_); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q_l, axis=0), axis=1))]
    for i, s in enumerate(np.linspace(0, s_[-1], 62)): p = np.array([np.interp(s, s_, Q_l[:, k]) for k in range(3)]) + r.uniform(-.07, .07, 3); bola("fl", p, r.uniform(.06, .10), ["FF5C8A", "FFFFFF", "FFD23F", "FF8FB0", "E0559A"][i % 5], "plast2", 12)
    folhas("fa", (-1.05, .96, .5), .30, 260, .08, ["3F8E46", "63B056"], 2.2, 3); folhas("fa", (1.05, .96, .5), .30, 260, .08, ["3F8E46", "63B056"], 2.2, 4); caixa("pla", (0, .92, 2.42), (1.35, .05, .32), "E0559A", "madeira", .03); texto("plt", "TÉO + JÚLIA", (0, .885, 2.42), .19, "FFFFFF"); texto("cz", "+", (0, .98, 1.75), .01, "FFFFFF")
    [nuvem(x, y, z, s, k + 21, 14) for k, (x, y, z, s) in enumerate(((-4.6, 8, .2, 1.2), (4.8, 9, .8, 1.3), (-3, 20, 5, 1.7), (6, 24, 8, 2.0), (0, 30, 11, 2.2), (-8, 14, -5, 1.5), (7, 10, -6, 1.4), (-1.5, 16, -8, 1.4)))]
    a0 = set(bpy.data.objects); r = np.random.default_rng(31); [bola("mar_nu", (x + r.uniform(-.4, .4), y + r.uniform(-.4, .4), -2.3 + r.uniform(-.2, .25) - .05 * max(0, y - 6)), np.array([1.5, 1.4, .8]) * r.uniform(.85, 1.15) * (1 + .05 * max(0, y)), "E3ECF7", "nuv", 14) for y in np.arange(-3, 30, 1.9 ) for x in np.arange(-6 - y * .5, 6.1 + y * .5, 1.9 + .04 * max(0, y))]; MN = [o for o in bpy.data.objects if o not in a0]
    return MN                                                                # mar de nuvens: esconder (hide_render) para revelar que nao ha chao
