"""Render com placa de video no Google Colab. Usado por colab/ARKIDIA_GPU.ipynb.

python3 colab.py preparar | testar | benchmark | renderizar [--perfil X] [--drive /pasta]
renderizar nao exige benchmark: solta o trabalho em segundo plano e mostra o andamento. Repetir a chamada
reencontra o trabalho em curso ou continua do ultimo quadro salvo no Drive.
Tudo fica em /content/arkidia (ou ARKIDIA_PASTA). Repetir um comando reaproveita o que ja foi feito."""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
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
    if os.geteuid() == 0 and not globals().get("sem_apt"):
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
    res = []
    # Rapidos primeiro: se a sessao cair, os numeros que mais importam ja existem. O aprovado fecha como referencia.
    for perfil, backend, disp in sorted(candidatos(g), key=lambda c: c[0] == "gpu_aprovado"):
        saida = os.path.join(PASTA, "bench", perfil)
        feito = saida + "/resultado.json"
        if not (os.path.isfile(feito) and json.load(open(feito))["quadros"] == quadros):
            print(f"Medindo {perfil} ({quadros} quadros)...", flush=True)
            shutil.rmtree(saida, ignore_errors=True)
            cod, txt = rodar("benchmark.py", "--perfil", perfil, "--saida", saida, "--quadros", quadros, "--dispositivo", disp, gpu=backend, limite=1800)
            if cod:
                print("  falhou:", erro(txt), flush=True)
                continue
        r = json.load(open(feito))
        r["backend"], r["dispositivo"], r["pasta"] = backend, disp, saida + "/frames"
        res.append(r)
        print(f"  {perfil}: {r['media']['total']:.2f} s por quadro", flush=True)
    if not res:
        raise SystemExit("Nenhum perfil funcionou nesta placa.")
    ref = next((r for n in ("gpu_aprovado", "gpu_medio") for r in res if r["perfil"] == n), res[0])
    for r in res:
        r["ssim"] = 1.0 if r is ref else ssim(r["pasta"], ref["pasta"])
    bons = [r for r in res if r["ssim"] >= QUALIDADE_MINIMA]
    melhor = min(bons, key=lambda r: r["media"]["total"])
    gravar("benchmark.json", dict(placa=g["placa"], resultados=res, escolhido=melhor["perfil"]))
    print("\n=== COPIE DAQUI ===\nPlaca:", g["placa"])
    print("perfil          s/quadro  render  final  SSIM   RAM_MB | 2min   10min  30min (horas)")
    for r in res:
        t, m = r["media"]["total"], r["media"]
        h = [t * 24 * 60 * k / 3600 for k in (2, 10, 30)]
        print(f"{r['perfil']:<15} {t:7.2f} {m['render']:8.2f} {m['final'] + m['ruido']:6.2f} {r['ssim']:6.3f} {r['memoria_mb']:7d} | {h[0]:5.1f} {h[1]:7.1f} {h[2]:6.1f}")
    print("Referencia de qualidade:", ref["perfil"])
    n, meio = len(res), max(1, quadros - 7)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *sum((["-i", f"{r['pasta']}/frame_{meio:04d}.png"] for r in res), []), "-filter_complex",
                    "".join(f"[{i}]scale=360:640[v{i}];" for i in range(n)) + "".join(f"[v{i}]" for i in range(n)) + (f"hstack={n}" if n > 1 else "null"),
                    "-frames:v", "1", os.path.join(PASTA, "comparacao.png")])
    print("Imagem, da esquerda para a direita:", ", ".join(r["perfil"] for r in res))
    print("Escolhido:", melhor["perfil"], "\n=== ATE AQUI ===")
    return melhor


def versao():
    """Muda quando personagens, cenarios ou animacao mudam: nunca mistura quadros de versoes diferentes."""
    h = hashlib.sha256()
    for a in sorted(glob.glob(os.path.join(MOTOR, "arkidia", "*.py"))):
        h.update(open(a, "rb").read())
    return h.hexdigest()[:6]


def inteiro(a):
    """PNG completo? Uma queda no meio da gravacao deixa o arquivo cortado."""
    try:
        with open(a, "rb") as f:
            if f.read(8) != b"\x89PNG\r\n\x1a\n":
                return False
            f.seek(-12, 2)
            return f.read()[4:8] == b"IEND"
    except OSError:
        return False


def copiar(de, para):
    shutil.copyfile(de, para + ".parcial")
    os.replace(para + ".parcial", para)


def quadros_em(pasta):
    return {os.path.basename(a) for a in glob.glob(pasta + "/frame_????.png") if inteiro(a)}


def ligacao(perfil):
    """(backend, dispositivo) para o perfil, conforme o que a placa aceitou em testar."""
    g = ler("gpu.json") or testar()
    tipo = "eevee" if perfil.startswith("eevee") else "cycles"
    if not g[tipo]:
        raise SystemExit(f"Esta placa nao aceitou {tipo}. Escolha outro perfil.")
    return (g["eevee"], "CPU") if tipo == "eevee" else ("", g["cycles"])


