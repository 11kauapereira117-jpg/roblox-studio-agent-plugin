"""Confere sozinho os defeitos do motor antigo, quadro a quadro. python conferir.py ATORES CENA [VIDEO.mp4]. Sai com erro se algum teste reprovar.
Cada teste mede o desenho ou o esqueleto de verdade; nenhum olha so o roteiro."""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np

SOLTO = .004          # parte da silhueta que pode ficar separada do corpo
LIMBOS = dict(bracoF=("armF1", "armF2", "handF"), bracoB=("armB1", "armB2", "handB"), pernaF=("legF1", "legF2", "footF"), pernaB=("legB1", "legB2", "footB"))


def pixels(arq):
    im = cv2.imread(arq, cv2.IMREAD_UNCHANGED)
    s = (im[..., 3] > 128).astype(np.uint8)
    n, rot, est, _ = cv2.connectedComponentsWithStats(s, connectivity=8)
    if n < 2:
        return 0, 1.0, 0
    ar = np.sort(est[1:, 4])[::-1]
    vazio = (im[..., 3] < 128).astype(np.uint8)
    m, _, e2, _ = cv2.connectedComponentsWithStats(vazio, connectivity=4)
    return int(ar.sum()), float(ar[1:].sum() / ar.sum()), int(sum(1 for k in range(1, m) if 0 < e2[k, 4] <= 60 and e2[k, 0] > 0 and e2[k, 1] > 0))


