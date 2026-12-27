# Memoria: ARKIDIA_WORLDS_3D (curtos verticais em mundos absurdos)

Visual APROVADO pelo usuario em 24/12/2026 para o primeiro teste comercial. Versao `ARKIDIA_WORLDS_3D_V1.0_STABLE`, commit `54ebea1eefc37a3359b4e306d566f45b8a77858e`, ramo `claude/experimento-hibrido-25d` (nunca apagar nem reescrever).
Motor em `mundos3d/` (comandos no `LEIA.md`). Historico visual e cores de referencia: `ARKIDIA_SHORTS_3D_MEMORY.md`, secao WORLDS 3D.

**VERSAO ESTAVEL ATUAL: V3.4** (27/12/2026, base de producao do Mundo do Teo; `mundos3d/v34/LEIA.md`). A V2.0 abaixo e historico:, commit `9bc9d9acea592b9777d7361d693da513ca4b38da` (episodio da validade, aprovado VISUALMENTE em 25/12/2026; aprovacao definitiva depende de o usuario conferir audio e fluidez). A V1.5 e a anterior:

V1.5, commit `ec5bea6bd91baee3ba65a898ff2b39e8cd65a33b` (episodio da pia, aprovado em 25/12/2026). Tudo abaixo que cite V1.0 ou V1.1 como estavel e historico.

## PRIORIDADES PERMANENTES (pedido do usuario, 25/12/2026). Valem em todo episodio, um pouco melhor a cada um, sem reconstruir o motor
1. **Luz**: profundidade, sombra de contato natural, sol e ambiente equilibrados, personagem separado do fundo pela luz.
2. **Materiais**: agua, metal, ceramica, cabelo, madeira etc. proprios de cada universo; nada com cara rigida ou artificial; forma dos personagens continua simples.
3. **Impacto**: antecipacao, acao, impacto e recuperacao em puxar, empurrar, saltar e cair; coisa pesada pesa; poeira, respingo, vibracao e reacao do tamanho do acontecimento.
4. **Som**: achar tensao, revelacao, humor e impacto; pausa, musica que desce, efeito no quadro certo. Narracao vem de fora: nunca mudar velocidade nem interpretacao sem autorizacao.
5. **Narrativa (preservar a estrutura da pia)**: gancho visual imediato, um conflito central, tensao que sobe, secundarios com personalidade, humor brasileiro natural, continuidade de espaco, solucao inteligente, final satisfatorio.
6. **Tempo**: meta 20 min, limite 35. Reaproveitar materiais, animacoes, efeitos e cenarios antes de criar.
Nao redesenhar a pia. Nao comecar episodio sem o roteiro.

### V1.6 EXPERIMENTAL (25/12/2026): ferramentas dessas prioridades, em `mundos3d/v16/` (comandos no `LEIA.md` de la)
- Estreia no proximo episodio; so vira estavel com aprovacao do usuario. Se der problema, a V1.5 produz sozinha.
- MEDIDO na bancada (1080x1920, 4 processos, 32 quadros de cada): 0,85 s por quadro com e sem a camada: nao pesou. Falta medir num episodio inteiro com cenario cheio.
- MEDIDO no som (narracao da pia, so audio): voz no mesmo tempo da aprovada (3 ms), -14,2 LUFS, 14 momentos achados. Ninguem ouviu ainda: escolha dos momentos precisa do ouvido do usuario.
- Conferido so em quadros: os 13 materiais, empurrar, puxar, levantar, saltar, cair e objeto gigante. `leva_golpe` so visto de longe; respingo grande (`impacto16` com agua) ainda nao visto.
- Aprendido: braco dos blocos alcanca 0,50 m, peca para pegar precisa estar perto; ceramica clara estoura com o sol forte (por isso a cor dela e escurecida no material); vidro tem de ser desenhado depois da lente.

### Prioridades para os proximos episodios (pedido do usuario, 25/12/2026)
Nao comecar episodio sem o roteiro novo. Tudo por cima da V2.0, sem reconstruir.
1. Contato fisico mais convincente (mao encosta, aperta e o outro corpo reage). 2. Maos refinadas. 3. Continuidade narrativa entre planos. 4. Luz equilibrada: o mercado noturno ficou o mais escuro (brilho medio 64 a 79 de 255; a mesa chega a 184). 5. Montagem e efeitos automaticos. 6. Cenas-modelo reutilizaveis.
7. Tempo: de 87 para 35 min aos poucos, sem perder o padrao de arte. Hoje so desenho e fechamento somam cerca de 35 min (29 + 4 + 2 de retoque); entao, alem dos modelos de plano, e preciso baixar o desenho. Ideia ainda NAO testada: medir o custo por mundo e aliviar o mais pesado.

### V2.0 ESTAVEL (aprovada em 25/12/2026): primeiro episodio inteiro no padrao novo. Comandos em `mundos3d/v20/LEIA.md`
- O padrao de arte da V1.8 (previa de 10 s) foi APROVADO e e o minimo: proibido voltar a qualidade da pia e do panetone. Preservar motor, personagens, materiais, luz, cenarios, cameras e som da V2.0. Publicacao precisa de autorizacao separada.
- Reaproveitavel: 7 mundos (geladeira, casa, aula, mercado noturno, lixo, cidade congelada, cozinha gigante), elenco com versao agasalhada, 16 etiquetas, 8 carimbos, 11 gestos, objetos que levam gente dentro.
- MEDIDO (147,3 s, 1080x1920, 4 processos): desenho final 29 min; rascunho 270x480 em 6 min 40 s; fechamento 4 min 42 s; refazer 8 blocos, 2 min. Arquivo: 215 MB na regra antiga, 115 MB na nova (SSIM 0,988), pesado para mandar ao celular acima disso. 108 planos, media 1,36 s por corte (referencia 1,1 a 1,4 s).
- MEDIDO no som: voz 13,9 dB acima do resto (mediana, faixa da fala), 2,7% dos trechos com disputa; -15,1 LUFS; 507 efeitos. Antes da correcao 39% das palavras ficavam a menos de 3 dB. Ninguem ouviu: o gosto depende do ouvido do usuario.
- Ordem que funcionou: folha de quadros por cenario -> rascunho inteiro com legenda -> corrigir tudo de uma vez -> final -> refazer so os blocos errados. Defeito de legenda sobre rosto so aparece no rascunho JA fechado.
- Gargalo: escrever e corrigir os planos, nao desenhar. Proposta: modelos de plano prontos (dois conversando, troca de objeto, susto, multidao) com camera ja testada.

