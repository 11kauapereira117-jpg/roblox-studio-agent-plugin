"""ARKIDIA SHORTS: identidade visual dos videos curtos. Usa as pecas do motor sem altera-lo; exportar.py registra tudo em tempo de execucao.

Regras: uma paleta so, tudo fosco, formas quadradas de canto macio, moldes repetidos (a malha e montada uma vez e instanciada),
longe = a mesma peca com a cor puxada para o ceu, sem neblina calculada."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from arkidia import criaturas, episodio, figurino, metropole, pecas
from arkidia.malha import Malha
from arkidia.pecas import mat

CREME, CORAL, MOST, TURQ, AZUL, INDIGO, VIOLETA, LILAS, ROSA, TIJOLO, LIMA, MATA, CEU = (
    "F8E9CC", "F0654A", "F5B52E", "2FB5A6", "3D7BE0", "2B2C5E", "5F4FA8", "9A84DC", "F291A6", "D4533B", "8CCB4E", "4BA55C", "BFE3F7")
FACH = (CORAL, TURQ, MOST, ROSA, AZUL, CREME, TIJOLO, LILAS)
TELHA = (TIJOLO, INDIGO, "2C8C88", "C93F58", "3A5DB8")


def perto(h, t):
    """Cor vista de longe: t = 0 aqui, 1 no horizonte."""
    a, b = ([int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in (h, CEU))
    return "%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def f(h, t=0, rug=.93):
    return mat("liso", perto(h, t) if t else h, rug, .5)


# ---- moldes: monta uma vez, instancia muitas -----------------------------------------------------------------
_moldes = {}


def molde(chave, fn):
    """Lista de malhas, uma por material: e o formato que o exportador une mais depressa."""
    if chave not in _moldes:
        k = pecas.Kit("MOLDE")
        fn(k)
        bpy.context.view_layer.update()
        dg, partes = bpy.context.evaluated_depsgraph_get(), {}
        for o in [o for o in k.col.objects if o.type in ('MESH', 'CURVE', 'FONT')]:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.transform(o.matrix_world)
            partes.setdefault(o.data.materials[0], bmesh.new()).from_mesh(me)
            ev.to_mesh_clear()
        for o in list(k.col.objects):
            bpy.data.objects.remove(o)
        bpy.data.collections.remove(k.col)
        _moldes[chave] = []
        for m, bm in partes.items():
            for q in bm.faces:
                q.material_index = 0
            me = bpy.data.meshes.new("Molde")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(m)
            _moldes[chave].append(me)
    return _moldes[chave]


def por(k, malhas, loc, giro=0, esc=1):
    for me in malhas:
        o = bpy.data.objects.new("Inst", me)
        o.location, o.parent, o.rotation_euler.z = loc, k.pai, math.radians(giro)
        o.scale = (esc,) * 3
        k.col.objects.link(o)


def almofada(k, c, r, m, n=4.0, sub=4, rot=(0, 0, 0), rel=0, sem=0):
    """Bloco de canto macio: a forma-base do estilo, do personagem ao monstro."""
    bm, rnd = bmesh.new(), random.Random(sem)
    fs = [(rnd.uniform(1.5, 3), rnd.uniform(0, 6)) for _ in range(3)]
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        q = sum(abs(x) ** n for x in v.co) ** (-1 / n) * (1 + rel * sum(math.sin(v.co[i] * a + b) for i, (a, b) in enumerate(fs)) / 3)
        v.co = Vector(v.co[i] * r[i] * q for i in range(3))
    return k.por("Almofada", bm, m, c, rot, liso=0)


def prisma(k, c, w, d, h, m, beiral=.0):
    """Telhado de duas aguas, cumeeira ao longo de Y."""
    bm = bmesh.new()
    a, b = w / 2 + beiral, d / 2 + beiral
    v = [bm.verts.new(p) for p in ((-a, -b, 0), (a, -b, 0), (0, -b, h), (-a, b, 0), (a, b, 0), (0, b, h))]
    for q in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)):
        bm.faces.new([v[i] for i in q])
    return k.por("Prisma", bm, m, c, liso=20)


# ---- cidade --------------------------------------------------------------------------------------------------
def predio(w, d, n, i, t=0, loja=True, liso=False):
    """Frente em y = 0 virada para -Y. i escolhe cor, janela e telhado; t = distancia."""
    def fn(k):
        c, tel = FACH[i % len(FACH)], TELHA[i % len(TELHA)]
        par, cl, vid, esc = f(c, t), f(CREME if c != CREME else CORAL, t), f("34457F", t, .35), f(perto(c, 0) if t else INDIGO, t)
        t0, a = 3.4, 2.9
        h = t0 + a * n
        k.caixa((0, d / 2, h / 2), (w, d, h), par, .10 if not t else 0, seg=2)
        for z in (t0, h):
            k.caixa((0, d / 2, z), (w + .36, d + .36, .30), cl, .05 if not t else 0, seg=1)
        m, est = max(2, round(w / 2.2)), i % 3
        for lado in ((0, 1, 2) if not t or i % 2 else (0,)):
            g = k if lado == 0 else k.dentro(k.grupo((w / 2 if lado == 1 else -w / 2, d / 2, 0), 90 if lado == 1 else -90))
            mm, ww = (m, w) if lado == 0 else (max(2, round(d / 2.6)), d)
            for j in range(mm):
                x = -ww / 2 + ww * (j + .5) / mm
                for q in range(n):
                    z = t0 + a * q + 1.55
                    g.caixa((x, -.04, z), (1.24, .16, 1.70), cl, .04 if not t else 0, seg=1)
                    g.caixa((x, -.10, z), (.96, .12, 1.42), vid, 0)
                    if not t:
                        g.caixa((x, -.17, z), (.08, .06, 1.42), cl, 0)
                        g.caixa((x, -.17, z + .12), (.96, .06, .08), cl, 0)
                    if est == 0 and lado == 0:
                        g.caixa((x, -.26, z - .95), (1.30, .42, .30), esc, 0)
                        for b in range(3):
                            g.bola((x - .4 + .4 * b, -.30, z - .74), .22, f((LIMA, ROSA, MATA)[(b + j) % 3], t), 0, b, 1)
                    if est == 1 and not t:
                        g.caixa((x - .80, -.08, z), (.30, .10, 1.55), esc, .02, seg=1)
                        g.caixa((x + .80, -.08, z), (.30, .10, 1.55), esc, .02, seg=1)
        if liso:
            pass
        elif i % 5 in (1, 3):
            prisma(k, (0, d / 2, h + .15), w, d, w * .42, f(tel, t), .35)
        elif i % 5 == 4:
            k.cilindro((0, d / 2, h + 1.1), w * .36, 2.0, cl, None, 0, lados=16)
            k.bola((0, d / 2, h + 2.1), (w * .38, w * .38, w * .34), f(tel, t), 0, 0, 3)
            k.cilindro((0, d / 2, h + 2.1 + w * .42), .10, 1.4, f(MOST, t), .03, 0, lados=8)
        else:
            k.caixa((0, .10, h + .5), (w, .22, .8), par, 0)
            k.cilindro((w * .2, d * .55, h + 1.5), 1.0, 1.9, f(tel, t), None, 0, lados=14)
            k.cilindro((w * .2, d * .55, h + 2.8), 1.15, .8, f(CREME, t), .05, 0, lados=14)
        if loja:
            k.caixa((0, -.05, 1.6), (w - .7, .16, 2.6), vid, 0)
            for x in (-w / 2 + .35, 0, w / 2 - .35):
                k.caixa((x, -.12, 1.6), (.34, .26, 3.1), cl, .04 if not t else 0, seg=1)
            k.caixa((w * .22, -.16, 1.2), (1.2, .14, 2.3), f(tel, t), .03 if not t else 0, seg=1)
            if t:
                k.caixa((0, -.7, 2.9), (w - .4, 1.4, .25), f(tel, t), 0, (16, 0, 0))
            else:
                ab = 10
                for b in range(ab):                                       # toldo listrado, uma tira por gomo
                    k.caixa((-w / 2 + .3 + (w - .6) * (b + .5) / ab, -.78, 2.92), ((w - .6) / ab, 1.6, .12), f(tel) if b % 2 else cl, 0, (20, 0, 0))
    return molde(("predio", w, d, n, i, t, loja, liso), fn)


def arvore(i=0, t=0):
    def fn(k):
        k.cilindro((0, 0, 1.0), .20, 2.1, f("8A5A3C", t), .14, 0, lados=8)
        v = (LIMA, MATA, "6DBB55")[i % 3]
        for a, b, z, r in ((0, 0, 3.0, 1.15), (.75, .2, 2.5, .75), (-.72, -.2, 2.6, .80), (.1, .1, 3.95, .75)):
            k.bola((a, b, z), r, f(v, t), .08, i, 2)
    return molde(("arv", i % 3, t), fn)


def nuvem(i=0):
    def fn(k):
        r = random.Random(i)
        for j in range(8):
            x = (j - 3.5) * .62
            q = 1.05 - abs(x) * .28
            k.bola((x, r.uniform(-.3, .3), q * .45 + r.uniform(0, .2)), (q, q * .8, q * .8), mat("luz", "FFF6EA", .9, forca=.32), 0, j, 3)
    return molde(("nuvem", i), fn)


def poste():
    def fn(k):
        p = f(INDIGO)
        k.cilindro((0, 0, 1.9), .07, 3.8, p, .05, 0, lados=8)
        k.cilindro((0, 0, .2), .18, .4, p, .12, 0, lados=8)
        for s in (-1, 1):
            k.caixa((s * .32, 0, 3.6), (.64, .07, .07), p, 0)
            k.bola((s * .62, 0, 3.78), .21, mat("luz", "FFE2A0", .5, forca=.9), 0, 0, 2)
    return molde("poste", fn)


def carro(c):
    def fn(k):
        almofada(k, (0, 0, .72), (.95, 2.0, .46), f(c), 6, 4)
        almofada(k, (0, .15, 1.28), (.80, 1.15, .46), f("34457F", 0, .3), 5, 4)
        almofada(k, (0, .15, 1.66), (.76, 1.0, .12), f(CREME), 5, 3)
        for x in (-.85, .85):
            for y in (-1.2, 1.25):
                k.cilindro((x, y, .38), .38, .26, f("23244A"), None, .04, (0, 90, 0), 16)
                k.cilindro((x * 1.14, y, .38), .18, .08, f(CREME), None, 0, (0, 90, 0), 12)
        for x in (-.6, .6):
            k.bola((x, -1.96, .80), .16, mat("luz", "FFF0C0", .5, forca=.6), 0, 0, 2)
            k.caixa((x, 1.97, .80), (.3, .08, .16), f(TIJOLO), 0)
    return molde(("carro", c), fn)


def balao(c, c2):
    def fn(k):
        for j in range(12):                                               # gomos
            bm = bmesh.new()
            a0, a1 = j * math.tau / 12, (j + 1) * math.tau / 12
            g = []
            for q in range(13):
                p = math.pi * q / 12
                r, z = math.sin(p) * (3 if p < 1.9 else 3 - .5 * (p - 1.9)), 3.4 * math.cos(p) - (.5 if q == 12 else 0)
                g.append([bm.verts.new((r * math.cos(a) * (1 if a != am else 1.05), r * math.sin(a) * (1 if a != am else 1.05), z)) for am in ((a0 + a1) / 2,) for a in (a0, am, a1)])
            for a, b in zip(g, g[1:]):
                for i in range(2):
                    bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            k.por("Gomo", bm, f(c if j % 2 else c2), liso=0)
        k.caixa((0, 0, -5.6), (1.2, 1.2, .9), f("8A5A3C"), .1)
        for x in (-.5, .5):
            for y in (-.5, .5):
                k.tubo([(x, y, -5.2), (x * 1.3, y * 1.3, -3.3)], .03, f(INDIGO), lados=2, suave=False)
    return molde(("balao", c, c2), fn)


def luz(k, hora="dia"):
    if hora == "dia":
        k.luz('SUN', 3.9, "FFE4B8", (-9, -8, 11), (0, 0, 0), angle=.012)
        pecas.ceu([(0, "FFE9CF"), (.10, "BFE6FA"), (.32, "5FB0F2"), (1, "2566CF")], "FFFFFF", 1.0, 1.0)
        return dict(metropole.AR, exposicao=-.20, rebate="E9DCEB", ambiente=.62, sombra=110, acab=dict(brilho=.05, limiar=1.4, vinheta=.14, sat=1.24))
    k.luz('SUN', 4.2, "FFB978", (-12, -9, 8), (0, 0, 0), angle=.014)
    pecas.ceu([(0, "FFD79A"), (.12, "FFA97E"), (.34, "D977A6"), (.7, "6A58B8"), (1, "3B3D92")], "FFD9C2", 1.0, 1.0)
    return dict(metropole.AR, exposicao=-.10, rebate="C9A6DC", ambiente=.66, sombra=130, acab=dict(brilho=.07, limiar=1.3, vinheta=.20, sat=1.24))


def _luzes(k):
    return {o.name: o for o in k.col.objects if o.type == 'LIGHT'}


def rua_base(k, fim=46, agarrado=()):
    """Rua ao longo de +Y (pista |x| < 4, calcada ate 7, predios em 7)."""
    k.caixa((0, 60, -.45), (400, 400, .3), f("9CCB6A"), 0)
    k.caixa((0, fim / 2 - 14, -.10), (8, fim + 40, .2), f("6D6F9A"), 0)
    for s in (-1, 1):
        k.caixa((s * 5.6, fim / 2 - 14, 0), (3.2, fim + 40, .36), f("F0DDBB"), .05, seg=1)
        k.caixa((s * 4.06, fim / 2 - 14, .02), (.26, fim + 40, .38), f(CREME), .04, seg=1)
        for y in range(-30, int(fim) + 4, 3):                             # juntas da calcada
            k.caixa((s * 5.6, y, .182), (3.0, .07, .012), f("D9BF95"), 0)
        for y in range(-8, int(fim), 9):
            por(k, poste(), (s * 4.7, y + 2, .18), 0)
            por(k, arvore(y + s), (s * 5.0, y + 6.5, .16), y * 31, .92)
    for y in range(-28, int(fim), 4):
        k.caixa((0, y, .005), (.22, 2.0, .02), f(CREME), 0)
    for x in range(-3, 4):
        k.caixa((x * 1.12, 3.5, .006), (.62, 3.2, .02), f(CREME), 0)
    for s in (-1, 1):
        y, j = -20, 0
        while y < fim:
            w = (7.4, 6.2, 8.4)[(j + (s > 0)) % 3]
            g = bool(agarrado) and y < agarrado[1] and y + w > agarrado[0]  # telhado reto e altura certa onde a criatura poe a mao
            por(k, predio(w, 8, 4 if g else (2, 4, 3, 5)[(j * 3 + (s > 0)) % 4], (j * 3 + (4 if s > 0 else 0)) % 40, 0, True, g), (s * 7.2, y + w / 2, .1), -90 * s)
            y += w + .15
            j += 1


def shortcidade(hora):
    """A: rua colorida que termina numa encosta de casas com o farol-relogio no alto; bonde suspenso cruza a rua."""
    k = pecas.Kit("SHORTS_A")
    rua_base(k, 44)
    r = random.Random(4)
    for z in range(6):                                                    # encosta: seis degraus de casas, cada um mais claro
        y, h, t = 50 + 9 * z, 5.5 * z + 1.5, .06 + .07 * z
        larg = 70 - 8 * z
        almofada(k, (0, y + 26, h / 2 - 6), (larg / 2, 28, h / 2 + 6), f((LIMA, "6DBB55")[z % 2], t), 6, 4)
        x, j = -larg / 2 + 4, z
        while x < larg / 2 - 4:
            w = r.choice((5, 6, 7))
            if abs(x + w / 2) > 3.4 or z == 5:
                if z < 5:
                    por(k, predio(w, 6, r.choice((1, 2, 2, 3)), (j * 5 + z) % 24, round(t, 2), False), (x + w / 2, y + 1, h - .3), 0)
            x += w + r.uniform(.2, 1.4)
            j += 1
        if z:
            for d in range(9):                                            # escadaria central
                k.caixa((0, y - .4 - .75 * (8 - d) + 1.4, h - 5.5 + 5.5 * (d + 1) / 9 - 2.6), (5, .8, 5.6), f(CREME if d % 2 else MOST, t), 0)
        for s in (-1, 1):
            por(k, arvore(z, round(t, 2)), (s * 4.6, y - .5, h - .3), z * 40, 1.3)
    q = k.dentro(k.grupo((0, 103, 28)))                                   # farol-relogio
    t = .40
    for z, r0, r1, a, c in ((8, 7, 5.6, 18, CORAL), (23, 5.4, 4.6, 12, CREME), (33, 4.4, 4.0, 8, CORAL)):
        q.cilindro((0, 0, z), r0, a, f(c, t), r1, 0, lados=24)
        q.cilindro((0, 0, z + a / 2), r1 + .9, .9, f(MOST, t), None, 0, lados=24)
    q.cilindro((0, -5.1, 23), 3.6, .8, f(MOST, t), None, 0, (90, 0, 0), 28)
    q.cilindro((0, -5.5, 23), 3.0, .6, mat("luz", "FFF3D0", .9, forca=.6), None, 0, (90, 0, 0), 28)
    q.caixa((0, -6.0, 24.1), (.4, .2, 2.4), f(INDIGO, t), 0), q.caixa((.8, -6.0, 23), (1.8, .2, .4), f(INDIGO, t), 0)
    q.cilindro((0, 0, 39.5), 3.0, 4.6, mat("luz", "FFE08A", .6, forca=.9), None, 0, lados=16)
    q.bola((0, 0, 41.5), (4.6, 4.6, 4.2), f(TURQ, t), 0, 0, 3), q.cilindro((0, 0, 47.5), .3, 5, f(MOST, t), .05, 0, lados=8)
    b = k.dentro(k.grupo((0, 27, 0)))                                     # bonde suspenso
    for s in (-1, 1):
        b.caixa((s * 6.4, 0, 5.4), (.7, .7, 10.8), f(INDIGO), .08, seg=1)
        b.caixa((s * 5.4, 0, 10.2), (2.6, .5, .5), f(INDIGO), 0, (0, s * 40, 0))
    b.caixa((0, 0, 11.1), (90, 1.0, .7), f(INDIGO), .08, seg=1)
    for j, x in enumerate((-6.6, -.2, 6.2)):
        almofada(b, (x - 1.2, 0, 9.0), (3.0, 1.35, 1.35), f(CORAL), 6, 4)
        [b.caixa((x - 1.2 + d, 0, 9.3), (.95, 2.80, .95), f("34457F", 0, .3), .06, seg=1) for d in (-1.95, -.65, .65, 1.95)]
        b.caixa((x - 1.2, 0, 8.2), (5.7, 2.76, .22), f(CREME), 0)
        for d in (-1.6, 1.6):
            b.caixa((x - 1.2 + d, 0, 10.5), (.3, .3, .9), f(INDIGO), 0)
    for y, z in ((9, 8.2), (17, 7.6)):                                    # bandeirinhas
        for j in range(17):
            u = j / 16
            bm = bmesh.new()
            v = [bm.verts.new(p) for p in ((-.32, 0, 0), (.32, 0, 0), (0, 0, -.7))]
            bm.faces.new(v), bm.faces.new([bm.verts.new(q.co + Vector((0, .02, 0))) for q in reversed(v)])
            k.por("Band", bm, f((CORAL, MOST, TURQ, CREME, ROSA)[j % 5]), (-6.8 + 13.6 * u, y, z - 5.2 * u * (1 - u)), liso=0)
        k.tubo([(-6.8 + 13.6 * u / 8, y, z - 5.2 * u / 8 * (1 - u / 8)) for u in range(9)], .025, f(INDIGO), lados=2)
    por(k, carro(MOST), (-2.1, 13, 0), 180), por(k, carro(TURQ), (2.1, 20, 0), 0)
    por(k, balao(CORAL, CREME), (-10, 62, 40), 0, 1.25), por(k, balao(MOST, TURQ), (13, 80, 55), 0, 1.3), por(k, balao(AZUL, ROSA), (-17, 95, 66), 0, 1.2)
    for i, (x, y, z, e) in enumerate(((22, 120, 62, 8), (-30, 130, 50, 9), (6, 150, 92, 10), (-24, 150, 104, 8), (38, 150, 84, 9))):
        por(k, nuvem(i), (x, y, z), 0, e)
    return luz(k), _luzes(k), None


def shortmonstro(hora):
    """B: a mesma cidade ao entardecer, com o colosso atras dos predios."""
    k = pecas.Kit("SHORTS_B")
    rua_base(k, 30, (15, 27))
    r = random.Random(8)
    for x in range(-70, 71, 9):
        for y in (74, 90):
            por(k, predio(8, 8, r.randrange(3, 7), r.randrange(24), .30 if y < 80 else .42, False), (x, y, 0))
    for s in (-1, 1):
        for y in range(34, 70, 9):
            por(k, predio(8, 8, r.randrange(2, 5), r.randrange(24), .1, False), (s * (24 + r.uniform(0, 3)), y, 0), -90 * s)
    por(k, carro(CORAL), (-2.5, 17, 0), 150), por(k, carro(TURQ), (2.5, 13, 0), 24)
    for j in range(16):                                                   # telhas e pedacos caindo dos telhados agarrados
        k.caixa((r.uniform(-6.5, 6.5), r.uniform(13, 22), r.uniform(4, 13)), [r.uniform(.25, .7) for _ in range(3)], f(r.choice((TIJOLO, CREME, CORAL))), .03, [r.uniform(0, 90) for _ in range(3)], 1)
    for i, (x, y, z, e) in enumerate(((-34, 100, 30, 9), (36, 105, 42, 10), (-30, 110, 74, 9), (24, 120, 88, 8))):
        por(k, nuvem(i), (x, y, z), 0, e)
    return luz(k, "tarde"), _luzes(k), None


# ---- criaturas gigantes: poucas almofadas grandes, detalhe so na cara e nas maos, uma malha por junta ----------
def olho(k, c, r, mira=(0, -1, 0), palpebra=.35, cor=VIOLETA):
    k = k.dentro(k.grupo(c))
    d = Vector(mira).normalized()
    k.bola((0, 0, 0), r, f("FFF1C9", 0, .6), 0, 0, 4)
    k.bola(d * r * .30, r * .80, mat("luz", MOST, .6, forca=.55), 0, 0, 4)
    k.bola(d * r * .62, r * .54, f("1A1638", 0, .5), 0, 0, 3)
    k.bola(d * r * 1.02 + Vector((r * .22, 0, r * .26)), r * .15, mat("luz", "FFFFFF", .5, forca=1), 0, 0, 2)
    if palpebra:
        criaturas.metade(k, (r * 1.10,) * 3, 1 - 2 * palpebra, True, f(cor), f(INDIGO), seg=32)


class Colosso(criaturas.Criatura):
    """Guardiao de 46 m: corpo de bloco macio, tres olhos, chifres de lua e um jardim nos ombros."""

    def montar(self):
        r = random.Random(3)
        pele, pele2, placa, chi = f(VIOLETA), f("4A3E8C"), f(LILAS), f(CREME)
        c = self.junta("corpo", (0, 0, 0))
        almofada(c, (0, 0, 13), (13.5, 9.5, 15), pele, 3.2, 5, rel=.05)
        almofada(c, (0, 1, 24), (17, 10, 8.5), pele2, 3.4, 5, rel=.05, sem=2)
        for i in range(5):                                                # placas da barriga
            almofada(c, (0, -9.2 - .25 * (2 - abs(i - 2)), 6 + 4.0 * i), (7.4 - .5 * abs(i - 2), 1.5, 1.8), placa, 4, 3)
        for s in (-1, 1):
            almofada(c, (s * 13, 0, 30.5), (6.2, 6.5, 3.0), f(MATA), 3, 4, rel=.10, sem=s + 3)
            for j in range(9):
                por(c, arvore(j), (s * 13 + r.uniform(-4, 4), r.uniform(-4.5, 4), 32.6), j * 50, r.uniform(1.0, 1.7))
            for j in range(4):
                almofada(c, (s * (9 + 2.2 * j), -8.6 + .5 * j, 24 + 1.6 * (j % 2)), (.8, .5, .8), chi, 3, 2)
        por(c, predio(5, 5, 1, 1), (13.5, -3.5, 32.4), 10, .7)
        h = self.junta("cabeca", (0, -5.5, 33), "corpo")
        almofada(h, (0, 0, 2.5), (10.2, 7.6, 7.6), pele, 3.4, 5, rel=.03)
        almofada(h, (0, -5.3, -2.2), (7.6, 3.2, 2.7), f("2A1238"), 3.4, 4)          # boca
        almofada(h, (0, -7.0, -3.6), (4.6, 1.9, 1.3), f(CORAL), 3, 4)
        for j in range(6):
            almofada(h, (-5.2 + 2.08 * j, -8.4 + .11 * (j - 2.5) ** 2, -.7), (.82, .5, 1.0 + .3 * (j in (0, 5))), chi, 5, 3)
        m = self.junta("mand", (0, 0, -4.4), "cabeca")
        almofada(m, (0, -3.2, -1.2), (8.6, 6.0, 2.4), pele2, 3.4, 4)
        for j in range(5):
            almofada(m, (-4.2 + 2.1 * j, -8.5 + .13 * (j - 2) ** 2, 1.3), (.74, .5, 1.0 + .5 * (j in (0, 4))), chi, 5, 3)
        olho(h, (0, -6.9, 4.4), 2.7, (0, -.72, -.70), .30)
        for s in (-1, 1):
            olho(h, (s * 5.7, -6.1, 3.7), 1.75, (-.05 * s, -.72, -.70), .32)
            almofada(h, (s * 3.0, -7.4, 7.6), (3.4, 1.4, 1.0), pele2, 3, 3, (0, s * 14, 0))
            for j in range(11):                                           # chifre de lua, aneis repetidos
                a, q = math.radians(-20 + 13.5 * j), 2.5 * (1 - j / 11.5)
                almofada(h, (s * (8.5 + 7.4 * math.cos(a) - 3.4), .5, 7.8 + 9.2 * math.sin(a)), (q, q, 1.35), f(CORAL) if j % 3 == 2 else chi, 2.6, 3, (0, -s * math.degrees(a) * .9, 0))
            b = self.junta("braco" + ("E" if s < 0 else "D"), (s * 16.5, -2, 25), "corpo")
            ombro, cot, mao = Vector((0, 0, 0)), Vector((s * 1.0, -10, -1.5)), Vector((-s * 6.4, -23, -7.6))
            for a, e, g in ((ombro, cot, 5.4), (cot, mao, 4.3)):
                v = e - a
                o = almofada(b, (a + e) / 2, (g, g, v.length / 2 + 2.2), pele if g > 5 else pele2, 3, 4)
                o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
            almofada(b, mao, (3.7, 4.6, 2.2), pele, 3.4, 4)
            for j in range(4):                                            # dedos agarrando a beirada
                y = -3.45 + 2.3 * j
                almofada(b, mao + Vector((-s * 3.6, y, -.2)), (1.7, 1.0, 1.15), pele, 4, 3)
                almofada(b, mao + Vector((-s * 4.9, y, -2.6)), (1.15, 1.02, 3.0), pele, 4, 3)
                almofada(b, mao + Vector((-s * 5.3, y, -5.6)), (.62, .62, 1.05), chi, 3, 2)

    def pose(self, fr, u, t, e):
        resp = math.sin(t * 1.4)
        self.por(fr, "corpo", (0, 0, .3 * resp))
        self.por(fr, "cabeca", (0, 0, .2 * resp), (e.get("cabeca", 0) + 1.2 * resp, e.get("tomba", 0), 0))
        self.por(fr, "mand", rot=(e.get("boca", 10) + 2 * resp, 0, 0))
        for s in "ED":
            self.por(fr, "braco" + s, (0, 0, -.3 * resp))


def helice(k, voltas, r0, r1, z0, z1, base, mats, piso, seg=48):
    """Casco em caracol: um unico passeio em espiral, muro listrado por fora. Devolve onde(a, u) -> ponto no passeio."""
    A = voltas * math.tau
    R = lambda a: r0 + (r1 - r0) * min(1, max(0, a) / A) ** 1.18
    Z = lambda a: z0 + (z1 - z0) * min(1, max(0, a) / A) ** 1.05
    n = int(voltas * seg)
    bm, bp = bmesh.new(), bmesh.new()
    pt = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
    for i in range(n):
        a, b = A * i / n, A * (i + 1) / n
        for q in range(3):                                                # muro com barriga
            def m(x, v):
                e, d = Z(x), (Z(x - math.tau) if x >= math.tau else base)
                return bm.verts.new(pt(x, R(x) + .55 * math.sin(math.pi * v), d + (e - d) * v))
            v0, v1 = q / 3, (q + 1) / 3
            bm.faces.new((m(a, v0), m(b, v0), m(b, v1), m(a, v1))).material_index = (i // 6) % 2
        bp.faces.new([bp.verts.new(pt(*x)) for x in ((a, R(a), Z(a)), (b, R(b), Z(b)), (b, max(0, R(b + math.tau) - .1), Z(b)), (a, max(0, R(a + math.tau) - .1), Z(a)))])
    for q, m in ((bm, mats), (bp, piso)):
        bmesh.ops.remove_doubles(q, verts=q.verts, dist=1e-4)
        k.por("Casco", q, m, liso=30)
    return lambda a, u: Vector(pt(a, R(a) + (R(a + math.tau) - R(a)) * u, Z(a))), A


def casinha(i):
    """Casa da cidade-criatura: 1 m aqui = 8 m de verdade."""
    def fn(k):
        c, tel = FACH[i % 8], TELHA[(i * 3) % 5]
        w, d, h = (1.15, 1.3, 1.0)[i % 3], 1.05, (1.2, 1.9, 1.5, 2.4)[i % 4]
        k.caixa((0, 0, h / 2), (w, d, h), f(c), .04, seg=1)
        k.caixa((0, 0, h), (w + .1, d + .1, .09), f(CREME), 0)
        for j in range(2):
            for q in range(int(h / .62)):
                for lado in (-1, 1):
                    k.caixa((-.27 + .54 * j, lado * (d / 2 + .01), .40 + .60 * q), (.27, .05, .34), f(CREME if c != CREME else CORAL), 0)
                    k.caixa((-.27 + .54 * j, lado * (d / 2 + .03), .40 + .60 * q), (.19, .05, .26), f("34457F", 0, .4), 0)
        if i % 4 == 3:
            k.cilindro((0, 0, h + .55), w * .60, 1.1, f(tel), .02, 0, lados=10)
        else:
            prisma(k, (0, 0, h + .04), w, d, .62, f(tel), .10)
            k.caixa((w * .25, .2, h + .5), (.16, .16, .5), f(CREME), 0)
    return molde(("casinha", i), fn)


def shortcaracol(hora):
    """C: cidade em espiral no casco de um caracol colossal que atravessa o mar. A cabeca olha para -Y."""
    k, r = pecas.Kit("SHORTS_C"), random.Random(11)
    k.caixa((0, 0, -.6), (1600, 1600, .4), f("22A7B8", 0, .55), 0)
    pele, pele2 = f(VIOLETA), f(LILAS)
    almofada(k, (0, 1, .3), (9.6, 21, 2.6), pele2, 2.6, 5, rel=.05)
    almofada(k, (0, 1, 1.6), (8.2, 18, 3.4), pele, 2.6, 5, rel=.04)
    for j in range(5):                                                    # pescoco subindo
        u = j / 4
        almofada(k, (0, -14.5 - 5.0 * u, 2.6 + 5.2 * u * u), (5.6 - 1.0 * u, 3.8, 4.0 - .4 * u), pele, 2.8, 4)
    almofada(k, (0, -21.5, 9.0), (5.4, 4.4, 4.1), pele, 3.2, 5)
    almofada(k, (0, -25.4, 7.4), (3.3, .7, .30), f("2A1238"), 2.4, 3)        # sorriso
    for s in (-1, 1):
        for j in range(6):
            u = j / 5
            almofada(k, (s * (2.6 + 1.7 * u), -22 - 1.2 * u, 12 + 4.6 * u), (.95 - .2 * u,) * 2 + (.8,), pele2 if j % 2 else pele, 2.6, 3)
        olho(k, (s * 4.5, -23.6, 18.4), 2.1, (s * .1 - .25, -.86, .42), .28)
        almofada(k, (s * 3.4, -25.3, 9.0), (.75, .4, .5), f(ROSA), 2.4, 3)
        for j in range(8):                                                # saia listrada junto da agua
            almofada(k, (s * (8.6 - .05 * (j - 4) ** 2), -10 + 3.4 * j, .9), (1.5, 1.25, .9), pele2, 3, 3)
    onde, A = helice(k, 4.1, 14.6, 2.8, 5.0, 25.5, 2.0, [f(CREME), f(CORAL)], f("F0DDBB"))
    a, i = .25, 0
    while a < A - .5:                                                     # casas viradas para fora, arvores e mureta na beirada
        rr = onde(a, 0).xy.length
        p = onde(a, .66)
        if i % 9 != 5:
            por(k, casinha(i * 7 % 24), p, math.degrees(a) + 90, r.uniform(1.15, 1.5))
        else:
            por(k, arvore(i), p, 0, .55)
        if i % 2:
            por(k, arvore(i // 2), onde(a + .5 / rr, .17), i * 40, r.uniform(.24, .36))
        a += 1.78 / p.xy.length
        i += 1
    n = int(A * 9)
    for j in range(n):
        q = A * j / n
        k.caixa(onde(q, .03) + Vector((0, 0, .14)), (.12, .12, .34), f(CREME), 0)
    t = k.dentro(k.grupo((0, 0, 25.2), 0, .82))                                   # farol: o mesmo da cidade da imagem A
    t.cilindro((0, 0, 0), 3.2, 1.0, f(CREME), None, .1, lados=24)
    for z, r0, r1, q, c in ((2.3, 1.7, 1.35, 4.4, CORAL), (6.2, 1.3, 1.1, 3.2, CREME), (8.8, 1.05, .95, 2, CORAL)):
        t.cilindro((0, 0, z), r0, q, f(c), r1, 0, lados=20), t.cilindro((0, 0, z + q / 2), r1 + .25, .24, f(MOST), None, 0, lados=20)
    t.cilindro((0, 0, 10.7), .75, 1.5, mat("luz", "FFE08A", .6, forca=1.1), None, 0, lados=14)
    t.bola((0, 0, 11.4), (1.2, 1.2, 1.15), f(TURQ), 0, 0, 3), t.cilindro((0, 0, 13), .08, 1.5, f(MOST), .02, 0, lados=6)
    for q0 in (3.95, 10.1):                                               # cachoeiras
        for a0, z1 in ((q0, None), (q0 + math.tau, None)):
            p, b = onde(a0, 0), onde(a0 - math.tau, .1) if a0 > math.tau else None
            z = b.z if b else 1.0
            d = Vector((math.cos(a0), math.sin(a0), 0))
            o = k.caixa(p + d * .75 - Vector((0, 0, (p.z - z) / 2)), (.40, 1.1, p.z - z + .2), f("A9E6F5", 0, .5), .1, (0, 0, math.degrees(a0)))
    esp, raso = f("EAFBF8", 0, .8), f("5CCFCB", 0, .7)
    k.bola((0, 1, -.47), (17, 31, .10), raso, .10, 3, 4)                   # agua rasa e clara em volta, depois a espuma encostada no corpo
    for j in range(110):
        w = j * math.tau / 110
        q = 1.0 + .05 * math.sin(5 * w) + .03 * math.sin(11 * w)
        k.bola((10.3 * q * math.cos(w), 1 + 22.0 * q * math.sin(w), -.36), (1.0 + .4 * math.sin(7 * w), 1.1, .16), esp, .2, j, 2)
    for j in range(90):                                                   # rastro continuo
        y = 23 + j * 1.3
        for s in (-1, 1):
            k.bola((s * (5 + .30 * (y - 23)) + r.uniform(-.5, .5), y, -.40), (1.1, 1.7, .10), esp, .2, j, 2)
    for j in range(150):                                                  # marolas
        x, y = r.uniform(-90, 90), r.uniform(-50, 170)
        if abs(x) > 15 or abs(y) > 28:
            k.bola((x, y, -.41), (r.uniform(.8, 2.6), .16, .05), f("7FDDE0", 0, .6), 0, j, 1)
    for x, y, e in ((-38, 26, 1.0), (44, 60, 1.5), (-60, 92, 2.0), (22, 112, 1.6), (30, 8, .7)):
        g, t0 = k.dentro(k.grupo((x, y, 0), x, e)), round(min(.5, max(0, y) / 220), 2)
        almofada(g, (0, 0, -.6), (9.5, 7.5, .7), f("F6DFA8", t0), 2.4, 4)
        almofada(g, (0, 0, 1), (7.5, 5.8, 2.6), f(LIMA, t0), 2.6, 4, rel=.12, sem=int(e * 10))
        for j in range(9):
            por(g, arvore(j, t0), (r.uniform(-5, 5), r.uniform(-3.5, 3.5), 3.0), 0, r.uniform(.5, .9))
        for j in range(4):
            por(g, casinha(j * 5 % 24), (-4 + 2.4 * j, -3.6, 2.9), 0, 1)
    def barco(q):
        almofada(q, (0, 0, .1), (.7, 1.7, .45), f("8A5A3C"), 2.6, 3)
        q.cilindro((0, 0, 1.6), .06, 3.0, f(INDIGO), None, 0, lados=6)
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((0, .1, .7), (0, 1.5, .7), (0, .1, 3.1))]
        bm.faces.new(v), bm.faces.new([bm.verts.new(x.co + Vector((.05, 0, 0))) for x in reversed(v)])
        q.por("Vela", bm, f(CREME), liso=0)
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((0, -.1, .7), (0, -1.2, .7), (0, -.1, 2.6))]
        bm.faces.new(v), bm.faces.new([bm.verts.new(x.co + Vector((.05, 0, 0))) for x in reversed(v)])
        q.por("Vela", bm, f(CORAL), liso=0)
    for x, y, g in ((-17, -20, 30), (17, -13, -40), (24, 24, 70), (-24, 6, 10), (-19, -27, 60), (36, 34, 20)):
        por(k, molde("barco", barco), (x, y, -.2), g, 1.15)
    for j, (x, y, h, w) in enumerate(((-190, 420, 34, 60), (-105, 450, 52, 55), (-20, 470, 38, 70), (70, 450, 58, 60), (150, 430, 40, 60), (235, 420, 50, 60))):
        almofada(k, (x, y, 0), (w, 40, h), f((AZUL, VIOLETA)[j % 2], .50), 1.7, 4, rel=.14, sem=j)
    for i, (x, y, z, e) in enumerate(((-26, 30, 17, 3.6), (27, 36, 25, 4.2), (-52, 90, 26, 8), (62, 110, 32, 9), (-10, 170, 34, 11), (-110, 200, 40, 14), (110, 220, 44, 14))):
        por(k, nuvem(i % 5), (x, y, z), 0, e)
    aj = luz(k)
    pecas.ceu([(0, "8FD0F5"), (.12, "62B4F0"), (.4, "3F8DE3"), (1, "2566CF")], "FFFFFF", 1.0, 1.0)   # vista de cima: horizonte ja azul
    return aj, _luzes(k), None


# ---- personagem ------------------------------------------------------------------------------------------------
def _roupa_shorts(self):
    """Moletom de blocos: barra, punhos, capuz, bolso; cachecol e mochila opcionais. Nada alem do que se le no celular."""
    c, U = self.cfg, {"UpperTorso": 1.0}
    T, B = figurino.TOR, figurino.bloco
    m = Malha()
    B(m, 0, 0, T[0] + .026, T[1] + .030, .635, T[3] + .006, {"UpperTorso": .8, "LowerTorso": .2}, r=.05, q=.03, idx=0)
    B(m, 0, 0, T[0] + .036, T[1] + .040, .625, .685, {"UpperTorso": .5, "LowerTorso": .5}, r=.05, q=.014, idx=1, passo=.02)
    B(m, 0, -T[1] - .034, .165, .014, .72, .86, U, r=.03, q=.012, idx=1, passo=.02)
    self._punhos(m, 1, .10, .06, .012)
    self._barra(m, 2)
    self._ob(m, "Moletom", [f(c["manga"]), f(c["detalhe"]), f(c["calca_clara"])])
    if c.get("cachecol"):
        m = Malha()
        B(m, 0, 0, .215, .205, 1.185, 1.285, {"UpperTorso": .6, "Head": .4}, r=.09, q=.035, idx=0)
        B(m, .12, -T[1] - .040, .062, .026, .90, 1.23, U, r=.024, q=.014, idx=0)
        self._ob(m, "Cachecol", [f(c["cachecol"])])
    if c.get("mochila"):
        m = Malha()
        B(m, 0, T[1] + .125, .205, .105, .70, 1.17, U, r=.06, q=.05, idx=0)
        B(m, 0, T[1] + .235, .145, .030, .74, .93, U, r=.03, q=.02, idx=1)
        B(m, 0, T[1] + .13, .212, .112, 1.03, 1.075, U, r=.06, q=.012, idx=1, passo=.02)
        for s in (-1, 1):
            m.caminho([(s * .19, T[1] + .03, 1.20), (s * .20, 0, 1.245), (s * .20, -T[1] - .028, 1.16), (s * .215, -T[1] - .022, .90), (s * .27, 0, .76)], [(0, .036), (1, .036)], U, 1, 8, 24, achatar=.4, up=(0, 0, 1))
        self._ob(m, "Mochila", [f(c["mochila"]), f(CREME)])


def fosco_rosto(cls):
    base = cls.__init__

    def novo(self, p):
        base(self, p)
        if p.cfg.get("shorts"):
            self.preto, self.branco, self.sobr = f("17132E", 0, .95), f("FFFDF4", 0, .9), f(p.cfg["sobrancelha"], 0, .95)
    cls.__init__ = novo


_HX = dict(roupa="shorts", shorts=True, rug_cabelo=.9, mechas=[])
ELENCO = {
    "TAMI": dict(_HX, nome="TAMI", pele="C98658", sobrancelha="24204E", cor_cabelo="34307A", camisa=CREME, manga=MOST, detalhe="E09A1E", calca="3B6FC4", calca_clara="7FA8EA", tenis=CORAL,
                 cachecol=CORAL, mochila=TURQ, escala=.94,                        # topete de blocos: tres volumes grandes
                 volumes=[(0, .10, .86, 1.10, 1.10, .42, 3.4), (0, .62, .10, 1.10, .56, .95, 3.4), (-.18, -.78, 1.14, .92, .52, .40, 3), (.55, -.30, 1.38, .58, .62, .34, 3), (.98, .10, .30, .16, .50, .50, 3), (-.98, .10, .30, .16, .50, .50, 3)]),
    "GUTO": dict(_HX, nome="GUTO", pele="F0BD94", sobrancelha="C9C4BC", cor_cabelo="E9E4DA", camisa=CREME, manga=AZUL, detalhe="2C5CB4", calca="6B5A4A", calca_clara="8F7C68", tenis="5A3A2C", escala=.92, curva=9,
                 volumes=[(0, .58, .20, 1.10, .60, .70, 3), (1.0, .10, .10, .18, .60, .42, 3), (-1.0, .10, .10, .18, .60, .42, 3), (0, -1.02, -.36, .52, .16, .14, 3)]),
    "BEL": dict(_HX, nome="BEL", pele="8A5636", sobrancelha="1C100B", cor_cabelo="3A1E18", camisa=CREME, manga=ROSA, detalhe="D96C86", calca=TURQ, calca_clara="7FD6CB", tenis=CREME, escala=.68,
                volumes=[(0, .10, .84, 1.10, 1.10, .42, 3.2), (0, .60, .20, 1.10, .56, .80, 3.2), (.92, .30, 1.20, .52, .52, .52, 2.4), (-.92, .30, 1.20, .52, .52, .52, 2.4), (0, -.90, 1.0, .9, .30, .26, 3)]),
    "RUI": dict(_HX, nome="RUI", pele="E0A578", sobrancelha="5A2412", cor_cabelo="B8482A", camisa=CREME, manga="2C8C88", detalhe=CREME, calca=INDIGO, calca_clara="4A4C86", tenis=MOST, escala=1.06,
                volumes=[(0, .10, .90, 1.10, 1.12, .44, 3.4), (0, .62, .20, 1.08, .54, .80, 3.4), (0, -.70, 1.20, 1.0, .5, .34, 3)]),
}


def registrar():
    figurino.Personagem._roupa_shorts = _roupa_shorts
    fosco_rosto(figurino.Rosto)
    figurino.FICHAS.update(ELENCO)
    criaturas.ESPECIES["COLOSSO"] = Colosso
    for n, fn in (("shortcidade", shortcidade), ("shortmonstro", shortmonstro), ("shortcaracol", shortcaracol)):
        episodio.CENARIOS[n] = fn
        for h in ("dia", "tarde"):
            episodio.ATOR[f"{n}_{h}"] = ((9 if n == "shortcidade" else 0, "FFE6C8", 1), (40 if n != "shortcaracol" else 0, "FFD9A8", 1))
