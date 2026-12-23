"""PERFIL 2D ARTICULADO: roteiro.json -> voz -> Godot 2D (pedacos em paralelo) -> a mesma montagem do 3D (som, legenda, MP4).

python3 producao/dois_d.py episodios/NOME --obra /abs/obra --python /abs/venv/python --voz /abs/modelos [--caixa imagem_docker] --godot /abs/Godot"""
import argparse
import json
import os
import re
import shutil
import subprocess
import time

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep")
    for n in ("obra", "python", "voz", "godot"):
        ap.add_argument("--" + n, required=True)
    ap.add_argument("--caixa")
    ap.add_argument("--tamanho", default="540x960")
    ap.add_argument("--partes", type=int, default=3)
    a = ap.parse_args()
    a.ep, o, T = os.path.abspath(a.ep), os.path.abspath(a.obra), {}
    os.makedirs(o, exist_ok=True)
    t = time.time()
    subprocess.run([a.python, M + "/producao/voz.py", a.ep + "/roteiro.json", o, a.voz + "/kokoro-v1.0.onnx", a.voz + "/voices-v1.0.bin"], check=True, capture_output=True)
    T["voz"], t = round(time.time() - t, 1), time.time()
    tempo = json.load(open(o + "/tempo.json"))
    fonte = M + "/fontes/" + next(f for f in sorted(os.listdir(M + "/fontes")) if f.lower().endswith(".ttf"))
    n, ps, w, g = tempo["total"], [], a.partes, os.path.realpath(a.godot)
    for k in range(w):
        d = f"{o}/parte{k}"
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(M + "/godot2d", d + "/proj")
        c = ["xvfb-run", "-a", "-s", "-screen 0 1080x1920x24", g, "--path", d + "/proj", "--rendering-driver", "opengl3", "--display-driver", "x11", "--audio-driver", "Dummy", "--write-movie", d + "/v.avi",
             "--fixed-fps", str(tempo["fps"]), "--", "--tempo", o + "/tempo.json", "--fonte", fonte, "--saida", d + "/passos.json", "--inicio", str(n * k // w), "--fim", str(n * (k + 1) // w)]
        if a.caixa:
            c = ["docker", "run", "--rm", "--init", "--entrypoint", "", "-e", "HOME=/tmp", "-v", f"{M}:{M}:ro", "-v", f"{os.path.dirname(g)}:{os.path.dirname(g)}:ro", "-v", f"{o}:{o}", a.caixa, *c]
        ps.append((k, subprocess.Popen(c, stdout=open(d + "/log", "w"), stderr=subprocess.STDOUT)))
    passos = {}
    for k, p in ps:
        d = f"{o}/parte{k}"
        try:
            ruim = p.wait(900)
        except subprocess.TimeoutExpired:
            p.kill()
            ruim = 1
        erros = re.findall(r".*ERROR.*", open(d + "/log").read())
        if ruim or erros:
            raise SystemExit(f"parte {k} falhou: " + "; ".join(erros[:3]))
        for x, v in json.load(open(d + "/passos.json")).items():
            passos.setdefault(x, set()).update(int(q) for q in v.values())
    T["desenho"], t = round(time.time() - t, 1), time.time()
    shutil.rmtree(o + "/todos", ignore_errors=True)
    os.makedirs(o + "/todos")
    ds, ini = [], 0
    for k in range(w):                                                    # desenhado no dobro e reduzido: contorno liso
        ds.append(subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", f"{o}/parte{k}/v.avi", "-vf", f"scale={a.tamanho.replace('x', ':')}:flags=area", "-q:v", "1", "-frames:v", str(n * (k + 1) // w - n * k // w),
                                    "-start_number", str(n * k // w + 1), o + "/todos/%05d.jpg"]))
    if any(p.wait() for p in ds):
        raise SystemExit("falha ao separar quadros")
    onde = {}
    for q in tempo["planos"]:
        d = onde[q["id"]] = f"{o}/planos/{q['id']}"
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        for i in range(1, q["quadros"] + 1):
            os.rename(f"{o}/todos/{ini + i:05d}.jpg", f"{d}/{i:05d}.jpg")
        ini += q["quadros"]
        json.dump([[f, "pe"] for f in sorted(passos.get(q["id"], []))], open(d + "/passos.json", "w"))
    json.dump(onde, open(o + "/quadros.json", "w"))
    fim = f"{o}/{os.path.basename(a.ep)}_{a.tamanho}.mp4"
    subprocess.run([a.python, M + "/producao/montar.py", a.ep + "/roteiro.json", o, fim], check=True)
    T["montagem"] = round(time.time() - t, 1)
    print(json.dumps(T), fim)


if __name__ == "__main__":
    main()
