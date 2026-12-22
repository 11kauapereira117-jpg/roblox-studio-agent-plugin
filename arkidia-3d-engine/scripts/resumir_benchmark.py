"""Junta os resultados do benchmark: resumir_benchmark.py /abs/artefatos /abs/saida. Usa colab.ssim contra o perfil aprovado."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colab  # noqa: E402

ent, sai = map(os.path.abspath, sys.argv[1:3])
os.makedirs(sai, exist_ok=True)
junto, res = os.path.join(ent, "aprovado_junto"), {}
os.makedirs(junto, exist_ok=True)
for a in sorted(glob.glob(ent + "/*/resultado.json")):
    r, d = json.load(open(a)), os.path.dirname(a)
    r["pasta"] = d + "/frames"
    if r["perfil"] == "aprovado":
        ini = int(re.search(r"-(\d+)$", d).group(1)) - 61
        for f in sorted(os.listdir(r["pasta"])):
            shutil.copy(os.path.join(r["pasta"], f), f"{junto}/frame_{ini + int(f[6:10]):04d}.png")
    res.setdefault(r["perfil"], []).append(r)
tab, imgs = [], []
for perfil, rs in res.items():
    m = {k: round(sum(x["media"][k] for x in rs) / len(rs), 3) for k in rs[0]["media"]}
    pasta = junto if perfil == "aprovado" else rs[0]["pasta"]
    tab.append(dict(perfil=perfil, resolucao=rs[0]["resolucao"], quadros=len(os.listdir(pasta)), media=m, nucleos=rs[0]["nucleos"],
                    memoria_mb=max(x["memoria_mb"] for x in rs), cpu_por_segundo=rs[0]["cpu_por_segundo"],
                    ssim=1.0 if perfil == "aprovado" else round(colab.ssim(pasta, junto), 4) if len(os.listdir(junto)) == 48 else None))
    imgs.append(pasta + "/frame_0041.png")
tab.sort(key=lambda r: -r["media"]["total"])
json.dump(tab, open(sai + "/resultado.json", "w"), indent=1)
for r in tab:
    print("[ARKIDIA]", json.dumps(r))
n = len(imgs)
print("[ARKIDIA] ordem da imagem:", list(res))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *sum((["-i", i] for i in imgs), []), "-filter_complex",
                "".join(f"[{i}]scale=480:-2[v{i}];" for i in range(n)) + "".join(f"[v{i}]" for i in range(n)) + f"hstack={n}", "-q:v", "3", sai + "/comparacao.jpg"], check=True)
