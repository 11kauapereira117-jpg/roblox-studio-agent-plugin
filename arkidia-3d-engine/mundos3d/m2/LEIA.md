# MOTOR 2 = MOTOR PRINCIPAL do Mundo do Teo (ordem do dono, 29/12/2026). O antigo (V3.x, `prod/`) ficou so como seguranca
**Comecar:** `bash ../prod/instalar.sh` (traz Blender e Python), `./instala.sh PASTA`, `export M2=PASTA`, `/opt/arkidia/blender/blender -b --python-exit-code 1 -P anima2.py -- exemplo2 PASTA/t 0 99 24 .4 2` tem de gerar 2 quadros.

> **PADRAO PERMANENTE = PACOTE 6, "BRINQUEDO MACIO", logo antes do PACOTE 5 (regras do dono em `PADRAO.md`, raiz). Onde divergir do PACOTE 5 ou das secoes antigas, vale o 6.**

## VISUAL OFICIAL (ja ligado sozinho em toda cena; `VISUAL_ANTIGO` escrito na cena desliga)
- Boneco LISO de brinquedo: sem grao, trama, pelo ou prega. "Parece massinha" foi reprovado pelo dono. Textura so no cenario (madeira, reboco, pedra).
- Cor viva e limpa: curva `Standard`, sombra funda e quente, preto de verdade, branco quente. Alvo medido nas referencias (luz em p2/p10/p50/p90 = .05/.10/.40/.72). `cor2.py` fecha a cor.
- Luz: principal quente de lado, contraluz e recorte de outra cor, lampadas que aparecem na cena.
- Fundo exagerado em camadas ate o ceu, com coisa viva em cada camada (modelo: `arraial2.arraial()`).
- Camera: angulo baixo, lente aberta perto do boneco, leve inclinacao, plano de cima e queda acompanhada. Um plano a cada 0,6 a 1,7 s nas partes de acao.
- Corte sempre em multiplo de 1/24 s: fora disso o borrao mistura dois planos.
- Atuacao: corpo inteiro no gesto, bracos altos fora da frente do rosto, contato calculado (a mao segue o objeto ou o pe do outro).
- Falta fazer: agua, multidao, chuva. Usar o que ha e avisar.

## Narracao
Na cena: `VOZ = [(inicio, "/caminho/absoluto.wav", .8)]`. Voz oficial em `../prod/MANUAL.md` ("Voz oficial"). Musica e efeitos abaixam sozinhos na fala. Historia: `../prod/HISTORIA.md` continua valendo.

## Uso
Personagens: `python bloco2.py SAIDA` (nunca `gente2.py`, que gera o corpo recusado). Cena: `cenas2/NOME.py` com `LEG`, `SOM`, `CALA` e `monta(D)`.
1. `M2=SAIDA blender -b -P anima2.py -- NOME PASTA 0 FIM 14 .34 2` previa
2. `M2=SAIDA blender -b -P confere2.py -- NOME` conferente
3. mesmo comando 1 com `1 .75 3` = final (um processo so; retoma de onde parou)
4. `python som2.py NOME PASTA SAIDA.mp4` som, legenda e fechamento
Cenas com roteiro inedito ficam fora do Git (repositorio publico).

## Atuacao hibrida (atua3.py)
Camadas: movimento gravado de gente (tronco, cabeca, bracos, pernas) > chaves a mao somadas > maos e contato > olhar > rosto > balanco atrasado de cabelo e pano. `Papel3(nome).clipe(t0, t1, "22_03", mapa=[(t, tempo_do_clipe)], em=(x, y, giro), giro=.4, partes="tcbp", peso)`.
`giro` < 1 mantem o ator de frente; `leva` desloca o quadril com os pes plantados; `soltaE/soltaD` = 1 passa a mao para as chaves; `mira` = quanto a cabeca obedece ao olhar.
Movimentos: baixar os BVH do acervo CMU e rodar `python mocap2.py PASTA_BVH $M2/mov 22_03 23_03 ...` (os ja convertidos ficam em `base/mov`). Interiores: `lugar2.py`.
Credito: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
Mixamo: nao usado; exige conta Adobe do dono e os arquivos soltos nao podem ir para repositorio publico.
Encenacao: um gesto por plano, rosto a 3/4 (olhar "trapaceado" para a camera), camera so aproxima devagar.

