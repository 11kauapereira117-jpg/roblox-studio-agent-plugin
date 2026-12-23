"""Magia e destruicao em 3D: portal, vortice, espiral, raio, explosao, papeis, destrocos, faiscas e aura.

No plano do roteiro: "magia": [{"tipo": "portal", "em": [x, y, z], "raio": 1.6, "cor": "4FF0A0", "giro": 0, "t": 0, "idade": 0}].
t = segundo do plano em que comeca; idade = segundos que o efeito ja tinha (imagem parada ou plano que continua outro).
quadro(lista, t) devolve o que o Godot desenha: "luzes" (sprites somados, uma chamada) e "solidos" (caixas com sombra, uma chamada).
  luz:    [tipo, semente, x, y, z, r, g, b, forca, ...]  tipo 0 bola, 1 estrela, 2 portal, 3 vortice, 4 onda, 5 risco, 6 fita, 7 fogo e fumaca
          + [largura, altura, giro]            de frente para a camera
          + [ux, uy, uz, vx, vy, vz]           plano fixo (portal, vortice, onda, fita)
          + [dx, dy, dz, largura]              risco do ponto na direcao dada
  solido: [x, y, z, sx, sy, sz, rx, ry, rz, r, g, b]"""
import math
import random

sen, cos, TAU = math.sin, math.cos, math.tau


def _cor(h):
    return [round((int(h[i:i + 2], 16) / 255) ** 2.2, 4) for i in (0, 2, 4)]


def _claro(c, k):
    return [round(a + (1 - a) * k, 4) for a in c]


