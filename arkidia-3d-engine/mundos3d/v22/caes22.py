"""caes22.py SAIDA [RACA...] : cachorros articulados do WORLDS 3D. Cada raca e uma ficha de medidas; o corpo nasce como UMA pele continua (soma suave de musculos), com cor, pelo e peso dos ossos.
Sai SAIDA/caes_RACA.bin + .json. Raca nova = ficha nova em RACAS (e, se quiser, uma pintura em PINTA). Medidas em metros: altura da cernelha H; frente do cao = +z; y para cima.
python caes22.py LIB ; precisa de numpy, scikit-image e fast-simplification."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import zoom
from fast_simplification import simplify
A = np.array; hx = lambda c: A([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
OSSOS = ["pelve", "lombo", "peito", "pescoco", "cabeca", "mandibula", "lingua"] + [o + l for l in "ED" for o in ("orelha", "ponta")] + ["rabo1", "rabo2", "rabo3", "rabo4"] + [o + l for l in "ED" for o in ("braco", "ante", "mao", "coxa", "perna", "meta", "pe")]
PAI = {"pelve": "", "lombo": "pelve", "peito": "lombo", "pescoco": "peito", "cabeca": "pescoco", "mandibula": "cabeca", "lingua": "mandibula", "rabo1": "pelve", "rabo2": "rabo1", "rabo3": "rabo2", "rabo4": "rabo3",
       **{o + l: (p + l if p in ("orelha", "braco", "ante", "coxa", "perna", "meta") else p) for l in "ED" for o, p in (("orelha", "cabeca"), ("ponta", "orelha"), ("braco", "peito"), ("ante", "braco"), ("mao", "ante"), ("coxa", "pelve"), ("perna", "coxa"), ("meta", "perna"), ("pe", "meta"))}}
# H cernelha | L comprimento | torax (largura, fundura) | ventre | anca | perna (grossura) | pata | pesc (comprimento, grossura, angulo) | cab (tamanho) cranio (larg, alt, fundo) | foc (comprimento, largura, altura, queda)
# olho (x, y, raio) | orelha (tipo, comprimento, largura) | rabo (tipo, comprimento, grossura) | pelo 0 liso .. 1 felpudo | cacho
B = dict(H=.85, L=1.0, torax=(.20, .27), ventre=.80, anca=.86, perna=.062, pata=1.0, pesc=(.26, .125, 52), cab=.33, cranio=(1, 1, 1), foc=(.62, .56, .50, .10), olho=(.255, .20, .135), orelha=("caida", .80, .46), rabo=("pluma", .62, .06), pelo=.25, cacho=0, bochecha=0, papada=0)
RACAS = {
    "CHIHUAHUA": dict(H=.30, L=.92, torax=(.235, .28), ventre=.72, anca=.80, perna=.046, pata=1.05, pesc=(.30, .135, 66), cab=.235, cranio=(1.10, 1.08, 1.0), foc=(.40, .34, .31, .07), olho=(.285, .10, .195), orelha=("ereta", 1.12, .66), rabo=("gancho", .80, .038), pelo=.05, pinta="caramelo", base="D9964F", claro="F7E3C4", nariz="2B2024"),
    "GOLDEN": dict(H=.86, L=1.05, torax=(.215, .29), ventre=.92, anca=.95, perna=.072, pata=1.15, pesc=(.24, .165, 50), cab=.36, foc=(.66, .60, .54, .10), olho=(.255, .17, .130), orelha=("caida", .74, .50), rabo=("pluma", .74, .080), pelo=.9, pinta="dourado", base="D69A55", claro="F2DDB4", nariz="2B2024"),
    "ROTTWEILER": dict(H=1.12, L=1.0, torax=(.265, .33), ventre=.92, anca=.92, perna=.088, pata=1.22, pesc=(.20, .205, 48), cab=.44, cranio=(1.12, .98, 1.0), foc=(.52, .72, .62, .10), olho=(.25, .15, .100), orelha=("caida", .46, .46), rabo=("toco", .20, .055), pelo=.12, pinta="rott", base="26201F", claro="B2612C", nariz="151214", bochecha=.5, papada=.3),
    "PASTOR": dict(H=1.14, L=1.10, torax=(.215, .31), ventre=.82, anca=.84, perna=.070, pata=1.10, pesc=(.28, .160, 52), cab=.40, cranio=(.98, .95, 1.05), foc=(.86, .50, .46, .06), olho=(.235, .17, .105), orelha=("ereta", .86, .46), rabo=("pluma", .80, .070), pelo=.5, pinta="pastor", base="B9793E", claro="E2B878", escuro="2C2422", nariz="151214"),
    "HUSKY": dict(H=.84, L=1.0, torax=(.215, .29), ventre=.92, anca=.94, perna=.068, pata=1.12, pesc=(.22, .175, 54), cab=.36, cranio=(1.05, 1.0, 1.0), foc=(.62, .52, .48, .06), olho=(.25, .16, .120), orelha=("ereta", .66, .44), rabo=("rolo", .84, .095), pelo=.8, pinta="husky", base="6F7C92", claro="F4F3F0", nariz="1C191C", iris="5FB4E8"),
    "BULLDOG": dict(H=.54, L=1.08, torax=(.40, .42), ventre=.86, anca=.80, perna=.118, pata=1.25, pesc=(.15, .29, 40), cab=.38, cranio=(1.25, .92, .95), foc=(.24, .98, .66, .04), olho=(.32, .12, .120), orelha=("rosa", .38, .34), rabo=("toco", .16, .06), pelo=.05, pinta="bulldog", base="F1E2CC", claro="B9713C", nariz="1C191C", bochecha=1.0, papada=.8),
    "POODLE": dict(H=.82, L=.88, torax=(.20, .27), ventre=.70, anca=.70, perna=.046, pata=.90, pesc=(.32, .105, 68), cab=.32, cranio=(.95, .98, 1.0), foc=(.82, .40, .38, .06), olho=(.24, .14, .115), orelha=("caida", .92, .56), rabo=("pompom", .55, .030), pelo=.1, cacho=1, pinta="poodle", base="E9A9B8", claro="F7DCE2", nariz="4A2A34"),
    "SALSICHA": dict(H=.32, L=2.05, torax=(.32, .36), ventre=.92, anca=.90, perna=.095, pata=1.45, pesc=(.42, .20, 58), cab=.27, foc=(.92, .46, .42, .10), olho=(.245, .17, .135), orelha=("caida", 1.02, .56), rabo=("vara", 1.35, .050), pelo=.08, pinta="salsicha", base="8E4A2C", claro="C98148", nariz="2B2024"),
    "DALMATA": dict(H=.88, L=1.0, torax=(.195, .28), ventre=.76, anca=.82, perna=.064, pata=1.05, pesc=(.28, .125, 56), cab=.34, foc=(.72, .56, .50, .10), olho=(.25, .17, .125), orelha=("caida", .72, .48), rabo=("vara", .80, .034), pelo=.05, pinta="dalmata", base="F5F2EC", claro="26242A", nariz="1C191C"),
    "PUG": dict(H=.40, L=1.02, torax=(.34, .38), ventre=.92, anca=.90, perna=.090, pata=1.15, pesc=(.16, .24, 48), cab=.30, cranio=(1.16, 1.0, .95), foc=(.18, .80, .60, .02), olho=(.30, .06, .185), orelha=("rosa", .46, .40), rabo=("rolo", .50, .070), pelo=.05, pinta="pug", base="E3C08E", claro="2C2526", nariz="17151A", bochecha=.7, papada=.5)}


def suave(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ruido(p, f, s=0):                                                       # ondas somadas: barato e continuo
    q = p * f; r = np.random.default_rng(s); v = 0
    for i in range(5): d = r.normal(size=3); d /= np.linalg.norm(d); v = v + np.sin(q @ d * (1 + i * .37) + r.uniform(0, 6.28))
    return v / 5


class Cao:
    def __init__(s, nome):
        s.nome = nome; s.f = f = {**B, **RACAS[nome]}; s.P = []; s.J = {}; s.mont()

    # ---- pecas do corpo. grupo 0 = pele principal; 1 = mandibula (separada: abre a boca)
    def cap(s, a, b, ra, rb, osso, k=.05, g=0, cor=None): s.P.append(("cap", A(a, float), A(b, float), ra, rb, osso, k, g, cor))
    def eli(s, c, r, osso, k=.05, g=0, cor=None, inc=0.0): s.P.append(("eli", A(c, float), A(r, float), inc, 0, osso, k, g, cor))
    def orelha(s, o, dir_, frente, comp, larg, esp, l, forma): s.P.append(("ore", A(o, float), (A(dir_, float) / np.linalg.norm(dir_), A(frente, float)), comp, (larg, esp, forma), "orelha" + l, .012 * comp / .3 + .004, 0, None))

    def mont(s):
        f = s.f; H = f["H"]; L = f["L"] * H; J = s.J; tw, td = f["torax"][0] * H, f["torax"][1] * H; e = f["perna"] * H; lomb = .985 * H
        yt = lomb - td * .98; zp, za = .36 * L, -.38 * L; J["pelve"] = A([0, lomb - td * .80, za]); J["lombo"] = A([0, lomb - td * .72, -.06 * L]); J["peito"] = A([0, lomb - td * .78, .20 * L])
        v, an = f["ventre"], f["anca"]
        s.eli((0, yt, zp * .82), (tw, td, .27 * L + .04 * H), "peito", .09 * H); s.eli((0, yt + td * .22, .02 * L), (tw * .92 * (.5 + .5 * v), td * v * .84, .30 * L), "lombo", .10 * H); s.eli((0, lomb - td * .78, za * .90), (tw * an * .94, td * an * .80, .21 * L + .02 * H), "pelve", .10 * H)
        s.eli((0, yt - td * .10, zp + .20 * H * min(1, L / H)), (tw * .72, td * .66, .10 * H), "peito", .09 * H)
        # patas da frente
        q = f["pata"]
        for l, x in (("E", 1), ("D", -1)):
            sx = x * (tw * .74); fx = x * max(tw * .68, e * 1.35); zc = zp + .05 * H; pe = e * 1.30 * q; J["braco" + l] = A([sx, yt + td * .05, zc]); J["ante" + l] = A([fx, max(.40 * H, yt - td * 1.0 + .06 * H), zc - .07 * H]); J["mao" + l] = A([fx, .115 * H + pe * .3, zc - .01 * H])
            s.cap(J["braco" + l], J["ante" + l], e * 1.75, e * 1.18, "braco" + l, .05 * H); s.cap(J["ante" + l], J["mao" + l], e * 1.12, e * .84, "ante" + l, .025 * H)
            s.eli((fx, pe * .78, zc + .035 * H * q), (pe * .98, pe * .78, pe * 1.35), "mao" + l, .03 * H); [s.eli((fx + d * pe * .52, pe * .50, zc + .035 * H * q + pe * (1.02 - .18 * abs(d))), (pe * .36, pe * .48, pe * .52), "mao" + l, .008 * H) for d in (-1, 0, 1)]
            # patas de tras: coxa, perna, metatarso, pe
            hx_ = x * (tw * an * .66); px = x * max(tw * an * .78, e * 1.3); J["coxa" + l] = A([hx_, lomb - td * .92, za - .01 * L]); J["perna" + l] = A([px, .43 * H, za + .115 * H]); J["meta" + l] = A([px, .235 * H, za - .135 * H]); J["pe" + l] = A([px, .055 * H + pe * .30, za - .075 * H])
            s.eli((J["coxa" + l] + J["perna" + l]) / 2 + A([x * e * .15, .035 * H, -.015 * H]), (e * 1.65, .195 * H, e * 2.35), "coxa" + l, .06 * H, inc=.32); s.cap(J["perna" + l], J["meta" + l], e * 1.28, e * .74, "perna" + l, .03 * H); s.cap(J["meta" + l], J["pe" + l], e * .78, e * .80, "meta" + l, .02 * H)
            s.eli((px, pe * .76, za - .035 * H), (pe * .94, pe * .76, pe * 1.30), "pe" + l, .03 * H); [s.eli((px + d * pe * .50, pe * .48, za - .035 * H + pe * (.98 - .18 * abs(d))), (pe * .34, pe * .46, pe * .50), "pe" + l, .008 * H) for d in (-1, 0, 1)]
        # pescoco e cabeca
        pl, pg, pa = f["pesc"]; pa = math.radians(pa); b0 = A([0, lomb - td * .52, zp + .03 * H]); c = f["cab"]; topo = b0 + (pl * H + td * .30) * A([0, math.sin(pa), math.cos(pa)]); J["pescoco"] = b0; J["cabeca"] = topo; pg *= H
        s.cap(b0 + A([0, -.02 * H, -.05 * H]), topo + A([0, -.02 * H, 0]), pg * 1.25, pg * .92, "pescoco", .09 * H); s.c = c; h = c / 2; cw, ch, cf = A(f["cranio"]) * h
        o = topo + A([0, h * .52, h * .42]); s.o = o; fl, fw, fh, fq = A(f["foc"]) * c; s.eli(o, (cw * .98, ch * .92, cf * 1.02), "cabeca", .05 * c)
        bo = {'CHIHUAHUA': .66, 'POODLE': .74}.get(s.nome, .86); s.eli(o + A([0, -h * .20, h * .14]), (cw * bo, ch * .66, cf * .80), "cabeca", .10 * c)                      # bochecha
        if f["bochecha"]: [s.eli(o + A([x * fw * .52, -h * .34, cf * .78 + fl * .30]), (fw * .34, fh * (.42 + .12 * f["bochecha"]), fw * .40 + fl * .12), "cabeca", .05 * c) for x in (1, -1)]
        zf = cf * .70; yf = -h * .24; s.zf, s.yf = zf, yf
        for t, w in ((0, 1.10), (.5, .98), (1, .86)): s.eli(o + A([0, yf - fq * t + fh * .10, zf + fl * t]), (fw * .50 * w, fh * .43 * (1.12 - .20 * t), fw * .44 + fl * .16), "cabeca", .09 * c)
        J["mandibula"] = o + A([0, yf - fh * .22, zf * .35]); q0 = yf - fh * .34 - .012 * c                     # mandibula: peca a parte, encaixada sob o focinho
        for t, w in ((0, .92), (.55, .84), (.95, .70)): s.eli(o + A([0, q0 - fq * t * .8, zf * .75 + (fl * .80 + zf * .22) * t]), (fw * .41 * w, fh * .215 * (1.1 - .2 * t) * (1 + .5 * f["papada"]), fw * .33 + fl * .15), "mandibula", .07 * c, 1)
        J["lingua"] = o + A([0, q0 + fh * .10, zf + fl * .35]); s.nariz = o + A([0, yf - fq + fh * .36, zf + fl + fw * .40]); s.foc = (fl, fw, fh, fq, q0)
        ex, ey, er = A(f["olho"]) * c; zz = cf * 1.0 * math.sqrt(max(.05, 1 - (ex / (cw * 1.04)) ** 2 - (ey * .6 / ch) ** 2)) * .93; s.olhos = [[x * ex, ey + 0, zz - er * .42, er, x] for x in (1, -1)]
        for ox, oy, oz, r, x in s.olhos: s.eli(o + A([ox * 1.02, oy + r * .15, oz - r * .55]), (r * 1.22, r * 1.18, r * 1.0), "cabeca", .03 * c)       # orbita: da volume em volta do olho
        # orelhas
        t, ol, ow = f["orelha"]; ol *= c; ow *= c
        for l, x in (("E", 1), ("D", -1)):
            if t == "ereta": r0 = o + A([x * cw * .62, ch * .62, -cf * .05]); d = A([x * (.62 if ol > .9 * c else .30), 1, -.10]); fr = A([x * .30, 0, 1]); s.orelha(r0, d, fr, ol, ow, .045 * c, l, "ereta")
            elif t == "caida": r0 = o + A([x * cw * .80, ch * .52, -cf * .10]); d = A([x * .50, -1, .16]); fr = A([x, .25, .25]); s.orelha(r0, d, fr, ol, ow, .050 * c, l, "caida")
            else: r0 = o + A([x * cw * .74, ch * .66, -cf * .05]); d = A([x * 1.0, -.25, .35]); fr = A([x * .2, 1, .5]); s.orelha(r0, d, fr, ol, ow, .050 * c, l, "caida")
            d = d / np.linalg.norm(d); J["orelha" + l] = r0; J["ponta" + l] = r0 + d * ol * .48
        # rabo
        t, rl, rg = f["rabo"]; rl *= H; rg *= H; p = A([0, lomb - td * .30, za - .20 * L]); P = [p]; an = {"gancho": (70, 95, 150, 215), "pluma": (-35, -20, 5, 25), "rolo": (75, 120, 190, 260), "toco": (20, 30, 40, 50), "vara": (5, 20, 35, 45), "pompom": (65, 72, 78, 80)}[t]
        for q in an: a = math.radians(q); P.append(P[-1] + rl / 4 * A([0, math.sin(a), -math.cos(a)]))
        for i in range(4):
            J[f"rabo{i + 1}"] = P[i]; g0 = rg * {"pluma": (.9, 1.25, 1.35, .95, .25), "rolo": (.9, 1.2, 1.25, 1.05, .5)}.get(t, (1.15, 1.0, .85, .7, .5))[i]; g1 = rg * {"pluma": (.9, 1.25, 1.35, .95, .25), "rolo": (.9, 1.2, 1.25, 1.05, .5)}.get(t, (1.15, 1.0, .85, .7, .5))[i + 1]; s.cap(P[i], P[i + 1], g0, g1, f"rabo{i + 1}", .02 * H)
        if t == "pompom": s.eli(P[4], (.10 * H,) * 3, "rabo4", .02 * H)
        s.colar = [(b0 * .42 + topo * .58).tolist(), pa, pg]
        s.assentar = True
        # pelo comprido em volume
        if f["pelo"] > .4:
            k = f["pelo"]; s.eli((0, yt + td * .02, zp + .24 * H), (tw * .86, td * .86 * k, .10 * H), "peito", .10 * H); s.eli(b0 * .45 + topo * .55 + A([0, -.05 * H, .05 * H]), (pg * 1.32, pg * 1.42, pg * 1.12), "pescoco", .10 * H); s.eli((0, lomb - td * 1.15, za - .10 * L), (tw * .72, td * .62, .10 * H), "pelve", .08 * H)
            for x, l in ((1, "E"), (-1, "D")): j = J["ante" + l]; s.eli(j + A([0, -.10 * H, -.055 * H]), (e * .75, .13 * H, .05 * H * k), "ante" + l, .04 * H); s.eli(o + A([x * cw * .80, -h * .42, -h * .05]), (h * .34, h * .52, h * .42), "cabeca", .07 * c)
        if f["cacho"]:                                                       # tosa de exposicao: pompons
            for l in "ED": s.eli(J["mao" + l] + A([0, .10 * H, 0]), (.095 * H, .10 * H, .095 * H), "ante" + l, .012 * H); s.eli(J["meta" + l] + A([0, -.02 * H, .015 * H]), (.090 * H, .10 * H, .090 * H), "meta" + l, .012 * H); s.eli(J["coxa" + l] + A([0, -.02 * H, 0]), (.12 * H, .15 * H, .15 * H), "coxa" + l, .02 * H)
            s.eli((0, yt + .03 * H, zp * .9), (tw * 1.22, td * 1.12, .26 * L), "peito", .03 * H); s.eli(o + A([0, ch * .95, -cf * .12]), (cw * 1.06, ch * .92, cf * 1.0), "cabeca", .02 * c)

    def frente(s, x, y):                                                     # z da pele na frente da cabeca, na altura e lado pedidos
        z = np.linspace(-.2 * s.c, 1.9 * s.c, 420); q = s.campo(np.c_[np.full(420, x), np.full(420, y), z] + A([0, s.o[1], s.o[2]]), 0)[0]; k = np.where(q < 0)[0]; return z[k[-1]] if len(k) else 0
    def dist(s, p, i):
        t, a, b, r1, r2, osso, k, g, cor = s.P[i]
        if t == "cap": ab = b - a; u = np.clip((p - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(p - a - u[..., None] * ab, axis=-1) - (r1 + (r2 - r1) * u)
        if t == "eli":
            q = p - a
            if r1: c_, s_ = math.cos(r1), math.sin(r1); q = np.stack([q[..., 0], c_ * q[..., 1] + s_ * q[..., 2], -s_ * q[..., 1] + c_ * q[..., 2]], -1)
            k0 = np.linalg.norm(q / b, axis=-1); k1 = np.linalg.norm(q / b ** 2, axis=-1); return np.where(k0 < 1e-6, -b.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
        (d, fr), comp, (larg, esp, forma) = b, r1, r2; lado = np.cross(d, fr); lado /= np.linalg.norm(lado); n = np.cross(lado, d); q = p - a; u = q @ d / comp; x = q @ lado; z = q @ n; uc = np.clip(u, 0, 1)
        w = larg / 2 * (np.clip(1 - uc, 0, 1) ** .62 * (1 + .42 * np.sin(np.pi * np.clip(uc * 1.15, 0, 1))) if forma == "ereta" else np.sqrt(np.clip(1 - ((uc - .60) / .62) ** 2 * (uc > .60), 0, 1)) * (.62 + .50 * suave(0, .55, uc)))
        z = z + (.35 * larg * ((x / (larg / 2)) ** 2) if forma == "ereta" else .12 * comp * np.sin(np.pi * uc)) * (-1 if forma != "ereta" else -1)                # concha: a borda vem para a frente
        fora = np.maximum(np.maximum(-u, u - 1) * comp, 0); return np.maximum(np.maximum(np.abs(x) - w, fora) * .8, np.abs(z) - esp * (1 - .35 * uc)) - .10 * esp

    def campo(s, p, g):
        D = [(i, s.dist(p, i)) for i in range(len(s.P)) if s.P[i][7] == g]; r = None
        for i, d in D: k = s.P[i][6]; r = d if r is None else (lambda h_: np.minimum(r, d) - h_ * h_ * k / 4)(np.maximum(k - np.abs(r - d), 0) / k)
        if g == 0 and (s.f["pelo"] > .4 or s.f["cacho"]):
            H = s.f["H"]; m = np.clip((s.o[2] + s.zf * .6 - p[..., 2]) / (.10 * H), 0, 1) * suave(.16 * H, .34 * H, p[..., 1])
            if s.f["cacho"]: pom = np.min([s.dist(p, i) for i in range(len(s.P)) if s.P[i][0] == "eli" and i >= len(s.P) - 8] + [s.dist(p, next(i for i in range(len(s.P)) if s.P[i][5] == "rabo4" and s.P[i][0] == "eli"))], 0); r = r - .010 * H * (np.abs(ruido(p, 95 / H * .82, 5)) * 2.2 - .4) * suave(.03 * H, .0, pom)
            else: q = p * A([1.5, .62, 1.0]); r = r - .0145 * H * s.f["pelo"] * m * np.sin(q @ A([28., 11., 24.]) / H + 2.2 * ruido(p, 9 / H, 3)) - .008 * H * m * ruido(q, 38 / H, 7)
        return r, D

    def malha(s, g, passo):
        L0, L1 = [], []
        for t, a, b, r1, r2, osso, k, gg, cor in s.P:
            if gg != g: continue
            if t == "cap": r = max(r1, r2); L0 += [np.minimum(a, b) - r]; L1 += [np.maximum(a, b) + r]
            elif t == "eli": r = b.max() if r1 else b; L0 += [a - r]; L1 += [a + r]
            else: L0 += [a - r1 * 1.05]; L1 += [a + r1 * 1.05]
        m = .03 * s.f["H"] + 3 * passo; a, b = np.min(L0, 0) - m, np.max(L1, 0) + m; m4 = np.ceil((b - a) / (4 * passo)).astype(int) + 1; n = (m4 - 1) * 4 + 1
        def avalia(X): return np.concatenate([s.campo(x, g)[0] for x in np.array_split(X, max(1, len(X) // 60000))])
        G = lambda k, d: np.stack(np.meshgrid(*[a[i] + np.arange(k[i]) * d for i in range(3)], indexing="ij"), -1)
        r = zoom(avalia(G(m4, 4 * passo).reshape(-1, 3)).reshape(m4), n / m4, order=1, grid_mode=False, mode="nearest"); X = G(n, passo); perto = np.abs(r) < 7 * passo; r[perto] = avalia(X[perto])      # grade grossa primeiro; a fina so perto da pele
        v, F, _, _ = marching_cubes(r, 0.0, spacing=(passo,) * 3); v, F = simplify((v + a).astype('f4'), F.astype('i4'), target_count=min(26000 if g == 0 else 2600, len(F) - 1)); v = v.astype(float)      # menos triangulos onde a forma e lisa; normal e cor vem da formula, nao da malha
        e = passo * .5; N = np.stack([s.campo(v + e * d, g)[0] - s.campo(v - e * d, g)[0] for d in np.eye(3)], -1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        r, D = s.campo(v, g); v = v - N * np.clip(r, -passo, passo)[:, None]
        # peso dos ossos: os musculos mais proximos mandam; transicao do tamanho do corpo
        W = np.zeros((len(v), len(OSSOS))); m = np.min([d for _, d in D], 0)
        for i, d in D:
            o = s.P[i][5]; H = s.f["H"]; sf = (.022 if o in ("cabeca",) else .030) * H if not o.startswith("orelha") else .012 * s.c; w = np.exp(-np.clip(d - m, 0, None) / sf)
            if s.P[i][0] == "ore": u = np.clip((v - s.P[i][1]) @ s.P[i][2][0] / s.P[i][3], 0, 1); W[:, OSSOS.index("cabeca")] += w * (1 - suave(-.02, .14, u)); W[:, OSSOS.index("ponta" + o[-1])] += w * suave(.34, .66, u); W[:, OSSOS.index(o)] += w * suave(-.02, .14, u) * (1 - suave(.34, .66, u))
            else: W[:, OSSOS.index(o)] = np.maximum(W[:, OSSOS.index(o)], w)
        if g == 0:                                                           # tronco: divide o lombo pelo comprimento (dobra macia ao galopar e sentar)
            z = v[:, 2]; t = W[:, 0] + W[:, 1] + W[:, 2]; a0, a1 = s.J["lombo"][2], s.J["peito"][2]; c = s.J["pelve"][2]; p2 = suave(a0, a1 + (a1 - a0) * .4, z); p0 = 1 - suave(c * .9, a0, z); W[:, 0], W[:, 1], W[:, 2] = t * p0, t * np.clip(1 - p0 - p2, 0, 1), t * p2
        return v, N, F[:, ::-1] if True else F, W, D

    def pinta(s, v, N, W, D, g):
        f = s.f; H = f["H"]; b, c = hx(f["base"]), hx(f["claro"]); C = np.repeat(b[None], len(v), 0); x, y, z = v.T; ax = np.abs(x); w = lambda *n: sum(W[:, OSSOS.index(o)] for o in n) / W.sum(1); L = lambda a, k: a + (k - a)
        def mist(k, m): nonlocal C; m = np.broadcast_to(np.clip(m, 0, 1), (len(v),))[:, None]; C = C * (1 - m) + k * m
        o = s.o; h = s.c / 2; hd = w("cabeca", "mandibula", "lingua"); q = v - o; pes = w("maoE", "maoD", "peE", "peD"); baixo = suave(.42 * H, .20 * H, y) * (1 - hd); ventre = suave(-.25, -.85, N[:, 1]) * (1 - hd) * (1 - w("orelhaE", "orelhaD", "pontaE", "pontaD")); foc = hd * suave(s.zf * .72, s.zf * 1.10, q[:, 2]) * suave(h * .55, h * .0, q[:, 1]); peitoral = (w("peito") + w("pescoco") * .8) * suave(.15, .75, N[:, 2]) * suave(.0, -.35, N[:, 1] - .15); cost = suave(.10, .75, N[:, 1]) * w("pelve", "lombo", "peito", "pescoco"); rui = ruido(v, 10 / H, 1) * .5
        t = f["pinta"]
        if g == 1 and t not in ("rott", "bulldog", "pug"): mist(c, np.ones(len(v)))
        if t == "caramelo":
            mist(b * .74, cost * .55); mist(c, ventre); mist(c, peitoral * 1.3); mist(c, foc * suave(.17, .10, ax / s.c)); mist(c, suave(.16 * H, .07 * H, y) * (1 - hd)); mist(c, hd * suave(.20, .06, np.hypot(ax - s.olhos[0][0] * .78, q[:, 1] - s.olhos[0][1] - s.olhos[0][3] * 1.25) / s.c)); mist(c, hd * suave(.10, .03, ax / s.c) * suave(-.2, .3, q[:, 1] / h) * suave(0, .3, q[:, 2] / h)); mist(b * .55, w("rabo4") * .8)
        elif t == "dourado": mist(c, ventre * .9); mist(c, peitoral); mist(c, foc * .75); mist(b * .82, w("orelhaE", "orelhaD", "pontaE", "pontaD")); mist(c, w("rabo2", "rabo3", "rabo4") * suave(.1, -.6, N[:, 1])); mist(b * .86, cost * .5)
        elif t == "rott":
            mist(c, foc * suave(.10, .20, (ax + .9 * np.clip(-q[:, 1] + s.yf, 0, 9)) / s.c)); mist(c, hd * suave(.075, .050, np.hypot(ax - s.olhos[0][0] * .82, q[:, 1] - s.olhos[0][1] - s.olhos[0][3] * 1.55) / s.c) * (q[:, 2] > 0)); mist(c, baixo * 1.2 * suave(-.4, .5, N[:, 2] + .5 * rui)); mist(c, w("maoE", "maoD", "peE", "peD")); mist(c, peitoral * suave(.03, .07, ax / H) * suave(.66 * H, .60 * H, y)); mist(c, (g == 1) * suave(.0, .6, np.abs(N[:, 0])) * 1.0)
        elif t == "pastor":
            k = hx(f["escuro"]); mist(c, ventre); mist(c, peitoral * .8); mist(c, pes * .8); mist(k, suave(.02, .55, N[:, 1] + rui * .35) * w("pelve", "lombo", "peito", "rabo1", "rabo2")); mist(k, w("rabo3", "rabo4") * .8); mist(k, foc * .92); mist(k, (g == 1) * .85); mist(k, hd * suave(.22, .10, ax / s.c) * suave(-.2, .2, q[:, 1] / h) * suave(.2, .7, q[:, 2] / h) * .7); mist(k, w("pontaE", "pontaD") * .55)
        elif t == "husky":
            mist(c, ventre); mist(c, peitoral * 1.4); mist(c, suave(.62 * H, .46 * H, y + rui * .05 * H) * (1 - hd)); m = hd * (suave(.17, .10, np.hypot(ax - s.olhos[0][0] * .9, (q[:, 1] - s.olhos[0][1] - s.olhos[0][3] * .9) * .8) / s.c) + suave(.10, -.05, q[:, 1] / h) + foc); mist(c, m); mist(c, hd * suave(.05, .02, ax / s.c) * (q[:, 2] > 0)); mist(b * .55, hd * suave(.035, .0, np.abs(ax / s.c - .10 - .25 * np.clip(q[:, 1] / h, 0, 1))) * suave(.1, .5, q[:, 1] / h) * .0); mist(c, w("rabo3", "rabo4") * .8)
        elif t == "bulldog": m = suave(.10, .22, ruido(v + A([.13, 0, 0]) * H, 5.2 / H, 11) + .25 * (x > 0) * hd); mist(c, m * (.95 - .7 * foc) * (1 - pes))
        elif t == "poodle": mist(c, suave(.02 * H, -.02 * H, np.min([d for i, d in D if i >= len(s.P) - 8] or [np.ones(len(v))], 0)) * .55 if g == 0 else np.zeros(len(v))); mist(c, foc * .5)
        elif t == "salsicha": mist(b * .70, cost * .6); mist(c, foc * .7); mist(c, peitoral * .7); mist(c, pes); mist(b * .72, w("orelhaE", "orelhaD", "pontaE", "pontaD"))
        elif t == "dalmata":
            r = np.random.default_rng(8); P = v[r.integers(0, len(v), 260)]; ok = []; [ok.append(p) for p in P if all(np.linalg.norm(p - o_) > .085 * H for o_ in ok)]; m = np.zeros(len(v))
            for i, p in enumerate(ok[:95]): R = .020 * H + .018 * H * r.random(); m = np.maximum(m, suave(R * 1.12, R * .92, np.linalg.norm(v - p, axis=1)))
            mist(c, m); mist(c, w("orelhaE", "orelhaD", "pontaE", "pontaD") * suave(.3, -.3, ruido(v, 22 / H, 2) - .2)); C[(np.linalg.norm(q - A([0, s.yf, s.zf + s.foc[0]]), axis=1) < s.c * .24)] = hx("F5F2EC") if g == 0 else hx("F0DCD6")
        elif t == "pug": mist(c, foc * 1.2); mist(c, (g == 1) * 1.0); mist(c, w("orelhaE", "orelhaD", "pontaE", "pontaD")); mist(c, hd * suave(.20, .12, np.hypot(ax - s.olhos[0][0], q[:, 1] - s.olhos[0][1]) / s.c) * .75); mist(b * .8, cost * .4)
        if g == 0:                                                           # dentro da orelha
            for i, d in D:
                if s.P[i][0] != "ore" or s.P[i][4][2] != "ereta": continue
                (dr, fr) = s.P[i][2]; la = np.cross(dr, fr); la /= np.linalg.norm(la); n = np.cross(la, dr); u = (v - s.P[i][1]) @ dr / s.P[i][3]; xx = np.abs((v - s.P[i][1]) @ la) / s.P[i][4][0]; mist(hx("E9A693") if t != "pastor" else hx("C79A86"), W[:, OSSOS.index("orelha" + s.P[i][5][-1])].clip(0, 1) * 0 + suave(.1, .5, N @ n) * suave(.08, .2, u) * suave(.95, .75, u) * suave(.40, .26, xx / np.clip(1.15 - u, .1, 1)) * (d < .01 * H + .006))
        return np.clip(C, 0, 1)

    def solido(s, tipo, *a):
        """malhas miudas: bola(c, r3, n) e tubo(P, r)"""
        if tipo == "bola":
            c, r, n = a; th = np.linspace(0, np.pi, n // 2 + 1); ph = np.arange(n) * 2 * np.pi / n; v = A([[math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p)] for t in th for p in ph]); N = v / A(r); N /= np.linalg.norm(N, axis=1)[:, None]; F = [q for i in range(n // 2) for j in range(n) for q in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]; return v * A(r) + A(c), N, A(F)[:, ::-1]
        P, r, cima = a[0], a[1], a[2] if len(a) > 2 else (0, 1, 0); P = A(P, float); n = 12; k = len(P); r = np.broadcast_to(A(r, float) if np.ndim(r) == 2 else np.repeat(np.broadcast_to(r, k)[:, None], 2, 1), (k, 2)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; an = np.arange(n) * 2 * np.pi / n; V, N = [], []
        for i in range(k): u = np.cross(cima, T[i]); u = u if np.linalg.norm(u) > .05 else np.cross((1, 0, 0), T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); V.append(P[i] + r[i, 0] * np.cos(an)[:, None] * u + r[i, 1] * np.sin(an)[:, None] * w); q = np.cos(an)[:, None] / max(r[i, 0], 1e-4) * u + np.sin(an)[:, None] / max(r[i, 1], 1e-4) * w; N.append(q / np.linalg.norm(q, axis=1)[:, None])
        F = [q for i in range(k - 1) for j in range(n) for q in ((i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n), (i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n))]; m = k * n; V = np.concatenate(V + [P[:1], P[-1:]]); N = np.concatenate(N + [-T[:1], T[-1:]]); F += [(m, j, (j + 1) % n) for j in range(n)] + [(m + 1, (k - 1) * n + (j + 1) % n, (k - 1) * n + j) for j in range(n)]; return V, N, A(F)

    def exporta(s, saida):
        fl, fw, fh, fq, q0 = s.foc; ny = s.yf - fq + fh * .30; s.nariz = s.o + A([0, ny, s.frente(0, ny) + fw * .035])
        for q in s.olhos: q[2] = float(min(s.frente(q[0], q[1]), s.frente(q[0] * .8, q[1] + q[3] * .5) + q[3] * .25) - q[3] * .40)
        f = s.f; H = f["H"]; o = s.o; c = s.c; fl, fw, fh, fq, q0 = s.foc; S = []; passo = .0062 if H < .36 else .0040 + .0112 * H
        def poe(vnf, cor, mat, osso, tag="corpo"): v, N, F = vnf; W = np.zeros((len(v), len(OSSOS))); W[:, OSSOS.index(osso)] = 1; S.append([v, N, F, W, np.repeat(hx(cor)[None], len(v), 0) if isinstance(cor, str) else cor, mat, tag])
        for g in (0, 1): v, N, F, W, D = s.malha(g, passo if g == 0 else passo * .7); S.append([v, N, F, W, s.pinta(v, N, W, D, g), "m22_pelo", "corpo"])
        n = s.nariz; e = fw * .235; poe(s.solido("bola", n, (e * 1.15, e * .80, e * .80), 20), f["nariz"], "m22_nariz", "cabeca"); [poe(s.solido("bola", n + A([x * e * .55, -e * .12, e * .62]), (e * .26, e * .20, e * .22), 10), "0C090B", "m16_borracha", "cabeca") for x in (1, -1)]
        # boca: ceu da boca e fundo escuros, lingua que balanca, dentes
        poe(s.solido("bola", o + A([0, s.yf - fh * .20, s.zf + fl * .40]), (fw * .40, fh * .16, fl * .62 + fw * .20), 18), "5A1F2A", "m22_boca", "cabeca"); poe(s.solido("bola", o + A([0, q0 + fh * .11, s.zf * .85 + fl * .44]), (fw * .375, fh * .14, fl * .58 + fw * .20), 18), "7A2A36", "m22_boca", "mandibula")
        t = np.linspace(0, 1, 12); y = q0 + fh * .20; v, N, F = s.solido("tubo", [(0, y + fh * .10 * math.sin(u * 2.6) - fh * .04 * u, s.zf * .75 + (fl + fw * .26) * u) + A([0, o[1], o[2]]) for u in t], np.c_[fw * .24 * np.sqrt(np.clip(1 - t ** 5, .02, 1)), np.full(12, fh * .07)]); W = np.zeros((len(v), len(OSSOS))); u = suave(.25, .55, (v[:, 2] - o[2] - s.zf * .75) / (fl + fw * .26)); W[:, OSSOS.index("lingua")] = u; W[:, OSSOS.index("mandibula")] = 1 - u; S.append([v, N, F, W, np.repeat(hx("E86F7E")[None], len(v), 0), "m22_lingua", "corpo"])
        zd = s.zf + fl + fw * .10
        for x in (1, -1):
            for lado, yy, osso, sgn in ((.34, s.yf - fq * .9 - fh * .23, "cabeca", -1), (.27, q0 + fh * .16 - fq * .7, "mandibula", 1))[:2 if s.nome in ("BULLDOG",) else 1]: b0 = o + A([x * fw * lado * .80, yy, zd - fw * (.20 if sgn < 0 else -.06)]); b0 = b0 + A([0, sgn * fh * (.05 if s.nome == "ROTTWEILER" else 0), 0]); poe(s.solido("tubo", [b0, b0 + A([0, sgn * fh * .08, 0]), b0 + A([0, sgn * fh * .15, .003])], [fw * .040, fw * .031, fw * .006], (0, 0, 1)), "FFFBEF", "m22_dente", osso)
            for i in range(3): b0 = o + A([x * fw * (.06 + .075 * i), s.yf - fq - fh * .20, zd + fw * (.06 - .035 * i)]); poe(s.solido("bola", b0, (fw * .034, fh * .055, fw * .026), 8), "FFFBEF", "m22_dente", "cabeca")
        # acessorios presos aos ossos: o ator liga e desliga (tag)
        cc, pa, pg = s.colar; cc = A(cc); eixo = A([0, math.sin(pa), math.cos(pa)]); up = A([0, math.cos(pa), -math.sin(pa)]); R = pg * (1.10 if f["pelo"] < .4 else 1.48); an = np.linspace(0, 2 * np.pi, 41); V, N = [], []
        # raio da coleira medido na pele: encosta sem entrar
        def pele(d): r = np.linspace(.3 * pg, 3.2 * pg, 140); q = s.campo(cc + r[:, None] * d, 0)[0]; k = np.where(q > 0)[0]; return r[k[0]] if len(k) else R
        Ra = A([pele(math.cos(a) * A([1., 0, 0]) + math.sin(a) * up) for a in an]); Ra = np.convolve(np.pad(Ra[:-1], 3, "wrap"), np.ones(7) / 7, "valid"); Ra = np.append(Ra, Ra[0]); g = max(.010, .034 * H) * (1.0 if H > .5 else 1.25); PP = [cc + (Ra[i] + g * .28) * (math.cos(a) * A([1., 0, 0]) + math.sin(a) * up) for i, a in enumerate(an)]
        v, n_, F = s.solido("tubo", PP, np.c_[np.full(41, g), np.full(41, g * .42)], tuple(eixo)); v = v.copy(); poe((v, n_, F), "FFFFFF", "m22_couro", "pescoco", "coleira"); s.argola = PP[30] - up * g * 1.0; r = max(.014, .036 * H) * (1.5 if H < .5 else 1)
        poe(s.solido("tubo", [PP[30] + g * .9 * (math.cos(a) * A([1., 0, 0]) - (1 + math.sin(a)) * up) for a in np.linspace(0, 2 * np.pi, 13)], g * .16), "E9C25A", "m16_metal", "pescoco", "coleira"); m = s.argola - up * r * 1.05 + A([0, 0, .004]); [poe(s.solido("bola", m + A([dx * r * .85, dy * r * .42, 0]), (r * .46, r * .46, r * .16), 12), "F2C84A", "m16_metal", "pescoco", "coleira") for dx in (1, -1) for dy in (1, -1)]; poe(s.solido("bola", m, (r * .95, r * .44, r * .15), 14), "F2C84A", "m16_metal", "pescoco", "coleira")
        for i in range(0, 40, 4): poe(s.solido("bola", PP[i] + g * .40 * (PP[i] - cc) / np.linalg.norm(PP[i] - cc), (g * .42,) * 3, 8), "F4E7C2", "m16_metal", "pescoco", "tachas")
        fr = cc - up * (Ra[30] + g * .9)                                   # gravata borboleta e gravata comprida
        for x in (1, -1): poe(s.solido("tubo", [fr, fr + A([x * g * 2.2, 0, g * .6]), fr + A([x * g * 3.6, 0, 0])], np.c_[[g * .5, g * 1.5, g * 1.7], [g * .5, g * .7, g * .5]], (0, 0, 1)), "FFFFFF", "m16_pano", "pescoco", "borboleta")
        poe(s.solido("bola", fr + A([0, 0, g * .3]), (g * .7, g * .8, g * .7), 12), "DDDDDD", "m16_pano", "pescoco", "borboleta"); poe(s.solido("tubo", [fr, fr + A([0, -.06 * H, .03 * H]), fr + A([0, -.22 * H, .035 * H]), fr + A([0, -.26 * H, .03 * H])], np.c_[[g * .8, g * .9, g * 1.7, g * .2], [g * .5, g * .4, g * .4, g * .3]], (0, 0, 1)), "FFFFFF", "m16_pano", "pescoco", "gravata")
        tp = o + A([0, A(f["cranio"])[1] * c / 2 * .88, -c * .02]); k = c * .36                                                               # chapeus
        poe(s.solido("bola", tp + A([0, k * .02, 0]), (k * 1.0, k * .62, k * 1.05), 24), "FFFFFF", "m16_pano", "cabeca", "bone"); poe(s.solido("bola", tp + A([0, k * .04, k * .95]), (k * .80, k * .09, k * .75), 20), "DDDDDD", "m16_pano", "cabeca", "bone"); poe(s.solido("tubo", [tp + A([0, -.1 * k, 0]), tp + A([0, k * .55, 0])], k * .80, (0, 0, 1)), "FFFFFF", "m16_pano", "cabeca", "chef"); [poe(s.solido("bola", tp + A([k * .5 * math.cos(a), k * .85, k * .5 * math.sin(a)]), (k * .58, k * .52, k * .58), 14), "FFFFFF", "m16_pano", "cabeca", "chef") for a in np.arange(5) * 1.2566]
        poe(s.solido("bola", tp + A([0, -.02 * k, 0]), (k * 1.65, k * .10, k * 1.65), 28), "FFFFFF", "m16_pano", "cabeca", "chapeu"); poe(s.solido("tubo", [tp, tp + A([0, k * .75, 0]), tp + A([0, k * .85, 0])], [k * .88, k * .80, k * .5], (0, 0, 1)), "FFFFFF", "m16_pano", "cabeca", "chapeu"); poe(s.solido("tubo", [tp + A([0, k * .06, 0]), tp + A([0, k * .26, 0])], k * .90, (0, 0, 1)), "4A3A3A", "m16_pano", "cabeca", "chapeu")
        ex, ey, ez, er, _ = s.olhos[0]
        for x in (1, -1): poe(s.solido("tubo", [o + A([x * ex + er * 1.35 * math.cos(a), ey + er * 1.35 * math.sin(a), ez + er * .92]) for a in np.linspace(0, 2 * np.pi, 25)], er * .13, (0, 0, 1)), "FFFFFF", "m16_plastico", "cabeca", "oculos")
        poe(s.solido("tubo", [o + A([-ex + er * 1.3, ey, ez + er * .95]), o + A([ex - er * 1.3, ey, ez + er * .95])], er * .13), "FFFFFF", "m16_plastico", "cabeca", "oculos")
        w = f["torax"][0] * H; yb = s.J["peito"][1]
        for x in (1, -1): vb = s.solido("bola", (x * w * 1.18, yb - .06 * H, -.02 * H), (.075 * H, .13 * H, .15 * H), 18); poe(vb, "FFFFFF", "m16_pano", "lombo", "alforje")
        poe(s.solido("tubo", [(1.15 * w * math.cos(a), yb + (H * 1.0 - yb) * math.sin(a), -.02 * H) for a in np.linspace(0, np.pi, 15)], np.c_[np.full(15, .05 * H), np.full(15, .012 * H)], (0, 0, 1)), "DDDDDD", "m16_pano", "lombo", "alforje")
        b = b""; L = []
        def grava(x): nonlocal b; i = len(b); b += x.tobytes(); return i
        juntos = {}
        for v, N, F, W, C, mat, tag in S: juntos.setdefault((mat, tag), []).append((v, N, F, W, C))
        tri = 0
        for (mat, tag), Q in juntos.items():
            k = 0; FF = []
            for q in Q: FF.append(np.asarray(q[2]) + k); k += len(q[0])
            v, N, W, C = (np.concatenate([q[i] for q in Q]) for i in (0, 1, 3, 4)); F = np.concatenate(FF); ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= w.sum(1)[:, None]; tri += len(F)
            L.append(dict(mat=mat, tag=tag, n=len(v), i=F.size, v=grava(v.astype("<f4")), no=grava(N.astype("<f4")), c=grava(np.c_[C, np.ones(len(C))].astype("<f4")), uv=grava(v[:, :2].astype("<f4")), uv2=grava(np.c_[v[:, 2], np.full(len(v), H)].astype("<f4")), b=grava(ix.astype("<i4")), w=grava(w.astype("<f4")), ix=grava(F.astype("<i4"))))
        caixa = [np.min(S[0][0], 0).tolist(), np.max(S[0][0], 0).tolist()]
        json.dump(dict(nome=s.nome, H=H, L=f["L"] * H, cab=c, ossos=OSSOS, pai=PAI, junta={k: np.round(s.J[k], 5).tolist() for k in OSSOS}, centro_cab=(o - s.J["cabeca"]).tolist(), olhos=[[round(float(z), 5) for z in q] for q in s.olhos], iris=(hx(f.get("iris", "5A3218"))).tolist(), palpebra=(hx(f["base"]) * (.80 if s.nome not in ("ROTTWEILER", "PUG", "PASTOR") else 1.0) if s.nome not in ("PUG",) else hx("3A3032")).tolist(), sobr=(hx(f["base"]) * .42).tolist(), argola=np.round(s.argola, 5).tolist(), boca=np.round(s.nariz + A([0, -fh * .55, -fw * .35]), 5).tolist(), nariz=np.round(s.nariz, 5).tolist(), topo=np.round(tp, 5).tolist(), focinho=[float(q) for q in s.foc], orelha=f["orelha"][0], rabo=f["rabo"][0], larg=float(w.max() if False else f["torax"][0] * H), caixa=caixa, sup=L), open(f"{saida}/caes_{s.nome}.json", "w")); open(f"{saida}/caes_{s.nome}.bin", "wb").write(b); return s.nome, tri, len(b) // 1024


def um(a): return Cao(a[0]).exporta(a[1])
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    with ProcessPoolExecutor(4) as p:
        for r in p.map(um, [(n, sys.argv[1]) for n in (sys.argv[2:] or RACAS)]): print(*r)
