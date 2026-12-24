"""Episodio hibrido: criaturas e cenarios 3D (motor atual) + humanos 2D originais. python episodio.py DIRECAO.py OBRA passo [ids]
passos: roteiro | atores | montar CENA. A direcao tem PLANOS (ver episodios/sombra_tres_batidas/hibrido.py). Tudo em metros, no chao do plano: x = direita da camera, y = para longe dela."""
import glob, importlib.util, json, math, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
E = .0031


def carregar(arq):
    s = importlib.util.spec_from_file_location("direcao_ep", arq)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def mundo(b, v):
    """Do chao do plano para o mundo do Blender."""
    c, s = math.cos(math.radians(b[2])), math.sin(math.radians(b[2]))
    return [round(b[0] + c * v[0] - s * v[1], 4), round(b[1] + s * v[0] + c * v[1], 4), *v[2:]]


def girar(b, m):
    m = dict(m, em=mundo(b, m["em"]), giro=m.get("giro", 0) + b[2])
    if "mao" in m:
        k = {}
        for l, h in m["mao"].items():
            em = h["em"]
            k[l] = h if isinstance(em, str) else dict(h, em=[[q[0], mundo(b, q[1]), *q[2:]] for q in em] if isinstance(em[0], list) else mundo(b, em))
        m["mao"] = k
    return m


def roteiro(D, o):
    P = []
    for p in D.PLANOS:
        c = dict(p["cam"])
        for k in ("de", "ate", "alvo", "alvo2", "foco", "ilumina"):
            if k in c:
                c[k] = mundo(p["base"], c[k])
        P.append(dict(p, atores={n: girar(p["base"], m) for n, m in p["monstros"].items()}, cam=c))
        for k in ("gente", "monstros", "tom"):
            P[-1].pop(k, None)
    os.makedirs(o, exist_ok=True)
    json.dump(dict(titulo=D.TITULO, fps=D.FPS, musica=[], personagens={}, planos=P), open(o + "/roteiro.json", "w"), ensure_ascii=False)
    t = [dict(id=p["id"], cena=p["cena"], inicio=p["ini"], quadros=quadros(D, p)) for p in D.PLANOS]
    json.dump(dict(fps=D.FPS, total=sum(x["quadros"] for x in t), planos=t), open(o + "/tempo.json", "w"))
    print("ROTEIRO", len(P), "planos,", sum(x["quadros"] for x in t), "quadros;", {c: sum(x["quadros"] for x in t if x["cena"] == c) for c in {x["cena"] for x in t}})


def quadros(D, p):
    return round(p["fim"] * D.FPS) - round(p["ini"] * D.FPS)


def atores(D, o, ids):
    def um(p):
        a = f"{o}/atores/{p['id']}"
        d = dict(fps=D.FPS, quadros=quadros(D, p), escala=E, pixels=p.get("pixels", 2.2), objetos=[], atores=[{k: v for k, v in g.items() if k not in ("prof", "gira", "sobe", "esc")} for g in p["gente"]])
        os.makedirs(o + "/atores", exist_ok=True)
        json.dump(d, open(a + ".json", "w"))
        r = subprocess.run([sys.executable, AQUI + "/atores.py", a + ".json", a, "--partes", "1"], capture_output=True, text=True)
        return p["id"], r.returncode, (r.stdout + r.stderr)[-1500:]
    t0 = time.time()
    ps = [p for p in D.PLANOS if p["gente"] and (not ids or p["id"] in ids)]
    ruim = 0
    with ThreadPoolExecutor(4) as ex:
        for i, c, s in ex.map(um, ps):
            if c:
                ruim += 1
                print("ERRO", i, s)
    print(f"ATORES de {len(ps)} planos em {time.time() - t0:.0f} s")
    if ruim:
        sys.exit(1)


