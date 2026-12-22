"""Tres quadros-chave da direcao artistica. Cada funcao monta a cena inteira e devolve os ajustes de acabamento."""
import math
import random

import bpy
from mathutils import Matrix, Vector

from . import figurino, pecas, recursos
from .estudio import apontar, cor
from .movimento import Humanoide, rx, ry, rz
from .pecas import Kit, mat

MONSTRO, BICICLETA, PLANTA = ("29d25984795b40d6bc9ad3169ea00472", "4cc719f387cb4cb4aea6e12a27e06e2e",
                              "e9832f38484f4f85b3f9081b51fa3799")


PALCO = False                                  # episodios da direcao automatica usam comodos fechados, com frente livre


def camera(loc, alvo, lente, foco=None, abertura=2.8, giro=0):
    d = bpy.data.cameras.new("Camera")
    d.sensor_fit, d.sensor_height, d.lens = 'VERTICAL', 24, lente
    o = bpy.data.objects.new("Camera", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    apontar(o, alvo)
    o.rotation_euler.rotate_axis('Z', math.radians(giro))
    if foco:
        d.dof.use_dof, d.dof.aperture_fstop = True, abertura
        d.dof.focus_distance = (Vector(foco) - Vector(loc)).length
    bpy.context.scene.camera = o
    return o


def asset(k, uid, altura, loc, giro=0, tombar=None):
    """Modelo estatico da biblioteca de originais, na altura pedida."""
    objs, _ = recursos.importar(uid)
    objs = recursos.soltar(objs, k.col)
    if tombar:
        for o in objs:
            pecas.girar(o, *tombar)
        bpy.context.view_layer.update()
    recursos.normalizar(objs, altura)
    g = k.grupo(loc, giro)
    for o in objs:
        if o.parent is None:
            o.parent = g
    return objs


def neblina(k, c, d, dens, hexa="FFFFFF", aniso=.3):
    o = k.caixa(c, d, mat("liso"), 0)
    m = bpy.data.materials.new("Neblina")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v, s = nt.nodes.new("ShaderNodeVolumeScatter"), nt.nodes.new("ShaderNodeOutputMaterial")
    v.inputs["Color"].default_value, v.inputs["Density"].default_value = cor(hexa), dens
    v.inputs["Anisotropy"].default_value = aniso
    nt.links.new(v.outputs[0], s.inputs["Volume"])
    o.data.materials[0] = m


# ---- 1. Rua de dia ----------------------------------------------------------------------------

def predio(k, loc, giro, larg, alt_terreo, andares, parede, moldura, toldo, placa, porta="2F5D57", sem=0):
    """Fachada olhando para -Y local, com loja no terreo."""
    g = k.dentro(k.grupo(loc, giro))
    h = alt_terreo + andares * 1.75
    par, mo = mat(*parede), mat("liso", moldura, .55)
    vid, esc = mat("liso", "3C6672", .10), mat("liso", porta, .45)
    g.caixa((0, 1.6, h / 2), (larg, 3.2, h), par, .02)
    base = mat("reboco", "8E8072", .85)
    g.caixa((0, -.03, .18), (larg + .02, .12, .36), base, .02)
    # terreo
    pw = 1.0
    vx, vw = -larg / 2 + (larg - pw - .55) / 2 + .2, larg - pw - .75
    g.caixa((vx, -.01, 1.28), (vw, .03, 1.55), mat("luz", "FFC98A", forca=.55), 0)
    g.caixa((vx, -.03, 1.28), (vw, .012, 1.55), mat("vidro", "E8F6F4"), 0)
    for i in range(4):
        g.caixa((vx - vw / 2 + vw * i / 3, -.07, 1.28), (.07, .10, 1.60), esc, .012)
    for z in (.46, 1.72, 2.08):
        g.caixa((vx, -.07, z), (vw + .10, .10, .07), esc, .012)
    g.caixa((vx, -.09, .30), (vw + .10, .10, .30), esc, .02)
    rnd = random.Random(sem)
    for i in range(int(vw / .22)):                            # vitrine
        g.bola((vx - vw / 2 + .16 + .22 * i, -.035, .60), (.085, .03, .06), mat("liso", rnd.choice(("D98A3D", "E3A44F", "C96F35")), .6), .1, i, 2)
    dx = larg / 2 - .2 - pw / 2
    g.caixa((dx, -.03, 1.12), (pw, .08, 2.18), esc, .02)
    g.caixa((dx, -.08, 1.42), (pw - .34, .03, 1.18), vid, .01)
    g.caixa((dx, -.085, .52), (pw - .34, .04, .40), mat("liso", porta, .3), .02)
    for s in (-1, 1):
        g.caixa((dx + s * (pw / 2 + .05), -.06, 1.15), (.10, .16, 2.30), mo, .015)
    g.cilindro((dx - pw / 2 + .12, -.13, 1.08), .022, .28, mat("metal", "E2B45A", .25))
    g.caixa((dx, -.22, .06), (pw + .2, .40, .12), mat("reboco", "B7A793", .8), .02)
    g.caixa((0, -.08, 2.62), (larg - .1, .14, .42), mat("liso", toldo[2], .5), .03)
    g.texto(placa, (0, -.165, 2.61), .28, mat("liso", "F8E9C8", .4))
    if toldo[0]:
        g.toldo((vx, -.10, 2.40), vw + .20, .85, mat("listras", toldo[0], .75, 1, toldo[1]), .36)
    g.caixa((0, -.06, alt_terreo - .06), (larg + .10, .30, .13), mo, .03)
    # andares
    n = max(2, round(larg / 1.35))
    for a in range(andares):
        z = alt_terreo + .95 + a * 1.75
        for i in range(n):
            x = -larg / 2 + larg * (i + .5) / n
            fl = (mat("liso", "8A4B32", .7), mat("folha", "5C8B3B", .7), mat("liso", "E2553F", .5), mat("liso", "F2C14B", .5),
                  mat("liso", "F1E4DA", .5)) if (i + a + sem) % 2 == 0 else None
            g.janela((x, -.01, z), .68, 1.02, mo, vid, mat("tecido", ("EBD9BC", "D9A08A", "BFD0C2")[(i + sem) % 3], .9), fl)
        if a < andares - 1:
            g.caixa((0, -.04, alt_terreo + (a + 1) * 1.75 + .02), (larg + .05, .14, .08), mo, .02)
    for i, (d, e) in enumerate(((.20, .16), (.34, .14), (.46, .10))):
        g.caixa((0, -.02 - d / 2 + .1, h + .07 + .13 * i), (larg + d, d + .2, e), mo, .025)
    for i in range(int(larg / .32)):
        g.caixa((-larg / 2 + .16 + .32 * i, -.10, h - .10), (.09, .16, .18), mo, .02)
    x = -larg / 2 + .09
    g.tubo([(x, -.10, 0), (x, -.10, h - .1)], .045, mat("metal", "7E5A40", .5), suave=False)
    for i in range(4):
        g.cilindro((x, -.10, .6 + i * h / 4), .06, .05, mat("metal", "7E5A40", .5))
    return g


def rua(atores=True):
    k = Kit("RUA")
    # chao
    k.caixa((2.55, 14, -.10), (4.3, 44, .06), mat("asfalto", "57504C", .9), 0)
    k.caixa((-1.45, 14, -.06), (3.5, 44, .12), mat("laje", "D9BE9A", .75, 1, "8E775D"), 0)
    k.caixa((6.3, 14, -.06), (3.2, 44, .12), mat("laje", "D3B793", .75, 1, "8E775D"), 0)
    pedra = mat("reboco", "CDBBA2", .8)
    for i in range(22):
        for x in (.36, 4.74):
            k.caixa((x, -5 + 1.5 * i, -.035), (.20, 1.48, .17), pedra, .035)
    tinta = mat("asfalto", "EDE3CF", .8, 1, "B9AB95")
    for i in range(7):
        k.caixa((.80 + .58 * i, 6.4, -.068), (.34, 1.7, .012), tinta, .003)
    for i in range(12):
        if not 3 < i < 5:
            k.caixa((2.55, -3 + 2.1 * i, -.068), (.12, 1.1, .010), mat("asfalto", "E9B949", .8, 1, "B58A35"), .003)
    k.cilindro((1.5, 2.6, -.066), .33, .014, mat("metal", "4A4542", .5))
    tij, reb = ("tijolo", "B5573A", .85, 1, "D8B79A"), ("reboco", "E9A25E", .9)
    predio(k, (-2.0, 1.1, 0), 90, 4.2, 2.95, 2, tij, "F1E2C4", ("2F7D68", "F6EBD3", "24584C"), "PADARIA", "24584C", 1)
    predio(k, (-2.0, 5.5, 0), 90, 4.4, 2.95, 3, ("reboco", "E8B56C", .9), "FAF0DB", ("C9432F", "F6EBD3", "8E2F26"), "FLORES", "8E2F26", 2)
    predio(k, (-2.0, 10.1, 0), 90, 4.6, 2.95, 2, ("reboco", "6FA08D", .9), "F4E7CD", ("E0A336", "F6EBD3", "3E5E55"), "LIVROS", "7A4A2C", 3)
    predio(k, (-2.0, 14.9, 0), 90, 4.8, 2.95, 3, tij, "F1E2C4", ("2F7D68", "F6EBD3", "24584C"), "CINEMA", "2B4B6B", 4)
    for i, (w, c, a) in enumerate(((4.6, ("reboco", "D9785A", .9), 2), (4.4, ("tijolo", "A94F38", .85, 1, "D8B79A"), 3), (4.8, ("reboco", "EBC98B", .9), 2),
                                   (4.6, ("reboco", "7FA9A6", .9), 3))):
        predio(k, (7.2, .8 + 4.65 * i, 0), -90, w, 2.95, a, c, "F6EAD2", (("C9432F", "2F7D68", "E0A336", "C9432F")[i], "F6EBD3", "5A3A2C"),
               ("CORREIO", "MERCADO", "CAFE", "RADIO")[i], ("2B4B6B", "24584C", "8E2F26", "3E5E55")[i], 5 + i)
    predio(k, (1.4, 21.5, 0), 0, 7.0, 2.95, 3, ("reboco", "DE8F5E", .9), "FAF0DB", ("2F7D68", "F6EBD3", "24584C"), "TEATRO", "8E2F26", 9)
    predio(k, (7.6, 22.2, 0), 0, 5.4, 2.95, 2, tij, "F1E2C4", ("E0A336", "F6EBD3", "5A3A2C"), "ESCOLA", "24584C", 10)
    # mobiliario
    for y in (3.3, 9.6, 15.6):
        k.poste((.02, y, 0), 3.0)
    for y in (2.4, 8.4, 14.2):
        k.poste((5.15, y, 0), 3.0)
    for i, (x, y) in enumerate(((5.45, 5.2), (.0, 6.9), (5.45, 11.2), (.0, 13.0), (5.45, 17))):
        k.arvore((x, y, 0), 2.9 + .3 * (i % 2), sem=i * 7 + 2)
    laranja, maca = mat("liso", "F08A2C", .4), mat("liso", "C93A2E", .3)
    k.caixote((-1.52, .42, 0), 90, [laranja])
    k.caixote((-1.52, .42, .33), 90, [laranja])
    k.caixote((-1.50, 1.12, 0), 90, [maca, mat("liso", "9DB645", .35)])
    k.banco((-1.55, 3.6, 0), 90)
    for i, y in enumerate((5.0, 6.0)):
        k.cilindro((-1.62, y, .20), .17, .38, mat("reboco", "C46B45", .8), .23, .02)
        for j in range(6):
            k.bola((-1.62 + .13 * math.cos(j), y + .13 * math.sin(j), .50 + .05 * (j % 3)), .13, mat("folha", ("5E8C3A", "76A544")[j % 2], .7), .2, j, 2)
            k.bola((-1.60 + .19 * math.cos(j * 1.1), y + .19 * math.sin(j * 1.1), .60 + .05 * (j % 2)), .045, mat("liso", ("E2553F", "F2C14B", "F1E4DA")[j % 3], .5), .1, j, 2)
    k.carro((1.32, 4.1, -.07), 90, "2E8078")
    k.carro((4.15, 7.6, -.07), 90, "E8DCC2")
    k.carro((4.15, 13.4, -.07), 90, "D9A03A")
    asset(k, BICICLETA, .98, (-.18, 4.55, 0), 78)
    hid = mat("liso", "C8372B", .35)
    k.cilindro((.02, 1.75, .26), .10, .52, hid, .09, .02)
    k.bola((.02, 1.75, .53), (.105, .105, .09), hid)
    k.cilindro((.02, 1.75, .36), .055, .34, hid, ch=.015, rot=(0, 90, 0))
    k.cilindro((.02, 1.75, .06), .14, .07, hid, ch=.015)
    # bandeirinhas
    cores = [mat("tecido", h, .8) for h in ("D8442F", "F0B53C", "2F8A73", "F4E8CF", "3C72A8")]
    for q, (y, z) in enumerate(((3.1, 4.3), (7.9, 4.7), (12.2, 4.6))):
        P = [Vector((-1.95 + 9.1 * t, y + .5 * math.sin(3 * t + q), z - 1.0 * math.sin(math.pi * t))) for t in (i / 30 for i in range(31))]
        k.tubo(P, .008, mat("liso", "F4E8CF", .8))
        for i in range(0, 30):
            a, b = P[i], P[i + 1]
            a2, b2 = a.lerp(b, .08), a.lerp(b, .92)
            k.folha([[a2, a.lerp(b, .5), b2], [(a2 + b2) / 2 + Vector((-.03, .03, -.26)), (a2 + b2) / 2 + Vector((0, .05, -.28)), (a2 + b2) / 2 + Vector((.03, .03, -.26))]],
                    cores[(i + q) % 5], .003)
    if atores:
        p = figurino.Personagem(dict(figurino.LEO, mochila="B5562F")).rosto("alegre")
        p.posar({"LowerTorso": rz(-4) @ rx(3), "UpperTorso": rz(7) @ rx(1), "Head": rz(-9) @ ry(-6) @ rx(-3),
                 "LeftUpperArm": rx(24) @ ry(-7), "LeftLowerArm": rx(-22),
                 "RightUpperArm": ry(142) @ rx(-12), "RightLowerArm": ry(28), "RightHand": ry(10),
                 "LeftUpperLeg": rx(-25), "LeftLowerLeg": rx(8), "LeftFoot": rx(5),
                 "RightUpperLeg": rx(17), "RightLowerLeg": rx(20), "RightFoot": rx(-8)}, (-.26, .10, -.022), 14)
    pecas.ceu([(0, "F6D9AE"), (.18, "BFDCE6"), (.45, "5FA6DC"), (1, "2F74BE")], "FFF6E6", 1.0, .75)
    k.luz('SUN', 4.3, "FFD9A6", (6.5, -3.6, 6.0), (0, 0, 0), angle=.02)
    k.luz('AREA', 22, "FFD9B0", (-1.9, -3.4, 2.4), (-.5, 0, 1.1), shape='DISK', size=2.4)
    if atores:
        camera((.62, -4.05, .92), (.08, 0, 1.27), 26, (-.26, -.1, 1.4), 2.4)
    return dict(exposicao=.0, look="AgX - Medium High Contrast", acab=dict(brilho=.06, limiar=2.0, vinheta=.22, sat=1.16))


# ---- 2. Corredor ---------------------------------------------------------------------------------

def corredor(atores=True):
    k = Kit("CORREDOR")
    L, H, X = 13.0, 2.95, 1.55
    y0, ym = -4.5, 2.0
    k.caixa((0, ym, -.05), (2 * X + .4, L, .10), mat("laje", "6E7A74", .42, .8, "1C2322"), 0)
    par, pan, mad = mat("reboco", "7C8F83", .85, 1, "3E4B45"), mat("liso", "24453F", .45), mat("madeira", "4A2F22", .5)
    for s in (-1, 1):
        k.caixa((s * (X + .08), ym, H / 2), (.16, L, H), par, 0)
        k.caixa((s * (X - .015), ym, .50), (.05, L, 1.0), pan, 0)
        k.caixa((s * (X - .035), ym, 1.03), (.10, L, .08), mad, .015)
        k.caixa((s * (X - .035), ym, .09), (.10, L, .18), mad, .015)
        for i in range(20):
            k.caixa((s * (X - .05), y0 + .3 + .65 * i, .56), (.03, .50, .66), pan, .02)
        k.caixa((s * (X - .06), ym, H - .10), (.16, L, .14), mad, .02)
        # portas com batente, visor e numero
        for i, y in enumerate((-1.75, .95, 3.65, 6.35)):
            if s < 0:
                y += .9
            g = k.dentro(k.grupo((s * (X - .05), y, 0), 90 * -s))
            g.caixa((0, .03, 1.06), (1.0, .10, 2.10), mat("madeira", "6A3B27", .5), .012)
            for q in (-1, 1):
                g.caixa((q * .56, 0, 1.10), (.13, .20, 2.24), mad, .02)
                g.caixa((q * .23, -.03, .52), (.34, .03, .62), mat("madeira", "7B4730", .5), .018)
            g.caixa((0, 0, 2.24), (1.25, .20, .14), mad, .02)
            g.caixa((0, -.03, 1.58), (.62, .03, .58), mat("liso", "10191A", .10), .012)
            g.caixa((0, -.045, 1.58), (.03, .03, .58), mad, .006)
            g.bola((-.40, -.08, 1.02), .042, mat("metal", "C79A4B", .3))
            g.caixa((0, -.05, 2.00), (.24, .02, .14), mat("metal", "B08C4C", .4), .006)
            g.texto(str(11 + 2 * i + (s > 0)), (0, -.066, 2.00), .11, mat("liso", "15100F", .5), prof=.004)
    k.caixa((0, ym, H + .05), (2 * X + .4, L, .10), mat("reboco", "4A534E", .9, 1, "272D2A"), 0)
    for i in range(6):
        k.caixa((0, -3.4 + 2.3 * i, H - .09), (2 * X, .18, .20), mad, .02)
    fer = mat("metal", "6B4A37", .55)
    for x, r in ((-1.18, .055), (-1.02, .035), (1.20, .045)):
        k.tubo([(x, y0, H - .30), (x, 8.5, H - .30)], r, fer, suave=False)
        for i in range(8):
            k.cilindro((x, -3 + 1.5 * i, H - .30), r * 1.35, .07, fer, rot=(90, 0, 0))
    k.tubo([(-1.02, 2.4, H - .3), (-1.02, 2.4, 2.1), (-1.40, 2.4, 2.0), (-1.46, 2.4, 1.2)], .035, fer)
    # fundo iluminado
    k.caixa((0, 8.4, H / 2), (2 * X, .1, H), par, 0)
    k.caixa((0, 8.32, 1.55), (1.7, .02, 2.1), mat("luz", "7FE0D8", forca=2.4), 0)
    for i in range(4):
        k.caixa((-.85 + .567 * i, 8.28, 1.55), (.06, .05, 2.1), mad, 0)
    for i in range(4):
        k.caixa((0, 8.28, .5 + .7 * i), (1.7, .05, .06), mad, 0)
    # luminarias: uma pendurada, outra falhando
    def lampada(loc, rot, f, h="CFF5EA"):
        g = k.dentro(k.grupo(loc))
        g.pai.rotation_euler = [math.radians(a) for a in rot]
        g.caixa((0, 0, .035), (.24, 1.15, .06), mat("metal", "59615D", .5), .015)
        for q in (-1, 1):
            g.cilindro((q * .06, 0, -.02), .022, 1.05, mat("luz", h, forca=f), rot=(90, 0, 0), ch=0)
    lampada((.10, 5.2, H - .22), (0, 0, 0), 9)
    lampada((-.30, 1.9, H - .55), (0, 24, 12), 7)
    k.tubo([(-.30, 1.5, H - .5), (-.36, 1.5, H - .2), (-.28, 1.5, H)], .008, mat("liso", "15100F"))
    k.tubo([(-.30, 2.4, H - .5), (-.22, 2.4, H - .3), (-.3, 2.4, H)], .008, mat("liso", "15100F"))
    k.caixa((.62, 3.55, H - .42), (.62, .05, .24), mat("liso", "2A0F0D", .4), .02)
    k.texto("SAIDA", (.62, 3.515, H - .42), .17, mat("luz", "FF3A22", forca=9), prof=.006)
    # vestigios
    rnd = random.Random(4)
    papel = mat("liso", "D8CFB8", .8)
    for i in range(16):
        k.caixa((rnd.uniform(-1.3, 1.3), rnd.uniform(-2.2, 5), .006 + .002 * i / 16), (.21, .29, .003), papel, 0, (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 180)))
    for i in range(26):
        k.bola((rnd.choice((-1, 1)) * rnd.uniform(.7, 1.42), rnd.uniform(-2, 6), .02), rnd.uniform(.015, .055), mat("reboco", "7C8F83", .9), .5, i, 1)
    garra = mat("liso", "120D0B", .9)
    for q in range(4):
        k.tubo([(-X + .012, 1.0 + .13 * q, 2.15 - .05 * q), (-X + .006, .80 + .13 * q, 1.75), (-X + .012, .66 + .13 * q, 1.22 + .05 * q)], .016, garra)
    k.quadro((-X + .03, 3.6, 1.72), .52, .66, mat("madeira", "7B5A35", .4), mat("reboco", "3E5E55", .7), (0, 9, -90))
    # cadeira tombada
    g = k.dentro(k.grupo((1.02, 2.75, .23), 35))
    g.pai.rotation_euler.x = math.radians(-96)
    t = mat("madeira", "8A5531", .55)
    g.caixa((0, 0, .22), (.42, .42, .04), t, .015)
    for a in (-1, 1):
        for b in (-1, 1):
            g.caixa((a * .18, b * .18, 0), (.04, .04, .42), t, .01)
        g.caixa((a * .18, .19, .46), (.04, .04, .50), t, .01)
    for i in range(3):
        g.caixa((0, .19, .42 + .13 * i), (.36, .025, .07), t, .01)
    if atores:
        p = figurino.Personagem(figurino.LEO).rosto("pavor")
        p.posar({"LowerTorso": rx(-9), "UpperTorso": rx(-8) @ rz(-6), "Head": rz(-16) @ rx(-9) @ ry(-5),
                 "LeftUpperArm": rx(-62) @ ry(-22), "LeftLowerArm": rx(-62), "LeftHand": rx(20),
                 "RightUpperArm": rx(-50) @ ry(26), "RightLowerArm": rx(-78), "RightHand": rx(22),
                 "LeftUpperLeg": rx(-22), "LeftLowerLeg": rx(16), "LeftFoot": rx(8),
                 "RightUpperLeg": rx(24), "RightLowerLeg": rx(12), "RightFoot": rx(-24)}, (-.50, -.40, -.03), 40)
        monstro(k, (.58, .85, 0), -40)
        # lanterna caida: luz quente de baixo para cima
        g = k.dentro(k.grupo((-.02, -1.15, .055), 0))
        g.cilindro((0, 0, 0), .035, .20, mat("liso", "C8372B", .35), rot=(90, 0, 0))
        g.cilindro((0, .13, 0), .055, .08, mat("metal", "3A3A3C", .4), .04, rot=(90, 0, 0))
        g.cilindro((0, .172, 0), .046, .006, mat("luz", "FFE0A8", forca=22), ch=0, rot=(90, 0, 0))
        g.pai.rotation_euler = (math.radians(20), 0, math.radians(-14))
        k.luz('SPOT', 420, "FFC68A", (.05, -1.3, .10), (.52, .72, 1.75), spot_size=1.75, spot_blend=.7, shadow_soft_size=.05)
        k.luz('AREA', 30, "FFCB96", (.75, -2.3, 1.15), (-.45, -.4, 1.35), shape='DISK', size=.8)
        k.luz('AREA', 60, "8CF0E4", (1.35, 1.7, 2.7), (.45, .8, 1.9), shape='DISK', size=.5)
    k.luz('AREA', 45, "6FE3DA", (0, 5.0, 2.5), (0, .4, 1.4), shape='RECTANGLE', size=1.6, size_y=1.2)
    k.luz('AREA', 24, "9FF0DE", (-.30, 1.9, H - .62), (-.35, .3, .9), shape='RECTANGLE', size=.25, size_y=1.0)
    k.luz('AREA', 16, "FF4A2C", (.62, 3.4, H - .5), (.5, .9, 1.6), shape='RECTANGLE', size=.6, size_y=.2)
    k.luz('AREA', 14, "5FB8C8", (-1.2, -3.6, 2.4), (0, 0, 1.0), shape='DISK', size=1.6)
    neblina(k, (0, ym + .2, H / 2), (2 * X + .1, L - .6, H - .02), .026, "BFE4DC", .35)
    pecas.ceu([(0, "05090A"), (1, "05090A")])
    if atores:
        camera((.0, -4.45, .80), (-.03, .3, 1.30), 24, (-.45, -.4, 1.35), 3.4, 3)
    return dict(exposicao=.08, look="AgX - Medium High Contrast", acab=dict(brilho=.12, limiar=1.2, vinheta=.38, sat=1.14))


