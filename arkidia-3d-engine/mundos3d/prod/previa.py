"""Conferencias de producao ANTES do desenho (nao muda o motor): camera variada sozinha, peca que some, legenda em cima de rosto/objeto, braco ou corpo tampando o contato.
  camera(d, conferir)  troca so o enquadramento dos planos reprovados, por um dos aprovados da V3.4, com o mesmo alvo, tamanho e lente. "fixa": true na camera impede a troca
  pecas(d)             acerta trocas de `segura` para o meio do quadro (sempre 1 peca por quadro) e avisa o que some
  tela(d, L)           com as medidas do motor (MEDE34): legenda sobre rosto ou objeto do peito, e alguem na frente do toque"""
import copy, math, re
LENTE = {24: 73.7, 35: 54.4, 50: 39.6, 70: 28.8}                            # palco17.gd: abertura vertical
FRENTE = ("frente_media", "tres_quartos", "outro_lado", "rasteira", "contra_baixo", "de_cima", "close", "reacao_dupla")      # sem os que mostram o fundo do cenario ou as costas
ROSTO = .78                                                                 # metros da base do tronco (osso torso) ao centro do rosto, vezes o tamanho do corpo; lido em 4 rostos da V3.4 (.77 a 1.02)
CURTO = .16                                                                 # folga maxima (s) entre duas pecas da mesma mao para ser troca, e nao sumico de proposito


# ---------- camera
def _dif(a, b): return abs((a - b + 180) % 360 - 180)
def _ruins(R): return [t for g, t, m in R if g == "ERRO" and ("corte sem mudar" in m or "mesmo enquadramento" in m or "movimentos de camera" in m)]
def _nova(c, nome, cam):
    n = cam(nome, c["alvo"], vista=c["vista"], ate=c.get("ate", c["vista"]), lente=c.get("lente", 35))
    if n["nome"] == "PUXA" and n["ate"] <= n["vista"]: n["ate"] = round(n["vista"] * 1.25, 3)                                 # PUXA abre; os outros fecham
    elif n["nome"] != "PUXA" and n["ate"] > n["vista"]: n["ate"] = round(n["vista"] * .92, 3)
    for k in ("alvo2", "sobe", "impacto", "mao_camera"):
        if k in c: n[k] = c[k]
    return n
def camera(d, D):
    """Devolve [(plano, antes, depois)]. Mesma entrada = mesma saida: o cache de desenho continua valendo."""
    P = d["planos"]; F = []
    if any(a["t"] > b["t"] for a, b in zip(P, P[1:])): return F
    for _ in range(len(P)):
        X = _ruins(D.conferir(d))
        if not X: break
        achou = None
        for t in X:
            i0 = max(i for i, p in enumerate(P) if p["t"] <= t + .02); fila = [i for i in (i0, i0 + 1, i0 - 1, i0 + 2, i0 + 3, i0 + 4) if 0 < i < len(P)]          # o plano 0 (gancho) nunca e trocado
            for i in fila:
                c = P[i]["camera"]
                if c.get("fixa") or c.get("quadro") in ("por_cima_do_ombro", "revela", "rua_funda") or c["nome"] not in ("EMPURRA", "ORBITA", "PUXA", "RASTEIRA", "DE_CIMA") or _dif(c.get("az", 0), 0) > 60 or "chega" in c or "sai" in c: continue
                viz = [P[j]["camera"] for j in (i - 1, i + 1) if 0 <= j < len(P)]; perto = [q["camera"]["nome"] for q in P[max(0, i - 5):i + 6]]; op = []
                for k, nome in enumerate(FRENTE):
                    if nome == c.get("quadro") or (nome == "de_cima" and c["vista"] < 2.4) or (nome == "close" and c["vista"] > 1.8): continue
                    n = _nova(c, nome, D.cam); P[i]["camera"] = n; r = len(_ruins(D.conferir(d))); P[i]["camera"] = c
                    op.append((r, perto.count(n["nome"]), -min(_dif(n["az"], v.get("az", 0)) for v in viz), k, n))
                if op:
                    m = min(op, key=lambda x: x[:4]); m[0] < len(X) and (achou is None or m[0] < achou[0]) and (achou := (m[0], i, m[4]))
            if achou: break
        if not achou: break
        _, i, n = achou; F.append((i, P[i]["camera"].get("quadro") or P[i]["camera"]["nome"], n["quadro"])); P[i]["camera"] = n
    return F


