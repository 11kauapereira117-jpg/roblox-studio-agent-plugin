"""Texto puro -> episodio pronto para produzir, sem escrever deixa nem coordenada.

python3 roteirista.py roteiro.txt episodios/NOME [--perfil curto|mundo]      grava historia.json e confere tudo no diretor

O texto pode ser so a historia. Se quiser mandar mais, o roteirista entende:
  Titulo: ...                         titulo do video
  Personagens: Leo = garoto, cabelo preto; Nina = garota de moletom amarelo
  [escola, noite]   ou   Cena: escola, noite          onde a proxima parte acontece
  Leo: fala dele                      dialogo com a voz do personagem
Tudo o que faltar ele decide pelo sentido das palavras (lexico.py). Quem quiser ajustar depois edita o historia.json."""
import argparse
import json
import os
import re
import sys
import zlib

import diretor
from diretor import BICHOS, LUGARES, Erro, novo
from lexico import BICHO, COISA, EMOCOES, FEMININO, GESTO, HORA, LUGAR, MAGICO, OBJETO, PAPEL, achar, emocao, limpa, onde

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMUM = set("""a o e as os um uma uns umas de do da dos das no na nos nas em com sem por para pra que se eu tu ele ela voce nos eles elas mas foi era quando onde como ate depois antes entao agora hoje ontem todo toda todos cada seu sua meu minha isso isto aquilo
nao sim nem ja la ai aqui ali so tudo nada alguem ninguem porque enquanto assim mesmo ainda outra outro dois tres dia noite nesse nessa naquele naquela esse essa este esta aquele aquela pois logo the an and or but if then when while where who what why how you your he she it they we his her their this that these those there here
now not no yes in on at of to for from with without by as is was are were be been do does did have has had one two three so just after before every everything something nothing someone nobody suddenly finally behind inside outside maybe because until into still again next first last my me i im its dont youre day night
de repente finalmente la_fora lembra imagina olha calma espera""".split())
CORES = {"preto": "2A2C33", "branco": "F1ECE3", "vermelho": "D8432C", "azul": "3A6FC0", "verde": "2F9C6A", "amarelo": "F2C22E", "roxo": "7A3FA0", "rosa": "D94F7A", "laranja": "E2852B", "cinza": "7A828E",
         "black": "2A2C33", "white": "F1ECE3", "red": "D8432C", "blue": "3A6FC0", "green": "2F9C6A", "yellow": "F2C22E", "purple": "7A3FA0", "pink": "D94F7A", "orange": "E2852B", "gray": "7A828E"}
ROUPA = {"moletom": "moletom", "hoodie": "moletom", "jaqueta": "jaqueta", "jacket": "jaqueta", "terno": "terno", "suit": "terno", "camisa": "social", "shirt": "camiseta", "camiseta": "camiseta", "polo": "polo"}
PELES, CABELOS = ("clara", "media", "morena", "escura", "retinta"), {0: ("curto", "crespo", "franja", "espetado"), 1: ("longo", "rabo", "coque", "crespo")}
PALETA = (("E2572B", "2F3A4A"), ("2F9C6A", "3A3D45"), ("3A6FC0", "2A2C33"), ("F2C22E", "2F5F86"), ("7A3FA0", "2A2C33"), ("35A0B0", "4A3A30"), ("D94F7A", "2F3A4A"))
GRUDADOS = {"celular", "tocar", "telefone"}


def semente(*xs):
    return zlib.crc32(repr(xs).encode())


