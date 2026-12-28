# Capa do Mundo do Teo (padrao pedido pelo dono em 28/12/2026)

Sempre: Teo no MEIO, maior, com contorno branco e oculos brancos bem visiveis; dois bonecos dos lados sofrendo a regra; a regra da cidade no fundo; texto curto em cima (2 a 4 palavras), branco + verde do Teo, borda preta. Bonecos sao os do motor, nunca redesenhados. Nunca copiar personagem de outro canal.

1. **Cena (pasta `.trab/capaNN/`, um plano de 1 s):** Teo `[0, 3.80]`, lados `[-.80, 3.38]` giro 12 e `[.80, 3.38]` giro -12, todos olhando a lente; braco de fora para cima (`B(-146, -26, c=-86, m=0)` no da esquerda, espelhado no outro), braco de dentro baixo. Camera `dirige((0, 1.40, 3.7), 1.95, az=0, el=-3, lente=35)` com os tres dentro da agua (`y` -.14 e -.20); sem agua, `y` 0 e alvo 1.54. `prod.py render`, tirar o quadro 10 = `bonecos`.
2. **Mesma cena sem os tres** (deixar um boneco atras da camera, o motor exige um): quadro 10 = `cidade`.
3. **`capa.json`:** `bonecos`, `cidade`, `tempestade` (opcional; sem ela usa `tempestade_rosto.jpg`), `corte` [195,125,1725,986], `texto` ["branco ","VERDE"], `teo` e `lados` (`caixa`, `certo` = retangulos ou elipses que sao dele, `rosto` = [centro, giro], `cara`), `apaga` (elipses sobre olhos e boca), `suor`, `nevoa` (onde a cidade some), `tom`, `onda`.
   Caras prontas: `T` sorriso de quem foi pego, `D` choro em cachoeira, `P` grito. Cara nova = novo tipo em `rosto()`.
4. `/opt/arkidia/py/bin/python arkidia-3d-engine/mundos3d/prod/capa/capa.py PASTA` -> `capa.png` (1920x1080) e `capa.jpg` (1280x720), em segundos.

Outra tempestade: `blender -b -P fundo_tempestade.py -- SAIDA.png 1920 24` (2 min 37 s medidos; teste com `960 16`, 40 s). Tema que nao for tempestade: outro fundo em `tempestade`, o resto igual.
Conferir na miniatura: aba de chapeu inteira, sem mancha na roupa, texto sem tapar rosto. Texto, `capa.json` e imagens do episodio ficam em `.trab/`.
