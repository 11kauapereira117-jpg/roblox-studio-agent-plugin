"""CONFERE quem atravessa quem (regra 3 do dono): M2=DADOS QS="0 4 8" blender -b -P toca3.py -- CENA . A cena devolve corpos(t) -> {nome: [objetos ou Move ou Ator]}; mostra os pares com malha cruzada."""
import sys, os, importlib; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]
from estudio2 import *; import estudio2, corpo2; from mathutils.bvhtree import BVHTree
estudio2.CINE[0] = True; corpo2.PREGA[0] = 0; comeca(90, 160, 1); cena = sys.argv[sys.argv.index("--") + 1]; m = importlib.import_module(cena).monta(os.environ["M2"]); R = {}
def objs(L):
    for x in L:
        if hasattr(x, "L"): yield from (o for o, _ in x.L)
        elif hasattr(x, "tudo"): yield from objs(x.tudo())
        elif hasattr(x, "o") and isinstance(x.o, dict): yield from x.o.values()
        else: yield x
def arv(L):
    V, F = [], []
    for o in objs(L):
        if o.hide_render or not o.type == "MESH": continue
        n = len(V); V += [q.co[:] for q in o.data.vertices]; F += [[i + n for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F) if F else None
for f in map(int, os.environ["QS"].split()):
    m["quadro"](f / 24); T = {n: arv(L) for n, L in m["corpos"](f / 24).items()}; N = [n for n in T if T[n]]
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            k = len(T[a].overlap(T[b]))
            if k: R.setdefault((a, b), []).append(f"{f}:{k}")
print("CONFERIDO", len(os.environ["QS"].split()), "quadros;", "NINGUEM ATRAVESSA" if not R else "ATRAVESSA"); [print("  ", *p, *v[:14]) for p, v in R.items()]