def monstro(k, loc, giro, altura=2.62):
    """Desert Slasher (nodoxi, CC BY) reposicionado, com espinhos osseos acrescentados."""
    objs, _ = recursos.importar(MONSTRO)
    objs = recursos.soltar(objs, k.col)
    recursos.normalizar(objs, altura)
    rig = next(o for o in objs if o.type == 'ARMATURE')
    malhas = [o for o in objs if o.type == 'MESH']
    h = Humanoide(rig, malhas)
    rig.hide_render = True
    B = {l: (rx(-58) @ ry(-q * 34), rx(-46), rx(-8)) for l, q in (("L", 1), ("R", -1))}
    pes = {}
    for l, y, a in (("L", -.36, 0), ("R", .42, 0)):
        x = h.p("pe" + l).x * 1.15
        yy, z = h.tornozelo(l, -y, a)
        pes[l] = (x, yy, z, a, True)
    h.aplicar(1, (0, .05, -.10), rx(16), rx(24), rx(-30) @ rz(6), B, pes)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    g = k.grupo(loc, giro)
    for o in objs:
        if o.parent is None:
            o.parent = g
    bpy.context.view_layer.update()
    osso = mat("reboco", "D9C6A2", .55, 3, "8A6A4C")
    # adereços colados na superficie real, na direcao da normal
    dg = bpy.context.evaluated_depsgraph_get()
    ev = malhas[0].evaluated_get(dg)
    me = ev.to_mesh()
    M = malhas[0].matrix_world
    v = [M @ q.co for q in me.vertices]
    N = M.to_3x3().inverted().transposed()
    nor = [(N @ q.normal).normalized() for q in me.vertices]

    def espinho(i, tam, r, cima=.5):
        d = (nor[i] + Vector((0, 0, cima))).normalized()
        p0 = v[i] - nor[i] * r * .6
        lado = d.cross(Vector((0, 0, 1)))
        curva = lado.cross(d) if lado.length > .01 else Vector((0, 0, 1))
        cu = bpy.data.curves.new("Espinho", 'CURVE')
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', 1.0, 4, True
        s = cu.splines.new('POLY')
        s.points.add(9)
        for j, q in enumerate(s.points):
            t = j / 9
            q.co = (*(p0 + d * tam * t + curva * tam * .22 * t * t), 1)
            q.radius = r * (1 - t) ** .8 + .001
        cu.materials.append(osso)
        o = bpy.data.objects.new("Espinho", cu)
        k.col.objects.link(o)
        gs = malhas[0].data.vertices[i].groups
        b = malhas[0].vertex_groups[max(gs, key=lambda q: q.weight).group].name
        pb = rig.pose.bones[b]
        o.parent, o.parent_type, o.parent_bone = rig, 'BONE', b
        o.matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted()
    ossos = {n: rig.matrix_world @ rig.pose.bones[h.o[n]].head for n in ("bracoL", "bracoR", "antebracoL", "antebracoR", "cabeca", "quadril")}
    tr = [rig.matrix_world @ rig.pose.bones[b].head for b in h.o["tronco"]]
    costas = sum((nor[i] for i in range(len(v)) if (v[i] - tr[-1]).length < .25), Vector()).normalized()
    frente = (Vector((math.sin(math.radians(giro)), -math.cos(math.radians(giro)), 0)))
    usados = []
    rnd = random.Random(3)

    def escolher(centro, raio, cond, n, dist):
        c = [i for i in range(len(v)) if (v[i] - centro).length < raio and cond(i)]
        rnd.shuffle(c)
        out = []
        for i in c:
            if all((v[i] - v[j]).length > dist for j in usados + out):
                out.append(i)
            if len(out) == n:
                break
        usados.extend(out)
        return out
    for l in "LR":
        for i in escolher(ossos["braco" + l], .22, lambda i: nor[i].z > .25, 7, .055):
            espinho(i, rnd.uniform(.12, .27), rnd.uniform(.020, .034))
        for i in escolher(ossos["antebraco" + l], .17, lambda i: nor[i].dot(frente) < .1, 4, .05):
            espinho(i, rnd.uniform(.07, .15), .018, .1)
    for t in tr + [ossos["cabeca"]]:
        for i in escolher(t, .34, lambda i: nor[i].dot(frente) < -.45, 5, .07):
            espinho(i, rnd.uniform(.12, .24), .026, .35)
    ev.to_mesh_clear()
    return h


