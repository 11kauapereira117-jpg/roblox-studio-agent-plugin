"""ENCENADOR do perfil YouTube Long: texto puro -> roteiro.json com planos, acoes, expressoes, sons e musica. Nenhum movimento escrito a mao.

python3 producao/encenador.py episodios/NOME      le roteiro.txt, grava roteiro.json. Roda em menos de um segundo.
1. Cada frase procura uma CENA PRONTA (biblioteca/cenas_prontas.json: encenacoes aprovadas, com gatilho e marcas presas as palavras).
2. Sem cena pronta, monta a cena: quem aparece no texto, onde estao, e combina gestos e expressoes pelo sentido das palavras (GESTOS).
Linhas opcionais no texto: "# lugar: rua", "# hora: noite". As cameras saem depois, em cinegrafista.py. Correcao pontual: editar roteiro.json."""
import copy
import json
import re
import sys
import os

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LUGAR = [(r"\b(sala|sofá|casa|quarto|televisão|porta|campainha)\b", "sala"), (r"\b(rua|calçada|vizinhança|esquina|asfalto|caminho)\b", "rua"), (r"\b(praça|banco da praça|orelhão|igreja|parque)\b", "praca")]
QUEM = [(r"\b(cachorro|cão|caramelo|doguinho)\b", "cao"), (r"\b(vizinho|homem|grandalhão|sujeito)\b", "viz")]
# sentido -> (combinacao de movimentos em sequencia, clima, som)
GESTOS = [(r"\b(medo|pânico|apavorad\w+|socorro|terror|assust\w+)", ["susto", "medo"], "tensao", "coracao_bip"), (r"\b(surpres\w+|de repente|do nada|não acredita|quê\?|como assim)", ["surpresa", "olhar_em_volta"], "comico", "plim"),
          (r"\b(feliz|alegr\w+|consegui\w+|venceu|vitória|finalmente|comemor\w+)", ["feliz", "comemorar"], "fofo", "plim"), (r"\b(ri|rir|rindo|risos|risada|gargalh\w+|engraçad\w+)\b", ["rir"], "comico", None),
          (r"\b(raiva|irritad\w+|bravo|furios\w+|odeia|mau humor)", ["irritado", "cruzar_bracos"], "comico", "rosnadinho"), (r"\b(triste|chor\w+|sozinh\w+|perdeu|saudade)", ["triste"], "calmo", None),
          (r"\b(pens\w+|ideia|imagin\w+|plano|será que|lembr\w+)", ["pensar"], "misterio", None), (r"\b(apont\w+|olha (lá|ali|isso)|ali)\b", ["apontar"], None, None), (r"\b(oi|olá|tchau|acen\w+|cumpriment\w+)\b", ["acenar"], None, None),
          (r"\b(sono|cansad\w+|bocej\w+|madrugada)", ["bocejar", "relaxado"], "calmo", None), (r"\b(esqueceu|burr\w+|vergonha|droga|errou)", ["mao_na_testa"], "comico", "trombone"), (r"\b(não|nunca|jamais|nem)\b", ["negar"], None, None),
          (r"\b(sim|claro|certo|aceita|concord\w+)\b", ["concordar"], None, None), (r"\b(por favor|implor\w+|desculpa|perdão)", ["implorar"], None, None), (r"\b(escond\w+|espi\w+|segredo|devagar|silêncio)", ["espiar"], "misterio", None),
          (r"\b(herói|coragem|orgulh\w+|melhor do mundo|confiante)", ["pose_heroi"], "aventura", None), (r"\b(procur\w+|onde|perdid\w+|cadê)", ["olhar_em_volta", "cocar_cabeca"], None, None), (r"\b(cansou|ofegante|sem fôlego)", ["ofegar"], None, None)]
