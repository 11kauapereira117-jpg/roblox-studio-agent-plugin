"""Teste de 15 s com os personagens e cenarios aprovados: rua, corredor e sala (120 frames cada).

Cada trecho e montado separado. montar(nome) devolve um Trecho; trecho.preparar(f) poe rosto e camera do frame f."""
import math

import bpy
from mathutils import Matrix, Vector

from . import cena_perseguicao as perseguicao
from . import figurino, quadros
from .cena_perseguicao import tr
from .estudio import apontar
from .malha import smooth
from .movimento import Humanoide, Trajeto, rx, ry, rz

FPS, POR_TRECHO = 24, 120
ORDEM = ("rua", "corredor", "sala")
I3 = Matrix.Identity(3)


def mistura(a, b, t):
    return a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix()


def piscadas(f, *quando):
    return max(max(0, 1 - abs(f - b) / 2.4) for b in quando)


class Ator:
    """Personagem aprovado com rosto redesenhado a cada frame."""

    def __init__(self, ficha):
        self.p = figurino.Personagem(ficha)
        self.rig, self.objs, self.ultimo = self.p.rig, [], None

    def rosto(self, nome, **k):
        chave = (nome, *sorted(k.items()))
        if chave == self.ultimo:
            return
        self.ultimo = chave
        for o in self.objs:
            me = o.data
            bpy.data.objects.remove(o)
            if me.users == 0:
                bpy.data.meshes.remove(me)
        self.objs = figurino.Rosto(self.p).desenhar(nome, **k)

    def humanoide(self):
        return Humanoide(self.rig, [o for o in self.p.col.objects if o.type == 'MESH'])

    def chave(self, f, poses, loc, giro):
        """Pose direta (sentado). Mantem o sinal dos quaternions para nao girar pelo lado errado."""
        ant = {b.name: b.rotation_quaternion.copy() for b in self.rig.pose.bones}
        self.p.posar(poses, loc, giro)
        for b in self.rig.pose.bones:
            b.rotation_mode = 'QUATERNION'
            q = (self.p.B[b.name].inverted() @ poses.get(b.name, I3) @ self.p.B[b.name]).to_quaternion()
            if q.dot(ant[b.name]) < 0:
                q.negate()
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=f)
        self.rig.keyframe_insert("location", frame=f)
        self.rig.keyframe_insert("rotation_euler", frame=f)


class Trecho:
    def __init__(self, nome):
        self.nome = nome
        self.ajustes = getattr(quadros, nome)(atores=False)
        self.kits = [c for c in bpy.context.scene.collection.children]
        self.atores, self.planos, self.rostos, self.pes = {}, [], None, []

    def plano(self, f0, f1, fn, lente, abertura=2.8, giro=0):
        """fn(f) -> (posicao, alvo, foco). Uma camera por plano, para o corte nao gerar borrao."""
        cam = quadros.camera((0, -5, 1), (0, 0, 1), lente, (0, 0, 1), abertura)
        for f in range(f0 - 1, f1 + 2):
            loc, alvo, foco = (Vector(v) for v in fn(f))
            cam.location = loc
            apontar(cam, alvo)
            cam.rotation_euler.rotate_axis('Z', math.radians(giro))
            cam.data.dof.focus_distance = (foco - loc).length
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
        self.planos.append((f0, f1, cam))
        return cam

    def preparar(self, f):
        self.rostos(f)
        c = bpy.context.scene
        c.camera = next(cam for a, b, cam in self.planos if a <= f <= b)
        c.frame_set(f)


# ---- 1. Rua: caminhada ---------------------------------------------------------------------------

