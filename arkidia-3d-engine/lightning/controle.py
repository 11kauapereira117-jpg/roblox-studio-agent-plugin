"""Liga o Studio da Lightning AI, roda uma tarefa e SEMPRE desliga. Usado por .github/workflows/arkidia-lightning.yml. Uso: controle.py validar

Regras: so o plano gratuito; a maquina tem tempo maximo; qualquer erro desliga a placa. A instalacao roda na maquina gratuita (CPU)."""
import os
import sys
import time

from lightning_sdk import Machine, Studio
from lightning_sdk.teamspace import Teamspace

NOME, MAXIMO = "arkidia", 40 * 60              # segundos de placa por tarefa de validacao
PASTA = "projeto/arkidia-3d-engine/lightning"
REPO, COMMIT = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"]


def rodar(s, cmd):
    t = time.time()
    txt, cod = s.run_with_exit_code(cmd)
    print(f"--- {cmd[:80]} -> codigo {cod}, {time.time() - t:.0f} s\n{txt[-6000:]}", flush=True)
    return cod


def main():
    ts = list(Teamspace.list())                 # o objeto, e nao o nome: a chave nao enxerga a organizacao
    if len(ts) != 1:
        raise SystemExit(f"Esperava um espaco so, achei: {[x.name for x in ts]}")
    espaco = ts[0]
    achados = list(espaco.studios)
    for x in achados:
        print("Studio:", x.name, x.status, x.machine, flush=True)
    if sys.argv[1:] == ["olhar"]:                # so le: nada e ligado nem alterado
        for x in achados:
            print([(f.path, getattr(f, "size", None)) for f in x.list_files("")][:40], flush=True)
        return
    s = next((x for x in achados if x.name == NOME), achados[0] if len(achados) == 1 else None)
    if s is None:
        raise SystemExit("Nao sei qual Studio usar.")
    try:
        t = time.time()
        s.start(Machine.CPU)
        print(f"Maquina gratuita ligada em {time.time() - t:.0f} s", flush=True)
        if rodar(s, f"cd ~ && ([ -d projeto ] || git clone -q --filter=blob:none https://github.com/{REPO} projeto) && cd projeto && git fetch -q origin {COMMIT} && git checkout -qf {COMMIT} && git log --oneline -1") \
                or rodar(s, f"bash ~/{PASTA}/instalar.sh 2>&1 | tail -40; exit ${{PIPESTATUS[0]}}"):
            raise SystemExit("A instalacao falhou.")
        s.stop()
        t = time.time()
        s.start(Machine.T4, max_runtime=MAXIMO)
        print(f"T4 ligada em {time.time() - t:.0f} s", flush=True)
        t = time.time()
        cod = rodar(s, f"bash ~/{PASTA}/validar.sh 2>&1")
        print(f"Placa usada por {time.time() - t:.0f} s", flush=True)
    finally:
        s.stop()
        print("Studio desligado:", s.status, flush=True)
    sys.exit(cod)


if __name__ == "__main__":
    main()
