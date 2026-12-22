"""Render com placa de video no Google Colab. Usado por colab/ARKIDIA_GPU.ipynb.

python3 colab.py preparar | testar | benchmark | renderizar [--perfil X] | tudo
Tudo fica em /content/arkidia (ou ARKIDIA_PASTA). Repetir um comando reaproveita o que ja foi feito."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.environ.get("ARKIDIA_PASTA", "/content/arkidia")
URL = "https://download.blender.org/release/Blender5.0/blender-5.0.1-linux-x64.tar.xz"
SHA = "8019580ee1b7262e505f4196a00237ccf743c88d205b38d34201510676e60b09"
BLENDER = os.path.join(PASTA, "blender", "blender")
LIBS = "libxi6 libxkbcommon0 libsm6 libice6 libxrender1 libxxf86vm1 libxfixes3 libgl1 libegl1 libvulkan1 ffmpeg".split()
TRECHOS = ("rua", "corredor", "sala")
QUALIDADE_MINIMA = .90          # SSIM contra o perfil aprovado, mesmos quadros


def rodar(script, *args, gpu="", limite=3600):
    """Devolve (codigo, texto) do Blender sem janela."""
    cmd = [BLENDER, "-b", *(["--gpu-backend", gpu] if gpu else []), "--python-exit-code", "1", "-P", os.path.join(MOTOR, "scripts", script), "--", *map(str, args)]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=limite)
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired as e:
        return -1, f"Passou de {limite} s"


def erro(txt):
    ls = [l for l in txt.splitlines() if re.search(r"rror|Passou|cannot|unable", l, re.I) and "script failed" not in l]
    return (ls or txt.splitlines() or [""])[-1][:200]


def ler(nome, padrao=None):
    a = os.path.join(PASTA, nome)
    return json.load(open(a)) if os.path.isfile(a) else padrao


def gravar(nome, v):
    json.dump(v, open(os.path.join(PASTA, nome), "w"), indent=1)


def preparar():
    os.makedirs(PASTA, exist_ok=True)
    if os.geteuid() == 0:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["apt-get", "install", "-y", "-qq", *LIBS], check=True, stdout=subprocess.DEVNULL)
        # O Colab traz o driver NVIDIA sem registrar a placa para EGL e Vulkan, que o EEVEE precisa.
        for arq, lib, ver in (("/usr/share/glvnd/egl_vendor.d/10_nvidia.json", "libEGL_nvidia.so.0", None),
                              ("/usr/share/vulkan/icd.d/nvidia_icd.json", "libGLX_nvidia.so.0", "1.3.0")):
            if not os.path.exists(arq) and os.path.isdir("/usr/lib64-nvidia"):
                os.makedirs(os.path.dirname(arq), exist_ok=True)
                json.dump({"file_format_version": "1.0.0", "ICD": dict({"library_path": lib}, **({"api_version": ver} if ver else {}))}, open(arq, "w"))
    if not os.path.isfile(BLENDER):
        print("Baixando o Blender 5.0.1 oficial...")
        tar = os.path.join(PASTA, "blender.tar.xz")
        urllib.request.urlretrieve(URL, tar)
        if hashlib.sha256(open(tar, "rb").read()).hexdigest() != SHA:
            raise SystemExit("O arquivo do Blender veio corrompido. Rode de novo.")
        tmp = os.path.join(PASTA, "tmp")
        shutil.rmtree(tmp, ignore_errors=True)
        with tarfile.open(tar) as t:
            t.extractall(tmp, filter="tar")
        os.rename(os.path.join(tmp, os.listdir(tmp)[0]), os.path.dirname(BLENDER))
        os.remove(tar)
    print("Blender pronto.")


def testar():
    """Descobre o que a placa realmente aceita."""
    r = dict(placa="", eevee="", cycles="", motivos={})
    try:
        r["placa"] = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        pass
    for g in ("vulkan", "opengl"):
        cod, txt = rodar("testar_gpu.py", "eevee", gpu=g, limite=240)
        m = re.search(r"\[ARKIDIA\] eevee (.*)", txt)
        if cod == 0 and m and re.search("nvidia|tesla", m.group(1), re.I):
            r["eevee"] = g
            break
        r["motivos"]["eevee " + g] = ("sem placa: " + m.group(1)) if cod == 0 and m else erro(txt)
    for d in ("OPTIX", "CUDA"):
        cod, txt = rodar("testar_gpu.py", d, limite=400)
        if cod == 0:
            r["cycles"] = d
            break
        r["motivos"]["cycles " + d] = erro(txt)
    gravar("gpu.json", r)
    print("Placa:", r["placa"] or "NENHUMA", "\nEEVEE:", r["eevee"] or "nao funcionou", "\nCycles:", r["cycles"] or "nao funcionou")
    for k, v in r["motivos"].items():
        print("  -", k, "->", v)
    if not r["eevee"] and not r["cycles"]:
        raise SystemExit("Sem GPU. No menu do Colab: Ambiente de execucao > Alterar o tipo > GPU T4, e rode de novo.")
    return r


def candidatos(g):
    c = []
    if g["cycles"]:
        c += [("gpu_aprovado", "", g["cycles"]), ("gpu_medio", "", g["cycles"]), ("gpu_rapido", "", g["cycles"])]
    if g["eevee"]:
        c += [("eevee", g["eevee"], "CPU"), ("eevee_rapido", g["eevee"], "CPU")]
    return c


def ssim(a, b):
    cmd = ["ffmpeg", "-hide_banner", "-framerate", "24", "-i", a + "/frame_%04d.png", "-framerate", "24", "-i", b + "/frame_%04d.png",
           "-lavfi", "[0][1]scale2ref=flags=bicubic[x][y];[x][y]ssim", "-f", "null", "-"]
    m = re.search(r"All:([\d.]+)", subprocess.run(cmd, capture_output=True, text=True).stderr)
    return float(m.group(1)) if m else 0.0


def benchmark(quadros=48):
    g = ler("gpu.json") or testar()
    res, ref = [], None
    for perfil, backend, disp in candidatos(g):
        saida = os.path.join(PASTA, "bench", perfil)
        print(f"Medindo {perfil} ({quadros} quadros)...", flush=True)
        shutil.rmtree(saida, ignore_errors=True)
        cod, txt = rodar("benchmark.py", "--perfil", perfil, "--saida", saida, "--quadros", quadros, "--dispositivo", disp, gpu=backend, limite=1500)
        if cod:
            print("  falhou:", erro(txt))
            continue
        r = json.load(open(saida + "/resultado.json"))
        if ref is None:
            ref = saida + "/frames"
        r["ssim"] = 1.0 if ref == saida + "/frames" else ssim(saida + "/frames", ref)
        r["backend"], r["dispositivo"] = backend, disp
        res.append(r)
        print(f"  {r['media']['total']:.2f} s por quadro", flush=True)
    if not res:
        raise SystemExit("Nenhum perfil funcionou nesta placa.")
    bons = [r for r in res if r["ssim"] >= QUALIDADE_MINIMA]
    melhor = min(bons, key=lambda r: r["media"]["total"])
    gravar("benchmark.json", dict(placa=g["placa"], resultados=res, escolhido=melhor["perfil"]))
    print("\n=== COPIE DAQUI ===\nPlaca:", g["placa"])
    print("perfil          s/quadro  render  final  SSIM   RAM_MB | 2min   10min  30min (horas)")
    for r in res:
        t, m = r["media"]["total"], r["media"]
        h = [t * 24 * 60 * k / 3600 for k in (2, 10, 30)]
        print(f"{r['perfil']:<15} {t:7.2f} {m['render']:8.2f} {m['final'] + m['ruido']:6.2f} {r['ssim']:6.3f} {r['memoria_mb']:7d} | {h[0]:5.1f} {h[1]:7.1f} {h[2]:6.1f}")
    print("Escolhido:", melhor["perfil"], "\n=== ATE AQUI ===")
    return melhor


def renderizar(perfil=""):
    b = ler("benchmark.json")
    if not b:
        benchmark()
        b = ler("benchmark.json")
    r = next((x for x in b["resultados"] if x["perfil"] == (perfil or b["escolhido"])), None)
    if r is None:
        raise SystemExit("Esse perfil nao funcionou no benchmark: " + perfil)
    saida = os.path.join(PASTA, "video_" + r["perfil"])
    ini = time.time()
    for t in TRECHOS:
        print(f"Renderizando {t} com {r['perfil']}...", flush=True)
        cod, txt = rodar("gerar_aprovacao.py", "--trecho", t, "--saida", saida, "--perfil", r["perfil"], "--dispositivo", r["dispositivo"], gpu=r["backend"], limite=4 * 3600)
        if cod:
            raise SystemExit("Falhou: " + erro(txt) + "\nRode a celula de novo: ela continua de onde parou.")
    mp4 = os.path.join(PASTA, "arkidia_15s.mp4")
    tam = "x".join(map(str, r["resolucao"]))
    subprocess.run(["bash", os.path.join(MOTOR, "scripts", "exportar_mp4.sh"), saida + "/frames", mp4, "360", tam, "hqdn3d=1:1:2.5:2.5"], check=True)
    print(f"Video pronto em {(time.time() - ini) / 60:.1f} min: {mp4}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=("preparar", "testar", "benchmark", "renderizar", "tudo"))
    ap.add_argument("--perfil", default="")
    ap.add_argument("--quadros", type=int, default=48)
    a = ap.parse_args()
    if a.acao in ("preparar", "tudo"):
        preparar()
    if a.acao in ("testar", "tudo"):
        testar()
    if a.acao in ("benchmark", "tudo"):
        benchmark(a.quadros)
    if a.acao in ("renderizar", "tudo"):
        renderizar(a.perfil)
