"""V3.4: o elenco aprovado (gente33, corpo intacto) com pecas novas de roupa e calcado, e perna longa opcional. blender -b -P gente34.py -- SAIDA NOME...
Pecas novas (entram na lista x da pessoa):  joelheira:COR | bota34:COR | cano34:COR:SOLA (tenis de cano alto) | social34 (bico) | chinelo34:TIRA | meia34:COR | colete34:COR | avental34:COR | listra34:COR | carteiro
Perna longa: f["perna"] = 1.9; no arquivo de cenas a pessoa leva a MESMA `perna`."""
import os, sys, textwrap
A34 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A34 + "/../v33"); _f = A34 + "/../v33/gente33.py"; _src = open(_f).read(); _corpo, _fim = _src.split('if __name__ == "__main__":\n'); exec(compile(_corpo.replace("__file__", repr(_f)), _f, "exec"))
bw, bd = M["braco"]; pw, pd = M["perna"]; tw, td = M["tronco"]
def com(n, *mais, tira=(), **t):                                              # pessoa que ja existe + pecas
    f = dict(E[n]); f["x"] = [q for q in f["x"] if q.split(":")[0] not in tira] + list(mais); f.update(t); return f
JO = "joelheira:F2B33D"
E.update({"TEO_J": com("TEO", JO, "cano34:EFE9DC:C8443A", perna=1.9), "CAMILA_J": com("CAMILA", JO, "bota34:7A4A2C", perna=1.9), "BRUNA_J": com("BRUNA", "joelheira:5C8FB0", "listra34:F1E8D6", perna=1.9), "DUDU_J": com("DUDU", "joelheira:D8553A", "chinelo34:D8553A", perna=1.9),
          "PROF_J": com("PROFMAT", JO, "colete34:7A5A3C", "social34", perna=1.9), "ALTO": H("8E5C3C", "2F8076", "4A4E63", "3A2A22", "1E1614", ["curto", "social25:F0A53C", JO, "social34", "mao"]),
          "CARTEIRO": H("D9A27A", "F2C22E", "2F4F96", "22242E", "4A2C1C", ["curto", "quepe24", "bigode17", "carteiro", "bota34:3A2A20", "mao"]),
          "FEIRANTE": com("CAMILA", "avental34:4F8A5A", "bota34:4A4E63", tira=("casaco33",), casaco="D98E4A", calca="4A5A78")})
