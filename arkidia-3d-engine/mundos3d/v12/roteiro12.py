"""DIRETOR DE ROTEIRO do WORLDS 3D (V1.2). Uma crise por video, mapa da cena antes da camera, cada corte com funcao.
python3 roteiro12.py conferir PLANO.json            aponta o que fere as regras (sai com 1 se houver erro)
python3 roteiro12.py fichas   PLANO.json SAIDA.md   as seis fichas por corte: Beat, Mapa, Camera, Acao, Fala/Audio, Ligacao
python3 roteiro12.py gerar    PLANO.json PASTA      cena.json (para cena12.gd) e som.json (para som12.py); recusa plano com erro
python3 roteiro12.py tela     PLANO.json VIGIA.json [LEGENDA.ass LxA]  confere no DESENHO se alguem trocou de lado; poe a legenda fora dos rostos
O formato do plano esta em ROTEIRO.md. A camera NAO e escrita a mao: sai do mapa (quem esta de que lado) e da funcao do corte."""
import glob, json, math, os, re, sys, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = AQUI + "/../.."
FPS = 30
PLANOS = {"macro": (.46, 30), "close": (1.0, 32), "medio": (1.75, 36), "aberto": (3.0, 42), "geral": (15.0, 54)}   # metros visiveis de cima a baixo, lente
ESCALA = list(PLANOS)
ALTURAS = {"baixa": -7, "olho": 2, "alta": 24}
FUNCOES = {"revelar escala", "aproximar ameaca", "mostrar reacao", "quebrar expectativa"}
MOVES = {"parado", "aproxima", "afasta", "zoom", "sobe", "segue"}
ATOS = ["inicio", "escalada", "climax", "virada"]
LIGAS = {"olhar", "acao", "objeto", "som", "impacto", "escala", "resposta", "eco"}
TRILHA = {"segue": None, "cai": .25, "corta": 0.0, "volta": 1.0, "sobe": 1.25}
RESUMO = r"\b(anos? depois|no dia seguinte|dias? depois|semanas? depois|meses depois|quando (ele|ela) (cresceu|nasceu)|a vida inteira|desde que nasceu|com o passar|finalmente se|aos \d+ anos|e depois disso)\b"
SOL = (-38.0, 42.0)                                                        # de onde vem a luz: giro e altura


