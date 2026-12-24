"""CAMERA AUTOMATICA do perfil YouTube Long: recebe os planos ja com tempos e divide cada um em enquadramentos (geral, medio, close, baixo, por tras do ombro, pes).

O corte cai em inicio de frase ou de acao; nunca durante a porta se movendo. Ritmo por plano: "ritmo" (cortes por minuto) no plano, senao RITMO. "cobertura": false mantem a camera do plano."""
import math

RITMO = 36
ALT = {"ele": 1.44, "viz": 1.82, "cao": .62, "prof": 1.62, "mae": 1.60, "colega": 1.42, "colega2": 1.44, "rab": 1.12, "aj1": 1.0, "aj2": 1.02, "aj3": 1.0, "cr1": 1.2}
ESC = {"ele": 1.0, "viz": 1.27, "cao": .62, "prof": 1.13, "mae": 1.12, "colega": 1.0, "colega2": 1.0, "rab": .82, "aj1": .74, "aj2": .74, "aj3": .74, "cr1": .85}


def val(k, s):
    if s <= k[0][0]:
        return k[0][1]
    for a, b in zip(k, k[1:]):
        if s < b[0]:
            if isinstance(a[1], str) or a[1] is None:
                return a[1]
            u = (s - a[0]) / (b[0] - a[0])
            return [x + (y - x) * u for x, y in zip(a[1], b[1])] if isinstance(a[1], list) else a[1] + (b[1] - a[1]) * u
    return k[-1][1]


def cortes(p, dur, frases):
    """Instantes de corte: divide pelo ritmo e encosta no inicio de frase ou acao mais proximo."""
    n = max(1, round(dur * p.get("ritmo", RITMO) / 60))
    marcas = [t for t in frases if 0 < t < dur] + [x[1] - .06 for a in p["dir"]["atores"] for x in a.get("acoes", []) if x[1] > .3]
    r = [0.0]
    for k in range(1, n):
        t = k * dur / n
        m = min(marcas, key=lambda x: abs(x - t), default=t)
        t = m if abs(m - t) < .55 else t
        if t - r[-1] >= .95 and dur - t >= .95:
            r.append(round(t, 3))
    return r


def foco(p, a0, a1, usado):
    """Quem a camera olha: quem comeca uma acao nesse trecho; depois quem ainda nao apareceu de perto."""
    A = [a for a in p["dir"]["atores"] if a["q"] != "obj" and not a.get("fundo")]
    A = [a for a in A if p.get("foca_atras") or not val(a.get("atras", [[0, 0]]), a1)]
    ag = [(x[1], -i, a) for i, a in enumerate(A) for x in a.get("acoes", []) if a0 - .15 <= x[1] < a1 - .1]
    if ag:
        return max(ag, key=lambda x: (x[0], x[1]))[2]
    return next((a for a in reversed(A) if id(a) not in usado), A[-1])


def camera(tipo, a, outro, t0, t1, base, lado):
    """Camera do mundo para o tipo pedido. Devolve {camera, pan, zoom, giro}."""
    q, e = a["q"], ESC[a["q"]]
    p0, p1 = val(a["pos"], t0), val(a["pos"], t1)
    m = [(x + y) / 2 for x, y in zip(p0, p1)]
    anda = math.dist(p0, p1)
    hip = (val(a["hip"], t0) if "hip" in a else 102 if any(x[0] == "sentado" for x in a.get("acoes", [])) and not any(x[0] == "levantar_do_sofa" for x in a["acoes"]) else 129)
    cab = m[1] + ALT[q] - (129 - hip) * .0049 * (q != "cao")
    ang = val(a.get("ang", [[0, 0]]), (t0 + t1) / 2) if q != "cao" else 0
    if q == "cao" and a.get("modo"):
        cab = m[1] + .55
    vira = (1 if ang > 0 else -1) if abs(ang) > 40 else lado
    if tipo == "ombro":
        o = val(outro["pos"], t0)
        dx, dz = o[0] - m[0], o[2] - m[2]
        n = math.hypot(dx, dz) or 1
        dx, dz = dx / n, dz / n
        ho = o[1] + ALT[outro["q"]]
        c = [o[0] + dx * 1.2 + abs(dz) * 1.35, ho + .02, o[2] + dz * 1.2 + abs(dx) * 1.35]
        return dict(camera=[c, [m[0] + dx * .25, cab - .12, m[2]], 36], giro=True, zoom=[[t0, [1, .5, .5]], [t1, [1.05, .5, .5], "reto"]])
    vis, alvo, y, graus, fov = dict(dupla=(1.75, 1.4, 1.5, 24, 28), close=(1.02 * e, cab - .13 * e, cab + .02, 16, 28), medio=(1.62 * e, cab - .40 * e, cab - .1, 27, 30), baixo=(1.75 * e, cab - .32 * e, .30, 12, 42), pes=(.92, m[1] + .34, .30, 10, 26),
                                 lado=(1.9 * e, cab - .45 * e, cab - .2, 46, 28), geral=(2.75, m[1] + 1.05, 1.5, -18, 32))[tipo]
    if tipo == "dupla":                                                    # contato fisico: os dois inteiros no quadro
        o = val(outro["pos"], t1)
        m = [(m[0] + o[0]) / 2, m[1], (m[2] + o[2]) / 2]
        vis, alvo, y, graus, fov, anda = 1.75, 1.42, 1.5, 24, 28, 0
    if anda > .35:
        graus = 0
    g = max(-.95, min(.95, base + math.radians(graus) * vira))
    d = vis / 2 / math.tan(math.radians(fov / 2))
    c = [m[0] + math.sin(g) * d, y, m[2] + math.cos(g) * d]
    larg = vis * 1.7778
    k = lambda p: (p[0] - m[0]) * math.cos(g) - (p[2] - m[2]) * math.sin(g)
    r = dict(camera=[c, [m[0], alvo, m[2]], fov], giro=True)
    if anda > .12:
        N = 8
        r["pan"] = [[t0 + (t1 - t0) * i / N, round(k(val(a["pos"], t0 + (t1 - t0) * i / N)), 3), "reto"] for i in range(N + 1)]
        r["camera"].append(round(min(4.0, 1.04 + 2 * max(abs(x[1]) for x in r["pan"]) / larg), 2))
    f = 1.09 if tipo == "close" else 1.05
    r["zoom"] = [[t0, [1, .5, .42]], [t1, [f, .5, .42], "reto"]] if lado > 0 or tipo == "close" else [[t0, [f, .5, .45]], [t1, [1, .5, .45], "reto"]]
    return r


