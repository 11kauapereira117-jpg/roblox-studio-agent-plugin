# Motor 2 (experimental, NAO aprovado)
Personagens: `python bloco2.py SAIDA` (nunca `gente2.py`, que gera o corpo recusado). Cena: `cenas2/NOME.py` com `LEG`, `SOM`, `CALA` e `monta(D)`.
1. `M2=SAIDA blender -b -P anima2.py -- NOME PASTA 0 FIM 14 .34 2` previa
2. `M2=SAIDA blender -b -P confere2.py -- NOME` conferente
3. mesmo comando 1 com `1 .75 3` = final (um processo so; retoma de onde parou)
4. `python som2.py NOME PASTA SAIDA.mp4` som, legenda e fechamento
Cenas com roteiro inedito ficam fora do Git (repositorio publico).

## Atuacao hibrida (atua3.py)
Camadas: movimento gravado de gente (tronco, cabeca, bracos, pernas) > chaves a mao somadas > maos e contato > olhar > rosto > balanco atrasado de cabelo e pano. `Papel3(nome).clipe(t0, t1, "22_03", mapa=[(t, tempo_do_clipe)], em=(x, y, giro), giro=.4, partes="tcbp", peso)`.
`giro` < 1 mantem o ator de frente; `leva` desloca o quadril com os pes plantados; `soltaE/soltaD` = 1 passa a mao para as chaves; `mira` = quanto a cabeca obedece ao olhar.
Movimentos: baixar os BVH do acervo CMU e rodar `python mocap2.py PASTA_BVH $M2/mov 22_03 23_03 ...` (nao ficam neste repositorio). Interiores: `lugar2.py`.
Credito: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
Mixamo: nao usado; exige conta Adobe do dono e os arquivos soltos nao podem ir para repositorio publico.
Encenacao: um gesto por plano, rosto a 3/4 (olhar "trapaceado" para a camera), camera so aproxima devagar.