def limpo(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
def palavras(s): return re.findall(r"[a-z0-9]+", limpo(s))
def lista(x): return x if isinstance(x, list) else [x] if x else []


BLOCOS = {"BASE", "AMIGO", "FUNDO", "VIZ1", "VIZ2", "VIZ3", "VIZ4", "VIZ5"}   # habitantes da V1.5: 1,2 m de um braco ao outro
CHAO = {}


def ocupado(lug, x, z, bits=3):
    """Tem coisa neste ponto do cenario? Mapa de v15/mapas (cenario15.py); cenario sem mapa responde que nao."""
    for n in lug.get("cenario", []):
        if n not in CHAO: f = f"{AQUI}/../v15/mapas/{n}.json"; CHAO[n] = json.load(open(f)) if os.path.exists(f) else None
        m = CHAO[n]
        if m:
            i, j = int((x - m["x0"]) / m["passo"]), int((z - m["z0"]) / m["passo"])
            if not (0 <= j < len(m["linhas"]) and 0 <= i < len(m["linhas"][0])) or int(m["linhas"][j][i]) & bits: return True
    return False


def vocabulario():
    """Gestos, caras, sons e musicas que existem de verdade no motor."""
    g = set()
    for f in [AQUI + "/projeto/ator.gd", *glob.glob(BASE + "/episodios/*/projeto/atos*.gd"), BASE + "/mundos3d/projeto/boneco.gd"]:
        for l in re.findall(r'^\t\t((?:"\w+", ?)*"\w+"):', open(f).read(), re.M): g |= set(re.findall(r'"(\w+)"', l))
    s = open(AQUI + "/projeto/ator.gd").read(); c = set(re.findall(r'^\t"(\w+)": \[', s[s.index("const CARAS"):], re.M))
    sons = {os.path.basename(f)[:-4] for f in glob.glob(BASE + "/biblioteca/som/efeitos/*.ogg")} | set(re.findall(r'"(\w+)": \w+', re.search(r"^PROPRIOS = \{.*", open(AQUI + "/som12.py").read(), re.M)[0])) | set(re.findall(r'"(\w+)": \(', re.search(r"^NOVOS = \{.*?^\}", open(BASE + "/producao/acervo.py").read(), re.M | re.S)[0]))
    mus = {k for k, v in json.load(open(BASE + "/mundos3d/trilha/catalogo.json")).items() if "incompetech" in v["origem"]}
    return g | {"solto"}, c | {"neutro", "surpreso"}, sons, mus


class Plano:
    def __init__(s, P):
        s.P = P; s.erros, s.avisos, s.cortes = [], [], []; s.G, s.C, s.S, s.M = vocabulario(); t = 0
        for i, c in enumerate(P["cenas"]):
            c["i"] = i; c["t0"] = t / FPS
            for k in c["cortes"]:
                n = round(k["dur"] * FPS); k.update(cena=c, t0=t / FPS, t1=(t + n) / FPS, n=len(s.cortes)); t += n; s.cortes.append(k)
            c["t1"] = t / FPS
        s.fim = t / FPS; s.por = {k["id"]: k for k in s.cortes}
        if len(s.por) < len(s.cortes): s.erro("plano", "ha cortes com o mesmo id")
        s.trajetos(); s.coisas(); s.falas()
        for k in s.cortes: s.camera(k)

    def erro(s, onde, m): s.erros.append((onde, m))
    def aviso(s, onde, m): s.avisos.append((onde, m))
    def nome(s, k): return s.P["elenco"].get(k, {}).get("nome", k)

    # ---------- mapa: onde cada um esta em cada instante
    def trajetos(s):
        s.tr = {}; fim = {}
        for c in s.P["cenas"]:
            for q, p in c["mapa"]["pos"].items():
                if q not in s.P["elenco"]: s.erro(c["id"], f"{q} esta no mapa mas nao no elenco"); continue
                if q in fim and fim[q][0] == c["lugar"] and math.dist(fim[q][1], p) > .35 and not c.get("passagem"): s.erro(c["id"], f"{s.nome(q)} mudou de lugar sozinho entre as cenas (de {fim[q][1]} para {p}); faca andar ou explique em 'passagem'")
                s.tr[c["i"], q] = [(c["t0"], list(p))]
            for k in c["cortes"]:
                for q, a in k.get("atores", {}).items():
                    if (c["i"], q) not in s.tr: s.erro(k["id"], f"{q} age mas nao esta no mapa da cena"); continue
                    if "vai" in a:
                        v = a["vai"]; L = s.tr[c["i"], q]; t = k["t0"] + v.get("em", 0); d = v.get("dur", k["dur"] - v.get("em", 0)); vel = math.dist(L[-1][1], v["para"]) / d
                        if vel > 5: s.erro(k["id"], f"{s.nome(q)} teria de correr a {vel:.1f} m/s")
                        L += [(t, L[-1][1]), (t + d, list(v["para"]))]
            for (i, q), L in s.tr.items():
                if i == c["i"]: fim[q] = (c["lugar"], L[-1][1])

    def lugar(s, k, q, t):
        """(x, y do rosto, z) de pessoa ou coisa."""
        c = k["cena"]
        if (c["i"], q) in s.tr:
            L = s.tr[c["i"], q]; e = s.P["elenco"][q].get("escala", 1.0)
            for (a, p), (b, r) in zip(L, L[1:]):
                if a <= t < b: u = (t - a) / (b - a); return [p[0] + (r[0] - p[0]) * u, 1.35 * e, p[1] + (r[1] - p[1]) * u]
            return [*[L[-1 if t >= L[-1][0] else 0][1][0]], 1.35 * e, L[-1 if t >= L[-1][0] else 0][1][1]]
        o = s.ob.get(q)
        if o:
            if "mao" in o and t >= o["mao"][0]: p = s.lugar(k, o["mao"][1], t); return [p[0], 1.0, p[2]]
            if "segura" in o and o["segura"][0] <= t < o["segura"][3]: p = s.lugar(k, o["segura"][1], t); return [p[0], .75, p[2]]
            K = o["chaves"]; j = max([0] + [i for i, x in enumerate(K) if x[0] <= t]); a, b = K[j], K[min(j + 1, len(K) - 1)]; u = 0 if b[0] <= a[0] else min(1, max(0, (t - a[0]) / (b[0] - a[0]))); u = u * u if b[5] == "cai" else u
            e = a[4] + (b[4] - a[4]) * u; return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u + o["alt"] * e * .45, a[3] + (b[3] - a[3]) * u]

    def quando(s, r): 
        i, _, x = str(r).partition("+")
        if i not in s.por: s.erro(r, "corte citado em coisas, poeira ou escuro nao existe"); return 0.0
        return s.por[i]["t0"] + float(x or 0)

    def coisas(s):
        s.ob = {}
        for n, o in s.P.get("coisas", {}).items():
            K = [[s.quando(q["em"]), *q["pos"], q.get("escala", 1.0), q.get("modo", "macio")] for q in o["chaves"]]; s.ob[n] = {"peca": o["peca"], "alt": o.get("altura", .06), "raio": o.get("raio", .03), "chaves": K, "ini": K[0][0], "fim": s.quando(o["ate"]) if "ate" in o else s.fim + 1}
            if "mao" in o: s.ob[n]["mao"] = [s.quando(o["mao"]["em"]), o["mao"]["quem"], o["mao"].get("escala", .03)]
            if "segura" in o: g = o["segura"]; s.ob[n]["segura"] = [s.quando(g["em"]), g["quem"], g["escala"], s.quando(g["ate"]), g.get("lado", "E")]; s.ob[n]["ini"] = min(s.ob[n]["ini"], s.quando(g["em"]))

    # ---------- fala
    def falas(s):
        s.fl = []; rit = s.P.get("falas_por_segundo", 3.0)
        for k in s.cortes:
            for f in lista(k.get("fala")): a = k["t0"] + f.get("em", .12); s.fl.append([a, a + max(.55, len(f["texto"].split()) / rit + .15), f["quem"], f, k])
        for a, b in zip(s.fl, s.fl[1:]):
            if b[0] < a[1] - .05: s.erro(b[4]["id"], f"a fala \"{b[3]['texto']}\" comeca {a[1] - b[0]:.1f} s antes de a anterior acabar: aumente o corte ou encurte a frase")

    # ---------- camera calculada do mapa
    def camera(s, k):
        c = k["cena"]; e = c["mapa"]["eixo"]; tm = (k["t0"] + k["t1"]) / 2
        A, B = (s.lugar(k, q, c["t0"] + .01) for q in e); d = [B[0] - A[0], B[2] - A[2]]; m = math.hypot(*d) or 1; d = [d[0] / m, d[1] / m]; lado = c["mapa"].get("lado", 1) * (-1 if k.get("quebra_eixo") else 1)
        F = lista(k["foco"]); f0 = F[0]; pl = k["plano"]; vista, fov = PLANOS[pl]; el = ALTURAS[k["altura"]]; gente = [q for q in F if (c["i"], q) in s.tr]
        if any(q not in s.ob and q not in gente for q in F): s.erro(k["id"], f"foco em {F}, que nao esta no mapa"); k["cam"] = None; return
        if not gente:                                                         # coisa: o quadro nasce do tamanho dela
            o = s.ob[f0]; esc = o["mao"][2] if "mao" in o and tm >= o["mao"][0] else max(q[4] for q in o["chaves"] if q[0] <= k["t1"]); tam = max(o["alt"] * esc * (1.30 if esc < .5 else 2.5 if k["altura"] == "baixa" and s.lugar(k, f0, tm)[1] - o["alt"] * esc * .45 > 4 else 1.7), o["raio"] * esc * 2 / .5625 * 1.12); vista = max(vista * .5 if pl == "macro" else vista, tam) if pl != "macro" else max(.34, min(tam, 1.2)); el = {"baixa": -13, "olho": 3, "alta": 20}[k["altura"]] if vista > 5 else el
        elif pl == "geral" : el = {"baixa": -11, "olho": 8, "alta": 30}[k["altura"]]; vista = {"baixa": 9.0, "olho": 11.0, "alta": 17.0}[k["altura"]]
        misto = bool(gente) and any(q in s.ob for q in F)
        if misto: vista = max(vista, 1.22 * max(s.lugar(k, q, k["t0"])[1] + s.ob[q]["alt"] * max(c[4] for c in s.ob[q]["chaves"]) * .55 for q in F if q in s.ob))   # pessoa e coisa: cabem as duas, do chao a ponta
        if pl == "close" and k["altura"] == "baixa": vista = 1.3
        vista = k.get("vista", vista); P = [s.lugar(k, q, tm) for q in F]; alvo = [sum(p[j] for p in P) / len(P) for j in range(3)]
        if len(gente) > 1:                                                    # largura do quadro em pe manda
            vista = max(vista, 1.9)
        pede = k.get("ang", 0 if len(F) > 1 or not gente else 55 if f0 == e[0] else -55 if f0 == e[1] else 0); corr = s.P["lugares"][c["lugar"]].get("corredor", 5.0)
        def olha(ang):
            a = math.radians(ang); v = [-d[1] * lado * math.cos(a) + d[0] * math.sin(a), d[0] * lado * math.cos(a) + d[1] * math.sin(a)]; w = vista
            if len(gente) > 1: r = [v[1], -v[0]]; x = [p[0] * r[0] + p[2] * r[1] for p in P]; w = max(vista, (max(x) - min(x) + 1.0) / .5625)
            return v, w, w / (2 * math.tan(math.radians(fov) / 2))
        fora = [s.lugar(k, q, t) for i_, q in s.tr if i_ == c["i"] and q not in F and s.P["elenco"][q]["modelo"] in BLOCOS for t in (k["t0"] + .05, tm, k["t1"] - .05)] if vista < 8 else []; livre = []
        def limpa(v, d):
            """Ninguem de costas entre a lente e quem importa; dois em foco ficam lado a lado na tela, nao um na frente do outro."""
            for p in fora:
                a = [p[0] - alvo[0], p[2] - alvo[2]]; u = a[0] * v[0] + a[1] * v[1]
                if u > .15 and u < d + .5 and abs(a[0] * v[1] - a[1] * v[0]) < .62 + .30 * vista * (1 - min(1, u / d)): return False
            G = [s.lugar(k, q, tm) for q in gente] if len(gente) == 2 and vista < 8 and all(s.P["elenco"][q]["modelo"] in BLOCOS for q in gente) else []
            return not G or abs((G[0][0] - G[1][0]) * v[1] - (G[0][2] - G[1][2]) * v[0]) > .8 * min(1, math.dist((G[0][0], G[0][2]), (G[1][0], G[1][2])) / 1.05)
        ang, cabe = pede, []
        for passo in range(0, 180, 3):
            for sg in ((1, -1) if passo else (1,)):
                x = pede + sg * passo
                v_, _, d_ = olha(x); L_ = s.P["lugares"][c["lugar"]]                 # a lente nao entra em parede nem olha atraves de barraca
                if abs(x) <= 87 and abs(alvo[0] + v_[0] * d_) <= corr and not (vista < 8 and any(ocupado(L_, alvo[0] + v_[0] * d_ * i / 12, alvo[2] + v_[1] * d_ * i / 12, 2) for i in range(3, 14))): cabe.append(x); livre += [x] if limpa(v_, d_) else []
        luz = lambda x: abs((SOL[0] - math.degrees(math.atan2(*olha(x)[0])) + 180) % 360 - 180)
        cabe = livre or cabe
        if not cabe: s.erro(k["id"], "a camera nao cabe no cenario com esse mapa")
        else: ang = next((x for x in cabe if luz(x) >= 25 and abs(x - pede) <= 45), cabe[0])   # luz de lado: volume no rosto e sombra visivel
        if abs(ang - pede) > 40: s.aviso(k["id"], f"camera girou {ang - pede:+.0f} graus para nao entrar na parede")
        v, vista, dist = olha(ang); az = math.degrees(math.atan2(v[0], v[1])); k["cam"] = {"alvo": alvo, "vista": vista, "az": az, "el": el, "fov": fov, "dist": dist, "lado": lado, "ang": ang, "misto": misto}

    def tela(s, k, q, t):
        """x na tela (0 esquerda, 1 direita) e distancia; None = atras da camera."""
        c = k["cam"]; a, e = math.radians(c["az"]), math.radians(c["el"]); w = [math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]; r = [math.cos(a), 0, -math.sin(a)]
        p = s.lugar(k, q, t)
        if not p: return None
        z = c["dist"] - sum((p[j] - c["alvo"][j]) * w[j] for j in range(3))
        return None if z < .2 else (.5 + sum((p[j] - c["alvo"][j]) * r[j] for j in range(3)) / (2 * z * math.tan(math.radians(c["fov"]) / 2) * .5625), z)

    def visiveis(s, k, t):
        o = {}
        for i, q in s.tr:
            if i == k["cena"]["i"] and k["cam"]:
                x = s.tela(k, q, t)
                if x and -.02 < x[0] < 1.02: o[q] = x[0]
        return o

    # ---------- regras
    def conferir(s):
        P = s.P; E = s.erro; W = s.aviso; pro = [q for q, x in P["elenco"].items() if x["papel"] == "protagonista"]
        if not 60 <= s.fim <= 120: E("historia", f"dura {s.fim:.0f} s; a faixa e 60 a 120")
        # 1. uma crise
        if len(palavras(P.get("crise", ""))) < 5: E("historia", "falta a crise unica em uma frase")
        if len(re.findall(r"[.;!?]\s+\w", P.get("crise", ""))) > 1: E("historia", "a crise tem mais de uma situacao; escolha uma")
        at = [c["ato"] for c in P["cenas"]]
        if any(a not in ATOS for a in at) or sorted(at, key=ATOS.index) != at or set(at) != set(ATOS): E("historia", f"os atos precisam ser {ATOS}, nessa ordem; estao {at}")
        tx = [f[3]["texto"] for f in s.fl]
        for f in s.fl:
            if m := re.search(RESUMO, limpo(f[3]["texto"])): E(f[4]["id"], f"cara de resumo: \"{m[0]}\" pula o tempo; mostre acontecendo agora")
        if len({c["lugar"] for c in P["cenas"]}) > 3: E("historia", "mais de 3 lugares: vira passeio, nao crise")
        for c in P["cenas"][1:]:
            if c.get("elo") not in ("mas", "portanto"): E(c["id"], "a cena precisa nascer da anterior: 'elo' e 'mas' ou 'portanto', nunca 'e depois'")
            if not c.get("causa"): E(c["id"], "falta 'causa': o que da cena anterior provocou esta")
        te = [c["tensao"] for c in P["cenas"]]; cl = at.index("climax") if "climax" in at else 0
        if te[cl] != max(te) or te[:cl + 1] != sorted(te[:cl + 1]): E("historia", f"a tensao tem de subir ate o climax; esta {te}")
        u = P["cenas"][cl]["t1"] / s.fim
        if not .60 <= u <= .90: E("historia", f"o climax termina em {u:.0%} do video; o certo e entre 60% e 90%")
        r = P.get("regra", {}); k = s.por.get(r.get("corte"))
        if not k or k["cena"]["ato"] != "inicio": E("historia", "a regra absurda precisa aparecer num corte do 1o ato")
        elif k["t0"] > 15: E("historia", f"a regra so aparece em {k['t0']:.0f} s; ate 15 s")
        pis = lista(P.get("pista"))
        if not pis: E("historia", "falta a pista visual")
        for p in pis:
            a, b = s.por.get(p["planta"]), s.por.get(p["paga"])
            if not a or not b: E("pista", "corte de plantar ou pagar nao existe"); continue
            if a["t0"] > s.fim * .40: E("pista", f"plantada tarde ({a['t0'] / s.fim:.0%})")
            if b["t0"] < s.fim * 2 / 3: E("pista", f"paga cedo ({b['t0'] / s.fim:.0%}); so no terco final")
            for q in (a, b):
                if p["objeto"] not in lista(q.get("mostra")) + lista(q["foco"]): E(q["id"], f"a pista '{p['objeto']}' nao aparece no corte")
            if not p.get("sentido"): E("pista", "diga em 'sentido' o que ela passa a significar no final")
        ec = P.get("eco", {})
        if ec.get("modo") not in ("responde", "inverte") or ec.get("fecha") != s.cortes[-1]["id"]: E("eco", "o eco responde ou inverte a promessa e acontece no ULTIMO corte")
        else:
            ab, fe = s.por.get(ec.get("abre")), s.cortes[-1]
            if not ab or ab["t0"] > 15: E("eco", "a promessa precisa estar nos primeiros 15 s")
            else:
                f = lambda k: set(w for x in lista(k.get("fala")) for w in palavras(x["texto"]) if len(w) > 2); g = lambda k: set(lista(k.get("mostra")) + lista(k["foco"])) - set(P["elenco"])
                if len(f(ab) & f(fe)) < 2 and not g(ab) & g(fe): E("eco", "a ultima fala ou imagem nao repete nada da promessa: o publico nao vai ligar uma a outra")
        # 2. elenco
        if len(pro) != 1: E("elenco", "um protagonista, so um")
        sec = [q for q, x in P["elenco"].items() if x["papel"] == "secundario"]; bons = 0
        for q in sec:
            x = P["elenco"][q]; fa = [f for f in s.fl if f[2] == q]
            if not x.get("nome") or not x.get("funcao"): E(q, "personagem secundario sem nome ou sem funcao")
            if fa and x.get("nome") and x.get("funcao") and any(len(f[3]["texto"].split()) <= 8 for f in fa): bons += 1
            if x.get("nome") and not any(limpo(x["nome"]) in limpo(y) for y in tx): W(q, f"ninguem diz o nome \"{x['nome']}\" em voz alta")
        if not bons: E("elenco", "precisa de um secundario com nome, funcao e fala curta (ate 8 palavras)")
        for k in s.cortes:
            for q, a in k.get("atores", {}).items():
                if "troca_roupa" in a or "veste" in a: E(k["id"], f"{s.nome(q)} mudaria de visual; o visual e fixo")
                if a.get("faz") and a["faz"] not in s.G: E(k["id"], f"gesto \"{a['faz']}\" nao existe")
                if a.get("toca"):
                    u = a["toca"]; x, y = s.lugar(k, q, k["t0"] + u.get("em", 0)), s.lugar(k, u["quem"], k["t0"] + u.get("em", 0)) if u.get("quem") in P["elenco"] or u.get("quem") in s.ob else None
                    if not y: E(k["id"], f"{s.nome(q)} toca em {u.get('quem')}, que nao existe na cena")
                    elif u["quem"] in P["elenco"] and math.dist((x[0], x[2]), (y[0], y[2])) > (.95 if u.get("onde", "palma") == "palma" else 1.45): E(k["id"], f"{s.nome(q)} nao alcanca {s.nome(u['quem'])}: chegue mais perto")
                if a.get("sente") and a["sente"] not in s.C: E(k["id"], f"cara \"{a['sente']}\" nao existe")
        if pro and P["elenco"][pro[0]]["modelo"] not in ("TEL", "BASE"): W("elenco", "o protagonista do perfil e o BASE (V1.5) ou o Tel (antes dela)")
        # 3 e 4. mapa e camera
        for c in P["cenas"]:
            for q in c["mapa"]["eixo"]:
                if q not in c["mapa"]["pos"] and q not in s.ob: E(c["id"], f"eixo com {q}, que nao esta no mapa")
            Q = [q for q in P["elenco"] if (c["i"], q) in s.tr]; tq = {frozenset((q, a["toca"]["quem"])) for k in c["cortes"] for q, a in k.get("atores", {}).items() if "toca" in a}; L = P["lugares"][c["lugar"]]; k0 = c["cortes"][0]; perto, bate = {}, {}
            for n in range(int((c["t1"] - c["t0"]) * 5)):
                t = c["t0"] + n / 5; pp = {q: s.lugar(k0, q, t) for q in Q}
                for i, q in enumerate(Q):
                    if ocupado(L, pp[q][0], pp[q][2]): bate.setdefault(q, t)
                    for r in Q[i + 1:]:
                        if P["elenco"][q]["modelo"] in BLOCOS and P["elenco"][r]["modelo"] in BLOCOS and math.dist((pp[q][0], pp[q][2]), (pp[r][0], pp[r][2])) < (.78 if frozenset((q, r)) in tq else 1.35): perto.setdefault((q, r), t)
            for (q, r), t in perto.items(): E(c["id"], f"{s.nome(q)} e {s.nome(r)} ficam perto demais em {t:.1f} s: os bracos se atravessam (minimo 1,35 m; com toque, 0,78 m)")
            for q, t in bate.items(): E(c["id"], f"{s.nome(q)} atravessa um objeto do cenario em {t:.1f} s; mude o caminho")
            if not c["mapa"].get("ameaca"): E(c["id"], "o mapa precisa dizer onde esta a ameaca ou objeto")
        for k, n in zip(s.cortes, s.cortes[1:] + [None]):
            i = k["id"]
            if not k["cam"]: continue
            if k["funcao"] not in FUNCOES: E(i, f"funcao \"{k['funcao']}\" nao e uma das quatro")
            if k.get("move", "parado") not in MOVES: E(i, f"movimento \"{k['move']}\" nao existe")
            if k["dur"] > 4.2: E(i, f"corte de {k['dur']} s; maximo 4,2")
            if k["dur"] < .8: E(i, "corte de menos de 0,8 s nao da tempo de ler")
            if not k.get("beat"): E(i, "falta o beat")
            if not k.get("reacao"): E(i, "falta a reacao fisica")
            mexe = k.get("move", "parado") != "parado" or any("faz" in a or "vai" in a for a in k.get("atores", {}).values())
            if k["dur"] > 2.2 and k.get("fala") and not mexe: E(i, "personagem parado falando: de um gesto, um deslocamento ou um movimento de camera")
            if k.get("quebra_eixo") and len(palavras(str(k["quebra_eixo"]))) < 4: E(i, "quebra de eixo sem motivo dramatico escrito")
            if k["funcao"] == "revelar escala" and not (k["plano"] in ("geral", "macro") or k["cam"]["vista"] > 5): E(i, "revelar escala pede plano geral ou macro")
            if k["funcao"] == "mostrar reacao" and k["plano"] == "geral": E(i, "reacao em plano geral nao se le")
            for f in lista(k.get("fala")):
                if not f.get("intencao"): E(i, "fala sem intencao")
                if f["quem"] not in P["elenco"] and f["quem"] != "NARRADOR": E(i, f"{f['quem']} fala mas nao esta no elenco")
            so = k.get("som", {})
            if not so.get("ganchos") and so.get("trilha", "segue") == "segue" and not so.get("silencio"): E(i, "falta o gancho sonoro (som, queda de trilha ou silencio)")
            for q in so.get("ganchos", []):
                if q[1] not in s.S: E(i, f"som \"{q[1]}\" nao existe")
                if not -.3 <= q[0] <= k["dur"]: E(i, f"som \"{q[1]}\" cai fora do corte")
            if so.get("trilha", "segue") not in TRILHA: E(i, f"trilha \"{so['trilha']}\" nao existe")
            li = k.get("liga") or {}
            if li.get("tipo") not in LIGAS or not li.get("texto"): E(i, "falta a ligacao com o proximo corte")
            elif n: s.ligacao(k, n, li["tipo"])
            elif li["tipo"] != "eco": E(i, "o ultimo corte fecha em 'eco'")
            fr = abs((SOL[0] - k["cam"]["az"] + 180) % 360 - 180)
            if fr < 18: W(i, f"luz quase de frente ({fr:.0f} graus): imagem chapada, sombra escondida atras da pessoa")
            if n and n["cena"] is k["cena"] and n["cam"]:
                if k["plano"] == n["plano"] and k["altura"] == n["altura"] and k["foco"] == n["foco"]: E(n["id"], "mesmo enquadramento do corte anterior: parece defeito, nao corte")
                a, b = s.visiveis(k, k["t1"] - .04), s.visiveis(n, n["t0"] + .04); q = [x for x in a if x in b]
                for x in range(len(q)):
                    for y in q[x + 1:]:
                        if (a[q[x]] - a[y]) * (b[q[x]] - b[y]) < 0 and abs(b[q[x]] - b[y]) > .08 and abs(a[q[x]] - a[y]) > .08 and not (n.get("quebra_eixo") or k.get("quebra_eixo")): E(n["id"], f"{s.nome(q[x])} e {s.nome(y)} trocam de lado na tela")
        if any(x["modelo"] in BLOCOS for x in P["elenco"].values()) and s.fim / len(s.cortes) > 1.8: W("ritmo", f"cortes de {s.fim / len(s.cortes):.1f} s em media; nas referencias a media e 1,1 a 1,4 s")
        for i in range(len(s.cortes) - 2):
            if len({k["plano"] for k in s.cortes[i:i + 3]}) == 1: E(s.cortes[i + 2]["id"], f"tres cortes seguidos em {s.cortes[i]['plano']}: alterne a escala")
        cont = lambda f: sum(map(f, s.cortes)); ext = {"macro (textura)": cont(lambda k: k["plano"] == "macro"), "de baixo para cima": cont(lambda k: k["altura"] == "baixa"), "geral com sombra no chao": cont(lambda k: k["plano"] == "geral" and k["altura"] != "baixa")}
        for q, v in ext.items():
            if v < 2: E("camera", f"so {v} corte(s) de {q}; minimo 2")
        for c in P["cenas"]:
            if c.get("musica") and c["musica"] not in s.M: E(c["id"], f"musica \"{c['musica']}\" fora do acervo aprovado")
        return s.erros, s.avisos

    def ligacao(s, k, n, tipo):
        """A ligacao prometida acontece mesmo?"""
        E = lambda m: s.erro(k["id"], f"ligacao por {tipo}: {m}"); prox = set(lista(n["foco"]) + lista(n.get("mostra")))
        if tipo == "olhar" and not {a.get("olha") for a in k.get("atores", {}).values()} & (prox | ({"ceu"} if any(q in s.ob for q in prox) else set())): E("ninguem olha para o que aparece a seguir")
        if tipo == "acao" and not set(k.get("atores", {})) & set(n.get("atores", {})): E("quem comeca o gesto nao continua no proximo")
        if tipo == "objeto" and not set(lista(k.get("mostra")) + lista(k["foco"])) & prox: E("o objeto nao esta nos dois cortes")
        if tipo == "som" and not any(q[0] > k["dur"] - .8 for q in k.get("som", {}).get("ganchos", [])) and not any(q[0] < .1 for q in n.get("som", {}).get("ganchos", [])): E("nenhum som nos ultimos 0,8 s nem na virada")
        if tipo == "impacto" and not (n.get("golpe") is not None and n["golpe"] < 1.2 or k.get("golpe") is not None): E("falta 'golpe' em um dos dois cortes")
        if tipo == "escala" and abs(ESCALA.index(k["plano"]) - ESCALA.index(n["plano"])) < 2: E("os dois planos tem quase o mesmo tamanho")
        if tipo == "resposta" and not (n.get("fala") or n["funcao"] in ("mostrar reacao", "quebrar expectativa")): E("o proximo corte nao responde")

    # ---------- fichas
    def mapa_txt(s, k):
        t = k["t0"] + .05; v = s.visiveis(k, t); lado = lambda x: "esquerda" if x < .40 else "direita" if x > .60 else "centro"; o = []
        if v: o.append("na tela: " + ", ".join(f"{s.nome(q)} a {lado(x)}".replace("a centro", "no centro") for q, x in sorted(v.items(), key=lambda z: z[1])))
        ol = s.olhares(k); o += [f"olhar: " + ", ".join(f"{s.nome(q)} -> {s.nome(z)}" for q, z in ol.items() if q in v)] if any(q in v for q in ol) else []
        o.append("ameaca: " + k["cena"]["mapa"]["ameaca"]); g = math.radians(SOL[0] - k["cam"]["az"]); o.append(f"luz: vem da {'direita' if math.sin(g) > 0 else 'esquerda'}, {'por tras' if math.cos(g) < 0 else 'pela frente'}; sombra cai para a {'esquerda' if math.sin(g) > 0 else 'direita'}"); return "; ".join(o)

    def olhares(s, k):
        o = {}
        for c in s.cortes:
            if c["cena"] is k["cena"] and c["n"] <= k["n"]: o.update({q: a["olha"] for q, a in c.get("atores", {}).items() if a.get("olha")})
        return o

    def fichas(s):
        P = s.P; o = [f"# {P['titulo']}", "", f"**Crise:** {P['crise']}  ", f"**Regra absurda:** {P['regra']['frase']}  "] + [f"**Pista:** {p['objeto']}: plantada em {p['planta']}, paga em {p['paga']}. {p['sentido']}  " for p in lista(P["pista"])] + [f"**Eco ({P['eco']['modo']}):** {P['eco']['promessa']} -> {P['eco']['fecho']}  ", f"**Duracao:** {s.fim:.0f} s, {len(s.cortes)} cortes", ""]
        o += ["**Elenco:** " + "; ".join(f"{x['nome']} ({x.get('funcao', 'protagonista')})" for x in P["elenco"].values()), ""]
        for c in P["cenas"]:
            o += [f"## {c['id']}. {c['titulo']} ({c['ato']}, tensao {c['tensao']}/10)", f"_{c['elo'].upper()}: {c['causa']}_\n" if c.get("elo") else ""]
            for k in c["cortes"]:
                f = lista(k.get("fala")); so = k.get("som", {}); a = f"{k['plano']}, {({'baixa': 'camera baixa olhando para cima', 'olho': 'altura dos olhos', 'alta': 'camera alta'})[k['altura']]}, {k.get('move', 'parado')}" + (f"; QUEBRA DE EIXO: {k['quebra_eixo']}" if k.get("quebra_eixo") else "")
                som = " + ".join([q[1].replace("_", " ") for q in so.get("ganchos", [])] + ([f"trilha {so['trilha']}"] if so.get("trilha", "segue") != "segue" else []) + (["silencio"] if so.get("silencio") else []))
                o += [f"### Corte {k['id']} ({k['t0']:.1f} a {k['t1']:.1f} s)", f"- **Beat/Funcao:** {k['beat']} | {k['funcao']}", f"- **Mapa Espacial:** {s.mapa_txt(k)}", f"- **Enquadramento & Movimento:** {a}; foco em {', '.join(s.nome(q) for q in lista(k['foco']))}", f"- **Acao/Reacao:** {k['reacao']}",
                      "- **Fala/Audio:** " + " ".join(f"{s.nome(x['quem'])}: \"{x['texto']}\" (intencao: {x['intencao']})." for x in f) + (" " if f else "") + f"Gancho: {som}", f"- **Ligacao com o Proximo Corte:** {k['liga']['tipo']}: {k['liga']['texto']}", ""]
        return "\n".join(o)

    # ---------- cena e som para o motor
    def gerar(s):
        at = {}
        for (i, q), L in s.tr.items():
            c = s.P["cenas"][i]; x = s.P["elenco"][q]; z = lambda t: round(t - c["t0"], 3); faz, sen, olh, vir, pul = [[0, "solto"]], [[0, "calmo"]], [[0, None]], [], []; preso = []; anda = [(a[0], b[0]) for a, b in zip(L, L[1:]) if math.dist(a[1], b[1]) > .05]; alvos = []
            for k in c["cortes"]:
                a = k.get("atores", {}).get(q, {}); t = k["t0"] + a.get("em", 0)
                corte = lambda: .02 if t - k["t0"] < .02 and k["n"] else None      # mudou junto com o corte: ja entra na pose nova
                if a.get("faz"): faz.append([z(t), a["faz"], a.get("dur", .24)]) if z(t) > 0 else faz.__setitem__(0, [0, a["faz"]])
                if a.get("sente"): sen.append([z(t), a["sente"], .12]) if z(t) > 0 else sen.__setitem__(0, [0, a["sente"]])
                if a.get("olha"): olh.append([z(t), a["olha"], .16]) if z(t) > 0 else olh.__setitem__(0, [0, a["olha"]]); alvos.append([t, a["olha"], k])
                if a.get("pula"): pul.append([z(t), .30, a["pula"]])
            for f in s.fl:
                if f[2] == q and f[4]["cena"] is c:
                    e = [y for y in sen if y[0] <= z(f[0]) + .01][-1][1]; dep = [y for y in sen if z(f[0]) < y[0] < z(f[1])]; sen.append([z(f[0]), "fala_" + e, .08])
                    for y in dep: y[1] = "fala_" + y[1]
                    sen.append([z(f[1]), (dep[-1][1] if dep else e).removeprefix("fala_"), .15])
            sen.sort(key=lambda y: y[0])
            for k in c["cortes"]:                                               # corte no rosto de alguem de costas: ele olha por cima do ombro, nunca mostra a nuca
                if lista(k["foco"]) != [q] or k["plano"] not in ("close", "medio") or k.get("detalhe"): continue
                y = [y for y in alvos if y[0] <= k["t1"] - .1 and y[1] not in ("ceu", "chao", "lente")]; a = s.lugar(k, q, k["t0"]); b = s.lugar(k, y[-1][1], k["t0"]) if y else None; g = math.atan2(b[0] - a[0], b[2] - a[2]) if b and math.dist((a[0], a[2]), (b[0], b[2])) > .3 else 0.0; caz = math.radians(k["cam"]["az"]); dif = (g - caz + math.pi) % (2 * math.pi) - math.pi
                if abs(dif) > math.radians(58) and not any(p < k["t1"] and f > k["t0"] for p, f in anda): preso.append((k["t0"], k["t1"], caz + math.copysign(math.radians(4), dif)))
            marc = sorted({t for t, *_ in alvos} | {b for _, b in anda} | {c["t0"]})
            for t in marc:
                y = [y for y in alvos if y[0] <= t + .001]
                if not y or y[-1][1] in ("ceu", "chao", "lente"): y = [w for w in y if w[1] not in ("ceu", "chao", "lente")]
                if not y: continue
                a, b = s.lugar(y[-1][2], q, t), s.lugar(y[-1][2], y[-1][1], t)
                if b and math.dist((a[0], a[2]), (b[0], b[2])) > .3: fimv = min([p for p, _ in anda if p > t] + [999]); vir.append([z(t), round(math.atan2(b[0] - a[0], b[2] - a[2]), 3), z(fimv)] if fimv < 999 else [z(t), round(math.atan2(b[0] - a[0], b[2] - a[2]), 3)])
            for a, b, g in preso: vir.append([max(0, z(a) - .10), round(g, 3), z(b)])   # vale so dentro do corte
            at[f"{q}@{i}"] = {"modelo": x["modelo"], "escala": x.get("escala", 1.0), "cena": i, "caminho": [[z(t), p] for t, p in L], "faz": faz, "sente": sen, "olha": olh, "vira": vir, "pula": pul}
            tc = [(k, w, a["toca"]) for k in c["cortes"] for w, a in k.get("atores", {}).items() if "toca" in a]
            at[f"{q}@{i}"]["toca"] = [[z(k["t0"] + u.get("em", 0)), z(k["t0"] + u.get("em", 0) + u.get("dur", .16)), u.get("mao", "D") if w == q else "E" if u.get("mao", "D") == "D" else "D", u["quem"] if w == q else w, u.get("onde", "palma")] for k, w, u in tc if w == q or u["quem"] == q and u.get("onde", "palma") == "palma"]
        cor = [{"t0": k["t0"], "t1": k["t1"], "cena": k["cena"]["i"], "foco": lista(k["foco"]), "plano": k["plano"], "altura": k["altura"], "misto": k["cam"]["misto"], "move": k.get("move", "parado"), "golpe": k.get("golpe"), "forca": k.get("forca", .12), "detalhe": k.get("detalhe"), **{q: k["cam"][q] for q in ("vista", "az", "el", "fov")}} for k in s.cortes]
        cs = [{"t0": c["t0"], "t1": c["t1"], "povo": c.get("povo", "andar"), "lugar": c["lugar"]} for c in s.P["cenas"]]
        ef = {"poeira": [[s.quando(q["em"]), *q["pos"], q.get("r", 5)] for q in s.P.get("poeira", [])], "escuro": [[s.quando(a), b] for a, b in s.P.get("escuro", [])]}
        niv, mus, sons = [[0, 1]], [], []
        for k in s.cortes:
            v = TRILHA[k.get("som", {}).get("trilha", "segue")]; sons += [[round(k["t0"] + q[0], 3), q[1], q[2], *q[3:]] for q in k.get("som", {}).get("ganchos", [])]
            if v is not None: niv += [[round(k["t0"], 3), niv[-1][1]], [round(k["t0"] + .12, 3), v]]
        for c in s.P["cenas"]:
            if c.get("musica"): mus.append([c["t0"], c["t1"], c["musica"], .16])
        return {"fim": s.fim, "atores": at, "cortes": cor, "cenas": cs, "lugares": s.P.get("lugares", {}), "coisas": s.ob, **ef}, {"passos": .16, "ambiente": [["amb_fundo", .035]], "musica": mus, "nivel": niv + [[s.fim, niv[-1][1]]], "sons": sorted(sons)}


