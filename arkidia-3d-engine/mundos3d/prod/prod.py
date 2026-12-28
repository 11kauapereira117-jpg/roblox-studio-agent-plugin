"""MODO PRODUCAO do Mundo do Teo: um comando por etapa, resposta curta (o resto vai para EP/log/). Nao muda o motor. Uso: MANUAL.md
  prod.py preparar | novo EP | voz EP | elenco EP | confere EP | mede EP [passo] | ver EP [auto|gancho|planos 3,7|quadros 0,45] [video]
  prod.py render EP [planos 3,7] [mesmo-elenco] | fecha EP | audita EP | etapa EP NOME | consumo EP [guardar] | pacote EP | abrir ARQUIVO | catalogo
  prod.py cenas EP (confere + mede + ver, fim da conversa 1) | entrega EP (confere + render + fecha + folha do video, conversa 2)"""
import glob, hashlib, json, math, os, re, shutil, subprocess, sys, time
AQ = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(AQ); R = os.path.dirname(M); V = M + "/v34"; V35 = M + "/v35"; LOCAL = AQ + "/local.json"; MAX = 12
L = json.load(open(LOCAL)) if os.path.exists(LOCAL) else {}
FORA = ("olhar", "cenarios", "_")                                                       # chaves so da producao: nunca chegam ao motor, para nao invalidar bloco pronto
def diz(*a): print(*a)
def curto(X, n=MAX):
    for x in X[:n]: diz(" ", str(x)[:170])
    if len(X) > n: diz(f"  ... e mais {len(X) - n} (EP/log/)")
def ler(f, p=None): return json.load(open(f)) if os.path.exists(f) else p
def gravar(f, d): json.dump(d, open(f, "w"), ensure_ascii=False)
def novo35(d): return any(q.endswith("35") for q in gente(d)) or any(k.endswith("35") for k in d.get("kits", []))      # episodio no padrao 3.5: pessoa ou kit terminado em 35
def pasta(ep): return ep if os.path.isabs(ep) else L["trab"] + "/" + ep
def roda(cmd, log, lim=3000, **amb):
    with open(log, "w") as g: r = subprocess.run(cmd, stdout=g, stderr=subprocess.STDOUT, timeout=lim, env=dict(os.environ, **amb))
    return r.returncode, open(log, errors="replace").read()
PELE = ""                                                                   # ep.json "pele": "fosca" tira o brilho de espelho do rosto quadrado (sem isso, tudo igual a antes)
def caixa(*c): return ["bash", L["caixa"], "env", "HOME=" + L["casa"], "GODOT=" + L["godot"], *(["ARK_PELE=" + PELE] if PELE else []), *c]


# ---------- tempo e tokens: so numeros do registro da sessao, nunca o texto
def tokens(desde, offs=None):
    U = {}
    for f in glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl")):
        if os.path.getmtime(f) < desde: continue
        with open(f, "rb") as g:
            g.seek((offs or {}).get(f, 0))
            for l in g:
                if b'"usage"' not in l: continue
                try: d = json.loads(l)
                except ValueError: continue                                 # linha cortada
                m = d.get("message") or {}; u = m.get("usage")
                if d.get("type") != "assistant" or not u: continue
                t = time.strptime(d["timestamp"][:19], "%Y-%m-%dT%H:%M:%S"); import calendar; t = calendar.timegm(t)
                if t >= desde: U[m["id"]] = (t, u.get("cache_read_input_tokens") or 0, u.get("cache_creation_input_tokens") or 0, u.get("input_tokens") or 0, u.get("output_tokens") or 0)
    return sorted(U.values())
TIPOS = (("novos", "entrada nova"), ("saida", "saida"), ("cache_lido", "cache lido"), ("cache_gravado", "cache gravado")); META = 50000
def soma(U): return dict(passos=len(U), cache_lido=sum(u[1] for u in U), cache_gravado=sum(u[2] for u in U), novos=sum(u[3] for u in U), saida=sum(u[4] for u in U))
def total(s): return sum(s[k] for k, _ in TIPOS)
def contexto(s): return round((s["novos"] + s["cache_lido"] + s["cache_gravado"]) / max(1, s["passos"]))
def marca(P, nome, ini=None, seg=None):
    e = ler(P + "/estado.json"); e["etapas"].append(dict(nome=nome, t=time.time(), ini=ini or time.time(), maquina_s=round(seg or 0, 1))); gravar(P + "/estado.json", e)
def consumo(P, guardar=False):
    e = ler(P + "/estado.json"); U = tokens(e["t0"], e["offs"]); a = e["t0"]; J = {}
    for k in e["etapas"]:                                                   # cada etapa = do fim da anterior ate o fim dela (inclui pensar e escrever)
        q = [u for u in U if a <= u[0] < k["t"]]; j = J.setdefault(k["nome"], dict(min=0.0, maquina_s=0.0, vezes=0, t=0, passos=0)); s = soma(q)
        j["min"] += (k["t"] - a) / 60; j["maquina_s"] += k["maquina_s"]; j["vezes"] += 1; j["t"] += total(s); j["passos"] += s["passos"]; a = k["t"]
    s = soma(U); s["min"] = round((time.time() - e["t0"]) / 60, 1); b = ler(AQ + "/consumo.json")["episodios"]; ref = b[0]
    if not U: diz("tokens: metrica nao disponivel nesta sessao (so tempo)")
    for n, j in sorted(J.items(), key=lambda x: -x[1]["t"]): diz(f"  {n:10} {j['t'] / 1e6:6.2f} M tokens  {j['passos']:3} passos  {j['min']:5.1f} min  maquina {j['maquina_s']:.0f} s  {j['vezes']}x")
    s["dur"] = (ler(P + "/ep.json") or {}).get("dur"); s["contexto_medio"] = contexto(s); C = [sum(u[1:4]) for u in U] or [0]; s["contexto_inicio"], s["contexto_max"] = C[0], max(C)
    for k, n in TIPOS: diz(f"  {n:14} {s[k] / 1e3:9.1f} mil   ({ref['nome']}: {ref[k] / 1e3:.1f} mil" + (f", {100 * (s[k] / ref[k] - 1):+.0f}%)" if U and ref[k] else ")"))
    diz(f"contexto por passo: inicio {C[0] / 1e3:.0f} mil, media {s['contexto_medio'] / 1e3:.0f} mil, maximo {max(C) / 1e3:.0f} mil; meta ate {META // 1000} mil: " + ("sem medida" if not U else "CUMPRIDA" if s["contexto_medio"] <= META else "NAO CUMPRIDA") + f" | {s['passos']} passos, {s['min']} min (referencia {contexto(ref) / 1e3:.0f} mil, {ref['passos']} passos, {ref['min']} min)")
    if guardar:
        d = ler(AQ + "/consumo.json"); n = os.path.basename(P); d["episodios"] = [x for x in d["episodios"] if x["nome"] != n] + [dict(nome=n, **s, etapas={k: dict(M=round(j["t"] / 1e6, 2), min=round(j["min"], 1), vezes=j["vezes"]) for k, j in J.items()})]; json.dump(d, open(AQ + "/consumo.json", "w"), ensure_ascii=False, indent=1)


