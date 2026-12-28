# ESTILO EM BLOCO (aprovado pelo dono em 28/12/2026). Vale para todo episodio novo do Mundo do Teo
Referencia de linguagem: criador Gelo. Nunca usar personagem, roupa, historia, frase ou cena dele.

## Bonecos
- Todo o elenco com nome em `N35`: `TEOHN35`, `DUDUN35`, `MAEMVN35`, `SEUPAULON35`... (qualquer nome de `PADRAO35.md` com N antes do 35; os com X tambem viram N). Nunca misturar bloco e antigo no mesmo episodio.
- Nao copiar `mundo_vivo/gente_ep.py` para `EP/`: ele passa na frente e desliga o bloco. A faixa presa ao pano ja vem no `v35/anat35.py`.
- `"pele": "fosca"` no ep.json.

## Ritmo e atuacao (medido: referencia de 121 s x nosso episodio aprovado de 78 s; corte achado por mudanca de imagem, aproximado)
- Cortes por minuto: referencia 48, nosso 57. Plano do meio: 1,07 s e 1,00 s. Primeiros 10 s: 7 e 10 cortes. Ou seja: ja estamos rapidos; NAO acelerar mais. A referencia segura mais a emocao (1 em cada 10 planos passa de 2 s).
- Pose larga que se le de longe, troca rapida de uma para outra e segura; `vida()` por cima. Braco longe do tronco. Ate 2 ou 3 pessoas grandes no quadro.
- Mesma acao com a reacao de cada um diferente: um ri, um se assusta, um finge que nada houve. Objeto absurdo tratado como normal.
- Rosto: olho, sobrancelha e boca simples mudam 2 ou 3 vezes no plano; o corpo inteiro reage junto.

## Mao em bloco (nao tem dedos): o objeto fica NA FRENTE ou EM CIMA dela
- `toca` mirando o centro do objeto esconde o objeto dentro da mao. Recuar a mao do lado contrario da camera e abaixar. Valores que funcionaram, com a camera de frente: celular z -.14; moeda `de=[-.02, -.14, -.07]`; coxinha com duas maos `de=[+-.10, -.13, -.08]`.
- Mao subindo perto do rosto: passar pelo lado, nunca na frente dos olhos.

## Conferencia antes de desenhar tudo
Automatico: `P confere EP` (0 erros) e `bash prod/confere_lib.sh` (cenario trocado).
No olho, em uma folha com um quadro por plano (a maquina NAO acha isto):
1. objeto da piada visivel, nao dentro da mao; 2. mao fora do rosto e nunca mais larga que o antebraco; 3. roupa sem furo na barra, na axila e no joelho dobrado; 4. cenario e o esperado e nao muda no meio do plano; 5. camera fora de parede e balcao; 6. pe no chao.
Depois de desenhar: folha com um quadro por segundo do `final.mp4`, abertura de 8 s mais de perto.

## Armadilha cara
Os arquivos de `EP/lib` sao ATALHOS para a biblioteca comum. Copiar cenario por cima com `cp` estraga a biblioteca de todos. Para cenario proprio: `cp --remove-destination ARQUIVO EP/lib/`. Copiar episodio: levar tambem os cenarios proprios dele.