## ESTILO SALVO (referencia: previa do portal) - nao mudar sem pedido
- Bonecos: `base/*.npz` (gerados por `bloco2.py`) + rosto de `rosto2.py`. Blocos pequenos de cantos macios, maos com dedos, roupa lisa. Nao refazer nem trocar por outro corpo.
- Animacao: exagero de desenho com massa: antecipa, bate, achata, balanca e assenta. Uma acao por plano, rosto visivel, camera chega devagar e so treme na pancada.
- Visual: cor viva, sol quente, sombra macia, fundo em camadas com vida (petalas, bandeirinhas), legenda curta com uma palavra colorida. Final `1 .75 4`.
- Cenarios: `arraial2.arraial()`, `mirante2.mirante()`, `lugar2.cozinha()`, `lugar2.quarto_vo()`, `mundo2.rua()`.
- Efeitos (`efeitos2.py`): `Portal`, `Estrelas`, `cai_de_cara`, `prato` (cara achatada), `desamassa`, `sanfona` (peso na cabeca).
- A melhorar: camera colada no rosto na hora da batida; de frente o achatado ainda parece cabeca grande.

## REGRAS FIXAS DE EDICAO E CENA (ordem do dono, 29/12/2026: valem para todo video novo, acima dos pacotes)
0. Antes, as "REGRAS DA SERIE" em `prod/HISTORIA.md` (mundo novo, 1a pessoa, bone verde e oculos, prefeito fixo).
1. **Corte a cada 1,5 segundo** (o dono trocou; antes era 1 s), com efeito sonoro em cada corte.
2. **Camera diferente a cada corte**, nunca o mesmo tipo duas vezes seguidas: do chao, de cima, de lado, close extremo, plano aberto, ponto de vista de objeto, giro rapido, zoom seco. Escrever o tipo de cada plano antes de montar.
3. **Nenhum personagem atravessa outro** (nem mao, braco ou boca entrando em corpo, chao ou movel). Conferir quadro a quadro nos planos com contato; na duvida, afastar.
4. **Nada voando na frente dos quadros** da parede: objeto solto passa por baixo ou pelo lado, e a legenda tambem nao cobre.
5. Rosto sempre livre: nem legenda nem objeto em cima da boca ou dos olhos.
6. No maximo 2 pulos por video. Quadros engracados no fundo, 1 ou 2 por cena, legiveis.
7. Antes do video inteiro, previa de 8 segundos do trecho que o dono escolher.
8. **Conferir atravessamento antes do desenho final:** a cena devolve `corpos=lambda t: {nome: [bonecos ou objetos]}` e `M2=... QS="0 1 2" blender -b -t 1 -P toca3.py -- CENA` lista cada par de malhas cruzadas por quadro. So desenhar com "NINGUEM ATRAVESSA". Dividir os quadros em 4 processos juntos.

**Pecas novas (sem aprovacao ainda):** `vivos3.py` = objetos com rosto, cachorro, mesa e comidas. Fios de bandeirinha da praca cortam o rosto em camera alta: esconder so os da frente nesses planos.

## PACOTE 3: RITMO RAPIDO (episodio aprovado e postado em 29/12/2026) - reserva; o padrao agora e o PACOTE 5
Referencia de ritmo do dono: um corte a cada 1,5 s, nunca o mesmo enquadramento duas vezes seguidas (rosto, corpo, de cima, de baixo, bem aberto), lugar novo a cada ~8 s, figurante sempre reagindo, algo na frente da camera, coisa gigante ao lado do Teo, legenda grande o tempo todo com uma palavra colorida.
- `fis_.py`: `Move` (qualquer objeto anda, gira e estica com borrao), `Fig` (figurante), poses `SUSTO APONTA CABECA FESTA`, bigorna, bichos, poeira `Po`, `papel_` (Teo panqueca), `roda` (pernas girando), `porta` com furo no formato dele, `quarto()`, `relogio()`.
- `pecas3.py`: `Cob` (monstro Cobrador de 3,2 m; `Cob(True)` = queimado; `est` estica o olho), `Noiva` (Julia), PADRE e VOVO em `GENTE`, `Bal` (vovo balao), `grava` (gravata), boleto, nota, maquininha, presente, bomba, coracao, `ceu_g`, `nuvem`.
- `cenarios3.py`: `beco()` (`beco(False)` = parede sem tunel), `telhados()`, `nuvens()`, `ceu_escola()`, `casamento_no_ar()`; ajudas `plano` (indice do plano), `esconde`, `poe`, `chuva` de papel, `ventos`/`sopra`, `suor`.
- Teste: `LUGAR=telhados M2=DADOS QS="0" blender -b -P anima3.py -- exemplo3 PASTA 0 24 1 .4 4`. `anima3.py` desenha so os quadros de `QS` e pula os prontos; `folha3.py PASTA SAIDA.jpg 12` = folha unica; `roda3.sh` = final em 4 frentes.
- Som: `som3.py` com `/opt/arkidia/py/bin/python`. A cena declara tambem `CORTES` (segundos) e, se houver musica do dono, `TRILHA = "/caminho.wav"`; o nivel abaixo da voz ja vem acertado.
- Medido: 1.502 quadros em cerca de 2 h (`.75`, 4 amostras); fechar som e legenda, cerca de 20 min. Fazer uma folha previa, corrigir de uma vez e desenhar.
- A melhorar: explosao parece bolas lisas; pincel quase nao aparece na mao.

