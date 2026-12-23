"""Episodio inteiro numa maquina com placa de video: narracao, cenarios, quadros, montagem. Uso: produzir.py EPISODIO TAMANHO

Reaproveita producao/github.py. Cada plano pronto vai na hora para o rascunho de release: se a maquina cair, repetir so faz o que falta."""
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

T0 = time.time()
AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)
os.environ.setdefault("ARKIDIA_PASTA", "/opt/arkidia")
os.environ["ARKIDIA_PEDIDO"], os.environ["ARKIDIA_COFRE"] = MOTOR + "/pedidos/lightning.json", "-gpu"
sys.path.insert(0, MOTOR + "/producao")
import github  # noqa: E402 - antes do episodio, que muda onde o Python procura o colab.py
import episodio  # noqa: E402, I001

argumentos = github.args


def args(*x):
    g, a = argumentos(*x)
    a.exigir_gpu = True                                             # caiu na CPU: para
    return g, a


github.args, github.instalar, github.guardar_pacotes = args, lambda g: None, lambda g: None     # tudo ja vem na imagem


class Medidor(threading.Thread):
    """Uso real de placa, processador e memoria, de 2 em 2 segundos."""

    def __init__(self):
        super().__init__(daemon=True)
        self.v, self.antes = [], self.cpu()
        self.start()

    @staticmethod
    def cpu():
        x = list(map(int, open("/proc/stat").readline().split()[1:9]))
        return sum(x), x[3] + x[4]

    def run(self):
        while True:
            time.sleep(2)
            t, p = self.cpu()
            m = {k: int(v.split()[0]) for k, v in (x.split(":") for x in open("/proc/meminfo"))}
            g = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split(",")
            self.v.append((int(g[0]), int(g[1]), 100 * (1 - (p - self.antes[1]) / max(1, t - self.antes[0])), (m["MemTotal"] - m["MemAvailable"]) / 2**20))
            self.antes = t, p
            u = self.v[-60:]
            if len(u) == 60 and max(x[0] for x in u) < 2 and max(x[2] for x in u) < 4:      # 2 minutos sem ninguem trabalhar
                print("TRAVOU. Programas abertos:\n" + subprocess.run(["ps", "-eo", "pid,stat,etime,args"], capture_output=True, text=True).stdout[-3000:], flush=True)
                os._exit(4)

    def texto(self):
        c = list(zip(*self.v))
        return f"placa {sum(c[0]) / len(c[0]):.0f}% (pico {max(c[0])}%), memoria de video {max(c[1])} MB, processador {sum(c[2]) / len(c[2]):.0f}% de {os.cpu_count()} nucleos (pico {max(c[2]):.0f}%), memoria {max(c[3]):.1f} GB"


def registrar_placa():
    """O container traz o driver NVIDIA sem registrar a placa no Vulkan."""
    f = "/etc/vulkan/icd.d/nvidia_icd.json"
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump({"file_format_version": "1.0.0", "ICD": {"library_path": "libGLX_nvidia.so.0", "api_version": "1.3.0"}}, open(f, "w"))


def main():
    ep, tam = sys.argv[1:3]
    med, tempos, t = Medidor(), [], T0

    def etapa(nome):
        nonlocal t
        tempos.append(f"{nome} {time.time() - t:.0f} s")
        print("==", tempos[-1], flush=True)
        t = time.time()
    registrar_placa()
    github.preparar(ep, tam)
    etapa("narracao e conferencia")
    _, a = args(ep, tam)
    ja, cenas = {p["id"] for p in json.load(open(a.pasta + "/prontos.json"))}, {}
    for p in json.load(open(a.pasta + "/pedidos.json")):
        if p["id"] not in ja:
            cenas.setdefault(p["cena"], []).append(p["id"])
    tempo = json.load(open(a.pasta + "/tempo.json"))
    github.SOLTO = ThreadPoolExecutor(4)
    with ThreadPoolExecutor(4) as ex:                               # o Blender adianta os proximos cenarios enquanto a placa desenha
        prontas = {c: ex.submit(episodio.exportar, a, tempo, [c], ids) for c, ids in cenas.items()}
        for n, (c, ids) in enumerate(cenas.items(), 1):
            prontas[c].result()
            etapa("espera do cenario " + c)
            github.lote(ep, tam, ",".join(ids), str(n))
            etapa("quadros de " + c)
    for x in github.PENDENTE:
        x.result()
    etapa("fim dos exames e envios")
    github.montar(ep, tam)
    etapa("montagem")
    tag = f"video-{ep}-gpu"
    if github.guardados(tag) is None:
        github.gh("release", "create", tag, "--draft", "--title", f"Video (placa de video): {ep}", "--notes", "Gerado por ARKIDIA - Lightning")
    f = github.W + "/final"
    github.gh("release", "upload", tag, *[f"{f}/{x}" for x in os.listdir(f)], "--clobber")
    etapa("envio do video")
    print(f"TEMPO TOTAL {time.time() - T0:.0f} s | " + " | ".join(tempos) + f"\nUSO: {med.texto()}", flush=True)
    subprocess.run(["du", "-sh", github.W])


if __name__ == "__main__":
    try:
        main()
    except episodio.Parada as e:
        raise SystemExit("PAROU: " + str(e))
