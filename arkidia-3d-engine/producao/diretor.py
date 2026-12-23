"""Diretor automatico do estilo aprovado em "O problema dos clones": elenco adulto, comedia rapida, vertical 1080x1920, 30 quadros.

historia.json ("estilo": "adulto") -> roteiro completo: palco, marcacao, assentos, cameras, cortes, atuacao, objetos, som e musica. Linguagem em producao/HISTORIA.md.
Cada camera e testada contra o mapa do cenario antes de existir: nao atravessa parede nem pessoa, rosto inteiro dentro do quadro e fora da faixa da legenda,
ninguem olhando reto para a lente, sem repetir angulo. direcao.py continua servindo ao elenco infantil."""
import json
import math
import os
import re
import sys
import zlib
from collections import Counter

from direcao import MOTOR, Erro, Mapa, dado

BIB = json.load(open(f"{MOTOR}/biblioteca/personagens.json"))
FIXOS = ["LUCAS", "LOJA", "PIZZA", "MOTO", "FUT", "FUT2", "SOCIAL", "SOCIAL2", "EMPRESA", "CHEF", "OBRA", "MEDICO", "DJ", "PRAIA", "PRAIA2", "MOLETOM", "MOLETOM2", "CHEFE", "VENDEDORA", "GARCOM"]
ROSTOS = ("neutro", "tedio", "sarcasmo", "sorriso", "risada", "genial", "surpreso", "chocado", "bravo", "indignado", "desconfiado", "cansado", "vergonha", "falando", "dormindo")
_ac = open(f"{MOTOR}/arkidia/acoes.py").read()
GESTOS = set(re.findall(r"^def g_(\w+)", _ac, re.M))
SONS = set(re.findall(r'"(\w+)": \(', open(f"{MOTOR}/producao/som_jovem.py").read())) | {"grilos"}
_AC = open(f"{MOTOR}/producao/acervo.py").read()
SONS |= set(re.findall(r'"(\w+)": \((?:lambda|[a-z_]+,)', _AC)) | {f[:-4] for f in os.listdir(f"{MOTOR}/biblioteca/som/efeitos")}
CLIMAS = ("malandro", "corre", "tensao_comica", "festa", "nenhuma", *sorted(f[:-4] for f in os.listdir(f"{MOTOR}/biblioteca/som/musica") if f.endswith(".ogg")))
BICHOS = json.load(open(f"{MOTOR}/biblioteca/criaturas.json"))
MODOS_BICHO = ("surge", "respira", "encara", "ronda", "ataca", "ruge", "danca", "foge")
PACOTES = ("impacto", "susto", "piada", "magia", "correria", "brilho", "suspense", "triste", "raiva")
# voz gratuita (Kokoro, Apache 2.0) por idioma e tipo: provisoria enquanto a oficial nao for gravada
VOZ_LIVRE = {"pt": {"narrador": {"pm_alex": 1.0}, "jovem": {"pm_alex": .7, "pf_dora": .3}, "garota": {"pf_dora": 1.0}, "mulher": {"pf_dora": 1.0}, "homem": {"pm_santa": .6, "pm_alex": .4}, "idoso": {"pm_santa": 1.0}, "idosa": {"pf_dora": .8, "pm_santa": .2}},
             "en": {"narrador": {"am_michael": .6, "am_fenrir": .4}, "jovem": {"am_puck": 1.0}, "garota": {"af_heart": 1.0}, "mulher": {"af_bella": 1.0}, "homem": {"am_onyx": 1.0}, "idoso": {"bm_george": 1.0}, "idosa": {"bf_emma": 1.0}}}
TOM = {"idosa": -1.5, "garota": .8, "jovem": 1.0, "idoso": -1.0}
MAGIAS = ("portal", "vortice", "aura", "espiral", "raio", "explosao", "destrocos", "papeis", "faiscas")          # arkidia/magias.py; so no visual rico
ACOES = {"parado": 0, "andar": .036, "correr": .11, "dancar": 0}
MODOS = ("mesa", "jogar", "largado", "digitar", "sol")
NA_MAO = {"celular": "CEL", "tocar": "CEL", "telefone": "CEL", "caixa": "CAIXA", "bandeja": "BANDEJA"}
DUAS = {"CAIXA", "PIZZA", "UNIFORME", "DINHEIRO", "CONTROLE"}
OBJETOS = {"CEL", "CONTROLE", "UNIFORME", "CAIXA", "PIZZA", "BANDEJA", "BOLA", "CONTA", "DINHEIRO", "CHAVE", "ONDA", "SACOLA", "LIVRO", "PROVA", "VARINHA", "CARRO", "CARRAO", "MOTO"}
LARGOS = {"abertos", "comemorar", "empurrar"}
FORTES = {"chocado", "surpreso", "genial", "indignado"}
IDADE = {"adolescente": .92, "idoso": .95}
VOZ = {"narrador": "narrador"}

# zona: onde o palco pode ficar; olhar: (centro, folga) das direcoes boas para a camera, quando o lugar tem um lado sem cenario
_CL = [(x, y, 180) for y in (.28, -1.42) for x in (-2.7, -.9, .9, 2.7)]
LUGARES = {
    "avenida": dict(zona=(6.7, 8.4, -20, 12), fora=1, som="cidade", seg=[(7.63, 3.0, -90, .15)], calcada=1),
    "ap": dict(zona=(-2.6, 2.8, -2.3, -.1), som=None, assentos=[(-.74, .61, 0), (.74, .61, 0), (0, .61, 0)], modo="mesa", olhar=(0, 75), grupo=3),
    "loja": dict(zona=(-2.0, 2.0, -4.4, -1.4), som="murmurio", olhar=(0, 72)),
    "restaurante": dict(zona=(-4, 4, -3.4, 2.6), som="murmurio", assentos=[(-.95, 0, 90), (.95, 0, -90)], grupo=2),
    "quadra": dict(zona=(-6.5, 6.5, -11, 8), fora=1, som="cidade"),
    "escritorio": dict(zona=(-4.6, 5, -3.2, 3.6), som="escritorio", assentos=[(1.0, .4, 90), (3.0, .4, -90), (1.0, 1.4, 90), (3.0, 1.4, -90), (2.0, 2.70, 0), (1.0, -.6, 90), (3.0, -.6, -90)], grupo=7),
    "concessionaria": dict(zona=(-5, 5, -5.5, -1.5), som=None, olhar=(0, 80)),
    "mansao": dict(zona=(-6, 6, -3.7, -2.0), fora=1, som="piscina", olhar=(0, 85), assentos=[(x, -.98, 0) for x in (-4.2, -2.0, 0, 2.2, 4.2)], modo="sol", grupo=5),
    "escola": dict(zona=(-3.4, 1.5, 1.7, 4.0), som="murmurio", assentos=_CL, grupo=4),
    "magia": dict(zona=(-1.7, 1.7, -4.6, 3.2), som="magico", assentos=[(s * 2.55, y, 90 * s) for s in (-1, 1) for y in (-3.6, -2.2, -.8)], grupo=3),
    "hospital": dict(zona=(-4.2, 4.6, -3.8, 2.4), som="monitor", assentos=[(s * 5.35, y, -90 * s) for s in (-1, 1) for y in (-3.6, -2.95, -2.3, -1.65)], grupo=4),
    "floresta": dict(zona=(-2.0, 2.0, -6.5, 8), fora=1, som="passaros", assentos=[(-2.70, 2.2, 90), (-2.70, 3.1, 90)], grupo=2),
    "praca": dict(zona=(-3.0, 3.0, -7, 2.6), fora=1, som="passaros", assentos=[(-3.9, -2.0, 90), (-3.9, -1.2, 90), (3.9, -2.0, -90), (3.9, -1.2, -90), (-2.6, 9.6, 0), (-1.8, 9.6, 0)], grupo=2),
}
LUGARES.update({
    "nave": dict(zona=(-1.4, 1.4, -8, 7), som=None, olhar=(0, 180), alto=3.3),
    "caverna": dict(zona=(-2.6, 2.6, -6.5, 6.5), som=None, alto=7),
    "dormitorio": dict(zona=(-.9, 1.6, -2.4, 1.6), som=None, olhar=(0, 72), alto=2.7),
    "praia": dict(zona=(-4, 4, -7, 5), fora=1, som=None),
    "ilha": dict(zona=(-3.6, 3.6, -4.6, 4.2), fora=1, som=None),
    "feira": dict(zona=(-3.0, 3.0, -7.5, 3.0), fora=1, som="murmurio"),
    "castelo": dict(zona=(-3.6, 3.6, -8, 3.4), fora=1, som="passaros"),
})
NOVOS = {"nave", "caverna", "dormitorio", "praia", "ilha", "feira", "castelo"}                       # so existem no visual em blocos
# enquadramento: altura do quadro (m), quanto o alvo fica abaixo dos olhos, faixa de lente
QUADRO = {"detalhe": (.84, .05, (40, 50)), "perto": (1.10, .17, (33, 43)), "medio": (1.45, .36, (27, 34)), "inteiro": (2.45, .72, (21, 27)), "aberto": (4.2, .55, (17, 22)), "aereo": (12, 1.2, (20, 24))}
ABRE = {"detalhe": 3, "perto": 3.4, "medio": 4.5, "inteiro": 6, "aberto": 9, "aereo": 11}