NEUTRO = [["cocar_cabeca"], ["olhar_em_volta"], ["dar_de_ombros"], ["concordar"], ["pensar"], ["mao_na_cintura"]]
MARCA = {"sala": dict(ele=[-.55, 0, .75], viz=[.75, 0, .55], cao=[-1.35, 0, .80]), "rua": dict(ele=[4.6, 0, .1], viz=[6.0, 0, 0], cao=[3.75, 0, .2]), "praca": dict(ele=[-.55, 0, .1], viz=[.95, 0, 0], cao=[-1.35, .044, .2])}
ALTERNA = {"viz": ["bravo", "mao_na_cintura"], "ele": []}


def frases(txt):
    """Uma frase por plano; frase longa quebra na virgula quando os dois lados sao grandes ou o segundo tem cena pronta."""
    r = []
    for ln in txt.splitlines():
        ln = ln.strip()
        if ln.startswith("#"):
            r.append(ln)
        elif ln:
            r += [f.strip() for f in re.findall(r".+?(?:\.\.\.(?=\s+[A-ZÀ-Ú])|(?<!\.\.)[.!?](?=\s|$)|$)", ln) if f.strip()]
    s = []
    for f in r:
        while not f.startswith("#"):
            c = next((m.end() for m in re.finditer(r",\s+(?:e )?", f) if CENA(f[m.end():]) and CENA(f[:m.start()]) and CENA(f[m.end():]) is not CENA(f[:m.start()])), None)
            if c is None and len(f) > 110:
                c = min((m.end() for m in re.finditer(r",\s+", f)), key=lambda x: abs(x - len(f) / 2), default=None)
            if not c:
                break
            s.append(f[:c].strip())
            f = f[c:]
        s.append(f)
    j = []                                                                 # frase curtinha junta com a vizinha, menos quando ela e a piada
    for f in s:
        if j and not f.startswith("#") and not j[-1].startswith("#") and len(f) < 30 and len(j[-1]) < 34 and CENA(j[-1]) and (not CENA(f) or CENA(f) is CENA(j[-1])):
            j[-1] += " " + f
        else:
            j.append(f)
    return j


PRONTAS = json.load(open(M + "/biblioteca/cenas_prontas.json"))


def CENA(f):
    return next((c for c in PRONTAS if re.search(c["gatilho"], f, re.I)), None)


def pronta(c, f):
    """Copia a cena e prende as marcas nas palavras da frase nova; palavra ausente vira uma fracao da fala."""
    limpa = [re.sub(r"[^\wÀ-ú]", "", w) for w in f.split()]
    troca = {}
    for k, (m, pad) in enumerate(c["marcas"].items()):
        w = next((w for w in limpa if re.fullmatch(pad, w, re.I)), None)
        troca[m] = w or f"{round(100 * (k + 1) / (len(c['marcas']) + 1))}%"
    t = re.sub(r'"@([a-zç]+)', lambda m: '"@' + troca[m[1]], json.dumps([c["dir"], c["sons"]], ensure_ascii=False))
    d, s = json.loads(t)
    return d, s


