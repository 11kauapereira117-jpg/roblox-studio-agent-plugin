"""Cliente minimo da API oficial v3 do Sketchfab (so biblioteca padrao).

Pesquisa e publica. O download exige o token da conta, lido de SKETCHFAB_API_TOKEN
(GitHub Secret); ele nunca e gravado, impresso nem enviado a outro dominio.
A pagina oficial de download so documenta OAuth ("Bearer"). SKETCHFAB_AUTH=oauth usa esse formato;
SKETCHFAB_AUTH=auto (padrao) descobre o formato aceito; SKETCHFAB_AUTH=token usa o token pessoal ("Token"), documentado para a Data API em geral.
Documentacao: https://sketchfab.com/developers/download-api/downloading-models
"""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.sketchfab.com/v3"
AGENTE = "ARKIDIA-AssetFinder/1.0"


class ErroSketchfab(RuntimeError):
    pass


def validar_uid(uid):
    if not re.fullmatch(r"[0-9a-f]{32}", uid or ""):
        raise ErroSketchfab("UID invalido: use os 32 caracteres hexadecimais do modelo")
    return uid


class Cliente:
    def __init__(self, token=None, tentativas=3):
        self._token = token if token is not None else os.environ.get("SKETCHFAB_API_TOKEN", "")
        modo = os.environ.get("SKETCHFAB_AUTH", "auto")
        if modo not in ("auto", "token", "oauth"):
            raise ErroSketchfab("SKETCHFAB_AUTH deve ser auto, token ou oauth")
        self._modo, self._esquema = modo, "Bearer" if modo == "oauth" else "Token"
        self.tentativas = tentativas

    def _json(self, caminho, params=None, autenticar=False):
        url = f"{API}{caminho}" + ("?" + urllib.parse.urlencode(params) if params else "")
        cab = {"User-Agent": AGENTE, "Accept": "application/json"}
        if autenticar:
            if not self._token:
                raise ErroSketchfab("Falta o token: cadastre SKETCHFAB_API_TOKEN em GitHub > Settings > "
                                    "Secrets and variables > Actions")
            cab["Authorization"] = f"{self._esquema} {self._token}"
        for n in range(self.tentativas):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=30) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504) and n + 1 < self.tentativas:
                    time.sleep(2 ** (n + 1))
                    continue
                dica = {401: "token ausente ou invalido", 403: "conta sem permissao para este modelo",
                        404: "modelo inexistente ou removido", 429: "limite da API atingido"}.get(e.code, "")
                raise ErroSketchfab(f"HTTP {e.code} em {caminho} {dica}".strip()) from None
            except urllib.error.URLError as e:
                if n + 1 == self.tentativas:
                    raise ErroSketchfab(f"Sem conexao com a API: {e.reason}") from None
                time.sleep(2 ** (n + 1))

    def autenticar(self):
        """Confere a credencial em /v3/me. Imprime so o resultado: os logs do repositorio sao publicos."""
        esquemas = {"token": ["Token"], "oauth": ["Bearer"], "auto": ["Token", "Bearer"]}[self._modo]
        for self._esquema in esquemas:
            try:
                self._json("/me", autenticar=True)
                print(f"[ARKIDIA] credencial aceita no formato {self._esquema}")
                return self._esquema
            except ErroSketchfab as e:
                print(f"[ARKIDIA] formato {self._esquema}: {e}")
        raise ErroSketchfab("Credencial recusada nos formatos: " + ", ".join(esquemas))

    def pesquisar(self, texto, licenca, **filtros):
        p = {"type": "models", "q": texto, "downloadable": "true", "license": licenca, "count": 24}
        p.update({k: v for k, v in filtros.items() if v is not None})
        return self._json("/search", p)["results"]

    def modelo(self, uid):
        return self._json(f"/models/{validar_uid(uid)}")

    def baixar(self, uid, destino, limite_mb=60):
        """Baixa o GLB (ou o ZIP glTF). Devolve o caminho do arquivo."""
        links = self._json(f"/models/{validar_uid(uid)}/download", autenticar=True)
        tipo = "glb" if links.get("glb") else "gltf"
        if not links.get(tipo):
            raise ErroSketchfab("O modelo nao oferece GLB nem glTF")
        url = links[tipo]["url"]
        if urllib.parse.urlparse(url).scheme != "https":
            raise ErroSketchfab("Link de download inseguro")
        arq = os.path.join(destino, "modelo.glb" if tipo == "glb" else "modelo.zip")
        os.makedirs(destino, exist_ok=True)
        # Link temporario ja assinado: o token NAO vai junto.
        total, maximo = 0, limite_mb * 1024 * 1024
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENTE}), timeout=120) as r, \
                open(arq, "wb") as f:
            while bloco := r.read(1 << 20):
                total += len(bloco)
                if total > maximo:
                    raise ErroSketchfab(f"Modelo maior que {limite_mb} MB")
                f.write(bloco)
        if not total:
            raise ErroSketchfab("Download vazio")
        return arq
