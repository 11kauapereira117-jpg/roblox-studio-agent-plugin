"""Movimento corporal para qualquer esqueleto humanoide (R15 ou Mixamo).

Os ossos sao reconhecidos pelo nome. Tudo e calculado em eixos do personagem (frente = -Y, metros),
por isso a mesma caminhada funciona em modelos diferentes. Os pes tem apoios fixos no mundo (sem deslizar).
"""
import math
import re

import bpy
from mathutils import Matrix, Vector

from .malha import smooth

R15 = {"quadril": "LowerTorso", "tronco": ["UpperTorso"], "cabeca": "Head", "braco": "UpperArm", "antebraco": "LowerArm",
       "mao": "Hand", "coxa": "UpperLeg", "canela": "LowerLeg", "pe": "Foot"}
MIXAMO = {"quadril": "Hips", "tronco": ["Spine", "Spine1", "Spine2"], "pescoco": "Neck", "cabeca": "Head", "braco": "Arm",
          "antebraco": "ForeArm", "mao": "Hand", "coxa": "UpLeg", "canela": "Leg", "pe": "Foot"}


def rx(g):
    return Matrix.Rotation(math.radians(g), 3, 'X')


def ry(g):
    return Matrix.Rotation(math.radians(g), 3, 'Y')


def rz(g):
    return Matrix.Rotation(math.radians(g), 3, 'Z')


def _limpo(n):
    return re.sub(r"_\d+$", "", n.split(":")[-1])


def reconhecer(rig):
    """(mapa de papeis, {nome limpo: nome real}) do esqueleto."""
    nomes = {_limpo(b.name): b.name for b in rig.data.bones}
    mapa = next((m for m in (R15, MIXAMO) if m["quadril"] in nomes and "Left" + m["coxa"] in nomes), None)
    if mapa is None:
        raise RuntimeError("Esqueleto humanoide nao reconhecido (R15 ou Mixamo)")
    return mapa, nomes


def endireitar(rig):
    """Rotacao que poe o repouso em pe e de frente para -Y, deduzida dos proprios ossos."""
    m, nomes = reconhecer(rig)

    def p(n):
        return rig.matrix_world @ rig.data.bones[nomes[n]].head_local
    cima = (p(m["cabeca"]) - (p("Left" + m["coxa"]) + p("Right" + m["coxa"])) / 2).normalized()
    esq = p("Left" + m["coxa"]) - p("Right" + m["coxa"])
    esq = (esq - cima * esq.dot(cima)).normalized()
    return Matrix((esq, cima.cross(esq), cima))


