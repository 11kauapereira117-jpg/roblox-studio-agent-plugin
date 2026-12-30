"""UAL 4: movimentos prontos da Universal Animation Library (Quaternius, CC0) no esqueleto do Teo e dos figurantes. Muda so o movimento, nunca a aparencia.
1) uma vez: blender -b -P ual4.py -- PACOTE.glb SAIDA.npz   2) na cena: U = Ual(npz); U.poe(q, corpo, [(t0, "Idle_Loop"), (t1, "Walk_Loop")], t, lugar, giro)
O giro de cada osso vem do pacote; o comprimento e o do boneco. Pe em contato fica travado num ponto do chao: a velocidade do corpo sai do proprio passo gravado."""
import sys, os, numpy as np
OS = ["hips", "spine.002", "spine.003", "head"] + [a + l for l in (".L", ".R") for a in ("upper_arm", "forearm", "hand", "f_index.01", "f_index.02", "f_index.03", "thigh", "shin", "foot", "toe")]; HZ = 60
def extrai(glb, sai):
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); s = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == "ARMATURE"); W = np.array(o.matrix_world); D = {}; fps = s.render.fps
    [t for t in ()]; B = [o.pose.bones["DEF-" + n] for n in OS]; R0 = np.array([W @ np.array(b.bone.matrix_local) for b in B]); D["rep"] = R0[:, :3, 3]; o.animation_data_create()
    for x in o.animation_data.nla_tracks: x.mute = True
    for a in list(bpy.data.actions):
        o.animation_data.action = a
        if a.slots: o.animation_data.action_slot = a.slots[0]
        f0, f1 = a.frame_range; n = max(2, int(round((f1 - f0) / fps * HZ)) + 1); P, R = [], []
        for f in np.linspace(f0, f1, n):
            s.frame_set(int(f), subframe=float(f - int(f))); M = np.array([W @ np.array(b.matrix) for b in B]); P.append(M[:, :3, 3]); R.append(M[:, :3, :3] @ np.linalg.inv(R0[:, :3, :3]))
        D["P|" + a.name] = np.float32(P); D["R|" + a.name] = np.float32(R)
    np.savez_compressed(sai, **D); print("EXTRAIU", len(bpy.data.actions), "movimentos")
I_ = {n: i for i, n in enumerate(OS)}; un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def ang(R): return np.degrees(np.array([np.arctan2(R[2, 1], R[2, 2]), np.arctan2(R[1, 0], R[0, 0]), np.arcsin(np.clip(-R[2, 0], -1, 1))]))      # inverso de corpo2.eu: frente, vira, tomba
def rz(g): a = np.radians(g); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
class Clipe:
    def __init__(s, P, R, rep, laco, para=False):
        s.n, s.laco, s.R = len(P), laco, R.astype(float); P = P.astype(float); s.dur = (s.n - 1) / HZ; s.P = P; s.pt, s.pit, s.yaw, s.con = {}, {}, {}, {}; h0 = rep[I_["hips"]]; s.quad = P[:, I_["hips"]] - h0
        for l in (".L", ".R"):
            f, b = I_["foot" + l], I_["toe" + l]; fr = R[:, f] @ np.array([0, -1., 0]); s.yaw[l] = np.degrees(np.arctan2(fr[:, 0], -fr[:, 1])); s.pit[l] = np.degrees(np.arcsin(np.clip(-fr[:, 2], -1, 1))); of = rep[b] - rep[f]; cal = np.array([0, .06, -rep[f][2]])
            A = P[:, b] - np.array([rz(y) @ of for y in s.yaw[l]]); B = P[:, f] + R[:, f] @ cal - np.array([rz(y) @ cal for y in s.yaw[l]]); w = (np.clip(s.pit[l] / 6, -1, 1) * .5 + .5)[:, None]; p = A * w + B * (1 - w); p[:, 2] -= rep[f][2]; s.pt[l] = p
        z = np.concatenate([s.pt[l][:, 2] for l in s.pt]); s.piso = float(np.percentile(z, 2)); V = []
        for l in s.pt:
            s.pt[l][:, 2] -= s.piso; vy = np.gradient(s.pt[l][:, 1]) * HZ; s.con[l] = s.pt[l][:, 2] < .035; V += list(vy[s.con[l]])
        s.v = float(np.median(V)) if laco and V and abs(np.median(V)) > .25 else 0.
        for l in s.pt: s.trava(l)
    def trava(s, l):                                                         # cada apoio vira UM ponto do chao; o resto do passo se ajusta aos dois lados
        p, c, n = s.pt[l], s.con[l].copy(), s.n; vz = np.abs(np.gradient(p, axis=0) * HZ - [0, s.v, 0])[:, :2].max(1); c &= vz < (max(.9, .30 * s.v + .3) if s.v else .22); m = n - 1 if s.laco else n; c = c[:m]
        if c.all(): p[:] = np.median(p, 0) * [1, 1, 0]; s.con[l] = np.ones(n, bool); s.blocos = 1; return
        ini = int(np.argmin(c)) if s.laco else 0; idx = (np.arange(m) + ini) % m; bl = []; k = 0
        while k < m:
            if c[idx[k]]:
                j = k
                while j + 1 < m and c[idx[j + 1]]: j += 1
                if j - k >= 3: bl.append((k, j))
                k = j + 1
            else: k += 1
        E = np.full((m, 3), np.nan); c[:] = False
        for a, b in bl:
            q = np.arange(a, b + 1); w = p[idx[q]] - np.outer((q - q.mean()) / HZ, [0, s.v, 0]); alvo = np.median(w, 0) * [1, 1, 0] + np.outer((q - q.mean()) / HZ, [0, s.v, 0])
            for u in range(len(q)):                                          # no laco a emenda nao pode pular
                E[q[u]] = alvo[u] - p[idx[q[u]]]; c[idx[q[u]]] = True
        ok = np.nonzero(~np.isnan(E[:, 0]))[0]
        if len(ok):
            for d in range(3): E[:, d] = np.interp(np.arange(m), ok, E[ok, d], period=m) if s.laco else np.interp(np.arange(m), ok, E[ok, d])
            p[idx] += E
        p[:, 2] = np.maximum(p[:, 2], 0); s.con[l][:m] = c
        if s.laco: p[-1] = p[0]; s.con[l][-1] = c[0]
    def em(s, A, t):
        x = (t % s.dur if s.laco else np.clip(t, 0, s.dur)) * HZ; i = min(int(x), s.n - 2); u = x - i; return A[i] * (1 - u) + A[i + 1] * u
