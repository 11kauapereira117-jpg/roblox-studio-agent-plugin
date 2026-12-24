"""Acao "cena": pose por chaves em segundos, com maos e pes levados a um ponto (contato de verdade). Serve a pessoas e a guardioes.

atores[NOME] = {"em": [x, y], "giro": g, "acao": "cena",
  "quadril": [[t, [x, frente, altura]], ...], "bacia"/"tronco"/"cabeca": [[t, [inclina, tomba, vira]], ...] em graus,
  "mao": {"L": {"em": [[t, [x, y, z]], ...] no mundo ou "NOME:Osso:fracao", "desvio": [..], "gira": graus, "dobra": graus, "polo": [x, y, z]}},
  "pes": {"L": [[t, [x, frente, altura, angulo]], ...]}, "treme": graus, "respira": 1, "tique": 0}
Cada chave aceita um terceiro item: "seco" chega batendo, "solta" sai devagar e acelera, "reto" sem suavizar. frente > 0 avanca."""
import math

import bpy
from mathutils import Matrix, Vector

from . import acoes
from .cena_aprovacao import I3
from .movimento import rx, ry, rz

CURVA = {"seco": lambda u: 1 - (1 - u) ** 3, "solta": lambda u: u ** 2.4, "reto": lambda u: u, "": lambda u: u * u * (3 - 2 * u)}


def kv(v, t):
    """Vetor (ou numero) no segundo t."""
    if not isinstance(v, list) or not isinstance(v[0], list):
        return v
    if t <= v[0][0]:
        return v[0][1]
    for a, b in zip(v, v[1:]):
        if t < b[0]:
            u = CURVA[b[2] if len(b) > 2 else ""]((t - a[0]) / (b[0] - a[0]))
            return a[1] + (b[1] - a[1]) * u if isinstance(a[1], (int, float)) else [x + (y - x) * u for x, y in zip(a[1], b[1])]
    return v[-1][1]


def _gira(a, b):
    return a.rotation_difference(b).to_matrix()


def ponto(texto, elenco):
    """"SOMBRA:LeftLowerArm:.5" -> ponto entre a junta do osso e a do filho, no quadro atual."""
    n, osso, u = texto.split(":")
    r = elenco[n].rig
    pb = r.pose.bones[osso]
    return r.matrix_world @ pb.head.lerp(pb.tail, float(u))


def cena(h, f, u, t, e, est):
    loc, giro, esc = est["raiz"]
    inv = (Matrix.Translation(loc) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(esc, 4)).inverted()
    resp = math.sin(t * e.get("ritmo", 2.6) + est["fase"]) * e.get("respira", 1)
    tr = kv(e.get("treme", 0), t)
    q1, q2 = math.sin(t * 41 + est["fase"]), math.sin(t * 29 + 2 * est["fase"])
    tq = e.get("tique", 0) * max(0, math.sin(t * 7.3 + est["fase"])) ** 8 * math.sin(t * 60)      # trancos curtos: jeito que nao e de gente
    qd, bc, tc, cb = (kv(e.get(k, [0, 0, 0]), t) for k in ("quadril", "bacia", "tronco", "cabeca"))
    R = lambda v, a=0, b=0, c=0: rz(v[2] + c) @ ry(v[1] + b) @ rx(v[0] + a)
    gi, tro, cab = R(bc), R(tc, 1.1 * resp, tr * q2 * .5, tr * q1 * .5), R(cb, -.8 * resp + 9 * tq, tr * q1 + 14 * tq, tr * q2 * .6 + 10 * tq)
    ms, el = e.get("mao", {}), est.get("elenco", {})

    def bracos(P, giro_, tronco, cabeca):
        r = {}
        T0, Q0 = h.p("tronco"), h.p("quadril")
        W = giro_ @ tronco
        for l, s in (("L", 1), ("R", -1)):
            m = ms.get(l)
            if not m or t < m.get("de", -1):
                g = kv(e.get("solto" + l, [2 * resp, 5, 0]), t)          # braco solto: [frente, abre, cotovelo]
                r[l] = (rx(-g[0]) @ ry(-s * g[1]), rx(-12 - g[2]), rx(-4))
                continue
            a, c, k = h.p("braco" + l), h.p("antebraco" + l), h.p("mao" + l)
            om = P + giro_ @ (T0 - Q0) + W @ (a - T0)
            em = m["em"]
            if isinstance(em, str):
                bpy.context.scene.frame_set(f)
                al = ponto(em, el)
            else:
                al = Vector(kv(em, t))
            al = inv @ (al + Vector(kv(m.get("desvio", [0, 0, 0]), t))) if m.get("onde") != "corpo" else al
            l1, l2 = (c - a).length, (k - c).length
            d = al - om
            D = min(max(d.length, abs(l1 - l2) + .02), (l1 + l2) * .995)
            d.normalize()
            po = Vector(m.get("polo", [s * .7, .5, -.6]))
            po = (po - d * po.dot(d)).normalized()
            x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
            co = om + d * x + po * math.sqrt(max(0, l1 * l1 - x * x))
            fim = om + d * D
            r1 = _gira(c - a, co - om)
            r2 = _gira(r1 @ (k - c), fim - co) @ r1
            r2 = Matrix.Rotation(math.radians(s * kv(m.get("gira", 0), t)), 3, (fim - co).normalized()) @ r2
            r[l] = (W.inverted() @ r1, r1.inverted() @ r2, ry(-s * kv(m.get("dobra", 0), t)))
        return r
    pes = {}
    for l, s in (("L", 1), ("R", -1)):
        pd = [h.p("pe" + l).x * 1.15, .10 if l == "L" else -.10, 0, 0]
        x, s_, z, ang = kv(e.get("pes", {}).get(l, pd), t)
        y, z0 = h.tornozelo(l, s_, ang)
        pes[l] = (x, y, z + z0, ang, z < .02)
    h.aplicar(f, (qd[0], -qd[1], qd[2] - .012 - .004 * resp), gi, tro, cab, bracos, pes)
    return 0


acoes.CORPO["cena"] = cena
