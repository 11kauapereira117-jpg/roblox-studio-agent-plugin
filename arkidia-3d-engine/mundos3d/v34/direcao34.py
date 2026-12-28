"""V3.4: pecas prontas de direcao para o arquivo de cenas + a conferencia que reprova ANTES do render.
  cam(nome, alvo)            11 enquadramentos com nome; varie sem pensar em numero
  reacao(t, emocao, n)       olho -> rosto -> corpo, com atraso e gesto diferentes por pessoa (n = 0, 1, 2...)
  reagem(gente, t, emo, em)  aplica reacao em varias pessoas, nenhuma igual a outra
  figurante(acao, q, x, z)   gente de fundo fazendo algo comum
  python3 direcao34.py EP.json   lista ERRO (reprova, saida 1) e aviso"""
import json, math, random, sys
#             movimento         az   az2  el   lente vista ate
CAMERAS = {
    "rua_funda":     ("EMPURRA", 66, 60, 3, 24, 5.4, 4.3), "frente_media": ("EMPURRA", 4, 9, 0, 35, 3.6, 3.2), "tres_quartos": ("EMPURRA", 46, 40, 2, 35, 3.0, 2.8), "outro_lado": ("ORBITA", -38, -26, 2, 35, 3.1, 2.9),
    "rasteira":      ("RASTEIRA", 18, 22, 2, 35, 1.9, 1.7), "contra_baixo": ("ORBITA", 24, 32, -3, 35, 2.6, 2.3), "de_cima": ("DE_CIMA", 20, 28, 34, 35, 4.2, 3.8), "por_cima_do_ombro": ("EMPURRA", 158, 152, 5, 35, 3.0, 2.7),
    "close":         ("EMPURRA", 12, 8, 0, 70, 1.35, 1.2), "reacao_dupla": ("PUXA", 28, 24, 1, 50, 1.9, 2.4), "revela": ("PUXA", 78, 72, 4, 35, 2.4, 4.4)}
def cam(nome, alvo, **q):
    m, a, a2, el, le, v, at = CAMERAS[nome]; d = a2 - a; c = dict(nome=m, alvo=list(alvo), vista=v, ate=at, az=a, el=el, lente=le, quadro=nome)
    if "vista" in q and "ate" not in q: c["ate"] = round(q["vista"] * at / v, 3)
    c.update(q); c.setdefault("az2", c["az"] + d); return c


GESTOS = {"susto": ["surpresa28", "mao_boca", "espanto", "maoscabeca12"], "bravo": ["cruzar", "indignado28", "aponta", "cintura", "que_isso"], "medo": ["mao_peito", "medo28", "protege"], "ri": ["gargalhada", "mao_boca", "comemorar_leve"], "duvida": ["pensa", "coca", "nada_nos"], "explica": ["fala", "mostra", "que_isso", "ideia"]}
CARAS = {"susto": ["surpreso", "surpresa28", "medo28"], "bravo": ["desconfia", "bravo", "indignado28"], "medo": ["surpreso", "medo28", "medo28"], "ri": ["surpreso", "riso", "riso"], "duvida": ["calmo", "desconfia", "desconfia"], "explica": ["desconfia", "feliz", "riso"]}
def reacao(t, emo, n=0, alvo="lente", antes=None, solto="solto"):
    """O olho descobre, o rosto entende, o corpo responde; quem vem depois demora mais e escolhe outro gesto."""
    r = random.Random(f"{emo}{n}"); d = .09 * (n % 4) + r.uniform(0, .05); G, F = GESTOS[emo], CARAS[emo]; t = round(t + d, 3)
    o = [[0, antes or [0, 1.3, 9]], [t, alvo, round(r.uniform(.10, .16), 3)]] if antes is not None else [[0, alvo]]
    return dict(olha=o, sente=[[0, "calmo"], [round(t + .07, 3), F[0], .07], [round(t + .28 + r.uniform(0, .08), 3), F[1 + n % 2], .12]], faz=[[0, solto], [round(t + .17, 3), G[n % len(G)], round(r.uniform(.14, .20), 3)]])
