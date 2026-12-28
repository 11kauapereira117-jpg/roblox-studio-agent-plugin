# Diretor de roteiro do WORLDS 3D (`roteiro12.py`)

Entrada: o roteiro do usuario. Saida: `PLANO.json` -> fichas por corte + cena e som para o motor. Plano com erro NAO vira cena.
Fonte da historia continua sendo o usuario: aqui se organiza e se cobra, sem trocar a ideia dele. O que faltar (pista, eco, nome do secundario) se propoe e se pergunta.

## Passos
1. Escrever `episodios/EP/plano.json` a partir do roteiro (modelo pronto: `exemplo/coxinha.json`).
2. `python3 roteiro12.py conferir plano.json` ate dar 0 erros.
3. `python3 roteiro12.py fichas plano.json fichas.md` -> as seis fichas de cada corte; mandar ao usuario para aprovar ANTES do render.
4. `python3 roteiro12.py gerar plano.json PASTA`; render com `CENA=projeto/cena12.gd` e `--plano PASTA/cena.json` (blocos12.sh).
5. Vigia (`--vigia`, `--passos`), depois `roteiro12.py tela plano.json vigia.json legenda.ass 1080x1920`: confere lado de cada um no DESENHO e poe a legenda fora dos rostos.
6. Com narracao real: ajustar `dur` dos cortes e `em` das falas para os tempos medidos da voz e voltar ao passo 2.

## Regra -> onde e cobrada
| Regra | Cobranca |
|---|---|
| Uma crise, 60 a 120 s | `crise` em uma frase; atos inicio/escalada/climax/virada; ate 3 lugares; frase de resumo ("anos depois", "aos 18 anos"...) recusada; cada cena nasce por `mas` ou `portanto`, com `causa` |
| Tensao | sobe ate o climax, que termina entre 60% e 90% |
| Regra absurda | num corte do 1o ato, ate 15 s |
| Pista | objeto plantado ate 40%, visivel nos dois cortes, pago so depois de 2/3, com `sentido` |
| Eco | ultimo corte repete palavra ou imagem da promessa (ate 15 s), respondendo ou invertendo |
| Elenco | 1 protagonista; secundario com `nome`, `funcao` e fala de ate 8 palavras; troca de roupa recusada |
| Mapa antes da camera | `mapa.pos` (x, z em metros), `eixo`, `ameaca`; a camera NAO se escreve: sai do mapa, do foco e da funcao |
| Continuidade | eixo de 180 graus calculado; ninguem muda de lugar entre cenas sem andar; `quebra_eixo` so com motivo escrito |
| Funcao do corte | revelar escala, aproximar ameaca, mostrar reacao, quebrar expectativa |
| Escala | minimo 2 macros, 2 de baixo para cima, 2 gerais com sombra; 3 cortes seguidos no mesmo plano recusados; corte de 0,8 a 4,2 s; falar parado por mais de 2,2 s recusado |
| Luz | camera desvia sozinha da luz de frente; sombra de sol com borda firme e circulo escuro sob o que esta no ar |
| Audio | toda fala com `intencao`, todo corte com reacao e gancho (som, trilha `cai/corta/volta/sobe` ou `silencio`) |
| Ligacao | olhar, acao, objeto, som, impacto, escala, resposta, eco; o programa confere se a ligacao acontece mesmo |

O que o programa NAO julga: se a piada e boa, se a crise prende, se a pista surpreende. Isso continua sendo leitura humana.

## O que a camera resolve sozinha (`projeto/cena12.gd`)
- Pessoa + gigante no `foco`: lente a 4 m da pessoa, rente ao chao; o tamanho vem da perspectiva.
- Gigante no ar com `altura: baixa`: lente parada no meio da rua, com os predios em volta para dar o tamanho.
- Close ou medio de quem esta de costas: a pessoa olha por cima do ombro; nunca aparece a nuca.
- Duas pessoas: o quadro abre ate caber os dois com folga.

`foco` coisas: nome em `coisas`, com `chaves` (`em` = "corte+segundos", `pos` x y z, `escala`, `modo` cai/macio/reto) e `ate`.
