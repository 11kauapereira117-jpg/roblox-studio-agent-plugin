# Motor 2 (experimental, NAO aprovado)
Personagens: `python bloco2.py SAIDA` (nunca `gente2.py`, que gera o corpo recusado). Cena: `cenas2/NOME.py` com `LEG`, `SOM`, `CALA` e `monta(D)`.
1. `M2=SAIDA blender -b -P anima2.py -- NOME PASTA 0 FIM 14 .34 2` previa
2. `M2=SAIDA blender -b -P confere2.py -- NOME` conferente
3. mesmo comando 1 com `1 .75 3` = final (um processo so; retoma de onde parou)
4. `python som2.py NOME PASTA SAIDA.mp4` som, legenda e fechamento
Cenas com roteiro inedito ficam fora do Git (repositorio publico).
