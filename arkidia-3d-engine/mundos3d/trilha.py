"""Trilha automatica do WORLDS 3D: le o roteiro com os tempos, escolhe 2 ou 3 musicas da biblioteca local e troca so o som do video pronto.
Uso: python trilha.py NARRACAO.wav PISTAS.json VIDEO.mp4 SAIDA.mp4 [--so-escolher]
PISTAS: legendas [[ini, fim, "TEXTO"]], sons [[t, nome, volume, lado]]. Opcional "trilha_fixa": [[ini, "nome da faixa"], ...] manda na escolha.
Imagem copiada sem recomprimir. SAIDA_creditos.txt: o que colar na descricao, se alguma faixa pedir credito."""
import json, os, re, subprocess, sys, unicodedata
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI + "/../producao")
import horror as H
SR = H.SR
CLIMAS = ["natal", "curiosidade", "comedia", "aventura", "tensao_leve", "comemoracao", "surpresa"]
PISTAS = {  # comeco de palavra -> clima (sem acento). Numero: forca
 "natal": "natal:3 panetone:2 noel:3 ceia:2 rena:2 chocotone:2 presente:1 neve:1",
 "curiosidade": "vivemos:1 moram:1 morar:1 cidade:1 existe:1 segredo:2 imagine:2 descobr:1 misteri:2 estranh:2 por_que:1",
 "comedia": "fugi:2 bombo:2 insetos:3 prato:1 infelizmente:1 vizinho:2 garagem:1 prefeito:1 grit:1 ridicul:2 crianca:1 empurr:1",
 "aventura": "construi:2 viagem:2 viaj:2 explor:2 caminho:1 corre:1 plano:1 ideia:2 jornada:2",
 "tensao_leve": "repente:3 desaparec:3 balanc:2 faca:3 gigante:1 dividi:2 sobreviv:1 calmos:1 perd:1 problema:1 perig:2 meio:1 enorme:1",
 "comemoracao": "funcionou:4 livres:4 finalmente:2 venc:3 festa:1 novas:1 abrimos:2 elegemos:2 consegui:3",
 "surpresa": "so_que:4 seguinte:2 descobrimos:3 caido:2 mudar:2 acho:1 doados:2 entao:1 dentro_de_uma_caixa:3"}
LEX = {c: [(k.replace("_", " "), int(v)) for k, v in (p.split(":") for p in t.split())] for c, t in PISTAS.items()}
VIZINHO = {("natal", "curiosidade"): .7, ("natal", "aventura"): .5, ("natal", "comemoracao"): .8, ("natal", "comedia"): .3, ("comedia", "tensao_leve"): .8, ("tensao_leve", "comedia"): .8,
           ("comedia", "curiosidade"): .6, ("curiosidade", "comedia"): .5, ("comemoracao", "aventura"): .7, ("aventura", "comemoracao"): .7, ("surpresa", "comedia"): .6, ("comedia", "surpresa"): .4}
limpo = lambda t: " " + re.sub(r"[^a-z0-9 ]+", " ", unicodedata.normalize("NFD", t.lower().replace("|", " ").replace("*", "")).encode("ascii", "ignore").decode()) + " "


def notas(L):
    """Nota de cada clima em cada legenda; as expressoes podem atravessar duas legendas seguidas."""
    N = np.zeros((len(L), len(CLIMAS)))
    T = [re.sub(" +", " ", limpo(x[2])) for x in L]
    for i in range(len(L)):
        dois = T[i] + (T[i + 1][1:] if i + 1 < len(L) else "")
        for c, ps in LEX.items():
            N[i, CLIMAS.index(c)] = sum(f for k, f in ps if (i_ := dois.find(" " + k)) >= 0 and i_ < len(T[i]) - 1)
    return N