def chave(v, t):
    if not isinstance(v, list):
        return v
    if t <= v[0][0]:
        return v[0][1]
    for a, b in zip(v, v[1:]):
        if t < b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            u = 1 - (1 - u) ** 3 if len(b) > 2 else u * u * (3 - 2 * u)
            return a[1] + (b[1] - a[1]) * u
    return v[-1][1]


def montar(D, o, cena):
    import montar as M
    t0, g = time.time(), f"{o}/{cena}"
    base = json.load(open(g + "/cena.json"))
    if "palco" in base:
        base = json.load(open(g + "/cena_blender.json"))
    else:
        json.dump(base, open(g + "/cena_blender.json", "w"))
    onde = {i: (a, b) for i, a, b in json.load(open(g + "/planos.json"))}
    por = {q["f"]: q for q in base["quadros"]}
    os.makedirs(g + "/bonecos", exist_ok=True)
    furos = 0
    tarefas = []
    for p in D.PLANOS:
        if p["id"] not in onde:
            continue
        f0, f1 = onde[p["id"]]
        zc = np.mean([por[f]["camera"][6:9] for f in range(f0, f1 + 1)], 0)
        vira = math.atan2(zc[0], zc[2])                                    # o desenho fica de frente para a camera do plano
        for f in range(f0, f1 + 1):
            por[f].update(quads=[], objetos={}, tom=p.get("tom") or D.TOM.get(cena, [1, 1, 1]), luz2d=p.get("luz2d", D.LUZ2D.get(cena, .10)), rostos=[], pes=por[f].get("pes") or [])
            if p["gente"] and (not os.environ.get("SO") or p["id"] in os.environ["SO"].split()):                 # SO="a1 b2": monta so os planos refeitos
                tarefas.append((p, f, f - f0 + 1, vira))

    def um(x):
        p, f, k, vira = x
        a, t, quads, pes, n_furos = f"{o}/atores/{p['id']}", (k - 1) / D.FPS, [], [], 0
        q = json.load(open(f"{a}/q_{k:05d}.json"))
        px = json.load(open(a + "/caixa.json"))["px"]
        for G in p["gente"]:
            if not G.get("de", -1) <= t < G.get("ate", 1e9):
                continue
            n, v = G["id"], q["atores"][G["id"]]
            esc, y, sobe = E * G.get("esc", 1), chave(G.get("prof", 0), t), chave(G.get("sobe", 0), t)
            bx, by = mundo(p["base"], [v["x"] * E, y])[:2]
            txt = open(f"{a}/{n}_{k:05d}.svg").read()
            im = M.pintar(txt, v["caixa"], px)
            v["olho"] = M.olho_visto(txt, v)
            im, fu = M.tapar(im, 40 * px * px)
            n_furos += fu
            cx = v["caixa"]
            gr = chave(G.get("gira", 0), t)
            if gr:                                                        # corpo inteiro girando no ar, em torno do peito
                h, w = im.shape[:2]
                L = int(math.hypot(h, w)) + 4
                R = cv2.getRotationMatrix2D((w / 2, h / 2), gr, 1)
                R[:, 2] += [(L - w) / 2, (L - h) / 2]
                im = cv2.warpAffine(im, R, (L, L), flags=cv2.INTER_AREA)
                cx = [cx[0] - (L - w) / 2 / px, cx[1] - (L - h) / 2 / px, L / px, L / px]
            ys, xs = np.nonzero(im[..., 3])
            if not len(xs):
                raise SystemExit(f"{p['id']} quadro {k}: {n} sumiu")
            l, r, c, b = max(xs.min() - 3, 0), min(xs.max() + 4, im.shape[1]), max(ys.min() - 3, 0), min(ys.max() + 4, im.shape[0])
            nome = f"bonecos/{p['id']}_{n}_{k:05d}.png"
            cv2.imwrite(f"{g}/{nome}", im[c:b, l:r], [cv2.IMWRITE_PNG_COMPRESSION, 1])
            quads.append(dict(arq=nome, x0=bx + (cx[0] + l / px) * esc, x1=bx + (cx[0] + r / px) * esc, y1=sobe - (v["y"] + cx[1] + c / px) * esc, y0=sobe - (v["y"] + cx[1] + b / px) * esc, z=-by, eixo=bx, vira=vira, quem=n))
            if not G.get("sem_chao") and sobe < .5:
                for pe in ("footF", "footB"):
                    s = v["osso"][pe]
                    d = (s[0] - v["x"]) * esc
                    pes.append([bx + d * math.cos(vira), by + d * math.sin(vira), .012, round(.19 / (1 + 5 * max(0, sobe - (s[1] + 14) * esc)), 4)])
                pes.append([bx, by, .011, .36 * G.get("esc", 1)])
        json.dump(q, open(f"{a}/q_{k:05d}.json", "w"))
        return f, quads, pes, n_furos
    with ThreadPoolExecutor(4) as ex:
        for f, qd, pe, n in ex.map(um, tarefas):
            por[f]["quads"] = qd
            por[f]["pes"] = por[f]["pes"] + pe
            furos += n
    L = base["quadros"][0]["luzes"][0]
    base["palco"] = dict(tom=[1, 1, 1], sol=[L[6], L[8]], exportados=True)
    json.dump(base, open(g + "/cena.json", "w"))
    print(f"MONTADO {cena}: {len(base['quadros'])} quadros, {furos} furinhos tapados, {time.time() - t0:.0f} s")