# ---------- preparo
def preparar():
    F = [k for k in ("caixa", "casa", "godot", "blender", "py", "ouvido", "lib", "trab", "fonte") if not os.path.exists(str(L.get(k, "")))]
    if F: diz("FALTA em prod/local.json (ver MANUAL, maquina nova):", ", ".join(F)); return 1
    if subprocess.run(["docker", "ps"], capture_output=True).returncode:
        pid = "/var/run/docker.pid"
        if os.path.exists(pid) and not os.path.exists("/proc/" + open(pid).read().strip()): os.remove(pid)
        subprocess.Popen(["setsid", "dockerd"], stdout=open(L["trab"] + "/dockerd.log", "w"), stderr=subprocess.STDOUT)
        for _ in range(40):
            time.sleep(1)
            if not subprocess.run(["docker", "ps"], capture_output=True).returncode: break
        else: diz("ERRO caixa de desenho nao abriu"); return 1
    if L.get("imagem") and subprocess.run(["docker", "image", "inspect", L["imagem"]], capture_output=True).returncode: diz("ERRO falta a imagem", L["imagem"]); return 1
    mud = [l for l in subprocess.run(["git", "-C", R, "status", "--porcelain", "--", "mundos3d"], capture_output=True, text=True).stdout.splitlines() if re.search(r"mundos3d/v\d", l)]
    if mud: diz("BLOQUEADO: motor com mudanca aberta. Isso e modo desenvolvimento; feche-o antes de produzir:"); curto(mud, 4); return 1
    s = os.statvfs(L["trab"]); g = s.f_bavail * s.f_frsize / 1e9; diz(f"pronto; disco {g:.1f} GB" + (" (POUCO: precisa de 1)" if g < 1 else "")); return 0
def novo(P):
    if os.path.exists(P + "/estado.json"): diz("ja existe:", P); return 1
    for d in ("log", "t", "voz", "lib"): os.makedirs(P + "/" + d, exist_ok=True)
    for f in glob.glob(L["lib"] + "/*"):
        if not os.path.basename(f).startswith("atores.") and not os.path.exists(P + "/lib/" + os.path.basename(f)): os.symlink(os.path.realpath(f), P + "/lib/" + os.path.basename(f))
    gravar(P + "/estado.json", dict(t0=time.time(), offs={f: os.path.getsize(f) for f in glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))}, etapas=[], sinais=[])); diz("criado", P); return 0
def voz(P):
    r, o = roda([L["py"], AQ + "/voz.py", P, L["ouvido"], R], P + "/log/voz.log", 600)
    if r: diz("ERRO voz:"); curto(o.strip().splitlines()[-4:]); return 1
    diz(open(P + "/falas_tempo.txt").read().strip()); return 0
def gente(d): return sorted({g["q"] for p in d["planos"] for g in p.get("gente", {}).values()})
def fonte35():
    """Impressao digital do que gera os modelos 3.5: se mudar, o pacote pronto deixa de valer e a pessoa e refeita."""
    h = hashlib.sha256(); [h.update(open(f, "rb").read()) for f in sorted(glob.glob(M + "/v*/gente*.py") + glob.glob(M + "/v*/corpo1*.py") + [V35 + "/quadrado35.py", V35 + "/base35.py"])]; return h.hexdigest()[:16]
def pacote35(): f = L["lib"] + "/../elenco35/FONTE"; return os.path.exists(f) and open(f).read().strip() == fonte35()
def cenarios(P, d):
    """ep.json "cenarios": ["feira", "padaria", "moveis"] monta os lugares do MUNDO VIVO dentro do episodio (feira troca a rua do mundo "tardinha"). Feito uma vez e guardado; nunca escreve na biblioteca comum."""
    k = AQ + "/mundo_vivo/kit_vivo.py"; H = hashlib.sha256(open(k, "rb").read() + open(V35 + "/kitbr35.py", "rb").read()).hexdigest()[:10]
    for q in d.get("cenarios", []):
        O = f"{L['trab']}/_cenarios/{H}_{q}"
        if not glob.glob(O + "/*.glb"):
            os.makedirs(O + ".n", exist_ok=True); b, o = roda([L["blender"], "-b", "--factory-startup", "--python-exit-code", "1", "-P", k, "--", O + ".n", q], f"{P}/log/cenario_{q}.log", V35=V35, FONTE24=L["fonte"], FONTE25=L["fonte"])
            if b: diz(f"ERRO cenario {q}"); curto(o.strip().splitlines()[-3:]); return 1
            os.path.isdir(O) and os.rmdir(O); os.rename(O + ".n", O)
        for x in glob.glob(O + "/*.glb"):
            y = f"{P}/lib/{os.path.basename(x)}"
            if os.path.realpath(y) != os.path.realpath(x): os.path.lexists(y) and os.remove(y); os.symlink(os.path.realpath(x), y)
    return 0
