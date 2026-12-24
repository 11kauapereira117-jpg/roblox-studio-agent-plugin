"""WORLDS 3D V1.3: mesmo esqueleto e mesmos pesos da V1.2, acabamento limpo de videogame. Menos malha, sem costura, ziper, risco nem fio de cabelo.
blender -b -P corpo13.py -- SAIDA [NOME ...]   (a V1.2 fica intacta: aqui so se troca o que muda)"""
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "../v12"))
import numpy as np
import corpo as K
G, V = K.G, K.V
fundir0, ator0, escurece0 = K.fundir, K.ator, K.escurece
# cores mais limpas e vivas; a identidade do Tel (mecha azul, jaqueta azul, camisa vermelha) continua
COR = {"TEL": dict(pele="E6AC84", camisa="B01820", calca="3E5688", tenis="E4DED2", cabc="33201A", cab2="1F7CF0", jaqueta="1E469C"),
       "MENINA": dict(pele="EDBC98", camisa="2F9488", calca="454E78", tenis="EDE6DC", cabc="A8502A", cab2="A8502A", jaqueta="D08A28"),
       "CHEF": dict(pele="84502F", camisa="F0EADC", calca="3C4664", tenis="34343C", cabc="2A1C18", barba="2A1C18", chapc=("F2ECE0", "E2D8C6"), avental="5C9468"),
       "DONA": dict(pele="BC8258", camisa="C8AE90", saia="8464A0", cabc="A8A4AC", cab2="C05068", avental="F0E2C4", calca="4A3E48")}


def fundir(ps, voxel, lisa=6, casca=None):
    mao = voxel < .0095 and not casca and len(ps) > 2
    return fundir0(ps, voxel * (1.45 if mao else 1.7), 5 if mao else lisa + (5 if casca else 3), casca)


def cacho(m, c, a, d, r):
    m.tubo([a - d * .45, a, a + d * .6, a + d], [r * .7, r, r * .80, r * .22], c, "cabelo", 12, .8, 5)


def topete(m, c, c2):
    """Uma massa so com seis gomos largos penteados para o lado; a mecha azul e o gomo da frente."""
    C, R, E = G.C, G.R, G.E; m.bola(R * 1.10, c, "cabelo", E, 30, 20, em=C + V(0, .012, .014), tirar=lambda p: p[2] < (.44 if p[1] < -.18 else -.05 if p[1] < .22 else -.62))
    for x, y, z, dx, dy, dz, r in ((.17, -.13, .20, -.16, -.10, .03, .105), (-.03, -.17, .225, -.17, -.05, .01, .105), (.09, -.02, .28, -.17, -.07, .05, .120), (-.10, .02, .26, -.13, -.03, .0, .115), (.06, .14, .22, -.12, .06, .02, .115), (-.10, .14, .20, -.08, .06, -.03, .105)): cacho(m, c, C + V(x, y, z), V(dx, dy, dz), r)
    m.tubo([C + V(*q) for q in ((.150, -.165, .245), (.075, -.235, .285), (-.030, -.280, .290), (-.130, -.285, .245), (-.185, -.262, .190))], [.040, .062, .060, .044, .012], c2, "cabelo", 14, .85, 6)


def longo(m, c, c2):
    C, R, E = G.C, G.R, G.E; m.bola(R * 1.10, c, "cabelo", E, 30, 20, em=C + V(0, .012, .014), tirar=lambda p: p[2] < (.48 if p[1] < -.15 else -.35))
    for i in range(6):
        a = np.radians(-100 + i * 40); d = V(np.sin(a), np.cos(a), 0); m.tubo([C + d * R * .96 + V(0, 0, .12), C + d * R * 1.06 + V(0, .01, -.12), C + d * R * .98 + V(0, .02, -.34)], [.11, .125, .070], c, "cabelo", 14, .8)
    for s in (-1, 1):
        a = C + V(s * .05, G.rosto_y(.05, .22) - .010, .245); cacho(m, c, a, V(s * .17, .02, -.115), .080)


def ator(nome, f, det=1.0):
    S = []
    for s in ator0(nome, {**f, **{k: v for k, v in COR.get(nome, {}).items()}}, .85):
        d = np.sort(np.ptp(s[0], 0)); m = s[3] if isinstance(s[3], str) else s[3][0]; ca = s[4][:, K.I["cabeca"]].min() > .9
        if not ca and m in ("tecido", "jeans", "liso", "metal") and (d[0] < .034 and d[1] < .05 or d.prod() < 2.2e-5) and s[0][:, 2].min() > .12: continue      # ziper, risco, botao, remendo
        s[2] = np.broadcast_to(np.median(s[2], 0), s[2].shape).copy() if np.ptp(s[2], 0).max() < .12 else s[2]
        if f.get("jaqueta") and not ca and np.abs(s[2] - np.array(K.cor(COR.get(nome, f).get("camisa", f["camisa"])))).max() < .02: s[0] = s[0] * V(1, .93, 1) if s[0][:, 2].max() < 1.0 else np.c_[s[0][:, 0] * .90, s[0][:, 1] * (1 - .10 * K.sm(.98, 1.06, s[0][:, 2])), s[0][:, 2]]   # camisa nunca fura a gola
        S.append(s)
    return S


K.fundir, K.topete, K.longo, K.ator = fundir, topete, longo, ator
K.escurece = lambda S, raios, *a: escurece0(S, 24, .13, .36)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); os.makedirs(a[0], exist_ok=True); L = {k: f for k, f in G.ELENCO.items() if (k in a[1:] if a[1:] else k != "GIGANTE")}
    for k in L: L[k] = {**L[k], **COR.get(k, {})}
    K.exportar(a[0], L, lambda n: .85)
