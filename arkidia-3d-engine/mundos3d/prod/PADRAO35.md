# PADRAO 3.5 do Mundo do Teo (ler inteiro; e curto). Situacao: o dono aprovou seguir com estes personagens, cameras e cortes; nota do primeiro episodio completo ainda nao dada
Pessoa ou kit terminado em `35` liga este padrao sozinho em `prod.py`. Forma de um episodio: copiar `v35/exemplo35.py`. Instalado por `instalar.sh`; provado por `python3 arkidia-3d-engine/mundos3d/prod/testa35.py` (1 min, tem de dar "PADRAO 3.5 OK").

Direcao permanente (exagero visual, fisica, mundo povoado): `MUNDO_VIVO.md`.

## Etapas com nota humana (minimo 8,5 em cada; nunca pular)
1. Abertura de 8 s em 720p. 2. Ate 50 s. 3. Episodio inteiro em 1080x1920. Se o dono mandar ir direto ao completo: conferir por folhas (primeiros 50 s, depois o resto), sem renderizar etapas. Entregar e parar. So refazer os planos criticados.

## Personagens
Quadrados: cabeca retangular de canto macio, olho grande, cabelo em blocos, mao em bloco, roupa lisa. Nada de fio, dobra, poro ou dedo fino. 

**Episodio novo: usar `TEOHN35` (bloco, ver `ESTILO_BLOCO.md`).** **Identidade do Teo = `TEOH35`** (identidade aprovada pelo dono; vale para vertical e horizontal; nao mudar). Conjunto esportivo turquesa `#00A98F` com faixa branca diagonal, bone para tras inclinado com faixa branca, UMA mecha castanha saindo pela abertura, sobrancelhas desiguais, sorriso de canto, tenis de sola turquesa, oculos de armacao branca fina em TODO episodio.
- **Oculos escuros = `TEOHE35`**: so em ostentacao, humor ou quando ele esta se achando. Piada recorrente do canal: entra num corte (trocar o nome da pessoa entre planos), dura pouco e a realidade derruba a pose; volta o `TEOH35` na reacao. Nunca em cena de emocao: esconde o olhar.
- Rosto de repouso `malandro`; alegre `malandro_riso`; o resto do catalogo funciona igual. `cintura35` e a pose dele.
- Transformado (gigante, pequeno, velho, forte, magro): sempre bone, mecha, faixa e turquesa; mudar so `cresce`, `largo`, `grosso`, `perna`, `idade`. `TEOHR35`: tenis que se abre.
- Turquesa vivo e SO dele: nos secundarios, no cenario e nos objetos usar outra cor. `confere` barra PEDRO35, MAEM35, CAMILA35 e RAFA35 junto do Teo novo (tons proximos, guardados para episodio antigo e teste): usar `PEDROV35` (vermelho), `MAEMV35` (avental vinho), `CAMILAV35` (rosa), `RAFAV35` (azul).
- Restaurar: `TEOHS35` = sem oculos; `TEOG35` = V2 com a mecha grande; `TEO35` = Teo antigo de jaqueta vermelha (episodios ja feitos).
| Idade | Nomes |
|---|---|
| Crianca | LIA35 (marias-chiquinhas), PEDROV35 (franja reta) |
| Jovem | TEOH35, DUDU35 (oculos, polo), CAMILAV35 (coque), BRUNA35 (cabelo longo), NEGO35 (black), RAFAV35 (loiro, alto), JANA35 (rabo, alta) |
| Adulto | MAE35, MAEMV35 (uniforme), FILHO35 (barba, alto), DUDUF35 (careca), TONHO35 (forte, barba) |
| Idoso | SEUZE35, SEUPAULO35 (barriga, oculos), NILDA35 (coque branco, baixinha) |