def elenco(P):
    d = ler(P + "/ep.json")
    if cenarios(P, d): return 1
    N = gente(d); ex = P + "/gente_ep.py"; an = V35 + "/anat35.py"; prog = ex if os.path.exists(ex) else an if any(n.endswith("N35") for n in N) else V35 + "/gente35.py" if novo35(d) else V + "/gente34.py"; h = hashlib.sha256()
    for f in sorted(glob.glob(M + "/v*/gente*.py") + glob.glob(M + "/v*/corpo*.py")) + ([prog] if prog in (ex, an) else []) + ([V35 + "/quadrado35.py"] if novo35(d) else []): h.update(open(f, "rb").read())
    K = f"{L['trab']}/_atores/{h.hexdigest()[:10]}"; os.makedirs(K, exist_ok=True); F = [n for n in N if not os.path.exists(f"{K}/{n}/atores.bin")]; Q = [F[i::4] for i in range(4) if F[i::4]]; pr = []
    def um(q):
        for n in q:
            t = f"{K}/{n}.novo"; r, o = roda([L["blender"], "-b", "--factory-startup", "--python-exit-code", "1", "-P", prog, "--", t, n], f"{P}/log/ator_{n}.log", 150)
            if r or not os.path.exists(t + "/atores.bin"): pr.append(f"{n}: " + (re.findall(r"^\w*Error.*", o, re.M) or ["falhou"])[-1])
            else: os.rename(t, f"{K}/{n}")
    for n in F[:]:                                                          # modelo do padrao ja pronto no pacote: nao refaz
        q = f"{L['lib']}/../elenco35/at_{n}"
        if novo35(d) and prog not in (ex, an) and pacote35() and os.path.exists(q + "/atores.bin"): shutil.copytree(q, f"{K}/{n}", dirs_exist_ok=True)
    Q = [[n for n in q if not os.path.exists(f"{K}/{n}/atores.bin")] for q in Q]
    import threading; T = [threading.Thread(target=um, args=(q,)) for q in Q]; [t.start() for t in T]; [t.join() for t in T]
    if pr: diz("ERRO elenco:"); curto(pr); return 1
    velho = ler(P + "/lib/elenco.txt.json"); novo_ = [h.hexdigest()[:10], N]
    if velho != novo_:
        for f in ("bin", "json"):
            if os.path.exists(f"{P}/lib/atores.{f}"): os.remove(f"{P}/lib/atores.{f}")
        r, o = roda([L["py"], M + "/v13/junta_atores.py", P + "/lib", *[f"{K}/{n}" for n in N]], P + "/log/junta.log", 200)
        if r: diz("ERRO ao juntar:", o.strip().splitlines()[-1]); return 1
        gravar(P + "/lib/elenco.txt.json", novo_)
    diz(f"elenco {len(N)}: {len(F)} feitos, {len(N) - len(F)} reaproveitados"); return 0


