> **MOTOR ANTIGO (seguranca).** Desde 29/12/2026 o principal e o motor 2: ler `../m2/LEIA.md`. Daqui valem a historia, a "Voz oficial" e as regras de entrega; usar o resto so se o dono pedir o motor antigo.

# MUNDO DO TEO: manual de PRODUCAO. Ler este, `PADRAO35.md` (personagens, atuacao, etapas com nota, metas do proximo episodio) `CAMERA35.md` (camera), `MUNDO_VIVO.md` (direcao), `ESTILO_BLOCO.md` (bonecos) e `../REFERENCIAS.md` (exemplos e criterios). Mais nada
**ANTES DE TUDO: `HISTORIA.md`** (historia de verdade, tres aprovacoes e nota minima 8,5 em narrativa E em execucao; vale sobre qualquer outro guia).
**Direcao obrigatoria de todo episodio novo: `MUNDO_VIVO.md`** (curto; ler junto com os outros dois).
**Agua, material novo ou video para YouTube (deitado): `AGUA38.md`.**
**Bonecos em bloco: `ESTILO_BLOCO.md`** (ler tambem; vale sobre os outros onde divergir). Episodio novo usa o padrao 3.5, com o Teo `TEOHN35`. A base V3.4 fica como reserva: pessoas sem `35` no nome.

**Nao ler** em producao: memorias, codigo do motor, LEIA de versoes, episodios antigos, logs inteiros. Falta um nome? `grep '"gestos"' prod/catalogo.json` (ou mundos, rostos, pessoas, objetos, na_mao, sons, musicas, coisas). Falta um recurso? Resolver com o que existe; se nao der, anotar para o modo desenvolvimento e seguir.

## Duas conversas por episodio
Esta e a conversa 1 (cenas, passos 0 a 4). Desenhar e entregar fica para a conversa 2, que le so `ENTREGA.md`. Se o usuario pedir tudo na mesma conversa, usar `P entrega EP` aqui mesmo, sem pular as tres aprovacoes.

## Roteiro de trabalho (meta: ate 20 passos). P = `python3 arkidia-3d-engine/mundos3d/prod/prod.py`
0. Sessao nova: `ls CLAUDE.md arkidia-3d-engine` tem de existir; e `prod/ESTILO_BLOCO.md` tambem; senao, `git fetch origin main && git checkout -B bloco FETCH_HEAD` (so para ler; gravar no ramo que a sessao mandar). Depois `bash arkidia-3d-engine/mundos3d/prod/instalar.sh` (2 min; repetido, 30 s ou menos): tem de terminar com "99 de 99" e "padrao 3.5: 62 de 62". Provar com `testa35.py` (1 min) e `testa38.py` (1 min: agua e os dois formatos).
1. `P preparar && P novo EP`; ficha e nota da historia (`HISTORIA.md`) ANTES da voz; narracao: sempre pelo Lovable, sempre a mesma voz (ver "Voz oficial"), salva em `EP/voz/`; `voz/falas.txt` com `arquivo|texto exato`; `P voz EP` devolve cada frase com inicio e fim.
2. Escrever `EP/ep.py` UMA vez, inteiro, copiando a forma de `v35/exemplo35.py` e usando `v35/presets35.py`, `camera35.py` e `cinema35.py` (reserva: `v34/direcao34.py`); ele grava `EP/ep.json`. Rodar com `P confere EP` na mesma chamada; corrigir so com trocas pontuais no `ep.py`.
3. `P cenas EP`: confere + mede + UMA folha (gancho, cenas complexas, climax e sinais), ja com a legenda no lugar. Defeito: juntar TODAS as correcoes numa troca so e `P ver EP planos 7,12`, so os mexidos.
4. Paradas obrigatorias do `HISTORIA.md`: 8 s, depois 50 s (`P render EP planos 0,1,2...`), depois o completo; cada uma espera as duas notas. Aprovados os 50 s: `P pacote EP`, enviar o arquivo ao usuario e pedir para abrir uma conversa nova, anexar o arquivo e escrever "gerar e entregar". Encerrar.
`P etapa EP historia` marca o fim de uma etapa sem comando (historia, cenas). Elenco e feito sozinho; pessoa ja feita e reaproveitada.

## Gastar pouco
- Cada passo rele a conversa inteira: juntar comandos numa chamada, nada de passo so para olhar arquivo.
- Resposta de comando ate 15 linhas. Nunca imprimir JSON, log ou lista de pasta inteira. Erro: ultimas 3 linhas do log.
- No maximo 3 imagens por episodio: folha antes, folha das correcoes, folha final so se houver sinal. Nunca ver quadro ja aprovado.
- Relato ao usuario: so em previa pronta, bloqueio ou entrega; 1 a 3 linhas.
- Mexeu no elenco ou na biblioteca depois do render? Tudo seria redesenhado: usar `render EP mesmo-elenco` se os planos prontos nao mudam de aparencia.
- Uma sessao nova por episodio, so com os conectores usados (vidIQ apenas para postar). Correcao do mesmo episodio: mesma sessao. Meta: contexto medio ate 50 mil por passo; `P consumo EP` mostra entrada nova, saida, cache lido e cache gravado.

