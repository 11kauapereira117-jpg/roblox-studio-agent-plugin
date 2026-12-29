"""CONFERENTE do motor 2 (sem filmar): blender -b -P confere2.py -- CENA . Aponta pe deslizando, pe dentro do chao, rosto fora do quadro/tapado e rosto parado. Nao substitui assistir."""
import sys, os; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]
import importlib, re, estudio2 as E, numpy as np, bpy
from bpy_extras.object_utils import world_to_camera_view as W2; from mathutils import Vector
AT = []; o_ = E.Ator.__init__; E.Ator.__init__ = lambda s, *a, **k: (o_(s, *a, **k), AT.append(s), setattr(s, "vez", -1))[0]; p_ = E.Ator.poe
def poe(s, q, cara, pre=""): s.vez = VEZ[0]; s.q_, s.cara_ = q, list(cara); return p_(s, q, cara, pre)
E.Ator.poe = poe; VEZ = [0]; ce = sys.argv[-1]; s = E.comeca(504, 896, 1); m = importlib.import_module(ce).monta(os.environ["M2"]); t_ = open(f"{AQ}/cenas2/{ce}.py").read(); L = eval(re.search(r"^LEG = (.+)$", t_, re.M).group(1)); cortes = [a[0] for a in L]; av = {}; ant = {}; cam = s.camera
def nota(k, t): av.setdefault(k, []).append(t)
for f in range(int(m["dur"] * 24)):
    t = f / 24; VEZ[0] = f; m["quadro"](t); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); tom = sum(t >= c for c in cortes)
    for a in AT[:2]:
        if a.vez != f: continue
        h = a.c.T["cabeca"] + a.c.R["cabeca"] @ np.array([0, -.14, .13]); v = W2(s, cam, Vector(h)); dentro = .02 < v.x < .98 and .02 < v.y < .98 and v.z > 0
        fr = a.c.R["cabeca"] @ np.array([0, -1., 0]); o = np.array(cam.location); d = h + fr * .03 - o; n = np.linalg.norm(d); olha = fr @ (-d / n) > .2
        if not dentro: nota(a.nome + ": rosto fora do quadro", t)
        elif olha:
            ok, loc, _, _, ob, _ = s.ray_cast(dg, Vector(o), Vector(d / n), distance=n - .02)
            if ok and not ob.hide_render: nota(f"{a.nome}: rosto tapado por {ob.name.split('_')[0]}", t)
        P = {l: a.c.T["pe" + l] for l in "ED"}; k = (a.nome, tom)
        if k in ant and ant[k][0] == f - 1:
            for l in "ED":
                z0, z1 = ant[k][1][l][2], P[l][2]; pit = a.q_["pe" + l][2]; v_ = np.linalg.norm((P[l] - ant[k][1][l])[:2]) * 24
                if max(z0, z1) < .078 and abs(pit) < 3 and v_ > .12: nota(f"{a.nome}: pe desliza", t)
                if z1 < .055 and pit < 3 and a.q_["raiz"][2] > -.3 : nota(f"{a.nome}: pe afunda", t)
            c = ant[k][3] + 1 if np.abs(np.array(a.cara_) - ant[k][2]).max() < .004 else 0
            if c == 18: nota(a.nome + ": rosto parado", t)
        else: c = 0
        ant[k] = (f, P, np.array(a.cara_), c)
for k, v in sorted(av.items()):
    r = []; 
    for x in v: (r.append([x, x]) if not r or x - r[-1][1] > .13 else r[-1].__setitem__(1, x))
    print("CONFERE", k, " ".join(f"{a:.1f}-{b:.1f}" for a, b in r))
print("CONFERE fim", len(av), "avisos")
