"""G1: boneco de bloco fosco com esqueleto de verdade (Armature do Blender, IK nos bracos e pernas), feito do zero pelo estilo de referencias/gelo/ESTILO.md.
Frente = -Y. Tronco tem 1 de largura. Boneco(nome, cores).alvo["maoE"] etc. sao os pontos que se animam; o esqueleto dobra sozinho."""
import bpy, bmesh, math
from math import pi, sin, cos
from mathutils import Vector, Matrix
def cor(h): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
_M = {}
def mat(h, r=.62, trama=0., brilho=0., luz=0.):
    k = (h, r, trama, brilho, luz)
    if k in _M: return _M[k]
    m = bpy.data.materials.new("m" + h); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]; b.inputs["Base Color"].default_value = cor(h); b.inputs["Roughness"].default_value = r; b.inputs["Specular IOR Level"].default_value = .35; b.inputs["Coat Weight"].default_value = brilho; b.inputs["Coat Roughness"].default_value = .25
    if luz: b.inputs["Emission Color"].default_value = cor(h); b.inputs["Emission Strength"].default_value = luz
    if trama:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 90; t.inputs["Detail"].default_value = 2; q = n.new("ShaderNodeTexCoord"); bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = trama; bp.inputs["Distance"].default_value = .01; L = m.node_tree.links; L.new(q.outputs["Object"], t.inputs["Vector"]); L.new(t.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    _M[k] = m; return m
def obj(nome, V, F, m, pai=None):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V], [], F); m and me.materials.append(m); [setattr(p, "use_smooth", True) for p in me.polygons]
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); o.parent = pai; return o
def contorno(w, d, r, n=6, e=None):                                             # retangulo de canto redondo, ou superelipse (e)
    if e: return [(w / 2 * abs(cos(a)) ** (2 / e) * (1 if cos(a) >= 0 else -1), d / 2 * abs(sin(a)) ** (2 / e) * (1 if sin(a) >= 0 else -1)) for a in (2 * pi * i / 72 for i in range(72))]
    P = []; r = min(r, w / 2 - 1e-4, d / 2 - 1e-4)
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): P += [(sx * (w / 2 - r) + r * cos(pi / 2 * (k + i / n)), sy * (d / 2 - r) + r * sin(pi / 2 * (k + i / n))) for i in range(n + 1)]
    return P
def bloco(nome, w, d, z0, z1, m, r=.06, x=0, y=0, nz=2, e=None, pai=None, taper=1., rz=None):   # bloco macio em pe, com nz fatias para dobrar
    rz = rz or r; N = 6; A = [(z0 + rz * (1 - cos(pi / 2 * i / N)), rz * (1 - sin(pi / 2 * i / N))) for i in range(N + 1)]; B = [(z0 + rz + (z1 - z0 - 2 * rz) * i / nz, 0) for i in range(1, nz)]; C = [(z0 + z1 - z, s) for z, s in A[::-1]]; V = []; S = A + B + C; c0 = contorno(w, d, r, e=e); k = len(c0)
    for z, s in S: f = 1 + (taper - 1) * (z - z0) / (z1 - z0); V += [(x + px * (1 - 2 * s / w) * f, y + py * (1 - 2 * s / d) * f, z) for px, py in c0]
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(S) - 1) for j in range(k)] + [tuple(range(k)), tuple(range((len(S) - 1) * k, len(S) * k))]
    return obj(nome, V, F, m, pai)
