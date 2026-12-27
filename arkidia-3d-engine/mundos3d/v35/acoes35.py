"""acoes35.py - acoes de corpo inteiro (V3.5) e fisica de objetos, prontas para usar em qualquer plano.
Corpo: devolve a lista "corpo" (chaves [t, {...}]) no espaco do proprio personagem: x = esquerda dele, z = para a frente, y = altura do quadril (.62 = em pe).
Os pes sao postos em pontos fixos do chao: quem anda e o quadril, entao o pe nao escorrega.
Fisica: quebra(), bola() -> objetos "move" com uma chave por quadro (gravidade, quique, atrito, giro)."""
import json, math, os
import numpy as np
E0, D0 = [.13, 0, .02, 0, 8], [-.13, 0, -.02, 0, -8]
def k(t, **q): return [round(t, 3), q]
def soma(*L): return sorted([q for l in L for q in l], key=lambda q: q[0])
def arremessa(t, forca=1.0):                                              # solta em t: recua o peso, gira, estala o braco, o corpo passa e recupera
    return [k(t - .85), k(t - .62, quadril=[0, .60, -.02], gira=[0, -8, 0], torso=[2, -14, 0], cabeca=[0, 16, 0], uarmD=[-20, 0, -12], farmD=[-70, 0, 0], uarmE=[-20, 0, 8], farmE=[-40, 0, 0], peE=E0, peD=[-.14, 0, -.10, 0, -25]),
            k(t - .28, quadril=[-.05, .565, -.11], gira=[-4, -26, 3], torso=[-14, -30, 4], cabeca=[4, 46, -4], uarmD=[-60, 0, -98], farmD=[-105, 0, 0], maoD=[-30, 0, 0], uarmE=[-86, 0, 6], farmE=[-18, 0, 0], peE=[.14, .10, .10, -14, 6], peD=[-.15, 0, -.14, 0, -30]),
            k(t - .10, quadril=[.0, .55, .06], gira=[4, -4, 0], torso=[2, -6, 0], cabeca=[-2, 10, 0], uarmD=[-130, 0, -46], farmD=[-92, 0, 0], maoD=[-34, 0, 0], uarmE=[-40, 0, 14], farmE=[-60, 0, 0], peE=[.14, 0, .30, 0, 4], peD=[-.15, 0, -.14, 14, -20]),
            k(t, quadril=[.03, .545, .13], gira=[8, 14, -2], torso=[16, 16, -3], cabeca=[-10, -18, 0], uarmD=[-104, 0, -8], farmD=[-22, 0, 0], maoD=[14, 0, 0], uarmE=[10, 0, 18], farmE=[-80, 0, 0], peE=[.14, 0, .30, 0, 4], peD=[-.15, .01, -.12, 26, -14]),
            k(t + .16, quadril=[.04, .53, .18], gira=[10, 22, -3], torso=[26, 22, -4], cabeca=[-20, -26, 0], uarmD=[-46, 0, 22], farmD=[-34, 0, 0], maoD=[24, 0, 0], uarmE=[24, 0, 20], farmE=[-70, 0, 0], peE=[.14, 0, .30, 0, 4], peD=[-.14, .05, -.02, 34, -8]),
            k(t + .48, quadril=[.0, .595, .16], gira=[2, 4, 0], torso=[8, 4, 0], cabeca=[-6, -6, 0], uarmD=[-14, 0, -8], farmD=[-30, 0, 0], uarmE=[-4, 0, 10], farmE=[-34, 0, 0], peE=[.14, 0, .30, 0, 4], peD=[-.13, 0, .10, 0, -8]), k(t + .85, quadril=[0, .612, .2], gira=[0, 0, 0], peE=[.14, 0, .30, 0, 4], peD=[-.13, 0, .10, 0, -8])]
