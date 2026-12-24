"""Junta os desenhos dos atores ao cenario 3D: conserta furinhos, recorta e escreve a cena para o Godot. python montar.py ATORES CENARIO_EXPORTADO SAIDA"""
import glob, json, math, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
import skia


def mistura(ch, t):
    """Chaves [t, v...] com entrada e saida suaves e velocidade continua (Hermite)."""
    T = [c[0] for c in ch]
    V = np.array([c[1:] for c in ch], float)
    if t <= T[0]:
        return V[0]
    if t >= T[-1]:
        return V[-1]
    i = next(k for k in range(len(T) - 1) if T[k] <= t <= T[k + 1])
    def tan(k):
        if k in (0, len(T) - 1):
            return (V[1] - V[0]) / (T[1] - T[0]) if k == 0 else (V[-1] - V[-2]) / (T[-1] - T[-2])
        a, b = (V[k] - V[k - 1]) / (T[k] - T[k - 1]), (V[k + 1] - V[k]) / (T[k + 1] - T[k])
        return np.where(a * b <= 0, 0, 2 * a * b / np.where(a + b == 0, 1, a + b))
    h = T[i + 1] - T[i]
    u = (t - T[i]) / h
    return (2 * u**3 - 3 * u**2 + 1) * V[i] + (u**3 - 2 * u**2 + u) * h * tan(i) + (3 * u**2 - 2 * u**3) * V[i + 1] + (u**3 - u**2) * h * tan(i + 1)


