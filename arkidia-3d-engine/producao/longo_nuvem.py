"""Desenho do episodio longo em varias maquinas gratuitas do GitHub.

1. local:  python3 producao/longo.py EP ... --so_tempo  ;  python3 producao/longo_nuvem.py pronto EP OBRA   (guarda tempo e roteiro resolvidos em EP/pronto)
2. nuvem (para refazer so alguns planos: "so": ["abl", "aby"]):  mudar pedidos/longo.json e enviar -> .github/workflows/arkidia-longo.yml chama: longo_nuvem.py desenhar EP PARTE PARTES GODOT SAIDA
3. local (OBRA precisa ter a pasta falas/ criada no passo 1):  python3 producao/longo_nuvem.py montar EP OBRA PASTA_DOS_TAR PYTHON   (confere quadros, som, legenda e MP4)"""
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dividir(tempo, n):
    """Grupos de planos seguidos com quase o mesmo numero de quadros."""
    g, ac = [[] for _ in range(n)], 0
    for q in tempo["planos"]:
        g[min(n - 1, int((ac + q["quadros"] / 2) * n / tempo["total"]))].append((q["id"], ac, q["quadros"]))
        ac += q["quadros"]
    return g


def desenhar(ep, k, n, godot, saida):
    tempo = json.load(open(ep + "/pronto/tempo.json"))
    G = dividir(tempo, int(n))[int(k)] if k.isdigit() else [x for g in dividir(tempo, 1) for x in g if x[0] == k]      # letras = refazer so esse plano
    d = saida + "/obra/parte"
    os.makedirs(d, exist_ok=True)
    shutil.copytree(M + "/godot_longo", d + "/proj")
    shutil.copy(M + "/godot2d/traco.gd", d + "/proj/traco.gd")
    fonte = M + "/fontes/" + next(f for f in sorted(os.listdir(M + "/fontes")) if f.lower().endswith(".ttf"))
    a, b = G[0][1], G[-1][1] + G[-1][2]
    r = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24", godot, "--path", d + "/proj", "res://historia.tscn", "--rendering-driver", "opengl3", "--display-driver", "x11", "--audio-driver", "Dummy", "--write-movie", d + "/v.avi",
                        "--fixed-fps", str(tempo["fps"]), "--", "--tempo", ep + "/pronto/tempo.json", "--fonte", fonte, "--roteiro", ep + "/pronto/roteiro.json", "--saida", d + "/passos.json", "--inicio", str(a), "--fim", str(b)], capture_output=True, text=True, timeout=3000)
    erros = re.findall(r".*ERROR.*(?:\n +at.*)?", r.stdout + r.stderr)
    if r.returncode or erros:
        raise SystemExit("falhou: " + "; ".join(erros[:4]) + (r.stdout + r.stderr)[-600:])
    passos = json.load(open(d + "/passos.json"))
    pula = passos.pop("_pular", 0)
    cortes = ",".join(str(x[1] - a) for x in G[1:])
    os.makedirs(saida + "/planos")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", d + "/v.avi", "-vf", f"trim=start_frame={pula},setpts=PTS-STARTPTS,scale=in_range=full:out_range=tv,format=yuv420p", "-frames:v", str(b - a), "-c:v", "libx264", "-preset", "veryfast", "-crf", "13",
                    "-force_key_frames", "expr:eq(n,0)" + "".join(f"+eq(n,{x[1] - a})" for x in G[1:]), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    *(["-f", "segment", "-segment_frames", cortes, "-reset_timestamps", "1", saida + "/planos/%03d.mkv"] if cortes else [saida + "/planos/000.mkv"])], check=True)
    for i, (id_, _, _) in enumerate(G):
        os.rename(f"{saida}/planos/{i:03d}.mkv", f"{saida}/planos/{id_}.mkv")
    json.dump(passos, open(saida + "/planos/passos.json", "w"))
    with tarfile.open(f"{saida}/longo_{k.zfill(2)}.tar", "w") as t:
        t.add(saida + "/planos", ".")


def montar(ep, obra, tars, python, tamanho="1920x1080"):
    tempo, onde, passos = json.load(open(ep + "/pronto/tempo.json")), {}, {}
    for f in sorted(os.listdir(tars)):
        if f.endswith(".tar"):
            with tarfile.open(f"{tars}/{f}") as t:
                for m in t.getmembers():
                    n = os.path.basename(m.name)
                    if n == "passos.json":
                        for i, v in json.load(t.extractfile(m)).items():
                            passos[i] = sorted({int(x) for x in v.values()})
                    elif re.fullmatch(r"[a-z]{3}\.mkv", n):
                        d = onde[n[:3]] = f"{obra}/planos/{n[:3]}"
                        os.makedirs(d, exist_ok=True)
                        with open(d + "/plano.mkv", "wb") as s:
                            shutil.copyfileobj(t.extractfile(m), s)
    falta = [q["id"] for q in tempo["planos"] if q["id"] not in onde]
    if falta:
        raise SystemExit("faltam planos: " + ", ".join(falta))
    for i, d in onde.items():
        json.dump([[f, "pe"] for f in passos.get(i, [])], open(d + "/passos.json", "w"))
    json.dump(onde, open(obra + "/quadros.json", "w"))
    shutil.copy(ep + "/pronto/tempo.json", obra + "/tempo.json")
    fim = f"{obra}/{os.path.basename(os.path.abspath(ep))}_{tamanho}.mp4"
    subprocess.run([python, M + "/producao/montar.py", ep + "/pronto/roteiro.json", obra, fim], check=True)
    sys.path.insert(0, M + "/producao")
    import regras_crescimento
    regras_crescimento.depois(json.load(open(ep + "/pronto/roteiro.json")), tempo, fim, float(os.environ.get("ARKIDIA_SEGUNDOS", 0)))


def pronto(ep, obra):
    os.makedirs(ep + "/pronto", exist_ok=True)
    shutil.copy(obra + "/tempo.json", ep + "/pronto/tempo.json")
    json.dump(json.load(open(f"{obra}/{os.path.basename(os.path.abspath(ep))}/roteiro.json")), open(ep + "/pronto/roteiro.json", "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    {"desenhar": desenhar, "montar": montar, "pronto": pronto}[sys.argv[1]](*(os.path.abspath(x) if "/" in x else x for x in sys.argv[2:]))
