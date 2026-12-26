# WORLDS 3D V2.9 (candidata): personagem menos artificial. A V2.8 aprovada fica intacta
Projeto: `monta.sh`, `render29.py`, `folha.sh` (iguais aos da V2.8). Som, fecho e `diretor28.py`: usar os da V2.8. Elenco: `blender -b -P gente29.py -- SAIDA NOME...`, mesmos nomes de antes; juntar com `../v13/junta_atores.py`.

| Antes | Agora |
|---|---|
| Cabelo de ate 120 bolinhas | uma malha so, com ondas (`volume`, `penteado` em `redondo29.py`): cachos, curto, topete, arrepiado, calvo |
| Ombro em prateleira, manga larga | tronco desce em rampa, manga justa, braco mais perto do corpo, cotovelo dobra num trecho maior |
| Fresta no pescoco | pescoco entra na cabeca e estica com ela |
| Numero de blocos sobrepostos | numero da fonte Anton que veste a curva do peito (`digito29`) |
| Mancha solta na camisa | era a sombra so do nariz; agora a cabeca toda faz sombra |
| Nariz, orelha e olho carregados | nariz 26% menor, orelha de uma peca, um brilho no olho, contorno fino |
| Parado em pe reto | troca o peso de perna e o ombro responde (`ator29.py`) |

Tirado do JOG10: remendo da camisa e costura do rosto (eram da historia do futebol; para voltar, usar `gente27.py`).
