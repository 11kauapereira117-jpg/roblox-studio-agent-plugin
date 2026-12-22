# ARKIDIA 3D ENGINE: AssetFinder

Pesquisa modelos no Sketchfab, baixa o aprovado pela API oficial, importa no Blender, verifica, renderiza um video de
teste e guarda em uma biblioteca. Projeto independente do plugin deste repositorio.

## Uso (GitHub > Actions > "ARKIDIA - AssetFinder" > Run workflow)

1. `pesquisar`: le o roteiro em portugues e mostra 3 ou 5 opcoes por item, com imagem, autor, licenca, esqueleto e
   animacoes. Nao usa token. O artefato traz `opcoes.html`.
2. `importar`: baixa o UID aprovado, importa (glTF/GLB), gera `modelo.blend`, previas, `relatorio.json` e `video.mp4`
   (5 s, 540x960, 24 FPS).
3. Com `salvar` marcado, guarda em `biblioteca/` e atualiza `biblioteca/CREDITOS.md`, para colar na descricao do video.

O passo 2 usa o secret `SKETCHFAB_API_TOKEN`. A chave so chega ao passo de download, nunca e impressa e nao e enviada ao
servidor de arquivos.

## Autenticacao

A pagina oficial de [download](https://sketchfab.com/developers/download-api/downloading-models) so documenta OAuth
(`Bearer`). A chave pessoal (`Token`) e documentada para a Data API em geral. O campo `autenticacao` escolhe o formato.

## Regras de selecao

- So CC BY e CC0. Fora: NC, ND, SA, Editorial e Standard. A licenca e conferida de novo no download.
- Fora: franquias conhecidas, conteudo restrito, mais de 40 mil faces, mais de 40 MB e malhas identicas publicadas por
  varias contas.
- Os filtros nao garantem a titularidade: confira a pagina do modelo antes de aprovar.
- Modelos apresentados como Roblox recebem aviso ALTO. As
  [diretrizes da Roblox](https://en.help.roblox.com/hc/en-us/articles/115001708126) exigem contrato para uso comercial
  dos avatares classicos R6/R15 e derivados, e a licenca CC de quem publicou o modelo nao substitui isso.

## Testes

    python3 -m unittest discover -s arkidia-3d-engine/testes