### V1.8 EXPERIMENTAL (25/12/2026, aguarda aprovacao): direcao de arte nova da geladeira. Comandos em `mundos3d/v18/LEIA.md`
- Reprovado na V1.7: cenario generico, luz lavada, objetos vazios, movimento duro. Resposta: noite violeta com lampadas quentes e a porta trazendo o sol, cada casa e um objeto reconhecivel, teto e chao decorados, morador diferente um do outro.
- Medido em 4 processos, 1080x1920: 10 s = 2 min 44 s de render + 23 s de fechamento.
- Sincronia: medir a narracao antes de montar os planos; a virada do carimbo cai na palavra.

### V1.7 EXPERIMENTAL (25/12/2026, aguarda aprovacao): pecas prontas, video novo = 1 arquivo de cenas. Comandos em `mundos3d/v17/LEIA.md`
- Heroi novo: BETO, sobre o corpo aprovado da V1.5 (medidas e juntas iguais). So ele, o amigo e bebes tem olho grande; moradores seguem com olho simples e cor apagada.
- Medido em 4 processos: 10 s em 540x960 = 1 min 04 s; em 1080x1920 = 2 min 39 s (0,53 s por quadro, com tarefas leves ao lado); fechar 10 s em 1080p = 29 s. Um bloco refeito = 23 s.
- Estimado, nao medido: 1:45 em 1080p = 28 min de render + 5 de fechamento; 2:00 = 32 + 6 (sem contar escrever as cenas e conferir). Gargalo: planos com 20 pessoas custam 40% mais. Otimizacao proposta: legenda ja no bloco e multidao de no maximo 12.
- Aprendido: objeto da FRENTE so no canto e pequeno, senao tapa a acao; gesto `medo`/`espanto` leva a mao a frente do rosto de quem esta ao lado; tinta vermelha parece sangue; sombra de canto precisa acompanhar a distancia da camera.

## Congelado
Personagens, identidade do Tel (mecha azul, jaqueta azul, camisa vermelha), estetica, cenarios modulares, otimizacoes. Nada de redesenho nem teste estetico sem pedido novo.
Episodio novo = arquivos NOVOS (cenario, cena e pistas em `episodios/NOME/`), reaproveitando `gente.py`, `cidade.py`, `mundo.gd`, `boneco.gd`. Nao editar a cena da padaria.

## Direcao obrigatoria (pedido do usuario; referencia de RITMO: Gelo Roblox, nunca copiar personagem, roteiro ou identidade)
1. Primeiros 3 s: a imagem mais extraordinaria do episodio, ja em movimento.
2. A regra absurda do mundo dita e mostrada logo em seguida.
3. Enquadramento novo a cada 1 a 2 s quando fizer sentido; segurar mais so em revelacao ou piada.
4. Sempre algo acontecendo; cada acao cai na palavra que a narra (tempos tirados do audio, nao de chute).
5. Moradores com atividades diferentes; nao deixar repetidos lado a lado.
6. Alternar humor, curiosidade, perigo e surpresa.
7. Revelacoes de escala.
8. Legenda dinamica amarela e branca, sem cobrir rosto.
9. Audio limpo: voz na frente, poucos efeitos, sem chiado, sem "vush" em todo corte.
10. Final surpreendente que se liga ao comeco.
Voz: a narracao enviada pelo usuario, sem trocar.

## Tempo por episodio
Meta 20 min; limite 35 min. Relatorio ao usuario aos 10, 20 e 30 min. Aos 35, parar e avisar. Contar do recebimento da narracao a entrega.

## Prova da versao salva (24/12/2026)
Aberta com `motor.py abrir ARKIDIA_WORLDS_3D PASTA` em pasta limpa: os tres modelos saem identicos byte a byte aos da previa aprovada; os 144 quadros da previa coincidem (PSNR medio 45,9 a 47,9 dB, so compressao); 300 quadros 1080x1920 em 76 s (4 processos), som -14,2 LUFS. Mesma maquina e ferramentas ja instaladas (Blender 5.0.1, Godot 4.8, caixa `arkidia:restauro`); nao foi provado em maquina nova.
Ainda NAO medido: episodio inteiro com narracao e legenda neste motor.

## Episodio 01: Vivemos dentro de um panetone (24/12/2026, aguarda aprovacao do usuario)
Fontes em `episodios/panetone/`: `mundo.py` (modelos), `projeto/cena.gd` (66 planos, `CORTES` = inicio de cada um), `projeto/atos.gd` (acoes), legenda e som em `pistas.json` (contem o roteiro inteiro: so entra no repositorio publico depois de publicado). Narracao e video nao ficam no repositorio.

### Biblioteca nova (reutilizavel)
- `mundos3d/doces.py`: casa de massa, mansao gota de chocolate, barraco de fruta cristalizada, casa de uva-passa, escola, hospital, garagem que parte ao meio, cidade em duas metades, casca de panetone, laco, mercado, carrinho, cozinha de Natal, quintal, caixa de papelao, salao de festa.
- Personagens: PAI (gigante de bigode e blusa listrada), PREFEITO (careca, paleto, faixa).
- Objetos: caixa de bombons vestivel, faca, garfo, prato, maca, martelo, microfone, caixote, placa, espreguicadeira, uva-passa solta, fatia.
- `atos.gd`: empurrar, martelar, cruzar, cintura, segurar, levar, carro, equilibrio, discurso, deitado, nadar, cair, esticar, ideia, testa, comemorar, segurateto, susto, garfo; caras bravo, triste e fala.
- `cena.gd`: palco imediato (cada quadro pede quem precisa e o resto some), dois tamanhos no mesmo mundo (`K` = 320), `mao_faca`, `passinhas` (uvas-passas com pernas), materiais miolo, casca, gelatina, passa, chocolate liquido.
- `mundos3d/blocos.sh` e `juntar.sh`: episodio em blocos de 96 quadros; um conserto refaz so o bloco dele.

### Aprendizados
- Amostra de 2 quadros por plano (66 planos em 9 s) acha quase todo defeito antes do desenho final.
- Conferir cada leva de blocos pronta enquanto a proxima desenha: consertos nao somam tempo parado.
- Mao com objeto: usar a mao grande separada e esconder o braco do boneco; `segurar` e `levar` ja encostam em caixas de ~0,33 m.
- Texto em objeto que balanca precisa seguir a transformacao do objeto.
- Quem perde cabeca ou bracos num plano (uva-passa com pernas) volta pelo `npc()`, que religa as pecas.

