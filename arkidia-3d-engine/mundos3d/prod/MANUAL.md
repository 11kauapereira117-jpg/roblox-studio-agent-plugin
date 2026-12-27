# MUNDO DO TEO: manual de PRODUCAO (base V3.4). E so isto que se le para fazer episodio

**Nao ler** em producao: memorias, codigo do motor, LEIA de versoes, episodios antigos, logs inteiros. Falta um nome? `grep '"gestos"' prod/catalogo.json` (ou mundos, rostos, pessoas, objetos, na_mao, sons, musicas, coisas). Falta um recurso? Resolver com o que existe; se nao der, anotar para o modo desenvolvimento e seguir.

## Roteiro de trabalho (meta: ate 20 passos). P = `python3 arkidia-3d-engine/mundos3d/prod/prod.py`
0. Sessao nova: `ls CLAUDE.md arkidia-3d-engine` tem de existir; senao, `git fetch origin claude/experimento-hibrido-25d && git checkout claude/experimento-hibrido-25d`. Depois `bash arkidia-3d-engine/mundos3d/prod/instalar.sh` (2 min; repetido, 30 s ou menos): tem de terminar com "99 de 99 pecas identicas".
1. `P preparar && P novo EP`; copiar a narracao; `voz/falas.txt` com `arquivo|texto exato`; `P voz EP` devolve cada frase com inicio e fim.
2. Escrever `EP/ep.py` UMA vez, inteiro, usando `cam()`, `reacao()`, `reagem()`, `figurante()` de `v34/direcao34.py`; ele grava `EP/ep.json`.
3. `P checa EP`: UM comando com roteiro, contato, legenda, pecas e a folha (caixa branca = lugar da legenda). Anotar TODOS os defeitos, corrigir todos de uma vez no `ep.py`, `P checa EP planos 7,12`. Meta: ate 3 rodadas; a partir da terceira, so defeito que o publico ve.
   - Camera repetida e troca de peca fora do quadro sao acertadas sozinhas (so enquadramento aprovado, mesmo alvo e tamanho). NAO variar camera na mao. Plano que depende do angulo: `"fixa": true` na camera; desligar tudo: `"camera_auto": false` no topo.
   - `PECA` = objeto que some. "legenda em cima de" traz quantos metros descer o alvo. "tampa o toque" = girar a camera para o outro lado.
4. Previa do gancho (primeiros 10 s) para o usuario: `P render EP planos 0,1,2...`; esperar "aprovado".
5. `P render EP && P fecha EP` em segundo plano, um so comando. `fecha` ja faz a auditoria.
6. Se houver sinal: `P ver EP auto video`. Corrigir o plano e repetir 5: plano igual volta do cache, so o mudado e desenhado.
7. Entregar `EP/final.mp4`; `P consumo EP guardar`; 3 linhas de aprendizado na memoria do perfil; commit.
`P etapa EP historia` marca o fim de uma etapa sem comando (historia, cenas). Elenco e feito sozinho; pessoa ja feita e reaproveitada.

## Gastar pouco
- Cada passo rele a conversa inteira: juntar comandos numa chamada, nada de passo so para olhar arquivo.
- Resposta de comando ate 15 linhas. Nunca imprimir JSON, log ou lista de pasta inteira. Erro: ultimas 3 linhas do log.
- Nao abrir codigo do motor para "entender": foi o que levou a producao de 111 a 223 mil tokens em 8 min. Cenario ou objeto novo: uma sessao separada, antes do episodio.
- Audio, imagem e arquivo grande nunca passam pela conversa como texto (base64): baixar direto para `.trab/`.
- No maximo 3 imagens por episodio: folha antes, folha das correcoes, folha final so se houver sinal. Nunca ver quadro ja aprovado.
- Relato ao usuario: so em previa pronta, bloqueio ou entrega; 1 a 3 linhas.
- Mexeu no elenco ou na biblioteca depois do render? Tudo seria redesenhado: usar `render EP mesmo-elenco` se os planos prontos nao mudam de aparencia.
- Uma sessao nova por episodio, so com os conectores usados (vidIQ apenas para postar). Correcao do mesmo episodio: mesma sessao. Meta: ate 140 mil por passo (a sessao limpa ja abre com uns 97 mil) e ate 30 passos; `P consumo EP` mede a sessao inteira, com a instalacao. Aviso "CONVERSA PESADA": obedecer.