## PACOTE 4: FESTA DE ANO NOVO (29/12/2026, ainda sem aprovacao do dono)
- `festa3.py`: `praca()` (o arraial da serie na virada do ano, com torre e relogio gigante; devolve `vive, hora`), `Beico` + `beija(...)` (boca gigante de beijo do Cobrador, encosta no ponto pedido com os pes no chao), `Bico_` e rosto `BICO` (biquinho do Teo), `Fogos`, `Calend` (12 meses voando).
- Quadros engracados: `quadro_(nome, x, y, z, altura)` na parede ou `cavalete(nome, x, y)` na rua. Nomes: `caramelo susto sextou chinelo bilete pave`. Desenho em `quadros_desenha.py`; usar 1 ou 2 por cena.
- Licoes: rosto do Teo e do monstro a 45-55 graus (de perfil some a expressao); primeiro rosto do plano 0 entra com chave em -3; luz de area precisa de `visible_camera = False`; papel voando nao pode chegar perto da lente.

## PACOTE 6: BRINQUEDO MACIO (padrao novo do dono, 30/12/2026; regras em `PADRAO.md` na raiz)
**Voz em video ja desenhado:** `voz6.py VOZ.mp3 FALAS.json SAIDA.wav` corta por frase, encaixa no tempo da imagem e grava a legenda; depois `MODO=macio fecha4.py CENA QUADROS SAIDA.mp4 SAIDA.wav`. **Medido (30/12/2026):** cerca de 17 quadros por minuto com 4 processos a 540x960, ampliado para 1080x1920 no fechamento (106 s de video = perto de 2h30) e 14 min para fechar. `faz6.sh` retoma de onde parou: rodar destacado (`setsid nohup`), porque tarefa comum e cortada em 2 h.
Episodio = lista de planos. Nada de caminhada, camera ou rosto feito a mao. Modulos: `macio6.py` (materiais, bonecos), `direcao6.py` (`Palco`: planos, camera, luz, cola), `lugares6.py` (lugares prontos), `legenda6.py` (legenda por frases).
1. `cenas2/EP.py` (fora do Git): `from lugares6 import *; import os`, `BL = int(os.environ.get("BL", 0))`, `INI` = inicio de cada lugar, `FIM`, `INICIO`/`TERMINO` do lugar, uma funcao `bN(D, U)` por lugar que devolve cenario, elenco, figurantes, planos e o "a cada quadro"; `monta(D)` monta SO o lugar `BL`.
2. Boneco novo: `Boneco(nome, "TEO" ou "SEUPAULO", dict(cores), cabelo_(R), extra(J), tamanho, tira=(pecas,), manga, labio)`. Pecas do corpo: `peca(...)`. Pijama ou roupa que troca em onda: `listra(boneco, 0..1 ou funcao)`.
3. Plano: `dict(a=inicio, cam=(volta, altura em graus, distancia, lente, alvo, aproxima, gira), quem={"T": A(x, y, giro, clipe, ritmo, cara=[(t, nome)], gesto=[(t, "E"/"D"/"ED", nome)], pulso=[t], olha="G"/"cam"/ponto, pose=funcao(q, u, S))}, cola=(quem, mao, outro, mao, ponto, afasta), frente=(objeto, lado, alto, dist), f=nitidez do fundo)`. A ordem em `quem` importa: quem puxa vem antes de quem e puxado.
   Rostos: os de `rosto2` e `ROSTO6` (grude, grita, aperta, beijo, terno, oco). Gestos: `GESTO`. Mao num ponto exato: `pega(q, "E"/"D", ponto, tamanho)`. Corpo voando ou arrastado: `deita`, `rumo`, `solta`. Chiclete: `Goma`. Objeto borrado na frente: folha, balao, flor, urso, copo, bobe.
   Lugares: `mundo6` + `sala6(P)` com `cozinha6`, `beliche`, `relogio6`, `mesa6`, `janela6`, `prateleira`, `quadrinho`, `tapete6`; `quintal6(P)`; rua = `cidade(TEMA6...)` com `outdoor`, `cartaz`, `barraca6`, `caramelo()`.
