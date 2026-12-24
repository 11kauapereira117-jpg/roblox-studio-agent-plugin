"""ARKIDIA_YOUTUBE_LONG: episodio horizontal em ingles. Confere as regras, grava a voz, resolve as marcas "@palavra", desenha (Godot, em pedacos) e monta.

python3 producao/longo.py episodios/NOME --obra /abs/obra --python /abs/venv/python --voz /abs/modelos --godot /abs/Godot [--caixa imagem] [--tamanho 960x540] [--so 12,80,140]
"@palavra+0.2" em qualquer tempo do "dir" ou dos "sons" = instante em que a palavra e dita, contado do inicio do plano. --so: apenas desenha esses quadros (conferencia)."""
import argparse
import json
import os
import re
import subprocess
import sys
import time

import cinegrafista
import regras_crescimento
from alinhar import limpa

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolver(rot, tempo):
    """Troca "@palavra+x" por segundos dentro do plano; os sons viram a lista com hora marcada que a montagem ja usa."""
    ditas = [(limpa(w[0]), q["inicio"] + f["t"] + w[1]) for q in tempo["planos"] for f in q["falas"] for w in f["palavras"]]
    ini = {q["id"]: q["inicio"] for q in tempo["planos"]}
    sons = []
    for p in rot["planos"]:
        t0 = ini[p["id"]]

        def r(x):
            if isinstance(x, str) and x.startswith("@"):
                if x[1].isdigit():                                              # "@50%+0.2": fracao da fala, para quando a palavra pode nao existir
                    pc, soma = re.match(r"(\d+)%([+-].*)?$", x[1:]).groups()
                    d = [w for q in tempo["planos"] if q["id"] == p["id"] for f in q["falas"] for w in [(f["t"], f["t"] + f["palavras"][-1][1])]]
                    return round(d[0][0] + (d[-1][1] - d[0][0]) * int(pc) / 100 + float(soma or 0), 3)
                w, soma = re.match(r"([^+-]+)([+-].*)?$", x[1:]).groups()
                t = next((t for d, t in ditas if d == limpa(w) and t >= t0 - .05), None)
                if t is None:
                    raise SystemExit(f"plano {p['id']}: a palavra {w!r} nao e dita")
                return round(t - t0 + float(soma or 0), 3)
            return [r(y) for y in x] if isinstance(x, list) else {k: r(v) for k, v in x.items()} if isinstance(x, dict) else x
        p["dir"] = r(p["dir"])
        sons += [[round(t0 + s[1], 3), s[0], s[2], s[3]] for s in r(p.get("sons", []))]
    rot["pos"] = dict(sons=sorted(sons, key=lambda s: s[0]), silencios=rot.get("silencios", []), crescendos=rot.get("crescendos", []), cortes=rot.get("cortes_musica", []), efeitos=[])
    return rot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep")
    for n in ("obra", "python", "voz", "godot"):
        ap.add_argument("--" + n, required=True)
    ap.add_argument("--caixa")
    ap.add_argument("--tamanho", default="960x540")
    ap.add_argument("--partes", default="4")
    ap.add_argument("--so")
    ap.add_argument("--so_tempo", action="store_true", help="para depois de resolver tempos e cameras (o desenho roda em outras maquinas)")
    a = ap.parse_args()
    o, t = os.path.abspath(a.obra), time.time()
    ep = f"{o}/{os.path.basename(os.path.abspath(a.ep))}"
    os.makedirs(ep, exist_ok=True)
    rot = json.load(open(a.ep + "/roteiro.json"))
    regras_crescimento.antes(rot)
    if os.path.isdir(a.ep + "/narracao") and not os.path.exists(ep + "/narracao"):
        os.symlink(os.path.abspath(a.ep) + "/narracao", ep + "/narracao")
    json.dump(rot, open(ep + "/roteiro.json", "w"), ensure_ascii=False)
    if rot.get("narracao_inteira"):
        subprocess.run([a.python, "-c", "import sys,json;sys.path.insert(0,sys.argv[1]);import narracao_inteira as n;n.preparar(json.load(open(sys.argv[2])),sys.argv[3],sys.argv[4])", M + "/producao", ep + "/roteiro.json", os.path.abspath(a.ep), o], check=True)
    else:
        subprocess.run([a.python, M + "/producao/voz.py", ep + "/roteiro.json", o, a.voz + "/kokoro-v1.0.onnx", a.voz + "/voices-v1.0.bin"], check=True, capture_output=not a.so)
    tempo = json.load(open(o + "/tempo.json"))
    resolver(rot, tempo)
    if rot.get("palco") == "historia" and rot.get("camera_automatica", True):
        cinegrafista.cobrir(rot, tempo)
    json.dump(rot, open(ep + "/roteiro.json", "w"), ensure_ascii=False, indent=1)
    if a.so_tempo:
        return
    cmd = [sys.executable, M + "/producao/dois_d.py", ep, "--obra", o, "--python", a.python, "--voz", a.voz, "--godot", a.godot, "--motor", "godot_longo", "--tela", "1920x1080", "--tamanho", a.tamanho, "--partes", a.partes]
    if rot.get("palco"):
        cmd += ["--palco", rot["palco"]]
    if a.caixa:
        cmd += ["--caixa", a.caixa]
    if a.so:
        cmd += ["--so", a.so]
    subprocess.run(cmd, check=True)
    if not a.so:
        regras_crescimento.depois(rot, json.load(open(o + "/tempo.json")), f"{o}/{os.path.basename(ep)}_{a.tamanho}.mp4", time.time() - t)


if __name__ == "__main__":
    main()
