"""Trava de qualidade da V3.4 (numeros aprovados em regua34.json).
  python regressao34.py contato PASTA_DOS_LOGS                le as linhas MEDE34 (folha.sh com "--medir 1")
  python regressao34.py video VIDEO EP.json                   quadros, tamanho, preto, imagem parecida com a aprovada
  python regressao34.py aprovar VIDEO EP.json PASTA_DOS_LOGS  so depois do "aprovado" do usuario
Saida 1 = reprovado. Numero nao aprova arte: a folha de quadros continua sendo olhada."""
import glob, json, math, os, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); ARQ = AQ + "/regua34.json"
LIM = {"pe": .012, "joelho": .012, "mao": .06, "corpo": .03}; FUNDO = (.150, .190); PERTO = .50      # metros; PERTO = distancia minima entre dois troncos
FAIXA = {"brilho": (.80, 1.25), "contraste": (.80, 1.30), "cor": (.75, 1.30), "nitidez": (.75, 1.8), "detalhe": (.70, 1.9), "movimento": (.45, 2.2)}
def ler(pasta):
    o = {}
    for f in glob.glob(pasta + "/*.log"):
        for l in open(f, errors="ignore"):
            if l.startswith("MEDE34 "): d = json.loads(l[7:]); o[d["plano"], d["t"], d["quem"]] = d
    return list(o.values())
def contato(L):
    R = []; Q = {}
    if not L: return ["nenhuma medida: rode folha.sh com --medir 1"]
    for d in L:
        w = f"{d['plano'] + d['t']:.2f} s, {d['quem']}: "
        R += [w + f"{k} fora do lugar {d[k] * 100:.1f} cm" for k, m in LIM.items() if d.get(k, 0) > m]
        if d["fundo"] < 9 and not FUNDO[0] <= d["fundo"] <= FUNDO[1]: R.append(w + ("joelho flutuando" if d["fundo"] > FUNDO[1] else "joelho dentro do chao") + f" ({d['fundo']:.2f})")
        Q.setdefault((d["plano"], d["t"]), []).append(d)
    for (p, t), G in Q.items():
        for i, a in enumerate(G):
            for b in G[i + 1:]:
                if math.dist(a["q"][::2], b["q"][::2]) < PERTO * (a["esc"] + b["esc"]) / 2: R.append(f"{p + t:.2f} s: {a['quem']} e {b['quem']} no mesmo lugar")
    return R
def arquivo(v):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", v], capture_output=True, text=True, check=True).stdout)["streams"][0]
    return j["width"], j["height"], j["r_frame_rate"], int(j["nb_read_frames"])
def compara(im, base): return [f"{k}: {im[k]} (aprovado {base[k]}, aceito {a * base[k]:.1f} a {b * base[k]:.1f})" for k, (a, b) in FAIXA.items() if not a * base[k] <= im[k] <= b * base[k]]
def video(v, ep):
    sys.path.insert(0, AQ + "/../padrao"); import padrao
    from direcao34 import conferir
    d = json.load(open(ep)); w, h, r, n = arquivo(v); R = [f"{t} s: {m}" for g, t, m in conferir(d) if g == "ERRO"]; im = padrao.imagem(v, 24)
    if (w, h, r) != (1080, 1920, "30/1"): R.append(f"formato {w}x{h} {r}")
    if n != round(d["dur"] * 30): R.append(f"{n} quadros, esperado {round(d['dur'] * 30)}")
    return R + (compara(im, json.load(open(ARQ))["imagem"]) if os.path.exists(ARQ) else []), im
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "contato": L = ler(a[0]); R = contato(L); print(len(L), "medidas")
    elif m == "video": R, im = video(*a); print(im)
    else:
        L = ler(a[2]); R = contato(L); _, im = video(*a[:2])
        if not R: json.dump({"imagem": im, "contato": {k: round(max(d.get(k, 0) for d in L), 4) for k in LIM}, "medidas": len(L)}, open(ARQ, "w"), indent=1)
    print("\n".join("REPROVADO " + x for x in R) or "DENTRO DA REGUA V3.4 (falta o olho humano)"); sys.exit(bool(R))