### Tempo medido do episodio 01 (da narracao a entrega: ~31 min; custo zero; 1 maquina de 4 nucleos, sem placa de video)
| Etapa | Minuto do relogio |
|---|---|
| Narracao transcrita, 66 planos no papel, modelos novos | 0 a 6 |
| Direcao dos 66 planos | 6 a 12 |
| Amostras e consertos | 12 a 15,5 |
| Desenho de 2.676 quadros em 1080x1920 (legenda e som em paralelo) | 15,5 a 24 |
| Planos refeitos por defeito | 24 a 26,5 |
| Junta, conferencia e segunda junta | 26,5 a 31 |
Medido: 2.676 quadros, voz com 3 ms de desvio em tres pontos, -14,1 LUFS, sem tela preta.
Gargalo: escrever a direcao (6 min) e consertos descobertos depois de desenhar (cerca de 7 min somando a junta errada).
Proposta: amostrar 3 quadros por plano (inicio, meio, fim) antes do desenho; o meio e o fim sozinhos nao mostraram a camera atravessando a caixa.

### Trilha automatica: PADRAO PERMANENTE (aprovada pelo usuario em 24/12/2026, motor V1.1)
`mundos3d/trilha.py NARRACAO PISTAS VIDEO SAIDA` le o roteiro e poe uma musica por virada da historia, trocando so o som (imagem copiada). Biblioteca: `mundos3d/trilha/` (`catalogo.json`, `CREDITOS.md`); faixa nova: `trilha_guardar.py`.
- REPROVADO: 3 musicas de joguinho (OpenGameArt) no episodio inteiro: "nao combina, tem que ser varias trilhas". As tres sairam da biblioteca; as outras de la ficaram como reserva.
- Agora: trechos de 9 a 22 s, musica nao se repete, 8% a 12%, 14 a 19 dB abaixo da voz, passagem de 1 s. Acervo principal: Incompetech (Kevin MacLeod), comedia classica de internet; exige credito na descricao.
- Climas: natal, curiosidade, comedia, aventura, tensao_leve, plano, comemoracao, surpresa. `trilha_fixa` nas pistas manda na escolha.
- Mixkit barra programa automatico; Pixabay bloqueado nesta rede. Os 3 videos do Gelo Roblox nao batem com nenhuma das 65 faixas comparadas.

## Episodio 02: O mundo das baterias (24/12/2026, aguarda aprovacao do usuario)
Fontes em `episodios/baterias/`: `mundo.py` (modelos), `projeto/cena.gd` (67 planos, `CORTES`), `projeto/palco.gd` e `atos2.gd`, `pistas_som.json` (efeitos e musicas, sem roteiro). `pistas.json` completo fica fora do repositorio ate publicar.

### Biblioteca nova (reutilizavel)
- `mundos3d/energia.py`: medidor de bateria, tomada de rua, plugue, fio, poltrona ultrarrapida, moeda, monte e saco de dinheiro, placa, mesa, onibus, caminhao, estacao de recarga, mansao, sala de aula, quarto, beco, usina, cozinha, avenida; `acender` separa janelas para apagar e acender a cidade.
- Personagens: MAE, GUARDA, VENDEDOR, MOTORISTA, PROF, RICO, PREFEITO.
- `palco.gd`: palco pronto para QUALQUER episodio (morador, objeto, texto 3D, medidor, multidao, faiscas, camera, noite, interior, ceu). Episodio novo so escreve os planos.
- `atos2.gd`: desligar e cair sentado, sentado, ao volante, prova, puxar corda, aperto de mao, abrir casaco, rendido, tremer, esconder e mostrar, marchar, segurar cartaz.

### Aprendizados
- Quadro vertical: a largura vista e perto de um terco da distancia da camera (lente 58). Conferir placa e letreiro com esse calculo antes da amostra.
- Numero sobre a cabeca do Tel tampa placa atras dele: esconder o medidor no plano da placa.
- Legenda sobre a piada final: descer so aquela legenda.
- Conferir a folha de cada leva enquanto a proxima desenha achou 6 planos fracos sem parar o relogio.

### Tempo medido do episodio 02 (narracao a entrega: 28 min 18 s; custo externo zero; 1 maquina de 4 nucleos, sem placa de video)
| Etapa | Minuto do relogio |
|---|---|
| Narracao transcrita, planos no papel, modelos novos | 0 a 5,5 |
| Direcao dos 67 planos | 5,5 a 10 |
| Amostras e consertos (3 rodadas) | 10 a 13 |
| Desenho de 2.922 quadros em 1080x1920: 503 s (legenda, som e conferencia em paralelo) | 13 a 21,5 |
| 9 trechos refeitos (170 s) por 6 planos fracos | 21,5 a 24,5 |
| Junta, 2 legendas descidas, trilha (feita 2 vezes), conferencia | 24,5 a 28 |
Medido: 2.922 quadros, voz com 3 ms de desvio em cinco pontos, -14,4 LUFS, pico -2,0 dB, sem tela preta nem travada.
Gargalo: desenho (8,4 min), depois refazer (3 min) e queimar a legenda no fim (~2 min).
Proposta: queimar a legenda de cada trecho enquanto os outros desenham; so sobra unir no final.
Trilha: usar so as faixas do Incompetech; as de reserva do OpenGameArt sao o estilo reprovado.

## V1.2 (EXPERIMENTAL, 24/12/2026, aguarda aprovacao). Comandos em `mundos3d/v12/LEIA.md`
UNICA referencia visual, por ordem do usuario: Gelo Roblox. So principios (luz clara e macia, fundo desfocado, personagem grande na tela, camera baixa, reacao exagerada). Nunca o personagem de gorro vermelho, roteiro ou identidade.
Cabelo do Tel: o usuario deixou livre ("um que tu acha melhor pra fazer"). Escolhido topete esculpido com a mecha azul; jaqueta azul e camisa vermelha mantidas.

