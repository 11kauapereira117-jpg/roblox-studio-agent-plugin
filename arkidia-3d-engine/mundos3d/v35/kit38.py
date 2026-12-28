"""Pecas do teste da agua: jangada38 (tabuas, travessas, corda, mastro, dois tambores), pano38 (toalha como vela), caixote38, caco38_0..4, laranja38, jardineira38, balde38, lampiao38"""
import os, sys, math
sys.path.insert(0, os.environ["V35"])
from kitbr35 import *
G = giro; W, C, T, F, M_ = "m22_madeira38", "m22_corda38", "m22_tijolo38", "m22_folha38", "m22_metal38"
def pecas():
    r = np.random.default_rng(38); L = Lug("jangada38", (0, 0, 0))            # origem = linha d'agua no centro; tampo em y .15
    for i in range(6): x = -.60 + i * .24; l = 1.62 + r.uniform(-.09, .09); L.caixa((x, .115 + r.uniform(-.006, .006), r.uniform(-.04, .04)), (.222, .062, l), ("B98452", "A87342", "C8955E", "9C6A3E", "BE8A58", "AD7A48")[i], W, .014, G(r.uniform(-.012, .012)))
    for z in (-.56, .56): L.caixa((0, .045, z), (1.52, .085, .13), "8E5E36", W, .016); [L.tubo([(x - .07, .16, z - .075), (x + .07, .16, z + .075)], .013, "D9C08A", C, 7) for x in (-.48, 0, .48)]; [L.tubo([(x - .07, .162, z + .075), (x + .07, .162, z - .075)], .013, "D9C08A", C, 7) for x in (-.48, 0, .48)]
    for x in (-.92, .92):                                                     # tambores deitados de lado: boiam meio dentro da agua
        L.torno([(.001, -.62), (.165, -.62), (.175, -.60), (.175, -.60), (.170, -.58), (.170, -.22), (.178, -.20), (.178, -.17), (.170, -.15), (.170, .15), (.178, .17), (.178, .20), (.170, .22), (.170, .58), (.175, .60), (.165, .62), (.001, .62)], (x, .04, 0), ("3F6FA8", "C8553A")[x > 0], M_, 30, G(pi / 2, "x"))
        for z in (-.40, .40): L.torno([(.186, -.018), (.196, 0), (.186, .018), (.176, 0), (.186, -.018)], (x, .04, z), "D9C08A", C, 24, G(pi / 2, "x"))
    L.torno([(.030, .10), (.026, 1.95), (.001, 1.96)], (-.50, 0, -.62), "9C6A3E", W, 14); L.tubo([(-.50, 1.86, -.62), (.52, 1.90, -.62)], .018, "8E5E36", W, 8)
    for y in (1.84, .22): L.torno([(.036, -.03), (.044, 0), (.036, .03), (.030, 0), (.036, -.03)], (-.50, y, -.62), "D9C08A", C, 14)
    L = Lug("pano38", (0, 0, 0)); n, m = 26, 20; V = [(i / n, -.98 * j / m, 0) for i in range(n + 1) for j in range(m + 1)]; poe("pano38", "m22_vela38", V, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], hexa("E9A23B"), True)
    # caixote pesado: sarrafos, cantoneira de metal, corda
    L = Lug("caixote38", (0, 0, 0)); a = .44; CO = ("C08A54", "B07A46", "CC9862", "A8713E")
    for s in (-1, 1):
        for k in range(4): y = -.33 + .22 * k; L.caixa((0, y, s * a), (.86, .205, .035), CO[(k + (s > 0)) % 4], W, .010); L.caixa((s * a, y, 0), (.035, .205, .86), CO[(k + 2) % 4], W, .010); L.caixa((-.33 + .22 * k, s * a, 0), (.205, .035, .86), CO[(k + 1) % 4], W, .010)
        for t in (-1, 1): L.caixa((s * .40, 0, t * (a + .03)), (.11, .94, .035), "8E5E36", W, .010); L.caixa((s * (a + .005), 0, t * (a + .005)), (.09, .96, .09), "8A929C", M_, .012)
        L.caixa((0, 0, s * (a + .03)), (.09, 1.06, .030), "8E5E36", W, .010, G(.86, "z"))
    for s in (-1, 1): L.tubo([(-.10, .02, s * .50), (-.08, -.07, s * .54), (0, -.10, s * .55), (.08, -.07, s * .54), (.10, .02, s * .50)], .017, "D9C08A", C, 8)
    escreve("caixote38", "LARANJA", (0, .23, .463), .145, "5A3218", None, .002, "m18_papel")
    for i in range(5): L = Lug("caco38_%d" % i, (0, 0, 0)); L.caixa((0, 0, 0), (.34 + .10 * (i % 3), .035, .17), CO[i % 4], W, .008, G(.06 * i))
    L = Lug("laranja38", (0, 0, 0)); L.bola((0, 0, 0), .078, "F07F1E", "m22_casca38", 26, (1, .96, 1)); L.torno([(.001, 0), (.010, .001), (.007, .012), (.001, .014)], (0, .072, 0), "5F7A34", F, 8)
    # jardineira de tijolo com planta, na calcada
    L = Lug("jardineira38", (0, 0, 0)); [L.caixa(c, t, "B4553A", T, .006) for c, t in (((0, .42, .30), (1.7, .84, .12)), ((0, .42, -.30), (1.7, .84, .12)), ((.79, .42, 0), (.12, .84, .60)), ((-.79, .42, 0), (.12, .84, .60)))]; L.caixa((0, .86, .30), (1.78, .06, .18), "D8CDB8", "m16_pedra", .012); L.caixa((0, .86, -.30), (1.78, .06, .18), "D8CDB8", "m16_pedra", .012); L.caixa((0, .72, 0), (1.5, .1, .5), "5A3E2A", "m24_terra", .01)
    for k in range(34):
        x, z = r.uniform(-.68, .68), r.uniform(-.2, .2); an = r.uniform(0, 6.28); h_ = r.uniform(.30, .62); b = r.uniform(.12, .34); la = .055 + .035 * r.random(); V = []; Fc = []; n = 8; cr = ("4C9640", "6BB04A", "3F8A44", "86BE52")[k % 4]
        for i in range(n + 1):
            u = i / n; q = la * math.sin(pi * min(1, .10 + u * .90)) ** .8; cx, cz, y = x + math.cos(an) * b * u ** 1.6, z + math.sin(an) * b * u ** 1.6, .76 + h_ * (u - .35 * u ** 3); px, pz = -math.sin(an) * q, math.cos(an) * q; V += [(cx - px, y + .012, cz - pz), (cx, y - .004, cz), (cx + px, y + .012, cz + pz)]
            if i < n: j = 3 * i; Fc += [(j, j + 1, j + 4, j + 3), (j + 1, j + 2, j + 5, j + 4)]
        poe("jardineira38", F, V, Fc, hexa(cr), True); poe("jardineira38", F, [(a_, b_ - .002, c_) for a_, b_, c_ in V], [f[::-1] for f in Fc], hexa(cr), True)
    for k in range(9): L.bola((r.uniform(-.65, .65), 1.16 + r.uniform(-.06, .16), r.uniform(-.2, .28)), .050, ("F2C230", "E8604A", "F6F1E6")[k % 3], "m22_folhas", 12, (1, .7, 1))
    L = Lug("balde38", (0, 0, 0)); L.torno([(.001, 0), (.115, 0), (.12, .01), (.155, .26), (.166, .268), (.160, .28), (.150, .27), (.112, .02), (.001, .02)], (0, 0, 0), "AEB6BE", M_, 32); L.tubo([(.158 * math.cos(q), .25 + .17 * math.sin(q), 0) for q in np.linspace(0, pi, 15)], .008, "7A828A", M_, 7)
    L = Lug("lampiao38", (0, 0, 0)); L.torno([(.001, 0), (.10, 0), (.105, .02), (.09, .05), (.001, .05)], (0, 0, 0), "C8902E", M_, 24); L.torno([(.075, .05), (.092, .11), (.092, .20), (.07, .26)], (0, 0, 0), "DDEBEA", "m16_vidro", 24); L.torno([(.001, .06), (.030, .08), (.034, .12), (.001, .20)], (0, 0, 0), "FFC45A", "m22_tela", 14); L.torno([(.085, .26), (.095, .28), (.03, .34), (.001, .345)], (0, 0, 0), "C8902E", M_, 24); L.tubo([(.10 * math.cos(q), .24 + .19 * math.sin(q), 0) for q in np.linspace(0, pi, 13)], .006, "8A6420", M_, 6)
if __name__ == "__main__": O.clear() if "O" in globals() else None; pecas(); exporta("pecas38")