def bola(nome, c, r, m, pai=None, n=28):
    r = (r,) * 3 if isinstance(r, (int, float)) else r; V = [(c[0] + r[0] * sin(pi * i / n) * cos(2 * pi * j / n), c[1] + r[1] * sin(pi * i / n) * sin(2 * pi * j / n), c[2] + r[2] * cos(pi * i / n)) for i in range(1, n) for j in range(n)]; F = [((i) * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(n - 2) for j in range(n)] + [tuple(range(n)), tuple(range((n - 2) * n, (n - 1) * n))]; return obj(nome, V, F, m, pai)
def tubo(nome, P, r, m, pai=None, n=12):
    P = [Vector(p) for p in P]; V = []; up = Vector((0, 0, 1)); K = len(P); R = r if callable(r) else (lambda u: r)
    for i, p in enumerate(P): t = (P[min(i + 1, K - 1)] - P[max(i - 1, 0)]).normalized(); a = t.cross(up if abs(t.z) < .95 else Vector((0, 1, 0))).normalized(); b = t.cross(a); V += [p + (a * cos(2 * pi * j / n) + b * sin(2 * pi * j / n)) * R(i / (K - 1)) for j in range(n)]
    return obj(nome, V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(K - 1) for j in range(n)] + [tuple(range(n)), tuple(range((K - 1) * n, K * n))], m, pai)
def vazio(nome, p, pai=None): o = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(o); o.location = p; o.parent = pai; o.rotation_mode = "XYZ"; return o
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
OM = (.49, 0, 1.625); AB = math.radians(40); DB = (sin(AB), 0, -cos(AB)); LB, LA = .43, .43   # ombro, abertura dos bracos no descanso, tamanho do braco e do antebraco
PL, PW, PT, FT = .185, .135, .052, .038; DX = (.090, 0, -.090); FL = ((.100, .085), (.108, .090), (.096, .080))      # palma (comprimento, meia largura, meia grossura), dedos
None_ = None
def funde(nome, P, voxel, alisa, m):                                             # varias pecas viram uma pele continua
    bpy.context.view_layer.update(); V, F = [], []
    for o in P: k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    o = obj(nome, V, F, m); a = o.modifiers.new("r", "REMESH"); a.mode = "VOXEL"; a.voxel_size = voxel; a.use_smooth_shade = True; b = o.modifiers.new("s", "SMOOTH"); b.iterations = alisa; b.factor = .5; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; [setattr(p, "use_smooth", True) for p in me.polygons]; return o