### O que foi testado e funciona
- Corpo em pele unica (sem ombro de bola), tecido, jeans, cabelo com fios; rosto pintado com 24 controles e expressoes de medo, susto, vergonha, indignacao, alegria, sorriso amarelo.
- Passada com pe preso no chao, corrida, antecipacao, balanco no fim do gesto, mao que encosta no alvo.
- Luz medida nas tres amostras: p5 .09, p50 .47 a .54, p95 .81 a .83 (referencia: .11 a .20, .45 a .57, .75 a .77).
- Cameras: `olho`, `filma`, `junta_todos` (acha a distancia para caber todo mundo), `entre`, `zoom_comico`, `pancada`, `atras_de`.
- Vigia (`--vigia`, `confere.py`): cabeca cortada, personagem pequeno, rosto tapado, pe no chao, congelado, mao que nao encostou, legenda sobre o rosto. Achou defeitos reais nas amostras antes do desenho final. NAO confere: placa ou letreiro coberto.
- Som (`som12.py`): passos saem do movimento, impacto com peso, musica cala antes do acontecimento. Aceleracao da narracao (`ritmo`) escrita, ainda NAO testada com narracao real.

### Desempenho medido (4 trechos iguais do ep. 02, 1080x1920, 4 processos): segundos por quadro em cada processo
V1.1 0,61 · V1.2 1,17 (1,9 vez) · V1.2 sem sombra de contato 1,00 · V1.2 sem lente 0,97 · V1.2 em 900x1600 1,00. Amostras de 240 quadros: 74, 89 e 84 s.
ESTIMATIVA: episodio de 97 s passaria de 8,4 para uns 16 min de desenho, e o total de 28 para uns 36 min. Estoura a meta de 20. Otimizar antes de prometer prazo.

### Pendente
Converter o resto do elenco (so TEL, CHEF, MENINA e DONA foram conferidos); vitrines ainda lisas; velocidade; checar letreiro coberto; legenda na faixa .60 a .74 cobre o Tel em plano aberto (descer ou subir naquele plano).

## DIRECAO ARTISTICA ATUAL (24/12/2026, substitui qualquer mencao a la, trico ou feltro). Comandos em `mundos3d/v15/LEIA.md`
- REPROVADOS pelo usuario: os 3 modelos da V1.4 (cabeca grande, cabelo artificial, mecha azul, olho exagerado, brilho de plastico, cara de boneco infantil). Tel antigo abandonado. Nunca voltar a eles.
- Referencia unica: criador Gelo. Aprender a linguagem; nunca copiar o heroi dele (cabeca cinza, oculos amarelos, terno e chapeu vermelhos), roteiro ou cena.
- Etapas: A auditoria, B um personagem parado (V1.5, APROVADO: geometria, rosto e roupa do BASE nao mudam mais), C cena continua de no maximo 15 segundos, D integracao. Nenhum video antes da aprovacao do personagem.
- MEDIDO na referencia (heroi em 2 videos e prefeito em 1, regua no quadro, erro de uns 5%; figurante gordinho foge disso: cabeca perto de 0,75): cabeca 0,61 da largura do tronco; braco 0,47 a 0,53; as duas pernas juntas 0,94; tronco da mesma altura das pernas; ombro ao chao 1,9 a 2,1 larguras de tronco. Sem pescoco. Mao = ponta do bloco, sem dedos. Olho oval preto pequeno (0,10 x 0,15 da largura da cabeca), sobrancelha fina, boca de traco. Roupa lisa pintada, quina mais escura. Olho grande so em gigante, crianca ou vilao.
- MEDIDO no ritmo (4 videos de 124 a 130 s): 91 a 111 planos, media 1,14 a 1,36 s por plano, 0 a 2 cortes nos 3 primeiros segundos, 3 a 8 nos 10 primeiros. Referencia, nao obrigacao.
- Comum aos 4: heroi com UMA cor forte sobre povo cinza ou pastel; primeiro plano, cidade e fundo sempre cheios; objeto gigante corta o topo do quadro e joga sombra nas pessoas; legenda de uma frase com uma palavra colorida. Muda por universo: material do corpo (figurinha, brinquedo articulado, roupa de inverno), hora do dia e paleta.
- Movimento visto: braco e perna quase retos, pose larga e clara, troca de pose rapida; parado quase nao mexe, a emocao vem de olhar e postura.
- Falta o video do banheiro: o usuario ainda nao enviou.
- Material: contraste real (plastico acetinado, metal com reflexo, comida com micro-relevo). Nunca trama de trico em roupa ou pele.
- Luz: direcional com contorno, canto e fresta escuros, sombra no chao de borda suave.
- Cenario: um universo por historia, fundo desfocado, objetos secundarios, cor variada. Nunca rua lisa nem a mesma rua sempre.
- Atuacao: tronco inclina, peso nas pernas e olhar preso no alvo ANTES do corte. Figurante sempre faz algo.
- Camera so se move por motivo da acao. Gancho no primeiro quadro, regra absurda logo, pausa dramatica, nenhum trecho vazio.
- Humor brasileiro, sarcasmo, dialogo curto; meme so quando couber; sem excesso de palavrao, sem infantilizar.
- Meta de episodio: 20 minutos; limite 35.

## V1.3 (EXPERIMENTAL, 24/12/2026, aguarda aprovacao): acabamento limpo. Comandos em `mundos3d/v13/LEIA.md`
- Pedido do usuario: nada de tecido, trico, jeans ou fio de cabelo; superficie lisa, cor uniforme, forma arredondada, cara de jogo 3D. Nem Minecraft, nem infantil, nem massinha. Tel: mecha azul, jaqueta azul, camisa vermelha. Tipos de personagem variam conforme o universo de cada historia (brinquedo, objeto, bicho, gente).
- Principios vistos na referencia: material simples; a riqueza vem da luz quente lateral com sombra lilas, do cenario cheio e de um acento de cor. Quase nao ha ciclo longo de caminhada: planos curtos, corpo sempre em movimento.
- Movimento: pisa de calcanhar, rola e empurra com a ponta; quadril leva, tronco responde ao contrario, braco e antebraco atrasam; o corpo inclina ao acelerar, frear e virar; na corrida o corpo sai do chao.
- Medido (mesma cena, teste 1 da V1.2, 1080x1920, 4 processos, 68 quadros): 0,99 -> 0,92 s por quadro em cada processo (7,5% menos). Tel: 54.965 -> 14.508 vertices. O custo que sobra esta na lente, no sombreado de canto e no cenario, nao nos bonecos.
- Amostra de 6,9 s: 54 s de desenho; vigia sem defeito.