## ep.json
Topo: `dur, planos, legendas [[ini,fim,"texto com *destaque*"]], som, voz, kits, estilo_legenda, porta, desenhos, regra {diz, prova:[chave que esta no plano 0]}`. So da producao: `olhar:[segundos do climax]`. Copiar `kits`, `estilo_legenda`, `porta`, `desenhos` de `v34/modelo34.json`. `voz` = abertura da boca, 0 a 1, 30 por segundo.
Plano: `t, mundo, camera, gente{}, desfoque .45, nivel "A" ou "B", coisas [[nome,x,y,z,giro,escala]], fx [{nome,em,t,n,r,e,cor}] (1 por plano), move {k:{peca,chaves}}, plateia, limite`. Dentro do plano o tempo comeca em 0.
Pessoa: `q` nome do elenco; `em` [x,z] ou [[t,x,z]...]; `giro` graus; `y` do chao; `esc`; `faz`, `sente`, `olha` = valor ou [[t,valor,transicao]]; `olha` aceita ponto, "lente" ou "k.cabeca"; `foco` quem importa; `ouve` boca fechada; `segura` ver `na_mao` no catalogo; `toca [[ini,fim,"D",[x,y,z]]]`; `num` contador sobre a cabeca; `senta`, `danca`, `preso`; `perna`+`fase`+`modo` andar de joelhos.
Som: `{auto, ambiente, musica [[ini,fim,nome,vol .15 a .24]], sons [[t,nome,vol,lado,tom]], silencio}`; ate 1 efeito a cada 2 s sem contar passos; efeito conhecido no maximo 1 a cada 8 s.
Rua: mundo `rua25`, chao y -.062. Perna longa: a MESMA `perna` na cena e no elenco. Pessoa nova: `EP/gente_ep.py` que importa `gente34` e acrescenta linhas em `E`; objeto novo, so se a piada depender dele.

## Qualidade que nao se negocia
Quadro 0: fato impossivel ja acontecendo, alguem se mexendo. Primeiro corte ate 2,2 s; 6 a 9 planos em 10 s; cada corte traz informacao, reacao ou piada. 8 ou mais enquadramentos por episodio, nunca dois iguais seguidos, sem tremor. Ninguem parado. Mundo proprio por historia, com frente, meio e fundo cheios. Reacao: olho, rosto, corpo. Boneco quadrado sem redesenho. Legenda branca com palavra em menta, fora do rosto. Nunca mostrar a resposta antes da fala. Narracao intacta, -15 LUFS. Um degrau por episodio: primeiro segundo, contato de mao (2 por minuto), reacao em cadeia, recuo nas acoes fortes.
Olho humano obrigatorio (a maquina nao ve): roupa furando, mao no rosto, rosto cortado, piada que nao se entende. Dizer o que nao foi visto em movimento nem ouvido.

## Detalhes aprovados
Elenco: TEO, CAMILA, DUDU, BRUNA, JULIA, NAMORADO, PORTEIRO; `_F` roupa de festa; `_J` com joelheira. Carro: `esc .82`; plateia da escola `esc .80`, lente ate 35; terno nunca quase preto; maos dadas a distancia original. Contador legivel acima da cabeca, nunca objeto gigante. Mundos ja iluminados: usar pelo nome; `ambiente` so para pedir outra hora do dia.
Legenda: FredokaForte 92, menta `76E6BC`, contorno `111111`, margem 330, 1 linha de 2 a 4 palavras. Musica muda com a emocao, 1 s de silencio na revelacao.
Roteiro: um problema que piora em etapas; responder uma pergunta abrindo outra; humor brasileiro; objeto apresentado antes resolve; virada muda o sentido do comeco; piada depois da solucao, sem moral nem pedido de curtida.

## Entregar e guardar
Postar so com "sim" do usuario ao rascunho: vidIQ, TikTok e Facebook, em HD, nao marcar como infantil. Ineditos ficam em `.trab/` (fora do GitHub) e somem com a sessao: ao fim, mandar ao usuario `final.mp4` e `P pacote EP` (roteiro, cenas e narracao, para reabrir o episodio). Reabrir: `P abrir ARQUIVO`.

## Experimento OPCIONAL: duas sessoes (so se o usuario pedir)
A) passos 0 a 4; com o gancho aprovado, `P pacote EP` tem de dizer CONFERIDO; mandar o arquivo ao usuario pela conversa (nunca GitHub, nem link publico). B) sessao nova: usuario anexa o arquivo; passo 0, `P preparar`, `P abrir ARQUIVO` (confere cada arquivo), `P render EP && P fecha EP`, passos 6 e 7. `P consumo EP` na B soma as duas. Custo fixo: a B paga de novo abertura e instalacao; so compensa se a A passar de 180 mil. O usuario guarda o arquivo ate o final aprovado.
