"""Monta um episodio a partir do roteiro.json: cenarios com hora do dia, elenco da biblioteca, acoes prontas e cameras.

Os planos que dividem cenario e hora formam um grupo e saem numa exportacao so. Grupo(rot, tempo, nome) se comporta como um
Trecho de cena_aprovacao, entao serve para o Godot e para o Blender."""
import json
import math
import os
import random
import zlib

import bpy
from mathutils import Matrix, Vector

from . import acoes, aderecos, adulto, bichos, blocos, casa, coreografia, malha, cidade, criaturas, encenar, figurino, gente, gigante, guardiao, lugares, magias, metropole, mundos, palco_horror, pecas, pessoas, quadros, reinos, vila
from .acoes import FPS, chaves
from .cena_aprovacao import Ator
from .estudio import apontar, cor
from .malha import smooth
from .pecas import mat

LONGE = Vector((0, 0, -100))
FACES = {"alegre": ("piscar", "boca", "olhar"), "atento": ("piscar", "boca", "olhar"), "pavor": ("piscar", "boca"), "triste": ("piscar", "boca", "lagrima"),
         "consolo": ("boca",), "vazio": ("piscar", "boca", "olhar"), "alivio": ("piscar", "boca", "olhar"), "duvida": ("piscar", "boca", "olhar")}
# expressoes do elenco adulto traduzidas para o rosto do elenco infantil
INFANTIL = dict(neutro="alegre", tedio="duvida", sarcasmo="alegre", sorriso="alegre", risada="alegre", genial="atento", surpreso="atento", chocado="pavor", bravo="duvida", indignado="duvida", desconfiado="duvida", cansado="triste", vergonha="triste", falando="alegre", dormindo="alivio")
BOCA = {"alegre": .55, "atento": .5, "pavor": .85, "triste": .1, "consolo": .4, "vazio": 1, "alivio": .5, "duvida": .3}


# ---- cenarios -------------------------------------------------------------------------------------

def _torre(k):
    """Marco da cidade: a torre do relogio sobre o teatro, visivel de toda a rua."""
    g = k.dentro(k.grupo((1.4, 21.9, 8.4)))
    par, mo = mat("reboco", "DE8F5E", .9), mat("liso", "FAF0DB", .55)
    g.caixa((0, 0, 1.6), (2.6, 2.2, 3.4), par, .03)
    for x in (-1.3, 1.3):
        g.caixa((x, -1.08, 1.6), (.22, .16, 3.4), mo, .02)
    g.caixa((0, 0, 3.36), (3.0, 2.6, .22), mo, .04)
    g.cilindro((0, 0, 4.2), 1.75, 1.5, mat("liso", "24584C", .5), .06, 0, lados=4, rot=(0, 0, 45))
    g.cilindro((0, -1.13, 1.8), 1.02, .10, mat("metal", "C79A4B", .35), rot=(90, 0, 0))
    g.cilindro((0, -1.17, 1.8), .90, .06, mat("luz", "FFF1CF", .5, forca=.9), rot=(90, 0, 0), ch=0)
    esc = mat("liso", "2A1B16", .5)
    for i in range(12):
        a = i * math.pi / 6
        g.caixa((.74 * math.sin(a), -1.21, 1.8 + .74 * math.cos(a)), (.05, .02, .16 if i % 3 else .24), esc, 0, (0, math.degrees(a), 0))
    for a, c, w in ((-9, .50, .09), (0, .68, .06)):
        g.caixa((c / 2 * math.sin(math.radians(a)), -1.22, 1.8 + c / 2 * math.cos(math.radians(a))), (w, .02, c), esc, 0, (0, a, 0))