def recebe_tropeca(t, recuo=.62):                                          # bola no peito em t: espera, encolhe, dois passos cruzados para tras, bate o quadril, tenta se segurar
    R = recuo; ab = dict(uarmE=[-74, 0, -8], farmE=[-98, 0, -26], maoE=[-6, 0, 14], uarmD=[-74, 0, 8], farmD=[-98, 0, 26], maoD=[-6, 0, -14])
    return [k(t - .60), k(t - .34, quadril=[0, .575, .02], gira=[0, 0, 0], torso=[10, 0, 0], cabeca=[-6, 0, 0], uarmE=[-70, 0, 14], farmE=[-52, 0, 0], maoE=[-30, 0, 0], uarmD=[-70, 0, -14], farmD=[-52, 0, 0], maoD=[-30, 0, 0], peE=[.15, 0, .06, 0, 10], peD=[-.15, 0, -.06, 0, -12]),
            k(t - .04, quadril=[0, .56, .04], gira=[0, 0, 0], torso=[12, 0, 0], cabeca=[-4, 0, 0], uarmE=[-88, 0, 16], farmE=[-44, 0, 0], maoE=[-34, 0, 0], uarmD=[-88, 0, -16], farmD=[-44, 0, 0], maoD=[-34, 0, 0], peE=[.15, 0, .06, 0, 10], peD=[-.15, 0, -.06, 0, -12]),
            k(t + .08, quadril=[0, .565, -.10], gira=[-8, 0, 0], torso=[26, 0, 0], cabeca=[20, 0, 0], **ab, peE=[.15, 0, .06, -10, 10], peD=[-.15, .06, -.16, 12, -12]),
            k(t + .24, quadril=[-.03, .57, -R * .45], gira=[-12, 8, 3], torso=[4, 6, 4], cabeca=[4, -6, -6], **ab, peE=[.15, .015, .05, -22, 10], peD=[-.16, 0, -R * .72, 8, -16]),
            k(t + .40, quadril=[.02, .55, -R * .78], gira=[-10, -8, -4], torso=[-8, -8, -6], cabeca=[14, 8, 8], uarmE=[-62, 0, 52], farmE=[-60, 0, 0], maoE=[-40, 0, 0], uarmD=[-54, 0, 4], farmD=[-96, 0, 30], maoD=[0, 0, -10], peE=[.13, .10, -R * .55, 10, 14], peD=[-.16, 0, -R * .72, 0, -16]),
            k(t + .56, quadril=[.03, .535, -R], gira=[-14, -12, 2], torso=[-16, -10, 8], cabeca=[22, 14, -8], uarmE=[-30, 0, 86], farmE=[-26, 0, 0], maoE=[-50, 0, 0], uarmD=[-46, 0, 2], farmD=[-92, 0, 32], maoD=[0, 0, -10], peE=[.17, 0, -R - .16, 6, 18], peD=[-.16, 0, -R * .72, 0, -16]),
            k(t + .70, quadril=[.02, .55, -R + .06], gira=[4, -8, -2], torso=[20, -14, -4], cabeca=[2, 24, 4], uarmE=[-44, 0, 70], farmE=[-44, 0, 0], maoE=[-40, 0, 0], uarmD=[-42, 0, 2], farmD=[-92, 0, 32], maoD=[0, 0, -10], peE=[.17, 0, -R - .16, 0, 18], peD=[-.16, 0, -R * .72, -4, -16]),
            k(t + 1.0, quadril=[.0, .59, -R + .05], gira=[0, 0, 0], torso=[8, 26, 0], cabeca=[8, 46, 4], uarmE=[-26, 0, 40], farmE=[-54, 0, 0], maoE=[-20, 0, 0], uarmD=[-38, 0, 2], farmD=[-92, 0, 32], maoD=[0, 0, -10], peE=[.17, 0, -R - .16, 0, 18], peD=[-.16, 0, -R * .72, 0, -16])]