def rua():
    t = Trecho("rua")
    leo = t.atores["LEO"] = Ator(dict(figurino.LEO, mochila="B5562F"))
    h = leo.humanoide()
    tj = Trajeto([(-14, .0285), (140, .0285)], -14, 140)
    lado = "R"
    for i in range(-1, 11):
        tj.pisar(lado, 13 * i, 13 * i + 16.5)
        lado = "L" if lado == "R" else "R"
    Y0, X = 3.30, -.70
    leo.rig.location = (X, Y0 + tj(1), 0)
    base = Vector((X, Y0 + tj(1), 0))

    def corpo(f):
        return base.y - tj(f)
    for f in range(0, POR_TRECHO + 2):
        c = max(-1, min(1, perseguicao.ciclo(tj, f) / .40))
        ant = max(-1, min(1, perseguicao.ciclo(tj, f - 2) / .40))
        vira = tr(f, (0, 0), (18, .1), (32, 1), (46, .9), (58, 0), (74, -.5), (86, 0), (121, 0))
        aceno = tr(f, (0, 0), (80, 0), (93, 1), (113, 1), (121, .75))
        g = -7 * c
        giro = rz(g) @ ry(2.6 * ant) @ rx(1.5)
        tronco = rz(-g * 1.9 + 7 * vira) @ ry(-3.6 * ant) @ rx(1.5)
        cab = rz(g * .7 + 22 * vira - 6 * aceno) @ rx(1.6 * abs(c) - 2) @ ry(3 * math.sin(f * .11) - 6 * aceno)
        br = {}
        for l, k in (("L", 1), ("R", -1)):
            b = k * (ant + c) / 2
            br[l] = (rx(27 * b) @ ry(-k * 4), rx(-14 - 13 * max(0, -b)), rx(-5 + 5 * b))
        onda = math.sin((f - 88) * .62)
        up = (ry(138) @ rx(-14), ry(26 + 17 * onda), ry(9 * onda))
        br["R"] = tuple(mistura(a, b, aceno) for a, b in zip(br["R"], up))
        z = -.016 - .020 * abs(c)
        h.aplicar(f, (0, -tj(f), z), giro, tronco, cab, br, {l: tj.pe(h, l, f, .055) for l in "LR"})
    t.pes = [("LEO", h, tj)]

    def rostos(f):
        vira = tr(f, (0, 0), (30, .05), (46, .05), (58, 0), (74, -.04), (86, 0), (121, 0))
        leo.rosto("alegre", piscar=piscadas(f, 21, 60, 96), boca=.55 + .45 * smooth(78, 92, f) + .12 * math.sin(f * .3),
                  sobr=.05 * smooth(84, 92, f), olhar=vira)
    t.rostos = rostos
    t.plano(1, 48, lambda f: ((-.05 - .001 * f, corpo(f) - 3.75, .62 + .001 * f), (-.42, corpo(f), 1.12), (X, corpo(f) - .2, 1.4)), 27, 2.6)
    t.plano(49, 80, lambda f: ((2.05, corpo(f) - .85, .72), (X, corpo(f) - .10, .92), (X + .3, corpo(f), 1.0)), 27, 2.8)
    t.plano(81, 120, lambda f: ((-.22, corpo(f) - 2.75 + .004 * (f - 81), 1.18), (-.74, corpo(f), 1.34), (X, corpo(f) - .23, 1.45)), 29, 2.2)
    return t


# ---- 2. Corredor: percebe, se assusta e foge ------------------------------------------------------

class _Deslocado:
    """Reaproveita a coreografia de cena_perseguicao em outra faixa de frames."""

    def __init__(self, h, d, fecha=None):
        """fecha(f): graus a menos na abertura dos bracos, para caber no corredor."""
        self.h, self.d, self.rig, self.fecha = h, d, self, fecha
        self.valores = {}

    def __getattr__(self, n):
        return getattr(self.h, n)

    def __setitem__(self, k, v):
        self.valores[k] = v

    def keyframe_insert(self, *a, **k):
        pass

    def aplicar(self, f, quadril, giro, tronco, cabeca, bracos, pes):
        if self.fecha:
            g = self.fecha(f - self.d)
            bracos = {l: (b[0] @ ry(g if l == "L" else -g), *b[1:]) for l, b in bracos.items()}
        self.h.aplicar(f - self.d, quadril, giro, tronco, cabeca, bracos, pes)


