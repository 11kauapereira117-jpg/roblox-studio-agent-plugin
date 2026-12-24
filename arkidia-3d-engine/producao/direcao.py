"""DIRECAO AUTOMATICA: historia.json (texto com deixas) -> roteiro completo, com lugares, marcacao, cameras, cortes, luz e musica.

python3 direcao.py episodios/X/historia.json [saida.json]      Nao abre o Blender: usa os mapas de biblioteca/mapas (godot/mapear.py).

A mesma historia da sempre o mesmo roteiro, entao planos prontos continuam valendo. Formato e deixas: producao/HISTORIA.md"""
import json
import math
import os
import random
import re
import sys
import zlib
from collections import Counter

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PESSOAS = ("LEO", "HELENA", "NINO", "BIA", "TUTA", "ROSA", "IARA", "CHICO", "PAI")
ACOES = ("parado", "andar", "correr", "dancar", "ponta_pes", "freio")
ROSTOS = ("alegre", "atento", "pavor", "triste", "consolo", "alivio", "duvida", "vazio")
GESTOS = ("acenar", "bater", "medo", "abracar", "abertos", "apontar", "segurar", "psiu", "telefone", "cabeca", "fuga", "boca", "comemorar", "pensar", "ombros", "guarda", "cochichar", "empurrar", "cobrir", "puxar")
ESTILOS = ("animado", "duro", "robo", "mole")
BICHO = ("rondar", "apontar", "tocar", "encarar", "vigiar")
SONS = ("batida", "grave", "susto", "rosnado", "coracao", "grilos", "passaros", "ronco", "panela", "pedra", "rugido", "relogio", "impacto", "freada", "toque", "tv", "disco", "queda")
CLIMAS = ("misterio", "alegre", "tensao", "travesso", "jantar", "ternura", "disco", "perseguicao", "nenhuma")
VEL = {"andar": .0285, "correr": .098, "ponta_pes": .022, "freio": .03}
LARGOS = {"abertos", "ombros", "comemorar", "cobrir", "medo", "fuga", "acenar", "guarda"}          # gestos que pedem espaco dos lados
TENSO = {"pavor", "vazio", "duvida"}
# olhar: angulos da camera com cenario construido atras (0 = para o fundo); zona: onde ficam os atores
LUGARES = {
    "cidade_dia": dict(olhar=32, zona=(-3.0, 3.0, -8, 24), fora=1, som="passaros"),
    "cidade_festa": dict(olhar=30, zona=(-2.8, 2.8, -4, 14), fora=1),
    "rua_dia": dict(olhar=24, zona=(-1.0, 3.6, -2, 9), fora=1, som="passaros"),
    "rua_noite": dict(olhar=24, zona=(-1.0, 3.6, -2, 9), fora=1, som="grilos", luz=dict(watts=[34, 150])),
    "corredor_noite": dict(olhar=8, zona=(-.7, .7, -2.6, 4)),
    "sala_noite": dict(olhar=26, zona=(-1.7, 1.7, -2.9, -1.2), luz=dict(watts=[9, 0], lado=-1)),
    "quarto_noite": dict(olhar=38, zona=(-1.7, .3, -1.6, .9), luz=dict(watts=[16, 14])),
    "cozinha_noite": dict(olhar=14, zona=(-2.2, 2.2, -.9, .9), luz=dict(chave=1.8, contra=1)),
    "jantar_noite": dict(olhar=25, zona=(-2.6, 2.6, -3.0, 3.0), luz=dict(watts=[14, 14])),
}
# altura do quadro (m) e altura do alvo, por enquadramento: vale igual em pe e deitado
QUADRO = {"detalhe": (1.05, 1.36, (30, 36)), "perto": (1.55, 1.26, (27, 33)), "medio": (2.25, 1.08, (23, 28)), "inteiro": (3.0, .98, (20, 25)), "aberto": (4.8, 1.5, (18, 22)), "aereo": (11, .9, (20, 24))}
ABRE = {"detalhe": 2.8, "perto": 2.6, "medio": 3.2, "inteiro": 4.5, "aberto": 8, "aereo": 14}
VOZES = {"pt": dict(mistura={"pm_alex": .75, "am_fenrir": .25}, tom=1.0), "en": dict(mistura={"am_michael": .55, "am_fenrir": .45}, tom=0)}


class Erro(SystemExit):
    pass