def agacha_pega(t, volta=.75, lado=0):                                      # mao no chao em t: joelhos na frente, calcanhar sobe, ergue com a perna e nao com as costas
    p1, p2 = [.13, 0, .10, 0, 10], [-.13, 0, -.12, 0, -10]
    return [k(t - .85), k(t - .62, quadril=[0, .625, .01], gira=[0, 0, 0], torso=[4, 0, 0], cabeca=[24, 0, 0], uarmE=[-4, 0, 8], farmE=[-18, 0, 0], uarmD=[-4, 0, -8], farmD=[-18, 0, 0], peE=p1, peD=p2),
            k(t - .26, quadril=[0, .40, -.05], gira=[12, 0, 0], torso=[30, -4, 0], cabeca=[8, 4, 0], uarmE=[-30, 0, 16], farmE=[-60, 0, 0], uarmD=[-34, 0, -6], farmD=[-30, 0, 0], maoD=[0, 0, 0], peE=p1, peD=[-.13, .035, -.12, 24, -10]),
            k(t, quadril=[-.02, .36, -.04], gira=[16, -4, 0], torso=[42, -14, 0], cabeca=[-6, 12, 0], uarmE=[-44, 0, 8], farmE=[-88, 0, -20], uarmD=[-52, 0, 0], farmD=[-14, 0, 0], maoD=[-10, 0, 0], peE=p1, peD=[-.13, .06, -.12, 42, -10]),
            k(t + .14, quadril=[-.02, .365, -.04], gira=[16, -4, 0], torso=[40, -12, 0], cabeca=[-4, 10, 0], uarmE=[-44, 0, 8], farmE=[-88, 0, -20], uarmD=[-52, 0, 0], farmD=[-20, 0, 0], maoD=[-10, 0, 0], peE=p1, peD=[-.13, .06, -.12, 42, -10]),
            k(t + .14 + volta * .45, quadril=[0, .47, .0], gira=[14, 0, 0], torso=[26, -2, 0], cabeca=[-8, 0, 0], uarmE=[-20, 0, 12], farmE=[-60, 0, 0], uarmD=[-34, 0, -2], farmD=[-70, 0, 6], maoD=[0, 0, 0], peE=p1, peD=[-.13, .02, -.12, 16, -10]),
            k(t + .14 + volta, quadril=[0, .632, .02], gira=[0, 0, 0], torso=[-2, 0, 0], cabeca=[8, 0, 0], uarmE=[-4, 0, 6], farmE=[-24, 0, 0], uarmD=[-30, 0, -4], farmD=[-88, 0, 10], maoD=[0, 0, 0], peE=p1, peD=p2),
            k(t + .40 + volta, quadril=[0, .615, .0], gira=[0, 0, 0], torso=[2, 0, 0], cabeca=[6, 0, 0], uarmE=[-3, 0, 5], farmE=[-18, 0, 0], uarmD=[-28, 0, -4], farmD=[-86, 0, 10], maoD=[0, 0, 0], peE=p1, peD=p2)]
