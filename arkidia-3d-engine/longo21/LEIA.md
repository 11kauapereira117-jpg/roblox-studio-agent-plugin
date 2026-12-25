# Motor longo V2.1 (ARKIDIA_YOUTUBE_LONG, experimental)

Continua a V2 (`../longo2`, intocada) no episodio do tamanho das coisas. Usa de la: atuacao, camera, som, fecha, moveis, assar, luz.

- `contato.py`: `marca` acha onde os corpos encostam e amassa pele e roupa dos dois lados; `encosta` leva um corpo ate o contato com a profundidade pedida; `gruda` prende a mao numa superficie que se mexe; `zoom` e o gesto do poder. Reprova contato fundo demais sem desenhar.
- `cao.py` + `projeto/bicho.gd`: cachorro articulado (anda, trota, galopa, senta, orelha e rabo soltos, expressoes); canal `esc` muda o tamanho sem mudar as proporcoes.
- `projeto/boneco.gd`: elenco por ficha (cabelo, roupa, acessorio, medidas).
- `cenas/contato.py`: teste curto de contato. `monta.sh CENA.json AMBIENTE SAIDA [processos] [quadros por bloco]`.

Armadilhas ja vistas: camera fora do quarto da imagem branca (passar sempre a lista CENARIO para `conferir_foco`); depois de `anda` zerar pdw e pew.

## Consolidado em 25/12/2026 (aprovacao provisoria do teste de contato)
- `gente.py`: `Gente` = Ator com **ombro vivo**: quando a mao presa nao chega, o ombro avanca ate 7 cm, depois o tronco inclina (menos mao afastada, sem esticar braco). `corre` (corrida sem pe escorregando, com `susto`), `montado`/`redea` (montar num bicho de qualquer tamanho), `Coisa` (objeto que entra no contato: `bolas` com moleza 0 = duro), `FICHA`/`TIPO` com 6 figurantes.
- `gestos.py`: `carinho` (o bicho reage), `abraco` (bochecha amassa), `tamanho` (cresce ou encolhe com peso), `parte`, `costas`.
- `projeto/coisas.gd`: hamburguer, louca, mesa que quebra, cadeira, carro, onibus, predio por andares, rachadura, entulho, poeira. Lista `coisas` no quadro: [nome, matriz, extra].
- `lugares.py` + `assar.py`: `cozinha` e `avenida` (dia e tarde). Quadro aceita `borra` (velocidade) e `tom` (sombra que cai na cena).
- `som.py`: mistura estereo com musica por trecho, ambiente e efeitos sinteticos (@grave, @ronco, @sobe, @incha, @encolhe).
- `junta.sh`: emenda os blocos SEM mexer na cor e compara a cor antes e depois.

Regras de direcao que o teste ensinou: por cima do ombro, camera a no maximo 70 cm da mao e a mao ao lado da cabeca (a cabeca e grande e tapa tudo); objeto gigante ao lado do rosto, nunca na frente; a parede e um corpo separado do objeto que aperta, senao o objeto incha; material novo tem de nascer antes de `hora`, senao fica sem luz.
- `cortes.py`: assenta a pose depois de cada corte e mede pulos de 1 ou 2 quadros no video pronto.

## Episodio inteiro (25/12/2026): como escrever cenas depressa
- `palco.py`: linguagem de cena. `P = Palco("NN", dur, [(t, lugar[, hora]), ...])`, depois `em` (poe alguem no plano com pose, rosto e olhar), `anda/corre/pula/maos/fala`, `zoom` + `poder` + `cresce`, `o` (objeto; `voa` para o que e arremessado; `seg=P.palma/punho/duas` para o que vai na mao), `carro`, `povo`, `po/baque`, `som`, `cam`. `P.grava(PASTA)` escreve um JSON por lugar seguido, a lista de sons no tempo certo e ja imprime defeitos de atuacao, contato e camera.
- `lugares2.py`: quintal, sala de aula, refeitorio e escritorio. `elenco.py`: fichas do elenco de apoio (professora, alunos, vizinho, idosa, policial, engenheiros, executivos, familia).
- `projeto/coisas.gd`: mais de 40 objetos novos (escola, quintal, rua, escritorio, herois). `projeto/ambiente.gd`: luz propria para cada sala fechada.
- `cortes.assenta_tudo`: assenta sozinho a pose depois de todos os cortes. `som.py`: musica aceita entrada e saida suaves.
- Ordem que rende: conferencia so por numeros (2 s por bloco), folha com 2 momentos por plano (25 a 45 s), correcao, e so entao o desenho final, que continua de onde parou.

Armadilhas: movimento marcado no instante exato do corte parte da posicao do plano ANTERIOR (comecar 0,05 s depois); camera atras do heroi precisa de 90 cm para o lado, senao a cabeca tapa o assunto; quem monta bicho gigante so aparece de lado; canal que muda de tamanho (`esc`) continua valendo no plano seguinte.
