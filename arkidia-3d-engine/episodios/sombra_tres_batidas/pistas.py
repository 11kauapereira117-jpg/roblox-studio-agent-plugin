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
S = """0 impacto .46;0 rugido .34;.40 louca .25;.40 plop_grave .25;1.3 ar_rapido .28;1.62 rosnado .28;2.05 ar_rapido .2;2.90 impacto .36;2.92 madeira .3;3.84 rugido .18;4.55 ar_medio .25
4.62 amb_estrada .06;6.34 ar_rapido .14;6.9 sininho .12;8.22 ar_rapido .2;8.58 impacto .34;8.6 rosnado .28;9.27 passo_chao .3;10.02 ar_rapido .16;11.18 ar_medio .16;11.7 impacto .3
12.42 ar_rapido .14;15.38 tres_batidas .62;16.74 ar_rapido .12;18.26 ar_rapido .16;18.5 sininho .16;20 ar_medio .2;20.38 impacto .42;20.38 rosnado .32
21.38 porta_abre .32;22.62 ar_rapido .3;22.62 rugido .36;23.02 impacto .46;23.47 passo_madeira .4;23.62 ar_rapido .2;23.97 rosnado .22;24.9 ar_rapido .12;26.7 ar_rapido .12;29.3 ar_rapido .14;30.9 ar_rapido .12
32.18 ar_medio .2;32.53 passo_madeira .4;32.55 rosnado .2;33.8 amb_sombrio .10;34.3 passo_madeira .2;35.14 estranho_grave .24;37.7 ar_rapido .1;40.34 coracao .36;42.3 coracao .3;43.3 ar_rapido .1;45.2 estranho .2;47.94 ar_medio .14;50.9 impacto .28
52.34 ar_rapido .16;52.84 mola_torta .24;53.34 mola_torta .28;53.84 mola_torta .32;53.84 impacto .36;54.7 ar_medio .16;55.75 impacto .44;55.75 estranho_grave .3
56.74 ar_rapido .3;57.04 impacto .46;57.06 rugido .3;58.74 ar_rapido .12;59.19 impacto .2;60 estranho_grave .22;61 passo_madeira .26;62 passo_madeira .3;62.82 ar_medio .14;65.06 ar_rapido .16;65.51 rosnado .26
66.9 ar_rapido .3;67.24 impacto .48;67.24 rugido .34;67.85 pancada .4;67.85 madeira .32;68.2 ar_rapido .3;68.48 soco .4;68.98 vidro_quebra .5;68.98 impacto .36;69.16 ar_longo .36
70.26 ar_medio .12;70.7 passo_madeira .16;71.2 passo_madeira .16;72.2 sininho .16;73.78 amb_fundo .10;76.6 tres_batidas .5;78.18 ar_medio .1;80.1 ar_medio .14;80.72 impacto .3
82.06 tres_batidas .66;83.8 ar_rapido .16;83.9 coracao .3;85.1 porta_abre .4;85.3 estranho_grave .28;86.35 impacto .5;86.35 rosnado .4"""
M = [[0, 4.8, "tensao", .20], [4.5, 12.6, "misterio", .24], [12.2, 20.1, "misterio", .18], [20, 32.4, "tensao", .20], [32, 52.5, "misterio", .26], [52.2, 70.4, "tensao", .24], [70, 80.4, "misterio", .22], [80, 86.9, "tensao", .20]]
json.dump(dict(altura=.745, legendas=[[float(a), float(b), t] for a, b, t in (l.split(" ", 2) for l in T.split("\n"))],
               sons=[[float(t), n, float(v), .5] for t, n, v in (x.split() for l in S.split("\n") for x in l.split(";"))], musica=M), open(sys.argv[1], "w"), ensure_ascii=False)