def tropeca_cai_levanta(t, chao=1.05):                                      # a ponta do pe trava em t; tres apoios; maos no chao; joelho; levanta e sacode
    mao = dict(maoE=[-62, 0, 0], maoD=[-62, 0, 0]); T = t
    return ([k(T - .14), k(T, quadril=[0, .60, .12], gira=[10, 0, 0], torso=[14, 0, 0], cabeca=[-4, 0, 0], uarmE=[-50, 0, 14], farmE=[-50, 0, 0], uarmD=[34, 0, -14], farmD=[-40, 0, 0], peE=[.12, 0, .26, 0, 4], peD=[-.12, .03, -.08, 26, -4]),
            k(T + .16, quadril=[0, .575, .42], gira=[24, 0, 4], torso=[30, 0, 6], cabeca=[-26, 0, -6], uarmE=[-96, 0, 44], farmE=[-30, 0, 0], uarmD=[-60, 0, -66], farmD=[-24, 0, 0], peE=[.12, .02, .26, 34, 4], peD=[-.12, .05, .30, 20, -4]),
            k(T + .34, quadril=[0, .50, .82], gira=[34, 0, -4], torso=[34, 0, -4], cabeca=[-34, 0, 4], uarmE=[-112, 0, 30], farmE=[-24, 0, 0], uarmD=[-112, 0, -30], farmD=[-24, 0, 0], **mao, peE=[.13, .10, .60, 44, 4], peD=[-.12, 0, .92, 0, -4]),
            k(T + .56, quadril=[0, .30, 1.12], gira=[52, 0, 0], torso=[26, 0, 0], cabeca=[-40, 0, 0], uarmE=[-104, 0, 14], farmE=[-20, 0, 0], uarmD=[-104, 0, -14], farmD=[-20, 0, 0], **mao, peE=[.14, .04, .62, 58, 4], peD=[-.13, .03, .74, 52, -4]),
            k(T + .68, quadril=[0, .235, 1.16], gira=[58, 0, 0], torso=[26, 0, 0], cabeca=[-20, 0, 0], uarmE=[-104, 0, 18], farmE=[-48, 0, 0], uarmD=[-104, 0, -18], farmD=[-48, 0, 0], **mao, peE=[.14, .05, .62, 64, 4], peD=[-.13, .05, .66, 62, -4]),
            k(T + 1.05, quadril=[0, .265, 1.12], gira=[52, 0, 0], torso=[24, 0, 4], cabeca=[4, 0, 8], uarmE=[-96, 0, 14], farmE=[-26, 0, 0], uarmD=[-96, 0, -14], farmD=[-26, 0, 0], **mao, peE=[.14, .05, .62, 62, 4], peD=[-.13, .05, .66, 62, -4]),
            k(T + 1.45, quadril=[.02, .33, 1.04], gira=[30, 0, 0], torso=[20, 8, 0], cabeca=[-6, 0, 0], uarmE=[-50, 0, 6], farmE=[-46, 0, 0], maoE=[-20, 0, 0], uarmD=[-66, 0, -8], farmD=[-16, 0, 0], maoD=[-50, 0, 0], peE=[.14, 0, 1.24, 0, 6], peD=[-.13, .05, .70, 58, -4]),
            k(T + 1.90, quadril=[0, .52, 1.10], gira=[14, 0, 0], torso=[30, 0, 0], cabeca=[-10, 0, 0], uarmE=[-28, 0, 4], farmE=[-50, 0, 0], maoE=[0, 0, 0], uarmD=[-30, 0, -8], farmD=[-40, 0, 0], maoD=[0, 0, 0], peE=[.14, 0, 1.24, 0, 6], peD=[-.13, .06, .92, 30, -6]),
            k(T + 2.25, quadril=[0, .60, 1.14], gira=[2, 0, 0], torso=[24, 0, 0], cabeca=[14, 0, 0], uarmE=[-34, 0, 2], farmE=[-28, 0, 0], maoE=[0, 0, 0], uarmD=[-30, 0, -2], farmD=[-28, 0, 0], maoD=[0, 0, 0], peE=[.14, 0, 1.24, 0, 6], peD=[-.13, 0, 1.08, 0, -8])]
    + [k(T + 2.42 + .17 * i, quadril=[.01 * (-1) ** i, .60 + .004 * i, 1.15], gira=[2, 0, 0], torso=[24 - 4 * i, 5 * (-1) ** i, 0], cabeca=[12 - 2 * i, 0, 0], uarmE=[-34 + 14 * (i % 2), 0, 4], farmE=[-26 - 16 * (i % 2), 0, 0], maoE=[0, 0, 0], uarmD=[-20 - 14 * (i % 2), 0, -4], farmD=[-42 + 16 * (i % 2), 0, 0], maoD=[0, 0, 0], peE=[.14, 0, 1.24, 0, 6], peD=[-.13, 0, 1.08, 0, -8]) for i in range(4)]      # bate a poeira da calca
    + [k(T + 3.25, quadril=[.03, .618, 1.16], gira=[0, 0, 0], torso=[2, 10, 2], cabeca=[-2, 14, 5], uarmE=[-6, 0, 8], farmE=[-26, 0, 0], maoE=[0, 0, 0], uarmD=[-4, 0, -8], farmD=[-20, 0, 0], maoD=[0, 0, 0], peE=[.14, 0, 1.24, 0, 6], peD=[-.13, 0, 1.08, 0, -8])])
