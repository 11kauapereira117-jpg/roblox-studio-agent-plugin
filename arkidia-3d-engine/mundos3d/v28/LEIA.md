# WORLDS 3D V2.8 (candidata; a V2.7 fica intacta como volta)
Mesmos comandos da V2.7, trocando 27 por 28. Para voltar atras: usar `v27/`.

| O que | Como usar |
|---|---|
| Junta macia, mao chega depois do ombro, caminho com 3+ pontos faz curva sem frear | ligado; desliga com `"macio": false` no episodio |
| Emocoes com rosto E corpo | `"sente": "vergonha28" / "sarcasmo" / "indignado28" / "surpresa28" / "medo28"` (sem `faz`, o corpo acompanha sozinho). Chega forte e segura |
| Quem ouve reage | automatico quando alguem tem `sente: fala_...` ou o plano tem `"fala": "chave"`. Escolher: `"ouve": "sarcasmo"` na pessoa; desligar: `"ouve": false` |
| Camera firme | tremor 0 por padrao; se a cena pedir, `"mao_camera": .010` no plano |
| Conferir a direcao antes do render | `python3 diretor28.py EP.json` |
| Efeitos conhecidos | lista `FAMOSOS` e `COMBINA` em `som28.py`; 1 a cada 8 s, depois da fala |

Reprovado: `--ssao 1` (sombra de canto) pinta contorno preto e pontinhos na grama. Braco cruzado: o corpo largo nao deixa; usar mao na cintura.

Gravacoes em `som/`, todas CC0 do OpenGameArt (opengameart.org/content/...): risada_plateia = do-you-remember-laughter; risadinha = group-giggling; oooh_plateia = oooooooooooooo; aplauso = applause-in-a-large-hall-or-church; grilos = cricket-sounds; suspense = mystery-sting; acertou = correct-bell; sanfona = accordion-sound. Os demais sao criados em `som28.py`. Nada de audio de meme com dono.