4. `./ver6.sh EP PASTA meio .3` = folha com 1 quadro por plano (~1 min para 4 lugares; `BLOCOS="0 3"` escolhe; `tres` ou `seis` = mais quadros por plano). Corrigir tudo aqui, nao no final.
5. `./confere6.sh EP "0 8 17 ... FIM" 9` = quem atravessa quem. Mao com mao colada da ate ~900 faces e e contato, nao defeito. Dois bonecos em pe precisam de .65 entre os centros (Teo), .80 (adultos).
6. `./faz6.sh EP PASTA_QUADROS` = quadros finais 540x960, 4 lugares por vez, retoma de onde parou. Plano corrigido: apagar so os quadros dele e rodar de novo. Depois `MODO=macio python fecha4.py EP PASTA SAIDA.mp4 [VOZ.wav]`.
Armadilhas medidas: brilho de contorno nos materiais NAO pode ser tratado como lampada (dobrava o tempo; `macio6.liga` ja desliga). Camera acima do teto: o teto some sozinho. Cabeca da mae na frente do sapato: afastar o corpo .3 e desentortar as costas (`q["bacia"] * .4`).

## PACOTE 5: CIDADE VIVA - PADRAO PERMANENTE (aprovado pelo dono em 30/12/2026)
**Partir de `exemplo5.py`** (7 planos, 7 cameras) e copiar para `cenas2/EPISODIO.py`. Comandos: `faz4.sh previa|confere|final` (uso no topo do arquivo).
Referencias do dono medidas: corte a cada 1,1 a 1,4 s, dia claro, rua funda e detalhada, multidao ocupada, uma acao clara por corte, legenda branca com uma palavra colorida. Copiar so o nivel, nunca personagem ou cena.
- `cidade4.py`: `cidade(tema, sem, lojas, monumento)`; temas `dia tarde praia noite` ou um dict proprio. **Trocar tema, sem, lojas e monumento a cada episodio.** Rua no eixo y, 9 lojas por lado, vitrines, toldos, ar condicionado, caixa d'agua, orelhao, arvores, quadros. `clone()` repete objeto de graca. Lugar fechado: usar os de `lugar2`/`cenarios3` ou criar.
- `turma4.py`: `Turma(n, sem, evita)` sorteia figurantes sem gemeos (pele, cabelo, penteado, roupa, altura, chapeu, oculos). `T.g[i].ato(t0)` abre um papel novo por plano: `.anda .para .conversa .celular .acena .aponta .foge .segura .cara`; `ato(t0).p = None` esconde; `.desl` = leva pelo ar. So figurante: monstro, cenario e personagem da historia sao novos em cada episodio.
- `gestos4.py`: `tomada(tipo, alvo, u, dist, g, mm, z)` = `chao aerea close aberto lado`; `Voz(wav).boca(cara, t)` = boca pela narracao; `Papel4(png)` + `agarra` = segura e rasga; `Chuva` = nuvem particular.
- `fecha4.py CENA QUADROS SAIDA.mp4 [VOZ.wav]`: som, legenda e video em 4 partes juntas, ja em -14 LUFS e com copia `_leve`. A cena declara `CORTES` (som de corte sozinho), `PASSOS`, `GRANDE = {"PARTE 2?"}`, `TRILHA`. Sons novos: `chuva_ rasgo motor latido pisada porta papel grito corte vozes`.
- Desenho: `faz4.sh final` (4 processos, quadros intercalados, modo rapido). No modo antigo era `anima3.py -- CENA PASTA 0 N 1 1 1` (720p, 1 amostra).
- Material barato: `liso(nome, aspero, brilho, luz)`. Os antigos (`reboco`, `concreto`, `madeira`) custam mais do dobro por calcularem sombra de canto: usar pouco.
- Conferir com `toca3.py`; a cena devolve `corpos` com `[g.corpo.o]` de cada figurante.
- Medido no mesmo trecho de 3 s do episodio antigo, 4 processos: 540p/4 amostras 442 s; 2 amostras 294 s; 1 amostra 153 s; 12 quadros/s 210 s (mexe travado); 720p/4 amostras acima de 10 min. Render leve (EEVEE) sem placa de video: 17 s por quadro com a maquina inteira, descartado.

