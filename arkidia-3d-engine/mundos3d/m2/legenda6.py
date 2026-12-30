"""legenda6.py: gera LEG (1 a 3 palavras por vez, uma colorida) de falas com tempo. gera([(ini, fim, "Frase inteira.")], alt=1560) -> lista pronta para colar como LEG = ... na cena. Quebra em pontuacao; tempo proporcional ao tamanho da palavra."""
import re
FRACA = set("a o e as os de da do das dos em no na nos nas um uma que se ja ja' eu me meu minha com pra pela por mais foi la ca ai so só já aí lá cá ela ele e'".split())
def gera(falas, alt=1560, maxl=17):
    L = []
    for i, f, tx in falas:
        G, g = [], []
        for w in tx.split():
            if g and (len(g) == 3 or len(" ".join(g + [w])) > maxl): G.append(g); g = []
            g.append(w)
            if re.search(r"[.!?:,]$", w): G.append(g); g = []
        g and G.append(g); G2 = []
        for g in G:                                                          # palavra fraca sozinha cola na vizinha
            if G2 and len(g) == 1 and len(g[0]) < 4 and len(G2[-1]) < 3 and not re.search(r"[.!?]$", G2[-1][-1]): G2[-1] = G2[-1] + g
            else: G2.append(g)
        p = [sum(len(w) for w in g) + 2.5 for g in G2]; t = i; k = (f - i) / sum(p)
        for g, q in zip(G2, p):
            c = max(range(len(g)), key=lambda j: (g[j].lower().strip(".,!?:") not in FRACA, len(g[j]))); L.append((round(t, 2), round(t + q * k, 2), " ".join(g).upper().rstrip(".,:"), c, alt)); t += q * k
    return L
