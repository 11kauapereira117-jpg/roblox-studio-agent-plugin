# WORLDS 3D V1.2 (EXPERIMENTAL, aguarda aprovacao)
Camada nova por cima da V1.1, que fica intacta. Cena nova herda de `palco12.gd`; cena antiga ganha o visual novo trocando a primeira linha.

| Arquivo | Serve para |
|---|---|
| `corpo.py` | le as fichas de `../gente.py` e gera `atores.bin/json` (pele unica, ossos, pesos). `-- SAIDA TEL CHEF MENINA DONA`: 15 s |
| `pecas12.py` | coxinha gigante, balde de pipoca, grao |
| `projeto/ator.gd` | ator com linha do tempo: `caminho, vira, faz, sente, olha, pula, toca`, depois `pronto(fim)` e `viver(t)` |
| `projeto/materiais.gd` | tecido, jeans, pele, cabelo, casca, rosto, ceu, nuvem, poeira, lente |
| `projeto/palco12.gd` | luz, ceu, cameras prontas, poeira, mancha de sombra, vigia |
| `projeto/testes.gd` | as tres amostras; servem de exemplo de como escrever cena |
| `monta.sh`, `amostra.sh`, `blocos12.sh`, `junta12.sh` | projeto, folha de amostra, desenho em blocos, emenda com acabamento de luz |
| `confere.py` | le o relatorio do vigia e o MP4 |
| `som12.py`, `testes_som.json` | som e creditos |

Biblioteca: os `.glb` de `../exportar.py` e do episodio, mais `atores.*` e `pecas12.glb`, na mesma pasta com `Anton.ttf`.
Ordem: `corpo.py` · `amostra.sh` · desenho pequeno com `--vigia ARQ --passos ARQ --passo 2` · `confere.py` · `blocos12.sh BIB SAIDA CENA.gd|- "ARGS" 0-59 60-119 ...` · `junta12.sh` · `som12.py`.
Desligar para ganhar tempo: `--ssao 0`, `--lente 0`.

Roteiro -> plano -> fichas -> cena: `ROTEIRO.md` (passo obrigatorio antes de desenhar).
