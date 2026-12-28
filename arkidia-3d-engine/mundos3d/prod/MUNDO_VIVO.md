# MUNDO VIVO: direcao permanente do Mundo do Teo (direcao aprovada pelo dono em 28/12/2026). Vale para todo episodio novo, do primeiro ao ultimo segundo
Nao muda personagem, rig, voz, legenda nem motor. Ajudantes: `mundo_vivo/vivo.py`; lugares e moveis: `mundo_vivo/kit_vivo.py`; faixa do Teo presa ao pano: copiar `mundo_vivo/gente_ep.py` para `EP/`. Prova: `python3 prod/mundo_vivo/vivo.py`.

## As regras
1. **Impossivel no primeiro segundo**, ja acontecendo. A regra do mundo e provada em situacoes DIFERENTES (abertura aprovada: 11 planos e 3 desastres em 8,5 s, em 3 lugares).
2. **Fisica, sempre nesta ordem**: cai em tamanho real -> encosta (contato visivel) -> cresce ancorado no ponto de contato -> consequencia -> reacao. Nunca crescer no ar, nunca salto de escala, nunca objeto sumindo.
3. **Consequencia em cadeia**: o objeto empurra movel, o movel derruba outro, gente desvia, coisa pequena voa. A borda do objeto e que empurra (calcular pela distancia, nao por tempo).
4. **Cenario povoado**: 2 a 4 secundarios por plano aberto, cada um com reacao, rosto e instante proprios.
5. **Camera pela acao**: rente ao chao = escala; de cima = estrago; de baixo para cima = quem olha para o objeto; na frente de quem corre; por cima do ombro; close na piada. Nunca dois enquadramentos iguais seguidos.
6. **Rosto muda dentro do plano** (2 ou 3 por pessoa) e nunca duas pessoas com o mesmo rosto. Numa corrida: um com medo, um rindo, um bravo.
7. Densidade: um acontecimento novo por plano; 0,7 a 1,4 s por plano na acao. Fala repetida do que ja se viu = mostrar OUTRO angulo ou a consequencia, nunca repetir.
8. Sem caminhada, gesto repetido ou plano sem informacao nova.

## Armadilhas ja pagas
- **Quadro em pe mostra pouco dos lados**: largura visivel = vista x 0,56. Duas pessoas a 1 m do centro pedem `vista` 4 ou mais, ou camera de lado (az 30 a 40).
- **Objeto redondo parece flutuar**: quase sempre a malha esta do avesso (o chao aparece por dentro). Virar a malha; usar `apoia()` e `rola()`; nada de quique em coisa pesada.
- `sombra=True` em peca grande ou clara faz mancha preta: usar `sombra=False`, a luz do lugar ja faz a sombra.
- Face colada na outra (pano dos dois lados) some na exportacao: dar pontos proprios ao avesso.
- Camera atras de objeto gigante entra nele: conferir `vista` contra o raio.
- `toca` e olhar so com quem esta no plano (`ve_fora`). Soltar a mao de `toca` 0,2 s antes de mudar o braco.
- Pessoa e carrinho virados para o mesmo lado: mao E do lado x+ do carrinho.
- Lentes: so 24, 35, 50, 70.
