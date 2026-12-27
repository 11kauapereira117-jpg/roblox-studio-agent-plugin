"""direcao35.py: acontecimentos fisicos prontos para qualquer episodio. Tudo devolve pecas para o "move" do plano, em tempo do FILME; corta(mv, t0) passa para o tempo do plano.
suga: objeto escorrega, levanta e entra em espiral num ponto | solta: voa com gravidade, quica, gira e para no chao | desliza: movel empurrado que patina e balanca | bandeiras: varal batendo no vento
junta: emenda dois trechos | luz_portal: as tres luzes que pintam gente e parede | cam: camera com nome da intencao"""
import math, random
FPS = 30
def _p(t, p, r=(0, 0, 0), e=1.0): return [round(t, 4), *[round(float(c), 4) for c in p], *[round(float(c), 1) for c in r], round(max(.001, e), 4)]
def suga(p0, boca, t0, dur, voltas=.6, giro=(300, 220, 90), raio=.35, ini=0.0, treme=.012, e=1.0):    # treme parado de ini ate t0, depois acelera ate a boca
    K = [_p(ini, p0, e=e)]; n = max(1, int((t0 - ini) * FPS))
    for i in range(1, n + 1): u = i / n; K.append(_p(ini + (t0 - ini) * u, [p0[0] + treme * u * math.sin(i * 2.3), p0[1] + treme * u * abs(math.sin(i * 1.7)), p0[2] - .04 * u * u], (4 * u * math.sin(i * 1.9), 5 * u * math.sin(i * 2.7), 0), e))
    a = K[-1][1:4]; m = max(3, int(dur * FPS))
    for i in range(1, m + 1):
        u = i / m; w = u ** 2.1; an = voltas * 6.283 * u; r = raio * math.sin(math.pi * u) * (1 - .4 * u); K.append(_p(t0 + dur * u, [a[0] + (boca[0] - a[0]) * w + r * math.cos(an) * u, a[1] + (boca[1] - a[1]) * u ** 1.3 + r * math.sin(an), a[2] + (boca[2] - a[2]) * w], [g * u ** 1.4 for g in giro], e * (1 if u < .85 else 1 - (u - .85) / .15)))
    return K + [_p(t0 + 99, boca, giro, .001)]
def solta(p0, v0, t0, fim=9.9, alto=.03, chao=.066, giro=(400, 300, 0), e=1.0, quica=.38, r0=(0, 0, 0), deita=None, paredes=None):   # deita = angulos finais em repouso
    p = list(p0); v = list(v0); r = list(r0); g = list(giro); K = []; h = 1 / (FPS * 6); par = 0; t = t0
    while t < min(fim, t0 + 2.4):
        K.append(_p(t, p, r, e))
        for _ in range(6):
            v[1] -= 9.8 * h; p = [p[i] + v[i] * h for i in range(3)]; r = [r[i] + g[i] * h for i in range(3)]
            if p[1] < chao + alto:
                p[1] = chao + alto; v[1] = -v[1] * quica if v[1] < -.5 else 0; v[0] *= .72 if v[1] else .985; v[2] *= .72 if v[1] else .985; g = [q * (.55 if v[1] else .96) for q in g]
                if deita and not v[1]: r = [r[i] + (deita[i] + 360 * round((r[i] - deita[i]) / 360) - r[i]) * .035 for i in range(3)]; g = [0, 0, 0]
        t += 1 / FPS
    return K + [_p(t0 + 99, p, r, e)]
def junta(*L):                                                              # [K1, K2...]: cada trecho vale ate o comeco do seguinte
    R = []
    for i, K in enumerate(L): lim = L[i + 1][0][0] if i + 1 < len(L) else 1e9; R += [q for q in K if q[0] < lim - .0005]
    return R
def desliza(p0, p1, t0, dur=.55, giro=0.0, tomba=16.0, g0=0.0, antes=None):  # pancada: sai rapido, levanta nas pernas da frente, cai e trava
    K = list(antes or [_p(-9, p0, (g0, 0, 0))]) + [_p(t0, p0, (g0, 0, 0))]
    for i in range(1, int((dur + .4) * FPS) + 1):
        s = i / FPS; u = min(1, s / dur); w = 1 - (1 - u) ** 2.6; a = tomba * math.sin(math.pi * min(1, s / (dur * .8))) if s < dur * .8 else -3.0 * math.exp(-(s - dur * .8) * 11) * math.sin((s - dur * .8) * 34); K.append(_p(t0 + s, [p0[0] + (p1[0] - p0[0]) * w, p0[1] + .42 * math.sin(math.radians(abs(a))), p0[2] + (p1[2] - p0[2]) * w], (g0 + giro * w, a, 0)))
    return K + [_p(t0 + 99, p1, (g0 + giro, 0, 0))]
def bandeiras(em, forca, t0, t1, n=13, larg=3.4, barriga=.20):              # forca(t): -1 puxa para a parede (succao), +1 sopra para a camera, 0 parada
    R = {}
    for i in range(n):
        q = (i + .5) / n; y = -barriga * (1 - (2 * q - 1) ** 2); K = []; t = t0
        while t <= t1 + .001: f = forca(t); K.append(_p(t, [em[0] - larg / 2 + larg * q, em[1] + y, em[2] + .004], (10 * f * math.sin(t * 17 + i * 1.3), -(78 * f + 16 * abs(f) * math.sin(t * 31 + i * 2.1)) + 3 * math.sin(t * 2.2 + i), 8 * f * math.sin(t * 23 + i)))); t += 1 / FPS
        R["BD%d" % i] = dict(peca="bandeira35_%d" % (i % 5), sombra=False, chaves=K)
    return dict(R, BDC=dict(peca="corda35", sombra=False, chaves=[_p(-9, em), _p(99, em)]))
def corta(mv, t0): return {n: dict(o, chaves=[[round(q[0] - t0, 4), *q[1:]] for q in o["chaves"]]) for n, o in mv.items()}
def luz_portal(em, forca, cor="4FB2FF"):                                    # contorno forte atras + rebatida no chao e no rosto; forca em tempo do plano
    m = lambda k: [[t, round(f * k, 3)] for t, f in forca]
    return [dict(em=[em[0], em[1] + .3, em[2] + .45], cor=cor, forca=m(1.0), alcance=5.2, pisca=.14, sombra=False), dict(em=[em[0] + .9, .5, em[2] + 1.9], cor=cor, forca=m(.42), alcance=3.4, pisca=.2, sombra=False), dict(em=[em[0] - 1.5, 1.9, em[2] + 1.6], cor=cor, forca=m(.36), alcance=3.2, pisca=.16, sombra=False)]
