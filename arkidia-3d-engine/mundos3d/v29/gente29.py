"""Elenco V2.9: mesmas pessoas da V2.7 com cabelo de volume unico, ombro menor, numero em letra de camisa de verdade, pescoco sem fresta. blender -b -P gente29.py -- SAIDA NOME... (mesmos nomes)"""
import os, sys, json
A29_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A29_, A29_ + "/../v27", A29_ + "/../v26", A29_ + "/../v25", A29_ + "/../v24", A29_ + "/../v23"]
import bpy, bmesh
import gente27 as G27
from gente27 import *
from gente27 import veste27
import redondo29 as R29
G27.R27 = R29; FONTE = [None]; _gl = {}
def glifo(d):
    """Numero da fonte Anton (livre, ja no projeto), fatiado em grade fina para vestir a curva do peito sem quebrar."""
    if d in _gl: return _gl[d]
    FONTE[0] = bpy.data.fonts.load(A29_ + "/../../fontes/Anton-Regular.ttf", check_existing=True); t = bpy.data.curves.new("n", "FONT"); t.body = d; t.font = FONTE[0]; t.extrude = .02; t.resolution_u = 5; o = bpy.data.objects.new("n", t); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); b = bmesh.new(); b.from_mesh(me)
    v = np.array([q.co for q in b.verts]); lo, hi = v.min(0), v.max(0)
    for e in (0, 1):
        for k in np.linspace(lo[e], hi[e], 9)[1:-1]: no = [0, 0, 0]; no[e] = 1; co = [0, 0, 0]; co[e] = float(k); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no)
    b.verts.index_update(); v = np.array([q.co for q in b.verts]); F = [tuple(q.index for q in f.verts) for f in b.faces]; b.free(); bpy.data.objects.remove(o); v = (v - (lo + hi) / 2) / (hi - lo); _gl[d] = (np.c_[v[:, 0], -v[:, 2], v[:, 1]], F); return _gl[d]
def digito29(d, x0, y, z0, z1, w, por, cor, tr, s):
    v, F = glifo(d); v = v * [w * (.62 if d == "1" else .98), .016, z1 - z0] + [0, y, (z0 + z1) / 2]; v[:, 0] = x0 * .84 + s * v[:, 0]; por((v, F if s > 0 else [f[::-1] for f in F]), cor, "pano17", tr)
G27.digito = digito29
for n in ("JOG10",): E[n]["red"] = [q for q in E[n]["red"] if q not in ("remendo", "costura")]
def casca_bloco(w, b, t):                                                   # cabeca quadrada de quina redonda dos pequenos
    x, y = np.cos(w), np.sin(w); e = 2.6; f = (abs(x) ** e + abs(y) ** e) ** (-1 / e); k = np.cos(t * np.pi / 2) ** .50 if t < 1 else .02; return x * f * (cw / 2 + .004) * k, y * f * (cd_ / 2 + .004) * k + .004, Z0 + b + (ch + .010 - b) * np.sin(t * np.pi / 2)
CAB29 = {"crespo24": ("cachos", .29, .02), "cacheado25": ("cachos", .29, .03), "peruca27": ("cachos", .29, .02), "espetado24": ("topete", .285, .08), "anime27": ("arrepiado", .285, .10)}
_v = G.veste
def veste29(n, f, por):
    k = n.split(":")[0]
    if k in ("remendo27", "costura27"): return None
    if k == "careca24":                                                     # faixa unica pela nuca, bigode e sobrancelha; nada solto no alto
        a = np.linspace(-.22, np.pi + .22, 41); por(tubo([((cw / 2 + .012) * np.sign(np.cos(u)) * abs(np.cos(u)) ** .62, .004 + (cd_ / 2 + .012) * np.sign(np.sin(u)) * abs(np.sin(u)) ** .62, Z0 + .185) for u in a], .062 * np.clip(np.sin(np.linspace(.12, np.pi - .12, 41)) ** .7, .05, 1), 16)[:2], f["cabc"], "m16_cabelo", TB)
        for s in (1, -1): por(mecha((s * .004, FC - .012, Z0 + .108), (s * .080, FC - .050, Z0 + .118), (s * .150, FC - .010, Z0 + .078), .034), f["cabc"], "m16_cabelo", TB)
        return None
    if k in CAB29:
        q, al, nu = CAB29[k]; R29.penteado(q, f["cabc"], por, casca_bloco, TB, al, nu)
        if k == "crespo24": por(tubo([(.262 * np.cos(u), -.02, Z0 + .19 + .318 * np.sin(u)) for u in np.linspace(0, np.pi, 31)], .022, 8)[:2], "E8694A" if f["casaco"] != "F2C14E" else "3FA9A0", "pano17", TB)
        return None
    return _v(n, f, por)
G.veste = veste29
_a = K.ator
def ator29(n, f, d=1.0):
    S = _a(n, f, d)
    if n in RED: return S
    for q in S:                                                             # todo mundo de bloco: braco e manga encolhem em volta do proprio eixo, mais no ombro; ombro sobe menos
        v, W = q[0], q[4]; v = np.array(v, float)
        for l, s in (("E", 1), ("D", -1)):
            b = W[:, K.OSSOS.index("uarm" + l)] + W[:, K.OSSOS.index("cotov" + l)] + W[:, K.OSSOS.index("farm" + l)] + W[:, K.OSSOS.index("mao" + l)] > .5
            if not b.any(): continue
            t, _ = K.eixo(v[b], l, False); o = np.array(J["uarm" + l]); m = np.array(J["mao" + l]); m = K.abre([m], l)[0]; u = (m - o) / np.linalg.norm(m - o); tt = (v[b] - o) @ u; c = o + tt[:, None] * u; k = .78 + .14 * K.sm(.0, .22, tt); z = c + (v[b] - c) * k[:, None]; z[:, 0] -= s * .016; z[:, 2] -= .012 * (1 - K.sm(-.05, .10, tt)); v[b] = z
        q[0] = v
    return S
K.ator = ator29
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=1.0 if n in RED else .80 if n in IRIS27 else G5.ESC, iris={"JOG10": "7A4A22", "GOLEIRO": "2E7A5A", "ADV2": "3E6FA8", "EMPRESARIO": "4E7A3A"}.get(n, IRIS27.get(n, "1A1C26" if n.startswith("S_") else "4A2E1A"))) for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
