"""ganchos22.py: ganchos prontos com cachorro (V2.2). Sem historia: quem chama diz mundo, raca e elenco.
pequeno_manda(...) devolve 3 planos: rosto bravo latindo colado na lente -> ele arrasta gente muito maior pela guia -> de perto, os dois rostos. `cortes` = segundos das palavras.
Depois deles entram 1 a 3 planos da regra do mundo (proprios de cada episodio) e troca_gancho22.py cola tudo num video pronto."""


def pequeno_manda(mundo, heroi, cortes=(0, .8, 1.75), raca="CHIHUAHUA", veste=("coleira:D8413A", "tachas"), cor="3F8FE0", x=0.0, z=1.75, fundo=None):
    """fundo = {"gente": {...}, "caes": {...}}: quem reage atras no plano do arrasto. Medidas para cachorro de ~30 cm e gente de ~1,9 m."""
    a, b, c = cortes; f = fundo or {}
    P = lambda em, r=None: [[t, X + x, Z + z, *([r] if r and i else [])] for i, (t, X, Z) in enumerate(em)]
    cao = lambda em, g, r=None, **k: dict({"r": raca, "em": P(em, r), "giro": g, "veste": list(veste), "foco": True}, **k)
    h = lambda em, g, **k: dict({"q": heroi, "em": em, "giro": g, "coleira": cor, "foco": True}, **k)
    cam = lambda nome, alvo, v, ate, az, az2, el, imp, **k: dict({"nome": nome, "alvo": [alvo[0] + x, alvo[1], alvo[2] + z], "vista": v, "ate": ate, "az": az, "az2": az2, "el": el, "lente": 24, "impacto": imp}, **k)
    guia = lambda osso, comp: [{"de": {"cao": "chi", "osso": osso}, "para": "heroi", "comp": comp}]; senta = [-1.0, 99.0]
    return [
        {"t": a, "nivel": "A", "mundo": mundo, "desfoque": 1.6, "camera": cam("EMPURRA", [.05, .39, .05], .74, .64, 26, 20, -2, [[.10, .8, .96], [.42, .9, .95]]),
         "gente": {"heroi": h([x - .55, z - 1.65], 30, faz="medo", sente="grito", olha=[[0, "chi.rosto"]])},
         "caes": {"chi": cao([(-.3, -.05, -.30), (.12, .02, -.15), (.8, .03, -.10)], 6, faz="valente", sente="bravo", late=[[.03, .8], [.34, .85], [.60, .8]], olha=[[0, [x + .44, -.32, z + 1.05]]])}, "guias": guia("argola", 1.5)},
        {"t": b, "nivel": "A", "mundo": mundo, "desfoque": .8, "camera": cam("PUXA", [-.04, .70, 0], 3.2, 4.0, 10, 4, -1, [[.12, .9, .93], [.5, .8, .94]]),
         "gente": {**f.get("gente", {}), "heroi": h(P([(-.5, -1.12, 0), (.85, -.45, 0)], "reto"), 74, senta=senta, faz="espanto", sente="grito", olha=[[0, "chi.rosto"], [.35, "lente", .1]], puxado={"cao": "chi", "forca": 1.0, "trancos": [.08, .45, .72]})},
         "caes": {**f.get("caes", {}), "chi": cao([(-.5, -.05, 0), (.95, .52, 0)], 90, "reto", faz="puxa_frente", sente="mandao")}, "guias": guia("boca", .95),
         "fx": [{"nome": "po", "em": [x - .9 + .35 * i, .1, z], "t": .05 + .2 * i, "n": 3, "r": .15} for i in range(4)]},
        {"t": c, "nivel": "A", "mundo": mundo, "desfoque": 1.3, "camera": cam("BAIXO_PRA_CIMA", [.55, .44, 0], 1.8, 1.65, 72, 62, -5, [[.3, .9, .93]], sobe_alvo=.02),
         "gente": {"heroi": h(P([(-.5, -.90, 0), (.9, -.45, 0)], "reto"), 78, senta=senta, faz="que_isso", sente="medo", olha=[[0, "lente"]], puxado={"cao": "chi", "forca": .8, "trancos": [.28, .62]})},
         "caes": {"chi": cao([(-.5, .30, .05), (.9, .72, .05)], 88, "reto", faz="puxa_frente", sente=[[0, "bravo"], [.45, "mandao", .12]], olha=[[0, [x + 4, .45, z + .85]], [.35, [x + 4, .4, z + 1.65], .12]])}, "guias": guia("boca", .95)}]


SONS = lambda t=0.0: [[t, "rosna", .16, .5, 1.5], [t + .80, "pano", .22], [t + .84, "argolinha", .12], [t + 1.25, "pano", .20]]      # por cima dos automaticos do som22