def rua(hora):
    aj = quadros.rua(atores=False)
    k = pecas.Kit("RUA_EXTRA")
    _torre(k)
    luzes = {}
    poste = min((o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == "luz_FFE2AE"),
                key=lambda o: (o.matrix_world.translation - Vector((.02, 3.3, 3.2))).length)
    m = poste.data.materials[0].copy()
    m.name = "luz_poste"
    poste.data.materials[0] = m
    if hora == "dia":
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                luzes[o.name] = o
        return aj, luzes, None
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    # a noite a faixa da frente fica livre: e o palco do monstro
    for o in bpy.data.objects:
        q = o.matrix_world.translation
        if o.type != 'EMPTY' and .55 < q.x < 2.15 and 2.4 < q.y < 5.8 and .12 < q.z < 2 and o.parent:
            o["fora"] = 1
    for o in [o for o in bpy.data.objects if "fora" in o]:
        bpy.data.objects.remove(o)
    rnd = random.Random(12)
    acesa, vidro = mat("luz", "FFC46B", .4, forca=1.5), "liso_3C6672"
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(vidro) and rnd.random() < .30:
            o.data.materials[0] = acesa
    for m in bpy.data.materials:
        if m.name.startswith("luz_"):
            e = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Emission Strength"]
            e.default_value = {"luz_FFE2AE": 11, "luz_poste": 16, "luz_FFF1CF": 2.2, "luz_FFC98A": .10}.get(m.name, e.default_value)
    pecas.ceu([(0, "35548C"), (.16, "1B3468"), (.45, "0D1C44"), (1, "070F2A")], "3E5C92", .55, .42)
    ceu = bpy.context.scene.world
    import json
    c = json.loads(ceu["ceu"])
    c.update(lua=[.16, .80, .42], estrelas=.9)
    ceu["ceu"] = json.dumps(c)
    k.luz('SUN', .55, "9DB9FF", (4.5, 7.0, 7.5), (0, 0, 0), angle=.03)
    for n, (x, y) in enumerate(((.02, 3.3), (.02, 9.6), (.02, 15.6), (5.15, 2.4), (5.15, 8.4), (5.15, 14.2))):
        o = k.luz('SPOT', 360 if n == 0 else 260, "FFB968", (x, y, 3.12), (x, y, 0), spot_size=math.radians(136), spot_blend=.8, shadow_soft_size=.12, use_shadow=n in (0, 3))
        luzes["poste" if n == 0 else f"poste{n}"] = o
    quadros.neblina(k, (1.5, 9, 3), (12, 30, 6), .012, "9DB4E0", .4)
    aj.update(exposicao=1.0, rebate="4A68A8", ambiente=.55, acab=dict(brilho=.12, limiar=1.4, vinheta=.34, sat=1.16))
    return aj, luzes, "poste"


def corredor(hora):
    aj = quadros.corredor(atores=False)
    k = pecas.Kit("CORREDOR_EXTRA")
    k.caixa((0, -4.46, 1.475), (3.1, .08, 2.95), mat("reboco", "7C8F83", .85, 1, "3E4B45"), 0)
    for x in (-.52, .52):
        k.caixa((x, -4.38, 1.12), (.98, .09, 2.24), mat("madeira", "6A3B27", .5), .015)
        k.caixa((x, -4.32, 1.55), (.56, .03, .66), mat("luz", "FFB45E", forca=.5), 0)
    return aj, {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}, None


def sala(hora):
    aj = quadros.sala(atores=False)
    return aj, {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}, "abajur"


def estudio(hora):
    """Fundo liso para fichas de personagem e capas."""
    k = pecas.Kit("ESTUDIO")
    k.caixa((0, 0, -.05), (60, 60, .1), mat("liso", "8E97A6", .9), 0)
    k.caixa((0, 14, 10), (60, .2, 24), mat("liso", "A9B4C6", .9), 0)
    k.luz('SUN', 3.2, "FFF1DC", (-5, -7, 8), (0, 0, 0), angle=.05)
    pecas.ceu([(0, "DDE6F2"), (1, "9FB4D0")], forca=1.0)
    return dict(exposicao=-.2, rebate="D8DCE6", ambiente=.6, aberto=True, acab=dict(brilho=.05, limiar=1.6, vinheta=.12, sat=1.1)), {o.name: o for o in k.col.objects if o.type == 'LIGHT'}, None


CENARIOS = {"estudio": estudio, "rua": rua, "corredor": corredor, "sala": sala, "quarto": casa.quarto, "cozinha": casa.cozinha, "cidade": cidade.cidade, "jantar": cidade.jantar}
# luz que acompanha o personagem em foco: (watts, cor, tamanho) da chave e do contraluz
ATOR = {"estudio_dia": ((0, "FFFFFF", 1), (0, "FFFFFF", 1)), "rua_dia": ((0, "FFD9B0", 1), (0, "FFFFFF", 1)), "rua_noite": ((30, "FFC48C", .8), (60, "86A8FF", .6)),
        "corredor_noite": ((26, "FFCB96", .7), (55, "8CF0E4", .5)), "sala_noite": ((0, "FFCFA0", .8), (0, "7FA6E6", .6)),
        "quarto_noite": ((9, "FFCFA0", .6), (16, "7FA6E6", .5)), "cozinha_noite": ((14, "FFCFA0", .7), (24, "7FA6E6", .6)),
        "cidade_dia": ((0, "FFE6C8", 1), (0, "FFFFFF", 1)), "cidade_festa": ((0, "FFE6C8", 1), (0, "FFFFFF", 1)), "jantar_noite": ((12, "DDE6FF", .8), (14, "9DB8FF", .6))}


