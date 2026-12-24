"""Hibrido 2.5D. Dentro da caixa: python3 fazer.py exportar PASTA CENA | python3 fazer.py desenhar PASTA CENA TAMANHO quadros(1,2,.. ou a-b) SAIDA
Fora (python com shapely): python fazer.py bonecos PASTA DIRECAO.py"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys

A_ = os.path.dirname(os.path.abspath(__file__))
M = os.path.dirname(A_)
FER = os.environ.get("ARKIDIA_FERRAMENTAS", "")


def exportar(o, cena):
    ids = [p["id"] for p in json.load(open(o + "/roteiro.json"))["planos"] if p["cena"] == cena]
    r = subprocess.run([FER + "/blender/blender", "-b", "--factory-startup", "--python-exit-code", "1", "-P", M + "/godot/exportar_episodio.py", "--", "--roteiro", o + "/roteiro.json", "--tempo", o + "/tempo.json",
                        "--grupo", cena, "--saida", f"{o}/{cena}", "--planos", ",".join(ids)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit((r.stdout + r.stderr)[-2500:])
    print("EXPORTADO", cena, ids)


def desenhar(o, cena, tam, quais, saida):
    sys.path.insert(0, M + "/godot")
    import rodar
    c = f"{o}/{cena}"
    w = f"{saida}_t"
    shutil.rmtree(w, ignore_errors=True)
    shutil.copytree(M + "/godot/projeto", w + "/base/projeto")
    roteiro = "originais/palco.gd"
    shutil.copy(f"{A_}/{roteiro}", w + "/base/projeto/hibrido.gd")
    t = w + "/base/projeto/principal.tscn"
    txt = open(t).read().replace("principal.gd", "hibrido.gd")
    open(t, "w").write(txt)
    rodar.AQUI = w + "/base"
    a = argparse.Namespace(pasta=w, godot=FER + "/godot/Godot", limite=3000, tela="xvfb")
    lista = [int(x) for x in quais.split(",")] if "-" not in quais else list(range(int(quais.split("-")[0]), int(quais.split("-")[1]) + 1))
    r = rodar.godot(a, c, "xvfb", w + "/v.avi", w + "/m.json", tam, "--lista", ",".join(map(str, lista)), "--perfil", os.environ.get("PERFIL", "alto"), "--aquecer", os.environ.get("AQUECER", "12"), *os.environ.get("MAIS", "").split())
    print(r["erros"], round(r["mediana"], 2), "s por quadro")
    if r["erros"]:                                                       # nunca seguir em silencio com quadro errado
        raise SystemExit("O Godot acusou erro: " + str(r["erros"]))
    os.makedirs(saida, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w + "/v.avi", "-q:v", "2", w + "/%05d.jpg"], check=True)
    for q, i in zip(lista, [i for i, x in enumerate(r["valido"]) if x]):
        os.replace(f"{w}/{i + 1:05d}.jpg", f"{saida}/{q:05d}.jpg")
    shutil.rmtree(w)
    print("DESENHADO", len(lista))


if __name__ == "__main__":
    f, *k = sys.argv[1:]
    if f == "bonecos":
        s = importlib.util.spec_from_file_location("direcao", k[1])
        m = importlib.util.module_from_spec(s)
        sys.path[:0] = [A_, os.path.dirname(os.path.abspath(k[1]))]
        s.loader.exec_module(m)
        m.bonecos(k[0])
    else:
        {"exportar": exportar, "desenhar": desenhar}[f](*k)
