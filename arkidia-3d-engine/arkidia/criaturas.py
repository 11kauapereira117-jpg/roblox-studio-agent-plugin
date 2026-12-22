"""Biblioteca de criaturas originais do ARKIDIA (geometria propria, sem licenca de terceiros).

Cada especie tem silhueta, juntas e movimentos so dela. pose(f, u, t, e) recebe o quadro, a fracao do plano, os segundos e a ficha da
acao no roteiro, poe todas as juntas no lugar e grava as chaves. baques(e, n) diz em que quadros ela bate no chao, e com que forca."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from .acoes import FPS, chaves
from .malha import smooth
from .pecas import Kit, mat

TAU = 2 * math.pi


def metade(k, r, corte, cima, fora, dentro, rel=0, esc=1.0, seg=40, sem=0):
    """Elipsoide cortado na altura corte (fracao de rz). A tampa do corte usa o material de dentro."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, corte), plane_no=(0, 0, 1), clear_inner=cima, clear_outer=not cima)
    tampa = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)["faces"]
    for f in bm.faces:
        f.material_index = 0
    for f in tampa:
        f.material_index = 1
    borda = {v for f in tampa for v in f.verts}
    for v in bm.verts:
        q = 1 + (rel * noise.noise(v.co * esc + Vector((sem, 0, 0))) if rel and v not in borda else 0)
        v.co = Vector(v.co[i] * r[i] * q for i in range(3))
    return k.por("Metade", bm, [fora, dentro], liso=40)


def dentes(k, rx, ry, z, h, larg, n, m, cima, arco=(200, 340), rnd=None):
    """Dentes em volta da boca. cima: a ponta sobe (mandibula) ou desce (ceu da boca)."""
    for i in range(n):
        a = math.radians(arco[0] + (arco[1] - arco[0]) * i / (n - 1))
        q = h * (rnd.uniform(.7, 1.25) if rnd else 1)
        k.cilindro((rx * math.cos(a), ry * math.sin(a), z + (q / 2 if cima else -q / 2)), larg if cima else larg * .12, q, m, larg * .12 if cima else larg, ch=0, lados=8)


def pelos(k, r, corte, cima, m, n, tam, larg, sem=0, livre=None, puxa=-.35):
    """Tufos num objeto so, espalhados por igual sobre o elipsoide e caidos com o peso."""
    bm, rnd = bmesh.new(), random.Random(sem)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        if (z < corte + .03) if cima else (z > corte - .03):
            continue
        a, q = i * 2.39996 + rnd.uniform(-.1, .1), math.sqrt(1 - z * z)
        d = Vector((q * math.cos(a), q * math.sin(a), z))
        if livre and livre(d):
            continue
        p = Vector(d[j] * r[j] for j in range(3))
        nor = Vector(d[j] / r[j] for j in range(3)).normalized()
        dir_ = (nor + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), puxa))).normalized()
        M = Matrix.Translation(p + dir_ * tam * .32) @ dir_.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        f0 = len(bm.faces)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=larg * rnd.uniform(.8, 1.2), radius2=larg * .08, depth=tam * rnd.uniform(.8, 1.25), matrix=M)
        bm.faces.ensure_lookup_table()
        c = rnd.randrange(len(m))
        for f in bm.faces[f0:]:
            f.material_index = c
    return k.por("Pelos", bm, m, liso=0)