# ---------- conferencias
FORMATOS = dict(shorts=(1080, 1920), youtube=(1920, 1080))                 # ep.json "formato": sem ele, shorts. Cada formato tem cameras proprias no ep.py: nunca esticar nem recortar o outro
def formato(d): f = d.get("formato", "shorts"); assert f in FORMATOS, f"formato desconhecido: {f} (usar shorts ou youtube)"; return FORMATOS[f]
def menor(d, lado): w, h = formato(d); return (lado, lado * h // w) if h > w else (lado * w // h, lado)      # folha pequena na mesma proporcao, lado curto = lado
def limpo(P):
    """ep.json sem as chaves da producao: e o que o motor le."""
    global PELE; d = ler(P + "/ep.json"); PELE = d.get("pele", ""); aplica_camera(P, d); w, h = formato(d)
    if w > h: d["estilo_legenda"] = {**d.get("estilo_legenda", {}), "tam": 118, "margem": 130, **d.get("legenda_youtube", {})}      # em 1080 de altura: letra de 66 pontos a 73 da borda
    m = {k: v for k, v in d.items() if not k.startswith(FORA)}; f = P + "/motor.json"; n = json.dumps(m, ensure_ascii=False)
    if not os.path.exists(f) or open(f).read() != n: open(f, "w").write(n)
    return d, f
# ---------- conferencias que evitam desenhar duas vezes (nao mudam o motor nem o ep.json)
def aplica_camera(P, d):
    """camera.json: movimento trocado por variar(). So vale enquanto a camera original do plano for a mesma."""
    J = ler(P + "/camera.json", {})
    for i, p in enumerate(d["planos"]):
        x = J.get(str(i))
        if x and x["era"] == p["camera"]: p["camera"] = dict(p["camera"], **x["fica"])
def variar(P, direcao34):
    """Resolve de uma vez a regra dos 4 movimentos de camera em 10 s, com o minimo de trocas; devolve quantas fez (0 = nao achou)."""
    import random; d = ler(P + "/ep.json"); Q = d["planos"]; T = [p["t"] for p in Q]; base = [p["camera"] for p in Q]
    W = [w for i in range(len(Q)) if i == 0 or T[i] + 10 <= d["dur"] for w in [[j for j in range(len(Q)) if T[i] <= T[j] < T[i] + 10]]]
    falta = lambda N: sum(max(0, min(4, max(2, len(w) - 1)) - len({N[j] for j in w})) for w in W)
    def muda(c, n):
        a2 = c.get("az2", c["az"]); r = dict(nome=n)
        if n == "PUXA": r.update(vista=max(c["vista"], c["ate"]), ate=max(c["vista"], c["ate"])); r["vista"] = min(c["vista"], c["ate"])
        if n == "RASTEIRA": r["anda"] = .3
        if n == "ORBITA": r["az2"] = c["az"] + (14 if a2 >= c["az"] else -14)
        return r
    def erros(N):
        e = dict(d, planos=[dict(p, camera=dict(c, **(muda(c, n) if n != c["nome"] else {}))) for p, c, n in zip(Q, base, N)]); return [x for x in direcao34.conferir(e) if x[0] == "ERRO"], e
    N0 = [c["nome"] for c in base]; livres = [i for i in range(1, len(Q)) if N0[i] == "EMPURRA"]; antes = len(erros(N0)[0]); melhor = None
    if not livres: return 0
    peso = {i: 1.5 if base[i].get("quadro") == "close" else 1 for i in livres}; custo = lambda N: 10 * falta(N) + sum(peso[i] for i in livres if N[i] != N0[i])
    for semente in range(8):
        r = random.Random(semente); N = N0[:]; c = custo(N); bom = None; n = 12000
        for k in range(n):
            i = r.choice(livres); velho = N[i]; N[i] = r.choice(["EMPURRA", "PUXA", "ORBITA"] + ([] if peso[i] > 1 else ["RASTEIRA"])); z = custo(N); t = 6 * (1 - k / n) + .05
            if z <= c or r.random() < math.exp((c - z) / t):
                c = z
                if not falta(N) and (bom is None or c < bom[0]): bom = (c, N[:])
            else: N[i] = velho
        if bom:
            q = len(erros(bom[1])[0])
            if q < antes and (melhor is None or (q, bom[0]) < melhor[0]): melhor = ((q, bom[0]), bom[1])
    if not melhor: return 0
    J = {str(i): dict(era=base[i], fica=muda(base[i], melhor[1][i])) for i in livres if melhor[1][i] != N0[i]}; gravar(P + "/camera.json", J); return len(J)
def some(d):
    """Peca trocada por tempo em "segura": tem de haver uma e so uma por quadro na troca. Falta de ate 4 quadros no meio = pisca."""
    T = [round(p["t"] * 30) for p in d["planos"]] + [round(d["dur"] * 30)]; X = []
    for i, p in enumerate(d["planos"]):
        for k, g in p.get("gente", {}).items():
            F = {}
            for s in g.get("segura") or []:
                if len(s) > 5: F.setdefault((s[0], s[1]), []).append((s[5], s[6] if len(s) > 6 else 1e9))
            for (n, o), J in F.items():
                if len(J) < 2: continue
                c = [sum(a <= q / 30 <= b for a, b in J) for q in range(T[i + 1] - T[i])]; txt = "".join("0" if v == 0 else "1" for v in c); m = re.search(r"1(0{1,4})1", txt)
                if m: X.append((p["t"] + (m.start() + 1) / 30, f"{k}: '{n}' some por {len(m[1])} quadro(s); arredondar os tempos para quadros inteiros"))
                elif max(c, default=0) > 1: X.append((p["t"] + c.index(max(c)) / 30, f"{k}: '{n}' aparece duas vezes no mesmo quadro"))
    return X
def caixas(P, kits, nomes):
    """Altura (min, max) e meia largura de cada peca, lidas do proprio .glb."""
    import struct; C = {}
    for f in [f"{P}/lib/{k}.glb" for k in kits]:
        if not os.path.exists(f): continue
        with open(f, "rb") as g: g.read(12); n = struct.unpack("<I4s", g.read(8))[0]; J = json.loads(g.read(n))
        N = J.get("nodes", [])
        def junta(i, ay, ax, e, raiz=False):
            o = N[i]; t = o.get("translation", [0, 0, 0]); s = o.get("scale", [1, 1, 1]); B = []; y = ay + (0 if raiz else t[1] * e); x = ax + (0 if raiz else t[0] * e); q = e * max(s)
            if "mesh" in o:
                for r in J["meshes"][o["mesh"]]["primitives"]:
                    a = J["accessors"][r["attributes"]["POSITION"]]; h = max(abs(v) for v in a["min"][:2] + a["max"][:2]) if "rotation" in o else None
                    B.append((y + (-h if h else a["min"][1]) * q, y + (h or a["max"][1]) * q, max(abs(x + a["min"][0] * q), abs(x + a["max"][0] * q))))
            for c in o.get("children", []): B += junta(c, y, x, q)
            return B
        for i, o in enumerate(N):
            if o.get("name") in nomes and o["name"] not in C:
                B = junta(i, 0, 0, 1, True)
                if B: C[o["name"]] = (min(b[0] for b in B), max(b[1] for b in B), max(b[2] for b in B))
    return C
FOLGA = .07  # a conta erra ate 6% (corpo inclina, lente); abaixo disso so encosta
LEG = (.785, .83); LEGY = (.868, .932)                                                           # faixa da legenda na altura do quadro (margem 330, tamanho 92)
def tampa(P, d):
    """Legenda em cima de peca presa ao tronco (botao, numero, placa), pela conta da camera."""
    fw, fh = formato(d); LG = LEGY if fw > fh else LEG; asp = fw / fh
    T = [p["t"] for p in d["planos"]] + [d["dur"]]; S = [(i, k, g, s) for i, p in enumerate(d["planos"]) for k, g in p.get("gente", {}).items() for s in g.get("segura") or [] if s[1] == "torso"]; C = caixas(P, d.get("kits", []), {s[0] for *_, s in S}); X = {}
    ponto = lambda e, t: e if not isinstance(e[0], list) else [e[0][1:], e[-1][1:]][t > e[-1][0]] if t <= e[0][0] or t > e[-1][0] else next([a[1 + j] + (b[1 + j] - a[1 + j]) * (t - a[0]) / max(1e-6, b[0] - a[0]) for j in (0, 1)] for a, b in zip(e, e[1:]) if a[0] <= t <= b[0])
    for i, k, g, s in S:
        c = d["planos"][i]["camera"]; D = T[i + 1] - T[i]
        if s[0] not in C or (i, k) in X: continue
        for l in d.get("legendas", []):
            for t in (max(l[0], T[i]) - T[i], min(l[1], T[i + 1]) - T[i] - .034):
                if not (l[0] < T[i + 1] and l[1] > T[i]) or not 0 <= t <= D or (len(s) > 5 and not s[5] <= t <= (s[6] if len(s) > 6 else 1e9)): continue
                u = t / D; v = c["vista"] + (c["ate"] - c["vista"]) * u; az = math.radians(c["az"] + (c.get("az2", c["az"]) - c["az"]) * u); e = g.get("esc", 1); em = ponto(g["em"], t); gi = g.get("giro", 0); gi = gi[-1][1] if isinstance(gi, list) else gi
                if math.cos(math.radians(gi) - az) < .3: continue              # de costas: a peca nem aparece
                me = s[4] if len(s) > 4 else 1; y = g.get("y", 0) + e * (.62 + s[2][1]); a, b, w = C[s[0]]; al = c["alvo"]
                topo, base = [.5 + (al[1] - y - e * me * h) / v for h in (b, a)]; lado = abs((em[0] - al[0]) * math.cos(az) - (em[1] - al[2]) * math.sin(az)) / (v * asp)
                if topo < LG[0] and base > LG[0] + FOLGA and lado < .25 + e * me * w / (v * asp): X[i, k] = (T[i] + t, v, f"{k}: legenda em cima de '{s[0]}'; baixar o alvo da camera para {al[1] - (base - LG[0] + .01) * v:.2f} ou abrir a vista")
    return [("ERRO" if v < 1.6 else "aviso", t, m) for t, v, m in X.values()]
def poe_legenda(I, Q, d):
    """Mostra a legenda na folha ANTES do desenho final, no lugar em que ela vai sair."""
    import numpy as np; from PIL import Image, ImageDraw, ImageFont; fh, fw = I[0].shape[:2]; F = ImageFont.truetype(L["fonte"], 20 if fh > fw else 17); yl = 387 if fh > fw else round(fh * .90)
    for n, q in enumerate(Q):
        l = next((x for x in d.get("legendas", []) if x[0] <= q / 30 < x[1]), None)
        if not l: continue
        im = Image.fromarray(I[n][:, :, ::-1].copy()); ImageDraw.Draw(im).text((fw // 2, yl), l[2].replace("*", ""), font=F, fill="white", anchor="mm", stroke_width=2, stroke_fill="#111111"); I[n] = np.array(im)[:, :, ::-1].copy()
def idx(d, t): return max(i for i, p in enumerate(d["planos"]) if p["t"] <= t + 1e-6)
def confere(P):
    sys.path[:0] = [V, M + "/v28"]; import direcao34, diretor28
    d, _ = limpo(P)
    dirigida = any(p["camera"].get("nome") == "DIRIGE" for p in d["planos"]); regra = lambda x: not (dirigida and ("movimentos de camera" in x[2] or "primeiro corte so" in x[2]))      # camera dirigida: vale o ritmo do episodio inteiro, nao a contagem de movimentos
    if not dirigida and any(x[0] == "ERRO" and "movimentos de camera" in x[2] for x in direcao34.conferir(d)):
        n = variar(P, direcao34); diz(f"camera: {n} planos com movimento trocado (camera.json)" if n else "camera: sem solucao automatica; mudar enquadramentos no ep.py"); d, _ = limpo(P)
    N = [("ERRO", *x) for x in some(d)] + tampa(P, d); g_ = gente(d); N += [("ERRO", 0, f"turquesa e so do Teo: trocar {a} por {b}") for a, b in (("PEDRO35", "PEDROV35"), ("MAEM35", "MAEMV35"), ("CAMILA35", "CAMILAV35"), ("RAFA35", "RAFAV35")) if a in g_ and any(x.startswith("TEOH") for x in g_)]; sinais(P, "tampa", [[idx(d, t), round(t, 2), m] for _, t, m in N])
    so = d.get("som") or {}; sem_passo = dict(d, som=dict(so, sons=[x for x in so.get("sons", []) if not x[1].startswith("passo")])); X = [f"{g:5} plano {idx(d, max(0, t))} ({t:.2f} s) {m}" for g, t, m in [x for x in direcao34.conferir(d) if regra(x)] + N] + [f"aviso plano {idx(d, max(0, t))} ({t:.1f} s) {m}" for t, m in diretor28.olhar(sem_passo)]; C = ler(AQ + "/catalogo.json", {})
    if novo35(d): sys.path.insert(0, V35); import camera35; X += [f"aviso plano {idx(d, max(0, t))} ({t:.2f} s) ritmo: {m}" for t, m in camera35.ritmo(d)]
    vocab = dict(faz="gestos", sente="rostos")
    for i, p in enumerate(d["planos"]):
        if C and p.get("mundo") not in C["mundos"]: X.append(f"aviso plano {i} mundo sem uso anterior: {p.get('mundo')}")
        for k, g in p.get("gente", {}).items():
            for c, w in vocab.items():
                v = g.get(c); v = [z[1] for z in v] if isinstance(v, list) else [v] if v else []; X += [f"aviso plano {i} {k}: {c} '{x}' nunca usado, olhar" for x in v if C and x not in C[w]]
    J = {}                                                                  # aviso repetido vira uma linha so
    for x in X: k = re.sub(r"[\d.]+", "#", re.sub(r"^\w+ +plano \d+ \([\d.]+ s\)", "", x)) if not x.startswith("ERRO") else x; J.setdefault(k, []).append(x)
    X = [v[0] + (f"  (+{len(v) - 1} iguais)" if len(v) > 1 else "") for v in J.values()]; X.sort(key=lambda x: not x.startswith("ERRO")); open(P + "/log/confere.txt", "w").write("\n".join(X)); e = sum(x.startswith("ERRO") for x in X); diz(f"{len(d['planos'])} planos, {d['dur']} s: {e} erros, {len(X) - e} avisos"); curto(X, max(MAX, min(e, 30))); return int(e > 0)
def folha(P, nome, tam, Q, f, *mais):
    d35 = ler(f); O = f"{P}/t/{nome}"; subprocess.run(["rm", "-rf", O]); os.makedirs(O); r, o = roda(caixa("LIM=" + str(max(100, len(Q))), "ARK_MEDE=" + (O + "/med" if nome == "mede" and novo35(d35) else ""), "bash", (V35 if novo35(d35) else V) + "/folha.sh", P + "/lib", O, tam, " ".join([f, *mais]), ",".join(map(str, Q))), f"{P}/log/{nome}.log", 1500 + len(Q)); return O, [l for l in o.splitlines() if "ERR" in l]
def sinais(P, origem, S):
    e = ler(P + "/estado.json"); e["sinais"] = [s for s in e["sinais"] if s[0] != origem] + [[origem, *s] for s in S]; gravar(P + "/estado.json", e)
PE_CM, TRANCO_CM = 2.6, 16                                                  # limites do padrao 3.5: pe apoiado escorrega ate 2,6 cm por quadro; mao/cabeca sem salto acima de 16 cm por quadro ao quadrado
def mede35(P, so=None):
    """Padrao 3.5: todos os quadros, pe apoiado e trancos de cabeca e maos de cada pessoa."""
    import numpy as np; d, f = limpo(P); m = ler(f); O_ = ("peE", "peD", "cabeca", "maoE", "maoD"); T = [round(p["t"] * 30) for p in d["planos"]] + [round(d["dur"] * 30)]
    for p in m["planos"]: p["mede"] = [[k, o, [0, 0, 0]] for k, g in p.get("gente", {}).items() if g["q"].endswith("35") for o in O_]
    fm = P + "/mede.json"; gravar(fm, m); W = sorted(so) if so else list(range(len(T) - 1)); O, er = folha(P, "mede", "%dx%d" % menor(d, 90), [q for i in W for q in range(T[i], T[i + 1])], fm); S = []; n = 0; pior = 0
    for i in W:
        D = [{(v[0], v[1]): np.array(v[2:5]) for v in json.loads(open(f"{O}/med_{q}").read().split(" ", 1)[1])} for q in range(T[i] + 1, T[i + 1] - 1) if os.path.exists(f"{O}/med_{q}")]
        if len(D) < 5: continue
        for k in {k for k, _ in D[0]}:
            X = {o: np.array([x[k, o] for x in D if (k, o) in x]) for o in O_}; n += len(D)
            for o in ("peE", "peD"):
                y = X[o][:, 1]; c = (y[1:] < y.min() + .012) & (y[:-1] < y.min() + .012); z = 100 * np.linalg.norm(np.diff(X[o][:, [0, 2]], axis=0), axis=1) * c; pior = max(pior, z.max()) if y.min() < .25 else pior
                if y.min() < .25 and z.max() > PE_CM: S.append([i, round((T[i] + 1 + int(z.argmax())) / 30, 2), f"{k}: pe apoiado escorrega {z.max():.1f} cm"])
            for o in O_[2:]:
                a = 100 * np.linalg.norm(np.diff(X[o], 2, axis=0), axis=1)
                if a.max() > TRANCO_CM: S.append([i, round((T[i] + 2 + int(a.argmax())) / 30, 2), f"{k}: tranco em {o} ({a.max():.0f})"])
    sinais(P, "contato", S); [os.remove(q) for q in glob.glob(O + "/q_*.png")]; diz(f"{n} medidas de corpo, pe pior {pior:.1f} cm, {len(S)} sinais" + (f"; {len(er)} erros do motor" if er else "")); curto(er[:3] + [f"plano {i} ({t} s) {x}" for i, t, x in S]); return int(bool(er) or not n)
def mede(P, passo=6, lista=""):                                             # 3.5: "mede EP planos 32,44" refaz so estes
    if novo35(ler(P + "/ep.json")): return mede35(P, {int(i) for i in lista.split(",")} if lista else None)
    sys.path[:0] = [V]; import regressao34; d, f = limpo(P); O, er = folha(P, "mede", "%dx%d" % menor(d, 90), list(range(1, round(d["dur"] * 30), int(passo))), f, "--medir", "1"); A = regressao34.ler(O); X = {}
    for x in regressao34.contato(A):
        m = re.match(r"([\d.]+) s[,:] (.*)", x); t = float(m[1]) if m else 0.0; i = idx(d, t); k = (i, re.sub(r"[\d.]+ cm|\([\d.]+\)", "", m[2] if m else x).strip()); X.setdefault(k, []).append((t, x))
    S = [[i, round(v[0][0], 2), f"{k} ({len(v)}x)"] for (i, k), v in sorted(X.items())]; sinais(P, "contato", S); [os.remove(q) for q in glob.glob(O + "/q_*.png")]
    diz(f"{len(A)} medidas de contato, {len(S)} sinais" + (f"; {len(er)} erros do motor" if er else "")); curto(er[:3] + [f"plano {i} ({t} s) {m}" for i, t, m in S]); return int(bool(er) or not A)
def importantes(d, e):
    """Quadros para olhar: gancho, cenas complexas (muita gente, toque, levantar, efeito), climax marcado em "olhar" e trechos com sinal."""
    P = d["planos"]; T = [p["t"] for p in P] + [d["dur"]]; meio = lambda i: round((T[i] * .45 + T[i + 1] * .55) * 30); Q = {0: "gancho", 15: "gancho", 30: "gancho"}
    for s in e.get("sinais", []): Q.setdefault(min(round(s[2] * 30), round(d["dur"] * 30) - 1), "sinal")
    for t in d.get("olhar", []): Q.setdefault(round(t * 30), "climax")
    peso = sorted(range(len(P)), key=lambda i: -(len(P[i].get("gente", {})) + 3 * sum("toca" in g or "lev" in g or "preso" in g for g in P[i].get("gente", {}).values()) + 2 * len(P[i].get("fx", []))))
    for i in peso:
        if len(Q) >= 16: break
        if not any(T[i] * 30 <= q < T[i + 1] * 30 for q in Q): Q[meio(i)] = "complexo"
    return dict(sorted(list(Q.items())[:20]))
def ver(P, modo="auto", *a):
    import cv2, numpy as np; d, f = limpo(P); e = ler(P + "/estado.json"); T = [p["t"] for p in d["planos"]] + [d["dur"]]; video = "video" in a or modo == "video"; a = [x for x in a if x != "video"]
    if modo == "planos": Q = {round((T[i] + (T[i + 1] - T[i]) * z) * 30): f"p{i}" for i in map(int, a[0].split(",")) for z in (.12, .5, .88)}
    elif modo == "quadros": Q = {int(x): "" for x in a[0].split(",")}
    elif modo == "gancho": Q = {x: "gancho" for x in (0, 10, 20, 30, 45, 60)}
    else: Q = importantes(d, e)
    if video:
        c = cv2.VideoCapture(P + "/final.mp4"); I = []
        for q in Q: c.set(1, q); I.append(c.read()[1])
    else:
        O, er = folha(P, "ver", "%dx%d" % menor(d, 360), list(Q), f); I = [cv2.imread(f"{O}/q_{q:04d}.png") for q in Q]
        if er: diz(f"{len(er)} erros do motor:"); curto(er, 4)
        if all(x is None for x in I): diz("ERRO: nenhum quadro saiu (caixa parada? rodar instalar.sh de novo); ver log/ver.log"); return 1
    fw, fh = menor(d, 270); I = [np.zeros((fh, fw, 3), np.uint8) if x is None else cv2.resize(x, (fw, fh), interpolation=cv2.INTER_AREA) for x in I]
    if not video: poe_legenda(I, Q, d)
    for x, q in zip(I, Q): cv2.putText(x, f"p{idx(d, q / 30)} q{q}", (6, 18), 0, .5, (0, 0, 0), 3); cv2.putText(x, f"p{idx(d, q / 30)} q{q}", (6, 18), 0, .5, (255, 255, 255), 1)
    n = min(8 if fh > fw else 4, len(I)); I += [np.zeros_like(I[0])] * (-len(I) % n); cv2.imwrite(P + "/ver.jpg", np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)]), [1, 84]); diz(P + "/ver.jpg", f"{len(Q)} quadros"); return 0