def corredor():
    t = Trecho("corredor")
    leo = t.atores["LEO"] = Ator(figurino.LEO)
    h = leo.humanoide()
    k = quadros.Kit("MONSTRO")
    hm = quadros.monstro(k, (0, 0, 0), 0)
    hm.rig.animation_data_clear()
    th, tm = perseguicao.trajeto_heroi(), perseguicao.trajeto_monstro()
    DH, DM, XL, XM = 72, 84, -.46, .20
    yl, ym = 1.75 + th(26 + DH), 6.03 + tm(50 + DM)
    leo.rig.location = (XL, yl, 0)
    for o in k.col.objects:
        if o.parent is None:
            o.location = (XM, ym, 0)

    def L(f):
        return yl - th(f + DH)

    def M(f):
        return ym - tm(f + DM)
    dh, dm = _Deslocado(h, DH), _Deslocado(hm, DM, lambda f: 10 + tr(f, (0, 0), (44, 0), (54, 22), (64, 20), (76, 4), (121, 4)))
    for f in range(0, POR_TRECHO + 2):
        perseguicao.heroi(dh, th, f + DH)
        perseguicao.monstro(dm, tm, f + DM)
    t.pes = [("LEO", h, _Tempo(th, DH)), ("MONSTRO", hm, _Tempo(tm, DM))]
    t.dist = lambda f: M(f) - L(f)

    def rostos(f):
        if f < 23:
            leo.rosto("alegre", piscar=piscadas(f, 9), boca=.25)
        elif f < 57:
            leo.rosto("atento", piscar=piscadas(f, 29), boca=.4 + .6 * smooth(28, 40, f), olhar=.05 * smooth(24, 32, f))
        else:
            leo.rosto("pavor", olhar=(.32 * (1 - smooth(68, 78, f)) + .12 * math.sin(f * .9), .1), piscar=piscadas(f, 71, 99),
                      boca=.75 + .25 * math.sin(f * .75), sobr=.02 * math.sin(f * 1.3))
    t.rostos = rostos
    t.plano(1, 40, lambda f: ((-.02, L(26) - 3.35, .95), (.02, L(26) + .6, 1.32), (XL, L(f) - .2, 1.4)), 27, 3.2, 2)
    t.plano(41, 60, lambda f: ((.06, L(41) - 1.55 + .006 * (f - 41), 1.22), (-.04, M(f), 1.70), (XM, M(f) - .2, 1.9)), 27, 3.2, -4)
    t.plano(61, 80, lambda f: ((.02, L(f) - 2.05, 1.02), (-.20, L(f), 1.42), (XL, L(f) - .23, 1.45)), 26, 2.4, 3)

    def fuga(f):
        q = .012
        return ((.02 + q * math.sin(f * .83), L(f) - 3.1, .70 + q * math.sin(f * 1.7)), (-.02, L(f) + .4, 1.18), (XL, L(f) - .2, 1.4))
    t.plano(81, 120, fuga, 24, 3.2, 3)
    # luzes que acompanham a acao, no mesmo esquema quente/frio do quadro aprovado
    luz = quadros.Kit("LUZES")
    for en, cr, d, alvo, quem, tam in ((24, "FFCB96", (.75, -2.1, -.02), (0, 0, 1.35), L, .7), (60, "FFC68A", (.80, -1.25, .45), (.05, 0, 1.75), M, .35),
                                       (60, "8CF0E4", (.95, 1.0, 2.62), (.1, 0, 1.7), M, .5), (30, "8CF0E4", (-1.15, 1.3, 2.6), (XL, 0, 1.5), L, .5)):
        antes = set(bpy.data.objects)
        luz.luz('AREA', en, cr, (d[0], d[1], max(.4, d[2])), alvo, shape='DISK', size=tam)
        o = next(o for o in bpy.data.objects if o not in antes)
        y0 = o.location.y
        for f in range(0, POR_TRECHO + 2):
            o.location.y = y0 + quem(f)
            o.keyframe_insert("location", frame=f)
    return t


class _Tempo:
    """Apoios de um Trajeto na contagem de frames do trecho."""

    def __init__(self, tj, d):
        self.apoios = {l: [(a - d, b - d, *r) for a, b, *r in v] for l, v in tj.apoios.items()}


# ---- 3. Sala: choro e abraco -----------------------------------------------------------------------

S = -.08
LEO_FIM = {"LowerTorso": rx(4), "UpperTorso": rx(9) @ ry(8.9) @ rz(6), "Head": rx(9) @ rz(4),
           "LeftUpperArm": rx(-34) @ ry(2.7), "LeftLowerArm": rz(-24) @ rx(-46),
           "RightUpperArm": rx(-34) @ ry(-7), "RightLowerArm": rz(26) @ rx(-46),
           "LeftUpperLeg": rx(-88) @ ry(-2), "LeftLowerLeg": rx(84), "LeftFoot": rx(2),
           "RightUpperLeg": rx(-86) @ ry(2), "RightLowerLeg": rx(86), "RightFoot": rx(0)}
LEO_INI = dict(LEO_FIM, UpperTorso=rx(15) @ rz(2), Head=rx(22) @ ry(-2), LeftUpperArm=rx(-34) @ ry(9))
MAE_FIM = {"LowerTorso": rx(3), "UpperTorso": rx(5) @ ry(-8.7) @ rz(-23.8), "Head": rz(31.8) @ ry(9.6) @ rx(10),
           "RightUpperArm": rz(38) @ ry(70), "RightLowerArm": ry(16),
           "LeftUpperArm": rz(-49) @ rx(-76), "LeftLowerArm": rx(-21.8) @ rz(11), "LeftHand": rx(-6),
           "LeftUpperLeg": rz(24) @ rx(-88), "LeftLowerLeg": rx(70), "LeftFoot": rx(12),
           "RightUpperLeg": rz(24) @ rx(-88), "RightLowerLeg": rx(66), "RightFoot": rx(14)}
