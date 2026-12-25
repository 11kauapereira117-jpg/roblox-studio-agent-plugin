# Motor longo V2.1 (ARKIDIA_YOUTUBE_LONG, experimental)

Continua a V2 (`../longo2`, intocada) no episodio do tamanho das coisas. Usa de la: atuacao, camera, som, fecha, moveis, assar, luz.

- `contato.py`: `marca` acha onde os corpos encostam e amassa pele e roupa dos dois lados; `encosta` leva um corpo ate o contato com a profundidade pedida; `gruda` prende a mao numa superficie que se mexe; `zoom` e o gesto do poder. Reprova contato fundo demais sem desenhar.
- `cao.py` + `projeto/bicho.gd`: cachorro articulado (anda, trota, galopa, senta, orelha e rabo soltos, expressoes); canal `esc` muda o tamanho sem mudar as proporcoes.
- `projeto/boneco.gd`: elenco por ficha (cabelo, roupa, acessorio, medidas).
- `cenas/contato.py`: teste curto de contato. `monta.sh CENA.json AMBIENTE SAIDA [processos] [quadros por bloco]`.

Armadilhas ja vistas: camera fora do quarto da imagem branca (passar sempre a lista CENARIO para `conferir_foco`); depois de `anda` zerar pdw e pew.

Falta: cenarios novos, objetos do episodio, direcao sincronizada com a narracao.