def montada(f, i, est):
    """Cena sem modelo: atores no lugar, olhando para quem importa, com gestos combinados pelo sentido."""
    L, k = est["lugar"], i % len(NEUTRO)
    ach = [g for g in GESTOS if re.search(g[0], f, re.I)] or [(None, NEUTRO[k], None, None)]
    el = [q for p, q in QUEM if re.search(p, f, re.I)]
    est["elenco"] = el or (est["elenco"] if est["resta"] > 0 else [])
    est["resta"] = 2 if el else est["resta"] - 1
    pos, at, ac = MARCA[L], [], []
    n = min(len(ach), 3)
    faz = "viz" if "viz" in est["elenco"] and re.match(r"(aí |então |mas |e )?(o |seu |um )*(vizinho|homem|grandalhão)", f, re.I) else "ele"
    for j, g in enumerate(ach[:3]):
        for m, nome in enumerate(g[1][:2]):
            ac.append([nome, f"@{round(100 * j / n + 45 / n * m)}%" + ("+0.1" if not j and not m else "")])
    vz = "viz" in est["elenco"]
    if "cao" in est["elenco"]:
        at.append(dict(q="cao", pos=[[0, pos["cao"]]], vira=[[0, .7]], abana=[[0, 1]], orelha=[[0, 0], ["@50%", -.3], ["@50%+0.3", 0]]))
    if vz:
        at.append(dict(q="viz", pos=[[0, pos["viz"]]], ang=[[0, -38]], acoes=[["mao_na_cintura", -1], ["bravo", -1]] + (ac if faz == "viz" else [["concordar", "@70%"]])))
    a0 = 48 if vz else [-14, 18, -26, 24][i % 4]
    at.append(dict(q="ele", pos=[[0, pos["ele"]]], ang=[[0, a0], ["@45%", a0], ["@45%+0.4", a0 * (.7 if vz else -.8)]], acoes=ac if faz == "ele" else [["surpresa", "@50%"], ["irritado", "@80%"]]))
    cx = (pos["ele"][0] + (pos["viz"][0] if vz else pos["ele"][0])) / 2
    cam = [[cx + [.5, -.4][i % 2], 1.3, 5.0 if vz else 4.0], [cx, 1.02, 0], 32]
    return dict(cena=L, camera=cam, atores=at, zoom=[[0, [1, .5, .45]], [5, [1.09, .5, .45], "reto"]]), [[ach[0][3], .3, .6, None]] if ach[0][3] else [], next((g[2] for g in ach if g[2]), None)


CLIMA = dict(sofa_em_paz="calmo", levanta_do_sofa="comico", cachorro_dispara="aventura", corre_atras="aventura", levanta_e_disfarca="comico", encontra_vizinho="tensao", devolve_cachorro="fofo", detalhe_dos_pes="misterio", perseguicao_final="circo")


def encenar(txt, titulo="", perfil="ARKIDIA_YOUTUBE_LONG"):
    est, P, mus, auto = dict(lugar="sala", elenco=[], resta=0, hora="dia"), [], [], 0
    for f in frases(txt):
        if f.startswith("#"):
            m = re.match(r"#\s*(lugar|hora)\s*:\s*(\w+)", f)
            if m:
                est[m[1]] = m[2].replace("ç", "c")
                est["resta"] = 0 if m[1] == "lugar" else est["resta"]
            continue
        i, c = len(P), CENA(f)
        ident = "".join(chr(97 + int(x)) for x in f"{i:03d}")
        for p, q in LUGAR:
            if not c and re.search(p, f, re.I):
                est["lugar"] = q
        if c:
            d, s = pronta(c, f)
            est["lugar"], so, cl = c["cena"], c["sobra"], CLIMA.get(c["nome"])
            auto += 1
        else:
            d, s, cl = montada(f, i, est)
            so = .3
        if est["hora"] != "dia":
            d["hora"] = est["hora"]
        if cl and (not mus or mus[-1][1] != cl):
            mus.append([ident, cl, .85])
        P.append(dict(id=ident, cena=est["lugar"], falas=[dict(quem="narrador", texto=f)], sobra=so, dir=copy.deepcopy(d), sons=s, origem=c["nome"] if c else "montada"))
    if not mus or mus[0][0] != P[0]["id"]:
        mus.insert(0, [P[0]["id"], "comico", .8])
    print(f"[ENCENADOR] {len(P)} planos: {auto} com cena pronta, {len(P) - auto} montados pelo sentido do texto")
    return dict(titulo=titulo, perfil=perfil, idioma="pt", fps=24, fim_preto=0, legenda="adulto", variacao=0, visual="2d", palco="historia", teste=True, vozes=dict(narrador=dict(mistura=dict(pm_alex=1), tom=0)), musica=mus, planos=P)


if __name__ == "__main__":
    ep = sys.argv[1]
    t = open(ep + "/roteiro.txt").read()
    json.dump(encenar(t, os.path.basename(os.path.abspath(ep))), open(ep + "/roteiro.json", "w"), ensure_ascii=False, separators=(",", ":"))
