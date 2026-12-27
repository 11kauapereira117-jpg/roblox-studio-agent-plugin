# Defeitos conhecidos e solucoes

## Abertos
| Perfil | Defeito ou oportunidade | O que fazer |
|---|---|---|
| Longo 2.1 | Primeiro ou segundo quadro do plano ainda com a pose do plano anterior | `cortes.assenta` antes de gravar o JSON; medir com `cortes.py VIDEO CORTES` |
| Longo 2.1 | Poeira muda de forma na emenda de blocos feitos com versoes diferentes da cena | redesenhar do bloco alterado em diante; falta semente por plano |
| Longo | Legenda gravada na imagem | gerar tambem versao sem legenda para dublagens |
| Longo | Boca `feliz` com olho meio fechado mostra dentes fora do rosto em tamanho grande | usar abertura 1.0 ou `sorriso` |
| Longo | Cotovelo troca de lado conforme `ang` (acima de 17,5 graus) | conferir no quadro solto; espelhar com `vira: -1` |
| Longo | Dez planos do ep. 1 passam de 5 s (um chega a 8,4 s) | dividir ou por mais acao no proximo |
| Longo | Gravacao do MP4 na CPU: 4 a 6 min por vez | gravar uma vez so, depois de tudo conferido |
| Longo | Termos comerciais da voz do Lovable nao verificados | usuario confirmar na pagina de termos |
| Todos | Uso comercial diario do GitHub Actions e um risco | ver `../REGRAS.md` |
| 2D | Pose nas emendas muda se `--partes` mudar | manter o mesmo numero num video |
| 3D | `local.py --preparar` falha na versao estavel: dois arquivos `colab.py`, o de `godot/` e achado primeiro | carregar `import colab, local` nessa ordem; corrigir em `local.py` na proxima versao do 3D |
| 3D | `opencv` fora de `PACOTES` (`producao/colab.py`), usado na maquina local e no GitHub: episodio com efeitos de `pos.py` falha na montagem | instalar `opencv-python-headless==5.1.0.95`; incluir na proxima versao do 3D e testar no GitHub |
| 3D | Mais itens em aberto | `../ESTADO.md`, secao "Em aberto" |

