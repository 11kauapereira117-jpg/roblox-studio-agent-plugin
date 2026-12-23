"""DIRECAO DE CINEMA: regras permanentes do visual aprovado ("visual": "rico"), aplicadas sozinhas em todo episodio.

Estende diretor.py (palco, camera conferida contra o mapa, atuacao) com o que as referencias do canal ensinam. Medido em onze videos enviados:
corte mediano entre 1,0 e 2,1 s; nove em cada dez planos ate 3,2 s; quase nenhum silencio, entao cada pausa e escolhida.
  camera   aberto, medio e fechado se alternam; aereo apresenta lugar; de baixo para o que impoe; o acontecimento manda no movimento
  ritmo    gancho no primeiro plano; plano curto em perseguicao e luta; pausa so antes de revelacao e depois de piada, com intervalo minimo
  atuacao  antecipacao, susto, troca de peso, olhos que se movem; o gesto comeca depois do corte, uma pessoa de cada vez
  efeito   magia 3D, baque, poeira e clarao nascem do mesmo acontecimento e continuam no plano seguinte"""
import json
import math
import os
import re

import diretor
from diretor import ACOES, BICHOS, FORTES, LUGARES, Diretor, Erro, Mapa, dado, frente
from lexico import EMOCOES, emocao

AVATARES = json.load(open(f"{diretor.MOTOR}/biblioteca/avatares.json"))
CLASSE = {"aereo": "A", "aberto": "A", "bicho": "A", "inteiro": "I", "medio": "M", "ombro": "M", "perto": "C", "detalhe": "C"}
AGITA = {"pressa", "luta"}
LENTO = {"misterio", "medo", "tristeza", "cansaco"}
SURGE = re.compile(r"\b(surge|aparece|magia (portal|explosao|raio|vortice))\b")
ENTRE_PAUSAS = 24                                                       # palavras: cerca de 8 s entre uma pausa e outra
ENTRE_MUSICAS = 26
TROCA_MUSICA = {"susto", "medo", "pressa", "luta", "vitoria", "tristeza", "magia"}
CORES = {"portal": "4FF0A0", "vortice": "9A5CFF", "aura": "FFC83C", "espiral": "38C8FF", "raio": "7AB8FF", "explosao": "FF8A1E", "faiscas": "FFD98A"}
# quanto dura (None: ate o fim da cena), [segundo, forca, queda] do clarao, baque da camera, precisa ser visto por inteiro
MAGIA = {"portal": (None, [.05, 1.0, 2.5], .7, 1), "vortice": (None, [.1, .6, 1.5], 0, 0), "aura": (6, [.05, .5, 3], 0, 0), "espiral": (4, [.05, .7, 2.5], 0, 0), "raio": (.45, [.0, 2.4, 9], 1.1, 0),
         "explosao": (2.6, [.0, 2.6, 5], 2.0, 1), "destrocos": (1.8, None, .8, 0), "papeis": (4.5, None, 0, 0), "faiscas": (3, [.05, .35, 3], 0, 0)}
IMPOE = {"vitoria", "luta", "raiva"}
VISTA = {"feira", "castelo", "floresta", "magia"}                       # cenarios com um lado bonito: castelo, fonte ou vitral ficam atras do elenco
RELAXA = {"chocado": "surpreso", "surpreso": "neutro", "risada": "sorriso", "genial": "sorriso", "bravo": "desconfiado", "indignado": "desconfiado", "vergonha": "neutro"}
PASSAGEIRO = {"tocar", "apontar", "boca", "acenar", "bater", "empurrar", "puxar", "cabeca", "psiu", "cobrir", "comemorar", "testa", "ombros", "abertos", "fuga", "explicar"}
DUAS_MAOS = {"CAIXA", "PIZZA", "UNIFORME"}


def q_nota(q, t, el, mv):
    if q.get("el") == "baixa" and t in ("perto", "detalhe") and el == "baixa":
        return .5 + q.get(mv, 0)
    return (1.7 if q.get("el") == el else 0) + q.get(mv, 0)