class Humanoide:
    def __init__(self, rig, malhas):
        """rig ja parado na origem, em pe, olhando para -Y e em metros."""
        self.rig = rig
        mapa, nomes = reconhecer(rig)
        self.o = {}
        for papel, v in mapa.items():
            if papel == "tronco":
                self.o[papel] = [nomes[n] for n in v]
            elif papel in ("quadril", "cabeca", "pescoco"):
                self.o[papel] = nomes[v]
            else:
                for l in ("Left", "Right"):
                    self.o[papel + l[0]] = nomes[l + v]
        if rig.animation_data:
            rig.animation_data_clear()
        for pb in rig.pose.bones:
            pb.rotation_mode, pb.matrix_basis = 'QUATERNION', Matrix.Identity(4)
        bpy.context.view_layer.update()
        self.A = rig.matrix_world.copy()
        self.W = {b.name: self.A @ b.matrix_local for b in rig.data.bones}
        self.B = {n: m.to_3x3().normalized() for n, m in self.W.items()}
        self.usados = [self.o["quadril"], *self.o["tronco"], *(v for k, v in self.o.items() if k not in ("quadril", "tronco"))]
        self._sola(malhas)
        self.residuo = 0.0

    def p(self, papel):
        o = self.o[papel]
        return self.W[o[0] if isinstance(o, list) else o].translation

    def _sola(self, malhas):
        self.sola, self.canela = {}, {}
        for l in "LR":
            pe, can = self.o["pe" + l], self.o["canela" + l]
            familia = {pe, *(b.name for b in self.rig.data.bones[pe].children_recursive)}
            pts, cs = [], []
            for ob in malhas:
                for v in ob.data.vertices:
                    if not v.groups:
                        continue
                    g = ob.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
                    if g in familia:
                        pts.append(ob.matrix_world @ v.co)
                    elif g == can:
                        cs.append(ob.matrix_world @ v.co)
            t = self.p("pe" + l)
            zmin = min(q.z for q in pts)
            base = [q for q in pts if q.z < zmin + .25 * (t.z - zmin) + .005]
            self.sola[l] = dict(z=zmin - t.z, frente=min(q.y for q in base) - t.y, tras=max(q.y for q in base) - t.y)
            self.canela[l] = [q - t for q in cs if q.z < t.z + .05]

    # ---- pe rolando sobre a ponta ou o calcanhar
    def tornozelo(self, l, s, ang):
        """(y, z) do tornozelo com a sola apoiada; ang > 0 levanta a ponta, ang < 0 levanta o calcanhar."""
        so = self.sola[l]
        piv = Vector((0, so["tras"] if ang > 0 else so["frente"], so["z"]))
        a = piv - rx(-ang) @ piv
        return -s + a.y, a.z - so["z"]

    def folga(self, l, ang):
        so = self.sola[l]
        return max(-(rx(-ang) @ Vector((0, y, so["z"]))).z for y in (so["tras"], so["frente"]))

    # ---- pose completa
    def aplicar(self, f, quadril, giro, tronco, cabeca, bracos, pes):
        """quadril: deslocamento (x, y, z); giro/tronco/cabeca: matrizes; bracos: {L: (braco, antebraco, mao)};
        pes: {L: (x, y, z do tornozelo no mundo, angulo, em_apoio)}."""
        M = {self.o["quadril"]: giro}
        n = len(self.o["tronco"])
        q = tronco.to_quaternion()
        for b in self.o["tronco"]:
            M[b] = Matrix.Identity(3).to_quaternion().slerp(q, 1 / n).to_matrix()
        M[self.o["cabeca"]] = cabeca
        if "pescoco" in self.o:
            meio = Matrix.Identity(3).to_quaternion().slerp(cabeca.to_quaternion(), .5).to_matrix()
            M[self.o["cabeca"]] = M[self.o["pescoco"]] = meio
        q0 = self.p("quadril")
        P = q0 + Vector(quadril)
        # O quadril baixa o necessario para a perna de apoio alcancar o chao.
        for l in "LR":
            x, y, z, _, apoio = pes[l]
            if apoio:
                h = P + giro @ (self.p("coxa" + l) - q0)
                L = (self._comp(l)[0] + self._comp(l)[1]) * .998
                horiz = (h.x - x) ** 2 + (h.y - y) ** 2
                if horiz < L * L:
                    P.z = min(P.z, P.z - h.z + z + math.sqrt(L * L - horiz))
        if callable(bracos):                             # maos levadas a um ponto: precisam do quadril ja no lugar
            bracos = bracos(P, giro, tronco, cabeca)
        for l in "LR":
            for papel, m in zip(("braco", "antebraco", "mao"), bracos[l]):
                M[self.o[papel + l]] = m
        for l in "LR":
            x, y, z, ang, apoio = pes[l]
            h = P + giro @ (self.p("coxa" + l) - q0)
            for _ in range(3):
                r1, r2, erro = self._perna(l, h, Vector((x, y, z)))
                baixo = min((z + (r2 @ c).z for c in self.canela[l]), default=0)
                if baixo >= -.002:
                    break
                z -= baixo
            if apoio:
                self.residuo = max(self.residuo, erro)
                if erro > .005:
                    print(f"[ARKIDIA] aviso: frame {f} pe {l} nao alcanca {erro:.3f} m")
            M[self.o["coxa" + l]] = giro.inverted() @ r1
            M[self.o["canela" + l]] = r1.inverted() @ r2
            M[self.o["pe" + l]] = r2.inverted() @ rx(-ang)
        for b in self.usados:
            pb = self.rig.pose.bones[b]
            q = (self.B[b].inverted() @ M[b] @ self.B[b]).to_quaternion()
            if pb.rotation_quaternion.dot(q) < 0:
                q.negate()
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
        pb = self.rig.pose.bones[self.o["quadril"]]
        pb.location = self.W[self.o["quadril"]].to_3x3().inverted() @ (P - q0)
        pb.keyframe_insert("location", frame=f)

    def _comp(self, l):
        a, b, c = (self.p(k + l) for k in ("coxa", "canela", "pe"))
        return (b - a).length, (c - b).length

    def _perna(self, l, h, t):
        a, b, c = (self.p(k + l) for k in ("coxa", "canela", "pe"))
        l1, l2 = self._comp(l)
        d = t - h
        D = min(max(d.length, abs(l1 - l2) + 1e-4), (l1 + l2) * .9995)
        u = d.normalized()
        lado = Vector((0, -1, 0)).cross(u)            # joelho sempre dobra para a frente
        lado = lado.normalized() if lado.length > 1e-5 else Vector((1, 0, 0))
        if lado.x < 0:
            lado.negate()
        alfa = math.acos(max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))))
        frente = max((Matrix.Rotation(s * alfa, 3, lado) @ u for s in (1, -1)), key=lambda v: -v.y)
        joelho = h + frente * l1
        fim = h + u * D
        r1 = _base(frente, lado) @ _base((b - a).normalized(), Vector((1, 0, 0))).transposed()
        r2 = _base((fim - joelho).normalized(), lado) @ _base((c - b).normalized(), Vector((1, 0, 0))).transposed()
        return r1, r2, (fim - t).length