def escolher(L, d, tema=None, trocas=3):
    """Divide a historia em ate trocas+1 trechos. Trocar custa caro; cada trecho dura no minimo 11 s; abre com o tema; o fim puxa surpresa comica."""
    N = notas(L); tot = N.sum(0)
    tema = tema or ("natal" if tot[0] >= 3 else CLIMAS[1 + int(np.argmax(tot[1:3]))])
    N[:, CLIMAS.index(tema)] += .35                                          # o tema e o clima padrao da historia
    ult = [i for i, x in enumerate(L) if x[0] > d - 16]; N[ult, CLIMAS.index("surpresa")] += .8
    M = N.copy()
    for (a, b), v in VIZINHO.items():
        M[:, CLIMAS.index(a)] += v * N[:, CLIMAS.index(b)]
    ini = [i for i, x in enumerate(L) if i == 0 or x[0] - L[i - 1][1] > -.001 and re.search(r"^( e | mas | so que | de repente | quando | finalmente | funcionou| meu | uma faca| construimos| ele )", limpo(x[2])) or i and x[0] - L[i - 1][1] > .12]
    ac = np.vstack([np.zeros(len(CLIMAS)), np.cumsum(M, 0)]); fim = len(L); t = lambda i: L[i][0] if i < fim else d
    melhor = (-1e9, None)
    def anda(i, partes, s):
        nonlocal melhor
        for j in [k for k in ini if k > i] + [fim]:
            if t(j) - t(i) < 11 and not (i == 0 and j == fim): continue
            for c, nome in enumerate(CLIMAS):
                if (not partes and nome != tema) or (partes and nome == partes[-1][1]): continue
                novo = partes + [(i, nome)]; v = s + ac[j, c] - ac[i, c] - (0 if not partes else 3 if nome in [p[1] for p in partes] else 5)
                if len({p[1] for p in novo}) > 3: continue
                if j == fim: melhor = max(melhor, (v, novo), key=lambda z: z[0])
                elif len(novo) <= trocas: anda(j, novo, v)
    anda(0, [], 0)
    return [[round(t(i), 2) if i else 0.0, c] for i, c in melhor[1]]


def faixa(cat, clima, usadas):
    """Primeiro as que tem esse clima como principal; empate: sem exigencia de credito; depois a ordem do catalogo (as preferidas primeiro)."""
    v = [(f["categorias"].index(clima), f["licenca"] != "CC0", k, n) for k, (n, f) in enumerate(cat.items()) if clima in f["categorias"] and n not in usadas]
    return min(v)[3]


