"""PRODUCAO NUM COMANDO, nesta maquina: texto do roteiro -> MP4. Voz, exportacao e desenho em paralelo; plano que nao mudou nao e refeito.

python3 producao/local.py episodios/NOME [--perfil curto|mundo] [--tamanho 540x960] [--ate historia|voz|quadros|video] [--refazer]

episodios/NOME precisa de roteiro.txt (texto puro). Se ja houver historia.json, ela vale (e o lugar de corrigir a direcao); --refazer cria outra a partir do texto.
Ferramentas em ARKIDIA_FERRAMENTAS: blender/, godot/, voz/, python/ (uma vez so: --preparar). ARKIDIA_CAIXA: imagem Docker com Mesa e ffmpeg (producao/Dockerfile);
vazio roda direto. Obra (quadros, faixas, tempos) em ARKIDIA_OBRA/NOME."""
import argparse
import fcntl
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import episodio

MOTOR = episodio.MOTOR
FER = os.environ.get("ARKIDIA_FERRAMENTAS", "/opt/arkidia")
OBRA = os.environ.get("ARKIDIA_OBRA", FER + "/obra")
CAIXA = os.environ.get("ARKIDIA_CAIXA", "")
PREVIA = {"curto": "540x960", "mundo": "960x540"}


def achar(*op):
    r = next((p for p in op if os.path.exists(p)), None)
    if r is None:
        raise SystemExit(f"falta {op[0]}: rode com --preparar")
    return r


def preparar():
    os.environ["ARKIDIA_PASTA"] = FER
    import colab
    g = colab.carregar()
    if CAIXA:
        g.sem_apt = 1
        subprocess.run(["docker", "build", "-q", "-t", CAIXA, "-f", MOTOR + "/producao/Dockerfile", MOTOR + "/producao"], check=True)
    g.preparar()
    if not os.path.exists(FER + "/godot/Godot"):
        os.makedirs(FER + "/godot", exist_ok=True)
        os.symlink(g.GODOT, FER + "/godot/Godot")
    colab.instalar_voz(FER)


def argumentos(pasta, roteiro, tamanho):
    a = argparse.Namespace(pasta=pasta, roteiro=roteiro, blender=FER + "/blender/blender", godot=FER + "/godot/Godot", perfil="alto", tamanho=tamanho, tela="xvfb", limite=3600, guarda=None, drive=None, exigir_gpu=False, aquecer=2)
    return a


class Vaga:
    """So N desenhos ao mesmo tempo: mais do que isso as copias disputam o processador."""

    def __init__(self, pasta, n):
        self.arqs = [open(f"{pasta}/vaga{i}", "w") for i in range(n)]

    def __enter__(self):
        while True:
            for f in self.arqs:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.f = f
                    return self
                except OSError:
                    pass
            time.sleep(.3)

    def __exit__(self, *_):
        fcntl.flock(self.f, fcntl.LOCK_UN)


class Medida:
    def __init__(self):
        self.s = dict(quadros=0, placa="", uso=[])

    def gravar(self):
        pass


def parte(pasta, k):
    """Um pedaco do episodio: exporta e desenha so os seus planos."""
    T = json.load(open(pasta + "/partes.json"))
    ps, d = T["partes"][k], f"{pasta}/partes/{k}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    shutil.copyfile(pasta + "/tempo.json", d + "/tempo.json")
    a, casa = argumentos(d, T["roteiro"], T["tamanho"]), argumentos(pasta, T["roteiro"], T["tamanho"])
    a.entregar = lambda p, q: (os.makedirs(os.path.dirname(episodio.pasta_plano(casa, T["tamanho"], p)), exist_ok=True), shutil.rmtree(episodio.pasta_plano(casa, T["tamanho"], p), ignore_errors=True),
                               os.rename(q, episodio.pasta_plano(casa, T["tamanho"], p)))
    episodio.BLOCO = 1200
    t0 = time.time()
    episodio.exportar(a, json.load(open(d + "/tempo.json")), [ps[0]["cena"]], [p["id"] for p in ps])
    t1 = time.time()
    with Vaga(pasta, T["desenhos"]):
        t2 = time.time()
        episodio.renderizar(a, T["nome"], T["tamanho"], ps, Medida(), {"tela": "xvfb", "placa": "cpu"})
    print("TEMPO", json.dumps(dict(cena=ps[0]["cena"], planos=len(ps), quadros=sum(p["quadros"] for p in ps), exportar=round(t1 - t0, 1), fila=round(t2 - t1, 1), desenhar=round(time.time() - t2, 1))))


