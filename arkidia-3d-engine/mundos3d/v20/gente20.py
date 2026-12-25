"""Elenco da V2.0, sobre o mesmo corpo aprovado. blender -b -P gente20.py -- SAIDA NOME...
MAE, GERALDO, LATA (vizinho de conserva), PROFESSOR (banana), SENHOR, PICOLE, SORVETE, VOVOGELO e a turma agasalhada (_F)."""
import os, sys, json
A20 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A20 + "/../v18"]
import gente18 as G8
from gente18 import *
H = lambda *x, **k: dict(pele=x[0], casaco=x[1], calca=x[2], sapato=x[3], x=list(x[5]), cabc=x[4], olho=k.get("olho", 1.0))
E.update({"MAE": H("F0BE93", "B5707C", "5C5A72", "8A5A4A", "5A3527", ["mae20", "gola20", "avental20", "mao"]), "GERALDO": H("D9A684", "7A6248", "4B4550", "33302F", "E9E6E0", ["geraldo20", "sobretudo20", "mao"]),
          "LATA": H("C9D0D6", "4E8A74", "6A5444", "3C3E46", "C9D0D6", ["=lata", "avental", "mao"]), "PROFESSOR": H("EBCF62", "6E7C5E", "57524E", "4A3A30", "8A6A2E", ["=banana", "gravata20", "mao"]),
          "SENHOR": H("E6CBA6", "8E8468", "5D6470", "4B4038", "E6E2DA", ["ovo", "boina20", "bigode17", "suspensorio", "mao"]), "PICOLE": H("E58C96", "7C8FB0", "4E5670", "3E4258", "8A5A34", ["=picole", "cachecol20:5F8FB8:E8EEF4", "mao"]),
          "SORVETE": H("F1D9C0", "9B87B0", "565878", "43405A", "C98F56", ["=sorvete", "cachecol20:7FB0A0:F2EEE2", "mao"]), "VOVOGELO": H("A9CBE0", "5F7896", "465066", "343A4C", "F2F8FF", ["=vovo", "pelo20", "mao"])})
for n, c1, c2, cs in (("TOMATE", "4F7F92", "E9E2D2", "6E7F96"), ("CENOURA", "8C5F86", "EDE4D4", "5E7F9A"), ("BROCOLIS", "B0685A", "EFE4D0", "7A7296"), ("PAO", "4E8C80", "F0E6D2", "85708E"), ("COGUMELO", "6A78B0", "EFE8DC", "7C8A78")):
    f = {**E[n], "x": [E[n]["x"][0], f"cachecol20:{c1}:{c2}", "pelo20", "mao"], "casaco": cs}; E[n + "_F"] = f

for n, k in (("BETO", ["pelo20"]), ("MAE", ["cachecol20:7FA6C8:F2EEE2", "pelo20"]), ("GERALDO", ["cachecol20:8A5A7A:E8D9B0", "pelo20"])): E[n + "_F"] = {**E[n], "x": E[n]["x"] + k}      # os mesmos, agasalhados