## Direcao de roteiro e cenas: PADRAO OBRIGATORIO (pedido do usuario, 24/12/2026)
Todo roteiro passa por `mundos3d/v12/roteiro12.py` antes de qualquer desenho. Formato, passos e tabela de regras em `mundos3d/v12/ROTEIRO.md`; modelo em `mundos3d/v12/exemplo/coxinha.json`.
1. Uma crise so, de 60 a 120 s (inicio, escalada, climax, virada). Nunca resumo de vida. Regra absurda no 1o ato, pista visual que so faz sentido no terco final, fecho em eco (responde ou inverte a promessa).
2. Visual do protagonista fixo. Pelo menos um secundario com nome, funcao e fala curta.
3. Mapa da cena antes da camera (quem a esquerda e a direita, olhar, ameaca, luz). Eixo so se quebra com motivo dramatico escrito.
4. Cada corte: revelar escala, aproximar ameaca, mostrar reacao ou quebrar expectativa. Alternar macro, camera baixa e geral com sombra. Ninguem parado so falando.
5. Cada cena leva intencao da fala, reacao fisica e gancho sonoro.
6. Entregar por corte: Beat/Funcao, Mapa Espacial, Enquadramento & Movimento, Acao/Reacao, Fala/Audio, Ligacao com o Proximo Corte. Mostrar as fichas ao usuario ANTES do desenho.
Aprendido no teste: corte no rosto de quem olha para tras mostrava a nuca (agora olha por cima do ombro); gigante no ceu sem predios em volta perde o tamanho; pessoa pequena perto da lente com o gigante atras e o melhor plano de escala; ameaca no ar precisa de circulo escuro no chao.

## Filosofia narrativa (pedido do usuario; roteiro vem dele com o ChatGPT)
Gancho absurdo; UM conflito principal; personagens com personalidade; dialogo natural; humor de situacao brasileiro; constrangimento e quebra de expectativa; meme pontual; escolhas que facam comentar; climax de verdade; desfecho inteligente ou engracado.
Sem palavrao como formula de humor. Sao possibilidades, nunca lista obrigatoria nem repeticao de episodio em episodio.

## V1.5 integrada (24/12/2026)
- Personagem APROVADO pelo usuario. Protagonista `BASE`, amigo `AMIGO`, figurantes `VIZ1` a `VIZ5` (mesma forma, cores apagadas). Nao reconstruir motor nem personagem.
- Producao: plano -> `v12/roteiro12.py gerar` -> `v15/blocos15.sh` com `v15/projeto/cena15.gd` -> `v12/junta12.sh` -> `v12/som12.py`. Vigia antes do render final.
- Plano ganhou: `lugares.X = {cenario, universo, povo}`, `toca` (contato: palma, ombro ou coisa), `segura` (coisa na mao que escapa e cai da mao).
- Camera: nao entra em parede nem barraca, nao deixa pessoa de costas na frente do foco, dois em foco ficam lado a lado, avisa quando a media passa de 1,8 s por corte (referencia 1,1 a 1,4 s).
- Movimento: distancia minima 1,35 m entre duas pessoas (0,78 m quando ha toque); caminho por dentro de objeto e erro; figurante escolhe chao livre, percebe, para, reage e foge para longe do acontecimento.
- Cenarios inteiros: `A` (avenida), `S_feira_dia`, `S_floresta_dia`, `S_vila_dia`, `S_castelo_dia` (`v15/cenario15.py` traz qualquer cenario do motor Blender em ate 25 s). Universos: nublado, tarde, noite, neve, brinquedo; cada mundo tem de parecer outro mundo, como nas referencias.
- Rosto de quem olha para o alto: camera ALTA (de cima), senao so aparece o queixo.

## Episodio A CIDADE DENTRO DA PIA (aprovado e enviado ao Facebook e TikTok em 25/12/2026)
- Elenco novo em `v15/gente15.py`: PREFEITO, GERALDO (GERALDO2 com faixa), FORTE, RICO, RICA, MOR1 a MOR5. Protagonista `BASE` intocado.
- Reaproveitavel em `episodios/pia/`: pia e banheiro gigantes, shopping, predios, escova, tampinhas-barco, carros, corda, alicate; agua com nivel continuo (`NIV`), respingo, redemoinho, mergulho e nado (`pia_palco.gd`). Tempos e numeros: `episodios/pia/RELATORIO.md`.
- Funcionou: uma funcao por plano com o segundo da fala; folhas de amostra dos planos reais antes do desenho final; blocos retomaveis e pausa no limite.
- Reprovado por mim no caminho: gota grande perto da lente (parece balao), dinheiro na frente dos olhos na piada final, mao do forte fora da corda.
- Capa: a pia inteira com a cidade dentro explica a ideia melhor que o close.

## Episodio da Geladeira (V2.0): publicado em 25/12/2026, 9:30 de Brasilia
TikTok e Facebook, por pedido do usuario (YouTube nao). https://www.tiktok.com/@nesse_word/video/7723218386959879425 e https://www.facebook.com/reel/1870461334004253

## Episodio 05 (motor V2.2 candidata): publicado em 25/12/2026, por volta de 14:30 de Brasilia
- Tecnicas que funcionaram: ajustes por plano num arquivo separado (`aj.py`) em cima do arquivo de cenas; folha com 4 momentos de cada plano ja no meio do desenho final, para corrigir antes de juntar; refazer so blocos afetados com `--so-cenas` apos apagar o cache deles; letreiro dos cenarios fica em `*_mapa.json`, muda sem reconstruir o cenario.
- Conferir SEMPRE antes do desenho final: acento em toda placa (a fonte aceita), cachorro sentado encostado no chao, rosto do heroi visivel em todo plano dele.
- Tempo de desenho medido: 4266 quadros em 21 min (3,4 por segundo, 4 desenhos ao mesmo tempo). Som e legenda: 2 min 27 s.
- Gargalo: correcao depois do desenho final. Proposta: nao abrir o desenho em 1080p antes de passar a folha de 4 momentos do rascunho inteiro pela lista acima.
- Gancho refeito antes de publicar (25/12/2026, aprovado pelo usuario): 6 planos novos em 5,07 s, resto do video copiado sem recodificar. Pedido do usuario que vale daqui em diante: o dono da piada enche a tela no primeiro segundo; contraste de tamanho ate 2,5 s; regra do mundo mostrada ate 5 s. Modelo em `mundos3d/v22/ganchos22.py`, troca em `troca_gancho22.py`. Gargalo: acertar o angulo do rosto no pico do latido (5 folhas de amostra).
- Publicado no TikTok e no Facebook com o gancho novo, por pedido do usuario (YouTube nao). https://www.facebook.com/reel/1787389268990302 . O TikTok confirmou a entrega sem devolver o link.