def conferir(atores, cena, video=None):
    d, c = json.load(open(atores + "/direcao.json")), json.load(open(cena + "/cena.json"))
    E, fps = d["escala"], d["fps"]
    qs = [json.load(open(f)) for f in sorted(glob.glob(atores + "/q_*.json"))]
    fs, qc = [q["f"] for q in qs], {q["f"]: q for q in c["quadros"]}
    R, erros = {}, {}

    def anota(teste, f, txt):
        erros.setdefault(teste, []).append((f, txt))
    if fs != list(range(1, d["quadros"] + 1)):
        anota("quadros", 0, f"{len(fs)} de {d['quadros']}")
    px = {}
    with ThreadPoolExecutor(4) as ex:
        ch = [(q["f"], p["arq"]) for q in c["quadros"] for p in q["quads"] if "_mao" not in p["arq"]]
        for (f, arq), r in zip(ch, ex.map(lambda x: pixels(f"{cena}/{x[1]}"), ch)):
            px[f, os.path.basename(arq).rsplit("_", 1)[0]] = r
    for n in [a["id"] for a in d["atores"]]:
        V = [q["atores"][n] for q in qs]
        comp = {k: [] for k in LIMBOS}
        pisca = 0
        for f, v in zip(fs, V):
            pisca = pisca + 1 if v["olho"] < 60 else 0                                              # piscada: ate .2 s de olho fechado
            if pisca > fps * .2 or not v["olhosDe"] or not set(v["olhosDe"]) <= {"F", "H", "T"}:                             # medido: so de frente ate 24 graus os dois olhos aparecem inteiros
                anota("olhos", f, f"{n}: olho {v['olho']} px, angulo {v['olhosDe']}")
            area, solto, furo = px.get((f, n), (0, 1, 0))
            if area < 5000 or v["op"] < .99:
                anota("sumiu", f, f"{n}: area {area}, opacidade {v['op']}")
            if solto > SOLTO:
                anota("membro solto", f, f"{n}: {solto:.1%} da silhueta separada")
            if furo:
                anota("roupa furada", f, f"{n}: {furo} furos")
            for m in ("handF", "handB", "head", "footF", "footB"):
                a, b = v["osso"][m][2:]
                if not (.9 < a < 1.1 and .9 < b < 1.1):
                    anota("mao ou parte inchada", f, f"{n}.{m}: escala {a:.2f} x {b:.2f}")
            for k, (a, b, e) in LIMBOS.items():
                p = [np.array(v["osso"][x][:2]) for x in (a, b, e)]
                comp[k].append(np.linalg.norm(p[1] - p[0]) + np.linalg.norm(p[2] - p[1]))
        for k, x in comp.items():
            lim = np.percentile(x, 95) * 1.12
            for f, y in zip(fs, x):
                if y > lim:
                    anota("membro esticado", f, f"{n}.{k}: {y:.0f} (normal {lim / 1.12:.0f})")
        # pe apoiado nao pode andar; o pe mais baixo nao pode ficar no ar com o boneco parado
        P = {p: np.array([v["osso"][p][:2] for v in V]) for p in ("footF", "footB")}
        chao = max(np.percentile(x[:, 1], 98) for x in P.values())
        anda = np.gradient(np.array([v["x"] for v in V])) * E * fps
        des = []
        for p, x in P.items():
            for i in range(2, len(x) - 1):
                if len({v["flip"] for v in V[max(0, i - 7):i + 8]}) == 1 and all(x[j, 1] > chao - 2.5 for j in (i - 1, i, i + 1)):
                    s = abs(x[i, 0] - x[i - 1, 0]) * E * 100
                    des.append(s)
                    if s > 2.0:
                        anota("pe deslizando", fs[i], f"{n}.{p}: {s:.1f} cm")
        for i, f in enumerate(fs):
            alto = (chao - max(P["footF"][i, 1], P["footB"][i, 1])) * E * 100
            if alto > 4 and abs(anda[i]) < .1:
                anota("flutuando parado", f, f"{n}: {alto:.0f} cm")
        # movimento: tranco (salto de um quadro so) e congelamento
        J = np.array([[v["osso"][o][:2] for o in ("head", "body", "handF", "handB", "footF", "footB")] for v in V])
        rel = J - J[:, 1:2]
        vel = np.linalg.norm(np.diff(rel, axis=0), axis=2) * E * 100
        vira = np.array([a["flip"] != b["flip"] for a, b in zip(V, V[1:])])
        for i, j in zip(*np.nonzero(vel > 24)):
            if not vira[max(0, i - 1):i + 2].any():
                anota("tranco", fs[i + 1], f"{n}: junta {j} andou {vel[i, j]:.0f} cm em um quadro")
        para = 0
        for i in range(len(vel)):
            para = para + 1 if vel[i].max() < .01 and abs(anda[i]) < .01 else 0
            visto = any(p["arq"].startswith("bonecos/" + n) and abs(p["eixo"] - qc[fs[i]]["camera"][9]) < 1.4 for p in qc[fs[i]]["quads"])
            if para > fps * .6 and visto:
                anota("congelado", fs[i], f"{n}: {para} quadros sem mexer")
        R[n] = dict(olho_minimo=min(v["olho"] for v in V), solto_maximo=round(max(px.get((f, n), (0, 1, 0))[1] for f in fs), 5), deslize_medio_cm=round(float(np.mean(des)), 2) if des else None, deslize_pior_cm=round(float(np.max(des)), 2) if des else None, maior_salto_cm=round(float(vel[~vira].max()), 1))
    for o in d.get("objetos", []):
        dist = []
        for q in qs:
            x = q["objetos"][o["id"]]
            if x["dono"]:
                a = q["atores"][x["dono"]]["anc"][x["ancora"]]
                dist.append(np.hypot(x["x"] - a[0], x["y"] - a[1]) * E * 100)
                if dist[-1] > 1.5:
                    anota("objeto fora da mao", q["f"], f"{o['id']}: {dist[-1]:.1f} cm")
            elif abs(x["x"] * E - o["x"]) > .02 or abs(-x["y"] * E - o["y"]) > .02:
                anota("objeto flutuando", q["f"], f"{o['id']} largado em ({x['x'] * E:.2f}, {-x['y'] * E:.2f})")
        giram = [any(len({q["atores"][n]["flip"] for q in qs[max(0, i - 7):i + 8]}) > 1 for n in q0["atores"]) for i, q0 in enumerate(qs)]
        por = [np.array([q["objetos"][o["id"]]["x"], q["objetos"][o["id"]]["y"]]) for q in qs]
        sal = max(np.linalg.norm(b - a) for a, b, g in zip(por, por[1:], giram[1:]) if not g) * E * 100
        if sal > 25:
            anota("objeto pulou", 0, f"{o['id']}: {sal:.0f} cm em um quadro")
        R[o["id"]] = dict(longe_da_mao_cm=round(float(max(dist or [0])), 2), maior_salto_cm=round(float(sal), 1))
    # perspectiva: camera de frente o bastante para o plano do desenho e boneco nunca colado na lente
    ang = [np.degrees(np.arctan2(abs(q["camera"][6]), q["camera"][8])) for q in c["quadros"]]
    for q, g in zip(c["quadros"], ang):
        if g > 28:
            anota("perspectiva", q["f"], f"camera a {g:.0f} graus do desenho")
        if min(q["camera"][11] - p["z"] for p in q["quads"]) < 1.2:
            anota("perspectiva", q["f"], "boneco colado na lente")
    R["camera"] = dict(maior_angulo=round(float(max(ang)), 1))
    # rosto: ninguem tapa o rosto de ninguem, e a camera nao deixa rosto pela metade nem cena vazia
    tapado, corta, vazio, pior = {}, {}, 0, 0.0
    for q in qs:
        k, dentro = qc[q["f"]], 0
        cam, tg = np.array(k["camera"]), np.tan(np.radians(k["fov"] / 2))
        for n, v in q["atores"].items():
            dela = next(p for p in k["quads"] if os.path.basename(p["arq"]) == f"{n}_{q['f']:05d}.png")
            c3 = np.array([v["osso"]["head"][0] * E + dela["eixo"] - v["x"] * E, (-v["osso"]["head"][1] + 46) * E, dela["z"]])
            r, u = 46 * E, c3 - cam[9:]
            fundo = max(.1, -(u @ cam[6:9]))
            x, rr = (u @ cam[:3]) / (fundo * tg * 9 / 16), r / (fundo * tg * 9 / 16)
            dentro += abs(x) + rr < 1
            corta[n] = corta.get(n, 0) + 1 if abs(x) - rr < 1 < abs(x) + rr else 0
            if corta[n] > fps * .4:
                anota("rosto cortado", q["f"], f"{n}: rosto na beirada ha {corta[n]} quadros")
            cob = 0.0
            for p in k["quads"]:
                if os.path.basename(p["arq"]).startswith(n + "_") or p["z"] <= dela["z"] or not (p["x0"] < c3[0] + r and p["x1"] > c3[0] - r and p["y0"] < c3[1] + r and p["y1"] > c3[1] - r):
                    continue
                im = cv2.imread(f"{cena}/{p['arq']}", cv2.IMREAD_UNCHANGED)[..., 3]
                g = np.linspace(-1, 1, 41)
                gx, gy = np.meshgrid(g, g)
                ok = gx ** 2 + gy ** 2 < 1
                ix = ((c3[0] + gx * r - p["x0"]) / (p["x1"] - p["x0"]) * im.shape[1]).astype(int)
                iy = ((p["y1"] - c3[1] - gy * r) / (p["y1"] - p["y0"]) * im.shape[0]).astype(int)
                vale = ok & (ix >= 0) & (iy >= 0) & (ix < im.shape[1]) & (iy < im.shape[0])
                cob = max(cob, float((im[iy[vale], ix[vale]] > 128).sum() / ok.sum()))
            pior = max(pior, cob)
            tapado[n] = tapado.get(n, 0) + 1 if cob > .08 else 0
            if tapado[n] > fps * .12:
                anota("rosto tapado", q["f"], f"{n}: {cob:.0%} do rosto coberto por outra pessoa")
        vazio = 0 if dentro else vazio + 1
        if vazio > fps * .3:
            anota("cena vazia", q["f"], "nenhum rosto inteiro no quadro")
    R["rosto"] = dict(maior_parte_tapada=round(pior, 3))
    if video:
        i = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", video], capture_output=True, text=True).stdout)["streams"][0]
        if int(i["nb_read_frames"]) != d["quadros"]:
            anota("video", 0, f"{i['nb_read_frames']} quadros")
        cap, ant, k = cv2.VideoCapture(video), None, 0
        while True:
            ok, im = cap.read()
            if not ok:
                break
            k += 1
            g = cv2.resize(im, (180, 320)).astype(np.float32)
            if g.mean() < 12:
                anota("tela preta", k, "")
            if ant is not None and np.abs(g - ant).mean() < .05:
                anota("video parado", k, "")
            ant = g
        R["video"] = dict(quadros=k, tamanho=f"{i['width']}x{i['height']}")
    testes = ["quadros", "olhos", "sumiu", "membro solto", "membro esticado", "mao ou parte inchada", "roupa furada", "pe deslizando", "flutuando parado", "objeto fora da mao", "objeto flutuando", "objeto pulou", "tranco", "congelado", "perspectiva", "rosto tapado", "rosto cortado", "cena vazia"] + (["video", "tela preta", "video parado"] if video else [])
    for t in testes:
        e = erros.get(t, [])
        print(("REPROVOU " if e else "ok       ") + t + (f": {len(e)}x, ex.: " + "; ".join(f"q{f} {x}" for f, x in e[:4]) if e else ""))
    print(json.dumps(R, ensure_ascii=False))
    return erros


if __name__ == "__main__":
    sys.exit(1 if conferir(*sys.argv[1:]) else 0)