def reagem(gente, t, emo, alvo, quem, antes=None):
    for n, k in enumerate(quem):
        x = reacao(t, emo, n, alvo, antes); gente[k].update({c: v for c, v in x.items()})
    return gente


def figurante(acao, q, x, z, giro=0, n=0, y=0.0, dur=3.0, **o):
    """Ninguem fica parado a toa: passeia, conversa, ouve, celular, cafe, mala, espera, curioso. `n` muda ritmo e lado."""
    r = random.Random(f"{q}{n}"); g = dict(q=q, em=[x, z], giro=giro, y=y, foco=False, ouve=False, sente="calmo", faz="solto"); a = math.radians(giro); fr = [round(x + 2.4 * math.sin(a), 2), 1.4, round(z + 2.4 * math.cos(a), 2)]; j = r.uniform(.2, .5)
    if acao == "passeia": v = r.uniform(.62, .95); g.update(em=[[0, x, z], [dur, round(x + v * dur * math.sin(a), 3), round(z + v * dur * math.cos(a), 3)]], olha=[[0, fr], [round(j + .4, 2), [fr[0], 1.3, fr[2] + 1.5], .25]])
    elif acao == "conversa": g.update(faz=[[0, "fala"], [round(j + .35, 2), "que_isso", .18], [round(j + 1.1, 2), "ideia", .2]], sente=[[0, "feliz"], [round(j + .4, 2), "desconfia", .12], [round(j + 1.1, 2), "riso", .14]], olha=[[0, fr]])
    elif acao == "ouve": g.update(faz=[[0, "cintura"], [round(j + .6, 2), "nada_nos", .2]], sente=[[0, "desconfia"], [round(j + .5, 2), "surpreso", .12]], olha=[[0, fr], [round(j + 1.2, 2), [fr[0], .9, fr[2]], .2]])
    elif acao == "celular": g.update(faz="segura_frente", segura=[["celular30", "maoD", [0, -.21, .06], [0, 90, 0], 1.0]], olha=[[0, [round(x + .6 * math.sin(a), 2), .75, round(z + .6 * math.cos(a), 2)]], [round(j + .7, 2), fr, .2]], sente=[[0, "calmo"], [round(j + .8, 2), "surpreso", .12]])
    elif acao == "cafe": g.update(faz=[[0, "solto"], [j, "come", .22]], segura=[["copo30", "maoD", [0, -.12, .06], [0, 0, 0], 1.0]], olha=[[0, fr]], sente="feliz")
    elif acao == "mala": g.update(figurante("passeia", q, x, z, giro, n, y, dur)); g["segura"] = [["mala", "maoD", [0, -.10, 0], [0, 90, 0], .8]]
    elif acao == "espera": g.update(faz=[[0, "cintura"], [round(j + .5, 2), "coca", .2]], sente=[[0, "desconfia"]], olha=[[0, fr], [round(j + .3, 2), [fr[0] + 2, 1.5, fr[2]], .22]])
    elif acao == "curioso": g.update(faz=[[0, "solto"], [j, "olha_cima", .22]], sente=[[0, "calmo"], [j, "surpreso", .14]], olha=[[0, fr], [round(j - .1, 2), [x, 4.0, z + 1.5], .18]])
    else: raise ValueError(acao)
    g.update(o); return g


L_ = lambda v: v if isinstance(v, list) else [[0, v]]
def anda(g):
    e = g["em"]; return isinstance(e[0], list) and any(math.dist(a[1:3], b[1:3]) > .12 for a, b in zip(e, e[1:]))