# ---- 3. Sala --------------------------------------------------------------------------------------

def sofa(k, loc, giro, larg, hexa, almofadas):
    g = k.dentro(k.grupo(loc, giro))
    t, pe = mat("tecido", hexa, .85), mat("madeira", "5B3520", .45)
    g.caixa((0, .02, .15), (larg, .92, .18), t, .05, seg=5)
    n = 2
    w = (larg - .36) / n
    for i in range(n):
        x = -larg / 2 + .18 + w * (i + .5)
        g.caixa((x, -.06, .265), (w - .012, .80, .15), t, .055, seg=6)
        g.caixa((x, .33, .62), (w - .015, .24, .60), t, .09, (-9, 0, 0), 6)
        g.tubo([(x - w / 2 + .05, -.455, .30), (x + w / 2 - .05, -.455, .30)], .007, mat("tecido", "E9D3A8", .8), suave=False)
    g.caixa((0, .44, .50), (larg, .20, .78), t, .08, seg=6)
    for s in (-1, 1):
        g.caixa((s * (larg / 2 - .08), .0, .34), (.20, .94, .52), t, .085, seg=6)
        for y in (-.36, .40):
            g.cilindro((s * (larg / 2 - .12), y, .035), .028, .09, pe, .036)
    for x, y, z, r, m in almofadas:
        g.caixa((x, y, z), (.40, .15, .40), m, .070, r, 6)
    return g