## O que `confere` ja resolve ou barra
- Camera dirigida: avisa quando um trecho fica parado, agitado ou igual (`ritmo`). So na camera antiga ele troca movimentos sozinho.
- `Cannot connect to the Docker daemon`: o servico parou; rodar `instalar.sh` de novo.
- Peca que pisca numa troca por tempo e legenda em cima de objeto preso ao tronco: ERRO antes de desenhar, com o valor sugerido. Objeto na mao ou no cenario ele nao ve: olhar na folha.

## ep.json
Topo: `formato` (shorts ou youtube), `cenarios`, `dur, planos, legendas [[ini,fim,"texto com *destaque*"]], som, voz, kits, estilo_legenda, porta, desenhos, regra {diz, prova:[chave que esta no plano 0]}`. So da producao: `olhar:[segundos do climax]`. `kits`, `estilo_legenda` e `porta`: iguais aos de `exemplo35.py`. `voz` = abertura da boca, 0 a 1, 30 por segundo.
Plano: `t, mundo, camera, gente{}, desfoque .45, nivel "A" ou "B", coisas [[nome,x,y,z,giro,escala]], fx [{nome,em,t,n,r,e,cor}] (1 por plano), move {k:{peca,chaves}}, plateia, limite`. Dentro do plano o tempo comeca em 0.
Pessoa: `q` nome do elenco; `em` [x,z] ou [[t,x,z]...]; `giro` graus; `y` do chao; `esc`; `faz`, `sente`, `olha` = valor ou [[t,valor,transicao]]; `olha` aceita ponto, "lente" ou "k.cabeca"; `foco` quem importa; `ouve` boca fechada; `segura` ver `na_mao` no catalogo; `toca [[ini,fim,"D",[x,y,z]]]`; `num` contador sobre a cabeca; `senta`, `danca`, `preso`; `perna`+`fase`+`modo` andar de joelhos.
Som: `{auto, ambiente, musica [[ini,fim,nome,vol .15 a .24]], sons [[t,nome,vol,lado,tom]], silencio}`; ate 1 efeito a cada 2 s sem contar passos; efeito conhecido no maximo 1 a cada 8 s.
Rua: mundo `rua25`, chao y -.062. Perna longa: a MESMA `perna` na cena e no elenco. Pessoa nova: `EP/gente_ep.py` que importa `gente34` e acrescenta linhas em `E`; objeto novo, so se a piada depender dele.

## Qualidade que nao se negocia
Quadro 0: fato impossivel ja acontecendo, alguem se mexendo. Todo corte tem funcao na historia (informacao, reacao ou piada); nunca cortar para cumprir numero, e emocao segura o plano. 8 ou mais enquadramentos por episodio, nunca dois iguais seguidos, sem tremor. Ninguem parado. Mundo proprio por historia, com frente, meio e fundo cheios. Reacao: olho, rosto, corpo. Boneco quadrado sem redesenho. Legenda branca com palavra em menta, fora do rosto. Nunca mostrar a resposta antes da fala. Narracao intacta, -15 LUFS. Um degrau por episodio: primeiro segundo, contato de mao (2 por minuto), reacao em cadeia, recuo nas acoes fortes.
Olho humano obrigatorio (a maquina nao ve): roupa furando, mao no rosto, rosto cortado, piada que nao se entende. Dizer o que nao foi visto em movimento nem ouvido.

## Detalhes aprovados
Elenco da reserva V3.4: TEO, CAMILA, DUDU, BRUNA, JULIA, NAMORADO, PORTEIRO; `_F` roupa de festa; `_J` com joelheira. Carro: `esc .82`; plateia da escola `esc .80`, lente ate 35; terno nunca quase preto; maos dadas a distancia original. Contador legivel acima da cabeca, nunca objeto gigante. Mundos ja iluminados: usar pelo nome; `ambiente` so para pedir outra hora do dia.
Legenda: FredokaForte 92, menta `76E6BC`, contorno `111111`, margem 330, 1 linha de 2 a 4 palavras. Musica muda com a emocao, 1 s de silencio na revelacao.
Roteiro (completo em `HISTORIA.md`): um problema que piora em etapas; responder uma pergunta abrindo outra; humor brasileiro; objeto apresentado antes resolve; virada muda o sentido do comeco; piada depois da solucao, sem moral nem pedido de curtida.

## Entregar e guardar
Postar so com "sim" do usuario ao rascunho: vidIQ, TikTok e Facebook, em HD, nao marcar como infantil. Ineditos ficam em `.trab/` (fora do GitHub) e somem com a sessao: ao fim, mandar ao usuario `final.mp4` e `P pacote EP` (roteiro, cenas e narracao, para reabrir o episodio). Reabrir: `P abrir ARQUIVO`.

