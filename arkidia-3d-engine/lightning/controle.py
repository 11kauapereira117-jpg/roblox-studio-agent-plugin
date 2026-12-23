"""Manda uma tarefa para a placa de video da Lightning AI e acompanha ate o fim. Usado por .github/workflows/arkidia-lightning.yml. Uso: controle.py validar

A maquina nasce com a tarefa e desliga sozinha quando ela termina. Ha dois limites de tempo: o da propria tarefa (timeout) e o daqui, que manda parar."""
import os
import sys
import time

from lightning_sdk import Job, Machine
from lightning_sdk.teamspace import Teamspace

IMAGEM = "ubuntu:24.04"
LIMITE = 25 * 60                               # segundos de placa por tarefa
FILA = 15 * 60                                 # segundos esperando uma placa livre
REPO, COMMIT = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"]
AMBIENTE = {"NVIDIA_DRIVER_CAPABILITIES": "all", "NVIDIA_VISIBLE_DEVICES": "all", "DEBIAN_FRONTEND": "noninteractive", "PIP_BREAK_SYSTEM_PACKAGES": "1", "HOME": "/root"}


def main():
    tarefa = sys.argv[1]
    if tarefa not in ("validar",):
        raise SystemExit("Tarefa desconhecida: " + tarefa)
    ts = list(Teamspace.list())                 # o objeto, e nao o nome: a chave nao enxerga a organizacao
    if len(ts) != 1:
        raise SystemExit(f"Esperava um espaco so, achei: {[x.name for x in ts]}")
    cmd = (f"cd /root && apt-get update -qq && apt-get install -y -qq git ca-certificates sudo python3 python3-pip python3-venv procps >/dev/null 2>&1 && git clone -q --filter=blob:none https://github.com/{REPO} arkidia_projeto && cd arkidia_projeto && git checkout -q {COMMIT}"
           f" && (timeout {LIMITE - 60} bash -c 'bash arkidia-3d-engine/lightning/instalar.sh && bash arkidia-3d-engine/lightning/{tarefa}.sh' 2>&1); echo FIM_CODIGO=$?")
    t = time.time()
    j = Job.run(f"arkidia-{tarefa}-{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}", cmd, machine=Machine.T4, image=IMAGEM, teamspace=ts[0], env=AMBIENTE, max_run_attempts=1)
    print("Tarefa criada:", j.name, flush=True)
    comeco, antes = None, None
    try:
        while True:
            s = str(j.status)
            if s != antes:
                print(f"{time.time() - t:5.0f} s: {s} {j.waiting_detail or ''}", flush=True)
                antes = s
            if s == "Running" and not comeco:
                comeco = time.time()
            if s in ("Completed", "Failed", "Stopped", "Deleted"):
                break
            if time.time() - (comeco or t) > (LIMITE if comeco else FILA):
                raise SystemExit("Passou do tempo; mandei parar.")
            time.sleep(8)
    finally:
        if str(j.status) not in ("Completed", "Failed", "Stopped", "Deleted"):
            j.stop()
    txt = ""
    for _ in range(6):                          # o registro chega um pouco depois do fim
        txt = str(j.logs)
        if "FIM_CODIGO=" in txt:
            break
        time.sleep(8)
    print(txt[-12000:])
    j.refresh()
    print(f"Fim: {j.status} | motivo {j.stop_reason} {j.stop_detail or ''} | custo {j.total_cost} creditos | {time.time() - t:.0f} s no total", flush=True)
    sys.exit(0 if "FIM_CODIGO=0" in txt else 1)


if __name__ == "__main__":
    main()
