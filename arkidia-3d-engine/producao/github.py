"""Producao no GitHub Actions, sem ninguem conectado: um plano por maquina. Usado por .github/workflows/arkidia-producao.yml

github.py preparar EPISODIO TAMANHO   narracao, cenarios exportados e a lista de planos (saida "planos" do job)
github.py plano ID TAMANHO            renderiza um plano, com a mesma qualidade do episodio aprovado
github.py montar EPISODIO TAMANHO     confere todos os quadros e entrega o MP4
github.py sonda ID TAMANHO CPU        renderiza alguns quadros noutro tipo de maquina, para comparar"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.request

import colab
import episodio

W = os.environ["ARKIDIA_PASTA"]                # trabalho: vai inteiro de um job para o outro
os.makedirs(W, exist_ok=True)
VERSAO = "https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_"


def args(roteiro, tamanho):
    g = colab.carregar()
    a = episodio.argumentos([roteiro, "--pasta", W + "/obra", "--blender", g.blender.BLENDER, "--godot", g.GODOT, "--voz", W + "/voz", "--python", W + "/python/bin/python", "--tamanho", tamanho, "--limite", "2400"])
    return g, a


def saida(nome, valor):
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
        f.write(f"{nome}={valor}\n")


def resumo(txt):
    print(txt, flush=True)
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as f:
        f.write(txt + "\n\n")


def baixar(cmd, limite=150):
    """So baixa pacotes, entao pode ser cortado sem estragar nada: espelho preso e trocado pelo principal e tenta de novo."""
    for _ in range(4):
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, timeout=limite)
            return
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
            print("Pacotes: tentando de novo,", type(e).__name__, flush=True)
            subprocess.run("sed -i 's#http://azure.archive.ubuntu.com#http://archive.ubuntu.com#g' /etc/apt/sources.list /etc/apt/sources.list.d/* /etc/apt/apt-mirrors.txt 2>/dev/null", shell=True)
    raise episodio.Parada("A instalacao dos pacotes nao terminou.")


def so_godot(g):
    """Maquina de quadros nao precisa do Blender."""
    g.blender.preparar = lambda: None
    with open("/etc/apt/apt.conf.d/99arkidia", "w") as f:           # espelho lento: desiste e tenta de novo
        f.write('Acquire::Retries "4";\nAcquire::http::Timeout "20";\nAcquire::https::Timeout "20";\n')
    g.LIBS += ["mesa-vulkan-drivers", "ffmpeg"]
    baixar(["apt-get", "update", "-qq"])
    baixar(["apt-get", "install", "-y", "-qq", "--download-only", *g.LIBS])
    g.preparar()


def preparar(ep, tamanho):
    roteiro = f"{colab.MOTOR}/episodios/{ep}/roteiro.json"
    g, a = args(roteiro, tamanho)
    t = time.time()
    colab.instalar_voz(W)
    g.preparar()
    t1 = time.time()
    os.makedirs(a.pasta, exist_ok=True)
    episodio.voz(a, ep)
    tempo = json.load(open(a.pasta + "/tempo.json"))
    planos = episodio.planejar(a, tempo, tamanho)
    t2 = time.time()
    episodio.exportar(a, tempo, list(dict.fromkeys(p["cena"] for p in planos)))
    json.dump(planos, open(a.pasta + "/planos.json", "w"))
    saida("planos", json.dumps(sorted(planos, key=lambda p: -p["quadros"])))
    resumo(f"Preparo: instalacao {t1 - t:.0f} s, narracao {t2 - t1:.0f} s, exportacao {time.time() - t2:.0f} s. {len(planos)} planos, {tempo['total']} quadros.")


def plano(ident, tamanho):
    g, a = args("x/roteiro.json", tamanho)
    p = next(p for p in json.load(open(a.pasta + "/planos.json")) if p["id"] == ident)
    destino = f"{W}/plano"
    if not episodio.completo(destino, p["quadros"]):
        t = time.time()
        so_godot(g)
        t1 = time.time()
        a.tela = "xvfb"
        dia = argparse.Namespace(s=dict(placa="", uso=[], quadros=0), gravar=lambda: None)
        episodio.renderizar(a, "", tamanho, [p], dia, {"tela": "xvfb"})
        s = time.time() - t1
        shutil.rmtree(destino, ignore_errors=True)
        shutil.move(episodio.pasta_plano(a, tamanho, p), destino)
        resumo(f"Plano {ident}: {p['quadros']} quadros em {s:.0f} s ({s / p['quadros']:.2f} s por quadro), instalacao {t1 - t:.0f} s, {dia.s['placa']}")
    else:
        resumo(f"Plano {ident}: aproveitado do cache")


def montar(ep, tamanho):
    _, a = args(f"{colab.MOTOR}/episodios/{ep}/roteiro.json", tamanho)
    t = time.time()
    if not os.path.isfile(a.python):
        colab.instalar_voz(W)
    onde = {p["id"]: f"{W}/prontos/plano-{p['id']}" for p in json.load(open(a.pasta + "/planos.json"))}
    json.dump(onde, open(a.pasta + "/quadros.json", "w"))
    mp4 = f"{W}/final/{ep}_{tamanho.split('x')[0]}p.mp4"
    os.makedirs(os.path.dirname(mp4), exist_ok=True)
    resumo(episodio.motor.rodar([a.python, colab.AQUI + "/montar.py", a.roteiro, a.pasta, mp4], 3600).strip() + f" (montagem {time.time() - t:.0f} s)")


def sonda(ident, tamanho, n):
    """Mesmo plano noutra maquina: diz a placa, o tempo por quadro e guarda os quadros para comparar."""
    mac = platform.system() == "Darwin"
    d = W + "/sonda"
    os.makedirs(d, exist_ok=True)
    urllib.request.urlretrieve(VERSAO + ("macos.universal.zip" if mac else "linux.arm64.zip"), d + "/g.zip")
    subprocess.run(["unzip", "-q", "-o", d + "/g.zip", "-d", d], check=True)
    exe = d + ("/Godot.app/Contents/MacOS/Godot" if mac else "/Godot_v4.8-stable_linux.arm64")
    proj = d + "/projeto"
    shutil.copytree(colab.MOTOR + "/godot/projeto", proj, dirs_exist_ok=True)
    w, h = tamanho.split("x")
    c = open(proj + "/project.godot").read().replace("viewport_width=720", "viewport_width=" + w).replace("viewport_height=1280", "viewport_height=" + h)
    open(proj + "/project.godot", "w").write(c)
    p = next(p for p in json.load(open(W + "/obra/planos.json")) if p["id"] == ident)
    cena = f"{W}/obra/cenas/{p['cena']}"
    a0 = next(x for i, x, _ in json.load(open(cena + "/planos.json")) if i == ident)
    cmd = [exe, "--path", proj, "--rendering-driver", "metal" if mac else "vulkan", "--audio-driver", "Dummy", "--write-movie", d + "/v.avi", "--fixed-fps", "24", "--", "--cena", cena, "--saida", d + "/m.json",
           "--inicio", str(a0), "--fim", str(a0 + int(n) - 1), "--aquecer", "12"]
    if not mac:
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 2160x3840x24", *cmd]
    t = time.time()
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=1500)
    print(r.stdout[-6000:])
    if not os.path.isfile(d + "/m.json"):
        raise SystemExit(f"O Godot nao terminou ({r.returncode})")
    m = json.load(open(d + "/m.json"))
    resumo(f"Sonda {platform.system()} {platform.machine()}: {m['placa']}, {m['segundos_por_quadro']:.2f} s por quadro, total {time.time() - t:.0f} s para {n} quadros (e 12 de aquecimento)")
    for x in ("g.zip", "Godot.app", "projeto"):
        q = f"{d}/{x}"
        shutil.rmtree(q, ignore_errors=True) if os.path.isdir(q) else os.path.exists(q) and os.remove(q)


if __name__ == "__main__":
    try:
        globals()[{"preparar": "preparar", "plano": "plano", "montar": "montar", "sonda": "sonda"}[sys.argv[1]]](*sys.argv[2:])
    except episodio.Parada as e:
        raise SystemExit(str(e))