def rodar_parte(pasta, k):
    cmd = ["python3", os.path.abspath(__file__), "--parte", pasta, str(k)]
    if CAIXA:
        cmd = ["docker", "run", "--rm", "--init", "--entrypoint", "", "-e", "HOME=/tmp", "-e", "ARKIDIA_FERRAMENTAS=" + FER, "-v", f"{MOTOR}:{MOTOR}:ro", "-v", f"{os.path.realpath(FER)}:{FER}:ro", "-v", f"{pasta}:{pasta}", CAIXA, *cmd]
    r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    open(f"{pasta}/parte{k}.log", "w").write(r.stdout + r.stderr)
    if r.returncode:
        raise SystemExit(f"parte {k} falhou:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-12:]))
    return json.loads(next(l for l in r.stdout.splitlines() if l.startswith("TEMPO"))[6:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta", nargs="?")
    ap.add_argument("--perfil", default="curto", choices=tuple(PREVIA))
    ap.add_argument("--tamanho")
    ap.add_argument("--ate", default="video", choices=("historia", "voz", "quadros", "video"))
    ap.add_argument("--refazer", action="store_true")
    ap.add_argument("--preparar", action="store_true")
    ap.add_argument("--partes", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--desenhos", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    a = ap.parse_args()
    if a.preparar:
        return preparar()
    inicio, T, ep = time.time(), {}, os.path.abspath(a.pasta)
    nome = os.path.basename(ep)
    obra = f"{os.path.abspath(OBRA)}/{nome}"
    os.makedirs(obra, exist_ok=True)

    def etapa(n, t):
        T[n] = round(time.time() - t, 1)
        print(f"{n}: {T[n]} s", flush=True)
    t = time.time()
    if a.refazer or not os.path.isfile(ep + "/historia.json") and not os.path.isfile(ep + "/roteiro.json"):
        import roteirista
        r, _ = roteirista.escrever(open(ep + "/roteiro.txt").read(), ep, a.perfil)
        print(r.resumo, "\n".join("ajuste: " + x for x in r.notas), sep="\n")
    if os.path.isfile(ep + "/historia.json"):
        import diretor
        print(diretor.compilar(ep + "/historia.json", ep + "/roteiro.json").variedade())
    etapa("direcao", t)
    if a.ate == "historia":
        return
    rot = json.load(open(ep + "/roteiro.json"))
    tam = a.tamanho or PREVIA.get(rot.get("perfil"), "540x960")
    py, t = achar(FER + "/python/bin/python"), time.time()
    print(subprocess.run([py, MOTOR + "/producao/voz.py", ep + "/roteiro.json", obra, achar(FER + "/voz/kokoro-v1.0.onnx"), achar(FER + "/voz/voices-v1.0.bin")], check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1])
    etapa("voz", t)
    if a.ate == "voz":
        return
    t = time.time()
    shutil.copyfile(ep + "/roteiro.json", obra + "/roteiro.json")
    A, tempo = argumentos(obra, obra + "/roteiro.json", tam), json.load(open(obra + "/tempo.json"))
    planos = episodio.planejar(A, tempo, tam)
    falta = [p for p in planos if not episodio.completo(episodio.pasta_plano(A, tam, p), p["quadros"])]
    print(f"{len(planos) - len(falta)} de {len(planos)} planos ja prontos")
    if falta:
        ps = episodio.dividir(falta, a.partes)
        json.dump(dict(nome=nome, roteiro=obra + "/roteiro.json", tamanho=tam, partes=ps, desenhos=a.desenhos), open(obra + "/partes.json", "w"))
        with ThreadPoolExecutor(a.partes) as ex:
            for m in ex.map(lambda k: rodar_parte(obra, k), range(len(ps))):
                print("  ", m)
        shutil.rmtree(obra + "/partes", ignore_errors=True)
    etapa("quadros", t)
    json.dump({p["id"]: episodio.pasta_plano(A, tam, p) for p in planos}, open(obra + "/quadros.json", "w"))
    if a.ate == "quadros":
        return
    t = time.time()
    final = f"{obra}/{nome}_{tam}.mp4"
    print(subprocess.run([py, MOTOR + "/producao/montar.py", obra + "/roteiro.json", obra, final], check=True, capture_output=True, text=True).stdout.strip())
    etapa("montagem", t)
    T["total"] = round(time.time() - inicio, 1)
    json.dump(dict(T, quadros_novos=sum(p["quadros"] for p in falta), segundos_de_video=tempo["total"] / tempo["fps"], tamanho=tam), open(obra + "/tempos.json", "w"), indent=1)
    print(f"TOTAL {T['total']} s para {tempo['total'] / tempo['fps']:.1f} s de video\n{final}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--parte"]:
        parte(sys.argv[2], int(sys.argv[3]))
    else:
        main()