def _suave(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def _plano(giro, inclina, r):
    """Eixos de um disco em pe virado para giro (0 = para a camera em -y), deitando com inclina."""
    a, b = math.radians(giro), math.radians(inclina)
    return [r * cos(a), r * sen(a), 0, -r * sen(a) * -sen(b), r * cos(a) * sen(b), r * cos(b)]


def portal(m, t, L, X):
    r0, c, sem = m.get("raio", 1.5), _cor(m.get("cor", "4FF0A0")), m.get("semente", 1)
    r = r0 * _suave(t / .5) * (1 + .02 * sen(t * 5))
    x, y, z = m["em"]
    p = _plano(m.get("giro", 0), 0, 1)
    L.append([2, sem, x, y, z, *c, 1.0, *_plano(m.get("giro", 0), 0, r * 1.35)])
    rnd = random.Random(sem)
    for i in range(m.get("n", 70)):
        a0, v, v2, s = rnd.random() * TAU, rnd.uniform(.5, 1.1), rnd.uniform(.3, 1), rnd.uniform(.02, .055)
        u = (t * v + rnd.random()) % 1
        a, q = a0 + t * 1.8 + u * .8, r * (.97 + .55 * u * v2)
        px, pz, f = cos(a) * q, sen(a) * q - .5 * u * u * v2, -.30 * u * v2
        dx, dz = -sen(a) * r * .22 * (1 - u), cos(a) * r * .22 * (1 - u)
        L.append([5, i, x + px * p[0] + f * p[1], y + px * p[1] - f * p[0], z + pz, *_claro(c, .35), 1.5 * (1 - u), dx * p[0], dx * p[1], dz, s * r0])
    L.append([0, 0, x - .5 * p[1], y - .5 * p[0], z - r0 * .98, *c, .55, r * 2.6, r * .7, 0])


def vortice(m, t, L, X):
    r, x, y, z = m.get("raio", 9) * _suave(t / 1.2), *m["em"]
    L.append([3, m.get("semente", 1), x, y, z, *_cor(m.get("cor", "9A5CFF")), 1.0, *_plano(m.get("giro", 0), m.get("inclina", 0), r)])


def espiral(m, t, L, X):
    """Fita de agua ou energia que sobe girando."""
    c, h, r, x, y, z = _cor(m.get("cor", "38C8FF")), m.get("altura", 3.2), m.get("raio", 1.1), *m["em"]
    rnd, n = random.Random(m.get("semente", 1)), 64
    cresce = _suave(t / .9)
    for fita in range(m.get("fitas", 2)):
        ant = None
        for i in range(n + 1):
            u = i / n
            if u > cresce:
                break
            a = fita * math.pi + u * TAU * 1.7 + t * 2.6
            q = r * (1.05 - .45 * u + .06 * sen(u * 19 + t * 6))
            p = (x + q * cos(a), y + q * sen(a), z + h * u + .05 * sen(a * 3 + t * 4))
            if ant:
                m_, d = [(e + f) / 2 for e, f in zip(ant, p)], [(f - e) / 2 for e, f in zip(ant, p)]
                L.append([6, i, *m_, *c, 1.0, 0, 0, -r * .27 * (1 - .5 * u) * min(1, u * 9 + .25) * min(1, (cresce - u) * 9 + .15), *d])
            ant = p
    for i in range(46):
        u, a, k = (t * rnd.uniform(.4, .9) + rnd.random()) % 1, rnd.random() * TAU, rnd.uniform(.9, 1.6)
        q = r * k * (1 - .3 * u)
        L.append([0 if i % 3 else 1, i, x + q * cos(a + t * 2), y + q * sen(a + t * 2), z + h * u, *_claro(c, .5), 1.3 * sen(u * math.pi), *(rnd.uniform(.05, .13),) * 2, 0])


def raio(m, t, L, X):
    """Descarga de em ate alvo; muda de forma dez vezes por segundo."""
    c, a, b = _cor(m.get("cor", "7AB8FF")), m["em"], m["alvo"]
    forca = m.get("forca", 1.0)
    comp = math.dist(a, b)

    def traco(p, q, larg, rnd, nivel):
        n = max(4, int(math.dist(p, q) * 1.9))
        ant, d = p, [f - e for e, f in zip(p, q)]
        for i in range(1, n + 1):
            u = i / n
            j = comp * .038 * (1 if i < n else 0) * (1 if nivel == 0 else .7)
            k = [e + f * u + rnd.uniform(-j, j) for e, f in zip(p, d)]
            v = [(f - e) * 1.06 for e, f in zip(ant, k)]
            L.append([5, i, *ant, *c, 1.3 * forca, *v, larg * 6]), L.append([5, i, *ant, *_claro(c, .85), 3.0 * forca, *v, larg])
            if nivel == 0 and rnd.random() < .22:
                f = [k[w] + v[w] * 2.2 + rnd.uniform(-.16, .16) * comp for w in range(3)]
                traco(k, f, larg * .55, rnd, 1)
            ant = k
    for s in range(m.get("ramos", 1)):
        traco(a, b, m.get("largura", .05), random.Random(m.get("semente", 1) * 97 + s * 13 + int(t * 10)), 0)
    L.append([0, 0, *b, *c, 1.1 * forca, comp * .30, comp * .30, 0]), L.append([0, 0, *a, *_claro(c, .4), 1.0 * forca, comp * .14, comp * .14, 0])


def explosao(m, t, L, X):
    c, e, x, y, z = _cor(m.get("cor", "FF8A1E")), m.get("esc", 1.0), *m["em"]
    k = 1 - math.exp(-3.2 * t)
    L.append([0, 0, x, y, z, *_claro(c, .5), 3.0 * math.exp(-5 * t), 3.6 * e, 3.6 * e, 0])
    L.append([4, 1, x, y, m.get("chao", 0) + .05, *c, 1.3 * math.exp(-2.4 * t), 5 * e * k, 0, 0, 0, 5 * e * k, 0])
    rnd = random.Random(m.get("semente", 1))
    for i in range(26):                                                 # fogo que vira fumaca
        a, b, v, g = rnd.random() * TAU, rnd.uniform(-.1, 1.4), rnd.uniform(.25, 1.25) * e, rnd.random()
        q, fogo = v * k, max(0, 1 - t / (.35 + .75 * g))
        cor = [f * fogo + h * (1 - fogo) for f, h in zip([v * (1 - .55 * g * (j > 0)) for j, v in enumerate(c)], _cor("5A4C5C"))]
        L.append([7, i, x + cos(a) * cos(b) * q, y + sen(a) * cos(b) * q, z + sen(b) * q + .5 * t, *cor, max(0, min(1, 1.9 - 1.1 * t)) * (1 + 1.0 * fogo), *(e * (.45 + .5 * g) * (.5 + k),) * 2, g * 6])
    for i in range(54):
        a, b, v = rnd.random() * TAU, rnd.uniform(-.1, 1.3), rnd.uniform(1.2, 3.4) * e
        d = [cos(a) * cos(b), sen(a) * cos(b), sen(b)]
        p = [x + d[0] * v * k, y + d[1] * v * k, max(.03, z + d[2] * v * k - 1.6 * t * t)]
        L.append([5, i, *p, *_claro(c, rnd.uniform(0, .5)), 2.2 * math.exp(-1.7 * t), *[q * .55 * e * math.exp(-2.2 * t) for q in d], .06 * e])
    destrocos(dict(m, n=m.get("n", 34)), t, L, X)


def destrocos(m, t, L, X):
    """Pedacos voando de verdade: sobem, giram, caem e quicam. flutua=1: ficam no ar em volta do ponto."""
    e, x, y, z, rnd, chao = m.get("esc", 1.0), *m["em"], random.Random(m.get("semente", 1) + 7), m.get("chao", 0)
    cores = [_cor(q) for q in m.get("cores", ("B8AA94", "9C8E7C", "D2C6B0", "7E7266"))]
    for i in range(m.get("n", 30)):
        a, v, s = rnd.random() * TAU, rnd.uniform(.8, 3.4) * e, rnd.uniform(.07, .30) * e * (1 if i % 5 else 1.7)
        vz, gx, gy, gz = rnd.uniform(2.4, 7.5) * e ** .5, *[rnd.uniform(-420, 420) for _ in range(3)]
        dim, cor = [s * rnd.uniform(.6, 1.3) for _ in range(3)], cores[i % len(cores)]
        if m.get("flutua"):
            q = m.get("raio", 2.0) * rnd.uniform(.6, 1.25)
            p = [x + q * cos(a + t * .5), y + q * sen(a + t * .5), z + rnd.uniform(-.2, 1) * m.get("altura", 2.4) + .12 * sen(t * 2 + i)]
            g = [w * (.2 + .12 * t) for w in (gx, gy, gz)]
        else:
            cai = 2 * vz / 9.8 + max(0, z - chao) / max(1, vz)
            w = min(t, cai)
            p = [x + cos(a) * v * w * .9, y + sen(a) * v * w * .9, max(chao + s * .45, z + vz * w - 4.9 * w * w)]
            g = [q * w for q in (gx, gy, gz)]
        X.append([*p, *dim, *g, *cor])


def papeis(m, t, L, X):
    """Folhas soltas rodando em volta do ponto."""
    x, y, z, rnd, c = *m["em"], random.Random(m.get("semente", 1) + 3), _cor(m.get("cor", "F6EEDC"))
    r, h = m.get("raio", 2.2), m.get("altura", 3.4)
    for i in range(m.get("n", 40)):
        a, q, v, u = rnd.random() * TAU, r * rnd.uniform(.45, 1.3), rnd.uniform(.5, 1.2), (rnd.random() + t * .10) % 1
        s = m.get("tamanho", .26) * rnd.uniform(.8, 1.2)
        w = a + t * 1.3 * v
        X.append([x + q * cos(w), y + q * sen(w), z + h * u, s * .72, s, .006, *[rnd.uniform(0, 360) + t * rnd.uniform(-160, 160) for _ in range(3)], *[k * rnd.uniform(.86, 1) for k in c]])


def faiscas(m, t, L, X):
    """Pontos de luz no ar da cena inteira (vagalume, po magico, brasa que sobe)."""
    x, y, z, rnd = *m["em"], random.Random(m.get("semente", 1) + 11)
    cs, (ax, ay, az) = [_cor(q) for q in m.get("cores", (m.get("cor", "FFD98A"),))], m.get("area", (6, 6, 3))
    for i in range(m.get("n", 60)):
        px, py, u, v, s = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random(), rnd.uniform(.05, .16) * m.get("sobe", 1), rnd.uniform(.03, .085) * m.get("tamanho", 1)
        w = (u + t * v) % 1
        k = sen(w * math.pi) * (.6 + .4 * sen(t * 5 + i))
        L.append([1 if i % 4 == 0 else 0, i, x + ax * px + .2 * sen(t + i), y + ay * py + .2 * cos(t * .8 + i), z + az * w, *_claro(cs[i % len(cs)], .25), 1.6 * k, *(s * (2.6 if i % 4 == 0 else 1.3),) * 2, 0])


def aura(m, t, L, X):
    """Circulo no chao com fachos de energia subindo em volta de alguem."""
    c, r, x, y, z = _cor(m.get("cor", "FFC83C")), m.get("raio", .9) * _suave(t / .4), *m["em"]
    L.append([4, 2, x, y, z + .03, *c, 1.4, r * 1.5, 0, 0, 0, r * 1.5, 0])
    rnd = random.Random(m.get("semente", 1) + 5)
    for i in range(m.get("n", 40)):
        a, v = rnd.random() * TAU, rnd.uniform(.7, 1.5)
        u = (rnd.random() + t * v) % 1
        q = r * rnd.uniform(.85, 1.1)
        L.append([5, i, x + q * cos(a), y + q * sen(a), z + u * m.get("altura", 2.2), *_claro(c, .3), 1.2 * sen(u * math.pi), 0, 0, rnd.uniform(.25, .6), .028])


TIPOS = dict(portal=portal, vortice=vortice, espiral=espiral, raio=raio, explosao=explosao, destrocos=destrocos, papeis=papeis, faiscas=faiscas, aura=aura)


def quadro(lista, t):
    L, X = [], []
    for m in lista:
        u = t - m.get("t", 0)
        if u >= 0 and u <= m.get("dura", 1e9):
            TIPOS[m["tipo"]](m, u + m.get("idade", 0), L, X)
    return dict(luzes_magia=[[round(v, 4) for v in q] for q in L], solidos=[[round(v, 4) for v in q] for q in X])
