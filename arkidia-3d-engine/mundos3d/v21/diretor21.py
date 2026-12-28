"""diretor21.py: pecas prontas do WORLDS 3D V2.1. Tudo devolve pedacos do MESMO arquivo de cenas da V2.0: da para usar, ajustar no olho ou escrever na mao.
    from diretor21 import *;  F = Filme(dur); F.plano(0, "mercado", camera("aparicao", [0, 4, 8]), {"beto": atua("BETO", 0, 2, "ver_gigante", foco=True)}, nivel="A")
Camera, atuacao, ambiente e gancho sao pontos de partida: plano de nivel A pede ajuste no quadro."""
import json, math, random, zlib

# ---------- CAMERAS: 12 intencoes. vista = metros visiveis de cima a baixo
CAMERAS = {
    "revelacao":   dict(nome="REVELA", vista=3.0, ate=15.0, el=3, el2=20, lente=35, lente2=24),
    "habitantes":  dict(nome="EMPURRA", vista=17.0, ate=15.2, az=180, el=-6, lente=24),
    "atras":       dict(nome="SEGUE", vista=4.2, az=176, el=8, lente=35),
    "aparicao":    dict(nome="BAIXO_PRA_CIMA", vista=8.0, az=176, el=-10, lente=24, sobe_alvo=3.4),
    "reacao":      dict(nome="EMPURRA", vista=1.55, ate=1.12, az=-8, el=2, lente=70),
    "detalhe":     dict(nome="EMPURRA", vista=.85, ate=.62, az=14, el=8, lente=70),
    "contra":      dict(nome="EMPURRA", vista=3.4, ate=3.0, az=12, el=-15, lente=24),
    "perseguicao": dict(nome="SEGUE", vista=4.6, az=8, el=-2, lente=24),
    "dialogo":     dict(nome="ORBITA", vista=2.3, el=3, lente=50, volta=9),
    "emocao":      dict(nome="EMPURRA", vista=2.1, ate=1.25, az=22, el=1, lente=70),
    "impacto":     dict(nome="PUXA", vista=1.7, ate=3.2, az=6, el=-4, lente=24, rapido=.35),
    "passagem":    dict(nome="RASTEIRA", vista=3.2, el=4, lente=35, anda=2.4)}
FOCO = {"revelacao": .6, "habitantes": .7, "aparicao": .7, "reacao": 1.5, "detalhe": 1.8, "emocao": 1.7, "dialogo": 1.4}      # desfoque
ACAO = {"entra_no_mundo": "revelacao", "explora": "atras", "anda": "passagem", "corre": "perseguicao", "foge": "perseguicao", "fala": "dialogo", "conversa": "dialogo", "ouve": "reacao", "assusta": "reacao", "descobre": "emocao", "abraca": "emocao",
        "chora": "emocao", "segura": "detalhe", "mostra_objeto": "detalhe", "gigante_chega": "aparicao", "olha_gigante": "habitantes", "enfrenta": "contra", "cai": "impacto", "bate": "impacto", "muda_de_lugar": "passagem"}


def camera(intencao, alvo, lado=1, impacto=None, **k):
    """lado = -1 espelha. impacto = segundo do golpe. Qualquer chave da camera pode ser trocada."""
    q = dict(CAMERAS[intencao]); q.update(k); q["alvo"] = alvo
    if lado < 0 and "az" not in k: q["az"] = -q.get("az", 0)
    if "az" in q: q.setdefault("az2", q["az"] + 4 * lado)
    if impacto is not None: q["impacto"] = [[impacto, .9, .90]]
    q["_i"] = intencao; return q


def camera_da_acao(acao, alvo, antes=None, **k):
    """Escolhe pela acao e nunca repete a do plano anterior: mesma intencao vira espelhada e mais aberta."""
    i = ACAO.get(acao, "contra"); lado = 1
    if antes and antes.get("_i") == i: lado = -1 if antes.get("az", 0) >= 0 else 1; z = 1.35 if antes["vista"] <= CAMERAS[i]["vista"] else .8; k.setdefault("vista", round(CAMERAS[i]["vista"] * z, 2)); "ate" in CAMERAS[i] and k.setdefault("ate", round(CAMERAS[i]["ate"] * z, 2))
    return camera(i, alvo, lado, **k)