def cabeca20(q, f, por):
    pele = f["pele"]; c = f["cabc"]
    if q == "lata":                                                         # lata de conserva: friso, rotulo e tampa meio aberta de chapeu
        fx = lambda u: .205 * (min(1, (max(u, 0) * 40) ** .5)) * (1 if u < .985 else .4); por(gira(.45, lambda u: fx(u), lambda u: fx(u) * .97, C0, 48, 34), pele, "rosto5", TB); a = np.linspace(0, 2 * np.pi, 49)
        for z, r in ((.012, .212), (.438, .212)): por(tubo([(r * np.cos(b), r * .97 * np.sin(b), C0 + z) for b in a], .013, 8)[:2], "B8C0C8", "m16_metal", TB)
        t = .62; V_ = [(.205 * k * np.cos(b), .10 + (.205 * k * np.sin(b) - .10 + .10) * np.cos(t) - .02, C0 + .455 + (.205 * (1 + k * np.sin(b) * -1)) * np.sin(t) * .8 + dz) for dz in (0, .012) for k in (.02, .96, 1.0) for b in np.arange(36) * np.pi / 18]
        F = [(o * 108 + i * 36 + j, o * 108 + i * 36 + (j + 1) % 36, o * 108 + (i + 1) * 36 + (j + 1) % 36, o * 108 + (i + 1) * 36 + j)[::1 if o else -1] for o in (0, 1) for i in range(2) for j in range(36)]; por((np.array(V_), F), "DDE3E8", "m16_metal", TB); por(tubo([(.05 * np.cos(b), -.02 + .04 * np.sin(b), C0 + .60 + .03 * np.sin(b)) for b in a[::4]], .010, 6)[:2], "B8C0C8", "m16_metal", TB)
    if q == "banana":
        v, F = gira(.60, lambda u: .185 * min(1, (max(u, 0) * 8) ** .5) * (1 - .30 * max(0, u - .55) ** 1.0 / .45) * (1 if u < .95 else .55), None, C0, 40, 30); v = v.copy(); u = (v[:, 2] - C0) / .60; v[:, 0] += .10 * np.clip(u - .5, 0, 1) ** 2 * 2; por((v, F), pele, "rosto5", TB)
        for i in range(6): a = 1.0 + i * .62; por(folha_casca(a), "D9B640" if i % 2 else "E8CB58", "m16_casca", TB)                                  # casca descascada vira cabelo
        por(tubo([(.03, 0, C0 + .57), (.05, 0, C0 + .65), (.08, 0, C0 + .69)], [.05, .035, .03], 8)[:2], "7A5A2E", "m16_madeira", TB)
        for s in (1, -1): a = np.linspace(0, 2 * np.pi, 25); por(tubo([(s * .066 + .056 * np.cos(q_), -.198, C0 + .156 + .050 * np.sin(q_)) for q_ in a], .009, 8)[:2], "4A3A34", "m16_plastico", TB)
        por(tubo([(-.012, -.200, C0 + .160), (.012, -.200, C0 + .160)], .008, 6)[:2], "4A3A34", "m16_plastico", TB)
    if q == "picole":
        a = np.linspace(0, 2 * np.pi, 40, False); V_ = []; n = 40
        for k, y in ((.05, -.150), (.88, -.150), (1, -.125), (1, .125), (.88, .15), (.05, .15)): V_ += [(.200 * k * np.sign(np.cos(b)) * abs(np.cos(b)) ** .6, y, C0 + .27 + .27 * k * np.sign(np.sin(b)) * abs(np.sin(b)) ** (.95 if np.sin(b) > 0 else .4)) for b in a]
        por((np.array(V_), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(5) for j in range(n)]), pele, "rosto5", TB); V2 = np.array(V_); V2 = V2 * [1.05, 1.08, 1] ; L = V2[:, 2] < C0 + .385; V2[L, 2] = C0 + .385 + .022 * np.sin(V2[L, 0] * 42); por((V2 + [0, 0, .010], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(5) for j in range(n)]), "6E3F2E", "m16_casca", TB)
        r = np.random.default_rng(3); [bolas(por, [((r.uniform(-.13, .13), -.168, C0 + r.uniform(.42, .50)), .012)], [("F6E2B0", "8FD0E8", "F2A0B0")[i % 3]]) for i in range(9)]
    if q == "sorvete":
        por(gira(.44, ovo), pele, "rosto5", TB); H_ = .30; v, F = gira(H_, lambda u: .215 * (1 - u) ** .9 + .012, None, C0 + .36, 36, 18); por((v, F), "CF9656", "m16_casca", TB); a = np.linspace(0, 2 * np.pi, 40); por(tubo([(.212 * np.cos(b), .205 * np.sin(b), C0 + .365 + .018 * np.sin(b * 7)) for b in a], .040, 10)[:2], "F7EFE4", "m16_comida", TB)
        for k in range(1, 5): por(tubo([((.215 * (1 - k / 5) ** .9 + .014) * np.cos(b), (.215 * (1 - k / 5) ** .9 + .014) * .96 * np.sin(b), C0 + .36 + H_ * k / 5 + .02 * np.sin(b)) for b in a], .007, 6)[:2], "A86F38", "m16_casca", TB)
    if q == "vovo":                                                         # vencido ha anos: cabeca de cubo de gelo, barba de estalactite
        por(bloco(.40, .37, C0, C0 + .42, .05, 16), pele, "rosto5", TB); por(bloco(.46, .43, C0 + .385, C0 + .47, .035, 5), "F4F9FF", "m20_neve", TB); r = np.random.default_rng(5)
        for i in range(13): x = -.17 + i * .0283; k = 1 - abs(x) / .24; por(mecha((x, -.186, C0 + .115), (x * 1.05, -.215, C0 + .02 - .06 * k), (x * .8, -.200, C0 - .10 - .16 * k * (.8 + .4 * r.random())), .032), ("E4F1FB", "CFE6F6")[i % 2], "m20_gelo", TB)
        for s in (1, -1): por(mecha((s * .01, -.200, C0 + .118), (s * .07, -.225, C0 + .125), (s * .14, -.190, C0 + .085), .026), "F4F9FF", "m20_gelo", TB); por(mecha((s * .02, -.196, C0 + .225), (s * .07, -.215, C0 + .245), (s * .125, -.19, C0 + .215), .020), "F4F9FF", "m20_gelo", TB)
        for i in range(7): por(mecha((-.18 + i * .06, .0, C0 + .45), (-.19 + i * .062, .0, C0 + .52), (-.20 + i * .066, 0, C0 + .56 + .04 * (i % 2)), .045), "CFE6F6", "m20_gelo", TB)