# ---------- fisica
def _q(ax, an): ax = np.array(ax) / (np.linalg.norm(ax) + 1e-9); return np.r_[math.cos(an / 2), ax * math.sin(an / 2)]
def _m(a, b): w, x, y, z = a; W, X, Y, Z = b; return np.array([w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W])
def _yxz(q, ant=None):                                                    # quaternio -> [giro, inclina, rola] em graus, sem pulo entre quadros
    w, x, y, z = q; sx = max(-1, min(1, 2 * (w * x - y * z))); a = [math.atan2(2 * (x * z + w * y), 1 - 2 * (x * x + y * y)), math.asin(sx), math.atan2(2 * (x * y + w * z), 1 - 2 * (x * x + z * z))]; a = [math.degrees(v) for v in a]
    return a if ant is None else [v + 360 * round((u - v) / 360) for v, u in zip(a, ant)]
def quebra(pasta, em, q0, vel, t, fim, ate=None, sem=2, fps=30, chao=.066, antes=None, W=None):
    """vaso inteiro ate t (chaves em antes), 17 cacos depois: cada um sai de onde estava no vaso inclinado, cai, quica, raspa e para deitado."""
    O = np.array(json.load(open(pasta + "/cacos35.json"))); r = np.random.default_rng(sem); em = np.array(em, float); vel = np.array(vel, float); M = {}; q0 = np.array(q0, float)
    def gira(q, v): w, u = q[0], q[1:]; return v + 2 * np.cross(u, np.cross(u, v) + w * v)
    for i, o in enumerate(O):
        p = em + gira(q0, o); fora = p - (em + gira(q0, np.array([0, .18, 0]))); fora /= np.linalg.norm(fora) + 1e-6; v = vel * .55 + fora * np.array([1.5, 1.1, 1.5]) * r.uniform(.6, 1.5) + np.array([0, r.uniform(.5, 1.7), 0]); w = r.normal(0, 9, 3); q = q0.copy(); K = [[0, *p, 0, 0, 0, .001], [round(t - .001, 4), *p, 0, 0, 0, .001]]; ant = None; h = 1 / (fps * 8); n = int((fim - t) * fps) + 1
        deitado = q
        for f in range(n + 1):
            ant = _yxz(q, ant); K.append([round(t + f / fps, 4), *[round(float(c), 4) for c in p], *[round(c, 2) for c in ant], 1.0])
            for _ in range(8):
                v[1] -= 9.8 * h; p = p + v * h; wn = np.linalg.norm(w)
                if wn > 1e-4: q = _m(_q(w, wn * h), q); q /= np.linalg.norm(q)
                nor = gira(q, np.array([o[0], 0, o[2]]) / (np.hypot(o[0], o[2]) + 1e-9)); alt = chao + .012 + .035 * (1 - abs(nor[1]))      # em pe o caco ocupa mais altura do que deitado
                if p[1] < alt:
                    p[1] = alt; forte = -v[1]; v[1] = forte * .30 if forte > .35 else 0; v[[0, 2]] *= .80 if forte > .35 else .975; w *= .72 if forte > .35 else .97
                    eixo = np.cross(nor, [0, 1 if nor[1] >= 0 else -1, 0]); w = w + eixo * (26 * h if np.linalg.norm(v) < 1.2 else 8 * h) * 6
                    if np.linalg.norm(v) < .06 and np.linalg.norm(eixo) < .12: w *= .6; v *= .6
        M["caco%d" % i] = dict(peca="caco35_%d" % i, chaves=K, sombra=False)
    M["vaso"] = dict(peca="vaso35", chaves=(antes or [[0, *em, 0, 0, 0, 1]]) + [[round(t, 4), *em, *[round(c, 2) for c in (antes[-1][4:7] if antes else [0, 0, 0])], .001]], sombra=False); return M
