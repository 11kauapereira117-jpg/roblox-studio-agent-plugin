# WORLDS 3D V3.4 (candidata): corpo, direcao e regua de qualidade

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

**Ordem de trabalho.** 1) `direcao34.py EP.json` sem ERRO. 2) `folha.sh` a 90x160 com `--medir 1` e 1 quadro a cada 3; `regressao34.py contato` (80 quadros: 10 a 20 s). 3) render. 4) `regressao34.py video`. 5) olhar a folha: a regua NAO ve roupa furando, mao tampando rosto nem piada ruim.

**Cuidados.** Perna longa: `E[NOME]["perna"]` na malha e a MESMA `perna` na cena (`H()` ignora chave extra); diferente = pessoa flutuando. Quem fala usa `cam("tres_quartos")`; `SEGUE` ignora `alvo2`. `BAIXO_PRA_CIMA` sobe ate o ceu em plano curto.

**Ainda nao faz.** Dedos separados, pano com balanco, calca furando a borda da joelheira em close.