def vivo(g): return anda(g) or "lev" in g or any(len(L_(g.get(c, ""))) > 1 for c in ("faz", "sente", "olha")) or g.get("danca") or g.get("pula")
def conferir(d):
    """[(gravidade, segundo, texto)]. ERRO trava o render; aviso e para olhar."""
    P = sorted(d["planos"], key=lambda p: p["t"]); fim = d["dur"]; R = []; E = lambda t, m: R.append(("ERRO", round(t, 2), m)); W = lambda t, m: R.append(("aviso", round(t, 2), m)); C = [p["camera"] for p in P]; T = [p["t"] for p in P] + [fim]
    # gancho: a regra absurda se ve e se mexe no quadro 0
    g0 = P[0].get("gente", {}); pr = (d.get("regra") or {}).get("prova", [])
    if P[0]["t"] > .001: E(0, "o primeiro plano nao comeca no zero")
    if not pr: E(0, 'falta "regra": {"diz": ..., "prova": [...]}: diga o que no primeiro plano prova a regra do mundo')
    for k in pr:
        if k not in P[0] and not any(k in g for g in g0.values()): E(0, f"a prova da regra ({k}) nao esta no primeiro plano")
    if sum(map(anda, g0.values())) < 1 and not P[0].get("move"): E(0, "ninguem se mexe no quadro 0")
    if T[1] > 2.2: E(0, f"primeiro corte so em {T[1]:.1f} s")
    if d.get("legendas") and d["legendas"][0][0] > .4: E(0, "primeira legenda atrasada")
    # camera
    for i in range(1, len(P)):
        a, b = C[i - 1], C[i]; da = abs((a.get("az", 0) - b.get("az", 0) + 180) % 360 - 180); rz = max(a["vista"], b["vista"]) / min(a["vista"], b["vista"])
        if not P[i].get("casado") and da < 15 and rz < 1.4 and abs(a.get("el", 0) - b.get("el", 0)) < 10: E(T[i], "corte sem mudar angulo nem tamanho (pulo de imagem)")
        if a.get("quadro") and a.get("quadro") == b.get("quadro"): E(T[i], "mesmo enquadramento duas vezes seguidas")
    for i in range(len(P)):
        J = [c for c, t in zip(C, T) if T[i] <= t < T[i] + 10]
        if T[i] + 10 <= fim or i == 0:
            q = len({c["nome"] for c in J}); mi = min(4, max(2, len(J) - 1))
            if q < mi: E(T[i], f"so {q} movimentos de camera diferentes em 10 s (minimo {mi})"); break
            if len(J) >= 5 and len({c.get("el", 0) // 12 for c in J}) < 2: W(T[i], "camera sempre na mesma altura")
    if d.get("mao_camera") or any(c.get("tremor") for c in C): E(0, "tremor constante de camera")
    # pessoas
    for p, t in zip(P, T):
        G = p.get("gente", {}); par = [k for k, g in G.items() if not vivo(g)]
        if par: E(t, "parado sem acao: " + ", ".join(par))
        A = {}
        for k, g in G.items(): A.setdefault(json.dumps([g.get("faz"), g.get("sente"), g.get("fase"), anda(g) and g["em"][1][0]]), []).append(k)
        for v in A.values():
            if len(v) > 1 and not any(G[k].get("danca") for k in v): E(t, "movimento identico: " + ", ".join(v))
        if len({g["q"] for g in G.values()}) < len(G): W(t, "a mesma pessoa aparece duas vezes no plano")
        if len([q for q in p.get("fx", []) if q.get("nome") != "tempestade39"]) > 1: E(t, "mais de um efeito visual no plano")
    for a, b, x in d.get("legendas", []):
        if any(len(l.replace("*", "")) > 22 for l in x.split("|")): W(a, f"legenda comprida: {x}")
        for t in T[1:-1]:
            if a + .15 < t < b - .15: W(t, f"corte no meio da legenda '{x}'"); break
    return R


if __name__ == "__main__":
    R = conferir(json.load(open(sys.argv[1]))); [print(f"{g:5} {t:6.2f} s  {m}") for g, t, m in R]; e = sum(g == "ERRO" for g, *_ in R); print(e, "erros,", len(R) - e, "avisos"); sys.exit(bool(e))