class Cinema(Diretor):
    def __init__(self, h):
        super().__init__(h)
        self.elenco = {**AVATARES, **self.elenco, **AVATARES, **h.get("personagens", {})}
        self.base_ritmo, self.relogio, self.magias, self.quer = self.ritmo, 0.0, [], {}
        self.desde_pausa, self.desde_musica, self.fez, self.corria, self.reacao, self.vistos = ENTRE_PAUSAS, 0, {}, set(), None, set()
        self.quadros, self.idade_rosto, self.idade_gesto = [], {}, {}
        for n in VISTA:
            LUGARES[n] = dict(LUGARES[n], olhar=(0, 80))
        LUGARES["magia"]["zona"] = (-1.7, 1.7, -4.4, -1.6)                    # fora do circulo aceso, que estoura as maos

    # ---- lugar --------------------------------------------------------------------------------------
    def abrir_mapa(self):
        for n in (f"rico_{self.cen}_dia", f"{self.cen}_dia"):
            if os.path.isfile(f"{diretor.MOTOR}/biblioteca/mapas/{n}.json"):
                return Mapa(n)
        raise Erro(f"{self.cen}: falta o mapa (godot/mapear.py)")

    def figurantes(self):
        if self.cen in ("feira", "castelo", "magia", "floresta"):
            return ["GUARDA", "CONFEITEIRA", "MAGA", "MESTRE", "CAIO", "NINA", "LEO"]
        return [q for q in super().figurantes() if q not in ("MAGO",)]

    # ---- ritmo --------------------------------------------------------------------------------------
    def partir(self, linha, onde):
        """Perseguicao e luta cortam mais; misterio e tristeza respiram um pouco."""
        emo = emocao(re.sub(r"\{[^}]*\}", " ", linha))
        agita = emo in AGITA or re.search(r"\b(correr|ataca|ruge|efeito (impacto|correria))\b", linha)
        self.ritmo = self.base_ritmo * (.76 if agita else 1.12 if emo in LENTO else 1)
        quem, W, C = super().partir(linha, onde)
        nobre = lambda ds: any(q in ("bicho", "magia", "plano", "mostra") for q, _ in ds or [])
        for i in sorted(C)[1:]:                                          # corte com menos de tres palavras so quando algo acontece
            ant = max(k for k in C if k < i)
            if i - ant < 3 and not nobre(C[i]):
                C[ant] = (C[ant] or []) + (C.pop(i) or [])
            elif i - ant < 3 and ant and not nobre(C[ant]):
                C[i] = (C.pop(ant) or []) + (C[i] or [])
        return quem, W, C

    def respirar(self, texto):
        """Separa a revelacao do que vem antes, para existir uma pausa de verdade entre as duas, e abre espaco depois da piada."""
        r = []
        for l in texto:
            narra = not re.match(r"\s*(?:\{[^}]*\}\s*)*[a-z_]+:\s", l)
            g = next((g for g in re.finditer(r"\{[^}]*\}", l) if SURGE.search(g.group())), None) if narra else None
            if g:
                antes = re.sub(r"\{[^}]*\}|\|", " ", l[:g.start()]).split()
                depois = re.sub(r"\{[^}]*\}|\|", " ", l[g.end():]).split()
                if len(antes) >= 3 and len(depois) >= 2 and antes[-1][-1] in ".,;:!?…":
                    r += [l[:g.start()].rstrip(), l[g.start():]]
                    continue
            r.append(l)
        saida = []
        for i, l in enumerate(r):
            limpo = re.sub(r"\{[^}]*\}|\|", " ", l)
            n, ja = len(limpo.split()), re.search(r"\bpausa [\d.]+", l)
            self.desde_pausa += n
            vem = i + 1 < len(r) and any(SURGE.search(g.group()) and len(re.sub(r"\{[^}]*\}|\|", " ", r[i + 1][:g.start()]).split()) < 5 for g in re.finditer(r"\{[^}]*\}", r[i + 1]))
            graca = i + 1 < len(r) and (emocao(limpo) == "piada" or "efeito piada" in l)
            if n < 2 or self.desde_pausa < ENTRE_PAUSAS:
                l = re.sub(r"(; )?\bpausa [\d.]+", "", l)
                l = re.sub(r"\{\s*;?\s*\}", "|", re.sub(r"\{\s*; ", "{", l))
            elif vem or graca or ja:
                if not ja:
                    l = l.rstrip() + " {pausa " + (".38" if vem else ".5") + "}"
                self.desde_pausa = 0
            saida.append(l)
        return saida

    def cena(self, i, c):
        lugar = re.sub(r"^praca_", "feira_", c["lugar"])                     # no visual aprovado a praca e a feira
        self.magias, self.fez, self.corria, self.reacao, self.mudou_lugar = [], {}, set(), None, lugar not in self.vistos
        self.vistos.add(lugar)
        super().cena(i, dict(c, lugar=lugar, texto=self.respirar(c["texto"])))

    def linha(self, quem, W, C, onde):
        self.W, self.marcos, self.C = W, sorted(C), C
        emo = emocao(" ".join(W))
        self.desde_musica += len(W)
        surge = next((v[0] for ds in C.values() for q, v in ds or [] if q == "bicho" and v[1] == "surge" and not BICHOS[v[0].split("#")[0]].get("coisa")), None)
        if surge or emo in TROCA_MUSICA and self.desde_musica >= ENTRE_MUSICAS:       # a trilha acompanha a emocao, sem trocar a toda hora
            nova = "tensao" if surge and self.clima == "medo" else "medo" if surge else EMOCOES[emo][1]
            if not any(q == "musica" for ds in C.values() for q, _ in ds or []) and nova != self.clima:
                self.clima, self.desde_musica = nova, 0
        super().linha(quem, W, C, onde)

    # ---- magia --------------------------------------------------------------------------------------
    def aplicar(self, ds, p):
        mudou, resto, alvo = [], [], None
        for q, v in ds:
            if isinstance(v, dict):
                alvo = q
            if q == "magia":
                p.setdefault("_magia", []).append(v if len(v) > 1 or v[0] not in ("aura", "espiral", "faiscas") or alvo is None else [v[0], alvo])
            elif q == "efeito" and v == "magia" and not any(d[0] == "magia" for d in ds):       # a emocao de magia acende quem a vive
                p.setdefault("_magia", []).append(["aura"] + ([alvo] if alvo else []))
                resto.append((q, v))
            elif q == "efeito" and v == "impacto" and not any(d[0] in ("magia", "bicho") for d in ds):
                p.setdefault("_magia", []).append(["destrocos"])
                resto.append((q, v))
            elif q == "bicho" and v[0].split("#")[0] == "PORTAL" and v[1] == "surge" and "sai" not in v[2]:
                p.setdefault("_magia", []).append(["portal"])
            elif q == "bicho" and v[0].split("#")[0] == "PORTAL":
                continue
            else:
                resto.append((q, v))
        mudou += super().aplicar(resto, p)
        for m in p.pop("_magia", []):
            self.conjurar(m, p)
        return mudou

    def vago(self, sem, d0, d1, larg=.35):
        """Ponto livre atras do elenco, visivel do palco, para um acontecimento."""
        rnd, melhor = dado("vago", *sem), None
        for _ in range(240):
            l, f = rnd.uniform(-2.4, 2.4), rnd.uniform(d0, d1)
            x, y = self.ponto(self.centro, self.E, l, f)
            if self.mapa.em(x, y) is None or not self.mapa.livre(x, y, larg, False) or not self.mapa.ve((*self.centro, 1.5), (x, y, 1.5)):
                continue
            if any(math.dist((x, y), q[:2]) < 1.3 for q in self.lugar_de.values()) or any(math.dist((x, y), b["em"]) < 1.6 for b in self.bichos.values()):
                continue
            nota = -abs(f - (d0 + d1) / 2) * .4 - .12 * abs(l) + rnd.random() * .4
            if melhor is None or nota > melhor[0]:
                melhor = nota, x, y
        return melhor and (melhor[1], melhor[2], self.mapa.piso(melhor[1], melhor[2]))

    def conjurar(self, v, p):
        t, quem = v[0], [q for q in v[1:] if q in self.lugar_de or q in self.bichos]
        if t in ("portal", "vortice", "aura") and any(m["tipo"] == t and m["_vai"] > self.relogio for m in self.magias):
            return                                                       # ja esta acesa: continua em vez de recomecar
        sem = (t, *self.centro, len(self.magias))
        dura, clarao, baque, ver = MAGIA[t]
        m = dict(tipo=t, semente=1 + dado(*sem).randrange(90))
        if t in CORES:
            m["cor"] = CORES[t]
        em = lambda q: (*self.lugar_de[q],) if q in self.lugar_de else (*self.bichos[q]["em"], self.bichos[q]["z"])
        ch = LUGARES[self.cen].get("alto", 99 if LUGARES[self.cen].get("fora") else 2.6 if self.cen != "magia" else 6)
        if quem:
            x, y, z = em(quem[0])
        elif t in ("aura", "espiral") and self.atores:
            quem = [next(iter(self.atores))]
            x, y, z = em(quem[0])
        elif t in ("papeis", "faiscas"):
            x, y, z = *self.centro, self.mapa.piso(*self.centro)
        elif t == "vortice":
            if not LUGARES[self.cen].get("fora"):
                return
            f = frente(self.E)
            x, y, z = self.centro[0] - f[0] * 40, self.centro[1] - f[1] * 40, 34
            m.update(raio=24, inclina=22, giro=round(self.E, 1))
        else:
            q = self.vago(sem, *((1.9, 3.4) if t == "portal" else (2.4, 4.6)), .5 if t == "portal" else .3)
            if q is None:
                self.avisos.append(f"{self.lugar}: sem espaco para {t}")
                return
            x, y, z = q
        if t == "portal":
            r = min(1.5, ch / 2 - .1)
            m.update(raio=round(r, 2), giro=round(math.degrees(math.atan2(self.centro[0] - x, -(self.centro[1] - y))), 1))
            z += r + .12
        elif t == "raio":
            alvo = em(quem[1]) if len(quem) > 1 else None
            m["alvo"] = [round(k, 3) for k in ((alvo[0], alvo[1], alvo[2] + 1.2) if alvo else (x, y, z + .05))]
            x, y, z = (x, y, z + 1.45) if quem and alvo else (x + .5, y + .4, z + min(9, ch - .15))
            m.update(largura=.07, ramos=2)
        elif t == "explosao":
            m.update(esc=1.2 if ch > 4 else .7, chao=round(z, 3), n=40)
            z += .45
        elif t == "destrocos":
            m.update(esc=.7, chao=round(z, 3), n=26)
            z += .3
        elif t == "aura":
            m.update(raio=.8, altura=2.2, n=34)
        elif t == "espiral":
            m.update(raio=1.0, altura=min(3.2, ch - .3))
        elif t == "faiscas":
            m.update(area=[3.2, 3.2, 2.4], n=54)
            z += .3
        m["em"] = [round(k, 3) for k in (x, y, z)]
        m.update(_nasce=self.relogio, _vai=self.relogio + (dura or 999), _quem=quem[0] if quem and t in ("aura", "espiral") else None)
        self.magias.append(m)
        p.setdefault("_novas", []).append(m)
        if clarao:
            p.setdefault("reage", []).append(clarao)
        if baque:
            p.setdefault("baques", []).append([.08, baque])
        if t in ("explosao", "destrocos"):
            p.setdefault("poeira", []).append(dict(t=.04, em=[m["em"][0], m["em"][1], m["chao"]], esc=2.0 if t == "explosao" else 1.3))
        if ver and "_quem" not in p and "_tipo" not in p:
            H = 2 * m["raio"] + .2 if t == "portal" else 2.6
            self.bichos["@" + t] = dict(em=m["em"][:2], z=round(z - (m["raio"] + .12 if t == "portal" else .45), 3), giro=0, escala=1, acao="respira", H=H)
            p.setdefault("_bicho", "@" + t)
        if m["_quem"] in self.atores and self.atores[m["_quem"]]["acao"] == "parado":      # quem recebe o poder sente
            e = self.atores[m["_quem"]]
            e["rosto"] = [e["rosto"][-1] if e["rosto"][-1] != "genial" else "surpreso", "genial"]
            self.idade_rosto[m["_quem"]] = 0
        if t in ("portal", "explosao", "raio"):
            p["_susto"] = (m["em"][:2], .10)

    # ---- plano --------------------------------------------------------------------------------------
    def gosto(self, t, el, mv, a, quem):
        n = q_nota(self.quer, t, el, mv)
        self.chave = quem[0], round(diretor.volta(a) / 22), el
        n -= 1.3 * sum(k[:2] == self.chave[:2] for k in self.quadros[-8:])
        n -= 1.0 * sum(k == self.chave for k in self.quadros[-12:])      # a mesma pessoa pelo mesmo lado cansa
        if self.cen in VISTA:
            n += {"aberto": 1.4, "inteiro": 1.0, "medio": .5}.get(t, .2) * math.cos(math.radians(a))
        return n

    def limpo(self, de, b):
        (x, y), H = b["em"], b["H"]
        d = math.dist(de[:2], (x, y))
        r = ((y - de[1]) / d, -(x - de[0]) / d)
        for s in (-.24, .24):
            for z in (.35, .7):
                if not self.mapa.ve(de, (x + r[0] * s * H, y + r[1] * s * H, b["z"] + min(2.8, z * H))):
                    return False
        if any(n in self.atores and math.dist(de[:2], p[:2]) < 1.35 for n, p in self.lugar_de.items()) or self.atropela(de):
            return False
        return not self.portal_no_meio(de, (x, y))

    def atropela(self, de, anda=None):
        """Quem corre ou anda passa por cima da camera durante o plano?"""
        for n, e in self.atores.items():
            if e["acao"] in ("andar", "correr") and (anda is None or n != anda):
                f, p, d = frente(self.base[n]), self.lugar_de[n], ACOES[e["acao"]] * 24 * (self.dur + .4)
                if any(math.dist(de[:2], (p[0] + f[0] * d * k / 8, p[1] + f[1] * d * k / 8)) < 1.2 for k in range(9)):
                    return True
        return False

    def serve(self, cams, quem, t, perto_ok=None):
        if not self.segue and any(self.atropela(c) for c, _, _ in cams):
            return False
        return super().serve(cams, quem, t, perto_ok)

    def portal_no_meio(self, a, b):
        """O disco do portal fica entre a camera e o assunto?"""
        d = math.dist(a[:2], b[:2])
        for m in self.magias:
            if m["tipo"] == "portal" and math.dist(m["em"][:2], b[:2]) > .5:
                p = m["em"]
                u = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / max(1e-6, d * d)
                if math.dist(a[:2], p[:2]) < m["raio"] or 0 < u < 1 and math.dist(p[:2], (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)) < m["raio"] + .15:
                    return True
        return False

    def livre_ate(self, c, n):
        return super().livre_ate(c, n) and not self.portal_no_meio(c, self.lugar_de[n])

    def partido(self, c, al, le, quem, ombro):
        r = super().partido(c, al, le, quem, ombro)
        for n, p in self.lugar_de.items():                                  # ombro ou braco enorme colado na lente
            if n in self.atores and n not in quem and n != ombro and math.dist(c[:2], p[:2]) < 1.6:
                x, _, z = self.tela(c, al, le, (p[0], p[1], 1.1))
                r += 3.0 if z > .1 and abs(x) < 1.6 else 0
        return r

    def camera(self, quem, t0, forte, dur, sem, firme=False, anda=None):
        if t0 == "aereo":
            c = self.vista(dur, sem)
            if c:
                return c
            t0 = "aberto"
        self.segue = anda
        c = super().camera(quem, t0, forte, dur, sem, firme, anda)
        lado = lambda c: round(diretor.volta(math.degrees(math.atan2(c["de"][0] - c["alvo"][0], -(c["de"][1] - c["alvo"][1])))) / 22)
        if len(quem) > 1 and not self.nova and not self.uma and not anda and sum(k[:2] == (c["foco"], lado(c)) for k in self.quadros[-8:]) >= 2:      # o mesmo grupo pelo mesmo lado de novo: melhor uma pessoa
            visto = [k[0] for k in self.quadros][::-1]
            n = max(quem, key=lambda n: visto.index(n) if n in visto else 99)
            self.usos.pop()
            c = super().camera([n], "medio", forte, dur, sem, firme, None)
        a = math.degrees(math.atan2(c["de"][0] - c["alvo"][0], -(c["de"][1] - c["alvo"][1])))
        self.quadros.append((c["foco"], round(diretor.volta(a) / 22), self.usos[-1][2]))
        return c

    def vista(self, dur, sem):
        """Aereo que apresenta o lugar: o elenco pequeno embaixo e o que o cenario tem de maior ao fundo; a camera desce chegando."""
        rnd, (cx, cy), op = dado("vista", *sem), self.centro, []
        lado = 0 if self.cen in VISTA else self.E
        for az in (0, 9, -9, 20, -20, 34, -34, 50, -50):
            for D in (8.5, 10.5, 12.5):
                for z in (4.2, 5.4, 6.8):
                    f = frente(lado + az)
                    de = [cx + f[0] * D, cy + f[1] * D, z]
                    ate = [cx + f[0] * (D - 1.9), cy + f[1] * (D - 1.9), z - .9]
                    al = [cx - f[0] * 9, cy - f[1] * 9, 2.6]
                    if not all(self.mapa.cabe_camera(q) and self.mapa.ve(q, (cx, cy, 1.6)) for q in (de, ate)):
                        continue
                    y = self.tela(ate, al, 19, (cx, cy, 1.0))[1]
                    if not -.80 < y < -.25:
                        continue
                    op.append((-abs(az) * .02 - abs(y + .5) + rnd.random() * .3, len(op), de, ate, al))
        if not op:
            return None
        _, _, de, ate, al = max(op)
        self.usos.append(("aereo", 0, "alta", "entra"))
        return dict(de=[round(v, 3) for v in de], ate=[round(v, 3) for v in ate], alvo=[round(v, 3) for v in al], lente=19, foco=[round(cx, 2), round(cy, 2), 1.2], abertura=11, giro=0)

    def tamanho(self, op, rnd, quem):
        """Aberto, medio e fechado se alternam; nunca dois seguidos da mesma familia se houver outra saida."""
        v = [CLASSE.get(u[0], "M") for u in self.usos[-3:]]
        todos = ["aberto", "inteiro", "medio", "perto", "detalhe"] if len(quem) == 1 else ["inteiro", "aberto", "medio"]
        if self.nova and self.planos and LUGARES[self.cen].get("fora") and self.mudou_lugar:
            return "aereo"
        if self.nova:
            return op[0]
        if self.quer.get("perto"):
            todos = ["perto", "detalhe", "medio"] if len(quem) == 1 else ["medio", "inteiro"]
        if any(str(self.atores[n].get("segura", "")).split(".")[0] in DUAS_MAOS for n in quem):      # caixa nas maos tapa o rosto de perto
            todos = ["inteiro", "medio"]
        conta = [CLASSE.get(u[0], "M") for u in self.usos[-9:]]

        def nota(t):
            c = CLASSE[t]
            return ((1.0 - .3 * op.index(t)) if t in op else -.4) - (2.6 if v[-1:] == [c] else 0) - (1.0 if v[-2:-1] == [c] else 0) - .35 * conta.count(c) - (.5 if t == "detalhe" else 0) + rnd.random() * .8
        return max(todos, key=nota)

    def trecho(self, j):
        ate = self.marcos[j + 1] if j + 1 < len(self.marcos) else len(self.W)
        return " ".join(self.W[self.marcos[j]:ate])

    def plano(self, p, mudou, fala, dur, sem):
        j, A = sem[1], self.atores
        emo = self.emo = emocao(self.trecho(j)) or emocao(" ".join(self.W))
        if p.get("_bicho") in self.bichos and self.bichos[p["_bicho"]]["acao"] in ("encara", "respira") and self.usos and self.usos[-1][0] == "bicho":
            p.pop("_bicho")                                                  # duas vezes seguidas so se ela fizer algo novo
        for n, e in A.items():                                               # gesto e susto passam: ninguem congela na mesma pose
            self.idade_gesto[n] = 0 if n in mudou else self.idade_gesto.get(n, 0) + 1
            if self.idade_gesto[n] >= 2 and e.get("gesto") in PASSAGEIRO:
                e.pop("gesto")
            self.idade_rosto[n] = 0 if n in mudou or len(e["rosto"]) > 1 else self.idade_rosto.get(n, 0) + 1
            if self.idade_rosto[n] >= 3 and e["rosto"][-1] in RELAXA:
                e["rosto"], self.idade_rosto[n] = [RELAXA[e["rosto"][-1]]], 0
        bicho, novas, ultimo = p.get("_bicho"), p.pop("_novas", []), j + 1 == len(self.marcos)
        chega = bicho in self.bichos and self.bichos[bicho]["acao"] in ("surge", "ataca", "ruge") and not BICHOS.get(bicho.split("#")[0], {}).get("coisa")
        if chega:
            forca = self.bichos[bicho]["acao"]
            p["_susto"] = (self.bichos[bicho]["em"], .62 if forca == "surge" else .16)
            if forca == "surge" and BICHOS[bicho.split("#")[0]]["altura"] * self.bichos[bicho]["escala"] > 2:
                b, z = self.bichos[bicho]["em"], self.bichos[bicho]["z"]
                m = dict(tipo="destrocos", semente=7, em=[*b, round(z + .2, 3)], chao=z, esc=.9, n=30, t=.5, _nasce=self.relogio, _vai=self.relogio + 2.2, _quem=None)
                self.magias.append(m)
                p.setdefault("reage", []).append([.55, .5, 4])
        self.dur, self.segue = dur, None
        susto = p.pop("_susto", None)
        corre = any(e["acao"] == "correr" for e in A.values())
        q = self.quer = {}                                               # o que este plano pede da camera
        if not self.planos:
            q.update(entra=2.2, lado=.4)                                     # gancho: a primeira imagem ja vem para cima do assunto
        elif self.nova:
            q.update(sobe=1.0, entra=.8)
        elif corre:
            q.update(el="baixa", lado=.8)
        elif emo in IMPOE or any(set(e["rosto"]) & {"bravo", "genial"} for n, e in A.items() if n in mudou):
            q.update(el="baixa", entra=.9)
        elif emo == "tristeza":
            q.update(el="alta", sai=1.6)
        elif emo in LENTO or "pausa" in repr(self.C.get(self.marcos[j])):
            q.update(entra=1.5)
        if self.reacao and "_quem" not in p and "_bicho" not in p and "_tipo" not in p and not self.nova:      # depois do acontecimento, o rosto de quem viu
            n = self.reacao if self.reacao in A else next(iter(A))
            if not (fala in A and fala != n):
                p["_quem"], q["perto"], q["entra"] = [n], 1, 2.0
        self.reacao = None
        self.mudou, self.susto, self.fundo = mudou, susto, {}
        antes = {n for n, e in A.items() if e["acao"] == "correr"}
        if susto:
            for k, (n, e) in enumerate(A.items()):                          # o rosto muda junto com o acontecimento
                if e["acao"] in ("parado", "sentar") and e["rosto"][-1] not in FORTES and "risada" not in e["rosto"]:
                    e["rosto"] = [e["rosto"][-1], "chocado" if chega or novas and novas[0]["tipo"] != "portal" else "surpreso"]
        super().plano(p, mudou, fala, dur, sem)
        c = p["cam"]
        if susto and not (c.get("ate_u") or c.get("segue")) and "ate" in c:
            c["ate_u"] = .55                                                 # o movimento chega junto com o acontecimento e segura
        for n in [n for n in p["atores"] if n[0] == "@"]:
            b = self.bichos[n] if n in self.bichos else None
            p["atores"].pop(n)
            if c["foco"] == n and b:
                c["foco"] = [*b["em"], round(b["z"] + b["H"] * .55, 2)]
            if n == "@explosao":
                self.bichos.pop(n, None)
        for e in p["atores"].values():
            if e.get("bicho") == "foge":                                     # some devagar: o plano nao acaba vazio
                e["some_em"] = round(max(.9, dur * .95), 2)
        if corre:
            self.perseguir(p, dur)
        for n in antes - self.corria:                                        # arranca parado, com o corpo para tras, e so depois dispara
            if n in p["atores"] and dur >= .8:
                p["atores"][n]["arranca"] = 5
        self.corria = antes
        longe = self.ultimo == list(A) or self.usos[-1][0] in ("aberto", "aereo", "bicho", "inteiro")
        vivas = [m for m in self.magias if m["_vai"] > self.relogio + .05 and (m["_quem"] is None or m["_quem"] in A and (longe or m["_quem"] in self.ultimo))]
        if vivas:
            p["magia"] = [self.item(m, p) for m in vivas]
        for k in ("reage", "baques", "poeira"):
            if p.get(k) == []:
                p.pop(k)
        if susto and A:
            olhou = [n for n in A if A[n]["acao"] in ("parado", "sentar")]
            visto = [k[0] for k in self.quadros]                               # reage quem aparece ha mais tempo sem close
            self.reacao = max(olhou, key=lambda n: ([n] != self.ultimo, visto[::-1].index(n) if n in visto else 99)) if olhou else None
        self.relogio += dur + (p.get("sobra", 0) if ultimo else 0)

    def item(self, m, p):
        r = {k: v for k, v in m.items() if k[0] != "_"}
        if m["_nasce"] < self.relogio:
            r.pop("t", None)
            r["idade"] = round(self.relogio - m["_nasce"] - m.get("t", 0), 2)
        if m["_quem"] in p["atores"]:                                        # a aura anda com a pessoa entre um plano e outro
            r["em"] = [*p["atores"][m["_quem"]]["em"], m["em"][2]]
        return r

    def perseguir(self, p, dur):
        """Quem corre e perseguido: a criatura que ja esta em cena vem atras, no mesmo rumo, se o caminho estiver livre."""
        fuga = [n for n, e in self.atores.items() if e["acao"] == "correr"]
        for n, b in self.bichos.items():
            r = BICHOS.get(n.split("#")[0], {})
            if n[0] == "@" or r.get("coisa") or n not in p["atores"] or p["cam"]["foco"] == n:
                continue
            f, q = frente(self.base[fuga[0]]), p["atores"][fuga[0]]["em"]
            longe, d = 2.6 + b["H"] * .55, ACOES["correr"] * 24 * dur
            P = [(q[0] - f[0] * (longe - k * d / 6), q[1] - f[1] * (longe - k * d / 6)) for k in range(7)]
            if not all(self.mapa.em(*x) is not None and self.mapa.livre(*x, min(.9, b["H"] * .18), False) for x in P):
                continue
            p["atores"][n].update(em=[[[0, round(P[0][i], 3)], [1, round(P[6][i], 3)]] for i in (0, 1)], giro=round(self.base[fuga[0]], 1), bicho="ronda")
            b["em"] = [round(v, 3) for v in P[6]]
            return

    # ---- atuacao ------------------------------------------------------------------------------------
    def cabeca(self, n):
        o = self.atores[n].get("olha")
        alvo = self.bichos[o]["em"] if o in self.bichos else getattr(self, "susto", None) and self.susto[0]
        if alvo is None or self.atores[n]["acao"] in ("andar", "correr"):
            return super().cabeca(n)
        p = self.lugar_de[n]
        return max(-48, min(48, diretor.volta(math.degrees(math.atan2(alvo[0] - p[0], -(alvo[1] - p[1]))) - self.giro(n))))

    def ficha(self, n, e, dur, rnd, falando, quem):
        r = super().ficha(n, e, dur, rnd, falando, quem)
        ordem = list(self.atores).index(n) if n in self.atores else 0
        g, vivo = r.get("gesto"), e["acao"] in ("parado", "sentar")
        if vivo and falando and g and self.fez.get(n) == g and "gesto" not in e:          # mesma mao duas falas seguidas: varia
            g = r["gesto"] = next(x for x in ("explicar", "mao", "ombros", "abertos") if x != g and not (x == "abertos" and len(self.atores) > 1))
        if vivo:
            if e["acao"] == "parado":
                r["peso"] = round(rnd.uniform(.7, 1.1), 2)
            if g and self.fez.get(n) != g:                                   # gesto novo: recua, passa do ponto e assenta
                r["ataque"] = round(.06 + .07 * ordem + (0 if n in self.mudou else .10), 2)
            s = rnd.choice((-1, 1)) * .034
            a = rnd.uniform(.25, .5)
            r["olhar"] = [[0, 0], [round(a, 2), 0], [round(a + .04, 2), s], [round(a + .30, 2), s], [round(a + .34, 2), 0], [1, 0]]
            if self.susto and e["acao"] == "parado":
                t = self.susto[1] + .05 * ordem
                r["susto"] = round(t, 2)
                u = min(.8, t / max(.4, dur))
                F = r["rosto"]
                if isinstance(F, list):                                       # antes do acontecimento ainda nao sabe de nada
                    r["rosto"] = [[0, F[0][1]], [round(min(.85, u + .02), 2), F[-1][1]]]
                r.pop("olhar")
        if e.get("gesto") == "comemorar" and g != "comemorar" and e["acao"] == "parado":       # sem espaco para abrir os bracos: comemora pulando
            for k in ("gesto", "ataque", "susto", "peso", "inclina", "cabeca"):
                r.pop(k, None)
            r.update(acao="dancar", estilo="animado", bpm=132, vira=round(self.cabeca(n), 1))
        self.fez[n] = g
        return r

    def medidas(self):
        """Numeros para conferir a direcao sem desenhar nada."""
        d = [CLASSE.get(u[0], "M") for u in self.usos]
        return dict(planos=len(self.planos), classes={k: d.count(k) for k in "AIMC"}, seguidas=sum(a == b for a, b in zip(d, d[1:])), tres_iguais=sum(a == b == c for a, b, c in zip(d, d[1:], d[2:])),
                    cameras_repetidas=sum(a == b for a, b in zip(self.usos, self.usos[1:])), magia=sum("magia" in p for p in self.planos), sustos=sum(any("susto" in e for e in p["atores"].values()) for p in self.planos),
                    pausas=sum(p.get("sobra", 0) > 0 for p in self.planos), musicas=len(self.musica), avisos=self.avisos)