class Boneco:
    HB = 1.795                                                                   # base da cabeca
    def __init__(s, nome, pele, blusa, calca, sapato, cabelo, detalhe="FFFFFF"):
        s.n = nome; s.c = dict(pele=mat(pele, .60), blusa=mat(blusa, .78, .25), calca=mat(calca, .80, .30), sapato=mat(sapato, .5), cabelo=mat(cabelo, .42), preto=mat("0B0908", .45), det=mat(detalhe, .55)); s.maos = {}; s.ultq = {}; s.esqueleto(); s.corpo(); s.cara()
    def esqueleto(s):
        a = bpy.data.armatures.new(s.n); s.rig = o = bpy.data.objects.new(s.n, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; s.eixo = {}; bpy.ops.object.mode_set(mode="EDIT"); E = a.edit_bones
        def osso(n, h, t, pai=None, lig=False): b = E.new(n); b.head, b.tail = h, t; b.parent = E[pai] if pai else None; b.use_connect = lig; return b
        osso("raiz", (0, .3, 0), (0, .6, 0)); osso("quadril", (0, 0, .90), (0, 0, 1.12), "raiz"); osso("tronco", (0, 0, 1.12), (0, 0, 1.80), "quadril", True); osso("cabeca", (0, 0, 1.80), (0, 0, 2.45), "tronco", True)
        for l, g in (("E", 1), ("D", -1)):
            d = Vector((g * DB[0], 0, DB[2])); o0 = Vector((g * OM[0], 0, OM[2])); co = o0 + d * LB + Vector((g * .012, -.030, -.012)); pu = o0 + d * (LB + LA); N = Vector((g * DB[2], 0, -DB[0])); N = Vector((-g * abs(DB[2]), 0, -DB[0]))      # N = para onde a palma olha
            osso("clav" + l, (g * .12, 0, OM[2]), o0, "tronco"); osso("braco" + l, o0, co, "clav" + l); osso("ante" + l, co, pu, "braco" + l, True); m = osso("mao" + l, pu, pu + d * PL, "ante" + l, True); T = d.cross(N) * -g; s.eixo[l] = (pu.copy(), d.copy(), N.copy(), T.copy())
            H = [m]
            for q, x in enumerate(DX): a = pu + d * PL + T * x; k = FL[q]; H += [osso(f"d{q}a{l}", a, a + d * k[0], "mao" + l), osso(f"d{q}b{l}", a + d * k[0], a + d * (k[0] + k[1]), f"d{q}a{l}", True)]
            td = (T * .80 + d * .60).normalized(); a = pu + d * .062 + T * .115; H += [osso("pola" + l, a, a + td * .085, "mao" + l), osso("polb" + l, a + td * .085, a + td * .160, "pola" + l, True)]
            for b in H: b.align_roll(N); b["mao"] = 1
            osso("coxa" + l, (g * .255, 0, .88), (g * .255, -.015, .48), "quadril"); osso("canela" + l, (g * .255, -.015, .48), (g * .255, 0, .10), "coxa" + l, True); osso("pe" + l, (g * .255, 0, .10), (g * .255, -.25, .10), "raiz")
        for b in E:
            if "mao" not in b: b.roll = 0
            if b.name[:4] in ("clav", "cabe"): b.inherit_scale = "NONE"                # a respiracao do tronco nao estica braco nem cabeca
        bpy.ops.object.mode_set(mode="OBJECT"); s.alvo = {}
        for p in o.pose.bones: p.rotation_mode = "XYZ"
        for l, g in (("E", 1), ("D", -1)):
            for t, b, p, q in (("mao", "ante", s.eixo[l][0], (g * 2.1, -1.0, .35)), ("pe", "canela", (g * .255, 0, .10), (g * .30, -3, .5))):
                s.alvo[t + l] = vazio(t + l, p, o); s.alvo[t + "P" + l] = vazio(t + "P" + l, q, o); k = o.pose.bones[b + l].constraints.new("IK"); k.target = s.alvo[t + l]; k.chain_count = 2; k.pole_target = s.alvo[t + "P" + l]; k.pole_angle = 0; k.use_stretch = False; k.iterations = 500
            k = o.pose.bones["mao" + l].constraints.new("COPY_ROTATION"); k.target = s.alvo["mao" + l]; s.alvo["mao" + l].rotation_mode = "QUATERNION"       # o punho segue o alvo: Y = dedos, Z = palma
            k = o.pose.bones["pe" + l].constraints.new("COPY_LOCATION"); k.target = s.alvo["pe" + l]       # o pe fica reto no chao, nao gira com a canela
        s.ctl = {}; s.treme = {}
        for l in "ED": a = s.alvo["mao" + l]; c = s.ctl[l] = vazio("ctl" + l, a.location, o); c.rotation_mode = "QUATERNION"; t = s.treme[l] = vazio("treme" + l, (0, 0, 0), c); a.parent = t; a.location = (0, 0, 0)
        s.polos()
    def polos(s):                                                                # acha o angulo do polo que deixa o osso reto na pose de descanso
        for b in s.rig.data.bones:
            if b.name[:-1] not in ("ante", "canela"): continue
            t = "mao" if b.name[0] == "a" else "pe"; pai = b.parent; P = s.alvo[t + "P" + b.name[-1]].location; eixo = (b.tail_local - pai.head_local).normalized(); v = P - pai.head_local; pr = (v - eixo * v.dot(eixo)).normalized(); X = pai.matrix_local.to_3x3().col[0]; X = (X - eixo * X.dot(eixo)).normalized(); s.rig.pose.bones[b.name].constraints[0].pole_angle = -math.atan2(X.cross(pr).dot(eixo), X.dot(pr))
    def pele(s, o, f):                                                           # f(z) -> {osso: peso}
        o.parent = s.rig; G = {}
        for v in o.data.vertices:
            for b, w in f(v.co).items():
                if w > 0: (G.get(b) or G.setdefault(b, o.vertex_groups.new(name=b))).add([v.index], w, "REPLACE")
        k = o.modifiers.new("esqueleto", "ARMATURE"); k.object = s.rig; return o
    def corpo(s):
        c = s.c; tr = lambda v: {"tronco": sm(1.0, 1.24, v.z), "quadril": 1 - sm(1.0, 1.24, v.z)}
        s.blusa(); s.pele(bloco("cos", 1.012, .525, .86, 1.20, c["calca"], .075, nz=5), tr); s.pele(bloco("peitilho", .60, .06, 1.12, 1.62, c["calca"], .028, y=-.250, nz=6), tr); s.pele(bloco("bolso", .30, .03, 1.30, 1.50, c["calca"], .014, y=-.284, nz=3), tr)
        for g in (1, -1): s.pele(bloco("alca", .11, .05, 1.50, 1.855, c["calca"], .02, x=g * .245, y=-.245, nz=4), tr); s.pele(bloco("alcac", .11, .50, 1.815, 1.858, c["calca"], .018, x=g * .245, y=0, nz=1), tr); o = bola("botao", (0, 0, 0), (.045, .018, .045), c["det"]); s.pele_mover(o, (g * .245, -.292, 1.575), tr)
        for l, g in (("E", 1), ("D", -1)):
            s.mao(l, g)
            f = lambda v, l=l: {"coxa" + l: sm(.36, .60, v.z), "canela" + l: 1 - sm(.36, .60, v.z)}
            s.pele(bloco("perna", .485, .49, .10, .98, c["calca"], .065, x=g * .255, nz=18), f); s.pele(bloco("sapato", .50, .62, 0, .17, c["sapato"], .07, x=g * .255, y=-.055, nz=2, rz=.05), lambda v, l=l: {"pe" + l: 1}); s.pele(bloco("solado", .52, .64, -.005, .05, c["det"], .07, x=g * .255, y=-.055, nz=1, rz=.018), lambda v, l=l: {"pe" + l: 1})
    def blusa(s):                                                                # tronco e bracos numa malha so: o ombro nunca abre vao
        P = [bloco("t", .985, .50, .90, 1.835, None_, .085, nz=4)]
        for l, g in (("E", 1), ("D", -1)): o = bloco("b", .236, .236, -(LB + LA - .085), .150, None_, .055, nz=4, taper=1.44); o.matrix_world = Matrix.Translation((g * OM[0], 0, OM[2])) @ Matrix.Rotation(-g * AB, 4, "Y"); P.append(o)
        o = funde("blusa", P, .017, 7, s.c["blusa"]); me = o.data; W = []
        for v in me.vertices:
            g = 1 if v.co.x > 0 else -1; q = v.co - Vector((g * OM[0], 0, OM[2])); d = Vector((g * DB[0], 0, DB[2])); t = q.dot(d); p = (q - d * t).length; W.append([(1 - sm(.24, .31, p)) * sm(-.03, .17, t), sm(LB - .10, LB + .10, t), g])
        viz = [[] for _ in W]; [(viz[a].append(b), viz[b].append(a)) for a, b in (e.vertices for e in me.edges)]; A = [w[0] for w in W]
        for _ in range(14): A = [.4 * A[i] + .6 * sum(A[k] for k in viz[i]) / len(viz[i]) for i in range(len(A))]
        D = {}
        for v, a, w in zip(me.vertices, A, W): l = "E" if w[2] > 0 else "D"; h = sm(1.0, 1.24, v.co.z); D[tuple(v.co)] = {"braco" + l: a * (1 - w[1]), "ante" + l: a * w[1], "tronco": (1 - a) * h, "quadril": (1 - a) * (1 - h)}
        s.pele(o, lambda c_: D[tuple(c_)]); o.modifiers["esqueleto"].use_deform_preserve_volume = True; s.tr = o
    def mao(s, l, g):                                                            # palma, 3 dedos e polegar, cada um com duas dobras, numa pele so
        pu, d, N, T = s.eixo[l]; M = Matrix((T, d, N)).transposed().to_4x4(); M.translation = pu; P = []                                                    # local: x polegar, y dedos, z palma
        def pc(w, h, a, b, r, x=0, z=0): o = bloco("p", w, h, a, b, None_, r, nz=2); [setattr(v, "co", (v.co.x + x, v.co.z, v.co.y + z)) for v in o.data.vertices]; P.append(o); return o
        pc(2 * PW, 2 * PT, -.02, PL + .012, .045); pc(.185, .115 - .012, -.17, .03, .045)
        for q, x in enumerate(DX): pc(.078, 2 * FT, PL - .05, PL + sum(FL[q]) + .012, .034, x)
        a = Vector((.115, .062, 0)); u = Vector((.80, .60, 0)); o = bloco("p", .086, 2 * FT + .004, -.06, .172, None_, .036, nz=2); [setattr(v, "co", a + u * v.co.z + Vector((-.6, .8, 0)) * v.co.x + Vector((0, 0, 1)) * v.co.y) for v in o.data.vertices]; P.append(o)
        o = funde("mao" + l, P, .0085, 3, s.c["pele"]); D = {}
        for v in o.data.vertices:
            x, y, z = v.co; W = {}; pt = (Vector((x, y, 0)) - a); t = pt.dot(u); lado = abs(pt.dot(Vector((-.6, .8, 0))))
            tp = sm(-.030, .030, t) * (1 - sm(.050, .075, lado)) if x > .10 and y < PL + .02 else 0
            if tp: b = sm(.060, .110, t); W = {"pola" + l: tp * (1 - b), "polb" + l: tp * b, "mao" + l: 1 - tp}
            elif y > PL - .03: q = min(range(3), key=lambda k: abs(DX[k] - x)); e = sm(PL - .03, PL + .025, y); b = sm(PL + FL[q][0] - .025, PL + FL[q][0] + .025, y); W = {"mao" + l: 1 - e, f"d{q}a{l}": e * (1 - b), f"d{q}b{l}": e * b}
            else: b = sm(-.05, .02, y); W = {"mao" + l: b, "ante" + l: 1 - b}
            v.co = M @ v.co; D[tuple(v.co)] = W
        if M.determinant() < 0: o.data.flip_normals()
        s.pele(o, lambda c_: D[tuple(c_)]); o.modifiers["esqueleto"].use_deform_preserve_volume = True; s.maos[l] = o
        p = bloco("punho", .262, .262, -.033, .033, s.c["det"], .065, nz=1, rz=.026); p.data.transform(Matrix.Translation(pu - d * .090) @ Matrix.Rotation(-g * AB, 4, "Y")); s.pele(p, lambda v: {"ante" + l: 1})
    def dedos(s, f, l, a, b, pol=None, abre=0.):                                 # a, b = dobra das juntas em graus (numero, ou um por dedo) ; pol = (levanta, dobra, junta)
        for q in range(3): s.osso(f, f"d{q}a{l}", (a if isinstance(a, (int, float)) else a[q], 0, (q - 1) * abre * (1 if l == "D" else -1))); s.osso(f, f"d{q}b{l}", (b if isinstance(b, (int, float)) else b[q], 0, 0))
        if pol: s.osso(f, "pola" + l, (pol[0], 0, (pol[2] if len(pol) > 2 else 0) * (1 if l == "D" else -1))); s.osso(f, "polb" + l, (pol[1], 0, 0))
    def pega(s, f, l, pt, F, N):                                                 # leva o CENTRO DA PALMA a pt; F = para onde vao os dedos, N = para onde olha a palma
        F = Vector(F).normalized(); N = Vector(N); N = (N - F * N.dot(F)).normalized(); e = s.ctl[l]; q = Matrix((F.cross(N), F, N)).transposed().to_quaternion(); u = s.ultq.get(l)
        if u and u.dot(q) < 0: q.negate()
        s.ultq[l] = q.copy(); e.rotation_quaternion = q; e.location = Vector(pt) - F * (PL / 2); e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_quaternion", frame=f)
    def pele_mover(s, o, p, f): [setattr(v, "co", v.co + Vector(p)) for v in o.data.vertices]; return s.pele(o, f)
    def cara(s):
        c = s.c; s.cab = K = vazio("cab" + s.n, (0, 0, 0)); K.parent = s.rig; K.parent_type = "BONE"; K.parent_bone = "cabeca"; K.matrix_parent_inverse = Matrix.Identity(4); K.location = (0, 0, 0); K.rotation_mode = "XYZ"; bpy.context.view_layer.update(); K.matrix_world = Matrix.Translation((0, 0, s.HB)); W = .70; H = .66
        s.rosto = bloco("rosto", W, .66, 0, H, c["pele"], .1, e=2.9, nz=16, rz=.115, pai=K)
        A = 64; borda = lambda a: .47 - .035 * cos(3 * a) if abs(a) < .72 else .47 - .21 * sm(.72, .92, abs(a)) - .10 * sm(1.7, 2.3, abs(a)) - .02 * sm(2, 3, abs(a)); V = []; N = 13; e = 2.9      # cabelo: casca grossa e lisa, franja na frente
        def raio(a, w, d): return 1 / ((abs(sin(a)) / (w / 2)) ** e + (abs(cos(a)) / (d / 2)) ** e) ** (1 / e)
        AN = [-pi + 2 * pi * i / A for i in range(A)]
        for q in range(N + 4):
            for a in AN:
                b = borda(a); w, d = W + .13, .66 + .13
                if q == 0: r, z = raio(a, W - .02, .64), b + .012
                elif q == 1: r, z = raio(a, W + .06, .72), b
                else: u = (q - 2) / (N + 1); th = pi / 2 * max(0, (u - .40) / .60); z0 = b + .03; zt = .655; z = z0 + (zt - z0) * min(1, u / .40) * .55 if u < .40 else z0 + (zt - z0) * .55 + (.80 - z0 - (zt - z0) * .55) * sin(th) ** .9; r = raio(a, w, d) * (cos(th) ** .55 if th < 1.5607 else .02)
                V.append((r * sin(a), -r * cos(a), z))
        F = [(i * A + j, i * A + (j + 1) % A, (i + 1) * A + (j + 1) % A, (i + 1) * A + j) for i in range(N + 3) for j in range(A)] + [tuple(range((N + 3) * A, (N + 4) * A))]; obj("cabelo", V, F, c["cabelo"], K)
        tubo("topete", [(.20 - .42 * u, -.27 - .10 * sin(pi * u), .655 + .115 * sin(pi * u * .9) + .05 * u) for u in (i / 20 for i in range(21))], lambda u: .125 * math.sqrt(max(.03, 1 - abs(2 * u - .9) ** 3)) if u < .95 else .035, c["cabelo"], K, 20)
        for g in (1, -1): bola("orelha", (g * .352, .02, .27), (.035, .065, .085), c["pele"], K)
        s.f = vazio("face", (0, -.5, .30), K)
        def colar(o, off=.0035): k = o.modifiers.new("cola", "SHRINKWRAP"); k.target = s.rosto; k.wrap_method = "PROJECT"; k.use_project_y = True; k.use_positive_direction = True; k.use_negative_direction = False; k.offset = off; k.project_limit = 0; k.wrap_mode = "ABOVE_SURFACE"; return o
        def disco(n, w, h, m, x, z, off): R = 7; J = 40; V = [(0, 0, 0)] + [(w * i / R * cos(2 * pi * j / J), 0, h * i / R * sin(2 * pi * j / J)) for i in range(1, R + 1) for j in range(J)]; F = [(0, 1 + j, 1 + (j + 1) % J) for j in range(J)] + [(1 + i * J + j, 1 + (i + 1) * J + j, 1 + (i + 1) * J + (j + 1) % J, 1 + i * J + (j + 1) % J) for i in range(R - 1) for j in range(J)]; o = obj(n, V, F, m, s.f); o.location = (x, 0, z); return colar(o, off)
        def fita(n, P, e_, x, z, off=.004):                                      # traco com ponta arredondada
            V = []; K_ = len(P); Q = [Vector((p[0], 0, p[1])) for p in P]
            for i, p in enumerate(Q): t = (Q[min(i + 1, K_ - 1)] - Q[max(i - 1, 0)]).normalized(); nn = Vector((-t.z, 0, t.x)); u = i / (K_ - 1); ee = e_ * math.sqrt(max(.01, 1 - abs(2 * u - 1) ** 8)); V += [p + nn * ee * k for k in (-1, -.5, 0, .5, 1)]
            o = obj(n, V, [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(K_ - 1) for j in range(4)], c["preto"], s.f); o.location = (x, 0, z); return colar(o, off)
        s.olho = {}; s.fecho = {}; s.sob = {}; s.bri = {}
        for l, g in (("E", 1), ("D", -1)): s.olho[l] = disco("olho", .0265, .046, c["preto"], g * .112, 0, .0035); s.bri[l] = disco("brilho", .0068, .0095, mat("FFFFFF", .4, luz=.25), g * .112 - .007, .018, .0055); s.fecho[l] = fita("fecho", [(-.038 + .076 * u, .016 * sin(pi * u)) for u in (i / 16 for i in range(17))], .0065, g * .112, -.01); s.sob[l] = fita("sobr", [(-.044 + .088 * u, .017 * sin(pi * u)) for u in (i / 16 for i in range(17))], .0075, g * .115, .082)
        zb = -.125; s.boca = dict(sorri=fita("b1", [(-.064 + .128 * u, -.036 * sin(pi * u)) for u in (i / 20 for i in range(21))], .0080, 0, zb), oh=disco("b2", .027, .037, mat("2A0E10", .6), 0, zb, .0035), grito=disco("b3", .060, .072, mat("2A0E10", .6), 0, zb - .012, .0035), torta=fita("b4", [(-.058 + .116 * u, .011 * sin(3 * pi * u) + .010 * sin(pi * u)) for u in (i / 24 for i in range(25))], .0070, 0, zb)); s.lin = disco("lingua", .038, .025, mat("C4545A", .6), 0, zb - .052, .0052)
    # ---- atuacao: chaves de verdade na linha do tempo
    def rosto_em(s, f, boca, olhos="aberto", sob=(0, 0), olha=(0, 0), tam=1., aperta=1., sobs=None):  # sob = (altura, inclina) ; olha = desvio do olhar ; troca seca, como na referencia
        for n, o in s.boca.items(): mostra(o, f, n == boca)
        mostra(s.lin, f, boca == "grito")
        for l, g in (("E", 1), ("D", -1)):
            [mostra(o, f, olhos == "aberto") for o in (s.olho[l], s.bri[l])]; mostra(s.fecho[l], f, olhos != "aberto"); s.fecho[l].scale = (1, 1, -1 if olhos == "piscada" else 1); s.fecho[l].keyframe_insert("scale", frame=f)
            for o, x, z in ((s.olho[l], g * .112, 0), (s.bri[l], g * .112 - .007, .018 * tam)): o.location = (x + olha[0], 0, z + olha[1]); o.scale = (tam, 1, tam * aperta); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
            if sobs: sob = sobs[l]                                              # uma sobrancelha de cada jeito
            b = s.sob[l]; b.location = (g * .115 + olha[0] * .4, 0, .082 + sob[0] + olha[1] * .4); b.rotation_euler = (0, -g * sob[1] * -1, 0); b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
    def osso(s, f, n, rot=None, loc=None, esc=None):
        p = s.rig.pose.bones[n]
        if rot is not None: p.rotation_euler = [math.radians(a) for a in rot]; p.keyframe_insert("rotation_euler", frame=f)
        if loc is not None: p.location = loc; p.keyframe_insert("location", frame=f)
        if esc is not None: p.scale = esc; p.keyframe_insert("scale", frame=f)
def mostra(o, f, v): o.hide_render = not v; o.keyframe_insert("hide_render", frame=f)
def poe(o, f, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
def curvas(ids, tipo="QUART", troca=()):                                         # rapido no comeco, suave no fim
    for i in ids:
        ad = i.animation_data
        if not ad or not ad.action: continue
        for ly in ad.action.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "CONSTANT" if i in troca or "hide" in fc.data_path else tipo; k.easing = "EASE_OUT"