**Boneco em bloco = nome terminado em `N35`** (`TEOHN35`, `DUDUN35`, `JANAN35`, `MAEMVN35`, `SEUPAULON35`...; pedido do dono em 28/12/2026, episodio novo). `v35/anat35.py`, ligado sozinho pelo nome; os nomes sem N continuam iguais. Mesmo esqueleto e mesmas acoes.
- Cabeca quase cilindrica com ~.64 da largura do tronco, sem nariz nem orelha; olho oval preto pequeno, sobrancelha fina, boca de traco. Tronco, braco e perna em bloco reto; mao e pe sao a ponta do bloco (sem dedos). Tecido fosco com trama fina. Teo segue com turquesa, faixa, bone para tras, oculos brancos e mecha curta.
- Animacao: pose larga e clara, troca rapida, `mundo_vivo/vida.py` por cima; pes retos (giro ate ~4 graus parado). Mao segura por encostar o bloco no objeto. So a linguagem de formas: nunca personagem, roupa ou cena de outro canal.
Pessoa nova: uma linha em `ELENCO_Q` (`v35/quadrado35.py`) e `guarda35.sh`. Parentesco: mesma pele, iris e familia de cabelo; muda perna, largo, barba, idade.

## Metas do proximo episodio (ordem do dono; aplicar juntas na abertura de 8 s, sem teste isolado)
Prontas em codigo e conferidas em numeros; **a aparencia ainda nao foi vista**. Depois da nota, trocar aqui "meta" por "aprovado" ou voltar atras.
0. **Validar o Teo novo em movimento** (so foi visto parado): expressoes extremas, mao no rosto e no bone, abraco, corrida, queda e pelo menos uma deformacao do corpo. Olhar: bone, mecha e gola atravessando ombro ou mao de alguem, oculos no abraco e na queda, faixa nas dobras, sola do `TEOHR35` aberta.
1. Cabelo em mechas nos secundarios: usar o nome com X (`BRUNA35` -> `BRUNAX35`). O Teo ja tem a mecha dele. Mesmo corte e cor; contorno muda ate 1,1 cm. So a abertura: se reprovar, volta o nome sem X. NEGO35, CAMILA35 e NILDA35 quase nao mudam.
2. Fundo: `lente(plano)` em todo plano. 3. Luz: `**luz35("tenso", rosto, az=, lado=)`; climas casa, alegre, tenso, triste, noite, por_do_sol, magico; `reage=[[t, forca]]` no acontecimento.
4. Corpo: `corpo=natural([...ps...])` (preparo e assentar) e `reage(t, "susto"|"noticia"|"alivio"|"orgulho", base, lado)`. Quem ve um acontecimento reage.
5. Acao e transformacao: `corrida`, `golpe`, `transforma` com os mesmos tempos de `cresce`. 6. Quadro 0: `gancho(...)` com o impossivel inteiro na tela e ja se mexendo.
Tudo em `from cinema35 import *` e `from camera35 import *`. Ajuste de numero nesses dois arquivos e permitido durante a abertura; o resto de `v*` nao. Identidade dos personagens nao muda.

## Atuacao
Acoes de corpo (`corpo=`), em `v35/acoes35.py` e `presets35.py`: arremessa, recebe_tropeca, agacha_pega, tropeca_cai_levanta, sai_do_portal, abraca_erguendo, agarra_por_tras, agarrado_na_mesa. Gestos `faz`: conversa35 cobra35 cintura35 cruzados35 recuo35 gelou35 olha_pe35 encolhe35 mostra_mao35 cansado35 disfarca35. Rostos: `catalogo.json`.
Toda acao tem preparo, golpe e reacao. Ninguem parado nem andando a toa. `ps(t, torso, cab, E, D, q, gira, pE, pD)` escreve uma pose em uma linha; `FRENTE`, `SENTADO`, `balanca` (onibus), `mexe` + `MAO_CONCHA` (panela), `vapor`, `lagrima` (vai em `segura`). Contato: `toca` comeca 0,1 s antes de encostar. Abraco com um braco na frente e outro no ombro. Abraco de frente: `abraco_neto(t, livre=True)`, os dois afastados uns .3 de lado e camera atras do mais baixo: as cabecas nao se atravessam e o rosto aparece. Quem vira o corpo no lugar levanta o pe (pulinho ou passo), senao arrasta. `corpo` declara `quadril` e `gira` em todas as chaves, senao o pe escorrega.

