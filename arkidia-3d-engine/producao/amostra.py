"""Quadros avulsos de um roteiro, para olhar antes de desenhar tudo (dentro da caixa do Godot).

python3 producao/amostra.py PASTA GRUPO TAMANHO plano:segundo plano:segundo ... [--sem-exportar]"""
import argparse
import glob
import json
import os
import subprocess
import sys

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, M + "/godot")
import rodar  # noqa: E402

FER = os.environ["ARKIDIA_FERRAMENTAS"]
pasta, grupo, tam, *pts = [x for x in sys.argv[1:] if not x.startswith("--")]
cena = f"{pasta}/{grupo}"
if "--sem-exportar" not in sys.argv:
    ids = [p["id"] for p in json.load(open(pasta + "/roteiro.json"))["planos"] if p["cena"] == grupo]
    r = subprocess.run([FER + "/blender/blender", "-b", "--factory-startup", "--python-exit-code", "1", "-P", M + "/godot/exportar_episodio.py", "--", "--roteiro", pasta + "/roteiro.json", "--tempo", pasta + "/tempo.json",
                        "--grupo", grupo, "--saida", cena, "--planos", ",".join(ids)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit((r.stdout + r.stderr)[-2500:])
    print([x for x in r.stdout.splitlines() if "ARKIDIA" in x][-3:])
fps, onde = json.load(open(pasta + "/tempo.json"))["fps"], {i: a for i, a, b in json.load(open(cena + "/planos.json"))}
fs = [onde[p.split(":")[0]] + round(float(p.split(":")[1]) * fps) for p in pts]
a = argparse.Namespace(pasta=cena, godot=FER + "/godot/Godot", limite=600, tela="xvfb")
for f in glob.glob(pasta + "/q[0-9][0-9].png"):
    os.remove(f)
os.makedirs(cena + "/s", exist_ok=True)
for f in glob.glob(cena + "/s/*"):
    os.remove(f)
r = rodar.godot(a, cena, "xvfb", cena + "/s/v.avi", cena + "/s/m.json", tam, "--lista", ",".join(map(str, fs)), "--perfil", os.environ.get("PERFIL", "alto"), "--aquecer", "12")
print(r["erros"], {k: v for k, v in r.items() if k in ('mediana', 'chamadas')})
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", cena + "/s/v.avi", cena + "/s/%04d.png"], check=True)
bons = [f"{cena}/s/{i + 1:04d}.png" for i, x in enumerate(r["valido"]) if x]
for k, x in enumerate(bons):
    os.rename(x, f"{pasta}/q{k:02d}.png")
if len(bons) > 1:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-start_number", "0", "-i", pasta + "/q%02d.png", "-frames:v", "1", "-vf", f"tile={len(bons)}x1", pasta + "/tira.png"], check=True)
