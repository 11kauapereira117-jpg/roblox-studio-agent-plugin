# WORLDS 3D V1.6 (EXPERIMENTAL): luz, materiais, impacto e som
Camada por cima da V1.5 aprovada; nenhum arquivo antigo mudou e cena antiga continua igual. Personagens e juntas sao os mesmos.
1. Projeto: `bash v16/monta.sh PASTA CENA.gd`; a cena comeca com `extends "res://palco16.gd"`. Exemplos que rodam: `projeto/prova16.gd` (empurra, salta, objeto gigante cai) e `projeto/amostra16.gd` (materiais, puxa, levanta, cai).
2. Ordem no plano: `limpar()` > `universo()` > `cinema(1.0)` > objetos e atores > camera > `fechar(t)`. `agora16 = t` no comeco (segundo do video).
3. Material: `molde(nome, malha, "m16_metal:C9CED4")` ou o nome direto na peca. Tipos: metal, ferro (enferrujado), ceramica, madeira, cabelo, vidro, plastico, borracha, pedra, comida, pano, agua, gota. O reflexo segue `REFLEXO` de cada universo.
4. `assenta(objeto)` em tudo que toca o chao (sombra de contato; some quando a peca sobe).
5. Fisica, peso de 0 (xicara) a 1 (gigante), t0 = instante do contato: `queda16`, `arrasta16`, `vibra16` (vizinhos), `treme16` (camera), `impacto16` (po, agua, metal ou liso), `gotas16`.
6. Corpo, depois de `x.viver(s)`: `corpo16(x, s, t0, acao, peso, dur, {maos})`, acao = empurra, puxa, salta, cai, leva_golpe, levanta. A preparacao vai de 0,16 s (leve) a 0,44 s (pesado). Aviso `MAO LONGE` no log = objeto fora do alcance do braco (ate ~0,10 a imagem ainda encosta; acima disso, aproximar a peca).
7. Som: render com `--batidas B.json`, depois `python3 v16/direcao16.py NARRACAO PALAVRAS PISTAS SAIDA --batidas B*.json` e `som12.py` com a SAIDA. Musica desce na tensao, cala antes da revelacao, respira na piada e abre buraco no impacto. A voz nunca muda; `pedir_pausa` lista onde uma pausa maior ajudaria, para o usuario decidir. Para mandar a mao: `--momentos`.
