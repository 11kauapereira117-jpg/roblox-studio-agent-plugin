# WORLDS 3D V2.6 (candidata): refinamento em cima da V2.5, que fica intacta em `../v25`

- `cena26.gd`: quem esta em `livre` chuta, torce o tronco e balanca os bracos sozinho. `luta` por pessoa: 0 desliga, .4 calmo, 1 normal, 1.35 panico. Mao em `toca` continua presa no lugar.
- `voo26.py`: `voo(..., tropeco=.30)` = desequilibrio no chao antes de sair; `desce` freia, encosta e recupera. Para dobrar o joelho na chegada: `agacha=[t, t+.22, .24, .30]` no quadro em que encosta.
- `palco26.gd`: sol menor, sombra difusa, mais ambiente. Por plano, `luz={...}` continua valendo.
- `gente26.py`: quinas do corpo mais macias; sombra viva grafite (pele 535A6E, roupa 3C4354, calca 2D3240). Mais escuro que isso perde os bracos.
- `kit26.py`: `torre26` (3 estilos de fachada, sacada, toldo, telhado util), quarteirao de tras para plano alto, bancas, canteiros, padaria e escritorio com objetos.
- `legenda_menta.json`: estilo de legenda aprovado (branco, menta, contorno escuro, 2 linhas).
- Voltar para a anterior: usar `../v25/render25.py` e os kits da V2.5.

Cuidados: pessoa em `livre` com inicio depois do 0 fica no `em` ate la (dar `em` igual ao ponto de partida). Lente 24 e `vista` 6 a 10 para altura; olhar para baixo com `el` 33 a 44.
