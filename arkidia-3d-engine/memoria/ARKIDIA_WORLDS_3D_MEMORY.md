# Memoria: ARKIDIA_WORLDS_3D (curtos verticais em mundos absurdos)

Visual APROVADO pelo usuario em 24/12/2026 para o primeiro teste comercial. Versao `ARKIDIA_WORLDS_3D_V1.0_STABLE`, commit `54ebea1eefc37a3359b4e306d566f45b8a77858e`, ramo `claude/experimento-hibrido-25d` (nunca apagar nem reescrever).
Motor em `mundos3d/` (comandos no `LEIA.md`). Historico visual e cores de referencia: `ARKIDIA_SHORTS_3D_MEMORY.md`, secao WORLDS 3D.

## Congelado
Personagens, identidade do Tel (mecha azul, jaqueta azul, camisa vermelha), estetica, cenarios modulares, otimizacoes. Nada de redesenho nem teste estetico sem pedido novo.
Episodio novo = arquivos NOVOS (cenario, cena e pistas em `episodios/NOME/`), reaproveitando `gente.py`, `cidade.py`, `mundo.gd`, `boneco.gd`. Nao editar a cena da padaria.

## Direcao obrigatoria (pedido do usuario; referencia de RITMO: Gelo Roblox, nunca copiar personagem, roteiro ou identidade)
1. Primeiros 3 s: a imagem mais extraordinaria do episodio, ja em movimento.
2. A regra absurda do mundo dita e mostrada logo em seguida.
3. Enquadramento novo a cada 1 a 2 s quando fizer sentido; segurar mais so em revelacao ou piada.
4. Sempre algo acontecendo; cada acao cai na palavra que a narra (tempos tirados do audio, nao de chute).
5. Moradores com atividades diferentes; nao deixar repetidos lado a lado.
6. Alternar humor, curiosidade, perigo e surpresa.
7. Revelacoes de escala.
8. Legenda dinamica amarela e branca, sem cobrir rosto.
9. Audio limpo: voz na frente, poucos efeitos, sem chiado, sem "vush" em todo corte.
10. Final surpreendente que se liga ao comeco.
Voz: a narracao enviada pelo usuario, sem trocar.

## Tempo por episodio
Meta 20 min; limite 35 min. Relatorio ao usuario aos 10, 20 e 30 min. Aos 35, parar e avisar. Contar do recebimento da narracao a entrega.

## Prova da versao salva (24/12/2026)
Aberta com `motor.py abrir ARKIDIA_WORLDS_3D PASTA` em pasta limpa: os tres modelos saem identicos byte a byte aos da previa aprovada; os 144 quadros da previa coincidem (PSNR medio 45,9 a 47,9 dB, so compressao); 300 quadros 1080x1920 em 76 s (4 processos), som -14,2 LUFS. Mesma maquina e ferramentas ja instaladas (Blender 5.0.1, Godot 4.8, caixa `arkidia:restauro`); nao foi provado em maquina nova.
Ainda NAO medido: episodio inteiro com narracao e legenda neste motor.