# ---------- desenho e fechamento
def render(P, *a):
    d, f = limpo(P); T = [round(p["t"] * 30) for p in d["planos"]] + [round(d["dur"] * 30)]; x = []
    if "planos" in a:                                                       # so estes planos (todos os blocos deles)
        W = {int(i) for i in a[a.index("planos") + 1].split(",")}; sys.path[:0] = [M + "/v22"]; import render22; x = ["--so", ",".join(str(b[0]) for b in render22.blocos(ler(f)) if b[2] in W)]
    if "mesmo-elenco" in a: x += ["--so-cenas"]
    r, o = roda(caixa("python3", V35 + "/render35.py" if novo35(d) else V + "/render34.py", P + "/lib", f, P + "/fim", "%dx%d" % formato(d), "--np", "4", "--lote", "120", *x), P + "/log/render.log", max(3000, round(d["dur"] * 90)))      # episodio longo: ate 3 s por quadro antes de desistir
    j = re.findall(r'^\{"blocos.*', o, re.M)
    if not j: diz("ERRO render:"); curto(o.strip().splitlines()[-3:]); return 1
    j = json.loads(j[-1]); diz(f"{j['blocos']} blocos: {j['do_cache']} prontos de antes, {j['blocos'] - j['do_cache']} desenhados; {j['quadros']} quadros em {j['total_s']:.0f} s"); er = j["erros"] + ["falta bloco " + str(b) for b in j["faltando"]]; curto(er, 5); return int(bool(er))
