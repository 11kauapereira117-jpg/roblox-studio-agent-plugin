# WORLDS 3D (EXPERIMENTAL, perfil dentro do SHORTS_3D)
Mundos absurdos com diferenca de escala. Personagens proprios, arredondados. Nao usa nem altera os outros motores.

| Arquivo | Serve para |
|---|---|
| `forma.py` | formas arredondadas, cor por vertice, sombra de contato ja pintada na peca |
| `gente.py` | `ELENCO`: Tel (mecha azul), 7 moradores, padeiro gigante. Morador novo = uma linha de ficha |
| `cidade.py`, `exportar.py` | casas de comida, carros, barracas, mao gigante, padaria. Gera a biblioteca em uns 18 s: por isso os `.glb` nao ficam no repositorio |
| `projeto/mundo.gd` | base de qualquer mundo: carrega, materiais, luz, camera, medicao |
| `projeto/boneco.gd` | corrida, panico, mergulho, pendurado, varrer, acenar, apontar..., rosto e piscada |
| `projeto/cena.gd` | a cena da padaria. Mundo novo = outra cena que herda de `mundo.gd` |
| `desenhar.sh`, `som.py`, `montar.sh` | desenho em paralelo, som, MP4 conferido |

Ordem: `blender -b -P exportar.py -- BIB` · na caixa: `GODOT=... desenhar.sh BIB SAIDA 300` · `python som.py padaria_pistas.json som.wav` · `montar.sh SAIDA 300 som.wav final.mp4`.
Antes do desenho final: amostra com `--passo 24` (12 quadros, 5 s) mostra a cena inteira.

Episodio (padrao): `blocos.sh` e `juntar.sh` desenham e unem; por ultimo `python trilha.py NARRACAO.wav PISTAS.json VIDEO.mp4 FINAL.mp4` escolhe uma musica por virada da historia e escreve `FINAL_creditos.txt`, que vai na legenda da postagem.
