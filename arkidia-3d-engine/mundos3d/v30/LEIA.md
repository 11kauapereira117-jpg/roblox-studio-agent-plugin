# WORLDS 3D V3.0 (candidata): V2.9 inteira + elenco jovem, escola, festa, jardim, carro e numeros sobre a cabeca

Nada da V1.2 a V2.9 foi alterado. Montar: `monta.sh PASTA`. Quadros soltos: `folha.sh`. Render: `render30.py`. Fechar: `fecha30.py` (sons da V2.8).

- **Elenco** `gente30.py -- SAIDA NOMES...`: uma linha por pessoa em `T30`: pele, roupa, calca, sapato, cabelo, pecas, corpo mais fino (kx, ky), iris, olho. Pecas novas: `calcas longa terno aberta=HEX saia=HEX manga= gola= meia= calcao= anel=`; cabelos `heroi longo longo_cacho rabo`. Vestido sentado: usar a versao sem `saia` (ex.: `JULIA_S`), senao os joelhos furam o tecido. O `atores.bin` e refeito inteiro: gerar sempre TODOS os nomes juntos.
- **Lugares** `kit30.py -- LIB escola|festa|jardim|soltas`: mundos `escola`, `festa`, `jardim` (noite, banco em 0,-1.33) e `tardinha` (rua24 ao entardecer). Pecas: `carro30` (4 lugares; motorista em .43,.60,.10; atras em z -1.27), `celular30`, `copo30`.
- **Numeros** (`cena30.gd`), por pessoa: `"num": "27"` ou `[[t, 1043], [t, 2086, dur]]` (conta e da um pulo), `num_cor`, `num_esc`, `num_y`.
- **Danca** por pessoa: `"danca": 1.0` (maquina de lavar com defeito: gira, trava, treme); .3 a .6 para figurante.