def voo(p0, p1, t0, t1, fps=30, giro=(500, 200, 0)):                        # arco com gravidade que sai de p0 em t0 e chega em p1 em t1
    p0, p1 = np.array(p0, float), np.array(p1, float); T = t1 - t0; v = (p1 - p0) / T + np.array([0, 4.9 * T, 0]); n = max(2, int(round(T * fps))); return [[round(t0 + T * i / n, 4), *[round(float(c), 4) for c in p0 + v * (T * i / n) - np.array([0, 4.9 * (T * i / n) ** 2, 0])], *[round(g * T * i / n, 1) for g in giro], 1.0] for i in range(n + 1)]
def quica(p0, v0, t0, fim, raio=.105, chao=.062, fps=30, e=.55):            # bola solta: quica, rola na direcao em que anda, perde forca
    p, v = np.array(p0, float), np.array(v0, float); K = []; h = 1 / (fps * 8); a = [0.0, 0.0, 0.0]
    for f in range(int((fim - t0) * fps) + 2):
        K.append([round(t0 + f / fps, 4), *[round(float(c), 4) for c in p], *[round(x, 1) for x in a], 1.0])
        for _ in range(8):
            v[1] -= 9.8 * h; p = p + v * h; a[1] += math.degrees(v[2] * h / raio); a[2] -= math.degrees(v[0] * h / raio)
            if p[1] < chao + raio: p[1] = chao + raio; v[1] = -v[1] * e if v[1] < -.4 else 0; v[[0, 2]] *= .90 if v[1] else .9985
    return K
# ---------- V3.5b: portal e abraco
def sai_do_portal(t, bate=.80):                                             # atravessa em t, dois passos tortos, bate o quadril no movel em t+.50 e apoia as maos; bate = distancia do quadril ate o movel
    B = bate
    return [k(t - .30, quadril=[0, .60, -.50], gira=[0, 0, 0], peE=[.12, 0, -.50, 0, 4], peD=[-.12, 0, -.60, 0, -4]),
            k(t, quadril=[0, .60, -.16], gira=[10, 6, 0], torso=[8, -10, 0], cabeca=[-6, 0, 0], uarmE=[-66, 0, 34], farmE=[-40, 0, 0], maoE=[-30, 0, 0], uarmD=[28, 0, -30], farmD=[-50, 0, 0], maoD=[0, 0, 0], peE=[.12, .16, .12, -16, 4], peD=[-.12, .02, -.42, 26, -4]),
            k(t + .17, quadril=[.02, .575, B * .38], gira=[16, -6, 4], torso=[18, 10, 5], cabeca=[-16, 0, -5], uarmE=[-58, 0, 76], farmE=[-24, 0, 0], maoE=[-40, 0, 0], uarmD=[-40, 0, -88], farmD=[-24, 0, 0], maoD=[-40, 0, 0], peE=[.13, 0, B * .55, 0, 6], peD=[-.12, .10, B * .05, 40, -4]),
            k(t + .34, quadril=[.0, .57, B * .78], gira=[18, 0, -3], torso=[26, 0, -3], cabeca=[-26, 0, 3], uarmE=[-92, 0, 36], farmE=[-26, 0, 0], maoE=[-50, 0, 0], uarmD=[-92, 0, -36], farmD=[-26, 0, 0], maoD=[-50, 0, 0], peE=[.13, .01, B * .55, 20, 6], peD=[-.14, .06, B * .80, -14, -8]),
            k(t + .50, quadril=[.0, .565, B], gira=[20, 0, 0], torso=[34, 0, 0], cabeca=[-30, 0, 0], uarmE=[-76, 0, 20], farmE=[-24, 0, 0], maoE=[-56, 0, 0], uarmD=[-76, 0, -20], farmD=[-24, 0, 0], maoD=[-56, 0, 0], peE=[.13, .04, B * .55, 34, 6], peD=[-.14, 0, B * .96, 0, -8]),
            k(t + .64, quadril=[.0, .55, B - .01], gira=[24, 0, 0], torso=[42, 0, 0], cabeca=[-44, 0, 0], uarmE=[-74, 0, 24], farmE=[-40, 0, 0], maoE=[-60, 0, 0], uarmD=[-74, 0, -24], farmD=[-40, 0, 0], maoD=[-60, 0, 0], peE=[.13, .06, B * .60, 40, 6], peD=[-.14, 0, B * .96, 0, -8]),
            k(t + 1.0, quadril=[.0, .60, B - .04], gira=[8, 0, 0], torso=[14, 0, 0], cabeca=[-18, 0, 0], uarmE=[-34, 0, 20], farmE=[-30, 0, 0], maoE=[-30, 0, 0], uarmD=[-34, 0, -20], farmD=[-30, 0, 0], maoD=[-30, 0, 0], peE=[.13, 0, B * .92, 0, 6], peD=[-.14, 0, B * .96, 0, -8])]