class Criatura:
    def __init__(self, nome):
        self.nome, self.k = nome, Kit(nome)
        self.raiz = self.k.grupo()
        self.j, self.rep = {"raiz": self.raiz}, {}
        self.montar()
        self._fundir()

    def junta(self, nome, loc=(0, 0, 0), pai="raiz"):
        k = self.k.dentro(self.j[pai])
        o = k.grupo(loc)
        o.name = f"{self.nome}_{nome}"
        self.j[nome], self.rep[nome] = o, Vector(loc)
        return self.k.dentro(o)

    def _fundir(self):
        """Uma malha por junta: a criatura inteira custa poucas chamadas de desenho."""
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        js, novos = set(self.j.values()), {}
        for o in [o for o in self.k.col.objects if o.type in ('MESH', 'CURVE', 'FONT')]:
            q = o.parent
            while q not in js:
                q = q.parent
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.transform(q.matrix_world.inverted() @ o.matrix_world)
            bm, ms = novos.setdefault(q, (bmesh.new(), []))
            a = len(bm.faces)
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            mats = list(o.data.materials)
            for m in mats:
                if m not in ms:
                    ms.append(m)
            for f in bm.faces[a:]:
                f.material_index = ms.index(mats[min(f.material_index, len(mats) - 1)])
            ev.to_mesh_clear()
            bpy.data.objects.remove(o)
        for o in [o for o in self.k.col.objects if o not in js]:
            bpy.data.objects.remove(o)
        for q, (bm, ms) in novos.items():
            me = bpy.data.meshes.new(q.name + "_malha")
            bm.to_mesh(me)
            bm.free()
            for m in ms:
                me.materials.append(m)
            o = bpy.data.objects.new(q.name + "_malha", me)
            o.parent = q
            self.k.col.objects.link(o)

    def por(self, f, nome, loc=(0, 0, 0), rot=(0, 0, 0), esc=1):
        o = self.j[nome]
        o.location = self.rep[nome] + Vector(loc)
        o.rotation_euler = [math.radians(g) for g in rot]
        o.scale = (esc,) * 3 if isinstance(esc, (int, float)) else esc
        self._gravar(f, o)

    @staticmethod
    def _gravar(f, o):
        for c in ("location", "rotation_euler", "scale"):
            o.keyframe_insert(c, frame=f)

    def segmento(self, f, nome, a, b, lado=Vector((0, 1, 0))):
        """Poe a junta em a com o eixo -Z apontado para b."""
        z = (a - b).normalized()
        x = lado.cross(z).normalized()
        o = self.j[nome]
        o.location = a
        o.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler('XYZ', o.rotation_euler)
        self._gravar(f, o)

    def baques(self, e, n):
        return []


def ik(a, alvo, l1, l2, polo):
    """Cotovelo do braco de dois segmentos que vai de a ate alvo, dobrado para o lado do polo."""
    d = alvo - a
    D = min(max(d.length, abs(l1 - l2) + 1e-3), (l1 + l2) * .999)
    u = d.normalized()
    p = (polo - u * polo.dot(u)).normalized()
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    return a + u * x + p * math.sqrt(max(0, l1 * l1 - x * x)), a + u * D


# ---- 1. MONTANHA: gigante quadrupede que dorme com a vila encostada nele ------------------------------

