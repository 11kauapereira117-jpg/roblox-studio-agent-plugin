# WORLDS 3D: padrao visual e de direcao (base aprovada pelo usuario em 26/12/2026)

Vale para todo episodio novo. O motor nao e refeito: episodio = 1 arquivo de cenas + linhas novas em `E` (gente33.py) + cenario proprio.

**Personagens.** Bonecos blocados do modelo 3 (Desenho vira realidade) com a simplicidade do modelo 1 (Cidade da pia): olho de pontinho, tecido liso e fosco, cabelo em peca unica. Ombro 10% mais estreito que o original (medido: 1,724 -> 1,551). Cabeca curta. Pessoa nova = combinar pecas existentes; mudar roupa, cabelo e pele conforme a historia; nunca redesenhar o corpo. Nada de aparencia infantil, jaqueta inflada ou cabelo enorme. Corpo largo: duas pessoas lado a lado a 1,1 ou mais, ou uma atras da outra.

**Elenco pronto (gente33.py).** TEO, CAMILA, DUDU, BRUNA, JULIA, NAMORADO, PORTEIRO, roupa de festa com `_F` (`roupa()` troca so a roupa) e todos os moradores antigos. Figurante do fundo tambem e de bloco; o redondo so existe no estadio da V2.7.

**Adaptar cena feita para corpo fino.** x dos atores x1,24, distancia da camera x1,18 (x1,30 em lente 70); maos dadas ficam na distancia original; dentro do carro `esc .82`; plateia da escola `esc .80` e so em lente ate 35; terno nunca quase preto.

**Direcao.** Acontecimento extraordinario no primeiro segundo, ja em andamento no quadro 0. A regra do mundo aparece em imagem. Sem caminhada de enfeite. 6 a 9 planos em 10 s, alternando geral, medio, close, visao do personagem e reacao; cada corte traz informacao, reacao ou piada. Numero e contador ficam legiveis acima da cabeca; nada abstrato vira objeto gigante sem a historia pedir. Cada historia tem composicao propria. Sem tremor constante nem zoom aleatorio.

**Roteiro.** Nunca mostrar a resposta antes da fala que a revela. Objetivo, conflito, consequencia. Responder uma pergunta abrindo outra. Humor brasileiro, sarcasmo, constrangimento. O publico pode descobrir antes do heroi. Reviravolta coerente e final que se lembra.

**Som e edicao.** Narracao do usuario intacta. Trilha instrumental licenciada, discreta, muda com a emocao. Efeito so em acontecimento. Legenda branca, palavra importante em verde-menta, contorno preto. -15 LUFS.

**Antes de entregar, olhar folha de quadros:** quadro 0 com o fato; rosto e contador inteiros dentro da tela; pe ou corpo encostando no chao; mao sem tampar rosto nem texto; braco sem atravessar vizinho; legenda fora do rosto. Medir: quadros, preto, congelado, LUFS. Dizer o que nao foi visto em movimento nem ouvido.

**Uso.** `gente33.py -- SAIDA NOMES...`, `monta.sh`, `folha.sh`, `render33.py`, fechar com `../v30/fecha30.py`. Medido: 312 quadros em 1080x1920 em 122 s.
