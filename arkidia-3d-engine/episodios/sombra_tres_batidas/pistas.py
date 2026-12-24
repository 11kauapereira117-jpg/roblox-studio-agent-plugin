"""Legendas e sons do episodio inteiro: python pistas.py saida.json. Tempos medidos na narracao."""
import json, sys
T = """0 0.74 NO DIA EM QUE
0.74 1.62 COMPLETEI|*18 ANOS*
1.62 2.58 MEU *MONSTRO*
2.58 3.2 DE ESTIMAÇÃO
3.2 3.86 TENTOU *MATAR*
3.86 4.6 *MEU PAI*
4.66 5.54 NESSE MUNDO
5.54 6.18 TODA *CRIANÇA*
6.18 7.06 RECEBE|UM *MONSTRO*
7.06 7.62 AO NASCER
7.62 8.42 E SUA ÚNICA
8.42 8.9 *MISSÃO*
8.9 9.95 É *PROTEGÊ-LA*
10.02 10.98 O MEU
10.98 12.2 SE CHAMAVA|*SOMBRA*
12.42 13.3 DESDE PEQUENO
13.3 14.1 NÓS TÍNHAMOS
14.1 15.1 UM SINAL|*SECRETO*
15.22 16.18 *TRÊS* BATIDAS
16.18 16.82 SIGNIFICAVAM
16.82 18.1 QUE ESTAVA|*TUDO BEM*
18.26 19.06 MAS NO DIA
19.06 19.95 DO MEU|*ANIVERSÁRIO*
20 21.2 *TUDO* MUDOU
21.38 22.18 QUANDO MEU PAI
22.18 22.98 ENTROU NO QUARTO
22.98 24.1 SOMBRA *AVANÇOU*
24.1 24.85 CONTRA ELE
24.9 25.86 MEU PAI DISSE
25.86 26.66 QUE MONSTROS|FICAVAM
26.66 27.14 *PERIGOSOS*
27.14 27.86 QUANDO|SEUS DONOS
27.86 29.2 COMPLETAVAM|*18 ANOS*
29.38 30.5 E PRECISÁVAMOS
30.5 32 NOS *LIVRAR* DELE
32.18 32.98 NAQUELA NOITE
32.98 33.7 SOMBRA
33.7 34.9 NÃO ME DEIXOU|*SAIR DO QUARTO*
35.14 36.18 FOI QUANDO|PERCEBI
36.18 37.14 QUE *MEU PAI*
37.14 38.26 ESTAVA PARADO|NO CORREDOR
38.26 40.1 HAVIA|*DUAS HORAS*
40.34 41.7 SEM SE *MEXER*
41.78 43 SEM *PISCAR*
43.3 44.18 PERGUNTEI
44.18 45.25 SE ESTAVA|TUDO BEM
45.3 46.26 MAS ELE|RESPONDEU
46.26 46.82 COM A *VOZ*
46.82 47.8 DA *MINHA MÃE*
47.94 49.22 O PROBLEMA|É QUE
49.22 49.94 MINHA MÃE
49.94 50.58 HAVIA *MORRIDO*
50.58 52.1 *CINCO ANOS*|ANTES
52.34 53.22 DE REPENTE
53.22 53.86 SEUS *BRAÇOS*
53.86 54.98 COMEÇARAM|A *CRESCER*
54.98 55.62 E SEU ROSTO
55.62 56.65 *DESAPARECEU*
56.74 57.78 SOMBRA|SE COLOCOU
57.78 58.65 NA MINHA *FRENTE*
58.74 59.7 NAQUELE MOMENTO
59.7 60 *ENTENDI*
60 61.06 ALÉM DE TUDO
61.06 61.54 AQUILO
61.54 62.7 *NÃO ERA*|MEU PAI
62.82 63.78 SOMBRA NUNCA|HAVIA TENTADO
63.78 64.95 ME *MACHUCAR*
65.06 65.86 ELE ESTAVA|TENTANDO
65.86 66.85 ME *PROTEGER*
66.9 68.02 A CRIATURA|*AVANÇOU*
68.02 69.14 E SOMBRA|ME *EMPURROU*
69.14 70.1 PELA *JANELA*
70.26 71.3 NA MANHÃ|SEGUINTE
71.38 72.34 ENCONTREI|APENAS
72.34 73.5 SUA *COLEIRA*
73.78 74.9 DESDE ENTÃO
74.9 75.78 TODAS|AS NOITES
75.78 76.34 ESCUTO
76.34 77.14 *TRÊS* BATIDAS
77.14 78.05 NA *JANELA*
78.18 79.9 NOSSO|ANTIGO *SINAL*
80.1 80.82 MAS ONTEM
80.82 81.75 FOI *DIFERENTE*
81.82 82.78 AS BATIDAS
82.78 83.42 VIERAM|DE DENTRO
83.42 84.8 DO MEU|*ARMÁRIO*"""
# poucos sons, e so onde a historia pede; nenhum sopro nas trocas de cena (era o chiado)
S = """.05 bicho .30;.34 impacto .50;8.62 impacto .30;15.40 toc .85;20.38 bicho_baixo .26;22.80 bicho .30;23.02 impacto .34
35.14 grave .12;40.34 coracao .26;42.2 coracao .30;50.90 grave .12;53.84 bicho_baixo .16;55.75 impacto .34;57.04 bicho .20;60.0 grave .10
67.24 impacto .42;67.26 bicho .20;68.98 vidro_quebra .34;76.60 toc .80;85.45 toc 1.0;87.35 range_porta .34;87.9 grave .40;89.15 bicho_baixo .22"""
M = [[0, 15.3, "misterio", .20], [16.9, 32.3, "misterio", .18], [32.0, 52.6, "medo", .22], [52.3, 70.4, "tensao", .22], [70.0, 76.5, "triste", .20], [78.0, 84.6, "medo", .20]]
N = [[0, 1.3], [1.6, 1.2], [4.6, .8], [14.6, .7], [15.2, 0], [17, .6], [20, .7], [20.4, 1.2], [24.8, 1.1], [26, .7], [32, .7], [35, .8], [43, 1.1], [47.9, .7], [52, .8], [55.7, 1.0], [58.7, .7], [62.5, .8], [63, .6], [66.8, .9], [67.2, 1.1], [70, 1.1], [70.5, .8], [76, .6], [78.2, .7], [81.8, .9], [83.4, .7], [84.6, 0], [90, 0]]
TOC = [[b + .36 * i, b + .36 * i + (.34 if i < 2 else .5), "*TOC*", .24] for b in (15.40, 76.60, 85.45) for i in range(3)]
ALTO = {"SEM *PISCAR*": .13, "*CINCO ANOS*|ANTES": .15, "NAQUELE MOMENTO": .15, "*ENTENDI*": .15}                # closes: a legenda sobe para nao cobrir a boca
json.dump(dict(altura=.745, limpo=True, crf=21, nivel=N, legendas=[[float(a), float(b), t, *([ALTO[t]] if t in ALTO else [])] for a, b, t in (l.split(" ", 2) for l in T.split("\n"))] + TOC,
               sons=[[float(t), n, float(v), .5] for t, n, v in (x.split() for l in S.split("\n") for x in l.split(";"))], musica=M), open(sys.argv[1], "w"), ensure_ascii=False)
