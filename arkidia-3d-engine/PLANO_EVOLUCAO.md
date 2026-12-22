# Plano de evolução (aguardando aprovação)

Godot é o renderizador principal; Blender fica como backup e como oficina de modelagem.

## Desempenho medido na Tesla T4 (não repetir a cada episódio)
| Teste, 120 quadros | FPS | Tempo total | SSIM com o Blender |
|---|---|---|---|
| 720x1280 alto | 15,8 | 30,8 s | 0,897 |
| 1080x1920 alto | 8,2 | 59,1 s | 0,894 |
| 720x1280 leve | 16,3 | 28,7 s | 0,897 |

Cerca de 23 s de cada teste de 720p são preparo, não render: um episódio deve gravar tudo em um só processo.
O custo cresce com o número de pixels e o perfil leve quase não ajuda: o alvo de otimização é o material/sombra por pixel.

## Referência 5 (151 s úteis, 63 planos)
- Plano médio 2,4 s, mediana 2,1 s; 24 planos abaixo de 2 s, só 3 acima de 4 s.
- Fala em cerca de 146 s dos 151 s. Legenda de uma palavra, amarela, itálica, contorno preto, no terço inferior.
- Estrutura: regra do mundo (0 s), exemplos visuais (3 s), herói (12 s), ameaça (23 s), pista (33 s), rejeição (56 s),
  descoberta (76 s), virada (91 s), clímax (107 s), falso fim (117 s), resolução (125 s), frase final (147 s).
- Uma cidade só, vista de vários ângulos, de dia, ao entardecer e à noite. Um marco visual (igreja) orienta o espaço.
- Graves fortes coincidem com os planos do monstro.

## Etapas
1. Rua e sala no Godot, com a mesma validação do corredor.
2. Biblioteca: ficha de personagem, cenário com hora do dia, ações reutilizáveis.
3. Roteiro em arquivo único (planos, falas, ações, câmera, sons) e um comando que gera o MP4, com retomada no Drive.
4. Som: narração Kokoro (Apache 2.0), legenda por palavra, efeitos e música próprios ou CC0.
5. Episódio de teste de 60 s.

Vozes Piper em português ficam fora: derivam da voz Lessac, cuja licença parece restringir uso comercial.