def fecha(P):
    d, f = limpo(P); sys.path[:0] = [M + "/v22"]; import render22
    if len(glob.glob(P + "/fim/[0-9]*.mp4")) != len(render22.blocos(ler(f))) and render(P): return 1      # depois de "planos" faltam os outros blocos: voltam do cache
    n = [P + "/narracao.flac"] if os.path.exists(P + "/narracao.flac") else []; r, o = roda([L["py"], V35 + "/som35.py" if novo35(d) else M + "/v30/fecha30.py", f, P + "/fim", L["fonte"], P + "/final.mp4", *n], P + "/log/fecha.log", CHORO35=",".join(map(str, (d.get("som") or {}).get("choro35", [2.2, d["dur"] - 1, d["dur"]]))), CARINHO35=",".join(map(str, (d.get("som") or {}).get("carinho35", [60, -1, -1])))); j = re.findall(r'^\{"tela.*', o, re.M)
    if r or not j: diz("ERRO fechamento:"); curto(o.strip().splitlines()[-3:]); return 1
    gravar(P + "/fecho.json", json.loads(j[-1])); return audita(P)
def varre(v, d):
    """Um olhar barato em TODOS os quadros pequenos: escuro, estourado, parado, sumico de imagem, quadro solto diferente dos vizinhos."""
    import cv2, numpy as np; c = cv2.VideoCapture(v); G = []
    while True:
        ok, x = c.read()
        if not ok: break
        G.append(cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), menor(d, 72), interpolation=cv2.INTER_AREA).astype(np.float32))
    T = [round(p["t"] * 30) for p in d["planos"]] + [len(G)]; S = []
    for i, (a, b) in enumerate(zip(T, T[1:])):
        g = np.stack(G[a:b]) if b > a else np.zeros((1, 1, 1)); m = g.mean((1, 2)); D = np.abs(np.diff(g, axis=0)).mean((1, 2)) if b - a > 1 else np.zeros(1); z = lambda t, s: S.append([i, round((a + t) / 30, 2), s])
        if m.mean() < 32: z(0, f"plano muito escuro ({m.mean():.0f})")
        if m.mean() > 222: z(0, f"plano estourado ({m.mean():.0f})")
        if g.std((1, 2)).min() < 7: z(int(g.std((1, 2)).argmin()), "tela quase lisa")
        if len(D) > 8 and np.median(D) < .10: z(0, "plano quase parado")
        for k in range(1, len(g) - 1):                                      # quadro solto: longe dos dois vizinhos, que sao iguais entre si
            if min(D[k - 1], D[k]) > 8 and np.abs(g[k + 1] - g[k - 1]).mean() < .35 * min(D[k - 1], D[k]): z(k, "quadro solto (piscada)"); break
    return S, len(G)