# ---------- ATUACAO: antecipa, age, assenta. Tempos em segundos do plano; jeito e semente mudam ritmo e intensidade para ninguem se mexer igual
JEITO = {"neutro": 1.0, "agitado": .72, "lento": 1.35, "valente": .9, "timido": 1.15}
ATOS = {
    "conversar":   dict(faz=[[0, "peito"], [.7, "nada_nos", .25], [1.5, "aponta", .2]], sente=[[0, "calmo"]]),
    "contar_segredo": dict(faz=[[0, "solto"], [.25, "cochicha", .25]], sente=[[0, "desconfia"], [.5, "calmo", .1]]),
    "apontar":     dict(faz=[[0, "solto"], [.22, "aponta", .18]], sente=[[0, "surpreso"]]),
    "surpresa":    dict(faz=[[0, "solto"], [.28, "espanto", .10], [.55, "maoscabeca12", .16]], sente=[[0, "calmo"], [.24, "susto", .04]]),
    "medo":        dict(faz=[[0, "solto"], [.25, "protege", .15], [1.1, "medo", .15]], sente=[[0, "surpreso"], [.22, "medo", .08]]),
    "ver_gigante": dict(faz=[[0, "olha_cima"], [.40, "aponta", .16], [1.05, "protege", .18]], sente=[[0, "surpreso"], [.6, "susto", .08]]),
    "alivio":      dict(faz=[[0, "maoscabeca12"], [.5, "mao_peito", .3]], sente=[[0, "medo"], [.55, "feliz", .3]]),
    "vergonha":    dict(faz=[[0, "solto"], [.3, "vergonha", .2], [1.0, "coca", .2]], sente=[[0, "amarelo"]]),
    "desafiar":    dict(faz=[[0, "que_isso"], [.5, "dedo_nao", .18]], sente=[[0, "indignado"], [.5, "bravo", .1]]),
    "negar":       dict(faz=[[0, "solto"], [.2, "dedo_nao", .18]], sente=[[0, "desconfia"]]),
    "festejar":    dict(faz=[[0, "comemorar_leve"], [.5, "comemorar", .15]], sente=[[0, "gargalhada"]], pula=[[.12, .42, .34], [.78, .4, .28]]),
    "triste":      dict(faz=[[0, "solto"], [.4, "mao_peito", .35]], sente=[[0, "triste"]]),
    "pensar":      dict(faz=[[0, "pensa"]], sente=[[0, "pensando"]]),
    "empurrar":    dict(faz=[[0, "solto"], [.25, "empurra", .2]], sente=[[0, "forca"]]),
    "sentar":      dict(faz=[[0, "sentado_chao"]], sente=[[0, "triste"]])}


def _ritmo(L, k, d): return [[round(max(0, q[0] * k + (d if i else 0)), 3), *q[1:]] for i, q in enumerate(L)]


def atua(quem, x, z, ato, giro=0, t=0.0, jeito="neutro", semente=None, **k):
    """Uma pessoa fazendo um ato da biblioteca a partir de t. Chaves extras (olha, data, foco, esc...) passam direto."""
    r = random.Random(semente if semente is not None else zlib.crc32(f"{quem}{x}{z}".encode())); v = JEITO[jeito] * r.uniform(.92, 1.10); A = ATOS[ato]; g = {"q": quem, "em": [x, z], "giro": giro}
    for c in ("faz", "sente"): g[c] = _ritmo(A[c], v, t + r.uniform(0, .08))
    if "pula" in A: g["pula"] = [[round(t + a * v, 3), b, h] for a, b, h in A["pula"]]
    g.update(k); return g


