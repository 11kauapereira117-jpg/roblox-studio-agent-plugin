"""Pessoas ESTILIZADAS do 3D (nem realistas, nem blocos): base CC0 `biblioteca/gente/base_estilo.npz`, rosto deformado por medidas, cabelo em mechas, roupa com volume.

ficha = dict(gente="estilo", sexo, forma={...}, pele, cabelo={...}, roupa=[...]). Mesmo esqueleto dos outros atores: toda acao serve."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import figurino, gente
from .adulto import AtorAdulto
from .pecas import cor, mat

CAB, CIMA, BAIXO = (27, 28, 29, 37, 44, 45, 46, 47, 48, 49), (260, 263), (262,)
MAO = (*range(272, 287), 359)
PE = (288, *range(316, 323))
OC, OR = np.array([.0455, -.0835, 1.6270]), .0375                     # centro e raio do olho esquerdo dele (+x)
PIVO, DOBRA = np.array([0, -.01, 1.545]), np.array([0, -.022, 1.578])  # base da cabeca; articulacao da mandibula
gs = lambda p, c, r: np.exp(-(((p - np.array(c)) / np.array(r)) ** 2).sum(1))
sm = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
Z = dict(jaw=0, smile=0, frown=0, stretch=0, upper=0, lower=0, funnel=0, wide=0, squint=0, blink=0, inn=0, out=0, down=0, sneer=0, puxa=0)
# jaw abre; inn/out/down: sobrancelha por dentro, por fora, franzida; puxa: um lado da boca mais alto
CARAS = {
    "neutro": dict(inn=.05, squint=.12), "sorriso": dict(smile=.8, squint=.45, out=.3, jaw=.10, upper=.5),
    "surpreso": dict(inn=.7, out=.8, wide=.7, jaw=.35, funnel=.4), "chocado": dict(inn=1, out=.75, wide=1, jaw=.75, stretch=.35, lower=.35, frown=.2),
    "medo": dict(inn=1.1, out=.15, wide=1, jaw=.42, stretch=.95, frown=.75, lower=.8, upper=.35), "grito": dict(inn=.45, down=.55, wide=.55, jaw=1.1, stretch=.25, upper=.8, lower=.6, sneer=.7),
    "bravo": dict(down=1, sneer=.8, squint=.35, frown=.6, upper=.6, jaw=.12), "esforco": dict(down=.95, inn=.25, sneer=1, squint=.55, stretch=.95, upper=1, lower=1, jaw=.16, puxa=.5),
    "triste": dict(inn=1, frown=.9, squint=.3, blink=.15), "desconfiado": dict(down=.5, squint=.6, frown=.3, puxa=.4), "falando": dict(jaw=.22, inn=.2), "vidrado": dict(wide=.9, smile=.45),
}
CARAS |= {"tedio": CARAS["neutro"], "sarcasmo": CARAS["desconfiado"], "risada": CARAS["sorriso"] | {"jaw": .5}, "indignado": CARAS["bravo"], "cansado": CARAS["triste"], "vergonha": CARAS["triste"], "genial": CARAS["surpreso"]}
_base = {}


def base(s):
    if s not in _base:
        z = np.load(gente.PASTA + "/base_estilo.npz")
        b = _base[s] = {k[2:]: z[k] for k in z.files if k.startswith(s + "_")}
        b["v"] = b["v"].astype(float)
        if s == "f":                                                   # mesma malha, outra altura: o rosto trabalha nas medidas do masculino
            b["v"] = b["v"] * [1, 1, 1] + 0
        b["F"] = b["li"].reshape(-1, 4) if (b["tot"] == 4).all() else None
        if b["F"] is None:
            ini = np.cumsum(b["tot"]) - b["tot"].astype(int)
            b["F"] = np.stack([b["li"][ini + np.minimum(k, b["tot"] - 1)] for k in range(4)], 1)
            b["UV"] = np.stack([b["uv"][ini + np.minimum(k, b["tot"] - 1)] for k in range(4)], 1)
        else:
            b["UV"] = b["uv"].reshape(-1, 4, 2)
        F = b["F"]
        a = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
        a = a[a[:, 0] != a[:, 1]]
        b["ar"] = np.unique(np.sort(a, 1), axis=0)
        z = np.load(gente.PASTA + "/base_estilo.npz")
        dt = z["dentes_tot"].astype(int)
        di = np.cumsum(dt) - dt
        b["dentes"] = (z["dentes_v"].astype(float), [z["dentes_li"][i:i + n] for i, n in zip(di, dt)], z["dentes_set"])
    return _base[s]


def alisar(x, ar, n, k=.5, fixo=None):
    x = x.astype(float).copy()
    g = np.maximum(np.bincount(ar.ravel(), minlength=len(x)), 1)
    x0 = x.copy()
    for _ in range(n):
        s = np.zeros_like(x)
        np.add.at(s, ar[:, 0], x[ar[:, 1]])
        np.add.at(s, ar[:, 1], x[ar[:, 0]])
        x += k * ((s.T / g).T - x)
        if fixo is not None:
            x[fixo] = x0[fixo]
    return x


def normais(v, F):
    n = np.zeros_like(v)
    fn = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]])
    for k in range(4):
        np.add.at(n, F[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def tubo(pts, raio, lados=8, achata=(1, 1), cima=None):
    """Tubo por pontos com raio por ponto; achata: largura e altura da secao. Devolve (v, faces)."""
    P, r = np.array(pts, float), np.broadcast_to(raio, len(pts))
    t = np.gradient(P, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    V, Q = [], []
    up = np.array(cima if cima is not None else (0, 0, 1.0))
    for i in range(len(P)):
        c = up if np.ndim(up) == 1 else up[i]
        x = np.cross(t[i], c)
        x = x / max(np.linalg.norm(x), 1e-6) if np.linalg.norm(x) > 1e-3 else np.array([1.0, 0, 0])
        y = np.cross(x, t[i])
        for k in range(lados):
            a = 2 * math.pi * k / lados
            V.append(P[i] + r[i] * (achata[0] * math.cos(a) * x + achata[1] * math.sin(a) * y))
    n = lados
    for i in range(len(P) - 1):
        for k in range(n):
            Q.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    Q += [tuple(range(n))[::-1], tuple((len(P) - 1) * n + k for k in range(n))]
    return np.array(V), Q


def esfera(c, r, olhar, aneis):
    """Esfera com o polo no olhar; aneis em graus. Devolve v, faces e o anel de cada face."""
    d = np.array(olhar, float) / np.linalg.norm(olhar)
    x = np.cross(d, (0, 0, 1.0))
    x /= np.linalg.norm(x)
    y, n = np.cross(x, d), 32
    V, Q, A = [c + r * d], [], []
    for a in aneis:
        a = math.radians(a)
        V += [c + r * (math.cos(a) * d + math.sin(a) * (math.cos(2 * math.pi * k / n) * x + math.sin(2 * math.pi * k / n) * y)) for k in range(n)]
    for k in range(n):
        Q.append((0, 1 + k, 1 + (k + 1) % n)), A.append(0)
    for i in range(len(aneis) - 1):
        for k in range(n):
            Q.append((1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n)), A.append(i + 1)
    return np.array(V), Q, A


class CorpoE:
    posar, ponto = figurino.Personagem.posar, figurino.Personagem.ponto

    def __init__(self, cfg, nome):
        self.cfg, self.nome, self.gordo = cfg, nome, 1.0
        self.f = dict(cabeca=1.12, olho=1.0, nariz=1.0, queixo=1.0, largura=1.0, altura=1.0, mao=1.08, pe=1.05, membro=1.0, ombro=1.0, barriga=0, exagero=1.0, contorno=0) | cfg.get("forma", {})
        b = self.b = base(cfg.get("sexo", "m"))
        self.v0, self.F, self.set = b["v"], b["F"], b["set"]
        if self.f.get("simples"):                                      # rosto limpo: apaga musculo e ruga, guarda labio, palpebra e orelha
            k = np.isin(np.arange(len(self.v0)), np.unique(self.F[np.isin(self.set, (28, 37, 47, 48, 49, 29))]))
            self.v0 = alisar(self.v0, b["ar"], self.f["simples"], .5, np.flatnonzero(k | (self.v0[:, 2] < 1.45)))
        n = len(self.v0)
        dono = np.zeros((n, len(gente_ossos)), float)
        x = self.v0[:, 0]
        for k, F in zip(self.set, self.F):
            for q in F:
                L = "Left" if x[q] >= 0 else "Right"
                o = "Head" if k in CAB else "UpperTorso" if k in (6, 259) else "LowerTorso" if k == 258 else L + ("UpperArm" if k in CIMA else "LowerArm" if k in BAIXO else "Hand" if k in MAO else "UpperLeg" if k == 256 else "LowerLeg" if k == 257 else "Foot")
                dono[q, gente_ossos.index(o)] += 1
        dono /= dono.sum(1, keepdims=True)
        cab = np.unique(self.F[np.isin(self.set, CAB)])
        mao = np.unique(self.F[np.isin(self.set, MAO)])
        self.w = alisar(dono, b["ar"], 14, .5)
        self.w[cab] = 0
        self.w[cab, 2] = 1
        self.w[self.w < .03] = 0
        self.w /= self.w.sum(1, keepdims=True)
        # --- proporcoes do corpo, em repouso, bracos caidos
        f, v = self.f, self.v0.copy()
        J = {"LowerTorso": (0, .0, .95), "UpperTorso": (0, .0, 1.06), "Head": (0, -.005, 1.50)}
        for s, L in ((1, "Left"), (-1, "Right")):
            J |= {L + "UpperArm": (s * .178, .022, 1.375), L + "LowerArm": (s * .308, .035, 1.150), L + "Hand": (s * .408, -.012, .925), L + "UpperLeg": (s * .080, 0, .93), L + "LowerLeg": (s * .098, -.008, .49), L + "Foot": (s * .118, .028, .085)}
        J = {k: np.array(q, float) for k, q in J.items()}
        W = lambda *o: self.w[:, [gente_ossos.index(q) for q in o]].sum(1)
        tor = W("LowerTorso", "UpperTorso")
        v[:, 0] *= 1 + (f["ombro"] - 1) * sm(v[:, 2], 1.1, 1.38) * W("UpperTorso")
        v[:, 1] -= f["barriga"] * gs(v, (0, -.10, 1.10), (.14, .09, .12)) * tor
        v[:, 0] += np.sign(v[:, 0]) * f["barriga"] * .45 * gs(v, (0, 0, 1.10), (.4, .3, .10)) * tor
        for s, L in ((1, "Left"), (-1, "Right")):
            for o, q in (("UpperArm", "LowerArm"), ("LowerArm", "Hand"), ("UpperLeg", "LowerLeg"), ("LowerLeg", "Foot")):
                a, e = J[L + o], J[L + q] - J[L + o]
                u = ((v - a) @ e) / (e @ e)
                eixo = a + u[:, None] * e
                v += (v - eixo) * ((f["membro"] - 1) * W(L + o))[:, None]
            v += (v - J[L + "Hand"]) * ((f["mao"] - 1) * W(L + "Hand"))[:, None]
            v += (v - J[L + "Foot"] * [1, 1, 0]) * ((f["pe"] - 1) * W(L + "Foot"))[:, None] * [1, 1, .6]
            a = math.radians(20) * s
            R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]).T      # desce o braco
            c, k = J[L + "UpperArm"].copy(), W(L + "UpperArm", L + "LowerArm", L + "Hand")[:, None]
            v += ((v - c) @ R.T + c - v) * k
            for o in ("LowerArm", "Hand"):
                J[L + o] = R @ (J[L + o] - c) + c
        self.v, self.J = v, J
        self.f_cab = np.isin(self.set, CAB)
        # --- mandibula: quanto cada ponto do rosto desce com ela
        g = lambda *k: np.unique(self.F[np.isin(self.set, k)])
        cima, baixo = np.intersect1d(g(44), g(47)), np.intersect1d(g(46), g(48))
        canto = np.intersect1d(cima, baixo)
        self.lc, self.lb = np.setdiff1d(cima, canto), np.setdiff1d(baixo, canto)
        w = np.zeros(n)
        w[g(46, 48)] = 1
        w[np.setdiff1d(g(44, 47), g(46, 48))] = 0
        w[canto], w[self.lc], w[self.lb] = .5, 0, 1
        self.mand = alisar(w, b["ar"], 16, .5, np.concatenate([canto, self.lc, self.lb, g(6)]))
        self.palp = np.intersect1d(g(28), g(37))
        self.col = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(self.col)
        self._rig()
        self.pele = self._pintar()
        self.mechas = self._cabelo()
        self._vestir()

    def _rig(self):
        arm = bpy.data.armatures.new(self.nome + "_Rig")
        self.rig = bpy.data.objects.new(self.nome + "_Rig", arm)
        self.col.objects.link(self.rig)
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        prox = {"UpperArm": "LowerArm", "LowerArm": "Hand", "UpperLeg": "LowerLeg", "LowerLeg": "Foot"}
        for o in gente_ossos:
            q = arm.edit_bones.new(o)
            q.head = self.J[o]
            f = next((o.replace(a, c) for a, c in prox.items() if a in o), None)
            q.tail = self.J[f] if f else Vector(self.J[o]) + Vector((0, 0, .15 if "Torso" in o or o == "Head" else -.08))
            q.align_roll((0, -1, 0))
        for o in gente_ossos[1:]:
            arm.edit_bones[o].parent = arm.edit_bones["LowerTorso" if o == "UpperTorso" or "UpperLeg" in o else "UpperTorso" if o == "Head" or "UpperArm" in o else o.replace("LowerArm", "UpperArm").replace("Hand", "LowerArm").replace("LowerLeg", "UpperLeg").replace("Foot", "LowerLeg")]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rig.rotation_mode = 'XYZ'
        self.B = {b.name: b.matrix_local.to_3x3() for b in arm.bones}

    # ---- malhas
    def objeto(self, nome, partes, preso=True):
        """partes: (v, faces, material ou lista de (material, indice por face), uv por canto ou None, pesos ou osso)."""
        V, Q, M, I, UV, W, k = [], [], [], [], [], [], 0
        for v, F, m, uv, w in partes:
            ms, ix = m if isinstance(m, tuple) else ([m], [0] * len(F))
            for q in ms:
                if q not in M:
                    M.append(q)
            for i, q in enumerate(F):
                q = [int(a) for a in dict.fromkeys(int(a) for a in q)]
                Q.append([a + k for a in q])
                I.append(M.index(ms[ix[i]]))
                UV += [(0, 0)] * len(q) if uv is None else [tuple(uv[i][j]) for j in range(len(q))]
            V.append(np.asarray(v, float))
            if preso:
                W.append(np.eye(len(gente_ossos))[[gente_ossos.index(w)] * len(v)] if isinstance(w, str) else w)
            k += len(v)
        V = np.concatenate(V)
        me = bpy.data.meshes.new(nome)
        me.from_pydata(V.tolist(), [], Q)
        for m in M:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", I)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(UV, np.float32).ravel())
        me.shade_smooth()
        o = bpy.data.objects.new(nome, me)
        self.col.objects.link(o)
        if self.f["contorno"]:
            contornar(o, self.f["contorno"])
            W = W + W
        if preso:
            W = np.concatenate(W)
            for i, q in enumerate(gente_ossos):
                g = o.vertex_groups.new(name=q)
                for j in np.flatnonzero(W[:, i] > .01):
                    g.add([int(j)], float(W[j, i]), 'REPLACE')
            o.parent = self.rig
            o.modifiers.new("Rig", 'ARMATURE').object = self.rig
        return o

    # ---- pele pintada a mao (por codigo): corado, sombras, barba
    def _pintar(self):
        c, v = self.cfg, self.v0
        p = np.array(cor(c.get("pele", "E3A98A"))[:3])
        C = np.repeat(p[None], len(v), 0)
        mis = lambda hx, k: C.__iadd__((np.array(cor(hx)[:3]) - C) * np.clip(k, 0, 1)[:, None])
        a = np.abs(v) * [1, 0, 0] + v * [0, 1, 1]
        fr = c.get("corado", .55)
        mis(c.get("rubor", "C2543F"), fr * (.55 * gs(a, (.055, -.125, 1.583), (.026, .05, .020)) + .75 * gs(a, (0, -.17, 1.588), (.020, .03, .016)) + .6 * sm(a[:, 0], .098, .115) * (v[:, 2] > 1.5)))
        mis(c.get("rubor", "C2543F"), fr * .5 * np.isin(np.arange(len(v)), np.unique(self.F[np.isin(self.set, MAO)])) * .6)
        mis("6B3A34", .42 * gs(a, (.046, -.115, 1.627), (.036, .04, .026)))                    # orbita
        mis(c.get("labio", "A9544A"), .75 * gs(a, (0, -.15, 1.5385), (.030, .05, .0085)))
        if c.get("barba"):
            k = self.mand * .8 + gs(a, (0, -.15, 1.553), (.034, .05, .008))
            mis(c["barba"], np.clip(k, 0, 1) * .55 * (1 - gs(a, (0, -.15, 1.5385), (.026, .05, .007))) * (v[:, 2] > 1.46))
        mis("7A3B33", .22 * sm(-v[:, 2], -1.50, -1.44) * (v[:, 2] > 1.38))                    # sombra sob o queixo
        T, H, Wd = 768, 2, 3
        im = np.zeros((H * T, Wd * T, 3), np.float32) + p
        t = np.floor(self.b["UV"].mean(1)[:, 0]).astype(int)
        uv = self.b["UV"].copy()
        uv[..., 0] = (uv[..., 0] - t[:, None] + (t % 3)[:, None]) / 3
        uv[..., 1] = (uv[..., 1] + (t // 3)[:, None]) / 2
        self.uv = uv
        usa = np.isin(self.set, (*CAB, *MAO, 6, 262, 263, 260, 259))
        for F, U in zip(self.F[usa], uv[usa] * [Wd * T, H * T]):
            for q in ((0, 1, 2), (0, 2, 3)):
                A, K = U[list(q)], C[F[list(q)]]
                x0, y0, x1, y1 = *np.floor(A.min(0) - 1.5).astype(int), *np.ceil(A.max(0) + 1.5).astype(int)
                x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, Wd * T), min(y1, H * T)
                d = (A[1, 0] - A[0, 0]) * (A[2, 1] - A[0, 1]) - (A[2, 0] - A[0, 0]) * (A[1, 1] - A[0, 1])
                if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
                b1 = ((X - A[0, 0]) * (A[2, 1] - A[0, 1]) - (A[2, 0] - A[0, 0]) * (Y - A[0, 1])) / d
                b2 = ((A[1, 0] - A[0, 0]) * (Y - A[0, 1]) - (X - A[0, 0]) * (A[1, 1] - A[0, 1])) / d
                e = 1.6 / max(2, math.sqrt(abs(d)))
                s = (b1 > -e) & (b2 > -e) & (b1 + b2 < 1 + e)
                im[y0:y1, x0:x1][s] = K[0] + b1[s][:, None] * (K[1] - K[0]) + b2[s][:, None] * (K[2] - K[0])
        r = np.random.default_rng(5)
        g = r.random((H * T // 6, Wd * T // 6))
        im *= (1 + .035 * (np.kron(g, np.ones((6, 6))) - .5))[..., None]                       # poro largo, de tinta
        s = np.where(im <= .0031308, im * 12.92, 1.055 * np.clip(im, 1e-6, 1) ** (1 / 2.4) - .055)
        img = bpy.data.images.new(self.nome + "_pele", Wd * T, H * T)
        img.pixels.foreach_set(np.concatenate([s, np.ones((*s.shape[:2], 1))], 2).astype(np.float32).ravel())
        img.pack()
        return imagem(f"pele_{self.nome}", img, .55)

    # ---- forma do rosto: vale para pele, olhos, dentes, cabelo
    def molde(self, p):
        f, p = self.f, np.array(p, float)
        a = np.sign(p[:, 0])
        q = (1 - sm(p[:, 2], 1.50, 1.60)) * sm(-p[:, 1], -.03, .05)
        p[:, 0] *= 1 + (f["queixo"] - 1) * q
        p[:, 2] -= (f.get("longo", 1) - 1) * .06 * q
        for s in (1, -1):
            c = OC * [s, 1, 1]
            k = (f["olho"] - 1) * np.exp(-(np.linalg.norm((p - c) * [1, .7, 1], axis=1) / .058) ** 4)
            p += (p - c) * k[:, None] * [1, .75, 1]
        c = np.array([0, -.135, 1.592])
        p += (p - c) * ((f["nariz"] - 1) * gs(p, (0, -.16, 1.590), (.030, .035, .026)))[:, None]
        p[:, 1] -= f.get("adunco", 0) * gs(p, (0, -.15, 1.612), (.014, .03, .016))
        p = PIVO + (p - PIVO) * f["cabeca"] * [f["largura"], 1, f["altura"]]
        return p + (self.J["Head"] - PIVO) * 0

    def deformar(self, nome, piscar=0, boca=0, olhar=0, alto=0):
        e = Z | CARAS[nome]
        g = self.f["exagero"]
        e = {k: x * (g if k not in ("blink",) else 1) for k, x in e.items()}
        if boca:
            e["jaw"], e["funnel"] = max(e["jaw"], .6 * boca), e["funnel"] + .3 * boca
        e["blink"] = max(e["blink"], piscar)
        p = self.v0.copy()
        ax, s = np.abs(p[:, 0]), np.sign(p[:, 0]) + (p[:, 0] == 0)
        a = p * [0, 1, 1]
        a[:, 0] = ax
        fr = sm(-p[:, 1], .03, .09)
        # testa, bochecha, nariz
        p[:, 2] += fr * (.020 * e["inn"] * gs(a, (.020, -.12, 1.682), (.028, .06, .030)) + .015 * e["out"] * gs(a, (.068, -.09, 1.680), (.028, .07, .028)) - .013 * e["down"] * gs(a, (.022, -.12, 1.668), (.032, .06, .022)))
        p[:, 0] -= s * .006 * e["down"] * gs(a, (.022, -.12, 1.668), (.026, .06, .022))
        p[:, 1] -= .006 * e["down"] * gs(a, (.016, -.12, 1.668), (.022, .06, .016))
        k = e["squint"] * .010 + e["smile"] * .009 + e["sneer"] * .005
        p[:, 2] += k * gs(a, (.054, -.11, 1.590), (.030, .06, .022))
        p[:, 1] -= .8 * k * gs(a, (.054, -.11, 1.588), (.028, .06, .020))
        p[:, 2] += .008 * e["sneer"] * gs(a, (.022, -.14, 1.585), (.018, .04, .018))
        # labios
        lab_c, lab_b = (1 - self.mand) * gs(a, (0, -.14, 1.545), (.040, .05, .016)), self.mand * gs(a, (0, -.14, 1.531), (.040, .05, .016))
        meio = 1 - .45 * sm(ax, .012, .034)
        p[:, 2] += (.014 * e["upper"] * meio) * lab_c - (.013 * e["lower"] * meio) * lab_b
        p[:, 1] -= .004 * (e["upper"] * lab_c + e["lower"] * lab_b)
        ct = gs(a, (.033, -.13, 1.5385), (.021, .06, .017))
        p[:, 0] += s * ct * (.016 * e["stretch"] + .013 * e["smile"] - .012 * e["funnel"])
        p[:, 2] += ct * (.018 * e["smile"] - .015 * e["frown"] - .004 * e["stretch"]) + ct * .010 * e["puxa"] * (s > 0)
        p[:, 1] += ct * (.008 * e["stretch"] + .008 * e["smile"] - .008 * e["funnel"])
        # mandibula
        t = math.radians(25) * e["jaw"]
        d = p - DOBRA
        r = np.stack([d[:, 0], d[:, 1] * math.cos(t) - d[:, 2] * math.sin(t), d[:, 1] * math.sin(t) + d[:, 2] * math.cos(t)], 1)
        self.gira = t
        r[:, 2] -= .010 * e["jaw"]
        p += (r - d) * self.mand[:, None]
        # palpebras: giram em volta do olho
        for q in (1, -1):
            c = OC * [q, 1, 1]
            d = p - c
            n = np.linalg.norm(d, axis=1)
            k = np.exp(-(np.maximum(n - OR * 1.02, 0) / .009) ** 2) * sm(-d[:, 1], -.004, .010) * (np.abs(d[:, 0]) < .05)
            alt = d[:, 2] / OR
            g_ = k * (sm(alt, -.05, .35) * (.62 * e["blink"] + .10 * e["squint"] + .12 * e["down"] - .20 * e["wide"]) - sm(-alt, .05, .40) * (.24 * e["blink"] + .20 * e["squint"] - .10 * e["wide"]))
            g_ *= 1 - .75 * sm(np.abs(d[:, 0]), .018, .034)
            y, z = d[:, 1] * np.cos(g_) - d[:, 2] * np.sin(g_), d[:, 1] * np.sin(g_) + d[:, 2] * np.cos(g_)
            p[:, 1], p[:, 2] = c[1] + y, c[2] + z
        return p, e

    def cabeca(self, nome, **k):
        """Todas as partes do rosto numa expressao."""
        p, e = self.deformar(nome, **k)
        olhar, alto = k.get("olhar", 0), k.get("alto", 0)
        c, P = self.cfg, []
        F = self.F[self.f_cab]
        us, inv = np.unique(F, return_inverse=True)
        inv = inv.reshape(F.shape)
        dentro = np.isin(self.set[self.f_cab], (47, 48, 49))
        boca = mat("liso", "4A1518", .5)
        P.append((self.molde(p[us]), inv, ([self.pele, boca], dentro.astype(int)), self.uv[self.f_cab], "Head"))
        arv = BVHTree.FromPolygons([Vector(q) for q in p], [tuple(int(a) for a in dict.fromkeys(q)) for q in F])
        # olhos
        for s in (1, -1):
            ce = OC * [s, 1, 1]
            d = (np.sin(np.clip(olhar * 8, -1, 1) * .5) - s * .05, -1, alto)
            ir = c.get("iris_tam", 25) * (1 - .18 * max(0, e["wide"]))
            v, q, a = esfera(ce, OR, d, (ir * .44, ir * .86, ir, 40, 60, 80, 100, 125, 150))
            v[:, 1] += .016 * sm(s * (v[:, 0] - ce[0]), .024, .036)
            P.append((self.molde(v), q, ([mat("liso", "08080A", .15), mat("liso", c.get("iris", "5B3A22"), .2), mat("liso", "1B120D", .3), mat("liso", c.get("branco", "F1ECE4"), .22)], [min(i, 3) for i in a]), None, "Head"))
            b = ce + (OR + .0009) * np.array([.17, -.93, .26]) / np.linalg.norm([.17, -.93, .26])
            v, q, _ = esfera(b, .0036, (0, -1, 0), (30, 60, 90, 130))
            P.append((self.molde(v), q, mat("luz", "FFFFFF", forca=2.2), None, "Head"))
            # cilio: linha escura na palpebra de cima
            r = self.palp[self.v0[self.palp][:, 0] * s > 0]
            r = r[self.v0[r][:, 2] > OC[2] + .002]
            r = r[np.argsort(self.v0[r][:, 0])]
            L = p[r][::2] + [0, -.0014, .0002]
            v, q = tubo(L, .0021 * np.sin(np.linspace(.35, math.pi - .35, len(L))) + .0004, 6)
            P.append((self.molde(v), q, mat("liso", c.get("cilio", "1D1210"), .8), None, "Head"))
            # sobrancelha: volume que acompanha a testa
            gr, S = c.get("sobrancelha", {}).get("grossa", 1), []
            for u in np.linspace(0, 1, 9):
                x = .013 + .068 * u
                z = 1.664 + .011 * math.sin(math.pi * min(1, u * 1.15)) - .007 * u ** 2 + .026 * e["inn"] * (1 - u) ** 1.6 + .017 * e["out"] * u - .017 * e["down"] * (1 - u) ** 1.2 + .004 * e["down"] * u - .002 * e["squint"]
                x -= .005 * e["down"] * (1 - u)
                h = arv.ray_cast(Vector((s * x, -.4, z)), Vector((0, 1, 0)))[0]
                S.append(np.array(h) + [0, -.0028, 0] if h else np.array([s * x, -.10, z]))
            v, q = tubo(S, .0078 * gr * np.array([.62, .92, 1, .98, .9, .78, .6, .4, .12]), 8, (1, .55), cima=(0, -1, .1))
            P.append((self.molde(v), q, mat("liso", c.get("sobrancelha", {}).get("cor", "2A1A12"), .9), None, "Head"))
        # dentes e lingua
        v, q, st = self.b["dentes"]
        v = (v - [0, -.05, .0355]) * [.80, .80, .80] + [0, -.128, 1.5395]
        bx = np.zeros(len(v), bool)
        for a, k_ in zip(q, st):
            if 337 <= k_ <= 352 or k_ >= 355:
                bx[a] = True
        d = v - DOBRA
        t = self.gira
        r = np.stack([d[:, 0], d[:, 1] * math.cos(t) - d[:, 2] * math.sin(t), d[:, 1] * math.sin(t) + d[:, 2] * math.cos(t)], 1) + DOBRA - [0, 0, .010 * e["jaw"]]
        v = np.where(bx[:, None], r, v)
        P.append((self.molde(v), q, ([mat("liso", "F0E9DA", .25), mat("liso", "9C4447", .4), mat("liso", "B5524F", .45)], [2 if k_ in (351, 352) else 1 if k_ >= 353 else 0 for k_ in st]), None, "Head"))
        P += self.mechas
        for x in c.get("rosto_extra", ()):
            P += getattr(self, "_" + x)(p, arv)
        return P

    def _oculos(self, p, arv):
        m, P = mat("metal", self.cfg.get("aro", "2B2622"), .35), []
        for s in (1, -1):
            c = np.array([s * .047, -.139, 1.622])
            v, q = tubo([c + .037 * np.array([math.cos(a), .16 * s * math.cos(a), .92 * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 29)], .0026, 6)
            P.append((self.molde(v), q, m, None, "Head"))
            v, q = tubo([(s * .083, -.134, 1.628), (s * .104, -.10, 1.630), (s * .113, -.02, 1.628), (s * .112, .015, 1.615)], .0024, 6)
            P.append((self.molde(v), q, m, None, "Head"))
        v, q = tubo([(-.012, -.143, 1.628), (0, -.150, 1.633), (.012, -.143, 1.628)], .0026, 6)
        return P + [(self.molde(v), q, m, None, "Head")]

    # ---- cabelo
    def _cabelo(self):
        h = self.cfg.get("cabelo", {})
        est, r = h.get("corte", "bagunca"), random.Random(h.get("semente", 4))
        m1, m2 = mat("liso", h.get("cor", "2B1A13"), .62), mat("liso", h.get("cor2", h.get("cor", "3A251A")), .60)
        F = self.F[np.isin(self.set, (44,))]
        v, N = self.v0, normais(self.v0, self.F)
        ax, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
        frente = dict(bagunca=1.722, social=1.738)[est]
        linha = np.where(y < -.05, frente - .30 * np.maximum(0, ax - .055), np.where(y < .015, 1.672, 1.672 - 1.15 * np.minimum(.085, y - .015)))
        tem = z > linha
        cal = F[tem[F].all(1)]
        us, inv = np.unique(cal, return_inverse=True)
        P = [(self.molde(v[us] + N[us] * .0045), inv.reshape(cal.shape), m1, None, "Head")]
        pts = [i for i in us]
        r.shuffle(pts)
        esc, usados = [], []
        dist = h.get("passo", .021)
        for i in pts:
            if all(np.linalg.norm(v[i] - v[j]) > dist for j in usados):
                usados.append(i)
        for i in usados:
            p, n = v[i], N[i]
            u = r.random()
            topo, fr = sm(np.array([p[2]]), 1.70, 1.78)[0], sm(np.array([-p[1]]), .02, .10)[0]
            if est == "bagunca":                                       # franja para um lado, topo alto e revolto
                alvo = np.array([.55 + .5 * r.uniform(-1, 1), -.55 * fr + .35 * (1 - fr), .35 * topo - .75 * (1 - topo)])
                L, w = h.get("tam", 1) * (.060 + .034 * topo + .026 * fr) * r.uniform(.8, 1.25), r.uniform(.0125, .0190)
                alto = lambda t: (.006 + (.016 + .024 * topo) * math.sin(math.pi * min(1, t * .8 + .1))) * h.get("volume", 1)
            else:                                                       # penteado para tras, com risca
                alvo = np.array([.35 * (1 if p[0] > -.045 else -1) * fr, 1, -.25 - 1.6 * (p[1] > .05) - .5 * (1 - topo)])
                L, w = (.085 + .02 * topo) * r.uniform(.85, 1.15), r.uniform(.0095, .0135)
                alto = lambda t: (.004 + .020 * topo * fr * (1 - t) * h.get("volume", 1) + .006 * math.sin(math.pi * t))
            c, pt, no = p.copy(), [], []
            for t in np.linspace(0, 1, 8):
                j = int(np.argmin(((v[us] - c) ** 2).sum(1)))
                q = N[us[j]]
                d = alvo - q * (alvo @ q) * (1 - .35 * t * (est == "bagunca"))
                d /= max(np.linalg.norm(d), 1e-6)
                pt.append(c + q * alto(t)), no.append(q)
                c = c + d * L / 7
                g_ = v[us[int(np.argmin(((v[us] - c) ** 2).sum(1)))]]
                k = (c - g_) @ q
                c = c - q * min(0, k - .001) - q * max(0, k) * (.8 if est == "social" else .3)
            q, f = tubo(pt, w * h.get("grossura", 1) * np.array([.7, 1, 1.06, 1.04, .92, .72, .44, .07]), 7, (1, .60), cima=np.array(no))
            cinza = est == "social" and p[2] < 1.70 and ax[i] > .07
            P.append((self.molde(q), f, m2 if (u < h.get("mistura", .22) or cinza) else m1, None, "Head"))
        return P

    # ---- roupa
    def pano(self, faces, folga, m, dobra=.004, lisa=6, barra=.012, borda=14):
        """Casca com volume sobre o corpo: alisa a anatomia, afasta, cria dobras e fecha a borda com espessura."""
        F = self.F[faces]
        us, inv = np.unique(F, return_inverse=True)
        Q = inv.reshape(F.shape)
        x = alisar(self.v, self.b["ar"], lisa)
        N = normais(x, self.F)
        p, n, w = x[us], N[us], self.w[us]
        am = w[:, [i for i, o in enumerate(gente_ossos) if "Arm" in o or "Leg" in o]].sum(1)
        s = lambda k, f, h=0: np.sin(p @ np.array(k, float) * f + h)
        ruga = s((.4, .5, 1), 62) * s((1, -.6, .3), 26, 1) + .7 * s((-.5, .4, 1), 95, 2) * s((.7, .9, -.2), 33)
        junta = np.zeros(len(p))
        for o, j in self.J.items():
            if any(k in o for k in ("LowerArm", "LowerLeg", "Hand", "UpperLeg", "Foot")):
                junta += np.exp(-(np.linalg.norm(p - j, axis=1) / .085) ** 2)
        p = p + n * (folga * (1 + .25 * am) + dobra * ruga * (.45 + 1.1 * np.clip(junta, 0, 1)))[:, None]
        ar = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
        ar = ar[ar[:, 0] != ar[:, 1]]
        k = np.sort(ar, 1)
        _, i, c = np.unique(k, axis=0, return_index=True, return_counts=True)
        bd = ar[i[c == 1]]
        ub = np.unique(bd)
        for _ in range(borda):                                         # a malha corta em degraus: a borda vira curva
            so, cn = np.zeros_like(p), np.bincount(bd.ravel(), minlength=len(p))
            np.add.at(so, bd[:, 0], p[bd[:, 1]]), np.add.at(so, bd[:, 1], p[bd[:, 0]])
            p[ub] += .5 * (so[ub] / cn[ub][:, None] - p[ub])
        bn = {int(a): len(p) + j for j, a in enumerate(ub)}
        p2 = p[ub] - n[ub] * barra
        V = np.concatenate([p, p2])
        Q = [tuple(q) for q in Q] + [(int(b), int(a), bn[int(a)], bn[int(b)]) for a, b in bd]
        return V, Q, m, None, np.concatenate([w, w[ub]])

    def _vestir(self):
        v, F, st = self.v, self.F, self.set
        c0 = self.v0[F].mean(1)
        ax = np.abs(c0[:, 0])
        frente = c0[:, 1] < -.02
        cob, P = np.zeros(len(F), bool), []
        tor, br, an = np.isin(st, (258, 259)), np.isin(st, CIMA), st == 262
        for r in self.cfg["roupa"]:
            t, k = r["tipo"], {a: b for a, b in r.items() if a in ("folga", "dobra", "lisa", "barra")}
            if t == "camisa":
                s = (tor & (c0[:, 2] > r.get("ate", .93)) & (c0[:, 2] < 1.436 + .25 * np.maximum(0, .06 - ax) * 0)) | (br if r.get("manga", 1) else np.zeros(len(F), bool)) | (an & (c0[:, 2] > r["punho"]) if "punho" in r else False)
                if r.get("aberta"):
                    s &= ~(frente & (ax < r["aberta"] * (1 + r.get("lapela", 0) * sm(c0[:, 2], 1.15, 1.42))) & tor)
                P.append(self.pano(s, k.pop("folga", .014), mat(r.get("tec", "tecido"), r["cor"], .85), **k))
                cob |= s
            elif t == "calca":
                s = np.isin(st, (256, 257)) | ((st == 258) & (c0[:, 2] < 1.0)) | ((st == 288) & (c0[:, 2] > .085))
                P.append(self.pano(s, k.pop("folga", .016), mat(r.get("tec", "jeans"), r["cor"], .85), **k))
                cob |= s
            elif t == "tenis":
                s = np.isin(st, PE)
                for g, L in ((1, "Left"), (-1, "Right")):
                    f_pe = self.f["pe"]
                    h = self.J[L + "Foot"]
                    d = np.array([g * .20, -.98, 0])
                    w = np.eye(len(gente_ossos))[[gente_ossos.index(L + "Foot")]]
                    def sec(us, larg, alt, z0, m, n=18):
                        V, Q = [], []
                        for u, l, a_ in zip(us, larg, alt):
                            c = np.array([h[0], h[1], 0]) + d * u * f_pe
                            for k in range(n):
                                x = 2 * math.pi * k / n
                                cx, sx = math.cos(x), math.sin(x)
                                V.append(c + np.array([d[1], -d[0], 0]) * l * f_pe * np.sign(cx) * abs(cx) ** .8 + [0, 0, z0 + a_ * f_pe * (.5 + .5 * np.sign(sx) * abs(sx) ** .75)])
                        for i in range(len(us) - 1):
                            Q += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
                        Q += [tuple(range(n))[::-1], tuple((len(us) - 1) * n + k for k in range(n))]
                        V = np.array(V)
                        P.append((V, Q, m, None, np.repeat(w, len(V), 0)))
                    us = [-.062, -.055, -.02, .02, .07, .12, .165, .195, .208]
                    sec(us, [.018, .036, .043, .043, .044, .049, .046, .032, .012], [.075, .115, .125, .115, .092, .074, .062, .048, .034], .016, mat("liso", r["cor"], .55))
                    sec(us, [.030, .042, .048, .048, .050, .056, .053, .040, .020], [.030] * 9, -.002, mat("liso", r.get("sola", "E8E2D4"), .6))
                    if r.get("faixa"):
                        for q_ in (.050, .078, .106):
                            v_, f_ = tubo([np.array([h[0], h[1], 0]) + d * q_ * f_pe + np.array([d[1], -d[0], 0]) * x * f_pe + [0, 0, .016 + (.112 - .42 * (q_ - .03)) * f_pe * (1 - (x / .05) ** 2 * .35)] for x in np.linspace(-.026, .026, 6)], .0052, 6)
                            P.append((v_, f_, mat("liso", r["faixa"], .6), None, np.repeat(w, len(v_), 0)))
                cob |= s
            elif t in ("gola", "capuz"):
                R, h, y0 = (.078, 1.452, .006) if t == "gola" else (.098, 1.440, .022)
                an_ = np.linspace(math.radians(-62), math.radians(242), 21) if t == "capuz" or r.get("aberta") else np.linspace(0, 2 * math.pi, 25)
                pt = [(R * math.cos(a) * 1.02, y0 + R * .92 * math.sin(a), h + (.030 if t == "capuz" else .016) * math.sin(a)) for a in an_]
                g = np.array([.016 if t == "gola" else .020 + .030 * max(0, math.sin(a)) for a in an_])
                q, f = tubo(pt, g, 10, (1, 1.15 if t == "gola" else 1))
                P.append((q, f, mat("tecido", r["cor"], .85), None, "UpperTorso"))
            elif t == "colarinho":                                    # gola de camisa: sobe no pescoco e vira para fora, com duas pontas
                m, n = mat("tecido", r["cor"], .85), 25
                an_ = np.linspace(math.radians(-82), math.radians(262), n)
                V, Q = [], []
                for a in an_:
                    fr = max(0, -math.sin(a)) ** 3
                    e = np.array([math.cos(a), math.sin(a), 0])
                    c = np.array([0, .006, 1.452 + .014 * math.sin(a)])
                    V += [c + e * .082 + [0, 0, -.022], c + e * .072 + [0, 0, .034], c + e * .076 + [0, 0, .036], c + e * (.094 + .016 * fr) + [0, 0, -.006 - .042 * fr], c + e * (.088 + .016 * fr) + [0, 0, -.008 - .042 * fr]]
                for i in range(n - 1):
                    Q += [(i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + (k + 1) % 5, i * 5 + (k + 1) % 5) for k in range(5)]
                Q += [(0, 1, 2, 3, 4), tuple((n - 1) * 5 + k for k in (4, 3, 2, 1, 0))]
                P.append((np.array(V), Q, m, None, "UpperTorso"))
            elif t == "botoes":
                for z in np.arange(1.36, 1.0, -.075):
                    c = np.array([0, -.4, z])
                    y = v[(np.abs(v[:, 0]) < .03) & (np.abs(v[:, 2] - z) < .03)][:, 1].min()
                    q, f = tubo([(0, y - .016, z), (0, y - .024, z)], .0095, 10)
                    P.append((q, f, mat("liso", r["cor"], .4), None, "UpperTorso"))
            elif t == "cordao":
                for s in (1, -1):
                    q, f = tubo([(s * .034, -.098, 1.440), (s * .036, -.135, 1.40), (s * .034, -.150, 1.33), (s * .036, -.150, 1.27)], .0036, 6)
                    P.append((q, f, mat("tecido", r["cor"], .8), None, "UpperTorso"))
            elif t == "pulseira":
                j = self.J["LeftHand"]
                q, f = tubo([j + [.040 * math.cos(a), .040 * math.sin(a), .035] for a in np.linspace(0, 2 * math.pi, 17)], .0065, 8)
                P.append((q, f, mat("tecido", r["cor"], .7), None, "LeftLowerArm"))
        pele = ~cob & ~self.f_cab & np.isin(st, (*MAO, 6, 262, 263, 260, 259))
        us, inv = np.unique(F[pele], return_inverse=True)
        P.append((v[us], inv.reshape(-1, 4), self.pele, self.uv[pele], self.w[us]))
        # o pescoco termina onde a cabeca (aumentada) comeca: acompanha o molde perto dela
        q = P[-1][0]
        k = sm(self.v0[us][:, 2], 1.44, 1.535) * np.isin(us, np.unique(F[np.isin(st, (6,))]))
        P[-1] = ((q + (self.molde(self.v0[us]) - q) * k[:, None]), *P[-1][1:])
        self.objeto(self.nome + "_Corpo", P)


gente_ossos = ["LowerTorso", "UpperTorso", "Head"] + [L + p for L in ("Left", "Right") for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]


def imagem(nome, img, rug):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rug, .32
    return m


def tinta():
    m = bpy.data.materials.get("tinta_contorno")
    if not m:
        img = bpy.data.images.new("tinta", 4, 4)
        img.pixels.foreach_set(np.tile([.012, .010, .020, 1], 16).astype(np.float32))
        img.pack()
        m = imagem("tinta_contorno", img, 1.0)
        next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Specular IOR Level"].default_value = 0
        m.use_backface_culling = True
    return m


def contornar(o, esp):
    """Contorno a tinta: casca virada do avesso, na propria malha (a segunda metade dos pontos repete a primeira)."""
    me = o.data
    n = len(me.vertices)
    v, N = np.empty(n * 3), np.empty(n * 3)
    me.vertices.foreach_get("co", v), me.vertices.foreach_get("normal", N)
    e = np.array(o.scale) if o.type == 'MESH' else 1
    v, N = v.reshape(-1, 3), N.reshape(-1, 3)
    q = [list(p.vertices) for p in me.polygons]
    i = [p.material_index for p in me.polygons]
    uv = np.empty(len(me.loops) * 2)
    if me.uv_layers:
        me.uv_layers[0].data.foreach_get("uv", uv)
    ms = [*me.materials, tinta()]
    gr = [g.name for g in o.vertex_groups]
    pesos = [[(w.group, w.weight) for w in x.groups] for x in me.vertices] if o.vertex_groups else None
    novo = bpy.data.meshes.new(me.name)
    novo.from_pydata(np.concatenate([v, v + N * esp / e]).tolist(), [], q + [[a + n for a in f[::-1]] for f in q])
    for m in ms:
        novo.materials.append(m)
    novo.polygons.foreach_set("material_index", i + [len(ms) - 1] * len(q))
    if me.uv_layers:
        novo.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([uv, np.zeros_like(uv)]))
    novo.shade_smooth()
    o.data = novo
    if pesos:
        for g in gr[len(o.vertex_groups):]:
            o.vertex_groups.new(name=g)
        for k, w in enumerate(pesos):
            for a, b in w:
                o.vertex_groups[a].add([k, k + n], b, 'REPLACE')


class PessoaE(AtorAdulto):
    def __init__(self, ficha, nome, familias):
        self.familia = nome
        self.p = CorpoE(figurino.FICHAS[ficha], nome)
        self.rig, self.objs, self.ultimo, self.feitos = self.p.rig, [], None, {}

    def rosto(self, nome, **k):
        self.ultimo = (nome, *sorted(k.items()))
        if self.ultimo not in self.feitos:
            o = self.p.objeto(f"{self.p.nome}_Rosto_{len(self.feitos)}", self.p.cabeca(nome, **k), preso=False)
            o["pronto"] = 1
            self.feitos[self.ultimo] = [o]
        self.objs = self.feitos[self.ultimo]