MAE_INI = dict(MAE_FIM, UpperTorso=rx(3) @ ry(4) @ rz(-4), Head=rz(-12) @ ry(-4) @ rx(10),
               RightUpperArm=rx(6) @ ry(3), RightLowerArm=rx(-4), LeftUpperArm=rx(-32) @ ry(-4), LeftLowerArm=rx(-46), LeftHand=I3)
# o braco direito dela ja esta atras dele e sobe para envolver; o esquerdo cruza pela frente
MAE_MEIO = {"LeftUpperArm": rz(-20) @ rx(-66), "LeftLowerArm": rx(-30)}
POS_LEO, POS_MAE = (-.46, -.04, S), (.471, .055, S)


def sala():
    t = Trecho("sala")
    leo, mae = t.atores["LEO"], t.atores["HELENA"] = Ator(figurino.LEO), Ator(figurino.HELENA)

    def soluco(f):
        """Choro: puxadas curtas de ar em tempos irregulares, menores depois do abraco."""
        s = sum(math.exp(-((f - q) / 2.6) ** 2) for q in (8, 15, 30, 38, 44, 60, 68, 84, 103))
        return s * (1 - .45 * smooth(70, 90, f))
    for f in range(0, POR_TRECHO + 2):
        s, resp = soluco(f), math.sin(f * .13)
        e = smooth(34, 66, f)
        a = smooth(24, 46, f)
        b = smooth(44, 66, f)
        emb = 1.6 * math.sin((f - 66) * .085) * smooth(64, 80, f)       # balanco do abraco
        p = {n: mistura(LEO_INI[n], LEO_FIM[n], e) for n in LEO_FIM}
        p["UpperTorso"] = p["UpperTorso"] @ rx(-3.4 * s + .6 * resp) @ ry(emb)
        p["Head"] = p["Head"] @ rx(4.5 * s - .8 * resp) @ rz(1.6 * math.sin(f * .45) * (1 - e))
        for n in ("LeftUpperArm", "RightUpperArm"):
            p[n] = p[n] @ rx(-2.4 * s)
        leo.chave(f, p, POS_LEO, 8)
        q = {n: mistura(MAE_INI[n], MAE_FIM[n], e) for n in MAE_FIM}
        for n, m in MAE_MEIO.items():
            q[n] = mistura(mistura(MAE_INI[n], m, a), mistura(m, MAE_FIM[n], b), b)
        afago = math.sin((f - 74) * .21) * smooth(72, 82, f)
        q["UpperTorso"] = q["UpperTorso"] @ rx(.7 * resp) @ ry(emb)
        q["Head"] = q["Head"] @ rx(1.2 * afago) @ rz(24 * (1 - smooth(3, 20, f)))      # percebe o choro e olha para ele
        q["LeftLowerArm"] = q["LeftLowerArm"] @ rx(1.6 * afago)
        mae.chave(f, q, POS_MAE, -30)

    def rostos(f):
        s = min(1, soluco(f))
        leo.rosto("triste", piscar=min(1, piscadas(f, 22, 52) + smooth(84, 92, f) * .95), boca=s, sobr=.035 * s, lagrima=.45 + .55 * ((f * .021 + .35) % 1))
        if f < 58:
            mae.rosto("triste", lagrima=0, piscar=max(piscadas(f, 18), smooth(50, 57, f)), sobr=.03 * smooth(8, 20, f))
        else:
            mae.rosto("consolo", sobr=.02 * math.sin(f * .1), boca=.6 * smooth(66, 84, f))
    t.rostos = rostos
    t.plano(1, 50, lambda f: ((.16 - .0012 * f, -4.15 + .003 * f, 1.12), (.06, .1, 1.06), (-.3, -.2, 1.15)), 28.5, 3.0)
    t.plano(51, 78, lambda f: ((-.95, -2.75, 1.24), (-.06, 0, 1.26), (-.4, -.25, 1.3)), 30, 2.8)
    t.plano(79, 120, lambda f: ((.58 - .0025 * (f - 79), -3.3, 1.16), (-.03, .1, 1.14), (-.2, -.2, 1.25)), 30, 2.8)
    return t


TRECHOS = {"rua": rua, "corredor": corredor, "sala": sala}