def anda(quem, pontos, vel=1.3, t=0.0, faz="solto", sente="calmo", **k):
    """Caminha (ate 1.8 m/s) ou corre pelos pontos [[x,z],...]; acelera na saida e freia na chegada. A passada e os pes no chao sao do motor."""
    em = [[round(t, 3), *pontos[0]]]; s = t; n = len(pontos) - 1
    for i, (a, b) in enumerate(zip(pontos, pontos[1:])): s += max(.25, math.dist(a, b) / vel); m = "liso" if n == 1 else "sai" if i == 0 else "chega" if i == n - 1 else "reto"; em.append([round(s, 3), *b] + ([] if m == "liso" else [m]))
    return dict({"q": quem, "em": em, "faz": faz, "sente": sente}, **k)


corre = lambda quem, pontos, vel=3.4, **k: anda(quem, pontos, vel, **dict({"sente": "grito"}, **k))
salta = lambda t=.2, tempo=.45, alto=.4: [[t, tempo, alto]]


def cai(quem, de, para, t=0.0, tempo=.55, levanta=None, **k):
    """Corpo solto de [x,y,z] ate [x,z]: gira, bate, quica e assenta. levanta = segundo em que se poe de pe."""
    x, z = para; g = {"q": quem, "em": [x, z], "giro": 0, "faz": [[0, "espanto"]], "sente": [[0, "grito"], [t + tempo, "vergonha", .1]]}; f = t + tempo
    L = [[t, *de, 0, 30, 40], [f, x, .52, z, 10, -62, 6], [f + .10, x, .72, z + .05, 12, -52, 2], [f + .22, x, .50, z + .08, 12, -70, 0], [f + 9, x, .50, z + .08, 12, -70, 0]]
    if levanta is not None: L = L[:4] + [[levanta, x, .50, z + .08, 12, -70, 0], [levanta + .28, x, .66, z + .04, 6, 26, 0], [levanta + .55, x, .882, z, 0, 0, 0]]; g["livre_ate"] = levanta + .55; g["faz"] += [[levanta, "poupa", .2], [levanta + .6, "ajeita", .25]]
    g["livre"] = L; g.update(k); return g


abraco = lambda a, b, t=.75, ate=99.0, forca=1.0: {"tipo": "abraco", "a": a, "b": b, "t": t, "ate": ate, "forca": forca}
carrega = lambda peca, t=None, de=None, ate=None, para=None, peso=.4, esc=1.0: {k: v for k, v in dict(peca=peca, t=t if t is not None else -9.0, de=de, ate=ate, para=para, peso=peso, esc=esc).items() if v is not None}
golpe = lambda t, dx, dz, forca=1.0: [[t, dx, dz, forca]]
encosta = lambda lado, ponto, t0=-1, t1=99: [t0, t1, lado, ponto]                 # ponto: [x,y,z], {"quem","osso","de"} ou {"move","de"}
DE_MAOS = 1.28                                                                    # metros entre os dois: mais perto, as mangas se atravessam
de_maos_dadas = lambda quem, lado="D": [encosta(lado, {"quem": quem, "osso": "mao" + ("E" if lado == "D" else "D"), "de": [0, -.05, 0]})]


def puxa_ou_empurra(objeto, face, t0=.2, t1=99, larg=.45, alt=.95):
    """As duas maos presas na face de um objeto de `move` (face = z local da face). O objeto anda, a mao vai junto."""
    return [encosta(l, {"move": objeto, "de": [s * larg / 2, alt, face]}, t0 + i * .05, t1) for i, (l, s) in enumerate((("E", 1), ("D", -1)))]


