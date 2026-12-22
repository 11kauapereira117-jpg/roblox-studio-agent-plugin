"""Selecao, ranking e apresentacao das opcoes."""
import html
import json
import math
import os
import urllib.request

from . import politica
from .roteiro import ARTICULADOS, analisar
from .sketchfab import AGENTE, Cliente

MAX_FACES, MAX_MB = 40000, 40
PECAS = ("cap", "hat", "hair", "helmet", "shirt", "pants", "shoes", "sword", "mask", "backpack", "jacket", "wings",
         "accessory", "gun", "logo", "face")
ESTILO = ("blocky", "low poly", "lowpoly", "low-poly", "voxel", "stylized", "cartoon", "game ready", "gameready")


class AssetFinder:
    def __init__(self, cliente=None, max_faces=MAX_FACES, max_mb=MAX_MB):
        self.cliente = cliente or Cliente()
        self.max_faces, self.max_mb = max_faces, max_mb

    def necessidades(self, roteiro):
        return analisar(roteiro)

    # ---- ranking ----
    def _tamanho(self, m):
        arq = m.get("archives") or {}
        return min([a["size"] for a in (arq.get("glb"), arq.get("gltf")) if a and a.get("size")], default=None)

    def rejeicao(self, m, no_download=False):
        """Motivo para descartar o modelo, ou None."""
        if not m.get("isDownloadable"):
            return "sem download"
        if not politica.licenca(m):
            return "licenca inadequada"
        if m.get("isAgeRestricted"):
            return "conteudo restrito"
        if (f := politica.franquia(m)):
            return f"franquia de terceiros ({f})"
        if not 0 < (m.get("faceCount") or 0) <= self.max_faces:
            return "pesado demais"
        if no_download:            # /v3/models nao informa tamanhos; Cliente.baixar aplica o limite
            return None
        tam = self._tamanho(m)
        if tam is None or tam > self.max_mb * 1e6:
            return "arquivo grande ou sem glTF"
        return None

    def nota(self, m, need):
        texto = politica._texto(m)
        alvo = politica.normal(" ".join(need["consultas"])).split()
        palavras = {p for p in alvo if p not in ("low", "poly", "character", "roblox")}
        n = 25 * (sum(f" {p} " in politica.normal(m["name"]) for p in palavras) > 0)
        n += 12 * (sum(f" {p} " in texto for p in palavras) / max(1, len(palavras)))
        n += 8 * min(2, sum(politica.normal(e) in texto for e in ESTILO))
        if need["articulado"]:
            n += 25 * m.get("_articulado", False) + 12 * bool(m.get("animationCount"))
        n += 6 * any((x or {}).get("textureCount") for x in (m.get("archives") or {}).values())
        n += 15 * (1 - min(1, m["faceCount"] / self.max_faces))
        n += 3 * math.log10(1 + (m.get("likeCount") or 0))
        if "roblox r15" not in need["consultas"]:      # pedido explicito: mostra, mas com o aviso
            n -= 12 * sum(a.startswith("ALTO") for a in politica.avisos(m))
        return round(n, 1)

    def pesquisar(self, need, quantidade=3):
        """Devolve (opcoes, descartes). Personagens e criaturas: primeiro os articulados."""
        vistos, descartes = {}, {}
        for q in need["consultas"]:
            for lic in ("by", "cc0"):
                for rig in ((True, False) if need["articulado"] else (False,)):
                    if rig is False and need["articulado"] and len(vistos) >= 8 * quantidade:
                        continue
                    for m in self.cliente.pesquisar(q, lic, rigged="true" if rig else None,
                                                    max_face_count=self.max_faces):
                        if m["uid"] not in vistos:
                            vistos[m["uid"]] = m
                        vistos[m["uid"]]["_articulado"] = vistos[m["uid"]].get("_articulado", False) or rig
        # Mesma malha publicada por contas diferentes: autoria (e licenca) nao comprovavel.
        malhas = {}
        for m in vistos.values():
            malhas.setdefault((m.get("faceCount"), m.get("vertexCount")), set()).add(m["user"]["username"])
        bons = []
        for m in vistos.values():
            motivo = self.rejeicao(m)
            if not motivo and need["categoria"] == "personagem" and any(
                    f" {p} " in politica.normal(m["name"]) for p in PECAS):
                motivo = "peca ou acessorio, nao personagem"
            if not motivo and len(malhas[(m["faceCount"], m["vertexCount"])]) > 1:
                motivo = "mesma malha enviada por varias contas (autoria duvidosa)"
            if motivo:
                descartes[motivo] = descartes.get(motivo, 0) + 1
            else:
                m["_nota"] = self.nota(m, need)
                bons.append(m)
        bons.sort(key=lambda m: -m["_nota"])
        out, autores = [], set()
        for m in bons + bons:                      # variedade: um modelo por autor, se possivel
            if len(out) == quantidade:
                break
            if m in out or (m["user"]["username"] in autores and len(bons) - len(out) > quantidade and
                            any(b["user"]["username"] not in autores for b in bons)):
                continue
            out.append(m)
            autores.add(m["user"]["username"])
        return [self.ficha(m, need["categoria"]) for m in out], descartes

    def ficha(self, m, categoria):
        slug, nome, url = politica.licenca(m)
        thumbs = sorted((m.get("thumbnails") or {}).get("images", []), key=lambda i: abs(i["width"] - 640))
        tam = self._tamanho(m)
        return {"uid": m["uid"], "nome": m["name"], "categoria": categoria,
                "autor": m["user"].get("displayName") or m["user"]["username"], "autor_url": m["user"]["profileUrl"],
                "link": f"https://sketchfab.com/3d-models/{m['uid']}",
                "licenca": nome, "licenca_slug": slug, "licenca_url": url,
                "faces": m["faceCount"], "animacoes": m.get("animationCount") or 0,
                "articulado": m.get("_articulado"), "tamanho_mb": round(tam / 1e6, 1) if tam else None,
                "texturas": max([(x or {}).get("textureCount") or 0 for x in (m.get("archives") or {}).values()], default=0),
                "nota": m.get("_nota"), "avisos": politica.avisos(m), "previa": thumbs[0]["url"] if thumbs else None}

    # ---- apresentacao ----
    def apresentar(self, grupos, pasta):
        """grupos: [(need, opcoes, descartes)]. Grava JSON, Markdown, HTML e previas locais."""
        os.makedirs(pasta, exist_ok=True)
        md = ["# AssetFinder: opcoes para aprovacao", "",
              "Modelos fornecidos por [Sketchfab](https://sketchfab.com). Para aprovar, rode a acao **importar** com o UID.", ""]
        corpo = []
        for i, (need, opcoes, descartes) in enumerate(grupos, 1):
            titulo = f"{need['categoria']}: {need['termo']}"
            md += [f"## {i}. {titulo}", ""]
            corpo.append(f"<h2>{html.escape(titulo)}</h2><div class=g>")
            for j, o in enumerate(opcoes, 1):
                img = None
                if o["previa"]:
                    img = f"{i}{j}_{o['uid'][:8]}.jpg"
                    req = urllib.request.Request(o["previa"], headers={"User-Agent": AGENTE})
                    with urllib.request.urlopen(req, timeout=30) as r, open(os.path.join(pasta, img), "wb") as f:
                        f.write(r.read())
                o["previa_local"] = img
                dados = (f"{o['faces']} faces, {o['animacoes']} animacoes, {o['texturas']} texturas, "
                         f"{'articulado' if o['articulado'] else 'sem esqueleto confirmado'}, {o['tamanho_mb']} MB")
                nome = o["nome"].replace("|", "/").replace("[", "(").replace("]", ")")
                md += [f"### Opcao {j}: {nome}", "", f"- Autor: [{o['autor']}]({o['autor_url']})",
                       f"- Link: {o['link']}", f"- Licenca: {o['licenca']}", f"- {dados}", f"- UID: `{o['uid']}`",
                       *[f"- **Aviso {a}**" for a in o["avisos"]], ""]
                e = html.escape
                corpo.append(f"<div class=c><img src='{e(img or '')}'><b>{j}. {e(o['nome'])}</b><br>"
                             f"<a href='{e(o['link'])}'>{e(o['autor'])}</a>, {e(o['licenca'])}<br>{e(dados)}<br>"
                             f"<code>{o['uid']}</code>" + "".join(f"<p class=a>{e(a)}</p>" for a in o["avisos"]) + "</div>")
            if not opcoes:
                md += ["Nenhum modelo passou nos filtros.", ""]
            corpo.append("</div>")
            if descartes:
                md += ["Descartados: " + "; ".join(f"{v} por {k}" for k, v in sorted(descartes.items())), ""]
        with open(os.path.join(pasta, "opcoes.json"), "w", encoding="utf-8") as f:
            json.dump([{**n, "opcoes": o, "descartes": d} for n, o, d in grupos], f, indent=2, ensure_ascii=False)
        with open(os.path.join(pasta, "opcoes.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(md))
        with open(os.path.join(pasta, "opcoes.html"), "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html><meta charset=utf-8><title>AssetFinder</title><style>body{font:15px sans-serif;margin:24px}"
                    ".g{display:flex;gap:16px;flex-wrap:wrap}.c{width:320px}img{width:100%}.a{color:#a02020}</style>"
                    "<h1>Opcoes para aprovacao</h1><p>Modelos fornecidos por Sketchfab.</p>" + "".join(corpo))

    def aprovar_e_baixar(self, uid, categoria, pasta):
        """Reconfere licenca no momento do download, baixa e devolve (arquivo, ficha)."""
        self.cliente.autenticar()
        m = self.cliente.modelo(uid)
        if (motivo := self.rejeicao(m, no_download=True)):
            raise RuntimeError(f"Modelo recusado: {motivo}")
        m["_articulado"] = None
        return self.cliente.baixar(uid, pasta, self.max_mb + 20), self.ficha(m, categoria)


CATEGORIAS = ("personagem", "zumbi", "monstro", "criatura", "cenario", "veiculo", "objeto", "acessorio")
__all__ = ["AssetFinder", "CATEGORIAS", "ARTICULADOS"]