## Resolvidos (causa -> solucao)
| Perfil | Defeito | Causa -> solucao |
|---|---|---|
| 3D HORROR | Cabelo em laminas com manchas pretas ou claras | lamina virada para dentro -> `gente.Corpo` vira todas para fora e usa a normal da cabeca; pai sem laminas |
| 3D HORROR | Olho do guardiao com recorte serrilhado | palpebra de baixo cruzava a de cima no humor feroz -> 0 |
| 3D HORROR | Mao que nao chega em outro personagem | guardioes sao posados antes das pessoas: "NOME:Osso" so de pessoa para guardiao; no sentido contrario, ponto do mundo |
| 3D HORROR | Ponta no cotovelo dobrado | saliencia extra na malha do antebraco -> removida |
| 3D | Diretor automatico parou de abrir depois do ep. 1 | o longo gravou por cima de `producao/direcao.py` -> arquivo original devolvido, o do longo virou `direcao_longa.py`; `motor.py` e o teste agora acusam isso |
| Longo | Boneco na frente ou atras do objeto errado | profundidade da foto perdia precisao na conversao de cor -> conversao inversa exata no shader de `mundo.gd` |
| Longo | Imagem parada em 337 e 340 s | cena de apagar sem movimento -> mao e borracha em movimento |
| Longo | Canto preto no teto da mansao (166 s) | camera `baixo` ve acima da parede -> tirar `baixo` da mansao |
| Longo | Cabeca cortada | enquadramento fixo -> `_cabecas()` sobe a camera |
| Longo | Ponta no cotovelo dobrado | linha unica -> um trecho por vez, com circulo na junta |
| Longo | Pico de som em +0,3 dB | loudnorm nao segura pico -> limitador em 0,7 |
| Longo | MP4 de 449 MB passou do limite de envio | CRF baixo -> CRF 22, 332 MB |
| Longo | `montar` falha sem `falas/` | a obra precisa do passo `--so_tempo` antes |
| Longo | Erro no codigo do palco deixava o Godot aberto | `dois_d.py` encerra ao ver SCRIPT ERROR |
| Curtos 3D | Chiado no fundo | sopros `ar_*`, `amb_sombrio` e o volume automatico do loudnorm -> `limpo: true` (corte dos agudos e ganho fixo) |
| Curtos 3D | Mao solta do braco no boneco de braco comprido | `reach` nao vale para os `pai_braco*` -> usar clipes prontos |
| Curtos 3D | Pai piscava em "sem piscar" | `estatua: true` tira a piscada do boneco |
| WORLDS 3D | Erro de codigo gravava ceu vazio sem parar | Godot segue gravando sem a cena -> `desenhar.sh` vigia SCRIPT ERROR e encerra |
| WORLDS 3D | Cores escuras e pele alaranjada | Compatibility trata a cor do vertice como sRGB -> `forma.salvar` ja converte |
| WORLDS 3D | Morador sumia de repente perto da lente | escolha feita a cada quadro -> `ensaio()` decide uma vez por plano |
| WORLDS 3D | Mancha escura ao piscar | sombra de contato incluia os olhos -> so as 14 pecas do corpo |
| WORLDS 3D | Parede inteira preta | sombra de contato medida so nos cantos escondidos da caixa -> limite de 0,80 para parede, pedra e telha em `forma.contato` |
| WORLDS 3D | Morador sem cabeca | pecas escondidas em um plano ficavam assim no seguinte -> `npc()` religa cabeca e bracos |
| WORLDS 3D | Nome da caixa sumia ao balancar | letra parada e caixa girando -> letra usa a transformacao da caixa |
| WORLDS 3D | Faixa do prefeito enterrada no paleto | feita para tronco mais fino -> escala propria em `faixa()` |
| WORLDS 3D | Final cortado e fala desalinhada na junta | bloco com trilha muda e um quadro a mais -> `juntar.sh` tira a trilha e fixa o numero de quadros |
| WORLDS 3D | Camera atravessava a parede da caixa | subida em linha reta -> caminho com pontos por cima da borda |
| WORLDS 3D | Cor de fundo do plano anterior no primeiro quadro do corte | o Godot atualiza o fundo um quadro depois -> `palco.gd` usa ceu proprio (`pintar_ceu`) |
| WORLDS 3D | Cenario deslocado depois do onibus | o plano move a cidade e o seguinte herdava -> `limpar()` devolve todo cenario ao lugar |
| WORLDS 3D | Plano vertical corta gente nas laterais | o angulo da lente e medido na altura; a largura e so 56% dela -> afastar a camera ou usar 54 a 62 |
| WORLDS 3D V1.2 | Desfoque nao aparecia | copia da tela sem niveis de reducao no modo Compatibility -> media de 17 pontos em disco (`lente`) |
| WORLDS 3D V1.2 | Poeira virava bola branca; mancha de sombra sumia | a lente so enxerga coisa solida -> transparente desenha DEPOIS da lente (prioridade 127) e a mancha e pintada pelo material do chao |
| WORLDS 3D V1.2 | Video com 3 quadros a mais por bloco | aquecimento do Godot -> `junta12.sh` tira os 2 primeiros e fixa a quantidade |
| WORLDS 3D V1.2 | Godot fecha sozinho ao gravar | caminho relativo em `--write-movie` -> usar sempre caminho absoluto |
| WORLDS 3D V1.2 | Mao parava antes do alvo | braco tem 0,50 m; o alvo passava do alcance -> aproximar os pes; o vigia acusa "mao nao encostou" |
| WORLDS 3D V1.2 | Braco erguido tapa o rosto de quem esta de lado | por a camera do lado para onde a pessoa olha (azimute perto do giro dela) |

## Ombro solto e joelho dobrado em boneco com medidas novas (V1.5)
- Causa: o exportador grava as juntas antes de criar o corpo. Solucao: `medidas()` antes de `exportar`.

## Integracao da V1.5
- Blender fechava ao exportar cenario: material lido da copia avaliada depois de apagada -> ler do objeto original (`material_slots`).
- Sombra de contato invisivel: a mancha feita para o pe antigo ficava toda embaixo do sapato em bloco -> `mancha` maior e mais firme em `palco15.gd`.
- Calca riscando a barra do casaco ao andar: barra presa so ao tronco -> peso dividido com a coxa (`barra` em `gente15.py`).
- Bracos se atravessando entre duas pessoas: corpo tem 1,2 m de largura -> distancia minima cobrada no plano.