# ---------- AMBIENTES: luz e clima por cima de qualquer mundo; cor propria do universo entra em `troca`
AMBIENTES = {
    "interno":   dict(luz=dict(giro=-28, altura=47, luz="FFDDB0", forca=2.1, amb="8C8AD8", ambf=.64, expo=1.0, sat=1.10, cont=1.05, contra=.5, frente=.34), desfoque=1.3),
    "externo":   dict(luz=dict(giro=-40, altura=46, luz="FFEBC4", forca=2.8, amb="8FB4F4", ambf=.62, expo=1.0, sat=1.12, cont=1.05, contra=.5, frente=.28), desfoque=1.0),
    "miniatura": dict(luz=dict(giro=-34, altura=52, luz="FFE6BC", forca=2.4, amb="9AB0F0", ambf=.66, expo=1.0, sat=1.16, cont=1.05, contra=.6, frente=.32), desfoque=1.9, faixa=.7),
    "gigante":   dict(luz=dict(giro=-20, altura=34, luz="FFDCA4", forca=2.9, amb="6E78D0", ambf=.54, expo=1.0, sat=1.12, cont=1.08, contra=.9, frente=.26), desfoque=.8),
    "noturno":   dict(luz=dict(giro=24, altura=50, luz="B4B4FF", forca=1.8, amb="6A66CC", ambf=.84, expo=1.04, sat=1.14, cont=1.06, contra=1.0, frente=.9), desfoque=1.4),
    "frio":      dict(luz=dict(giro=-36, altura=40, luz="FFF1E0", forca=2.0, amb="9CB0F0", ambf=.66, expo=1.0, sat=1.12, cont=1.07, contra=.7, frente=.28), desfoque=1.2),
    "quente":    dict(luz=dict(giro=-46, altura=36, luz="FFC884", forca=2.9, amb="C89CB8", ambf=.58, expo=1.0, sat=1.12, cont=1.05, contra=.6, frente=.30), desfoque=1.2),
    "cinema":    dict(luz=dict(giro=-58, altura=28, luz="FFC078", forca=3.2, amb="5A6AC8", ambf=.50, expo=1.0, sat=1.14, cont=1.09, contra=1.0, frente=.28), desfoque=1.6, cinema=.85)}


def ambiente(nome, **troca): a = json.loads(json.dumps(AMBIENTES[nome])); a["luz"].update(troca); return a


# ---------- MUNDO: espalha objetos em tres profundidades sem tampar a camera nem o caminho
def distribui(pecas, n, area, livre=(), folga=.9, semente=1, esc=(.85, 1.15), y=.06):
    """pecas: {nome: raio em metros}; area [x0,x1,z0,z1]; livre [[x,z,raio]] = palco dos atores e corredor da camera. Devolve `coisas`; sem sobrepor."""
    r = random.Random(semente); L = []; postos = []; nomes = list(pecas); tenta = 0
    while len(L) < n and tenta < n * 200:
        tenta += 1; k = nomes[len(L) % len(nomes)]; e = r.uniform(*esc); q = pecas[k] * e; x, z = r.uniform(*area[:2]), r.uniform(*area[2:])
        if any(math.hypot(x - a, z - b) < c + q for a, b, c in livre) or any(math.hypot(x - a, z - b) < (c + q) * folga for a, b, c in postos): continue
        postos.append((x, z, q)); L.append([k, round(x, 2), y, round(z, 2), round(r.uniform(0, 6.28), 2), round(e, 2)])
    return L


def corredor(alvo, az, vista, lente=35, larg=1.0):
    """Circulos livres do alvo ate a camera, para `distribui` e `povo` nao taparem o quadro."""
    fov = {24: 73.7, 35: 54.4, 50: 39.6, 70: 28.8}[lente]; d = vista / 2 / math.tan(math.radians(fov / 2)); n = max(2, int(d / .8)); s, c = math.sin(math.radians(az)), math.cos(math.radians(az))
    return [[alvo[0] + s * d * i / n, alvo[-1] + c * d * i / n, larg] for i in range(n + 1)]


def moradores(tipos, n, area, livre=(), humor="calmo", folga=1.1): return {"n": n, "q": list(tipos), "area": list(area), "longe_de": [[a, b] for a, b, _ in livre], "folga": folga, "faz": {"calmo": ["solto", "acenar", "pensa", "aponta"], "medo": ["medo", "protege", "maoscabeca12", "espanto"], "festa": ["comemorar_leve", "comemorar", "acenar"]}[humor],
                                                                              "sente": {"calmo": ["calmo", "feliz", "desconfia"], "medo": ["medo", "susto", "grito"], "festa": ["riso", "gargalhada", "feliz"]}[humor]}