### O que fez o primeiro teste ser reprovado (nao repetir): flutuava, andava em esteira, posava de frente, bonecos longe da referencia
- **Piso:** asfalto em z -.07, calcada em .02 (`CHAO(x)`). Boneco em z 0 no asfalto flutua. Conferir sempre com `pisa4.py` (sola x piso e escorregao) alem do `toca3.py`.
- `simples4.py`: `limpa()` antes de criar bonecos; `troca(Ator(...))` = bloco liso fosco, mao sem dedos, olho pequeno. `Trilha(U, corpo, x, y, [(t0, "Walk_Loop", giro, ritmo)])` anda, vira e agacha; `vive_pac(T, t)` para figurantes.
- `ual4.py`: movimentos da Universal Animation Library (Quaternius, CC0), ja em `base/ual.npz` (46: andar, correr, parado, conversar, agachar, sentar, pegar, empurrar, dancar, cair, rolar, nadar, soco...; lista: chaves `P|NOME` do arquivo). Nunca animar caminhada a mao.
- Camera: no maximo 2 planos de frente em 10 s; variar costas, lado, cima, rente ao chao, olhos do Teo e close na mao. Teo sempre fazendo algo.
- `papel5.folha(png, ("LINHA", "cor"), ...)` = folha de caderno para `Papel4`. Braco e curto (.27): quem pega algo tem de estar perto; mao vai com `agarra`.
- Rosto: `PA.k["cara"] = [(t, "malandro")]`; nomes em `rosto2.RX` (leve riso gargalha surpresa susto medo triste choro desconfia bravo nojo alivio forca). Fala: `Voz(wav).boca(cara, t)`.
- Voz: `python voz4.py CRUA.ogg TEXTO.txt SAIDA.wav` tira respiro, acelera 6% e ja devolve a `LEG` pronta. Legenda fora da frente da acao: 5o numero da `LEG` = altura (1560 embaixo, 480 em cima).
- Musica: `TRILHA = "/caminho/musica.wav"` (a que o dono anexar; ela nunca entra no repositorio).
- **Render: modo RAPIDO e o padrao** (`leve4.py`, opcao 2 aprovada em 30/12/2026): desenho 540x960, 1 amostra, sem borrao, 1 rebatida de luz, sem sombra de canto. Medido em 3 s de video: 83 e 95 s (duas medidas) contra 189 s; fechamento de 10 s: 29 s contra 69 s. Estimativa: ~29 a 34 min por minuto de video; cena mais cheia pode passar.
- **Voltar ao anterior:** `MODO=antigo ./faz4.sh final ...` (720x1280 com borrao), em pasta nova. Rodar `anima3.py`/`fecha4.py` direto, sem MODO, tambem e o antigo.
- Ja testado e reprovado: fundo parado reaproveitado (89% da tela muda, emendas), metade dos quadros (pe fantasma), limpeza sem pre-filtro com borrao (contorno serrilhado).

## PACOTE 7: POVO VIVO E SOM REAL (`brinca6.py`, `sons/`, 30/12/2026) - soma com o PACOTE 6; figurantes e efeitos sao sempre daqui
- `from brinca6 import *`; `w = Palco(M2)`; `W.lugar(nome, origem, funcao)` monta varios cenarios de uma vez e `W.vai(nome)` troca; `W.pronto()` depois de criar tudo; `W.limpa()` no comeco de cada quadro.
- Mao de bloco com polegar fixo (`mao6`), rosto de boca grande, gesto rapido-e-suave e sem tremor ja vem ligados ao importar `brinca6`. Clareza por lugar: `w.expo = dict(rua=-.36)`; `cor2.suave` segura o claro no fechamento (`COR=antiga` volta ao de antes).
- Boneco: `boneco(D, NOME, BASE, cores, pente, chapeu, oculos, avental, saia, extra)`; `balde()` = chapeu de aba; `a.k` = tamanho. `W.ator(a, papel, t, trilha, canais, esc=, cab=, voz=, tg=, sem_=)`: esc e cab amassam corpo e cabeca, `sem_` esconde pecas (mao que virou objeto).
- Mole: `mole(t, t0, forca)` balanca e assenta; `salto(t, t0)` cresce do nada e passa do ponto. `na_mao(a, "D", objeto)` prende no pulso; `Coisa` = objeto com rosto; `Caramelo` = cachorro; `Gotas`, `Chuva6`, `barraca`.
- Figurantes: `Povo().poe(W, turma, t, l, L, alvo, ev, z)`: tarefa diferente para cada um e, no segundo `ev`, reagem um apos o outro virados para `alvo`; os pes trocam de passo, nao giram no lugar. Cara "normal" = segue na tarefa.
- Som real: pasta `sons/` (CC0, ver `sons/CREDITOS.md`), nomes `real_...` na `SOM`. Com eles, o `fecha4.py` desliga sozinho o som de corte e de passo antigos e recusa mais de um a cada 3 s.
- `toca3.py` acusa abraco e mao encostada como atravessamento: olhar na imagem.
