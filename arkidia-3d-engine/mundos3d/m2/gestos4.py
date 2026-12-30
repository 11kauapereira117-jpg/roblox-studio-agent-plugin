"""GESTOS 4: camera por tipo de plano, boca na fala, papel que se segura e rasga de verdade, carro voador, nuvem de chuva particular."""
from turma4 import *; import wave
from rosto2 import CH
def tomada(tipo, alvo, u, dist=2., g=0., mm=None, z=None, anda=1.):          # u = 0..1 do plano; g = lado de onde filma (0 = frente). Movimento continuo e curto, nunca tremido
    a = np.asarray(alvo, float); k = (u - .5) * anda; d = lambda ang, r: np.array([np.sin(np.radians(ang)), -np.cos(np.radians(ang)), 0]) * r
    if tipo == "chao": o = a * [1, 1, 0] + d(g + 6 * k, dist * (1 - .10 * k)) + [0, 0, z or .16]; m = mm or 24
    elif tipo == "aerea": o = a + d(g + 10 * k, dist * .12) + [0, 0, z or dist]; o = o + d(g + 90, .10 * dist * k); m = mm or 26
    elif tipo == "close": o = a + d(g + 5 * k, dist * (1 - .14 * k)) + [0, 0, z or .04]; m = mm or 45
    elif tipo == "aberto": o = a * [1, 1, 0] + d(g + 8 * k, dist) + d(g + 90, .22 * dist * k) + [0, 0, z or 1.5]; m = mm or 22
    elif tipo == "lado": o = a + d(g + 16 * k, dist) + [0, 0, z or .10]; m = mm or 34
    else: o = a + d(g, dist * (1 - .10 * k)) + [0, 0, z or 0]; m = mm or 28
    camera(tuple(o), tuple(a), m)
class Voz:                                                                   # boca = volume da narracao; sem arquivo, sem fala
    def __init__(s, arq, falas=()):                                         # falas = [(ini, fim)] quando ainda nao ha gravacao
        s.e = None; s.falas = falas
        if arq and os.path.exists(arq): w = wave.open(arq); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1); s.h = w.getframerate() // 60; n = len(x) // s.h; e = np.sqrt((x[:n * s.h].reshape(n, s.h) ** 2).mean(1)); e = e / (np.percentile(e, 96) + 1); s.e = np.convolve(np.clip(e, 0, 1.1) ** .7, [.25, .5, .25], "same")
    def boca(s, c, t, forca=.62):
        f = any(x < t < y for x, y in s.falas)
        if s.e is not None or f: a = float(np.interp(t * 60, np.arange(len(s.e)), s.e, 0, 0)) if s.e is not None else abs(np.sin(t * 15.5)) * (.55 + .45 * np.sin(t * 6.1 + 1)); i = CH.index("abre"); c[i] = max(c[i] * .3, a * forca); c[CH.index("larg")] = float(c[CH.index("larg")]) * (1 - .16 * np.sin(t * 23) * a); c[CH.index("dentes")] = max(c[CH.index("dentes")], .7)
        return c
