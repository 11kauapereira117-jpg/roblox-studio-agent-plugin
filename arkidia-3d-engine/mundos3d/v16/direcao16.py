"""Direcao de som da V1.6: acha tensao, revelacao, humor e impacto, e escreve a curva da musica e os efeitos no quadro certo.
python3 direcao16.py NARRACAO PALAVRAS.json PISTAS.json SAIDA.json [--batidas B.json ...] [--momentos M.json]
PALAVRAS: [["palavra", segundo], ...]   PISTAS: formato do som12.py   BATIDAS: o que o palco16 anotou ([[segundo, tipo, peso, lado]])
MOMENTOS (vale mais que o automatico): [[segundo, "tensao" | "revelacao" | "humor" | "impacto", duracao?]]
A narracao NUNCA e alterada: as pausas usadas sao as que a voz ja tem. Onde uma pausa maior ajudaria, so avisa ("pedir_pausa")."""
import json, os, re, subprocess, sys, unicodedata
import numpy as np
SR = 16000
PISTA = {"tensao": "mas porem perigo medo subindo sobe rapido correr corre desaparecer ultima ninguem escuro barulho silencio tremer rachou quase segundos afogar preso perdido piorou pior".split(),
         "revelacao": "descobrimos descobri percebi revelou verdade segredo era olhei apareceu gigante de_repente entao finalmente".split(),
         "impacto": "caiu caindo bateu explodiu quebrou arrancou desabou estourou esmagou puxou abriu pulou jogou".split(),
         "humor": "burro burros idiota sogra imposto prefeito boleto churrasco vizinho cunhado emprestado desconto promocao parcelado curso gratis".split()}
# tipo da batida -> [(efeito, volume no peso 1, atraso, tom)]
EFEITO = {"queda": [("pesado", .44, 0, .85), ("madeira", .20, .02, .6)], "agua": [("plop_grave", .42, 0, .8), ("agua_cai", .30, .05, 1)], "metal": [("metal_grave", .36, 0, .7)], "arrasta": [("madeira", .14, 0, .5)], "pouso": [("passo_madeira", .34, 0, .8)], "puxao": [("pancada", .26, 0, .9)]}
limpa = lambda x: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", x.lower()).encode("ascii", "ignore").decode())


def pausas(x, sr=SR, minimo=.16):
    """Silencios que a voz ja tem: [[inicio, fim]]"""
    k = int(.01 * sr); e = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x) - k, k)) / k); q = e < max(1e-4, np.percentile(e, 90) * .06); r, i = [], None
    for j, v in enumerate(list(q) + [False]):
        if v and i is None: i = j
        if not v and i is not None:
            if (j - i) * .01 >= minimo: r.append([round(i * .01, 2), round(j * .01, 2)])
            i = None
    return r


def frases(pal):
    r, c = [], []
    for w, t in pal:
        c.append((w, t))
        if w[-1] in ".?!:": r.append(c); c = []
    return r + ([c] if c else [])


def achar(pal, batidas):
    """Proposta automatica, a partir das palavras e das batidas da imagem. O plano escrito a mao sempre vence."""
    M = [[t, "impacto", .5, round(p, 2)] for t, _, p, *_ in batidas if p >= .45]; F = frases(pal); fim = pal[-1][1] + .6
    for i, f in enumerate(F):
        W = [limpa(w) for w, _ in f]; a, b = f[0][1], F[i + 1][0][1] if i + 1 < len(F) else fim; n = {k: sum(w in v for w in W) for k, v in PISTA.items()}
        if n["revelacao"]: M.append([a, "revelacao", min(1.2, b - a), .5 + .2 * n["revelacao"]])
        elif n["tensao"] >= 1 and b - a > 1.2: M.append([a, "tensao", b - a, .5])
        if n["humor"] and b - a > .8: M.append([b, "humor", .5, .4 + .2 * n["humor"]])
    M = sorted(m for m in M if m[0] > 1.0 and (m[1] == "impacto" or m[0] < pal[-1][1])); r = []           # a abertura e o fecho ja tem som proprio
    for m in M:                                                                                    # poucos momentos: destaque em tudo e destaque em nada
        if r and m[0] - r[-1][0] < 1.8:
            if m[3] > r[-1][3]: r[-1] = m
        else: r.append(m)
    return r