def conferir(D, o):
    """Os defeitos graves do motor, medidos em cada quadro do episodio; so conta o que a camera mostra."""
    import conferir as K
    erros, n, t0 = {}, 0, time.time()
    J = ("head", "body", "handF", "handB", "footF", "footB")

    def plano(p):
        r, g = [], f"{o}/{p['cena']}"
        f0, f1 = onde[p["id"]]
        nq = quadros(D, p)
        if f1 - f0 + 1 != nq:
            r.append(("quadros", 0, f"{f1 - f0 + 1} de {nq}"))
        qs = [json.load(open(f"{o}/atores/{p['id']}/q_{k:05d}.json")) for k in range(1, nq + 1)] if p["gente"] else []
        for G in p["gente"]:
            nome, ant, fecha, corta, para, comp = G["id"], None, 0, 0, 0, {}
            for k, q in enumerate(qs):
                v, c = q["atores"][nome], por[p["cena"]][f0 + k]
                d = next((x for x in c["quads"] if x["quem"] == nome), None)
                if d is None:
                    ant = None
                    continue
                cam, tg = np.array(c["camera"]), math.tan(math.radians(c["fov"] / 2))
                e = E * G.get("esc", 1)
                dx = (v["osso"]["head"][0] - v["x"]) * e
                gr = chave(G.get("gira", 0), k / D.FPS)
                H = np.array([d["eixo"] + dx * math.cos(d["vira"]), (d["y0"] + d["y1"]) / 2 if gr else chave(G.get("sobe", 0), k / D.FPS) + (46 - v["osso"]["head"][1]) * e, d["z"] - dx * math.sin(d["vira"])])
                u = H - cam[9:]
                z = max(.1, -(u @ cam[6:9]))
                x, y, rr = (u @ cam[:3]) / (z * tg * 9 / 16), (u @ cam[3:6]) / (z * tg), 46 * e / (z * tg * 9 / 16)
                ve = abs(x) + rr * .6 < 1 and abs(y) + rr * .3 < 1
                corta = corta + 1 if not ve and not gr and abs(x) - rr < 1 and abs(y) < 1 and p["id"] not in getattr(D, "SO_PEDACO", ()) else 0
                if corta > 15:
                    r.append(("rosto cortado", k, nome))
                if ve and not k / D.FPS >= G.get("semRosto", 1e9):
                    fecha = fecha + 1 if v["olho"] < 60 else 0
                    if fecha > 6 and "happy" not in json.dumps(G["acoes"]) or not v["olhosDe"]:
                        r.append(("olhos", k, f"{nome} {v['olho']}"))
                if k % 3 == 0:
                    a, solto, furo = K.pixels(f"{g}/{d['arq']}")
                    if solto > K.SOLTO:
                        r.append(("membro solto", k, f"{nome} {solto:.1%}"))
                    if furo:
                        r.append(("roupa furada", k, nome))
                for l, (a, b, c3) in K.LIMBOS.items():
                    q3 = [np.array(v["osso"][w][:2]) for w in (a, b, c3)]
                    comp.setdefault(l, []).append(np.linalg.norm(q3[1] - q3[0]) + np.linalg.norm(q3[2] - q3[1]))
                P = np.array([v["osso"][j][:2] for j in J])
                if ant is not None and v["flip"] == ant[1]:
                    m = np.linalg.norm((P - P[1]) - (ant[0] - ant[0][1]), axis=1) * E * 100
                    if m.max() > 30:
                        r.append(("tranco", k, f"{nome} {J[int(m.argmax())]} {m.max():.0f} cm"))
                    para = para + 1 if np.abs(P - ant[0]).max() * E * 100 < .01 else 0
                    if para > 18 and not G.get("estatua"):
                        r.append(("congelado", k, nome))
                ant = (P, v["flip"])
            for l, x in comp.items():
                normal = osso[G["ficha"]][l]
                if max(x) > normal * 1.08:
                    r.append(("membro esticado", int(np.argmax(x)), f"{nome} {l} {max(x) / normal:.2f}x"))
        return p["id"], nq, r
    onde, por, osso = {}, {}, {}
    for p in D.PLANOS:                                                    # tamanho verdadeiro do membro: o do boneco em repouso (encurtar por perspectiva e normal, crescer nao)
        for G in p["gente"]:
            for k in range(1, quadros(D, p) + 1, 5):
                v = json.load(open(f"{o}/atores/{p['id']}/q_{k:05d}.json"))["atores"][G["id"]]["osso"]
                for l, w in K.LIMBOS.items():
                    q3 = [np.array(v[x][:2]) for x in w]
                    osso.setdefault(G["ficha"], {}).setdefault(l, []).append(np.linalg.norm(q3[1] - q3[0]) + np.linalg.norm(q3[2] - q3[1]))
    osso = {f: {l: np.percentile(x, 90) for l, x in m.items()} for f, m in osso.items()}
    for c in {p["cena"] for p in D.PLANOS}:
        onde |= {i: (a, b) for i, a, b in json.load(open(f"{o}/{c}/planos.json"))}
        por[c] = {q["f"]: q for q in json.load(open(f"{o}/{c}/cena.json"))["quadros"]}
    with ThreadPoolExecutor(4) as ex:
        for i, q, r in ex.map(plano, D.PLANOS):
            n += q
            for t, k, x in r:
                erros.setdefault(t, {}).setdefault(i, []).append(f"q{k} {x}")
    for t in ("quadros", "olhos", "rosto cortado", "membro solto", "membro esticado", "roupa furada", "tranco", "congelado"):
        e = erros.get(t, {})
        print(("REPROVOU " if e else "ok       ") + t + "".join(f"\n    {i}: {len(x)}x {x[0]}" for i, x in e.items()))
    print(f"{n} quadros conferidos em {time.time() - t0:.0f} s")


if __name__ == "__main__":
    D, o, passo, *r = carregar(sys.argv[1]), os.path.abspath(sys.argv[2]), *sys.argv[3:]
    if passo == "roteiro":
        roteiro(D, o)
    elif passo == "atores":
        atores(D, o, r)
    elif passo == "conferir":
        conferir(D, o)
    else:
        for c in r:
            montar(D, o, c)
