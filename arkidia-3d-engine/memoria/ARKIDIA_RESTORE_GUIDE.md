# Como recuperar

O usuario so precisa pedir: "restaure o motor PERFIL na versao estavel". O resto e para o Claude. Comandos a partir de `arkidia-3d-engine/`.

## 1. Abrir a versao estavel (nao mexe na atual)
    python3 producao/motor.py abrir ARKIDIA_YOUTUBE_LONG /abs/pasta_nova
Sem o `motor.py`: `git worktree add /abs/pasta_nova COMMIT`; o commit de cada versao esta em `perfis/motores.json`.

## 2. Desfazer uma mudanca ruim em um perfil
`python3 producao/motor.py conferir PERFIL` lista os arquivos. Devolver so esses: `git checkout COMMIT -- ARQUIVO`. Se o arquivo for compartilhado, testar os outros perfis.

## 3. Ferramentas (cerca de 15 min, tudo gratuito)
    docker build -t arkidia:godot -f producao/Dockerfile producao
    python3 -m venv /abs/venv && /abs/venv/bin/pip install -r producao/requisitos.txt
Godot 4.8: baixar de ARKIDIA_ENGINE_REGISTRY.md e conferir a soma. Modelos de voz em uma pasta com `kokoro-v1.0.onnx`, `voices-v1.0.bin` e `ouvido/` (`producao/colab.py`, funcao `instalar_voz`, baixa e confere). Com narracao pronta, o longo nao usa esses modelos.
3D: comandos provados em ARKIDIA_SHORTS_3D_MEMORY.md, secao "Ponto de restauracao".

## 4. Conferir o longo sem refazer o episodio
    python3 producao/longo.py episodios/ep01_desenhos --obra /abs/obra --python /abs/venv/bin/python --voz /abs/voz --godot /abs/Godot --caixa arkidia:godot --so 240,4000,9000
Os `conf_*.jpg` devem ter a mesma imagem dos planos guardados. Prova de 24/12/2026, em pasta limpa, com imagem Docker, Godot e bibliotecas baixados de novo: roteiro e tempos identicos, 12 quadros com PSNR de 34 a 40 dB (so ruido de compressao), 34 s. A remontagem do MP4 (item 5) nao foi repetida nesse dia; foi o caminho usado na entrega do episodio.

## 5. Remontar o MP4 do ep. 1 sem desenhar de novo
1. Baixar os 33 pacotes do rascunho `longo-ep01_desenhos-v1`:
   `gh api "repos/DONO/REPO/releases/495457622/assets?per_page=100" --jq '.[]|[.id,.name]|@tsv'` e, para cada um, `gh api -H "Accept: application/octet-stream" repos/DONO/REPO/releases/assets/ID > NOME`.
2. `sha256sum -c --ignore-missing /abs/memoria/ep01_pacotes.sha256` na pasta dos pacotes.
3. O comando do item 4 com `--so_tempo` no lugar de `--so`; depois `python3 producao/longo_nuvem.py montar episodios/ep01_desenhos /abs/obra /abs/pacotes /abs/venv/bin/python`.
Se os pacotes sumirem: mudar `versao` em `pedidos/longo.json` e enviar; o GitHub desenha tudo de novo em cerca de 5 min.

## WORLDS 3D V1.5 (episodio da pia)
1. `python3 producao/motor.py abrir ARKIDIA_WORLDS_3D /abs/pasta_nova`
2. Dentro da pasta nova: `bash arkidia-3d-engine/episodios/pia/ferramentas/restaura.sh /abs/blender /abs/pasta_dos_modelos` (14 s medidos).
A narracao e o video pronto NAO estao no repositorio (publico): a narracao e o arquivo original do usuario. A etiqueta da versao existe so localmente; vale o commit.

## WORLDS 3D V3.4 (estavel, base do Mundo do Teo)
1. `python3 producao/motor.py abrir ARKIDIA_WORLDS_3D /abs/pasta_nova`
2. `BLENDER=/abs/blender PY=/abs/python bash arkidia-3d-engine/mundos3d/v34/biblioteca.sh /abs/LIB` (10 s; Python com numpy, Pillow)
3. Conferir com `v34/modelo34.json` em `folha.sh`; letra das legendas: `fontes/FredokaForte.ttf`.

## WORLDS 3D V2.0 (anterior)
1. `python3 producao/motor.py abrir ARKIDIA_WORLDS_3D /abs/pasta_nova`
2. Refazer os modelos para uma pasta LIB: `gigante20.py`, `v18/kit_cidade18.py`, `kit20.py`, `gente20.py`, `arte20.py`, `v13/junta_atores.py` (passos em `mundos3d/v20/LEIA.md`).
3. O arquivo de cenas do episodio nao fica no repositorio enquanto o video for inedito.
