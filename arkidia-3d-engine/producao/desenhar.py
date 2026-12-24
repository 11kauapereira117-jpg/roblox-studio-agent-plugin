"""Desenha um roteiro ja dirigido (roteiro.json + tempo.json na pasta), so os planos que faltam, e junta os quadros em ordem em PASTA/quadros/.

python3 producao/desenhar.py PASTA TAMANHO [--maquinas 3] [--desenhos 2]"""
import argparse
import json
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colab  # noqa: E402,F401  (local.argumentos depende dele)
import episodio  # noqa: E402
import local  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta"), ap.add_argument("tamanho")
    ap.add_argument("--maquinas", type=int, default=3), ap.add_argument("--desenhos", type=int, default=2)
    a = ap.parse_args()
    o = os.path.abspath(a.pasta)
    A = local.argumentos(o, o + "/roteiro.json", a.tamanho)
    P = episodio.planejar(A, json.load(open(o + "/tempo.json")), a.tamanho)
    falta = [p for p in P if not episodio.completo(episodio.pasta_plano(A, a.tamanho, p), p["quadros"])]
    if falta:
        ps = episodio.dividir(falta, a.maquinas)
        json.dump(dict(nome="x", roteiro=o + "/roteiro.json", tamanho=a.tamanho, desenhos=a.desenhos, partes=ps), open(o + "/partes.json", "w"))
        with ThreadPoolExecutor(a.maquinas) as ex:
            for m in ex.map(lambda k: local.rodar_parte(o, k), range(len(ps))):
                print(m, flush=True)
    shutil.rmtree(o + "/quadros", ignore_errors=True)
    os.makedirs(o + "/quadros")
    n = 0
    for p in P:
        for i in range(1, p["quadros"] + 1):
            n += 1
            os.symlink(f"{episodio.pasta_plano(A, a.tamanho, p)}/{i:05d}.jpg", f"{o}/quadros/{n:05d}.jpg")
    print("PRONTO", n, "quadros")