# visual em blocos: a cabeca tem 1,45 vez a largura da adulta, entao todo quadro fechado abre
BLOCOS = {**QUADRO, "detalhe": (1.12, .03, (40, 50)), "perto": (1.55, .20, (33, 43)), "medio": (1.95, .42, (27, 34)), "inteiro": (2.75, .74, (21, 27)), "aberto": (4.8, .55, (17, 22))}

# visual rico: cabeca menor e cenario que merece aparecer, entao os quadros sao mais largos
RICO = {**QUADRO, "detalhe": (.98, .03, (40, 50)), "perto": (1.45, .22, (32, 42)), "medio": (2.0, .44, (26, 33)), "inteiro": (2.95, .72, (20, 26)), "aberto": (5.6, .40, (16, 21))}


def frente(g):
    a = math.radians(g)
    return math.sin(a), -math.cos(a)


def volta(a):
    return (a + 180) % 360 - 180


class Diretor:
    def __init__(self, h):
        self.h = h
        self.elenco = {**{n: {} for n in FIXOS}, **BIB, **h.get("personagens", {})}
        self.ritmo = h.get("palavras_por_plano", 5.2)
        self.visual, self.deitado = h.get("visual"), h.get("formato") == "horizontal"
        self.blocos, self.rico = self.visual in ("blocos", "rico"), self.visual == "rico"
        self.lado = 54 if self.blocos else 68                                  # quanto o rosto pode virar em relacao a lente
        self.asp, self.quadro, self.cab = 16 / 9 if self.deitado else 9 / 16, RICO if self.rico else BLOCOS if self.blocos else QUADRO, 1.16 if self.rico else 1.32 if self.blocos else 1
        self.planos, self.musica, self.usos, self.palcos, self.ids, self.avisos = [], [], [], [], Counter(), []

    def escala(self, n):
        r = self.elenco.get(n.split("#")[0], {})
        return r.get("escala", 1) * (.80 if "modelo" in r else 1) if "modelo" in r else IDADE.get(r.get("idade"), 1)

    # ---- linguagem --------------------------------------------------------------------------------
    def deixas(self, txt, onde):
        r = []
        for c in filter(None, (x.strip() for x in txt.split(";"))):
            q, *v = c.split()
            if q.split("#")[0] in BICHOS:
                ruim = [w for w in v if w not in MODOS_BICHO + ("atras", "perto", "longe", "sai", "pequeno")]
                if ruim:
                    raise Erro(f"{onde}: {q} nao sabe {ruim[0]!r}. Sabe: {', '.join(MODOS_BICHO)}, atras, perto, longe, pequeno, sai")
                r.append(("bicho", [q, next((w for w in v if w in MODOS_BICHO), None), v]))
                continue
            if q.split("#")[0] in self.elenco:
                e = {}
                for w in v:
                    k, _, val = w.partition(":")
                    if w in ACOES:
                        e["acao"] = w
                    elif k == "senta" and (not val or val in MODOS):
                        e["acao"], e["modo"] = "sentar", val or None
                    elif all(x in ROSTOS for x in w.split(">")):
                        e["rosto"] = w.split(">")
                    elif w in GESTOS:
                        e["gesto"] = w
                    elif w in ("sai", "duplica", "aparece", "some", "solta", "treme", "fundo"):
                        e[w] = 1
                    elif k == "olha" and (val.split("#")[0] in self.elenco or val == "todos" or val in BICHOS):
                        e["olha"] = val
                    elif k == "segura" and val.split(".")[0] in OBJETOS:
                        e["segura"] = val
                    elif w in ("animado", "duro", "robo", "mole"):
                        e["estilo"] = w
                    elif w == "gira":
                        e["gira"] = 1
                    else:
                        raise Erro(f"{onde}: nao conheco {w!r} em {c!r}")
                r.append((q, e))
            elif q == "plano" and v and v[0] in QUADRO or q == "som" and v and v[0] in SONS or q == "musica" and v and v[0] in CLIMAS or q == "mostra" and v:
                r.append((q, v))
            elif q == "povo" and v and v[0].isdigit():
                r.append((q, [int(v[0]), next((w for w in v[1:] if w in ACOES), None)]))
            elif q == "efeito" and v and v[0] in PACOTES:
                r.append((q, v[0]))
            elif q == "pausa" and v:
                r.append((q, float(v[0])))
            elif q == "magia" and self.rico and v and v[0] in MAGIAS and all(x.split("#")[0] in {**self.elenco, **BICHOS} for x in v[1:]):      # magia TIPO [em quem [ate quem]]
                r.append((q, v))
            elif q == "objeto" and len(v) >= 3 and v[0].split(".")[0] in OBJETOS:              # objeto NOME lado fundo [altura giro], em relacao ao palco
                r.append((q, [v[0], *map(float, v[1:])]))
            elif q == "firme":
                r.append((q, 1))
            else:
                raise Erro(f"{onde}: deixa desconhecida {c!r}")
        return r

    def partir(self, linha, onde):
        """Linha -> (quem fala, palavras, {indice: deixas}). Corta nas deixas, nas barras e onde a frase respira."""
        quem, W, C = "narrador", [], {}
        g = re.match(r"\s*((?:\{[^}]*\}\s*)*)([a-z_]+):\s", linha)
        if g:
            quem, linha = g.group(2), g.group(1) + linha[g.end():]
        for x in re.findall(r"\{[^}]*\}|\||[^\s{}|]+", linha):
            if x[0] == "{":
                C.setdefault(len(W), []).extend(self.deixas(x[1:-1], onde))
            elif x == "|":
                C.setdefault(len(W), [])
            else:
                W.append(x)
        if W and len(W) in C:
            C.setdefault(max([i for i in C if i < len(W)], default=0), []).extend(C.pop(len(W)))
        for i in sorted(C):                                              # deixa na ultima palavra: recua para o corte ter tempo
            while W and i and (len(W) - i < 2):
                C.setdefault(i - 1, []).extend(C.pop(i) or [])
                i -= 1
        cortes = sorted({0, *C, len(W)})
        for a, b in zip(cortes, cortes[1:]):
            u = a
            while b - u > self.ritmo * 1.5:
                op = [i for i in range(u + 3, b - 2) if i - u <= self.ritmo * 1.5]
                i = max(op, key=lambda i: (1.8 if W[i - 1][-1] in ".!?;:" else 1.2 if W[i - 1][-1] == "," else .4 if W[i].lower() in ("e", "mas", "que", "quando", "até", "porque", "para", "pra", "onde") else 0)
                        - .8 * (W[i - 1].lower() in ("o", "a", "os", "as", "um", "uma", "de", "do", "da", "no", "na", "em", "e", "que")) - abs(i - u - self.ritmo) / self.ritmo)
                C.setdefault(i, None)
                u = i
        C.setdefault(0, [])
        return quem, W, C

    # ---- palco ------------------------------------------------------------------------------------
    def slot(self, i, n):
        """(lado, fundo, quanto vira para dentro) de quem esta em pe."""
        if n == 1:
            return 0, 0, 0
        if n == 2:
            return (i - .5) * 1.16, 0, 52
        if n == 3:
            return (i - 1) * 1.12, -.34 * abs(i - 1), 30
        f, c = divmod(i, 3)
        m = min(3, n - 3 * f)
        return (c - (m - 1) / 2) * 1.10 + .22 * (f % 2), f * 1.05 - .25 * (abs(c - (m - 1) / 2) > .6), 16

    def ponto(self, c, E, lado, fundo):
        a, f = math.radians(E), frente(E)
        return c[0] + math.cos(a) * lado - f[0] * fundo, c[1] + math.sin(a) * lado - f[1] * fundo

    def armar(self, em_pe, sentados, corre, sem):
        L, m, rnd = LUGARES[self.cen], self.mapa, dado("palco", *sem)
        self.lugar_de, self.base = {}, {}
        if sentados:
            As = L.get("assentos") or L.get("seg")
            if not As or len(As) < len(sentados):
                raise Erro(f"{self.cen}: nao ha {len(sentados)} assentos")
            blocos = [As[i:i + L.get("grupo", 1)] for i in range(0, len(As), L.get("grupo", 1))]
            blocos = [b for b in blocos if len(b) >= len(sentados)] or [As]
            usado = [c for l, c in self.palcos if l == self.cen]
            b = max(blocos, key=lambda b: min([math.dist(b[0][:2], c) for c in usado] or [3]) + rnd.random())
            for n, s in zip(sentados, b):
                self.lugar_de[n], self.base[n] = (s[0], s[1], s[3] if len(s) > 3 else 0), s[2]
            S = [self.lugar_de[n] for n in sentados]
            self.centro = sum(p[0] for p in S) / len(S), sum(p[1] for p in S) / len(S)
            fx, fy = (sum(frente(self.base[n])[k] for n in sentados) for k in (0, 1))
            self.E = math.degrees(math.atan2(fx, -fy)) if math.hypot(fx, fy) > .5 else 0
            for i, n in enumerate(em_pe):
                melhor = None
                for _ in range(500):
                    r, a = rnd.uniform(1.0, 2.1), rnd.uniform(-100, 100) + self.E
                    p = self.centro[0] + frente(a)[0] * r, self.centro[1] + frente(a)[1] * r
                    if not m.livre(*p, .34, False) or any(math.dist(p, q[:2]) < .95 for q in self.lugar_de.values()):
                        continue
                    nota = -abs(r - 1.3) - abs(abs(volta(a - self.E)) - 62) / 60 + rnd.random() * .5
                    if melhor is None or nota > melhor[0]:
                        melhor = nota, p
                if melhor is None:
                    raise Erro(f"{self.cen}: nao cabe {n} perto dos assentos")
                p = melhor[1]
                self.lugar_de[n] = (*p, m.piso(*p))
                self.base[n] = math.degrees(math.atan2(self.centro[0] - p[0], -(self.centro[1] - p[1])))
        else:
            x0, x1, y0, y1 = L["zona"]
            oc, of = L.get("olhar", (0, 180))
            n, melhor = max(1, len(em_pe)), None
            for v in range(3000):
                folga = .40 if v < 1500 else .33                                    # lugar apertado: aceita menos folga antes de desistir
                if v == 1500 and melhor:
                    break
                c, E = (rnd.uniform(x0, x1), rnd.uniform(y0, y1)), oc + rnd.uniform(-of, of) * .85
                if L.get("calcada"):
                    E = rnd.choice((0, 180)) + rnd.uniform(-6, 6)
                if L.get("calcada") and not abs(c[0]) > 6.7:
                    continue
                ps = [self.ponto(c, E, *self.slot(i, n)[:2]) for i in range(n)]
                if not all(m.livre(*p, folga) for p in ps):
                    continue
                passos = [m.livre(p[0] + frente(E)[0] * k * .4, p[1] + frente(E)[1] * k * .4, folga - .06) for p in ps for k in range(1, int(corre / .4) + 1)]
                if passos and not all(passos):
                    continue
                f = frente(E)
                d = next((k * .25 for k in range(3, 42 if corre and self.blocos else 26) if not m.ve((*c, 1.5), (c[0] + f[0] * k * .25, c[1] + f[1] * k * .25, 1.5))), 10.5 if corre and self.blocos else 6.5)
                fundo = next((k * .5 for k in range(2, 26) if not m.ve((*c, 1.5), (c[0] - f[0] * k * .5, c[1] - f[1] * k * .5, 1.5))), 13)
                novo = min([math.dist(c, q) for l, q in self.palcos if l == self.cen] or [4])
                nota = min(d, (4.4 if self.blocos and corre else 3.6) + corre) * 1.1 + min(fundo, 7) * .22 + min(novo, 5) * .5 + rnd.random()
                if melhor is None or nota > melhor[0]:
                    melhor = nota, c, E, ps
            if melhor is None:
                raise Erro(f"{self.cen}: nao cabem {n} pessoas em pe" + (" correndo" if corre else ""))
            _, self.centro, self.E, ps = melhor
            for i, q in enumerate(em_pe):
                la, _, dentro = self.slot(i, n)
                self.lugar_de[q] = (*ps[i], m.piso(*ps[i]))
                self.base[q] = self.E - (0 if corre else dentro * ((la > .1) - (la < -.1)))
        self.palcos.append((self.cen, self.centro))

    # ---- medidas de quem esta em cena -------------------------------------------------------------
    def olhos(self, n):
        e, z = self.atores[n], self.lugar_de[n][2]
        if e.get("acao") == "sentar":
            return z + (.95 if self.modo(e) == "sol" else 1.27) - (1 - self.escala(n)) * .8
        return z + 1.72 * self.escala(n)

    def modo(self, e):
        return e.get("modo") or LUGARES[self.cen].get("modo", "mesa")

    def giro(self, n):
        """Direcao do corpo: vira para quem ele olha, no maximo 60 graus a partir da marca."""
        e, b = self.atores[n], self.base[n]
        o = e.get("olha")
        if o in self.lugar_de and o != n and e.get("acao") not in ("sentar", "andar", "correr"):
            p, q = self.lugar_de[n], self.lugar_de[o]
            a = math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))
            return b + max(-60, min(60, volta(a - b) * .8))
        return b

    def cabeca(self, n):
        """Quanto a cabeca vira alem do corpo."""
        o = self.atores[n].get("olha")
        if o not in self.lugar_de or o == n:
            return 0
        p, q = self.lugar_de[n], self.lugar_de[o]
        return max(-42, min(42, volta(math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1]))) - self.giro(n))))

    def rosto_em(self, n):
        return self.giro(n) + self.cabeca(n) * .85

    # ---- camera -----------------------------------------------------------------------------------
    def tela(self, cam, al, le, p):
        """Projecao de um ponto: (x, y) entre -1 e 1 dentro do quadro, e a distancia."""
        f = [al[i] - cam[i] for i in range(3)]
        k = math.sqrt(sum(v * v for v in f))
        f = [v / k for v in f]
        h = math.hypot(f[0], f[1]) or 1e-6
        r = (f[1] / h, -f[0] / h, 0)
        u = (-f[2] * f[0] / h, -f[2] * f[1] / h, h)
        d = [p[i] - cam[i] for i in range(3)]
        z = sum(d[i] * f[i] for i in range(3))
        if z < .1:
            return 9, 9, z
        t = 12 / le
        return sum(d[i] * r[i] for i in range(3)) / z / (t * self.asp), sum(d[i] * u[i] for i in range(3)) / z / t, z

    def livre_ate(self, c, n):
        """Camera enxerga a cabeca de n: nem parede nem outra pessoa no meio."""
        p, h = self.lugar_de[n], self.olhos(n)
        d = math.dist(c[:2], p[:2])
        k = max(0, 1 - .42 / max(d, .43))
        if not self.mapa.ve(c, (c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k, c[2] + (h - c[2]) * k)):
            return False
        for q, s in self.lugar_de.items():
            if q == n or q not in self.atores:
                continue
            u = ((s[0] - c[0]) * (p[0] - c[0]) + (s[1] - c[1]) * (p[1] - c[1])) / max(1e-6, d * d)
            if .03 < u < .95:
                z = c[2] + (h - c[2]) * u
                if math.dist(s[:2], (c[0] + (p[0] - c[0]) * u, c[1] + (p[1] - c[1]) * u)) < (.58 if self.blocos else .36) and z < self.olhos(q) + .28:
                    return False
        return True

    def serve(self, cams, quem, t, perto_ok=None):
        m = self.mapa
        for c, al, le in cams:
            if not m.cabe_camera(c) or not LUGARES[self.cen].get("fora") and (m.em(c[0], c[1]) is None or c[2] > 2.7):
                return False
            for n, q in self.lugar_de.items():
                if n in self.atores and math.dist(c[:2], q[:2]) < (.48 if n == perto_ok else .90 if self.blocos else .68) and c[2] < self.olhos(n) + .55:
                    return False
            if any(math.dist(c[:2], e["em"]) < e["H"] * .42 + .4 for e in self.bichos.values()):
                return False
            for n in quem:
                p, h, k = self.lugar_de[n], self.olhos(n), self.escala(n)
                if not self.livre_ate(c, n):
                    return False
                x, y, _ = self.tela(c, al, le, (p[0], p[1], h + .23 * k * self.cab))
                _, yq, _ = self.tela(c, al, le, (p[0], p[1], h - .16 * k * self.cab))
                if y > (1.12 if t == "detalhe" else .90) or yq < (-.60 if self.deitado else -.42):
                    return False
                g = self.rosto_em(n)                                        # o rosto inteiro, e nao so o centro da cabeca, dentro do quadro
                f, l = frente(g), frente(g + 90)
                for s in (-1, 1):
                    x, _, _ = self.tela(c, al, le, (p[0] + f[0] * .19 * k + l[0] * s * .23 * k * self.cab, p[1] + f[1] * .19 * k + l[1] * s * .23 * k * self.cab, h))
                    if abs(x) > (1.04 if t == "detalhe" else .94):
                        return False
                if abs(volta(math.degrees(math.atan2(c[0] - p[0], -(c[1] - p[1]))) - g)) > (self.lado if len(quem) == 1 else 104):
                    return False
        return True

    def camera(self, quem, t0, forte, dur, sem, firme=False, anda=None):
        rnd, L = dado("cam", *sem), LUGARES[self.cen]
        P = [self.lugar_de[n] for n in quem]
        cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        topo = max(self.olhos(n) for n in quem)
        base = self.rosto_em(quem[0]) if len(quem) == 1 else self.E
        larg = max(math.dist(a[:2], b[:2]) for a in P for b in P) if len(P) > 1 else 0
        ordem = [t0] + [t for t in (("medio", "perto", "inteiro", "detalhe", "aberto") if len(quem) == 1 else ("inteiro", "aberto", "medio")) if t != t0]
        for t in ordem:
            H, desce, (l0, l1) = self.quadro[t]
            k = self.escala(quem[0]) if len(quem) == 1 else 1
            senta = all(self.atores[n].get("acao") == "sentar" for n in quem)
            H = max(H * (.8 if senta and t in ("inteiro", "aberto") else 1) * k, (larg + (.62 if t != "aberto" else 1.0) * (1.6 if self.blocos else 1)) / self.asp if larg else 0)
            zal = topo - desce * k * (.62 if senta else 1) - (max(0, H - 2.6) * .10 if larg else 0)
            op = []
            azs = [s * a for a in ((14, 24, 34, 46, 58) if len(quem) == 1 else (4, 14, 26, 40, 56)) for s in (-1, 1)]
            if t in ("aberto", "aereo"):
                azs = [s * a for a in (6, 20, 38, 60, 85) for s in (-1, 1)]
            jeitos = [(az, el, mv, None) for az in azs for el in ("baixa", "olhos", "alta") for mv in ("entra", "sai", "lado", "sobe")]
            if len(quem) == 1 and t in ("perto", "medio"):                        # por cima do ombro de quem conversa com ele
                for q in self.lugar_de:
                    if q in self.atores and q != quem[0] and .8 < math.dist(self.lugar_de[q][:2], P[0][:2]) < 2.2 and (self.atores[quem[0]].get("olha") == q or self.atores[q].get("olha") == quem[0]):
                        jeitos += [(s, "olhos", mv, q) for s in (-1, 1) for mv in ("entra", "lado")]
            if len(quem) == 1 and str(self.atores[quem[0]].get("segura", "")).split(".")[0] in ("CAIXA", "PIZZA", "UNIFORME"):
                jeitos = [q for q in jeitos if q[1] != "baixa"]                  # de baixo, a caixa tapa o rosto
            for az, el, mv, ombro in jeitos:
                le = rnd.uniform(l0, l1)
                a = base + az
                if ombro:
                    p, q = P[0], self.lugar_de[ombro]
                    d = math.dist(p[:2], q[:2])
                    f = (q[0] - p[0]) / d, (q[1] - p[1]) / d
                    de = [q[0] + f[0] * .62 - f[1] * .46 * az, q[1] + f[1] * .62 + f[0] * .46 * az, self.olhos(ombro) + .06]
                    dc = math.dist(de[:2], p[:2])
                    le = min(l1, 24 * dc / 1.25)
                    if le < 18:
                        continue
                    a = math.degrees(math.atan2(de[0] - p[0], -(de[1] - p[1])))
                    if abs(volta(a - base)) > 66:
                        continue
                    al, zz = [p[0] - f[1] * .10 * az, p[1] + f[0] * .10 * az, topo - .16], None
                else:
                    if "olhar" in L and abs(volta(a - L["olhar"][0])) > L["olhar"][1]:
                        continue
                    achou = False
                    while le >= (15 if t in ("inteiro", "aberto") else l0 * .62):
                        D = H * le / 24
                        z = {"baixa": max(.38, zal - (.75 if t in ("inteiro", "aberto", "medio") else .20)), "olhos": topo + .03, "alta": topo + (.75 if t in ("aberto", "inteiro") else .34)}[el]
                        if t == "aereo":
                            z = topo + {"baixa": 3.2, "olhos": 4.6, "alta": 6.2}[el]
                        z = z if L.get("fora") else min(2.62, z)
                        f = frente(a)
                        de = [cx + f[0] * D, cy + f[1] * D, z]
                        if self.mapa.cabe_camera(de) and (L.get("fora") or self.mapa.em(de[0], de[1]) is not None):
                            achou = True
                            break
                        le -= 3
                    if not achou:
                        continue
                    al = [cx, cy, zal]
                    if len(quem) == 1:                                       # mira no rosto, que fica adiante do centro da cabeca
                        al[0] += frente(base)[0] * .15 * k
                        al[1] += frente(base)[1] * .15 * k
                f, g = [al[i] - de[i] for i in range(3)], min(1, dur / 1.8)
                ate, al2, le2 = list(de), list(al), le
                s = rnd.choice((-1, 1))
                r = (f[1] / math.hypot(f[0], f[1]), -f[0] / math.hypot(f[0], f[1]))
                if mv in ("entra", "sai"):
                    q = (.17 if forte else .11) * g
                    ate = [de[0] + f[0] * q, de[1] + f[1] * q, de[2] + f[2] * q * .5]
                    if mv == "sai":
                        de, ate = ate, de
                elif mv == "lado":
                    q = s * .13 * g * max(1.2, H)
                    ate[0] += r[0] * q
                    ate[1] += r[1] * q
                else:
                    ate[2] += (.16 if t in ("detalhe", "perto") else .42) * g * (1 if el == "baixa" else -1)
                if forte and t in ("detalhe", "perto") and mv == "entra" and dur > .8:      # estalo de zoom na reacao
                    le, le2 = le * .78, le
                if not self.serve([(de, al, le), (ate, al2, le2)], quem, t, ombro):
                    continue
                if anda:                                                     # a camera anda junto: nada pode passar entre ela e quem caminha
                    f, d = frente(self.base[anda]), ACOES[self.atores[anda]["acao"]] * 24 * dur
                    def segue(q):
                        w = [f[0] * d * q, f[1] * d * q]
                        a, b = [de[0] + w[0], de[1] + w[1], de[2]], self.lugar_de[anda]
                        return self.mapa.cabe_camera(a) and all(self.mapa.ve(a, (b[0] + w[0] + e * f[1], b[1] + w[1] - e * f[0], self.olhos(anda) + z)) for e in (-.25, 0, .25) for z in (0, -.7))
                    if not all(segue(q / 8) for q in range(9)):
                        continue
                c = (t if not ombro else "ombro", round(volta(a) / 25), el, mv)
                u = self.usos
                nota = rnd.random() * 1.1 - 2.4 * sum(q[1:3] == c[1:3] for q in u[-3:]) - 1.2 * sum(q[3] == mv for q in u[-2:]) - .9 * sum(q[2] == el for q in u[-2:]) - 1.5 * sum(q == c for q in u[-10:])
                nota += (1.0 if ombro and "ombro" not in [q[0] for q in u[-4:]] else 0) - (.9 if el == "alta" and t in ("detalhe", "perto") else 0) - .06 * max(0, l0 - le2)
                nota -= sum(self.partido(c_, a_, l_, quem, ombro) for c_, a_, l_ in ((de, al, le), (ate, al2, le2)))
                if len(quem) > 1:                                            # quem fica de costas nao conta a historia
                    nota -= sum(2.2 * max(0, abs(volta(math.degrees(math.atan2(de[0] - self.lugar_de[n][0], -(de[1] - self.lugar_de[n][1]))) - self.rosto_em(n))) - 70) / 45 for n in quem)
                nota += self.gosto(t, el, mv, a, quem)
                if len(quem) == 1:
                    nota -= .02 * max(0, abs(volta(a - base)) - 40)
                op.append((nota, len(op), c, de, ate, al, al2, le, le2))
            if op:
                op.sort(reverse=True)
                c = op[0][2]
                self.usos.append(c)                                          # a troca de um plano reprovado nao muda a camera dos outros
                for _ in range(self.troca):                                  # reprovado na previa: proxima camera de outro lado ou altura
                    op = [q for q in op if (q[2][1], q[2][2]) != (op[0][2][1], op[0][2][2])] or op[1:] or op
                _, _, c, de, ate, al, al2, le, le2 = op[0]
                if firme:
                    ate, al2, le = de, al, le2
                g = rnd.uniform(2, 5.5) * rnd.choice((-1, 1)) if c[0] in ("medio", "inteiro", "aberto") and rnd.random() < .55 else rnd.uniform(-1, 1)
                cam = dict(de=[round(v, 3) for v in de], ate=[round(v, 3) for v in ate], alvo=[round(v, 3) for v in al], lente=round(le, 1) if abs(le - le2) < .5 else [round(le, 1), round(le2, 1)], foco=quem[0], abertura=ABRE.get(t, 4), giro=round(g, 1))
                if al2 != al:
                    cam["alvo2"] = [round(v, 3) for v in al2]
                if abs(le - le2) >= .5:
                    cam["ate_u"] = .38
                if anda:
                    cam["segue"] = anda
                return cam
        if len(quem) > 1:
            return self.camera(quem[:-1], t0, forte, dur, sem, firme, anda)
        if self.lado < 90:                                                   # lugar apertado: aceita rosto mais de lado antes de desistir
            antes, self.lado = self.lado, self.lado + 18
            try:
                return self.camera(quem, t0, forte, dur, sem, firme, anda)
            finally:
                self.lado = antes
        raise Erro(f"{self.cen}: nenhuma camera enxerga {quem[0]} ({sem}). Mude o lugar ou a quantidade de gente.")

    def partido(self, c, al, le, quem, ombro):
        """Pessoa que nao e o assunto cortada na borda do quadro."""
        r = 0
        for n, p in self.lugar_de.items():
            if n in quem or n == ombro or n not in self.atores:
                continue
            x, _, z = self.tela(c, al, le, (p[0], p[1], self.olhos(n)))
            if z > .1:
                w = .34 * self.cab / z / (12 / le * self.asp)
                if abs(x) - w < 1 < abs(x) + w:
                    r += 1.0 if z > math.dist(c[:2], self.lugar_de[quem[0]][:2]) + .2 else 2.2
        return r

    # ---- pontos que o diretor de cinema (cinema.py) decide de outro jeito -------------------------
    def abrir_mapa(self):
        return Mapa(self.cen + "_dia")

    def gosto(self, t, el, mv, a, quem):
        """Preferencia de altura, movimento e lado da camera neste plano."""
        return 0

    def limpo(self, de, b):
        """A camera ve a criatura inteira?"""
        return True

    def tamanho(self, op, rnd, quem):
        return op[0] if rnd.random() < .55 else rnd.choice(op)

    def figurantes(self):
        return [q for q in BIB if q.startswith("FIG")] + (["ALUNO", "ALUNA", "ALUNO2"] if self.cen == "escola" else ["MAGO", "MAGA"] if self.cen == "magia" else ["CARLA", "MARCOS", "VO", "ZE"])

    # ---- cenas ------------------------------------------------------------------------------------
    def cena(self, i, c):
        onde = f"cena {i + 1}"
        self.lugar = c["lugar"]
        self.cen, _, hora = self.lugar.partition("_")
        if self.cen not in LUGARES or hora not in ("dia", "tarde", "noite"):
            raise Erro(f"{onde}: lugar {self.lugar!r} nao existe. Existem: {', '.join(LUGARES)} com _dia, _tarde ou _noite")
        if self.cen in NOVOS and not self.blocos:
            raise Erro(f"{onde}: {self.cen} so existe no visual em blocos")
        self.mapa = self.abrir_mapa()
        linhas = [self.partir(l, f"{onde}, linha {n + 1}") for n, l in enumerate(c["texto"])]
        entra = self.deixas(c.get("entra", ""), onde)
        todas = entra + [d for _, _, C in linhas for k in sorted(C) for d in C[k] or []]
        gente = list(dict.fromkeys(n for n, e in todas if isinstance(e, dict)))
        sent = [n for n in gente if any(q == n and e.get("acao") == "sentar" for q, e in todas if isinstance(e, dict))]
        dup = [n for n, e in todas if isinstance(e, dict) and e.get("duplica")]
        pe = [n for n in gente if n not in sent]
        for n in dup:                                                    # guarda a vaga da copia
            pe.insert(pe.index(n) + 1, n + "#D")
        corre = max([ACOES.get(e.get("acao"), 0) * 24 * 2.2 for n, e in todas if isinstance(e, dict)] or [0])
        sem = (self.h["titulo"], self.lugar, *gente, c["texto"][0][:40], i, self.h.get("semente", 0))
        self.armar(pe, sent, min(corre, 5), sem)
        self.bichos = {}
        self.atores, self.povo, self.nova, self.ultimo, self.objs, self.uma = {}, c.get("povo") and [c["povo"], None], True, [], {}, {}
        if c.get("musica"):
            self.clima = c["musica"]
        self.aplicar(entra, {})
        self.uma = {}
        for n, (quem, W, C) in enumerate(linhas):
            self.linha(quem, W, C, f"{onde}, linha {n + 1}")

    def aplicar(self, ds, p):
        mudou = []
        for q, v in ds:
            if isinstance(v, dict):
                if v.get("sai"):
                    self.atores.pop(q, None)
                    continue
                e = dict(self.atores.get(q) or dict(acao="parado", rosto=["neutro"]))
                if v.get("acao", e["acao"]) != e["acao"] or v.get("solta"):
                    e.pop("gesto", None), e.pop("segura", None)
                if "rosto" in v and "gesto" not in v and e.get("gesto") not in NA_MAO:
                    e.pop("gesto", None)
                for k in ("duplica", "aparece", "some", "gira"):                     # acontece uma vez, so neste plano
                    if v.get(k):
                        self.uma.setdefault(q, set()).add(k)
                e.pop("treme", None)
                e.update({k: x for k, x in v.items() if k not in ("duplica", "aparece", "some", "solta", "gira", "sai")})
                self.atores[q] = e
                mudou.append(q)
                if v.get("duplica"):
                    self.atores[q + "#D"] = dict(acao="parado", rosto=["neutro"])
                    mudou.append(q + "#D")
            elif q == "musica":
                self.clima = v[0]
            elif q == "som":
                p.setdefault("sons", []).append([v[0], float(v[1]) if len(v) > 1 else .1])
            elif q == "povo":
                self.povo = v
            elif q == "plano":
                p["_tipo"] = v[0]
            elif q == "efeito":
                p.setdefault("efeitos", []).append([v])
            elif q == "bicho":
                if "sai" in v[2]:
                    self.bichos.pop(v[0], None)
                else:
                    self.chamar(v[0], v[1], v[2])
                    p.setdefault("_bicho", v[0])
            elif q == "mostra":
                p["_quem"] = list(self.atores) if v == ["todos"] else v
            elif q == "pausa":
                p["_pausa"] = v
            elif q == "firme":
                p["_firme"] = 1
            elif q == "objeto":
                x, y = self.ponto(self.centro, self.E, v[1], v[2])
                self.objs[v[0]] = dict(em=[round(x, 3), round(y, 3), round(self.mapa.piso(x, y) + (v[3] if len(v) > 3 else 0), 3)], rot=[0, 0, round(self.E + (v[4] if len(v) > 4 else 0), 1)])
        return mudou

    def chamar(self, n, acao, v):
        """Poe a criatura em frente a quem esta em cena (ou atras, se pedido), do tamanho que cabe no lugar."""
        L, r = LUGARES[self.cen], BICHOS[n.split("#")[0]]
        if n in self.bichos:
            self.bichos[n]["acao"] = acao or "respira"
            return
        teto = L.get("alto", 99 if L.get("fora") else 2.6)
        esc = min(1, teto * .92 / r["altura"]) * (.55 if "pequeno" in v else 1)
        coisa = r.get("coisa")
        H, lado = r["altura"] * esc, 180 if "atras" in v or coisa else 0
        longe = (2.6 if coisa else H * 1.15 + 2.2) * (.75 if "perto" in v else 1.5 if "longe" in v else 1)
        melhor = None
        for d in range(0, 180 if coisa else 80, 10):
            for s in (1, -1):
                f = frente(self.E + lado + s * d)
                for k in range(int(longe * 4), 4 if coisa else 6, -1):
                    x, y = self.centro[0] + f[0] * k / 4, self.centro[1] + f[1] * k / 4
                    dentro = self.mapa.em(x, y) is not None
                    if not L.get("fora") and not (dentro and all(self.mapa.livre(x + a, y + b, .2 if coisa else .3, False) for a in (-H * .18, H * .18) for b in (-H * .12, H * .12))):
                        continue
                    if not self.mapa.ve((*self.centro, 1.6), (x, y, min(2.7, H * .6))) and k > 8:
                        continue
                    if any(math.dist((x, y), e["em"]) < 1.6 for e in self.bichos.values()) or any(math.dist((x, y), q[:2]) < 1.1 for q in self.lugar_de.values()):
                        continue
                    nota = k / 4 - d * .03 + (1.0 if not dentro or self.mapa.livre(x, y, .4, False) else 0)
                    if melhor is None or nota > melhor[0]:
                        melhor = nota, x, y
                    break
        if melhor is None:
            raise Erro(f"{self.lugar}: nao ha espaco para {n}")
        _, x, y = melhor
        z = self.mapa.piso(x, y) if self.mapa.em(x, y) is not None else 0
        self.bichos[n] = dict(em=[round(x, 3), round(y, 3)], z=round(z, 3), giro=round(math.degrees(math.atan2(self.centro[0] - x, -(self.centro[1] - y))), 1), escala=round(esc, 3), acao=acao or "surge", H=H)

    def camera_bicho(self, n, dur, sem):
        """A criatura inteira no quadro, de baixo para cima, com quem esta em cena pequeno na frente dela."""
        rnd, b, L = dado("bicho", *sem), self.bichos[n], LUGARES[self.cen]
        x, y, H = *b["em"], b["H"]
        base, op = math.degrees(math.atan2(self.centro[0] - x, -(self.centro[1] - y))), []
        D0 = math.dist((x, y), self.centro)
        for az in (4, -4, 12, -12, 22, -22, 34, -34, 50, -50):
            for q in (1.55, 1.3, 1.1, .9, .7, .5):
                for z in (.55, 1.1, 2.3 if L.get("fora") else 1.9):
                    D, f = max(1.6, D0 * q + (.6 if q > 1 else 0)), frente(base + az)
                    de = [x + f[0] * D, y + f[1] * D, z + b["z"]]
                    if not (self.mapa.cabe_camera(de) and (L.get("fora") or self.mapa.em(de[0], de[1]) is not None)) or any(math.dist(de[:2], p[:2]) < .8 for p in self.lugar_de.values()):
                        continue
                    if not self.mapa.ve(de, (x, y, min(2.7, H * .7))):
                        continue
                    if not self.limpo(de, b):
                        continue
                    le = 24 * D / (H * (1.42 if self.deitado else 1.30))
                    cheio = min(1, le / 15)                                      # 1: cabe inteira; menos: so a parte de cima
                    le = max(15, min(48, le))
                    al = [x, y, b["z"] + H * (.52 if cheio == 1 else .62)]
                    tapa = sum(abs(self.tela(de, al, le, (p[0], p[1], self.olhos(m)))[0]) < .30 and self.tela(de, al, le, (p[0], p[1], self.olhos(m)))[1] > -.25 and math.dist(de[:2], p[:2]) < D for m, p in self.lugar_de.items() if m in self.atores)
                    junto = sum(abs(self.tela(de, al, le, (p[0], p[1], self.olhos(m)))[0]) < .95 and -1.05 < self.tela(de, al, le, (p[0], p[1], self.olhos(m)))[1] < -.1 for m, p in self.lugar_de.items() if m in self.atores and math.dist(de[:2], p[:2]) < D)
                    c = ("bicho", round(volta(base + az) / 12), z, round(D))
                    op.append((2.2 * cheio + 1.1 * min(1, junto) - 1.6 * tapa - .010 * abs(az) - (.5 if z > 1.5 else 0) - 1.4 * sum(u == c for u in self.usos[-8:]) + rnd.random() * .7, len(op), c, de, al, le))
        if not op:
            return None
        op.sort(reverse=True)
        self.usos.append(op[0][2])
        _, _, _, de, al, le = op[min(self.troca, len(op) - 1)]
        q = min(1, dur / 2) * .10
        ate = [de[i] + (al[i] - de[i]) * q * (1 if i < 2 else .25) for i in range(3)]
        if not self.mapa.cabe_camera(ate) or any(math.dist(ate[:2], p[:2]) < .7 for p in self.lugar_de.values()):
            ate = list(de)
        return dict(de=[round(v, 3) for v in de], ate=[round(v, 3) for v in ate], alvo=[round(v, 3) for v in al], lente=round(le, 1), foco=n, abertura=11, giro=round(rnd.uniform(-4, 4), 1))

    def linha(self, quem, W, C, onde):
        voz, txt = self.h.get("vozes", {}).get(quem, {}), " ".join(W)
        k = f"{zlib.crc32((self.lugar + txt + (repr(sorted((i, repr(d)) for i, d in C.items())) if not W else '')).encode()) % 0xffffff:06x}"
        self.ids[k] += 1
        base = f"p{k}" + (str(self.ids[k]) if self.ids[k] > 1 else "")
        marcos = sorted(C)
        for j, a in enumerate(marcos):
            b = marcos[j + 1] if j + 1 < len(marcos) else len(W)
            p = dict(id=base + ("" if j == 0 else "abcdefghijklmnopqrstuvwxyz"[j - 1]), cena=self.lugar)
            self.uma = {}
            mudou = self.aplicar(C[a] or [], p)
            if j:
                p["junto"], p["falas"] = f"#{a}", []
            else:
                p["falas"] = [dict(quem=quem, texto=txt)] if W else []
            pausa = p.pop("_pausa", 0)
            if not W:
                p["minimo"] = max(.6, pausa or 1.2)
            elif pausa:
                p["sobra"] = pausa
            dur = max(.6, (b - a) / 3.3) if W else p["minimo"]
            self.plano(p, mudou, voz.get("ator"), dur, (base, j, self.h.get("semente", 0)))
            self.planos.append(p)
            if self.clima != (self.musica[-1][1] or "nenhuma" if self.musica else ""):
                self.musica.append([p["id"], None if self.clima == "nenhuma" else self.clima, {"tensao_comica": .46, "festa": .54}.get(self.clima, .50)])
        cab = next((p for p in reversed(self.planos) if "junto" not in p), None)
        extra = sum(p.pop("sobra", 0) for p in self.planos if p["id"].startswith(base))
        if cab is not None and extra:
            cab["sobra"] = extra

    def plano(self, p, mudou, fala, dur, sem):
        A, rnd, b = self.atores, dado("plano", *sem), p.pop("_bicho", None)
        quem, tipo = p.pop("_quem", None), p.pop("_tipo", None)
        if quem and quem[0] in self.bichos:
            b, quem = quem[0], None
        elif quem or tipo:
            b = None
        if quem and any(q not in A for q in quem):
            raise Erro(f"mostra {quem}: nao esta em cena ({', '.join(A)})")
        if not A:
            raise Erro(f"{self.lugar}: plano sem ninguem em cena")
        if fala in A:
            p["fala"] = fala
        gente = [n for n in A if not A[n].get("fundo")] or list(A)
        if quem is None:
            novos = [n for n in mudou if n in gente]
            resto = [n for n in gente if [n] != self.ultimo]
            if self.uma:
                quem = [n for n in A if n.split("#")[0] in {q.split("#")[0] for q in self.uma}]
            elif fala in A:
                ouve = [n for n in gente if n != fala]
                quem = [fala] if self.ultimo != [fala] or not ouve else ouve[:1] if rnd.random() < .55 else [fala, ouve[0]]
            elif self.nova:
                quem = gente
            elif novos:
                quem = novos[:3]
            else:
                quem = gente if len(gente) > 1 and len(self.ultimo) == 1 and rnd.random() < .4 else [rnd.choice(resto or gente)]
            quem = quem[:4] if self.nova or self.uma else quem[:3]
        forte = any(set(A[n]["rosto"]) & FORTES for n in quem)
        if tipo is None:
            a = self.usos[-1][0] if self.usos else ""
            move = any(A[n]["acao"] in ("andar", "correr", "dancar") for n in quem)
            if self.nova:
                op = ["aberto", "inteiro"] if len(self.planos) else ["medio", "inteiro"]
            elif self.uma:
                op = ["inteiro", "aberto"]
            elif len(quem) > 1:
                op = ["inteiro", "aberto"]
            elif move:
                op = ["inteiro", "medio", "aberto"]
            elif any(A[n].get("gesto") in ("celular", "tocar", "caixa", "bandeja", "segurar") or A[n].get("segura") for n in quem):
                op = ["medio", "perto"]
            elif forte:
                op = ["detalhe", "perto", "medio"]
            else:
                op = ["perto", "medio", "inteiro", "detalhe"]
            op = [t for t in op if t != a] or op
            tipo = self.tamanho(op, rnd, quem)
        anda = next((n for n in quem if A[n]["acao"] in ("andar", "correr")), None)
        self.troca = self.h.get("evitar", {}).get(p["id"], 0)
        cb = self.camera_bicho(b, dur, sem) if b else None
        p["cam"] = cb or self.camera(quem, tipo, forte, dur, sem, p.pop("_firme", 0), anda)
        p.pop("_firme", 0)
        self.ultimo = quem
        p["atores"], obs = {}, {k: dict(v) for k, v in self.objs.items()}
        for n, e in A.items():
            p["atores"][n] = self.ficha(n, e, dur, rnd, fala == n, quem)
            o = e.get("segura") or NA_MAO.get(e.get("gesto"))
            if o:
                nome = o if o not in obs else f"{o}.{sum(k.split('.')[0] == o for k in obs) + 1}"
                obs[nome] = {"mao": [n, "RL" if o.split(".")[0] in DUAS else "R"], **({"gira": 0} if o.split(".")[0] in DUAS | {"BANDEJA", "PROVA"} else {}), **({"desvio": [0, 0, .06 if o.startswith("BANDEJA") else -.24]} if o.startswith(("BANDEJA", "PROVA")) else {})}
        for n, e in self.bichos.items():
            p["atores"][n] = {**{k: e[k] for k in ("em", "z", "giro", "escala")}, "acao": "parado", "bicho": e["acao"]}
        for n in [n for n, e in self.bichos.items() if e["acao"] == "foge"]:
            self.bichos.pop(n)
        for e in self.bichos.values():                                    # surge e ataca acontecem uma vez; depois ela so respira ou encara
            e["acao"] = {"surge": "encara", "ataca": "respira", "ruge": "encara"}.get(e["acao"], e["acao"])
        for n, q in self.uma.items():
            self.efeito(p, n, q, obs)
        if self.povo:
            self.multidao(p, rnd)
        if self.cen == "avenida" and tipo in ("aberto", "aereo", "inteiro"):
            r = rnd.uniform(-6, 6)
            obs.update({f"CARRO.{rnd.randrange(4)}": dict(em=[-1.6, round(self.centro[1] + 16 + r, 1), 0], rumo=[0, -9, 0]), f"CARRO.{4 + rnd.randrange(4)}": dict(em=[1.6, round(self.centro[1] - 14 + r, 1), 0], rot=[0, 0, 180], rumo=[0, 8, 0])})
        if obs:
            p["objetos"] = obs
        amb = LUGARES[self.cen].get("som")
        if amb:
            p.setdefault("sons", []).append(["grilos" if amb == "passaros" and self.lugar.endswith("noite") else amb, 0])
        if anda:                                                          # a caminhada continua no proximo corte, se houver espaco
            for n in A:
                if A[n]["acao"] in ("andar", "correr"):
                    f, q = frente(self.base[n]), self.lugar_de[n]
                    d = ACOES[A[n]["acao"]] * 24 * dur
                    x = q[0] + f[0] * d, q[1] + f[1] * d
                    if all(self.mapa.livre(x[0] + f[0] * k * .2, x[1] + f[1] * k * .2, .45) for k in range(int(d * 1.7 / .2) + 1)):
                        self.lugar_de[n] = (*x, self.mapa.piso(*x))
        self.nova = False

    def ficha(self, n, e, dur, rnd, falando, quem):
        """Marcacao + atuacao: ninguem fica parado sem fazer nada."""
        x, y, z = self.lugar_de[n]
        r = dict(em=[round(x, 3), round(y, 3)], giro=round(self.giro(n), 1), acao=e["acao"])
        if abs(z) > .03:
            r["z"] = round(z, 3)
        F = e["rosto"]
        r["rosto"] = F[0] if len(F) == 1 else [[0, F[0]]] + [[round(.42 + .4 * i / max(1, len(F) - 1), 2), f] for i, f in enumerate(F[1:])]
        if len(F) > 1:                                                    # a mudanca de rosto acontece uma vez; depois fica o ultimo
            e["rosto"] = F[-1:]
        c = self.cabeca(n)
        if e["acao"] in ("parado", "sentar"):
            v = rnd.uniform(5, 12) * rnd.choice((-1, 1))
            if len(F) > 1 and F[-1] in FORTES | {"desconfiado"}:              # percebe: a cabeca chega junto com o rosto
                r["vira"] = [[0, round(c * .3 - v, 1)], [.36, round(c * .3 - v, 1)], [.58, round(c, 1)]]
                r["cabeca"] = [[0, 6], [.36, 7], [.58, -4], [1, -2]]
            else:
                r["vira"] = [[0, round(c + v, 1)], [round(rnd.uniform(.35, .6), 2), round(c - v * .5, 1)], [1, round(c + v * .2, 1)]]
                r["cabeca"] = [[0, 0], [round(rnd.uniform(.25, .5), 2), round(rnd.uniform(4, 9), 1)], [.8, 0]] if rnd.random() < .55 else [[0, round(rnd.uniform(-2, 4), 1)], [1, round(rnd.uniform(-3, 3), 1)]]
            r["inclina"] = [[0, 0], [1, round(rnd.uniform(1, 5), 1)]]
        else:
            r["vira"] = round(c, 1)
        if e["acao"] == "sentar":
            r["modo"] = self.modo(e)
        if e["acao"] in ("andar", "correr"):
            r["vel"] = ACOES[e["acao"]]
            if e["acao"] == "correr":
                r.pop("vel")
        if e["acao"] == "dancar":
            r.update(estilo=e.get("estilo", "animado"), bpm=120)
        g = e.get("gesto")
        if g is None and e["acao"] in ("parado", "sentar") and not e.get("segura"):
            if falando:
                g = rnd.choice(("explicar", "abertos", "explicar", "ombros", "mao") if not set(F) & {"bravo", "indignado"} else ("apontar", "abertos", "explicar"))
            elif e["acao"] == "parado":                                    # pose de descanso propria de cada um, fixa na cena
                g = dado("pose", n, *self.centro).choice(("bolso", "cruzar", "cintura", "bolso", None))
        if e.get("segura") and g is None:
            g = "caixa" if e["segura"].split(".")[0] in DUAS else "segurar"
        if g in LARGOS and any(q != n and q in self.atores and math.dist(q_[:2], (x, y)) < 1.45 for q, q_ in self.lugar_de.items()):
            g = "explicar" if e["acao"] in ("parado", "sentar") else None        # braco aberto bateria em quem esta do lado
        if g:
            r["gesto"] = g
        if e.get("treme") or F[-1] in ("chocado",):
            r["treme"] = 1.2 if e.get("treme") else .5
        if falando and "falando" not in F and F[-1] == "neutro":
            r["rosto"] = "falando"
        return r

    def efeito(self, p, n, quais, obs):
        a = p["atores"].get(n)
        if not a:
            return
        fora = [0, 0, -120]
        if "duplica" in quais:
            d = n + "#D"
            q, b = p["atores"][d], self.lugar_de[n]
            t = self.lugar_de[d]
            v = [round(t[0] - b[0], 3), round(t[1] - b[1], 3), 0]
            q.update(em=a["em"], giro=a["giro"], salto=[[0, fora], [.179, fora], [.18, [0, 0, 0]], [.38, v], [1, v]], **({"z": a["z"]} if "z" in a else {}))
            obs["ONDA"] = dict(em=[round(b[0] + v[0] / 2, 3), round(b[1] + v[1] / 2, 3), round(b[2], 3)], esc=[[0, .001], [.16, .001], [.18, .3], [.48, 1.25]], some=.5)
            p["funde"] = [[n, d]]
            p.setdefault("sons", []).append(["clonar", .15])
        if "aparece" in quais or "some" in quais:
            ap = "aparece" in quais
            a["salto"] = [[0, fora], [.219, fora], [.22, [0, 0, 0]], [1, [0, 0, 0]]] if ap else [[0, [0, 0, 0]], [.419, [0, 0, 0]], [.42, fora], [1, fora]]
            u = .22 if ap else .42
            obs["ONDA"] = dict(em=[*a["em"], round(self.lugar_de[n][2], 3)], esc=[[0, .001], [u - .06, .001], [u - .04, .4], [u + .28, 1.25]], some=u + .3)
            p.setdefault("sons", []).append(["clonar", round(.1 + u * .5, 2)])
            if not ap:
                self.atores.pop(n)

    def multidao(self, p, rnd):
        """Figurantes atras do palco, em lugares livres, longe da linha de visao."""
        n, ac = self.povo
        sem, c = dado("povo", self.lugar, *self.centro), p["cam"]
        nomes = [q for q in self.figurantes() if q not in self.lugar_de]
        postos = [q[:2] for q in self.lugar_de.values()]
        L = LUGARES[self.cen]
        livres = [a for a in L.get("assentos", []) if all(math.dist(a[:2], q) > .5 for q in postos)] if self.cen in ("escola", "magia") else []
        for i in range(n):
            q = nomes[i % len(nomes)] + (f"#{i}" if i >= len(nomes) else "")
            if livres:
                x, y, g = livres.pop(sem.randrange(len(livres)))[:3]
                e = dict(em=[x, y], giro=g, acao="sentar", modo="mesa", rosto=sem.choice(ROSTOS[:3]), vira=[[0, 10], [.5, -12], [1, 4]])
                if self.no_caminho(c, (x, y), 1.27, p):
                    postos.append((x, y))
                    continue
                postos.append((x, y))
                p["atores"][q] = e
                continue
            for _ in range(80):
                x, y = self.ponto(self.centro, self.E, sem.uniform(-4, 4), sem.uniform(1.6, 6.5))
                anda = (ac or ("andar" if L.get("fora") else "parado"))
                g = self.E + (sem.choice((90, -90, 0, 180)) if anda == "andar" else sem.uniform(-70, 70))
                f = frente(g)
                if self.mapa.livre(x, y, .38) and all(math.dist((x, y), o) > 1.05 for o in postos) and (anda != "andar" or all(self.mapa.livre(x + f[0] * k, y + f[1] * k, .36) and all(math.dist((x + f[0] * k, y + f[1] * k), o) > .9 for o in postos) for k in (.6, 1.2, 1.9))):
                    postos += [(x, y)] + ([(x + f[0] * 1.2, y + f[1] * 1.2)] if anda == "andar" else [])
                    z = self.mapa.piso(x, y)
                    if not self.no_caminho(c, (x, y), 1.75, p):
                        p["atores"][q] = dict(em=[round(x, 3), round(y, 3)], giro=round(g, 1), acao=anda, rosto=sem.choice(ROSTOS[:4]), **(dict(vel=.032) if anda == "andar" else dict(estilo="animado", bpm=120) if anda == "dancar" else dict(gesto=sem.choice(("bolso", "cruzar", "cintura", "celular")))), **(dict(z=round(z, 3)) if abs(z) > .03 else {}))
                        if p["atores"][q].get("gesto") == "celular":
                            p["atores"][q]["gesto"] = "bolso"
                    break

    def no_caminho(self, c, q, h, p):
        """O figurante fica entre a camera e o assunto, ou colado na lente?"""
        s = self.lugar_de.get(c["foco"], (*self.centro, 0))
        for k in ("de", "ate"):
            a = c[k]
            d = math.dist(a[:2], s[:2])
            u = ((q[0] - a[0]) * (s[0] - a[0]) + (q[1] - a[1]) * (s[1] - a[1])) / max(1e-6, d * d)
            if math.dist(a[:2], q) < 1.1 or 0 < u < 1 and math.dist(q, (a[0] + (s[0] - a[0]) * u, a[1] + (s[1] - a[1]) * u)) < .62:
                return True
        return False

    def rodar(self):
        self.clima = "malandro"
        for i, c in enumerate(self.h["cenas"]):
            self.cena(i, c)
        lg = self.h.get("idioma", "pt")
        livre = VOZ_LIVRE[lg] if self.blocos else {}
        base = {"mistura": {"pm_alex": 1.0}, "tom": 0}
        v = {"narrador": {"mistura": livre["narrador"], "tom": 0} if livre else base}
        for k, d in self.h.get("vozes", {}).items():
            tipo = d.get("voz", "jovem")
            v[k] = {**({"mistura": livre.get(tipo, livre["jovem"]), "tom": TOM.get(tipo, 0)} if livre else base), **({"efeito": d["efeito"]} if d.get("efeito") else {})}
        falta = {f["quem"] for p in self.planos for f in p["falas"]} - set(v)
        if falta:
            raise Erro(f"voz sem ficha em 'vozes': {', '.join(sorted(falta))}")
        return dict(titulo=self.h["titulo"], perfil=self.h.get("perfil", ("mundo" if self.deitado else "curto") if self.blocos else "tiktok_facebook"), **({"idioma": self.h["idioma"]} if self.h.get("idioma", "pt") != "pt" else {}), fps=self.h.get("fps", 30), fim_preto=0, legenda="adulto", variacao=self.h.get("variacao", 0), **({"visual": self.visual} if self.blocos else {}), **({"personagens": self.h["personagens"]} if self.h.get("personagens") else {}),
                    vozes=v, musica=self.musica, planos=self.planos)

    def variedade(self):
        u = self.usos
        return f"{len(self.planos)} planos, {len(self.palcos)} palcos, {len(set(u))} cameras diferentes, {sum(a == b for a, b in zip(u, u[1:]))} repetidas em seguida, {dict(Counter(q[0] for q in u))}"


def novo(h):
    """O diretor certo para a historia: visual aprovado (rico) usa as regras de cinema.py."""
    if h.get("visual") == "rico":
        from cinema import Cinema
        return Cinema(h)
    return Diretor(h)


def compilar(arq, saida):
    d = novo(json.load(open(arq)))
    json.dump(d.rodar(), open(saida, "w"), ensure_ascii=False, indent=1)
    return d


if __name__ == "__main__":
    print("[ARKIDIA]", compilar(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(sys.argv[1])) + "/roteiro.gerado.json").variedade())
