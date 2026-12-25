# WORLDS 3D V2.0: varios mundos no mesmo video, direcao sonora e atuacao com contato

Camada por cima da V1.8 (que continua igual). Um video novo = 1 arquivo de cenas. Formato basico em `v17/LEIA.md` e `v18/LEIA.md`; aqui so o que entrou.

| Peca | Arquivo |
|---|---|
| Elenco novo: MAE, GERALDO, LATA, PROFESSOR, SENHOR, PICOLE, SORVETE, VOVOGELO e os agasalhados `_F` | `gente20.py` |
| Cenarios casa, aula, mercado, lixo, gelo (cidade congelada), mesa (cozinha gigante) e pecas soltas | `kit20.py -- PASTA QUAL` (gera `QUAL20.glb` e `QUAL20_mapa.json`: letreiros, lampadas, etiquetas) |
| Gigante com o labio redondo fechado | `gigante20.py -- PASTA` |
| Carimbos de data (8) e folha de 16 etiquetas coloridas | `arte20.py PASTA` |
| Materiais: neve, gelo que guarda luz, picole, filme plastico, quadro de giz, tampo de mesa, ceu do congelador, etiqueta | `projeto/materiais20.gd` |
| Mundos com luz, reflexo, neblina e lampadas proprios (`MUNDOS`) | `projeto/palco20.gd` |
| Diretor | `projeto/cena20.gd` |
| Gestos novos: pendurado, empurra, segura_frente, mostra, cochicha, pensa, nada_nos, dedo_nao, mao_boca, mao_peito, sentado_chao; boca guiada pelo volume da narracao | `ator20.py` (muda so a copia do projeto) |
| Direcao sonora V2.0 | `som20.py` |
| Fechamento e conferencia | `fecha20.py` |

## Novo no plano
- `mundo`: geladeira, casa, aula, mercado, lixo, gelo, mesa. `mais` / `menos`: poe e tira conjuntos do cenario. `textos` [[texto,x,y,z,ang,tamanho,cor]].
- `move` {nome: {peca, chaves [[t,x,y,z,giro,inclina,rola,escala?]], esc, sombra}}: objeto que anda. Alguem dentro dele: `preso: {em: nome, de: [x,y,z]}`.
- Por pessoa: `toca` [[t0,t1,"D"|"E", ponto]] (a mao vai ate o ponto), `segura` [[peca, osso, [x,y,z], [giro,inclina,rola], tamanho, de, ate]], `livre` [[t,x,y,z,giro,inclina,rola]] (corpo solto: cair, deitar, saltar), `pendura` {em: ponto, t} (as maos ficam exatamente no ponto e o corpo balanca).
- `ponto` = [x,y,z] ou {quem, osso, de, onda: [ax, ay, vezes por segundo]}.
- Etiqueta colorida em qualquer lugar: peca `etq0` a `etq15`. `data` aceita 0 a 7.
- `gigante.base`: vira o corpo inteiro (180 = atras da mesa). `mao.leva` aceita lista.
- `fx`: neve, estouro (pedacos que pulam), bafo, teia.
- `voz` (raiz): volume da narracao em 30 por segundo; so as caras `fala_*` usam.

## Som
`som20.automatica` le os planos e ja poe ambiente de cada mundo, passos no ritmo de quem corre, carimbo, pedacos, agarrao e deslocamento da mao gigante. O arquivo de cenas so escreve os acentos: `som: {musica [[ini,fim,faixa,vol,entrada?,saida?]], sons, silencio [[ini,fim,k]], sem [[ini,fim]]}`. Musica e efeitos cedem a voz; `fecha20` imprime o nivel de cada pista durante a fala.

## Passos
1. `kit20.py`, `gente20.py`, `arte20.py` para uma pasta LIB (so quando mudarem) e `v13/junta_atores.py`.
2. `folha.sh LIB SAIDA 360x640 projeto/cena20.gd "--cenas X.json" 0,30,60` (quadros soltos).
3. `render20.sh LIB X.json BLOCOS 270x480`: rascunho do video inteiro, para ver movimento. Depois 1080x1920. Rodar de novo refaz so o que falta.
4. `fecha20.py X.json BLOCOS Anton.ttf SAIDA.mp4 NARRACAO`.

## Cuidados aprendidos
- Nunca abrir mais de 4 desenhos ao mesmo tempo: a maquina reinicia.
- Letreiro usa tamanho por ponto (cerca de .006), nao metros.
- Close de duas pessoas de frente uma para a outra: camera a uns 38 graus de quem fala; a 60 o cabelo do outro cobre.
- Forro, ceu e fundo da cozinha nao fazem sombra (`palco20.iniciar`).
- Legenda fica a 79% da altura: close de rosto (inclusive do gigante) tem de deixar boca e olhos acima de 70%. Conferir no rascunho ja com legenda (`fecha20.py` aceita o rascunho 270x480).
