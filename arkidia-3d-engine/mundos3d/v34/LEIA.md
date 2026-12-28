# WORLDS 3D V3.4: BASE DE PRODUCAO DO MUNDO DO TEO (aprovada pelo usuario em 27/12/2026)

Camada fina por cima da V3.3, que continua intacta e reabre sozinha (`v33/`). Vale o `v33/PADRAO.md`. Episodio novo usa: `v34/gente34.py`, `v34/monta.sh`, `v34/folha.sh`, `v34/render34.py`; fechar com `v30/fecha30.py`.

| Pedido | O que existe | Onde |
|---|---|---|
| Peso e equilibrio | andar de joelhos (joelho preso no chao, quadril passa por cima), levantar e cair com o peito respondendo | pessoa com `perna`, `fase`, `modo: "anda"` ou `"levanta"` + `lev` |
| Contato | mede pe, joelho, mao que toca, mao dentro do corpo, duas pessoas no mesmo lugar | `--medir 1` + `regressao34.py contato` |
| Menos mecanico | braco e tronco nunca congelam, olhar da pulinhos (`vida`, 0 desliga); reacao em ordem olho, rosto, corpo, diferente por pessoa | `reacao()`, `reagem()` |
| Cameras | 11 enquadramentos com nome | `cam("de_cima", alvo)` |
| Figurantes | passeia, conversa, ouve, celular, cafe, mala, espera, curioso | `figurante("conversa", q, x, z, giro, n)` |
| Efeito discreto | linha de limite com 2 ou 3 fios finos e etiqueta; 1 efeito visual por plano | `limite: {y, z, rotulos, texto, quem}` |
| Roupa e calcado | bota34, cano34, social34, chinelo34, meia34, colete34, avental34, listra34, joelheira, carteiro | lista `x` em `E` |
| Gancho | `regra: {diz, prova}` no topo do arquivo; sem a prova no quadro 0 o episodio reprova | `python3 direcao34.py EP.json` |

## O que foi aprovado e fica (nao redesenhar)
| Parte | Onde mora |
|---|---|
| Personagens quadrados | `gente34.py` (usa `v33/gente33.py`) |
| Iluminacao | mundos e `ambiente: {luz, ambiente, fill, contra, cor, ceu, desfoque}`; desfoque .45 |
| Cenarios | `biblioteca.sh LIB [NOMES]`: refaz os 12 cenarios e conjuntos de objetos + elenco em 10 s |
| Cameras, ritmo | `cam()`; 7 planos em 8 s, corte de .75 a 1,5 s; modelo pronto em `modelo34.json` (sem narracao) |
| Legendas | branca, palavra em menta `76E6BC`, contorno `111111`, letra `fontes/FredokaForte.ttf`, tamanho 92, margem 330 |
| Movimentos | `corpo34.py` |

## Escada de melhoria: UM degrau por episodio, dentro da producao, nunca refazendo o motor
Medir com `padrao.py uso` e anotar na memoria. Melhorou e foi aprovado: fica. Piorou: volta.
| Frente | Hoje | Proximo degrau |
|---|---|---|
| Primeiro segundo | regra visivel no quadro 0 | fato impossivel em grande escala ja em movimento e alguem reagindo antes de .5 s |
| Contato fisico | mao em objeto 0,033 (minimo da Geladeira 0,075) | 2 ou mais acoes de pegar, empurrar ou entregar por minuto, com `toca` medido |
| Expressao | troca de rosto 0,6 | reacao em cadeia em toda revelacao (`reagem`) |
| Corpo | contato medido, bracos vivos | antecipacao e recuo em toda acao forte; pano com balanco so se couber no tempo |
| Cameras | 5 movimentos em 8 s | 8 ou mais por episodio; luz propria em cada mundo |

**Ordem de trabalho.** 1) `direcao34.py EP.json` sem ERRO. 2) `folha.sh` a 90x160 com `--medir 1` e 1 quadro a cada 3; `regressao34.py contato` (80 quadros: 10 a 20 s). 3) render. 4) `regressao34.py video`. 5) olhar a folha: a regua NAO ve roupa furando, mao tampando rosto nem piada ruim.

**Cuidados.** Perna longa: `E[NOME]["perna"]` na malha e a MESMA `perna` na cena (`H()` ignora chave extra); diferente = pessoa flutuando. Quem fala usa `cam("tres_quartos")`; `SEGUE` ignora `alvo2`. `BAIXO_PRA_CIMA` sobe ate o ceu em plano curto.

**Ainda nao faz.** Dedos separados, pano com balanco, calca furando a borda da joelheira em close.