## Episodio 06 (motor V2.3 candidata): publicado em 25/12/2026, por volta de 21 h de Brasilia
- TikTok e Facebook, por pedido do usuario (YouTube nao). https://www.tiktok.com/@nesse_word/video/7723397018651020565 e https://www.facebook.com/reel/2095715031816006
- Novo e reaproveitavel (`mundos3d/v23/LEIA.md`): corpo gigante feito de pessoas que muda de forma, multidao, monstro, lugares `vale floresta muralha`, elenco IRMAO e PREFEITO. `kit23.py` e `gente23.py` ja estao no repositorio.
- Funcionou: gancho com o gigante ja correndo no quadro 0; abertura de 15 s desenhada antes do resto; correcoes em arquivo separado refazendo so os blocos mudados.
- Cuidado: narracao ja enviada com musica nao recebe trilha por cima; a licenca dessa musica precisa ser avisada ao usuario.
- Tempo: cerca de 1 h no total; desenho de 2776 quadros cerca de 24 min com 4 desenhos juntos. Gargalo: criar o motor do gigante e corrigir 12 planos depois do desenho. Proposta: folha de 3 momentos com a camera em movimento antes do desenho final.
- Episodio 2 do Hipotiverso (YouTube) foi publicado pelo usuario. Capa que ele aprovou: bicho enorme, uma palavra, fundo simples e desfocado.

## Episodio 07 (motor V2.4 candidata): publicado em 26/12/2026, por volta de 9 h de Brasilia
- So no TikTok, por pedido do usuario. O TikTok confirmou a entrega.
- Gancho refeito e repostado no TikTok no mesmo dia, a pedido do usuario, que apagou o post antigo (5 planos, so os primeiros 5,73 s): quem causa o problema aparece DE FRENTE no quadro 0, e o perigo cresce atras dele sem ele ver. Antes estava pequeno e de costas. Troca sem refazer o resto: `mundos3d/v24/troca_gancho24.py`.
- Novo e reaproveitavel (`mundos3d/v24/LEIA.md`): desenho de giz em 4 fases que vira objeto, buraco animado, onibus com suspensao, rua brasileira, sala de aula. `kit24.py`, `gente24.py` e `desenhos24.json` ja estao no repositorio.
- Funcionou: conferir os blocos prontos enquanto o desenho ainda roda e anotar os ajustes em `aj.py`; refazer so os blocos errados numa pasta a parte e trocar.
- Conferir antes do desenho final: legenda contra letreiro do cenario (placa no terco de baixo bate com a legenda), coluna de veiculo na frente de rosto, interior de veiculo escuro.
- Tempo: cerca de 43 min no total (inclui publicar o episodio anterior); 3223 quadros em 14 min 39 s com 4 desenhos juntos (3,7 por segundo). Gargalo: criar motor novo no mesmo pedido. Proposta: folha de rascunho com a legenda ja por cima.
- Legenda deste episodio (menta, duas linhas) vale so para ele; a padrao nao mudou.

## Episodio 08 (motor V2.5 candidata): entregue em 26/12/2026, AGUARDA APROVACAO (nao publicado)
- Novo e reaproveitavel (`mundos3d/v25/LEIA.md`): sombra viva de qualquer morador, elo no chao que rompe e volta, perda e volta da gravidade, sons proprios. `kit25.py`, `gente25.py` e a historia so entram no repositorio depois de publicado.
- Funcionou: ver 4 momentos de cada bloco pronto enquanto o resto ainda desenha; refazer so os planos mudados com `--so-cenas` (uma chave nova qualquer no plano, como `letra: 2`, forca refazer); trocar um lugar corrigido na pasta da biblioteca durante o desenho vale para os lotes seguintes.
- Cuidado: nuvem de `poeirao` grande lava a cena (usar raio .8 e tamanho .16 perto da camera); luz quente deixa a sombra marrom (luz fria a noite); placa no terco de baixo bate com a legenda.
- Tempo: 45 min ate o arquivo final; 3940 quadros em 19 min 35 s com 4 desenhos juntos (3,4 por segundo), 783 refeitos em 3 min 30 s, som e legenda 2 min 15 s. Gargalo: corrigir 20 planos depois do desenho. Proposta: folha de 4 momentos em rascunho antes do desenho final.

## QUAL E O VIDEO DO GELO (26/12/2026, o usuario corrigiu duas vezes: nao confundir)
- Gelo = heroi de terno e chapeu vermelhos, cabeca cinza, oculos amarelos, legenda em espanhol. Envios do usuario: `44c15b5e`, `734b34d5`, `78ddadc2` (gigante) e `b63dd524` (sofa). Os outros envios (boina preta, capuz amarelo com bone, monstro de galhos) sao de OUTROS canais e nao servem de referencia visual.
- Linguagem medida nele: abertura num movimento unico do gigante inteiro ate o heroi; ceu azul claro, montanha na neblina, sol macio de lado; povo cinza ou bege e so o heroi com cor forte; gigante de olho grande e outro material, sempre cortando o topo do quadro; heroi no centro, camera na altura do peito; plano medio com fundo cheio. Nunca copiar o heroi, o gigante de pedra ou cenas dele.

- `190320cb` = referencia de qualidade dos GIGANTES (arredondados; so a gente pequena e de bloco). Pedido do usuario: pequenos com cara de anime.

