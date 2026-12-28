"""Mesma conta de ondas do material m22_agua38 / cena38.gd, para o ep.py: o que boia fica exatamente em cima da agua desenhada. golpes = [[t do filme, x, z, forca]]"""
import math
e_ = math.exp; ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, (x - a) / (b - a))))
def alt(x, z, t, golpes=()):
    y = .020 * math.sin(x * 1.7 + t * 1.9) + .017 * math.sin(z * 2.1 - t * 2.3) + .011 * math.sin((x + z) * 3.3 + t * 3.1)
    for t0, gx, gz, A in golpes:
        s = t - t0
        if s <= 0 or s > 4: continue
        d = math.hypot(x - gx, z - gz); q = (d - 2.8 * s) / .55
        y += A * e_(-.7 * s) / math.sqrt(1 + 1.2 * d) * e_(-q * q) * math.cos(4.5 * (d - 2.8 * s)) * ss(0, .12, s) - .9 * A * e_(-d * d / .30) * e_(-5 * s) * ss(0, .05, s) + .8 * A * e_(-d * d / .10) * e_(-((s - .42) / .16) ** 2)
    return y
def balsa(px, pz, meio, golpes, dur, nivel, rap=6.0, mola=.13, ganho=1.0, fps=30, sub=8):
    """Coisa larga boiando: altura e inclinacao puxadas pela agua, com peso (mola): sobe atrasada e balanca depois da onda. Volta f(t) = (x, y, z, incl, rola) em graus."""
    h = 1 / fps / sub; mx, mz = meio; s = [0.0] * 3; v = [0.0] * 3; R = []; t = -.5
    while t < dur + .5:
        R.append((px(t), nivel + s[0], pz(t), -math.degrees(s[2]), math.degrees(s[1])))
        for _ in range(sub):
            x, z = px(t), pz(t); a = lambda dx, dz: alt(x + dx, z + dz, t, golpes); L = [a(-mx, 0), a(mx, 0), a(0, -mz), a(0, mz), a(0, 0)]
            for i, al in enumerate((sum(L) / 5, ganho * (L[1] - L[0]) / (2 * mx), ganho * (L[3] - L[2]) / (2 * mz))): w = (rap * 1.5, rap, rap)[i]; m = (.45, mola, .22)[i]; v[i] += (w * w * (al - s[i]) - 2 * m * w * v[i]) * h; s[i] += v[i] * h
            t += h
    return lambda t: R[max(0, min(len(R) - 1, round((t + .5) * fps)))]
def preso(f, p, giro=0.0):                                                  # ponto preso na balsa -> [x, y, z, giro, incl, rola]
    def q(t):
        x, y, z, a, b = f(t); A, B = math.radians(a), math.radians(b); X, Y = p[0] * math.cos(B) - p[1] * math.sin(B), p[0] * math.sin(B) + p[1] * math.cos(B); return [x + X, y + Y * math.cos(A) - p[2] * math.sin(A), z + Y * math.sin(A) + p[2] * math.cos(A), giro, a, b]
    return q
def em_cima(K, f, em, giro, topo, base, t0, ate, acompanha=.45, passo=30):
    """Pessoa em pe na balsa. K = poses do plano; em = (x, z) FIXO do boneco no plano; base = (x, z) dos pes na balsa; topo = altura do tampo. Pes e quadril andam com o tampo; o tronco inclina so uma parte (ele tenta ficar em pe)."""
    from vida import aval
    g = math.radians(giro); cg, sg = math.cos(g), math.sin(g); R = []; a = min(K[0][0], -.1)
    for i in range(int((ate + .15 - a) * passo) + 1):
        t = a + i / passo; d = {p: aval(K, p, t) for p in K[0][1]}; B = f(t + t0)
        for p in ("quadril", "peE", "peD"):
            lx, ly, lz = d[p][:3]; wx, wz = base[0] + lx * cg + lz * sg, base[1] - lx * sg + lz * cg; w = preso(f, (wx, topo + (ly if p != "quadril" else 0), wz))(t + t0); w[1] += ly if p == "quadril" else 0
            dx, dz = w[0] - em[0], w[2] - em[1]; d[p][0], d[p][1], d[p][2] = dx * cg - dz * sg, w[1], dx * sg + dz * cg
        d["gira"][0] += acompanha * (B[3] * cg - B[4] * sg); d["gira"][2] += acompanha * (B[3] * sg + B[4] * cg); R.append([round(t, 4), d])
    return R
def boia(p, v, t0, golpes, nivel, raio, fim, giro=(300, 200, 0), arrasto=1.1, deita=False, fps=30, balsa_=None, deck=(1.12, .86, .15)):
    """Objeto leve jogado: voa, cai na agua, afunda, volta e fica boiando. Volta (chaves, instante em que toca a agua)."""
    p, v = list(p), list(v); K = []; h = 1 / fps / 6; toca = None; r = [0.0, 0.0, 0.0]; t = t0
    while t < fim:
        K.append([round(t, 4), *[round(q, 4) for q in p], *[round(q, 1) for q in r], 1])
        for _ in range(6):
            s = nivel + alt(p[0], p[2], t, golpes); fu = max(0, min(1, (s - p[1] + raio) / (2 * raio)))
            if fu > 0 and toca is None and v[1] < 0: toca = t
            v[1] += (-9.8 + 19.0 * fu - 5.5 * fu * v[1]) * h; k = math.exp(-arrasto * fu * h); v[0] *= k; v[2] *= k
            if fu > 0: e = .12; v[0] -= 9.8 * fu * h * (alt(p[0] + e, p[2], t, golpes) - alt(p[0] - e, p[2], t, golpes)) / (2 * e); v[2] -= 9.8 * fu * h * (alt(p[0], p[2] + e, t, golpes) - alt(p[0], p[2] - e, t, golpes)) / (2 * e)
            for i in range(3): p[i] += v[i] * h
            if balsa_:                                                      # a balsa e solida: quem cai em cima quica e rola; quem encosta por fora e empurrado
                bx, by, bz, bi, br = balsa_(t); dx, dz = p[0] - bx, p[2] - bz; topo = by + deck[2] + dx * math.tan(math.radians(br)) - dz * math.tan(math.radians(bi)) + raio
                if abs(dx) < deck[0] + raio and abs(dz) < deck[1] + raio and by - .25 < p[1] < topo:
                    if p[1] > topo - .16 and abs(dx) < deck[0] and abs(dz) < deck[1]: p[1] = topo; v[1] = abs(v[1]) * .35 if v[1] < -.6 else 0; v[0] -= 7 * math.sin(math.radians(br)) * h + v[0] * 1.2 * h; v[2] += 7 * math.sin(math.radians(bi)) * h - v[2] * 1.2 * h
                    elif deck[0] + raio - abs(dx) < deck[1] + raio - abs(dz): p[0] = bx + math.copysign(deck[0] + raio, dx); v[0] = math.copysign(abs(v[0]) * .3, dx)
                    else: p[2] = bz + math.copysign(deck[1] + raio, dz); v[2] = math.copysign(abs(v[2]) * .3, dz)
            m = math.exp(-2.2 * h) if fu > 0 else 1; giro = tuple(q * m for q in giro)
            for i in range(3): r[i] += giro[i] * h
            if fu > 0 and deita: r[1] -= math.remainder(r[1], 180) * 5 * h; r[2] -= math.remainder(r[2], 180) * 5 * h
            t += h
    return K, toca