def _base(d, lado):
    x = (lado - d * lado.dot(d)).normalized()
    return Matrix((x, d, x.cross(d))).transposed()


class Trajeto:
    """Avanco s(t) a partir de velocidades chaveadas [(frame, m/frame)], e apoios dos pes."""

    def __init__(self, vel, t0, t1):
        self.t0, self.sub = t0, 8
        n = int((t1 - t0) * self.sub) + 1
        self.s, acc = [], 0.0
        for i in range(n):
            t = t0 + i / self.sub
            v = vel[0][1]
            for (a, va), (b, vb) in zip(vel, vel[1:]):
                if t >= b:
                    v = vb
                elif t > a:
                    v = va + (vb - va) * smooth(a, b, t)
            self.s.append(acc)
            acc += v / self.sub
        self.apoios = {"L": [], "R": []}

    def __call__(self, t):
        x = max(0.0, min(len(self.s) - 1.001, (t - self.t0) * self.sub))
        i = int(x)
        return self.s[i] + (self.s[i + 1] - self.s[i]) * (x - i)

    def pisar(self, l, t0, t1, s=None, ini=16, fim=38):
        """Apoio de t0 a t1. Sem s, o pe fica sob o corpo no meio do apoio."""
        self.apoios[l].append((t0, t1, self((t0 + t1) / 2) if s is None else s, ini, fim))

    def pe(self, hum, l, t, alt, chute=0):
        """(x, y, z, angulo, em_apoio)"""
        x = hum.p("pe" + l).x
        ps = self.apoios[l]

        def apoiado(p, tt):
            t0, t1, s, ini, fim = p
            ang = ini * (1 - smooth(0, 4, tt - t0)) - fim * smooth(.5, 1, (tt - t0) / (t1 - t0))
            return hum.tornozelo(l, s, ang) + (ang,)
        for i, p in enumerate(ps):
            if p[0] <= t <= p[1]:
                return (x, *apoiado(p, t), True)
            if i + 1 < len(ps) and p[1] < t < ps[i + 1][0]:
                q = ps[i + 1]
                u = (t - p[1]) / (q[0] - p[1])
                e = u * u * (3 - 2 * u)
                (y0, z0, a0), (y1, z1, a1) = apoiado(p, p[1]), apoiado(q, q[0])
                ang = a0 + (a1 - a0) * e - chute * math.sin(math.pi * min(1, u * 1.5)) ** 2
                z = z0 + (z1 - z0) * e + alt * math.sin(math.pi * u) ** 1.2
                return x, y0 + (y1 - y0) * e, max(z, hum.folga(l, ang) + .004), ang, False
        raise ValueError(f"Sem apoio do pe {l} no frame {t}")
