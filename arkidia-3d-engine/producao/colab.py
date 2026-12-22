"""Produz um episodio no Google Colab com a placa de video. Uso: colab.py nome_do_episodio /content/drive/MyDrive/ARKIDIA 720x1280[,1080x1920] [hora_de_inicio]

Sai com 0 (MP4 no Drive), 3 (sem GPU) ou 1 (falha; repetir continua de onde parou)."""
import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import time
import urllib.request

import episodio

AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)

FONTE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
PACOTES = ["kokoro-onnx==0.6.1", "soundfile==0.14.0", "scipy==1.18.1", "numpy==2.5.5", "onnxruntime==1.32.0"]
MODELOS = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
           "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}


def carregar():
    e = importlib.util.spec_from_file_location("colab_godot", MOTOR + "/godot/colab.py")
    g = importlib.util.module_from_spec(e)
    eu = sys.modules.pop("colab", None)                             # godot/colab.py importa scripts/colab.py, de mesmo nome
    try:
        e.loader.exec_module(g)
    finally:
        if eu:
            sys.modules["colab"] = eu
    return g


def placa():
    if not shutil.which("nvidia-smi"):
        return ""
    return subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()


def instalar_voz(trabalho):
    voz, python = trabalho + "/voz", trabalho + "/python/bin/python"
    if not os.path.isfile(python):                                  # Python proprio: o do Colab muda de versao sem aviso
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uv"], check=True)
        subprocess.run([sys.executable, "-m", "uv", "venv", "-q", "--clear", "--python", "3.12", f"{trabalho}/python"], check=True)
        try:
            subprocess.run([sys.executable, "-m", "uv", "pip", "install", "-q", "--python", python, *PACOTES], check=True)
        except subprocess.CalledProcessError:
            shutil.rmtree(f"{trabalho}/python", ignore_errors=True)
            raise
    os.makedirs(voz, exist_ok=True)
    for n, sha in MODELOS.items():
        if not os.path.isfile(f"{voz}/{n}"):
            urllib.request.urlretrieve(FONTE + n, voz + "/tmp")
            if hashlib.sha256(open(voz + "/tmp", "rb").read()).hexdigest() != sha:
                raise episodio.Parada("O arquivo da voz veio corrompido.")
            os.replace(voz + "/tmp", f"{voz}/{n}")


def main():
    nome, drive, tam = sys.argv[1:4]
    inicio = float(sys.argv[4]) if len(sys.argv) > 4 else time.time()
    roteiro = f"{MOTOR}/episodios/{nome}/roteiro.json"
    if not os.path.isfile(roteiro):
        raise SystemExit(f"Nao achei o episodio {nome}. Existem: " + ", ".join(sorted(os.listdir(MOTOR + "/episodios"))))
    g = carregar()
    trabalho, voz = g.blender.PASTA, g.blender.PASTA + "/voz"
    a = episodio.argumentos([roteiro, "--pasta", f"{trabalho}/producao_{nome}", "--blender", g.blender.BLENDER, "--godot", g.GODOT, "--voz", voz, "--drive", drive, "--tamanho", tam, "--limite", "1500", "--python", f"{trabalho}/python/bin/python"])
    a.exigir_gpu = os.environ.get("ARKIDIA_ACEITA_CPU") != "1"
    print("Placa de video:", placa() or "NENHUMA", flush=True)

    def instalar():
        if a.exigir_gpu and not placa():
            raise episodio.Parada("O Colab nao entregou placa de video. Menu Ambiente de execucao > Alterar o tipo > GPU T4. Se ja estiver marcado, a cota gratis de hoje acabou: tente mais tarde, nada foi perdido.", episodio.SEM_GPU)
        g.preparar()

    aviso = f"{drive}/{nome}_PAROU.txt"
    try:
        episodio.produzir(a, inicio, instalar, lambda: instalar_voz(trabalho))
        if os.path.exists(aviso):
            os.remove(aviso)
    except (Exception, SystemExit) as e:  # noqa: BLE001 - qualquer falha precisa chegar ao Drive
        os.makedirs(drive, exist_ok=True)
        open(aviso, "w").write(f"{type(e).__name__}: {e}\n")
        print("\nPAROU:", e, flush=True)
        sys.exit(getattr(e, "codigo", 1))


if __name__ == "__main__":
    main()
