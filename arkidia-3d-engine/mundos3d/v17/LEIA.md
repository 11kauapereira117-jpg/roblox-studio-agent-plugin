# WORLDS 3D V1.7 (experimental): um arquivo de cenas por video

Camada nova sobre a V1.6; nada antigo foi editado. Corpo aprovado na V1.5, animacoes e sincronia continuam iguais.

| Peca | Arquivo |
|---|---|
| Personagens (BETO, PIPO, BEBE, CIDA, PADEIRO, CARTEIRO, MOCA, MOCO) | `gente17.py` |
| Kit geladeira: 4 casas, rua, gigantes, geladeira por fora, pecas soltas | `kit_geladeira.py` (ajudantes em `forma17.py`) |
| Materiais (papel, casca, gelo, gotas, geleia, queijo, polpa, biscoito...) | `projeto/materiais17.gd` |
| Rosto com olho grande, curativo e carimbo; expressoes `pensando` e `orgulhoso` | `materiais17.py`, `carimbo17.py` |
| Cameras com nome, luz fria, vapor, placas de validade | `projeto/palco17.gd` |
| Diretor que le o arquivo de cenas | `projeto/cena17.gd` |

## Fazer um video
1. Uma vez por kit: `blender -b --factory-startup --python-exit-code 1 -P kit_geladeira.py -- LIB`; por personagem `... -P gente17.py -- PASTA NOME`; `python3 ../v13/junta_atores.py LIB PASTAS...`; `carimbo17.py LIB/carimbo.png "LINHA 1|LINHA 2" ...` (4 carimbos; textos do episodio so na chamada); copiar Anton.ttf para LIB.
2. Escrever `cenas.json` (fora do repositorio enquanto o video for inedito).
3. Quadros soltos: `folha.sh LIB SAIDA 360x640 projeto/cena17.gd "--cenas cenas.json" 0,30,60`
4. Render: `render17.sh LIB cenas.json BLOCOS 1080x1920`. Apagar um bloco e rodar de novo refaz so ele.
5. Fechar: `fecha17.py cenas.json BLOCOS Anton.ttf SAIDA.mp4 [NARRACAO]` (legenda, musica, efeitos, -15 LUFS, conferencia). Imagem unica: `contato17.py cenas.json VIDEO SAIDA.jpg`.

## Formato
`{dur, kits, cenario, legendas: [[ini, fim, "DUAS *PALAVRAS*"]], som: {pistas do som12}, planos: [...]}`. Tempo dentro do plano conta do comeco dele.
Plano: `t` inicio · `gente` {nome: {q, em [x,z] ou [[t,x,z]], giro, faz [[t,gesto]], sente [[t,cara]], olha [[t,"lente"|"nome.testa"|[x,y,z]]], data [[t,0..3]], amassa, esc, foco}} · `povo` [{n, q, area, faz, sente, vira, longe_de, onda}] · `coisas` [[peca,x,y,z,giro,escala]] · `fx` [{nome: carimba|tinta|po|olho, ...}] · `fachadas` · `frente` [[peca,x,y,distancia,escala,giro]] · `desfoque`, `luz`, `vapor`, `nevoa`, `cenario` · `camera` {nome, alvo, alvo2, vista (metros de cima a baixo), ate, az, az2, el, el2, lente, sobe, impacto [[t,forca]], chega/sai (chicote)}.

## Limites honestos
Sem placa de video: reflexo do vidro e gotas sao pintados no material, vapor e placa macia; nao ha vidro transparente nem luz rebatida de verdade. A boca so acompanha a voz quando houver narracao.