# ---------- conferencia no desenho pronto
def lados(pl, R):
    """Usa as posicoes medidas na tela, nao as do papel."""
    por = {round(r["t"] * FPS): {g["quem"].split("@")[0]: g for g in r["gente"]} for r in R}; T = sorted(por); o = []
    for a, b in zip(pl.cortes, pl.cortes[1:]):
        if a["cena"] is not b["cena"] or a.get("quebra_eixo") or b.get("quebra_eixo"): continue
        c = round(b["t0"] * FPS); x = [t for t in T if t < c]; y = [t for t in T if t >= c]
        if not x or not y: continue
        A, B = por[x[-1]], por[y[0]]; q = [k for k in A if k in B and all(-.02 < v[k]["x"] < 1.02 for v in (A, B))]
        for i in range(len(q)):
            for k in q[i + 1:]:
                da, db = A[q[i]]["x"] - A[k]["x"], B[q[i]]["x"] - B[k]["x"]
                if da * db < 0 and min(abs(da), abs(db)) > .08: o.append((b["id"], f"{pl.nome(q[i])} e {pl.nome(k)} trocaram de lado"))
    return o


def legendas(pl, R):
    """Blocos de ate 4 palavras, na primeira altura que nao cobre o rosto de quem importa."""
    o = []
    for a, b, _, f, k in pl.fl:
        w = f["texto"].split(); n = max(1, math.ceil(len(w) / 4)); G = [w[len(w) * i // n:len(w) * (i + 1) // n] for i in range(n)]; t = a
        for g in G:
            d = (b - a) * len(g) / len(w); cab = [(x["y"] - x["tam"] * .42, x["y"] + x["tam"] * .55) for r in R if t - .05 <= r["t"] <= t + d + .05 for x in r["gente"] if -.05 < x["x"] < 1.05 and 0 < x["y"] < 1 and (x["foco"] or x["tam"] > .12)]
            custo = lambda h: sum(max(0, min(q, h + .05) - max(p, h - .05)) for p, q in cab); h = min((.70, .78, .62, .15, .54), key=lambda h: (round(custo(h), 3), abs(h - .70))); g = [x.upper() for x in g]; j = max(range(len(g)), key=lambda i: len(g[i])); g[j] = f"*{g[j]}*"; o.append([round(t, 2), round(t + d, 2), " ".join(g) if len(" ".join(g)) < 15 else " ".join(g[:(len(g) + 1) // 2]) + "|" + " ".join(g[(len(g) + 1) // 2:]), h, custo(h) > .02]); t += d
    return o


if __name__ == "__main__":
    op, arq, *res = sys.argv[1:]; pl = Plano(json.load(open(arq)))
    if op == "tela":
        R = json.load(open(res[0])); L = lados(pl, R); print("eixo no desenho:", "ok" if not L else L)
        if len(res) > 1:
            sys.path.insert(0, BASE + "/producao"); import horror; w, h = map(int, res[2].split("x")); G = legendas(pl, R); horror.ass({"legendas": [g[:4] for g in G]}, w, h, res[1]); print("legendas:", len(G), "| sobre rosto:", [g[0] for g in G if g[4]])
        sys.exit(bool(L))
    er, av = pl.conferir()
    for o, m in er: print(f"ERRO  [{o}] {m}")
    for o, m in av: print(f"aviso [{o}] {m}")
    print(f"{pl.P['titulo']}: {pl.fim:.1f} s, {len(pl.cortes)} cortes, {len(er)} erros, {len(av)} avisos")
    if op == "fichas": open(res[0], "w").write(pl.fichas())
    if op == "gerar" and not er:
        c, m = pl.gerar(); os.makedirs(res[0], exist_ok=True); json.dump(c, open(res[0] + "/cena.json", "w")); json.dump(m, open(res[0] + "/som.json", "w"), indent=0)
    sys.exit(bool(er))