class Montanha(Criatura):
    """Metros reais: 60 de largura, 48 de altura em pe. Dormindo, fica enterrada e so o morro aparece."""
    FUNDO = -25.0

    def montar(self):
        rnd = random.Random(5)
        gr, gr2 = mat("folha", "5BA53C", .9, .05), mat("folha", "74B944", .9, .05)
        pe, pe2, terra = mat("reboco", "8C8275", .9, .10), mat("reboco", "A59A88", .9, .14), mat("reboco", "6B4A33", .95, .15)
        dente, goela = mat("liso", "F2E3BE", .5, .3), mat("liso", "7A1F22", .55, .2)
        c = self.junta("corpo", (0, 0, 27))
        metade(c, (30, 21, 20), -.12, True, gr, terra, .22, 2.2, 72)
        metade(c, (28.6, 20, 18), -.12, False, pe, terra, .16, 3.0, 60, 3)
        for i in range(16):                                          # rochas saindo do mato
            a, e = rnd.uniform(0, TAU), rnd.uniform(.05, .75)
            q = math.sqrt(1 - e * e)
            c.bola((29 * q * math.cos(a), 20 * q * math.sin(a), 19 * e), (rnd.uniform(1.5, 3.4), rnd.uniform(1.5, 3), rnd.uniform(1.2, 2.6)), pe2, .35, i, 3)
        verdes = [mat("folha", h, .8, .4) for h in ("3F8A3C", "57A544", "E58A3C", "E9B63E")]
        tr = mat("madeira", "6B4630", .8, .3)
        for i in range(46):                                          # bosque nas costas
            a, e = i * 2.39996, .30 + .66 * (i / 46)
            q = math.sqrt(1 - e * e)
            p = Vector((29 * q * math.cos(a), 20 * q * math.sin(a), 19.4 * e))
            if p.y < -10 and abs(p.x) < 13:
                continue
            h = rnd.uniform(2.6, 4.6)
            c.cilindro(p + Vector((0, 0, h * .2)), .28, h * .7, tr, .2, 0, lados=8)
            if i % 3:
                for z, r in ((.62, .42), (.92, .32), (1.18, .2)):
                    c.cilindro(p + Vector((0, 0, h * z)), h * r, h * .42, verdes[i % 2], .05, 0, lados=10)
            else:
                c.bola(p + Vector((0, 0, h * .85)), h * .42, verdes[2 + i % 2], .18, i, 3)
        for x, y, g, h in ((-13, -9, -12, "F2C14B"), (12, -11, 16, "E2553F")):       # casinhas que ficaram nas costas
            z = 19 * math.sqrt(max(0, 1 - (x / 30) ** 2 - (y / 21) ** 2))
            s = c.dentro(c.grupo((x, y, z - .6), g))
            s.caixa((0, 0, 1.6), (3.4, 3, 3.4), mat("reboco", h, .9, .5), .08)
            s.cilindro((0, 0, 4.2), 3.0, 2.0, mat("liso", "9C4A32", .6, .5), .1, 0, (0, 0, 45), 4)
            s.caixa((0, -1.52, 1.1), (.9, .1, 1.9), mat("liso", "5A3A2C", .5), .03)
        h = self.junta("cabeca", (0, -19, 3), "corpo")
        metade(h, (12.5, 10.5, 10.5), -.28, True, gr2, goela, .16, 2.4, 56, 7)
        for s in (-1, 1):
            h.bola((s * 9.6, 1.5, 6.4), (2.6, 2.4, 4.6), pe, .25, s + 4, 3)                 # chifres de pedra
            h.bola((s * 11.6, 1.0, 10.6), (1.6, 1.5, 3.6), pe2, .22, s + 9, 3)
            h.bola((s * 2.2, -11.2, -.2), (1.0, .9, .7), mat("liso", "2E4A22", .8), 0, 0, 3)                  # narinas
            o = self.junta("olho" + ("E" if s < 0 else "D"), (s * 5.2, -7.6, 3.4), "cabeca")
            o.bola((0, 0, 0), 3.1, mat("liso", "FFE9A8", .25, .05), 0, 0, 4)
            o.bola((0, -.75, 0), 2.52, mat("luz", "FF7A12", .3, forca=.75), 0, 0, 4)
            o.bola((0, -1.95, 0), (.72, 1.42, 1.9), mat("liso", "080506", .10, .05), 0, 0, 4)
            o.bola((.85, -2.66, 1.05), (.32, .30, .32), mat("luz", "FFFFFF", forca=1.2), 0, 0, 3)
            p = self.junta("palp" + ("E" if s < 0 else "D"), (s * 5.2, -7.6, 3.4), "cabeca")
            metade(p, (3.52, 3.52, 3.52), 0, True, gr, terra, 0, 2, 40, s)
            p2 = self.junta("palpb" + ("E" if s < 0 else "D"), (s * 5.2, -7.6, 3.4), "cabeca")
            metade(p2, (3.43, 3.43, 3.43), 0, False, gr2, terra, 0, 2, 40, s + 3)
            b = self.junta("sobr" + ("E" if s < 0 else "D"), (s * 5.4, -9.4, 7.4), "cabeca")
            b.bola((0, 0, 0), (3.9, 1.5, 1.15), pe, .25, 3 + s, 3)
        dentes(h, 10.4, 8.7, -2.9, 2.7, 1.0, 11, dente, False, (196, 344), rnd)
        m = self.junta("mand", (0, 3.0, -3.2), "cabeca")
        q = m.dentro(m.grupo((0, -3.0, 3.0)))
        metade(q, (12.2, 10.2, 9.0), -.30, False, pe, goela, .14, 3, 56, 2)
        dentes(q, 10.0, 8.3, -2.8, 2.9, 1.1, 10, dente, True, (203, 337), rnd)
        q.bola((0, -4.6, -2.7), (5.0, 4.4, .9), mat("liso", "D4576A", .4, .3), 0, 0, 3)
        for n, x, y in (("pFE", -19, -9), ("pFD", 19, -9), ("pTE", -18, 9), ("pTD", 18, 9)):
            l = self.junta(n, (x, y, 24))
            l.cilindro((0, 0, -11), 6.4, 26, pe, 5.0, 1.2, lados=20)
            l.bola((0, 0, -20.5), (7.4, 7.6, 3.5), pe, .16, int(x + y), 4)
            l.bola((0, 0, -3), (7.6, 7.2, 6.5), gr, .2, int(x - y), 4)
            for d in (-1, 0, 1):
                l.bola((d * 4.2, -6.6, -21.8), (2.1, 2.3, 2.1), dente, .12, d + 2, 3)

    def pose(self, f, u, t, e):
        ac = e["acao"]
        sobe = chaves(e.get("sobe", 0 if ac == "dormir" else 1), u)
        abre = chaves(e.get("olhos", 0 if ac == "dormir" else 1), u)
        boca = chaves(e.get("boca", 0), u)
        resp = math.sin(t * 1.9)
        q = math.sin(t * 34) * .10 * boca + math.sin(t * 47) * .16 * (1 if 0 < sobe < 1 else 0)
        o = self.j["corpo"]
        z = self.FUNDO * (1 - sobe)
        self.por(f, "corpo", (q, 0, z + .35 * resp), (chaves(e.get("inclina", 0), u) - 7 * boca, 2.2 * math.sin(t * 1.3) * sobe, 0), (1 + .008 * resp, 1 + .008 * resp, 1 + .022 * resp))
        self.por(f, "cabeca", (0, 0, 1.0 * resp * .4 + 5.0 * boca), (chaves(e.get("cabeca", 0), u) - 16 * boca + 1.5 * resp, 5 * math.sin(t * 1.1) * sobe, chaves(e.get("vira", 0), u) + 3 * q))
        self.por(f, "mand", rot=(34 * boca + (1.2 * (1 + resp) if ac == "dormir" else 0), 0, 0))
        ox, oz = chaves(e.get("olhar", 0), u), chaves(e.get("olhar_z", 0), u)
        for s in "ED":
            self.por(f, "olho" + s, rot=(oz, 0, ox))
            self.por(f, "palp" + s, rot=(24 - 62 * abre, 0, 0))
            self.por(f, "palpb" + s, rot=(18 * abre, 0, 0))
            self.por(f, "sobr" + s, (0, 0, -1.6 * (1 - abre) - .5 * boca), (0, (-1 if s == "E" else 1) * (-6 - 18 * boca), 0))
        for i, n in enumerate(("pFE", "pFD", "pTE", "pTD")):
            g = 0
            if ac == "pisar" and n == "pFD":
                g = smooth(.10, .45, u) * (1 - smooth(.55, .66, u))
            self.por(f, n, (0, -3 * g, z + 11 * g), (-16 * g, 0, 0))

    def baques(self, e, n):
        return [(round(.62 * n), 9)] if e["acao"] == "pisar" else [(i, 1.2) for i in range(0, n, 5)] if isinstance(e.get("sobe"), list) else []


