"""Produz um episodio no Google Colab com placa de video. Uso: colab.py episodios/poste/roteiro.json /pasta/no/drive [720x1280]"""
import hashlib
import importlib.util
import os
import subprocess
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)

e = importlib.util.spec_from_file_location("colab_godot", MOTOR + "/godot/colab.py")
FONTE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODELOS = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
           "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}


def main():
    roteiro, drive, tam = os.path.join(MOTOR, sys.argv[1]), sys.argv[2], (sys.argv[3:] or ["720x1280"])[0]
    g = importlib.util.module_from_spec(e)
    e.loader.exec_module(g)
    g.preparar()
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "kokoro-onnx==0.6.1", "soundfile", "scipy"], check=True)
    voz = g.blender.PASTA + "/voz"
    os.makedirs(voz, exist_ok=True)
    for n, sha in MODELOS.items():
        if not os.path.isfile(f"{voz}/{n}"):
            urllib.request.urlretrieve(FONTE + n, voz + "/tmp")
            if hashlib.sha256(open(voz + "/tmp", "rb").read()).hexdigest() != sha:
                raise SystemExit("O arquivo da voz veio corrompido. Rode de novo.")
            os.replace(voz + "/tmp", f"{voz}/{n}")
    nome = os.path.basename(os.path.dirname(roteiro))
    raise SystemExit(subprocess.run([sys.executable, "-u", AQUI + "/episodio.py", roteiro, "--pasta", f"{g.blender.PASTA}/episodio_{nome}_{tam}", "--blender", g.blender.BLENDER, "--godot", g.GODOT,
                                     "--voz", voz, "--drive", drive, "--tamanho", tam]).returncode)


if __name__ == "__main__":
    main()