def curva(M, P, fim):
    """Nivel da musica: 1 = normal. Tensao desce aos poucos, revelacao cala na pausa antes e volta cheia, piada ganha um respiro, impacto abre buraco."""
    F = []
    for m in M:
        a, tipo, d = m[0], m[1], m[2] if len(m) > 2 else .6
        antes = [q for q in P if a - .9 < q[1] <= a + .20]
        if tipo == "tensao": q = [(a - .3, 1), (a + d * .8, .55), (a + d, .55), (a + d + .4, 1)]
        elif tipo == "revelacao": i = antes[-1][0] if antes else a - .22; q = [(i - .12, 1), (i, .10), (a - .02, .10), (a + .06, 1.18), (a + 1.2, 1)]
        elif tipo == "humor":
            dep = [q for q in P if a - .25 <= q[0] < a + .5 or q[0] <= a <= q[1]]; i, f = (dep[0][0], max(dep[0][1], a + .15)) if dep else (a - .05, a + .30); q = [(i - .08, 1), (i, .06), (f, .06), (f + .10, 1.10), (f + .8, 1)]
        else: q = [(a - .14, 1), (a - .04, .25), (a + .22, .35), (a + .75, 1)]
        F.append([(x, y) for x, y in q])
    T = sorted({0.0, round(fim, 2)} | {round(x, 2) for q in F for x, _ in q if 0 < x < fim})
    return [[t, round(float(np.clip(np.prod([np.interp(t, *zip(*q), left=1, right=1) for q in F] or [1]), .05, 1.25)), 3)] for t in T]


def efeitos(batidas):
    r = []
    for t, tipo, p, *l in batidas:
        for nome, v, at, tom in EFEITO.get(tipo, EFEITO["queda"]): r.append([round(t + at, 3), nome, round(v * (.25 + .75 * p), 3), l[0] if l else .5, round(tom * (1.25 - .30 * p), 2)])
    return r


def junta(base, M, P, batidas, fim):
    s = json.loads(json.dumps(base))
    if abs(s.get("ritmo", 1.0) - 1) > 1e-6: raise SystemExit("a narracao nao pode mudar de velocidade sem autorizacao do usuario (ritmo precisa ser 1.0)")
    v = curva(M, P, fim); T = sorted({q[0] for q in v} | {q[0] for q in s.get("nivel", [])}); b = s.get("nivel") or [[0, 1]]
    s["nivel"] = [[t, round(float(np.interp(t, *zip(*v)) * np.interp(t, *zip(*b))), 3)] for t in T]
    velhos = s.get("sons", []); s["sons"] = sorted(velhos + [e for e in efeitos(batidas) if not any(abs(e[0] - q[0]) < .09 and q[1] == e[1] for q in velhos)]); s["ritmo"] = 1.0
    s["momentos"] = M; s["pedir_pausa"] = [[m[0], m[1]] for m in M if m[1] in ("revelacao", "humor") and not any(q[1] > m[0] - .5 and q[0] < m[0] + .4 for q in P)]
    return s


if __name__ == "__main__":
    a = sys.argv[1:]; B = []
    if "--momentos" in a: i = a.index("--momentos"); M = json.load(open(a[i + 1])); del a[i:i + 2]
    else: M = None
    if "--batidas" in a: i = a.index("--batidas"); B = sorted({tuple(q) for f in a[i + 1:] for q in json.load(open(f))}); a = a[:i]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a[0], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); pal = json.load(open(a[1])); P = pausas(x); M = M or achar(pal, B); fim = max(len(x) / SR, max([q[0] for q in B] or [0])) + 1.5
    s = junta(json.load(open(a[2])), M, P, B, fim); json.dump(s, open(a[3], "w"), ensure_ascii=False)
    print(len(P), "pausas da voz |", {k: sum(m[1] == k for m in M) for k in PISTA}, "|", len(B), "batidas |", len(s["pedir_pausa"]), "pontos sem pausa natural")
