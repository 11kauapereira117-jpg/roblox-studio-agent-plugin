# WORLDS 3D V1.5 (personagem APROVADO em 24/12/2026)
Habitante de blocos com proporcao medida na referencia. Entra por cima da V1.4 (precisa de `v12/`, `v13/`, `v14/`); nada antigo foi alterado.
1. Corpo: `blender -b --factory-startup --python-exit-code 1 -P v15/gente15.py -- PASTA_BASE BASE` e o mesmo com `FUNDO`; juntar com `v13/junta_atores.py LIB PASTA_BASE PASTA_FUNDO`.
2. Projeto: `bash v15/monta.sh PASTA CENA.gd` (cena comeca com `extends "res://palco15.gd"`).
3. Ficha parada: cena `projeto/ficha15.gd`, `--lista 0,1,2...` (0 frente, 1 tres quartos, 2 lado, 3 costas, 4 rosto neutro, 5 rosto surpreso, 6 corpo surpreso, 7 rosto de lado); `--anda 1` = teste de passo (0-7 anda, 8-15 corre). Pelo menos 2 quadros por processo.
- Novo habitante: linha em `GENTE` (pele, casaco, calca, sapato, bone opcional). Medidas do corpo em `M`.
- As juntas mudam ANTES de exportar (`medidas()`), senao ombro solta e joelho dobra.
- Cenario inteiro do motor Blender: `blender -b --factory-startup --python-exit-code 1 -P v15/cenario15.py -- LIB feira_dia` (gera `S_feira_dia.glb` em LIB e o mapa de chao em `v15/mapas/`).
- Diretor: `projeto/cena15.gd` com `--plano PASTA/cena.json`; render em blocos `blocos15.sh`. Chaves novas do plano na memoria do perfil.
- Limite conhecido: na corrida, joelho muito alto aparece na frente da barra do casaco (2 de 8 quadros).