# ---------- GANCHOS: cinco aberturas de ~6 s. Principio comum: quadro 0 ja mostra o impossivel, a regra e VISTA, alguem reage, o heroi ganha um problema pessoal
INTERIOR = {"casa": dict(ate=6.6, el2=9), "aula": dict(ate=6.6, el2=9), "mesa": dict(ate=9, el2=12)}      # onde o cenario acaba: a REVELA nao recua alem disso


def gigante(quem="MAE", sente="susto", x=-2.5, **k):
    """Gigante = o proprio elenco ampliado: mesmo corpo, pele, rosto e acabamento dos moradores. Ajoelhado atras do balcao; rosto visivel nas cameras habitantes e aparicao."""
    return dict({"q": quem, "em": [x, 24], "giro": 180, "y": -17.5, "esc": 19, "faz": "solto", "sente": sente, "olha": [[0, [.5, 1.5, 4]]], "firme": False}, **k)


def gancho(modelo, mundo, heroi, vizinhos, regra, t0=0.0, luz=None, colosso=None):
    """regra: {"antes": {...plano}, "acontece": segundo, "fx": [...]} = o que prova a regra na tela (objeto, etiqueta, peca que some...).
    vizinhos: tres tipos do elenco. Devolve a lista de planos; troque alvo, vista e gestos conforme a historia."""
    a, b, c = vizinhos; ex = dict(luz or {}); ac = regra.get("acontece", .5); H = lambda ato, x=0, z=2.2, **k: atua(heroi, x, z, ato, foco=True, **k); prova = json.loads(json.dumps(regra.get("antes", {}))); ft = regra.get("fx", [])
    mundo_vivo = {"v1": atua(a, -1.6, 3.4, "apontar"), "v2": atua(b, 1.7, 4.2, "surpresa"), "v3": atua(c, -2.4, 5.6, "medo")}
    olha = [[0, [0, 7, 12]]]
    for g in mundo_vivo.values(): g["olha"] = olha
    provar = lambda t, cam: dict({"t": t, "mundo": mundo, "camera": cam, "gente": {"v1": atua(a, 0, 1, "surpresa", t=ac - .22, foco=True, olha=[[0, "lente"]])}, "fx": ft, "desfoque": 1.4}, **{**ex, **prova})
    P = {"gigante_aparece": [(0, "habitantes", [-1.0, 4.6, 7.4], "ver_gigante"), (1.8, "aparicao", [-1.0, 3.6, 5.2], "medo")],
         "regra_no_corpo": [(0, "contra", [0, 1.2, 2.2], "surpresa"), (1.4, "revelacao", [0, 1.4, 3], "medo")],
         "queda_no_mundo": [(0, "impacto", [0, 1.0, 2.2], None), (1.4, "revelacao", [0, 1.4, 3], "ver_gigante")],
         "contagem": [(0, "detalhe", [0, 1.35, 2.3], "medo"), (1.0, "revelacao", [0, 1.4, 3], "medo")],
         "mundo_errado": [(0, "atras", [0, 1.4, 2.2], "ver_gigante"), (1.6, "habitantes", [0, 3.4, 6], "surpresa")]}[modelo]; L = []
    for t, cam, alvo, ato in P:
        q = camera(cam, alvo, impacto=.55 if cam == "impacto" else None, **(INTERIOR.get(mundo, {}) if cam == "revelacao" else {"az": 66, "el": 20, "vista": 2.6, "ate": 3.4, "lente": 35} if cam == "impacto" else {})); h = H(ato) if ato else cai(heroi, [.4, 6.5, 2.0], [0, 2.2], 0, .55, foco=True)
        if ato: h["olha"] = olha
        dono = {"colosso": colosso or gigante()} if modelo == "gigante_aparece" else {}
        L.append(dict({"t": t0 + t, "mundo": mundo, "camera": q, "gente": {"heroi": h, **(mundo_vivo if q["vista"] > 3 or cam in ("revelacao", "atras") else {}), **dono}, "desfoque": FOCO.get(cam, 1.0)}, **ex))
    t = t0 + {"gigante_aparece": 3.2, "regra_no_corpo": 2.9, "queda_no_mundo": 2.9, "contagem": 2.6, "mundo_errado": 3.0}[modelo]
    L += [provar(t, camera("reacao", [0, 1.4, 1], lado=-1, impacto=ac)), dict({"t": t + 1.5, "mundo": mundo, "camera": camera("emocao", "heroi.cabeca", impacto=.7), "gente": {"heroi": H("surpresa", 0, 1.2, t=.45), "v2": atua(b, 1.3, -.4, "medo"), "v3": atua(c, -1.4, -.8, "apontar")}, "desfoque": 1.5}, **ex)]
    for p in L: p["nivel"] = "A"
    return L