def trabalho(perfil, drive, processos):
    """Renderiza o que falta, copia cada quadro para o Drive e monta o MP4."""
    backend, disp = ligacao(perfil)
    nome = f"arkidia_15s_{perfil}_{versao()}"
    local, fixo = os.path.join(PASTA, nome, "frames"), os.path.join(drive, nome, "frames")
    os.makedirs(local, exist_ok=True)
    os.makedirs(fixo, exist_ok=True)
    for a in glob.glob(local + "/*"):
        if os.path.basename(a) not in quadros_em(local):
            os.remove(a)
    salvos = quadros_em(fixo)
    for n in sorted(salvos - quadros_em(local)):
        copiar(f"{fixo}/{n}", f"{local}/{n}")
    print(f"{len(salvos)} quadros ja estavam salvos em {fixo}", flush=True)
    total, ini, antes = 120 * len(TRECHOS), time.time(), len(quadros_em(local))

    def guardar():
        for n in sorted(quadros_em(local) - salvos):
            copiar(f"{local}/{n}", f"{fixo}/{n}")
            salvos.add(n)

    for t_i, trecho in enumerate(TRECHOS):
        meus = {f"frame_{120 * t_i + f:04d}.png" for f in range(1, 121)}
        for n in (processos, 1, 1):                    # se dois Blenders nao couberem, segue com um
            if meus <= quadros_em(local):
                break
            ps = []
            for k in range(n):
                log = open(os.path.join(PASTA, f"blender_{k}.log"), "w")
                ps.append(subprocess.Popen([BLENDER, "-b", *(["--gpu-backend", backend] if backend else []), "--python-exit-code", "1",
                                            "-P", os.path.join(MOTOR, "scripts", "gerar_aprovacao.py"), "--", "--trecho", trecho,
                                            "--saida", os.path.dirname(local), "--perfil", perfil, "--dispositivo", disp,
                                            "--inicio", str(k + 1), "--passo", str(n)], stdout=log, stderr=subprocess.STDOUT))
            vivo = True
            while vivo:
                vivo = any(p.poll() is None for p in ps)
                guardar()
                feitos = len(salvos)
                if feitos > antes:
                    q = (time.time() - ini) / (feitos - antes)
                    print(f"{trecho}: {feitos}/{total} salvos, {q:.2f} s por quadro, faltam {q * (total - feitos) / 60:.0f} min", flush=True)
                time.sleep(10 if vivo else 0)
            for k, p in enumerate(ps):
                if p.returncode:
                    print("Um Blender parou:", erro(open(os.path.join(PASTA, f"blender_{k}.log"), errors="replace").read()), flush=True)
        if not meus <= quadros_em(local):
            raise SystemExit(f"Nao consegui terminar {trecho}. Os quadros prontos estao salvos; toque na celula de novo.")
    mp4 = os.path.join(PASTA, "arkidia_15s.mp4")
    subprocess.run(["bash", os.path.join(MOTOR, "scripts", "exportar_mp4.sh"), local, mp4, str(total), "720x1280", "hqdn3d=1:1:2.5:2.5"], check=True)
    copiar(mp4, os.path.join(drive, nome + ".mp4"))
    if len(salvos) > antes:
        print(f"Tempo real: {(time.time() - ini) / (len(salvos) - antes):.2f} s por quadro, com a montagem das cenas")
    print("VIDEO PRONTO no Drive:", os.path.join(drive, nome + ".mp4"), flush=True)


def ativo():
    pid = ler("trabalho.json", 0)
    try:
        return bool(pid) and b"colab.py" in open(f"/proc/{pid}/cmdline", "rb").read()
    except OSError:
        return False


def renderizar(perfil, drive, processos):
    """O render roda solto da celula: a pagina pode reconectar sem interromper nada."""
    log = os.path.join(PASTA, "trabalho.log")
    if ativo():
        print("O render ja esta em andamento. Mostrando o progresso.")
    else:
        p = subprocess.Popen([sys.executable, "-u", os.path.abspath(__file__), "trabalho", "--perfil", perfil, "--drive", drive, "--processos", str(processos)],
                             stdout=open(log, "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
        gravar("trabalho.json", p.pid)
        threading.Thread(target=p.wait, daemon=True).start()
    with open(log) as f:
        while True:
            fim = not ativo()
            txt = f.read()
            if txt:
                print(txt, end="", flush=True)
            if fim:
                break
            time.sleep(2)
    if "VIDEO PRONTO" not in open(log).read():
        raise SystemExit("O render parou antes do fim. Toque na celula de novo: ela continua do ultimo quadro salvo.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=("preparar", "testar", "benchmark", "renderizar", "trabalho"))
    ap.add_argument("--perfil", default="gpu_rapido")
    ap.add_argument("--drive", default=os.path.join(PASTA, "saida"))
    ap.add_argument("--processos", type=int, default=2)
    ap.add_argument("--quadros", type=int, default=48)
    a = ap.parse_args()
    if a.acao == "preparar":
        preparar()
    elif a.acao == "testar":
        testar()
    elif a.acao == "benchmark":
        benchmark(a.quadros)
    elif a.acao == "renderizar":
        renderizar(a.perfil, a.drive, a.processos)
    else:
        trabalho(a.perfil, a.drive, a.processos)
