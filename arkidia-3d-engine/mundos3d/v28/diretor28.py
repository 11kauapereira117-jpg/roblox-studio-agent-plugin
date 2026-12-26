"""DIRETOR V2.8: le o episodio pronto (JSON) e avisa, ANTES do render, onde a direcao foge do padrao. python3 diretor28.py EP.json"""
import json, sys
from collections import Counter
EMO = {"vergonha", "vergonha28", "sarcasmo", "indignado", "indignado28", "surpreso", "surpresa28", "susto", "medo", "medo28", "gargalhada", "riso", "bravo", "desconfia", "grito"}


FAMOSOS = "risada_plateia risadinha oooh_plateia aplauso grilos suspense acertou sanfona bum_choque deu_ruim tum_dum_tss disco_risca errou mola_boing".split()


def rostos(g):
    s = g.get("sente", "calmo"); return [z[1] for z in s] if isinstance(s, list) else [s]


def olhar(d):
    P = sorted(d["planos"], key=lambda p: p["t"]); fim = d.get("dur") or P[-1]["t"] + 2; A = []; ant = None; mundos = set(); close = 0.0
    for i, p in enumerate(P):
        t = p["t"]; du = (P[i + 1]["t"] if i + 1 < len(P) else fim) - t; c = p["camera"]; g = p.get("gente", {}); v = max(c.get("vista", 3), c.get("ate") or 0)
        e = {x for z in g.values() for x in rostos(z)} & EMO
        if v >= 7 and du >= .7: mundos.add(p.get("mundo"))
        if min(c.get("vista", 3), c.get("ate") or 9) <= 2.2 and e: close = t
        elif t - close > 9: A.append((t, "9 s sem close de emocao")); close = t
        if ant and (ant.get("nome"), ant.get("lente"), ant.get("vista")) == (c.get("nome"), c.get("lente"), c.get("vista")): A.append((t, "mesma camera e mesmo tamanho do plano anterior"))
        if c.get("nome") == "PUXA" and not (e or v >= 7): A.append((t, "zoom sem motivo: nao mostra mundo nem emocao"))
        if len(g) > 1 and all(set(rostos(z)) <= {"calmo", "neutro", "feliz"} for z in g.values()): A.append((t, "duas pessoas e ninguem reage"))
        if len(c.get("impacto", [])) > 1: A.append((t, "mais de um tranco de camera no plano"))
        ant = c
    for m in {p.get("mundo") for p in P} - mundos: A.append((0, f"mundo '{m}' nunca aparece inteiro em plano geral"))
    so = d.get("som", {}); so = so.get("sons", []) if isinstance(so, dict) else so
    n = Counter(int(x[0]) for x in so); T = sum(n.values())
    A += [(s, f"{q} efeitos sonoros no mesmo segundo") for s, q in n.items() if q > 2]
    if T / fim > .55: A.append((0, f"efeitos demais: {T} em {fim:.0f} s; usar ate {int(fim * .55)}"))
    fa = sorted(x[0] for x in so if x[1] in FAMOSOS); A += [(b, 'efeito conhecido repetido em menos de 8 s: perde a graca') for a, b in zip(fa, fa[1:]) if b - a < 8]
    return sorted(A)


if __name__ == "__main__":
    A = olhar(json.load(open(sys.argv[1])))
    for t, m in A: print(f"{t:6.1f} s  {m}")
    print(len(A), "avisos")