## Voz oficial (ordem do dono, 28/12/2026: vale para toda conversa nova)
Narracao SEMPRE pelo conector Lovable, SEMPRE a mesma voz: modelo `google/gemini-3.8-flash-tts`, voz `Fenrir` (trocada pelo dono em 30/12/2026; antes era Puck), portugues do Brasil, sem respiro. Nao perguntar, nao trocar. Pedido pronto: `pedido_voz_fenrir.txt` (trocar so NN, texto e Mood); depois `m2/voz4.py`. So credito gratis do dia: conferir o saldo antes e parar se nao der.
1. Usar o projeto do Lovable que ja guarda as narracoes (ver `list_projects`); em `list_messages` esta o ultimo pedido que deu certo: repetir o MESMO formato e o mesmo `speech_style`, mudando so o texto e a frase "Mood".
2. O pedido manda rodar um unico comando (`lovable credits balance`, `lovable audio generate`, converter para FLAC e gravar em base64 com sha256) e diz para nao mexer no app. Tempo esgotado: `get_message`, nunca reenviar.
3. Baixar com `read_source_code_file`, conferir o sha256 e rodar `P voz EP`. Texto e audio ficam so em `.trab/`.

## Tempestade (v39, aprovada pelo dono em 28/12/2026: abertura e primeiro minuto)
Gerar os dois cenarios: `bash prod/mundo_vivo/kits39.sh EP/lib [EP/placas.json]` e por `temporal39` e/ou `cidade39` em `kits`. Texto das placas do episodio fica no json privado, nunca no kit.
- `temporal39`: mundos `escola39` (corredor alagado) e `escola39f` (rua, temporal). Pecas `jangada39 carteira39 cadeira39 impressora39 sombrinha39 gravata39 mochila39_0..2 papel39 caderno39_0..2`.
- `cidade39`: `praca39` (dia) `praca39f` (temporal) `quarto39` `aula39` `aula39f` `escola39d` (seca) `escola39n`; medidas e lista de pecas no topo de `kit_cidade39.py`.
- `fx` `tempestade39` junto do `agua38` (formato no topo de `v35/tempestade39.gd`): nuvem gigante, raio (6o numero = largura; .16 = raio pequeno dentro de casa), `quedas` = gotas no pe das cascatas.
- `atua39.py`: `surfa` (equilibrio tirado da inclinacao real da jangada), `desespero`, `proa` (frente batendo na agua). Rostos `berro39 panico39 pavor39 uau39 choro39`.
- `nuvem39.py`: `nuvem` (garoa, chuva forte, com raio; segue a pessoa), `ciclo` (ninguem parado), `Tempo` (corte na palavra) e `legendas` (blocos prontos).
- YouTube no celular: `legenda_youtube={"tam": 132, "margem": 118}`. A folha do `ver` nao mostra a cor do destaque; o video final mostra. Corte de proposito com a mesma moldura: `casado=1`.

## Coisas gigantes caindo do ceu (v40 e v41; direcao pedida pelo dono em 28/12/2026)
Abertura de 8 s aprovada pelo dono; episodio completo postado por ordem dele, sem nota em numero. Licao dele depois: imagem boa nao basta, e regra absurda repetida em varios casos nao e historia (`HISTORIA.md`). Pedido fixo dele: **cenario bem exagerado e bonito, camera de cima, de baixo e de lado, boneco bem articulado, expressao exagerada.**
- `bash prod/mundo_vivo/kits40.sh EP/lib` : rua do Teo (`tardinha`) com terreno vazio, `ceu40` (piscina gigante, onda, coroa de agua, carrinho amarelo). Medidas no topo de `kit_ceu40.py`.
- `bash prod/mundo_vivo/kits41.sh EP/lib` : sala de aula com janelao aberto (troca a do mundo `aula39`) e `gigantes41` (esponja em 6 fases, prensa, pote, mesa de rei, carrinho de pastel, despertador, lampada, baldes, vassouras, paraquedas, telas de compra). Lista no topo de `kit_gigantes41.py`.
- `atua41.py`: poses largas prontas (`corre ri vibra treme_ olha_ceu paga abaixa pulo`), `K` (objeto por funcao do tempo do filme, certo em qualquer corte) e `ceu` (encomendas descendo ao fundo).
- Receita da queda gigante: rosto que apaga com a sombra -> do chao, por tras deles -> de cima do objeto -> batida rente ao chao -> consequencia. `escurece35` faz a sombra.
- Armadilhas: agua plana nasce virada para cima (senao some); camera de cima so ve o objeto se ele estiver ABAIXO dela (objeto a uns 5 m, camera a 7); braco do lado do amigo sempre baixo (`br`); close com celular: rosto nunca cortado, `alvo` perto de x -.25 com `vista` 1.65; mae brava = `fala_bravo` e `bravo` (`grito` e `berro39` parecem susto); objeto em cima da fonte da praca: centro z .2.


## Capa (thumbnail)
Padrao fixo do dono, 3 bonecos com o Teo no meio: ler `capa/LEIA.md` so quando ele pedir a capa. Ferramenta pronta: `capa/capa.py`; tempestade com rosto: `capa/tempestade_rosto.jpg`.
