# WORLDS 3D V1.3 (EXPERIMENTAL, aguarda aprovacao): acabamento limpo
Camada sobre a V1.2, que fica intacta. So muda: malha e cor dos atores (`corpo13.py`), material de roupa, pele e cabelo (`projeto/materiais.gd`), andar, correr e apoiar o pe (`projeto/ator.gd`), luz quente opcional (`projeto/palco13.gd`, `luz_quente()`).
Camera, vigia, roteiro, som, rosto e contato sao os da V1.2: as cenas dela rodam aqui sem mudar nada.
1. Atores: `blender -b -P corpo13.py -- PASTA NOME` (1 a 2 s cada, em paralelo) e `junta_atores.py BIB PASTA...`. O resto da biblioteca e o mesmo da V1.2.
2. Desenho: `blocos13.sh` (mesmos argumentos do `blocos12.sh`); depois `../v12/junta12.sh`, `../v12/som12.py`, `../v12/confere.py`.
Amostra aprovavel: `projeto/amostra13.gd` + `som_amostra.json`.