def audita(P):
    sys.path[:0] = [V, M + "/padrao"]; import padrao, regressao34; d, f = limpo(P); v = P + "/final.mp4"; F = ler(P + "/fecho.json", {}); w, h, r, n = regressao34.arquivo(v); X = []
    if (w, h, r) != (*formato(d), "30/1"): X.append(f"formato {w}x{h} {r}")
    if n != round(d["dur"] * 30): X.append(f"{n} quadros, esperado {round(d['dur'] * 30)}")
    if subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "null", "-"], capture_output=True, text=True).stderr: X.append("arquivo com defeito de leitura")
    if F.get("preto") or F.get("congelado"): X.append(f"preto {F.get('preto')} congelado {F.get('congelado')}")
    if F and abs(F["LUFS"] + 15) > .7: X.append(f"volume {F['LUFS']} LUFS")
    S, _ = varre(v, d); sinais(P, "imagem", S); im = padrao.imagem(v, 32); G = padrao.reprova(im, padrao.uso(f)) if h > w else []      # a faixa da Geladeira foi medida em video vertical: nao vale para o deitado
    open(P + "/log/audita.txt", "w").write(json.dumps([X, S, G, im, F], ensure_ascii=False, indent=1))
    diz(f"{n} quadros {w}x{h}, {F.get('LUFS')} LUFS: " + (f"{len(X)} DEFEITOS" if X else "arquivo sem defeito") + f", {len(S)} trechos para olhar" + (f", {len(G)} itens fora da faixa da Geladeira" if h > w else "")); curto(X + [f"plano {i} ({t} s) {m}" for i, t, m in S] + ["Geladeira: " + g for g in G]); return int(bool(X))


