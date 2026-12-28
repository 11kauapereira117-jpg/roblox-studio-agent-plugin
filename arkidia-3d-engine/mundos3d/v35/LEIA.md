# V3.5 (CANDIDATA: so vale depois da aprovacao do dono)
A V3.4 continua intacta e e o reserva estavel. A V3.5 e uma camada por cima: `monta.sh` monta a V3.4 e `corpo35.py` encaixa as trocas (para se algo nao bater).

| Arquivo | O que faz |
|---|---|
| `gente35.py` | elenco novo: TEO35, TEOR35 (tenis que abre), FILHO35, MAE35, MAEM35 (uniforme), CAMILA35, DUDU35, BRUNA35, NEGO35, SEUZE35. Cabelo em mechas, dedos, roupa com espessura |
| `materiais35.py` | pano, jeans, couro, borracha, cabelo, pele e rosto (iris, palpebra) |
| `ator35.gd`, `vars35.gd` | dedos, cabelo e barra soltos, crescimento continuo, pose por chaves, andar com antecipacao, giro com peso, quadril sem degrau |
| `acoes35.py` | acoes prontas: `arremessa`, `recebe_tropeca`, `agacha_pega`, `tropeca_cai_levanta`; fisica: `voo`, `quica`, `quebra` |
| `cena35.gd` | chaves novas do plano (abaixo) |
| `kit35.py` | sala brasileira `sala35`, vaso inteiro e em cacos, mesinha, bola |
| `testes35.py` | os 4 testes e os equivalentes na V3.4 |
| `mede35.py` | escorregao do pe e trancos, quadro a quadro |
| `render35.py` | igual ao da V3.4, com preto mais fundo e cor contida |

Por pessoa: `corpo` (chaves de corpo inteiro), `cresce` {perna, braco, pe, mao, tronco, largura, cabeca, tudo: [[t, v]]}, `rasga` {E: t, D: t} (so TEOR35), `maos` [[t, esquerda, direita, dur]].
Por plano: `luzes35` [{em, cor, forca, alcance, pisca, sombra}], `calma35` 0 a 1 (menos preenchimento), camera com caminho `alvo: [[t, x, y, z]]`, `mede`.
Gestos novos: conversa35 cobra35 cintura35 cruzados35 recuo35 gelou35 olha_pe35 encolhe35 mostra_mao35 cansado35 disfarca35. Lentes: so 24, 35, 50, 70.

Cuidados: `corpo` usa o personagem parado (`em` fixo); quem anda e o quadril. Rosto virado mais de 160 graus do alvo nao tenta olhar. Sempre rodar `mede35.py`: foto parada nao mostra tranco.

## Ajustes depois da nota 8,1
- Cabelo do Teo em mechas penteadas para um lado e com menos balanco; `DUDUF35` (adulto com entradas).
- Sala interna mais quente e colorida (`SALA35` em `corpo35.py`, `calma35` em `cena35.gd`).
- Kit `festa` em `kit35.py`: mesa35, bolo35, massa35, naco35_0..5, creme35, balao35_0..3, num1_35, num8_35, varal35, garrafa35, coxinha35, chinelo35, portal35, espiral35, aro35, faisca35.
- Acoes em `acoes35.py`: `sai_do_portal(t, bate)` e `abraca_erguendo(t, sobe)` (devolve os dois corpos).
- `som35.py`: fecha igual ao `fecha30.py`, com sons e trilha proprios (portal_abre, portal_ronco, portal_fecha, bolo_cai, chinelada, choro35).
- Toda chave de `move` deve ter 8 numeros quando o mesmo plano mistura objetos com e sem escala.
- Portal com material proprio (`PORT` em `materiais35.py`: `m22_portal` fundo, `m22_halo` fios e brilho); pecas `portal35` e `espiral35` (`aro35` saiu).
- `barba=0..1` em `T35` pinta a barba no rosto e no maxilar. `FILHO35` mais alto, largo e com barba curta.
- `som35.py`: tempos da trilha em `CHORO35=vira,para,acaba` (segundos).

## Estilo quadrado e presets
`quadrado35.py` da forma de bloco a todo o elenco sobre o mesmo esqueleto (`REAL35=1` devolve o estilo de fios e dobras); `presets35.py` tem cameras, luzes e interacoes; `exemplo35.py` e a cena de teste. Uso em producao: `prod/PADRAO35.md`.

Direcao de cena, portal que mexe na sala e recursos da previa de 8 s: ver `DIRECAO.md` (candidata).