## Episodio 09 (motor V2.7 candidata): aprovado e enviado ao TikTok e Facebook em 26/12/2026, por volta de 14 h de Brasilia
- `kit27.py` e `gente27.py` ja estao no repositorio.
- **Aprendido:** gigante = arredondado, pequeno = anime em blocos, juntos no mesmo quadro dao escala na hora. Rosto muda sozinho no meio do plano (89% dos planos). Conferir SEMPRE 3 instantes por plano: quem corre passa da camera e deixa o fim vazio.
- **Aprovado nos testes:** corredor vindo para a camera com EMPURRA + alvo2; cesta ou bola na mao com `move` + `toca` (com `segura` ela sobe na frente do rosto); tapa-frente so com tufos de grama no canto.
- **Reprovado:** SEGUE com `anda` (nao acompanha o corredor); bandeira, corda ou caixa na frente (cobrem rosto); verde e amarelo puros (neon 20, a trava reprova): fechar com saturacao 0.90 ou nascer com tinta mais mansa.
- **Reutilizavel (V2.7):** estadio, tunel, vestiario, arquibancada, trave com rede, grama gigante, interior de corpo com alavancas, chuva dentro, sons de torcida, apito, chute e rede.
- **Tempo:** montagem completa em 1474 s com 4 maquinas (114 blocos); som e legenda 145 s. Passou do limite de 60 min.
- **Gargalo:** refazer planos depois do render cheio (6 rodadas). Proposta: folha de 3 instantes de TODOS os planos em tela pequena e `padrao.py comparar` nela ANTES do render final.

## PADRAO MINIMO OBRIGATORIO: GELADEIRA (auditoria de 26/12/2026)
- Versoes: Geladeira = V2.0 (`v20`, tag `ARKIDIA_WORLDS_3D_V2.0_STABLE`, commit 9bc9d9a); Desenhos = V2.4; Sombras = V2.5; atual = V2.7. Cada uma estende a anterior: `project.godot` e a compressao dos blocos (crf 17) sao IGUAIS; a oscilacao NAO veio de configuracao de desenho.
- Causa medida da oscilacao: cada episodio escolhe luz, cor e atuacao de novo e ninguem comparava com a Geladeira. Sombras: cor 96 contra 136, movimento 7,6 contra 11,7, troca de gesto 15% contra 29%, luz propria 7% contra 25%. Primeira versao do episodio 09: sombra 8% contra 18% (luz ambiente demais), neon 13% contra 9%, troca de rosto 11% contra 25%.
- Recurso guardado que NUNCA foi ligado: camada da frente (`frente`) = 0% em Geladeira, Desenhos e Sombras. Ligada a partir da V2.7.
- Regra: antes de TODO desenho final, medir a folha contra a Geladeira; antes de TODA entrega, `padrao.py comparar`. Reprovou = achar a causa e corrigir. Passou = ainda falta olhar arte, piada e movimento.
- Restaurar o padrao: `producao/motor.py abrir ARKIDIA_WORLDS_3D PASTA` (V2.0) e `mundos3d/padrao/padrao.json`.

## V2.8 candidata (26/12/2026): atuacao e camera. Guia: `mundos3d/v28/LEIA.md`
- Licao do nosso 2D de 70 mil (medido no video): pose forte e SEGURA, palpebra pesada, 63 cortes/min, quase nenhum tremor (1,4% de vai e volta). Os 3 videos do Gelo medidos: 5 a 10% e 90 a 367 cortes/min.
- Medido em 11 s iguais: vai e volta da imagem 6,0% -> 2,8%; render 66,8 s -> 66,4 s (540x960, 336 quadros).
- Quem ouve sempre reage; emocao forte leva o corpo junto; geral para mundo, close (vista ate 2,2) para piada e emocao. Rodar `diretor28.py` antes do render: no EP09 ele acha 25 avisos.
- Pedido do usuario: efeitos sonoros conhecidos e bons. 14 em `som28.py`; no maximo 1 a cada 8 s; so CC0 ou criados aqui.
- Reprovado: sombra de canto (ssao), braco cruzado, copiar audio de meme com dono. Mixkit bloqueia acesso automatico.

## V2.8 APROVADA (26/12/2026) e V2.9 candidata: corpo menos artificial. Guia: `mundos3d/v29/LEIA.md`
- V2.8 e a versao estavel no registro (atuacao e expressao aprovadas pelo usuario). V2.0 segue como volta.
- V2.9 = V2.8 + `gente29.py` (cabelo em volume unico, ombro em rampa, pescoco sem fresta, numero em fonte) + `ator29.py` (peso no corpo parado, olho limpo, cabeca faz sombra).
- Medido, 336 quadros 540x960, uma vez: 66,4 s -> 71,1 s (5,1 s de preparo contra 0,8; desenhar ficou igual). Gerar o elenco: 1 a 5 s por pessoa.
- Causa de defeitos: bolinha = malha solta; mancha na camisa = so o nariz fazia sombra; fresta = pescoco preso so ao tronco; fonte some entre atores porque `K.limpar()` apaga (carregar sempre com check_existing).
- Pendente: ombro e braco dos pequenos continuam quadrados (identidade deles); cabelos do elenco antigo com nome diferente dos listados em `CAB29` ainda usam o penteado antigo.

## V3.0 candidata (26/12/2026): elenco jovem, escola, festa, jardim, numeros. Guia: `mundos3d/v30/LEIA.md`
- Pedido do usuario: proporcao equilibrada, olho menor, cabelo esculpido simples, roupa lisa, nada quadrado. Resolvido com o corpo mais fino por pessoa (`gente30.py`), sem redesenhar o rosto aprovado.
- Numero sobre a cabeca conta e pula (cena30.gd). Fica legivel com `num_esc` 1.0 a 1.5 e a camera 10 a 20% mais aberta quando a pessoa esta na borda.
- Close de conversa sentada: mandar o olhar para um ponto a frente do par (nao para a cabeca dele), senao o rosto vira perfil puro.
- Trilha: comeca curiosa, some na cobranca e na revelacao, volta com piano; efeito conhecido com 8 s de folga.
- Conferir folha de 1 quadro por plano ANTES do render pegou: contagem de numero ignorada, moita na escola, copo deitado, numero cortado, vestido furado pelo joelho.
- EP10 medido: 110,7 s de video em 50 min (meta 35): narracao, elenco e cenarios 25; render 1080p 18 (3.321 quadros, 4 processos) + 2,5 de correcao; fechar 0,5. Gargalo: render, e conferencias rodando junto o atrasam. Proposta: conferir 2 quadros por plano (comeco e fim) antes do render; o comeco dos planos REVELA escondeu camera dentro da cabeca.
- Trava da Geladeira acusou no EP10: detalhe 6,19 (min 6,2), movimento 6,69 (min 7,0), sombra 30,45 (max 29,1), poucas trocas de rosto e gesto, sem luz propria. Melhorar no proximo.
- Pendente V3.0: maos do motorista nao encostam no volante; par dancando nao segura as maos; lugar novo precisa entrar em `som20.AMB` (fecha30.py) senao o fechamento para.

