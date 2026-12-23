"""Manda uma tarefa para a placa de video da Lightning AI e acompanha ate o fim. Usado por .github/workflows/arkidia-lightning.yml. Uso: controle.py (le pedidos/lightning.json)

Pedido: {"tarefa": "validar"} ou {"tarefa": "produzir", "episodio": "quiet_town", "tamanho": "1920x1080", "refazer": [], "interromper": 0}

A maquina nasce com a tarefa e desliga sozinha quando ela termina. Ha dois limites de tempo: o da propria tarefa (timeout) e o daqui, que manda parar."""
import json
import os
import re
import sys
import time

from lightning_sdk import Job, Machine
from lightning_sdk.teamspace import Teamspace

IMAGEM = f"ghcr.io/{os.environ['GITHUB_REPOSITORY_OWNER'].lower()}/arkidia-ambiente:1"     # Dockerfile desta pasta
LIMITES = {"validar": 12 * 60, "produzir": 30 * 60}                              # segundos de placa por tarefa
FILA = 15 * 60                                 # segundos esperando uma placa livre
REPO, COMMIT = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"]
AMBIENTE = {"NVIDIA_DRIVER_CAPABILITIES": "all", "NVIDIA_VISIBLE_DEVICES": "all", "DEBIAN_FRONTEND": "noninteractive", "PIP_BREAK_SYSTEM_PACKAGES": "1", "HOME": "/root"}


def main():
    p = json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/pedidos/lightning.json"))
    tarefa, segredos = p["tarefa"], None
    if tarefa == "registro":                    # so le: situacao, custo e registro das ultimas tarefas; para as que sobraram ligadas
        for ts in Teamspace.list():
            js = sorted(ts.list_jobs(), key=lambda j: j.created_at, reverse=True)
            for j in js:
                print(j.name, j.status, "custo", j.total_cost, "inicio", j.started_at, "fim", j.stopped_at, flush=True)
                if str(j.status) in ("Pending", "Running") and j.name.startswith("arkidia-"):
                    j.stop()
                    print("  estava ligada; mandei parar")
            if js and str(js[0].status) in ("Completed", "Stopped", "Failed"):
                print(str(js[0].logs)[-9000:])
        return
    if tarefa not in LIMITES:
        raise SystemExit("Tarefa desconhecida: " + tarefa)
    limite = LIMITES[tarefa]
    rodar = f"bash arkidia-3d-engine/lightning/{tarefa}.sh"
    if tarefa == "produzir":
        assert re.fullmatch(r"[a-z0-9_]{1,40}", p["episodio"]) and p["tamanho"] in ("720x1280", "1080x1920", "1920x1080")
        rodar = f"python3 -u arkidia-3d-engine/lightning/produzir.py {p['episodio']} {p['tamanho']}"
        segredos = {"GH_TOKEN": os.environ["GH_TOKEN"]}      # chave temporaria do GitHub: so guarda planos e video neste repositorio e vence quando este job acaba
    ts = list(Teamspace.list())                 # o objeto, e nao o nome: a chave nao enxerga a organizacao
    if len(ts) != 1:
        raise SystemExit(f"Esperava um espaco so, achei: {[x.name for x in ts]}")
    cmd = (f"cd /root && git clone -q --filter=blob:none https://github.com/{REPO} p 2>/dev/null && cd p && git checkout -q {COMMIT} 2>/dev/null"
           f" && (timeout {limite - 60} {rodar} </dev/null 2>&1); echo FIM_CODIGO=$?")
    t = time.time()
    j = Job.run(f"arkidia-{tarefa}-{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}", cmd, machine=Machine.T4, image=IMAGEM, teamspace=ts[0], env=dict(AMBIENTE, GITHUB_REPOSITORY=REPO), secrets=segredos, max_run_attempts=1)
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
            if comeco and p.get("interromper") and time.time() - comeco > p["interromper"]:
                raise SystemExit(f"Interrompido de proposito depois de {p['interromper']} s.")
            if time.time() - (comeco or t) > (limite if comeco else FILA):
                raise SystemExit("Passou do tempo; mandei parar.")
            time.sleep(8)
    finally:
        if str(j.status) not in ("Completed", "Failed", "Stopped", "Deleted"):
            j.stop()
            for _ in range(12):                      # o registro so abre depois que a maquina desliga
                time.sleep(10)
                if str(j.status) not in ("Pending", "Running", "Stopping"):
                    break
            try:
                print("Registro ate a parada:\n" + str(j.logs)[-9000:], flush=True)
            except Exception as e:                   # nao esconde o motivo da parada
                print("Sem registro:", e, flush=True)
    txt = ""
    for _ in range(6):                          # o registro chega um pouco depois do fim
        txt = str(j.logs)
        if "FIM_CODIGO=" in txt:
            break
        time.sleep(8)
    print(txt[-15000:])
    j.refresh()
    print(f"Fim: {j.status} | motivo {j.stop_reason} {j.stop_detail or ''} | custo {j.total_cost} creditos | {time.time() - t:.0f} s no total", flush=True)
    sys.exit(0 if "FIM_CODIGO=0" in txt else 1)


if __name__ == "__main__":
    main()
