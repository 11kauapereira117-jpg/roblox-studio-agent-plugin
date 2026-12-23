# Estado do projeto em 23/12/2026 (pausa pedida pelo usuario)

**PAUSADO.** Direcao artistica em redefinicao: havera dois perfis visuais distintos sobre a mesma infraestrutura.
Ate nova instrucao: nao criar personagens nem materiais visuais, nao renderizar, nao iniciar episodios, nao excluir nem reconstruir nada.

Motor aprovado (backup, episodio dos clones): commit `f702e81`.

## Medido
| O que | Tempo |
|---|---|
| Clones, do pedido a entrega | 2 h 34 min |
| Teste "A prova", roteiro ao MP4 final corrigido (14:26:44 a 15:23:54 UTC) | 57 min |
| Teste "A prova", ate o primeiro MP4 completo (15:08:49) | 42 min |
| Previa de 76 planos: antes / depois das correcoes | 9 min 02 s / 5 min 24 s |

Meta de 20 a 35 min: NAO atingida no teste. Causas: maquinas paradas na instalacao (ate 14 min), rodadas de correcao, reinicio da sessao (cerca de 8 min).

## Em aberto
- Execucao 51370186135 (segundo teste do render, do zero) foi iniciada antes da pausa; resultado ainda nao conferido. O MP4 dela vai para o rascunho `video-prova`.
- Execucao 51363294297: lote 4 travado desde 15:03; o plano dela ja foi feito por outra maquina.
- `pacotes_do_dia` (github.py): no GitHub o conjunto ainda nao fechou (109 pacotes); as maquinas seguem pela rede com limite de tempo. O laco que completa os que faltam foi escrito e NAO testado.
- Ultimos 10 s de "A prova" com voz provisoria (bloco narrador_1f0d876d), por falta de credito gratis no Lovable. Pedido em formato de script ainda nao testado.
- Olhos das criancas em cena com adultos, coque e crespo: corrigidos e vistos em ficha; sem conferencia em video final.
- Uso comercial diario do GitHub Actions: risco nao resolvido (ver REGRAS.md).

## Shorts: nova direcao artistica (AGUARDANDO APROVACAO)
Perfil separado em `shorts/` (estilo.py, exportar.py, roteiro.json). O motor, o perfil do Lucas e as bibliotecas nao mudaram: tudo e registrado em tempo de execucao.
Tres imagens de teste em `shorts/aprovacao/`. Nada mais deve ser produzido antes da aprovacao. Criaturas e personagens ainda nao foram testados em movimento; o caracol e um cenario parado, falta dar juntas a ele.
