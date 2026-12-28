# MUNDO VIVO: direcao permanente do Mundo do Teo (direcao aprovada pelo dono em 28/12/2026). Vale para todo episodio novo, do primeiro ao ultimo segundo
Nao muda personagem, rig, voz, legenda nem motor. Ajudantes: `mundo_vivo/vivo.py`; lugares e moveis: `mundo_vivo/kit_vivo.py`; faixa do Teo presa ao pano: ja vem nos bonecos `N35` (so com nomes antigos: copiar `mundo_vivo/gente_ep.py` para `EP/`). Prova: `python3 prod/mundo_vivo/vivo.py`.

## As regras
1. **Impossivel no primeiro segundo**, ja acontecendo. A regra aparece rapido, dentro do problema do protagonista, e nunca vira lista de demonstracoes (`HISTORIA.md` manda). Lugares variados sim, sempre ligados por causa (abertura aprovada: 11 planos e 3 desastres em 8,5 s, em 3 lugares).
2. **Fisica, sempre nesta ordem**: cai em tamanho real -> encosta (contato visivel) -> cresce ancorado no ponto de contato -> consequencia -> reacao. Nunca crescer no ar, nunca salto de escala, nunca objeto sumindo.
3. **Consequencia em cadeia**: o objeto empurra movel, o movel derruba outro, gente desvia, coisa pequena voa. A borda do objeto e que empurra (calcular pela distancia, nao por tempo).
4. **Cenario povoado**: 2 a 4 secundarios por plano aberto, cada um com reacao, rosto e instante proprios.
5. **Camera pela acao**: rente ao chao = escala; de cima = estrago; de baixo para cima = quem olha para o objeto; na frente de quem corre; por cima do ombro; close na piada. Nunca dois enquadramentos iguais seguidos.
6. **Rosto muda dentro do plano** (2 ou 3 por pessoa) e nunca duas pessoas com o mesmo rosto. Numa corrida: um com medo, um rindo, um bravo.
7. Densidade: um acontecimento novo por plano; 0,7 a 1,4 s por plano na acao. Fala repetida do que ja se viu = mostrar OUTRO angulo ou a consequencia, nunca repetir.
8. Sem caminhada, gesto repetido ou plano sem informacao nova.
9. **Escalada**: cada crescimento novo traz uma consequencia que ainda nao apareceu, maior que a anterior. O que ja foi provado (cai, cresce, encolhe) nao se mostra de novo do mesmo jeito: a narracao repete, a imagem avanca.
10. **Peso**: coisa enorme cresce aos trancos (`arrancos`), racha o chao (`racha`), faz tremer o que esta perto (`treme`), acelera devagar e gira so o que anda.
11. **Corpo com peso**: no fim do ep.py, passar todo `corpo` por `vida(corpo, duracao)` (`mundo_vivo/vida.py`): tronco puxa, cabeca, braco e mao chegam depois e assentam; quadril e pes nao mudam. Pessoa em cima de algo que sobe: `sobe_com`.
12. **Pele fosca**: `"pele": "fosca"` no ep.json. Sem isso o rosto quadrado vira espelho quando fica reto para a camera (cara lavada, olho cinza). Episodios antigos nao tem a chave e ficam iguais.

## Armadilhas ja pagas
- **Quadro em pe mostra pouco dos lados**: largura visivel = vista x 0,56. Duas pessoas a 1 m do centro pedem `vista` 4 ou mais, ou camera de lado (az 30 a 40).
- **Objeto redondo parece flutuar**: quase sempre a malha esta do avesso (o chao aparece por dentro). Virar a malha; usar `apoia()` e `rola()`; nada de quique em coisa pesada.
- `sombra=True` em peca grande ou clara faz mancha preta: usar `sombra=False`, a luz do lugar ja faz a sombra.
- Face colada na outra (pano dos dois lados) some na exportacao: dar pontos proprios ao avesso.
- Camera atras de objeto gigante entra nele: conferir `vista` contra o raio.
- `toca` e olhar so com quem esta no plano (`ve_fora`). Soltar a mao de `toca` 0,2 s antes de mudar o braco.
- Pessoa e carrinho virados para o mesmo lado: mao E do lado x+ do carrinho.
- Lentes: so 24, 35, 50, 70.
- Rua: barraca do cenario fica a 2,5 m do centro; camera de lado com `vista` acima de 5,5 passa para tras dela. Usar az ate 40 ou acima de 140.
- Rosto antes de tudo: quem empurra ou olha para longe da camera aparece de costas; escolher o lado da camera pelo rosto.
