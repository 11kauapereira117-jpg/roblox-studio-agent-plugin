# Motor 2 - bonecos, animacao e estilo SALVOS a pedido do dono em 29/12/2026 (ramo separado; a versao principal nao mudou)
**Comecar:** `./instala.sh PASTA` e `export M2=PASTA`.
Personagens: `python bloco2.py SAIDA` (nunca `gente2.py`, que gera o corpo recusado). Cena: `cenas2/NOME.py` com `LEG`, `SOM`, `CALA` e `monta(D)`.
1. `M2=SAIDA blender -b -P anima2.py -- NOME PASTA 0 FIM 14 .34 2` previa
2. `M2=SAIDA blender -b -P confere2.py -- NOME` conferente
3. mesmo comando 1 com `1 .75 3` = final (um processo so; retoma de onde parou)
4. `python som2.py NOME PASTA SAIDA.mp4` som, legenda e fechamento
Cenas com roteiro inedito ficam fora do Git (repositorio publico).

## Atuacao hibrida (atua3.py)
Camadas: movimento gravado de gente (tronco, cabeca, bracos, pernas) > chaves a mao somadas > maos e contato > olhar > rosto > balanco atrasado de cabelo e pano. `Papel3(nome).clipe(t0, t1, "22_03", mapa=[(t, tempo_do_clipe)], em=(x, y, giro), giro=.4, partes="tcbp", peso)`.
`giro` < 1 mantem o ator de frente; `leva` desloca o quadril com os pes plantados; `soltaE/soltaD` = 1 passa a mao para as chaves; `mira` = quanto a cabeca obedece ao olhar.
Movimentos: baixar os BVH do acervo CMU e rodar `python mocap2.py PASTA_BVH $M2/mov 22_03 23_03 ...` (os ja convertidos ficam em `base/mov`). Interiores: `lugar2.py`.
Credito: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
Mixamo: nao usado; exige conta Adobe do dono e os arquivos soltos nao podem ir para repositorio publico.
Encenacao: um gesto por plano, rosto a 3/4 (olhar "trapaceado" para a camera), camera so aproxima devagar.

## ESTILO SALVO (referencia: previa do portal) - nao mudar sem pedido
- Bonecos: `base/*.npz` (gerados por `bloco2.py`) + rosto de `rosto2.py`. Blocos pequenos de cantos macios, maos com dedos, roupa com pregas. Nao refazer nem trocar por outro corpo.
- Animacao: exagero de desenho com massa: antecipa, bate, achata, balanca e assenta. Uma acao por plano, rosto visivel, camera chega devagar e so treme na pancada.
- Visual: cor viva, sol quente, sombra macia, fundo em camadas com vida (petalas, bandeirinhas), legenda curta com uma palavra colorida. Final `1 .75 3`.
- Cenarios: `mirante2.mirante()`, `lugar2.cozinha()`, `lugar2.quarto_vo()`, `mundo2.rua()`.
- Efeitos (`efeitos2.py`): `Portal`, `Estrelas`, `cai_de_cara`, `prato` (cara achatada), `desamassa`, `sanfona` (peso na cabeca).
- A melhorar: camera colada no rosto na hora da batida; de frente o achatado ainda parece cabeca grande.
