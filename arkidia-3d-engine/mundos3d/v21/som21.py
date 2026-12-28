"""som21.py: som da V2.0 (som20.py, intocado) + som que nasce do contato e da camera. Mesmo formato; `som.auto: false` desliga tudo; nao ha quantidade minima de efeitos."""
import json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v20"]
import som20
_antes = som20.automatica
PASSO = {"gelo": "passo_neve", "casa": "passo_madeira", "mesa": "passo_madeira"}


def automatica(C):
    parado = json.loads(json.dumps(C))
    for p in parado["planos"]:
        for g in p.setdefault("gente", {}).values(): g.setdefault("em", [0, 0])          # quem continua ou cai nao tem caminho: sem passos automaticos
    F, A = _antes(parado); P = C["planos"]
    for i, p in enumerate(P):
        t0 = p["t"]; z = P[i + 1]["t"] if i + 1 < len(P) else C["dur"]; W = p.get("mundo", "geladeira")
        poe = lambda s, nome, v, *q: t0 <= t0 + s < z and F.append([t0 + s, nome, v, *q])
        for c in p.get("contato", []): poe(c.get("t", .4), "pano", .16, .5, .8); poe(c.get("t", .4) + .16, "pano", .09, .5, 1.1)
        for g in p.get("gente", {}).values():
            for q in g.get("reage", []): f = q[3] if len(q) > 3 else 1; poe(q[0], "pesado", .20 * f, .5, 1.3); poe(q[0] + .22, PASSO.get(W, "passo_chao"), .10 * f)
            L = g.get("carrega", {}); k = L.get("peso", .3)
            if "de" in L: poe(L["t"], "pano", .10); poe(L["t"] + .12, "madeira", .10 + .10 * k, .5, 1.2 - .4 * k)
            if "para" in L: poe(L["ate"] + .5, "madeira", .14 + .18 * k, .5, 1.1 - .4 * k)
            if "livre" in g and not g.get("mudo"):                         # queda: o ponto mais baixo depois de vir do alto
                q = [b for a, b in zip(g["livre"], g["livre"][1:]) if a[2] - b[2] > .8]
                if q: poe(q[0][0], "pesado", .26); poe(q[0][0] + .03, PASSO.get(W, "passo_chao"), .20)
        c = p["camera"]
        if "chega" in c or "sai" in c: poe(0 if "chega" in c else max(0, z - t0 - .15), "ar_longo", .09, .5, 1.5)
    return F, A


som20.automatica = automatica; montar = som20.montar; SR = som20.SR