class Papel4:                                                                # folha com desenho que as duas maos seguram e rasgam. img = png ; frente para -y
    def __init__(s, img, l=.36, h=.27, sem=3):
        r = np.random.default_rng(sem); s.l, s.h = l, h; m = bpy.data.materials.new("papel4"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = no_(t, "ShaderNodeTexImage"); i.image = bpy.data.images.load(img); t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .12; b.inputs["Roughness"].default_value = .8
        nz, nx = 27, 9; zz = np.linspace(-.5, .5, nz); s.jag = .035 * np.interp(zz, np.linspace(-.5, .5, 14), r.uniform(-1, 1, 14)); s.m = []
        for g in (1, -1):
            V = np.array([(s.jag[j] + (g * .5 - s.jag[j]) * i / (nx - 1), 0, zz[j]) for j in range(nz) for i in range(nx)]); F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)[::g] for j in range(nz - 1) for i in range(nx - 1)]
            me = bpy.data.meshes.new("pp4"); me.from_pydata(V.tolist(), [], F); uv = me.uv_layers.new(name="u"); [setattr(uv.data[q.index], "uv", (V[q.vertex_index][0] + .5, V[q.vertex_index][2] + .5)) for q in me.loops]; me.materials.append(m); o = bpy.data.objects.new("pp4", me); bpy.context.collection.objects.link(o); me.attributes.new("velocity", "FLOAT_VECTOR", "POINT"); w = Malha.__new__(Malha); w.o, w.v = o, V; s.m.append((g, w))
        s.pic = [Move(lambda: caixa("pic", (0, 0, 0), (.028, .003, .022), "FFFFFF", "blusa", .0008)) for _ in range(12)]; s.r = r.uniform(-1, 1, (12, 4))
    def T(s, g, k, v, c, A):                                                  # ponto da metade g com o rasgo em k (0 inteiro, 1 separado)
        a = min(1, k / .65); b = max(0, (k - .65) / .35); q = np.asarray(v, float) * [s.l, 1, s.h]; q = q + np.outer(np.ones(len(q)), [0, 0, s.h / 2]); w = RY_(g * 34 * a); z = q @ w.T + [0, 0, -s.h / 2]; z = z + np.array([g * (.10 * b + .02 * a), 0, .05 * b]); z[:, 1] -= .10 * s.l * (np.abs(np.asarray(v)[:, 0]) * 2) ** 2 * .25; return z @ np.asarray(A).T + np.asarray(c, float)
    def poe(s, k, c, A=None, ver=True, t=0., tr=None):                       # devolve onde vao as maos (metade direita do papel x>0, esquerda x<0)
        A = np.eye(3) if A is None else A; [w.poe(s.T(g, k, w.v, c, A) if ver else w.v, ver) for g, w in s.m]
        for i, p in enumerate(s.pic): u = -1 if tr is None else t - tr - .02 * i; p.poe(np.asarray(c, float) + A @ np.array([s.r[i, 0] * .25 * min(1, u * 3), -.05 - .15 * abs(s.r[i, 1]) * u, .10 + .5 * u * abs(s.r[i, 2]) - 1.3 * u * u]), RX_(400 * u * s.r[i, 3]) @ RY_(300 * u * s.r[i, 0]), ver and 0 < u < .8)
        return {g: s.T(g, k, np.array([(g * .47, 0, -.02)]), c, A)[0] for g in (1, -1)}
def agarra(q, l, onde, dentro=(0, 0, 0), dedos=.55, dire=None): q["mao" + l] = ("m", np.asarray(onde, float) + np.asarray(dentro, float)); q["dirmix" + l] = None; q["dedos" + l] = (dedos, dedos, dedos, .5); dire and q.update({"dir" + l: dire})      # mao vai exatamente ao ponto e fecha
class Chuva:                                                                 # nuvem particular: chove so embaixo dela
    def __init__(s, n=130, raio=.40):
        liso("nvc", .95, .1, .10); s.n = Move(lambda: [bola("nvc", (x, y, z), (a, a * .8, a * .72), c, "nvc", 22) for x, y, z, a, c in ((0, 0, 0, .27, "8E9BB5"), (.27, .02, -.03, .20, "7F8CA8"), (-.27, 0, -.03, .21, "98A5BE"), (.13, -.10, .09, .20, "A8B4CA"), (-.13, .05, .11, .20, "A8B4CA"), (.42, 0, -.07, .13, "7F8CA8"), (-.42, .03, -.07, .13, "8E9BB5"))])
        r = np.random.default_rng(2); a, d = r.uniform(0, 6.28, n), raio * r.uniform(0, 1, n) ** .5; s.f = r.uniform(0, 1, n); s.p = np.c_[d * np.cos(a), d * np.sin(a) * .8, d * 0]; m_ = (np.abs(s.p[:, 0]) < .19) & (s.p[:, 1] < 0); s.p[m_, 0] = np.where(s.p[m_, 0] < 0, -1, 1) * (.20 + .8 * np.abs(s.p[m_, 0])); v = np.array([(-1, 0, 0), (1, 0, 0), (0, 0, 5), (0, 1, -1), (0, -1, -1)]) * [.008, .008, .034]; F = [(0, 4, 2), (4, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1), (0, 1, 4)]; s.v = v; s.g = Malha("gota", [(v + p, F, "c_agua", hx("8FD3FF")) for p in s.p]) if "c_agua" in MAT or liso("c_agua", .1, .8, .35) else None; s.po = Move(lambda: girado("poca", [(.01, .003), (.33, .003), (.36, .001), (.36, 0)], (0, 0, 0), "6F8FB0", "c_vidro", 40))
    def poe(s, t, x, y, z=1.62, ver=True, corpo=1.08):
        s.n.poe((x, y, z + .02 * np.sin(t * 5)), np.diag([1 + .03 * np.sin(t * 6), 1, 1 - .03 * np.sin(t * 6)]), ver); u = (s.f + t * 2.1) % 1; perto = np.linalg.norm(s.p[:, :2], axis=1) < .24; base = np.where(perto, corpo, 0.); h = (z - .2) - (z - .2 - base) * u; s.g.poe((s.v[None] + (s.p + [x, y, 0])[:, None] + np.stack([0 * h, 0 * h, h], -1)[:, None]).reshape(-1, 3), ver); s.po.poe((x, y, -.066), np.diag([1.1, .9, 1]), ver)
