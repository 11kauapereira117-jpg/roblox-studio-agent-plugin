"""Biblioteca reutilizavel e creditos automaticos."""
import json
import os
import re
import shutil
import zipfile

from .politica import normal


def slug(ficha):
    return re.sub(r"\s+", "-", normal(ficha["nome"]).strip())[:40].strip("-") + "-" + ficha["uid"][:8]


def extrair(arquivo, destino, limite=300 * 1024 * 1024):
    """Descompacta o ZIP glTF sem permitir caminhos externos nem bombas; devolve o .gltf/.glb."""
    if arquivo.endswith(".glb"):
        with open(arquivo, "rb") as f:
            if f.read(4) != b"glTF":
                raise RuntimeError("Arquivo GLB invalido")
        return arquivo
    raiz = os.path.realpath(destino)
    with zipfile.ZipFile(arquivo) as z:
        if sum(i.file_size for i in z.infolist()) > limite:
            raise RuntimeError("ZIP grande demais")
        for i in z.infolist():
            alvo = os.path.realpath(os.path.join(raiz, i.filename))
            if os.path.commonpath([raiz, alvo]) != raiz:
                raise RuntimeError("ZIP com caminho inseguro")
        z.extractall(raiz)
    for base, _, nomes in os.walk(raiz):
        for n in sorted(nomes):
            if n.endswith((".gltf", ".glb")):
                return os.path.join(base, n)
    raise RuntimeError("ZIP sem glTF")


def credito(f):
    return f"\"{f['nome']}\" por {f['autor']} ({f['link']}), licenca {f['licenca']} ({f['licenca_url']}), via Sketchfab"


def registrar(raiz, pasta_modelo, ficha, relatorio):
    """Copia o modelo aprovado para a biblioteca e atualiza indice e creditos."""
    if not relatorio.get("aprovado"):
        raise RuntimeError("Modelo com problemas graves: " + "; ".join(relatorio.get("graves", [])))
    s = slug(ficha)
    dest = os.path.join(raiz, ficha["categoria"], s)
    os.makedirs(dest, exist_ok=True)
    for n in os.listdir(pasta_modelo):
        if n.endswith((".blend", ".png")):
            shutil.copy2(os.path.join(pasta_modelo, n), dest)
    ind = os.path.join(raiz, "indice.json")
    dados = {}
    if os.path.exists(ind):
        with open(ind, encoding="utf-8") as f:
            dados = json.load(f)
    dados[ficha["uid"]] = {**{k: v for k, v in ficha.items() if not k.startswith("previa")},
                           "pasta": f"{ficha['categoria']}/{s}", "credito": credito(ficha), "relatorio": relatorio}
    with open(ind, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False, sort_keys=True)
    escrever_creditos(raiz, dados.values())
    return dest


def escrever_creditos(raiz, fichas):
    with open(os.path.join(raiz, "CREDITOS.md"), "w", encoding="utf-8") as f:
        f.write("# Creditos dos modelos 3D\n\nCole na descricao do video as linhas dos modelos usados.\n\n")
        f.writelines(f"- {credito(x)}. Adaptado para o ARKIDIA.\n" for x in sorted(fichas, key=lambda x: x["nome"]))