# ---- 2. VISITA: mora embaixo da mesa ------------------------------------------------------------------

class Visita(Criatura):
    """Rosto de lua, sorriso largo demais, bracos de dois metros e um guardanapo no pescoco: ela tambem veio jantar."""
    L1, L2 = .62, .66

    def montar(self):
        pele, uv = mat("pele", "D9D3C6", .55), mat("liso", "3A3340", .8)
        pr, dente = mat("liso", "0C090C", .35), mat("liso", "EFE6CC", .4)
        c = self.junta("corpo", (0, .62, .24))
        c.bola((0, 0, 0), (.36, .52, .21), uv, .10, 2, 4)
        pelos(c, (.36, .52, .21), -.9, True, [uv, mat("liso", "2A2530", .85)], 620, .085, .013, 3, livre=lambda d: d.y < -.45)
        h = self.junta("cabeca", (0, 0, .33))
        R = Vector((.215, .150, .235))
        h.bola((0, 0, 0), tuple(R), pele, 0, 0, 5)

        def sup(x, z, d=0):
            return Vector((x, -R.y * math.sqrt(max(.02, 1 - (x / R.x) ** 2 - (z / R.z) ** 2)) - d, z))
        for s in (-1, 1):
            p = sup(s * .083, .062)
            h.bola(p + Vector((0, .018, 0)), (.050, .030, .066), pr, 0, 0, 4)
            h.tubo([sup(s * .035, .150, .004), sup(s * .085, .168, .004), sup(s * .135, .140, .004)], .006, uv)
            o = self.junta("pup" + ("E" if s < 0 else "D"), tuple(p + Vector((0, -.012, 0))), "cabeca")
            o.bola((0, 0, 0), (.0115, .007, .0115), mat("luz", "FFFFFF", .3, forca=7), 0, 0, 3)
        b = self.junta("boca", (0, 0, 0), "cabeca")
        N, bm = 40, bmesh.new()
        L = []
        for i in range(N + 1):
            a = -1 + 2 * i / N
            x = .158 * a
            zc, zb = -.010 - .062 * (1 - a * a), -.010 - .150 * (1 - a * a) ** .8
            L.append((x, zc, zb))
        vs = [(bm.verts.new(sup(x, zc, .003)), bm.verts.new(sup(x, (zc + zb) / 2, .003)), bm.verts.new(sup(x, zb, .003))) for x, zc, zb in L]
        for p, q in zip(vs, vs[1:]):
            for i in range(2):
                bm.faces.new((p[i], q[i], q[i + 1], p[i + 1]))
        b.por("Boca", bm, pr, liso=0)
        for lin in (0, 1):                                           # duas fileiras de dentes certinhos
            for i in range(1, 15):
                x = -.158 + .316 * i / 15
                a = x / .158
                zc, zb = -.010 - .062 * (1 - a * a), -.010 - .150 * (1 - a * a) ** .8
                h_ = (zc - zb) * .47
                z = zc - h_ / 2 if lin == 0 else zb + h_ / 2
                g = math.degrees(math.atan2(x / R.x ** 2, 1 / R.y))
                b.caixa(sup(x, z, .006), (.0185, .012, max(.006, h_)), dente, .004, (0, 0, g * .6), 2)
        h.tubo([(-.10, .05, -.16), (0, .03, -.24), (.10, .05, -.16)], .035, uv)
        gv = [mat("tecido", x, .85) for x in ("D8442F", "F6EBD3")]
        for i in range(6):                                           # guardanapo xadrez
            for j in range(5):
                w = .034 * (1 - .10 * j)
                h.caixa(((i - 2.5) * w, -.075 - .012 * j, -.225 - .032 * j), (w, .006, .033), gv[(i + j) % 2], 0, (-16, 0, 0))
        for l, s in (("E", -1), ("D", 1)):
            for n, L_, r in (("br", self.L1, .036), ("an", self.L2, .029)):
                k = self.junta(n + l)
                k.cilindro((0, 0, -L_ / 2), r * .9, L_, pele, r * 1.05, 0, lados=16)
                k.bola((0, 0, 0), r * 1.25, pele, 0, 0, 3)
            m = self.junta("mao" + l)                                 # palma: dedos saem em -Z, palma vira para -Y
            m.bola((0, 0, -.045), (.047, .022, .062), pele, .05, 1, 4)
            for d in range(4):
                q = self.junta(f"d{l}{d}a", ((d - 1.5) * .026, 0, -.090), "mao" + l)
                q.cilindro((0, 0, -.045), .0105, .09, pele, .0125, 0, lados=10)
                q.bola((0, 0, 0), .0145, pele, 0, 0, 2)
                w = self.junta(f"d{l}{d}b", (0, 0, -.090), f"d{l}{d}a")
                w.cilindro((0, 0, -.050), .0045, .10, pele, .0105, 0, lados=10)
                w.bola((0, 0, 0), .0125, pele, 0, 0, 2)
            q = self.junta(f"d{l}4a", (-s * .042, 0, -.030), "mao" + l)
            q.cilindro((0, 0, -.040), .0100, .08, pele, .0130, 0, lados=10)
            w = self.junta(f"d{l}4b", (0, 0, -.080), f"d{l}4a")
            w.cilindro((0, 0, -.035), .0050, .07, pele, .0100, 0, lados=10)
            w.bola((0, 0, 0), .0115, pele, 0, 0, 2)
        k = self.junta("garfo", (.0, -.020, -.120), "maoD")
        garfo(k.dentro(k.grupo((0, 0, 0))))

    def pose(self, f, u, t, e):
        """maoE, maoD: ponto (ou chaves) em metros a partir da raiz; aperto 0..1; passo: a mao anda com os dedos."""
        resp, tq = math.sin(t * 2.6), math.sin(t * 19) * math.sin(t * 4.1)
        self.por(f, "corpo", (0, 0, .008 * resp), (3 * resp, 0, 0))
        cab = _ponto(e.get("cabeca_em", [0, 0, 0]), u)
        self.por(f, "cabeca", cab, (chaves(e.get("cabeca", 0), u) + 1.4 * resp, chaves(e.get("tomba", 0), u) + 2.2 * tq, chaves(e.get("vira", 0), u)))
        s = chaves(e.get("sorriso", 1), u)
        self.por(f, "boca", esc=(.55 + .45 * s, 1, .25 + .75 * s))
        ox = chaves(e.get("olhar", 0), u)
        for l in "ED":
            self.por(f, "pup" + l, (.018 * ox, 0, .004 * tq))
        for l, q in (("E", -1), ("D", 1)):
            omb = Vector((q * .20, .42, .30))
            alvo = _ponto(e.get("mao" + l, [q * .30, -.05, .07]), u)
            an = e.get("passo", 0) * (1 if e.get("anda", "D") == l else 0)
            polo = Vector((q * .5, .1, 1)) if an else Vector((q * .8, .2, .55))
            cot, fim = ik(omb, alvo, self.L1, self.L2, polo)
            self.segmento(f, "br" + l, omb, cot)
            self.segmento(f, "an" + l, cot, fim)
            g = chaves(e.get("aperto" + l, .25), u)
            r = e.get("giro" + l, [-80, 0, 0])
            r = [chaves(x, u) for x in r]
            o = self.j["mao" + l]
            o.location = fim
            o.rotation_euler = [math.radians(x) for x in r]
            self._gravar(f, o)
            for d in range(5):
                w = max(0, math.sin(t * 13 + d * 1.5)) if an else .12 * math.sin(t * 3 + d)
                a, b = (-(18 + 50 * g) + 26 * w * an, -(26 + 62 * g) - 20 * w * an)
                if d == 4:
                    self.por(f, f"d{l}4a", rot=(-(24 + 40 * g), 0, -q * -38))
                    self.por(f, f"d{l}4b", rot=(-(10 + 40 * g), 0, 0))
                else:
                    self.por(f, f"d{l}{d}a", rot=(a, (d - 1.5) * 7 * (1 - g), 0))
                    self.por(f, f"d{l}{d}b", rot=(b, 0, 0))
        self.por(f, "garfo", rot=e.get("garfo_rot", [0, 0, 0]), esc=1 if e.get("garfo") else .0001)


