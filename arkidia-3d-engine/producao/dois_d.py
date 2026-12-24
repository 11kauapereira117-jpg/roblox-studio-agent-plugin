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
    ap.add_argument("--motor", default="godot2d")
    ap.add_argument("--tela", default="1080x1920")
    ap.add_argument("--so", help="so conferir: numeros de quadros soltos, sem montar")
    ap.add_argument("--palco", help="cena do motor, quando nao e a principal")
    ap.add_argument("--partes", type=int, default=3)
    a = ap.parse_args()
    a.ep, o, T = os.path.abspath(a.ep), os.path.abspath(a.obra), {}
    os.makedirs(o, exist_ok=True)
    t = time.time()
    if not json.load(open(a.ep + "/roteiro.json")).get("narracao_inteira"):
        subprocess.run([a.python, M + "/producao/voz.py", a.ep + "/roteiro.json", o, a.voz + "/kokoro-v1.0.onnx", a.voz + "/voices-v1.0.bin"], check=True, capture_output=True)
    T["voz"], t = round(time.time() - t, 1), time.time()
    tempo = json.load(open(o + "/tempo.json"))
    fonte = M + "/fontes/" + next(f for f in sorted(os.listdir(M + "/fontes")) if f.lower().endswith(".ttf"))
    n, ps, w, g = tempo["total"], [], a.partes, os.path.realpath(a.godot)
    so = [int(x) for x in a.so.split(",")] if a.so else None
    w = min(w, len(so)) if so else w
    for k in range(w):
        d = f"{o}/parte{k}"
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(f"{M}/{a.motor}", d + "/proj")
        shutil.copy(M + "/godot2d/traco.gd", d + "/proj/traco.gd")
        c = ["xvfb-run", "-a", "-s", f"-screen 0 {a.tela}x24", g, "--path", d + "/proj", *([f"res://{a.palco}.tscn"] if a.palco else []), "--rendering-driver", "opengl3", "--display-driver", "x11", "--audio-driver", "Dummy", "--write-movie", d + "/v.avi",
             "--fixed-fps", str(tempo["fps"]), "--", "--tempo", o + "/tempo.json", "--fonte", fonte, "--roteiro", a.ep + "/roteiro.json", "--saida", d + "/passos.json", "--inicio", str(n * k // w), "--fim", str(n if so else n * (k + 1) // w)]
        if so:
            c += ["--lista", ",".join(map(str, so[k::w]))]
        if a.caixa:
            c = ["docker", "run", "--rm", "--init", "--name", f"ark_{os.getpid()}_{k}", "--entrypoint", "", "-e", "HOME=/tmp", "-v", f"{M}:{M}:ro", "-v", f"{os.path.dirname(g)}:{os.path.dirname(g)}:ro", "-v", f"{o}:{o}", a.caixa, *c]
        ps.append((k, subprocess.Popen(c, stdout=open(d + "/log", "w"), stderr=subprocess.STDOUT)))
    passos, pular = {}, {}
    for k, p in ps:
        d = f"{o}/parte{k}"
        ruim, limite = None, time.time() + 900
        while ruim is None:                                               # erro no codigo do palco nao fecha o Godot sozinho: para na hora
            time.sleep(.3)
            ruim = p.poll()
            if ruim is None and (time.time() > limite or "SCRIPT ERROR" in open(d + "/log").read()):
                for x, y in ps:
                    subprocess.run(["docker", "kill", f"ark_{os.getpid()}_{x}"], capture_output=True) if a.caixa else y.terminate()
                ruim = 1
        erros = re.findall(r".*ERROR.*(?:\n +at.*)?", open(d + "/log").read())
        if ruim or erros:
            raise SystemExit(f"parte {k} falhou: " + "; ".join(erros[:3]))
        ps_ = json.load(open(d + "/passos.json"))
        pular[k] = ps_.pop("_pular", 0)                                  # quadros gravados enquanto o cenario era fotografado
        for x, v in ps_.items():
            passos.setdefault(x, set()).update(int(q) for q in v.values())
    if so:
        for k in range(w):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{o}/parte{k}/v.avi", "-vf", f"trim=start_frame={pular[k]},setpts=PTS-STARTPTS", "-frames:v", str(len(so[k::w])), f"{o}/parte{k}/c%02d.jpg"], check=True)
            for i, x in enumerate(so[k::w]):
                os.replace(f"{o}/parte{k}/c{i + 1:02d}.jpg", f"{o}/conf_{x:05d}.jpg")
        return
    T["desenho"], t = round(time.time() - t, 1), time.time()
    shutil.rmtree(o + "/todos", ignore_errors=True)
    os.makedirs(o + "/todos")
    ds, ini = [], 0
    for k in range(w):                                                    # desenhado no dobro e reduzido: contorno liso
        ds.append(subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", f"{o}/parte{k}/v.avi", "-vf", f"trim=start_frame={pular[k]},setpts=PTS-STARTPTS,scale={a.tamanho.replace('x', ':')}:flags=area", "-q:v", "1", "-frames:v", str(n * (k + 1) // w - n * k // w),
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
