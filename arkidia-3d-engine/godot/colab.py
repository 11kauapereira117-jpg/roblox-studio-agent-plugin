"""Teste do prototipo Godot em GPU real no Google Colab. Usado por colab/ARKIDIA_GODOT.ipynb. Uso: colab.py /pasta/no/drive"""
import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "scripts"))
import colab as blender  # noqa: E402

URL = "https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_linux.x86_64.zip"
SHA = "3b56f9fe8f0ea24c9af9ed820d6f7897664aef4aa0fba5fa8cfc2ed6022782bba1a7a1ca69b940e680b0e942b3e154c651db1609c9eb9c96f31f2fad8352193b"
GODOT = os.path.join(blender.PASTA, "godot", "Godot_v4.8-stable_linux.x86_64")
LIBS = "xvfb xauth weston libxcursor1 libxinerama1 libxrandr2 libfontconfig1 libwayland-cursor0 libwayland-egl1 libdecor-0-0".split()
TESTES = (("720x1280", "alto"), ("1080x1920", "alto"), ("720x1280", "leve"))


def preparar():
    blender.preparar()
    if os.geteuid() == 0 and not globals().get("sem_apt"):
        subprocess.run(["apt-get", "install", "-y", "-qq", *LIBS], check=True, stdout=subprocess.DEVNULL)
    if not os.path.isfile(GODOT):
        d = os.path.dirname(GODOT)
        os.makedirs(d, exist_ok=True)
        urllib.request.urlretrieve(URL, d + "/g.zip")
        if hashlib.sha512(open(d + "/g.zip", "rb").read()).hexdigest() != SHA:
            raise SystemExit("O arquivo do Godot veio corrompido. Rode de novo.")
        with zipfile.ZipFile(d + "/g.zip") as z:
            z.extractall(d)
        os.chmod(GODOT, 0o755)
    print("Godot pronto.", flush=True)


def main():
    drive = sys.argv[1]
    preparar()
    if drive == "--so-instalar":
        return
    os.makedirs(drive, exist_ok=True)
    pasta = os.path.join(blender.PASTA, "godot_teste")
    falhas = 0
    for tam, perfil in TESTES:
        print(f"\nTestando {tam}, perfil {perfil}...", flush=True)
        p = subprocess.run([sys.executable, "-u", AQUI + "/rodar.py", "--blender", blender.BLENDER, "--godot", GODOT, "--pasta", pasta, "--tamanho", tam, "--perfil", perfil,
                            "--referencia", AQUI + "/referencia/corredor_blender.mp4"])
        if p.returncode:
            falhas += 1
            continue
        base = f"{pasta}/godot_corredor_{tam}_{perfil}"
        for a in (base + ".mp4", base + ".json"):
            shutil.copyfile(a, os.path.join(drive, os.path.basename(a)))
        shutil.copyfile(pasta + "/comparativo_15s.mp4", os.path.join(drive, f"comparativo_{tam}_{perfil}.mp4"))
    print("\nVideos salvos em", drive)
    if falhas:
        raise SystemExit(f"{falhas} teste(s) falharam. Me mande o texto acima.")


if __name__ == "__main__":
    main()