class Mapa:
    def __init__(self, nome):
        m = json.load(open(f"{MOTOR}/biblioteca/mapas/{nome}.json"))
        self.x0, self.y0, self.p, self.chao = m["x0"], m["y0"], m["passo"], m["chao"]
        self.m = [[int(c, 16) for c in r] for r in m["linhas"]]

    def em(self, x, y):
        i, j = int((x - self.x0) / self.p), int((y - self.y0) / self.p)
        return self.m[j][i] if x >= self.x0 and y >= self.y0 and j < len(self.m) and i < len(self.m[0]) else None

    def piso(self, x, y):
        return self.chao[int((y - self.y0) / self.p) // 2][int((x - self.x0) / self.p) // 2] / 100

    def livre(self, x, y, r=.55, nivel=True, giro=None):
        """Cabe uma pessoa: nada em volta e o piso na mesma altura. giro: de frente para a camera, so a largura dos bracos conta."""
        if giro is not None:
            c, d = math.cos(math.radians(giro)), math.sin(math.radians(giro))
            z = self.em(x, y) is not None and self.piso(x, y)
            for a in (-.5, -.4, -.3, -.2, -.1, 0, .1, .2, .3, .4, .5):
                for b in (-.32, -.2, -.1, 0, .1, .2, .32):
                    X, Y = x + c * a + d * b, y - d * a + c * b
                    if self.em(X, Y) != 0 or abs(self.piso(X, Y) - z) > .031:
                        return False
            return True
        if self.em(x, y) is None:
            return False
        z = self.piso(x, y)
        n = math.ceil(r / self.p)
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                if a * a + b * b <= n * n:
                    q = self.em(x + a * self.p, y + b * self.p)
                    if q is None or q or nivel and abs(self.piso(x + a * self.p, y + b * self.p) - z) > .031:
                        return False
        return True

    def ve(self, a, b):
        """Linha de visao de a ate b (x, y, z). Fora do mapa nao ha nada construido no caminho."""
        n = max(2, int(math.dist(a[:2], b[:2]) / self.p))
        for i in range(n + 1):
            x, y, z = (p + (q - p) * i / n for p, q in zip(a, b))
            q = self.em(x, y)
            if q and q & (1 if z < .7 else 2 if z < 1.7 else 4 if z < 2.85 else 0):
                return False
        return True

    def cabe_camera(self, p):
        return all(self.ve(p, (p[0] + a, p[1] + b, p[2])) for a in (-.25, .25) for b in (-.25, .25))


def dado(*xs):
    return random.Random(zlib.crc32(repr(xs).encode()))


def deixas(txt, onde):
    """'{LEO correr pavor; som susto}' -> lista de comandos conferidos."""
    r = []
    for c in filter(None, (x.strip() for x in txt.split(";"))):
        q, *v = c.split()
        if q in PESSOAS or q in ("MONSTRO", "MONTANHA"):
            e = {}
            for w in v:
                if q == "MONSTRO" and w in BICHO or q in PESSOAS and w in ACOES:
                    e["acao"] = w
                elif w in ROSTOS and q in PESSOAS:
                    e["rosto"] = w
                elif w in GESTOS and q in PESSOAS:
                    e["gesto"] = w
                elif w in ESTILOS:
                    e["estilo"] = w
                elif w == "sai":
                    e["sai"] = 1
                elif w == "treme":
                    e["treme"] = .5
                elif w in ("dorme", "acorda", "ergue") and q == "MONTANHA":
                    e["acao"] = w
                elif w.startswith("olha:") and w[5:] in (*PESSOAS, "MONSTRO"):
                    e["olha"] = w[5:]
                else:
                    raise Erro(f"{onde}: nao conheco {w!r} em {c!r}")
            r.append((q, e))
        elif q == "plano" and v and v[0] in QUADRO or q == "som" and v and v[0] in SONS or q == "musica" and v and v[0] in CLIMAS or q == "mostra" and v and all(x in (*PESSOAS, "MONSTRO", "MONTANHA", "todos") for x in v):
            r.append((q, v))
        elif q == "povo" and v and v[0].isdigit():
            r.append((q, [int(v[0]), v[1] if len(v) > 1 and v[1] in ("andar", "dancar", "parado") else "parado", next((w for w in v[1:] if w in ROSTOS), "alegre")]))
        elif q in ("pisca", "apaga"):
            r.append((q, v))
        elif q == "pausa" and v:
            r.append((q, float(v[0])))
        else:
            raise Erro(f"{onde}: deixa desconhecida {c!r}")
    return r


class Diretor:
    def __init__(self, h):
        self.h = h
        self.deitado = h.get("formato", "vertical") == "horizontal"
        self.asp = 16 / 9 if self.deitado else 9 / 16
        self.lingua = h.get("idioma", "pt")
        self.ritmo = h.get("palavras_por_plano", 8.5 if self.deitado else 5.5)
        self.planos, self.musica, self.usos, self.palcos, self.ids = [], [], [], [], Counter()
        self.avisos = []

    # ---- palco ------------------------------------------------------------------------------------
    def mundo(self, x, y):
        c, a = self.centro, math.radians(self.eixo)
        return c[0] + math.cos(a) * x + math.sin(a) * y, c[1] - math.sin(a) * x + math.cos(a) * y

    def vagas(self, n):
        """Lugares do elenco no palco: (lado, fundo)."""
        f, e = min(n, 4), 1.6 if LUGARES[self.lugar].get("fora") else 1.45 if self.largo else 1.2
        r = [((i - (f - 1) / 2) * e, .45 * (i % 2) if f > 2 else 0) for i in range(f)]
        return r + [((i - (n - f - 1) / 2) * 1.6 + .2, 1.9) for i in range(n - f)]

    def achar_palco(self, lugar, elenco, corre, bicho, sem):
        L, m = LUGARES[lugar], self.mapa
        x0, x1, y0, y1 = L["zona"]
        rnd, melhor = dado("palco", *sem), None
        frente = 1.0 + corre
        for _ in range(900):
            self.centro, self.eixo = (rnd.uniform(x0, x1), rnd.uniform(y0, y1)), rnd.uniform(-L["olhar"], L["olhar"]) * .8
            if not all(m.livre(*self.mundo(*v), giro=None if L.get("fora") else self.eixo) for v in self.vagas(len(elenco))):
                continue
            if bicho and not any(m.livre(*self.mundo(s * 1.1, 3.0), .6, False) for s in (-1, 1)):
                continue
            passos = [m.livre(*self.mundo(v[0], -k * .4), .45) for v in self.vagas(len(elenco)) for k in range(1, int(corre / .4) + 1)]
            anda = sum(passos) / len(passos) if passos else 1
            a = self.mundo(0, 0)
            d = next((k * .25 for k in range(4, 33) if not m.ve((*a, 1.4), (*self.mundo(0, -k * .25), 1.4))), 8)
            fundo = next((k * .5 for k in range(2, 30) if not m.ve((*a, 1.4), (*self.mundo(0, k * .5), 1.4))), 15)
            novo = min([math.dist(self.centro, c) for l, c in self.palcos if l == lugar] or [4])
            nota = 5 * anda + min(d, frente + 4) * .8 + min(fundo, 8) * .12 + min(novo, 6) * .7 + rnd.random()
            if melhor is None or nota > melhor[0]:
                melhor = nota, self.centro, self.eixo
        if melhor is None:
            raise Erro(f"{lugar}: nao cabem {len(elenco)} personagens" + (" e o monstro" if bicho else "") + ". Use menos gente nesta cena.")
        _, self.centro, self.eixo = melhor
        self.palcos.append((lugar, self.centro))

    # ---- camera -----------------------------------------------------------------------------------
    def alvo_de(self, quem):
        P = [self.lugar_de[n] for n in quem]
        k = max(self.tam.get(n, 1) for n in quem)
        return sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P), k, P

    def camera(self, quem, tipo, tenso, dur, sem):
        """Testa dezenas de cameras prontas contra o mapa e fica com a que mostra bem e menos repete as ultimas."""
        L, m, rnd = LUGARES[self.lugar], self.mapa, dado("cam", *sem)
        x, y, k, P = self.alvo_de(quem)
        z0 = min(p[2] for p in P)
        ordem = [tipo] + [t for t in ("inteiro", "medio", "perto", "aberto", "detalhe") if t != tipo]
        move = next((n for n in quem if self.atores[n].get("acao") in VEL), None)
        anda = VEL[self.atores[move]["acao"]] * 24 * dur if move else 0
        for t in ordem:
            H, z, (l0, l1) = QUADRO[t]
            larg = max(math.dist(a, b) for a in P for b in P) if len(P) > 1 else 0
            H, z = max(H * k, (larg + 1.35 * k) / self.asp), z * k if k < 1.6 else z * k * 1.10
            if len(P) > 1:
                z = max(z, min(1.35, H * .30))
            op = []
            for az in (-42, -30, -18, -8, 0, 8, 18, 30, 42):
                if abs(self.eixo + az) > L["olhar"] + 14:
                    continue
                a = math.radians(self.eixo + az)
                for el, zc in (("baixa", .42), ("olhos", 1.32), ("alta", 2.25)) if t != "aereo" else (("ave", 7.5),):
                    for mv in ("entra", "sai", "lado", "sobe", "firme"):
                        le = rnd.uniform(l0, l1)
                        while le >= 14.5:
                            D = H * le / 24
                            cz = z0 + zc * (1 if k < 1.5 else 1.1)
                            de = [x - math.sin(a) * D, y - math.cos(a) * D, cz]
                            al = [x, y, z0 + z]
                            terco = 0
                            if self.deitado and len(P) == 1 and t in ("detalhe", "perto", "medio"):       # regra dos tercos
                                terco = (1 if az <= 0 else -1) * H * self.asp * .13
                                al[0] += math.cos(a) * terco
                                al[1] -= math.sin(a) * terco
                            ate, al2 = list(de), list(al)
                            f = min(1, dur / 2.2)
                            if mv in ("entra", "sai"):
                                q = (.17 if tenso else .11) * f
                                ate = [de[i] + (al[i] - de[i]) * q if i < 2 else de[i] + (al[i] - de[i]) * q * .5 for i in range(3)]
                                if mv == "sai":
                                    de, ate = ate, de
                            elif mv == "lado":
                                s = rnd.choice((-1, 1)) * .30 * f * max(1, H / 2.4)
                                ate[0] += math.cos(a) * s
                                ate[1] -= math.sin(a) * s
                            elif mv == "sobe":
                                ate[2] += .35 * f * (1 if el == "baixa" else -1)
                            if self.serve(de, ate, al, quem, P, anda, k, t, al2, le):
                                break
                            le -= 2.5
                        else:
                            continue
                        c = (t, az // 15, el, mv)
                        u = self.usos[-8:]
                        nota = rnd.random() * 1.2 - 2.2 * sum(q[1:3] == c[1:3] for q in u[-3:]) - 1.3 * sum(q[3] == mv for q in u[-2:]) - 1.0 * sum(q[2] == el for q in u[-2:]) - 1.5 * sum(q == c for q in u)
                        nota += (.7 if tenso and el == "baixa" else 0) + (.5 if not tenso and el == "olhos" else 0) - (.8 if el == "alta" and t in ("detalhe", "perto") else 0) - (.6 if mv == "firme" and dur > 1.6 else 0) - (l0 - min(l0, le)) * .12
                        nota -= .025 * max(max(0, self.desvio(n, de) - 28) for n in quem) if all(n in PESSOAS for n in quem) else 0
                        if abs(az) < 6 and self.usos and self.usos[-1][1] == 0:
                            nota -= 1
                        nota -= self.cortados(de, al, le, quem, math.dist(de[:2], (x, y))) + self.cortados(ate, al2, le, quem, math.dist(de[:2], (x, y)))
                        op.append((nota, len(op), c, de, ate, al, al2, le))
            if op:
                _, _, c, de, ate, al, al2, le = max(op)
                self.usos.append(c)
                r = [round(v, 3) for v in de], [round(v, 3) for v in ate], [round(v, 3) for v in al], [round(v, 3) for v in al2]
                cam = dict(de=r[0], ate=r[1], alvo=r[2], alvo2=r[3], lente=round(le, 1), foco=quem[0], abertura=ABRE[t], giro=round(rnd.uniform(3, 6.5) * rnd.choice((-1, 1)) if tenso and rnd.random() < .6 else rnd.uniform(-1.6, 1.6), 1))
                if tenso and t in ("detalhe", "perto") and rnd.random() < .5:
                    cam["tremor"] = .003
                if move:
                    cam["segue"] = move
                return cam
        if len(quem) > 1:                                                      # comodo apertado: enquadra menos gente
            return self.camera(quem[:-1], tipo, tenso, dur, sem)
        raise Erro(f"{self.lugar}: nenhuma camera enxerga {', '.join(quem)}: use menos gente ou outro lugar ({sem})")

    def rosto_de(self, n):
        """Quanto o personagem vira em relacao ao eixo da cena: so quando olha para alguem."""
        e = self.atores[n]
        if e.get("olha") not in self.lugar_de:
            return 0
        p, q = self.lugar_de[n], self.lugar_de[e["olha"]]
        a = math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1]))) + self.eixo
        return round(max(-48, min(48, (a + 180) % 360 - 180)), 1)

    def desvio(self, n, c):
        """Angulo entre o rosto e a camera."""
        p = self.lugar_de[n]
        a = math.degrees(math.atan2(c[0] - p[0], -(c[1] - p[1]))) + self.eixo - self.rosto_de(n)
        return abs((a + 180) % 360 - 180)

    def cortados(self, c, al, le, quem, longe):
        """Pessoas que nao sao o assunto e ficam partidas na borda do quadro: feio, ainda mais se estao na frente."""
        eixo, meia, r = math.atan2(al[0] - c[0], al[1] - c[1]), math.atan(12 / le * self.asp), 0
        for n, q in self.lugar_de.items():
            if n in quem or n == "MONTANHA":
                continue
            d = max(.3, math.dist(c[:2], q[:2]))
            a = abs((math.atan2(q[0] - c[0], q[1] - c[1]) - eixo + math.pi) % (2 * math.pi) - math.pi)
            larg = math.atan(.6 * self.tam.get(n, 1) / d)
            if a - larg < meia < a + larg:
                r += .8 if d > longe + .3 else 2
        return r

    def fechado(self, c, al, le):
        """Dentro de casa a camera so pode ver parede: as bordas do quadro nao passam do fim do cenario."""
        d = [al[i] - c[i] for i in range(3)]
        h = math.atan2(d[0], d[1])
        for s in (-1, -.5, 0, .5, 1):
            a, r = h + s * math.atan(12 / le * self.asp) * 1.04, 0
            while True:
                r += .1
                x, y = c[0] + math.sin(a) * r, c[1] + math.cos(a) * r
                q = self.mapa.em(x, y)
                if q is None:
                    return False
                if q & 6 == 6:
                    break
        return True

    def serve(self, de, ate, al, quem, P, anda, k, t="", al2=None, le=24):
        m = self.mapa
        f = math.radians(self.eixo)
        for c in (de, ate, *([(de[0] - math.sin(f) * anda, de[1] - math.cos(f) * anda, de[2])] if anda else [])):
            if not LUGARES[self.lugar].get("fora") and c[2] > 2.55 or not m.cabe_camera(c):
                return False
            for n, q in self.lugar_de.items():                            # nao entra em ninguem nem fica com alguem na frente
                if n == "MONTANHA":
                    continue
                r = math.dist(c[:2], q[:2])
                if r < .75 * self.tam.get(n, 1):
                    return False
                if n not in quem and c[2] < 2.0:
                    for p in P:
                        dx, dy = p[0] - c[0], p[1] - c[1]
                        u = ((q[0] - c[0]) * dx + (q[1] - c[1]) * dy) / max(1e-6, dx * dx + dy * dy)
                        if 0 < u < .92 and math.dist(q[:2], (c[0] + dx * u, c[1] + dy * u)) < .72:
                            return False
        if t in ("detalhe", "perto", "medio"):                                # nunca pelas costas
            for n in quem:
                if n in PESSOAS and self.desvio(n, de) > 62:
                    return False
        if not LUGARES[self.lugar].get("fora") and not (self.fechado(de, al, le) and self.fechado(ate, al2, le)):
            return False
        if anda:
            return m.ve(de, (*P[0][:2], P[0][2] + 1.4))
        return all(m.ve(c, (p[0], p[1], p[2] + h * k)) for c in (de, ate) for p in P for h in (.9, 1.45))

    # ---- texto ------------------------------------------------------------------------------------
    def partir(self, linha, onde):
        """Linha -> (quem fala, palavras, {indice: deixas}). Corta nas deixas, nas barras e onde a frase respira."""
        quem = "narrador"
        g = re.match(r"\s*([a-z_]+):\s", linha)
        if g:
            quem, linha = g.group(1), linha[g.end():]
        W, C = [], {}
        for x in re.findall(r"\{[^}]*\}|\||[^\s{}|]+", linha):
            if x[0] == "{":
                C.setdefault(len(W), []).extend(deixas(x[1:-1], onde))
            elif x == "|":
                C.setdefault(len(W), [])
            else:
                W.append(x)
        if len(W) in C and W:
            C.setdefault(max([i for i in C if i < len(W)], default=0), []).extend(C.pop(len(W)))
        for a, b in zip(sorted({0, *C, len(W)}), sorted({0, *C, len(W)})[1:]):
            if W and b - a < 2 and a:
                raise Erro(f"{onde}: corte curto demais em {' '.join(W[a:b])!r}")
        cortes = sorted({0, *C, len(W)})
        for a, b in zip(cortes, cortes[1:]):                              # trecho comprido ganha mais cortes
            u = a
            while b - u > self.ritmo * 1.55:
                op = [i for i in range(u + 3, b - 2) if i - u <= self.ritmo * 1.5]
                i = max(op, key=lambda i: (1.6 if W[i - 1][-1] in ".!?;:" else 1.1 if W[i - 1][-1] in ",-" else .35 if W[i].lower() in ("and", "but", "when", "that", "who", "where", "e", "mas", "que", "quando") else 0) - abs(i - u - self.ritmo) / self.ritmo)
                C.setdefault(i, None)                                     # None: corte so de camera
                u = i
        C.setdefault(0, [])
        return quem, W, C

    # ---- cenas ------------------------------------------------------------------------------------
    def cena(self, i, c):
        onde = f"cena {i + 1}"
        self.lugar = c["lugar"]
        if self.lugar not in LUGARES:
            raise Erro(f"{onde}: lugar {self.lugar!r} nao existe. Existem: {', '.join(LUGARES)}")
        self.mapa = Mapa(self.lugar)
        linhas = [self.partir(l, f"{onde}, linha {n + 1}") for n, l in enumerate(c["texto"])]
        todas = [d for d in deixas(c.get("entra", ""), onde)] + [d for _, _, C in linhas for i_ in sorted(C) for d in C[i_] or []]
        elenco = list(dict.fromkeys(n for n, _ in todas if n in PESSOAS))
        bicho = any(n == "MONSTRO" for n, _ in todas)
        self.largo = any(e.get("gesto") in LARGOS or e.get("acao") == "dancar" for _, e in todas if isinstance(e, dict))
        corre = max([VEL.get(e.get("acao"), 0) * 24 * 3.0 for n, e in todas if n in PESSOAS] or [0])
        sem = (self.h["titulo"], self.lugar, *elenco, c["texto"][0][:40])
        self.achar_palco(self.lugar, elenco or ["x"], min(corre, 6), bicho, sem)
        self.atores, self.lugar_de, self.tam, self.povo = {}, {}, {}, None
        self.vaga = dict(zip(elenco, self.vagas(len(elenco))))
        lado = dado("bicho", *sem).choice((-1, 1))
        self.vaga_bicho = next(((s * 1.1, 3.0) for s in (lado, -lado) if self.mapa.livre(*self.mundo(s * 1.1, 3.0), .6, False)), (0, 3.0))
        self.aplicar(deixas(c.get("entra", ""), onde), {})
        self.nova = True
        if c.get("musica"):
            self.clima = c["musica"]
            if self.clima not in CLIMAS:
                raise Erro(f"{onde}: musica {self.clima!r} nao existe")
        for n, (quem, W, C) in enumerate(linhas):
            self.linha(quem, W, C, f"{onde}, linha {n + 1}")

    def aplicar(self, ds, p):
        """Atualiza quem esta em cena e devolve os que mudaram."""
        mudou = []
        for q, v in ds:
            if q in PESSOAS or q in ("MONSTRO", "MONTANHA"):
                if v.get("sai"):
                    self.atores.pop(q, None)
                    self.lugar_de.pop(q, None)
                    continue
                if q == "MONTANHA":
                    if not self.lugar.startswith("cidade"):
                        raise Erro("MONTANHA so existe na cidade")
                    self.atores[q] = dict(acao={"dorme": "dormir", "ergue": "erguer"}.get(v.get("acao"), "dormir"), olhos=0 if v.get("acao", "dorme") == "dorme" else 1)
                    self.lugar_de[q], self.tam[q] = (0, 86, 0), 14
                    mudou.append(q)
                    continue
                e = self.atores.get(q) or (dict(acao="encarar") if q == "MONSTRO" else dict(acao="parado", rosto="alegre"))
                if v.get("acao") and v["acao"] != e.get("acao") or v.get("rosto") and "gesto" not in v:
                    e.pop("gesto", None)
                    e.pop("treme", None)
                e = {**e, **v}
                self.atores[q] = e
                x, y = self.mundo(*(self.vaga_bicho if q == "MONSTRO" else self.vaga[q]))
                self.lugar_de[q] = (x, y, self.mapa.piso(x, y))
                if q == "MONSTRO":
                    self.tam[q] = (1.7 if LUGARES[self.lugar].get("fora") else .95) * 1.42
                mudou.append(q)
            elif q == "musica":
                self.clima = v[0]
            elif q == "som":
                p.setdefault("sons", []).append([v[0], 0])
            elif q == "povo":
                self.povo = v
            elif q == "pisca":
                p["pisca"] = [float(x) for x in v] or [.15, .5]
            elif q == "apaga":
                p["apaga"] = float(v[0]) if v else .3
            elif q == "plano":
                p["_tipo"] = v[0]
            elif q == "mostra":
                p["_quem"] = [n for n in self.atores if n != "MONTANHA"] if v == ["todos"] else v
            elif q == "pausa":
                p["_pausa"] = v
        return mudou

    def linha(self, quem, W, C, onde):
        voz = self.h.get("vozes", {}).get(quem, {})
        txt = " ".join(W)
        k = f"{zlib.crc32((self.lugar + txt + repr(sorted((i, repr(d)) for i, d in C.items()) if not W else '')).encode()) % 60466176:06x}"[-6:]
        self.ids[k] += 1
        base = f"p{k}" + (str(self.ids[k]) if self.ids[k] > 1 else "")
        marcos = sorted(C)
        for j, a in enumerate(marcos):
            b = marcos[j + 1] if j + 1 < len(marcos) else len(W)
            p = dict(id=base + ("" if j == 0 else "abcdefghijklmnopqrstuvwxyz"[j - 1]), cena=self.lugar)
            mudou = self.aplicar(C[a] or [], p)
            if j:
                p["junto"], p["falas"] = f"#{a}", []
            else:
                p["falas"] = [dict(quem=quem, texto=txt, vel=voz.get("vel", self.h.get("vel", 1.0 if self.lingua == "en" else 1.12)))] if W else []
            pausa = p.pop("_pausa", 0)
            if not W:
                p["minimo"] = max(.6, pausa or 1.2)
            elif pausa:
                p["sobra"] = pausa
            dur = max(.7, (b - a) / (2.55 if self.lingua == "en" else 2.9)) if W else p["minimo"]
            self.plano(p, mudou, voz.get("ator"), dur, (base, j))
            self.planos.append(p)
            if self.clima != (self.musica[-1][1] or "nenhuma" if self.musica else ""):
                self.musica.append([p["id"], None if self.clima == "nenhuma" else self.clima, {"tensao": .5, "perseguicao": .5, "misterio": .45}.get(self.clima, .40)])
        falta = next((p for p in reversed(self.planos) if "junto" not in p), None)
        extra = sum(p.pop("sobra", 0) for p in self.planos if p["id"].startswith(base))
        if falta is not None and extra:
            falta["sobra"] = extra

    def plano(self, p, mudou, fala, dur, sem):
        A, rnd = self.atores, dado("plano", *sem)
        gente = [n for n in A if n != "MONTANHA"]
        quem, tipo = p.pop("_quem", None), p.pop("_tipo", None)
        if quem and any(q not in A for q in quem):
            raise Erro(f"mostra {quem}: nao esta em cena")
        if fala in A:
            p["falando"] = [fala]
            quem = quem or [fala]
        L = LUGARES[self.lugar]
        if quem is None:
            novos = [n for n in mudou if n in gente]
            if self.nova:
                quem = gente
            elif "MONSTRO" in novos:
                quem = ["MONSTRO"]
            elif len(novos) == 1 or len(novos) > 1 and not self.deitado:
                quem = novos[:1]
            elif novos:
                quem = novos[:3]
            else:                                                          # reveza: um rosto, outro, o grupo
                ult = self.ultimo if hasattr(self, "ultimo") else []
                resto = [n for n in gente if [n] != ult]
                quem = gente if len(gente) > 1 and len(ult) == 1 and rnd.random() < .45 else [rnd.choice(resto or gente)] if gente else []
            if not self.deitado and len(quem) > 2:
                quem = quem[:2] if not self.nova else quem[:3]
        if "MONTANHA" in quem or not gente:
            p["cam"] = self.longe(p, rnd, sem, "MONTANHA" in (quem or []))
        else:
            tenso = any(A[n].get("rosto") in TENSO or n == "MONSTRO" for n in quem)
            if tipo is None:
                a = self.usos[-1][0] if self.usos else ""
                op = ["aberto", "inteiro"] if self.nova else ["inteiro", "medio"] if len(quem) > 1 else ["perto", "medio", "detalhe"] if tenso else ["medio", "perto", "inteiro"]
                if any(A[n].get("acao") in ("correr", "dancar", "andar", "ponta_pes") for n in quem):
                    op = ["inteiro", "medio", "aberto"] if not self.nova else ["aberto", "inteiro"]
                op = [t for t in op if t != a] or op
                tipo = op[0] if rnd.random() < .6 else rnd.choice(op)
            p["cam"] = self.camera(quem, tipo, tenso, dur, sem)
        self.ultimo = quem
        p["atores"] = {n: self.ficha(n, e, dur, rnd) for n, e in A.items()}
        if self.povo:
            self.multidao(p, rnd)
        if L.get("luz"):
            p["luz"] = dict(L["luz"])
        if any(e.get("gesto") == "telefone" for e in p["atores"].values()):
            q = next(n for n, e in p["atores"].items() if e.get("gesto") == "telefone")
            p["objetos"] = {"FONE": {"mao": [q, "R"], "desvio": [0, -.03, .02], "gira": 0}}
        if self.nova and L.get("som"):
            p.setdefault("sons", []).append([L["som"], 0])
        if self.nova:
            p["zoom"] = 1
        self.nova = False

    def ficha(self, n, e, dur, rnd):
        if n == "MONTANHA":
            return dict(em=[0, 92 if e["acao"] == "erguer" else 86], escala=1.25, **e)
        x, y, z = self.lugar_de[n]
        r = dict(em=[round(x, 3), round(y, 3)], giro=round(-self.eixo, 1), acao=e["acao"])
        if n != "MONSTRO":
            r["rosto"] = e["rosto"]
        if abs(z) > .03:
            r["z"] = z
        if n == "MONSTRO":
            r.update(escala=1.7 if LUGARES[self.lugar].get("fora") else .95, inclina=15, tique=.7)
            if e["acao"] == "encarar":
                r["ergue"] = [[0, .2], [1, 1]]
            return r
        for k in ("gesto", "treme", "estilo"):
            if k in e:
                r[k] = e[k]
        if e.get("olha") in self.lugar_de:                               # vira o tronco e a cabeca para alguem
            r["vira"] = self.rosto_de(n)
        elif e["acao"] == "parado":                                      # ninguem fica duro: o olhar e a cabeca passeiam
            v = rnd.uniform(-9, 9)
            r["vira"] = [[0, round(v, 1)], [round(rnd.uniform(.35, .7), 2), round(-v * .6, 1)], [1, round(v * .3, 1)]]
            r["inclina"] = [[0, 0], [1, round(rnd.uniform(2, 6), 1)]]
        if e["acao"] == "dancar":
            r["fase"] = PESSOAS.index(n) % 2
        return r

    def multidao(self, p, rnd):
        """Figurantes ao fundo: gente diferente do elenco, em lugares livres e sem tapar ninguem."""
        n, ac, rosto = self.povo
        sem = dado("povo", self.lugar, *self.centro)
        nomes = [q for q in PESSOAS if q not in self.vaga]
        sem.shuffle(nomes)
        postos = list(self.lugar_de.values())
        for q in nomes[:n]:
            for _ in range(60):
                x, y = self.mundo(sem.uniform(-3.4, 3.4), sem.uniform(2.4, 7))
                if self.mapa.livre(x, y, .5) and all(math.dist((x, y), o[:2]) > 1.5 for o in postos) and (ac != "andar" or self.mapa.livre(x - math.sin(math.radians(self.eixo)) * 1.6, y - math.cos(math.radians(self.eixo)) * 1.6, .5)):
                    postos.append((x, y))
                    z = self.mapa.piso(x, y)
                    p["atores"][q] = dict(em=[round(x, 3), round(y, 3)], giro=round(-self.eixo + sem.uniform(-25, 25) * (ac != "andar"), 1), acao=ac, rosto=rosto, **(dict(z=z) if abs(z) > .03 else {}))
                    break

    def longe(self, p, rnd, sem, bicho):
        """Vistas do lugar sem ninguem em primeiro plano."""
        x, y = self.mundo(0, 0)
        a = math.radians(self.eixo)
        if bicho:
            op = [dict(de=[5, -34, 13], ate=[1, -6, 25], alvo=[0, 60, 9], alvo2=[0, 82, 11], lente=[27, 30]), dict(de=[-8, 20, 21], ate=[-5, 25, 18], alvo=[0, 60, 11], lente=30), dict(de=[-11, 33, 12], ate=[-9.5, 35.5, 11.8], alvo=[-6.2, 53, 10.8], lente=[24, 25]),
                  dict(de=[.2, -3, .45], ate=[.1, -4.2, .6], alvo=[0, 30, 13], alvo2=[0, 40, 20], lente=[23, 20])]
        elif self.lugar.startswith("cidade"):
            op = [dict(de=[7, -30, 15], ate=[3, -20, 13], alvo=[0, 14, 1], lente=24), dict(de=[-3, -14, 4.5], ate=[-2.4, -9, 3.2], alvo=[.5, 8, 1.5], lente=22), dict(de=[1.5, -9, .4], ate=[1.2, -6.5, .7], alvo=[0, 10, 3.2], lente=20)]
        else:
            H = 2.6 if not LUGARES[self.lugar].get("fora") else 4.2
            for D in (4.2, 3.4, 2.6, 2.0, 1.5, 1.1):
                de = [x - math.sin(a) * D, y - math.cos(a) * D, 1.2]
                if self.mapa.cabe_camera(de) and self.mapa.ve(de, (x, y, 1.2)):
                    break
            op = [dict(de=de, ate=[x - math.sin(a) * D * .8, y - math.cos(a) * D * .8, 1.3], alvo=[x, y, 1.35], lente=round(max(15, 24 * D / H), 1))]
        o = op[(len(self.usos) + rnd.randrange(len(op))) % len(op)]
        self.usos.append(("longe", len(self.usos) % 5, "", ""))
        return json.loads(json.dumps(dict(o, abertura=14, giro=round(rnd.uniform(-3, 3), 1))), parse_float=lambda v: round(float(v), 3))

    def rodar(self):
        self.clima = "misterio"
        for i, c in enumerate(self.h["cenas"]):
            self.cena(i, c)
        v = {k: {q: x for q, x in d.items() if q in ("mistura", "tom", "efeito")} for k, d in self.h.get("vozes", {}).items()}
        v.setdefault("narrador", VOZES[self.lingua])
        falta = {f["quem"] for p in self.planos for f in p["falas"]} - set(v)
        if falta:
            raise Erro(f"voz sem ficha em 'vozes': {', '.join(sorted(falta))}")
        perfil = self.h.get("perfil")
        fps = json.load(open(f"{MOTOR}/perfis/{perfil}.json"))["fps"] if perfil else 24
        return dict(titulo=self.h["titulo"], **(dict(perfil=perfil) if perfil else {}), fps=fps, formato="horizontal" if self.deitado else "vertical", palco=1, idioma=self.lingua, vozes=v, fim_preto=self.h.get("fim_preto", 1.0), musica=self.musica, planos=self.planos)

    def variedade(self):
        u = [q for q in self.usos if q[0] != "longe"]
        igual = sum(a == b for a, b in zip(u, u[1:]))
        return f"{len(self.planos)} planos, {len(self.palcos)} palcos, {len(set(u))} cameras diferentes em {len(u)}, {igual} repetidas em seguida, enquadramentos {dict(Counter(q[0] for q in self.usos))}"


def compilar(arq, saida):
    h = json.load(open(arq))
    if h.get("estilo") == "adulto":
        import diretor
        return diretor.compilar(arq, saida)
    d = Diretor(h)
    r = d.rodar()
    json.dump(r, open(saida, "w"), ensure_ascii=False, indent=1)
    return d


def roteiro(ep):
    """Caminho do roteiro de um episodio, compilando a historia quando ela existe."""
    d = f"{MOTOR}/episodios/{ep}"
    if os.path.isfile(d + "/historia.json"):
        compilar(d + "/historia.json", d + "/roteiro.gerado.json")
        return d + "/roteiro.gerado.json"
    return d + "/roteiro.json"


if __name__ == "__main__":
    x = compilar(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(sys.argv[1])) + "/roteiro.gerado.json")
    print("[ARKIDIA]", x.variedade())