## Cidade da pia (24/12/2026)
- Homem forte (tronco 1,3x) com o braco no ar em vez de na corda: ombro largo sobe quando o corpo inclina e a mao nao alcanca. O vigia NAO apontou. Solucao: `puxando()` inclina menos e aproxima quem e largo. Sempre OLHAR os planos de forca.
- Superficies viradas para dentro (louca, marmore, agua): faces invertidas no construtor. Contato no toldo: marca so na altura do pe (`marca_y`). Agua dentro da tampinha: descarte no material da agua.
- Camera dentro de predio: anotar a caixa de cada predio e o corredor livre antes de escolher a lente.
- `caixa.sh` nao repassa variaveis: usar `caixa.sh env NOME=valor ...`.
- Voz alterada de leve mesmo com ritmo 1,0: `atempo=1.0` recorta e recola a fala. Corrigido em `v12/som12.py` (so passa pelo filtro quando ha mudanca de ritmo).
- Legenda aplicada em bloco ainda sendo gravado perdeu 57 quadros: comparar sempre a contagem do bloco cru com a do bloco legendado antes de emendar.

## YouTube longo: auditoria do episodio 1 (25/12/2026) e correcao na V2
| Defeito | Onde | Causa -> solucao permanente |
|---|---|---|
| Braco em toco, mao sumida | 0:33, 0:48, 1:24, 2:12, 2:51, 3:18, 5:09, 7:15, 7:36, 9:00 | boneco plano com ordem fixa de camadas -> corpo 3D |
| Queda e deitado deformados | 1:42, 2:39, 3:12, 3:30, 4:30, 5:15 | so girava o recorte -> grupo pessoa + objeto tomba sobre o apoio |
| Abraco sem contato | 6:14, 8:51 | alcance limitado e ponto solto -> palma presa as costas (`costas`) |
| Branco estourado | 2:36 a 5:12, 5:42, 6:36 a 7:54, 9:03 | material branco + sol sem controle -> luz calculada + medicao no video |
| Objeto com cara de adesivo | 1:18, 2:48, 3:33, 4:09, 5:30, 6:45 | desenho plano -> objeto 3D |
| Pessoa na frente ou atras errado | 0:42, 8:48 | cenario era foto -> mesmo espaco 3D |
| Lapis e caderno flutuando | 2:18, 4:06, 9:09 | movimentos separados -> mao segue o lapis, lapis segue o traco |
| Gestos e camera repetidos | 1:15, 2:36, 6:21, 7:18 a 7:54 | 3 maos e camera frontal -> 8 maos, 15 rostos, aviso de repeticao |

Da propria V2: rosto some no fim de um movimento embora o plano comece certo -> `conferir_foco` reprova trecho curto tambem. Contorno invisivel no Godot de compatibilidade: eixo Y da projecao vem invertido -> usar `abs()`. Luz comida por chao externo grande -> paisagem vira objeto separado (`fora`).

WORLDS 3D V1.7: pontinhos pretos nas bordas em close -> raio da sombra de canto (ssao) era fixo; agora segue o foco. Boca vazava em preto na troca susto -> medo -> peso negativo da mola; `max(f4.z,0)`. Pontas soltas nas quinas das caixas -> faces viradas para dentro; `forma17.caixa` orienta todas. Efeitos do acervo sem arquivo (`susto_leve`, `murmurio`, `plim`, `multidao`...) derrubam o som -> usar os de `biblioteca/som/efeitos/`.
WORLDS 3D V1.8: linhas pretas finas por cima do fundo desfocado -> a sombra de canto (ssao) entra depois da lente; desligada na V1.8. Peca virada do avesso (olho, manga) -> `fora()` em `gigante18.py` acerta o lado das faces.

WORLDS 3D V2.0: musica e efeito escondiam o comeco das palavras -> o recuo so agia depois da voz comecar; agora olha 0,15 s a frente e tira so 350 a 3800 Hz. Maquina reinicia com 16 desenhos juntos -> nunca passar de 4. Legenda sobre olhos e boca em close -> rosto acima de 70% da altura. Emenda no labio redondo do gigante -> anel passa por cima do proprio comeco (`gigante20.py`). Efeito com nome inexistente so falhava no fechamento -> `som20.som` procura no acervo sintetizado, no gravado e nos novos.

WORLDS 3D V2.2: cachorro sumia e ficava so a sombra -> pata em `apoio` alta puxava o corpo para baixo do chao; pata que alcanca algo saiu dessa conta e o corpo tem limite (`cao22.gd`). `sentado_chao` so dobrava os bracos -> chave `senta` abaixa o quadril. Guia invisivel em plano aberto -> grossura segue `vista`. Quadro cortava um dos dois (30 cm e 1,9 m) -> medir a largura do elenco antes de desenhar. Folha de quadros soltos mostra o cachorro olhando para a camera anterior: conferir `olha: "lente"` no video rapido, nao na folha. `caes22.py` roda com python comum, nao dentro do Blender.