# ---------- pecas que aparecem e somem
def _q(t): return round(t * 30)
def pecas(d):
    """Troca de peca na mesma mao: os dois tempos vao para o MEIO do quadro. Devolve (acertos, avisos[(plano, segundo, texto)])."""
    n = 0; A = []; P = d["planos"]; T = [p["t"] for p in P] + [d["dur"]]
    for i, p in enumerate(P):
        t0, t1 = T[i], T[i + 1]; Q = range(math.ceil(t0 * 30 - 1e-6), math.ceil(t1 * 30 - 1e-6))
        for k, g in p.get("gente", {}).items():
            O = {}
            for e in g.get("segura") or []: O.setdefault(e[1], []).append(e)
            for osso, E in O.items():
                E = sorted((e for e in E if len(e) > 5), key=lambda e: e[5])
                for a, b in zip(E, E[1:]):
                    if len(a) < 7: continue
                    f = b[5] - a[6]
                    if a[0] == b[0] and a[2:5] != b[2:5] and f < -CURTO: continue
                    if abs(f) <= CURTO:
                        m = round((_q(t0 + b[5]) - .5) / 30 - t0, 4)
                        if (a[6], b[5]) != (m, m): a[6] = b[5] = m; n += 1
                    elif f > CURTO and f < .6: A.append((i, round(t0 + a[6], 2), f"{k}: '{a[0]}' some por {f:.2f} s antes de '{b[0]}'"))
                for e in E:
                    v = [q for q in Q if e[5] <= q / 30 - t0 <= (e[6] if len(e) > 6 else 999)]
                    if not v: A.append((i, round(t0, 2), f"{k}: '{e[0]}' nunca aparece no plano"))
                    elif len(v) <= 3 and len(Q) > 6: A.append((i, round(v[0] / 30, 2), f"{k}: '{e[0]}' aparece so {len(v)} quadro(s)"))
        if not i or p.get("mundo") != P[i - 1].get("mundo"): continue
        a = P[i - 1]                                                        # continuidade no corte, mesmo lugar
        nomes = lambda z: {(c[0], round(c[1], 1), round(c[3], 1)) for c in z.get("coisas", []) if c}
        tem = {c[0] for z in P[i:i + 1] for c in z.get("coisas", []) if c} | {m.get("peca") for m in p.get("move", {}).values() if isinstance(m, dict)} | {e[0] for g in p.get("gente", {}).values() for e in g.get("segura") or []}
        volta = {c[0] for z in P[i + 1:i + 4] if z.get("mundo") == p.get("mundo") for c in z.get("coisas", []) if c}
        for c in sorted({x[0] for x in nomes(a)} - tem):
            if c in volta: A.append((i, round(t0, 2), f"'{c}' estava no plano {i - 1}, some neste e volta depois"))
        fim = {g["q"]: {e[0] for e in g.get("segura") or [] if (e[6] if len(e) > 6 else 999) >= T[i] - T[i - 1] - .05} for g in a.get("gente", {}).values()}
        for k, g in p.get("gente", {}).items():
            s = fim.get(g["q"], set()) - tem
            if s: A.append((i, round(t0, 2), f"{k}: tinha {', '.join(sorted(s))} na mao no plano {i - 1}; aqui nao tem"))
    return n, A


# ---------- tela: conta igual a de palco12.gd (olho) e palco17.gd (camera17)
def _vai(a, b, s): u = min(1, max(0, (s - a) / (b - a))); return u * u * (3 - 2 * u)
def _lerp(a, b, u): return a + (b - a) * u
def olho(c, s, dur):
    n = c["nome"]; az, el, V, A = c.get("az", 0), c.get("el", 3), c["vista"], list(c["alvo"]); so = c.get("sobe", 0); ate = c.get("ate", V); fov = math.radians(LENTE[int(c.get("lente", 35))]); u = _vai(-.2, dur * 1.05, s)
    if n in ("EMPURRA", "DE_CIMA", "SEGUE", "REVELA"): V = _lerp(V, ate, u) if n != "SEGUE" else V * (1 - .08 * s / dur); az = _lerp(az, c.get("az2", az + (4 if n == "EMPURRA" else 0)), u); el = _lerp(el, c.get("el2", 50.0 if n == "DE_CIMA" else 24.0), u) if n in ("DE_CIMA", "REVELA") else el
    elif n == "PUXA": u = 1 - (1 - min(1, max(0, (s - c.get("em_t", 0)) / c.get("rapido", .8)))) ** 3.2; V = V * (ate / V) ** u; az = _lerp(az, c.get("az2", az), u)
    elif n == "ORBITA": az += c.get("volta", 30) * (u - .5); V *= 1 - .06 * u
    elif n == "RASTEIRA": z = math.radians(az); A[0] += math.cos(z) * c.get("anda", 2.2) * (u - .5); A[2] -= math.sin(z) * c.get("anda", 2.2) * (u - .5); az += 10 * (u - .5)
    if "alvo2" in c: A = [_lerp(x, y, u) for x, y in zip(A, c["alvo2"])]
    a, e = math.radians(az), math.radians(el); D = (math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); dist = V / (2 * math.tan(fov / 2)); X = (math.cos(a), 0, -math.sin(a)); Y = (-math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e))
    return [A[i] - Y[i] * so * V + D[i] * dist for i in range(3)], X, Y, D, math.tan(fov / 2)