def olhar(p, a, fov):
    z = np.array(p) - a
    z /= np.linalg.norm(z)
    x = np.cross([0, 1, 0], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return [round(float(v), 6) for v in (*x, *y, *z, *p)]


def tapar(im, maior):
    """TRAVA 3 (roupa): furo fechado e minusculo entre duas pecas (cos da calca, gola) recebe a cor do vizinho mais proximo."""
    vazio = (im[..., 3] < 128).astype(np.uint8)
    n, rot, est, _ = cv2.connectedComponentsWithStats(vazio, connectivity=4)
    furos = [k for k in range(1, n) if est[k, 4] <= maior and est[k, 0] > 0 and est[k, 1] > 0]
    if not furos:
        return im, 0
    m = np.isin(rot, furos)
    grossa = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    alvo = grossa & (im[..., 3] < 250)
    _, lab = cv2.distanceTransformWithLabels((im[..., 3] < 250).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(im[..., 3] >= 250)
    dono = np.zeros((lab.max() + 1, 4), np.uint8)
    dono[lab[ys, xs]] = im[ys, xs]
    im = im.copy()
    im[alvo] = dono[lab[alvo]]
    return im, len(furos)


def pintar(txt, caixa, px):
    w, h = round(caixa[2] * px), round(caixa[3] * px)
    v = skia.SVGDOM.MakeFromStream(skia.MemoryStream(txt.replace("<svg ", f'<svg width="{w}" height="{h}" ', 1).encode(), True))
    if v is None:
        raise RuntimeError("desenho invalido")
    v.setContainerSize(skia.Size(w, h))
    s = skia.Surface(w, h)
    s.getCanvas().clear(0)
    v.render(s.getCanvas())
    return s.toarray(colorType=skia.ColorType.kBGRA_8888_ColorType).copy()


def olho_visto(txt, v):
    """Pixels de olho que aparecem mesmo: pinta o rosto com e sem os olhos (e a mao que segura por cima conta como tampa)."""
    r, c = v["rosto"], v["caixa"]
    txt = txt.replace(f'viewBox="{" ".join(map(str, c))}"', f'viewBox="{" ".join(map(str, r))}"', 1)
    a, b = (pintar(x, r, .5).astype(int) for x in (txt, re.sub("<!--o-->.*?<!--/o-->", "", txt, flags=re.S)))
    return int((np.abs(a - b)[..., :3].sum(2) > 40).sum())


def montar(atores, cenario, saida):
    d, K = json.load(open(atores + "/direcao.json")), json.load(open(atores + "/caixa.json"))
    P, E, px, fps = d["palco"], d["escala"], K["px"], d["fps"]
    t0 = time.time()
    os.makedirs(saida + "/bonecos", exist_ok=True)
    for n in ("cenario.glb", "cena.glb", "rosto.glb", "ruido.bin", "materiais.json", "shaders"):
        if not os.path.exists(f"{saida}/{n}"):
            os.symlink(f"{os.path.abspath(cenario)}/{n}", f"{saida}/{n}")
    base = json.load(open(cenario + "/cena.json"))
    fs = sorted(int(f[-10:-5]) for f in glob.glob(atores + "/q_*.json"))
    dx, z0 = P["desloca"], P["fundo"]

    def um(f):
        q = json.load(open(f"{atores}/q_{f:05d}.json"))
        t, quads, pes, poeira, furos = (f - 1) / fps, [], [], [], 0
        for n, v in q["atores"].items():
            cx = v["caixa"]
            X, z = v["x"] * E + dx, z0 + P["camadas"][n]
            for suf, dz in (("", 0), ("_mao", .07)):
                arq = f"{atores}/{n}_{f:05d}{suf}.svg"
                if not os.path.exists(arq):
                    continue
                txt = open(arq).read()
                im = pintar(txt, cx, px)
                if suf == "":
                    v["olho"] = olho_visto(txt, v)
                    im, k = tapar(im, 40 * px * px)
                    furos += k
                ys, xs = np.nonzero(im[..., 3])
                a, b, c, e = max(xs.min() - 3, 0), min(xs.max() + 4, im.shape[1]), max(ys.min() - 3, 0), min(ys.max() + 4, im.shape[0])
                nome = f"bonecos/{n}_{f:05d}{suf}.png"
                cv2.imwrite(f"{saida}/{nome}", im[c:e, a:b], [cv2.IMWRITE_PNG_COMPRESSION, 1])
                quads.append(dict(arq=nome, x0=X + (cx[0] + a / px) * E, x1=X + (cx[0] + b / px) * E, y1=-(v["y"] + cx[1] + c / px) * E, y0=-(v["y"] + cx[1] + e / px) * E, z=z + dz, eixo=X))
            for p in ("footF", "footB"):
                o = v["osso"][p]
                alto = max(0, -(o[1] + 14) * E)
                pes.append([o[0] * E + dx + .03, -z, .012, round(.19 / (1 + 5 * alto), 4)])
            pes.append([X, -z, .011, .36])
        ob = {n: dict(x=o["x"] * E + dx, y=-o["y"] * E, z=z0 + (P["camadas"][o["dono"]] + .035 if o["dono"] else -.16), giro=o["giro"], dono=o["dono"]) for n, o in q["objetos"].items()}
        c = mistura(P["camera"], t)
        p, a = c[:3] + [dx, 0, z0], c[3:6] + [dx, 0, z0]
        # TRAVA 9 (rosto cortado): nos trechos "juntos" a camera acompanha o meio do grupo e recua ate caber todo mundo
        for t0, t1, ids, *sobe in P.get("juntos", []):
            w = min(1, max(0, (t - t0) / .7)) * min(1, max(0, (t1 - t) / .7)) if t1 < fs[-1] / fps else min(1, max(0, (t - t0) / .7))
            if w > 0:
                w, xs = w * w * (3 - 2 * w), [q["atores"][i]["x"] * E + dx for i in ids]
                m, dist = (min(xs) + max(xs)) / 2, ((max(xs) - min(xs)) / 2 + .42) / (math.tan(math.radians(c[6] / 2)) * 9 / 16)
                p2, a2 = p.copy(), a.copy()
                a2[0], p2[0], p2[2] = m, m + (p[0] - a[0]) * .5, max(p[2], z0 + dist)
                p, a = p * (1 - w) + p2 * w, a * (1 - w) + a2 * w
        p = p + np.array([math.sin(t * 1.7) * .012, math.sin(t * 2.3 + 1) * .009, 0])                   # respiro de camera na mao
        for t0, forca, dura in P.get("treme", []):
            if t0 <= t < t0 + dura:
                k = forca * (1 - (t - t0) / dura) ** 2
                p, a = p + [k * math.sin(t * 95), k * math.cos(t * 81), 0], a + [k * math.sin(t * 95), k * math.cos(t * 81), 0]
        return f, dict(f=f, plano=0, camera=olhar(p, a, c[6]), fov=float(c[6]), foco=float(np.linalg.norm(p - a)), lente=32, abertura=2.4, luzes=base["quadros"][0]["luzes"], watts=[base["quadros"][0]["watts"][0], .0001, .0001][:len(base["luzes"])],
                       rostos=[], poeira=[], pes=pes, quads=quads, objetos=ob), furos, q
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(um, fs))
    # poeira do passo de corrida: nasce quando o pe rapido encosta
    for f, _, _, q in R:
        json.dump(q, open(f"{atores}/q_{f:05d}.json", "w"))
    bruto = {f: q for f, _, _, q in R}
    nuvens = []
    for n in d["atores"]:
        n = n["id"]
        for p in ("footF", "footB"):
            for a, b in zip(fs, fs[1:]):
                if b - a != 1 or a - 2 not in bruto:
                    continue
                va = abs(bruto[b]["atores"][n]["x"] - bruto[a - 2]["atores"][n]["x"]) * E * fps / 3
                ya, yb = -bruto[a]["atores"][n]["osso"][p][1], -bruto[b]["atores"][n]["osso"][p][1]
                if va > 1.2 and ya > 24 >= yb:
                    nuvens.append((b, bruto[b]["atores"][n]["osso"][p][0] * E + dx, -(z0 + .1)))
    qs = []
    for f, q, _, _ in R:
        for b, x, y in nuvens:
            u = (f - b) / (fps * .5)
            if 0 <= u < 1:
                for j in range(3):
                    q["poeira"].append([x - .05 - .16 * u * (j + .5), y - .02 * j, .05 + .10 * u * (1 + .4 * j), .05 + .10 * u + .015 * j, .42 * (1 - u) ** 1.5])
        qs.append(q)
    base.update(quadros=qs, fps=fps)
    base["ajustes"]["acab"]["vinheta"] = .2
    base["palco"] = dict(tom=P["tom"], caixote=[P["caixote"][0] + dx, P["caixote"][1], z0 - .30], sol=[base["quadros"][0]["luzes"][0][6], base["quadros"][0]["luzes"][0][8]])
    json.dump(base, open(saida + "/cena.json", "w"))
    print(f"MONTADO {len(qs)} quadros, {sum(r[2] for r in R)} furinhos de roupa tapados, {len(nuvens)} passos com poeira, {time.time() - t0:.1f} s")


if __name__ == "__main__":
    montar(*sys.argv[1:4])