class Ual:
    def __init__(s, arq): s.D = np.load(arq); s.rep = s.D["rep"].astype(float); s.c = {}
    def clipe(s, n):
        if n not in s.c: s.c[n] = Clipe(s.D["P|" + n], s.D["R|" + n], s.rep, n.endswith("_Loop"))
        return s.c[n]
    def escala(s, J): i = I_; return (J["coxaE"][2] - J["peE"][2]) / (s.rep[i["thigh.L"]][2] - s.rep[i["foot.L"]][2])
    def vel(s, n, J): return s.clipe(n).v * s.escala(J)                      # metros por segundo no tamanho do boneco
    def poe(s, q, corpo, nome, t, lugar, g=0., olha=.0):
        """troca o corpo de q pelo movimento "nome" no instante t (s desde o comeco). lugar = (x, y) onde o boneco estava em t=0; nos lacos de andar ele avanca sozinho para onde olha."""
        J = corpo.J; c = s.clipe(nome); k = s.escala(J); R = c.em(c.R, t); U, _, Vt = np.linalg.svd(R); R = U @ Vt; P = c.em(c.P, t); G = rz(g); o = np.array([*lugar, 0.]) + G @ np.array([0, -c.v * k * t, 0]); r = lambda n: R[I_[n]]; h = c.em(c.quad, t) * k; h[2] -= c.piso * k; voa = .65 * k * max(0, min(c.em(c.pt[l], t)[2] for l in c.pt)); h[2] -= voa      # perna curta: tempo no ar menor que o de gente
        q["raiz"] = o + G @ h; q["gira"] = g; q["bacia"] = ang(r("hips")); q["cintura"] = ang(r("hips").T @ r("spine.002")); q["peito"] = ang(r("spine.002").T @ r("spine.003")); q["cabeca"] = np.asarray(q["cabeca"]) * olha + ang(r("spine.003").T @ r("head")) * (1 - olha * .5); q["mole"] = np.zeros(3); C = r("spine.003")
        for l, e, sg in (("E", ".L", 1.), ("D", ".R", -1.)):
            a, b, m = (P[I_[n + e]] for n in ("upper_arm", "forearm", "hand")); d1, d2 = C.T @ un(b - a), C.T @ un(m - b)
            def fora(d, z): d = d.copy(); d[0] = sg * max(sg * d[0], z); return un(d)      # braco grosso nao entra no tronco
            d1, d2 = fora(d1, .035), fora(d2, .0); co = d1 * corpo.lb[0]; al = co + d2 * corpo.lb[1]; q["mao" + l] = ("p", al * [sg, 1, 1]); po = co - al * (co @ al) / (al @ al + 1e-9); po = un(po) if np.linalg.norm(po) > .004 else np.array([0, 1., 0]); q["cotov" + l] = po * [sg, 1, 1]
            H = r("hand" + e); q.pop("dirmix" + l, None); f = [un(P[I_[f"f_index.0{i}{e}"]]) for i in (1,)]; q["dir" + l] = ((C.T @ (H @ np.array([sg, 0, 0]))) * [sg, 1, 1], (C.T @ (H @ np.array([0, 0, -1.]))) * [sg, 1, 1])
            cu = [np.degrees(np.arccos(np.clip((np.trace(r(x + e).T @ r(y + e)) - 1) / 2, -1, 1))) / 85 for x, y in (("hand", "f_index.01"), ("f_index.01", "f_index.02"))]; z = float(np.clip(np.mean(cu), .08, .95)); q["dedos" + l] = (z, z, z, z * .8)
            p = c.em(c.pt[e], t); x0 = J["coxa" + l][0]; hx_ = s.rep[I_["thigh" + e]][0]; x = x0 + sg * max(sg * (p[0] - hx_) * k, .004); pit = float(c.em(c.pit[e], t)); pit = 0. if abs(pit) < 2 else pit - 2 * np.sign(pit); pe = np.array([x, p[1] * k - J["peE"][1] - s.rep[I_["foot" + e]][1] * k, max(p[2], 0) * k - voa])
            if pit < 0: pe[1] += .015; pe[2] += .057 * np.sin(np.radians(-pit))      # calcanhar do bloco e mais comprido
            q["pe" + l] = [o + G @ pe, g + float(c.em(c.yaw[e], t)), max(pit, .01) if pit >= 0 else pit, 0]; qd, jo, to = (P[I_[n + e]] for n in ("thigh", "shin", "foot")); v = un(to - qd); po = (jo - qd) - v * ((jo - qd) @ v); fr = r("thigh" + e) @ np.array([0, -1., 0]); w = min(1, np.linalg.norm(po) / .05); q["joelho" + l] = G @ un(un(po) * w + un(fr) * (1 - w) + [0, 0, 1e-6])
        return q
if __name__ == "__main__" and "--" in sys.argv: extrai(*sys.argv[sys.argv.index("--") + 1:][:2])