def ficha(nome, desc=""):
    """Pessoa nova por receita: o que a descricao nao diz sai do nome, sempre igual."""
    t, s = limpa(desc), semente(limpa(nome))
    fem = bool(FEMININO.search(t)) if t.strip() else limpa(nome)[-1:] == "a"
    a, b = PALETA[s % len(PALETA)]
    cs = [v for w in re.findall(r"\w+", t) for k, v in CORES.items() if w.startswith(k[:-1])]
    r = {"idade": "idoso" if re.search(r"\bidos|\bvelh|\bold\b", t) else "adulto" if re.search(r"\badult|\bhomem|\bmulher|\bman\b|\bwoman|\bpai\b|\bmae\b|\bchefe", t) else "adolescente",
         "pele": next((p for p in PELES if p in t), PELES[s // 7 % 5]), "cabelo": next((c for c in ("curto", "longo", "rabo", "coque", "crespo", "raspado", "calvo", "franja", "espetado") if c in t), CABELOS[fem][s // 11 % 4]),
         "cor_cabelo": next((c for c in ("preto", "castanho", "loiro", "ruivo", "branco") if "cabelo " + c in t), ("preto", "castanho", "castanho", "loiro", "ruivo")[s // 13 % 5]),
         "roupa": next((v for k, v in ROUPA.items() if k in t), ("moletom", "jaqueta", "camiseta")[s // 17 % 3]), "cores": [cs[0] if cs else a, cs[1] if len(cs) > 1 else b]}
    ac = [q for k, q in (("ocul", "oculos"), ("glass", "oculos"), ("barba", "barba"), ("beard", "barba")) if k in t] + ([["bone", cs[-1] if cs else b]] if re.search(r"\bbone\b|\bcap\b", t) else [])
    return {**r, **({"acessorios": ac} if ac else {})}, ("idosa" if r["idade"] == "idoso" else "mulher" if r["idade"] == "adulto" else "garota") if fem else ("idoso" if r["idade"] == "idoso" else "homem" if r["idade"] == "adulto" else "jovem")


class Roteirista:
    def __init__(self, texto, perfil, titulo=None):
        self.cfg = json.load(open(f"{MOTOR}/perfis/{perfil}.json"))
        self.perfil, self.titulo, self.notas = perfil, titulo, []
        self.rico = self.cfg.get("visual") == "rico"
        self.prontos = {**diretor.BIB, **(json.load(open(f"{MOTOR}/biblioteca/avatares.json")) if self.rico else {})}
        self.nova, self.vozes, self.gente, self.alias = {}, {}, {}, {}
        self.bicho_em_cena = self.antes = self.sujeito = None
        self.proprios = set()
        self.blocos = self.ler(texto)
        self.protagonista()

    # ---- leitura -------------------------------------------------------------------------------------
    def ler(self, texto):
        """[(lugar pedido ou None, [frases])]; cada frase e (quem, texto)."""
        r, atual, pedido, primeiro = [], [], None, True
        texto = texto.replace("\r", "").replace("“", '"').replace("”", '"').replace("’", "'").replace("{", "(").replace("}", ")").replace("|", ",")

        def fecha():
            nonlocal atual, pedido
            if atual:
                r.append((pedido, atual))
                atual, pedido = [], None
        for l in texto.split("\n"):
            l = re.sub(r"^\s*[#*>\-–]+\s+", "", l).strip().strip("*").strip()
            if not l:
                fecha()
                continue
            g = re.match(r"(?i)(t[ií]tulo|title)\s*:\s*(.+)", l)
            if g:
                self.titulo = self.titulo or g.group(2).strip()
                continue
            g = re.match(r"(?i)(personagens|elenco|characters|cast)\s*:\s*(.*)", l)
            if g:
                for x in filter(None, (y.strip() for y in g.group(2).split(";"))):
                    n, _, d = x.partition("=")
                    self.pessoa(n.strip(), d.strip())
                continue
            g = re.match(r"(?i)(?:\[(.+)\]|(?:cena|scene|local|location)\s*\d*\s*[:\-–]\s*(.+))$", l)
            if g:
                fecha()
                pedido = g.group(1) or g.group(2)
                continue
            if primeiro and not self.titulo and len(l.split()) <= 12 and l[-1] not in ".,;:":
                self.titulo = l
                primeiro = False
                if len(texto.split()) > 40:
                    continue
            primeiro = False
            g = re.match(r"([A-ZÀ-Ý][\wÀ-ÿ]*(?: [A-ZÀ-Ý][\wÀ-ÿ]*)?|You|Você)\s*(?:\([^)]*\))?\s*:\s+(.+)", l)
            if g and limpa(g.group(1)) not in ("narrador", "narrator"):
                atual.append((self.voz(g.group(1)), g.group(2).strip().strip('"')))
                continue
            l = re.sub(r"(?i)^(narrador|narrator)\s*(\([^)]*\))?\s*:\s*", "", l)
            l = re.sub(r"(?i)\b(a|p)\.m\.?(?=\W)", r"\1m", re.sub(r"\b(Sr|Sra|Dr|Dra|Mr|Mrs|Ms|St)\.", r"\1", l))
            l = re.sub(r"(\d)\.(\d)", r"\1·\2", l)
            for f in re.findall(r"[^.!?…]+(?:\.{3}|[.!?…])+[\"']?|[^.!?…]+$", l):
                if re.search(r"\w", f):
                    atual.append(("narrador", f.strip().replace("·", ".")))
        fecha()
        if not r:
            raise Erro("o roteiro esta vazio")
        self.titulo = self.titulo or " ".join(r[0][1][0][1].split()[:8]).strip(".,!?")
        return r

    def pessoa(self, nome, desc=""):
        """Nome do texto -> nome no elenco. Quem ja existe na biblioteca e usado; os outros nascem por receita."""
        k = limpa(nome).strip()
        if k in self.alias:
            return self.alias[k]
        id_ = re.sub(r"[^A-Z0-9]", "", limpa(nome).upper())[:14] or "ALGUEM"
        if not desc and (id_ in self.prontos or id_ in diretor.FIXOS):
            tipo = "garota" if FEMININO.search(k) or k[-1:] == "a" else "jovem"
            r = self.prontos.get(id_, {})
            tipo = {"idoso": "idosa" if tipo == "garota" else "idoso", "adolescente": tipo}.get(r.get("idade"), "mulher" if tipo == "garota" else "homem")
        else:
            papel = achar(PAPEL, nome) if not desc and k not in self.proprios else achar(PAPEL, desc) if desc and "," not in desc and len(desc.split()) < 3 else None
            if papel:
                self.alias[k] = papel
                self.gente[papel] = "mulher" if FEMININO.search(limpa(desc)) else "homem"
                return papel
            id_ = id_ if id_ not in self.prontos and id_ not in BICHOS else id_ + "X"
            self.nova[id_], tipo = ficha(nome, desc)
        self.alias[k], self.gente[id_] = id_, tipo
        return id_

    def voz(self, nome):
        n = "YOU" if limpa(nome) in ("you", "voce") else self.pessoa(nome) if limpa(nome) not in self.alias else self.alias[limpa(nome)]
        if n == "YOU":
            self.voce()
        v = re.sub(r"[^a-z]", "", limpa(n)) or "fala"
        self.vozes[v] = dict(ator=n, voz=self.gente.get(n, "jovem"))
        return v

    def voce(self):
        if not self.rico:
            self.nova.setdefault("YOU", {"idade": "adolescente", "pele": "media", "cabelo": "curto", "cor_cabelo": "castanho", "roupa": "moletom", "cores": ["F2C22E", "2F3A4A"]})
        self.gente.setdefault("YOU", "jovem")
        self.alias.update(you="YOU", voce="YOU", your="YOU", yourself="YOU")

    def nomes(self, txt, papeis=True):
        """Quem aparece na frase: nomes proprios, papeis (o professor) e voce."""
        r, W = [], re.findall(r"[\wÀ-ÿ']+|[.!?:]", txt)
        for i, w in enumerate(W):
            k = limpa(w)
            if k in self.alias:
                r.append(self.alias[k])
            elif w[:1].isupper() and len(w) > 2 and k not in COMUM and (i and W[i - 1] not in ".!?:" or k in self.proprios) and w.isalpha() and k in self.proprios:
                r.append(self.pessoa(w))
        ps = achar(PAPEL, txt, True) if papeis else []
        if self.rico:                                                    # "velho mestre" e uma pessoa so; papeis com versao no elenco aprovado
            v = re.search(r"\bvelh[oa] ([a-z]+)", limpa(txt))
            if v and (v.group(1) in self.alias or achar(PAPEL, v.group(1))):
                ps = [p for p in ps if p not in ("VO", "VOVO")]
            ps = list(dict.fromkeys({"VENDEDORA": "CONFEITEIRA", "SEGURANCA": "GUARDA"}.get(p, p) for p in ps))
        for p in ps:
            self.gente.setdefault(p, "mulher" if self.prontos.get(p, {}).get("cabelo") in ("longo", "rabo", "coque", "solto", "marias") and p != "MESTRE" else "homem")
            r.append(p)
        return list(dict.fromkeys(r))

    def protagonista(self):
        """Nomes proprios de verdade: escritos com maiuscula no meio de uma frase, ou repetidos no comeco delas."""
        meio, comeco, minusc = {}, {}, set()
        for _, fs in self.blocos:
            for _, t in fs:
                W = re.findall(r"[\wÀ-ÿ']+", t)
                for i, w in enumerate(W):
                    k = limpa(w)
                    if w[:1].isupper() and not w.isupper() and len(w) > 2 and k not in COMUM:
                        d = meio if i else comeco
                        d[k] = d.get(k, 0) + 1
                    elif w.islower():
                        minusc.add(k)
        lug = lambda k: achar(LUGAR, k) or achar(HORA, k)
        self.proprios = {k for k in {**meio, **comeco} if (k in meio or comeco[k] > 1) and k not in minusc and not lug(k)}
        todo = limpa(" ".join(t for _, fs in self.blocos for _, t in fs))
        segunda = len(re.findall(r"\byou\b|\byour\b|\bvoce\b", todo))
        if segunda >= max(2, len(todo.split()) / 60) and (self.cfg["roteirista"].get("protagonista") == "YOU" or segunda > 3 and not self.proprios):
            self.voce()
            self.heroi = "YOU"
            return
        conta = {}
        for _, fs in self.blocos:
            for q, t in fs:
                for n in self.nomes(t, q == "narrador") + ([self.vozes[q]["ator"]] if q in self.vozes else []):
                    conta[n] = conta.get(n, 0) + 1
        self.heroi = next(k for k, v in conta.items() if v * 2 >= max(conta.values())) if conta else self.pessoa("Leo" if self.rico else "Caio")

    # ---- cenas ---------------------------------------------------------------------------------------
    def lugar(self, txt, antes):
        c = achar(LUGAR, txt)
        c = c if self.rico else {"feira": "praca", "castelo": "magia"}.get(c, c)
        h = achar(HORA, txt)
        c0, h0 = antes.split("_") if antes else ("dormitorio" if self.cfg["formato"] == "horizontal" else "praca", "dia")
        if c is None and h is None:
            return None
        return f"{c or c0}_{h or (h0 if c is None or c == c0 or h0 == 'noite' else 'dia')}"

    def cenas(self):
        """Junta frases no mesmo lugar; muda quando o texto muda de lugar, e abre angulo novo (mesmo lugar, outro ponto) em trecho longo."""
        r, atual, onde_ = [], None, None
        for pedido, fs in self.blocos:
            novo = self.lugar(pedido, onde_) if pedido else None
            if pedido and not novo:
                self.notas.append(f"nao conheco o lugar {pedido!r}; mantive o anterior")
            adiado = None
            for i, (q, t) in enumerate(fs):
                fixo = novo is not None
                l = novo if fixo and i == 0 else None if fixo or q != "narrador" else self.lugar(t, onde_)
                if adiado:
                    l, adiado = l or adiado, None
                elif l and onde_ and not fixo and l != onde_ and i + 1 < len(fs) and len(t.split()) > 8:       # so chega ao lugar no fim da frase: muda na proxima
                    ps = onde(LUGAR, t.split())
                    if ps and ps[0][0] > len(t.split()) * .7:
                        l, adiado = None, l
                if l and onde_ and l.split("_")[0] == onde_.split("_")[0] and not fixo and l != onde_ and len(atual[1]) < 2:
                    l = None
                if l is None and onde_ is None:
                    l = next((x for x in (self.lugar(t2, None) for _, f2 in self.blocos for _, t2 in f2) if x), "dormitorio_dia" if self.cfg["formato"] == "horizontal" else "praca_dia")
                if l and l != onde_ or atual and sum(len(x[1].split()) for x in atual[1]) > (110 if self.cfg["formato"] == "horizontal" else 60) or i == 0 and atual and len(atual[1]) > 5:
                    onde_ = l or onde_
                    atual = (onde_, [])
                    r.append(atual)
                atual[1].append((q, t))
        return r

    def cena(self, lugar, fs, j):
        cen = lugar.split("_")[0]
        txt = " ".join(t for _, t in fs)
        quem = [self.heroi]
        for q, t in fs:
            for n in ([self.vozes[q]["ator"]] if q in self.vozes else []) + self.nomes(t, q == "narrador"):
                if n not in quem and n not in BICHOS:
                    quem.append(n)
        fala = [self.vozes[q]["ator"] for q, _ in fs if q in self.vozes]
        quem = sorted(quem, key=lambda n: (n != self.heroi, n not in fala, quem.index(n)))[:3]
        emo = emocao(txt)
        senta = cen in ("escola", "restaurante") and len(quem) <= 2 and re.search(r"\bsent|\bprova\b|\baula\b|\bjant|\bcom(e|ia|endo)\b|\bsit|\bclass|\bseat|\btest\b|\beat", limpa(txt)) and not re.search(r"\bcorr|\brun|\bran\b|levant|stand", limpa(txt))
        c = dict(lugar=lugar, musica=self.musica(emo, j, fs))
        r0 = EMOCOES[emocao(fs[0][1]) or "misterio"][0] if emocao(fs[0][1]) else "neutro"
        c["entra"] = "; ".join(f"{n}{' senta' if senta else ''} {r0 if n == self.heroi else ('neutro', 'sorriso', 'desconfiado')[semente(n, j) % 3]}" + (f" olha:{quem[1] if n == quem[0] else quem[0]}" if len(quem) > 1 else "") for n in quem)
        if self.cfg["roteirista"].get("povo") and cen in ("escola", "praca", "feira", "castelo", "loja", "restaurante", "quadra", "avenida", "hospital") and not (emo in ("medo", "misterio") or lugar.endswith("noite")):
            c["povo"] = {"escola": 5, "restaurante": 3}.get(cen, 4)
        mesmo = self.antes == lugar
        fica = self.bicho_em_cena if j and mesmo else None
        if fica:
            c["entra"] += f"; {fica} encara"
        self.bicho_em_cena, self.ultimo_rosto, self.gestos, self.antes, self.correndo, self.feitos, self.sujeito = fica, {}, [], lugar, set(), [], self.sujeito if fica else None
        self.coisas = getattr(self, "coisas", set()) if j and mesmo else set()
        if self.coisas:
            c["entra"] += "".join(f"; {x} encara" for x in sorted(self.coisas))
        c["texto"] = [self.frase(q, t, quem, senta, cen, k, len(fs)) for k, (q, t) in enumerate(fs)]
        return c

    def musica(self, emo, j, fs):
        if emo is None:
            return ("malandro", "comico", "pesca")[j % 3] if self.cfg["formato"] == "vertical" else ("calmo", "investiga", "misterio")[j % 3]
        return EMOCOES[emo][1]

    @staticmethod
    def modo(L):
        for m, x in (("ataca", r"\batac|\bavanc|\bpul[oa]|\battack|\blung|\bgrab|\bcharg|\brush"), ("ruge", r"\brug|\burr|\bgrit|\bboca\b|\broar|\bscream|\bgrowl|\bmouth"), ("foge", r"\bfug|\bsumi|\bdesapar|\bvanish|\bdisappear|\bgone\b|\bsinks?\b"),
                     ("danca", r"\bdanc|\bador|\bfeliz|\bri[ru]?\b|\bcomemor|\blove|\bhappy|\blaugh"), ("ronda", r"\bandou|\banda\b|\bcaminh|\bwalk|\bstep|\bfollow|\bsegu")):
            if re.search(x, L):
                return m
        return "encara"

    def frase(self, voz, t, quem, senta, cen, k, n):
        """Poe as deixas nas palavras certas: quem reage, como, com que gesto, o que aparece e que efeito entra."""
        W, D = t.split(), {}

        def bota(i, d):
            D.setdefault(max(0, min(i, max(0, len(W) - 2))), []).append(d)
        citados = [x for x in self.nomes(t) if x in quem]
        fala = self.vozes[voz]["ator"] if voz in self.vozes else None
        ator = fala if fala in quem else citados[0] if citados else self.heroi
        L = limpa(t)
        SN = re.sub(r"\b(nao|nem|nunca|never|not|don'?t|didn'?t|doesn'?t|isn'?t|without|sem)( \w+)", " ", L)          # sem o que foi negado
        emo = emocao(SN)
        todos = len(quem) > 1 and re.search(r"\b(os dois|as duas|ambos|todos|todo mundo|juntos|eles|elas|they|both|everyone|we|nos)\b", L)
        # criatura
        b = [(i, x) for i, x in onde(BICHO, W) if not (x == "VULTO" and cen in ("escola", "loja") and emo in (None, "piada"))]
        if self.rico:                                                    # "portal gigante", "a giant door": gigante e adjetivo, nao criatura
            coisa = lambda i: 0 <= i < len(W) and (achar(COISA, W[i]) or achar(OBJETO, W[i]) or achar(LUGAR, W[i]))
            b = [(i, x) for i, x in b if not (re.match(r"gigant|giant|vigia", limpa(W[i])) and (coisa(i + 1) or i and limpa(W[i - 1]) not in ("um", "o", "os", "the", "a", "uns", "this", "este", "esse")))]
        if b and voz == "narrador" and not re.search(r"\bnao (ha|tem|existe)|\bno (monster|one)|filme|brinquedo|movie|toy", L):
            i, x = b[0]
            self.sujeito = x if i < 4 or self.bicho_em_cena is None else None
            if self.bicho_em_cena is None:
                bota(i, f"{x} surge" + (" atras" if re.search(r"\batras\b|\bbehind\b", L) and LUGARES[cen].get("fora") else ""))
                self.bicho_em_cena = x
            elif x == self.bicho_em_cena:
                modo = self.modo(SN)
                bota(i, f"{x} {modo}")
                if modo == "foge":
                    self.bicho_em_cena = None
        elif self.sujeito and self.bicho_em_cena and voz == "narrador" and re.match(r"(ele|ela|it|he|she|the thing|a coisa)\b", L):
            bota(0, f"{self.sujeito} {self.modo(SN)}")
        elif voz == "narrador":
            self.sujeito = None
        co = [(i, x) for i, x in onde(COISA, W) if x not in self.coisas]
        if co and voz == "narrador" and len(self.coisas) < 2:
            bota(co[0][0], f"{co[0][1]} surge")
            self.coisas.add(co[0][1])
        # rosto e gesto de quem vive a frase
        rosto = EMOCOES[emo][0] if emo else ("falando" if fala else None)
        gs = [(i, g) for i, g in onde(GESTO, W) if (g if not self.rico else (ator, g)) not in self.gestos[-2:]]
        if self.rico:
            todos = todos or len(citados) > 1 and re.search(rf"\b{limpa(citados[0])[:4]}\w* (e|and) {limpa(citados[1])[:4]}", L)
            rosto = "risada" if rosto == "sarcasmo" and re.search(r"\bri[ru]|\brindo|\blaugh|\bgargalh", L) else rosto
        g = gs[0] if gs else None
        if fala and self.rico and rosto == "falando":                    # sem palavra de emocao, a pontuacao diz o tom
            fim = t.rstrip("\"' ")
            rosto = "surpreso" if fim.endswith(("?!", "!?")) else "indignado" if fim.endswith("!") else "desconfiado" if fim.endswith("?") else rosto
        if fala:
            rosto = {"surpreso": "surpreso", "chocado": "chocado"}.get(rosto, rosto)
            bota(0, f"{fala} {rosto}" + (f" {g[1]}" if g else "") + (f" olha:{next(x for x in quem if x != fala)}" if len(quem) > 1 else ""))
        elif self.sujeito and not citados and g is None and emo is None:
            pass
        elif rosto or g:
            i = g[0] if g else next((i for i, w in enumerate(W) if emocao(w) == emo), 0)
            corre = emo == "pressa" and not senta and re.search(r"\bcorre|\bcorri(a|am)?\b|\brun|\bran\b|\bescap|\bfug|\bflee", L) and (LUGARES[cen].get("fora") or cen == "nave")
            de = self.ultimo_rosto.get(ator)
            ro = f"{de}>{rosto}" if rosto and de and de != rosto and emo in ("susto", "vitoria", "raiva") else rosto
            i = i if b == [] or i != b[0][0] else i + 3
            if self.rico and not corre and ator in self.correndo:            # a corrida acaba para todos juntos
                for q in sorted(self.correndo - {ator}):
                    bota(i, f"{q} parado")
                self.correndo &= {ator}
            for q in quem if todos else [ator]:
                bota(i, " ".join(filter(None, (q, "correr" if corre else "parado" if q in self.correndo else None, ro if q == ator else rosto, None if corre else g and g[1]))))
                (self.correndo.add if corre else self.correndo.discard)(q)
            if corre:
                for q in range(i + 5, len(W) - 3, 5):
                    D.setdefault(q, [])
        elif self.correndo and self.rico and re.search(r"\bsegu|\batras\b|\bpersegu|\bpasso|\bquase\b|\bperto\b|\bfollow|\bstep|\bbehind|\bclos", L):
            bota(0, "; ".join(f"{q} correr" for q in sorted(self.correndo)))          # a perseguicao continua
        elif self.correndo:
            for q in sorted(self.correndo):
                bota(0, f"{q} parado neutro")
            self.correndo.clear()
        elif citados and citados[0] != self.heroi:
            bota(0, f"{citados[0]} neutro")
        if g:
            self.gestos.append((ator, g[1]) if self.rico else g[1])
        if rosto:
            self.ultimo_rosto[ator] = rosto
        # objeto na mao, do momento em que e citado
        o = [(i, x) for i, x in onde(OBJETO, W) if x not in ("CEL",)]
        if o and not (g and g[1] in GRUDADOS) and not fala and emo != "pressa":
            bota(o[0][0], f"{ator} segura:{o[0][1]}")
        # reacao do outro depois de uma piada ou de uma fala forte
        outro = [x for x in quem if x != ator]
        if outro and len(W) > 9 and emo in ("piada", "vergonha", "raiva", "susto"):
            bota(len(W) * 2 // 3, f"{outro[0]} {'risada' if emo == 'piada' else 'chocado' if emo == 'susto' else 'sarcasmo'}")
        # efeito pedido pela emocao
        mg = [(i, x) for i, x in onde(MAGICO, SN.split()) if x not in self.feitos] if self.rico and voz == "narrador" and len(SN.split()) == len(W) else []
        if mg:                                                           # um acontecimento magico por frase, sem repetir o mesmo na cena
            i, x = mg[0]
            bota(i, f"magia {x}" + (f" {ator}" if x in ("aura", "espiral") else ""))
            self.feitos.append(x)
        elif re.search(r"\bexplo|\bboom\b|\bterremot|\bearthquake|\btrem(e|eu)\b.*chao|ground shakes|\bdesab|\bcollaps", L):
            bota(next((i for i, w in enumerate(W) if re.match(r"explo|boom|terremot|earthq|trem|shak|desab|collaps", limpa(w))), 0), "efeito impacto")
        elif emo == "magia" and not (self.rico and (fala or any("PORTAL" in x for ds in D.values() for x in ds))):
            bota(next((i for i, w in enumerate(W) if emocao(w) == "magia"), 0), "efeito magia")
        # respiro antes da virada e depois da piada
        if k < n - 1 and (t.rstrip('"\'').endswith("...") or t.rstrip('"\'').endswith("…") or emo == "piada" and len(W) < 14):
            D.setdefault(max(D, default=0), []).append("pausa .45")
        r = []
        for i, w in enumerate(W):
            if i in D:
                r.append("{" + "; ".join(dict.fromkeys(D[i])) + "}" if D[i] else "|")
            r.append(w)
        return (f"{voz}: " if voz != "narrador" else "") + " ".join(r)

    # ---- montagem e conferencia ------------------------------------------------------------------------
    def historia(self):
        c = self.cfg
        h = dict(estilo="adulto", visual=c["visual"], fps=c["fps"], formato=c["formato"], idioma=c["idioma"], perfil=self.perfil, titulo=self.titulo, palavras_por_plano=c["roteirista"]["palavras_por_plano"])
        cs = [self.cena(l, fs, j) for j, (l, fs) in enumerate(self.cenas())]
        usados = " ".join(x for q in cs for x in [q["entra"], *q["texto"]])
        h["personagens"] = {k: v for k, v in self.nova.items() if re.search(rf"\b{k}\b", usados)}
        h["vozes"] = self.vozes
        h["cenas"] = [self.conferir(h, q, j) for j, q in enumerate(cs)]
        d = novo(h)
        d.rodar()
        self.resumo = d.variedade() + (f"\n{d.medidas()}" if self.rico else "")
        return h

    def conferir(self, h, c, j):
        """Compila a cena sozinha. Se o palco nao serve, simplifica o minimo ate servir e anota o que mudou."""
        def tenta(q):
            try:
                novo(dict(h, cenas=[q])).rodar()
                return None
            except Erro as e:
                return str(e)
        e = tenta(c)
        if e is None:
            return c

        def troca(q, a, b):
            return dict(q, entra=re.sub(a, b, q["entra"]), texto=[re.sub(a, b, t) for t in q["texto"]])
        passos = [("mudei o ponto do palco", lambda q: dict(q, texto=[q["texto"][0] + " ", *q["texto"][1:]])), ("sem multidao", lambda q: dict(q, povo=0)), ("sem corrida", lambda q: troca(q, r" correr\b", " andar")),
                  ("em pe", lambda q: troca(q, r" senta(:\w+)?\b", "")), ("sem criatura", lambda q: troca(troca(q, r"\b(" + "|".join(BICHOS) + r") [^;}]*;? ?", ""), r"\{\s*\}\s*", "")),
                  ("so o protagonista", lambda q: self.sozinho(q)), ("no lugar padrao", lambda q: dict(q, lugar="praca_" + q["lugar"].split("_")[1]))]
        for nome, f in passos[:-1]:                                        # uma mudanca so, a menor que resolver
            q = f(c)
            if q != c and tenta(q) is None:
                self.notas.append(f"cena {j + 1} ({c['lugar']}): {nome} ({e[:90]})")
                return q
        q = c
        for nome, f in passos:
            q = f(q)
            x = tenta(q)
            if x is None:
                self.notas.append(f"cena {j + 1} ({c['lugar']}): {nome} ({e[:90]})")
                return q
        raise Erro(f"cena {j + 1}: {x}")

    def sozinho(self, q):
        fora = [n for n in re.findall(r"(?:^|; )([A-Z][A-Z0-9]*)", q["entra"]) if n != self.heroi and not any(self.vozes[v]["ator"] == n for v in re.findall(r"^([a-z]+):", "\n".join(q["texto"]), re.M) if v in self.vozes)]
        r = dict(q, entra="; ".join(x for x in q["entra"].split("; ") if x.split()[0] not in fora))
        for n in fora:
            r["entra"] = r["entra"].replace(f" olha:{n}", "")
            r["texto"] = [re.sub(r"\{\s*\}\s*", "", re.sub(rf"(; )?\b{n} [^;}}]*", "", re.sub(rf" olha:{n}\b", "", t))).replace("{; ", "{") for t in r["texto"]]
        return r


def escrever(texto, destino, perfil="curto", titulo=None):
    r = Roteirista(texto, perfil, titulo)
    h = r.historia()
    os.makedirs(destino, exist_ok=True)
    arq = f"{destino}/historia.json"
    if os.path.isfile(arq):
        os.replace(arq, arq[:-5] + "_anterior.json")
    json.dump(h, open(arq, "w"), ensure_ascii=False, indent=1)
    open(f"{destino}/roteiro.txt", "w").write(texto)
    return r, h


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("texto")
    ap.add_argument("destino")
    ap.add_argument("--perfil", default="curto", choices=("curto", "mundo"))
    ap.add_argument("--titulo")
    a = ap.parse_args()
    r, h = escrever(open(a.texto).read(), a.destino, a.perfil, a.titulo)
    n = sum(len(re.sub(r"\{[^}]*\}|^[a-z]+: ", "", t).split()) for c in h["cenas"] for t in c["texto"])
    print(f"{h['titulo']}: {len(h['cenas'])} cenas, {n} palavras (cerca de {n / (2.9 if h['idioma'] == 'pt' else 2.6) / 60:.1f} min), elenco {', '.join(r.gente)}\n{r.resumo}")
    print("\n".join("ajuste: " + x for x in r.notas) or "nenhum ajuste foi necessario")
