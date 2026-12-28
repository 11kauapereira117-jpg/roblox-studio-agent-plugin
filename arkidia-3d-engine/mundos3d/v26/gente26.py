"""Elenco da V2.6: o mesmo da V2.5 com quinas mais macias e a sombra viva em grafite escuro. blender -b -P gente26.py -- SAIDA NOME..."""
import os, sys, runpy
A26 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A26 + "/../v25", A26 + "/../v24", A26 + "/../v23"]
import gente25 as G25
from gente25 import *
import gente15 as G15
b_ = G15.bloco
def bloco26(w, d, z0, z1, r, n=8, *a, **k):
    if min(w, d) > .13 and z1 - z0 > .10: r = max(r, min(r * 1.75, min(w, d) / 2 - .02))
    return b_(w, d, z0, z1, r, n, *a, **k)
for m in list(sys.modules.values()):
    if getattr(m, "bloco", None) is b_: m.bloco = bloco26
G25.ESC25.update(pele="535A6E", casaco="3C4354", calca="2D3240", sapato="222630", cabc="1D202A")
EX = "485064"
for n in [q for q in E if q.startswith("S_")]:
    f = E[n]; ant = dict(f); f.update(G25.ESC25); f["x"] = [x.replace("525870", EX) for x in f["x"]]
    if ant.get("manga"): f["manga"] = f["pele"]
E["S_NAMORADA"]["cabc"] = "6A3E62"
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc="C9CFE2" if n.startswith("S_") else E[n]["cabc"], tcab=G5.ESC, iris="1A1C26" if n.startswith("S_") else "4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