def _ponto(v, u):
    if isinstance(v[0], (int, float)):
        return Vector(v)
    return Vector(chaves([[a, p[i]] for a, p in v], u) for i in range(3))


def garfo(k):
    """Garfo de desenho animado ao longo de Z: cabo para cima, dentes para baixo."""
    m, k = mat("liso", "DDE2EA", .22), k.dentro(k.grupo(escala=1.45))
    k.caixa((0, 0, .055), (.013, .005, .13), m, .002)
    k.bola((0, 0, .115), (.010, .004, .018), m, 0, 0, 2)
    k.caixa((0, 0, -.020), (.030, .005, .026), m, .002)
    for i in range(4):
        k.caixa(((i - 1.5) * .0085, 0, -.052), (.0045, .004, .044), m, .001)


# ---- 3. JURADO: bola peluda que avalia dancas -----------------------------------------------------------

class Jurado(Criatura):
    """2,4 m de boca. O corpo abre no meio, os olhos ficam em antenas e as pernas sao curtas demais."""

    def montar(self):
        rx_ = [mat("liso", h, .85) for h in ("7A3FC0", "8E54D6", "6A32AC")]
        goela, dente, pe = mat("liso", "8E1F33", .5), mat("liso", "FFF3D2", .4), mat("liso", "F2A33A", .6)
        R = (1.22, 1.08, 1.02)
        b = self.junta("baixo", (0, 0, 1.30))
        metade(b, R, .02, False, rx_[2], goela, 0, 1, 48)
        pelos(b, R, .02, False, rx_, 1100, .24, .055, 1)
        dentes(b, 1.02, .90, .0, .26, .085, 13, dente, True, (188, 352))
        b.bola((0, -.42, .02), (.46, .52, .10), mat("liso", "F0708A", .35), 0, 0, 4)
        b.cilindro((0, -1.13, -.52), .20, .05, mat("metal", "F2C14B", .25), ch=.012, rot=(78, 0, 0))    # medalha de juiz
        b.bola((0, -1.165, -.515), (.07, .02, .07), mat("liso", "C8372B", .4), 0, 0, 3)
        b.tubo([(-.62, -.86, -.14), (-.30, -1.12, -.34), (0, -1.16, -.40), (.30, -1.12, -.34), (.62, -.86, -.14)], .026, mat("tecido", "D8442F", .8))
        c = self.junta("cima", (0, .86, .02), "baixo")
        g = c.dentro(c.grupo((0, -.86, 0)))
        metade(g, R, .02, True, rx_[0], goela, 0, 1, 48)
        pelos(g, R, .02, True, rx_, 1100, .24, .055, 2, puxa=-.25)
        dentes(g, 1.04, .92, .04, .24, .080, 12, dente, False, (193, 347))
        for i in range(9):                                           # topete
            a = (i - 4) * .22
            g.cilindro((.45 * a, .10, 1.10 - .10 * abs(a)), .07, .42, rx_[i % 3], .005, 0, (0, math.degrees(a) * .8, 0), 7)
        for s, l in ((-1, "E"), (1, "D")):
            h = self.junta("haste" + l, (s * .46, -1.18, .72), "cima")
            h.tubo([(0, .10, -.16), (0, .03, .12), (0, 0, .34)], .070, rx_[1])
            o = self.junta("olho" + l, (0, -.02, .52), "haste" + l)
            o.bola((0, 0, 0), .285, mat("liso", "FFFDF4", .18), 0, 0, 4)
            p = self.junta("pup" + l, (0, 0, 0), "olho" + l)
            p.bola((0, -.215, 0), (.125, .085, .125), mat("liso", "19B07B", .25), 0, 0, 4)
            p.bola((0, -.262, 0), (.070, .050, .070), mat("liso", "0B0A10", .12), 0, 0, 4)
            p.bola((.035, -.305, .04), (.020, .012, .020), mat("luz", "FFFFFF", .3, forca=1.2), 0, 0, 2)
            q = self.junta("palp" + l, (0, 0, 0), "olho" + l)
            metade(q, (.305, .305, .305), 0, True, rx_[0], rx_[2], 0, 1, 32)
            q = self.junta("sobr" + l, (0, -.17, .34), "olho" + l)
            q.caixa((0, 0, 0), (.40, .11, .085), mat("liso", "3B1B66", .8), .035)
            for n, L_, r in (("br", .52, .085), ("an", .50, .075)):
                k = self.junta(n + l)
                k.cilindro((0, 0, -L_ / 2), r, L_, rx_[1], r * 1.15, 0, lados=16)
                k.bola((0, 0, 0), r * 1.3, rx_[1], 0, 0, 3)
            m = self.junta("mao" + l)
            m.bola((0, 0, -.10), (.17, .11, .17), pe, .05, 2, 4)
            for d in range(3):
                m.bola(((d - 1) * .105, 0, -.27), (.058, .055, .115), pe, 0, 0, 3)
            m.bola((-s * .17, 0, -.10), (.09, .055, .055), pe, 0, 0, 3)
            k = self.junta("perna" + l)
            k.cilindro((0, 0, -.18), .15, .50, rx_[2], .19, 0, lados=16)
            k = self.junta("pe" + l)
            k.bola((0, -.12, .12), (.27, .42, .15), pe, .04, 3, 4)
            for d in range(3):
                k.bola(((d - 1) * .16, -.50, .10), (.095, .13, .095), pe, 0, 0, 3)

    def pose(self, f, u, t, e):
        ac = e["acao"]
        bat = t * e.get("bpm", 120) / 60 + e.get("fase", 0)
        resp = math.sin(t * 2.4)
        z, esm, gx, gy, gz, boca, tm = 0, 1 + .012 * resp, 0, 0, chaves(e.get("vira", 0), u), chaves(e.get("boca", .04), u), chaves(e.get("cabeca", 0), u)
        palp, sobr = chaves(e.get("palpebra", .15), u), chaves(e.get("sobrancelha", 0), u)
        P = {l: [s * .50, 0, 0, 0] for l, s in (("E", -1), ("D", 1))}
        M = {l: Vector((s * 1.55, -.42, .70 + .05 * resp)) for l, s in (("E", -1), ("D", 1))}
        ox = 0
        if ac == "pousar":                                           # cai do ceu, amassa e volta
            tq = e.get("chega", .8)
            if t < tq:
                z, esm = max(0, 13 * (1 - (t / tq) ** 2)), 1.14
                M = {l: Vector((s * 1.35, -.2, 2.9)) for l, s in (("E", -1), ("D", 1))}
            else:
                q = t - tq
                esm = 1 - .42 * math.exp(-q * 6.5) * math.cos(q * 19)
                w = math.exp(-q * 5)
                M = {l: Vector((s * (1.55 + .3 * w), -.45, .70 + .5 * w)) for l, s in (("E", -1), ("D", 1))}
        elif ac == "dancar":
            b1, b2 = math.sin(math.pi * bat), abs(math.sin(math.pi * bat))
            esm, z, gy, gz = .93 + .15 * b2, .06 * b2, 13 * b1, gz + 16 * b1
            gx = -.20 * b1
            for l, s in (("E", -1), ("D", 1)):
                up = max(0, s * b1)
                P[l][2] = .26 * up
                P[l][3] = -16 * up
                M[l] = Vector((s * (1.25 + .25 * up), -.55, 1.25 + 1.45 * max(0, -s * b1)))
            boca = max(boca, .22 + .20 * b2)
            tm += -5 * b2
        elif ac == "julgar":                                         # braco no queixo, pe batendo no chao
            M["D"] = Vector((.42, -1.38, .98 + .02 * resp))
            M["E"] = Vector((-.35, -1.30, .60))
            P["E"][3] = 16 * max(0, math.sin(t * 15))
        elif ac == "engolir":                                        # avanca, abre tudo, fecha e engole
            a, b = e.get("morde", .42), e.get("morde", .42) + .10
            boca = 1.0 * smooth(.02, a - .10, u) * (1 - smooth(a, b, u)) + .04
            w = smooth(.0, a, u) * (1 - smooth(b + .08, b + .32, u))
            tm, z = -4 * w, .10 * math.sin(math.pi * min(1, u / a)) if u < a else 0
            q = max(0, (u - b) * 6)
            esm = 1 - (.24 * math.exp(-q * 1.6) * math.cos(q * 5) if u > b else 0)
            gx = 0
            M = {l: Vector((s * (1.45 - .55 * w), -.6 - .75 * w, .95 + .7 * w)) for l, s in (("E", -1), ("D", 1))}
            self.avanco = 1.05 * w
        elif ac == "espiar":
            tm = chaves(e.get("cabeca", 0), u)
            M = {l: Vector((s * 1.15, -1.15, 1.75 + .1 * resp)) for l, s in (("E", -1), ("D", 1))}
        dy = -getattr(self, "avanco", 0) if ac == "engolir" else 0
        lar = 1 / math.sqrt(max(.3, esm))
        cb = Vector((gx, dy, z - 1.30 * (1 - esm) * .75))
        self.por(f, "baixo", cb, (tm, gy, gz), (lar, lar, esm))
        self.por(f, "cima", rot=(-64 * boca, 0, 0))
        for l, s in (("E", -1), ("D", 1)):
            mola = math.sin(t * 9 + s) * 4 + 9 * (1 - esm)
            self.por(f, "haste" + l, (0, 0, 0), (chaves(e.get("haste", 0), u) + mola + 46 * boca, s * (6 + mola * .5), 0))
            self.por(f, "olho" + l, rot=(-chaves(e.get("haste", 0), u) * .8 - mola * .7, 0, 0))
            self.por(f, "pup" + l, rot=(chaves(e.get("olhar_z", 0), u), 0, chaves(e.get("olhar", 0), u) - s * 6))
            self.por(f, "palp" + l, rot=(20 - 72 * (1 - palp), 0, 0))
            self.por(f, "sobr" + l, (0, 0, .05 * sobr - .13 * palp), (0, -s * 24 * sobr, 0))
            Rz = Matrix.Rotation(math.radians(gz), 3, 'Z')
            omb = Rz @ Vector((s * 1.02, -.18, 1.22)) + Vector((cb.x, cb.y, z - .5 * (1 - esm)))
            cot, fim = ik(omb, Rz @ M[l] + Vector((0, cb.y * .4, z)), .52, .50, Vector((s, .5, -.5)))
            self.segmento(f, "br" + l, omb, cot)
            self.segmento(f, "an" + l, cot, fim)
            self.segmento(f, "mao" + l, fim, fim + (fim - cot).normalized())
            px, py, pz, pa = P[l]
            pz += z
            self.por(f, "perna" + l, (px + gx * .4, dy * .7, .52 + pz * .7 + cb.z * .3))
            self.por(f, "pe" + l, (px, dy * .55 + py, pz), (-pa, 0, s * 9))

    def baques(self, e, n):
        if e["acao"] == "pousar":
            return [(round(e.get("chega", .8) * FPS), 5)]
        if e["acao"] == "dancar":
            p = 60 / e.get("bpm", 120) * FPS
            return [(round(i * p), .5) for i in range(int(n / p) + 1)] if not e.get("fase") else [(round((i + 1 - e["fase"] % 1) * p), .5) for i in range(int(n / p))]
        return []


ESPECIES = {"MONTANHA": Montanha, "VISITA": Visita, "JURADO": Jurado}
