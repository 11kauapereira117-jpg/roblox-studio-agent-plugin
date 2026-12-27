# MUNDO DO TEO: manual de PRODUCAO (base V3.4). E so isto que se le para fazer episodio

**Nao ler** em producao: memorias, codigo do motor, LEIA de versoes, episodios antigos, logs inteiros. Falta um nome? `grep '"gestos"' prod/catalogo.json` (ou mundos, rostos, pessoas, objetos, na_mao, sons, musicas, coisas). Falta um recurso? Resolver com o que existe; se nao der, anotar para o modo desenvolvimento e seguir.

## Roteiro de trabalho (meta: ate 20 passos). P = `python3 arkidia-3d-engine/mundos3d/prod/prod.py`
1. `P preparar && P novo EP`; copiar a narracao; `voz/falas.txt` com `arquivo|texto exato`; `P voz EP` devolve cada frase com inicio e fim.
2. Escrever `EP/ep.py` UMA vez, inteiro, usando `cam()`, `reacao()`, `reagem()`, `figurante()` de `v34/direcao34.py`; ele grava `EP/ep.json`. Rodar com `P confere EP` na mesma chamada; corrigir so com trocas pontuais no `ep.py`.
3. `P mede EP && P ver EP`: UMA folha (gancho, cenas complexas, climax e sinais). Defeito: corrigir e `P ver EP planos 7,12`, so os mexidos.
4. Previa do gancho (primeiros 10 s) para o usuario: `P render EP planos 0,1,2...`; esperar "aprovado".
5. `P render EP && P fecha EP` em segundo plano, um so comando. `fecha` ja faz a auditoria.
6. Se houver sinal: `P ver EP auto video`. Corrigir o plano e repetir 5: plano igual volta do cache, so o mudado e desenhado.
7. Entregar `EP/final.mp4`; `P consumo EP guardar`; 3 linhas de aprendizado na memoria do perfil; commit.
`P etapa EP historia` marca o fim de uma etapa sem comando (historia, cenas). Elenco e feito sozinho; pessoa ja feita e reaproveitada.

## Gastar pouco
- Cada passo rele a conversa inteira: juntar comandos numa chamada, nada de passo so para olhar arquivo.
- Resposta de comando ate 15 linhas. Nunca imprimir JSON, log ou lista de pasta inteira. Erro: ultimas 3 linhas do log.
- No maximo 3 imagens por episodio: folha antes, folha das correcoes, folha final so se houver sinal. Nunca ver quadro ja aprovado.
- Relato ao usuario: so em previa pronta, bloqueio ou entrega; 1 a 3 linhas.
- Mexeu no elenco ou na biblioteca depois do render? Tudo seria redesenhado: usar `render EP mesmo-elenco` se os planos prontos nao mudam de aparencia.
- Episodio novo comeca com a conversa resumida (`/compact`).

## ep.json
Topo: `dur, planos, legendas [[ini,fim,"texto com *destaque*"]], som, voz, kits, estilo_legenda, porta, desenhos, regra {diz, prova:[chave que esta no plano 0]}`. So da producao: `olhar:[segundos do climax]`. Copiar `kits`, `estilo_legenda`, `porta`, `desenhos` de `v34/modelo34.json`. `voz` = abertura da boca, 0 a 1, 30 por segundo.
Plano: `t, mundo, camera, gente{}, desfoque .45, nivel "A" ou "B", coisas [[nome,x,y,z,giro,escala]], fx [{nome,em,t,n,r,e,cor}] (1 por plano), move {k:{peca,chaves}}, plateia, limite`. Dentro do plano o tempo comeca em 0.
Pessoa: `q` nome do elenco; `em` [x,z] ou [[t,x,z]...]; `giro` graus; `y` do chao; `esc`; `faz`, `sente`, `olha` = valor ou [[t,valor,transicao]]; `olha` aceita ponto, "lente" ou "k.cabeca"; `foco` quem importa; `ouve` boca fechada; `segura` ver `na_mao` no catalogo; `toca [[ini,fim,"D",[x,y,z]]]`; `num` contador sobre a cabeca; `senta`, `danca`, `preso`; `perna`+`fase`+`modo` andar de joelhos.
Som: `{auto, ambiente, musica [[ini,fim,nome,vol .15 a .24]], sons [[t,nome,vol,lado,tom]], silencio}`; ate 1 efeito a cada 2 s sem contar passos; efeito conhecido no maximo 1 a cada 8 s.
Rua: mundo `rua25`, chao y -.062. Perna longa: a MESMA `perna` na cena e no elenco. Pessoa nova: `EP/gente_ep.py` que importa `gente34` e acrescenta linhas em `E`; objeto novo, so se a piada depender dele.

## Qualidade que nao se negocia
Quadro 0: fato impossivel ja acontecendo, alguem se mexendo. Primeiro corte ate 2,2 s; 6 a 9 planos em 10 s; cada corte traz informacao, reacao ou piada. 8 ou mais enquadramentos por episodio, nunca dois iguais seguidos, sem tremor. Ninguem parado. Mundo proprio por historia, com frente, meio e fundo cheios. Reacao: olho, rosto, corpo. Boneco quadrado sem redesenho. Legenda branca com palavra em menta, fora do rosto. Nunca mostrar a resposta antes da fala. Narracao intacta, -15 LUFS. Um degrau por episodio: primeiro segundo, contato de mao (2 por minuto), reacao em cadeia, recuo nas acoes fortes.
Olho humano obrigatorio (a maquina nao ve): roupa furando, mao no rosto, rosto cortado, piada que nao se entende. Dizer o que nao foi visto em movimento nem ouvido.

## Maquina nova
`prod/local.json` com os caminhos: `caixa` (script que roda o comando no Docker), `casa`, `godot`, `blender`, `py`, `ouvido`, `lib`, `trab`, `fonte`, `imagem`. `lib` sai de `v34/biblioteca.sh`. Blender 5.0.1, Godot 4.8, imagem pelo `producao/Dockerfile`. `P preparar` diz o que falta.