E["ALTO"]["perna"] = 2.1; E["FEIRANTE_J"] = com("FEIRANTE", "joelheira:5C8FB0", perna=1.9)                                                  # H() ignora chave desconhecida: perna longa se poe depois
KA = [1.0]; _vc = G.veste
def cunha(p, l): return lambda q: K.rigido(q, p + l)
def veste34(nome, f, por):
    q = nome.split(":"); c = q[1] if len(q) > 1 else None; T = barra; k = KA[0]
    def perna(v, l, osso, F, cor, mat="pano17", junto=True):                  # peca da perna: nao estica; so acompanha a altura nova
        v = np.array(K.abre(v, l, True), float)
        if k != 1 and junto: v[:, 2] = .62 - (.62 - (v[:, 2] - .275 * (k - 1))) / k
        por((v, F), cor, mat, cunha(osso, l))
    X = lambda l: J["coxa" + l][0]
    if q[0] == "joelheira":
        for l in "ED": v, F = bloco(pw + .050, pd + .094, .222, .520, .050, 6, (X(l), -.006)); perna(v, l, "canela", F, c)
    elif q[0] in ("bota34", "cano34", "meia34"):
        for l in "ED":
            alto = {"bota34": .215, "cano34": .165, "meia34": .190}[q[0]]; v, F = bloco(pw + .016, pd + .022, .072, alto, .010, 4, (X(l), -.002)); v = np.array(K.abre(v, l, True), float)
            if k != 1: v[:, 2] = .62 - (.62 - (v[:, 2] - .53 * (k - 1))) / k
            por((v, F), c, "pano17" if q[0] == "meia34" else "sapato31", cunha("canela", l))
            if q[0] == "cano34": v, F = bloco(pw + .026, pd + .058, -.002, .034, .008, 3, (X(l), -.013)); por((K.abre(v, l, True), F), q[2], "m16_plastico", cunha("pe", l))
            if q[0] == "bota34": v, F = bloco(pw + .028, pd + .060, -.002, .028, .006, 3, (X(l), -.013)); por((K.abre(v, l, True), F), "2A2220", "m16_plastico", cunha("pe", l))
    elif q[0] == "social34":
        for l in "ED": v, F = bloco(pw + .022, .085, .004, .104, .022, 4, (X(l), -(pd + .040) / 2 - .002)); por((K.abre(v, l, True), F), np.clip(hx(f["sapato"]) * 1.35, 0, 1), "sapato31", cunha("pe", l))
    elif q[0] == "chinelo34":
        for l in "ED":
            v, F = bloco(pw + .040, pd + .076, -.004, .030, .010, 3, (X(l), -.015)); por((K.abre(v, l, True), F), c, "m16_plastico", cunha("pe", l))
            v, F = bloco(pw + .034, .070, .012, .134, .012, 4, (X(l), -.085)); por((K.abre(v, l, True), F), c, "m16_plastico", cunha("pe", l))
    elif q[0] == "colete34":
        for s in (1, -1): v, F = bloco(.190, .030, .650, zt - .010, .012, 6, (s * .200, FR - .012)); por((v, F), c, "pano17", T)
        por(bloco(tw + .016, .030, .650, zt - .010, .012, 6, (0, -FR + .006)), c, "pano17", T)
    elif q[0] == "avental34":
        por(bloco(.400, .026, .640, 1.050, .012, 6, (0, FR - .016)), c, "pano17", T); por(bloco(.230, .020, .700, .800, .010, 4, (0, FR - .036)), np.clip(hx(c) * .80, 0, 1), "pano17", T); por(bloco(tw + .018, td + .018, .690, .725, .006, 3), np.clip(hx(c) * .80, 0, 1), "pano17", T)
    elif q[0] == "listra34":
        for z in (.72, .85, .98): por(bloco(tw + .012, td + .012, z, z + .050, .006, 3), c, "pano17", T)
    elif q[0] == "carteiro":
        for s in (1, -1): por(bloco(.14, .035, zt - .08, zt - .005, .012, 4, (s * .08, FR - .022)), "2F4F96", "pano17", T)
        por(bloco(tw + .020, td + .020, .628, .676, .016, 3), "3A2A20", "m16_madeira", lambda p: K.rigido(p, "bacia")); por(bloco(.07, .03, .630, .674, .01, 2, (0, FR - .015)), "E8C25A", "m16_metal", lambda p: K.rigido(p, "bacia"))
        a = np.array([(.19, FR - .020, zt - .02), (.02, FR - .034, .90), (-.22, FR - .030, .70)]); por(tubo([tuple(a[0] * (1 - u) ** 2 + 2 * a[1] * u * (1 - u) + a[2] * u * u) for u in np.linspace(0, 1, 9)], .030, 8)[:2], "7A4A2C", "m16_madeira", T)
        b = -tw / 2; y = FR - .07; por(bloco(.30, .17, .50, .74, .03, 6, (b, y)), "8E5733", "pano17", T); por(bloco(.32, .19, .65, .76, .03, 4, (b, y)), "6E4024", "pano17", T); por(bloco(.05, .03, .63, .68, .01, 2, (b, y - .10)), "E8C25A", "m16_metal", T)
        for i, z in enumerate(("FFF8EA", "BFE0F4", "FFF8EA")): por(bloco(.17, .012, .72, .83 + .02 * i, .004, 2, (b - .01 + .02 * i, y - .04 + .035 * i)), z, "pano17", T)
    else: return _vc(nome, f, por)
G.veste = veste34
_a34 = K.ator
def ator34(n, f, d=1.0):                                                      # perna longa na propria malha: tronco, sapato e grossura ficam iguais; o topo da calca afina debaixo do casaco para nao furar a barra
    k = KA[0] = f.get("perna", E.get(n, {}).get("perna", 1.0)); S = _a34(n, f, d)
    if k != 1:
        I = [i for i, o in enumerate(K.OSSOS) if o[:-1] in ("coxa", "joelho", "canela", "pe", "viril")]
        for q in S: v = np.array(q[0], float); w = np.asarray(q[4])[:, I].sum(1); z = v[:, 2]; c = np.clip((z - .555) / .05, 0, 1) * (w > .60) * .20; X = J["coxaE"][0] * np.sign(v[:, 0]); v[:, 0] -= (v[:, 0] - X) * c; v[:, 1] -= v[:, 1] * c; v[:, 2] = z + (np.where(z >= .62, z, np.where(z > .09, .62 - (.62 - z) * k, z - .53 * (k - 1))) - z) * w; q[0] = v
    return S
K.ator = ator34
if __name__ == "__main__":
    exec(textwrap.dedent(_fim)); _p = sys.argv[sys.argv.index("--") + 1] + "/atores.json"; j = json.load(open(_p))
    for n, g in j["gente"].items():
        k = E[n].get("perna", 1.0)
        if k != 1:
            for l in "ED": g["junta"]["canela" + l][1] = .62 - .275 * k; g["junta"]["pe" + l][1] = .62 - .53 * k
    json.dump(j, open(_p, "w"))