def pacote(P):
    """Tudo o que e privado e nao se refaz sozinho, num arquivo pequeno para o usuario guardar."""
    import tarfile; n = os.path.basename(P); f = f"{L['trab']}/{n}_privado.tar.gz"
    with tarfile.open(f, "w:gz") as t:
        for x in sorted(os.listdir(P)):
            if x == "voz" or x.endswith((".py", ".json", ".txt", ".flac", ".mp3")): t.add(f"{P}/{x}", f"{n}/{x}")
        for x in sorted(os.listdir(P + "/lib")):                                # pecas so deste episodio: sem elas a conversa 2 nao desenha
            if not os.path.islink(f"{P}/lib/{x}") and not x.startswith("atores."): t.add(f"{P}/lib/{x}", f"{n}/lib/{x}")
    diz(f, f"{os.path.getsize(f) / 1e6:.1f} MB"); return 0
def cenas(P):
    """Conversa 1, num comando so: confere, mede e folha. Aprovou a folha? `pacote` e encerrar a conversa."""
    if confere(P): return 1
    return elenco(P) or mede(P) or ver(P)
def entrega(P):
    """Conversa 2, num comando so (segundo plano): confere, desenha, fecha, confere o video e grava a folha final."""
    if confere(P): return 1
    r = elenco(P) or render(P) or fecha(P)
    if r: return r
    ver(P, "auto", "video"); consumo(P, True); return 0
def abrir(f):
    import tarfile
    with tarfile.open(f) as t: n = t.getnames()[0].split("/")[0]; assert re.fullmatch(r"[\w-]+", n) and not os.path.exists(pasta(n)), "nome invalido ou episodio ja aberto"; t.extractall(L["trab"], filter="data")
    P = pasta(n); os.path.exists(P + "/estado.json") and os.remove(P + "/estado.json"); return novo(P)


def catalogo():
    """Vocabulario que JA funcionou em episodio + pecas prontas. Refazer so depois de mudar o motor."""
    C = {k: set() for k in ("mundos", "gestos", "rostos", "efeitos_visuais", "sons", "musicas", "ambientes", "coisas")}; seg = {}; v0 = ler(AQ + "/catalogo.json", {}); [C[k].update(v0.get(k, [])) for k in C]; seg.update(v0.get("na_mao", {})); val = lambda v: [z[1] for z in v] if isinstance(v, list) else [v] if v else []
    for f in L.get("episodios", []) + [V + "/modelo34.json"]:
        for p in ler(f)["planos"]:
            C["mundos"].add(p.get("mundo")); C["efeitos_visuais"] |= {x.get("nome") for x in p.get("fx", [])}; C["coisas"] |= {x[0] for x in p.get("coisas", []) if x}
            for g in p.get("gente", {}).values():
                C["gestos"] |= set(val(g.get("faz"))); C["rostos"] |= set(val(g.get("sente")))
                for s in g.get("segura") or []: seg.setdefault(s[0], s)
        s = ler(f).get("som", {}); C["sons"] |= {x[1] for x in s.get("sons", [])}; C["musicas"] |= {x[2] for x in s.get("musica", [])}; C["ambientes"] |= {x[0] for x in s.get("ambiente", [])}
    sys.path[:0] = [V]; import direcao34 as D; C["gestos"] |= {x for v in D.GESTOS.values() for x in v}; C["rostos"] |= {x for v in D.CARAS.values() for x in v}; C = {k: sorted(x for x in v if isinstance(x, str)) for k, v in C.items()}; C["na_mao"] = seg; C["cameras"] = list(D.CAMERAS); C["trilhas"] = sorted(os.path.basename(f)[:-4] for f in glob.glob(M + "/trilha/*.ogg"))
    r, o = roda([L["blender"], "-b", "--factory-startup", "--python-exit-code", "1", "--python-expr", f"import sys,runpy;sys.argv=['x','--','/nada'];sys.path[:0]=['{V}'];import gente34 as g;print('NOMES',' '.join(g.E))"], L["trab"] + "/cat.log", 60); C["pessoas"] = sorted((re.findall(r"^NOMES (.*)", o, re.M) or [""])[0].split()); O = {}
    for f in sorted(glob.glob(L["lib"] + "/*.glb")):
        with open(f, "rb") as g: g.seek(12); n = int.from_bytes(g.read(4), "little"); g.read(4); j = json.loads(g.read(n))
        O[os.path.basename(f)[:-4]] = sorted({x["name"] for x in j["nodes"] if "mesh" in x and not x["name"].startswith("S_")})
    C["pessoas35"] = re.findall(r'^    "(\w+35)": P35', open(V35 + "/gente35.py").read() + open(V35 + "/quadrado35.py").read(), re.M) + ["MAEM35", "TEOR35", "TEOH35", "TEOG35", "TEOHR35", "TEOHE35", "TEOHS35", "PEDROV35", "MAEMV35", "CAMILAV35", "RAFAV35"]
    C["objetos"] = {k: v for k, v in O.items() if v}; open(AQ + "/catalogo.json", "w").write("{\n" + ",\n".join(json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False) for k, v in C.items()) + "\n}\n"); diz({k: len(v) for k, v in C.items()}); return 0


def main(a):
    if not a or a[0] not in ("preparar", "novo", "voz", "elenco", "confere", "mede", "ver", "render", "fecha", "audita", "etapa", "consumo", "catalogo", "pacote", "abrir", "cenas", "entrega"): diz(__doc__); return 2
    c, a = a[0], a[1:]
    if c in ("preparar", "catalogo"): return globals()[c]()
    if c == "abrir": return abrir(a[0])
    P = pasta(a[0]); t = time.time()
    if c in ("novo", "pacote"): return globals()[c](P)
    if c == "etapa": marca(P, a[1]); return 0
    if c == "consumo": consumo(P, "guardar" in a); return 0
    if c in ("mede", "ver", "render") and elenco(P): return 1
    r = globals()[c](P, *a[1:]); marca(P, c, t, time.time() - t); diz(f"[{c} {time.time() - t:.0f} s]" + (" NAO PASSOU" if r else "")); return r
if __name__ == "__main__":
    if L.get("py") and os.path.abspath(sys.executable) != os.path.abspath(L["py"]) and os.path.exists(L["py"]) and not os.environ.get("PROD"): os.environ["PROD"] = "1"; os.execv(L["py"], [L["py"], *sys.argv])
    sys.exit(main(sys.argv[1:]))