# ---------- NIVEIS E CONFERENCIA
NIVEIS = {"A": "momento decisivo: ajuste manual do quadro, camada da frente, 2 ou mais acoes", "B": "desenvolvimento: biblioteca com variacao", "C": "ligacao: automatico"}


class Filme:
    def __init__(s, dur, **raiz): s.dur = dur; s.P = []; s.raiz = raiz

    def plano(s, t, mundo, cam, gente=None, nivel="B", **k):
        d = {"desfoque": FOCO.get(cam.get("_i"), 1.2)}; d.update(k); s.P.append(dict({"t": t, "mundo": mundo, "camera": cam, "gente": gente or {}, "nivel": nivel}, **d)); return s

    def cenas(s, legendas=(), som=None, voz=()): return dict({"dur": s.dur, "planos": sorted(s.P, key=lambda p: p["t"]), "legendas": list(legendas), "som": som or {}, "voz": list(voz)}, **s.raiz)


def confere(C):
    """Regras do canal que da para checar sem olhar. [(plano, nivel, aviso)]. Passar aqui NAO e aprovar: o olho e o Conselho decidem."""
    P = C["planos"]; R = []; fim = [p["t"] for p in P[1:]] + [C["dur"]]
    for i, (p, z) in enumerate(zip(P, fim)):
        c, n, d = p["camera"], p.get("nivel", "B"), z - p["t"]; G = p.get("gente", {}); av = lambda m: R.append((i, n, m))
        if d > 2.6: av(f"plano parado demais: {d:.1f} s")
        if d < .45: av(f"plano curto demais para ler: {d:.2f} s")
        if i:
            o = P[i - 1]["camera"]
            if o["nome"] == c["nome"] and o.get("lente") == c.get("lente") and abs(o.get("az", 0) - c.get("az", 0)) < 12 and .75 < o.get("vista", 1) / c.get("vista", 1) < 1.33 and str(o.get("alvo")) == str(c.get("alvo")): av("camera igual a do plano anterior")
        for k, g in G.items():
            if g.get("foco") and not g.get("continua") and g.get("faz", "solto") == "solto" and not isinstance(g.get("em", [0])[0], list) and not any(x in g for x in ("toca", "carrega", "livre", "preso", "pendura", "reage", "segura")) and d > 1.2: av(f"{k} em foco e sem acao")
            if g.get("continua") and (not i or k not in P[i - 1].get("gente", {})): av(f"{k} continua de um plano em que nao estava")
        if n == "A":
            if len(G) + len(p.get("povo", [])) + ("gigante" in p) + ("mao" in p) < 2 and c.get("vista", 9) > 2.4: av("nivel A com quadro vazio: falta quem reaja ou o que aconteca")
            if not p.get("frente") and c.get("vista", 0) > 3: av("nivel A sem camada da frente")
    for a, b, t in C.get("legendas", []):
        if not 1 <= len(t.split()) <= 4: R.append((None, "-", f"legenda fora da regra: {t}"))
    return R