## V3.1 (experimental, espera aprovacao do usuario): corpo simples
- O usuario achou o elenco V3.0 "infantil, artificial e generico". Regra: cabeca ~1/4 do corpo, olho menor, braco nascendo dentro do tronco, nada de anel em punho/barra/cintura, tecido liso fosco, uma silhueta por pessoa (Teo moletom, Camila jaqueta curta + coque + calca larga, Dudu encorpado + camisa aberta + mochila + bermuda).
- Ombro parecia ombreira porque a junta ficava fora e acima do tronco: desceu .048 e entrou .046.
- Teste de 8 s (240 quadros, 1080p): 88 s de render, contra 104 s do elenco antigo na mesma cena. Falta converter figurantes, versoes sentadas e o resto do elenco.

## V3.2 (experimental, espera aprovacao): direcao do gancho
- V3.1 REPROVADA pela direcao: abria com 2 s de caminhada e conversa longa. Medido em 10 s: referencias do Gelo 9, 9 e 16 cortes.
- Regra: o absurdo ja acontece no quadro 0; a regra do mundo vira OBJETO FISICO (o zero cai entre o casal, o 1.043 despenca na escola); 6 a 8 planos em 10 s, cada um com informacao nova; o publico descobre antes do heroi; olho oval simples.

## 26/12/2026: V3.1 e V3.2 REPROVADAS no visual. Voltar aos bonecos blocados
- Pedido do usuario: parar de mudar personagem; recuperar os modelos blocados antigos (estetica de boneco de montar), sem redesenhar. Malhas originais: `v15/gente15.py` (pia: BASE, AMIGO, RICA), `v17`/`v20` (Geladeira: BETO, MOCA, GERALDO), `v24` (Desenho: MIGUEL, ALUNA1, PROFA), `v25` (Sombras: CAUA, VIZINHA, PROFMAT). Funcionam no palco V3.0 sem mudar nada.
- Contador e NUMERO LEGIVEL ACIMA DA CABECA, nunca objeto gigante. Cada historia pede sua propria composicao; o episodio do gigante nao e molde.
- Manter: camera, luz, cenario, som, edicao, ciclos de curiosidade, humor, gancho. Nao animar antes da aprovacao dos modelos.

## PADRAO OFICIAL a partir de 26/12/2026: `mundos3d/v33/PADRAO.md` (ler antes de qualquer episodio)
- Usuario aprovou o modelo 3 (Desenho) + simplicidade do 1 (Pia), ombro -10%. `mundos3d/v33/gente33.py` tem TEO, CAMILA, DUDU, BRUNA, NAMORADO e aceita todos os moradores antigos.
- Queda com contato: `preso` em peca invisivel (`esc .001`) com `chaves`; deitado = y .26 e rz -86. `coca`, `cruzar` e `aponta` no boneco blocado tampam o rosto: usar `cintura`, `pensa`, `solto`.
- Gancho do EP10 APROVADO em 26/12/2026 como base oficial do Mundo do Teo. Correcoes pedidas: motivo do zero evidente (plano so do contador com ela apontando) e nada da cobranca antes da piada (15,3 s).
- EP10 completo entregue para avaliacao (61 planos, 3321 quadros): 32 min do pedido ao MP4. Render cheio 999 s; refazer 14 planos 234 s; fechar 109 s. Nao publicado.
- Gargalo: disco cheio parou a primeira correcao (cerca de 6 min perdidos). Com menos de 1 GB livre usar `--lote 120`. Proposta: checar espaco livre antes do render.

## V3.4 (27/12/2026, APROVADA): ler `mundos3d/v34/LEIA.md` antes de episodio novo
- Usuario pediu consolidar o teste de 8 s: peso, contato, reacao, angulos, figurantes, efeito discreto, calcados, gancho. Pediu previa e que nenhum episodio pronto fosse mexido.
- Medido: 240 quadros em 1080x1920 em 118 a 129 s; regua de contato (80 quadros) em 10 a 20 s; 382 medidas dentro da regua. Desfoque .8 deixou a nitidez abaixo da Geladeira; .45 resolveu.
- Vistos so de longe ou nao vistos em close: chinelo34, avental34, colete34, meia34.
- Usuario aprovou como base: nao reconstruir o motor, episodios finalizados intactos, esforco em historias novas; melhorar aos poucos corpo, expressao, contato e primeiro segundo (escada no `LEIA.md`).
- Biblioteca refeita do zero em 10 s: 29 arquivos identicos byte a byte aos da previa aprovada.
- Mao de um boneco no peito de outro: quem age fica de lado (0,44 para o lado, 0,64 a frente, girado 90 graus) e a camera vai para o lado oposto; de frente, o braco tampa o objeto.
- Peca que troca por tempo (`segura` com de/ate): arredondar os tempos para quadros inteiros, senao a peca some por alguns quadros; contar uma peca por quadro antes do render.
- Close com objeto no peito: alvo y 1,08 e vista final 1,15 ou mais, para a legenda nao cobrir o objeto.

## Episodio O BOTAO DE VOLUME (V3.4): aprovado e publicado em 27/12/2026
- TikTok e Facebook, por pedido do usuario (YouTube nao). https://www.tiktok.com/@nesse_word/video/7724026955347021064 e https://www.facebook.com/reel/1492805222297232 . Episodio finalizado: nao mexer.

## Episodio do limite de 2 metros (V3.4): aprovado e publicado em 27/12/2026
- TikTok e Facebook. https://www.tiktok.com/@nesse_word/video/7724073574956371221 e https://www.facebook.com/reel/1222764833422666 . Episodio finalizado: nao mexer.
- Legenda de postagem: SEMPRE incluir o credito das musicas CC-BY (titulos em `trilha/catalogo.json`); no Botao de Volume faltou.
- 1:55, 69 planos, render de 91 blocos em 15 min. Medido fora da faixa da referencia: brilho 157 (ate 148), movimento 5,4 (minimo 7), 5 recursos de camera (minimo 7,2), luz propria 0 (minimo 0,1).
- Licoes: `livre` e [t,x,y,z,GIRO,inclina,rola]; lente so 24/35/50/70 (outra derruba o `ver` inteiro); `perna` maior que 1 em pe precisa de `modo` "levanta" com quadril em .61+.53*(k-1), senao dobra os joelhos; deitado, inclinar o `tronco` 10 a 28 e olhar para os pes, senao o travesseiro engole o rosto; `mao_peito` deitado tapa o rosto.
