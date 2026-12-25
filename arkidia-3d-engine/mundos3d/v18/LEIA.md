# WORLDS 3D V1.8 (experimental): cidade de comida, porta que abre, gigante com mao

Camada sobre a V1.7 (cameras, legendas, fechamento e atores continuam os de la).

| Peca | Arquivo |
|---|---|
| Cidade: cinema-sardinha, pote de mel aceso, hotel-queijo, iogurteria, casas-ovo, predios de caixinha, prefeitura-pudim, quitanda, carrinho, postes-cenoura, varais, teto com rodelas acesas, porta com prateleiras, cozinha | `kit_cidade18.py` |
| Gigante: cabeca, olhos que miram, palpebra, 3 bocas, mao com 13 poses (aberta a pinca), manga | `gigante18.py` |
| Moradores-comida: ALFACE, PAO, COGUMELO, BROCOLIS, CENOURA, TOMATE, QUEIJO, UVA | `gente18.py` |
| Luz noite/dia pela porta, ar iluminado, desfoque liso, mao e gigante | `projeto/palco18.gd`, `projeto/materiais18.gd` |
| Diretor | `projeto/cena18.gd` |

Uso igual ao da V1.7, trocando `folha.sh` e `render18.sh` por estes, e gerando `kit_cidade18.py`, `gigante18.py`, `gente18.py`. No json, `kits: ["cidade18", "gigante"]`; cenarios `S_18_a` a `S_18_n`, `rua piso casca teto fundo fora` (`fora` so quando a camera olha para a porta).

## O que entra a mais no arquivo de cenas
- `porta` no topo: `[[t, graus]]` no tempo do video. A luz do dia, as sombras e as lampadas seguem a porta sozinhas.
- `mao` no plano: `{chaves: [[s, x, y, z, q, giro, inclina, rola]], ombro, esc, leva: {quem, t, alto, tomba, roda}}`. x, y, z = ponto da pinca; q 0 aberta, 1 fechada; `alto` = altura do morador que fica entre os dedos.
- `gigante` no plano: `{chaves: [[s, x, y, z, giro, inclina, rola]], olha: [[s, x, y, z]], pisca: [[s, 0..1]], boca: [[s, riso|o|eca]], sobr: [[s, altura]]}`.
- `luz` muda so o que citar (`forca`, `ambf`, `sat`, `frente`...). `fx: poeirinha` = poeira na luz.

## Aprendido
- Quadro em pe mostra 5 a 6 m para cada lado: rua estreita, predios a x = 6.
- Heroi amarelo: nunca com predio amarelo atras no close; usar azul, verde-agua ou vermelho.
- Sombra de canto (ssao) e aplicada depois da lente e risca o desfoque: desligada nesta versao.
- Reflexos, ar iluminado e vidro sao simulados; nao ha luz rebatida de verdade.