def ponto(o, p):
    """(x, y, distancia) em 0..1 da tela em pe; y cresce para baixo."""
    C, X, Y, D, k = o; r = [p[i] - C[i] for i in range(3)]; z = -sum(r[i] * D[i] for i in range(3))
    return (.5 + sum(r[i] * X[i] for i in range(3)) / (2 * k * z * .5625), .5 - sum(r[i] * Y[i] for i in range(3)) / (2 * k * z), z) if z > .05 else None
def faixa(d, x):
    """Retangulo da legenda na tela (Alignment 2, margem de baixo, letra de altura `tam`)."""
    e = d.get("estilo_legenda") or {}; h = e.get("tam", 92); L = [l.replace("*", "") for l in x.split("|")]; b = 1920 - e.get("margem", 330); w = min(900, max(map(len, L)) * h * .50); return .5 - w / 2160, (b - h * 1.05 * len(L)) / 1920, .5 + w / 2160, b / 1920
def momentos(d):
    """Quadros a mais para medir: meio de cada legenda e comeco, meio e fim de cada toque."""
    P = d["planos"]; T = [p["t"] for p in P] + [d["dur"]]; Q = {round((a + b) * 15) for a, b, _ in d.get("legendas", [])}
    for i, p in enumerate(P):
        for g in p.get("gente", {}).values():
            for q in g.get("toca") or []: a, b = max(0, q[0]), min(T[i + 1] - T[i] - .04, q[1]); Q |= {round((T[i] + a + (b - a) * z) * 30) for z in (.15, .5, .85) if b > a}
    return {q for q in Q if 0 < q < round(d["dur"] * 30)}
def tela(d, L):
    P = d["planos"]; T = [p["t"] for p in P] + [d["dur"]]; A = {}; G = {}
    for m in L: G.setdefault((m["plano"], m["t"]), []).append(m)
    for (pt, s), M in sorted(G.items()):
        i = min(range(len(P)), key=lambda j: abs(P[j]["t"] - pt)); p = P[i]; t = pt + s; o = olho(p["camera"], s, T[i + 1] - T[i]); g = p.get("gente", {}); V = p["camera"]["vista"]
        def poe(m, mais=""): A.setdefault((i, m), (round(t, 2), mais))
        for a, b, x in d.get("legendas", []):
            if not a <= t < b: continue
            x0, y0, x1, y1 = faixa(d, x)
            for m in M:
                if m["quem"] not in g or not g[m["quem"]].get("foco", False): continue
                e = m["esc"]; q = m["q"]; alvos = [("o rosto", [q[0], q[1] + ROSTO * e, q[2]], .20 * e)]; r = math.radians(g[m["quem"]]["giro"]) if isinstance(g[m["quem"]].get("giro", 0), (int, float)) else 0
                for z in g[m["quem"]].get("segura") or []:
                    if z[1] == "torso" and z[5:6] <= [s] and (len(z) < 7 or s <= z[6]): u = z[2]; alvos.append((f"'{z[0]}'", [q[0] + e * (u[0] * math.cos(r) + u[2] * math.sin(r)), q[1] + e * u[1], q[2] + e * (u[2] * math.cos(r) - u[0] * math.sin(r))], .06 * e))
                for nome, c, raio in alvos:
                    k = ponto(o, c)
                    if not k or not 0 < k[0] < 1: continue
                    rr = raio / (2 * o[4] * k[2]); sobra = min(y1, k[1] + rr) - max(y0, k[1] - rr)
                    if sobra > .35 * min(2 * rr, y1 - y0) and x0 - rr < k[0] < x1 + rr: poe(f"legenda em cima de {nome} de {m['quem']}", f"; descer o alvo da camera {(k[1] + rr - y0 + .01) * V:.2f} m")
        for k, z in g.items():                                              # contato: ninguem entre a camera e o ponto tocado
            for q in z.get("toca") or []:
                if not q[0] <= s <= q[1]: continue
                alvo = q[3]; de = alvo.get("quem") if isinstance(alvo, dict) else None; c = next(([m["q"][0], m["q"][1] + m["esc"] * (alvo.get("de", [0, 0, 0])[1] + (ROSTO if alvo.get("osso", "cabeca") == "cabeca" else 0)), m["q"][2]] for m in M if m["quem"] == de), None) if de else alvo if isinstance(alvo, list) else None
                if not c: continue
                a = ponto(o, c)
                if not a or not (0 < a[0] < 1 and 0 < a[1] < 1): poe(f"o toque de {k} esta fora do quadro"); continue
                for m in M:
                    if m["quem"] == de: continue
                    b = ponto(o, m["q"])
                    if b and b[2] < a[2] - .15 and abs(b[0] - a[0]) * 2 * o[4] * b[2] * .5625 < .24 * m["esc"] and -.15 * m["esc"] < (b[1] - a[1]) * 2 * o[4] * b[2] < 1.05 * m["esc"]: poe(f"{'o corpo de quem toca' if m['quem'] == k else m['quem']} tampa o toque de {k}", "; camera para o outro lado")
    return [(i, t, m + x) for (i, m), (t, x) in sorted(A.items())]