def abraca_erguendo(t, sobe=.15):                                           # dois elencos: (quem abraca, quem e abracado). Fecha em t, ergue em t+.28, sacode
    A = dict(uarmE=[-70, 0, -10], farmE=[-52, 0, -52], uarmD=[-70, 0, 10], farmD=[-52, 0, 52]); pe1 = dict(peE=[.17, 0, .10, 0, 12], peD=[-.17, 0, -.12, 0, -14])
    a = [k(t - .22, quadril=[0, .59, -.16], gira=[4, 0, 0], torso=[8, 0, 0], cabeca=[0, 0, 0], uarmE=[-72, 0, 42], farmE=[-24, 0, 0], uarmD=[-72, 0, -42], farmD=[-24, 0, 0], peE=[.16, 0, .02, 0, 10], peD=[-.16, .03, -.30, 18, -10]),
         k(t, quadril=[0, .545, .0], gira=[8, 0, 0], torso=[14, 0, 0], cabeca=[-4, 0, 12], **A, **pe1), k(t + .28, quadril=[0, .605, -.03], gira=[-7, 0, 0], torso=[-9, 0, 0], cabeca=[4, 0, 16], **A, **pe1)]
    b = [k(t - .22, quadril=[0, .62, -.04], gira=[-6, 0, 0], torso=[-8, 0, 0], cabeca=[-4, 0, 0], uarmE=[-30, 0, 24], farmE=[-60, 0, 0], maoE=[-40, 0, 0], uarmD=[-30, 0, -24], farmD=[-60, 0, 0], maoD=[-40, 0, 0], peE=[.13, 0, .02, 0, 8], peD=[-.13, 0, -.06, 0, -8])]
    rig = dict(uarmE=[-6, 0, 26], farmE=[-26, 0, 0], maoE=[-46, 0, 20], uarmD=[-6, 0, -26], farmD=[-26, 0, 0], maoD=[-46, 0, -20])
    b += [k(t, quadril=[0, .625, .0], gira=[0, 0, 0], torso=[0, 0, 0], cabeca=[-6, 0, -8], **rig, peE=[.10, 0, .02, 0, 6], peD=[-.10, 0, -.02, 0, -6]), k(t + .28, quadril=[0, .62 + sobe, .03], gira=[7, 0, 0], torso=[-3, 0, 0], cabeca=[-8, 0, -10], **rig, peE=[.09, sobe + .015, .03, 30, 6], peD=[-.09, sobe + .025, -.02, 36, -6])]
    for i in range(4):
        q = t + .46 + .17 * i; s = (-1) ** i; a.append(k(q, quadril=[.022 * s, .60, -.03], gira=[-7, 0, 5 * s], torso=[-9, 7 * s, 0], cabeca=[4, 0, 16], **A, **pe1)); b.append(k(q, quadril=[-.022 * s, .62 + sobe + .01 * s, .03], gira=[7, 0, -5 * s], torso=[-3, -4 * s, 0], cabeca=[-8, 0, -10 - 3 * s], **rig, peE=[.09 - .05 * s, sobe + .02, .03 + .06 * s, 30 + 8 * s, 6], peD=[-.09 - .05 * s, sobe + .03, -.02 - .06 * s, 36 - 8 * s, -6]))
    return a, b