LONGO V2.1: cores lavadas na emenda -> `scale` com troca de faixa em bloco que ja era tv; usar `longo21/junta.sh` (o teste compara a cor). Objeto amassavel nascia escuro -> material criado depois da luz; reserva feita no comeco. Objeto inchava ao apertar alguem na parede -> a parede era parte do proprio objeto. Mao puxada para tras do pescoco inclinado -> `redea` escolhe o lado pela nuca. Montado no bicho a mao ainda pode ficar ate 13 cm da coleira em galope aberto (escala 5): em aberto.

LONGO V2.1 (episodio 2): movimento marcado no instante exato do corte sai da posicao do plano anterior -> marcar 0,05 s depois. Mao pulava de lugar no meio do plano -> pose nova encerrava antes do corte; marcar no quadro do corte. Previa sem os 4 primeiros segundos -> a abertura tem DUAS pastas de blocos; somar os quadros das pastas antes de juntar. Desenho longo para no limite de 2 h do comando -> `monta.sh` retoma; religar.

WORLDS 3D V2.3: personagem com nome sumia dentro da multidao -> corredor de visao entre ele e a camera (`visiveis`). Objeto preso faltava no primeiro quadro do plano -> o corpo gigante era guardado por hora do filme e o quadro de aquecimento repete a hora; agora vale por desenho (`novo23`). Buraco no joelho dobrado -> pessoas extras na dobra. Efeito abafado quando a narracao ja vem com musica -> a musica conta como voz e abaixa tudo; efeito precisa de cerca do dobro do volume.

WORLDS 3D V2.4: legenda de duas linhas encosta em letreiro do cenario -> uma linha so naquele trecho. Objeto puxado passava rente a lente e cobria o quadro -> afastar o alvo e abrir a `vista`. `ffmpeg` com varias folhas largas em `vstack` caiu -> juntar com OpenCV.
WORLDS 3D V2.5: rosto some quando quem flutua fica de brucos -> corpo de lado com `rola 88`. Camera mirando a cabeca de quem esta em `livre` erra -> mirar a posicao calculada das chaves. Lente fora de 24/35/50/70 quebra. Peca presa em ancora com `esc` pequeno cai toda no mesmo ponto -> ancora com `esc` 1.
Letra em relevo com H, A e R furados: a fonte tem tracos sobrepostos -> passar `fontTools.ttLib.removeOverlaps` (com `skia-pathops`) na fonte antes de montar os lugares.

WORLDS 3D V2.6: `desce` com inicio depois do 0 deixava a pessoa de pe no chao e depois ela saltava para o alto -> a V2.6 cria a chave do alto. Sombra com pele 3C404E e roupa 282C38 vira mancha preta sem bracos -> tons 535A6E / 3C4354. Mesmo descuido no `voo`: `em` tem de ser o ponto de partida. Docker desligado aparece como "0 quadros" sem erro -> ligar `dockerd` e repetir.

WORLDS 3D V2.7: vidro, agua e rede TRANSPARENTES somem, porque o desfoque copia a tela antes deles -> desenhar opaco com `discard`. Camera olhando do lado oposto (az perto de 180) deixa o rosto cinza -> girar o sol junto (`luz.giro`). `borda` (camada da frente) usa objeto parado no mundo: com camera que sobe ou anda ele entra no meio do quadro -> so em EMPURRA, PUXA, ORBITA e RASTEIRA, objeto baixo e na quina. Olho do rosto redondo com `olho` maior que 1.0 fecha.
- 26/12/2026 `ARKIDIA_WORLDS_3D`: "SCRIPT ERROR: disco cheio" no meio do render deixa blocos faltando e o fechamento recusa o arquivo. Solucao: apagar sobras proprias e repetir com `--lote 120`; os blocos prontos vem do cache.

WORLDS 3D V3.4: pessoa de perna longa flutuando 30 cm -> `perna` da malha diferente da cena; `regressao34.py contato` reprova. Calca furando a barra do casaco -> topo da calca afinado em `gente34.py`; a regua NAO ve isso, olhar a folha. Joelheira rasgada ao esticar a perna -> peca da perna so desce, nao estica.
Letra das legendas e das placas dos predios so existia na maquina -> agora em `fontes/` com licenca. Kits 25 e 26 usam `FredokaPredios.ttf`; os outros, `Anton-Regular.ttf`: letra trocada muda as placas.
Backup incompleto: `kit25`, `gente25`, `kit26`, `gente26` estavam escondidos do git e as V3.x dependem deles -> agora no GitHub; dizeres de episodio inedito ficam em `v25/textos25.json` (local; sem ele a placa diz AVISO). Teste reprova arquivo do motor fora do GitHub. Backup so vale depois de refazer a biblioteca a partir de um clone limpo.