CENARIOS.update(metropole.CENARIOS)
ATOR.update(metropole.ATOR)
CENARIOS.update(lugares.CENARIOS)
ATOR.update(lugares.ATOR)
CENARIOS.update(mundos.CENARIOS)
ATOR.update(mundos.ATOR)
CENARIOS.update(reinos.CENARIOS)
ATOR.update(reinos.ATOR)
CENARIOS.update(vila.CENARIOS)
ATOR.update(vila.ATOR)
CENARIOS.update(palco_horror.CENARIOS)
ATOR.update(palco_horror.ATOR)
aderecos.PECAS.update(palco_horror.PECAS)

# ---- montagem -------------------------------------------------------------------------------------

acoes.CORPO.update(coreografia.CORPO)


class Grupo:
    usar_paineis = True

    def __init__(self, rot, tempo, nome):
        """tempo: {id do plano: quadros}."""
        self.nome, self.planos, self.pes, self.lista = nome, [], [], []
        pessoas.registrar(rot.get("personagens", {}))
        cen, hora = nome.split("_")
        self.usar_paineis = cen == "corredor"
        if rot.get("visual") == "rico":
            pessoas.registrar(json.load(open(os.path.join(os.path.dirname(pessoas.ARQ), "avatares.json"))) | rot.get("personagens", {}))
        malha.LEVE = rot.get("visual") if rot.get("visual") in ("blocos", "rico") else False
        if malha.LEVE:
            for n in {n.split("#")[0] for p in rot["planos"] for n in p.get("atores", {})} & set(figurino.FICHAS):
                figurino.FICHAS[n] = blocos.adaptar(figurino.FICHAS[n])
        quadros.PALCO = bool(rot.get("palco"))
        lugares.VARIACAO = rot.get("variacao", 0)
        self.ajustes, self.luzes, self.pisca = (reinos.RICOS.get(cen, CENARIOS[cen]) if malha.LEVE == "rico" else CENARIOS[cen])(hora)
        if malha.LEVE:
            self.ajustes = dict(self.ajustes, leve=True)
        self.kits = list(bpy.context.scene.collection.children)
        self.base = {n: o.data.energy for n, o in self.luzes.items()}
        kl = pecas.Kit("LUZ_ATOR")
        self.la = [kl.luz('AREA', max(.01, w), h, (0, 0, 3), (0, 0, 0), shape='DISK', size=s) for w, h, s in ATOR[nome]]
        self.wa = [w for w, _, _ in ATOR[nome]]
        f = 1
        for p in rot["planos"]:
            if p["cena"] == nome:
                self.lista.append((f, f + tempo[p["id"]] - 1, p))
                f += tempo[p["id"]]
        self.fim = f - 1
        quem = {n for _, _, p in self.lista for n in p.get("atores", {})}
        self.atores, self.h, familias = {}, {}, {}
        self.cr = {n: (criaturas.ESPECIES.get(n) or bichos.Bicho)(n) for n in sorted(quem) if n in criaturas.ESPECIES or n.split("#")[0] in bichos.RECEITAS}
        self.obj = {n: gigante.bando(n) if n.startswith("BANDO") else aderecos.criar(n) for n in sorted({n for _, _, p in self.lista for n in p.get("objetos", {})})}
        self.gig = {n: gigante.Gigante(n) for n in sorted(quem) if n.split("#")[0] in gigante.NOMES}
        self.gig.update({n: guardiao.Guardiao(n) for n in sorted(quem) if n.split("#")[0] in guardiao.RECEITAS})
        self.h.update({n: g.h for n, g in self.gig.items()})
        for n in sorted(quem - {"MONSTRO", *self.cr, *self.gig}):
            ficha = n.split("#")[0]                                      # "PIZZA#2": outra pessoa com a mesma roupa, dividindo malhas
            a = self.atores[n] = gente.Pessoa(ficha, n, familias) if figurino.FICHAS[ficha].get("gente") else adulto.AtorAdulto(ficha, n, familias) if figurino.FICHAS[ficha].get("adulto") else Ator(figurino.FICHAS[ficha])
            self.h[n] = a.humanoide()
        if "MONSTRO" in quem:
            k = quadros.Kit("MONSTRO")
            self.h["MONSTRO"] = quadros.monstro(k, (0, 0, 0), 0)
            self.h["MONSTRO"].rig.animation_data_clear()
            self.raiz = [o for o in k.col.objects if o.parent is None]
        self.pos, self.fumaca, self.pulsos, self.passos, self.som, self.magica = {}, {}, {}, {}, {}, {}
        for q in self.lista:
            self._plano(*q)

    def _raiz(self, n, f, loc, giro, esc=1):
        for o in self.raiz if n == "MONSTRO" else [self.h[n].rig]:
            o.location, o.rotation_euler, o.scale = loc, (0, 0, math.radians(giro)), (esc,) * 3
            for c in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(c, frame=f)

    def _criatura(self, nome, c, f0, f1, e):
        """Especie da biblioteca: mexe as proprias juntas e bate no chao quando a ficha dela diz."""
        n = f1 - f0 + 1
        for f in range(f0, f1 + 1) if e else (f0, f1):
            u = (f - f0) / max(1, n - 1)
            c.raiz.location = Vector((*[chaves(q, u) for q in e["em"]], chaves(e.get("z", 0), u))) if e else LONGE * 4
            c.raiz.rotation_euler.z, c.raiz.scale = math.radians(chaves(e.get("giro", 0), u)) if e else 0, (e.get("escala", 1) if e else 1,) * 3
            c._gravar(f, c.raiz)
            if e:
                c.pose(f, u, (f - f0) / FPS, e)
                self.pos[nome, f] = c.raiz.location.copy()
        for q, forca in c.baques(e, n) if e else []:
            if q < n:
                self.passos[f0 + q] = forca * e.get("abalo", 1)
                if forca > 2:
                    self._poeira(f0 + q, f1, Vector([chaves(v, q / max(1, n - 1)) for v in e["em"]]).to_3d(), 2.4 * e.get("escala", 1) ** .5)

    def _objeto(self, nome, o, f0, f1, e, p_batida=0):
        """Objeto solto (em, giro com chaves) ou preso a mao de alguem: {"mao": ["NINO", "R"], "ate": .5, "em": ...}."""
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            if not e or u > e.get("some", 1):
                o.location, o.rotation_euler = LONGE, (0, 0, 0)
            elif "mao" in e and u <= e.get("ate", 1):
                h = self.h[e["mao"][0]]
                bpy.context.scene.frame_set(f)
                if e["mao"][1] == "C":                                   # na cabeca
                    M = h.rig.matrix_world @ h.rig.pose.bones[h.o["cabeca"]].matrix @ h.rig.data.bones[h.o["cabeca"]].matrix_local.inverted()
                    o.location, o.rotation_euler = M @ Vector((0, 0, 1.60)), M.to_euler()
                    o.keyframe_insert("location", frame=f)
                    o.keyframe_insert("rotation_euler", frame=f)
                    continue
                P = [h.rig.matrix_world @ h.rig.pose.bones[h.o["mao" + l]].matrix @ h.rig.data.bones[h.o["mao" + l]].matrix_local.inverted() for l in e["mao"][1]]
                pe = [M @ (h.rig.data.bones[h.o["mao" + l]].head_local + Vector((0, 0, -.06))) for M, l in zip(P, e["mao"][1])]
                o.location = sum(pe, Vector()) / len(pe) + Vector(e.get("desvio", (0, 0, 0)))
                R = P[0].to_3x3().normalized() if e.get("gira", 1) and len(pe) == 1 else Matrix.Rotation(h.rig.rotation_euler.z, 3, 'Z')
                o.rotation_euler = (R @ Matrix.Rotation(math.radians(e.get("tomba", 0)), 3, 'X')).to_euler()
            else:
                o.location = [chaves(q, u) for q in e["em"]]
                o.rotation_euler = [math.radians(chaves(q, u)) for q in e.get("rot", (0, 0, 0))]
                if "rumo" in e:                                          # velocidade constante, em m/s; as rodas acompanham
                    a = Vector(e["rumo"]) * ((f - f0) / FPS)
                    o.location += a
                    for q in o.children_recursive:
                        if q.name.startswith("Roda"):
                            q.rotation_euler.x = a.length / q["raio"]
                            q.keyframe_insert("rotation_euler", frame=f)
            if e and "danca" in e:                                       # plateia distante: um bloco inteiro pula e balanca na batida
                k = p_batida + (f - f0) / FPS * 124 / 60
                o.location.z += 1.1 * abs(math.sin(math.pi * k + e["danca"] * .5)) ** 1.5
                o.rotation_euler.z += math.radians(1.2) * math.sin(math.pi * k / 2 + e["danca"])
            if e and "esc" in e:
                o.scale = (chaves(e["esc"], u),) * 3
                o.keyframe_insert("scale", frame=f)
            self.pos[nome, f] = o.location.copy()
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    def _plano(self, f0, f1, p):
        n = f1 - f0 + 1
        for nome, c in self.cr.items():
            self._criatura(nome, c, f0, f1, p.get("atores", {}).get(nome))
        for nome, h in self.h.items():
            e = p.get("atores", {}).get(nome)
            if e is None:
                for f in (f0, f1):
                    self._raiz(nome, f, LONGE, 0)
                continue
            fi = figurino.FICHAS.get(nome.split("#")[0], {})
            if fi.get("curva"):                                          # idoso e adolescente: postura propria
                e = dict(e, inclina=[[a, b + fi["curva"]] for a, b in e["inclina"]] if isinstance(e.get("inclina"), list) else e.get("inclina", 0) + fi["curva"])
            esc, loc, giro = e.get("escala", fi.get("escala", 1)), Vector((*e["em"], e.get("z", 0))), e.get("giro", 0)
            if e["acao"] == "sentar":
                loc.z += acoes.ASSENTO - h.rig.data.bones["LeftUpperLeg"].head_local.z * esc
            for f in (f0, f1):
                self._raiz(nome, f, loc, giro, esc)
            for f in range(f0, f1 + 1) if "salto" in e else ():           # arrastado ou jogado: deslocamento e escala com chaves
                u = (f - f0) / max(1, n - 1)
                self._raiz(nome, f, loc + Vector(chaves([[a, q[i]] for a, q in e["salto"]], u) for i in range(3)), giro, esc * chaves(e.get("encolhe", 1), u))
            if "some" in e:                                              # sai de cena no meio do plano
                fs = f0 + round(e["some"] * (n - 1))
                if "salto" not in e:
                    self._raiz(nome, fs - 1, loc, giro, esc)
                for f in range(fs, f1 + 1):
                    self._raiz(nome, f, LONGE, giro, esc)
            est = dict(raiz=(loc, giro, esc), elenco=self.h, f0=f0, fase=sum(map(ord, nome)) % 7, k0=p.get("batida", 0))
            if e["acao"] in acoes.MOVER:
                est["tj"] = acoes.MOVER[e["acao"]](n if acoes.K24 == 1 else round(n * acoes.K24) + 2, e)
            frente = Matrix.Rotation(math.radians(giro), 3, 'Z') @ Vector((0, -1, 0))
            zero = est["tj"](0) if "tj" in est else 0
            if zero:
                for f in (f0, f1):
                    self._raiz(nome, f, loc - frente * zero * esc, giro, esc)
            for f in range(f0, f1 + 1):
                u, t = (f - f0) / max(1, n - 1), (f - f0) / FPS
                if e["acao"] in ("sentado", "deitado", "mesa", "sentar"):
                    onde = loc + Vector(e["rumo"]) * t if "rumo" in e else loc             # em cima de um veiculo: rumo em m/s
                    at = self.atores[nome]
                    pb = at.rig.pose.bones["LowerTorso"]
                    pb.location = (0, 0, 0)
                    pb.keyframe_insert("location", frame=f)
                    at.chave(f, getattr(acoes, e["acao"])(at, f, u, t, e, est), onde, giro)
                    self.pos[nome, f] = onde - Vector((0, 0, loc.z - e.get("z", 0)))
                    continue
                elif nome == "MONSTRO":
                    d = acoes.bicho(h, f, u, t, e, est)
                else:
                    d = acoes.CORPO[e["acao"]](h, f, u, t, e, est)
                    if e["acao"] == "inventa":                           # o giro da danca inventada e do corpo inteiro
                        self._raiz(nome, f, loc, giro + coreografia.giro_inventa(min(e.get("ate", 99), e.get("de", 0) + t * e.get("vel", 1))), esc)
                self.pos[nome, f] = loc + frente * ((d - zero) if d else 0) * esc
                if nome in self.gig:
                    self.gig[nome].cara(f, e, u, t)
            if nome in self.gig:
                self._peso(nome, e, f0, f1, est, loc, esc)
            if "tj" in est:
                self.som.setdefault(p["id"], []).extend([round(q[0] / acoes.K24), "monstro" if nome == "MONSTRO" or nome in self.gig else "ponta" if e["acao"] == "ponta_pes" else "pe"] for l in "LR" for q in est["tj"].apoios[l] if 0 <= round(q[0] / acoes.K24) < n)
            if (nome == "MONSTRO" or nome in self.gig) and "tj" in est:
                for l in "LR":
                    for a, _, s, *_ in est["tj"].apoios[l]:
                        fa = f0 + round(a / acoes.K24)
                        if f0 <= fa <= f1:
                            self.passos[fa] = esc
                            x = h.p("pe" + l).x * esc
                            c = loc + frente * (s - zero) * esc + Matrix.Rotation(math.radians(giro), 3, 'Z') @ Vector((x, 0, 0))
                            if nome == "MONSTRO" or "gigante" in type(self.gig[nome]).__module__:      # so gigante levanta poeira
                                self._poeira(fa, f1, c, esc)
        for nome, o in self.obj.items():
            self._objeto(nome, o, f0, f1, p.get("objetos", {}).get(nome), p.get("batida", 0))
        for t in p.get("poeira", []):
            self._poeira(f0 + round(t["t"] * FPS), f1, Vector(t["em"]), t.get("esc", 1.5))
        if p.get("magia"):
            for f in range(f0, f1 + 1):
                self.magica[f] = magias.quadro(p["magia"], (f - f0) / FPS)
        for t, forca in p.get("baques", []):                              # explosao, raio, queda: a camera treme no quadro exato
            self.passos[f0 + round(t * FPS)] = forca
        self._camera(f0, f1, p)
        self._luz(f0, f1, p)

    def _peso(self, nome, e, f0, f1, est, loc, esc):
        """Vinte metros dancando: o chao treme na batida cheia e levanta poeira nos pes."""
        if e["acao"] not in ("coreo", "estranha", "rebolar") or e.get("leve"):
            return
        k0, bps = est["k0"] + e.get("fase", 0), e.get("bpm", 124) / 60
        for b in range(math.ceil(k0), math.floor(k0 + (f1 - f0) / FPS * bps) + 1):
            f = f0 + round((b - k0) / bps * FPS)
            if f0 <= f <= f1:
                self.passos[f] = .55
                self._poeira(f, f1, loc + Vector((esc * .22 * (1 if b % 2 else -1), 0, .1)), esc * .28)

    def _poeira(self, f0, f1, c, esc):
        rnd = random.Random(zlib.crc32(repr([round(x, 2) for x in c]).encode()))
        for i in range(7):
            a, v, r = rnd.uniform(0, 6.28), rnd.uniform(.5, 1.1), rnd.uniform(.10, .2)
            for f in range(f0, min(f1, f0 + 20) + 1):
                t = (f - f0) / 20
                e = 1 - (1 - t) ** 2
                q = c + Vector((math.cos(a) * .55 * v * e, math.sin(a) * .55 * v * e, .06 + .16 * t)) * esc
                self.fumaca.setdefault(f, []).append([round(x, 3) for x in (*q, r * esc * (.6 + 1.3 * e), .34 * (1 - t) ** 1.4)])

    def _camera(self, f0, f1, p):
        c = p["cam"]
        a, l = c.get("abertura", 2.8), c.get("lente", 28)
        cam = quadros.camera((0, -5, 1), (0, 0, 1), 28, (0, 0, 1), a)
        de, ate = Vector(c["de"]), Vector(c.get("ate", c["de"]))
        al, al2 = Vector(c["alvo"]), Vector(c.get("alvo2", c["alvo"]))
        l0, l1 = l if isinstance(l, list) else (l, l)
        i0, i1 = c.get("de_u", 0), c.get("ate_u", 1)
        seg, foco, fase = c.get("segue"), c.get("foco"), zlib.crc32(p["id"].encode()) % 1000 - f0
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            e = smooth(i0, i1, u) if c.get("curva", "suave") == "suave" else min(1, max(0, (u - i0) / (i1 - i0)))
            d = self.pos[seg, f] - self.pos[seg, f0] if seg else Vector()
            abalo = c.get("tremor", 0) + sum(.030 * k * math.exp(-(f - q) / 4) for q, k in self.passos.items() if f0 <= q <= f < q + 14)
            j = lambda s, w: math.sin((f + fase) * w + s) * .5 + math.sin((f + fase) * w * 2.37 + s * 3) * .5
            mao = Vector((j(1, .11), j(2, .09), j(3, .13))) * .008 + Vector((j(4, 1.9), 0, j(5, 2.3))) * abalo
            loc, alvo = de.lerp(ate, e) + d + mao, al.lerp(al2, e) + d + mao * .4
            cam.location = loc
            apontar(cam, alvo)
            cam.rotation_euler.rotate_axis('Z', math.radians(c.get("giro", 0) + 30 * abalo * j(6, 1.7)))
            cam.data.lens = l0 + (l1 - l0) * e
            pf = Vector(foco) if isinstance(foco, list) else self.pos[foco, f] + Vector((0, 0, {"MONSTRO": 2, "JURADO": 2, "MONTANHA": 20, "VISITA": .3}.get(foco, self.cr[foco].altura * .6 * p.get("atores", {}).get(foco, {}).get("escala", 1) if foco in self.cr and hasattr(self.cr[foco], "altura") else 1.4))) if foco else alvo
            cam.data.dof.focus_distance = max(.3, (pf - loc).length - (.22 if isinstance(foco, str) else 0))
            for q, n in ((cam, "location"), (cam, "rotation_euler"), (cam.data, "lens"), (cam.data.dof, "focus_distance")):
                q.keyframe_insert(n, frame=f)
        self.planos.append((f0, f1, cam))

    def _luz(self, f0, f1, p):
        L, R = p.get("luz", {}), p.get("reage", [])                    # reage: [[segundo, forca, queda]], clarao que ilumina a cena inteira
        clarao = lambda f: 1 + sum(k * math.exp(-q * ((f - f0) / FPS - a)) for a, k, q in R if (f - f0) / FPS >= a - 1e-6)
        for n, o in self.luzes.items():
            for f in range(f0, f1 + 1):
                o.data.energy = max(1e-4, self.base[n] * L.get("base", 1) * clarao(f) * (self._pulso(p, (f - f0) / FPS) if self._pisca(n, o) else 1))
                o.data.keyframe_insert("energy", frame=f)
        m = {"poste": "luz_poste", "abajur": "luz_FFC27A"}.get(self.pisca)
        for f in range(f0, f1 + 1):
            self.pulsos[f] = {m: round(self._pulso(p, (f - f0) / FPS) * L.get("abajur", 1), 3)} if m else {}
            if "janelas" in p:                      # segundos em que as janelas da rua acendem
                self.pulsos[f]["luz_FFC46B"] = round(.02 + 1.6 * smooth(p["janelas"], p["janelas"] + .35, (f - f0) / FPS), 3)
            elif self.nome == "rua_noite":
                self.pulsos[f]["luz_FFC46B"] = 1
        quem, cam = p["cam"].get("ilumina", p["cam"].get("foco")), self.planos[-1][2]
        for i, o in enumerate(self.la):
            w = L.get(("chave", "contra")[i], 1) * self.wa[i] if L.get("watts") is None else L["watts"][i]
            for f in (range(f0, f1 + 1) if p["cam"].get("segue") or R else (f0, f1)):
                s = Vector(quem) if isinstance(quem, list) else self.pos.get((quem, f), Vector((0, 0, 0))) + Vector((0, 0, .32 if quem == "VISITA" else 1.3))
                d = s - Vector(p["cam"]["de"]) - (self.pos[p["cam"]["segue"], f] - self.pos[p["cam"]["segue"], f0] if p["cam"].get("segue") else Vector())
                d.z = 0
                d.normalize()
                lado = Vector((d.y, -d.x, 0)) * (1 if s.x < 0 or not self.nome.startswith("corredor") else -1) * L.get("lado", 1)
                q = s - d * 1.5 + lado * 1.1 + Vector((0, 0, .75)) if i == 0 else s + d * 1.25 - lado * .8 + Vector((0, 0, 1.25))
                if quem == "VISITA" or L.get("baixo"):                                      # luz baixa, que cabe debaixo da mesa
                    q = s + (q - s) * .5
                if self.nome.startswith("corredor"):
                    q.x, q.z = max(-1.3, min(1.3, q.x)), min(2.6, q.z)
                o.location = q
                o.rotation_euler = (s - q).to_track_quat('-Z', 'Y').to_euler()
                o.data.energy = max(1e-4, w * clarao(f))
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
                o.data.keyframe_insert("energy", frame=f)

    def _pisca(self, n, o):
        return n == "poste" if self.pisca == "poste" else o.data.type == 'POINT'

    @staticmethod
    def _pulso(p, t):
        """1 aceso, quase 0 apagado. pisca: instantes em segundos."""
        r = 1
        for q in p.get("pisca", []):
            if 0 <= t - q < .17:
                r = .03
            elif .17 <= t - q < .22:
                r = 1.25
        return r if t < p.get("apaga", 1e9) else .02

    def preparar(self, f):
        c = bpy.context.scene
        f0, f1, p = next(q for q in self.lista if q[0] <= f <= q[1])
        u, t = (f - f0) / max(1, f1 - f0), (f - f0) / FPS
        for n, a in self.atores.items():
            e = p.get("atores", {}).get(n)
            if e is None or e.get("longe"):
                continue
            nome = chaves(e.get("rosto", "neutro" if isinstance(a, adulto.AtorAdulto) else "alegre"), u)
            if (nome in adulto.CARAS or nome in gente.CARAS) and isinstance(a, adulto.AtorAdulto):
                a.rosto(nome, **self._cara(p, n, e, nome, u, t))
                continue
            nome = INFANTIL.get(nome, nome)
            L = p.get("labios", {}).get(n)
            b = L[min(len(L) - 1, int(t * 15))] if L else chaves(e.get("boca", BOCA[nome]), u)
            if n in p.get("falando", []):
                b = .15 + .85 * abs(math.sin(t * 13) * math.sin(t * 5.3 + .4))
            fase = (t + sum(map(ord, n)) * .37) % 2.7
            v = dict(piscar=round(3 * max(0, 1 - abs(fase - 1.4) / .11)) / 3 if nome != "vazio" else 0, boca=round(b * 8) / 8,
                     olhar=round(chaves(e.get("olhar", 0), u) * 40) / 40, lagrima=.8)
            a.rosto(nome, **{k: v[k] for k in FACES[nome]})
        c.camera = next(cam for a, b, cam in self.planos if a <= f <= b)
        c.frame_set(f)

    @staticmethod
    def _cara(p, n, e, nome, u, t):
        """Boca pelo volume real da voz (labios: 15 medidas por segundo); piscada curta e irregular; olhar em degraus."""
        b, L = chaves(e.get("boca", 0), u), p.get("labios", {}).get(n)
        if L:
            i = t * 15
            j = int(i)
            v = [L[k] if k < len(L) else 0 for k in (j, j + 1)]
            b = v[0] + (v[1] - v[0]) * (i - j)
        fase = (t + sum(map(ord, n)) * .37) % 3.1
        pis = 0 if nome == "dormindo" or e.get("vidrado") else max(0, 1 - abs(fase - 1.7) / .10)
        return dict(piscar=round(3 * pis) / 3, boca=round(b * 6) / 6, olhar=round(chaves(e.get("olhar", 0), u) * 30) / 30)

    def extra(self, f):
        r = dict(pulso=self.pulsos.get(f, {}), poeira=self.fumaca.get(f, []), **self.magica.get(f, {}))
        if malha.LEVE and not self.ajustes.get("aberto"):                # comodo leve nao calcula sombra: um disco macio prende cada pessoa ao chao
            r["pes"] = []
            for n in self.h:
                rig = self.h[n].rig
                if (n, f) in self.pos and rig.matrix_world.translation.z > -50:
                    q = rig.matrix_world @ rig.pose.bones["LowerTorso"].head
                    r["pes"].append([round(v, 3) for v in (q.x, q.y, self.pos[n, f].z + .012, .52 * rig.scale.x)])
        return r