def agarra_por_tras(t, sobe=.10):                                          # (quem agarra, quem e agarrado), os dois virados para a camera: fecha em t, ergue em t+.26, sacode; use toca nas maos (barriga do outro)
    P1 = dict(peE=[.18, 0, .04, 0, 12], peD=[-.18, 0, -.08, 0, -14]); A = dict(uarmE=[-60, 0, 30], farmE=[-60, 0, -30], uarmD=[-60, 0, -30], farmD=[-60, 0, 30])
    a = [k(t - .14, quadril=[0, .60, -.10], gira=[4, 0, 0], torso=[6, 0, 0], cabeca=[0, 0, 0], uarmE=[-66, 0, 40], farmE=[-52, 0, -16], uarmD=[-66, 0, -40], farmD=[-52, 0, 16], **P1), k(t, quadril=[0, .54, .02], gira=[8, 0, 0], torso=[10, 0, -4], cabeca=[-8, 0, -8], **A, **P1), k(t + .26, quadril=[0, .62, .0], gira=[-6, 0, 0], torso=[-5, 0, -5], cabeca=[4, 0, -9], **A, **P1)]
    R = dict(uarmE=[-10, 0, 10], farmE=[-46, 0, 0], maoE=[-30, 0, 0], uarmD=[-10, 0, -10], farmD=[-46, 0, 0], maoD=[-30, 0, 0])
    b = [k(t - .14, quadril=[0, .60, 0], gira=[0, 0, 0], torso=[-2, 0, 0], cabeca=[0, 0, 0], **R, peE=[.13, 0, .03, 0, 8], peD=[-.13, 0, -.05, 0, -8]), k(t, quadril=[0, .59, .03], gira=[4, 0, 0], torso=[8, 0, 0], cabeca=[-10, 0, 0], **R, peE=[.13, 0, .03, 0, 8], peD=[-.13, 0, -.05, 0, -8]), k(t + .26, quadril=[0, .62 + sobe, .0], gira=[-8, 0, 0], torso=[-4, 0, 3], cabeca=[2, 0, 5], **R, peE=[.14, sobe + .10, .22, -10, 8], peD=[-.14, sobe + .02, .06, 20, -8])]
    for i in range(5): q = t + .42 + .16 * i; s = (-1) ** i; a.append(k(q, quadril=[.025 * s, .615, 0], gira=[-6, 0, 4 * s], torso=[-5, 5 * s, -5], cabeca=[4, 0, -9 + 3 * s], **A, **P1)); b.append(k(q, quadril=[.03 * s, .62 + sobe + .008 * s, 0], gira=[-8, 0, 5 * s], torso=[-4, 4 * s, 3], cabeca=[2, 0, 5 - 4 * s], **R, peE=[.14, sobe + .06 + .06 * s, .14 + .12 * s, -4, 8], peD=[-.14, sobe + .06 - .06 * s, .14 - .12 * s, 6, -8]))
    return a, b
