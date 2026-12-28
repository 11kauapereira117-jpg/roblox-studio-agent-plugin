# Camera dirigida (PADRAO, aprovada pelo dono em teste de 16 s)
Voltar atras: nao usar `camera35`. Versao anterior inteira: commit `a701515`.

`from camera35 import *`

## Planejar antes de escrever (uma linha por plano)
`quem sente ou decide | acontecimento e a palavra dele | tamanho | a camera faz o que, e por que | em quem fica o foco`
Sem resposta para o "por que", a camera fica quieta.

## Enquadramentos prontos (preferir estes)
| Momento | Escrever |
|---|---|
| Quadro 0 impossivel e quem sente | `gancho(fato, rosto, quando, "motivo", quem="T")` |
| Correr, chegar | `corrida("F", chega, "motivo")` |
| Batida e virada da frase | `golpe(alvo, bate, vira, rosto, "motivo", "F", "T")` |
| Close de objeto | `objeto(ponto)`; do objeto ao rosto: `objeto_rosto(ponto, rosto, quando, "motivo", "F")` |
| Conversa e contraplano | `olhaA, olhaB = conversa(a, b, yA, yB)`; depois `olhaA()` e `olhaB(movs=[...])` |
| Aproximacao emocional | `movs=[aproxima(rosto, quando, "motivo")]` |
| Respiro | `respiro(rosto, "F")` e `respiro=1` no plano |
| Corpo que cresce ou deforma | `transforma(parte, corpo, cresce, dur, "motivo", alto=)`: detalhe, depois desce e abre com ele |

`gancho` e `transforma` ainda nao foram vistos em video: olhar com cuidado na abertura.

## Recursos para montar outros
| Momento | Escrever |
|---|---|
| Tempo de uma palavra | `F = Fala(palavras, inicio_do_plano)`; `F("casa")`, `F("casa", 2)` a segunda, `mais=.1`, `fim=True` |
| Movimento na palavra ou no golpe | `mov(F("casa"), .9, "motivo", alvo=, vista=, az=, el=, lente=)` dentro de `movs=[...]`; ele parte antes para chegar na hora |
| Acompanhar quem anda ou corre | `dirige(segue("P"), "aberto", ...)`: abrir na frente dele e deixar passar; o `mov` pode baixar ou fechar |
| Conversa | `ombro(de, para, altura_do_rosto, lado=1)` e contraplano `ombro(para, de, altura, lado=-1)`; pessoas a 1,2 a 1,5 m |
| Quem importa muda | `foco=["A.cabeca", foca(F("palavra"), "B.cabeca")]`; menos fundo nitido = `faixa` menor |
| Detalhe que vira emocao | comecar em `"detalhe"` no objeto e `mov` para o rosto |
| Respiro | `"close"`, `deriva=.03`, sem `movs`, plano com `respiro=1`: 2 a 4 s segurando |

Tamanhos: mundo, aberto, medio, close, detalhe.

## Regras de direcao
- Uma ideia por plano: no maximo uma viagem de camera e uma troca de foco.
- Viagem de .5 a .7 s em susto; .9 a 1.5 s em descoberta e emocao. Tranco so em batida real.
- Depois de um movimento forte, um plano quieto. Emocao pede corte mais longo.
- Cada bloco de uns 14 s mistura 3 tamanhos e tem 1 movimento que importa, ate o fim do video. `P confere` avisa (aviso, nao obrigacao): nunca cortar para cumprir numero.
- Por cima do ombro: braco de quem esta de costas fica baixo, senao tampa o outro. Ao fechar, mover o `alvo` para o rosto.
- Mesa na frente da corrida: subir `el` para 9 a 12.
- Conferir na folha o comeco, o meio e o fim de CADA movimento.
- Poses em `corpo` nunca com dois tempos iguais (o personagem some).
