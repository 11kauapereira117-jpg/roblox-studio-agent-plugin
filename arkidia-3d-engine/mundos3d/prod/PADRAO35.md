# PADRAO 3.5 do Mundo do Teo (ler inteiro; e curto). Situacao: personagens e direcao CANDIDATOS ate o dono dar 8,5 ou mais
Pessoa ou kit terminado em `35` liga este padrao sozinho em `prod.py`. Forma de um episodio: copiar `v35/exemplo35.py`. Instalado por `instalar.sh`; provado por `python3 arkidia-3d-engine/mundos3d/prod/testa35.py` (1 min, tem de dar "PADRAO 3.5 OK").

## Etapas com nota humana (minimo 8,5 em cada; nunca pular)
1. Abertura de 8 s em 720p. 2. Ate 50 s. 3. Episodio inteiro em 1080x1920. Entregar e parar. So refazer os planos criticados.

## Personagens
Quadrados: cabeca retangular de canto macio, olho grande, cabelo em blocos, mao em bloco, roupa lisa. Nada de fio, dobra, poro ou dedo fino. O Teo nao muda: jaqueta vermelha, camisa clara, jeans, tenis branco, franja para o lado.
| Idade | Nomes |
|---|---|
| Crianca | LIA35 (marias-chiquinhas), PEDRO35 (franja reta) |
| Jovem | TEO35, DUDU35 (oculos, polo), CAMILA35 (coque), BRUNA35 (cabelo longo), NEGO35 (black), RAFA35 (loiro, alto), JANA35 (rabo, alta) |
| Adulto | MAE35, MAEM35 (uniforme), FILHO35 (barba, alto), DUDUF35 (careca), TONHO35 (forte, barba) |
| Idoso | SEUZE35, SEUPAULO35 (barriga, oculos), NILDA35 (coque branco, baixinha) |

Pessoa nova: uma linha em `ELENCO_Q` (`v35/quadrado35.py`) e `guarda35.sh`. Parentesco: mesma pele, iris e familia de cabelo; muda perna, largo, barba, idade.

## Atuacao
Acoes de corpo (`corpo=`), em `v35/acoes35.py` e `presets35.py`: arremessa, recebe_tropeca, agacha_pega, tropeca_cai_levanta, sai_do_portal, abraca_erguendo, agarra_por_tras, agarrado_na_mesa. Gestos `faz`: conversa35 cobra35 cintura35 cruzados35 recuo35 gelou35 olha_pe35 encolhe35 mostra_mao35 cansado35 disfarca35. Rostos: `catalogo.json`.
Toda acao tem preparo, golpe e reacao. Ninguem parado nem andando a toa. Contato: `toca` comeca 0,1 s antes de encostar. Abraco com um braco na frente e outro no ombro. `corpo` declara `quadril` e `gira` em todas as chaves, senao o pe escorrega.

## Direcao: `from presets35 import *`
| Intencao | Camera |
|---|---|
| Fato impossivel, caos crescendo | cam_puxado |
| Algo sobe ou cai | cam_de_cima |
| Reacao que descobre alguem | cam_close (alvo em caminho) |
| Personagem dominante | cam_gigante |
| Contato entre dois | cam_dupla |
| Mostrar que o mundo todo e assim | cam_mundo |
| Piada e reacao dos dois | cam_par |

Cada corte nasce de um acontecimento, em geral 1 a 4 s. Escolher pela intencao, nunca para cumprir numero. `impacto` so em batida real. Lentes 24, 35, 50, 70.
Luz: luz_quente, luz_rosto, luz_portal + `escurece35` (exige `calma35=1.0`). A luz do acontecimento bate no rosto e o ambiente muda quando ele acaba.
Coisas que reagem: suga, solta, desliza, bandeiras, portal, engolido_cuspido, bolo_na_cabeca, voo, quica, quebra. Sala em varios cortes: escrever `move` em tempo do filme e usar `corta(M, inicio)`.
Cenarios: `sala35` (casa brasileira), `tardinha` (rua), mais os do catalogo. Sempre algo na frente, no meio e no fundo.

## Gancho, som e legenda
Quadro 0: o impossivel ja acontecendo, entendido sem som. Acontecimento cai na palavra que ele ilustra. Humor na acao. Voz oficial, -15 LUFS. `som.choro35 = [vira, para, acaba]` afina a trilha propria. Sons proprios: portal_abre, portal_ronco, portal_fecha, bolo_cai, chinelada. Legenda fora do rosto e da acao.

## Antes de entregar
`P cenas EP` mede pe (limite 2,6 cm) e tranco. Olhar: objeto grande atravessando cabeca, mao dentro de roupa, rosto coberto, abraco que parece beijo. Dizer o que nao foi visto em movimento nem ouvido.
Mudou modelo? `guarda35.sh`, `testa35.py`; `testa35.py aprova` so depois do sim do dono.