def folha_casca(a):
    P = []; r = np.array([np.cos(a), np.sin(a), 0]); t = np.array([-np.sin(a), np.cos(a), 0])
    for i in range(12):
        u = i / 11; c = r * (.10 + .17 * np.sin(u * 2.2)) + np.array([.03, 0, C0 + .50 + .05 * np.sin(u * 3.1) - .22 * u * u])
        for j in range(7): v = j / 3 - 1; P.append(c + t * v * .085 * (1 - u ** 3) - r * .02 * v * v)
    P = np.array(P); F = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(11) for j in range(6)]; k = len(P); return np.concatenate([P, P - np.array([0, 0, .008])]), F + [tuple(q + k for q in f[::-1]) for f in F]


def veste20(nome, f, por):
    T = TB; c = f["cabc"]; topo = Z0 + ch; tr = barra
    if nome.startswith("cachecol20"):
        _, a_, b_ = nome.split(":"); n = 48; a = np.linspace(0, 2 * np.pi, n + 1); v, F, u, w = tubo([(.225 * np.cos(q), -.012 + .208 * np.sin(q), zt - .022) for q in a], .055, 12, .92); li = (np.floor(u * 16) % 2)[:, None]; por((v, F), np.where(li > 0, hx(b_), hx(a_)), "pano17", tr)
        v, F = bloco(.115, .036, zt - .33, zt - .01, .014, 18); t = (zt - .01 - v[:, 2]) / .32; v = v.copy(); v[:, 0] += .10; v[:, 1] += FR - .075; li = (np.floor(t * 6) % 2)[:, None]; por((v, F), np.where(li > 0, hx(b_), hx(a_)), "pano17", tr)
    elif nome == "pelo20":                                                  # casaco de inverno: barra e punho de pelo
        por(bloco(tw + .07, td + .08, .58, .68, .045, 6), "EEF2F4", "m20_neve", tr)
        for l, s in (("E", 1), ("D", -1)): zm = J["mao" + l][2]; v, F = bloco(.215, .205, zm + .005, zm + .085, .04, 5, (J["uarm" + l][0], 0)); por((K.abre(v, l, False), F), "EEF2F4", "m20_neve", lambda p, l=l: K.rigido(p, "farm" + l))
    elif nome == "mae20":                                                   # franja de lado, coque alto, mecha branca igual a do filho
        cabelo_base(por, c, T, .325, -.02); por(bloco(cw + .05, .12, Z0 - .08, Z0 + .22, .05, 6, (0, cd_ / 2 - .015)), c, "m16_cabelo", T); y = FC
        for a, b, d, r, cc in (((.13, y + .06, topo - .01), (.05, y - .055, topo + .05), (-.14, y - .018, topo - .055), .058, c), ((.15, y + .07, topo - .02), (.19, y - .03, topo + .01), (.205, y + .02, Z0 + .20), .050, c), ((-.12, y + .06, topo - .015), (-.19, y - .02, topo + .015), (-.210, y + .02, Z0 + .21), .050, c), ((.10, y + .05, topo + .005), (.03, y - .075, topo + .060), (-.12, y - .040, topo - .030), .022, "F6F1E8"),
                              ((.205, y + .10, Z0 + .30), (.225, y + .06, Z0 + .16), (.200, y + .10, Z0 + .00), .046, c), ((-.205, y + .10, Z0 + .30), (-.225, y + .06, Z0 + .16), (-.200, y + .10, Z0 + .00), .046, c)): por(mecha(a, b, d, r), cc, "m16_cabelo", T)
        bolas(por, [((.0, .05, topo + .10), .115)], [c], "m16_cabelo", 20); a = np.linspace(0, 2 * np.pi, 25); por(tubo([(.085 * np.cos(q), .05 + .085 * np.sin(q), topo + .030) for q in a], .022, 8)[:2], "D9A0A8", "pano17", T)
        for i in range(4): por(mecha((.05 * np.cos(i * 1.6), .05 + .05 * np.sin(i * 1.6), topo + .18), (.10 * np.cos(i * 1.6), .05 + .10 * np.sin(i * 1.6), topo + .22), (.15 * np.cos(i * 1.6 + .5), .05 + .12 * np.sin(i * 1.6 + .5), topo + .19), .022), c, "m16_cabelo", T)
        for s in (1, -1): bolas(por, [((s * .222, .0, Z0 + .095), .022)], ["F2E3B8"], "m16_metal", 12)
    elif nome == "gola20": a = np.linspace(0, 2 * np.pi, 40); por(tubo([(.215 * np.cos(q), -.01 + .188 * np.sin(q), zt - .008) for q in a], .036, 10)[:2], "EBDCC8", "pano17", tr)
    elif nome == "avental20": por(bloco(tw * .80, .020, .54, .92, .012, 4, (0, FR - .014)), "E6DAC6", "pano17", tr); por(bloco(tw + .024, td + .024, .90, .95, .012, 3), "D8C6AE", "pano17", tr); por(bloco(.20, .026, .66, .80, .012, 3, (.0, FR - .024)), "CFA7A4", "pano17", tr)
    elif nome == "geraldo20":                                               # careca com tufos, bigodao, sobrancelha de vassoura, chapeu de tampinha amassada
        for s in (1, -1):
            for i in range(4): por(mecha((s * .19, .02 + .05 * i, Z0 + .22), (s * .25, .02 + .05 * i, Z0 + .23), (s * (.25 + .02 * (i % 2)), .03 + .05 * i, Z0 + .13), .040), c, "m16_cabelo", T)
            por(mecha((s * .006, FC - .012, Z0 + .112), (s * .085, FC - .060, Z0 + .125), (s * .185, FC - .008, Z0 + .070), .040), c, "m16_cabelo", T); por(mecha((s * .02, FC - .008, Z0 + .235), (s * .07, FC - .030, Z0 + .262), (s * .135, FC - .006, Z0 + .238), .022), c, "m16_cabelo", T)
        bolas(por, [((0, FC - .030, Z0 + .135), .034)], ["DB8E72"], "m16_comida", 14); n = 42; an = np.arange(n) * 2 * np.pi / n; L = []
        for r, z in ((.275, .385), (.285, .400), (.252, .420), (.240, .51), (.220, .540), (.02, .545)): L += [((r * (1 + (.045 * np.cos(q * 21) if r > .27 else 0))) * np.cos(q), r * .95 * (1 + (.045 * np.cos(q * 21) if r > .27 else 0)) * np.sin(q), Z0 + z + .05 * np.cos(q + .6) * (r / .3)) for q in an]
        por((np.array(L), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)] + [tuple(range(n))[::-1]]), "9A4A44", "m16_metal", T); por(tubo([(.256 * np.cos(q), .243 * np.sin(q), Z0 + .438 + .042 * np.cos(q + .6)) for q in np.linspace(0, 2 * np.pi, 41)], .018, 8)[:2], "E2C46A", "m16_metal", T)
    elif nome == "sobretudo20":                                             # casacao aberto com etiquetas penduradas do lado de dentro
        for s in (1, -1):
            v, F = bloco(.20, .050, .34, zt - .01, .016, 14); v = v.copy(); t = (zt - v[:, 2]) / (zt - .34); v[:, 0] += s * (.185 + .09 * t); v[:, 1] += FR - .035 - .05 * t; por((v, F), hx(f["casaco"]) * .92, "pano17", tr); por(bloco(.075, .035, zt - .30, zt - .01, .014, 6, (s * .135, FR - .075)), hx(f["casaco"]) * .70, "pano17", tr)
            for i, cc in enumerate(("F2D98A", "E9A0A8", "A8D0C0", "F0EAD8")): por(bloco(.085, .010, .47 + i * .14, .56 + i * .14, .008, 2, (s * (.225 - i * .014), FR - .118 + i * .006)), cc, "pano17", tr)
        v, F = bloco(tw + .07, .07, .34, .72, .03, 8, (0, td / 2 + .01)); por((v, F), hx(f["casaco"]) * .85, "pano17", tr); a = np.linspace(0, 2 * np.pi, 40); por(tubo([(.215 * np.cos(q), .0 + .19 * np.sin(q), zt - .000) for q in a], .042, 10)[:2], hx(f["casaco"]) * .78, "pano17", tr)
    elif nome == "gravata20": por(bloco(.075, .024, zt - .40, zt - .06, .012, 6, (0, FR - .016)), "A85048", "pano17", tr); por(bloco(.085, .040, zt - .08, zt - .01, .016, 3, (0, FR - .018)), "8E3E3A", "pano17", tr); [por(bloco(.085, .02, zt - .30, zt - .29 + .10, .01, 3, (s * .16, FR - .010)), "E9E2D0", "pano17", tr) for s in (1,)]
    elif nome == "boina20": v, F = gira(.13, lambda u: .235 * (max(0, 1 - (2 * u - 1) ** 2)) ** .35, None, Z0 + .405, 36, 12); v = v.copy(); v[:, 2] += -.12 * v[:, 1] * 1.4; v[:, 1] += .01; por((v, F), "6A5F55", "pano17", T); por(bloco(.20, .10, Z0 + .435, Z0 + .458, .012, 3, (0, -.225)), "5A5048", "pano17", T)
    else: return False
    return True


v8 = G8.cabeca; G8.cabeca = lambda q, f, por: cabeca20(q, f, por) if q in ("lata", "banana", "picole", "sorvete", "vovo") else v8(q, f, por)
v7 = G.veste; G.veste = lambda n, f, por: None if veste20(n, f, por) else v7(n, f, por)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=G5.ESC, iris="4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