def tocar(f, nome, d, ini=None):
    x, r = sf.read(f"{AQUI}/trilha/{nome}.ogg"); g = np.gcd(r, SR); x = resample_poly(x, SR // g, r // g, axis=0)
    x = sosfilt(butter(2, 160, "highpass", fs=SR, output="sos"), x, axis=0)                          # grave que o celular nao toca so rouba volume
    x = sosfilt(butter(2, 7500, "lowpass", fs=SR, output="sos"), x, axis=0)
    a = int((f["entrada"] if ini is None else ini) * SR); n = int(d * SR); y = x[a:]; k = int(1.0 * SR); e = np.sqrt(np.linspace(0, 1, k))[:, None]
    while len(y) < n:                                                                                  # volta ao comeco com emenda suave
        y = np.vstack([y[:-k], y[-k:] * e[::-1] + x[:k] * e, x[k:]])
    return y[:n]


def misturar(narr, P, d, cat):
    t, v, _ = H.mixar(narr, {k: x for k, x in P.items() if k != "musica"}, d); n = len(t)              # voz e efeitos: exatamente os de antes
    plano = P.get("trilha_fixa"); partes, usadas = [], {}
    if plano:
        partes = [[a, None, nome] for a, nome in plano]
    else:
        for a, c in escolher(P["legendas"], d, P.get("tema")):
            usadas.setdefault(c, faixa(cat, c, usadas.values())); partes.append([a, c, usadas[c]])
    fala = np.abs(v) > .05; rv = np.sqrt((v[fala] ** 2).mean()); m = np.zeros((n, 2)); X = 1.6         # X: segundos de passagem entre musicas
    ja = {}
    for i, p in enumerate(partes):
        a = max(0, p[0] - X * .6) if i else 0; b = min(d, partes[i + 1][0] + X * .4) if i + 1 < len(partes) else d
        y = tocar(cat[p[2]], p[2], b - a, ja.get(p[2])); ja[p[2]] = cat[p[2]]["entrada"] + (b - a)
        ja[p[2]] = ja[p[2]] if ja[p[2]] < cat[p[2]]["segundos"] - 15 else None
        y /= np.percentile(np.abs(y), 99.8)                                                            # 1,0 = amplitude cheia da gravacao
        q = int(.5 * SR); mv = np.sqrt(np.maximum(1e-9, np.convolve((y ** 2).mean(1)[::480], np.ones(200) / 200, "same"))); ref = np.sqrt((y ** 2).mean())
        y *= np.interp(np.arange(len(y)) / 480, np.arange(len(mv)), np.clip((ref / mv) ** .5, .7, 1.5))[:, None]   # trechos baixos sobem, altos descem
        g = float(np.clip(rv * 10 ** (-14 / 20) / np.sqrt((y ** 2).mean()), .08, .12)); p.append(round(g, 3))    # uns 17 dB abaixo da voz durante a fala, sempre entre 8% e 12%
        k = int(X * SR); s = np.sin(np.linspace(0, np.pi / 2, k))[:, None]
        if i: y[:k] *= s
        else: y[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
        if i + 1 < len(partes): y[-k:] *= s[::-1]
        else: y[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
        j = int(a * SR); y = np.tanh(y[:n - j] * .9) / .9; m[j:j + len(y)] += y * g
    env = sosfilt(butter(1, 3, "lowpass", fs=SR, output="sos"), np.abs(v)); m *= (1.15 - .30 * np.clip(env / .10, 0, 1))[:, None]   # respira nas pausas, cede na fala
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    med = dict(voz_acima_da_musica_db=[round(float(db(v[(s := slice(int(p[0] * SR), int((partes[i + 1][0] if i + 1 < len(partes) else d) * SR)))][fala[s]]) - db(m[s].mean(1)[fala[s]])), 1) for i, p in enumerate(partes)],
               musica_no_1o_meio_segundo_db=round(float(db(m[:SR // 2])), 1), maior_silencio_da_musica_s=round(max([len(z) for z in "".join("1" if q else "0" for q in np.abs(m[:n // 480 * 480]).max(1).reshape(-1, 480).max(1) < .002).split("0")]) * 480 / SR, 2))
    return np.clip(t + m, -1, 1), partes, med


if __name__ == "__main__":
    narr, pi, vid, sai = sys.argv[1:5]; P = json.load(open(pi)); cat = json.load(open(AQUI + "/trilha/catalogo.json")); i = sf.info(narr)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid], capture_output=True, text=True).stdout)
    if "--so-escolher" in sys.argv:
        print(escolher(P["legendas"], d, P.get("tema"))); sys.exit()
    t, partes, med = misturar(narr, P, d, cat); w = sai[:-4] + "_som.wav"; sf.write(w, t, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", H.volume_final(w, {"limpo": True}), "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-metadata:s:a:0", "language=por", "-movflags", "+faststart", "-t", f"{d:.3f}", sai], check=True); os.remove(w)
    for a, c, nome, g in partes: print(f"{a:6.2f}s  {c or 'fixa':12s} {nome:20s} volume {g:.0%}  {cat[nome]['licenca']}")
    print(med); cr = sorted({f"\"{cat[p[2]]['titulo']}\" por {cat[p[2]]['autor']}, licenca {cat[p[2]]['licenca']}: {cat[p[2]]['origem']}" for p in partes if cat[p[2]]["licenca"] != "CC0"})
    open(sai[:-4] + "_creditos.txt", "w").write("\n".join(["Musica (alterada: recorte e volume):"] + cr) + "\n" if cr else "Nenhuma faixa exige credito.\n")