def cobrir(rot, tempo):
    """Acrescenta dir.cams a cada plano. Devolve a contagem por tipo de enquadramento."""
    conta, lado = {}, 1
    for i, (p, q) in enumerate(zip(rot["planos"], tempo["planos"])):
        d, dur = p["dir"], q["quadros"] / rot["fps"]
        conta["plano"] = conta.get("plano", 0) + 1
        if p.get("cobertura") is False:
            continue
        frases = [f["t"] + w[1] - .08 for f in q["falas"] for a, w in zip(f["palavras"], f["palavras"][1:]) if a[0][-1:] in ",.!?:…"]
        T = cortes(p, dur, frases) + [dur]
        c0 = d["camera"]
        base = math.atan2(c0[0][0] - c0[1][0], c0[0][2] - c0[1][2])
        cams, usado, ultimo = [dict(t=0, **{k: d[k] for k in ("camera", "pan", "zoom") if k in d})], set(), "plano"
        gente = [a for a in d["atores"] if a["q"] not in ("cao", "obj") and not a.get("fundo")]
        if not gente and not any(a["q"] == "cao" for a in d["atores"]):
            continue
        for a0, a1 in zip(T[1:], T[2:]):
            if "porta" in d and val(d["porta"], a0) != val(d["porta"], a1):
                continue
            a = foco(p, a0, a1, usado)
            anda = math.dist(val(a["pos"], a0), val(a["pos"], a1))
            caiu = any(x[0] == "tropecar" and x[1] <= a1 for x in a.get("acoes", [])) and not any(x[0] == "levantar_do_chao" and x[1] + .9 < a0 for x in a.get("acoes", []))
            outro = next((b for b in gente if b is not a), None)
            if p.get("tipos"):
                op = p["tipos"]
            elif caiu:
                op = ["plano"]
            elif abs(base) > .7:
                op = ["plano"]
            elif anda > 1.2:
                op = ["pes", "medio", "geral"] if a["q"] != "cao" else ["pes", "geral"]
            elif outro and math.dist(val(a["pos"], a1), val(outro["pos"], a1)) <= 1.0 and not val(a.get("atras", [[0, 0]]), a0):
                op = ["dupla"]
            elif any(x.get("sem_passo") for x in d["atores"]):
                op = ["close", "medio"]
            elif outro and a["q"] != "cao" and 1.0 < math.dist(val(a["pos"], a0), val(outro["pos"], a0)) < 2.4:
                op = ["ombro", "close", "baixo", "medio"]
            elif a["q"] == "viz":
                op = ["baixo", "close", "medio"]
            else:
                op = ["close", "lado", "medio", "geral"] if a["q"] != "cao" else ["medio", "close"]
            tipo = min(op, key=lambda x: (x == ultimo, conta.get(x, 0) + op.index(x) * .6))
            if tipo == "plano":
                if ultimo != "plano":
                    cams.append(dict(cams[0], t=a0))
            else:
                cams.append(dict(t=a0, **camera(tipo, a, outro, a0, a1, base, lado)))
                lado = -lado
                usado.add(id(a))
            conta[tipo] = conta.get(tipo, 0) + (tipo != "plano" or ultimo != "plano")
            ultimo = tipo
        d["cams"] = cams
    n = sum(len(p["dir"].get("cams", [0])) for p in rot["planos"])
    print(f"[CAMERA] {n} enquadramentos, {n / (tempo['total'] / rot['fps']) * 60:.0f} por minuto: {conta}")
    return conta
