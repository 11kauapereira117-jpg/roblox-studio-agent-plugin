"""Linha de comando do AssetFinder.

python3 asset_finder.py pesquisar --saida /abs --roteiro "Um menino foge de um monstro"
python3 asset_finder.py baixar    --saida /abs --uid UID --categoria monstro   (usa SKETCHFAB_API_TOKEN)
python3 asset_finder.py registrar --saida /abs --biblioteca /abs/biblioteca
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia.asset_finder import AssetFinder, biblioteca  # noqa: E402
from arkidia.asset_finder.finder import CATEGORIAS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("acao", choices=("pesquisar", "baixar", "registrar"))
ap.add_argument("--saida", required=True)
ap.add_argument("--roteiro", default="")
ap.add_argument("--quantidade", type=int, default=3)
ap.add_argument("--uid", default="")
ap.add_argument("--categoria", choices=CATEGORIAS, default="personagem")
ap.add_argument("--biblioteca")
a = ap.parse_args()
saida = os.path.abspath(a.saida)
os.makedirs(saida, exist_ok=True)
try:
    if a.acao == "pesquisar":
        af = AssetFinder()
        needs = af.necessidades(a.roteiro)
        if not needs:
            raise RuntimeError("Nenhum personagem, monstro, cenario ou objeto reconhecido no roteiro")
        grupos = [(n, *af.pesquisar(n, a.quantidade)) for n in needs[:8]]
        af.apresentar(grupos, saida)
        print(open(os.path.join(saida, "opcoes.md"), encoding="utf-8").read())
        if not any(g[1] for g in grupos):
            raise RuntimeError("Nenhuma opcao adequada encontrada")
    elif a.acao == "baixar":
        arq, ficha = AssetFinder().aprovar_e_baixar(a.uid.strip(), a.categoria, os.path.join(saida, "original"))
        ficha["arquivo"] = biblioteca.extrair(arq, os.path.join(saida, "original", "gltf"))
        json.dump(ficha, open(os.path.join(saida, "ficha.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print("[ARKIDIA] baixado:", biblioteca.credito(ficha))
    else:
        ler = lambda n: json.load(open(os.path.join(saida, n), encoding="utf-8"))  # noqa: E731
        ficha = ler("ficha.json")
        ficha.pop("arquivo", None)
        print("[ARKIDIA] biblioteca:", biblioteca.registrar(os.path.abspath(a.biblioteca), saida, ficha, ler("relatorio.json")))
except RuntimeError as e:
    sys.exit(f"[ARKIDIA] ERRO: {e}")