## Direcao: `from presets35 import *`
**Camera dirigida: padrao do episodio inteiro (aprovada pelo dono). Ler `prod/CAMERA35.md` antes de escrever os planos.** A tabela abaixo e a reserva antiga.

| Intencao | Camera |
|---|---|
| Fato impossivel, caos crescendo | cam_puxado |
| Algo sobe ou cai | cam_de_cima |
| Reacao que descobre alguem | cam_close (alvo em caminho) |
| Personagem dominante | cam_gigante |
| Contato entre dois | cam_dupla |
| Mostrar que o mundo todo e assim | cam_mundo |
| Piada e reacao dos dois | cam_par |

Conferir em toda folha: rosto de quem sente aparece (nada de costas), os dois cabem na largura (.56 da `vista`), quem filma fica de lado com so a mao e o celular em quadro, luz de tela perto do rosto ate 1.5.
Cada corte nasce de um acontecimento, em geral 1 a 4 s. Escolher pela intencao, nunca para cumprir numero. `impacto` so em batida real. Lentes 24, 35, 50, 70.
Luz: luz_quente, luz_rosto, luz_portal + `escurece35` (exige `calma35=1.0`). A luz do acontecimento bate no rosto e o ambiente muda quando ele acaba.
Coisas que reagem: suga, solta, desliza, bandeiras, portal, engolido_cuspido, bolo_na_cabeca, voo, quica, quebra. Sala em varios cortes: escrever `move` em tempo do filme e usar `corta(M, inicio)`.
Cenarios: `sala35` (casa brasileira), `tardinha` (rua), `onibus35`, `mercado35`, `cozinha35`, mais os do catalogo.
- Onibus: bancos virados para +z em z -3.9, -2.75, -1.6, -.45 e x +-.87; corredor x 0; janela x +-1.36; `casa_passa35_0..3` passando la fora.
- Mercado: caixa em x .5 a 2.4, z -.95 (quem trabalha fica em [1.45, -1.45]); `lata35_0..2` empilhada cai com `solta`.
- Cozinha: fogao (panela em [-.62, .915, .86]) e pia (x .28 a .92, z .86, tampo .89) ficam NA FRENTE; quem cozinha em z .3 olhando para a camera; mesa [1.05, -1.0], tampo .775.
- Objetos (`coisas35`): panela35 tampa35 concha35 feijao35 prato_sujo35 prato_limpo35 pano35 bucha35 espuma35 bolha35 caneca35 garrafa35 caixa24h35 cartao35 mega35 dinheiro35 grafico35 cel_grava35 cel_fotos35 cel_videos35 cel_selfie35 foto35_0..5 foto_nos35 pulseira35 antena35 tela_tv35.
 Sempre algo na frente, no meio e no fundo.

## Gancho, som e legenda
Quadro 0: o impossivel ja acontecendo, entendido sem som. Acontecimento cai na palavra que ele ilustra. Humor na acao. Voz oficial, -15 LUFS. `som.choro35 = [vira, para, acaba]` afina a trilha propria. Sons proprios: portal_abre, portal_ronco, portal_fecha, bolo_cai, chinelada, panela35, louca35, bipe35, clique35, some35, motor_bus. Trilha para emocao: `carinho35 = [duracao, vazio_ini, vazio_fim]` (o vazio e a pausa da despedida). Legenda fora do rosto e da acao.

## Antes de entregar
`P cenas EP` (ou `P mede EP planos 7,12`) mede pe (limite 2,6 cm) e tranco. Olhar: objeto grande atravessando cabeca, mao dentro de roupa, rosto coberto, abraco que parece beijo. Dizer o que nao foi visto em movimento nem ouvido.
Mudou modelo? `guarda35.sh`, `testa35.py`; `testa35.py aprova` so depois do sim do dono.
Texto pequeno em objeto (tela, cartaz): a fonte fecha o miolo do 1, 4 e 8; usar outros numeros e olhar em tamanho real. Mudou so um objeto: `P render EP mesmo-elenco` aproveita o resto do cache.
