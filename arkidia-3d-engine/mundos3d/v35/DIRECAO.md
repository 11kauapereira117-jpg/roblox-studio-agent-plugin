# Direcao cinematografica do Mundo do Teo (candidata, aguardando aprovacao)

**Antes de escrever os planos**
1. O absurdo esta no quadro 0, ja acontecendo. Nada de apresentar antes.
2. Cada corte nasce de um acontecimento (impacto, queda, olhar, revelacao), nunca do relogio.
3. A cena tem que ser entendida e ter graca sem som.
4. Ninguem so anda ou gesticula: todo personagem segura, leva, empurra ou sofre alguma coisa.
5. Variar a escala: camera baixa, de cima, close e um plano grande. Cada uma com motivo.
6. Cada acontecimento cai na palavra que ele ilustra. A voz oficial nao muda.

**Recursos**
| O que | Onde |
|---|---|
| Objeto puxado, cuspido, empurrado | `direcao35`: `suga`, `solta`, `junta`, `desliza` |
| Bandeirinhas que reagem ao vento | `direcao35.bandeiras(em, forca(t), ...)` |
| Luz do acontecimento nos rostos | `direcao35.luz_portal` + `escurece35` no plano (exige `calma35`) |
| Historia unica da sala em varios cortes | escrever `move` em tempo do filme e usar `direcao35.corta(M, inicio_do_plano)` |
| Sair do portal e bater na mesa | `acoes35.sai_do_portal(t)` |
| Abraco com os dois rostos visiveis | `acoes35.agarra_por_tras(t)` |
| Pecas de festa soltas | kit `festa35`: `cadeira35`, `copo35_*`, `prato35`, `guarda35_*`, `chapeu35`, `corda35`, `bandeira35_*` |

**Cuidados aprendidos**
- Abraco de frente esconde sempre um rosto: usar por tras ou de lado.
- Mao que da a volta no corpo atravessa a roupa: um braco na frente, o outro no ombro.
- Conferir quadro a quadro o caminho de objeto grande perto de cabeca.
- `gira`/`quadril` em so algumas chaves faz o pe escorregar: declarar em todas.