def sala(atores=True):
    k = Kit("SALA")
    par = mat("reboco", "4E7A72", .9, .7, "41665F")
    k.caixa((0, 1.0, -.05), (6.4, 6.5, .10), mat("tabua", "A5683C", .38, 1, "3B2212"), 0)
    k.caixa((0, 1.62, 2.1), (6.4, .16, 4.2), par, 0)
    k.caixa((2.35, 0, 1.6), (.16, 6, 3.2), par, 0)
    k.caixa((-2.45, 0, 1.6), (.16, 6, 3.2), par, 0)
    cr, mad = mat("liso", "F1E3C8", .55), mat("madeira", "7A4628", .45)
    k.caixa((0, 1.52, .09), (6, .05, .18), cr, .012)
    k.caixa((0, 1.52, .92), (6, .05, .06), cr, .015)
    for i in range(12):
        k.caixa((-2.2 + .42 * i, 1.525, .52), (.34, .035, .64), mat("liso", "E7D7B8", .6), .018)
    k.caixa((0, 1.50, 2.86), (6, .12, .12), cr, .03)
    # janela com chuva e noite
    noite = mat("luz", "1C3A66", forca=.9)
    k.caixa((-1.12, 1.535, 1.80), (1.05, .01, 1.35), noite, 0)
    for x, h, w in ((-1.48, .55, .22), (-1.20, .78, .26), (-.90, .46, .24), (-.68, .66, .18)):
        k.caixa((x, 1.528, 1.13 + h / 2), (w, .008, h), mat("luz", "0C1B33", forca=.6), 0)
        for j in range(3):
            k.caixa((x + .04 * (j % 2 * 2 - 1), 1.522, 1.25 + j * .16), (.045, .004, .06), mat("luz", "FFC468", forca=3), 0)
    rnd = random.Random(8)
    ag = mat("luz", "8FC3EE", .1, forca=.8)
    for i in range(46):
        x, z, h = rnd.uniform(-1.62, -.62), rnd.uniform(1.2, 2.45), rnd.uniform(.02, .11)
        k.tubo([(x, 1.512, z), (x + .012, 1.512, z - h)], .0028, ag, lados=2, suave=False)
    for s in (-1, 1):
        k.caixa((-1.12 + s * .56, 1.49, 1.80), (.08, .10, 1.48), cr, .015)
        k.caixa((-1.12, 1.49, 1.80 + s * .70), (1.20, .10, .08), cr, .015)
    k.caixa((-1.12, 1.50, 1.80), (.045, .05, 1.36), cr, .008)
    k.caixa((-1.12, 1.50, 1.92), (1.06, .05, .045), cr, .008)
    k.caixa((-1.12, 1.42, 1.06), (1.36, .22, .06), cr, .015)
    cort = mat("tecido", "C4573A", .9)
    for s in (-1, 1):
        linhas = []
        for j in range(9):
            t = j / 8
            fecha = 1 - .35 * math.exp(-((t - .62) / .16) ** 2)
            linhas.append([(-1.12 + s * (.86 + (.24 - .48 * i / 40) * fecha), 1.36 - .045 * math.sin(i * 1.15) * (.6 + .5 * t), 2.72 - 2.1 * t) for i in range(41)])
        k.folha(linhas, cort, .012)
        k.caixa((-1.12 + s * .86, 1.34, 1.42), (.34, .13, .05), mat("tecido", "E9C27A", .7), .02)
    k.tubo([(-2.35, 1.34, 2.76), (.10, 1.34, 2.76)], .022, mat("metal", "D0A052", .3), suave=False)
    for x in (-2.38, .13):
        k.bola((x, 1.34, 2.76), .045, mat("metal", "D0A052", .3))
    # quadros
    k.quadro((.30, 1.50, 2.30), .50, .62, mad, mat("reboco", "D98A4E", .7, 2, "3F7F74"))
    k.quadro((.86, 1.50, 2.38), .40, .48, mat("metal", "C79A4B", .35), mat("reboco", "5C7FA8", .7, 2, "E7C58A"))
    k.quadro((1.30, 1.50, 2.30), .30, .34, mat("liso", "24453F", .4), mat("reboco", "E3B1A0", .7, 2, "A94F38"))
    # estante a esquerda
    g = k.dentro(k.grupo((-2.15, .95, 0), 25))
    g.caixa((0, .13, 1.05), (.80, .03, 2.1), mad, .005)
    for s in (-1, 1):
        g.caixa((s * .40, 0, 1.05), (.045, .32, 2.1), mad, .01)
    cl = ("B8402E", "2F6B62", "E0A336", "3C5F8C", "EAD9B6", "7A3E5A")
    for z in range(6):
        g.caixa((0, 0, .05 + .41 * z), (.80, .32, .04), mad, .01)
        x = -.34
        while x < .25 and z < 5:
            w, h = rnd.uniform(.032, .060), rnd.uniform(.21, .31)
            g.caixa((x + w / 2, -.02, .075 + .41 * z + h / 2), (w * .94, .20, h), mat("liso", rnd.choice(cl), .55), .006, (0, rnd.choice((0, 0, 0, 4)), 0))
            x += w + .003
    # sofa, almofadas e manta
    am, vd = mat("tecido", "E2A23C", .9), mat("tecido", "B8402E", .9)
    s = sofa(k, (.02, .42, 0), 0, 2.32, "C98B5E", [(-.86, .12, .50, (-14, 12, 12), vd), (.90, .12, .50, (-14, -14, -14), am)])
    man = mat("listras", "2F6B62", .95, .55, "EAD9B6")
    s.folha([[(1.075 + .11 * math.sin(a) * (1 if a < 0 else 1), -.40 + .055 * i + .01 * math.sin(i * 2 + j), .345 + .27 * math.cos(a) - (.0 if abs(a) < 1.5 else (abs(a) - 1.5) * .35)) for i in range(13)]
             for j, a in enumerate([-2.1 + .3 * q for q in range(15)])], man, .012)
    k.caixa((0, -.40, .008), (3.0, 2.0, .016), mat("tecido", "9C3B2E", .95), .006)
    k.caixa((0, -.40, .012), (2.72, 1.72, .016), mat("tecido", "E6CFA2", .95), .006)
    k.caixa((0, -.40, .016), (2.56, 1.56, .016), mat("tecido", "9C3B2E", .95), .006)
    for i in range(7):
        k.caixa((-1.05 + .35 * i, -.95, .022), (.16, .16, .010), mat("tecido", "E2A23C", .95), .004, (0, 0, 45))
    # luminaria de pe
    g = k.dentro(k.grupo((1.06, 1.16, 0)))
    lat = mat("metal", "C79A4B", .3)
    g.cilindro((0, 0, .02), .15, .04, lat)
    g.cilindro((0, 0, .80), .016, 1.56, lat)
    g.cilindro((0, 0, 1.70), .24, .34, mat("luz", "FFC27A", .9, forca=2.6), .15, 0)
    for z, r in ((1.53, .243), (1.87, .152)):
        g.anel((0, 0, z), r, .008, mat("tecido", "B8402E", .8))
    k.luz('POINT', 75, "FFB266", (1.06, 1.16, 1.62), shadow_soft_size=.16)
    asset(k, PLANTA, .86, (-1.62, .62, 0), 40)
    # mesa de centro em primeiro plano
    g = k.dentro(k.grupo((.34, -1.30, 0), 0))
    tm = mat("madeira", "8F5530", .35, forca=2)
    g.caixa((0, 0, .30), (1.15, .52, .05), tm, .018)
    for a in (-1, 1):
        for b in (-1, 1):
            g.cilindro((a * .48, b * .18, .14), .020, .28, mad, .030)
    for x, h, q in ((-.30, "E8DCC2", 1), (.34, "3F7F74", -1)):
        c = mat("liso", h, .25)
        g.cilindro((x, .02, .385), .045, .11, c, .052, .008)
        g.cilindro((x, .02, .435), .044, .008, mat("liso", "4A2313", .15), ch=0)
        g.tubo([(x + q * .048, .02, .415), (x + q * .088, .02, .41), (x + q * .085, .02, .365), (x + q * .044, .02, .355)], .009, c)
    g.caixa((.03, -.04, .345), (.24, .30, .035), mat("liso", "3C5F8C", .5), .006, (0, 0, 14))
    if atores:
        leo = figurino.Personagem(figurino.LEO).rosto("triste")
        mae = figurino.Personagem(figurino.HELENA).rosto("consolo")
        S = -.115
        leo.posar({"LowerTorso": rx(4), "UpperTorso": rx(9) @ ry(5) @ rz(6), "Head": rx(9) @ ry(10) @ rz(4),
                   "LeftUpperArm": rx(-34) @ ry(9), "LeftLowerArm": rz(-24) @ rx(-46),
                   "RightUpperArm": rx(-34) @ ry(-7), "RightLowerArm": rz(26) @ rx(-46),
                   "LeftUpperLeg": rx(-88) @ ry(-2), "LeftLowerLeg": rx(74), "LeftFoot": rx(8),
                   "RightUpperLeg": rx(-86) @ ry(2), "RightLowerLeg": rx(80), "RightFoot": rx(6)}, (-.40, .10, S), 8)
        mae.posar({"LowerTorso": rx(3), "UpperTorso": rx(5) @ ry(-9) @ rz(-10), "Head": rz(18) @ ry(-13) @ rx(10),
                   "RightUpperArm": ry(66) @ rx(6), "RightLowerArm": ry(20) @ rx(-16),
                   "LeftUpperArm": rz(-40) @ rx(-60), "LeftLowerArm": rx(-16), "LeftHand": rx(-6),
                   "LeftUpperLeg": rx(-88) @ ry(-3), "LeftLowerLeg": rx(78), "LeftFoot": rx(6),
                   "RightUpperLeg": rx(-88), "RightLowerLeg": rx(72), "RightFoot": rx(8)}, (.41, .20, S), -30)
    # luz: abajur quente, noite azul e preenchimento suave
    if PALCO:                                                        # comodo fechado ate a frente, com espaco para gente em pe
        k.caixa((0, -3.90, -.05), (6.4, 3.3, .10), mat("tabua", "A5683C", .38, 1, "3B2212"), 0)
        k.caixa((0, -1.9, 3.27), (6.4, 7.2, .12), mat("reboco", "E9DCC3", .9), 0)
        for x in (2.35, -2.45):
            s = -1 if x > 0 else 1
            k.caixa((x, -4.25, 1.6), (.16, 2.5, 3.2), par, 0)
            k.caixa((x + s * .095, -1.95, .09), (.05, 7.1, .18), cr, .012)
            k.caixa((x + s * .095, -1.95, 2.86), (.10, 7.1, .12), cr, .03)
        for y, z, h, q in ((-1.35, 1.85, .62, "D98A4E"), (-2.15, 2.0, .46, "5C7FA8"), (-3.1, 1.85, .62, "E0A336")):
            k.caixa((2.255, y, z), (.04, .52, h), mad, .012)
            k.caixa((2.232, y, z), (.02, .42, h - .10), mat("reboco", q, .7, 2, "3F7F74"), .004)
        k.luz('AREA', 100, "FFCFA0", (1.2, -4.9, 2.95), (-.1, -.6, 1.0), shape='DISK', size=1.3)
        k.luz('AREA', 45, "7FA6E6", (-1.9, -4.4, 2.6), (-.3, -.4, .95), shape='DISK', size=1.4)
    else:
        k.luz('AREA', 105, "FFCFA0", (1.3, -2.9, 2.3), (-.1, .1, 1.0), shape='DISK', size=1.1)
        k.luz('AREA', 45, "7FA6E6", (-2.0, -1.5, 1.9), (-.3, .1, .95), shape='DISK', size=1.4)
    k.luz('AREA', 22, "7FAEF0", (-.62, 1.30, 2.0), (-.5, .1, 1.2), shape='RECTANGLE', size=.9, size_y=1.2)
    pecas.ceu([(0, "2A2430"), (1, "2A2430")], forca=.5)
    if atores:
        camera((.16, -4.15, 1.12), (.10, .1, 1.06), 29.5, (-.1, -.1, 1.15), 3.0)
    return dict(exposicao=.45, look="AgX - Medium High Contrast", acab=dict(brilho=.12, limiar=1.3, vinheta=.32, sat=1.12))


QUADROS = {"rua": rua, "corredor": corredor, "sala": sala}
